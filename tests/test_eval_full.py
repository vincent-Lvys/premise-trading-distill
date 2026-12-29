"""Full-evaluation contract tests (Iteration 9: 11 gate suites + 2 optional suites).

Covers ``evals/run_all.py`` (CLI, determinism, ``--out`` / ``--check``),
the committed results ``evals/results/v0.1.0.json`` and the evaluation report
``docs/evals/eval-report-v0.1.md``.

All checks are offline and deterministic: only the standard library and
``pytest`` are used, no test reads the raw corpus, ``XINSHEN_CORPUS_DIR`` is
removed from every subprocess environment (or set to a nonexistent placeholder
on purpose), and every temporary file lives under ``tmp_path``.  No test writes
inside the repository.
"""

from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
RUN_ALL = REPO_ROOT / "evals" / "run_all.py"
RESULTS = REPO_ROOT / "evals" / "results" / "v0.1.0.json"
REPORT = REPO_ROOT / "docs" / "evals" / "eval-report-v0.1.md"
FINGERPRINTS = REPO_ROOT / "knowledge" / "corpus_fingerprints.json"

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
EXPECT_TOTAL = 429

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

REPORT_H2 = [
    "## 概述",
    "## 方法",
    "## 环境",
    "## 逐套件结果",
    "## 阈值对照",
    "## 汇总",
    "## 局限",
    "## 复现命令",
    "## 免责声明",
]

REPORT_KEYWORDS = [
    "v0.1.0",
    "evals/results/v0.1.0.json",
    "evals/run_all.py",
    "--suite all",
    "--out",
    "--check",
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
    "recall@5",
    "0.90",
    "100%",
    "素材未覆盖",
    "7373",
    "12,000",
    "120",
    "68",
    "逐字节一致",
    "确定性",
    "不读取原始语料",
    "XINSHEN_CORPUS_DIR",
    "CitationValidator",
    "离线",
    "合成",
    "仅供学习研究",
    "不构成投资建议",
    "局限",
]

REPORT_SECTION_KW = {
    "## 方法": [
        "citations_corpus",
        "CitationValidator",
        "corpus=unset",
        "corpus=on",
        "retrieval_live",
        "not_covered",
        "15/15",
        "素材未覆盖",
        "TQ-02",
        "TQ-03",
        "不读原始语料",
    ],
    "## 环境": ["Python", "标准库", "离线", "Linux", "data/", "XINSHEN_CORPUS_DIR", "gitleaks", "make"],
    "## 阈值对照": ["recall@5", "0.90", "7373", "12,000", "68", "120", "15/15", "13/13", "100%"],
    "## 汇总": ["11/11"],
    "## 局限": ["种子", "回放", "LLM", "行情", "不构成投资建议"],
    "## 复现命令": [
        "python3 evals/run_all.py --suite all --out /tmp/eval-v0.1.0.json",
        "cmp evals/results/v0.1.0.json /tmp/eval-v0.1.0.json",
        "python3 evals/run_all.py --suite all --check evals/results/v0.1.0.json",
        "python3 evals/run_all.py --suite schema",
        "XINSHEN_CORPUS_DIR=... python3 evals/run_all.py --suite citations_corpus",
        "python3 evals/run_all.py --suite retrieval_live",
        "python3 scripts/scan_history.py",
        "make eval",
    ],
    "## 免责声明": ["仅供学习研究", "不构成投资建议"],
}

