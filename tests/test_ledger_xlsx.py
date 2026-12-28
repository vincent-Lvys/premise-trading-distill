"""XLSX reader tests (Iteration 5).

Exercises the standard-library XLSX reader through ``parse_ledger``: fixture
equivalence with CSV, ``sharedStrings``, ``inlineStr``, numeric cells, 日期序列
(1900 与 1904 date systems, built-in date styles and custom numFmt codes),
multiple worksheets, and corrupt workbooks.  All workbooks are synthetic files
built in ``tmp_path`` with :mod:`zipfile`; no second-party package and no
corpus directory is used.
"""

from __future__ import annotations

import datetime
import sys
import zipfile
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from premise_distill.ledger import LedgerError, parse_ledger  # noqa: E402

SYNTHETIC_DIR = REPO_ROOT / "tests" / "fixtures" / "synthetic"
FILL_XLSX = SYNTHETIC_DIR / "ledger_fill_level.xlsx"
FILL_CSV = SYNTHETIC_DIR / "ledger_fill_level.csv"

XML = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'

CONTENT_TYPES = XML + (
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
    '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
    '<Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>'
    '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
    "</Types>"
)

ROOT_RELS = XML + (
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
    "</Relationships>"
)

DEFAULT_STYLES = XML + (
    '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
    '<cellXfs count="2">'
    '<xf numFmtId="0" fontId="0" fillId="0" borderId="0"/>'
    '<xf numFmtId="14" fontId="0" fillId="0" borderId="0" applyNumberFormat="1"/>'
    "</cellXfs></styleSheet>"
)


def _esc(value) -> str:
    return str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _workbook_xml(n_sheets: int = 1, date1904: bool = False) -> str:
    sheets = "".join(
        f'<sheet name="S{i}" sheetId="{i}" r:id="rId{1 if i == 1 else 3 + i}"/>'
        for i in range(1, n_sheets + 1)
    )
    workbook_pr = '<workbookPr date1904="1"/>' if date1904 else "<workbookPr/>"
    return XML + (
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f"{workbook_pr}<sheets>{sheets}</sheets></workbook>"
    )


def _workbook_rels_xml(n_sheets: int = 1) -> str:
    relationships = [
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>',
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.xml"/>',
        '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>',
    ]
    for index in range(2, n_sheets + 1):
        relationships.append(
            f'<Relationship Id="rId{3 + index}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{index}.xml"/>'
        )
    return XML + (
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + "".join(relationships)
        + "</Relationships>"
    )


def _shared_strings_xml(items: list[str]) -> str:
    body = "".join(f"<si><t>{_esc(item)}</t></si>" for item in items)
    return XML + (
        '<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        f'count="{len(items)}" uniqueCount="{len(items)}">{body}</sst>'
    )


def _sheet_xml(rows_xml: list[str]) -> str:
    return XML + (
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        "<sheetData>" + "".join(rows_xml) + "</sheetData></worksheet>"
    )


def _row(number: int, cells: list[str]) -> str:
    return f'<row r="{number}">' + "".join(cells) + "</row>"


def _c_shared(ref: str, index: int) -> str:
    return f'<c r="{ref}" t="s"><v>{index}</v></c>'


def _c_inline(ref: str, value) -> str:
    return f'<c r="{ref}" t="inlineStr"><is><t>{_esc(value)}</t></is></c>'


def _c_number(ref: str, value, style: int | None = None) -> str:
    style_attr = f' s="{style}"' if style is not None else ""
    return f'<c r="{ref}"{style_attr}><v>{_esc(value)}</v></c>'


def _c_number_explicit(ref: str, value, style: int | None = None) -> str:
    style_attr = f' s="{style}"' if style is not None else ""
    return f'<c r="{ref}" t="n"{style_attr}><v>{_esc(value)}</v></c>'


def _c_bool(ref: str, value: str) -> str:
    return f'<c r="{ref}" t="b"><v>{value}</v></c>'


def _c_string(ref: str, value) -> str:
    return f'<c r="{ref}" t="str"><v>{_esc(value)}</v></c>'


