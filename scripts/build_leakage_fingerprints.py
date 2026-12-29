#!/usr/bin/env python3
"""Build and check the n-gram leakage fingerprint file (Iteration 9).

Contract: ``docs/requirements/REQ-20261229-09-eval-release.md`` §4.5.

The script reads the source manifest and the corpus files below the read-only
corpus root (``--corpus-root`` or ``$XINSHEN_CORPUS_DIR``), extracts normalized
character shingles (``shingle_chars=120``, ``stride_chars=96``), hashes each
shingle with SHA-256 and keeps only the first ``24`` hex characters.  The
resulting document stores hashes only; it never writes corpus text.

Only the Python standard library is used.  The corpus is opened read-only, no
network access happens and the output is deterministic.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

SHINGLE_CHARS = 120
STRIDE_CHARS = 96
HASH_PREFIX_HEX = 24
ALGORITHM = "sha256"
NORMALIZATION = "remove_whitespace_and_zero_width"
SCHEMA_VERSION = "1.0"

WHITESPACE_AND_ZERO_WIDTH_RE = re.compile(r"[\s\u200b\u200c\u200d\ufeff]")

WHOLE_FILE_TYPES = ("video_transcript", "textbook", "notion_page", "official_website")
JSONL_TYPES = {
    "discord_dedup": "content",
    "x_tweets": "text",
    "xiaohongshu_notes": "title",
}
BILIBILI_TYPE = "bilibili_dynamics"
BILIBILI_KEYS = ("text", "title", "desc")


class CliError(Exception):
    """Error carrying a frozen ``ERROR: <code>: <detail>`` prefix."""

    def __init__(self, code: str, detail: str) -> None:
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail


def normalize(text: str) -> str:
    """Remove whitespace and zero-width characters before shingling."""
    return WHITESPACE_AND_ZERO_WIDTH_RE.sub("", text)


def _load_manifest(path: Path) -> list:
    if not path.is_file():
        raise CliError("manifest_invalid", f"manifest not found: {path.name}")
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CliError("manifest_invalid", f"cannot parse manifest: {exc}") from exc
    if not isinstance(doc, dict) or not isinstance(doc.get("sources"), list):
        raise CliError("manifest_invalid", "manifest.sources must be a list")
    sources = []
    seen = set()
    for idx, entry in enumerate(doc["sources"]):
        if not isinstance(entry, dict):
            raise CliError("manifest_invalid", f"sources[{idx}] must be an object")
        source_id = entry.get("source_id")
        source_type = entry.get("type")
        rel_path = entry.get("path")
        if not isinstance(source_id, str) or not source_id:
            raise CliError("manifest_invalid", f"sources[{idx}] has no source_id")
        if not isinstance(source_type, str) or not source_type:
            raise CliError("manifest_invalid", f"source {source_id} has no type")
        if not isinstance(rel_path, str) or not rel_path:
            raise CliError("manifest_invalid", f"source {source_id} has no path")
        if source_id in seen:
            raise CliError("manifest_invalid", f"duplicate source_id {source_id}")
        seen.add(source_id)
        sources.append({"source_id": source_id, "type": source_type, "path": rel_path})
    return sorted(sources, key=lambda item: item["source_id"])


def _read_source_text(path: Path, source_id: str) -> str:
    if not path.is_file():
        raise CliError("source_file_missing", source_id)
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise CliError("source_file_missing", f"{source_id} ({exc})") from exc
    return raw.decode("utf-8", errors="replace")


def _bilibili_units(node, units: list) -> None:
    if isinstance(node, dict):
        for key, value in node.items():
            if key in BILIBILI_KEYS and isinstance(value, str):
                if value != "":
                    units.append(value)
            else:
                _bilibili_units(value, units)
    elif isinstance(node, list):
        for item in node:
            _bilibili_units(item, units)


def extract_units(source: dict, corpus_root: Path) -> list:
    """Return the list of raw text units for one manifest source."""
    source_id = source["source_id"]
    source_type = source["type"]
    path = corpus_root / source["path"]
    text = _read_source_text(path, source_id)

    if source_type in WHOLE_FILE_TYPES:
        return [text]

    if source_type in JSONL_TYPES:
        key = JSONL_TYPES[source_type]
        units = []
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(row, dict):
                continue
            value = row.get(key)
            if isinstance(value, str) and value != "":
                units.append(value)
        return units

    if source_type == BILIBILI_TYPE:
        try:
            doc = json.loads(text)
        except json.JSONDecodeError as exc:
            raise CliError("source_file_invalid", f"{source_id}: {exc}") from exc
        units = []
        _bilibili_units(doc, units)
        return units

    raise CliError("manifest_invalid", f"unknown source type {source_type!r} for {source_id}")


def build_document(sources: list, corpus_root: Path) -> dict:
    """Build the canonical fingerprint document from the manifest sources."""
    fingerprints = set()
    unit_count = 0
    normalized_chars = 0
    window_count = 0

    for source in sources:
        for unit in extract_units(source, corpus_root):
            unit_count += 1
            normalized = normalize(unit)
            normalized_chars += len(normalized)
            if len(normalized) < SHINGLE_CHARS:
                continue
            last_start = len(normalized) - SHINGLE_CHARS
            for start in range(0, last_start + 1, STRIDE_CHARS):
                window = normalized[start : start + SHINGLE_CHARS]
                digest = hashlib.sha256(window.encode("utf-8")).hexdigest()[:HASH_PREFIX_HEX]
                fingerprints.add(digest)
                window_count += 1

    ordered = sorted(fingerprints)
    fingerprints_sha256 = hashlib.sha256("\n".join(ordered).encode("ascii")).hexdigest()
    return {
        "algorithm": ALGORITHM,
        "fingerprint_count": len(ordered),
        "fingerprints": ordered,
        "fingerprints_sha256": fingerprints_sha256,
        "hash_prefix_hex": HASH_PREFIX_HEX,
        "normalization": NORMALIZATION,
        "schema_version": SCHEMA_VERSION,
        "shingle_chars": SHINGLE_CHARS,
        "source_count": len(sources),
        "stride_chars": STRIDE_CHARS,
        "unit_count": unit_count,
        "normalized_chars": normalized_chars,
        "window_count": window_count,
    }


def canonical_bytes(doc: dict) -> bytes:
    text = json.dumps(doc, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
    return text.encode("utf-8")


def summary_line(doc: dict, byte_count: int) -> str:
    return (
        "FINGERPRINTS OK"
        f" sources={doc['source_count']}"
        f" units={doc['unit_count']}"
        f" chars={doc['normalized_chars']}"
        f" windows={doc['window_count']}"
        f" fingerprints={doc['fingerprint_count']}"
        f" sha256={doc['fingerprints_sha256']}"
        f" bytes={byte_count}"
    )


def _resolve_corpus_root(cli_value) -> Path:
    raw = cli_value
    if raw is None or raw == "":
        raw = os.environ.get("XINSHEN_CORPUS_DIR", "")
    if raw is None or raw == "":
        raise CliError("corpus_root_missing", "pass --corpus-root or set XINSHEN_CORPUS_DIR")
    path = Path(raw)
    if not path.is_dir():
        raise CliError("corpus_root_invalid", "corpus root is not an existing directory")
    return path


def _build_canonical(args) -> tuple:
    corpus_root = _resolve_corpus_root(args.corpus_root)
    manifest_path = Path(args.manifest) if args.manifest else REPO_ROOT / "knowledge" / "source_manifest.json"
    sources = _load_manifest(manifest_path)
    doc = build_document(sources, corpus_root)
    return doc, canonical_bytes(doc)


class _ArgumentParser(argparse.ArgumentParser):
    def error(self, message):  # type: ignore[override]
        print(f"ERROR: bad_argument: {message}", file=sys.stderr)
        raise SystemExit(2)


def _build_parser() -> argparse.ArgumentParser:
    parser = _ArgumentParser(
        prog="build_leakage_fingerprints.py",
        description=(
            "Build or check the SHA-256 n-gram leakage fingerprint file from a "
            "read-only corpus root and the source manifest (no corpus text is written)."
        ),
    )
    parser.add_argument(
        "--corpus-root",
        default=None,
        metavar="PATH",
        help="read-only corpus root (default: XINSHEN_CORPUS_DIR environment variable)",
    )
    parser.add_argument(
        "--manifest",
        default=None,
        metavar="PATH",
        help="source manifest JSON (default: <repo>/knowledge/source_manifest.json)",
    )
    parser.add_argument("--out", default=None, metavar="PATH", help="write canonical compact fingerprint JSON to PATH")
    parser.add_argument("--check", default=None, metavar="PATH", help="compare fresh fingerprints with PATH byte-for-byte")
    parser.add_argument("--summary", action="store_true", help="print the FINGERPRINTS OK summary line")
    return parser


def main(argv=None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        if args.out and args.check:
            raise CliError("bad_argument", "--out and --check are mutually exclusive")
        if not args.out and not args.check:
            raise CliError("bad_argument", "one of --out or --check is required")
        doc, payload = _build_canonical(args)
        if args.summary:
            print(summary_line(doc, len(payload)))
        if args.out:
            out_path = Path(args.out)
            if not out_path.parent.is_dir():
                raise CliError("io_error", "output parent directory does not exist")
            try:
                out_path.write_bytes(payload)
            except OSError as exc:
                raise CliError("io_error", f"cannot write output: {exc}") from exc
            print(
                "FINGERPRINTS_OUT"
                f" fingerprints={doc['fingerprint_count']}"
                f" sha256={doc['fingerprints_sha256']}"
                f" bytes={len(payload)}"
            )
            return 0
        check_path = Path(args.check)
        try:
            existing = check_path.read_bytes()
        except OSError as exc:
            raise CliError("io_error", f"cannot read check target: {exc}") from exc
        if existing == payload:
            print(
                "FINGERPRINTS_CHECK PASS"
                f" fingerprints={doc['fingerprint_count']}"
                f" sha256={doc['fingerprints_sha256']}"
            )
            return 0
        if len(existing) != len(payload):
            print(f"ERR FINGERPRINTS_CHECK: length mismatch expected={len(payload)} actual={len(existing)}")
        else:
            offset = next(
                (idx for idx, (a, b) in enumerate(zip(existing, payload)) if a != b),
                len(payload),
            )
            print(f"ERR FINGERPRINTS_CHECK: byte mismatch at offset={offset}")
        print("FINGERPRINTS_CHECK FAIL")
        return 1
    except CliError as exc:
        print(f"ERROR: {exc.code}: {exc.detail}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
