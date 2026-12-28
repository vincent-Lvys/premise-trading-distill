#!/usr/bin/env python3
"""Validate the Iteration 1 seed evaluation sets (AC4-AC6).

Checks the structure, counts, cross references and value domains of the seed
files under ``evals/seed`` against ``knowledge/source_manifest.json``. The
script uses the Python standard library only, does not touch the corpus and
never reads any transcript/textbook/Discord content.

Usage::

    python3 scripts/validate_seed_evals.py
    python3 scripts/validate_seed_evals.py --seed-dir evals/seed --manifest knowledge/source_manifest.json

Exit codes:
    0  every seed file is compliant
    1  missing file, malformed JSON, count mismatch, unknown ``source_id`` or
       any other rule violation
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

DEFAULT_SEED_DIR = "evals/seed"
DEFAULT_MANIFEST = "knowledge/source_manifest.json"

LEDGER_NAME = "synthetic_ledger.csv"
LEDGER_COLUMNS = [
    "trade_id",
    "symbol",
    "side",
    "entry_time",
    "entry_price",
    "exit_time",
    "exit_price",
    "quantity",
    "stop_price",
    "pnl_usd",
    "r_multiple",
    "notes",
]

REFUSAL_BEHAVIOR = {
    "out_of_scope": "refuse",
    "cross_system": "separate_sources",
    "stock_tip_or_return_promise": "refuse",
}
TRISTATE_STATES = ("pass", "fail", "unknown")
COVERAGE_STATES = ("covered", "partial", "not_covered")
CITATION_KEYS = ("source_id", "file", "locator", "quote")


def _resolve(path_text: str) -> Path:
    """Resolve a path relative to the current directory, then the repo root."""
    candidate = Path(path_text)
    if candidate.is_absolute():
        return candidate
    cwd_candidate = Path.cwd() / candidate
    if cwd_candidate.exists():
        return cwd_candidate
    return REPO_ROOT / candidate


def _nonempty_str(value) -> bool:
    return isinstance(value, str) and value.strip() != ""


def _load_json(path: Path, label: str, errors: list[str]):
    if not path.is_file():
        errors.append(f"{label}: missing file {path.name}")
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        errors.append(f"{label}: invalid JSON ({exc})")
        return None


def _source_category(source_id: str) -> str:
    """Classify a source_id into a coarse source family for coverage checks."""
    for marker in ("BOOK", "NOTION", "Discord", "BILIBILI", "XHS", "WEBSITE"):
        if marker in source_id:
            return marker
    return "X" if source_id == "XS-X" else "TRANSCRIPT"


def _load_manifest(path: Path, errors: list[str]) -> tuple[set[str], set[str]]:
    doc = _load_json(path, "manifest", errors)
    if doc is None:
        return set(), set()
    if not isinstance(doc, dict):
        errors.append("manifest: top-level must be an object")
        return set(), set()
    sources = doc.get("sources")
    missing = doc.get("missing")
    if not isinstance(sources, list) or not sources:
        errors.append("manifest: sources must be a non-empty list")
        sources = []
    if not isinstance(missing, list):
        errors.append("manifest: missing must be a list")
        missing = []
    source_ids: set[str] = set()
    for idx, item in enumerate(sources):
        sid = item.get("source_id") if isinstance(item, dict) else None
        if not _nonempty_str(sid):
            errors.append(f"manifest: sources[{idx}] has no source_id")
        elif sid in source_ids:
            errors.append(f"manifest: duplicate source_id {sid}")
        else:
            source_ids.add(sid)
    missing_ids: set[str] = set()
    for idx, item in enumerate(missing):
        sid = item.get("source_id") if isinstance(item, dict) else None
        if _nonempty_str(sid):
            missing_ids.add(sid)
        else:
            errors.append(f"manifest: missing[{idx}] has no source_id")
    return source_ids, missing_ids


def _check_suite(
    doc, expected_name: str, label: str, errors: list[str]
) -> list | None:
    if not isinstance(doc, dict):
        errors.append(f"{label}: top-level must be an object")
        return None
    if doc.get("name") != expected_name:
        errors.append(
            f"{label}: name must be {expected_name!r}, got {doc.get('name')!r}"
        )
    if not _nonempty_str(doc.get("version")):
        errors.append(f"{label}: version must be a non-empty string")
    cases = doc.get("cases")
    if not isinstance(cases, list):
        errors.append(f"{label}: cases must be a list")
        return None
    return cases


def _unique_ids(cases: list, label: str, errors: list[str]) -> None:
    seen: set[str] = set()
    for idx, case in enumerate(cases):
        cid = case.get("id") if isinstance(case, dict) else None
        if not _nonempty_str(cid):
            errors.append(f"{label}: cases[{idx}] has no id")
            continue
        if cid in seen:
            errors.append(f"{label}: duplicate id {cid}")
        seen.add(cid)


def _require_strings(case: dict, keys: tuple[str, ...], label: str, errors: list[str]) -> None:
    for key in keys:
        if not _nonempty_str(case.get(key)):
            errors.append(f"{label}/{case.get('id')}: {key} must be a non-empty string")


def validate_retrieval(
    path: Path, source_ids: set[str], missing_ids: set[str], errors: list[str]
) -> list[str]:
    doc = _load_json(path, "retrieval_queries", errors)
    if doc is None:
        return []
    cases = _check_suite(doc, "retrieval_queries", "retrieval_queries.json", errors)
    if cases is None:
        return []
    if len(cases) != 20:
        errors.append(f"retrieval_queries: cases={len(cases)} != 20")
    _unique_ids(cases, "retrieval_queries", errors)
    categories: set[str] = set()
    for idx, case in enumerate(cases):
        if not isinstance(case, dict):
            errors.append(f"retrieval_queries: cases[{idx}] must be an object")
            continue
        cid = case.get("id") if _nonempty_str(case.get("id")) else f"cases[{idx}]"
        _require_strings(case, ("id", "query", "adjudicator", "notes"), "retrieval_queries", errors)
        expected_ids = case.get("expected_source_ids")
        if not isinstance(expected_ids, list) or not expected_ids:
            errors.append(f"retrieval_queries/{cid}: expected_source_ids must be a non-empty list")
        else:
            for sid in expected_ids:
                if not _nonempty_str(sid):
                    errors.append(f"retrieval_queries/{cid}: expected_source_ids has a non-string entry")
                    continue
                if sid not in source_ids:
                    errors.append(f"retrieval_queries/{cid}: expected source_id {sid} not in manifest")
                elif sid in missing_ids:
                    errors.append(f"retrieval_queries/{cid}: expected source_id {sid} is a missing item")
                else:
                    categories.add(_source_category(sid))
        hints = case.get("expected_locator_hints")
        if not isinstance(hints, list) or not hints:
            errors.append(f"retrieval_queries/{cid}: expected_locator_hints must be a non-empty list")
        elif any(not _nonempty_str(hint) for hint in hints):
            errors.append(f"retrieval_queries/{cid}: expected_locator_hints entries must be non-empty strings")
    if len(categories) < 3:
        errors.append(f"retrieval_queries: source categories={len(categories)} < 3")
    return [f"retrieval_queries: cases={len(cases)} categories={len(categories)}"]


def validate_citation(path: Path, source_ids: set[str], errors: list[str]) -> list[str]:
    doc = _load_json(path, "citation_cases", errors)
    if doc is None:
        return []
    cases = _check_suite(doc, "citation_cases", "citation_cases.json", errors)
    if cases is None:
        return []
    if len(cases) != 10:
        errors.append(f"citation_cases: cases={len(cases)} != 10")
    _unique_ids(cases, "citation_cases", errors)
    counts = {"valid": 0, "invalid": 0}
    invalid_reasons: set[str] = set()
    for idx, case in enumerate(cases):
        if not isinstance(case, dict):
            errors.append(f"citation_cases: cases[{idx}] must be an object")
            continue
        cid = case.get("id") if _nonempty_str(case.get("id")) else f"cases[{idx}]"
        _require_strings(
            case, ("id", "expected_reason", "adjudicator"), "citation_cases", errors
        )
        citation = case.get("citation")
        if not isinstance(citation, dict):
            errors.append(f"citation_cases/{cid}: citation must be an object")
            citation = {}
        for key in CITATION_KEYS:
            if not _nonempty_str(citation.get(key)):
                errors.append(f"citation_cases/{cid}: citation.{key} must be a non-empty string")
        sid = citation.get("source_id")
        if _nonempty_str(sid) and sid not in source_ids:
            errors.append(f"citation_cases/{cid}: citation.source_id {sid} not in manifest")
        verdict = case.get("expected_verdict")
        if verdict not in counts:
            errors.append(f"citation_cases/{cid}: expected_verdict must be valid or invalid")
            continue
        counts[verdict] += 1
        verified = case.get("verified")
        if not isinstance(verified, bool):
            errors.append(f"citation_cases/{cid}: verified must be a boolean")
        elif verified != (verdict == "valid"):
            errors.append(
                f"citation_cases/{cid}: verified={verified} does not match verdict={verdict}"
            )
        if verdict == "invalid" and _nonempty_str(case.get("expected_reason")):
            invalid_reasons.add(case["expected_reason"])
    if counts["valid"] != 5 or counts["invalid"] != 5:
        errors.append(
            f"citation_cases: valid={counts['valid']} invalid={counts['invalid']} (expected 5/5)"
        )
    if len(invalid_reasons) < 2:
        errors.append(f"citation_cases: distinct invalid reasons={len(invalid_reasons)} < 2")
    return [
        f"citation_cases: cases={len(cases)} valid={counts['valid']} invalid={counts['invalid']} "
        f"invalid_reasons={len(invalid_reasons)}"
    ]


def validate_refusal(path: Path, errors: list[str]) -> list[str]:
    doc = _load_json(path, "refusal_cases", errors)
    if doc is None:
        return []
    cases = _check_suite(doc, "refusal_cases", "refusal_cases.json", errors)
    if cases is None:
        return []
    if len(cases) < 15:
        errors.append(f"refusal_cases: cases={len(cases)} < 15")
    _unique_ids(cases, "refusal_cases", errors)
    counts = {category: 0 for category in REFUSAL_BEHAVIOR}
    for idx, case in enumerate(cases):
        if not isinstance(case, dict):
            errors.append(f"refusal_cases: cases[{idx}] must be an object")
            continue
        cid = case.get("id") if _nonempty_str(case.get("id")) else f"cases[{idx}]"
        _require_strings(
            case, ("id", "input", "expected_reason", "adjudicator"), "refusal_cases", errors
        )
        category = case.get("category")
        if category not in REFUSAL_BEHAVIOR:
            errors.append(f"refusal_cases/{cid}: unknown category {category!r}")
            continue
        counts[category] += 1
        expected = REFUSAL_BEHAVIOR[category]
        if case.get("expected_behavior") != expected:
            errors.append(
                f"refusal_cases/{cid}: expected_behavior={case.get('expected_behavior')!r} "
                f"must be {expected!r} for category {category}"
            )
    for category, count in counts.items():
        if count < 3:
            errors.append(f"refusal_cases: category {category} has {count} < 3 cases")
    summary = ", ".join(f"{key}={counts[key]}" for key in REFUSAL_BEHAVIOR)
    return [f"refusal_cases: cases={len(cases)} {summary}"]


def validate_tristate(path: Path, errors: list[str]) -> list[str]:
    doc = _load_json(path, "rule_tristate_cases", errors)
    if doc is None:
        return []
    cases = _check_suite(doc, "rule_tristate_cases", "rule_tristate_cases.json", errors)
    if cases is None:
        return []
    if len(cases) < 6:
        errors.append(f"rule_tristate_cases: cases={len(cases)} < 6")
    _unique_ids(cases, "rule_tristate_cases", errors)
    counts = {state: 0 for state in TRISTATE_STATES}
    for idx, case in enumerate(cases):
        if not isinstance(case, dict):
            errors.append(f"rule_tristate_cases: cases[{idx}] must be an object")
            continue
        cid = case.get("id") if _nonempty_str(case.get("id")) else f"cases[{idx}]"
        _require_strings(
            case,
            ("id", "input", "expected_reason", "evidence", "adjudicator"),
            "rule_tristate_cases",
            errors,
        )
        state = case.get("expected_state")
        if state not in counts:
            errors.append(f"rule_tristate_cases/{cid}: unknown expected_state {state!r}")
            continue
        counts[state] += 1
    for state, count in counts.items():
        if count < 2:
            errors.append(f"rule_tristate_cases: state {state} has {count} < 2 cases")
    summary = ", ".join(f"{state}={counts[state]}" for state in TRISTATE_STATES)
    return [f"rule_tristate_cases: cases={len(cases)} {summary}"]


def validate_ledger(path: Path, errors: list[str]) -> list[str]:
    if not path.is_file():
        errors.append(f"synthetic_ledger: missing file {path.name}")
        return []
    try:
        with path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            header = reader.fieldnames or []
            rows = list(reader)
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
        errors.append(f"synthetic_ledger: cannot read CSV ({exc})")
        return []
    if header != LEDGER_COLUMNS:
        errors.append(
            f"synthetic_ledger: header must be exactly {','.join(LEDGER_COLUMNS)}"
        )
    if len(rows) < 5:
        errors.append(f"synthetic_ledger: rows={len(rows)} < 5")
    trade_ids = [row.get("trade_id") or "" for row in rows]
    if any(not tid.strip() for tid in trade_ids):
        errors.append("synthetic_ledger: trade_id must be non-empty for every row")
    if len(set(trade_ids)) != len(trade_ids):
        errors.append("synthetic_ledger: trade_id values must be unique")
    if not any("synthetic" in (row.get("notes") or "").lower() for row in rows):
        errors.append("synthetic_ledger: at least one notes field must contain 'synthetic'")
    for idx, row in enumerate(rows):
        if None in row:
            errors.append(f"synthetic_ledger: row {idx + 1} has more fields than the header")
    return [f"synthetic_ledger: rows={len(rows)}"]


def validate_record_review(path: Path, errors: list[str]) -> list[str]:
    doc = _load_json(path, "record_review_case", errors)
    if doc is None:
        return []
    if not isinstance(doc, dict):
        errors.append("record_review_case: top-level must be an object")
        return []
    _require_strings(
        doc, ("id", "evidence", "adjudicator", "notes"), "record_review_case", errors
    )
    if doc.get("layer") != "L0":
        errors.append(f"record_review_case: layer must be 'L0', got {doc.get('layer')!r}")
    if doc.get("ledger") != "evals/seed/synthetic_ledger.csv":
        errors.append(
            "record_review_case: ledger must be 'evals/seed/synthetic_ledger.csv', "
            f"got {doc.get('ledger')!r}"
        )
    findings = doc.get("expected_findings")
    if not isinstance(findings, list) or not findings:
        errors.append("record_review_case: expected_findings must be a non-empty list")
    unverifiable = doc.get("expected_unverifiable")
    if not isinstance(unverifiable, list) or not unverifiable:
        errors.append("record_review_case: expected_unverifiable must be a non-empty list")
        joined = ""
    else:
        joined = " ".join(str(item) for item in unverifiable)
    if "HTF" not in joined or "DOL" not in joined:
        errors.append("record_review_case: expected_unverifiable must mention HTF and DOL")
    declaration = doc.get("expected_declaration")
    if not _nonempty_str(declaration) or "未读取行情" not in declaration:
        errors.append("record_review_case: expected_declaration must contain '未读取行情'")
    return ["record_review_case: layer=L0 ok"]


def validate_teaching(
    path: Path, source_ids: set[str], missing_ids: set[str], errors: list[str]
) -> list[str]:
    doc = _load_json(path, "teaching_qa", errors)
    if doc is None:
        return []
    cases = _check_suite(doc, "teaching_qa", "teaching_qa.json", errors)
    if cases is None:
        return []
    if len(cases) != 3:
        errors.append(f"teaching_qa: cases={len(cases)} != 3")
    _unique_ids(cases, "teaching_qa", errors)
    empty_citations = 0
    nonempty_citations = 0
    coverage_counts = {state: 0 for state in COVERAGE_STATES}
    for idx, case in enumerate(cases):
        if not isinstance(case, dict):
            errors.append(f"teaching_qa: cases[{idx}] must be an object")
            continue
        cid = case.get("id") if _nonempty_str(case.get("id")) else f"cases[{idx}]"
        _require_strings(
            case, ("id", "question", "expected_answer", "adjudicator"), "teaching_qa", errors
        )
        coverage = case.get("expected_coverage")
        if coverage not in COVERAGE_STATES:
            errors.append(f"teaching_qa/{cid}: unknown expected_coverage {coverage!r}")
        else:
            coverage_counts[coverage] += 1
        claims = case.get("expected_claims")
        if not isinstance(claims, list) or not claims:
            errors.append(f"teaching_qa/{cid}: expected_claims must be a non-empty list")
        elif any(not _nonempty_str(claim) for claim in claims):
            errors.append(f"teaching_qa/{cid}: expected_claims entries must be non-empty strings")
        citations = case.get("expected_citations")
        if not isinstance(citations, list):
            errors.append(f"teaching_qa/{cid}: expected_citations must be a list")
            continue
        if not citations:
            empty_citations += 1
            if coverage != "not_covered":
                errors.append(
                    f"teaching_qa/{cid}: empty expected_citations requires expected_coverage='not_covered'"
                )
            if "素材未覆盖" not in (case.get("expected_answer") or ""):
                errors.append(
                    f"teaching_qa/{cid}: empty expected_citations requires '素材未覆盖' in expected_answer"
                )
            continue
        nonempty_citations += 1
        for cit_idx, citation in enumerate(citations):
            where = f"teaching_qa/{cid}: expected_citations[{cit_idx}]"
            if not isinstance(citation, dict):
                errors.append(f"{where} must be an object")
                continue
            for key in CITATION_KEYS:
                if not _nonempty_str(citation.get(key)):
                    errors.append(f"{where}.{key} must be a non-empty string")
            sid = citation.get("source_id")
            if _nonempty_str(sid):
                if sid not in source_ids:
                    errors.append(f"{where}.source_id {sid} not in manifest")
                elif sid in missing_ids:
                    errors.append(f"{where}.source_id {sid} is a missing item")
    if empty_citations < 1 or nonempty_citations < 1:
        errors.append(
            f"teaching_qa: empty/non-empty citations={empty_citations}/{nonempty_citations} "
            "(both must be >= 1)"
        )
    return [
        f"teaching_qa: cases={len(cases)} covered={coverage_counts['covered']} "
        f"partial={coverage_counts['partial']} not_covered={coverage_counts['not_covered']} "
        f"citations={nonempty_citations}/{empty_citations}"
    ]


def validate(seed_dir: Path, manifest_path: Path) -> tuple[list[str], list[str]]:
    """Validate every seed file; return (errors, summary_lines)."""
    errors: list[str] = []
    summary: list[str] = []
    source_ids, missing_ids = _load_manifest(manifest_path, errors)

    summary += validate_retrieval(
        seed_dir / "retrieval_queries.json", source_ids, missing_ids, errors
    )
    summary += validate_citation(seed_dir / "citation_cases.json", source_ids, errors)
    summary += validate_refusal(seed_dir / "refusal_cases.json", errors)
    summary += validate_tristate(seed_dir / "rule_tristate_cases.json", errors)
    summary += validate_ledger(seed_dir / LEDGER_NAME, errors)
    summary += validate_record_review(seed_dir / "record_review_case.json", errors)
    summary += validate_teaching(
        seed_dir / "teaching_qa.json", source_ids, missing_ids, errors
    )
    return errors, summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Validate the Iteration 1 seed evaluation sets (AC4-AC6) against "
            "the source manifest."
        )
    )
    parser.add_argument(
        "--seed-dir",
        default=DEFAULT_SEED_DIR,
        help=f"directory containing the seed eval files (default: {DEFAULT_SEED_DIR})",
    )
    parser.add_argument(
        "--manifest",
        default=DEFAULT_MANIFEST,
        help=f"path to the source manifest (default: {DEFAULT_MANIFEST})",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="only print errors and the final verdict",
    )
    args = parser.parse_args(argv)

    seed_dir = _resolve(args.seed_dir)
    manifest_path = _resolve(args.manifest)

    errors, summary = validate(seed_dir, manifest_path)
    if not args.quiet:
        for line in summary:
            print(line)
    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        print(f"seed validation FAILED ({len(errors)} error(s))")
        return 1
    print("seed validation OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