def _write_xlsx(
    path: Path,
    *,
    shared: list[str] | None = None,
    rows: list[str] | None = None,
    n_sheets: int = 1,
    styles: str | None = DEFAULT_STYLES,
    date1904: bool = False,
    include_workbook: bool = True,
    include_workbook_rels: bool = True,
    include_content_types: bool = True,
) -> Path:
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        if include_content_types:
            archive.writestr("[Content_Types].xml", CONTENT_TYPES)
        archive.writestr("_rels/.rels", ROOT_RELS)
        if include_workbook:
            archive.writestr("xl/workbook.xml", _workbook_xml(n_sheets, date1904))
        if include_workbook_rels:
            archive.writestr("xl/_rels/workbook.xml.rels", _workbook_rels_xml(n_sheets))
        if styles is not None:
            archive.writestr("xl/styles.xml", styles)
        if shared is not None:
            archive.writestr("xl/sharedStrings.xml", _shared_strings_xml(shared))
        if rows is not None:
            archive.writestr("xl/worksheets/sheet1.xml", _sheet_xml(rows))
        for index in range(2, n_sheets + 1):
            archive.writestr(f"xl/worksheets/sheet{index}.xml", _sheet_xml([]))
    return path


def _serial(moment: datetime.datetime, *, date1904: bool = False) -> str:
    base = datetime.datetime(1904, 1, 1) if date1904 else datetime.datetime(1899, 12, 30)
    return f"{(moment - base).total_seconds() / 86400.0:.10f}"


def _error(path: Path) -> LedgerError:
    with pytest.raises(LedgerError) as excinfo:
        parse_ledger(path)
    return excinfo.value


# ---------------------------------------------------------------------------
# Fixture equivalence
# ---------------------------------------------------------------------------


def test_fixture_xlsx_matches_csv_except_source_format():
    xlsx_doc = parse_ledger(FILL_XLSX)
    csv_doc = parse_ledger(FILL_CSV)
    assert xlsx_doc["source_format"] == "xlsx"
    assert csv_doc["source_format"] == "csv"
    xlsx_cmp = dict(xlsx_doc)
    csv_cmp = dict(csv_doc)
    xlsx_cmp.pop("source_format")
    csv_cmp.pop("source_format")
    assert xlsx_cmp == csv_cmp
    assert xlsx_doc["mode"] == "fill"
    assert len(xlsx_doc["trades"]) == 5
    assert xlsx_doc["duplicates_removed"] == 1


# ---------------------------------------------------------------------------
# Cell types and dates
# ---------------------------------------------------------------------------


def test_shared_strings_numeric_and_date_style_1900(tmp_path):
    """sharedStrings + 数值 + cellXfs numFmtId=14 的 1900 日期序列。"""
    shared = [
        "fill_id",
        "symbol",
        "side",
        "action",
        "time",
        "price",
        "quantity",
        "stop_price",
        "X1",
        "NQZ30",
        "LONG",
        "OPEN",
        "X2",
        "CLOSE",
    ]
    entry = datetime.datetime(2030, 4, 1, 14, 0, 0)
    exit_ = datetime.datetime(2030, 4, 1, 14, 30, 0)
    rows = [
        _row(1, [_c_shared(f"{chr(65 + i)}1", i) for i in range(8)]),
        _row(
            2,
            [
                _c_shared("A2", 8),
                _c_shared("B2", 9),
                _c_shared("C2", 10),
                _c_shared("D2", 11),
                _c_number("E2", _serial(entry), 1),
                _c_number("F2", "21000"),
                _c_number("G2", "1"),
                _c_number("H2", "20990"),
            ],
        ),
        _row(
            3,
            [
                _c_shared("A3", 12),
                _c_shared("B3", 9),
                _c_shared("C3", 10),
                _c_shared("D3", 13),
                _c_number("E3", _serial(exit_), 1),
                _c_number("F3", "21020"),
                _c_number("G3", "1"),
            ],
        ),
    ]
    path = _write_xlsx(tmp_path / "probe_shared.xlsx", shared=shared, rows=rows)
    doc = parse_ledger(path)
    assert doc["source_format"] == "xlsx"
    assert doc["mode"] == "fill"
    trades = doc["trades"]
    assert len(trades) == 1
    trade = trades[0]
    assert trade["entry_time"] == "2030-04-01T14:00:00Z"
    assert trade["exit_time"] == "2030-04-01T14:30:00Z"
    assert trade["pnl_usd"] == 400.0
    assert trade["r_multiple"] == 2.0
    assert trade["fills"][0]["source_row"] == 2
    assert trade["fills"][1]["source_row"] == 3


