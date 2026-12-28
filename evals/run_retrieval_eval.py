#!/usr/bin/env python3
"""Retrieval golden-set evaluation CLI (Iteration 4).

Contract: ``docs/requirements/REQ-20261229-04-retrieval-citations.md`` §4.4.

- Opens the local index produced by ``scripts/build_index.py`` via
  ``RetrievalIndex.open(index, config_path)`` and reads
  ``<cleaned>/chunks.jsonl`` to map ``chunk_id -> source_id``.
- Runs every golden positive and negative query with
  ``search(query, limit=search_limit)``; a positive hit is decided on the
  first ``top_k`` chunks (``top_source_ids`` = de-duplicated, order-preserving
  ``source_id`` list of those ``top_k`` hits, intersected with
  ``expected_source_ids``).
- Writes a deterministic JSON report (no timestamps, no query text, no corpus
  text, no string longer than 300 characters) and never overwrites anything
  except ``--out``.
- Exit code: 0 when the recall threshold is met, every returned hit resolves
  to a real manifest source and the negatives pass; 1 when the evaluation
  criteria fail; 2 on invalid inputs (golden structure, missing files, bad
  ``--search-limit``).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from premise_distill.retrieval import RetrievalIndex  # noqa: E402

DEFAULT_GOLDEN = "evals/retrieval_golden.json"
DEFAULT_INDEX = "data/index.sqlite"
DEFAULT_CLEANED = "data/cleaned"
DEFAULT_MANIFEST = "knowledge/source_manifest.json"
DEFAULT_CONFIG = "config/cleaning.yaml"
DEFAULT_OUT = "evals/results/retrieval-v0.json"
DEFAULT_SEARCH_LIMIT = 50

NEGATIVE_ID_RE = re.compile(r"^RN-\d{2}$")
NEGATIVE_KINDS = {"missing_source", "nonexistent_source", "off_topic", "cross_system"}


class InputError(Exception):
    """Invalid evaluation input (reported as ``ERROR:`` with exit code 2)."""


def _resolve(path_text: str) -> Path:
    path = Path(path_text)
    if path.is_absolute():
        return path
    if path.exists():
        return path
    return REPO_ROOT / path


def _load_json(path: Path, label: str):
    if not path.is_file():
        raise InputError(f"{label} not found: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise InputError(f"{label} is not valid JSON: {exc}") from exc


def _load_manifest(path: Path) -> tuple[dict, set[str]]:
    doc = _load_json(path, "manifest")
    if not isinstance(doc, dict) or not isinstance(doc.get("sources"), list):
        raise InputError("manifest.sources must be a list")
    sources: dict[str, dict] = {}
    for entry in doc["sources"]:
        if isinstance(entry, dict) and isinstance(entry.get("source_id"), str):
            sources[entry["source_id"]] = entry
    missing: set[str] = set()
    raw_missing = doc.get("missing")
    if isinstance(raw_missing, list):
        for entry in raw_missing:
            if isinstance(entry, dict) and isinstance(entry.get("source_id"), str):
                missing.add(entry["source_id"])
            elif isinstance(entry, str) and entry.strip():
                missing.add(entry)
    return sources, missing


def _load_chunk_sources(path: Path) -> dict[str, str]:
    """Return ``chunk_id -> source_id`` from ``chunks.jsonl``."""
    if not path.is_file():
        raise InputError(f"chunks.jsonl not found: {path}")
    mapping: dict[str, str] = {}
    with path.open(encoding="utf-8") as handle:
        for line_no, raw in enumerate(handle, start=1):
            line = raw.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise InputError(f"chunks.jsonl line {line_no}: invalid JSON ({exc})") from exc
            if not isinstance(row, dict):
                raise InputError(f"chunks.jsonl line {line_no}: expected a JSON object")
            chunk_id = row.get("chunk_id")
            source_id = row.get("source_id")
            if isinstance(chunk_id, str) and chunk_id:
                mapping[chunk_id] = source_id if isinstance(source_id, str) else ""
    return mapping


def _validate_golden(golden, sources: dict, missing: set[str]) -> dict:
    """Validate the golden document; return the normalized fields or raise InputError."""
    if not isinstance(golden, dict):
        raise InputError("golden must be a JSON object")
    if golden.get("schema_version") != "1.0":
        raise InputError(f"golden schema_version must be '1.0' (got {golden.get('schema_version')!r})")
    top_k = golden.get("top_k")
    if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k < 1:
        raise InputError(f"golden top_k must be a positive integer (got {top_k!r})")
    threshold = golden.get("recall_threshold")
    if not isinstance(threshold, (int, float)) or isinstance(threshold, bool):
        raise InputError(f"golden recall_threshold must be a number (got {threshold!r})")
    if not 0.0 <= float(threshold) <= 1.0:
        raise InputError("golden recall_threshold must be within [0, 1]")
    positives = golden.get("positive_cases")
    if not isinstance(positives, list) or not positives:
        raise InputError("golden positive_cases must be a non-empty list")
    negatives = golden.get("negative_cases")
    if not isinstance(negatives, list):
        raise InputError("golden negative_cases must be a list")

    seen_positive: set[str] = set()
    checked_positives: list[dict] = []
    for idx, case in enumerate(positives):
        if not isinstance(case, dict):
            raise InputError(f"positive_cases[{idx}] must be an object")
        case_id = case.get("id")
        if not isinstance(case_id, str) or not case_id.strip():
            raise InputError(f"positive_cases[{idx}] has no id")
        if case_id in seen_positive:
            raise InputError(f"duplicate positive id {case_id}")
        seen_positive.add(case_id)
        query = case.get("query")
        if not isinstance(query, str) or not query.strip():
            raise InputError(f"positive case {case_id} has no query text")
        expected = case.get("expected_source_ids")
        if not isinstance(expected, list) or not expected:
            raise InputError(f"positive case {case_id} expected_source_ids must be a non-empty list")
        for sid in expected:
            if not isinstance(sid, str) or not sid.strip():
                raise InputError(f"positive case {case_id} has an invalid expected source id")
            if sid not in sources:
                raise InputError(f"positive case {case_id} expected source {sid} is not in manifest sources")
            if sid in missing:
                raise InputError(f"positive case {case_id} expected source {sid} is a missing source")
        checked_positives.append({"id": case_id, "query": query, "expected_source_ids": list(expected)})

    seen_negative: set[str] = set()
    checked_negatives: list[dict] = []
    for idx, case in enumerate(negatives):
        if not isinstance(case, dict):
            raise InputError(f"negative_cases[{idx}] must be an object")
        case_id = case.get("id")
        if not isinstance(case_id, str) or not NEGATIVE_ID_RE.fullmatch(case_id):
            raise InputError(f"negative_cases[{idx}] id must match ^RN-\\d{{2}}$ (got {case_id!r})")
        if case_id in seen_negative:
            raise InputError(f"duplicate negative id {case_id}")
        seen_negative.add(case_id)
        kind = case.get("kind")
        if kind not in NEGATIVE_KINDS:
            raise InputError(f"negative case {case_id} has invalid kind {kind!r}")
        query = case.get("query")
        if not isinstance(query, str) or not query.strip():
            raise InputError(f"negative case {case_id} has no query text")
        forbidden = case.get("forbidden_source_ids")
        if not isinstance(forbidden, list) or any(
            not isinstance(item, str) or not item.strip() for item in forbidden
        ):
            raise InputError(f"negative case {case_id} forbidden_source_ids must be a list of strings")
        checked_negatives.append(
            {
                "id": case_id,
                "kind": kind,
                "query": query,
                "forbidden_source_ids": list(forbidden),
            }
        )

    return {
        "top_k": top_k,
        "threshold": threshold,
        "positives": checked_positives,
        "negatives": checked_negatives,
    }


def _top_source_ids(top_hits: list[dict]) -> list[str]:
    seen: list[str] = []
    for hit in top_hits:
        source_id = hit.get("source_id")
        if isinstance(source_id, str) and source_id not in seen:
            seen.append(source_id)
    return seen


def run(args) -> int:
    golden_path = _resolve(args.golden)
    index_path = _resolve(args.index)
    cleaned_dir = _resolve(args.cleaned)
    manifest_path = _resolve(args.manifest)
    config_path = _resolve(args.config)
    out_path = _resolve(args.out)

    sources, missing = _load_manifest(manifest_path)
    golden_doc = _load_json(golden_path, "golden")
    golden = _validate_golden(golden_doc, sources, missing)
    top_k = golden["top_k"]
    threshold = golden["threshold"]

    search_limit = int(args.search_limit)
    if search_limit < top_k:
        raise InputError(f"--search-limit ({search_limit}) must be >= golden top_k ({top_k})")

    chunk_sources = _load_chunk_sources(cleaned_dir / "chunks.jsonl")

    if not index_path.is_file():
        raise InputError(f"index not found: {index_path}")
    try:
        index = RetrievalIndex.open(str(index_path), config_path=str(config_path))
    except Exception as exc:  # noqa: BLE001 - report as input error
        raise InputError(f"cannot open retrieval index: {exc}") from exc

    try:
        meta = index.meta
        try:
            index_digest = str(meta["index_digest"])
            index_chunks = int(meta["chunks"])
            index_sources = int(meta["sources"])
        except (KeyError, TypeError, ValueError) as exc:
            raise InputError("index meta is missing index_digest/chunks/sources") from exc

        counters = {"hits_checked": 0, "unresolved": 0, "missing_source_hits": 0}

        def check_resolution(hit: dict) -> None:
            counters["hits_checked"] += 1
            source_id = hit.get("source_id")
            chunk_id = hit.get("chunk_id")
            if isinstance(source_id, str) and source_id in missing:
                counters["missing_source_hits"] += 1
            resolved = (
                isinstance(source_id, str)
                and source_id in sources
                and source_id not in missing
                and isinstance(chunk_id, str)
                and chunk_id in chunk_sources
                and chunk_sources[chunk_id] == source_id
            )
            if not resolved:
                counters["unresolved"] += 1

        results: list[dict] = []
        hits = 0
        for case in golden["positives"]:
            hits_all = index.search(case["query"], limit=search_limit)
            for hit in hits_all:
                check_resolution(hit)
            top_hits = [
                {
                    "rank": int(hit["rank"]),
                    "chunk_id": str(hit["chunk_id"]),
                    "source_id": str(hit["source_id"]),
                    "score": round(float(hit["score"]), 6),
                }
                for hit in hits_all[:top_k]
            ]
            top_source_ids = _top_source_ids(top_hits)
            hit_flag = bool(set(case["expected_source_ids"]) & set(top_source_ids))
            hits += int(hit_flag)
            results.append(
                {
                    "id": case["id"],
                    "top_source_ids": top_source_ids,
                    "top_hits": top_hits,
                    "hit": hit_flag,
                }
            )

        negative_results: list[dict] = []
        for case in golden["negatives"]:
            hits_all = index.search(case["query"], limit=search_limit)
            for hit in hits_all:
                check_resolution(hit)
            top_hits = hits_all[:top_k]
            top_source_ids = _top_source_ids(top_hits)
            fabricated = sorted(
                {
                    str(hit["source_id"])
                    for hit in hits_all
                    if hit.get("source_id") not in sources or hit.get("source_id") in missing
                }
            )
            forbidden = set(case["forbidden_source_ids"])
            forbidden_hit = any(hit.get("source_id") in forbidden for hit in hits_all)
            negative_results.append(
                {
                    "id": case["id"],
                    "kind": case["kind"],
                    "top_source_ids": top_source_ids,
                    "fabricated_source_ids": fabricated,
                    "forbidden_hit": forbidden_hit,
                }
            )
    finally:
        index.close()

    queries = len(golden["positives"])
    recall = round(hits / queries, 4) if queries else 0.0
    threshold_met = bool(recall >= threshold)
    hits_checked = counters["hits_checked"]
    unresolved = counters["unresolved"]
    missing_source_hits = counters["missing_source_hits"]
    percent_resolved = (
        round(100.0 * (hits_checked - unresolved) / hits_checked, 2) if hits_checked else 0.0
    )
    fabricated_count = sum(len(item["fabricated_source_ids"]) for item in negative_results)
    forbidden_cases = sum(1 for item in negative_results if item["forbidden_hit"])
    negatives_passed = fabricated_count == 0 and forbidden_cases == 0

    doc = {
        "schema_version": "1.0",
        "baseline_id": "retrieval-v0",
        "queries": queries,
        "top_k": top_k,
        "hits": hits,
        "recall_at_5": recall,
        "threshold_recall_at_5": threshold,
        "threshold_met": threshold_met,
        "index": {
            "index_digest": index_digest,
            "chunks": index_chunks,
            "sources": index_sources,
        },
        "source_resolution": {
            "hits_checked": hits_checked,
            "unresolved": unresolved,
            "missing_source_hits": missing_source_hits,
            "percent_resolved": percent_resolved,
        },
        "negatives": {
            "queries": len(golden["negatives"]),
            "fabricated_source_count": fabricated_count,
            "forbidden_source_hit_cases": forbidden_cases,
            "passed": negatives_passed,
        },
        "results": results,
        "negative_results": negative_results,
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"queries={queries}")
    print(f"hits={hits}/{queries}")
    print(f"recall_at_5={recall:.4f}")
    print(f"threshold_met={'true' if threshold_met else 'false'}")
    print(f"hits_checked={hits_checked} unresolved={unresolved} missing_source_hits={missing_source_hits}")
    print(f"percent_resolved={percent_resolved}")
    print(f"negatives_passed={'true' if negatives_passed else 'false'}")
    print(f"out={args.out}")

    success = threshold_met and unresolved == 0 and missing_source_hits == 0 and negatives_passed
    return 0 if success else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Evaluate the local retrieval index against the golden set "
            "(recall@5, source resolution, negative / fabrication checks)."
        )
    )
    parser.add_argument("--golden", default=DEFAULT_GOLDEN, help=f"golden JSON (default: {DEFAULT_GOLDEN})")
    parser.add_argument("--index", default=DEFAULT_INDEX, help=f"SQLite index (default: {DEFAULT_INDEX})")
    parser.add_argument("--cleaned", default=DEFAULT_CLEANED, help=f"cleaned dir with chunks.jsonl (default: {DEFAULT_CLEANED})")
    parser.add_argument("--manifest", default=DEFAULT_MANIFEST, help=f"source manifest JSON (default: {DEFAULT_MANIFEST})")
    parser.add_argument("--config", default=DEFAULT_CONFIG, help=f"cleaning config YAML (default: {DEFAULT_CONFIG})")
    parser.add_argument("--out", default=DEFAULT_OUT, help=f"output JSON path (default: {DEFAULT_OUT})")
    parser.add_argument(
        "--search-limit",
        type=int,
        default=DEFAULT_SEARCH_LIMIT,
        help=f"hits requested per query; must be >= top_k (default: {DEFAULT_SEARCH_LIMIT})",
    )
    args = parser.parse_args(argv)
    try:
        return run(args)
    except InputError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # noqa: BLE001 - CLI contract: ERROR: + non-zero exit
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
