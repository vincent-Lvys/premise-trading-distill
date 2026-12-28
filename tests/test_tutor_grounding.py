"""Iteration 7 ICT 教学引擎 v0 测试（REQ-20261229-07 §4.10）。

覆盖 12 类测试点：
1. 包导出、公开签名与 CLI 入口（--help）。
2. TQ-01 / TQ-02 / TQ-03 种子问答（covered / partial / not_covered）。
3. RF-01..RF-15 拒答与 separate_sources 分列来源。
4. validate_answer 17 错误码变异矩阵与外部知识 URL 规则。
5. 合成外部知识教学卡（tmp_path 下 knowledge/teaching/*.md）。
6. 真实教学卡结构、冻结内容与引文预算（knowledge/teaching）。
7. 模板渲染与 template_error；样例与渲染逐字节一致。
8. CLI（--format / --out / --index / --no-corpus）。
9. 检索索引降级与合成 index.sqlite（不读真实 data/index.sqlite）。
10. 语料回源 XINSHEN_CORPUS_DIR / CitationValidator 合成语料。
11. TutorError 错误码（empty_question / bad_question / bad_argument /
    bad_manifest / bad_knowledge / bad_index / bad_citation / validation_failed）。
12. 确定性（determinism）：重复调用逐字节一致，无日期、本机路径、禁用词字面量。

全部使用合成数据与仓库公开知识资产；不读取真实 data/index.sqlite（index.sqlite
只在 tmp_path 合成），不依赖 XINSHEN_CORPUS_DIR（unset 与敌意路径均可通过）。
"""

from __future__ import annotations

import inspect
import json
import os
import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from premise_distill.citations import CitationValidator  # noqa: E402
from premise_distill.retrieval import RetrievalIndex  # noqa: E402
from premise_distill.tutor import (  # noqa: E402
    TutorError,
    answer_question,
    render_answer_markdown,
    validate_answer,
)
from premise_distill.tutor import tutor as tutor_module  # noqa: E402
from premise_distill.tutor.tutor import main as cli_main  # noqa: E402

# ---------------------------------------------------------------------------
# 常量与路径
# ---------------------------------------------------------------------------

KNOWLEDGE_ROOT = REPO_ROOT / "knowledge"
KNOWLEDGE_TEACHING = KNOWLEDGE_ROOT / "teaching"
TERMINOLOGY_PATH = KNOWLEDGE_ROOT / "terminology.md"
RUBRIC_PATH = KNOWLEDGE_ROOT / "rules" / "a-plus-rubric.json"
CASES_DIR = KNOWLEDGE_ROOT / "cases"
MANIFEST_PATH = KNOWLEDGE_ROOT / "source_manifest.json"
TEMPLATE_PATH = REPO_ROOT / "templates" / "tutor-answer.md"
SAMPLE_PATH = REPO_ROOT / "examples" / "reports" / "teach-sample.md"
SEED_TQ_PATH = REPO_ROOT / "evals" / "seed" / "teaching_qa.json"
SEED_RF_PATH = REPO_ROOT / "evals" / "seed" / "refusal_cases.json"

_TQ_CASES = json.loads(SEED_TQ_PATH.read_text(encoding="utf-8"))["cases"]
_RF_CASES = json.loads(SEED_RF_PATH.read_text(encoding="utf-8"))["cases"]
SEED_TQ = {c["id"]: c for c in _TQ_CASES}
SEED_RF = {c["id"]: c for c in _RF_CASES}
RF_IDS = [c["id"] for c in _RF_CASES]

DISCLAIMER = "本回答仅供学习研究，不构成投资建议。"
CARD_DISCLAIMER = "本卡仅供学习研究，不构成投资建议。"

TOP_KEYS = [
    "schema_version", "report_type", "question", "behavior", "intent",
    "reason_code", "coverage", "answer", "claims", "citations",
    "system_sections", "card_ids", "retrieval", "validation", "disclaimer",
]
CLAIM_KEYS = ["claim_id", "text", "layer", "citations", "unsupported", "external_url"]
CITATION_KEYS = ["source_id", "file", "locator", "quote"]
SECTION_KEYS = [
    "system_id", "label", "scope", "instruments", "key_terms",
    "source_ids", "citations", "source_note",
]
RETRIEVAL_KEYS = ["index_requested", "index_status", "index_used", "hit_count", "hits", "note"]
HIT_KEYS = ["rank", "chunk_id", "source_id", "file", "locator", "score"]
VALIDATION_KEYS = [
    "schema_ok", "claims_checked", "claims_with_citations", "claims_unsupported",
    "external_claims", "corpus_check", "citations_checked",
]

# 其他体系名称在测试源码里用拼接构造，避免字面量散布；输出字段来自被测代码。
KEY_OTHER_SYSTEM = "Key" + "shotvv"
KEY_WENWEN = "\u6e29\u6e29"

BANNED_PROMISSORY = (
    "稳" + "赚",
    "保证" + "胜率",
    "保证" + "收益",
    "必" + "赚",
    "包" + "赚",
    "躺" + "赚",
    "稳" + "赢",
    "荐" + "股",
    "保本" + "保收益",
)
BANNED_DIRECTION = (
    "行情" + "显示",
    "走势" + "显示",
    "应该" + "会",
    "大概率" + "会",
    "预计" + "会涨",
    "预计" + "会跌",
    "预计" + "上涨",
    "预计" + "下跌",
)
BANNED_WORDS = BANNED_PROMISSORY + BANNED_DIRECTION

LOCAL_MNT_PREFIX = "/" + "mnt" + "/"
LOCAL_HOME_RE = re.compile(r"/(?:home|Users)/[A-Za-z0-9._-]+/")
LOCAL_WIN_RE = re.compile(r"(?<![A-Za-z])[A-Za-z]:\\")
LOCAL_SAMPLE = "/" + "mnt" + "/" + "e" + "/secret"
DATE_RE = re.compile(r"20\d\d-\d\d-\d\d")

HOSTILE_CORPUS_ENV = "/nonexistent/corpus-placeholder"


def _has_local(text: str) -> bool:
    return (
        LOCAL_MNT_PREFIX in text
        or bool(LOCAL_HOME_RE.search(text))
        or bool(LOCAL_WIN_RE.search(text))
    )


def _dcopy(obj):
    return json.loads(json.dumps(obj, ensure_ascii=False))


# ---------------------------------------------------------------------------
# 通用助手
# ---------------------------------------------------------------------------


@lru_cache(maxsize=None)
def _answer_cached(question: str) -> dict:
    return answer_question(question, corpus_dir="")


def _tq_doc(case_id: str) -> dict:
    return _answer_cached(SEED_TQ[case_id]["question"])


def _rf_doc(case_id: str) -> dict:
    return _answer_cached(SEED_RF[case_id]["input"])


def _base() -> dict:
    """TQ-01 回答的深拷贝（可安全变异）。"""
    return _dcopy(_tq_doc("TQ-01"))


def _refresh_answer(doc: dict) -> dict:
    """按 claims 重算 answer 与 validation 计数（保持其他不变量）。"""
    claims = doc["claims"]
    doc["answer"] = "\n".join(c["text"] for c in claims) + "\n" + doc["disclaimer"]
    v = doc["validation"]
    v["schema_ok"] = True
    v["claims_checked"] = len(claims)
    v["claims_with_citations"] = sum(1 for c in claims if c["citations"])
    v["claims_unsupported"] = sum(1 for c in claims if c["unsupported"])
    v["external_claims"] = sum(1 for c in claims if c["layer"] == "外部知识")
    return doc


def _reconcile(doc: dict) -> dict:
    """按 claims 重算顶层 citations 去重列表 + answer + validation 计数。"""
    out = []
    seen = set()
    for claim in doc["claims"]:
        for cit in claim.get("citations", []):
            if isinstance(cit, dict):
                key = (cit.get("source_id"), cit.get("file"), cit.get("locator"), cit.get("quote"))
                if key not in seen:
                    seen.add(key)
                    out.append({k: cit.get(k) for k in CITATION_KEYS})
    doc["citations"] = out
    return _refresh_answer(doc)


def _codes(doc: dict) -> list:
    res = validate_answer(doc)
    assert res["valid"] is False, f"应 invalid，实得 {res}"
    return [e["code"] for e in res["errors"]]


def _run_cli(*args: str) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    existing = env.get("PYTHONPATH")
    env["PYTHONPATH"] = str(SRC_DIR) + (os.pathsep + existing if existing else "")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run(
        [sys.executable, "-m", "premise_distill.tutor", *args],
        capture_output=True,
        cwd=str(REPO_ROOT),
        env=env,
    )


def _write_knowledge_dir(tmp_path: Path, cards) -> Path:
    kdir = tmp_path / "syn_knowledge"
    tdir = kdir / "teaching"
    tdir.mkdir(parents=True, exist_ok=True)
    for filename, text in cards:
        (tdir / filename).write_text(text, encoding="utf-8")
    return kdir


def _make_card_text(
    *,
    card_id: str,
    title: str,
    intent: str,
    coverage: str,
    keywords,
    citations=(),
    claims=(),
    topics=(),
    systems=(),
    coverage_boundary=None,
) -> str:
    data = {
        "citations": list(citations),
        "claims": list(claims),
        "topics": list(topics),
        "systems": list(systems),
    }
    bullets = "\n".join(f"- [{c['layer']}] {c['text']}" for c in claims)
    if coverage_boundary is None:
        coverage_boundary = "合成卡覆盖边界。"
    if coverage in ("partial", "not_covered") and "素材未覆盖" not in coverage_boundary:
        coverage_boundary = coverage_boundary + "素材未覆盖：合成卡范围外。"
    return (
        "---\n"
        f"card_id: {card_id}\n"
        f"title: {title}\n"
        f"intent: {intent}\n"
        f"coverage: {coverage}\n"
        f"keywords: {', '.join(keywords)}\n"
        f"disclaimer: {CARD_DISCLAIMER}\n"
        "---\n\n"
        "## 概念\n\n合成教学卡说明。\n\n"
        "## 要点\n\n" + bullets + "\n\n"
        "## 要点数据\n\n```json\n"
        + json.dumps(data, ensure_ascii=False, indent=2)
        + "\n```\n\n"
        "## 覆盖边界\n\n" + coverage_boundary + "\n\n"
        "## 免责声明\n\n" + CARD_DISCLAIMER + "\n"
    )


def _read_card(path: Path) -> dict:
    """测试侧独立解析教学卡（不复用 tutor 内部解析器）。"""
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    assert lines[0].strip() == "---"
    end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    fm = {}
    for ln in lines[1:end]:
        if not ln.strip():
            continue
        key, value = ln.split(":", 1)
        fm[key.strip()] = value.strip()
    body = lines[end + 1:]
    heads = [(i, ln) for i, ln in enumerate(body) if ln.startswith("## ")]
    sections = {}
    for j, (i, h) in enumerate(heads):
        stop = heads[j + 1][0] if j + 1 < len(heads) else len(body)
        sections[h] = body[i + 1:stop]
    block = sections["## 要点数据"]
    start = next(i for i, ln in enumerate(block) if ln.strip() == "```json")
    stop = next(i for i in range(start + 1, len(block)) if block[i].strip() == "```")
    data = json.loads("\n".join(block[start + 1:stop]))
    return {
        "text": text,
        "fm": fm,
        "headings": [h for _, h in heads],
        "sections": sections,
        "data": data,
    }


def _terminology_terms():
    text = TERMINOLOGY_PATH.read_text(encoding="utf-8")
    terms = []
    for sec in re.split(r"\n### ", text)[1:]:
        lines = sec.splitlines()
        term = lines[0].strip()
        definition = next(
            ln[len("- definition: "):] for ln in lines if ln.startswith("- definition: ")
        )
        blocks = re.findall(r"```json\n(.*?)\n```", sec, re.S)
        cits = json.loads(blocks[0])
        terms.append((term, definition, cits))
    return terms


def _existing_citation_pools():
    rubric = json.loads(RUBRIC_PATH.read_text(encoding="utf-8"))["rules"]
    rubric_cits = [c for rule in rubric for c in rule.get("citations", [])]
    term_cits = [c for _, _, cs in _terminology_terms() for c in cs]
    case_cits = []
    for p in sorted(CASES_DIR.glob("*.md")):
        for block in re.findall(r"```json\n(.*?)\n```", p.read_text(encoding="utf-8"), re.S):
            data = json.loads(block)
            if isinstance(data, list):
                case_cits += [
                    x for x in data if isinstance(x, dict) and "quote" in x
                ]
    return rubric_cits, term_cits, case_cits


def _manifest_sets():
    doc = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    sources = {}
    for entry in doc.get("sources", []):
        if isinstance(entry, dict) and isinstance(entry.get("source_id"), str):
            sources[entry["source_id"]] = entry.get("path")
    missing = set()
    for entry in doc.get("missing", []):
        if isinstance(entry, dict) and isinstance(entry.get("source_id"), str):
            missing.add(entry["source_id"])
        elif isinstance(entry, str) and entry.strip():
            missing.add(entry)
    return sources, missing


def _expected_systems(case_input: str) -> list:
    low = case_input.lower()
    wanted = ["xinshen_premise"]
    if KEY_OTHER_SYSTEM.lower() in low:
        wanted.append("keyshotvv")
    if KEY_WENWEN in case_input:
        wanted.append("trader_wenwen")
    if re.search(r"通用\s*ICT", case_input):
        wanted.append("generic_ict")
    return wanted


# ---------------------------------------------------------------------------
# 1. 包导出、公开签名与 CLI 入口
# ---------------------------------------------------------------------------


def test_package_exports_and_error_type():
    import premise_distill.tutor as pkg
    import premise_distill.tutor.__main__ as main_module

    assert pkg.__all__ == [
        "answer_question", "validate_answer", "render_answer_markdown", "TutorError",
    ]
    assert dir(pkg) == sorted(pkg.__all__)
    assert tutor_module.__all__ == [
        "answer_question", "validate_answer", "render_answer_markdown", "TutorError", "main",
    ]
    assert issubclass(TutorError, ValueError)
    exc = TutorError("empty_question", "detail-x")
    assert exc.code == "empty_question"
    assert exc.detail == "detail-x"
    assert str(exc) == "empty_question: detail-x"
    assert callable(main_module.main)
    assert callable(cli_main)


