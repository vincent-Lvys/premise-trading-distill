#!/usr/bin/env python3
"""Verify the cleaned layer: determinism / provenance / accounting / hygiene / gaps.

Examples:
    python3 scripts/verify_cleaning.py --check determinism
    python3 scripts/verify_cleaning.py --check all
    python3 scripts/verify_cleaning.py --all

Corpus root defaults to $XINSHEN_CORPUS_DIR (read-only). Exit code 0 only when
every requested check passes.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from premise_distill.cleaning.verify import (  # noqa: E402
    default_corpus_dir,
    format_result,
    run_checks,
)


def _resolve(value: str) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    return REPO_ROOT / path


def _resolve_corpus(value: str) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    cwd_candidate = Path.cwd() / path
    if cwd_candidate.exists():
        return cwd_candidate
    return REPO_ROOT / path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Verify the cleaned layer (data/cleaned) against the cleaning contract: "
            "determinism, provenance, accounting, hygiene, gaps."
        )
    )
    parser.add_argument(
        "--check",
        choices=["determinism", "provenance", "accounting", "hygiene", "gaps", "all"],
        default=None,
        help="Check to run: determinism | provenance | accounting | hygiene | gaps | all.",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Run all five checks in order (determinism, provenance, accounting, hygiene, gaps).",
    )
    parser.add_argument(
        "--cleaned",
        default="data/cleaned",
        help="Cleaned layer directory (default: data/cleaned).",
    )
    parser.add_argument(
        "--corpus",
        default=None,
        help="Corpus root directory (read-only); defaults to $XINSHEN_CORPUS_DIR.",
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
    parser.add_argument(
        "--report",
        default="docs/sources/cleaning-report-v0.md",
        help="Cleaning report Markdown (default: docs/sources/cleaning-report-v0.md).",
    )
    parser.add_argument(
        "--seed",
        default="evals/seed/citation_cases.json",
        help="Citation seed JSON with the valid quotes (default: evals/seed/citation_cases.json).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.all:
        names = ["all"]
    elif args.check:
        names = [args.check]
    else:
        names = ["all"]
    corpus_arg = args.corpus if args.corpus is not None else default_corpus_dir()
    corpus_path = _resolve_corpus(corpus_arg) if corpus_arg else None
    results = run_checks(
        names,
        cleaned_dir=_resolve(args.cleaned),
        corpus_dir=corpus_path,
        config_path=_resolve(args.config),
        manifest_path=_resolve(args.manifest),
        report_path=_resolve(args.report),
        repo_root=REPO_ROOT,
        seed_path=_resolve(args.seed),
    )
    failed = False
    for result in results:
        print(format_result(result))
        for error in result.get("errors", []):
            print(f"  ERROR {error}")
        if not result.get("passed"):
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
