"""Tests for the Iteration 5 entry-review rule engine, report contract and Markdown renderer.

All data is synthetic: the repository seed ``evals/seed/synthetic_ledger.csv``
(2030 dates, notes marked synthetic) and inline invented trade dicts. CLI tests
write only under ``tmp_path``. Nothing here reads the real corpus or needs
``XINSHEN_CORPUS_DIR``.

Covers: L0/L1 信息级别判定, bad_context, 38 条规则三态 (L0 / FAV / ADV / 部分上下文),
主观项不自动 pass, grade 恒为「无法判定」, 不倒推 (盈亏不影响状态), citations 子集,
报告顶层键与 summary 一致, Markdown 首屏与「—」渲染, 模板错误, 确定性 (两次运行逐字节一致),
CLI (--out-json / --out-md / --context / 退出码 2).
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from premise_distill.ledger import parse_ledger  # noqa: E402
from premise_distill.review import ReviewError, render_markdown, review_entry  # noqa: E402
from premise_distill.review.entry_review import main as cli_main  # noqa: E402

SEED = str(REPO_ROOT / "evals" / "seed" / "synthetic_ledger.csv")
RUBRIC_PATH = REPO_ROOT / "knowledge" / "rules" / "a-plus-rubric.json"
TEMPLATE_PATH = REPO_ROOT / "templates" / "entry-review.md"
RUBRIC = json.loads(RUBRIC_PATH.read_text(encoding="utf-8"))
RULES = RUBRIC["rules"]
RULE_IDS = [r["rule_id"] for r in RULES]
RULE_BY_ID = {r["rule_id"]: r for r in RULES}

NA_IDS = {"AF-6", "REVIEW-1", "REVIEW-2", "REVIEW-3", "REVIEW-4", "REVIEW-5"}
NHJ_IDS = {"AF-7", "LQ-1", "TIER-A+", "TIER-A-", "TIER-B"}
FLOW_IDS = {
    "AF-1", "AF-2", "AF-3", "AF-4", "AF-5",
    "LQ-3", "LQ-4", "LQ-5", "LQ-6", "LQ-7",
    "RISK-1", "RISK-2", "RISK-3",
}
STATUSES = {"pass", "fail", "unknown", "na"}
LEVELS = {
    "recorded",
    "computed",
    "user_reported",
    "unverifiable",
    "not_applicable",
    "needs_human_judgment",
}
TOP_KEYS = [
    "schema_version", "report_type", "info_level", "info_level_notice", "market_data_read",
    "market_data_notice", "disclaimer", "grade", "grade_reason", "unverifiable", "findings",
    "trades", "open_positions", "summary", "context", "context_assessment",
]
SUMMARY_KEYS = [
    "trades", "findings", "pass", "fail", "unknown", "na", "by_evidence_level",
    "needs_human_judgment", "r_defined", "r_undefined", "fees_usd", "net_pnl_usd",
]
UNVERIFIABLE_ITEMS = [
    "HTF 方向与偏见（4H/1H 同向）",
    "DOL（流动性目标）位置与距离",
    "流动性清扫",
    "位移（displacement）",
    "入场模型（IFVG/CISD）与实体收盘确认",
    "SMT（ES/NQ 相对强弱）",
    "HTF PDA / 前方反向 PDA",
    "盘前情景与计划执行",
    "真实成交滑点与对账单级费用",
]

FAV = {
    "htf_bias": "bullish",
    "dol": "external",
    "dol_space": "enough",
    "liquidity_sweep": True,
    "displacement": True,
    "entry_model": "IFVG",
    "close_confirmation": True,
    "stop_preset": True,
    "stop_structural": True,
    "in_plan": True,
    "chase_missed": False,
    "news_chase": False,
    "risk_budget_defined": True,
    "position_sized_by_risk": True,
    "stop_moved_without_structure": False,
}
ADV = {
    "htf_bias": "conflict",
    "dol": "internal",
    "dol_space": "too_near",
    "liquidity_sweep": False,
    "displacement": False,
    "entry_model": "none",
    "close_confirmation": False,
    "stop_preset": False,
    "stop_structural": False,
    "in_plan": False,
    "chase_missed": True,
    "news_chase": True,
    "risk_budget_defined": False,
    "position_sized_by_risk": False,
    "stop_moved_without_structure": True,
}


def make_trade(trade_id="T-1", *, r_multiple=2.0, pnl_usd=400.0, stop_price=21490.25, flags=None, fees=0.0):
    """Inline synthetic trade dict in the frozen Trade schema."""
    return {
        "trade_id": trade_id,
        "symbol": "NQZ30",
        "root": "NQ",
        "side": "LONG",
        "entry_time": "2030-01-15T14:30:00Z",
        "exit_time": "2030-01-15T14:48:00Z",
        "entry_price": 21500.25,
        "exit_price": 21520.25,
        "quantity": 1,
        "stop_price": stop_price,
        "fees": fees,
        "pnl_usd": pnl_usd,
        "r_multiple": r_multiple,
        "fills": [
            {
                "fill_id": f"{trade_id}-E",
                "action": "OPEN",
                "time": "2030-01-15T14:30:00Z",
                "price": 21500.25,
                "quantity": 1,
                "fee": 0.0,
                "stop_price": stop_price,
                "source_row": 2,
            },
            {
                "fill_id": f"{trade_id}-X",
                "action": "CLOSE",
                "time": "2030-01-15T14:48:00Z",
                "price": 21520.25,
                "quantity": 1,
                "fee": 0.0,
                "stop_price": None,
                "source_row": 3,
            },
        ],
        "flags": list(flags or []),
    }


def check_report_contract(report, tag):
    """Shared structural assertions for a report (returns {rule_id: (status, level)})."""
    assert set(TOP_KEYS).issubset(report.keys()), f"{tag} 缺顶层键"
    assert len(report) == 16
    findings = report["findings"]
    assert len(findings) == 38, f"{tag} findings 应为 38"
    assert [f["rule_id"] for f in findings] == RULE_IDS, f"{tag} rule_id 顺序应与 rubric 一致"
    table = {}
    for f in findings:
        rid = f["rule_id"]
        rule = RULE_BY_ID[rid]
        for key in (
            "rule_id", "category", "rule_strength", "decision_eligible", "status",
            "evidence", "evidence_level", "citations", "required_evidence", "needs",
        ):
            assert key in f, f"{tag} {rid} 缺字段 {key}"
        assert f["category"] == rule["category"]
        assert f["rule_strength"] == rule["rule_strength"]
        assert f["decision_eligible"] == rule["decision_eligible"]
        assert f["required_evidence"] == rule["required_evidence"]
        assert f["status"] in STATUSES
        assert f["evidence_level"] in LEVELS
        assert isinstance(f["evidence"], str) and f["evidence"].strip()
        if f["status"] == "unknown":
            assert isinstance(f["needs"], str) and f["needs"].strip(), f"{tag} {rid} unknown 需 needs"
        else:
            assert f["needs"] is None, f"{tag} {rid} 非 unknown 时 needs 应为 null"
        cites = f["citations"]
        assert isinstance(cites, list) and cites, f"{tag} {rid} citations 非空"
        for c in cites:
            assert set(c.keys()) == {"source_id", "file", "locator", "quote"}
            assert c in rule["citations"], f"{tag} {rid} citation 不是 rubric 子集"
            assert len(c["quote"]) <= 120
        ev = f["evidence"]
        lv = f["evidence_level"]
        if lv == "user_reported":
            assert "用户自报" in ev
        if lv == "needs_human_judgment":
            assert "人工判断" in ev
        if lv == "not_applicable":
            assert "不适用" in ev or "不用于判定" in ev
        if lv == "unverifiable":
            assert any(k in ev for k in ("无法验证", "未读取行情", "交割单", "无法"))
        if rule["rule_strength"] == "主观":
            assert f["status"] not in ("pass", "fail"), f"{tag} 主观规则 {rid} 不得自动判 pass/fail"
        table[rid] = (f["status"], f["evidence_level"])
    return table


def run_cli(*args, cwd=None):
    env = {k: v for k, v in os.environ.items() if k != "XINSHEN_CORPUS_DIR"}
    prior = env.get("PYTHONPATH")
    env["PYTHONPATH"] = str(SRC_DIR) + ((os.pathsep + prior) if prior else "")
    return subprocess.run(
        [sys.executable, "-m", "premise_distill.review.entry_review", *args],
        cwd=str(cwd or REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=False,
    )


# ---------------------------------------------------------------------------
# L0 report contract / findings / summary
# ---------------------------------------------------------------------------


def test_l0_report_top_level_contract():
    report = review_entry(SEED)
    assert list(report.keys()) == TOP_KEYS
    assert report["schema_version"] == "1.0"
    assert report["report_type"] == "entry-review"
    assert report["info_level"] == "L0"
    assert report["market_data_read"] is False
    assert "未读取行情" in report["market_data_notice"]
    assert "仅供学习研究" in report["disclaimer"] and "不构成投资建议" in report["disclaimer"]
    assert report["context"] is None and report["context_assessment"] is None
    notice = report["info_level_notice"]
    assert "L0" in notice and "未读取行情" in notice and "交割单" in notice
    assert report["grade"] == "无法判定"
    assert "主观" in report["grade_reason"] or "人工判断" in report["grade_reason"]
    assert "不得以盈亏" in report["grade_reason"]

    uv = report["unverifiable"]
    assert len(uv) == 9
    assert [u["item"] for u in uv] == UNVERIFIABLE_ITEMS
    assert all(u["context_provided"] is False for u in uv)
    assert all(u["reason"].strip() and u["required_evidence"].strip() for u in uv)
    uv_text = json.dumps(uv, ensure_ascii=False)
    for keyword in ("HTF", "DOL", "清扫", "位移", "IFVG", "CISD", "SMT", "PDA", "盘前", "滑点"):
        assert keyword in uv_text, f"unverifiable 缺关键词 {keyword}"

    dumped = json.dumps(report, ensure_ascii=False, indent=2)
    assert "2026-" not in dumped
    assert "/" + "mnt" + "/" not in dumped


def test_l0_findings_full_tristate_and_schema():
    report = review_entry(SEED)
    table = check_report_contract(report, "L0")
    assert len(table) == 38
    for rid in RULE_IDS:
        status, level = table[rid]
        if rid in NA_IDS:
            assert (status, level) == ("na", "not_applicable"), rid
        elif rid in NHJ_IDS:
            assert (status, level) == ("unknown", "needs_human_judgment"), rid
        else:
            assert (status, level) == ("unknown", "unverifiable"), rid
    sm = report["summary"]
    assert (sm["pass"], sm["fail"], sm["unknown"], sm["na"]) == (0, 0, 32, 6)
    assert sm["by_evidence_level"] == {
        "recorded": 0,
        "computed": 0,
        "user_reported": 0,
        "unverifiable": 27,
        "not_applicable": 6,
        "needs_human_judgment": 5,
    }
    # 主观项 evidence 含「人工判断」，且 needs 非空
    for f in report["findings"]:
        if f["rule_id"] in NHJ_IDS:
            assert "人工判断" in f["evidence"]
            assert f["needs"]


def test_l0_summary_matches_trades_and_findings():
    report = review_entry(SEED)
    sm = report["summary"]
    for key in SUMMARY_KEYS:
        assert key in sm, f"summary 缺 {key}"
    assert sm["trades"] == 6
    assert sm["findings"] == 38
    assert sm["pass"] + sm["fail"] + sm["unknown"] + sm["na"] == 38
    assert sum(sm["by_evidence_level"].values()) == 38
    assert sm["needs_human_judgment"] == ["AF-7", "LQ-1", "TIER-A+", "TIER-A-", "TIER-B"]
    assert sm["r_defined"] == 5 and sm["r_undefined"] == 1
    assert sm["fees_usd"] == 0.0
    assert sm["net_pnl_usd"] == 1750.0
    parsed = parse_ledger(SEED)
    assert report["trades"] == parsed["trades"]
    assert report["open_positions"] == parsed["open_positions"]
    by_id = {t["trade_id"]: t for t in report["trades"]}
    assert by_id["SYN-0005"]["r_multiple"] is None
    assert by_id["SYN-0001"]["r_multiple"] == 2.0 and by_id["SYN-0001"]["pnl_usd"] == 400.0
    assert by_id["SYN-0002"]["r_multiple"] == -1.0 and by_id["SYN-0002"]["pnl_usd"] == -200.0
    assert by_id["SYN-0003"]["r_multiple"] == 3.0 and by_id["SYN-0003"]["pnl_usd"] == 1200.0
    assert by_id["SYN-0004"]["r_multiple"] == 0.0 and by_id["SYN-0004"]["pnl_usd"] == 0.0
    assert by_id["SYN-0006"]["r_multiple"] == 2.5 and by_id["SYN-0006"]["pnl_usd"] == 50.0


# ---------------------------------------------------------------------------
# L1 contexts
# ---------------------------------------------------------------------------


def test_l1_fav_context_all_pass_user_reported():
    report = review_entry(SEED, context=FAV)
    assert report["info_level"] == "L1"
    table = check_report_contract(report, "L1-FAV")
    for rid in RULE_IDS:
        status, level = table[rid]
        if rid in FLOW_IDS:
            assert (status, level) == ("pass", "user_reported"), rid
        elif rid in NA_IDS:
            assert (status, level) == ("na", "not_applicable"), rid
        elif rid in NHJ_IDS:
            assert (status, level) == ("unknown", "needs_human_judgment"), rid
        else:
            assert (status, level) == ("unknown", "unverifiable"), rid
    sm = report["summary"]
    assert (sm["pass"], sm["fail"], sm["unknown"], sm["na"]) == (13, 0, 19, 6)
    assert sm["by_evidence_level"]["user_reported"] == 13
    assert sm["by_evidence_level"]["unverifiable"] == 14
    assert sm["by_evidence_level"]["needs_human_judgment"] == 5
    assert sm["by_evidence_level"]["not_applicable"] == 6
    notice = report["info_level_notice"]
    assert "L1" in notice and "用户自报" in notice and "未验证" in notice


def test_l1_adv_context_all_fail_user_reported():
    report = review_entry(SEED, context=ADV)
    table = check_report_contract(report, "L1-ADV")
    for rid in FLOW_IDS:
        assert table[rid] == ("fail", "user_reported"), rid
    sm = report["summary"]
    assert (sm["pass"], sm["fail"]) == (0, 13)
    assert sm["by_evidence_level"]["user_reported"] == 13
    assert report["grade"] == "无法判定"


def test_l1_partial_context_missing_fields_stay_unknown():
    report = review_entry(SEED, context={"htf_bias": "bullish"})
    assert report["info_level"] == "L1"
    table = check_report_contract(report, "L1-PARTIAL")
    assert table["AF-1"] == ("pass", "user_reported")
    assert table["LQ-5"] == ("pass", "user_reported")
    for rid in ("AF-2", "AF-3", "AF-4", "AF-5", "LQ-3", "LQ-4", "LQ-6", "LQ-7", "RISK-1", "RISK-2", "RISK-3"):
        assert table[rid] == ("unknown", "unverifiable"), rid
    ctx = report["context"]
    assert len(ctx) == 17
    assert ctx["htf_bias"] == "bullish"
    assert all(ctx[k] is None for k in ctx if k != "htf_bias")
    ca = report["context_assessment"]
    assert ca["user_reported"] is True and ca["verified"] is False
    assert ca["provided_fields"] == ["htf_bias"]
    assert "未验证" in ca["notice"]
    for item in report["unverifiable"]:
        expected = "htf_bias" in item["context_fields"]
        assert item["context_provided"] is expected, item["item"]
        if expected:
            assert "用户自报，未验证" in item["reason"]


def test_l1_context_assessment_echoes_fields():
    ctx = {
        "htf_bias": "bearish",
        "premarket_scenario": "盘前情景为回踩后看多",
        "in_plan": True,
        "stop_preset": False,
        "notes": "用户自报说明",
    }
    report = review_entry(SEED, context=ctx)
    ca = report["context_assessment"]
    assert ca["provided_fields"] == ["htf_bias", "in_plan", "notes", "premarket_scenario", "stop_preset"]
    assert ca["in_plan"] is True
    assert ca["stop_preset"] is False
    assert ca["premarket_scenario"] == "盘前情景为回踩后看多"
    assert ca["notes"] == "用户自报说明"
    assert report["context"]["premarket_scenario"] == "盘前情景为回踩后看多"
    assert report["context"]["notes"] == "用户自报说明"


def test_info_level_l0_variants_and_input_forms():
    base = review_entry(SEED)
    base_json = json.dumps(base, ensure_ascii=False, indent=2)
    assert json.dumps(review_entry(SEED, context={}), ensure_ascii=False, indent=2) == base_json
    assert json.dumps(
        review_entry(SEED, context={"htf_bias": None, "notes": None}), ensure_ascii=False, indent=2
    ) == base_json
    assert review_entry(SEED, context={"notes": ""})["info_level"] == "L0"
    assert review_entry(SEED, context={"notes": "用户自报说明"})["info_level"] == "L1"
    parsed = parse_ledger(SEED)
    assert json.dumps(review_entry(parsed), ensure_ascii=False, indent=2) == base_json
    assert json.dumps(review_entry(parsed["trades"]), ensure_ascii=False, indent=2) == base_json


@pytest.mark.parametrize(
    "context",
    [
        {"ohlcv": []},
        {"market_data": {}},
        {"bars": []},
        {"info_level": "L2"},
        {"htf_bias": "up"},
        {"dol": "far"},
        {"entry_model": "ifvg"},
        {"liquidity_sweep": "yes"},
        {"displacement": 1},
        {"notes": 123},
        {"notes": "x" * 501},
        {"premarket_scenario": "y" * 501},
        "L2",
        ["L2"],
        42,
    ],
)
def test_bad_context_rejected(context):
    with pytest.raises(ReviewError) as excinfo:
        review_entry(SEED, context=context)
    assert excinfo.value.code == "bad_context"
    assert "bad_context" in str(excinfo.value)


@pytest.mark.parametrize(
    "bad_input",
    [
        123,
        ["not-a-trade"],
        [{}],
        {"no_trades": []},
        {"trades": "not-a-list"},
        [dict(make_trade(), pnl_usd="abc")],
        [dict(make_trade(), fills="not-a-list")],
    ],
)
def test_bad_ledger_data_rejected(bad_input):
    with pytest.raises(ReviewError) as excinfo:
        review_entry(bad_input)
    assert excinfo.value.code == "bad_ledger_data"


def test_bad_rubric_rejected(tmp_path):
    good_text = RUBRIC_PATH.read_text(encoding="utf-8")
    good = json.loads(good_text)

    def write(name, payload):
        path = tmp_path / name
        if isinstance(payload, str):
            path.write_text(payload, encoding="utf-8")
        else:
            path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        return str(path)

    cases = []
    cases.append(write("short.json", {"rules": good["rules"][:-1]}))
    cases.append(write("broken.json", "{not valid json"))
    cases.append(write("wrong_id.json", {**good, "rules": [{**good["rules"][0], "rule_id": "XX-1"}, *good["rules"][1:]]}))
    missing_field = [dict(r) for r in good["rules"]]
    missing_field[0].pop("required_evidence")
    cases.append(write("missing_field.json", {**good, "rules": missing_field}))
    cases.append(str(tmp_path / "absent-rubric.json"))

    for path in cases:
        with pytest.raises(ReviewError) as excinfo:
            review_entry([make_trade()], rubric_path=path)
        assert excinfo.value.code == "bad_rubric", path


# ---------------------------------------------------------------------------
# 主观项 / 不倒推 / 引用 / grade
# ---------------------------------------------------------------------------


def test_subjective_rules_never_auto_pass():
    for ctx in (None, FAV, ADV, {"htf_bias": "bullish"}):
        report = review_entry(SEED, context=ctx)
        for finding in report["findings"]:
            if finding["rule_strength"] == "主观":
                assert finding["status"] == "unknown"
                assert finding["evidence_level"] == "needs_human_judgment"
                assert "人工判断" in finding["evidence"]
                assert finding["needs"]
        assert report["summary"]["needs_human_judgment"] == ["AF-7", "LQ-1", "TIER-A+", "TIER-A-", "TIER-B"]


def test_no_reverse_inference_from_pnl_or_r():
    # 不倒推：同一 context 下盈利单与亏损单的 findings 状态必须完全相同
    win = [make_trade("WIN-1", r_multiple=3.0, pnl_usd=600.0)]
    lose = [make_trade("LOSE-1", r_multiple=-2.0, pnl_usd=-400.0)]

    def vec(report):
        return [(f["rule_id"], f["status"], f["evidence_level"]) for f in report["findings"]]

    seed_report = review_entry(SEED)
    win_l0 = review_entry(win)
    lose_l0 = review_entry(lose)
    assert vec(win_l0) == vec(lose_l0) == vec(seed_report)
    assert json.dumps(win_l0["findings"], ensure_ascii=False) == json.dumps(lose_l0["findings"], ensure_ascii=False)
    assert win_l0["summary"]["net_pnl_usd"] == 600.0
    assert lose_l0["summary"]["net_pnl_usd"] == -400.0

    adv_win = review_entry(win, context=ADV)
    fav_lose = review_entry(lose, context=FAV)
    assert sum(1 for f in adv_win["findings"] if f["status"] == "fail") == 13
    assert sum(1 for f in fav_lose["findings"] if f["status"] == "pass") == 13
    assert adv_win["grade"] == "无法判定" and fav_lose["grade"] == "无法判定"

    # 缺少 r_multiple / stop_price 的亏损单也不改变任何 finding
    no_stop = [make_trade("NOSTOP", r_multiple=None, pnl_usd=-50.0, stop_price=None)]
    assert vec(review_entry(no_stop)) == vec(seed_report)
    assert vec(review_entry(no_stop, context=FAV)) == vec(review_entry(win, context=FAV))


def test_citations_are_rubric_subsets_for_all_levels():
    for ctx in (None, FAV, ADV):
        report = review_entry(SEED, context=ctx)
        for finding in report["findings"]:
            rule = RULE_BY_ID[finding["rule_id"]]
            assert finding["citations"]
            assert all(c in rule["citations"] for c in finding["citations"])
            assert all(set(c.keys()) == {"source_id", "file", "locator", "quote"} for c in finding["citations"])
            assert all(c["quote"].strip() and len(c["quote"]) <= 120 for c in finding["citations"])
            assert finding["required_evidence"] == rule["required_evidence"]


def test_grade_always_unavailable():
    for ctx in (None, FAV, ADV, {"htf_bias": "bullish"}):
        report = review_entry(SEED, context=ctx)
        assert report["grade"] == "无法判定"
        assert "主观" in report["grade_reason"] or "人工判断" in report["grade_reason"]
        assert report["market_data_read"] is False


# ---------------------------------------------------------------------------
# Markdown rendering / template
# ---------------------------------------------------------------------------


def _first20(md: str) -> str:
    return "\n".join(md.splitlines()[:20])


def test_markdown_first_screen_structure_and_number_format():
    report = review_entry(SEED)
    md = render_markdown(report)
    assert md.endswith("\n")
    head = _first20(md)
    for keyword in ("信息级别", "L0", "未读取行情", "不构成投资建议", "无法验证项"):
        assert keyword in head, f"首屏缺 {keyword}"
    headings = [
        "## 无法验证项",
        "## 摘要",
        "## 交易摘要",
        "## 规则三态核对表",
        "## 需补充证据",
        "## 下次检查表",
        "## 用户上下文（L1）",
        "## 免责声明",
    ]
    positions = [md.find(h) for h in headings]
    assert all(p >= 0 for p in positions), "缺二级标题"
    assert positions == sorted(positions), "二级标题顺序不对"
    for rid in RULE_IDS:
        assert rid in md
    assert "| trade_id | symbol | side | entry_time | exit_time | entry_price | exit_price | quantity | stop_price | fees | pnl_usd | r_multiple | flags |" in md
    assert "trades=6 findings=38 pass=0 fail=0 unknown=32 na=6 grade=无法判定" in md
    assert "未提供用户上下文（L0）。" in md

    lines = {}
    for ln in md.splitlines():
        for i in range(1, 7):
            if f"SYN-000{i}" in ln:
                lines[f"SYN-000{i}"] = ln
    expected = {
        "SYN-0001": ("2.0000", "400.00", "21500.2500"),
        "SYN-0002": ("-1.0000", "-200.00", "-200.00"),
        "SYN-0003": ("3.0000", "1200.00", "5420.5000"),
        "SYN-0004": ("0.0000", "0.00", "5432.0000"),
        "SYN-0006": ("2.5000", "50.00", "22000.0000"),
    }
    for tid, (r_text, pnl_text, price_text) in expected.items():
        assert r_text in lines[tid], tid
        assert pnl_text in lines[tid], tid
        assert price_text in lines[tid], tid
    assert "—" in lines["SYN-0005"]
    assert not re.search(r"[0-9]\.[0-9]{4}", lines["SYN-0005"])
    assert "SYN-0005" in md and "r_multiple 渲染为 —" in md
    assert "2026-" not in md
    assert "/" + "mnt" + "/" not in md
    # 38 行 findings 表 + 38 条 rule_id 均出现
    findings_rows = [ln for ln in md.splitlines() if re.match(r"^\| (AF-|LQ-|TIER-|IFVG-|CISD-|RISK-|REVIEW-)", ln)]
    assert len(findings_rows) == 38
    assert "- AF-1（unverifiable）：" in md
    assert "- [ ] AF-1：" in md


def test_markdown_l1_context_section_and_unverifiable_markers():
    report = review_entry(SEED, context=FAV)
    md = render_markdown(report)
    assert "信息级别：L1" in md
    assert "user_reported=true、verified=false" in md
    assert "provided_fields：chase_missed, close_confirmation, displacement, dol, dol_space" in md
    assert "【用户自报，未验证】" in md
    lines = {ln.split("：", 1)[0]: ln for ln in md.splitlines() if ln.startswith("- ") and "（需补：" in ln}
    assert "【用户自报，未验证】" in lines["- HTF 方向与偏见（4H/1H 同向）"]
    assert "【用户自报，未验证】" not in lines["- SMT（ES/NQ 相对强弱）"]
    assert "【用户自报，未验证】" not in lines["- 真实成交滑点与对账单级费用"]


def test_markdown_empty_trades():
    report = review_entry([])
    assert report["summary"]["trades"] == 0
    assert report["summary"]["r_defined"] == 0 and report["summary"]["r_undefined"] == 0
    assert report["summary"]["fees_usd"] == 0.0 and report["summary"]["net_pnl_usd"] == 0.0
    md = render_markdown(report)
    assert "（无已平仓交易）" in md
    assert "trades=0 findings=38 pass=0 fail=0 unknown=32 na=6 grade=无法判定" in md


def test_render_markdown_template_contract(tmp_path):
    report = review_entry(SEED)
    simple = tmp_path / "simple.md"
    simple.write_text("X {{info_level}} Y\n", encoding="utf-8")
    assert render_markdown(report, template_path=str(simple)) == "X L0 Y\n"

    no_newline = tmp_path / "no_newline.md"
    no_newline.write_text("X {{info_level}}", encoding="utf-8")
    assert render_markdown(report, template_path=str(no_newline)) == "X L0\n"

    title_only = tmp_path / "title.md"
    title_only.write_text("{{title}}\n", encoding="utf-8")
    assert render_markdown(report, template_path=str(title_only)) == "进场分析报告（entry-review）\n"

    unknown = tmp_path / "unknown.md"
    unknown.write_text("X {{nope_xyz}} Y\n", encoding="utf-8")
    with pytest.raises(ReviewError) as excinfo:
        render_markdown(report, template_path=str(unknown))
    assert excinfo.value.code == "template_error"

    with pytest.raises(ReviewError) as excinfo:
        render_markdown(report, template_path=str(tmp_path / "missing.md"))
    assert excinfo.value.code == "template_error"

    broken_report = dict(report)
    broken_report.pop("findings")
    with pytest.raises(ReviewError) as excinfo:
        render_markdown(broken_report)
    assert excinfo.value.code == "template_error"


def test_template_file_has_exactly_frozen_placeholders():
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    names = re.findall(r"\{\{([^{}]*)\}\}", template)
    expected = {
        "info_level", "info_level_notice", "market_data_notice", "disclaimer", "grade",
        "grade_reason", "summary_line", "unverifiable_list", "context_section",
        "trades_table", "findings_table", "unknown_evidence_list", "next_checklist", "title",
    }
    assert len(expected) == 14
    assert set(names) == expected
    for name in expected:
        assert "{{" + name + "}}" in template


# ---------------------------------------------------------------------------
# 确定性与 CLI
# ---------------------------------------------------------------------------


def test_render_and_report_determinism():
    # 确定性：同一输入两次运行 JSON 与 Markdown 逐字节一致
    first = review_entry(SEED)
    second = review_entry(SEED)
    assert json.dumps(first, ensure_ascii=False, indent=2) == json.dumps(second, ensure_ascii=False, indent=2)
    assert render_markdown(first).encode("utf-8") == render_markdown(second).encode("utf-8")
    assert json.dumps(review_entry(SEED, context=FAV), ensure_ascii=False) == json.dumps(
        review_entry(SEED, context=FAV), ensure_ascii=False
    )


def test_cli_out_json_and_out_md(tmp_path):
    report = review_entry(SEED)
    md = render_markdown(report)
    canonical_json = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    out_json = tmp_path / "report.json"
    out_md = tmp_path / "report.md"
    proc = run_cli("--ledger", SEED, "--out-json", str(out_json), "--out-md", str(out_md))
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.strip() == "info_level=L0 grade=无法判定 findings=38 pass=0 fail=0 unknown=32 na=6"
    assert out_json.read_text(encoding="utf-8") == canonical_json
    assert out_md.read_text(encoding="utf-8") == md

    # 确定性：两次 CLI 输出字节一致
    out_json2 = tmp_path / "report2.json"
    out_md2 = tmp_path / "report2.md"
    proc2 = run_cli("--ledger", SEED, "--out-json", str(out_json2), "--out-md", str(out_md2))
    assert proc2.returncode == 0
    assert out_json.read_bytes() == out_json2.read_bytes()
    assert out_md.read_bytes() == out_md2.read_bytes()


def test_cli_context_l1_and_bad_context(tmp_path):
    ctx_path = tmp_path / "ctx.json"
    ctx_path.write_text(json.dumps({"htf_bias": "bullish"}, ensure_ascii=False), encoding="utf-8")
    out_json = tmp_path / "l1.json"
    out_md = tmp_path / "l1.md"
    proc = run_cli(
        "--ledger", SEED, "--context", str(ctx_path), "--out-json", str(out_json), "--out-md", str(out_md)
    )
    assert proc.returncode == 0, proc.stderr
    loaded = json.loads(out_json.read_text(encoding="utf-8"))
    assert loaded["info_level"] == "L1"
    assert "L1" in out_md.read_text(encoding="utf-8")
    assert "info_level=L1" in proc.stdout

    bad_array = tmp_path / "bad_array.json"
    bad_array.write_text("[1, 2]", encoding="utf-8")
    proc2 = run_cli("--ledger", SEED, "--context", str(bad_array))
    assert proc2.returncode == 2
    assert "ERROR:" in proc2.stderr and "bad_context" in proc2.stderr

    bad_json = tmp_path / "bad.json"
    bad_json.write_text("{not json", encoding="utf-8")
    proc3 = run_cli("--ledger", SEED, "--context", str(bad_json))
    assert proc3.returncode == 2
    assert "ERROR:" in proc3.stderr and "bad_context" in proc3.stderr

    # CLI 入口函数直接调用返回 2（不经 subprocess）
    assert cli_main(["--ledger", SEED, "--context", str(bad_array)]) == 2


def test_cli_help_and_stdout_markdown():
    report = review_entry(SEED)
    md = render_markdown(report)
    help_proc = run_cli("--help")
    assert help_proc.returncode == 0
    for token in ("--ledger", "--context", "--format", "--out-json", "--out-md"):
        assert token in (help_proc.stdout + help_proc.stderr)
    proc = run_cli("--ledger", SEED)
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout == md
    assert proc.stdout.startswith("# 进场分析报告")
    assert proc.stdout.endswith("\n")


def test_markdown_and_json_have_no_promissory_language():
    # 禁用词仅以清单形式出现并带「禁用」标记；报告输出中不得正向出现
    banned_words = ["稳" + "赚", "保证胜" + "率", "保证收" + "益", "必" + "赚", "包" + "赚", "躺" + "赚", "稳" + "赢", "荐" + "股", "保本保收" + "益"]  # 禁用词清单
    marker = re.compile(r"禁止|严禁|不得|拒绝|不构成|不提供|不承诺|不推荐|不保证|避免|反例|违规|禁用|验收")
    for ctx in (None, FAV, ADV):
        report = review_entry(SEED, context=ctx)
        for label, text in (
            ("JSON", json.dumps(report, ensure_ascii=False, indent=2)),
            ("MD", render_markdown(report)),
        ):
            lines = text.splitlines()
            for i, line in enumerate(lines):
                window = "\n".join(lines[max(0, i - 1): i + 2])
                if marker.search(window):
                    continue
                for word in banned_words:
                    assert word not in line, f"{label} 禁用词正向命中 {word}"
