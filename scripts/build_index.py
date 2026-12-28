#!/usr/bin/env python3
"""Build the local retrieval index from ``data/cleaned/chunks.jsonl``.

Contract: ``docs/requirements/REQ-20261229-04-retrieval-citations.md`` §4.2.

Usage::

    python3 scripts/build_index.py \
        --cleaned data/cleaned --out data/index.sqlite \
        --config config/cleaning.yaml --manifest knowledge/source_manifest.json

Prints one ``key=value`` line per summary key (``chunks=``, ``sources=``,
``index_digest=``, ``out=``) on success.  On failure (missing file, invalid
JSON or any chunk validation error) prints an ``ERROR:`` line to stderr and
exits non-zero.  The output SQLite file is a local gitignored derived artifact
and is never committed.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from premise_distill.retrieval import RetrievalIndex  # noqa: E402

DEFAULT_CLEANED = "data/cleaned"
DEFAULT_OUT = "data/index.sqlite"
DEFAULT_CONFIG = "config/cleaning.yaml"
DEFAULT_MANIFEST = "knowledge/source_manifest.json"


def _resolve(path_text: str) -> Path:
    path = Path(path_text)
    if path.is_absolute():
        return path
    if path.exists():
        return path
    return REPO_ROOT / path


def run(args) -> int:
    cleaned_dir = _resolve(args.cleaned)
    out_path = _resolve(args.out)
    config_path = _resolve(args.config)
    manifest_path = _resolve(args.manifest)

    result = RetrievalIndex.build(
        cleaned_dir,
        out_path,
        config_path,
        manifest_path=manifest_path,
    )
    print(f"chunks={result['chunks']}")
    print(f"sources={result['sources']}")
    print(f"index_digest={result['index_digest']}")
    print(f"out={args.out}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Build the local FTS5 trigram retrieval index from "
            "data/cleaned/chunks.jsonl (deterministic index_digest)."
        )
    )
    parser.add_argument(
        "--cleaned",
        default=DEFAULT_CLEANED,
        help=f"directory containing chunks.jsonl (default: {DEFAULT_CLEANED})",
    )
    parser.add_argument(
        "--out",
        default=DEFAULT_OUT,
        help=f"output SQLite index path (default: {DEFAULT_OUT})",
    )
    parser.add_argument(
        "--config",
        default=DEFAULT_CONFIG,
        help=f"cleaning config YAML with term_aliases (default: {DEFAULT_CONFIG})",
    )
    parser.add_argument(
        "--manifest",
        default=DEFAULT_MANIFEST,
        help=f"source manifest JSON (default: {DEFAULT_MANIFEST})",
    )
    args = parser.parse_args(argv)
    try:
        return run(args)
    except Exception as exc:  # noqa: BLE001 - CLI contract: ERROR: + non-zero exit
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
