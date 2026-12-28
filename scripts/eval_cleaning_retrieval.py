#!/usr/bin/env python3
"""Raw vs cleaned retrieval ablation for the Iteration 2 cleaning pipeline.

Builds two minimal FTS5 trigram indexes over the local derived layer
(``data/cleaned`` by default):

- ``--raw``: every unit in ``segments.jsonl`` using its canonical ``text_raw``
- ``--cleaned``: every chunk in ``chunks.jsonl`` using its ``text_index``

Both modes share the same tokenizer and ``term_aliases`` query expansion from
``config/cleaning.yaml``. Rows are ranked by FTS5 ``bm25``; a query's top list
is the first 5 distinct ``source_id`` values (rows from one source do not
crowd out other sources), and the query is a hit when that list contains any
of the query's ``expected_source_ids``.

Usage::

    python3 scripts/eval_cleaning_retrieval.py \
        --queries evals/seed/retrieval_queries.json --raw --cleaned

Writes ``evals/results/cleaning-v0.json`` (aggregate recall + per-query top
source ids and hit booleans; never any corpus text). The script is
deterministic: the same inputs produce byte-identical output.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from premise_distill.cleaning.retrieval_smoke import SmokeIndex  # noqa: E402

DEFAULT_QUERIES = "evals/seed/retrieval_queries.json"
DEFAULT_CLEANED_DIR = "data/cleaned"
DEFAULT_CONFIG = "config/cleaning.yaml"
DEFAULT_OUT = "evals/results/cleaning-v0.json"
TOP_SOURCES = 5
# Fetch more rows than we need so that several segments from one source do
# not crowd out other sources; the top list is the first 5 distinct source ids.
SEARCH_ROWS = 200


def _resolve(path_text: str) -> Path:
    path = Path(path_text)
    if path.is_absolute():
        return path
    if path.exists():
        return path
    return REPO_ROOT / path


def _load_json(path: Path, label: str):
    if not path.is_file():
        raise FileNotFoundError(f"{label} not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def _load_term_aliases(config_path: Path) -> dict:
    if not config_path.is_file():
        raise FileNotFoundError(f"config not found: {config_path}")
    try:
        import yaml
    except ImportError as exc:  # pragma: no cover - environment dependent
        raise RuntimeError("PyYAML is required to read config/cleaning.yaml") from exc
    data = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"config is not a YAML mapping: {config_path}")
    aliases = data.get("term_aliases")
    if aliases is None:
        return {}
    if not isinstance(aliases, dict):
        raise ValueError("config term_aliases must be a mapping")
    return aliases


def _iter_jsonl(path: Path, label: str):
    if not path.is_file():
        raise FileNotFoundError(f"{label} not found: {path}")
    with path.open(encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{label} line {line_no}: invalid JSON ({exc})") from exc
            if not isinstance(row, dict):
                raise ValueError(f"{label} line {line_no}: expected a JSON object")
            yield row


def _build_index(
    rows,
    id_field: str,
    text_field: str,
    label: str,
    term_aliases: dict,
) -> SmokeIndex:
    index = SmokeIndex(term_aliases=term_aliases)
    count = 0
    for row in rows:
        row_id = row.get(id_field)
        source_id = row.get("source_id")
        text = row.get(text_field)
        if not isinstance(row_id, str) or not row_id.strip():
            raise ValueError(f"{label}: row {count + 1} has no {id_field}")
        if not isinstance(source_id, str) or not source_id.strip():
            raise ValueError(f"{label}: row {row_id} has no source_id")
        if not isinstance(text, str):
            raise ValueError(f"{label}: row {row_id} has no {text_field}")
        index.add(row_id, source_id, text)
        count += 1
    index.build()
    return index


def _top_source_ids(index: SmokeIndex | None, query: str, limit: int = TOP_SOURCES) -> list[str]:
    if index is None:
        return []
    seen: list[str] = []
    for row in index.search(query, limit=SEARCH_ROWS):
        source_id = row.get("source_id")
        if isinstance(source_id, str) and source_id not in seen:
            seen.append(source_id)
        if len(seen) >= limit:
            break
    return seen[:limit]


def _is_hit(top_source_ids: list[str], expected: list[str]) -> bool:
    return bool(set(top_source_ids) & set(expected))


def run(args) -> int:
    queries_path = _resolve(args.queries)
    cleaned_dir = _resolve(args.cleaned_dir)
    config_path = _resolve(args.config)
    out_path = _resolve(args.out)

    queries_doc = _load_json(queries_path, "queries")
    cases = queries_doc.get("cases") if isinstance(queries_doc, dict) else None
    if not isinstance(cases, list) or not cases:
        print("ERROR: queries file has no cases list", file=sys.stderr)
        return 1

    aliases = _load_term_aliases(config_path)

    run_raw = bool(args.raw) or not (args.raw or args.cleaned)
    run_cleaned = bool(args.cleaned) or not (args.raw or args.cleaned)

    raw_index = None
    cleaned_index = None
    if run_raw:
        raw_index = _build_index(
            _iter_jsonl(cleaned_dir / "segments.jsonl", "segments.jsonl"),
            id_field="unit_id",
            text_field="text_raw",
            label="segments.jsonl",
            term_aliases=aliases,
        )
    if run_cleaned:
        cleaned_index = _build_index(
            _iter_jsonl(cleaned_dir / "chunks.jsonl", "chunks.jsonl"),
            id_field="chunk_id",
            text_field="text_index",
            label="chunks.jsonl",
            term_aliases=aliases,
        )

    results = []
    raw_hits = 0
    cleaned_hits = 0
    for case in cases:
        case_id = case.get("id")
        query = case.get("query")
        expected = case.get("expected_source_ids") or []
        if not isinstance(case_id, str) or not case_id.strip():
            print("ERROR: query case has no id", file=sys.stderr)
            return 1
        if not isinstance(query, str) or not query.strip():
            print(f"ERROR: query case {case_id} has no query text", file=sys.stderr)
            return 1
        if not isinstance(expected, list):
            print(f"ERROR: query case {case_id} expected_source_ids is not a list", file=sys.stderr)
            return 1

        raw_top = _top_source_ids(raw_index, query)
        cleaned_top = _top_source_ids(cleaned_index, query)
        raw_hit = _is_hit(raw_top, expected)
        cleaned_hit = _is_hit(cleaned_top, expected)
        raw_hits += int(raw_hit)
        cleaned_hits += int(cleaned_hit)
        results.append(
            {
                "id": case_id,
                "raw_top_source_ids": raw_top,
                "cleaned_top_source_ids": cleaned_top,
                "raw_hit": raw_hit,
                "cleaned_hit": cleaned_hit,
            }
        )

    total = len(cases)
    payload = {
        "retrieval": {
            "queries": total,
            "raw_recall_at_5": raw_hits / total,
            "cleaned_recall_at_5": cleaned_hits / total,
            "results": results,
        }
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(f"queries={total}")
    print(f"raw_hits={raw_hits}/{total} raw_recall_at_5={raw_hits / total:.4f}")
    print(
        f"cleaned_hits={cleaned_hits}/{total} "
        f"cleaned_recall_at_5={cleaned_hits / total:.4f}"
    )
    print(f"out={args.out}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Raw vs cleaned retrieval ablation over the local derived layer "
            "(FTS5 trigram index, shared tokenizer and term_aliases)."
        )
    )
    parser.add_argument(
        "--queries",
        default=DEFAULT_QUERIES,
        help=f"retrieval seed JSON (default: {DEFAULT_QUERIES})",
    )
    parser.add_argument(
        "--raw",
        action="store_true",
        help="index segments.jsonl text_raw (raw mode)",
    )
    parser.add_argument(
        "--cleaned",
        action="store_true",
        help="index chunks.jsonl text_index (cleaned mode)",
    )
    parser.add_argument(
        "--cleaned-dir",
        default=DEFAULT_CLEANED_DIR,
        help=f"directory containing segments.jsonl and chunks.jsonl (default: {DEFAULT_CLEANED_DIR})",
    )
    parser.add_argument(
        "--config",
        default=DEFAULT_CONFIG,
        help=f"cleaning config YAML with term_aliases (default: {DEFAULT_CONFIG})",
    )
    parser.add_argument(
        "--out",
        default=DEFAULT_OUT,
        help=f"output JSON path (default: {DEFAULT_OUT})",
    )
    args = parser.parse_args(argv)
    try:
        return run(args)
    except (FileNotFoundError, ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
