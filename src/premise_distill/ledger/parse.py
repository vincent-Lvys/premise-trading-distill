"""CSV / XLSX ledger parsing, alias mapping, value normalisation and dedup.

Implements REQ-20261229-05 §4.1.2–§4.1.4 and assembles the frozen output
document of §4.1.7.  Only the Python standard library is used.
"""

from __future__ import annotations

import csv
import io
import re
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path

from premise_distill.ledger.aliases import ALIAS_TO_FIELD, normalize_header
from premise_distill.ledger.constants import (
    ACTION_CLOSE,
    ACTION_OPEN,
    FILL_MODE,
    FILL_REQUIRED,
    FORMATS,
    SCHEMA_VERSION,
    SIDE_LONG,
    SIDE_SHORT,
    SYMBOL_RE,
    TRADE_MODE,
    TRADE_REQUIRED,
)
from premise_distill.ledger.errors import LedgerError
from premise_distill.ledger.match import Fill, match_fills
from premise_distill.ledger.util import quantize_places
from premise_distill.ledger.xlsx import read_xlsx_table

_NUMBER_RE = re.compile(r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$")
_TS_RE = re.compile(
    r"^(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2}):(\d{2})"
    r"(?:\.(\d+))?(Z|[+-]\d{2}:\d{2})?$"
)


# ---------------------------------------------------------------------------
# Value parsing helpers
# ---------------------------------------------------------------------------


def _parse_decimal(raw: str, *, row: int, field: str) -> Decimal:
    text = raw.strip()
    if not _NUMBER_RE.match(text):
        raise LedgerError(
            "bad_number",
            f"field '{field}' is not a valid number: {raw!r}",
            row=row,
            field=field,
        )
    try:
        value = Decimal(text)
    except (InvalidOperation, ValueError):
        raise LedgerError(
            "bad_number",
            f"field '{field}' is not a valid number: {raw!r}",
            row=row,
            field=field,
        ) from None
    if not value.is_finite():
        raise LedgerError(
            "bad_number",
            f"field '{field}' is not a finite number: {raw!r}",
            row=row,
            field=field,
        )
    return value


def _quantize_or_error(
    value: Decimal, places: int, *, row: int, field: str
) -> Decimal:
    try:
        return quantize_places(value, places)
    except InvalidOperation:
        raise LedgerError(
            "bad_number",
            f"field '{field}' is out of range: {value}",
            row=row,
            field=field,
        ) from None


def _parse_timestamp(raw: str, *, row: int, field: str) -> str:
    text = raw.strip()
    match = _TS_RE.match(text)
    if not match:
        raise LedgerError(
            "bad_timestamp",
            f"invalid timestamp {raw!r} for field '{field}'",
            row=row,
            field=field,
        )
    year, month, day, hour, minute, second = (
        int(match.group(index)) for index in range(1, 7)
    )
    try:
        moment = datetime(year, month, day, hour, minute, second)
    except ValueError:
        raise LedgerError(
            "bad_timestamp",
            f"invalid timestamp {raw!r} for field '{field}'",
            row=row,
            field=field,
        ) from None
    zone = match.group(8)
    if zone and zone != "Z":
        sign = 1 if zone[0] == "+" else -1
        offset_hours = int(zone[1:3])
        offset_minutes = int(zone[4:6])
        if offset_hours > 23 or offset_minutes > 59:
            raise LedgerError(
                "bad_timestamp",
                f"invalid timezone offset in {raw!r} for field '{field}'",
                row=row,
                field=field,
            )
        moment = moment - sign * timedelta(
            hours=offset_hours, minutes=offset_minutes
        )
    # Fractional seconds are truncated (never rounded) because only the
    # integer datetime fields above are kept.
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------------------
# Header mapping and mode detection
# ---------------------------------------------------------------------------


def _map_header(header_cells: list[str], header_row: int) -> dict[str, int]:
    columns: dict[str, int] = {}
    for index, raw_cell in enumerate(header_cells):
        key = normalize_header(raw_cell)
        if not key:
            continue
        canonical = ALIAS_TO_FIELD.get(key)
        if canonical is None:
            continue
        if canonical in columns:
            first_cell = header_cells[columns[canonical]]
            raise LedgerError(
                "duplicate_column",
                f"columns {first_cell!r} and {raw_cell!r} both map to "
                f"canonical field '{canonical}'",
                row=header_row,
                field=canonical,
            )
        columns[canonical] = index
    return columns


def _detect_mode(columns: dict[str, int], header_row: int) -> str:
    if "action" in columns:
        return FILL_MODE
    if "exit_time" in columns or "exit_price" in columns:
        return TRADE_MODE
    raise LedgerError(
        "missing_required_column",
        "cannot determine ledger mode: no 'action' column (fill mode) and no "
        "'exit_time'/'exit_price' column (trade mode)",
        row=header_row,
    )


def _check_required(columns: dict[str, int], mode: str, header_row: int) -> None:
    required = FILL_REQUIRED if mode == FILL_MODE else TRADE_REQUIRED
    missing = [field for field in required if field not in columns]
    if missing:
        raise LedgerError(
            "missing_required_column",
            f"missing required column(s) for {mode} mode: " + ", ".join(missing),
            row=header_row,
            field=missing[0],
        )


# ---------------------------------------------------------------------------
# Row parsing
# ---------------------------------------------------------------------------


def _cell_value(cells: list[str], columns: dict[str, int], field: str) -> str:
    index = columns.get(field)
    if index is None or index >= len(cells):
        return ""
    return cells[index]


def _required_text(
    cells: list[str], columns: dict[str, int], field: str, row: int
) -> str:
    raw = _cell_value(cells, columns, field)
    text = raw.strip()
    if text == "":
        raise LedgerError(
            "missing_value",
            f"required field '{field}' is empty",
            row=row,
            field=field,
        )
    return text


def _optional_text(cells: list[str], columns: dict[str, int], field: str) -> str | None:
    text = _cell_value(cells, columns, field).strip()
    return text if text else None


def _parse_symbol(
    cells: list[str], columns: dict[str, int], row: int
) -> tuple[str, str]:
    raw = _required_text(cells, columns, "symbol", row)
    symbol = raw.upper()
    match = SYMBOL_RE.fullmatch(symbol)
    if not match:
        raise LedgerError(
            "unsupported_symbol",
            f"unsupported symbol {raw!r}; expected NQ/MNQ/ES/MES with optional "
            "CME month code and 1-4 digit year",
            row=row,
            field="symbol",
        )
    return symbol, match.group(1)


def _parse_side(cells: list[str], columns: dict[str, int], row: int) -> str:
    raw = _required_text(cells, columns, "side", row)
    key = raw.lower()
    if key in SIDE_LONG:
        return "LONG"
    if key in SIDE_SHORT:
        return "SHORT"
    raise LedgerError(
        "bad_side",
        f"invalid side {raw!r}; expected LONG/SHORT (or a recognised alias)",
        row=row,
        field="side",
    )


def _parse_action(cells: list[str], columns: dict[str, int], row: int) -> str:
    raw = _required_text(cells, columns, "action", row)
    key = raw.lower()
    if key in ACTION_OPEN:
        return "OPEN"
    if key in ACTION_CLOSE:
        return "CLOSE"
    raise LedgerError(
        "bad_action",
        f"invalid action {raw!r}; expected OPEN/CLOSE (or a recognised alias)",
        row=row,
        field="action",
    )


def _read_price(
    cells: list[str], columns: dict[str, int], field: str, row: int
) -> Decimal:
    raw = _required_text(cells, columns, field, row)
    value = _parse_decimal(raw, row=row, field=field)
    if value <= 0:
        raise LedgerError(
            "bad_number",
            f"field '{field}' must be > 0: {raw!r}",
            row=row,
            field=field,
        )
    return _quantize_or_error(value, 4, row=row, field=field)


def _read_quantity(cells: list[str], columns: dict[str, int], row: int) -> int:
    raw = _required_text(cells, columns, "quantity", row)
    value = _parse_decimal(raw, row=row, field="quantity")
    if value <= 0 or value != value.to_integral_value():
        raise LedgerError(
            "bad_quantity",
            f"field 'quantity' must be a positive integer: {raw!r}",
            row=row,
            field="quantity",
        )
    return int(value)


def _read_fee(cells: list[str], columns: dict[str, int], row: int) -> Decimal:
    raw = _cell_value(cells, columns, "fees")
    if raw.strip() == "":
        return Decimal("0.00")
    value = _parse_decimal(raw, row=row, field="fees")
    if value < 0:
        raise LedgerError(
            "bad_number",
            f"field 'fees' must be >= 0: {raw!r}",
            row=row,
            field="fees",
        )
    return _quantize_or_error(value, 2, row=row, field="fees")


def _read_optional_number(
    cells: list[str],
    columns: dict[str, int],
    field: str,
    places: int,
    row: int,
) -> Decimal | None:
    raw = _cell_value(cells, columns, field)
    if raw.strip() == "":
        return None
    value = _parse_decimal(raw, row=row, field=field)
    return _quantize_or_error(value, places, row=row, field=field)


def _parse_fill_row(
    cells: list[str], columns: dict[str, int], row: int
) -> dict:
    symbol, root = _parse_symbol(cells, columns, row)
    side = _parse_side(cells, columns, row)
    action = _parse_action(cells, columns, row)
    timestamp = _parse_timestamp(
        _required_text(cells, columns, "time", row), row=row, field="time"
    )
    price = _read_price(cells, columns, "price", row)
    quantity = _read_quantity(cells, columns, row)
    stop_price = _read_optional_number(cells, columns, "stop_price", 4, row)
    fee = _read_fee(cells, columns, row)
    recorded_pnl = _read_optional_number(cells, columns, "pnl_usd", 2, row)
    recorded_r = _read_optional_number(cells, columns, "r_multiple", 4, row)
    return {
        "row": row,
        "symbol": symbol,
        "root": root,
        "side": side,
        "action": action,
        "time": timestamp,
        "price": price,
        "quantity": quantity,
        "stop_price": stop_price,
        "fee": fee,
        "recorded_pnl": recorded_pnl,
        "recorded_r": recorded_r,
        "fill_id": _optional_text(cells, columns, "fill_id"),
        "trade_id": _optional_text(cells, columns, "trade_id"),
        "content_key": (
            symbol,
            side,
            action,
            timestamp,
            price,
            quantity,
            fee,
            stop_price,
        ),
    }


def _parse_trade_row(
    cells: list[str], columns: dict[str, int], row: int
) -> dict:
    symbol, root = _parse_symbol(cells, columns, row)
    side = _parse_side(cells, columns, row)
    entry_time = _parse_timestamp(
        _required_text(cells, columns, "entry_time", row),
        row=row,
        field="entry_time",
    )
    exit_time = _parse_timestamp(
        _required_text(cells, columns, "exit_time", row),
        row=row,
        field="exit_time",
    )
    if exit_time < entry_time:
        raise LedgerError(
            "bad_timestamp",
            f"exit_time {exit_time} is before entry_time {entry_time}",
            row=row,
            field="exit_time",
        )
    entry_price = _read_price(cells, columns, "entry_price", row)
    exit_price = _read_price(cells, columns, "exit_price", row)
    quantity = _read_quantity(cells, columns, row)
    stop_price = _read_optional_number(cells, columns, "stop_price", 4, row)
    fee = _read_fee(cells, columns, row)
    recorded_pnl = _read_optional_number(cells, columns, "pnl_usd", 2, row)
    recorded_r = _read_optional_number(cells, columns, "r_multiple", 4, row)
    trade_id = _optional_text(cells, columns, "trade_id")
    fill_id = _optional_text(cells, columns, "fill_id")
    return {
        "row": row,
        "symbol": symbol,
        "root": root,
        "side": side,
        "entry_time": entry_time,
        "entry_price": entry_price,
        "exit_time": exit_time,
        "exit_price": exit_price,
        "quantity": quantity,
        "stop_price": stop_price,
        "fee": fee,
        "recorded_pnl": recorded_pnl,
        "recorded_r": recorded_r,
        "trade_id": trade_id,
        "fill_id": fill_id,
        "content_key": (
            trade_id,
            symbol,
            side,
            entry_time,
            entry_price,
            exit_time,
            exit_price,
            quantity,
            stop_price,
            fee,
        ),
    }


# ---------------------------------------------------------------------------
# Source reading
# ---------------------------------------------------------------------------


def _is_blank_cells(cells: list[str]) -> bool:
    if not cells:
        return True
    return all(cell.strip() == "" for cell in cells)


def _read_csv_table(
    data: bytes,
) -> tuple[list[str] | None, int | None, list[tuple[int, list[str]]]]:
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise LedgerError(
            "bad_encoding",
            "CSV input is not valid UTF-8 (with or without BOM)",
        ) from None
    reader = csv.reader(io.StringIO(text, newline=""))
    header: list[str] | None = None
    header_row: int | None = None
    rows: list[tuple[int, list[str]]] = []
    try:
        for row in reader:
            line_number = reader.line_num
            if _is_blank_cells(row):
                continue
            if header is None:
                header = row
                header_row = line_number
            else:
                rows.append((line_number, row))
    except csv.Error as exc:
        raise LedgerError("bad_encoding", f"CSV parse error: {exc}") from None
    return header, header_row, rows


def _read_xlsx_table(
    data: bytes,
) -> tuple[list[str] | None, int | None, list[tuple[int, list[str]]]]:
    table = read_xlsx_table(data)
    if not table:
        return None, None, []
    header_row, header = table[0]
    return header, header_row, table[1:]


# ---------------------------------------------------------------------------
# Dedup and fill synthesis
# ---------------------------------------------------------------------------


def _dedupe(records: list[dict], mode: str) -> list[dict]:
    kept: list[dict] = []
    seen_by_id: dict[str, tuple[tuple, int]] = {}
    seen_by_content: dict[tuple, int] = {}
    for record in sorted(records, key=lambda item: item["row"]):
        row = record["row"]
        if mode == FILL_MODE:
            identifier = record["fill_id"]
        else:
            identifier = record["trade_id"] or record["fill_id"]
        content_key = record["content_key"]
        if identifier is not None:
            previous = seen_by_id.get(identifier)
            if previous is not None:
                previous_key, first_row = previous
                if previous_key == content_key:
                    continue
                if mode == FILL_MODE or not record["trade_id"]:
                    id_field = "fill_id"
                else:
                    id_field = "trade_id"
                raise LedgerError(
                    "duplicate_conflict",
                    f"id {identifier!r} appears at rows {first_row} and {row} "
                    "with different content",
                    row=row,
                    field=id_field,
                )
            seen_by_id[identifier] = (content_key, row)
            seen_by_content.setdefault(content_key, row)
            kept.append(record)
        else:
            if content_key in seen_by_content:
                continue
            seen_by_content[content_key] = row
            kept.append(record)
    return kept


def _build_fills(kept: list[dict], mode: str) -> list[Fill]:
    fills: list[Fill] = []
    sequence = 0
    for record in sorted(kept, key=lambda item: item["row"]):
        row = record["row"]
        if mode == FILL_MODE:
            fills.append(
                Fill(
                    fill_id=record["fill_id"] or f"AUTO-F{row}",
                    action=record["action"],
                    time=record["time"],
                    price=record["price"],
                    quantity=record["quantity"],
                    fee=record["fee"],
                    stop_price=record["stop_price"],
                    source_row=row,
                    trade_id=record["trade_id"],
                    recorded_pnl=record["recorded_pnl"],
                    recorded_r=record["recorded_r"],
                    symbol=record["symbol"],
                    root=record["root"],
                    side=record["side"],
                    order_phase=0 if record["action"] == "CLOSE" else 1,
                    seq=sequence,
                )
            )
            sequence += 1
        else:
            trade_id = record["trade_id"]
            same_second = record["entry_time"] == record["exit_time"]
            entry_fill_id = (
                f"{trade_id}-E" if trade_id else f"AUTO-F{row}-E"
            )
            exit_fill_id = f"{trade_id}-X" if trade_id else f"AUTO-F{row}-X"
            fills.append(
                Fill(
                    fill_id=entry_fill_id,
                    action="OPEN",
                    time=record["entry_time"],
                    price=record["entry_price"],
                    quantity=record["quantity"],
                    fee=record["fee"],
                    stop_price=record["stop_price"],
                    source_row=row,
                    trade_id=trade_id,
                    recorded_pnl=record["recorded_pnl"],
                    recorded_r=record["recorded_r"],
                    symbol=record["symbol"],
                    root=record["root"],
                    side=record["side"],
                    # A trade row whose entry and exit share the same second
                    # is allowed by §4.1.3; order its own OPEN before CLOSE.
                    order_phase=0 if same_second else 1,
                    seq=sequence,
                )
            )
            sequence += 1
            fills.append(
                Fill(
                    fill_id=exit_fill_id,
                    action="CLOSE",
                    time=record["exit_time"],
                    price=record["exit_price"],
                    quantity=record["quantity"],
                    fee=Decimal("0.00"),
                    stop_price=None,
                    source_row=row,
                    trade_id=trade_id,
                    recorded_pnl=None,
                    recorded_r=None,
                    symbol=record["symbol"],
                    root=record["root"],
                    side=record["side"],
                    order_phase=1 if same_second else 0,
                    seq=sequence,
                )
            )
            sequence += 1
    return fills


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def parse_ledger_bytes(data: bytes, *, source_format: str) -> dict:
    """Parse raw CSV/XLSX bytes into the frozen §4.1.7 document."""
    if source_format == "csv":
        header, header_row, data_rows = _read_csv_table(data)
    else:
        header, header_row, data_rows = _read_xlsx_table(data)

    if header is None or header_row is None:
        raise LedgerError("empty_file", "ledger file is empty (no header row)")

    columns = _map_header(header, header_row)
    mode = _detect_mode(columns, header_row)
    _check_required(columns, mode, header_row)

    rows_total = len(data_rows)
    if rows_total == 0:
        raise LedgerError("empty_file", "ledger file has no data rows")

    row_parser = _parse_fill_row if mode == FILL_MODE else _parse_trade_row
    records = [
        row_parser(cells, columns, row_number)
        for row_number, cells in data_rows
    ]
    kept = _dedupe(records, mode)
    rows_kept = len(kept)
    fills = _build_fills(kept, mode)
    trades, open_positions = match_fills(fills)

    return {
        "schema_version": SCHEMA_VERSION,
        "source_format": source_format,
        "mode": mode,
        "rows_total": rows_total,
        "rows_kept": rows_kept,
        "duplicates_removed": rows_total - rows_kept,
        "trades": trades,
        "open_positions": open_positions,
    }


def parse_ledger(source, *, fmt: str = "auto") -> dict:
    """Parse a CSV or XLSX ledger path into the frozen §4.1.7 document."""
    if fmt not in FORMATS:
        raise LedgerError(
            "unsupported_format",
            f"unsupported format {fmt!r}; expected 'auto', 'csv' or 'xlsx'",
        )
    path = Path(source)
    if fmt == "auto":
        suffix = path.suffix.lower()
        if suffix == ".csv":
            source_format = "csv"
        elif suffix == ".xlsx":
            source_format = "xlsx"
        else:
            raise LedgerError(
                "unsupported_format",
                f"unsupported file extension {path.suffix!r}; expected .csv or .xlsx",
            )
    else:
        source_format = fmt

    try:
        if not path.is_file():
            raise LedgerError("file_not_found", f"ledger file not found: {path}")
        data = path.read_bytes()
    except LedgerError:
        raise
    except OSError as exc:
        raise LedgerError(
            "file_not_found", f"cannot read ledger file {path}: {exc}"
        ) from None

    return parse_ledger_bytes(data, source_format=source_format)


def load_trades(source, *, fmt: str = "auto") -> list[dict]:
    """Return ``parse_ledger(source, fmt=fmt)["trades"]``."""
    return parse_ledger(source, fmt=fmt)["trades"]