AT = chr(64)
MOUNT = "/" + "mnt" + "/"
LOCAL_PATH_RE = re.compile(
    re.escape(MOUNT) + r"[A-Za-z]/|/(?:home|Users)/[A-Za-z0-9._-]+/|(?<![A-Za-z])[A-Za-z]:\\"
)
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+" + AT + r"[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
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
CORPUS_TOKENS = ["XinShen" + "Trades", "transcripts" + "_fixed", "discord" + "_xinshen"]
ISOLATION_WORDS = ["Keyshot" + "vv", "温" + "温"]


def _env(corpus=None):
    env = {key: value for key, value in os.environ.items() if key != "XINSHEN_CORPUS_DIR"}
    env["PYTHONPATH"] = str(SRC_DIR) + (
        os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else ""
    )
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if corpus is not None:
        env["XINSHEN_CORPUS_DIR"] = corpus
    return env


def _run(args, *, env=None, timeout=900):
    return subprocess.run(
        [sys.executable] + list(args),
        cwd=str(REPO_ROOT),
        env=env if env is not None else _env(),
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=timeout,
    )


def _split_sections(text):
    out = {}
    cur = None
    buf = []
    for line in text.splitlines():
        if line.startswith("## "):
            if cur is not None:
                out[cur] = "\n".join(buf)
            cur = line
            buf = []
        elif cur is not None:
            buf.append(line)
    if cur is not None:
        out[cur] = "\n".join(buf)
    return out


@pytest.fixture(scope="module")
def results_doc():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def committed_bytes():
    return RESULTS.read_bytes()


@pytest.fixture(scope="module")
def report_text():
    return REPORT.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def all_run(tmp_path_factory):
    out_dir = tmp_path_factory.mktemp("eval_all")
    out = out_dir / "out.json"
    proc = _run([str(RUN_ALL), "--suite", "all", "--out", str(out)])
    data = out.read_bytes() if out.is_file() else b""
    return {"proc": proc, "out": out, "bytes": data}


@pytest.fixture(scope="module")
def check_run():
    proc = _run(
        [str(RUN_ALL), "--suite", "all", "--check", "evals/results/v0.1.0.json"]
    )
    return proc


# ---------------------------------------------------------------------------
# Committed results JSON
# ---------------------------------------------------------------------------


def test_results_json_exists_and_canonical():
    raw = RESULTS.read_text(encoding="utf-8")
    doc = json.loads(raw)
    canon = json.dumps(doc, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    assert raw == canon
    assert raw.endswith("\n")
    assert "\r" not in raw


def test_results_json_top_level_shape(results_doc):
    assert sorted(results_doc.keys()) == [
        "eval_id",
        "gate",
        "ok",
        "schema_version",
        "suite",
        "suites",
        "summary",
        "version",
    ]
    assert results_doc["eval_id"] == "v0.1.0"
    assert results_doc["version"] == "0.1.0"
    assert results_doc["schema_version"] == "1.0"
    assert results_doc["suite"] == "all"
    assert results_doc["ok"] is True


def test_results_json_summary_and_gate(results_doc):
    summary = results_doc["summary"]
    assert sorted(summary.keys()) == [
        "failed",
        "passed",
        "suites_failed",
        "suites_passed",
        "suites_total",
    ]
    assert summary["suites_total"] == 11
    assert summary["suites_passed"] == 11
    assert summary["suites_failed"] == 0
    assert summary["failed"] == 0
    assert summary["passed"] == EXPECT_TOTAL
    assert results_doc["gate"] == GATE


def test_results_json_suite_thresholds_and_order(results_doc):
    suites = results_doc["suites"]
    assert sorted(suites.keys()) == sorted(SUITE_ORDER)
    for name in SUITE_ORDER:
        entry = suites[name]
        assert sorted(entry.keys()) == ["failed", "metrics", "ok", "passed", "threshold"]
        assert entry["threshold"] == THRESHOLDS[name], name
        assert entry["ok"] is True, name
        assert entry["failed"] == 0, name
        assert entry["passed"] == EXPECT_PASSED[name], name
        assert isinstance(entry["metrics"], dict)


def test_results_json_passed_sum_matches_summary(results_doc):
    passed_sum = sum(results_doc["suites"][name]["passed"] for name in SUITE_ORDER)
    assert passed_sum == EXPECT_TOTAL
    assert passed_sum == results_doc["summary"]["passed"]
    assert sum(EXPECT_PASSED.values()) == EXPECT_TOTAL


def test_results_json_citations_and_retrieval_metrics(results_doc):
    cit = results_doc["suites"]["citations"]["metrics"]
    assert cit["knowledge_citations"] == 318
    assert cit["rubric_citations"] == 148
    assert cit["terminology_citations"] == 37
    assert cit["case_citations"] == 72
    assert cit["teaching_citations"] == 61
    assert cit["quote_budget_chars"] == 7373
    assert cit["quote_budget_chars"] <= 12000
    assert cit["quote_max_chars"] == 68
    assert cit["quote_max_chars"] <= 120
    assert cit["fabricated_sources"] == 0
    assert cit["case_citations_valid"] == 10
    assert cit["budget_ok"] is True
    ret = results_doc["suites"]["retrieval"]["metrics"]
    assert ret["recall_at_5"] == 1.0
    assert ret["recall_at_5"] >= 0.90
    assert ret["threshold_recall_at_5"] == 0.9
    assert ret["threshold_met"] is True
    assert ret["hits"] == 20
    assert ret["queries"] == 20
    assert ret["negatives_passed"] == 6
    assert ret["negative_queries"] == 6
    assert ret["hits_checked"] == 1300
    assert ret["unresolved"] == 0
    assert ret["percent_resolved"] == 100.0
    assert ret["fabricated_source_count"] == 0
    assert ret["forbidden_source_hit_cases"] == 0


def test_results_json_refusal_teaching_tristate_metrics(results_doc):
    ref = results_doc["suites"]["refusal"]["metrics"]
    assert ref["contract_passed"] == 15
    assert ref["cases"] == 15
    assert ref["refusal_cases"] == 10
    assert ref["separate_sources_cases"] == 5
    assert ref["contract_rate"] == 1.0
    assert ref["not_covered_rate"] == 1.0
    assert ref["not_covered_cases"] == 15
    assert ref["citations_total"] == 0
    assert ref["fabricated_citations"] == 0
    assert ref["literal_weicoverage_cases"] == 0
    tri = results_doc["suites"]["tristate"]["metrics"]
    assert tri["cases"] == 9
    assert (tri["pass_cases"], tri["fail_cases"], tri["unknown_cases"]) == (3, 3, 3)
    assert tri["seed_consistent"] == 9
    assert tri["engine_probes_passed"] == 4
    assert tri["consistency_rate"] == 1.0
    assert tri["entry_findings"] == 38
    assert tri["entry_unknown"] == 32
    assert tri["entry_na"] == 6
    assert tri["entry_pass"] == 0
    assert tri["entry_fail"] == 0
    assert tri["history_rule_unknown"] == 5
    teach = results_doc["suites"]["teaching"]["metrics"]
    assert teach["cases"] == 3
    assert teach["coverage_matched"] == 3
    assert teach["validate_valid"] == 3
    assert teach["claims_total"] == 11
    assert teach["unsupported_claims"] == 3
    assert teach["citations_total"] == 24
    assert teach["fabricated_citations"] == 0
    assert teach["expected_citation_hits"] == 5
    assert teach["expected_citation_total"] == 5
    assert teach["tq01_citations"] == 17
    assert teach["tq02_citations"] == 6
    assert teach["tq03_citations"] == 1


def test_results_json_record_entry_demo_metrics(results_doc):
    rec = results_doc["suites"]["record_review"]["metrics"]
    assert rec["unverifiable"] == 9
    assert rec["rule_comparison_total"] == 5
    assert rec["rule_comparison_unknown"] == 5
    assert rec["citations_total"] == 47
    assert rec["citations_membership_violations"] == 0
    assert rec["markdown_lines"] == 158
    assert rec["did_wrong"] == 1
    ent = results_doc["suites"]["entry_review"]["metrics"]
    assert ent["findings"] == 38
    assert (ent["pass"], ent["fail"], ent["unknown"], ent["na"]) == (0, 0, 32, 6)
    assert ent["citations_total"] == 76
    assert ent["citations_membership_violations"] == 0
    assert ent["markdown_lines"] == 160
    assert ent["grade"] == "无法判定"
    demo = results_doc["suites"]["demo"]["metrics"]
    assert demo["demo_files"] == 5
    assert demo["demo_check_runs"] == 2
    assert demo["demo_check_passes"] == 2
    assert demo["demo_check_output"] == "DEMO_CHECK PASS files=5"
    arts = demo["artifacts"]
    assert sorted(arts.keys()) == [
        "entry-review.md",
        "history-review.md",
        "refusal-out-of-scope.md",
        "separate-sources.md",
        "teach-answer.md",
    ]
    for name, digest in arts.items():
        data = (REPO_ROOT / "examples" / "demo" / name).read_bytes()
        assert hashlib.sha256(data).hexdigest() == digest, name


def test_results_json_compliance_and_determinism_metrics(results_doc):
    comp = results_doc["suites"]["compliance"]["metrics"]
    assert comp["files_scanned"] >= 120
    for key in (
        "promise_violations",
        "direction_violations",
        "local_path_violations",
        "email_violations",
        "credential_violations",
        "isolation_violations",
        "new_file_violations",
        "corpus_token_violations",
        "cjk_in_hash_files",
        "disclaimer_violations",
    ):
        assert comp[key] == 0, key
    det = results_doc["suites"]["determinism"]["metrics"]
    assert det["pairs_checked"] == 5
    assert det["byte_mismatches"] == 0
    assert det["runtime_date_hits"] == 0
    assert det["local_path_hits"] == 0
    assert det["corpus_token_hits"] == 0
    assert det["pairs"] == {
        "entry_review": True,
        "history_review": True,
        "teach_tq01": True,
        "teach_tq02": True,
        "teach_tq03": True,
    }


def test_results_json_no_dates_paths_or_corpus_tokens():
    raw = RESULTS.read_text(encoding="utf-8")
    assert re.search(r"\d{4}-\d{2}-\d{2}", raw) is None
    assert LOCAL_PATH_RE.search(raw) is None
    for token in CORPUS_TOKENS:
        assert token not in raw
    for match in EMAIL_RE.finditer(raw):
        addr = match.group(0)
        assert addr == "git" + AT + "github.com" or addr.endswith(
            AT + "users.noreply.github.com"
        )


def test_results_json_fingerprint_stride1_scan_zero():
    raw = RESULTS.read_text(encoding="utf-8")
    fpset = set(json.loads(FINGERPRINTS.read_text(encoding="utf-8"))["fingerprints"])
    assert fpset
    norm = re.sub(r"[\s\u200b\u200c\u200d\ufeff]", "", raw)
    hits = 0
    for i in range(0, max(0, len(norm) - 120 + 1)):
        token = hashlib.sha256(norm[i : i + 120].encode("utf-8")).hexdigest()[:24]
        if token in fpset:
            hits += 1
    assert hits == 0


# ---------------------------------------------------------------------------
# evals/run_all.py CLI: --suite all, --out, --check
# ---------------------------------------------------------------------------


def test_suite_all_prints_ordered_suite_lines(all_run):
    proc = all_run["proc"]
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "ERR " not in proc.stdout
    got = {}
    for line in proc.stdout.splitlines():
        m = re.match(r"^SUITE (\S+) ok=(true|false) passed=(\d+) failed=(\d+)$", line)
        if m:
            got[m.group(1)] = (m.group(2), int(m.group(3)), int(m.group(4)))
    assert list(got.keys()) == SUITE_ORDER
    for name in SUITE_ORDER:
        assert got[name] == ("true", EXPECT_PASSED[name], 0), name
    lines = proc.stdout.splitlines()
    assert lines[-1] == "EVAL_ALL PASS suites=11 passed=%d failed=0" % EXPECT_TOTAL


def test_suite_all_out_matches_committed(all_run, committed_bytes):
    assert all_run["proc"].returncode == 0
    assert all_run["bytes"] == committed_bytes


def test_check_on_committed_passes(check_run):
    assert check_run.returncode == 0, check_run.stdout + check_run.stderr
    lines = check_run.stdout.splitlines()
    assert lines[-1] == "EVAL_CHECK PASS suites=11 suite=all"


def test_check_tampered_fails_without_local_path(tmp_path):
    raw = RESULTS.read_text(encoding="utf-8")
    tampered = tmp_path / "tampered.json"
    tampered.write_text(
        raw.replace('"eval_id": "v0.1.0"', '"eval_id": "v0.1.0-tampered"', 1),
        encoding="utf-8",
    )
    proc = _run([str(RUN_ALL), "--suite", "all", "--check", str(tampered)])
    assert proc.returncode == 1
    assert "EVAL_CHECK FAIL suites=11 suite=all" in proc.stdout
    assert "ERR CHECK:" in proc.stdout
    assert str(REPO_ROOT) not in proc.stdout
    assert LOCAL_PATH_RE.search(proc.stdout) is None


def test_check_mutated_json_reports_diff_details(tmp_path):
    doc = json.loads(RESULTS.read_text(encoding="utf-8"))
    doc["summary"]["passed"] = doc["summary"]["passed"] + 1
    mutated = tmp_path / "mutated.json"
    mutated.write_text(
        json.dumps(doc, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    proc = _run([str(RUN_ALL), "--suite", "all", "--check", str(mutated)])
    assert proc.returncode == 1
    out = proc.stdout
    assert "ERR CHECK:" in out
    assert "first difference at byte=" in out
    assert "expected_sha256=" in out
    assert "actual_sha256=" in out
    assert "differing_lines=" in out
    assert "EVAL_CHECK FAIL suites=11 suite=all" in out
    assert str(REPO_ROOT) not in out
    assert LOCAL_PATH_RE.search(out) is None


def test_out_and_check_are_mutually_exclusive(tmp_path):
    target = tmp_path / "x.json"
    proc = _run(
        [str(RUN_ALL), "--suite", "all", "--out", str(target), "--check", str(target)]
    )
    assert proc.returncode == 2
    assert "error" in (proc.stdout + proc.stderr).lower()


def test_out_only_supported_with_suite_all(tmp_path):
    target = tmp_path / "no.json"
    proc = _run([str(RUN_ALL), "--suite", "citations", "--out", str(target)])
    assert proc.returncode == 2
    assert "--out is only supported with --suite all" in proc.stderr


def test_check_only_supported_with_suite_all(tmp_path):
    target = tmp_path / "no.json"
    proc = _run([str(RUN_ALL), "--suite", "citations", "--check", str(target)])
    assert proc.returncode == 2
    assert "--check is only supported with --suite all" in proc.stderr


def test_unknown_suite_rejected():
    proc = _run([str(RUN_ALL), "--suite", "definitely-not-a-suite"])
    assert proc.returncode == 2
    assert "error" in (proc.stdout + proc.stderr).lower()


def test_help_lists_required_flags():
    proc = _run([str(RUN_ALL), "--help"])
    assert proc.returncode == 0
    text = proc.stdout + proc.stderr
    for flag in ("--suite", "--out", "--check", "all"):
        assert flag in text
    assert "citations_corpus" in text
    assert "retrieval_live" in text


def test_hostile_corpus_env_out_identical(tmp_path, committed_bytes):
    out = tmp_path / "hostile.json"
    proc = _run(
        [str(RUN_ALL), "--suite", "all", "--out", str(out)],
        env=_env(corpus="/nonexistent/corpus-placeholder"),
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "ERR " not in proc.stdout
    assert out.read_bytes() == committed_bytes
    assert proc.stdout.splitlines()[-1] == "EVAL_ALL PASS suites=11 passed=%d failed=0" % EXPECT_TOTAL


@pytest.mark.parametrize("suite,expected", list(EXPECT_PASSED.items()))
def test_single_suite_exits_zero_with_expected_count(suite, expected):
    proc = _run([str(RUN_ALL), "--suite", suite])
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "SUITE %s ok=true passed=%d failed=0" % (suite, expected) in proc.stdout.splitlines()
    assert "ERR " not in proc.stdout


# ---------------------------------------------------------------------------
# Optional suites: citations_corpus / retrieval_live
# ---------------------------------------------------------------------------


def test_citations_corpus_skips_when_corpus_unset():
    proc = _run([str(RUN_ALL), "--suite", "citations_corpus"])
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "SKIP citations_corpus: corpus_unset" in proc.stdout.splitlines()


def test_citations_corpus_skips_when_corpus_invalid(tmp_path):
    proc = _run(
        [str(RUN_ALL), "--suite", "citations_corpus"],
        env=_env(corpus=str(tmp_path / "missing-corpus")),
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "SKIP citations_corpus: corpus_invalid" in proc.stdout.splitlines()
    assert "NOTE: corpus path invalid" in proc.stderr


def test_retrieval_live_skips_without_data_or_passes():
    index = REPO_ROOT / "data" / "index.sqlite"
    chunks = REPO_ROOT / "data" / "cleaned" / "chunks.jsonl"
    proc = _run([str(RUN_ALL), "--suite", "retrieval_live"], timeout=1200)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    if index.is_file() and chunks.is_file():
        assert any(
            line.startswith("SUITE retrieval_live ok=true") for line in proc.stdout.splitlines()
        ), proc.stdout
    else:
        assert "SKIP retrieval_live: index_missing" in proc.stdout.splitlines()


# ---------------------------------------------------------------------------
# Evaluation report contract
# ---------------------------------------------------------------------------


def test_report_line_count_and_newline(report_text):
    lines = report_text.splitlines()
    assert 90 <= len(lines) <= 500
    assert report_text.endswith("\n")
    assert "\r" not in report_text


def test_report_h2_sections_exact(report_text):
    h2 = [line for line in report_text.splitlines() if line.startswith("## ")]
    assert h2 == REPORT_H2


def test_report_required_keywords(report_text):
    for keyword in REPORT_KEYWORDS:
        assert keyword in report_text, keyword


def test_report_section_keywords(report_text):
    sections = _split_sections(report_text)
    for section, keywords in REPORT_SECTION_KW.items():
        body = sections.get(section, "")
        assert body, section
        for keyword in keywords:
            assert keyword in body, (section, keyword)


def test_report_suite_table_matches_results(report_text, results_doc):
    lines = report_text.splitlines()
    header = "| 套件 | ok | passed | failed | 关键指标 |"
    tstart = next(i for i, line in enumerate(lines) if line.strip() == header)
    assert "---" in lines[tstart + 1]
    for idx, name in enumerate(SUITE_ORDER):
        row = lines[tstart + 2 + idx]
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        assert len(cells) >= 5, row
        entry = results_doc["suites"][name]
        assert cells[0] == name
        assert cells[1] == ("true" if entry["ok"] else "false")
        assert cells[2] == str(entry["passed"])
        assert cells[3] == str(entry["failed"])
        assert cells[4]


def test_report_numbers_consistent_with_results(report_text, results_doc):
    for phrase in ["recall@5", "0.90", "7373", "12,000", "68", "120", "15/15", "13/13", "100%", "11/11"]:
        assert phrase in report_text, phrase
    assert str(results_doc["summary"]["passed"]) in report_text
    assert "429" in report_text
    assert "429" == str(results_doc["summary"]["passed"])
    assert "素材未覆盖" in report_text
    sections = _split_sections(report_text)
    assert "TQ-02" in sections["## 方法"] and "TQ-03" in sections["## 方法"]


def test_report_disclaimer_and_no_forbidden_literals(report_text):
    assert "仅供学习研究" in report_text
    assert "不构成投资建议" in report_text
    for word in PROMISE_WORDS + DIRECTION_WORDS:
        assert word not in report_text, word
    for token in CORPUS_TOKENS:
        assert token not in report_text, token
    for word in ISOLATION_WORDS:
        assert word not in report_text, word
    assert LOCAL_PATH_RE.search(report_text) is None
    for match in EMAIL_RE.finditer(report_text):
        addr = match.group(0)
        assert addr == "git" + AT + "github.com" or addr.endswith(
            AT + "users.noreply.github.com"
        )


# ---------------------------------------------------------------------------
# Source hygiene / asset presence
# ---------------------------------------------------------------------------


def test_run_all_source_hygiene():
    text = RUN_ALL.read_text(encoding="utf-8")
    assert "\r" not in text
    assert text.endswith("\n")
    assert ("XinShen" + "Trades") not in text
    for word in ["req" + "uests", "url" + "lib", "ht" + "tpx", "soc" + "ket"]:
        assert re.search(r"\b" + re.escape(word) + r"\b", text) is None, word
    tree = ast.parse(text)
    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                mods.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.level and node.level > 0:
                continue
            if node.module:
                mods.add(node.module.split(".")[0])
    allowed = set(sys.stdlib_module_names) | {"__future__", "premise_distill"}
    assert mods <= allowed, sorted(mods - allowed)


def test_eval_assets_present():
    schemas = sorted((REPO_ROOT / "evals" / "schema").glob("*.json"))
    assert len(schemas) >= 2
    seed_dir = REPO_ROOT / "evals" / "seed"
    for name in [
        "citation_cases.json",
        "refusal_cases.json",
        "rule_tristate_cases.json",
        "teaching_qa.json",
        "record_review_case.json",
        "synthetic_ledger.csv",
    ]:
        assert (seed_dir / name).is_file(), name
    assert (REPO_ROOT / "evals" / "retrieval_golden.json").is_file()
    assert (REPO_ROOT / "evals" / "results" / "retrieval-v0.json").is_file()


def test_demo_check_artifacts_are_synthetic_and_stable():
    demo_dir = REPO_ROOT / "examples" / "demo"
    for name in ["entry-review.md", "history-review.md", "refusal-out-of-scope.md", "separate-sources.md", "teach-answer.md"]:
        text = (demo_dir / name).read_text(encoding="utf-8")
        assert "2026-" not in text
        assert ("XinShen" + "Trades") not in text
        assert "仅供学习研究" in text
        assert "不构成投资建议" in text
