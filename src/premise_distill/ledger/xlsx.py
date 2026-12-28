"""Minimal standard-library XLSX reader (REQ-20261229-05 §4.1.9 route i).

Only ``zipfile`` and ``xml.etree.ElementTree`` from the standard library are
used.  The reader supports a single-sheet workbook (``> 1`` sheets raises
``unsupported_xlsx``), shared strings, inline strings, numeric cells, booleans,
plain string cells and date serials (1900 and 1904 systems) identified by the
cell style.

``read_xlsx_table(data)`` returns the non-empty rows of the first worksheet as
``(row_number, values)`` pairs where ``row_number`` is the 1-based worksheet
row number and ``values`` is a list of cell text (missing cells are ``""``).
"""

from __future__ import annotations

import io
import posixpath
import re
import zipfile
import zlib
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import xml.etree.ElementTree as ET

from premise_distill.ledger.errors import LedgerError

BUILTIN_DATE_FMT_IDS = frozenset(
    {14, 15, 16, 17, 18, 19, 20, 21, 22, 45, 46, 47}
)

_QUOTED_TEXT_RE = re.compile(r'"[^"]*"')
_CELL_REF_RE = re.compile(r"^([A-Za-z]+)(\d+)?$")

_DEFAULT_SHEET_PATH = "xl/worksheets/sheet1.xml"
_WORKBOOK_PATH = "xl/workbook.xml"
_WORKBOOK_RELS_PATH = "xl/_rels/workbook.xml.rels"
_STYLES_PATH = "xl/styles.xml"
_SHARED_STRINGS_PATH = "xl/sharedStrings.xml"


def _local(tag: str) -> str:
    """Return the local name of a possibly namespace-qualified XML tag."""
    if "}" in tag:
        return tag.rsplit("}", 1)[1]
    return tag


def _iter_local(root: ET.Element, name: str):
    for element in root.iter():
        if _local(element.tag) == name:
            yield element


def _parse_xml(raw: bytes, label: str) -> ET.Element:
    try:
        return ET.fromstring(raw)
    except (ET.ParseError, ValueError, UnicodeError) as exc:
        raise LedgerError("bad_xlsx", f"invalid XML in {label}: {exc}") from None


class _Styles:
    """Date-format look-up based on ``xl/styles.xml``."""

    def __init__(self, xf_num_fmt_ids: list[int], num_fmts: dict[int, str]) -> None:
        self._xf_num_fmt_ids = xf_num_fmt_ids
        self._num_fmts = num_fmts

    def is_date_style(self, style_index_raw: str | None) -> bool:
        if style_index_raw is None:
            return False
        try:
            index = int(style_index_raw.strip())
        except (TypeError, ValueError):
            return False
        if index < 0 or index >= len(self._xf_num_fmt_ids):
            return False
        fmt_id = self._xf_num_fmt_ids[index]
        if fmt_id in BUILTIN_DATE_FMT_IDS:
            return True
        code = self._num_fmts.get(fmt_id)
        if code is None:
            return False
        stripped = _QUOTED_TEXT_RE.sub("", code)
        return ("y" in stripped) or ("d" in stripped) or ("h" in stripped)


def _load_styles(raw: bytes) -> _Styles:
    root = _parse_xml(raw, _STYLES_PATH)
    num_fmts: dict[int, str] = {}
    for element in _iter_local(root, "numFmt"):
        fmt_id_raw = element.attrib.get("numFmtId")
        code = element.attrib.get("formatCode")
        if fmt_id_raw is None or code is None:
            continue
        try:
            num_fmts[int(fmt_id_raw)] = code
        except ValueError:
            continue
    xf_ids: list[int] = []
    cell_xfs = next(
        (el for el in root.iter() if _local(el.tag) == "cellXfs"), None
    )
    if cell_xfs is not None:
        for child in list(cell_xfs):
            if _local(child.tag) != "xf":
                continue
            raw_id = child.attrib.get("numFmtId", "0")
            try:
                xf_ids.append(int(raw_id))
            except ValueError:
                xf_ids.append(0)
    return _Styles(xf_ids, num_fmts)