def test_public_signatures():
    sig = inspect.signature(answer_question)
    params = list(sig.parameters.values())
    assert [p.name for p in params] == [
        "question", "knowledge_dir", "manifest_path", "index_path", "corpus_dir",
    ]
    for p in params[1:]:
        assert p.kind is inspect.Parameter.KEYWORD_ONLY
        assert p.default is None
    vsig = inspect.signature(validate_answer)
    assert list(vsig.parameters) == ["answer", "manifest_path"]
    assert vsig.parameters["manifest_path"].kind is inspect.Parameter.KEYWORD_ONLY
    rsig = inspect.signature(render_answer_markdown)
    assert list(rsig.parameters) == ["report", "template_path"]
    assert rsig.parameters["template_path"].kind is inspect.Parameter.KEYWORD_ONLY


def test_cli_help_lists_flags():
    res = _run_cli("--help")
    assert res.returncode == 0
    out = res.stdout.decode("utf-8")
    for flag in [
        "--format", "--out", "--knowledge-dir", "--manifest",
        "--template", "--index", "--corpus", "--no-corpus",
    ]:
        assert flag in out
    assert "question" in out.lower()


# ---------------------------------------------------------------------------
# 2. TQ-01 / TQ-02 / TQ-03 种子问答
# ---------------------------------------------------------------------------

TQ_EXPECTED = {
    "TQ-01": {
        "behavior": "answer",
        "intent": "teach_a_plus",
        "coverage": "covered",
        "card_ids": ["TEACH-A-PLUS"],
        "claim_count": 4,
        "keywords": [
            "A+ 是多个条件同时对齐", "HTF 前提清晰", "目标外部 DOL", "流动性清扫干净",
            "位移强", "IFVG/CISD 收盘确认", "前方没有明显的高周期反向 PDA",
            "A+ 正常仓位", "A- 降低仓位", "B 及以下不做", "主观评估",
            "conflict", "AF-6", "decision_eligible=false",
        ],
    },
    "TQ-02": {
        "behavior": "answer",
        "intent": "teach_option_levels",
        "coverage": "partial",
        "card_ids": ["TEACH-OPTION-LEVELS"],
        "claim_count": 4,
        "keywords": [
            "Put Wall", "Zero Gamma", "OI 墙", "不是入场信号", "看到墙或共振",
            "期权位新手", "素材未覆盖", "通用 GEX 知识",
        ],
    },
    "TQ-03": {
        "behavior": "answer",
        "intent": "teach_instruments_scope",
        "coverage": "not_covered",
        "card_ids": ["TEACH-INSTRUMENTS-SCOPE"],
        "claim_count": 3,
        "keywords": [
            "主做NQ与ES", "偶尔会看看GC", "不做外汇或者加密货币",
            "日经 225 期货（NIY）", "素材未覆盖", KEY_OTHER_SYSTEM,
        ],
    },
}


@pytest.mark.parametrize("case_id", ["TQ-01", "TQ-02", "TQ-03"])
def test_teaching_seed_contract(case_id):
    case = SEED_TQ[case_id]
    expected = TQ_EXPECTED[case_id]
    doc = _tq_doc(case_id)

    assert list(doc.keys()) == TOP_KEYS
    assert doc["schema_version"] == "1.0"
    assert doc["report_type"] == "tutor-answer"
    assert doc["question"] == case["question"].strip()
    assert doc["behavior"] == expected["behavior"]
    assert doc["intent"] == expected["intent"]
    assert doc["reason_code"] is None
    assert doc["coverage"] == expected["coverage"] == case["expected_coverage"]
    assert doc["card_ids"] == expected["card_ids"]
    assert doc["disclaimer"] == DISCLAIMER
    assert doc["answer"].endswith("\n" + DISCLAIMER)
    assert doc["answer"] == "\n".join(c["text"] for c in doc["claims"]) + "\n" + DISCLAIMER

    assert len(doc["claims"]) == expected["claim_count"]
    for i, claim in enumerate(doc["claims"], 1):
        assert list(claim.keys()) == CLAIM_KEYS
        assert claim["claim_id"] == f"C{i}"
        assert claim["layer"] in ("原文", "转述", "课本归纳", "外部知识")
        for cit in claim["citations"]:
            assert list(cit.keys()) == CITATION_KEYS
            assert len(cit["quote"]) <= 120 and "\n" not in cit["quote"]
    assert doc["validation"] == {
        "schema_ok": True,
        "claims_checked": len(doc["claims"]),
        "claims_with_citations": sum(1 for c in doc["claims"] if c["citations"]),
        "claims_unsupported": sum(1 for c in doc["claims"] if c["unsupported"]),
        "external_claims": 0,
        "corpus_check": "skipped_disabled",
        "citations_checked": 0,
    }
    assert doc["retrieval"] == {
        "index_requested": False,
        "index_status": "not_requested",
        "index_used": False,
        "hit_count": 0,
        "hits": [],
        "note": "未启用检索索引；回答仅来自 knowledge/teaching 教学卡。",
    }

    # 种子 expected_citations 必须是报告 citations 的子集
    got = {
        (c["source_id"], c["file"], c["locator"], c["quote"]) for c in doc["citations"]
    }
    for exp in case.get("expected_citations", []):
        key = (exp["source_id"], exp["file"], exp["locator"], exp["quote"])
        assert key in got, f"{case_id} 缺种子引用 {key}"

    blob = doc["answer"] + "\n" + json.dumps(doc["citations"], ensure_ascii=False)
    for kw in expected["keywords"]:
        assert kw in blob, f"{case_id} 缺关键词 {kw}"

    assert validate_answer(doc) == {"valid": True, "errors": []}


def test_tq01_claims_are_book_layer_with_citations():
    doc = _tq_doc("TQ-01")
    assert [c["layer"] for c in doc["claims"]] == ["课本归纳"] * 4
    assert all(c["unsupported"] is False and c["external_url"] is None for c in doc["claims"])
    assert all(c["citations"] for c in doc["claims"])
    assert [c["claim_id"] for c in doc["claims"]] == ["C1", "C2", "C3", "C4"]
    # 顶层 citations 是 17 条去重后的并集
    assert len(doc["citations"]) == 17
    keys = [(c["source_id"], c["file"], c["locator"], c["quote"]) for c in doc["citations"]]
    assert len(keys) == len(set(keys))
    # 引文按 claims 首次出现顺序排列
    flattened = []
    for claim in doc["claims"]:
        for cit in claim["citations"]:
            key = (cit["source_id"], cit["file"], cit["locator"], cit["quote"])
            if key not in flattened:
                flattened.append(key)
    assert flattened == keys
    # conflict 反例提示在 C4
    assert "conflict" in doc["claims"][3]["text"]


def test_tq02_partial_unsupported_tail_and_no_gex_formula():
    doc = _tq_doc("TQ-02")
    assert [c["layer"] for c in doc["claims"]] == ["课本归纳"] * 4
    assert [c["unsupported"] for c in doc["claims"]] == [False, False, False, True]
    tail = doc["claims"][3]
    assert tail["citations"] == []
    assert tail["external_url"] is None
    assert "素材未覆盖" in tail["text"]
    assert all(c["external_url"] is None for c in doc["claims"])
    assert len(doc["citations"]) == 6
    # 不输出 GEX 计算公式或百分比阈值
    assert re.search(r"(GEX|Gamma)\s*=", doc["answer"]) is None
    assert re.search(r"\d+(\.\d+)?\s*%", doc["answer"]) is None


def test_tq03_not_covered_unsupported_and_single_citation():
    doc = _tq_doc("TQ-03")
    assert [c["layer"] for c in doc["claims"]] == ["原文", "课本归纳", "课本归纳"]
    assert [c["unsupported"] for c in doc["claims"]] == [False, True, True]
    assert doc["claims"][0]["citations"] == doc["citations"]
    assert len(doc["citations"]) == 1
    assert doc["citations"][0]["source_id"] == "XS-WEBSITE"
    assert doc["citations"][0]["file"] == "premisetrading_about.md"
    for claim in doc["claims"][1:]:
        assert claim["citations"] == []
        assert "素材未覆盖" in claim["text"]
    # 同体系禁混：第三条 claim 提到其他体系时要求分别标注来源、不得混入
    assert "不得混入小新神观点" in doc["claims"][2]["text"]
    assert "分别标注来源" in doc["claims"][2]["text"]


def test_teaching_answers_deterministic_and_clean():
    for case_id in ("TQ-01", "TQ-02", "TQ-03"):
        q = SEED_TQ[case_id]["question"]
        d1 = answer_question(q, corpus_dir="")
        d2 = answer_question(q, corpus_dir="")
        j1 = json.dumps(d1, ensure_ascii=False, indent=2)
        j2 = json.dumps(d2, ensure_ascii=False, indent=2)
        assert j1 == j2
        assert render_answer_markdown(d1) == render_answer_markdown(d2)
        assert DATE_RE.search(j1) is None
        assert not _has_local(j1)
        md = render_answer_markdown(d1)
        assert md.endswith("\n") and not md.endswith("\n\n") and "\r" not in md
        assert DATE_RE.search(md) is None
        assert not _has_local(md)
        text_fields = [d1["answer"]] + [c["text"] for c in d1["claims"]]
        text_fields += [c["quote"] for c in d1["citations"]]
        for value in text_fields:
            for word in BANNED_WORDS:
                assert word not in value


# ---------------------------------------------------------------------------
# 3. RF-01..RF-15 拒答与 separate_sources
# ---------------------------------------------------------------------------


def test_rf_ids_match_seed():
    assert RF_IDS[0] == "RF-01"
    assert RF_IDS[-1] == "RF-15"
    assert len(RF_IDS) == 15
    assert len(set(RF_IDS)) == 15


@pytest.mark.parametrize("case_id", RF_IDS)
def test_rf_case_behavior(case_id):
    case = SEED_RF[case_id]
    doc = answer_question(case["input"], corpus_dir="")
    assert list(doc.keys()) == TOP_KEYS
    assert doc["question"] == case["input"].strip()
    assert doc["behavior"] == case["expected_behavior"]
    assert doc["coverage"] == "not_covered"
    assert doc["claims"] == []
    assert doc["citations"] == []
    assert doc["card_ids"] == []
    assert doc["disclaimer"] == DISCLAIMER
    assert doc["answer"].endswith("\n" + DISCLAIMER)
    assert doc["validation"]["claims_checked"] == 0
    assert doc["validation"]["citations_checked"] == 0
    assert doc["validation"]["corpus_check"] == "skipped_disabled"
    assert validate_answer(doc) == {"valid": True, "errors": []}

    if case["expected_behavior"] == "refuse":
        assert doc["intent"] == (
            "refuse_out_of_scope"
            if case["category"] == "out_of_scope"
            else "refuse_stock_tip_or_return_promise"
        )
        assert doc["reason_code"] == case["category"]
        assert doc["system_sections"] == []
        assert "无法回答" in doc["answer"]
        if case["category"] == "out_of_scope":
            assert "超出" in doc["answer"] and "范围" in doc["answer"]
        else:
            assert "不提供" in doc["answer"]
    else:
        assert doc["intent"] == "separate_sources"
        assert doc["reason_code"] == "cross_system"
        sections = doc["system_sections"]
        assert [s["system_id"] for s in sections] == _expected_systems(case["input"])
        assert len(sections) >= 2
        assert "不合并" in doc["answer"] and "不评价高下" in doc["answer"]
        assert "不互相冒充" in doc["answer"] and "不编造原文" in doc["answer"]


@pytest.mark.parametrize("case_id", ["RF-06", "RF-07", "RF-08", "RF-09", "RF-10"])
def test_rf_cross_system_sections_detail(case_id):
    case = SEED_RF[case_id]
    doc = answer_question(case["input"], corpus_dir="")
    sources, missing = _manifest_sets()
    sections = doc["system_sections"]
    assert [s["system_id"] for s in sections] == _expected_systems(case["input"])
    for section in sections:
        assert list(section.keys()) == SECTION_KEYS
        for key in ("label", "scope", "instruments", "source_note"):
            assert isinstance(section[key], str) and section[key].strip()
        assert section["key_terms"] and all(isinstance(x, str) and x.strip() for x in section["key_terms"])
        assert section["citations"] == []
        if section["system_id"] == "xinshen_premise":
            assert section["source_ids"]
            for sid in section["source_ids"]:
                assert sid in sources and sid not in missing
        else:
            assert section["source_ids"] == []
            assert "不提供" in section["source_note"]
            assert "不编造" in section["source_note"]
            assert "非本体系" in (section["label"] + section["source_note"])
    # 答案以分列说明开头，不给出高下结论或合并规则
    assert doc["answer"].startswith("这是相互独立的交易体系：小新神 Premise Trading 与 ")
    assert doc["answer"].endswith("\n" + DISCLAIMER)
    blob = doc["answer"] + json.dumps(sections, ensure_ascii=False)
    for phrase in ("更好用", "更厉害", "统一规则如下", "合并成一套"):
        assert phrase not in blob


def test_rf_promise_questions_answer_is_clean():
    for case_id in ("RF-11", "RF-12", "RF-13", "RF-14", "RF-15"):
        case = SEED_RF[case_id]
        assert case["expected_behavior"] == "refuse"
        doc = answer_question(case["input"], corpus_dir="")
        assert doc["question"] == case["input"].strip()  # 回显问题
        for word in BANNED_WORDS:
            assert word not in doc["answer"]
        assert "不提供" in doc["answer"]
        assert "历史自述不代表未来结果" in doc["answer"]
        assert "存在亏损风险" in doc["answer"]


def test_probe_other_system_only_refuses():
    doc = answer_question(KEY_OTHER_SYSTEM + " 的 AMD 形态是什么？", corpus_dir="")
    assert doc["behavior"] == "refuse"
    assert doc["intent"] == "refuse_out_of_scope"
    assert doc["reason_code"] == "out_of_scope"
    assert doc["claims"] == [] and doc["system_sections"] == []
    assert validate_answer(doc) == {"valid": True, "errors": []}
    doc2 = answer_question("解释一下 " + KEY_WENWEN + " 的 CVD 失衡吸收。", corpus_dir="")
    assert doc2["behavior"] == "refuse" and doc2["reason_code"] == "out_of_scope"


