#!/usr/bin/env python3
"""Read-only corpus audit for the Premise Trading distillation workspace.

The script scans a local corpus root in read-only mode. It uses the Python
standard library only, never touches the network and never modifies files.
It reports the v0 baseline metrics:

- ``transcripts``: Markdown transcripts under ``distill_20261226/transcripts_fixed``
- ``segments``: ``[hh:mm:ss]`` timecoded blocks across those transcripts
- ``textbook_files``: Markdown files under ``教学资料/课本``
- ``notion_pages``: Markdown pages under ``other_platforms_20261226/notion``
  (a README file is not a page and is skipped)
- ``discord_dedup``: non-empty JSONL records in
  ``distill_20261226/dedupe/discord_xinshen_dedup.jsonl``
- ``total_chars``: transcript segment text (timestamps and headers excluded)
  + textbook Markdown text + Notion Markdown text + Discord ``content`` text

Usage::

    python3 scripts/audit_corpus.py --corpus "$XINSHEN_CORPUS_DIR" --json
    XINSHEN_CORPUS_DIR=<corpus root> python3 scripts/audit_corpus.py --json

Output is deterministic: two runs over the same corpus produce byte-identical
stdout. When ``--corpus`` is omitted the ``XINSHEN_CORPUS_DIR`` environment
variable is used; if neither is available the process exits non-zero.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

ENV_VAR = "XINSHEN_CORPUS_DIR"

TRANSCRIPTS_REL = Path("distill_20261226") / "transcripts_fixed"
TEXTBOOK_REL = Path("教学资料") / "课本"
NOTION_REL = Path("other_platforms_20261226") / "notion"
DISCORD_REL = Path("distill_20261226") / "dedupe" / "discord_xinshen_dedup.jsonl"

SEGMENT_RE = re.compile(r"^\[(\d{2}):(\d{2}):(\d{2})\]\s?(.*)$")
NON_PAGE_NAMES = {"readme.md"}

JSON_KEYS = (
    "transcripts",
    "segments",
    "textbook_files",
    "notion_pages",
    "discord_dedup",
    "total_chars",
)
BREAKDOWN_KEYS = (
    "transcript_segment_text",
    "textbook_md",
    "notion_md",
    "discord_content",
)


class AuditError(Exception):
    """Raised when the corpus layout is missing or malformed."""


def _markdown_files(directory: Path, *, skip_readme: bool) -> list[Path]:
    if not directory.is_dir():
        raise AuditError(f"missing directory: {directory}")
    files = [p for p in directory.iterdir() if p.is_file() and p.suffix.lower() == ".md"]
    if skip_readme:
        files = [p for p in files if p.name.lower() not in NON_PAGE_NAMES]
    return sorted(files, key=lambda p: p.name)


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def audit(corpus_root: Path) -> dict:
    if not corpus_root.is_dir():
        raise AuditError(f"corpus root is not a directory: {corpus_root}")

    transcript_files = _markdown_files(corpus_root / TRANSCRIPTS_REL, skip_readme=False)
    segment_count = 0
    transcript_chars = 0
    for path in transcript_files:
        text = _read_text(path)
        for line in text.splitlines():
            match = SEGMENT_RE.match(line)
            if match:
                segment_count += 1
                transcript_chars += len(match.group(4))

    textbook_files = _markdown_files(corpus_root / TEXTBOOK_REL, skip_readme=True)
    textbook_chars = sum(len(_read_text(p)) for p in textbook_files)

    notion_files = _markdown_files(corpus_root / NOTION_REL, skip_readme=True)
    notion_chars = sum(len(_read_text(p)) for p in notion_files)

    discord_path = corpus_root / DISCORD_REL
    if not discord_path.is_file():
        raise AuditError(f"missing file: {discord_path}")
    discord_records = 0
    discord_chars = 0
    for lineno, line in enumerate(_read_text(discord_path).splitlines(), 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            raise AuditError(
                f"invalid JSON at line {lineno} of {discord_path}: {exc}"
            ) from exc
        discord_records += 1
        content = record.get("content", "") if isinstance(record, dict) else ""
        if isinstance(content, str):
            discord_chars += len(content)

    result = {
        "transcripts": len(transcript_files),
        "segments": segment_count,
        "textbook_files": len(textbook_files),
        "notion_pages": len(notion_files),
        "discord_dedup": discord_records,
        "total_chars": transcript_chars + textbook_chars + notion_chars + discord_chars,
        "chars_breakdown": {
            "transcript_segment_text": transcript_chars,
            "textbook_md": textbook_chars,
            "notion_md": notion_chars,
            "discord_content": discord_chars,
        },
    }
    return result


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Read-only audit of the local Premise Trading corpus."
    )
    parser.add_argument(
        "--corpus",
        default=None,
        help="corpus root directory (default: $XINSHEN_CORPUS_DIR)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="print a single JSON object on stdout",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    corpus_value = args.corpus or os.environ.get(ENV_VAR, "")
    if not corpus_value:
        print(
            f"error: --corpus not given and {ENV_VAR} is not set",
            file=sys.stderr,
        )
        return 2

    try:
        result = audit(Path(corpus_value))
    except (AuditError, OSError, UnicodeDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        sys.stdout.write(
            json.dumps(result, ensure_ascii=False, sort_keys=True) + "\n"
        )
    else:
        for key in JSON_KEYS:
            print(f"{key}: {result[key]}")
        for key in BREAKDOWN_KEYS:
            print(f"  {key}: {result['chars_breakdown'][key]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