def _serial_to_iso(serial_text: str, *, date1904: bool) -> str:
    try:
        serial = Decimal(serial_text.strip())
    except (InvalidOperation, ValueError):
        raise LedgerError(
            "bad_xlsx", f"invalid date serial value {serial_text!r}"
        ) from None
    if not serial.is_finite():
        raise LedgerError("bad_xlsx", f"invalid date serial value {serial_text!r}")
    try:
        total_seconds = (serial * Decimal(86400)).quantize(
            Decimal("1"), rounding=ROUND_HALF_UP
        )
        base = datetime(1904, 1, 1) if date1904 else datetime(1899, 12, 30)
        moment = base + timedelta(seconds=int(total_seconds))
    except (InvalidOperation, OverflowError, ValueError):
        raise LedgerError(
            "bad_xlsx", f"date serial value out of range {serial_text!r}"
        ) from None
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def _column_index(ref: str) -> int | None:
    match = _CELL_REF_RE.match(ref.strip())
    if not match:
        return None
    index = 0
    for char in match.group(1).upper():
        index = index * 26 + (ord(char) - 64)
    return index - 1


def _child_text(cell: ET.Element, local_name: str) -> str | None:
    for child in list(cell):
        if _local(child.tag) == local_name:
            return child.text or ""
    return None


def _all_t_text(element: ET.Element) -> str:
    return "".join(
        (descendant.text or "")
        for descendant in element.iter()
        if _local(descendant.tag) == "t"
    )


def _cell_text(
    cell: ET.Element,
    *,
    styles: _Styles | None,
    shared_strings: list[str] | None,
    date1904: bool,
) -> str:
    cell_type = cell.attrib.get("t")

    if cell_type in (None, "n"):
        value = _child_text(cell, "v")
        if value is None or value.strip() == "":
            return ""
        if styles is not None and styles.is_date_style(cell.attrib.get("s")):
            return _serial_to_iso(value, date1904=date1904)
        return value

    if cell_type == "s":
        value = _child_text(cell, "v")
        if value is None:
            raise LedgerError("bad_xlsx", "shared-string cell is missing <v>")
        try:
            index = int(value.strip())
        except ValueError:
            raise LedgerError(
                "bad_xlsx", f"invalid sharedStrings index {value!r}"
            ) from None
        if shared_strings is None:
            raise LedgerError(
                "bad_xlsx",
                "cell references sharedStrings but xl/sharedStrings.xml is missing",
            )
        if index < 0 or index >= len(shared_strings):
            raise LedgerError(
                "bad_xlsx", f"sharedStrings index {index} out of range"
            )
        return shared_strings[index]

    if cell_type == "inlineStr":
        inline = next(
            (child for child in list(cell) if _local(child.tag) == "is"), None
        )
        if inline is None:
            return ""
        return _all_t_text(inline)

    if cell_type == "str":
        value = _child_text(cell, "v")
        return value if value is not None else ""

    if cell_type == "b":
        value = _child_text(cell, "v")
        if value is None:
            raise LedgerError("bad_xlsx", "boolean cell is missing <v>")
        stripped = value.strip()
        if stripped == "1":
            return "TRUE"
        if stripped == "0":
            return "FALSE"
        raise LedgerError("bad_xlsx", f"invalid boolean cell value {value!r}")

    raise LedgerError("bad_xlsx", f"unsupported cell type {cell_type!r}")


def _load_shared_strings(raw: bytes) -> list[str]:
    root = _parse_xml(raw, _SHARED_STRINGS_PATH)
    return [_all_t_text(si) for si in _iter_local(root, "si")]


def _resolve_sheet_path(
    rels_raw: bytes | None, relationship_id: str | None
) -> str:
    if rels_raw is not None and relationship_id:
        root = _parse_xml(rels_raw, _WORKBOOK_RELS_PATH)
        for rel in _iter_local(root, "Relationship"):
            if rel.attrib.get("Id") != relationship_id:
                continue
            target = rel.attrib.get("Target")
            if not target:
                break
            if target.startswith("/"):
                return target.lstrip("/")
            return posixpath.normpath(posixpath.join("xl", target))
    return _DEFAULT_SHEET_PATH