def test_inline_str_trade_mode(tmp_path):
    """inlineStr 探针：全部单元格为 inlineStr，trade 模式 1 笔 pnl=400。"""
    header = [
        "trade_id",
        "symbol",
        "side",
        "entry_time",
        "entry_price",
        "exit_time",
        "exit_price",
        "quantity",
        "stop_price",
    ]
    values = [
        "I1",
        "NQZ30",
        "LONG",
        "2030-04-02T14:00:00Z",
        "21000",
        "2030-04-02T14:30:00Z",
        "21020",
        "1",
        "20990",
    ]
    rows = [
        _row(1, [_c_inline(f"{chr(65 + i)}1", value) for i, value in enumerate(header)]),
        _row(2, [_c_inline(f"{chr(65 + i)}2", value) for i, value in enumerate(values)]),
    ]
    path = _write_xlsx(tmp_path / "probe_inline.xlsx", rows=rows)
    doc = parse_ledger(path)
    trades = doc["trades"]
    assert len(trades) == 1
    assert trades[0]["pnl_usd"] == 400.0
    assert trades[0]["r_multiple"] == 2.0
    assert trades[0]["trade_id"] == "I1"


def test_custom_date_format_and_quoted_text_style(tmp_path):
    """自定义 numFmt 的 y/d/h 判定；双引号文本（0.00"days"）不算日期格式。"""
    styles = XML + (
        '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<numFmts count="2">'
        '<numFmt numFmtId="164" formatCode="yyyy-mm-dd hh:mm:ss"/>'
        '<numFmt numFmtId="165" formatCode="0.00&quot;days&quot;"/>'
        "</numFmts>"
        '<cellXfs count="3">'
        '<xf numFmtId="0" fontId="0" fillId="0" borderId="0"/>'
        '<xf numFmtId="164" fontId="0" fillId="0" borderId="0" applyNumberFormat="1"/>'
        '<xf numFmtId="165" fontId="0" fillId="0" borderId="0" applyNumberFormat="1"/>'
        "</cellXfs></styleSheet>"
    )
    shared = [
        "fill_id",
        "symbol",
        "side",
        "action",
        "time",
        "price",
        "quantity",
        "stop_price",
        "C1",
        "NQZ30",
        "LONG",
        "OPEN",
        "C2",
        "CLOSE",
    ]
    entry = datetime.datetime(2030, 4, 3, 14, 0, 0)
    exit_ = datetime.datetime(2030, 4, 3, 14, 30, 0)
    rows = [
        _row(1, [_c_shared(f"{chr(65 + i)}1", i) for i in range(8)]),
        _row(
            2,
            [
                _c_shared("A2", 8),
                _c_shared("B2", 9),
                _c_shared("C2", 10),
                _c_shared("D2", 11),
                _c_number("E2", _serial(entry), 1),
                _c_number("F2", "21000", 2),
                _c_number("G2", "1", 2),
                _c_number("H2", "20990", 2),
            ],
        ),
        _row(
            3,
            [
                _c_shared("A3", 12),
                _c_shared("B3", 9),
                _c_shared("C3", 10),
                _c_shared("D3", 13),
                _c_number("E3", _serial(exit_), 1),
                _c_number("F3", "21020", 2),
                _c_number("G3", "1", 2),
            ],
        ),
    ]
    path = _write_xlsx(
        tmp_path / "probe_custom_date.xlsx", shared=shared, rows=rows, styles=styles
    )
    trade = parse_ledger(path)["trades"][0]
    assert trade["entry_time"] == "2030-04-03T14:00:00Z"
    assert trade["exit_time"] == "2030-04-03T14:30:00Z"
    assert trade["entry_price"] == 21000.0
    assert trade["exit_price"] == 21020.0
    assert trade["pnl_usd"] == 400.0


def test_1904_date_system_and_serial_rounding_half_up(tmp_path):
    """1904 日期系统；日期序列换算按秒四舍五入（half-up）。"""
    shared = [
        "trade_id",
        "symbol",
        "side",
        "entry_time",
        "entry_price",
        "exit_time",
        "exit_price",
        "quantity",
        "stop_price",
        "D1904",
    ]
    entry = datetime.datetime(2030, 4, 4, 14, 0, 0)
    exit_ = datetime.datetime(2030, 4, 4, 14, 30, 0)
    base = datetime.datetime(1904, 1, 1)
    entry_serial = f"{((entry - base).total_seconds() + 0.6) / 86400.0:.10f}"
    exit_serial = f"{((exit_ - base).total_seconds() + 0.4) / 86400.0:.10f}"
    rows = [
        _row(1, [_c_shared(f"{chr(65 + i)}1", i) for i in range(9)]),
        _row(
            2,
            [
                _c_shared("A2", 9),
                _c_inline("B2", "NQZ30"),
                _c_inline("C2", "LONG"),
                _c_number("D2", entry_serial, 1),
                _c_number("E2", "21000"),
                _c_number("F2", exit_serial, 1),
                _c_number("G2", "21020"),
                _c_number("H2", "1"),
                _c_number("I2", "20990"),
            ],
        ),
    ]
    path = _write_xlsx(
        tmp_path / "probe_1904.xlsx", shared=shared, rows=rows, date1904=True
    )
    trade = parse_ledger(path)["trades"][0]
    assert trade["entry_time"] == "2030-04-04T14:00:01Z"
    assert trade["exit_time"] == "2030-04-04T14:30:00Z"
    assert trade["pnl_usd"] == 400.0
    assert trade["r_multiple"] == 2.0


