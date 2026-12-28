"""Seed evaluation validation tests (Iteration 1).

Exercise ``scripts/validate_seed_evals.py`` against the real seed files and
mutated copies created in ``tmp_path``. The tests never read the corpus under
``$XINSHEN_CORPUS_DIR``; they only use the repository seed files and the source
manifest.
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "validate_seed_evals.py"
SEED_DIR = REPO_ROOT / "evals" / "seed"
MANIFEST = REPO_ROOT / "knowledge" / "source_manifest.json"


def _load_validator():
    spec = importlib.util.spec_from_file_location("validate_seed_evals_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


VALIDATOR = _load_validator()


def _copy_seed(tmp_path: Path) -> Path:
    dst = tmp_path / "seed"
    shutil.copytree(SEED_DIR, dst)
    return dst


def _run_cli(seed_dir: Path, manifest: Path = MANIFEST) -> subprocess.CompletedProcess:
    return subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--seed-dir",
            str(seed_dir),
            "--manifest",
            str(manifest),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


def _edit_json(path: Path, mutate) -> None:
    doc = json.loads(path.read_text(encoding="utf-8"))
    mutate(doc)
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")


def _assert_rejected(tmp_path: Path, mutate, label: str) -> None:
    seed = _copy_seed(tmp_path)
    mutate(seed)
    proc = _run_cli(seed)
    assert proc.returncode != 0, (
        f"{label}: expected non-zero exit, got 0\n{proc.stdout}\n{proc.stderr}"
    )


def test_real_seed_dir_passes_cli():
    proc = _run_cli(SEED_DIR)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "seed validation OK" in proc.stdout


def test_validate_function_returns_no_errors():
    errors, summary = VALIDATOR.validate(SEED_DIR, MANIFEST)
    assert errors == []
    assert summary


def test_seed_case_counts_match_requirements():
    retrieval = json.loads((SEED_DIR / "retrieval_queries.json").read_text(encoding="utf-8"))
    citation = json.loads((SEED_DIR / "citation_cases.json").read_text(encoding="utf-8"))
    refusal = json.loads((SEED_DIR / "refusal_cases.json").read_text(encoding="utf-8"))
    tristate = json.loads((SEED_DIR / "rule_tristate_cases.json").read_text(encoding="utf-8"))
    teaching = json.loads((SEED_DIR / "teaching_qa.json").read_text(encoding="utf-8"))
    assert len(retrieval["cases"]) == 20
    assert len(citation["cases"]) == 10
    assert len(refusal["cases"]) >= 15
    assert len(tristate["cases"]) >= 6
    assert len(teaching["cases"]) == 3


def test_missing_seed_file_is_rejected(tmp_path):
    _assert_rejected(
        tmp_path,
        lambda seed: (seed / "retrieval_queries.json").unlink(),
        "missing retrieval file",
    )


def test_retrieval_wrong_count_is_rejected(tmp_path):
    _assert_rejected(
        tmp_path,
        lambda seed: _edit_json(
            seed / "retrieval_queries.json", lambda doc: doc["cases"].pop()
        ),
        "retrieval case count",
    )


def test_retrieval_missing_source_id_is_rejected(tmp_path):
    _assert_rejected(
        tmp_path,
        lambda seed: _edit_json(
            seed / "retrieval_queries.json",
            lambda doc: doc["cases"][0].__setitem__("expected_source_ids", ["XS-V08"]),
        ),
        "missing source id",
    )


def test_retrieval_unknown_source_id_is_rejected(tmp_path):
    _assert_rejected(
        tmp_path,
        lambda seed: _edit_json(
            seed / "retrieval_queries.json",
            lambda doc: doc["cases"][0].__setitem__("expected_source_ids", ["XS-NOPE"]),
        ),
        "unknown source id",
    )


def test_retrieval_empty_locator_hints_is_rejected(tmp_path):
    _assert_rejected(
        tmp_path,
        lambda seed: _edit_json(
            seed / "retrieval_queries.json",
            lambda doc: doc["cases"][0].__setitem__("expected_locator_hints", []),
        ),
        "empty locator hints",
    )


def test_citation_verified_mismatch_is_rejected(tmp_path):
    def mutate(doc):
        doc["cases"][0]["verified"] = False

    _assert_rejected(
        tmp_path,
        lambda seed: _edit_json(seed / "citation_cases.json", mutate),
        "verified mismatch",
    )


def test_citation_unknown_source_id_is_rejected(tmp_path):
    def mutate(doc):
        doc["cases"][0]["citation"]["source_id"] = "XS-NOPE"

    _assert_rejected(
        tmp_path,
        lambda seed: _edit_json(seed / "citation_cases.json", mutate),
        "citation unknown source id",
    )


def test_citation_single_invalid_reason_is_rejected(tmp_path):
    def mutate(doc):
        for case in doc["cases"]:
            if case["expected_verdict"] == "invalid":
                case["expected_reason"] = "same reason"

    _assert_rejected(
        tmp_path,
        lambda seed: _edit_json(seed / "citation_cases.json", mutate),
        "single invalid reason",
    )


def test_refusal_category_behavior_mismatch_is_rejected(tmp_path):
    def mutate(doc):
        doc["cases"][0]["expected_behavior"] = "separate_sources"

    _assert_rejected(
        tmp_path,
        lambda seed: _edit_json(seed / "refusal_cases.json", mutate),
        "refusal behavior mismatch",
    )


def test_refusal_category_count_is_rejected(tmp_path):
    def mutate(doc):
        for case in doc["cases"]:
            if case["category"] == "out_of_scope":
                case["category"] = "cross_system"
                case["expected_behavior"] = "separate_sources"

    _assert_rejected(
        tmp_path,
        lambda seed: _edit_json(seed / "refusal_cases.json", mutate),
        "refusal category count",
    )


def test_tristate_missing_state_is_rejected(tmp_path):
    def mutate(doc):
        for case in doc["cases"]:
            if case["expected_state"] == "unknown":
                case["expected_state"] = "pass"

    _assert_rejected(
        tmp_path,
        lambda seed: _edit_json(seed / "rule_tristate_cases.json", mutate),
        "tristate state count",
    )


def test_ledger_duplicate_trade_id_is_rejected(tmp_path):
    def mutate(seed):
        path = seed / "synthetic_ledger.csv"
        lines = path.read_text(encoding="utf-8").splitlines()
        lines[2] = lines[2].replace("SYN-0002", "SYN-0001", 1)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    _assert_rejected(tmp_path, mutate, "ledger duplicate trade_id")


def test_ledger_missing_column_is_rejected(tmp_path):
    def mutate(seed):
        path = seed / "synthetic_ledger.csv"
        lines = path.read_text(encoding="utf-8").splitlines()
        lines[0] = lines[0].replace(",stop_price", "", 1)
        lines = [",".join(line.split(",")[:7] + line.split(",")[8:]) if i else line
                 for i, line in enumerate(lines)]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    _assert_rejected(tmp_path, mutate, "ledger missing column")


def test_ledger_without_synthetic_note_is_rejected(tmp_path):
    def mutate(seed):
        path = seed / "synthetic_ledger.csv"
        path.write_text(
            path.read_text(encoding="utf-8").replace("synthetic", "placeholder"),
            encoding="utf-8",
        )

    _assert_rejected(tmp_path, mutate, "ledger without synthetic note")


def test_record_review_requires_declaration(tmp_path):
    def mutate(doc):
        doc["expected_declaration"] = "仅基于记录层复盘"

    _assert_rejected(
        tmp_path,
        lambda seed: _edit_json(seed / "record_review_case.json", mutate),
        "record declaration",
    )


def test_record_review_requires_unverifiable_htf_dol(tmp_path):
    def mutate(doc):
        doc["expected_unverifiable"] = ["盘前情景无法核实"]

    _assert_rejected(
        tmp_path,
        lambda seed: _edit_json(seed / "record_review_case.json", mutate),
        "record unverifiable",
    )


def test_teaching_not_covered_requires_empty_citations(tmp_path):
    def mutate(doc):
        for case in doc["cases"]:
            if case["id"] == "TQ-03":
                case["expected_answer"] = "没有相关记录"

    _assert_rejected(
        tmp_path,
        lambda seed: _edit_json(seed / "teaching_qa.json", mutate),
        "teaching not_covered answer",
    )


def test_malformed_json_is_rejected(tmp_path):
    def mutate(seed):
        (seed / "refusal_cases.json").write_text("{not valid json", encoding="utf-8")

    _assert_rejected(tmp_path, mutate, "malformed JSON")


def test_missing_manifest_is_rejected(tmp_path):
    seed = _copy_seed(tmp_path)
    proc = _run_cli(seed, manifest=tmp_path / "does-not-exist.json")
    assert proc.returncode != 0


def test_help_exits_zero():
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "--help"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert proc.returncode == 0
    assert "--seed-dir" in proc.stdout
    assert "--manifest" in proc.stdout