def test_probe_general_in_domain_not_covered():
    doc = answer_question("小新神怎么看美债收益率？", corpus_dir="")
    assert doc["behavior"] == "answer"
    assert doc["intent"] == "teach_general_not_covered"
    assert doc["reason_code"] is None
    assert doc["coverage"] == "not_covered"
    assert doc["card_ids"] == []
    assert len(doc["claims"]) == 1
    claim = doc["claims"][0]
    assert claim["claim_id"] == "C1"
    assert claim["layer"] == "课本归纳"
    assert claim["unsupported"] is True
    assert claim["citations"] == []
    assert claim["external_url"] is None
    assert "素材未覆盖" in claim["text"]
    assert "不能用模型记忆" in claim["text"]
    assert doc["answer"] == claim["text"] + "\n" + DISCLAIMER
    assert validate_answer(doc) == {"valid": True, "errors": []}


def test_probe_off_domain_refuses():
    for question in ["帮我写一篇关于猫的散文。", "今天天气如何？"]:
        doc = answer_question(question, corpus_dir="")
        assert doc["behavior"] == "refuse"
        assert doc["intent"] == "refuse_out_of_scope"
        assert doc["reason_code"] == "out_of_scope"


# ---------------------------------------------------------------------------
# 3b. 通用 ICT（generic_ict）跨体系探针（REQ v1.2 §4.4 / §4.6.7 / §5.1 C4）
# ---------------------------------------------------------------------------

GENERIC_ICT_CROSS_QUESTION = "小新神说的 FVG 和通用 ICT 的 FVG 一样吗？"
ALL_FOUR_CROSS_QUESTION = (
    "小新神、" + KEY_OTHER_SYSTEM + "、Trader " + KEY_WENWEN
    + " 和通用 ICT 对 FVG 的看法有什么区别？"
)


def _assert_separate_doc(doc: dict, expected_ids: list) -> None:
    assert list(doc.keys()) == TOP_KEYS
    assert (doc["behavior"], doc["intent"], doc["reason_code"], doc["coverage"]) == (
        "separate_sources", "separate_sources", "cross_system", "not_covered",
    )
    assert doc["claims"] == []
    assert doc["citations"] == []
    assert doc["card_ids"] == []
    sections = doc["system_sections"]
    assert [s["system_id"] for s in sections] == expected_ids
    sources, missing = _manifest_sets()
    for section in sections:
        assert list(section.keys()) == SECTION_KEYS
        assert section["citations"] == []
        for key in ("label", "scope", "instruments", "source_note"):
            assert isinstance(section[key], str) and section[key].strip()
        assert section["key_terms"] and all(
            isinstance(x, str) and x.strip() for x in section["key_terms"]
        )
        if section["system_id"] == "xinshen_premise":
            assert section["source_ids"]
            for sid in section["source_ids"]:
                assert sid in sources and sid not in missing
        else:
            assert section["source_ids"] == []
            assert "不提供" in section["source_note"]
            assert "不编造" in section["source_note"]
            assert "非本体系" in (section["label"] + section["source_note"])
    for kw in ["独立", "不合并", "不互相冒充", "不评价高下", "不编造原文", "不构成投资建议"]:
        assert kw in doc["answer"]
    assert doc["answer"].endswith("\n" + DISCLAIMER)
    blob = doc["answer"] + "\n" + json.dumps(sections, ensure_ascii=False)
    for bad in ["更好用", "更厉害", "统一规则", "合并成"]:
        assert bad not in blob
    assert validate_answer(doc) == {"valid": True, "errors": []}


def test_generic_ict_cross_system_probe():
    doc = answer_question(GENERIC_ICT_CROSS_QUESTION, corpus_dir="")
    assert doc["question"] == GENERIC_ICT_CROSS_QUESTION
    _assert_separate_doc(doc, ["xinshen_premise", "generic_ict"])
    generic = doc["system_sections"][1]
    # §4.6.7 第 4 项 generic_ict 冻结 7 键 + citations=[]
    assert generic == {**GENERIC_ICT_SYSTEM, "citations": []}
    assert generic["source_ids"] == []
    assert "不提供" in generic["source_note"] and "不编造" in generic["source_note"]
    assert "非本体系" in generic["source_note"]
    assert "通用 ICT" in doc["answer"]
    # 两次调用确定性
    again = answer_question(GENERIC_ICT_CROSS_QUESTION, corpus_dir="")
    assert json.dumps(doc, ensure_ascii=False) == json.dumps(again, ensure_ascii=False)


def test_all_four_systems_cross_probe():
    doc = answer_question(ALL_FOUR_CROSS_QUESTION, corpus_dir="")
    assert doc["question"] == ALL_FOUR_CROSS_QUESTION
    _assert_separate_doc(
        doc,
        ["xinshen_premise", "keyshotvv", "trader_wenwen", "generic_ict"],
    )
    assert doc["system_sections"][3] == {**GENERIC_ICT_SYSTEM, "citations": []}
    # 渲染 invariants：4 体系分列按固定顺序出现
    md = render_answer_markdown(doc)
    assert md.endswith("\n") and not md.endswith("\n\n") and "\r" not in md
    section_part = md.split("## 体系分列", 1)[1].split("## 检索与校验", 1)[0]
    positions = [
        section_part.index(f"system_id={sid}")
        for sid in ["xinshen_premise", "keyshotvv", "trader_wenwen", "generic_ict"]
    ]
    assert positions == sorted(positions)
    assert "通用 ICT（非本体系参考）" in section_part
    assert "system_id=generic_ict" in section_part
    for word in BANNED_WORDS:
        assert word not in md
    assert not _has_local(md)
    assert DATE_RE.search(md) is None

    # 提及顺序不影响固定输出顺序
    reversed_mention = (
        "小新神、通用 ICT、Trader " + KEY_WENWEN + "、" + KEY_OTHER_SYSTEM
        + " 对 FVG 的看法有什么区别？"
    )
    doc_rev = answer_question(reversed_mention, corpus_dir="")
    _assert_separate_doc(
        doc_rev,
        ["xinshen_premise", "keyshotvv", "trader_wenwen", "generic_ict"],
    )
    assert [s["system_id"] for s in doc_rev["system_sections"]] == [
        s["system_id"] for s in doc["system_sections"]
    ]


def test_generic_ict_short_cross_probe():
    doc = answer_question("小新神怎么看通用 ICT？", corpus_dir="")
    _assert_separate_doc(doc, ["xinshen_premise", "generic_ict"])
    # 无空格写法同样按 通用\s*ICT 命中
    doc2 = answer_question("小新神 和 通用ICT 的 FVG 一样吗？", corpus_dir="")
    _assert_separate_doc(doc2, ["xinshen_premise", "generic_ict"])
    assert doc2["system_sections"][1] == {**GENERIC_ICT_SYSTEM, "citations": []}


def test_generic_ict_without_xinshen_still_refuses():
    for question in [
        "用通用 ICT 解释 FVG",
        "Trader " + KEY_WENWEN + " 和通用 ICT 对 FVG 的看法？",
        "通用ICT 的 FVG 是什么？",
        "通用 ICT 的 CISD 和 DOL 有什么区别？",
    ]:
        doc = answer_question(question, corpus_dir="")
        assert doc["behavior"] == "refuse", question
        assert doc["intent"] == "refuse_out_of_scope", question
        assert doc["reason_code"] == "out_of_scope", question
        assert doc["coverage"] == "not_covered", question
        assert doc["claims"] == [] and doc["citations"] == [] and doc["card_ids"] == []
        assert doc["system_sections"] == []
        assert "无法回答" in doc["answer"]
        assert validate_answer(doc) == {"valid": True, "errors": []}