def test_boolean_plain_string_and_explicit_numeric_cells(tmp_path):
    """t="b" → TRUE/FALSE（忽略列）；t="str" 原样；t="n" 数值。"""
    shared = [
        "trade_id",
        "symbol",
        "side",
        "entry_time",
        "entry_price",
        "exit_time",
        "exit_price",
        "quantity",
        "stop_price",
        "notes",
    ]
    rows = [
        _row(1, [_c_shared(f"{chr(65 + i)}1", i) for i in range(10)]),
        _row(
            2,
            [
                _c_string("A2", "STR-1"),
                _c_inline("B2", "NQZ30"),
                _c_inline("C2", "LONG"),
                _c_string("D2", "2030-04-05T14:00:00Z"),
                _c_number_explicit("E2", "21000"),
                _c_string("F2", "2030-04-05T14:30:00Z"),
                _c_number_explicit("G2", "21020"),
                _c_number_explicit("H2", "1"),
                _c_number_explicit("I2", "20990"),
                _c_bool("J2", "1"),
            ],
        ),
        _row(
            3,
            [
                _c_string("A3", "STR-2"),
                _c_inline("B3", "ESZ30"),
                _c_inline("C3", "SHORT"),
                _c_string("D3", "2030-04-06T14:00:00Z"),
                _c_number_explicit("E3", "5000"),
                _c_string("F3", "2030-04-06T14:30:00Z"),
                _c_number_explicit("G3", "4990"),
                _c_number_explicit("H3", "1"),
                _c_number_explicit("I3", "5010"),
                _c_bool("J3", "0"),
            ],
        ),
    ]
    path = _write_xlsx(tmp_path / "probe_types.xlsx", shared=shared, rows=rows)
    trades = parse_ledger(path)["trades"]
    assert len(trades) == 2
    assert trades[0]["trade_id"] == "STR-1"
    assert trades[0]["pnl_usd"] == 400.0
    assert trades[1]["trade_id"] == "STR-2"
    assert trades[1]["pnl_usd"] == 500.0


def test_worksheet_row_numbers_and_blank_rows_are_preserved(tmp_path):
    header = [
        "fill_id",
        "symbol",
        "side",
        "action",
        "time",
        "price",
        "quantity",
        "stop_price",
    ]
    rows = [
        _row(3, [_c_inline(f"{chr(65 + i)}3", value) for i, value in enumerate(header)]),
        _row(4, [_c_inline("A4", "")]),
        _row(
            5,
            [
                _c_inline("A5", "R5-OPEN"),
                _c_inline("B5", "NQZ30"),
                _c_inline("C5", "LONG"),
                _c_inline("D5", "OPEN"),
                _c_inline("E5", "2030-04-07T14:00:00Z"),
                _c_number("F5", "21000"),
                _c_number("G5", "1"),
                _c_number("H5", "20990"),
            ],
        ),
        _row(
            7,
            [
                _c_inline("A7", "R7-CLOSE"),
                _c_inline("B7", "NQZ30"),
                _c_inline("C7", "LONG"),
                _c_inline("D7", "CLOSE"),
                _c_inline("E7", "2030-04-07T14:10:00Z"),
                _c_number("F7", "21010"),
                _c_number("G7", "1"),
            ],
        ),
    ]
    path = _write_xlsx(tmp_path / "probe_rows.xlsx", rows=rows)
    doc = parse_ledger(path)
    assert doc["rows_total"] == 2
    fills = doc["trades"][0]["fills"]
    assert [fill["source_row"] for fill in fills] == [5, 7]


# ---------------------------------------------------------------------------
# Rejections
# ---------------------------------------------------------------------------


def test_multiple_worksheets_raise_unsupported_xlsx(tmp_path):
    path = _write_xlsx(
        tmp_path / "two_sheets.xlsx",
        shared=["a"],
        rows=[_row(1, [_c_shared("A1", 0)])],
        n_sheets=2,
    )
    error = _error(path)
    assert error.code == "unsupported_xlsx"


def test_corrupt_zip_raises_bad_xlsx(tmp_path):
    path = tmp_path / "corrupt.xlsx"
    path.write_bytes(b"not a zip workbook")
    error = _error(path)
    assert error.code == "bad_xlsx"
    assert "bad_xlsx" in str(error)


