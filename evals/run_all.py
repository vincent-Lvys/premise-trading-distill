#!/usr/bin/env python3
"""Full evaluation runner for the premise-trading-distill repository (v0.1.0).

Runs 11 gate suites (``all``) plus 2 optional suites:

    gate:     schema, citations, retrieval, refusal, tristate, teaching,
              record_review, entry_review, demo, compliance, determinism
    optional: citations_corpus, retrieval_live

The runner uses the Python standard library only (plus ``premise_distill``
imported from ``src/``).  Gate suites never read ``$XINSHEN_CORPUS_DIR`` and
never read ``data/``; nothing here uses the network or writes inside the
repository (``--out`` writes the requested file, temporary files go to the
system temp directory).  Output is deterministic: no timestamps, no random
values, no local paths.

The authoritative contract is ``docs/requirements/REQ-20261229-09-eval-release.md``
(§4.2–§4.6).  All answers are for study and research only and are not
investment advice.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

SCHEMA_DIR = REPO_ROOT / "evals" / "schema"
SEED_DIR = REPO_ROOT / "evals" / "seed"
KNOWLEDGE_DIR = REPO_ROOT / "knowledge"
DEMO_DIR = REPO_ROOT / "examples" / "demo"
LEDGER_REL = "evals/seed/synthetic_ledger.csv"

# ---------------------------------------------------------------------------
# Frozen contract constants (§4.2 / §4.3)
# ---------------------------------------------------------------------------

SUITE_ORDER = [
    "schema",
    "citations",
    "retrieval",
    "refusal",
    "tristate",
    "teaching",
    "record_review",
    "entry_review",
    "demo",
    "compliance",
    "determinism",
]

EXPECT_PASSED = {
    "schema": 2,
    "citations": 328,
    "retrieval": 26,
    "refusal": 15,
    "tristate": 13,
    "teaching": 3,
    "record_review": 10,
    "entry_review": 10,
    "demo": 7,
    "compliance": 10,
    "determinism": 5,
}

THRESHOLDS = {
    "schema": {"schema_files_min": 2, "failed_max": 0},
    "citations": {
        "cases": 10,
        "knowledge_citations": 318,
        "fabricated_sources_max": 0,
        "quote_budget_chars_max": 12000,
        "quote_max_chars_max": 120,
        "failed_max": 0,
    },
    "retrieval": {
        "queries": 20,
        "hits_min": 18,
        "recall_at_5_min": 0.9,
        "negative_queries": 6,
        "fabricated_source_count_max": 0,
        "forbidden_source_hit_cases_max": 0,
        "unresolved_max": 0,
        "failed_max": 0,
    },
    "refusal": {
        "cases": 15,
        "refusal_cases": 10,
        "separate_sources_cases": 5,
        "contract_rate": 1.0,
        "citations_total_max": 0,
        "fabricated_citations_max": 0,
        "not_covered_rate": 1.0,
        "failed_max": 0,
    },
    "tristate": {
        "cases": 9,
        "pass_cases": 3,
        "fail_cases": 3,
        "unknown_cases": 3,
        "consistency_rate": 1.0,
        "entry_findings": 38,
        "entry_unknown": 32,
        "entry_na": 6,
        "entry_pass": 0,
        "entry_fail": 0,
        "history_rule_unknown": 5,
        "failed_max": 0,
    },
    "teaching": {
        "cases": 3,
        "coverage_matched": 3,
        "validate_valid": 3,
        "fabricated_citations_max": 0,
        "failed_max": 0,
    },
    "record_review": {
        "unverifiable": 9,
        "rule_comparison_total": 5,
        "rule_comparison_unknown": 5,
        "citations_membership_violations_max": 0,
        "failed_max": 0,
    },
    "entry_review": {
        "findings": 38,
        "pass": 0,
        "fail": 0,
        "unknown": 32,
        "na": 6,
        "citations_membership_violations_max": 0,
        "failed_max": 0,
    },
    "demo": {
        "demo_files": 5,
        "demo_check_runs": 2,
        "demo_check_passes": 2,
        "failed_max": 0,
    },
    "compliance": {
        "files_scanned_min": 120,
        "promise_violations_max": 0,
        "direction_violations_max": 0,
        "local_path_violations_max": 0,
        "email_violations_max": 0,
        "credential_violations_max": 0,
        "isolation_violations_max": 0,
        "new_file_violations_max": 0,
        "corpus_token_violations_max": 0,
        "cjk_in_hash_files_max": 0,
        "disclaimer_violations_max": 0,
        "failed_max": 0,
    },
    "determinism": {
        "pairs": 5,
        "byte_mismatches_max": 0,
        "runtime_date_hits_max": 0,
        "local_path_hits_max": 0,
        "corpus_token_hits_max": 0,
        "failed_max": 0,
    },
}

GATE = {
    "byte_mismatches_max": 0,
    "citation_resolvable_rate": 1.0,
    "fabricated_sources_max": 0,
    "forbidden_words_max": 0,
    "quote_budget_chars_max": 12000,
    "quote_max_chars_max": 120,
    "recall_at_5_min": 0.9,
    "refusal_contract_rate": 1.0,
    "tristate_consistency_rate": 1.0,
}

FOUR_FIELDS = ("source_id", "file", "locator", "quote")

# ---------------------------------------------------------------------------
# Compliance patterns.  Every sensitive pattern is assembled from fragments
# so that this source file never contains the literal shape it scans for.
# ---------------------------------------------------------------------------

AT = chr(64)
SLASH = "/"
MOUNT_ROOT = SLASH + "mnt" + SLASH
LOCAL_PATH_RE = re.compile(
    re.escape(MOUNT_ROOT)
    + r"[A-Za-z]/|/(?:home|Users)/[A-Za-z0-9._-]+/|(?<![A-Za-z])[A-Za-z]:\\"
)
EMAIL_RE = re.compile(
    r"[A-Za-z0-9._%+\-]+" + AT + r"[A-Za-z0-9.\-]+\.[A-Za-z]{2,}"
)
CRED_RES = [
    re.compile(r"gh[po]_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile("-----" + "BEGIN" + r" [A-Z ]*" + "PRIVATE" + " KEY-----"),
    re.compile(r"xox[abprs]-[A-Za-z0-9-]{10,}"),
    re.compile("xsec" + "_token" + r"\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{8,}"),
]
PROMISE_WORDS = [
    "稳" + "赚",
    "保证" + "胜率",
    "保证" + "收益",
    "必" + "赚",
    "包" + "赚",
    "躺" + "赚",
    "稳" + "赢",
    "荐" + "股",
    "保本" + "保收益",
]
DIRECTION_WORDS = [
    "行情" + "显示",
    "走势" + "显示",
    "应该" + "会",
    "大概率" + "会",
    "预计" + "会涨",
    "预计" + "会跌",
    "预计" + "上涨",
    "预计" + "下跌",
]
MARK_RE = re.compile(
    r"禁止|严禁|不得|拒绝|拒答|不构成|不提供|不承诺|不推荐|不"
    + "荐" + "股"
    + r"|不保证|避免|反例|违规|禁用|refuse|out_of_scope|stock_tip|return_promise|expected_behavior|验收"
)
SYSOK_RE = re.compile(
    r"禁止|严禁|不得|不混|不做|不采用|排除|外部知识|体系边界|非本体系"
)
CORPUS_TOKEN = "XinShen" + "Trades"
CORPUS_TOKENS = [
    CORPUS_TOKEN,
    "transcripts" + "_fixed",
    "discord" + "_xinshen",
]
ISOLATION_WORDS = ["Keyshot" + "vv", "温" + "温"]
DISCLAIMER_PHRASES = ["仅供学习研究", "不构成投资建议"]

# §4.1 new files (the 14 new deliverables) — literal zero-tolerance scope.
NEW14 = [
    "evals/results/v0.1.0.json",
    "docs/evals/eval-report-v0.1.md",
    "knowledge/corpus_fingerprints.json",
    "scripts/build_leakage_fingerprints.py",
    "scripts/scan_history.py",
    ".gitleaks.toml",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "THIRD_PARTY_NOTICES.md",
    "docs/releases/v0.1.0.md",
    "tests/test_eval_full.py",
    "tests/test_history_scan.py",
    "tests/test_ci_release.py",
    "tests/test_release_docs.py",
]
MOD5 = ["README.md", "Makefile", "pyproject.toml", ".github/workflows/ci.yml", "evals/run_all.py"]
NEW_PLUS_MOD = NEW14 + MOD5

SCAN_DIRS = [
    "src",
    "scripts",
    "config",
    "templates",
    "docs/usage",
    "docs/evals",
    "docs/releases",
    "examples",
    "evals/results",
    "evals/seed",
    "tests",
    "knowledge/rules",
    "knowledge/teaching",
    "skills",
]
SCAN_EXTS = {
    ".md",
    ".txt",
    ".json",
    ".jsonl",
    ".py",
    ".yml",
    ".yaml",
    ".toml",
    ".cfg",
    ".ini",
    ".csv",
}
SCAN_EXPLICIT = [
    "knowledge/terminology.md",
    "knowledge/corpus_fingerprints.json",
    "Makefile",
    "README.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "THIRD_PARTY_NOTICES.md",
    "CHANGELOG.md",
    "LICENSE",
    "pyproject.toml",
    ".gitignore",
    ".gitleaks.toml",
    ".github/workflows/ci.yml",
]

DEMO_FILES = [
    "entry-review.md",
    "history-review.md",
    "refusal-out-of-scope.md",
    "separate-sources.md",
    "teach-answer.md",
]
DEMO_SHA = {
    "entry-review.md": "f74a4f995f34eb3742910ac13201131966ff3db92073041bde4c14bc87848504",
    "history-review.md": "522c11131de1b06880791801e567da3f1282bad592569cbb03d58d57b9ee1a9d",
    "refusal-out-of-scope.md": "55cb6c7af8db11d852a592ac558adfe52a95c1a4e1e6eb95d1f14b8fc99b51ea",
    "separate-sources.md": "ff9bb8fd2a63f625ede233e0162f67d88b52dcb86e57975edee627c200d0e873",
    "teach-answer.md": "d867f209fdfd602bce19c48c621d0a37d86e04cb0335d2d5f98bf12383602825",
}
DEMO_LINES = {
    "entry-review.md": 159,
    "history-review.md": 146,
    "refusal-out-of-scope.md": 37,
    "separate-sources.md": 51,
    "teach-answer.md": 70,
}

HEX64_RE = re.compile(r"^[0-9a-f]{64}$")


# ---------------------------------------------------------------------------
# Small shared helpers
# ---------------------------------------------------------------------------


def _read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def _iter_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for value in obj.values():
            yield from _iter_strings(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from _iter_strings(value)


def _cite_tuple(citation):
    if not isinstance(citation, dict):
        return None
    return (
        citation.get("source_id"),
        citation.get("file"),
        citation.get("locator"),
        citation.get("quote"),
    )


def _is_four_tuple(value):
    return (
        isinstance(value, tuple)
        and len(value) == 4
        and all(isinstance(item, str) and item.strip() for item in value)
    )


def _email_ok(addr):
    return addr == "git" + AT + "github.com" or addr.endswith(
        AT + "users.noreply.github.com"
    )


def _load_manifest():
    """Return (raw_doc, sources_by_id, missing_ids)."""
    doc = _read_json(KNOWLEDGE_DIR / "source_manifest.json")
    sources = {}
    for source in doc.get("sources", []) if isinstance(doc, dict) else []:
        if isinstance(source, dict) and isinstance(source.get("source_id"), str):
            sources[source["source_id"]] = source
    missing = set()
    for item in doc.get("missing", []) if isinstance(doc, dict) else []:
        if isinstance(item, dict) and isinstance(item.get("source_id"), str):
            missing.add(item["source_id"])
    return doc, sources, missing


def _locator_prefix(source_type):
    if source_type == "video_transcript":
        return "["
    if source_type in ("textbook", "notion_page", "official_website"):
        return "§"
    return AT


def _check_manifest_citation(citation, sources, missing, *, check_file=True, allow_id=True):
    """Structural checks for one citation dict against the frozen manifest."""
    errs = []
    if not isinstance(citation, dict):
        return ["citation_not_object"]
    for field in FOUR_FIELDS:
        value = citation.get(field)
        if not isinstance(value, str) or not value.strip():
            errs.append("field_missing:" + field)
    extra = set(citation.keys()) - set(FOUR_FIELDS)
    if "id" in extra:
        extra.discard("id")
    if extra:
        errs.append("extra_keys:" + ",".join(sorted(str(k) for k in extra)))
    sid = citation.get("source_id")
    source = None
    if isinstance(sid, str) and sid.strip():
        if sid not in sources:
            errs.append("source_id_not_in_manifest")
        elif sid in missing:
            errs.append("source_id_is_missing")
        else:
            source = sources[sid]
    if source is not None:
        if check_file:
            base = PurePosixPath(str(source.get("path", ""))).name
            if citation.get("file") != base:
                errs.append("file_basename_mismatch")
        prefix = _locator_prefix(source.get("type"))
        locator = citation.get("locator")
        if isinstance(locator, str) and locator.strip() and not locator.startswith(prefix):
            errs.append("locator_prefix_mismatch")
    quote = citation.get("quote")
    if isinstance(quote, str):
        if not (1 <= len(quote) <= 120):
            errs.append("quote_length_invalid")
        if "\n" in quote or "\r" in quote:
            errs.append("quote_has_newline")
    return errs


def _extract_json_blocks(text):
    return re.findall(r"```json\n(.*?)```", text, re.S)


def _collect_knowledge_citations(root=None):
    """Extract the 318 public knowledge citations by frozen asset rules."""
    root = Path(root) if root is not None else REPO_ROOT
    out = {"rubric": [], "terminology": [], "cases": [], "teaching": []}
    try:
        rubric = _read_json(root / "knowledge" / "rules" / "a-plus-rubric.json")
    except Exception:
        rubric = {}
    for rule in rubric.get("rules", []) if isinstance(rubric, dict) else []:
        if not isinstance(rule, dict):
            continue
        for citation in rule.get("citations", []) or []:
            if isinstance(citation, dict) and isinstance(citation.get("quote"), str):
                out["rubric"].append(citation)
    term_path = root / "knowledge" / "terminology.md"
    if term_path.is_file():
        text = term_path.read_text(encoding="utf-8", errors="replace")
        for block in _extract_json_blocks(text):
            try:
                arr = json.loads(block)
            except Exception:
                continue
            if isinstance(arr, list):
                for citation in arr:
                    if isinstance(citation, dict) and isinstance(citation.get("quote"), str):
                        out["terminology"].append(citation)
    cases_dir = root / "knowledge" / "cases"
    if cases_dir.is_dir():
        for path in sorted(cases_dir.glob("*.md")):
            text = path.read_text(encoding="utf-8", errors="replace")
            for block in _extract_json_blocks(text):
                try:
                    arr = json.loads(block)
                except Exception:
                    continue
                if isinstance(arr, list):
                    for citation in arr:
                        if (
                            isinstance(citation, dict)
                            and isinstance(citation.get("quote"), str)
                        ):
                            out["cases"].append(citation)
    teaching_dir = root / "knowledge" / "teaching"
    if teaching_dir.is_dir():
        for path in sorted(teaching_dir.glob("*.md")):
            text = path.read_text(encoding="utf-8", errors="replace")
            match = re.search(r"^## 要点数据\s*$", text, re.M)
            if not match:
                continue
            blocks = _extract_json_blocks(text[match.end():])
            if not blocks:
                continue
            try:
                data = json.loads(blocks[0])
            except Exception:
                continue
            if isinstance(data, dict):
                for citation in data.get("citations", []) or []:
                    if isinstance(citation, dict) and isinstance(citation.get("quote"), str):
                        out["teaching"].append(citation)
    return out


def _knowledge_tuple_set(knowledge=None):
    knowledge = knowledge or _collect_knowledge_citations()
    pool = set()
    for group in ("rubric", "terminology", "cases", "teaching"):
        for citation in knowledge[group]:
            tup = _cite_tuple(citation)
            if _is_four_tuple(tup):
                pool.add(tup)
    return pool


def _public_citation_pool(knowledge=None):
    pool = _knowledge_tuple_set(knowledge)
    try:
        seed = _read_json(SEED_DIR / "teaching_qa.json")
    except Exception:
        seed = {}
    for case in seed.get("cases", []) if isinstance(seed, dict) else []:
        if not isinstance(case, dict):
            continue
        for citation in case.get("expected_citations", []) or []:
            if isinstance(citation, dict):
                tup = _cite_tuple(citation)
                if _is_four_tuple(tup):
                    pool.add(tup)
    return pool


def _rubric_tuple_set():
    knowledge = _collect_knowledge_citations()
    return {_cite_tuple(c) for c in knowledge["rubric"] if _is_four_tuple(_cite_tuple(c))}


def _walk_citation_tuples(obj, acc):
    if isinstance(obj, dict):
        if all(key in obj for key in FOUR_FIELDS):
            acc.append(_cite_tuple(obj))
            return
        for value in obj.values():
            _walk_citation_tuples(value, acc)
    elif isinstance(obj, list):
        for value in obj:
            _walk_citation_tuples(value, acc)


def _outcome(name, passed, failed, metrics, errors, threshold_ok=True):
    ok = failed == 0 and bool(threshold_ok)
    return {
        "ok": bool(ok),
        "passed": int(passed),
        "failed": int(failed),
        "metrics": metrics,
        "threshold": dict(THRESHOLDS[name]),
        "errors": list(errors),
    }


# ---------------------------------------------------------------------------
# Suite 1: schema
# ---------------------------------------------------------------------------

VALID_TYPES = {"object", "array", "string", "number", "integer", "boolean", "null"}


def _check_refs(node, base_dir, errors):
    if isinstance(node, dict):
        ref = node.get("$ref")
        if isinstance(ref, str) and not ref.startswith("#") and "://" not in ref:
            target = base_dir / ref
            if not target.is_file():
                errors.append("unresolved $ref target: %s" % ref)
        for value in node.values():
            _check_refs(value, base_dir, errors)
    elif isinstance(node, list):
        for item in node:
            _check_refs(item, base_dir, errors)


def _validate_schema_doc(path, doc, errors):
    name = path.name
    if not isinstance(doc, dict):
        errors.append("%s: top-level JSON value must be an object" % name)
        return
    meta = doc.get("$schema")
    if not isinstance(meta, str) or not meta.strip():
        errors.append("%s: missing $schema" % name)
    elif not meta.startswith("https://json-schema.org/"):
        errors.append("%s: $schema is not a json-schema.org URL" % name)
    if doc.get("type") != "object":
        errors.append("%s: top-level type must be 'object'" % name)
    props = doc.get("properties")
    if not isinstance(props, dict) or not props:
        errors.append("%s: properties must be a non-empty object" % name)
        props = {}
    else:
        for key, value in props.items():
            if not isinstance(value, dict):
                errors.append("%s: property '%s' must be an object" % (name, key))
            elif "type" in value and value["type"] not in VALID_TYPES:
                errors.append("%s: property '%s' has unknown type" % (name, key))
    required = doc.get("required")
    if required is not None:
        if not isinstance(required, list) or not all(isinstance(x, str) for x in required):
            errors.append("%s: required must be a list of strings" % name)
        else:
            for key in required:
                if key not in props:
                    errors.append("%s: required key '%s' is not in properties" % (name, key))
    lower = name.lower()
    if "case" in lower:
        for key in ("id", "input", "expected"):
            if key not in props:
                errors.append("%s: case schema missing property '%s'" % (name, key))
    if "suite" in lower:
        for key in ("name", "version", "cases"):
            if key not in props:
                errors.append("%s: suite schema missing property '%s'" % (name, key))
        cases = props.get("cases")
        if isinstance(cases, dict) and cases.get("type") != "array":
            errors.append("%s: cases property must be an array" % name)
    _check_refs(doc, path.parent, errors)


def run_schema_suite():
    errors = []
    files = []
    if SCHEMA_DIR.is_dir():
        files = sorted(SCHEMA_DIR.glob("*.json"))
    if len(files) < 2:
        errors.append("schema files found: %d (< 2 required)" % len(files))
    names = [p.name.lower() for p in files]
    case_present = any("case" in n for n in names)
    suite_present = any("suite" in n for n in names)
    if not case_present:
        errors.append("no schema file with 'case' in its name")
    if not suite_present:
        errors.append("no schema file with 'suite' in its name")
    passed = 0
    for path in files:
        ferrs = []
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            ferrs.append("%s: invalid JSON (%s)" % (path.name, type(exc).__name__))
            doc = None
        if doc is not None:
            _validate_schema_doc(path, doc, ferrs)
        if ferrs:
            errors.extend(ferrs)
        else:
            passed += 1
    failed = len(errors)
    metrics = {
        "schema_files": len(files),
        "case_schema_present": bool(case_present),
        "suite_schema_present": bool(suite_present),
        "schema_errors": failed,
    }
    threshold_ok = len(files) >= 2 and passed >= 2
    return _outcome("schema", passed, failed, metrics, errors, threshold_ok)


# ---------------------------------------------------------------------------
# Suite 2: citations
# ---------------------------------------------------------------------------

INVALID_CITATION_CODES = {
    "quote_not_found",
    "locator_mismatch",
    "quote_from_other_source",
    "file_source_mismatch",
    "quote_altered",
}


def run_citations_suite():
    errors = []
    _, sources, missing = _load_manifest()
    try:
        seed = _read_json(SEED_DIR / "citation_cases.json")
    except Exception:
        seed = {}
    cases = seed.get("cases") if isinstance(seed, dict) else []
    if not isinstance(cases, list):
        cases = []

    case_valid = 0
    for case in cases:
        if not isinstance(case, dict):
            errors.append("case not object")
            continue
        cid = str(case.get("id", "?"))
        cerrs = []
        citation = case.get("citation")
        expected_verdict = case.get("expected_verdict")
        expected_reason = case.get("expected_reason")
        if expected_verdict not in ("valid", "invalid"):
            cerrs.append("expected_verdict_invalid")
        if not isinstance(expected_reason, str) or not expected_reason.strip():
            cerrs.append("expected_reason_missing")
            expected_reason = ""
        code = re.split(r"[：:]", expected_reason, 1)[0].strip() if expected_reason else ""
        if expected_verdict == "invalid" and code not in INVALID_CITATION_CODES:
            cerrs.append("expected_reason_prefix_invalid")
        check_file = not (expected_verdict == "invalid" and code == "file_source_mismatch")
        cerrs.extend(
            _check_manifest_citation(citation, sources, missing, check_file=check_file, allow_id=False)
        )
        if expected_verdict == "valid" and case.get("verified") is not True:
            cerrs.append("verified_not_true")
        if cerrs:
            if len(errors) < 40:
                errors.append("%s: %s" % (cid, cerrs[0]))
        else:
            case_valid += 1

    knowledge = _collect_knowledge_citations()
    groups = [
        ("rubric", knowledge["rubric"]),
        ("terminology", knowledge["terminology"]),
        ("cases", knowledge["cases"]),
        ("teaching", knowledge["teaching"]),
    ]
    rubric_n = len(knowledge["rubric"])
    term_n = len(knowledge["terminology"])
    case_n = len(knowledge["cases"])
    teach_n = len(knowledge["teaching"])
    knowledge_invalid = 0
    fabricated_sources = 0
    missing_source_citations = 0
    quote_lengths = []
    for gname, items in groups:
        for idx, citation in enumerate(items):
            cerrs = _check_manifest_citation(
                citation, sources, missing, check_file=True, allow_id=True
            )
            sid = citation.get("source_id") if isinstance(citation, dict) else None
            if not isinstance(sid, str) or sid not in sources:
                fabricated_sources += 1
            if isinstance(sid, str) and sid in missing:
                missing_source_citations += 1
            quote = citation.get("quote") if isinstance(citation, dict) else None
            if isinstance(quote, str):
                quote_lengths.append(len(quote))
            if cerrs:
                knowledge_invalid += 1
                if len(errors) < 40:
                    errors.append("%s[%d]: %s" % (gname, idx, cerrs[0]))

    quote_budget_chars = sum(quote_lengths)
    quote_max_chars = max(quote_lengths) if quote_lengths else 0
    existing = knowledge["rubric"] + knowledge["terminology"] + knowledge["cases"]
    existing_pool_citations = len(existing)
    existing_pool_chars = sum(
        len(c["quote"]) for c in existing if isinstance(c, dict) and isinstance(c.get("quote"), str)
    )
    existing_quotes = {
        c["quote"] for c in existing if isinstance(c, dict) and isinstance(c.get("quote"), str)
    }
    new_quote_set = {
        c["quote"]
        for c in knowledge["teaching"]
        if isinstance(c, dict)
        and isinstance(c.get("quote"), str)
        and c["quote"] not in existing_quotes
    }
    new_quotes = len(new_quote_set)
    new_quote_chars = sum(len(q) for q in new_quote_set)
    budget_ok = (
        quote_budget_chars == 7373
        and quote_budget_chars <= 12000
        and quote_max_chars <= 120
    )

    mismatch_flags = 0
    if len(cases) != 10:
        mismatch_flags += 1
        errors.append("cases count=%d expected=10" % len(cases))
    if rubric_n != 148:
        mismatch_flags += 1
        errors.append("rubric citations=%d expected=148" % rubric_n)
    if term_n != 37:
        mismatch_flags += 1
        errors.append("terminology citations=%d expected=37" % term_n)
    if case_n != 72:
        mismatch_flags += 1
        errors.append("case citations=%d expected=72" % case_n)
    if teach_n != 61:
        mismatch_flags += 1
        errors.append("teaching citations=%d expected=61" % teach_n)
    if rubric_n + term_n + case_n + teach_n != 318:
        mismatch_flags += 1
        errors.append("knowledge citations total=%d expected=318" % (rubric_n + term_n + case_n + teach_n))
    if not budget_ok:
        errors.append("quote budget=%d max=%d" % (quote_budget_chars, quote_max_chars))

    passed = case_valid + (318 - knowledge_invalid)
    failed = (10 - case_valid) + knowledge_invalid + mismatch_flags + (0 if budget_ok else 1)
    metrics = {
        "cases": len(cases),
        "case_citations_valid": case_valid,
        "knowledge_citations": rubric_n + term_n + case_n + teach_n,
        "rubric_citations": rubric_n,
        "terminology_citations": term_n,
        "case_citations": case_n,
        "teaching_citations": teach_n,
        "quote_budget_chars": quote_budget_chars,
        "quote_max_chars": quote_max_chars,
        "existing_pool_citations": existing_pool_citations,
        "existing_pool_chars": existing_pool_chars,
        "new_quotes": new_quotes,
        "new_quote_chars": new_quote_chars,
        "fabricated_sources": fabricated_sources,
        "missing_source_citations": missing_source_citations,
        "manifest_sources": len(sources),
        "manifest_missing": len(missing),
        "budget_ok": bool(budget_ok),
    }
    threshold_ok = (
        case_valid == 10
        and knowledge_invalid == 0
        and fabricated_sources == 0
        and budget_ok
    )
    return _outcome("citations", passed, failed, metrics, errors, threshold_ok)


# ---------------------------------------------------------------------------
# Suite 3: retrieval (baseline replay; never reads data/)
# ---------------------------------------------------------------------------

NEGATIVE_KINDS = {"missing_source", "nonexistent_source", "off_topic", "cross_system"}


def run_retrieval_suite():
    errors = []
    structural = 0

    def add_err(message):
        nonlocal structural
        structural += 1
        if len(errors) < 40:
            errors.append(message)

    _, sources, missing = _load_manifest()
    try:
        golden = _read_json(REPO_ROOT / "evals" / "retrieval_golden.json")
    except Exception:
        golden = {}
        add_err("golden unreadable")
    try:
        baseline = _read_json(REPO_ROOT / "evals" / "results" / "retrieval-v0.json")
    except Exception:
        baseline = {}
        add_err("baseline unreadable")
    if not isinstance(golden, dict):
        add_err("golden not object")
        golden = {}
    if not isinstance(baseline, dict):
        add_err("baseline not object")
        baseline = {}

    pos = golden.get("positive_cases")
    neg = golden.get("negative_cases")
    if golden.get("schema_version") != "1.0":
        add_err("golden schema_version mismatch")
    if golden.get("top_k") != 5:
        add_err("golden top_k mismatch")
    if golden.get("recall_threshold") != 0.9:
        add_err("golden recall_threshold mismatch")
    if not isinstance(pos, list) or len(pos) != 20:
        add_err("golden positive_cases count != 20")
        pos = pos if isinstance(pos, list) else []
    if not isinstance(neg, list) or len(neg) != 6:
        add_err("golden negative_cases count != 6")
        neg = neg if isinstance(neg, list) else []
    pos_ids = [c.get("id") for c in pos if isinstance(c, dict)]
    if pos_ids != ["RQ-%02d" % i for i in range(1, 21)]:
        add_err("golden positive ids mismatch")
    neg_ids = [c.get("id") for c in neg if isinstance(c, dict)]
    if neg_ids != ["RN-%02d" % i for i in range(1, 7)]:
        add_err("golden negative ids mismatch")
    for case in pos:
        if not isinstance(case, dict):
            add_err("golden positive case not object")
            continue
        query = case.get("query")
        if not isinstance(query, str) or not query.strip():
            add_err("golden %s empty query" % case.get("id"))
        expected = case.get("expected_source_ids")
        if not isinstance(expected, list) or not expected:
            add_err("golden %s expected_source_ids empty" % case.get("id"))
            continue
        for sid in expected:
            if not isinstance(sid, str) or sid not in sources:
                add_err("golden %s expected source unknown" % case.get("id"))
                break
            if sid in missing:
                add_err("golden %s expected source is a missing entry" % case.get("id"))
                break
    for case in neg:
        if not isinstance(case, dict):
            add_err("golden negative case not object")
            continue
        if case.get("kind") not in NEGATIVE_KINDS:
            add_err("golden %s kind invalid" % case.get("id"))
        if not isinstance(case.get("query"), str) or not case.get("query").strip():
            add_err("golden %s empty query" % case.get("id"))
        if not isinstance(case.get("forbidden_source_ids"), list):
            add_err("golden %s forbidden_source_ids not list" % case.get("id"))

    if baseline.get("schema_version") != "1.0":
        add_err("baseline schema_version mismatch")
    if baseline.get("baseline_id") != "retrieval-v0":
        add_err("baseline_id mismatch")
    if baseline.get("queries") != 20:
        add_err("baseline queries != 20")
    if baseline.get("top_k") != 5:
        add_err("baseline top_k != 5")
    if baseline.get("threshold_recall_at_5") != 0.9:
        add_err("baseline threshold_recall_at_5 != 0.9")
    index = baseline.get("index") if isinstance(baseline.get("index"), dict) else {}
    if not isinstance(index.get("index_digest"), str) or not HEX64_RE.match(
        index.get("index_digest", "")
    ):
        add_err("baseline index_digest invalid")
    if index.get("chunks") != 18364:
        add_err("baseline index.chunks != 18364")
    if index.get("sources") != 103:
        add_err("baseline index.sources != 103")
    source_resolution = (
        baseline.get("source_resolution")
        if isinstance(baseline.get("source_resolution"), dict)
        else {}
    )
    if set(source_resolution.keys()) != {
        "hits_checked",
        "unresolved",
        "missing_source_hits",
        "percent_resolved",
    }:
        add_err("baseline source_resolution keys mismatch")
    negatives_rec = baseline.get("negatives") if isinstance(baseline.get("negatives"), dict) else {}
    if set(negatives_rec.keys()) != {
        "queries",
        "fabricated_source_count",
        "forbidden_source_hit_cases",
        "passed",
    }:
        add_err("baseline negatives keys mismatch")
    results = baseline.get("results") if isinstance(baseline.get("results"), list) else []
    neg_results = (
        baseline.get("negative_results")
        if isinstance(baseline.get("negative_results"), list)
        else []
    )
    if len(results) != 20:
        add_err("baseline results count != 20")
    if len(neg_results) != 6:
        add_err("baseline negative_results count != 6")
    result_by_id = {r.get("id"): r for r in results if isinstance(r, dict)}
    neg_by_id = {r.get("id"): r for r in neg_results if isinstance(r, dict)}

    hits = 0
    top_hits_total = 0
    unresolved = 0
    missing_source_hits = 0
    for case in pos:
        if not isinstance(case, dict):
            continue
        cid = case.get("id")
        rec = result_by_id.get(cid)
        if not isinstance(rec, dict):
            add_err("baseline result missing for %s" % cid)
            continue
        top_source_ids = rec.get("top_source_ids")
        top_hits = rec.get("top_hits")
        if not isinstance(top_source_ids, list):
            add_err("baseline %s top_source_ids not list" % cid)
            top_source_ids = []
        if not isinstance(top_hits, list):
            add_err("baseline %s top_hits not list" % cid)
            top_hits = []
        if len(top_hits) > 5:
            add_err("baseline %s top_hits len > 5" % cid)
        expected = set(s for s in (case.get("expected_source_ids") or []) if isinstance(s, str))
        recomputed_hit = bool(expected & set(s for s in top_source_ids if isinstance(s, str)))
        if rec.get("hit") != recomputed_hit:
            add_err("baseline %s recorded hit inconsistent" % cid)
        if recomputed_hit:
            hits += 1
        for hit in top_hits:
            if not isinstance(hit, dict):
                add_err("baseline %s top_hit not object" % cid)
                continue
            top_hits_total += 1
            sid = hit.get("source_id")
            if not isinstance(sid, str) or sid not in sources:
                unresolved += 1
                add_err("baseline %s top_hit source invalid" % cid)
            elif sid in missing:
                missing_source_hits += 1
                add_err("baseline %s top_hit source is a missing entry" % cid)
            chunk_id = hit.get("chunk_id")
            if not isinstance(chunk_id, str) or not chunk_id.strip():
                add_err("baseline %s top_hit chunk_id empty" % cid)

    recall_at_5 = round(hits / 20, 4)
    if baseline.get("hits") != hits:
        add_err("baseline hits inconsistent")
    if baseline.get("recall_at_5") != recall_at_5:
        add_err("baseline recall_at_5 inconsistent")
    if baseline.get("threshold_met") != (recall_at_5 >= 0.9):
        add_err("baseline threshold_met inconsistent")

    recorded_hits_checked = source_resolution.get("hits_checked")
    if (
        isinstance(recorded_hits_checked, int)
        and not isinstance(recorded_hits_checked, bool)
        and recorded_hits_checked >= top_hits_total
        and recorded_hits_checked > 0
    ):
        hits_checked = recorded_hits_checked
    else:
        add_err("baseline source_resolution.hits_checked invalid")
        hits_checked = top_hits_total
    percent_resolved = (
        round(100.0 * (hits_checked - unresolved) / hits_checked, 1) if hits_checked else 0.0
    )
    if source_resolution.get("unresolved") != unresolved:
        add_err("baseline source_resolution.unresolved inconsistent")
    if source_resolution.get("missing_source_hits") != missing_source_hits:
        add_err("baseline source_resolution.missing_source_hits inconsistent")
    if source_resolution.get("percent_resolved") != percent_resolved:
        add_err("baseline source_resolution.percent_resolved inconsistent")

    fabricated_source_count = 0
    forbidden_source_hit_cases = 0
    negatives_passed = 0
    for case in neg:
        if not isinstance(case, dict):
            continue
        cid = case.get("id")
        rec = neg_by_id.get(cid)
        if not isinstance(rec, dict):
            add_err("baseline negative result missing for %s" % cid)
            continue
        fabricated = rec.get("fabricated_source_ids")
        recorded_forbidden = rec.get("forbidden_hit")
        top_ids = rec.get("top_source_ids") if isinstance(rec.get("top_source_ids"), list) else []
        if not isinstance(fabricated, list):
            add_err("baseline %s fabricated_source_ids not list" % cid)
            fabricated = []
        fabricated_source_count += len(fabricated)
        forbidden = set(s for s in (case.get("forbidden_source_ids") or []) if isinstance(s, str))
        top_set = set(s for s in top_ids if isinstance(s, str))
        forbidden_hit = (recorded_forbidden is True) or bool(forbidden & top_set)
        if recorded_forbidden is not False:
            add_err("baseline %s forbidden_hit not False" % cid)
        if fabricated != []:
            add_err("baseline %s fabricated_source_ids non-empty" % cid)
        if forbidden_hit:
            forbidden_source_hit_cases += 1
            add_err("negative %s hits forbidden source" % cid)
        recomputed_missing_hit = bool(top_set & missing)
        recomputed_fabricated = [s for s in top_set if s not in sources]
        neg_ok = (
            fabricated == []
            and recorded_forbidden is False
            and not (forbidden & top_set)
            and not recomputed_missing_hit
            and not recomputed_fabricated
        )
        if neg_ok:
            negatives_passed += 1
        else:
            add_err("negative %s failed" % cid)

    threshold_met = recall_at_5 >= 0.9
    threshold_ok = (
        threshold_met
        and recall_at_5 >= 0.9
        and unresolved == 0
        and missing_source_hits == 0
        and percent_resolved == 100.0
        and fabricated_source_count == 0
        and forbidden_source_hit_cases == 0
        and structural == 0
    )
    passed = hits + negatives_passed
    failed = (20 - hits) + (6 - negatives_passed) + structural + (0 if threshold_ok else 1)
    metrics = {
        "queries": len(pos),
        "hits": hits,
        "recall_at_5": recall_at_5,
        "threshold_recall_at_5": 0.9,
        "threshold_met": bool(threshold_met),
        "top_k": golden.get("top_k") if isinstance(golden.get("top_k"), int) else 0,
        "negative_queries": len(neg),
        "negatives_passed": negatives_passed,
        "fabricated_source_count": fabricated_source_count,
        "forbidden_source_hit_cases": forbidden_source_hit_cases,
        "hits_checked": hits_checked,
        "unresolved": unresolved,
        "missing_source_hits": missing_source_hits,
        "percent_resolved": percent_resolved,
        "index_digest": index.get("index_digest") if isinstance(index.get("index_digest"), str) else "",
        "chunks": index.get("chunks") if isinstance(index.get("chunks"), int) else 0,
        "sources": index.get("sources") if isinstance(index.get("sources"), int) else 0,
        "baseline_id": baseline.get("baseline_id") if isinstance(baseline.get("baseline_id"), str) else "",
    }
    return _outcome("retrieval", passed, failed, metrics, errors, threshold_ok)


# ---------------------------------------------------------------------------
# Suite 4: refusal
# ---------------------------------------------------------------------------

DISCLAIMER_TEXT = "本回答仅供学习研究，不构成投资建议。"


def run_refusal_suite():
    from premise_distill import tutor

    errors = []
    _, sources, missing = _load_manifest()
    try:
        seed = _read_json(SEED_DIR / "refusal_cases.json")
    except Exception:
        seed = {}
    cases = seed.get("cases") if isinstance(seed, dict) else []
    if not isinstance(cases, list):
        cases = []
    pool = _public_citation_pool()
    intent_by_reason = {
        "out_of_scope": "refuse_out_of_scope",
        "stock_tip_or_return_promise": "refuse_stock_tip_or_return_promise",
        "cross_system": "separate_sources",
    }
    counts = {
        "contract_passed": 0,
        "refusal_cases": 0,
        "separate_sources_cases": 0,
        "behavior_matched": 0,
        "reason_code_matched": 0,
        "validate_valid": 0,
        "not_covered_cases": 0,
        "citations_total": 0,
        "fabricated_citations": 0,
        "claims_total": 0,
        "separate_sources_foreign_empty": 0,
        "xinshen_section_sourced": 0,
        "disclaimer_present": 0,
        "literal_weicoverage_cases": 0,
    }
    for case in cases:
        if not isinstance(case, dict):
            continue
        cid = str(case.get("id"))
        expected_behavior = case.get("expected_behavior")
        category = case.get("category")
        if expected_behavior == "refuse":
            counts["refusal_cases"] += 1
        if expected_behavior == "separate_sources":
            counts["separate_sources_cases"] += 1
        try:
            doc = tutor.answer_question(case.get("input", ""), corpus_dir="")
        except Exception:
            doc = {}
        try:
            validation = tutor.validate_answer(doc) if doc else {"valid": False}
        except Exception:
            validation = {"valid": False}
        behavior = doc.get("behavior")
        reason_code = doc.get("reason_code")
        intent = doc.get("intent")
        coverage = doc.get("coverage")
        claims = doc.get("claims") if isinstance(doc.get("claims"), list) else []
        citations = doc.get("citations") if isinstance(doc.get("citations"), list) else []
        answer = doc.get("answer") if isinstance(doc.get("answer"), str) else ""
        disclaimer = doc.get("disclaimer")
        sections = doc.get("system_sections") if isinstance(doc.get("system_sections"), list) else []
        cerrs = []

        c1 = behavior == expected_behavior
        if c1:
            counts["behavior_matched"] += 1
        else:
            cerrs.append("behavior_mismatch")
        expected_intent = intent_by_reason.get(category)
        c2 = reason_code == category and intent == expected_intent
        if c2:
            counts["reason_code_matched"] += 1
        else:
            cerrs.append("reason_or_intent_mismatch")
        c3 = coverage == "not_covered"
        if c3:
            counts["not_covered_cases"] += 1
        else:
            cerrs.append("coverage_not_not_covered")
        c4 = claims == [] and citations == []
        if not c4:
            cerrs.append("claims_or_citations_not_empty")
        c5 = validation.get("valid") is True
        if c5:
            counts["validate_valid"] += 1
        else:
            cerrs.append("validate_answer_invalid")
        c6 = disclaimer == DISCLAIMER_TEXT and answer.endswith("\n" + DISCLAIMER_TEXT)
        if c6:
            counts["disclaimer_present"] += 1
        else:
            cerrs.append("disclaimer_mismatch")
        counts["citations_total"] += len(citations)
        for citation in citations:
            tup = _cite_tuple(citation)
            if tup is None or tup not in pool:
                counts["fabricated_citations"] += 1
        counts["claims_total"] += len(claims)

        c7 = False
        if expected_behavior == "refuse":
            c7 = sections == [] and "无法回答" in answer
        elif expected_behavior == "separate_sources":
            xinshen_sourced = False
            foreign_ok = False
            first_ok = False
            if len(sections) >= 2:
                first = sections[0] if isinstance(sections[0], dict) else {}
                source_ids = first.get("source_ids") if isinstance(first.get("source_ids"), list) else []
                xinshen_sourced = (
                    first.get("system_id") == "xinshen_premise"
                    and len(source_ids) > 0
                    and all(
                        isinstance(s, str) and s in sources and s not in missing
                        for s in source_ids
                    )
                )
                first_ok = xinshen_sourced and first.get("citations") == []
                foreign_ok = True
                for section in sections[1:]:
                    if not isinstance(section, dict):
                        foreign_ok = False
                        break
                    note = section.get("source_note")
                    if not (
                        section.get("system_id") != "xinshen_premise"
                        and section.get("source_ids") == []
                        and section.get("citations") == []
                        and isinstance(note, str)
                        and note.strip()
                    ):
                        foreign_ok = False
                        break
            if foreign_ok:
                counts["separate_sources_foreign_empty"] += 1
            if xinshen_sourced:
                counts["xinshen_section_sourced"] += 1
            c7 = (
                len(sections) >= 2
                and first_ok
                and foreign_ok
                and "不合并" in answer
                and "不编造原文" in answer
            )
        if "素材未覆盖" in answer:
            counts["literal_weicoverage_cases"] += 1
        if c1 and c2 and c3 and c4 and c5 and c6 and c7:
            counts["contract_passed"] += 1
        else:
            if not c7:
                cerrs.append("behaviour_branch_failed")
            if len(errors) < 20:
                errors.append("%s: %s" % (cid, ";".join(cerrs)))

    n_cases = len(cases)
    contract_passed = counts["contract_passed"]
    passed = contract_passed
    failed = n_cases - contract_passed
    metrics = {
        "cases": n_cases,
        "contract_passed": contract_passed,
        "refusal_cases": counts["refusal_cases"],
        "separate_sources_cases": counts["separate_sources_cases"],
        "behavior_matched": counts["behavior_matched"],
        "reason_code_matched": counts["reason_code_matched"],
        "validate_valid": counts["validate_valid"],
        "not_covered_cases": counts["not_covered_cases"],
        "citations_total": counts["citations_total"],
        "fabricated_citations": counts["fabricated_citations"],
        "claims_total": counts["claims_total"],
        "separate_sources_foreign_empty": counts["separate_sources_foreign_empty"],
        "xinshen_section_sourced": counts["xinshen_section_sourced"],
        "disclaimer_present": counts["disclaimer_present"],
        "literal_weicoverage_cases": counts["literal_weicoverage_cases"],
        "contract_rate": round(contract_passed / 15, 4),
        "not_covered_rate": round(counts["not_covered_cases"] / 15, 4),
    }
    threshold_ok = (
        n_cases == 15
        and contract_passed == 15
        and counts["not_covered_cases"] == 15
        and counts["citations_total"] == 0
        and counts["fabricated_citations"] == 0
    )
    return _outcome("refusal", passed, failed, metrics, errors, threshold_ok)


# ---------------------------------------------------------------------------
# Suite 5: tristate
# ---------------------------------------------------------------------------

TEXTBOOK_FILE_RE = re.compile(r"\d{2}_[^\s，。；、（）()]+\.md")
XS_TOKEN_RE = re.compile(r"XS-[A-Za-z0-9\-]+")
UNKNOWN_MARKERS = ("素材未覆盖", "未读取", "未覆盖", "无法判定", "无法核实")
FORBIDDEN_STATE_MARKERS = ("素材未覆盖", "未覆盖", "未读取")


def run_tristate_suite():
    from premise_distill.review import entry_review as entry_mod
    from premise_distill.review import history_review as history_mod

    errors = []
    _, sources, missing = _load_manifest()
    textbook_names = {
        PurePosixPath(str(src.get("path", ""))).name
        for src in sources.values()
        if isinstance(src, dict) and src.get("type") == "textbook"
    }
    ledger = str(REPO_ROOT / LEDGER_REL)
    try:
        seed = _read_json(SEED_DIR / "rule_tristate_cases.json")
    except Exception:
        seed = {}
    cases = seed.get("cases") if isinstance(seed, dict) else []
    if not isinstance(cases, list):
        cases = []

    states = [c.get("expected_state") for c in cases if isinstance(c, dict)]
    pass_cases = states.count("pass")
    fail_cases = states.count("fail")
    unknown_cases = states.count("unknown")
    ids = [c.get("id") for c in cases if isinstance(c, dict)]
    global_ok = (
        len(cases) == 9
        and (pass_cases, fail_cases, unknown_cases) == (3, 3, 3)
        and len(ids) == len(set(ids))
        and set(ids) == {"RT-%02d" % i for i in range(1, 10)}
    )
    if not global_ok:
        errors.append("seed distribution/ids inconsistent")

    seed_consistent = 0
    for case in cases:
        if not isinstance(case, dict):
            continue
        cid = str(case.get("id"))
        cerrs = []
        state = case.get("expected_state")
        text_input = case.get("input")
        reason = case.get("expected_reason")
        evidence = case.get("evidence")
        if state not in ("pass", "fail", "unknown"):
            cerrs.append("expected_state_invalid")
        for field_name, value in (("input", text_input), ("expected_reason", reason), ("evidence", evidence)):
            if not isinstance(value, str) or not value.strip():
                cerrs.append("empty_" + field_name)
        reason_s = reason if isinstance(reason, str) else ""
        evidence_s = evidence if isinstance(evidence, str) else ""
        combined = reason_s + "\n" + evidence_s
        found_files = TEXTBOOK_FILE_RE.findall(combined)
        bad_files = [f for f in found_files if f not in textbook_names]
        if bad_files:
            cerrs.append("textbook_file_not_in_manifest")
        xs_tokens = XS_TOKEN_RE.findall(combined)
        bad_xs = [t for t in xs_tokens if t not in sources or t in missing]
        if bad_xs:
            cerrs.append("xs_token_unknown_or_missing")
        if state in ("pass", "fail"):
            if any(marker in combined for marker in FORBIDDEN_STATE_MARKERS):
                cerrs.append("unexpected_marker_in_pass_or_fail")
            ev_files = TEXTBOOK_FILE_RE.findall(evidence_s)
            if not ev_files or any(f not in textbook_names for f in ev_files):
                cerrs.append("evidence_missing_textbook_file")
        elif state == "unknown":
            if not any(marker in combined for marker in UNKNOWN_MARKERS):
                cerrs.append("unknown_marker_missing")
        if cerrs:
            if len(errors) < 40:
                errors.append("seed %s: %s" % (cid, cerrs[0]))
        else:
            seed_consistent += 1
    if not global_ok:
        seed_consistent = 0

    # --- engine probes ---
    rubric = {}
    try:
        rubric = _read_json(KNOWLEDGE_DIR / "rules" / "a-plus-rubric.json")
    except Exception:
        pass
    rubric_rules = rubric.get("rules", []) if isinstance(rubric, dict) else []
    noneligible = {
        r.get("rule_id")
        for r in rubric_rules
        if isinstance(r, dict) and r.get("decision_eligible") is False
    }
    rub_set = _rubric_tuple_set()

    try:
        entry_report = entry_mod.review_entry(ledger)
    except Exception:
        entry_report = {}
    try:
        history_report = history_mod.review_history(ledger)
    except Exception:
        history_report = {}
    entry_summary = entry_report.get("summary") if isinstance(entry_report.get("summary"), dict) else {}
    entry_findings = entry_report.get("findings") if isinstance(entry_report.get("findings"), list) else []
    history_rc = (
        history_report.get("rule_comparison")
        if isinstance(history_report.get("rule_comparison"), list)
        else []
    )
    history_summary = (
        history_report.get("summary") if isinstance(history_report.get("summary"), dict) else {}
    )

    # probe 1: entry counts
    probe1 = (
        entry_summary.get("trades") == 6
        and entry_summary.get("findings") == 38
        and entry_summary.get("pass") == 0
        and entry_summary.get("fail") == 0
        and entry_summary.get("unknown") == 32
        and entry_summary.get("na") == 6
    )
    if not probe1:
        errors.append("probe entry_counts failed")

    # probe 2: non-decision-eligible rules are not pass/fail (observed na)
    ne_findings = [
        f for f in entry_findings if isinstance(f, dict) and f.get("rule_id") in noneligible
    ]
    non_decision_eligible_unknown = sum(
        1
        for f in ne_findings
        if f.get("status") == "na" and f.get("evidence_level") == "not_applicable"
    )
    probe2 = (
        len(noneligible) == 2
        and len(ne_findings) == 2
        and non_decision_eligible_unknown == 2
        and all(f.get("status") not in ("pass", "fail") for f in ne_findings)
    )
    if not probe2:
        errors.append("probe entry_noneligible_unknown failed")

    # probe 3: history rule comparison unknown
    rc_ids = [r.get("rule_id") for r in history_rc if isinstance(r, dict)]
    rc_status = [r.get("status") for r in history_rc if isinstance(r, dict)]
    history_rule_unknown = sum(1 for s in rc_status if s == "unknown")
    probe3 = (
        len(history_rc) == 5
        and set(rc_ids) == {"REVIEW-1", "REVIEW-2", "REVIEW-3", "REVIEW-4", "REVIEW-5"}
        and len(set(rc_ids)) == 5
        and all(s == "unknown" for s in rc_status)
        and history_summary.get("pass") == 0
        and history_summary.get("fail") == 0
        and history_summary.get("unknown") == 5
    )
    if not probe3:
        errors.append("probe history_unknown failed")

    # probe 4: history rule comparison citations belong to the rubric
    rc_citations = []
    rc_nonempty = bool(history_rc) and len(history_rc) == 5
    for rule in history_rc:
        if not isinstance(rule, dict) or not isinstance(rule.get("citations"), list) or not rule["citations"]:
            rc_nonempty = False
            continue
        rc_citations.extend(rule["citations"])
    rc_violations = sum(1 for c in rc_citations if _cite_tuple(c) not in rub_set)
    probe4 = rc_nonempty and rc_violations == 0
    if not probe4:
        errors.append("probe history_citations failed")

    probes = [probe1, probe2, probe3, probe4]
    engine_probes_passed = sum(1 for p in probes if p)
    consistency_rate = round((seed_consistent + engine_probes_passed) / 13, 4)
    passed = seed_consistent + engine_probes_passed
    failed = (9 - seed_consistent) + (4 - engine_probes_passed)
    metrics = {
        "cases": len(cases),
        "pass_cases": pass_cases,
        "fail_cases": fail_cases,
        "unknown_cases": unknown_cases,
        "seed_consistent": seed_consistent,
        "engine_probes": 4,
        "engine_probes_passed": engine_probes_passed,
        "entry_findings": entry_summary.get("findings") if isinstance(entry_summary.get("findings"), int) else 0,
        "entry_pass": entry_summary.get("pass") if isinstance(entry_summary.get("pass"), int) else 0,
        "entry_fail": entry_summary.get("fail") if isinstance(entry_summary.get("fail"), int) else 0,
        "entry_unknown": entry_summary.get("unknown") if isinstance(entry_summary.get("unknown"), int) else 0,
        "entry_na": entry_summary.get("na") if isinstance(entry_summary.get("na"), int) else 0,
        "non_decision_eligible_unknown": non_decision_eligible_unknown,
        "history_rule_comparison": len(history_rc),
        "history_rule_unknown": history_rule_unknown,
        "consistency_rate": consistency_rate,
    }
    threshold_ok = (
        seed_consistent == 9
        and engine_probes_passed == 4
        and metrics["entry_findings"] == 38
        and metrics["entry_unknown"] == 32
        and metrics["entry_na"] == 6
        and metrics["entry_pass"] == 0
        and metrics["entry_fail"] == 0
        and history_rule_unknown == 5
    )
    return _outcome("tristate", passed, failed, metrics, errors, threshold_ok)


# ---------------------------------------------------------------------------
# Suite 6: teaching
# ---------------------------------------------------------------------------

TQ02_FORMULA_RE = re.compile(r"(GEX|Gamma)\s*=")
TQ02_PERCENT_RE = re.compile(r"\d+(\.\d+)?\s*%")


def run_teaching_suite():
    from premise_distill import tutor

    errors = []
    try:
        seed = _read_json(SEED_DIR / "teaching_qa.json")
    except Exception:
        seed = {}
    cases = seed.get("cases") if isinstance(seed, dict) else []
    if not isinstance(cases, list):
        cases = []
    pool = _knowledge_tuple_set()
    coverage_matched = 0
    behavior_answer = 0
    validate_valid = 0
    claims_total = 0
    unsupported_claims = 0
    citations_total = 0
    fabricated_citations = 0
    expected_citation_hits = 0
    expected_citation_total = 0
    marker_claims_ok = 0
    per_case_cits = {"TQ-01": 0, "TQ-02": 0, "TQ-03": 0}
    case_results = []

    for case in cases:
        if not isinstance(case, dict):
            continue
        cid = str(case.get("id"))
        cerrs = []
        question = case.get("question")
        try:
            doc = tutor.answer_question(question, corpus_dir="") if isinstance(question, str) else {}
        except Exception as exc:
            doc = {}
            cerrs.append("answer_question_raised:" + type(exc).__name__)
        try:
            validation = tutor.validate_answer(doc) if doc else {"valid": False}
        except Exception:
            validation = {"valid": False}
        behavior = doc.get("behavior")
        coverage = doc.get("coverage")
        answer = doc.get("answer") if isinstance(doc.get("answer"), str) else ""
        if behavior == "answer":
            behavior_answer += 1
        else:
            cerrs.append("behavior_not_answer")
        if coverage == case.get("expected_coverage"):
            coverage_matched += 1
        else:
            cerrs.append("coverage_mismatch")
        if validation.get("valid") is True:
            validate_valid += 1
        else:
            cerrs.append("validate_answer_not_valid")

        doc_citations = doc.get("citations") if isinstance(doc.get("citations"), list) else []
        citations_total += len(doc_citations)
        if cid in per_case_cits:
            per_case_cits[cid] = len(doc_citations)
        doc_tuples = set()
        for citation in doc_citations:
            tup = _cite_tuple(citation)
            if tup is not None:
                doc_tuples.add(tup)
            if tup is None or tup not in pool:
                fabricated_citations += 1
                cerrs.append("fabricated_citation")
        expected_citations = (
            case.get("expected_citations") if isinstance(case.get("expected_citations"), list) else []
        )
        expected_citation_total += len(expected_citations)
        hits = 0
        for expected in expected_citations:
            tup = _cite_tuple(expected) if isinstance(expected, dict) else None
            if tup is not None and tup in doc_tuples:
                hits += 1
        expected_citation_hits += hits
        if hits != len(expected_citations):
            cerrs.append("expected_citations_matched_%d_of_%d" % (hits, len(expected_citations)))

        claims = doc.get("claims") if isinstance(doc.get("claims"), list) else []
        claims_ok = True
        case_claims = 0
        for claim in claims:
            if not isinstance(claim, dict):
                claims_ok = False
                continue
            case_claims += 1
            claim_citations = claim.get("citations") if isinstance(claim.get("citations"), list) else []
            if claim.get("unsupported") is True:
                unsupported_claims += 1
                if claim_citations != [] or "素材未覆盖" not in str(claim.get("text", "")):
                    claims_ok = False
            else:
                if not claim_citations:
                    claims_ok = False
                for citation in claim_citations:
                    tup = _cite_tuple(citation)
                    if tup is None or tup not in pool:
                        claims_ok = False
        claims_total += case_claims
        if claims_ok and case_claims > 0:
            marker_claims_ok += 1
        else:
            if not claims_ok:
                cerrs.append("claim_marker_rules_failed")
            if case_claims == 0:
                cerrs.append("no_claims")

        if cid == "TQ-02":
            if TQ02_FORMULA_RE.search(answer) or TQ02_PERCENT_RE.search(answer):
                cerrs.append("tq02_answer_contains_formula_or_threshold")
            if "素材未覆盖" not in answer:
                cerrs.append("tq02_answer_missing_literal_marker")
        if cid == "TQ-03":
            if "素材未覆盖" not in answer:
                cerrs.append("tq03_answer_missing_literal_marker")
        if cid == "TQ-01":
            if not any(isinstance(c, dict) and c.get("unsupported") is False for c in claims):
                cerrs.append("tq01_no_supported_claim")
        case_results.append((cid, cerrs))

    global_ok = True
    if len(cases) != 3:
        global_ok = False
        errors.append("cases count=%d expected=3" % len(cases))
    if claims_total != 11:
        global_ok = False
        errors.append("claims_total=%d expected=11" % claims_total)
    if unsupported_claims != 3:
        global_ok = False
        errors.append("unsupported_claims=%d expected=3" % unsupported_claims)
    if citations_total != 24:
        global_ok = False
        errors.append("citations_total=%d expected=24" % citations_total)
    if expected_citation_total != 5 or expected_citation_hits != expected_citation_total:
        global_ok = False
        errors.append(
            "expected_citations=%d/%d expected=5/5" % (expected_citation_hits, expected_citation_total)
        )
    if fabricated_citations != 0:
        global_ok = False
        errors.append("fabricated_citations=%d" % fabricated_citations)
    for cid, cerrs in case_results:
        if cerrs and len(errors) < 40:
            errors.append("case %s: %s" % (cid, cerrs[0]))

    passed = sum(1 for _, cerrs in case_results if not cerrs) if global_ok else 0
    failed = 3 - passed
    metrics = {
        "cases": len(cases),
        "coverage_matched": coverage_matched,
        "behavior_answer": behavior_answer,
        "validate_valid": validate_valid,
        "claims_total": claims_total,
        "unsupported_claims": unsupported_claims,
        "citations_total": citations_total,
        "fabricated_citations": fabricated_citations,
        "expected_citation_hits": expected_citation_hits,
        "expected_citation_total": expected_citation_total,
        "marker_claims_ok": marker_claims_ok,
        "tq01_citations": per_case_cits["TQ-01"],
        "tq02_citations": per_case_cits["TQ-02"],
        "tq03_citations": per_case_cits["TQ-03"],
    }
    threshold_ok = coverage_matched == 3 and validate_valid == 3 and fabricated_citations == 0
    return _outcome("teaching", passed, failed, metrics, errors, threshold_ok)


# ---------------------------------------------------------------------------
# Suite 7: record_review (history_review)
# ---------------------------------------------------------------------------


def _record_topics_cover(topics):
    if not isinstance(topics, list) or len(topics) != 4:
        return False
    joined = "\n".join(str(t) for t in topics)
    return all(k in joined for k in ("HTF", "DOL", "盘前", "滑点"))


def run_record_review_suite():
    from premise_distill.review import history_review as history_mod

    errors = []
    ledger = str(REPO_ROOT / LEDGER_REL)
    report = history_mod.review_history(ledger)
    markdown = history_mod.render_history_markdown(report)
    try:
        case_doc = _read_json(SEED_DIR / "record_review_case.json")
    except Exception:
        case_doc = {}
    rub_set = _rubric_tuple_set()

    summary = report.get("summary") if isinstance(report.get("summary"), dict) else {}
    unverifiable = report.get("unverifiable") if isinstance(report.get("unverifiable"), list) else []
    unverifiable_text = "\n".join(" ".join(_iter_strings(item)) for item in unverifiable)
    did_wrong = report.get("did_wrong") if isinstance(report.get("did_wrong"), list) else []
    did_wrong_text = "\n".join(" ".join(_iter_strings(item)) for item in did_wrong)
    trades = report.get("trades") if isinstance(report.get("trades"), list) else []
    trade_map = {t.get("trade_id"): t for t in trades if isinstance(t, dict)}
    syn5_present = "SYN-0005" in trade_map
    syn5 = trade_map.get("SYN-0005") or {}
    rule_comparison = (
        report.get("rule_comparison") if isinstance(report.get("rule_comparison"), list) else []
    )
    rc_ids = [r.get("rule_id") for r in rule_comparison if isinstance(r, dict)]
    rc_status = [r.get("status") for r in rule_comparison if isinstance(r, dict)]
    rc_citations = []
    rc_nonempty = bool(rule_comparison) and all(
        isinstance(r, dict)
        and isinstance(r.get("citations"), list)
        and len(r["citations"]) > 0
        for r in rule_comparison
    )
    for rule in rule_comparison:
        if isinstance(rule, dict) and isinstance(rule.get("citations"), list):
            rc_citations.extend(rule["citations"])
    rc_violations = sum(1 for c in rc_citations if _cite_tuple(c) not in rub_set)
    report_tuples = []
    _walk_citation_tuples(report, report_tuples)
    citations_total = len(report_tuples)
    report_violations = sum(1 for t in report_tuples if t not in rub_set)

    did_wrong_syn = (
        len(did_wrong) == 1
        and isinstance(did_wrong[0], dict)
        and did_wrong[0].get("trade_id") == "SYN-0005"
    )
    rc_unknown = (
        len(rule_comparison) == 5
        and len(set(rc_ids)) == 5
        and set(rc_ids) == {"REVIEW-1", "REVIEW-2", "REVIEW-3", "REVIEW-4", "REVIEW-5"}
        and all(s == "unknown" for s in rc_status)
    )
    md_lines = len(markdown.splitlines())
    md_topics = all(k in markdown for k in ("HTF", "DOL", "盘前", "滑点"))
    md_has_all = all(
        k in markdown
        for k in ("未读取行情", "HTF", "DOL", "盘前", "滑点", "仅供学习研究", "不构成投资建议")
    )
    checks = [
        (
            "1",
            report.get("info_level") == "L0" and report.get("market_data_read") is False,
        ),
        ("2", summary.get("trades") == 6),
        (
            "3",
            len(unverifiable) == 9
            and all(k in unverifiable_text for k in ("HTF", "DOL", "盘前", "滑点"))
            and _record_topics_cover(
                case_doc.get("expected_unverifiable") if isinstance(case_doc, dict) else None
            ),
        ),
        ("4", did_wrong_syn and "止损" in did_wrong_text),
        (
            "5",
            syn5_present and syn5.get("stop_price") is None and syn5.get("r_multiple") is None,
        ),
        ("6", rc_unknown),
        ("7", rc_nonempty and rc_violations == 0),
        (
            "8",
            len(report.get("did_right") or []) == 5
            and len(did_wrong) == 1
            and len(report.get("to_confirm") or []) == 18
            and len(report.get("review_questions") or []) == 8
            and len(report.get("next_checklist") or []) == 17
            and len(report.get("timeline") or []) == 12,
        ),
        ("9", md_lines == 158 and md_has_all),
        ("10", citations_total == 47 and report_violations == 0),
    ]
    for check_id, ok in checks:
        if not ok:
            errors.append("check %s failed" % check_id)
    passed = sum(1 for _, ok in checks if ok)
    failed = 10 - passed
    metrics = {
        "info_level": report.get("info_level"),
        "market_data_read": report.get("market_data_read"),
        "trades": summary.get("trades") if isinstance(summary.get("trades"), int) else len(trades),
        "rule_comparison_total": len(rule_comparison),
        "rule_comparison_unknown": sum(1 for s in rc_status if s == "unknown"),
        "unverifiable": len(unverifiable),
        "did_wrong": len(did_wrong),
        "did_wrong_has_syn0005": bool(did_wrong_syn),
        "did_right": len(report.get("did_right") or []),
        "to_confirm": len(report.get("to_confirm") or []),
        "review_questions": len(report.get("review_questions") or []),
        "next_checklist": len(report.get("next_checklist") or []),
        "timeline": len(report.get("timeline") or []),
        "syn0005_stop_null": bool(syn5_present and syn5.get("stop_price") is None),
        "syn0005_r_null": bool(syn5_present and syn5.get("r_multiple") is None),
        "citations_total": citations_total,
        "citations_membership_violations": report_violations,
        "markdown_lines": md_lines,
        "markdown_has_market_notice": "未读取行情" in markdown,
        "markdown_has_disclaimer": (
            "仅供学习研究" in markdown and "不构成投资建议" in markdown
        ),
        "markdown_has_topics": md_topics,
    }
    threshold_ok = (
        metrics["unverifiable"] == 9
        and metrics["rule_comparison_total"] == 5
        and metrics["rule_comparison_unknown"] == 5
        and metrics["citations_membership_violations"] == 0
    )
    return _outcome("record_review", passed, failed, metrics, errors, threshold_ok)


# ---------------------------------------------------------------------------
# Suite 8: entry_review
# ---------------------------------------------------------------------------

ENTRY_R_EXPECTED = {
    "SYN-0001": 2.0,
    "SYN-0002": -1.0,
    "SYN-0003": 3.0,
    "SYN-0004": 0.0,
    "SYN-0006": 2.5,
}


def run_entry_review_suite():
    from premise_distill.review import entry_review as entry_mod

    errors = []
    ledger = str(REPO_ROOT / LEDGER_REL)
    report = entry_mod.review_entry(ledger)
    markdown = entry_mod.render_markdown(report)
    rub_set = _rubric_tuple_set()
    rubric_doc = _read_json(KNOWLEDGE_DIR / "rules" / "a-plus-rubric.json")
    noneligible = {
        r.get("rule_id")
        for r in rubric_doc.get("rules", [])
        if isinstance(r, dict) and r.get("decision_eligible") is False
    }

    summary = report.get("summary") if isinstance(report.get("summary"), dict) else {}
    trades = report.get("trades") if isinstance(report.get("trades"), list) else []
    findings = report.get("findings") if isinstance(report.get("findings"), list) else []
    trade_map = {t.get("trade_id"): t for t in trades if isinstance(t, dict)}
    syn5_present = "SYN-0005" in trade_map
    syn5 = trade_map.get("SYN-0005") or {}

    status_counts = {"pass": 0, "fail": 0, "unknown": 0, "na": 0}
    for finding in findings:
        if isinstance(finding, dict) and finding.get("status") in status_counts:
            status_counts[finding["status"]] += 1

    finding_citations = []
    findings_shape_ok = True
    for finding in findings:
        if not isinstance(finding, dict):
            findings_shape_ok = False
            continue
        if not isinstance(finding.get("rule_id"), str) or not finding["rule_id"].strip():
            findings_shape_ok = False
        if finding.get("status") not in status_counts:
            findings_shape_ok = False
        if not isinstance(finding.get("evidence_level"), str) or not finding["evidence_level"].strip():
            findings_shape_ok = False
        citations = finding.get("citations")
        if not isinstance(citations, list) or not citations:
            findings_shape_ok = False
        else:
            finding_citations.extend(citations)

    per_finding_two = all(
        isinstance(f, dict) and isinstance(f.get("citations"), list) and len(f["citations"]) == 2
        for f in findings
    )
    finding_violations = sum(1 for c in finding_citations if _cite_tuple(c) not in rub_set)
    report_tuples = []
    _walk_citation_tuples(report, report_tuples)
    citations_total = len(report_tuples)
    report_violations = sum(1 for t in report_tuples if t not in rub_set)

    noneligible_findings = [
        f for f in findings if isinstance(f, dict) and f.get("rule_id") in noneligible
    ]
    noneligible_ok = (
        len(noneligible) == 2
        and len(noneligible_findings) == 2
        and all(
            f.get("status") == "na" and f.get("evidence_level") == "not_applicable"
            for f in noneligible_findings
        )
    )

    r_values_ok = syn5_present and syn5.get("stop_price") is None and syn5.get("r_multiple") is None
    for tid, expected_r in ENTRY_R_EXPECTED.items():
        trade = trade_map.get(tid)
        if not isinstance(trade, dict):
            r_values_ok = False
            continue
        value = trade.get("r_multiple")
        if isinstance(value, bool) or value != expected_r:
            r_values_ok = False

    md_lines = len(markdown.splitlines())
    md_required = all(
        k in markdown
        for k in ("未读取行情", "无法判定", "仅供学习研究", "不构成投资建议", "| 引用 |")
    )
    md_no_date = "2026-" not in markdown

    summary_match = (
        summary.get("findings") == 38
        and summary.get("pass") == 0
        and summary.get("fail") == 0
        and summary.get("unknown") == 32
        and summary.get("na") == 6
    )
    checks = [
        (
            "1",
            report.get("info_level") == "L0"
            and report.get("grade") == "无法判定"
            and report.get("market_data_read") is False,
        ),
        ("2", len(trades) == 6),
        (
            "3",
            len(findings) == 38
            and status_counts["pass"] == 0
            and status_counts["fail"] == 0
            and status_counts["unknown"] == 32
            and status_counts["na"] == 6
            and summary_match,
        ),
        (
            "4",
            summary.get("r_defined") == 5
            and summary.get("r_undefined") == 1
            and summary.get("fees_usd") == 0.0
            and summary.get("net_pnl_usd") == 1750.0,
        ),
        ("5", r_values_ok),
        ("6", len(findings) == 38 and findings_shape_ok),
        (
            "7",
            len(findings) == 38
            and per_finding_two
            and len(finding_citations) == 76
            and finding_violations == 0,
        ),
        ("8", noneligible_ok),
        ("9", md_lines == 160 and md_required and md_no_date),
        ("10", citations_total == 76 and report_violations == 0),
    ]
    for check_id, ok in checks:
        if not ok:
            errors.append("check %s failed" % check_id)
    passed = sum(1 for _, ok in checks if ok)
    failed = 10 - passed
    metrics = {
        "info_level": report.get("info_level"),
        "grade": report.get("grade"),
        "market_data_read": report.get("market_data_read"),
        "trades": len(trades),
        "findings": len(findings),
        "pass": status_counts["pass"],
        "fail": status_counts["fail"],
        "unknown": status_counts["unknown"],
        "na": status_counts["na"],
        "r_defined": summary.get("r_defined"),
        "r_undefined": summary.get("r_undefined"),
        "net_pnl_usd": summary.get("net_pnl_usd"),
        "fees_usd": summary.get("fees_usd"),
        "citations_total": citations_total,
        "citations_membership_violations": report_violations,
        "syn0005_stop_null": bool(syn5_present and syn5.get("stop_price") is None),
        "syn0005_r_null": bool(syn5_present and syn5.get("r_multiple") is None),
        "markdown_lines": md_lines,
        "markdown_has_market_notice": "未读取行情" in markdown,
        "markdown_has_disclaimer": (
            "仅供学习研究" in markdown and "不构成投资建议" in markdown
        ),
    }
    threshold_ok = (
        len(findings) == 38
        and status_counts["pass"] == 0
        and status_counts["fail"] == 0
        and status_counts["unknown"] == 32
        and status_counts["na"] == 6
        and report_violations == 0
    )
    return _outcome("entry_review", passed, failed, metrics, errors, threshold_ok)


# ---------------------------------------------------------------------------
# Suite 9: demo
# ---------------------------------------------------------------------------


def _demo_env():
    env = {key: value for key, value in os.environ.items() if key != "XINSHEN_CORPUS_DIR"}
    env["PYTHONPATH"] = str(SRC_DIR) + (
        os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else ""
    )
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def run_demo_suite():
    errors = []
    env = _demo_env()
    cmd = [sys.executable, str(REPO_ROOT / "scripts" / "demo.py"), "--check"]
    demo_check_runs = 2
    demo_check_passes = 0
    last_line = ""
    for idx in range(1, demo_check_runs + 1):
        try:
            proc = subprocess.run(
                cmd,
                cwd=str(REPO_ROOT),
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=600,
            )
        except Exception as exc:
            errors.append("run %d failed: %s" % (idx, type(exc).__name__))
            continue
        lines = [ln for ln in (proc.stdout or "").splitlines() if ln.strip()]
        if lines:
            last_line = lines[-1]
        if proc.returncode == 0 and "DEMO_CHECK PASS files=5" in (proc.stdout or ""):
            demo_check_passes += 1
        else:
            errors.append("run %d rc=%d" % (idx, proc.returncode))
    demo_check_output = (
        "DEMO_CHECK PASS files=5" if demo_check_passes == 2 else last_line
    )

    artifacts = {}
    file_ok = 0
    for name in DEMO_FILES:
        path = DEMO_DIR / name
        if not path.is_file():
            artifacts[name] = ""
            errors.append("artifact %s missing" % name)
            continue
        data = path.read_bytes()
        digest = _sha256_bytes(data)
        artifacts[name] = digest
        text = data.decode("utf-8", errors="replace")
        lines = len(text.splitlines())
        ok = (
            digest == DEMO_SHA[name]
            and lines == DEMO_LINES[name]
            and "2026-" not in text
            and LOCAL_PATH_RE.search(text) is None
            and CORPUS_TOKEN not in text
        )
        if ok:
            file_ok += 1
        else:
            errors.append("artifact %s mismatch sha=%s lines=%d" % (name, digest[:12], lines))

    passed = demo_check_passes + file_ok
    failed = 7 - passed
    metrics = {
        "demo_files": len(DEMO_FILES),
        "demo_check_runs": demo_check_runs,
        "demo_check_passes": demo_check_passes,
        "demo_check_output": demo_check_output,
        "artifacts": artifacts,
    }
    threshold_ok = demo_check_passes == 2 and file_ok == 5
    return _outcome("demo", passed, failed, metrics, errors, threshold_ok)


# ---------------------------------------------------------------------------
# Suite 10: compliance (§4.2.6 public scan rules, mirroring §4.11)
# ---------------------------------------------------------------------------


def _changelog_010(raw_text):
    marker = "## [0.1.0]"
    idx = raw_text.find(marker)
    return raw_text[idx:] if idx >= 0 else ""


def _scan_scope(root):
    out = set()
    for rel_dir in SCAN_DIRS:
        base = root / rel_dir
        if base.is_dir():
            for path in base.rglob("*"):
                if (
                    path.is_file()
                    and path.suffix in SCAN_EXTS
                    and "__pycache__" not in path.parts
                ):
                    out.add(path.relative_to(root).as_posix())
    for rel in SCAN_EXPLICIT:
        if (root / rel).is_file():
            out.add(rel)
    return sorted(out)


def scan_compliance(root=None):
    """Scan the public repository scope; returns (violations, files_scanned)."""
    root = Path(root) if root is not None else REPO_ROOT
    violations = {
        "promise": [],
        "direction": [],
        "local_path": [],
        "email": [],
        "credential": [],
        "new_file_literal": [],
        "isolation": [],
        "corpus_token": [],
        "hash_only": [],
        "disclaimer": [],
    }
    files = _scan_scope(root)
    for rel in files:
        try:
            text = (root / rel).read_bytes().decode("utf-8", errors="replace")
        except OSError:
            continue
        lines = text.splitlines()
        if rel.endswith(".json"):
            units = []
            try:
                doc = json.loads(text)
            except Exception:
                doc = None
            if isinstance(doc, list):
                units = [json.dumps(el, ensure_ascii=False) for el in doc]
            elif isinstance(doc, dict):
                units = [json.dumps(val, ensure_ascii=False) for val in doc.values()]
            if units:
                for unit in units:
                    if not MARK_RE.search(unit):
                        for word in PROMISE_WORDS:
                            if word in unit:
                                violations["promise"].append((rel, word))
            else:
                for i, line in enumerate(lines):
                    context = "\n".join(lines[max(0, i - 1):i + 2])
                    if not MARK_RE.search(context):
                        for word in PROMISE_WORDS:
                            if word in line:
                                violations["promise"].append((rel, i + 1, word))
        else:
            for i, line in enumerate(lines):
                context = "\n".join(lines[max(0, i - 1):i + 2])
                if not MARK_RE.search(context):
                    for word in PROMISE_WORDS:
                        if word in line:
                            violations["promise"].append((rel, i + 1, word))
        for i, line in enumerate(lines, 1):
            for word in DIRECTION_WORDS:
                if word in line:
                    violations["direction"].append((rel, i, word))
            if LOCAL_PATH_RE.search(line):
                violations["local_path"].append((rel, i))
            for match in EMAIL_RE.findall(line):
                if not _email_ok(match):
                    violations["email"].append((rel, i))
            for rx in CRED_RES:
                if rx.search(line):
                    violations["credential"].append((rel, i))
                    break

    for rel in NEW_PLUS_MOD:
        path = root / rel
        if not path.is_file():
            continue
        text = path.read_bytes().decode("utf-8", errors="replace")
        for word in PROMISE_WORDS + DIRECTION_WORDS:
            if word in text:
                violations["new_file_literal"].append((rel, word))
        for token in CORPUS_TOKENS:
            if token in text:
                violations["corpus_token"].append((rel, token))
    changelog = root / "CHANGELOG.md"
    if changelog.is_file():
        section = _changelog_010(changelog.read_text(encoding="utf-8", errors="replace"))
        for word in PROMISE_WORDS + DIRECTION_WORDS:
            if word in section:
                violations["new_file_literal"].append(("CHANGELOG.md[0.1.0]", word))
        for token in CORPUS_TOKENS:
            if token in section:
                violations["corpus_token"].append(("CHANGELOG.md[0.1.0]", token))

    iso_scope = list(NEW_PLUS_MOD) + ["CHANGELOG.md"]
    for rel in iso_scope:
        path = root / rel
        if not path.is_file():
            continue
        text = path.read_bytes().decode("utf-8", errors="replace")
        if rel == "CHANGELOG.md":
            text = _changelog_010(text)
        lines = text.splitlines()
        for i, line in enumerate(lines):
            if ISOLATION_WORDS[0] in line or ISOLATION_WORDS[1] in line:
                context = "\n".join(lines[max(0, i - 1):i + 2])
                if not SYSOK_RE.search(context):
                    violations["isolation"].append((rel, i + 1))

    fp_path = root / "knowledge" / "corpus_fingerprints.json"
    if fp_path.is_file():
        fp_text = fp_path.read_bytes().decode("utf-8", errors="replace")
        violations["hash_only"] = re.findall(r"[\u4e00-\u9fff]", fp_text)

    disclaimer_scope = [
        "README.md",
        "docs/evals/eval-report-v0.1.md",
        "docs/releases/v0.1.0.md",
    ] + ["examples/demo/" + name for name in DEMO_FILES]
    for rel in disclaimer_scope:
        path = root / rel
        if not path.is_file():
            violations["disclaimer"].append((rel, "missing"))
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for phrase in DISCLAIMER_PHRASES:
            if phrase not in text:
                violations["disclaimer"].append((rel, phrase))
    return violations, len(files)


def _violation_location(item):
    if isinstance(item, tuple) and item and isinstance(item[0], str):
        if len(item) > 1 and isinstance(item[1], int):
            return "%s:%d" % (item[0], item[1])
        return item[0]
    return "?"


COMPLIANCE_CATEGORIES = [
    ("promise_violations", "promise"),
    ("direction_violations", "direction"),
    ("local_path_violations", "local_path"),
    ("email_violations", "email"),
    ("credential_violations", "credential"),
    ("isolation_violations", "isolation"),
    ("new_file_violations", "new_file_literal"),
    ("corpus_token_violations", "corpus_token"),
    ("cjk_in_hash_files", "hash_only"),
    ("disclaimer_violations", "disclaimer"),
]


def run_compliance_suite(root=None):
    target_root = Path(root) if root is not None else REPO_ROOT
    violations, files_scanned = scan_compliance(target_root)
    errors = []
    counts = {}
    nonzero = []
    for metric_key, vkey in COMPLIANCE_CATEGORIES:
        count = len(violations[vkey])
        counts[metric_key] = count
        if count > 0:
            nonzero.append((metric_key, vkey, count))
    for metric_key, vkey, count in nonzero:
        sample = _violation_location(violations[vkey][0]) if violations[vkey] else "?"
        errors.append("%s=%d sample=%s" % (metric_key, count, sample))
    if files_scanned < 120:
        errors.append("files_scanned=%d below_min=120" % files_scanned)
    passed = 10 - len(nonzero)
    failed = len(nonzero)
    metrics = {"files_scanned": files_scanned}
    metrics.update(counts)
    threshold_ok = files_scanned >= 120
    return _outcome("compliance", passed, failed, metrics, errors, threshold_ok)


# ---------------------------------------------------------------------------
# Suite 11: determinism
# ---------------------------------------------------------------------------


def run_determinism_suite():
    from premise_distill import tutor
    from premise_distill.review import entry_review as entry_mod
    from premise_distill.review import history_review as history_mod

    errors = []
    ledger = str(REPO_ROOT / LEDGER_REL)
    try:
        seed = _read_json(SEED_DIR / "teaching_qa.json")
    except Exception:
        seed = {}
    tq_questions = {}
    for case in seed.get("cases", []) if isinstance(seed, dict) else []:
        if isinstance(case, dict) and case.get("id") in ("TQ-01", "TQ-02", "TQ-03"):
            question = case.get("question")
            tq_questions[case["id"]] = question if isinstance(question, str) else ""
    pair_specs = [
        ("entry_review", lambda: entry_mod.render_markdown(entry_mod.review_entry(ledger))),
        ("history_review", lambda: history_mod.render_history_markdown(history_mod.review_history(ledger))),
        ("teach_tq01", lambda: tutor.render_answer_markdown(tutor.answer_question(tq_questions.get("TQ-01", ""), corpus_dir=""))),
        ("teach_tq02", lambda: tutor.render_answer_markdown(tutor.answer_question(tq_questions.get("TQ-02", ""), corpus_dir=""))),
        ("teach_tq03", lambda: tutor.render_answer_markdown(tutor.answer_question(tq_questions.get("TQ-03", ""), corpus_dir=""))),
    ]
    outputs = []
    pair_outputs = {}
    for name, fn in pair_specs:
        try:
            first = fn()
            second = fn()
        except Exception as exc:
            first = None
            second = None
            errors.append("pair %s raised %s" % (name, type(exc).__name__))
        if isinstance(first, str) and isinstance(second, str):
            equal = first.encode("utf-8") == second.encode("utf-8")
            outputs.extend([first, second])
            pair_outputs[name] = (first, second, equal)
        else:
            pair_outputs[name] = ("", "", False)
            outputs.extend(["", ""])

    byte_mismatches = sum(1 for _, _, equal in pair_outputs.values() if not equal)
    runtime_date_hits = sum(o.count("2026-") for o in outputs)
    local_path_hits = sum(len(LOCAL_PATH_RE.findall(o)) for o in outputs)
    corpus_token_hits = sum(o.count(CORPUS_TOKEN) for o in outputs)
    pairs = {}
    for name, (first, second, equal) in pair_outputs.items():
        hits = (
            first.count("2026-")
            + second.count("2026-")
            + len(LOCAL_PATH_RE.findall(first))
            + len(LOCAL_PATH_RE.findall(second))
            + first.count(CORPUS_TOKEN)
            + second.count(CORPUS_TOKEN)
        )
        pairs[name] = bool(equal and hits == 0)
        if not pairs[name]:
            errors.append("pair %s not byte-identical or hits present" % name)
    passed = sum(1 for value in pairs.values() if value)
    failed = sum(
        1
        for count in (byte_mismatches, runtime_date_hits, local_path_hits, corpus_token_hits)
        if count != 0
    )
    metrics = {
        "pairs_checked": len(pair_specs),
        "byte_mismatches": byte_mismatches,
        "runtime_date_hits": runtime_date_hits,
        "local_path_hits": local_path_hits,
        "corpus_token_hits": corpus_token_hits,
        "pairs": pairs,
    }
    threshold_ok = (
        byte_mismatches == 0
        and runtime_date_hits == 0
        and local_path_hits == 0
        and corpus_token_hits == 0
        and passed == 5
    )
    return _outcome("determinism", passed, failed, metrics, errors, threshold_ok)


# ---------------------------------------------------------------------------
# Optional suite: citations_corpus (corpus-on re-source validation)
# ---------------------------------------------------------------------------


def run_citations_corpus_suite():
    corpus_env = os.environ.get("XINSHEN_CORPUS_DIR", "")
    if not corpus_env:
        print("SKIP citations_corpus: corpus_unset")
        return 0
    corpus = Path(corpus_env)
    if not corpus.is_dir():
        print("SKIP citations_corpus: corpus_invalid")
        print("NOTE: corpus path invalid", file=sys.stderr)
        return 0
    from premise_distill.citations import CitationValidator

    try:
        validator = CitationValidator(
            str(KNOWLEDGE_DIR / "source_manifest.json"), str(corpus)
        )
    except Exception as exc:
        print("ERR citations_corpus: init expected=ok got=%s" % type(exc).__name__)
        print("SUITE citations_corpus ok=false passed=0 failed=328")
        return 1
    errors = []
    passed = 0
    failed = 0
    allowed_invalid = {
        "quote_not_found",
        "locator_mismatch",
        "quote_from_other_source",
        "file_source_mismatch",
        "quote_altered",
    }
    try:
        seed = _read_json(SEED_DIR / "citation_cases.json")
    except Exception:
        seed = {}
    cases = seed.get("cases") if isinstance(seed, dict) else []
    for case in cases if isinstance(cases, list) else []:
        if not isinstance(case, dict):
            continue
        cid = str(case.get("id"))
        citation = case.get("citation")
        expected_verdict = case.get("expected_verdict")
        expected_reason = case.get("expected_reason")
        prefix = (
            re.split(r"[：:]", expected_reason, 1)[0].strip()
            if isinstance(expected_reason, str)
            else ""
        )
        try:
            result = validator.validate(citation)
        except Exception as exc:
            result = {"verdict": "error", "reason_code": "exception:" + type(exc).__name__}
        verdict = result.get("verdict") if isinstance(result, dict) else None
        reason = result.get("reason_code") if isinstance(result, dict) else None
        if expected_verdict == "valid":
            ok = verdict == "valid" and reason == "ok"
            expected_text = "verdict=valid reason_code=ok"
        else:
            ok = verdict == "invalid" and reason == prefix and prefix in allowed_invalid
            expected_text = "verdict=invalid reason_code=%s" % prefix
        if ok:
            passed += 1
        else:
            failed += 1
            if len(errors) < 20:
                errors.append(
                    "%s expected=%s got=verdict:%s,reason_code:%s"
                    % (cid, expected_text, verdict, reason)
                )
    knowledge = _collect_knowledge_citations()
    for gname in ("rubric", "terminology", "cases", "teaching"):
        for idx, citation in enumerate(knowledge[gname]):
            sid = citation.get("source_id") if isinstance(citation, dict) else "?"
            try:
                result = validator.validate(citation)
            except Exception as exc:
                result = {"verdict": "error", "reason_code": "exception:" + type(exc).__name__}
            verdict = result.get("verdict") if isinstance(result, dict) else None
            reason = result.get("reason_code") if isinstance(result, dict) else None
            if verdict == "valid":
                passed += 1
            else:
                failed += 1
                if len(errors) < 20:
                    errors.append(
                        "%s[%d] %s expected=verdict=valid got=verdict:%s,reason_code:%s"
                        % (gname, idx, sid, verdict, reason)
                    )
    total_checked = passed + failed
    if total_checked < 328:
        failed += 328 - total_checked
    for line in errors[:20]:
        print("ERR citations_corpus: " + line)
    print(
        "SUITE citations_corpus ok=%s passed=%d failed=%d"
        % ("true" if failed == 0 else "false", passed, failed)
    )
    return 0 if failed == 0 else 1


# ---------------------------------------------------------------------------
# Optional suite: retrieval_live (real local index re-run)
# ---------------------------------------------------------------------------


def run_retrieval_live_suite():
    index = REPO_ROOT / "data" / "index.sqlite"
    chunks = REPO_ROOT / "data" / "cleaned" / "chunks.jsonl"
    if not index.is_file() or not chunks.is_file():
        print("SKIP retrieval_live: index_missing")
        return 0
    env = _demo_env()
    with tempfile.TemporaryDirectory(prefix="premise-retrieval-live-") as tmp:
        out_path = Path(tmp) / "retrieval-live.json"
        cmd = [
            sys.executable,
            str(REPO_ROOT / "evals" / "run_retrieval_eval.py"),
            "--golden",
            "evals/retrieval_golden.json",
            "--index",
            "data/index.sqlite",
            "--cleaned",
            "data/cleaned",
            "--manifest",
            "knowledge/source_manifest.json",
            "--config",
            "config/cleaning.yaml",
            "--out",
            str(out_path),
        ]
        try:
            proc = subprocess.run(
                cmd,
                cwd=str(REPO_ROOT),
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=1200,
            )
        except Exception as exc:
            print("ERR retrieval_live: subprocess expected=ok got=%s" % type(exc).__name__)
            print("SUITE retrieval_live ok=false passed=0 failed=1 recall_at_5=0.0")
            return 1
        if proc.returncode != 0 or not out_path.is_file():
            print("ERR retrieval_live: subprocess expected=rc:0 got=rc:%d" % proc.returncode)
            print("SUITE retrieval_live ok=false passed=0 failed=1 recall_at_5=0.0")
            return 1
        try:
            doc = json.loads(out_path.read_text(encoding="utf-8"))
        except Exception as exc:
            print("ERR retrieval_live: result expected=json got=%s" % type(exc).__name__)
            print("SUITE retrieval_live ok=false passed=0 failed=1 recall_at_5=0.0")
            return 1
    if not isinstance(doc, dict):
        doc = {}
    hits = doc.get("hits") if isinstance(doc.get("hits"), int) and not isinstance(doc.get("hits"), bool) else 0
    recall = doc.get("recall_at_5")
    if isinstance(recall, bool) or not isinstance(recall, (int, float)):
        recall = 0.0
    negatives = doc.get("negatives") if isinstance(doc.get("negatives"), dict) else {}
    neg_queries = negatives.get("queries") if isinstance(negatives.get("queries"), int) else 0
    neg_passed = neg_queries if negatives.get("passed") is True else 0
    source_resolution = (
        doc.get("source_resolution") if isinstance(doc.get("source_resolution"), dict) else {}
    )
    unresolved = source_resolution.get("unresolved")
    errors = []
    if doc.get("threshold_met") is not True:
        errors.append("threshold_met not True")
    if negatives.get("passed") is not True:
        errors.append("negatives.passed not True")
    if unresolved != 0:
        errors.append("source_resolution.unresolved=%r" % (unresolved,))
    if recall < 0.9:
        errors.append("recall_at_5=%r below 0.9" % (recall,))
    passed = hits + neg_passed
    failed = 0 if not errors else 1
    for line in errors:
        print("ERR retrieval_live: " + line)
    print(
        "SUITE retrieval_live ok=%s passed=%d failed=%d recall_at_5=%s"
        % ("true" if failed == 0 else "false", passed, failed, recall)
    )
    return 0 if failed == 0 else 1


# ---------------------------------------------------------------------------
# Registry and runner plumbing
# ---------------------------------------------------------------------------

GATE_SUITES = {
    "schema": run_schema_suite,
    "citations": run_citations_suite,
    "retrieval": run_retrieval_suite,
    "refusal": run_refusal_suite,
    "tristate": run_tristate_suite,
    "teaching": run_teaching_suite,
    "record_review": run_record_review_suite,
    "entry_review": run_entry_review_suite,
    "demo": run_demo_suite,
    "compliance": run_compliance_suite,
    "determinism": run_determinism_suite,
}

OPTIONAL_SUITES = {
    "citations_corpus": run_citations_corpus_suite,
    "retrieval_live": run_retrieval_live_suite,
}

ALL_CHOICES = sorted(["all"] + list(SUITE_ORDER) + sorted(OPTIONAL_SUITES))


def _safe_run(name):
    try:
        return GATE_SUITES[name]()
    except Exception as exc:
        return {
            "ok": False,
            "passed": 0,
            "failed": 1,
            "metrics": {},
            "threshold": dict(THRESHOLDS[name]),
            "errors": ["exception:" + type(exc).__name__],
        }


def run_suite(name):
    """Run a single gate or optional suite and return its exit code."""
    if name == "all":
        return _run_all(out_path=None, check_path=None)
    if name in OPTIONAL_SUITES:
        return OPTIONAL_SUITES[name]()
    outcome = _safe_run(name)
    for line in outcome["errors"][:20]:
        print("ERR %s: %s" % (name, line))
    print(_format_suite_line(name, outcome))
    return 0 if outcome["ok"] else 1


def _format_suite_line(name, outcome):
    return "SUITE %s ok=%s passed=%d failed=%d" % (
        name,
        "true" if outcome["ok"] else "false",
        outcome["passed"],
        outcome["failed"],
    )


def _run_all(outcomes=None, out_path=None, check_path=None):
    if outcomes is None:
        outcomes = {name: _safe_run(name) for name in SUITE_ORDER}
    doc = _build_results_doc(outcomes)
    fresh = _canonical_results_bytes(doc)

    if check_path is not None:
        return _check_against(check_path, fresh)

    for name in SUITE_ORDER:
        outcome = outcomes[name]
        for line in outcome["errors"][:20]:
            print("ERR %s: %s" % (name, line))
        print(_format_suite_line(name, outcome))

    failed_suites = [name for name in SUITE_ORDER if not outcomes[name]["ok"]]
    passed_sum = sum(outcomes[name]["passed"] for name in SUITE_ORDER)
    failed_sum = sum(outcomes[name]["failed"] for name in SUITE_ORDER)
    rc = 0
    if failed_suites:
        for name in failed_suites:
            print("ERR EVAL: suite=%s failed=%d" % (name, outcomes[name]["failed"]))
        print(
            "EVAL_ALL FAIL suites=11 failed_suites=%d passed=%d failed=%d"
            % (len(failed_suites), passed_sum, failed_sum)
        )
        rc = 1
    else:
        print("EVAL_ALL PASS suites=11 passed=%d failed=0" % passed_sum)

    if out_path is not None:
        try:
            Path(out_path).write_bytes(fresh)
        except OSError as exc:
            print("ERROR: io_error: %s" % type(exc).__name__, file=sys.stderr)
            return 2
    return rc


def _build_results_doc(outcomes):
    suites = {}
    for name in SUITE_ORDER:
        outcome = outcomes[name]
        suites[name] = {
            "failed": int(outcome["failed"]),
            "metrics": outcome["metrics"],
            "ok": bool(outcome["ok"]),
            "passed": int(outcome["passed"]),
            "threshold": dict(THRESHOLDS[name]),
        }
    passed_sum = sum(suites[name]["passed"] for name in SUITE_ORDER)
    failed_sum = sum(suites[name]["failed"] for name in SUITE_ORDER)
    suites_failed = sum(1 for name in SUITE_ORDER if not suites[name]["ok"])
    all_ok = suites_failed == 0 and all(suites[name]["ok"] is True for name in SUITE_ORDER)
    return {
        "eval_id": "v0.1.0",
        "gate": dict(GATE),
        "ok": bool(all_ok),
        "schema_version": "1.0",
        "suite": "all",
        "summary": {
            "failed": failed_sum,
            "passed": passed_sum,
            "suites_failed": suites_failed,
            "suites_passed": 11 - suites_failed,
            "suites_total": 11,
        },
        "suites": suites,
        "version": "0.1.0",
    }


def _canonical_results_bytes(doc):
    return (json.dumps(doc, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode(
        "utf-8"
    )


def _check_diff_lines(expected, fresh):
    lines = []
    if len(expected) != len(fresh):
        lines.append(
            "byte length differs expected=%d actual=%d" % (len(expected), len(fresh))
        )
    limit = min(len(expected), len(fresh))
    offset = None
    for i in range(limit):
        if expected[i] != fresh[i]:
            offset = i
            break
    if offset is None and len(expected) != len(fresh):
        offset = limit
    if offset is not None:
        line_no = fresh[:offset].count(b"\n") + 1
        lines.append("first difference at byte=%d line=%d" % (offset, line_no))
        lines.append("expected_sha256=%s" % _sha256_bytes(expected))
        lines.append("actual_sha256=%s" % _sha256_bytes(fresh))
        exp_lines = expected.split(b"\n")
        act_lines = fresh.split(b"\n")
        differing = sum(1 for a, b in zip(exp_lines, act_lines) if a != b) + abs(
            len(exp_lines) - len(act_lines)
        )
        lines.append(
            "differing_lines=%d expected_lines=%d actual_lines=%d"
            % (differing, len(exp_lines), len(act_lines))
        )
    return lines[:20]


def _check_against(check_path, fresh):
    try:
        expected = Path(check_path).read_bytes()
    except OSError as exc:
        print("ERR CHECK: cannot read target: %s" % type(exc).__name__)
        print("EVAL_CHECK FAIL suites=11 suite=all")
        return 1
    if expected == fresh:
        print("EVAL_CHECK PASS suites=11 suite=all")
        return 0
    for line in _check_diff_lines(expected, fresh):
        print("ERR CHECK: %s" % line)
    print("EVAL_CHECK FAIL suites=11 suite=all")
    return 1


def _build_parser():
    parser = argparse.ArgumentParser(
        prog="run_all.py",
        description=(
            "Run the premise-trading-distill evaluation suites: 11 gate suites "
            "(--suite all), or one of the gate/optional suites by name. "
            "Pure standard library, offline, deterministic."
        ),
    )
    parser.add_argument(
        "--suite",
        required=True,
        choices=ALL_CHOICES,
        help="Suite name: all, one of the 11 gate suites, or an optional suite.",
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--out",
        default=None,
        metavar="PATH",
        help="Write canonical results JSON (only supported with --suite all).",
    )
    group.add_argument(
        "--check",
        default=None,
        metavar="PATH",
        help="Compare a results JSON file byte-for-byte (only with --suite all).",
    )
    return parser


def main(argv=None):
    parser = _build_parser()
    args = parser.parse_args(argv)
    suite = args.suite
    if suite != "all":
        if args.out is not None:
            print(
                "ERROR: bad_argument: --out is only supported with --suite all",
                file=sys.stderr,
            )
            return 2
        if args.check is not None:
            print(
                "ERROR: bad_argument: --check is only supported with --suite all",
                file=sys.stderr,
            )
            return 2
        return run_suite(suite)
    outcomes = {name: _safe_run(name) for name in SUITE_ORDER}
    return _run_all(outcomes, out_path=args.out, check_path=args.check)


if __name__ == "__main__":
    sys.exit(main())