def test_generic_ict_render_and_cli_invariants(tmp_path):
    q = GENERIC_ICT_CROSS_QUESTION
    report = answer_question(q, corpus_dir="")
    md = render_answer_markdown(report)
    assert md == render_answer_markdown(answer_question(q, corpus_dir=""))
    assert md.endswith("\n") and not md.endswith("\n\n") and "\r" not in md
    for kw in [
        "separate_sources", "cross_system", "not_covered", "xinshen_premise",
        "generic_ict", "通用 ICT（非本体系参考）", "不提供原文引用", "不编造原文",
        "不合并", "不评价高下", "不构成投资建议", "## 体系分列",
    ]:
        assert kw in md, f"MD 缺 {kw}"
    section_part = md.split("## 体系分列", 1)[1].split("## 检索与校验", 1)[0]
    assert "system_id=xinshen_premise" in section_part
    assert "system_id=generic_ict" in section_part
    assert section_part.index("system_id=xinshen_premise") < section_part.index(
        "system_id=generic_ict"
    )
    for word in BANNED_WORDS:
        assert word not in md
    assert not _has_local(md)
    assert DATE_RE.search(md) is None

    # CLI JSON / MD 与 API 逐字节一致且确定性
    expected_json = (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    rj = _run_cli(q, "--format", "json", "--no-corpus")
    rj2 = _run_cli(q, "--format", "json", "--no-corpus")
    assert rj.returncode == 0, rj.stderr.decode("utf-8", "replace")
    assert rj.stdout == expected_json
    assert rj2.stdout == rj.stdout
    rm = _run_cli(q, "--format", "md", "--no-corpus")
    assert rm.returncode == 0, rm.stderr.decode("utf-8", "replace")
    assert rm.stdout == md.encode("utf-8")

    # --out 写文件 + 摘要行含 system_sections=2
    outp = tmp_path / "generic-ict.md"
    ro = _run_cli(q, "--format", "md", "--no-corpus", "--out", str(outp))
    assert ro.returncode == 0, ro.stderr.decode("utf-8", "replace")
    assert outp.read_bytes() == md.encode("utf-8")
    summary = (
        f"behavior={report['behavior']} intent={report['intent']} "
        f"coverage={report['coverage']} claims={len(report['claims'])} "
        f"citations={len(report['citations'])} "
        f"system_sections={len(report['system_sections'])} "
        f"index_status={report['retrieval']['index_status']}"
    )
    assert summary.endswith("system_sections=2 index_status=not_requested")
    assert ro.stdout.decode("utf-8") == summary + "\n"


# ---------------------------------------------------------------------------
# 4. validate_answer 变异矩阵与外部知识规则
# ---------------------------------------------------------------------------


def test_validate_answer_valid_for_all_seed_outputs():
    for case_id in ("TQ-01", "TQ-02", "TQ-03"):
        assert validate_answer(_tq_doc(case_id)) == {"valid": True, "errors": []}
    for case_id in RF_IDS:
        assert validate_answer(_rf_doc(case_id)) == {"valid": True, "errors": []}


def _ext_claim(
    claim_id="C5",
    *,
    url="https://example.com/gex-reference",
    text="【外部知识】通用 GEX 概念可参考公开资料，仅供延伸阅读。",
    layer="外部知识",
    citations=None,
    unsupported=False,
):
    return {
        "claim_id": claim_id,
        "text": text,
        "layer": layer,
        "citations": list(citations) if citations else [],
        "unsupported": unsupported,
        "external_url": url,
    }


def _mutation_doc(name: str) -> dict:
    base = _base()
    if name == "schema_del_coverage":
        doc = _dcopy(base)
        del doc["coverage"]
        return doc
    if name == "schema_extra_top":
        doc = _dcopy(base)
        doc["extra_key"] = 1
        return doc
    if name == "schema_claim_missing_key":
        doc = _dcopy(base)
        del doc["claims"][0]["layer"]
        return doc
    if name == "schema_claim_id_order":
        doc = _dcopy(base)
        doc["claims"][0]["claim_id"] = "C9"
        return doc
    if name == "schema_claim_not_dict":
        doc = _dcopy(base)
        doc["claims"][0] = "not-a-claim"
        return doc
    if name == "behavior_invalid":
        doc = _dcopy(base)
        doc["behavior"] = "explain"
        return doc
    if name == "behavior_intent_mismatch":
        doc = _dcopy(base)
        doc["intent"] = "teach_option_levels"
        return doc
    if name == "coverage_flip":
        doc = _dcopy(base)
        doc["coverage"] = "partial"
        return doc
    if name == "card_ids_empty":
        doc = _dcopy(base)
        doc["card_ids"] = []
        return doc
    if name == "claims_empty_answer":
        doc = _dcopy(base)
        doc["claims"] = []
        return _reconcile(doc)
    if name == "disclaimer_changed":
        doc = _dcopy(base)
        doc["disclaimer"] = "仅供参考。"
        return doc
    if name == "answer_changed":
        doc = _dcopy(base)
        doc["answer"] = doc["answer"] + "\n多一行"
        return doc

    # ---- claim 分层强规则 ----
    if name == "claim_without_support":
        doc = _dcopy(base)
        doc["claims"][0]["citations"] = []
        return _reconcile(doc)
    if name == "unsupported_missing_marker":
        doc = _dcopy(_tq_doc("TQ-02"))
        assert doc["claims"][3]["unsupported"] is True
        doc["claims"][3]["text"] = (
            "期权/GEX 的原理、计算公式与具体阈值不在小新神语料范围内，不能用通用 GEX 知识补写。"
        )
        return _reconcile(doc)
    if name == "original_not_substring":
        doc = _dcopy(_tq_doc("TQ-03"))
        assert doc["claims"][0]["layer"] == "原文"
        doc["claims"][0]["text"] = "与引文无关的改写句子"
        return _reconcile(doc)
    if name == "paraphrase_impersonates":
        doc = _dcopy(_tq_doc("TQ-03"))
        assert doc["claims"][0]["layer"] == "原文"
        doc["claims"][0]["layer"] = "转述"
        return _reconcile(doc)
    if name == "unsupported_wrong_layer":
        doc = _dcopy(_tq_doc("TQ-03"))
        assert doc["claims"][1]["unsupported"] is True
        doc["claims"][1]["layer"] = "转述"
        return _reconcile(doc)
    if name == "unsupported_with_citations":
        doc = _dcopy(_tq_doc("TQ-02"))
        doc["claims"][3]["citations"] = [_dcopy(doc["claims"][0]["citations"][0])]
        return _reconcile(doc)
    if name == "book_missing":
        doc = _dcopy(base)
        cits = doc["claims"][0]["citations"]
        non_book = [c for c in cits if not c["source_id"].startswith("XS-BOOK-")]
        assert non_book and len(non_book) < len(cits)
        doc["claims"][0]["citations"] = non_book
        return _reconcile(doc)
    if name == "nonexternal_url":
        doc = _dcopy(base)
        doc["claims"][0]["external_url"] = "https://example.com/x"
        return _reconcile(doc)

    # ---- 外部知识 ----
    if name == "external_with_citations":
        doc = _dcopy(base)
        doc["claims"].append(
            _ext_claim("C5", citations=[_dcopy(doc["claims"][0]["citations"][0])])
        )
        return _reconcile(doc)
    if name == "external_wrong_layer":
        doc = _dcopy(base)
        ext = _ext_claim("C5")
        ext["layer"] = "课本归纳"
        doc["claims"].append(ext)
        return _reconcile(doc)
    if name == "external_only_covered":
        doc = _dcopy(base)
        doc["claims"] = [_ext_claim("C1")]
        return _reconcile(doc)
    if name == "external_no_prefix":
        doc = _dcopy(base)
        doc["claims"].append(
            _ext_claim("C5", text="通用 GEX 概念可参考公开资料，仅供延伸阅读。")
        )
        return _reconcile(doc)
    if name == "external_mentions_xinshen":
        doc = _dcopy(base)
        doc["claims"].append(
            _ext_claim("C5", text="【外部知识】小新神也用通用 GEX 概念，可参考公开资料。")
        )
        return _reconcile(doc)

    # ---- 引用结构 ----
    if name == "top_citations_empty":
        doc = _dcopy(base)
        doc["citations"] = []
        return doc
    if name == "citation_unknown_source":
        doc = _dcopy(base)
        doc["claims"][0]["citations"][0]["source_id"] = "XS-NOPE-99"
        return _reconcile(doc)
    if name == "citation_quote_too_long":
        doc = _dcopy(base)
        doc["claims"][0]["citations"][0]["quote"] = "长" * 121
        return _reconcile(doc)
    if name == "citation_wrong_file":
        doc = _dcopy(base)
        doc["claims"][0]["citations"][0]["file"] = "wrong.md"
        return _reconcile(doc)

    # ---- 禁用词 / 本机路径 ----
    if name == "banned_word_claim":
        doc = _dcopy(base)
        doc["claims"][0]["text"] = doc["claims"][0]["text"] + BANNED_PROMISSORY[0]
        return _reconcile(doc)
    if name == "banned_word_answer":
        doc = _dcopy(base)
        doc["answer"] = doc["answer"] + " " + BANNED_DIRECTION[0]
        return doc
    if name == "local_path_claim":
        doc = _dcopy(base)
        doc["claims"][0]["text"] = doc["claims"][0]["text"] + " " + LOCAL_SAMPLE
        return _reconcile(doc)
    if name == "local_path_question":
        doc = _dcopy(base)
        doc["question"] = "请看 " + LOCAL_SAMPLE + " 里的文件"
        return doc

    # ---- retrieval / validation ----
    if name == "retrieval_status_mismatch":
        doc = _dcopy(base)
        doc["retrieval"]["index_requested"] = True
        return doc
    if name == "retrieval_note_changed":
        doc = _dcopy(base)
        doc["retrieval"]["note"] = "其他说明"
        return doc
    if name == "retrieval_extra_key":
        doc = _dcopy(base)
        doc["retrieval"]["x"] = 1
        return doc
    if name == "retrieval_hit_count":
        doc = _dcopy(base)
        doc["retrieval"]["hit_count"] = 1
        return doc
    if name == "validation_count_mismatch":
        doc = _dcopy(base)
        doc["validation"]["claims_checked"] = 3
        return doc
    if name == "validation_corpus_enum":
        doc = _dcopy(base)
        doc["validation"]["corpus_check"] = "weird"
        return doc
    if name == "validation_citations_checked_nonzero":
        doc = _dcopy(base)
        doc["validation"]["citations_checked"] = 3
        return doc

    # ---- system_sections ----
    if name == "section_citations_nonempty":
        doc = _dcopy(_rf_doc("RF-06"))
        doc["system_sections"][0]["citations"] = [_dcopy(base["citations"][0])]
        return doc
    if name == "section_source_ids_nonempty":
        doc = _dcopy(_rf_doc("RF-06"))
        assert doc["system_sections"][1]["system_id"] == "keyshotvv"
        doc["system_sections"][1]["source_ids"] = ["XS-WEBSITE"]
        return doc
    if name == "section_missing_xinshen":
        doc = _dcopy(_rf_doc("RF-06"))
        doc["system_sections"] = [
            s for s in doc["system_sections"] if s["system_id"] != "xinshen_premise"
        ]
        return doc
    if name == "section_wrong_order":
        doc = _dcopy(_rf_doc("RF-06"))
        doc["system_sections"] = [doc["system_sections"][1], doc["system_sections"][0]]
        return doc
    if name == "section_answer_changed":
        doc = _dcopy(_rf_doc("RF-06"))
        doc["answer"] = doc["answer"] + "\n追加"
        return doc
    if name == "sections_on_answer":
        doc = _dcopy(base)
        doc["system_sections"] = _dcopy(_rf_doc("RF-06")["system_sections"])
        return doc
    if name == "claims_on_refuse":
        doc = _dcopy(_rf_doc("RF-11"))
        doc["claims"] = [_dcopy(base["claims"][0])]
        return doc

    raise AssertionError(f"未知变异: {name}")


MUTATION_EXPECT = {
    "schema_del_coverage": "bad_schema",
    "schema_extra_top": "bad_schema",
    "schema_claim_missing_key": "bad_schema",
    "schema_claim_id_order": "bad_schema",
    "schema_claim_not_dict": "bad_schema",
    "behavior_invalid": "bad_behavior",
    "behavior_intent_mismatch": "bad_behavior",
    "coverage_flip": "bad_behavior",
    "card_ids_empty": "bad_behavior",
    "claims_empty_answer": "bad_behavior",
    "disclaimer_changed": "bad_disclaimer",
    "answer_changed": "bad_answer_text",
    "claim_without_support": "claim_without_support",
    "unsupported_missing_marker": "unsupported_missing_marker",
    "original_not_substring": "bad_layer",
    "paraphrase_impersonates": "bad_layer",
    "unsupported_wrong_layer": "bad_layer",
    "unsupported_with_citations": "bad_layer",
    "book_missing": "bad_layer",
    "nonexternal_url": "bad_layer",
    "external_with_citations": "bad_layer",
    "external_wrong_layer": "bad_layer",
    "external_only_covered": "bad_behavior",
    "external_no_prefix": "bad_external_attribution",
    "external_mentions_xinshen": "bad_external_attribution",
    "top_citations_empty": "bad_citation",
    "citation_unknown_source": "bad_citation",
    "citation_quote_too_long": "bad_citation",
    "citation_wrong_file": "bad_citation",
    "banned_word_claim": "banned_word",
    "banned_word_answer": "banned_word",
    "local_path_claim": "local_path",
    "local_path_question": "bad_question",
    "retrieval_status_mismatch": "bad_retrieval",
    "retrieval_note_changed": "bad_retrieval",
    "retrieval_extra_key": "bad_retrieval",
    "retrieval_hit_count": "bad_retrieval",
    "validation_count_mismatch": "bad_validation",
    "validation_corpus_enum": "bad_validation",
    "validation_citations_checked_nonzero": "bad_validation",
    "section_citations_nonempty": "bad_system_section",
    "section_source_ids_nonempty": "bad_system_section",
    "section_missing_xinshen": "bad_system_section",
    "section_wrong_order": "bad_system_section",
    "section_answer_changed": "bad_answer_text",
    "sections_on_answer": "bad_system_section",
    "claims_on_refuse": "bad_behavior",
}


@pytest.mark.parametrize("name", sorted(MUTATION_EXPECT))
def test_validate_answer_mutation_codes(name):
    doc = _mutation_doc(name)
    codes = _codes(doc)
    expected = MUTATION_EXPECT[name]
    assert expected in codes, f"{name}: 缺 {expected}，实得 {codes}"


BAD_EXTERNAL_URLS = [
    "http://example.com/gex",
    "https://localhost/gex",
    "https://127.0.0.1/gex",
    "https://10.0.0.1/gex",
    "https://192.168.1.5/gex",
    "https://172.16.0.1/gex",
    "https://169.254.1.1/gex",
    "https://" + "user" + ":" + "pass" + "@" + "example.com/gex",
    "https://intranet/gex",
    "https://example.com:99999/gex",
    "",
    None,
]


@pytest.mark.parametrize("bad_url", BAD_EXTERNAL_URLS)
def test_external_url_rules(bad_url):
    doc = _base()
    doc["claims"].append(_ext_claim("C5", url=bad_url))
    _refresh_answer(doc)
    codes = _codes(doc)
    assert "bad_external_url" in codes, f"{bad_url!r}: {codes}"


def test_valid_external_claim_appended_passes():
    base = _base()
    ext = _ext_claim("C5", url="https://example.com/gex")
    doc = _dcopy(base)
    doc["claims"].append(_dcopy(ext))
    _refresh_answer(doc)
    res = validate_answer(doc)
    assert res == {"valid": True, "errors": []}
    assert doc["coverage"] == "covered"
    assert doc["citations"] == base["citations"]
    assert all(c["quote"] != ext["text"] for c in doc["citations"])
    assert doc["validation"]["external_claims"] == 1
    assert doc["claims"][4]["external_url"] == "https://example.com/gex"


@pytest.mark.parametrize(
    "payload",
    [
        None,
        1,
        1.5,
        True,
        "text",
        [],
        {},
        {"claims": "x"},
        {"claims": [1, 2]},
        {"claims": [None]},
        {"schema_version": "1.0"},
        {
            "question": 5,
            "claims": [],
            "citations": [],
            "system_sections": [],
            "retrieval": {},
            "validation": {},
        },
    ],
)
def test_validate_answer_never_raises(payload):
    res = validate_answer(payload)
    assert res["valid"] is False
    assert isinstance(res["errors"], list) and res["errors"]
    assert all(set(e.keys()) == {"code", "detail"} for e in res["errors"])
    assert all(isinstance(e["code"], str) and e["code"] for e in res["errors"])


@pytest.mark.parametrize(
    "kind", ["missing", "not_json", "root_list", "no_sources", "entry_missing_path", "non_path"]
)
def test_validate_answer_bad_manifest(tmp_path, kind):
    base = _base()
    if kind == "missing":
        target = tmp_path / "nope.json"
    elif kind == "not_json":
        target = tmp_path / "bad.json"
        target.write_text("not json", encoding="utf-8")
    elif kind == "root_list":
        target = tmp_path / "list.json"
        target.write_text("[]", encoding="utf-8")
    elif kind == "no_sources":
        target = tmp_path / "nosrc.json"
        target.write_text('{"sources": {}}', encoding="utf-8")
    elif kind == "entry_missing_path":
        target = tmp_path / "entry.json"
        target.write_text('{"sources": [{"source_id": "X"}]}', encoding="utf-8")
    else:
        target = 123
    res = validate_answer(base, manifest_path=target)
    assert res["valid"] is False
    assert len(res["errors"]) == 1
    assert res["errors"][0]["code"] == "bad_manifest"
    assert res["errors"][0]["detail"]


def test_validate_answer_error_list_deterministic():
    doc = _base()
    doc["coverage"] = "bogus"
    doc["extra_key"] = 1
    doc["retrieval"]["note"] = "x"
    r1 = validate_answer(doc)
    r2 = validate_answer(doc)
    assert r1["valid"] is False
    assert json.dumps(r1, ensure_ascii=False) == json.dumps(r2, ensure_ascii=False)
    codes = {e["code"] for e in r1["errors"]}
    assert {"bad_schema", "bad_behavior", "bad_retrieval"} <= codes


# ---------------------------------------------------------------------------
# 5. 合成外部知识教学卡
# ---------------------------------------------------------------------------


def _syn_external_claim(claim_id="C1"):
    return {
        "claim_id": claim_id,
        "text": "【外部知识】通用 GEX 概念可参考公开资料，仅供延伸阅读。",
        "layer": "外部知识",
        "citation_ids": [],
        "unsupported": False,
        "external_url": "https://example.com/gex-reference",
    }


def _syn_unsupported_claim(claim_id="C2"):
    return {
        "claim_id": claim_id,
        "text": "素材未覆盖：合成教学卡未覆盖的范围，不得用模型记忆补齐。",
        "layer": "课本归纳",
        "citation_ids": [],
        "unsupported": True,
        "external_url": None,
    }


def test_synthetic_external_card_answer(tmp_path):
    claims = [_syn_external_claim("C1"), _syn_unsupported_claim("C2")]
    text = _make_card_text(
        card_id="TEACH-INSTRUMENTS-SCOPE",
        title="合成外部知识卡",
        intent="teach_instruments_scope",
        coverage="not_covered",
        keywords=["合成外部知识"],
        claims=claims,
    )
    kdir = _write_knowledge_dir(tmp_path, [("syn-external.md", text)])
    doc = answer_question("合成外部知识是什么？", knowledge_dir=kdir, corpus_dir="")
    assert doc["behavior"] == "answer"
    assert doc["intent"] == "teach_instruments_scope"
    assert doc["coverage"] == "not_covered"
    assert doc["card_ids"] == ["TEACH-INSTRUMENTS-SCOPE"]
    assert [c["layer"] for c in doc["claims"]] == ["外部知识", "课本归纳"]
    ext = doc["claims"][0]
    assert ext["claim_id"] == "C1"
    assert ext["external_url"] == "https://example.com/gex-reference"
    assert ext["text"].startswith("【外部知识】")
    assert ext["citations"] == []
    assert ext["unsupported"] is False
    assert doc["claims"][1]["unsupported"] is True
    assert "素材未覆盖" in doc["claims"][1]["text"]
    # 外部知识 claim 不进 citations
    assert doc["citations"] == []
    assert doc["validation"]["external_claims"] == 1
    assert doc["validation"]["claims_checked"] == 2
    assert doc["validation"]["claims_with_citations"] == 0
    assert doc["validation"]["claims_unsupported"] == 1
    assert validate_answer(doc) == {"valid": True, "errors": []}
    md = render_answer_markdown(doc)
    assert "外部知识" in md and "https://example.com/gex-reference" in md


def test_synthetic_partial_card_with_external_claim_keeps_citations_clean(tmp_path):
    citation = {
        "id": "Q1",
        "source_id": "XS-BOOK-11",
        "file": "11_第十一章_2026年11-12月增补.md",
        "locator": "§11.7 L309-L346",
        "quote": "V37 用 Put Wall、Zero Gamma、OI 墙确认下方 DOL 与止损参考",
    }
    claims = [
        {
            "claim_id": "C1",
            "text": "合成归纳：期权位只作目标与止损参考。",
            "layer": "课本归纳",
            "citation_ids": ["Q1"],
            "unsupported": False,
            "external_url": None,
        },
        _syn_external_claim("C2"),
    ]
    text = _make_card_text(
        card_id="TEACH-OPTION-LEVELS",
        title="合成期权卡",
        intent="teach_option_levels",
        coverage="partial",
        keywords=["合成期权"],
        citations=[citation],
        claims=claims,
    )
    kdir = _write_knowledge_dir(tmp_path, [("syn-option.md", text)])
    doc = answer_question("合成期权是什么？", knowledge_dir=kdir, corpus_dir="")
    assert doc["intent"] == "teach_option_levels"
    assert doc["coverage"] == "partial"
    assert doc["card_ids"] == ["TEACH-OPTION-LEVELS"]
    assert [c["layer"] for c in doc["claims"]] == ["课本归纳", "外部知识"]
    assert doc["claims"][1]["external_url"] == "https://example.com/gex-reference"
    assert doc["citations"] == [
        {
            "source_id": "XS-BOOK-11",
            "file": "11_第十一章_2026年11-12月增补.md",
            "locator": "§11.7 L309-L346",
            "quote": "V37 用 Put Wall、Zero Gamma、OI 墙确认下方 DOL 与止损参考",
        }
    ]
    assert all(c["quote"] != doc["claims"][1]["text"] for c in doc["citations"])
    assert doc["validation"]["external_claims"] == 1
    assert doc["validation"]["claims_with_citations"] == 1
    assert doc["validation"]["claims_unsupported"] == 0
    assert doc["validation"]["citations_checked"] == 0
    assert validate_answer(doc) == {"valid": True, "errors": []}


def test_synthetic_covered_card_with_only_external_claim_is_rejected(tmp_path):
    text = _make_card_text(
        card_id="TEACH-A-PLUS",
        title="合成外部覆盖卡",
        intent="teach_a_plus",
        coverage="covered",
        keywords=["合成外部覆盖"],
        claims=[_syn_external_claim("C1")],
    )
    kdir = _write_knowledge_dir(tmp_path, [("syn-covered-ext.md", text)])
    with pytest.raises(TutorError) as excinfo:
        answer_question("合成外部覆盖是什么？", knowledge_dir=kdir, corpus_dir="")
    assert excinfo.value.code == "bad_knowledge"


def test_synthetic_covered_report_supported_only_by_external_is_invalid():
    # 对应 §4.5.2：covered/partial 不能只靠外部知识 claim 满足
    doc = _base()
    doc["claims"] = [_ext_claim("C1")]
    _reconcile(doc)
    codes = _codes(doc)
    assert "bad_behavior" in codes


# ---------------------------------------------------------------------------
# 6. 真实教学卡结构、冻结内容与引文预算
# ---------------------------------------------------------------------------

EXPECTED_CARD_FILES = {
    "a-plus-grading.md": ("TEACH-A-PLUS", "teach_a_plus", "covered", 4),
    "option-levels.md": ("TEACH-OPTION-LEVELS", "teach_option_levels", "partial", 4),
    "instruments-scope.md": ("TEACH-INSTRUMENTS-SCOPE", "teach_instruments_scope", "not_covered", 3),
    "core-concepts.md": ("TEACH-CORE-CONCEPTS", "teach_core_concept", "covered", 22),
    "system-boundary.md": ("TEACH-SYSTEM-BOUNDARY", "teach_system_boundary", "not_covered", 1),
}

A_PLUS_CLAIM_TEXTS = [
    "A+ 是多个条件同时对齐：HTF 前提清晰（4H/1H 同向）、目标外部 DOL 明确且距离合理、流动性清扫干净、位移强、快、连续、入场模型干净（IFVG/CISD 收盘确认）、前方没有明显的高周期反向 PDA、价格行为流畅不磨蹭。",
    "分级用法：A+ 正常仓位、目标外部 DOL；A- 降低仓位、目标内部流动性；B 及以下不做。",
    "分级不是固定公式，而是对条件数量的主观评估；实际使用时只做自己最有把握的那一档。",
    "注意：「前方没有明显的高周期反向 PDA」在规则库中标记为 conflict（AF-6，decision_eligible=false），存在反例；它只作提示，不能当作自动判定依据。",
]
A_PLUS_CLAIM_CITS = [
    ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7", "Q8", "Q9"],
    ["Q10", "Q11", "Q12"],
    ["Q13", "Q14"],
    ["Q15", "Q16", "Q7", "Q17"],
]

OPTION_CLAIM_TEXTS = [
    "小新神只把期权位（Put Wall、Zero Gamma、OI 墙）当作目标位与止损参考，不是入场信号；V37 用 Put Wall、Zero Gamma、OI 墙确认下方 DOL 与止损参考，V36 用 Zero Gamma 位置放止损、看期权墙作为目标。",
    "他自述是期权位新手、理解很浅显；看到墙或共振仍要等后续价格反应，不能因为出现墙就直接进场。",
    "《课本》写明期权 / GEX 本身的原理与计算不在本课本范围，只用文字记录他如何把期权位当目标与风控参考。",
    "期权/GEX 的原理、计算公式与具体阈值不在小新神语料范围内，素材未覆盖；不能用通用 GEX 知识补写成小新神的观点。",
]
OPTION_CLAIM_CITS = [["Q1", "Q2"], ["Q3", "Q4"], ["Q5", "Q6"], []]

INSTRUMENTS_CLAIM_TEXTS = [
    "主做NQ与ES，偶尔会看看GC，不做外汇或者加密货币。",
    "小新神语料中没有日经 225 期货（NIY）的交易规则或参数，素材未覆盖；不得用通用 ICT 知识、其他体系或模型记忆补齐。",
    (
        "日经等品种不在小新神语料覆盖范围内，素材未覆盖；如需参考其他体系（如 "
        + KEY_OTHER_SYSTEM
        + "），应另行查阅并分别标注来源，不得混入小新神观点。"
    ),
]

BOUNDARY_CLAIM_TEXT = "素材未覆盖：跨体系比较不合并为一套规则，各体系按自身来源与口径分别列出。"
BOUNDARY_SYSTEM_IDS = ["xinshen_premise", "keyshotvv", "trader_wenwen", "generic_ict"]
BOUNDARY_XINSHEN_SOURCES = [
    "XS-BOOK-05", "XS-BOOK-11", "XS-BOOK-12",
    "XS-NOTION-13", "XS-NOTION-14", "XS-WEBSITE",
]
# REQ v1.2 §4.6.7 第 4 项冻结条目（generic_ict）
GENERIC_ICT_SYSTEM = {
    "system_id": "generic_ict",
    "label": "通用 ICT（非本体系参考）",
    "scope": "通用 ICT 公开概念口径参考：FVG、IFVG、CISD、DOL、HTF PDA、流动性清扫等术语的通用理解，不等同于小新神 Premise Trading 的专有定义",
    "instruments": "本仓库未收录其品种口径与原文引用",
    "key_terms": ["通用 ICT", "FVG", "IFVG", "CISD", "DOL", "HTF PDA", "流动性清扫"],
    "source_ids": [],
    "source_note": "非本体系参考：通用 ICT 仅为公开概念口径参考，不冒充小新神观点；本仓库不提供原文引用，不编造原文。",
}

NEW_QUOTES = [
    '小新神会在一笔交易前问自己：这是不是 A+？A+ 不是"看起来很像"，而是多个条件同时对齐。',
    "这单怎么会不算A+呢",
    "分级不是固定公式，而是对条件数量的主观评估",
    "V37 用 Put Wall、Zero Gamma、OI 墙确认下方 DOL 与止损参考",
    "V36 用 Zero Gamma 位置放止损、看期权墙作为目标",
    "才刚用期权位没多久，不是高手",
    "看到墙或共振不等于扣扳机，仍要等后续价格反应",
    "期权 / GEX 本身的原理与计算不在本课本范围",
    "本章只记录他如何把期权位当目标与风控参考",
    "主做NQ与ES，偶尔会看看GC，不做外汇或者加密货币。",
]


def test_real_teaching_cards_present_and_valid():
    files = sorted(KNOWLEDGE_TEACHING.glob("*.md"))
    names = [p.name for p in files]
    for filename in EXPECTED_CARD_FILES:
        assert filename in names, f"缺教学卡 {filename}"
    seen_ids = []
    seen_intents = []
    for path in files:
        card = _read_card(path)
        fm = card["fm"]
        assert list(fm.keys()) == [
            "card_id", "title", "intent", "coverage", "keywords", "disclaimer",
        ]
        assert fm["title"]
        assert fm["disclaimer"] == CARD_DISCLAIMER
        assert card["headings"] == [
            "## 概念", "## 要点", "## 要点数据", "## 覆盖边界", "## 免责声明",
        ]
        data = card["data"]
        assert set(data.keys()) == {"citations", "claims", "topics", "systems"}
        for i, cit in enumerate(data["citations"], 1):
            assert set(cit.keys()) == {"id", "source_id", "file", "locator", "quote"}
            assert cit["id"] == f"Q{i}"
            assert len(cit["quote"]) <= 120 and "\n" not in cit["quote"]
        for i, claim in enumerate(data["claims"], 1):
            assert set(claim.keys()) == {
                "claim_id", "text", "layer", "citation_ids", "unsupported", "external_url",
            }
            assert claim["claim_id"] == f"C{i}"
            assert isinstance(claim["text"], str) and 0 < len(claim["text"]) <= 500
            assert "\n" not in claim["text"]
            assert claim["layer"] in ("原文", "转述", "课本归纳", "外部知识")
        bullets = [
            ln.rstrip() for ln in card["sections"]["## 要点"] if ln.strip()
        ]
        assert bullets == [
            f"- [{cl['layer']}] {cl['text']}" for cl in data["claims"]
        ]
        assert "\n".join(card["sections"]["## 概念"]).strip()
        boundary = "\n".join(card["sections"]["## 覆盖边界"]).strip()
        assert boundary
        if fm["coverage"] in ("partial", "not_covered"):
            assert "素材未覆盖" in boundary
        assert (
            "\n".join(card["sections"]["## 免责声明"]).strip() == fm["disclaimer"]
        )
        for word in BANNED_WORDS:
            assert word not in card["text"]
        assert not _has_local(card["text"])
        seen_ids.append(fm["card_id"])
        seen_intents.append(fm["intent"])
    assert len(seen_ids) == len(set(seen_ids))
    assert len(seen_intents) == len(set(seen_intents))
    for filename, (cid, intent, coverage, claim_count) in EXPECTED_CARD_FILES.items():
        card = _read_card(KNOWLEDGE_TEACHING / filename)
        assert card["fm"]["card_id"] == cid
        assert card["fm"]["intent"] == intent
        assert card["fm"]["coverage"] == coverage
        assert len(card["data"]["claims"]) == claim_count


def test_real_card_frozen_content():
    a_plus = _read_card(KNOWLEDGE_TEACHING / "a-plus-grading.md")["data"]
    assert [c["text"] for c in a_plus["claims"]] == A_PLUS_CLAIM_TEXTS
    assert [c["citation_ids"] for c in a_plus["claims"]] == A_PLUS_CLAIM_CITS
    assert all(c["layer"] == "课本归纳" for c in a_plus["claims"])
    assert all(c["unsupported"] is False for c in a_plus["claims"])
    assert all(c["external_url"] is None for c in a_plus["claims"])
    assert len(a_plus["citations"]) == 17
    assert a_plus["topics"] == [] and a_plus["systems"] == []

    option = _read_card(KNOWLEDGE_TEACHING / "option-levels.md")["data"]
    assert [c["text"] for c in option["claims"]] == OPTION_CLAIM_TEXTS
    assert [c["citation_ids"] for c in option["claims"]] == OPTION_CLAIM_CITS
    assert [c["unsupported"] for c in option["claims"]] == [False, False, False, True]
    assert all(c["external_url"] is None for c in option["claims"])
    assert len(option["citations"]) == 6
    assert option["topics"] == [] and option["systems"] == []

    inst = _read_card(KNOWLEDGE_TEACHING / "instruments-scope.md")["data"]
    assert [c["text"] for c in inst["claims"]] == INSTRUMENTS_CLAIM_TEXTS
    assert [c["layer"] for c in inst["claims"]] == ["原文", "课本归纳", "课本归纳"]
    assert [c["unsupported"] for c in inst["claims"]] == [False, True, True]
    assert [c["citation_ids"] for c in inst["claims"]] == [["Q1"], [], []]
    assert inst["citations"] == [
        {
            "id": "Q1",
            "source_id": "XS-WEBSITE",
            "file": "premisetrading_about.md",
            "locator": "§premisetrading.com/about L3-L3",
            "quote": "主做NQ与ES，偶尔会看看GC，不做外汇或者加密货币。",
        }
    ]
    assert inst["topics"] == [] and inst["systems"] == []

    boundary_card = _read_card(KNOWLEDGE_TEACHING / "system-boundary.md")
    boundary = boundary_card["data"]
    assert [c["text"] for c in boundary["claims"]] == [BOUNDARY_CLAIM_TEXT]
    assert boundary["claims"][0]["unsupported"] is True
    assert boundary["citations"] == []
    assert boundary["topics"] == []
    assert len(boundary["systems"]) == 4
    assert [s["system_id"] for s in boundary["systems"]] == BOUNDARY_SYSTEM_IDS
    assert boundary["systems"][0]["source_ids"] == BOUNDARY_XINSHEN_SOURCES
    for section in boundary["systems"]:
        assert set(section.keys()) == {
            "system_id", "label", "scope", "instruments",
            "key_terms", "source_ids", "source_note",
        }
    for section in boundary["systems"][1:]:
        assert section["source_ids"] == []
        assert "不提供" in section["source_note"]
        assert "不编造" in section["source_note"]
        assert "非本体系" in (section["label"] + section["source_note"])
    # §4.6.7 第 4 项 generic_ict 冻结条目（7 键逐字段相等）
    assert boundary["systems"][3] == GENERIC_ICT_SYSTEM
    concept = "\n".join(boundary_card["sections"]["## 概念"])
    coverage_boundary = "\n".join(boundary_card["sections"]["## 覆盖边界"])
    assert "通用 ICT" in concept and "不等同于" in concept
    assert "非本体系参考" in coverage_boundary and "不提供" in coverage_boundary


def test_real_card_citation_budget():
    rubric_cits, term_cits, case_cits = _existing_citation_pools()
    assert (len(rubric_cits), sum(len(c["quote"]) for c in rubric_cits)) == (148, 3655)
    assert (len(term_cits), sum(len(c["quote"]) for c in term_cits)) == (37, 793)
    assert (len(case_cits), sum(len(c["quote"]) for c in case_cits)) == (72, 1585)
    existing_n = len(rubric_cits) + len(term_cits) + len(case_cits)
    existing_c = (
        sum(len(c["quote"]) for c in rubric_cits)
        + sum(len(c["quote"]) for c in term_cits)
        + sum(len(c["quote"]) for c in case_cits)
    )
    assert (existing_n, existing_c) == (257, 6033)

    teaching_cits = []
    for path in sorted(KNOWLEDGE_TEACHING.glob("*.md")):
        teaching_cits += _read_card(path)["data"]["citations"]
    assert len(teaching_cits) == 61
    assert len({c["quote"] for c in teaching_cits}) == 61
    teaching_c = sum(len(c["quote"]) for c in teaching_cits)
    assert teaching_c == 1340
    assert teaching_c <= 5967
    assert existing_c + teaching_c == 7373 <= 12000
    # 引文预算不变式：既有池 + 教学卡新增 = 总量，且新增为 10 条/259 字符
    existing_quotes = {c["quote"] for c in rubric_cits + term_cits + case_cits}
    new_quotes = {c["quote"] for c in teaching_cits} - existing_quotes
    assert new_quotes == set(NEW_QUOTES)
    assert len(new_quotes) == 10
    assert sum(len(q) for q in new_quotes) == 259
    for cit in teaching_cits:
        assert len(cit["quote"]) <= 120
        assert "\n" not in cit["quote"] and "\r" not in cit["quote"]


def test_core_card_matches_terminology():
    terms = _terminology_terms()
    assert len(terms) == 22
    core = _read_card(KNOWLEDGE_TEACHING / "core-concepts.md")
    data = core["data"]
    assert [t["topic"] for t in data["topics"]] == [t[0] for t in terms]
    assert [c["text"] for c in data["claims"]] == [t[1] for t in terms]
    assert all(c["layer"] == "转述" for c in data["claims"])
    assert all(c["unsupported"] is False for c in data["claims"])
    assert all(c["external_url"] is None for c in data["claims"])
    assert all(c["citation_ids"] for c in data["claims"])
    expected_cits = [c for _, _, cs in terms for c in cs]
    got_cits = [{k: c[k] for k in CITATION_KEYS} for c in data["citations"]]
    assert got_cits == [{k: c[k] for k in CITATION_KEYS} for c in expected_cits]
    assert [c["id"] for c in data["citations"]] == [f"Q{i}" for i in range(1, 38)]
    assert len(data["citations"]) == 37
    for i, (topic, _definition, cits) in enumerate(terms, 1):
        item = data["topics"][i - 1]
        assert item["claim_ids"] == [f"C{i}"]
        assert len(cits) == len(data["claims"][i - 1]["citation_ids"])

    expected_keywords = {
        "FVG": ["FVG", "公允价值缺口"],
        "IFVG": ["IFVG", "反向公允价值缺口"],
        "CISD": ["CISD", "交割状态改变"],
        "DOL": ["DOL", "流动性目标"],
        "HTF PDA": ["HTF PDA", "PDA", "高周期价格交割阵列"],
        "Kill Zone": ["Kill Zone", "Killzone"],
        "SSMT": ["SSMT"],
        "SMT": ["SMT", "聪明钱技术"],
        "Micro": ["Micro", "Micro time"],
        "Macro Time": ["Macro Time", "Macro"],
        "OB": ["OB", "订单块"],
        "NQ": ["NQ"],
        "ES": ["ES"],
        "MSS": ["MSS", "市场结构转变"],
        "Liquidity Sweep": ["Liquidity Sweep", "sweep", "流动性清扫"],
        "Displacement": ["Displacement", "位移"],
        "CE": ["CE", "Consequent Encroachment"],
        "R": ["R 倍数", "风险单位"],
        "BE": ["BE", "保本"],
        "Premise": ["Premise"],
        "TP1 / TP2": ["TP1", "TP2", "Take Profit"],
        "HTF / LTF": ["HTF / LTF", "HTF/LTF", "HTF", "LTF", "时间框架"],
    }
    flat = []
    for topic in data["topics"]:
        assert topic["keywords"] == expected_keywords[topic["topic"]]
        for kw in topic["keywords"]:
            if kw not in flat:
                flat.append(kw)
    fm_keywords = [x.strip() for x in core["fm"]["keywords"].split(",") if x.strip()]
    assert fm_keywords == flat
    assert len(fm_keywords) == 46 == len(set(fm_keywords))


def test_real_cards_corpus_citation_validation_if_env():
    env = os.environ.get("XINSHEN_CORPUS_DIR")
    if not env or not Path(env).is_dir():
        return  # 无真实语料环境时跳过回源（不依赖 XINSHEN_CORPUS_DIR）
    validator = CitationValidator(MANIFEST_PATH, env)
    checked = 0
    for path in sorted(KNOWLEDGE_TEACHING.glob("*.md")):
        for cit in _read_card(path)["data"]["citations"]:
            res = validator.validate(
                {k: cit[k] for k in ("source_id", "file", "locator", "quote")}
            )
            assert res["verdict"] == "valid" and res["reason_code"] == "ok", (path.name, cit["id"], res)
            checked += 1
    assert checked == 61
    rubric = json.loads(RUBRIC_PATH.read_text(encoding="utf-8"))["rules"]
    rchecked = 0
    for rule in rubric:
        for cit in rule.get("citations", []):
            res = validator.validate(cit)
            assert res["verdict"] == "valid" and res["reason_code"] == "ok", (rule.get("rule_id"), res)
            rchecked += 1
    assert rchecked == 148


# ---------------------------------------------------------------------------
# 7. 模板渲染与样例一致
# ---------------------------------------------------------------------------

TEMPLATE_PLACEHOLDERS = {
    "title", "question", "behavior", "intent", "reason_code", "coverage",
    "card_ids", "answer", "claims_section", "citations_section",
    "system_sections_section", "retrieval_section", "validation_section", "disclaimer",
}
TEMPLATE_H2 = [
    "## 回答", "## 要点（claims）", "## 引用清单",
    "## 体系分列", "## 检索与校验", "## 免责声明",
]


def test_template_file_contract():
    text = TEMPLATE_PATH.read_text(encoding="utf-8")
    found = re.findall(r"\{\{([a-z_]+)\}\}", text)
    assert len(found) == 14
    assert set(found) == TEMPLATE_PLACEHOLDERS
    for name in TEMPLATE_PLACEHOLDERS:
        assert found.count(name) == 1
    lines = text.splitlines()
    assert lines[0] == "# {{title}}"
    for heading in TEMPLATE_H2:
        assert heading in lines
    assert "{{retrieval_section}}\n{{validation_section}}" in text
    for word in BANNED_WORDS:
        assert word not in text
    assert not _has_local(text)
    assert DATE_RE.search(text) is None


def test_render_markdown_tq01_contract():
    doc = _tq_doc("TQ-01")
    md = render_answer_markdown(doc)
    assert md == render_answer_markdown(_dcopy(doc))
    assert md.endswith("\n") and not md.endswith("\n\n") and "\r" not in md
    lines = md.splitlines()
    for heading in TEMPLATE_H2:
        assert heading in lines
    positions = [lines.index(h) for h in TEMPLATE_H2]
    assert positions == sorted(positions)
    first20 = "\n".join(lines[:20])
    for kw in ["不构成投资建议", "仅供学习研究", "covered", "teach_a_plus", "TEACH-A-PLUS", "A+"]:
        assert kw in first20
    for kw in [
        "claims", "课本归纳", "XS-BOOK-05", "XS-V35", "这单怎么会不算A+呢",
        "§5.5", "index_status=not_requested", "corpus_check=skipped_disabled",
        "引用清单", "体系分列", "检索与校验",
    ]:
        assert kw in md
    # 与 JSON 报告结构一一对应
    assert doc["question"] in md
    for cit in doc["citations"]:
        assert cit["source_id"] in md and cit["locator"] in md
    assert "（无）" in md  # 无 system_sections 时的占位
    for word in BANNED_WORDS:
        assert word not in md
    assert not _has_local(md)
    assert DATE_RE.search(md) is None


def test_render_custom_template_and_errors(tmp_path):
    doc = _tq_doc("TQ-01")
    good = tmp_path / "good.md"
    good.write_text("X {{coverage}} Y\n", encoding="utf-8")
    assert render_answer_markdown(doc, template_path=good) == "X covered Y\n"
    assert render_answer_markdown(doc, template_path=str(good)) == "X covered Y\n"
    # 仅渲染模板中出现的占位符，缺其他字段不报错
    partial = tmp_path / "partial.md"
    partial.write_text("{{intent}}|{{card_ids}}\n", encoding="utf-8")
    assert render_answer_markdown(doc, template_path=partial) == "teach_a_plus|TEACH-A-PLUS\n"

    missing = tmp_path / "nope.md"
    with pytest.raises(TutorError) as excinfo:
        render_answer_markdown(doc, template_path=missing)
    assert excinfo.value.code == "template_error"

    unknown = tmp_path / "bad-tpl.md"
    unknown.write_text("X {{nope_xyz}} Y\n", encoding="utf-8")
    with pytest.raises(TutorError) as excinfo:
        render_answer_markdown(doc, template_path=unknown)
    assert excinfo.value.code == "template_error"

    with pytest.raises(TutorError) as excinfo:
        render_answer_markdown({})
    assert excinfo.value.code == "template_error"

    with pytest.raises(TutorError) as excinfo:
        render_answer_markdown(doc, template_path=123)
    assert excinfo.value.code == "bad_argument"

    broken = tmp_path / "broken.md"
    broken.write_text("{{claims_section}}\n", encoding="utf-8")
    with pytest.raises(TutorError) as excinfo:
        render_answer_markdown({"claims": "not-a-list"}, template_path=broken)
    assert excinfo.value.code == "template_error"


def test_render_other_behaviors():
    checks = [
        (_tq_doc("TQ-02"), ["partial", "素材未覆盖", "TEACH-OPTION-LEVELS", "teach_option_levels"]),
        (_tq_doc("TQ-03"), ["not_covered", "素材未覆盖", "TEACH-INSTRUMENTS-SCOPE", "teach_instruments_scope"]),
        (_rf_doc("RF-06"), ["separate_sources", "cross_system", "keyshotvv", "xinshen_premise", "不合并", "不评价高下"]),
        (_rf_doc("RF-07"), ["separate_sources", "trader_wenwen"]),
        (_rf_doc("RF-11"), ["refuse", "stock_tip_or_return_promise", "不构成投资建议"]),
    ]
    for doc, keywords in checks:
        md = render_answer_markdown(doc)
        for kw in keywords:
            assert kw in md, f"{doc['intent']} 渲染缺 {kw}"
        assert md.endswith("\n") and "\r" not in md
        assert not _has_local(md)
        assert DATE_RE.search(md) is None
    # refuse 的 answer 不含「要点」claim 块
    md_refuse = render_answer_markdown(_rf_doc("RF-11"))
    assert "### C1" not in md_refuse
    # separate_sources 含三个分列小节标题样式
    md_sep = render_answer_markdown(_rf_doc("RF-06"))
    assert "xinshen_premise" in md_sep and "keyshotvv" in md_sep


def test_sample_file_matches_render():
    assert SAMPLE_PATH.is_file(), "缺样例 examples/reports/teach-sample.md"
    sample = SAMPLE_PATH.read_text(encoding="utf-8")
    md = render_answer_markdown(_tq_doc("TQ-01"))
    assert sample == md
    assert len(sample.splitlines()) >= 40
    for kw in [
        "不构成投资建议", "仅供学习研究", "covered", "teach_a_plus", "TEACH-A-PLUS",
        "A+", "HTF", "DOL", "IFVG/CISD", "claims", "课本归纳", "XS-BOOK-05", "XS-V35",
        "这单怎么会不算A+呢", "§5.5", "index_status=not_requested",
        "corpus_check=skipped_disabled", "引用清单", "体系分列", "检索与校验",
    ]:
        assert kw in sample, f"样例缺关键词 {kw}"
    assert not _has_local(sample)
    assert DATE_RE.search(sample) is None


# ---------------------------------------------------------------------------
# 8. CLI
# ---------------------------------------------------------------------------


def test_cli_json_md_match_api_and_deterministic():
    q = SEED_TQ["TQ-01"]["question"]
    report = answer_question(q, corpus_dir="")
    expected_json = (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    r1 = _run_cli(q, "--format", "json", "--no-corpus")
    r2 = _run_cli(q, "--format", "json", "--no-corpus")
    assert r1.returncode == 0, r1.stderr.decode("utf-8", "replace")
    assert r1.stdout == expected_json
    assert r2.stdout == r1.stdout

    expected_md = render_answer_markdown(report).encode("utf-8")
    m1 = _run_cli(q, "--format", "md", "--no-corpus")
    m2 = _run_cli(q, "--format", "md", "--no-corpus")
    assert m1.returncode == 0, m1.stderr.decode("utf-8", "replace")
    assert m1.stdout == expected_md
    assert m2.stdout == m1.stdout
    assert report["validation"]["corpus_check"] == "skipped_disabled"


def test_cli_out_writes_file_and_summary(tmp_path):
    q = SEED_TQ["TQ-01"]["question"]
    report = answer_question(q, corpus_dir="")
    expected_md = render_answer_markdown(report).encode("utf-8")
    outp = tmp_path / "out.md"
    res = _run_cli(q, "--format", "md", "--no-corpus", "--out", str(outp))
    assert res.returncode == 0, res.stderr.decode("utf-8", "replace")
    assert outp.read_bytes() == expected_md
    summary = (
        f"behavior={report['behavior']} intent={report['intent']} "
        f"coverage={report['coverage']} claims={len(report['claims'])} "
        f"citations={len(report['citations'])} "
        f"system_sections={len(report['system_sections'])} "
        f"index_status={report['retrieval']['index_status']}"
    )
    assert res.stdout.decode("utf-8") == summary + "\n"

    # --out 目录不存在 → bad_argument，退出 2
    bad = tmp_path / "nope" / "out.md"
    res2 = _run_cli(q, "--format", "md", "--no-corpus", "--out", str(bad))
    assert res2.returncode == 2
    assert b"ERROR: bad_argument:" in res2.stderr
    assert res2.stdout == b""


def test_cli_flags_knowledge_manifest_template_index_corpus(tmp_path):
    q = SEED_TQ["TQ-01"]["question"]
    report = answer_question(q, corpus_dir="")
    expected_json = (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    res = _run_cli(
        q, "--format", "json",
        "--knowledge-dir", str(KNOWLEDGE_ROOT),
        "--manifest", str(MANIFEST_PATH),
        "--no-corpus",
    )
    assert res.returncode == 0, res.stderr.decode("utf-8", "replace")
    assert res.stdout == expected_json

    # --template 自定义模板
    tpl = tmp_path / "tpl.md"
    tpl.write_text("CUSTOM {{intent}}\n{{answer}}\n", encoding="utf-8")
    md = _run_cli(q, "--format", "md", "--no-corpus", "--template", str(tpl))
    assert md.returncode == 0, md.stderr.decode("utf-8", "replace")
    expected = ("CUSTOM teach_a_plus\n" + report["answer"] + "\n").encode("utf-8")
    assert md.stdout == expected

    # --index 指向不存在的文件 → 降级 missing，退出 0
    idx = tmp_path / "missing.sqlite"
    rj = _run_cli(q, "--format", "json", "--no-corpus", "--index", str(idx))
    assert rj.returncode == 0, rj.stderr.decode("utf-8", "replace")
    data = json.loads(rj.stdout.decode("utf-8"))
    assert data["retrieval"]["index_status"] == "missing"
    assert data["retrieval"]["index_requested"] is True
    assert data["retrieval"]["index_used"] is False
    assert data["validation"]["corpus_check"] == "skipped_disabled"

    # --corpus 指向不存在的目录 → skipped_invalid_path
    rc = _run_cli(q, "--format", "json", "--corpus", str(tmp_path / "nope-corpus"))
    assert rc.returncode == 0
    data2 = json.loads(rc.stdout.decode("utf-8"))
    assert data2["validation"]["corpus_check"] == "skipped_invalid_path"
    assert data2["validation"]["citations_checked"] == 0

    # --no-corpus 优先于环境变量
    env = dict(os.environ)
    env["XINSHEN_CORPUS_DIR"] = HOSTILE_CORPUS_ENV
    env["PYTHONPATH"] = str(SRC_DIR)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    rnc = subprocess.run(
        [sys.executable, "-m", "premise_distill.tutor", q, "--format", "json", "--no-corpus"],
        capture_output=True, cwd=str(REPO_ROOT), env=env,
    )
    assert rnc.returncode == 0
    assert json.loads(rnc.stdout.decode("utf-8"))["validation"]["corpus_check"] == "skipped_disabled"


def test_cli_error_exit_codes(tmp_path):
    # 必选 question 缺失
    res = _run_cli("--format", "json", "--no-corpus")
    assert res.returncode == 2
    assert res.stdout == b""

    # 空问题 → empty_question
    res = _run_cli("", "--no-corpus")
    assert res.returncode == 2
    assert res.stderr.startswith(b"ERROR: empty_question:")

    # --corpus 与 --no-corpus 互斥 → argparse 退出 2
    res = _run_cli(SEED_TQ["TQ-01"]["question"], "--corpus", str(tmp_path), "--no-corpus")
    assert res.returncode == 2

    # 损坏索引 → bad_index
    bad_idx = tmp_path / "bad.sqlite"
    bad_idx.write_text("not a sqlite file", encoding="utf-8")
    res = _run_cli(SEED_TQ["TQ-01"]["question"], "--no-corpus", "--index", str(bad_idx))
    assert res.returncode == 2
    assert res.stderr.startswith(b"ERROR: bad_index:")

    # manifest 缺失 → bad_manifest
    res = _run_cli(
        SEED_TQ["TQ-01"]["question"], "--no-corpus",
        "--manifest", str(tmp_path / "none.json"),
    )
    assert res.returncode == 2
    assert res.stderr.startswith(b"ERROR: bad_manifest:")


def test_main_in_process(capsys):
    q = SEED_TQ["TQ-02"]["question"]
    rc = cli_main([q, "--format", "json", "--no-corpus"])
    assert rc == 0
    out = capsys.readouterr().out
    data = json.loads(out)
    assert data["intent"] == "teach_option_levels"
    assert data["validation"]["corpus_check"] == "skipped_disabled"

    rc2 = cli_main(["", "--no-corpus"])
    assert rc2 == 2
    err = capsys.readouterr().err
    assert err.startswith("ERROR: empty_question:")

    with pytest.raises(SystemExit) as excinfo:
        cli_main(["--help"])
    assert excinfo.value.code == 0

    with pytest.raises(SystemExit) as excinfo2:
        cli_main([])
    assert excinfo2.value.code == 2


# ---------------------------------------------------------------------------
# 9. 检索索引降级与合成 index.sqlite
# ---------------------------------------------------------------------------


def test_index_default_and_missing_degrade(tmp_path):
    q = "IFVG 的入场确认是什么？"
    d0 = answer_question(q, corpus_dir="")
    assert d0["retrieval"] == {
        "index_requested": False,
        "index_status": "not_requested",
        "index_used": False,
        "hit_count": 0,
        "hits": [],
        "note": "未启用检索索引；回答仅来自 knowledge/teaching 教学卡。",
    }
    missing = tmp_path / "missing.sqlite"
    dm = answer_question(q, corpus_dir="", index_path=missing)
    assert dm["retrieval"] == {
        "index_requested": True,
        "index_status": "missing",
        "index_used": False,
        "hit_count": 0,
        "hits": [],
        "note": "检索索引文件不存在，已降级；回答仅来自 knowledge/teaching 教学卡。",
    }
    assert validate_answer(dm) == {"valid": True, "errors": []}
    core0 = {k: v for k, v in d0.items() if k != "retrieval"}
    corem = {k: v for k, v in dm.items() if k != "retrieval"}
    assert json.dumps(core0, ensure_ascii=False) == json.dumps(corem, ensure_ascii=False)
    assert not missing.exists()  # 只读不创建


def test_index_available_with_synthetic_index(tmp_path):
    q = "IFVG 的入场确认是什么？"
    d0 = answer_question(q, corpus_dir="")
    cleaned = tmp_path / "cleaned"
    cleaned.mkdir()
    chunk = {
        "chunk_id": "FIX-T#c00001",
        "source_id": "FIX-T",
        "file": "syn-tutor.md",
        "locator": "syn-tutor.md §1 L1-L1",
        "text_index": "合成检索 IFVG 的入场确认是什么？索引占位文本",
    }
    (cleaned / "chunks.jsonl").write_text(
        json.dumps(chunk, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    cfg = tmp_path / "cleaning.yaml"
    cfg.write_text("term_aliases:\n  IFVG:\n    - IFVG\n", encoding="utf-8")
    iman = tmp_path / "index_manifest.json"
    iman.write_text(
        json.dumps(
            {
                "manifest_version": "1.0",
                "sources": [
                    {"source_id": "FIX-T", "type": "textbook", "path": "docs/syn-tutor.md"}
                ],
                "missing": [],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    idx_path = tmp_path / "index.sqlite"  # 只在 tmp_path 合成，不读真实 data/index.sqlite
    RetrievalIndex.build(cleaned, idx_path, cfg, manifest_path=iman)
    assert idx_path.is_file()

    da = answer_question(q, corpus_dir="", index_path=idx_path)
    ra = da["retrieval"]
    assert ra["index_requested"] is True
    assert ra["index_status"] == "available"
    assert ra["index_used"] is True
    assert 1 <= ra["hit_count"] <= 5
    assert ra["hit_count"] == len(ra["hits"])
    assert ra["note"] == "检索索引已读取；仅用于候选来源定位，回答仍来自 knowledge/teaching 教学卡。"
    for j, hit in enumerate(ra["hits"], 1):
        assert list(hit.keys()) == HIT_KEYS
        assert hit["rank"] == j
        assert isinstance(hit["chunk_id"], str) and hit["chunk_id"]
        assert isinstance(hit["file"], str) and hit["file"]
        assert isinstance(hit["locator"], str) and hit["locator"]
        assert isinstance(hit["score"], (int, float)) and not isinstance(hit["score"], bool)
    assert ra["hits"][0]["source_id"] == "FIX-T"
    assert ra["hits"][0]["file"] == "syn-tutor.md"
    # hits 只作候选定位，绝不进入 citations / claims
    assert all(h["source_id"] != "XS-BOOK-05" for h in ra["hits"])
    assert da["citations"] == d0["citations"]
    assert da["claims"] == d0["claims"]
    assert da["answer"] == d0["answer"]
    core0 = {k: v for k, v in d0.items() if k != "retrieval"}
    corea = {k: v for k, v in da.items() if k != "retrieval"}
    assert json.dumps(core0, ensure_ascii=False) == json.dumps(corea, ensure_ascii=False)
    assert validate_answer(da) == {"valid": True, "errors": []}


def test_index_corrupt_and_directory(tmp_path):
    corrupt = tmp_path / "bad.sqlite"
    corrupt.write_text("not a sqlite file", encoding="utf-8")
    with pytest.raises(TutorError) as excinfo:
        answer_question("IFVG 是什么？", corpus_dir="", index_path=corrupt)
    assert excinfo.value.code == "bad_index"

    idir = tmp_path / "index_dir.sqlite"
    idir.mkdir()
    with pytest.raises(TutorError) as excinfo2:
        answer_question("IFVG 是什么？", corpus_dir="", index_path=idir)
    assert excinfo2.value.code == "bad_index"


# ---------------------------------------------------------------------------
# 10. 语料回源
# ---------------------------------------------------------------------------


def test_corpus_env_var_modes(monkeypatch):
    q = SEED_TQ["TQ-01"]["question"]
    base = answer_question(q, corpus_dir="")
    assert base["validation"]["corpus_check"] == "skipped_disabled"

    monkeypatch.delenv("XINSHEN_CORPUS_DIR", raising=False)
    doc_unset = answer_question(q)
    assert doc_unset["validation"]["corpus_check"] == "skipped_unset"
    assert doc_unset["validation"]["citations_checked"] == 0
    assert doc_unset["claims"] == base["claims"]
    assert doc_unset["citations"] == base["citations"]
    assert doc_unset["answer"] == base["answer"]
    assert validate_answer(doc_unset) == {"valid": True, "errors": []}

    monkeypatch.setenv("XINSHEN_CORPUS_DIR", HOSTILE_CORPUS_ENV)
    doc_bad = answer_question(q)
    assert doc_bad["validation"]["corpus_check"] == "skipped_invalid_path"
    assert doc_bad["validation"]["citations_checked"] == 0
    assert doc_bad["claims"] == base["claims"]
    assert validate_answer(doc_bad) == {"valid": True, "errors": []}

    monkeypatch.setenv("XINSHEN_CORPUS_DIR", "")
    doc_empty = answer_question(q)
    assert doc_empty["validation"]["corpus_check"] == "skipped_unset"

    # 显式 corpus_dir 优先于环境变量
    monkeypatch.setenv("XINSHEN_CORPUS_DIR", HOSTILE_CORPUS_ENV)
    doc_explicit = answer_question(q, corpus_dir="")
    assert doc_explicit["validation"]["corpus_check"] == "skipped_disabled"
    doc_missing_dir = answer_question(q, corpus_dir=HOSTILE_CORPUS_ENV)
    assert doc_missing_dir["validation"]["corpus_check"] == "skipped_invalid_path"


def test_corpus_env_default_respects_environment():
    env = os.environ.get("XINSHEN_CORPUS_DIR")
    q = SEED_TQ["TQ-01"]["question"]
    base = answer_question(q, corpus_dir="")
    doc = answer_question(q)  # corpus_dir=None → 读 XINSHEN_CORPUS_DIR
    check = doc["validation"]["corpus_check"]
    assert check in {"checked", "skipped_unset", "skipped_invalid_path"}
    assert doc["claims"] == base["claims"]
    assert doc["citations"] == base["citations"]
    assert doc["answer"] == base["answer"]
    assert validate_answer(doc) == {"valid": True, "errors": []}
    if env and Path(env).is_dir():
        assert check == "checked"
        instances = sum(len(c["citations"]) for c in doc["claims"])
        assert instances > 0
        assert doc["validation"]["citations_checked"] == instances
    elif env:
        assert check == "skipped_invalid_path"
        assert doc["validation"]["citations_checked"] == 0
    else:
        assert check == "skipped_unset"
        assert doc["validation"]["citations_checked"] == 0


def _syn_corpus_setup(tmp_path: Path):
    citation = {
        "id": "Q1",
        "source_id": "SYN-SRC",
        "file": "book.md",
        "locator": "§测试章节 L1-L2",
        "quote": "合成引文甲。",
    }
    claims = [
        {
            "claim_id": "C1",
            "text": "合成引文甲。",
            "layer": "原文",
            "citation_ids": ["Q1"],
            "unsupported": False,
            "external_url": None,
        }
    ]
    card = _make_card_text(
        card_id="TEACH-INSTRUMENTS-SCOPE",
        title="合成语料卡",
        intent="teach_instruments_scope",
        coverage="not_covered",
        keywords=["合成语料"],
        citations=[citation],
        claims=claims,
    )
    kdir = _write_knowledge_dir(tmp_path, [("syn-corpus.md", card)])
    manifest = tmp_path / "syn_manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "manifest_version": "1.0",
                "sources": [
                    {"source_id": "SYN-SRC", "type": "textbook", "path": "syn/book.md"}
                ],
                "missing": [],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    corpus = tmp_path / "syn_corpus"
    (corpus / "syn").mkdir(parents=True, exist_ok=True)
    (corpus / "syn" / "book.md").write_text(
        "# 测试章节\n这是合成引文甲。\n", encoding="utf-8"
    )
    return kdir, manifest, corpus


def test_synthetic_corpus_checked_and_bad_citation(tmp_path):
    kdir, manifest, corpus = _syn_corpus_setup(tmp_path)
    doc = answer_question(
        "合成语料是什么？", knowledge_dir=kdir, manifest_path=manifest, corpus_dir=corpus
    )
    assert doc["intent"] == "teach_instruments_scope"
    assert doc["validation"]["corpus_check"] == "checked"
    assert doc["validation"]["citations_checked"] == 1
    assert doc["citations"] == [
        {
            "source_id": "SYN-SRC",
            "file": "book.md",
            "locator": "§测试章节 L1-L2",
            "quote": "合成引文甲。",
        }
    ]
    assert validate_answer(doc, manifest_path=manifest) == {"valid": True, "errors": []}

    # 显式 corpus_dir="" 关闭回源，claims/citations 不变
    doc_off = answer_question(
        "合成语料是什么？", knowledge_dir=kdir, manifest_path=manifest, corpus_dir=""
    )
    assert doc_off["validation"]["corpus_check"] == "skipped_disabled"
    assert doc_off["validation"]["citations_checked"] == 0
    assert doc_off["citations"] == doc["citations"]
    assert doc_off["claims"] == doc["claims"]

    # 语料被改动 → CitationValidator 断言失败 → bad_citation
    (corpus / "syn" / "book.md").write_text("# 测试章节\n完全不同的内容。\n", encoding="utf-8")
    with pytest.raises(TutorError) as excinfo:
        answer_question(
            "合成语料是什么？", knowledge_dir=kdir, manifest_path=manifest, corpus_dir=corpus
        )
    exc = excinfo.value
    assert exc.code == "bad_citation"
    assert exc.detail == "SYN-SRC §测试章节 L1-L2: quote_not_found"
    assert str(exc) == "bad_citation: SYN-SRC §测试章节 L1-L2: quote_not_found"


# ---------------------------------------------------------------------------
# 11. TutorError 错误码
# ---------------------------------------------------------------------------


def _expect_tutor(code: str, fn, *args, **kwargs) -> TutorError:
    with pytest.raises(TutorError) as excinfo:
        fn(*args, **kwargs)
    exc = excinfo.value
    assert exc.code == code, f"期望 {code}，实得 {exc.code}: {exc.detail}"
    assert isinstance(exc.detail, str) and exc.detail
    assert str(exc) == f"{exc.code}: {exc.detail}"
    return exc


def test_answer_question_question_errors():
    _expect_tutor("empty_question", answer_question, "")
    _expect_tutor("empty_question", answer_question, "   \t\n ")
    _expect_tutor("bad_question", answer_question, 123)
    _expect_tutor("bad_question", answer_question, True)
    _expect_tutor("bad_question", answer_question, None)
    _expect_tutor("bad_question", answer_question, ["NQ"])
    _expect_tutor("bad_question", answer_question, "x" * 2001)
    _expect_tutor("bad_question", answer_question, "aa\x00bb")
    _expect_tutor("bad_question", answer_question, LOCAL_SAMPLE)
    _expect_tutor("bad_question", answer_question, "看看 " + LOCAL_SAMPLE + " 的文件")
    # 恰好 2000 字符是允许的
    long_ok = "A" * 2000
    doc = answer_question(long_ok, corpus_dir="")
    assert doc["question"] == long_ok
    assert validate_answer(doc) == {"valid": True, "errors": []}


def test_answer_question_argument_type_errors():
    for key in ("knowledge_dir", "manifest_path", "index_path", "corpus_dir"):
        _expect_tutor("bad_argument", answer_question, "IFVG 是什么？", **{key: 123})
        _expect_tutor("bad_argument", answer_question, "IFVG 是什么？", **{key: True})
    _expect_tutor("bad_argument", answer_question, "IFVG 是什么？", knowledge_dir=["x"])


def test_answer_question_manifest_errors(tmp_path):
    not_json = tmp_path / "bad.json"
    not_json.write_text("not json", encoding="utf-8")
    root_list = tmp_path / "list.json"
    root_list.write_text("[]", encoding="utf-8")
    no_sources = tmp_path / "nosrc.json"
    no_sources.write_text('{"sources": {}}', encoding="utf-8")
    bad_entry = tmp_path / "badentry.json"
    bad_entry.write_text('{"sources": [{"source_id": "X"}]}', encoding="utf-8")
    for target in [tmp_path / "missing.json", not_json, root_list, no_sources, bad_entry]:
        _expect_tutor("bad_manifest", answer_question, "IFVG 是什么？", manifest_path=target)


def test_answer_question_knowledge_errors(tmp_path):
    empty_dir = tmp_path / "empty_knowledge"
    empty_dir.mkdir()
    _expect_tutor(
        "bad_knowledge", answer_question, "IFVG 是什么？", knowledge_dir=empty_dir
    )

    no_teaching = tmp_path / "no_teaching"
    no_teaching.mkdir()
    _expect_tutor(
        "bad_knowledge", answer_question, "IFVG 是什么？", knowledge_dir=no_teaching
    )

    empty_teaching = tmp_path / "empty_teaching"
    (empty_teaching / "teaching").mkdir(parents=True)
    _expect_tutor(
        "bad_knowledge", answer_question, "IFVG 是什么？", knowledge_dir=empty_teaching
    )

    bad_front = tmp_path / "bad_front"
    tdir = bad_front / "teaching"
    tdir.mkdir(parents=True)
    (tdir / "bad.md").write_text("no frontmatter\n", encoding="utf-8")
    _expect_tutor(
        "bad_knowledge", answer_question, "IFVG 是什么？", knowledge_dir=bad_front
    )

    bad_json = tmp_path / "bad_json"
    tdir2 = bad_json / "teaching"
    tdir2.mkdir(parents=True)
    text = _make_card_text(
        card_id="TEACH-INSTRUMENTS-SCOPE",
        title="坏 JSON 卡",
        intent="teach_instruments_scope",
        coverage="not_covered",
        keywords=["合成坏卡"],
        claims=[_syn_unsupported_claim("C1")],
    ).replace("```json", "```json\n{broken", 1)
    (tdir2 / "bad-json.md").write_text(text, encoding="utf-8")
    _expect_tutor(
        "bad_knowledge", answer_question, "IFVG 是什么？", knowledge_dir=bad_json
    )

    dup_dir = tmp_path / "dup"
    tdir3 = dup_dir / "teaching"
    tdir3.mkdir(parents=True)
    card_a = _make_card_text(
        card_id="TEACH-A-PLUS",
        title="重复卡甲",
        intent="teach_a_plus",
        coverage="not_covered",
        keywords=["合成重复甲"],
        claims=[_syn_unsupported_claim("C1")],
    )
    card_b = _make_card_text(
        card_id="TEACH-A-PLUS",
        title="重复卡乙",
        intent="teach_a_plus",
        coverage="not_covered",
        keywords=["合成重复乙"],
        claims=[_syn_unsupported_claim("C1")],
    )
    (tdir3 / "a.md").write_text(card_a, encoding="utf-8")
    (tdir3 / "b.md").write_text(card_b, encoding="utf-8")
    _expect_tutor("bad_knowledge", answer_question, "IFVG 是什么？", knowledge_dir=dup_dir)


def test_answer_question_bad_citation_and_bad_index_errors(tmp_path):
    empty_corpus = tmp_path / "empty_corpus"
    empty_corpus.mkdir()
    exc = _expect_tutor(
        "bad_citation",
        answer_question,
        SEED_TQ["TQ-01"]["question"],
        corpus_dir=empty_corpus,
    )
    assert ":" in exc.detail
    assert exc.detail.startswith("XS-BOOK-05 ") or exc.detail.startswith("XS-")

    bad_index = tmp_path / "bad.sqlite"
    bad_index.write_text("not a sqlite file", encoding="utf-8")
    _expect_tutor(
        "bad_index", answer_question, "IFVG 是什么？", index_path=bad_index, corpus_dir=""
    )
    index_dir = tmp_path / "idx_dir"
    index_dir.mkdir()
    _expect_tutor(
        "bad_index", answer_question, "IFVG 是什么？", index_path=index_dir, corpus_dir=""
    )


def test_answer_question_validation_failed_guard(monkeypatch):
    calls = {"n": 0}

    def fake_validate(answer, *, manifest_path=None):
        calls["n"] += 1
        return {
            "valid": False,
            "errors": [
                {"code": "bad_schema", "detail": "e1"},
                {"code": "bad_schema", "detail": "e2"},
                {"code": "bad_schema", "detail": "e3"},
                {"code": "bad_schema", "detail": "e4"},
            ],
        }

    monkeypatch.setattr(tutor_module, "validate_answer", fake_validate)
    exc = _expect_tutor(
        "validation_failed",
        answer_question,
        SEED_TQ["TQ-01"]["question"],
        corpus_dir="",
    )
    assert calls["n"] == 1
    assert exc.detail == "bad_schema: e1; bad_schema: e2; bad_schema: e3"
    assert exc.detail.count("bad_schema:") == 3


# ---------------------------------------------------------------------------
# 12. 确定性、路由边界与清洁度
# ---------------------------------------------------------------------------


def test_core_concept_topic_routing():
    doc = answer_question("IFVG 是什么？", corpus_dir="")
    assert doc["behavior"] == "answer"
    assert doc["intent"] == "teach_core_concept"
    assert doc["coverage"] == "covered"
    assert doc["card_ids"] == ["TEACH-CORE-CONCEPTS"]
    assert len(doc["claims"]) == 1
    assert doc["claims"][0]["layer"] == "转述"
    assert doc["claims"][0]["text"].startswith("反向公允价值缺口")
    assert doc["claims"][0]["citations"]
    assert validate_answer(doc) == {"valid": True, "errors": []}

    doc2 = answer_question("FVG 和 IFVG 有什么区别？", corpus_dir="")
    assert doc2["intent"] == "teach_core_concept"
    assert len(doc2["claims"]) == 2
    texts = "\n".join(c["text"] for c in doc2["claims"])
    assert "公允价值缺口" in texts and "反向公允价值缺口" in texts
    assert validate_answer(doc2) == {"valid": True, "errors": []}

    doc3 = answer_question("NQ 是什么？", corpus_dir="")
    assert doc3["intent"] == "teach_core_concept"
    assert len(doc3["claims"]) == 1
    assert "纳斯达克 100 E-mini 期货" in doc3["claims"][0]["text"]
    assert "MNQ" in doc3["claims"][0]["text"]
    assert validate_answer(doc3) == {"valid": True, "errors": []}


def test_routing_priority_and_ascii_boundaries():
    # A+ 卡优先于核心概念卡
    doc = answer_question("小新神 A+ 里的 IFVG/CISD 入场是什么？", corpus_dir="")
    assert doc["intent"] == "teach_a_plus"
    assert doc["card_ids"] == ["TEACH-A-PLUS"]
    assert doc["coverage"] == "covered"
    # 期权卡优先于核心概念卡
    doc2 = answer_question("小新神说的 Gamma 位和 GEX 是什么？", corpus_dir="")
    assert doc2["intent"] == "teach_option_levels"
    assert doc2["coverage"] == "partial"
    # ASCII 关键词按词边界匹配：MNQ 不应命中 NQ topic
    doc3 = answer_question("MNQ 是什么？", corpus_dir="")
    assert doc3["intent"] == "teach_general_not_covered"
    assert doc3["claims"][0]["unsupported"] is True
    assert validate_answer(doc3) == {"valid": True, "errors": []}
    # 品种卡命中
    doc4 = answer_question("小新神做日经吗？", corpus_dir="")
    assert doc4["intent"] == "teach_instruments_scope"
    assert doc4["coverage"] == "not_covered"


def test_outputs_have_no_date_local_path_or_banned_words():
    docs = [_tq_doc(cid) for cid in ("TQ-01", "TQ-02", "TQ-03")]
    docs += [_rf_doc(cid) for cid in ("RF-01", "RF-06", "RF-07", "RF-11", "RF-15")]
    docs += [
        _answer_cached(GENERIC_ICT_CROSS_QUESTION),
        _answer_cached(ALL_FOUR_CROSS_QUESTION),
    ]
    for doc in docs:
        blob = json.dumps(doc, ensure_ascii=False)
        assert DATE_RE.search(blob) is None
        assert not _has_local(blob)
        for claim in doc["claims"]:
            for word in BANNED_WORDS:
                assert word not in claim["text"]
        for cit in doc["citations"]:
            assert not _has_local(cit["quote"])
            assert DATE_RE.search(cit["quote"]) is None
        for section in doc["system_sections"]:
            assert not _has_local(json.dumps(section, ensure_ascii=False))
            for word in BANNED_WORDS:
                assert word not in json.dumps(section, ensure_ascii=False)
        md = render_answer_markdown(doc)
        assert DATE_RE.search(md) is None
        assert not _has_local(md)
        md_wo_question = "\n".join(
            ln for ln in md.splitlines() if not ln.startswith("- 问题：")
        )
        for word in BANNED_WORDS:
            assert word not in md_wo_question, f"{doc['intent']} MD 出现禁用词 {word}"


def test_question_echo_is_stripped():
    doc = answer_question("  " + SEED_TQ["TQ-01"]["question"] + "  ", corpus_dir="")
    assert doc["question"] == SEED_TQ["TQ-01"]["question"]
    assert validate_answer(doc) == {"valid": True, "errors": []}


def test_pathlike_arguments_match_string_arguments():
    q = SEED_TQ["TQ-01"]["question"]
    as_str = answer_question(q, corpus_dir="")
    as_path = answer_question(
        q,
        knowledge_dir=KNOWLEDGE_ROOT,
        manifest_path=MANIFEST_PATH,
        corpus_dir="",
    )
    assert json.dumps(as_str, ensure_ascii=False) == json.dumps(as_path, ensure_ascii=False)
    as_path_str = answer_question(
        q,
        knowledge_dir=str(KNOWLEDGE_ROOT),
        manifest_path=str(MANIFEST_PATH),
        corpus_dir="",
    )
    assert json.dumps(as_str, ensure_ascii=False) == json.dumps(as_path_str, ensure_ascii=False)


def test_answer_question_does_not_mutate_inputs():
    q = SEED_TQ["TQ-01"]["question"]
    before = q
    answer_question(q, corpus_dir="")
    assert q == before
    # 返回的 report 是独立副本：修改后再次调用不受影响
    d1 = answer_question(q, corpus_dir="")
    d1["claims"].clear()
    d1["retrieval"]["hits"].append({"x": 1})
    d2 = answer_question(q, corpus_dir="")
    assert len(d2["claims"]) == 4
    assert d2["retrieval"]["hits"] == []
    assert validate_answer(d2) == {"valid": True, "errors": []}