def test_missing_workbook_or_sheet_raises_bad_xlsx(tmp_path):
    no_workbook = _write_xlsx(
        tmp_path / "no_workbook.xlsx",
        rows=[_row(1, [_c_inline("A1", "x")])],
        include_workbook=False,
    )
    assert _error(no_workbook).code == "bad_xlsx"

    no_sheet = _write_xlsx(tmp_path / "no_sheet.xlsx", rows=None)
    assert _error(no_sheet).code == "bad_xlsx"

    empty_sheets = tmp_path / "zero_sheets.xlsx"
    with zipfile.ZipFile(empty_sheets, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", CONTENT_TYPES)
        archive.writestr("_rels/.rels", ROOT_RELS)
        archive.writestr(
            "xl/workbook.xml",
            XML
            + '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            "<sheets/></workbook>",
        )
    assert _error(empty_sheets).code == "bad_xlsx"

    bad_xml = tmp_path / "bad_xml.xlsx"
    with zipfile.ZipFile(bad_xml, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("xl/workbook.xml", "<workbook><sheets>")
    assert _error(bad_xml).code == "bad_xlsx"


def test_missing_or_out_of_range_shared_strings_raise_bad_xlsx(tmp_path):
    header = ["fill_id", "symbol", "side", "action", "time", "price", "quantity"]
    row_cells = [
        _c_inline("A2", "S1"),
        _c_inline("B2", "NQZ30"),
        _c_inline("C2", "LONG"),
        _c_inline("D2", "OPEN"),
        _c_inline("E2", "2030-04-08T14:00:00Z"),
        _c_inline("F2", "21000"),
        _c_inline("G2", "1"),
    ]
    header_cells = [_c_inline(f"{chr(65 + i)}1", value) for i, value in enumerate(header)]
    # A shared-string cell without sharedStrings.xml.
    rows_missing = [
        _row(1, [_c_inline(f"{chr(65 + i)}1", value) for i, value in enumerate(header)]),
        _row(2, [_c_shared("A2", 0)] + row_cells[1:]),
    ]
    path_missing = _write_xlsx(tmp_path / "no_shared.xlsx", rows=rows_missing)
    assert _error(path_missing).code == "bad_xlsx"

    # A shared-string index beyond the table.
    rows_range = [
        _row(1, header_cells),
        _row(2, [_c_shared("A2", 99)] + row_cells[1:]),
    ]
    path_range = _write_xlsx(
        tmp_path / "bad_index.xlsx", shared=["only"], rows=rows_range
    )
    assert _error(path_range).code == "bad_xlsx"


def test_invalid_boolean_and_unknown_cell_type_raise_bad_xlsx(tmp_path):
    header_cells = [
        _c_inline("A1", "fill_id"),
        _c_inline("B1", "symbol"),
        _c_inline("C1", "side"),
        _c_inline("D1", "action"),
        _c_inline("E1", "time"),
        _c_inline("F1", "price"),
        _c_inline("G1", "quantity"),
        _c_inline("H1", "notes"),
    ]
    data_cells = [
        _c_inline("A2", "B1"),
        _c_inline("B2", "NQZ30"),
        _c_inline("C2", "LONG"),
        _c_inline("D2", "OPEN"),
        _c_inline("E2", "2030-04-09T14:00:00Z"),
        _c_inline("F2", "21000"),
        _c_inline("G2", "1"),
    ]
    rows_bad_bool = [
        _row(1, header_cells),
        _row(2, data_cells + [_c_bool("H2", "2")]),
    ]
    path_bool = _write_xlsx(tmp_path / "bad_bool.xlsx", rows=rows_bad_bool)
    assert _error(path_bool).code == "bad_xlsx"

    rows_bad_type = [
        _row(1, header_cells),
        _row(2, data_cells + ['<c r="H2" t="e"><v>#N/A</v></c>']),
    ]
    path_type = _write_xlsx(tmp_path / "bad_type.xlsx", rows=rows_bad_type)
    assert _error(path_type).code == "bad_xlsx"


def test_unsupported_extension_still_rejected_for_xlsx_bytes(tmp_path):
    """Even valid XLSX bytes are rejected when ``fmt="csv"`` or suffix is wrong."""
    path = _write_xlsx(
        tmp_path / "payload.dat",
        rows=[_row(1, [_c_inline("A1", "x")])],
    )
    assert _error(path).code == "unsupported_format"
    path2 = tmp_path / "really_empty.xlsx"
    path2.write_bytes(b"")
    assert _error(path2).code == "bad_xlsx"
