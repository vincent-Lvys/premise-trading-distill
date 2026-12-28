"""Fill matching: flat-to-flat cycles, FIFO lots, reversals, fees and R.

Implements REQ-20261229-05 §4.1.5–§4.1.7.  All fills are processed in
``(time, phase_rank, source_row)`` order: within the same second CLOSE fills
run before OPEN fills ("先平后开").  A flat-to-flat cycle for one symbol is one
trade; leftover open lots become ``open_positions``.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from decimal import Decimal

from premise_distill.ledger.constants import (
    FLAG_PNL_MISMATCH,
    FLAG_R_MISMATCH,
    FLAG_R_UNVERIFIABLE,
    FLAG_STOP_CONFLICT,
    FLAG_STOP_INVALID,
    MULTIPLIERS,
)
from premise_distill.ledger.errors import LedgerError
from premise_distill.ledger.util import D4, decimal_to_float, quantize_places

PNL_TOLERANCE = Decimal("0.005")


@dataclass
class Fill:
    """A canonical fill ready for matching (internal representation)."""

    fill_id: str
    action: str  # "OPEN" | "CLOSE"
    time: str  # canonical UTC "YYYY-MM-DDTHH:MM:SSZ"
    price: Decimal
    quantity: int
    fee: Decimal
    stop_price: Decimal | None
    source_row: int
    trade_id: str | None
    recorded_pnl: Decimal | None
    recorded_r: Decimal | None
    symbol: str
    root: str
    side: str  # "LONG" | "SHORT"
    order_phase: int  # 0 = CLOSE, 1 = OPEN (same-second close-before-open)
    seq: int = 0


@dataclass
class _Lot:
    price: Decimal
    remaining_qty: int
    remaining_fee: Decimal


def _fill_dict(
    fill: Fill, action: str, quantity: int, fee: Decimal
) -> dict:
    return {
        "fill_id": fill.fill_id,
        "action": action,
        "time": fill.time,
        "price": decimal_to_float(fill.price),
        "quantity": quantity,
        "fee": decimal_to_float(quantize_places(fee, 2)),
        "stop_price": (
            decimal_to_float(fill.stop_price) if fill.stop_price is not None else None
        ),
        "source_row": fill.source_row,
    }


class _Cycle:
    """One flat-to-flat cycle for a single symbol."""

    def __init__(self, symbol: str, root: str, side: str, seq: int) -> None:
        self.symbol = symbol
        self.root = root
        self.side = side
        self.seq = seq
        self.multiplier = MULTIPLIERS[root]
        self.entry_time: str | None = None
        self.exit_time: str | None = None
        self.lots: deque[_Lot] = deque()
        self.fills: list[dict] = []
        self.entry_qty = 0
        self.entry_notional = Decimal("0")
        self.exit_qty = 0
        self.exit_notional = Decimal("0")
        self.gross = Decimal("0")
        self.fees = Decimal("0")
        self.stop_price: Decimal | None = None
        self.flags: set[str] = set()
        self.trade_id: str | None = None
        self.recorded_pnl: Decimal | None = None
        self.recorded_r: Decimal | None = None

    def position_qty(self) -> int:
        return sum(lot.remaining_qty for lot in self.lots)

    def add_entry(self, fill: Fill, quantity: int, fee: Decimal) -> None:
        if self.entry_time is None:
            self.entry_time = fill.time
        fee = quantize_places(fee, 2)
        self.fills.append(_fill_dict(fill, "OPEN", quantity, fee))
        self.lots.append(
            _Lot(price=fill.price, remaining_qty=quantity, remaining_fee=fee)
        )
        self.entry_qty += quantity
        self.entry_notional += fill.price * quantity
        if self.trade_id is None and fill.trade_id:
            self.trade_id = fill.trade_id
        if self.recorded_pnl is None and fill.recorded_pnl is not None:
            self.recorded_pnl = fill.recorded_pnl
        if self.recorded_r is None and fill.recorded_r is not None:
            self.recorded_r = fill.recorded_r
        if fill.stop_price is not None:
            if self.stop_price is None:
                self.stop_price = fill.stop_price
            elif fill.stop_price != self.stop_price:
                self.flags.add(FLAG_STOP_CONFLICT)

    def add_exit(self, fill: Fill, quantity: int, fee: Decimal) -> None:
        if self.trade_id is None and fill.trade_id:
            self.trade_id = fill.trade_id
        if self.recorded_pnl is None and fill.recorded_pnl is not None:
            self.recorded_pnl = fill.recorded_pnl
        if self.recorded_r is None and fill.recorded_r is not None:
            self.recorded_r = fill.recorded_r
        remaining = quantity
        while remaining > 0:
            lot = self.lots[0]
            take = remaining if remaining < lot.remaining_qty else lot.remaining_qty
            if self.side == "LONG":
                self.gross += (fill.price - lot.price) * take * self.multiplier
            else:
                self.gross += (lot.price - fill.price) * take * self.multiplier
            if take == lot.remaining_qty:
                allocation = lot.remaining_fee
            else:
                allocation = quantize_places(
                    lot.remaining_fee * Decimal(take) / Decimal(lot.remaining_qty), 2
                )
            lot.remaining_fee -= allocation
            lot.remaining_qty -= take
            self.fees += allocation
            remaining -= take
            if lot.remaining_qty == 0:
                self.lots.popleft()
        fee = quantize_places(fee, 2)
        self.fees += fee
        self.fills.append(_fill_dict(fill, "CLOSE", quantity, fee))
        self.exit_qty += quantity
        self.exit_notional += fill.price * quantity
        self.exit_time = fill.time


def _finalize_trade(cycle: _Cycle) -> dict:
    entry_price = quantize_places(
        cycle.entry_notional / Decimal(cycle.entry_qty), 4
    )
    exit_price = quantize_places(cycle.exit_notional / Decimal(cycle.exit_qty), 4)
    fees = quantize_places(cycle.fees, 2)
    pnl = quantize_places(cycle.gross - fees, 2)
    flags = set(cycle.flags)

    stop = cycle.stop_price
    r_value: Decimal | None = None
    if stop is not None:
        if cycle.side == "LONG":
            risk = entry_price - stop
        else:
            risk = stop - entry_price
        if risk <= 0:
            flags.add(FLAG_STOP_INVALID)
        else:
            if cycle.side == "LONG":
                r_value = quantize_places((exit_price - entry_price) / risk, 4)
            else:
                r_value = quantize_places((entry_price - exit_price) / risk, 4)

    if cycle.recorded_r is not None:
        if r_value is None:
            flags.add(FLAG_R_UNVERIFIABLE)
        elif abs(cycle.recorded_r - r_value) > D4:
            flags.add(FLAG_R_MISMATCH)
    if cycle.recorded_pnl is not None:
        if abs(cycle.recorded_pnl - pnl) > PNL_TOLERANCE:
            flags.add(FLAG_PNL_MISMATCH)

    return {
        "trade_id": cycle.trade_id,  # raw id; finalised after sorting
        "symbol": cycle.symbol,
        "root": cycle.root,
        "side": cycle.side,
        "entry_time": cycle.entry_time,
        "exit_time": cycle.exit_time,
        "entry_price": decimal_to_float(entry_price),
        "exit_price": decimal_to_float(exit_price),
        "quantity": cycle.entry_qty,
        "stop_price": decimal_to_float(stop) if stop is not None else None,
        "fees": decimal_to_float(fees),
        "pnl_usd": decimal_to_float(pnl),
        "r_multiple": decimal_to_float(r_value) if r_value is not None else None,
        "fills": cycle.fills,
        "flags": sorted(flags),
    }


def _open_position_dict(cycle: _Cycle) -> dict:
    quantity = cycle.position_qty()
    notional = sum(
        (lot.price * lot.remaining_qty for lot in cycle.lots), Decimal("0")
    )
    entry_price = quantize_places(notional / Decimal(quantity), 4)
    remaining_fee = sum((lot.remaining_fee for lot in cycle.lots), Decimal("0"))
    fees = quantize_places(remaining_fee, 2)
    realized = quantize_places(cycle.gross - cycle.fees, 2)
    return {
        "symbol": cycle.symbol,
        "root": cycle.root,
        "side": cycle.side,
        "entry_time": cycle.entry_time,
        "entry_price": decimal_to_float(entry_price),
        "quantity": quantity,
        "stop_price": (
            decimal_to_float(cycle.stop_price)
            if cycle.stop_price is not None
            else None
        ),
        "fees": decimal_to_float(fees),
        "realized_pnl_usd": decimal_to_float(realized),
        "fills": cycle.fills,
        "flags": sorted(cycle.flags),
    }


def match_fills(fills: list[Fill]) -> tuple[list[dict], list[dict]]:
    """Match fills into finished trades and leftover open positions."""
    ordered = sorted(
        fills, key=lambda f: (f.time, f.order_phase, f.source_row, f.seq)
    )
    active: dict[str, _Cycle] = {}
    completed: list[tuple[dict, int]] = []
    next_seq = 0

    for fill in ordered:
        cycle = active.get(fill.symbol)
        if fill.action == "OPEN":
            if cycle is None:
                next_seq += 1
                cycle = _Cycle(fill.symbol, fill.root, fill.side, next_seq)
                cycle.add_entry(fill, fill.quantity, fill.fee)
                active[fill.symbol] = cycle
            elif cycle.side == fill.side:
                cycle.add_entry(fill, fill.quantity, fill.fee)
            else:
                # Reversal (REQ §4.1.5): an opposite OPEN closes FIFO against
                # the existing side.  Only q > Q opens a new opposite cycle
                # for the remainder; q <= Q is a reduction only (open_qty = 0,
                # the fill is entirely a CLOSE of the old cycle).
                position_qty = cycle.position_qty()
                if fill.quantity <= position_qty:
                    close_qty = fill.quantity
                    open_qty = 0
                else:
                    close_qty = position_qty
                    open_qty = fill.quantity - position_qty
                if open_qty == 0:
                    close_fee = fill.fee
                    open_fee = Decimal("0")
                else:
                    close_fee = quantize_places(
                        fill.fee * Decimal(close_qty) / Decimal(fill.quantity), 2
                    )
                    open_fee = fill.fee - close_fee
                cycle.add_exit(fill, close_qty, close_fee)
                if cycle.position_qty() == 0:
                    completed.append((_finalize_trade(cycle), cycle.seq))
                    del active[fill.symbol]
                if open_qty > 0:
                    next_seq += 1
                    new_cycle = _Cycle(fill.symbol, fill.root, fill.side, next_seq)
                    new_cycle.add_entry(fill, open_qty, open_fee)
                    active[fill.symbol] = new_cycle
        else:  # CLOSE
            if cycle is None or cycle.position_qty() == 0:
                raise LedgerError(
                    "unmatched_exit",
                    f"CLOSE fill for {fill.symbol} has no open position",
                    row=fill.source_row,
                    field="action",
                )
            position_qty = cycle.position_qty()
            if fill.quantity > position_qty:
                raise LedgerError(
                    "over_close",
                    f"CLOSE quantity {fill.quantity} exceeds open position "
                    f"quantity {position_qty} for {fill.symbol}",
                    row=fill.source_row,
                    field="quantity",
                )
            cycle.add_exit(fill, fill.quantity, fill.fee)
            if cycle.position_qty() == 0:
                completed.append((_finalize_trade(cycle), cycle.seq))
                del active[fill.symbol]

    # Assign trade ids in deterministic cycle order (entry_time, exit_time,
    # symbol, side, creation sequence), then sort by the frozen final key
    # (entry_time, exit_time, symbol, side, trade_id).
    completed.sort(
        key=lambda item: (
            item[0]["entry_time"],
            item[0]["exit_time"],
            item[0]["symbol"],
            item[0]["side"],
            item[1],
        )
    )
    id_counts: dict[str, int] = {}
    auto_counter = 0
    for trade, _seq in completed:
        raw_id = trade["trade_id"]
        if raw_id:
            id_counts[raw_id] = id_counts.get(raw_id, 0) + 1
            occurrence = id_counts[raw_id]
            trade["trade_id"] = raw_id if occurrence == 1 else f"{raw_id}#{occurrence}"
        else:
            auto_counter += 1
            trade["trade_id"] = f"AUTO-{auto_counter:06d}"
    completed.sort(
        key=lambda item: (
            item[0]["entry_time"],
            item[0]["exit_time"],
            item[0]["symbol"],
            item[0]["side"],
            item[0]["trade_id"],
        )
    )
    trades: list[dict] = [trade for trade, _seq in completed]

    open_positions = [
        _open_position_dict(cycle)
        for cycle in active.values()
        if cycle.position_qty() > 0
    ]
    open_positions.sort(
        key=lambda item: (item["entry_time"], item["symbol"], item["side"])
    )
    return trades, open_positions
