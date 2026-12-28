"""Read-only four-field citation validator for the canonical corpus layer.

A citation is a mapping with four string fields: ``source_id``, ``file``,
``locator`` and ``quote``.  :class:`CitationValidator` resolves ``source_id``
against the source manifest, opens the source file below the corpus root in
read-only mode and checks that ``quote`` is an exact substring (after removing
whitespace and zero-width characters) of the region selected by ``locator``.

The validator never writes files, never touches the network and never reads
``data/cleaned`` (the retrieval layer).  Only Python's standard library is
used.  The decision order and reason codes follow the frozen contract:

1. ``empty_field``
2. ``missing_source``
3. ``unknown_source``
4. ``bad_file``
5. ``file_source_mismatch``
6. ``source_file_missing``
7. ``bad_locator``
8. ``locator_mismatch`` (region cannot be located)
9. ``valid`` (reason code ``ok``)
10. ``locator_mismatch`` (quote is in the whole source but outside the region)
11. ``quote_from_other_source``
12. ``quote_altered``
13. ``quote_not_found``

Command line::

    python3 -m premise_distill.citations --cases evals/seed/citation_cases.json \
        --manifest knowledge/source_manifest.json --corpus "$XINSHEN_CORPUS_DIR" \
        [--out report.json]
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import sys
from pathlib import Path, PurePosixPath
from typing import Any

__all__ = ["CitationValidator", "normalize", "main"]

# ---------------------------------------------------------------------------
# Text normalization
# ---------------------------------------------------------------------------

_ZERO_WIDTH = "\u200b\u200c\u200d\ufeff"
_ZERO_WIDTH_TABLE = str.maketrans("", "", _ZERO_WIDTH)
_WS_RE = re.compile(r"\s+")

# Heading/section normalization: lowercase, keep only ASCII alphanumerics and
# CJK unified ideographs.
_HEADING_STRIP_RE = re.compile(r"[^A-Za-z0-9\u3400-\u4dbf\u4e00-\u9fff]+")

# Sentence split for the quote_altered similarity check.
_SENTENCE_SPLIT_RE = re.compile(r"[。！？!?；;\n]+")
ALTERED_RATIO = 0.70
ALTERED_MIN_SENTENCE = 4


def normalize(value: Any) -> str:
    """Remove zero-width characters, then remove all whitespace."""
    if value is None:
        return ""
    return _WS_RE.sub("", str(value).translate(_ZERO_WIDTH_TABLE))


def _heading_norm(value: Any) -> str:
    """Normalize a heading/section label for title matching."""
    if value is None:
        return ""
    return _HEADING_STRIP_RE.sub("", str(value).lower())


# ---------------------------------------------------------------------------
# Locator syntax (frozen)
# ---------------------------------------------------------------------------

_DASH = "[\u2013-]"
_TIME = r"(\d{2}:\d{2}:\d{2})"

_VIDEO_LOCATOR_RE = re.compile(
    r"^\[" + _TIME + r"(?:" + _DASH + _TIME + r")?\]"
    r"(?: @char:(\d+)" + _DASH + r"(\d+))?$"
)
_MD_LOCATOR_RE = re.compile(r"^§(.+?)\s+L(\d+)(?:-L(\d+))?$")
_WEB_LOCATOR_RE = re.compile(r"^§(.+?)(?:\s+L(\d+)(?:-L(\d+))?)?$")
_AT_LOCATOR_RE = re.compile(
    r"^@([A-Za-z0-9_-]+)(?: @char:(\d+)" + _DASH + r"(\d+))?$"
)

_MD_HEADING_RE = re.compile(r"^#{1,6}\s+(.+?)\s*$")
_TRANSCRIPT_LINE_RE = re.compile(r"^\[(\d{2}):(\d{2}):(\d{2})\]\s?(.*)$")
_WIN_DRIVE_RE = re.compile(r"^[A-Za-z]:")

_MD_TYPES = ("textbook", "notion_page", "official_website")
_AT_TYPES = ("discord_dedup", "x_tweets", "bilibili_dynamics", "xiaohongshu_notes")
_KNOWN_TYPES = ("video_transcript",) + _MD_TYPES + _AT_TYPES


def _is_bad_file(value: str) -> bool:
    """Reject absolute, home-relative, Windows-drive, backslash or ``..`` paths."""
    if value.startswith("/") or value.startswith("~"):
        return True
    if _WIN_DRIVE_RE.match(value):
        return True
    if "\\" in value:
        return True
    if ".." in value.split("/"):
        return True
    return False


def _char_span(match_a: str | None, match_b: str | None) -> tuple[int, int] | None:
    if match_a is None or match_b is None:
        return None
    return int(match_a), int(match_b)


# ---------------------------------------------------------------------------
# Validator
# ---------------------------------------------------------------------------


class CitationValidator:
    """Validate four-field citations against a manifest and a read-only corpus."""

    def __init__(self, manifest_path: Any, corpus_dir: Any) -> None:
        self.manifest_path = Path(manifest_path)
        self.corpus_dir = Path(corpus_dir)
        with open(self.manifest_path, "r", encoding="utf-8") as handle:
            manifest = json.load(handle)
        if not isinstance(manifest, dict):
            raise ValueError("manifest root must be an object")
        self._sources: dict[str, dict] = {}
        for item in manifest.get("sources", []) or []:
            if isinstance(item, dict) and isinstance(item.get("source_id"), str):
                self._sources[item["source_id"]] = item
        self._missing: set[str] = set()
        for item in manifest.get("missing", []) or []:
            if isinstance(item, dict) and isinstance(item.get("source_id"), str):
                self._missing.add(item["source_id"])
        self._raw_cache: dict[str, str | None] = {}
        self._segments_cache: dict[str, list[tuple[str, str]]] = {}
        self._jsonl_cache: dict[str, list[dict]] = {}
        self._bilibili_cache: dict[str, list[dict]] = {}
        self._other_norm_cache: dict[str, str] = {}

    # -- result helpers -----------------------------------------------------

    @staticmethod
    def _result(verdict: str, reason_code: str, detail: str) -> dict:
        return {"verdict": verdict, "reason_code": reason_code, "detail": detail}

    @classmethod
    def _invalid(cls, reason_code: str, detail: str) -> dict:
        return cls._result("invalid", reason_code, detail)

    @staticmethod
    def _valid(detail: str) -> dict:
        return {"verdict": "valid", "reason_code": "ok", "detail": detail}

    # -- source access (read-only, cached) ----------------------------------

    def _source_path(self, source: dict) -> Path | None:
        rel = source.get("path")
        if not isinstance(rel, str) or not rel.strip():
            return None
        return self.corpus_dir / rel

    def _read_source_text(self, source_id: str, source: dict) -> str | None:
        if source_id in self._raw_cache:
            return self._raw_cache[source_id]
        text: str | None = None
        path = self._source_path(source)
        if path is not None:
            try:
                if path.is_file():
                    text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                text = None
        self._raw_cache[source_id] = text
        return text

    def _segments(self, source_id: str, source: dict) -> list[tuple[str, str]]:
        if source_id in self._segments_cache:
            return self._segments_cache[source_id]
        text = self._read_source_text(source_id, source)
        segments: list[tuple[str, str]] = []
        if text is not None:
            for line in text.splitlines():
                match = _TRANSCRIPT_LINE_RE.match(line)
                if match:
                    tc = f"{match.group(1)}:{match.group(2)}:{match.group(3)}"
                    segments.append((tc, match.group(4).strip()))
        self._segments_cache[source_id] = segments
        return segments

    def _jsonl_rows(self, source_id: str, source: dict) -> list[dict]:
        if source_id in self._jsonl_cache:
            return self._jsonl_cache[source_id]
        text = self._read_source_text(source_id, source)
        rows: list[dict] = []
        if text is not None:
            for line in text.splitlines():
                if not line.strip():
                    continue
                try:
                    record = json.loads(line)
                except (ValueError, TypeError):
                    continue
                if isinstance(record, dict):
                    rows.append(record)
        self._jsonl_cache[source_id] = rows
        return rows

    def _bilibili_items(self, source_id: str, source: dict) -> list[dict]:
        if source_id in self._bilibili_cache:
            return self._bilibili_cache[source_id]
        text = self._read_source_text(source_id, source)
        items: list[dict] = []
        if text is not None:
            try:
                data = json.loads(text)
            except (ValueError, TypeError):
                data = None
            raw_items = data.get("items") if isinstance(data, dict) else data
            if isinstance(raw_items, list):
                items = [item for item in raw_items if isinstance(item, dict)]
        self._bilibili_cache[source_id] = items
        return items

    @staticmethod
    def _bilibili_text(item: dict) -> str:
        value = item.get("text")
        if isinstance(value, str) and value.strip():
            return value
        archive = item.get("archive")
        if isinstance(archive, dict):
            title = archive.get("title")
            if isinstance(title, str):
                return title
        return ""

    # -- whole-source text (for other-source and alteration checks) ---------

    def _other_source_norm(self, source_id: str, source: dict) -> str:
        """Normalized whole-source text joined across all items of ``source``."""
        if source_id in self._other_norm_cache:
            return self._other_norm_cache[source_id]
        stype = source.get("type")
        joined = ""
        text = self._read_source_text(source_id, source)
        if text is not None:
            if stype == "video_transcript":
                joined = "\n".join(body for _tc, body in self._segments(source_id, source))
            elif stype in _MD_TYPES:
                joined = text
            elif stype == "discord_dedup":
                joined = "\n".join(
                    row["content"]
                    for row in self._jsonl_rows(source_id, source)
                    if isinstance(row.get("content"), str)
                )
            elif stype == "x_tweets":
                joined = "\n".join(
                    row["text"]
                    for row in self._jsonl_rows(source_id, source)
                    if isinstance(row.get("text"), str)
                )
            elif stype == "bilibili_dynamics":
                joined = "\n".join(
                    self._bilibili_text(item)
                    for item in self._bilibili_items(source_id, source)
                )
            elif stype == "xiaohongshu_notes":
                joined = "\n".join(
                    row["title"]
                    for row in self._jsonl_rows(source_id, source)
                    if isinstance(row.get("title"), str)
                )
        normalized = normalize(joined)
        self._other_norm_cache[source_id] = normalized
        return normalized

    # -- locator parsing ----------------------------------------------------

    @staticmethod
    def _parse_locator(stype: str, locator: str) -> dict | None:
        if stype == "video_transcript":
            match = _VIDEO_LOCATOR_RE.match(locator)
            if not match:
                return None
            return {
                "kind": "video",
                "t1": match.group(1),
                "t2": match.group(2),
                "char": _char_span(match.group(3), match.group(4)),
            }
        if stype in ("textbook", "notion_page"):
            match = _MD_LOCATOR_RE.match(locator)
            if not match:
                return None
            return {
                "kind": "md",
                "heading": match.group(1),
                "a": int(match.group(2)),
                "b": int(match.group(3)) if match.group(3) is not None else None,
                "has_l": True,
            }
        if stype == "official_website":
            match = _WEB_LOCATOR_RE.match(locator)
            if not match:
                return None
            has_l = match.group(2) is not None
            return {
                "kind": "md",
                "heading": match.group(1),
                "a": int(match.group(2)) if has_l else None,
                "b": int(match.group(3)) if match.group(3) is not None else None,
                "has_l": has_l,
            }
        if stype in _AT_TYPES:
            match = _AT_LOCATOR_RE.match(locator)
            if not match:
                return None
            return {
                "kind": "at",
                "id": match.group(1),
                "char": _char_span(match.group(2), match.group(3)),
            }
        return None

    # -- region location ----------------------------------------------------

    @staticmethod
    def _md_headings(lines: list[str]) -> list[tuple[int, str]]:
        headings: list[tuple[int, str]] = []
        for idx, line in enumerate(lines):
            match = _MD_HEADING_RE.match(line)
            if match:
                headings.append((idx + 1, _heading_norm(match.group(1))))
        return headings

    def _locate_md(self, stype: str, loc: dict, text: str) -> tuple[str, str] | None:
        """Return ``(region, whole_text)`` or ``None`` on locator mismatch."""
        lines = text.splitlines()
        if not loc["has_l"]:
            # official_website without a line range: section title must appear
            # in the normalized full text; the whole file is the region.
            heading = _heading_norm(loc["heading"])
            if heading and heading in _heading_norm(text):
                return text, text
            return None
        a = loc["a"]
        b = loc["b"] if loc["b"] is not None else a
        if not (1 <= a <= b <= len(lines)):
            return None
        target = _heading_norm(loc["heading"])
        matched = False
        if target:
            for lineno, head in self._md_headings(lines):
                if lineno > a:
                    break
                if head and (target == head or target.startswith(head) or head.startswith(target)):
                    matched = True
                    break
        if not matched:
            return None
        region = "\n".join(lines[a - 1 : b])
        return region, text

    def _locate_video(self, source_id: str, source: dict, loc: dict) -> tuple[str, str] | None:
        segments = self._segments(source_id, source)
        by_tc: dict[str, list[int]] = {}
        for idx, (tc, _body) in enumerate(segments):
            by_tc.setdefault(tc, []).append(idx)
        starts = by_tc.get(loc["t1"])
        if not starts:
            return None
        i1 = starts[0]
        i2 = i1
        if loc["t2"] is not None:
            candidates = [idx for idx in by_tc.get(loc["t2"], []) if idx >= i1]
            if not candidates:
                return None
            i2 = candidates[0]
        if loc["char"] is not None:
            a, b = loc["char"]
            base = segments[i1][1]
            if not (0 <= a < b <= len(base)):
                return None
            region = base[a:b]
        else:
            region = "\n".join(segments[idx][1] for idx in range(i1, i2 + 1))
        whole = "\n".join(body for _tc, body in segments)
        return region, whole

    def _find_record(self, rows: list[dict], key: str, wanted: str) -> dict | None:
        for row in rows:
            value = row.get(key)
            if value is not None and str(value) == wanted:
                return row
        return None

    def _locate_at(self, source_id: str, source: dict, loc: dict) -> tuple[str, str] | None:
        stype = source.get("type")
        if stype == "discord_dedup":
            row = self._find_record(self._jsonl_rows(source_id, source), "id", loc["id"])
            if row is None or not isinstance(row.get("content"), str):
                return None
            base = row["content"]
        elif stype == "x_tweets":
            row = self._find_record(self._jsonl_rows(source_id, source), "id", loc["id"])
            if row is None:
                return None
            base = row.get("text") if isinstance(row.get("text"), str) else ""
        elif stype == "bilibili_dynamics":
            row = self._find_record(self._bilibili_items(source_id, source), "id", loc["id"])
            if row is None:
                return None
            base = self._bilibili_text(row)
        else:  # xiaohongshu_notes
            row = self._find_record(self._jsonl_rows(source_id, source), "note_id", loc["id"])
            if row is None:
                return None
            base = row.get("title") if isinstance(row.get("title"), str) else ""
        if loc["char"] is not None:
            a, b = loc["char"]
            if not (0 <= a < b <= len(base)):
                return None
            region = base[a:b]
        else:
            region = base
        return region, base

    def _locate(self, source_id: str, source: dict, loc: dict) -> tuple[str, str] | None:
        stype = source.get("type")
        if loc["kind"] == "video":
            return self._locate_video(source_id, source, loc)
        if loc["kind"] == "md":
            text = self._read_source_text(source_id, source)
            if text is None:
                return None
            return self._locate_md(stype, loc, text)
        return self._locate_at(source_id, source, loc)

    # -- public API ---------------------------------------------------------

    def validate(self, citation: Any) -> dict:
        """Validate one four-field citation; returns verdict/reason_code/detail."""
        if not isinstance(citation, dict):
            return self._invalid("empty_field", "citation must be an object with four fields")

        fields = {}
        for name in ("source_id", "file", "locator", "quote"):
            value = citation.get(name)
            if not isinstance(value, str) or not value.strip():
                return self._invalid("empty_field", f"field missing, non-string or blank: {name}")
            fields[name] = value
        source_id = fields["source_id"]
        file_name = fields["file"]
        locator = fields["locator"]
        quote = fields["quote"]

        norm_quote = normalize(quote)
        if not norm_quote:
            return self._invalid("empty_field", "quote is empty after normalization")

        # 2. manifest missing source
        if source_id in self._missing:
            return self._invalid("missing_source", f"source_id {source_id} is listed as missing")
        # 3. unknown source
        if source_id not in self._sources:
            return self._invalid("unknown_source", f"source_id {source_id} is not in manifest sources")
        source = self._sources[source_id]

        # 4. unsafe / non-basename path shape
        if _is_bad_file(file_name):
            return self._invalid("bad_file", "file must be a plain relative basename")
        # 5. file must match manifest path (basename or full relative path)
        manifest_path = source.get("path")
        if not isinstance(manifest_path, str) or not manifest_path:
            return self._invalid("source_file_missing", "manifest source has no path")
        basename = PurePosixPath(manifest_path).name
        if file_name != basename and file_name != manifest_path:
            return self._invalid(
                "file_source_mismatch",
                f"file {file_name} does not match manifest path for {source_id}",
            )

        # 6. source file must exist and be readable
        if self._read_source_text(source_id, source) is None:
            return self._invalid("source_file_missing", f"source file not readable for {source_id}")

        # 7. locator syntax for this source type
        stype = source.get("type")
        if stype not in _KNOWN_TYPES:
            return self._invalid("bad_locator", f"unsupported source type: {stype}")
        loc = self._parse_locator(stype, locator)
        if loc is None:
            return self._invalid("bad_locator", f"locator syntax does not match type {stype}")

        # 8. locate region
        located = self._locate(source_id, source, loc)
        if located is None:
            return self._invalid("locator_mismatch", "locator could not be resolved in source")
        region, whole_text = located

        # 9. exact substring inside the located region
        if norm_quote in normalize(region):
            return self._valid("quote is an exact substring of the located region")

        # 10. quote appears in the whole source but outside the region
        if norm_quote in normalize(whole_text):
            return self._invalid(
                "locator_mismatch", "quote is in the source but outside the located region"
            )

        # 11. quote appears verbatim in another manifest source
        for other_id, other_source in self._sources.items():
            if other_id == source_id:
                continue
            other_norm = self._other_source_norm(other_id, other_source)
            if other_norm and norm_quote in other_norm:
                return self._invalid(
                    "quote_from_other_source", f"quote matches source {other_id}"
                )

        # 12. altered quote: close to a sentence of the located source
        for sentence in _SENTENCE_SPLIT_RE.split(whole_text):
            norm_sentence = normalize(sentence)
            if len(norm_sentence) < ALTERED_MIN_SENTENCE:
                continue
            ratio = difflib.SequenceMatcher(None, norm_quote, norm_sentence).ratio()
            if ratio >= ALTERED_RATIO:
                return self._invalid(
                    "quote_altered", f"quote is a close paraphrase (ratio {ratio:.2f})"
                )

        # 13. no evidence of the quote in the located source
        return self._invalid("quote_not_found", "quote not found in the located source")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def _expected_reason_code(case: dict) -> str:
    if case.get("expected_verdict") == "valid":
        return "ok"
    reason = case.get("expected_reason")
    if not isinstance(reason, str):
        return ""
    return reason.split("：")[0].strip()


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python3 -m premise_distill.citations",
        description="Validate four-field citations against the read-only canonical corpus.",
    )
    parser.add_argument(
        "--cases",
        default="evals/seed/citation_cases.json",
        help="citation cases JSON (default: evals/seed/citation_cases.json)",
    )
    parser.add_argument(
        "--manifest",
        default="knowledge/source_manifest.json",
        help="source manifest JSON (default: knowledge/source_manifest.json)",
    )
    parser.add_argument(
        "--corpus",
        default=None,
        help="corpus root directory (default: $XINSHEN_CORPUS_DIR)",
    )
    parser.add_argument(
        "--out",
        default=None,
        help="optional path for the JSON report",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)

    corpus = args.corpus if args.corpus is not None else os.environ.get("XINSHEN_CORPUS_DIR", "")
    if not corpus or not os.path.isdir(corpus):
        print(
            "ERROR: corpus directory missing or not found (use --corpus or $XINSHEN_CORPUS_DIR)",
            file=sys.stderr,
        )
        return 2

    try:
        with open(args.cases, "r", encoding="utf-8") as handle:
            cases_doc = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"ERROR: cannot read cases file: {exc}", file=sys.stderr)
        return 2
    cases = cases_doc.get("cases") if isinstance(cases_doc, dict) else None
    if not isinstance(cases, list):
        print("ERROR: cases file must contain a 'cases' array", file=sys.stderr)
        return 2

    try:
        validator = CitationValidator(args.manifest, corpus)
    except (OSError, ValueError) as exc:
        print(f"ERROR: cannot load manifest: {exc}", file=sys.stderr)
        return 2

    rows: list[dict] = []
    matched = 0
    for case in cases:
        if not isinstance(case, dict):
            case = {}
        case_id = case.get("id", "")
        expected_verdict = case.get("expected_verdict", "")
        expected_code = _expected_reason_code(case)
        result = validator.validate(case.get("citation"))
        verdict = result.get("verdict", "invalid")
        reason_code = result.get("reason_code", "")
        match = verdict == expected_verdict and reason_code == expected_code
        if match:
            matched += 1
        rows.append(
            {
                "id": case_id,
                "verdict": verdict,
                "reason_code": reason_code,
                "expected_verdict": expected_verdict,
                "expected_reason_code": expected_code,
                "match": match,
            }
        )
        print(
            f"{case_id} verdict={verdict} reason={reason_code} "
            f"expected={expected_verdict}/{expected_code} "
            f"match={'true' if match else 'false'}"
        )

    total = len(cases)
    print(f"cases={total} matched={matched}/{total}")

    if args.out:
        report = {
            "schema_version": "1.0",
            "cases": rows,
            "total": total,
            "matched": matched,
        }
        try:
            with open(args.out, "w", encoding="utf-8") as handle:
                handle.write(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
        except OSError as exc:
            print(f"ERROR: cannot write --out report: {exc}", file=sys.stderr)
            return 2

    return 0 if matched == total else 1


if __name__ == "__main__":
    sys.exit(main())
