#!/usr/bin/env python3
"""Clean the corpus (L1 repaired layer) into ``data/cleaned/`` (L2).

Outputs four deterministic files:
- ``segments.jsonl``: every atomic unit with disposition and dual-track text
- ``chunks.jsonl``: indexed / merged retrieval units (1-3 atomic units each)
- ``excluded.jsonl``: every excluded unit with a reason (no silent drops)
- ``manifest.json``: aggregate counts (integers only, no timestamps)

Usage:
    python3 scripts/clean_corpus.py --corpus "$XINSHEN_CORPUS_DIR" \\
        --out data/cleaned --config config/cleaning.yaml
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from premise_distill.cleaning.config import CleaningConfigError  # noqa: E402
from premise_distill.cleaning.pipeline import CleaningError, run_cleaning  # noqa: E402

COUNT_KEYS = (
    "input_units",
    "indexed",
    "excluded",
    "duplicate",
    "merged",
    "chunks",
)


def _resolve_path(value: str) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    return REPO_ROOT / path


def _resolve_corpus(value: str) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    cwd_candidate = Path.cwd() / path
    if cwd_candidate.is_dir():
        return cwd_candidate
    return REPO_ROOT / path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Clean the read-only corpus into segments.jsonl / chunks.jsonl / "
            "excluded.jsonl / manifest.json (deterministic, stdlib + PyYAML only)."
        )
    )
    parser.add_argument(
        "--corpus",
        default=os.environ.get("XINSHEN_CORPUS_DIR", ""),
        help="Corpus root directory (read-only); defaults to $XINSHEN_CORPUS_DIR.",
    )
    parser.add_argument(
        "--out",
        default="data/cleaned",
        help="Output directory (default: data/cleaned).",
    )
    parser.add_argument(
        "--config",
        default="config/cleaning.yaml",
        help="Cleaning config YAML (default: config/cleaning.yaml).",
    )
    parser.add_argument(
        "--manifest",
        default="knowledge/source_manifest.json",
        help="Source manifest JSON (default: knowledge/source_manifest.json).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.corpus:
        parser.error("--corpus is required (or export XINSHEN_CORPUS_DIR)")
    corpus = _resolve_corpus(args.corpus)
    out_dir = _resolve_path(args.out)
    config_path = _resolve_path(args.config)
    manifest_path = _resolve_path(args.manifest)
    try:
        counts = run_cleaning(corpus, manifest_path, config_path, out_dir)
    except (CleaningError, CleaningConfigError, OSError, ValueError) as exc:
        print(f"clean_corpus: error: {exc}", file=sys.stderr)
        return 1
    summary = " ".join(f"{key}={counts[key]}" for key in COUNT_KEYS)
    print(f"cleaned: {summary} out={args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
