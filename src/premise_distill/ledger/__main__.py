"""CLI entry point: ``python3 -m premise_distill.ledger``."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from premise_distill.ledger import LedgerError, parse_ledger


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python3 -m premise_distill.ledger",
        description=(
            "Parse a CSV or XLSX trade ledger into deterministic trades and "
            "open positions."
        ),
    )
    parser.add_argument(
        "--ledger",
        required=True,
        metavar="PATH",
        help="path to the ledger file (.csv or .xlsx)",
    )
    parser.add_argument(
        "--out",
        metavar="PATH",
        help="optional path to write the parse_ledger JSON document",
    )
    parser.add_argument(
        "--format",
        default="auto",
        metavar="{auto,csv,xlsx}",
        help="input format: auto (default, by extension), csv or xlsx",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        document = parse_ledger(args.ledger, fmt=args.format)
    except LedgerError as exc:
        print(f"ERROR: {exc.code}: {exc.detail}", file=sys.stderr)
        return 2

    if args.out:
        out_path = Path(args.out)
        with open(out_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(document, ensure_ascii=False, indent=2) + "\n")

    print(
        "trades={} open_positions={} rows_total={} rows_kept={} "
        "duplicates_removed={}".format(
            len(document["trades"]),
            len(document["open_positions"]),
            document["rows_total"],
            document["rows_kept"],
            document["duplicates_removed"],
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