def read_xlsx_table(data: bytes) -> list[tuple[int, list[str]]]:
    """Read the non-empty rows of the single worksheet in an XLSX payload."""
    try:
        archive = zipfile.ZipFile(io.BytesIO(data))
    except (zipfile.BadZipFile, OSError, ValueError, EOFError) as exc:
        raise LedgerError("bad_xlsx", f"invalid XLSX zip container: {exc}") from None

    with archive:
        try:
            names = set(archive.namelist())
        except (OSError, zipfile.BadZipFile, ValueError) as exc:
            raise LedgerError("bad_xlsx", f"cannot list XLSX members: {exc}") from None

        def read_member(name: str) -> bytes:
            try:
                return archive.read(name)
            except (
                KeyError,
                zipfile.BadZipFile,
                OSError,
                RuntimeError,
                ValueError,
                zlib.error,
            ) as exc:
                raise LedgerError(
                    "bad_xlsx", f"cannot read XLSX member {name!r}: {exc}"
                ) from None

        if _WORKBOOK_PATH not in names:
            raise LedgerError("bad_xlsx", "XLSX workbook is missing xl/workbook.xml")
        workbook_root = _parse_xml(read_member(_WORKBOOK_PATH), _WORKBOOK_PATH)

        sheets_container = next(
            (el for el in workbook_root.iter() if _local(el.tag) == "sheets"), None
        )
        sheet_elements: list[ET.Element] = []
        if sheets_container is not None:
            sheet_elements = [
                child for child in list(sheets_container) if _local(child.tag) == "sheet"
            ]
        if len(sheet_elements) == 0:
            raise LedgerError("bad_xlsx", "XLSX workbook contains no worksheet entries")
        if len(sheet_elements) > 1:
            raise LedgerError(
                "unsupported_xlsx",
                f"XLSX workbook has {len(sheet_elements)} worksheets; only a single sheet is supported",
            )

        first_sheet = sheet_elements[0]
        relationship_id = None
        for key, value in first_sheet.attrib.items():
            if _local(key) == "id":
                relationship_id = value
                break

        rels_raw = read_member(_WORKBOOK_RELS_PATH) if _WORKBOOK_RELS_PATH in names else None
        sheet_path = _resolve_sheet_path(rels_raw, relationship_id)
        if sheet_path not in names:
            raise LedgerError(
                "bad_xlsx", f"XLSX worksheet file {sheet_path!r} is missing"
            )

        date1904 = False
        workbook_pr = next(
            (el for el in workbook_root.iter() if _local(el.tag) == "workbookPr"),
            None,
        )
        if workbook_pr is not None and workbook_pr.attrib.get("date1904") == "1":
            date1904 = True

        styles = _load_styles(read_member(_STYLES_PATH)) if _STYLES_PATH in names else None
        shared_strings = (
            _load_shared_strings(read_member(_SHARED_STRINGS_PATH))
            if _SHARED_STRINGS_PATH in names
            else None
        )

        sheet_root = _parse_xml(read_member(sheet_path), sheet_path)

    rows: list[tuple[int, list[str]]] = []
    last_row = 0
    for row_element in sheet_root.iter():
        if _local(row_element.tag) != "row":
            continue
        row_attr = row_element.attrib.get("r")
        if row_attr is not None:
            try:
                row_number = int(row_attr.strip())
            except ValueError:
                raise LedgerError(
                    "bad_xlsx", f"invalid worksheet row number {row_attr!r}"
                ) from None
            if row_number < 1:
                raise LedgerError(
                    "bad_xlsx", f"invalid worksheet row number {row_attr!r}"
                )
        else:
            row_number = last_row + 1
        last_row = row_number

        cells: dict[int, str] = {}
        column_cursor = -1
        for cell_element in list(row_element):
            if _local(cell_element.tag) != "c":
                continue
            ref = cell_element.attrib.get("r")
            if ref:
                column = _column_index(ref)
                if column is None:
                    raise LedgerError(
                        "bad_xlsx", f"invalid cell reference {ref!r}"
                    )
            else:
                column = column_cursor + 1
            column_cursor = column
            cells[column] = _cell_text(
                cell_element,
                styles=styles,
                shared_strings=shared_strings,
                date1904=date1904,
            )

        if not cells:
            continue
        width = max(cells) + 1
        values = [cells.get(index, "") for index in range(width)]
        if all(value.strip() == "" for value in values):
            continue
        rows.append((row_number, values))

    return rows
