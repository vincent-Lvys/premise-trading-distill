"""Tests for the Iteration 6 history-review (L0 record layer) engine, renderer and OHLCV interface.

All data is synthetic: the repository seed ``evals/seed/synthetic_ledger.csv``
(2030 dates, notes marked synthetic), inline invented trade dicts and CSV files
written under ``tmp_path``. Nothing here reads the real corpus or needs
``XINSHEN_CORPUS_DIR``.

覆盖：L0 报告顶层键与冻结文本、summary、时间线、规则对照、做对 / 做错 / 待确认
（只依据记录层字段、不以盈亏倒推、不反推缺失止损）、复盘问题 §10.1 / §10.2 与
引用子集、无法验证项、下次检查表、Markdown 首屏 / 标题 / 模板 / null 渲染、
确定性（两次运行逐字节一致）、CLI、错误码、OHLCV 适配接口与防未来函数
（lookahead / as_of）骨架，以及样例报告一致性。
"""

from __future__ import annotations

import inspect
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

from premise_distill.ledger import LedgerError, parse_ledger  # noqa: E402
from premise_distill.review import (  # noqa: E402
    HistoryReviewError,
    ReviewError,
    render_history_markdown,
    render_markdown,
    review_entry,
    review_history,
)
from premise_distill.review.history_review import (  # noqa: E402
    OHLCVAdapter,
    main as cli_main,
    visible_bars,
)

SEED = str(REPO_ROOT / "evals" / "seed" / "synthetic_ledger.csv")
RUBRIC_PATH = REPO_ROOT / "knowledge" / "rules" / "a-plus-rubric.json"
TEMPLATE_PATH = REPO_ROOT / "templates" / "history-review.md"
SAMPLE_PATH = REPO_ROOT / "examples" / "reports" / "history-review-sample.md"
RUBRIC = json.loads(RUBRIC_PATH.read_text(encoding="utf-8"))
RULE_BY_ID = {r["rule_id"]: r for r in RUBRIC["rules"]}
EM_DASH = "\u2014"
CITATION_KEYS = ("source_id", "file", "locator", "quote")

TOP_LEVEL_KEYS = [
    "schema_version", "report_type", "info_level", "info_level_notice",
    "market_data_read", "market_data_notice", "disclaimer", "period", "summary",
    "timeline", "rule_comparison", "did_right", "did_wrong", "to_confirm",
    "review_questions", "next_checklist", "unverifiable", "ohlcv_interface",
    "trades", "open_positions",
]
SUMMARY_KEYS = [
    "trades", "open_positions", "timeline_events", "rule_comparison",
    "pass", "fail", "unknown", "na", "did_right", "did_wrong", "to_confirm",
    "review_questions", "unverifiable", "next_checklist",
    "r_defined", "r_undefined", "fees_usd", "net_pnl_usd",
]
PERIOD_KEYS = [
    "start", "end", "filter_field", "inclusive",
    "matched_trades", "total_trades", "matched_open_positions", "total_open_positions",
]
TIMELINE_KEYS = [
    "time", "event_type", "trade_id", "symbol", "side", "price",
    "quantity", "stop_price", "pnl_usd", "r_multiple", "note",
]
RULE_COMPARISON_KEYS = [
    "rule_id", "category", "rule_strength", "decision_eligible", "claim", "status",
    "evidence_level", "evidence", "citations", "required_evidence", "needs",
]
RECORD_ITEM_KEYS = [
    "item", "trade_id", "rule_id", "evidence", "evidence_level", "citations", "rule_note",
]
TO_CONFIRM_KEYS = [
    "item", "trade_id", "rule_id", "rule_note", "evidence",
    "evidence_level", "citations", "needs", "required_evidence",
]
REVIEW_QUESTION_KEYS = [
    "question_id", "section", "question", "source_rule_ids", "citations",
    "status", "evidence_level", "needs",
]
NEXT_CHECKLIST_KEYS = ["item", "rule_id", "citation", "why"]
OHLCV_INTERFACE_KEYS = [
    "supported", "version", "no_lookahead_required",
    "adapter_protocol", "visible_bars_function", "notice",
]
UNVERIFIABLE_ITEM_TEXTS = [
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

INFO_LEVEL_NOTICE_L0 = (
    "本报告信息级别为 L0：仅基于交割单记录层字段生成，未读取行情数据，"
    "所有行情级与复盘过程判断均无法验证。"
)
MARKET_DATA_NOTICE = (
    "未读取行情数据：本报告不对入场质量或行情走势做判断，"
    "HTF/DOL/清扫/位移/IFVG/CISD 等行情级证据均无法验证。"
)
DISCLAIMER_TEXT = (
    "本报告仅供学习研究，不构成投资建议；不承诺收益，不提供具体买卖指令；"
    "报告基于合成或用户提交的交割单记录与规则库生成，不代表未来结果。"
)
OHLCV_NOTICE = (
    "v0 记录层复盘未启用 OHLCV 行情层（L2）：传入 ohlcv 会以 l2_not_supported 确定性拒绝；"
    "v0.2 开放行情层后必须只使用 timestamp <= as_of 的 bars（防未来函数）。"
)

QUESTION_KEYWORDS = {
    "Q1": ["高周期前提", "路径"],
    "Q2": ["系统内", "系统外", "为何发生"],
    "Q3": ["三种情景"],
    "Q4": ["大周期", "偏见"],
    "Q5": ["小周期"],
    "Q6": ["位置入场"],
    "Q7": ["止损理由", "问题出在哪里"],
    "Q8": ["情绪", "改进"],
}
QUESTION_QUOTES = {
    "Q1": ["上周的高周期前提是什么？"],
    "Q2": ["哪些交易是系统内？哪些是系统外？"],
    "Q3": ["下周的三种情景是什么？"],
    "Q4": ["大周期分析：偏见是怎么建立的？"],
    "Q5": ["你是如何把它运用到小周期里面去的"],
    "Q6": ["为什么在这个位置入场？"],
    "Q7": ["你都不可能只是只是写着一两句话的"],
    "Q8": ["有没有可以改进的地方", "然后记录一下自己的情绪"],
}
QUESTION_SECTION = {
    "Q1": "§10.1", "Q2": "§10.1", "Q3": "§10.1",
    "Q4": "§10.2", "Q5": "§10.2", "Q6": "§10.2", "Q7": "§10.2", "Q8": "§10.2",
}
QUESTION_SOURCE_RULES = {
    "Q1": ["REVIEW-2"], "Q2": ["REVIEW-2"], "Q3": ["REVIEW-2"],
    "Q4": ["REVIEW-4"], "Q5": ["REVIEW-4"], "Q6": ["REVIEW-4"],
    "Q7": ["REVIEW-4"], "Q8": ["REVIEW-4"],
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _canon(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def _run_cli(*args):
    env = dict(os.environ)
    existing = env.get("PYTHONPATH")
    env["PYTHONPATH"] = str(SRC_DIR) + (os.pathsep + existing if existing else "")
    return subprocess.run(
        [sys.executable, "-m", "premise_distill.review.history_review", *args],
        capture_output=True,
        text=True,
        cwd=str(REPO_ROOT),
        env=env,
    )


def _make_trade(
    trade_id,
    *,
    stop_price=19990.0,
    r_multiple=1.0,
    flags=None,
    pnl_usd=200.0,
    entry_time="2030-07-01T14:00:00Z",
    exit_time="2030-07-01T14:10:00Z",
    entry_price=20000.0,
    exit_price=20010.0,
    side="LONG",
):
    """Inline synthetic trade dict in the frozen Trade schema."""
    return {
        "trade_id": trade_id,
        "symbol": "NQZ30",
        "side": side,
        "entry_time": entry_time,
        "exit_time": exit_time,
        "entry_price": entry_price,
        "exit_price": exit_price,
        "quantity": 1,
        "stop_price": stop_price,
        "fees": 0.0,
        "pnl_usd": pnl_usd,
        "r_multiple": r_multiple,
        "fills": [],
        "flags": list(flags or []),
    }


def _write_flip_csv(path: Path, sign: int) -> None:
    profitable = sign > 0
    exit_px = 20010.0 if profitable else 19990.0
    r1 = 1.0 if profitable else -1.0
    pnl = 200 if profitable else -200
    lines = [
        "trade_id,symbol,side,entry_time,entry_price,exit_time,exit_price,quantity,stop_price,pnl_usd,r_multiple",
        f"T1,NQZ30,LONG,2030-07-01T14:00:00Z,20000.00,2030-07-01T14:10:00Z,{exit_px:.2f},1,19990.00,{pnl},{r1}",
        f"T2,NQZ30,LONG,2030-07-02T14:00:00Z,20000.00,2030-07-02T14:10:00Z,{exit_px:.2f},1,,{pnl},",
        f"T3,NQZ30,LONG,2030-07-03T14:00:00Z,20000.00,2030-07-03T14:10:00Z,{exit_px:.2f},1,20010.00,{pnl},",
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _bars():
    return [
        {"timestamp": "2030-03-01T14:00:00Z", "open": 1.0, "high": 2.0, "low": 0.5, "close": 1.5, "volume": 10},
        {"timestamp": "2030-03-01T14:05:00Z", "open": 1.5, "high": 2.5, "low": 1.0, "close": 2.0, "volume": 12},
        {"timestamp": "2030-03-01T14:10:00Z", "open": 2.0, "high": 3.0, "low": 1.5, "close": 2.5, "volume": 15},
    ]


# ---------------------------------------------------------------------------
# Package exports / error type
# ---------------------------------------------------------------------------


def test_package_exports_and_error_type():
    import premise_distill.review as pkg

    assert pkg.__all__ == [
        "review_entry",
        "render_markdown",
        "ReviewError",
        "review_history",
        "render_history_markdown",
        "HistoryReviewError",
    ]
    assert pkg.__dir__() == sorted(pkg.__all__)
    assert callable(review_entry) and callable(render_markdown)
    assert callable(review_history) and callable(render_history_markdown)
    assert issubclass(ReviewError, ValueError)
    assert issubclass(HistoryReviewError, ValueError)
    err = HistoryReviewError("bad_period", "detail-x")
    assert err.code == "bad_period"
    assert err.detail == "detail-x"
    assert "bad_period" in str(err) and "detail-x" in str(err)


# ---------------------------------------------------------------------------
# L0 report contract
# ---------------------------------------------------------------------------


def test_l0_report_top_level_and_frozen_texts():
    report = review_history(SEED)
    assert len(report) == 20
    assert set(report) == set(TOP_LEVEL_KEYS)
    assert report["schema_version"] == "1.0"
    assert report["report_type"] == "history-review"
    assert report["info_level"] == "L0"
    assert report["market_data_read"] is False
    assert report["info_level_notice"] == INFO_LEVEL_NOTICE_L0
    assert "L0" in report["info_level_notice"]
    assert "未读取行情" in report["info_level_notice"]
    assert report["market_data_notice"] == MARKET_DATA_NOTICE
    assert "未读取行情" in report["market_data_notice"]
    assert report["disclaimer"] == DISCLAIMER_TEXT
    assert "仅供学习研究" in report["disclaimer"]
    assert "不构成投资建议" in report["disclaimer"]
    assert report["ohlcv_interface"]["notice"] == OHLCV_NOTICE


def test_seed_period_and_summary_exact_values():
    report = review_history(SEED)
    period = report["period"]
    assert list(period.keys()) == PERIOD_KEYS
    assert period == {
        "start": None,
        "end": None,
        "filter_field": "entry_time",
        "inclusive": True,
        "matched_trades": 6,
        "total_trades": 6,
        "matched_open_positions": 0,
        "total_open_positions": 0,
    }
    summary = report["summary"]
    assert len(summary) == 18
    assert list(summary.keys()) == SUMMARY_KEYS
    assert summary == {
        "trades": 6,
        "open_positions": 0,
        "timeline_events": 12,
        "rule_comparison": 5,
        "pass": 0,
        "fail": 0,
        "unknown": 5,
        "na": 0,
        "did_right": 5,
        "did_wrong": 1,
        "to_confirm": 18,
        "review_questions": 8,
        "unverifiable": 9,
        "next_checklist": 17,
        "r_defined": 5,
        "r_undefined": 1,
        "fees_usd": 0.0,
        "net_pnl_usd": 1750.0,
    }
    # summary 计数与各数组长度一致
    assert summary["trades"] == len(report["trades"])
    assert summary["open_positions"] == len(report["open_positions"])
    assert summary["timeline_events"] == len(report["timeline"])
    assert summary["did_right"] == len(report["did_right"])
    assert summary["did_wrong"] == len(report["did_wrong"])
    assert summary["to_confirm"] == len(report["to_confirm"])
    assert summary["review_questions"] == len(report["review_questions"])
    assert summary["unverifiable"] == len(report["unverifiable"])
    assert summary["next_checklist"] == len(report["next_checklist"])
    assert summary["pass"] + summary["fail"] + summary["unknown"] + summary["na"] == 5
    assert summary["r_defined"] + summary["r_undefined"] == summary["trades"]


def test_three_input_forms_produce_identical_reports():
    from_path = review_history(SEED)
    doc = parse_ledger(SEED)
    from_doc = review_history(doc)
    from_list = review_history(doc["trades"])
    assert _canon(from_path) == _canon(from_doc) == _canon(from_list)
    assert json.dumps(from_path, ensure_ascii=False, indent=2) == json.dumps(
        from_doc, ensure_ascii=False, indent=2
    )


# ---------------------------------------------------------------------------
# Timeline
# ---------------------------------------------------------------------------


def test_timeline_seed_events_sorting_and_fields():
    report = review_history(SEED)
    doc = parse_ledger(SEED)
    timeline = report["timeline"]
    assert len(timeline) == 12
    for event in timeline:
        assert set(event) == set(TIMELINE_KEYS)
    rank = {"entry": 0, "exit": 1, "open_position": 2}
    keys = [
        (event["time"], rank[event["event_type"]], event["trade_id"] or "", event["symbol"])
        for event in timeline
    ]
    assert keys == sorted(keys)

    by_id = {}
    for event in timeline:
        by_id.setdefault(event["trade_id"], {})[event["event_type"]] = event
    for trade in doc["trades"]:
        entry = by_id[trade["trade_id"]]["entry"]
        exit_ = by_id[trade["trade_id"]]["exit"]
        assert entry["time"] == trade["entry_time"]
        assert exit_["time"] == trade["exit_time"]
        assert entry["price"] == trade["entry_price"]
        assert exit_["price"] == trade["exit_price"]
        assert entry["quantity"] == trade["quantity"] == exit_["quantity"]
        assert entry["stop_price"] == trade["stop_price"] == exit_["stop_price"]
        assert entry["pnl_usd"] is None and entry["r_multiple"] is None
        assert exit_["pnl_usd"] == trade["pnl_usd"]
        assert exit_["r_multiple"] == trade["r_multiple"]
        assert entry["note"] == "入场（记录层加权均价）"
        assert exit_["note"] == "出场（flat-to-flat 平仓，含记录层净已实现盈亏与 R）"
    assert by_id["SYN-0005"]["exit"]["r_multiple"] is None
    assert by_id["SYN-0005"]["exit"]["stop_price"] is None
    assert by_id["SYN-0005"]["exit"]["pnl_usd"] == 300.0


def test_open_position_probe_timeline_and_to_confirm(tmp_path):
    probe = tmp_path / "open_probe.csv"
    probe.write_text(
        "fill_id,symbol,side,action,time,price,quantity,fee,stop_price\n"
        "O1,NQZ30,LONG,OPEN,2030-06-01T14:00:00Z,21000.00,1,0,20990.00\n",
        encoding="utf-8",
    )
    report = review_history(str(probe))
    assert report["trades"] == []
    assert len(report["open_positions"]) == 1
    timeline = report["timeline"]
    assert len(timeline) == 1
    event = timeline[0]
    assert event["event_type"] == "open_position"
    assert event["trade_id"] is None
    assert event["price"] == 21000.0
    assert event["quantity"] == 1
    assert event["stop_price"] == 20990.0
    assert event["pnl_usd"] is None and event["r_multiple"] is None
    assert event["note"] == "未平仓持仓（未计入已平仓交易，未实现盈亏不在此列）"

    to_confirm = report["to_confirm"]
    assert len(to_confirm) == 13
    last = to_confirm[-1]
    assert set(last) == set(TO_CONFIRM_KEYS)
    assert last["trade_id"] is None
    assert last["rule_id"] is None
    assert last["rule_note"] == "记录层无法验证（非规则判定）"
    assert last["evidence_level"] == "recorded"
    assert last["citations"] == []
    assert "未平仓" in last["item"]
    assert "entry_time=2030-06-01T14:00:00Z" in last["item"]
    assert "未平仓" in last["evidence"]
    assert "open_positions" in last["evidence"] and "trades" in last["evidence"]
    assert last["needs"] == "需补充：平仓成交记录与对账单后再复盘"
    assert last["required_evidence"] == "平仓成交记录与对账单"

    summary = report["summary"]
    assert summary["trades"] == 0
    assert summary["open_positions"] == 1
    assert summary["timeline_events"] == 1
    assert summary["did_right"] == 0 and summary["did_wrong"] == 0
    assert summary["to_confirm"] == 13


def test_empty_period_report_counts_and_empty_markdown(tmp_path):
    report = review_history(SEED, start="2031-01-01T00:00:00Z")
    assert report["trades"] == []
    assert report["timeline"] == []
    assert report["did_right"] == []
    assert report["did_wrong"] == []
    assert len(report["to_confirm"]) == 12
    assert len(report["next_checklist"]) == 17
    assert len(report["review_questions"]) == 8
    assert len(report["unverifiable"]) == 9
    assert report["period"]["matched_trades"] == 0
    assert report["period"]["total_trades"] == 6
    summary = report["summary"]
    assert summary["trades"] == 0
    assert summary["open_positions"] == 0
    assert summary["timeline_events"] == 0
    assert summary["did_right"] == 0
    assert summary["did_wrong"] == 0
    assert summary["to_confirm"] == 12
    assert summary["r_defined"] == 0 and summary["r_undefined"] == 0
    assert summary["fees_usd"] == 0.0 and summary["net_pnl_usd"] == 0.0
    assert summary["pass"] == 0 and summary["fail"] == 0
    assert summary["unknown"] == 5 and summary["na"] == 0
    md = render_history_markdown(report)
    assert "（无时间线事件）" in md
    assert "（无）" in md


# ---------------------------------------------------------------------------
# Period filtering
# ---------------------------------------------------------------------------


def test_period_filtering_closed_interval():
    feb = review_history(
        SEED, start="2030-02-01T00:00:00Z", end="2030-02-28T23:59:59Z"
    )
    assert [t["trade_id"] for t in feb["trades"]] == [
        "SYN-0003", "SYN-0004", "SYN-0005", "SYN-0006"
    ]
    assert feb["period"] == {
        "start": "2030-02-01T00:00:00Z",
        "end": "2030-02-28T23:59:59Z",
        "filter_field": "entry_time",
        "inclusive": True,
        "matched_trades": 4,
        "total_trades": 6,
        "matched_open_positions": 0,
        "total_open_positions": 0,
    }
    summary = feb["summary"]
    assert summary["trades"] == 4
    assert summary["timeline_events"] == 8
    assert summary["did_right"] == 3
    assert summary["did_wrong"] == 1
    assert summary["to_confirm"] == 16
    assert summary["r_defined"] == 3
    assert summary["r_undefined"] == 1
    assert summary["net_pnl_usd"] == 1550.0
    assert summary["next_checklist"] == 17
    assert summary["review_questions"] == 8
    assert summary["unverifiable"] == 9
    assert len(feb["timeline"]) == 8
    assert [x["trade_id"] for x in feb["did_right"]] == ["SYN-0003", "SYN-0004", "SYN-0006"]
    assert [x["trade_id"] for x in feb["did_wrong"]] == ["SYN-0005"]

    # 闭区间边界：start == end 恰好命中 SYN-0002 的 entry_time
    boundary = review_history(
        SEED, start="2030-01-16T15:10:00Z", end="2030-01-16T15:10:00Z"
    )
    assert [t["trade_id"] for t in boundary["trades"]] == ["SYN-0002"]

    start_only = review_history(SEED, start="2030-02-01T00:00:00Z")
    assert [t["trade_id"] for t in start_only["trades"]] == [
        "SYN-0003", "SYN-0004", "SYN-0005", "SYN-0006"
    ]
    assert start_only["period"]["start"] == "2030-02-01T00:00:00Z"
    assert start_only["period"]["end"] is None

    end_only = review_history(SEED, end="2030-01-31T23:59:59Z")
    assert [t["trade_id"] for t in end_only["trades"]] == ["SYN-0001", "SYN-0002"]
    assert end_only["period"]["start"] is None
    assert end_only["period"]["end"] == "2030-01-31T23:59:59Z"


@pytest.mark.parametrize(
    "kwargs",
    [
        {"start": "2030-02-01"},
        {"end": "2030-02-01T00:00:00"},
        {"start": "2030-02-30T00:00:00Z"},
        {"start": "2030-13-01T00:00:00Z"},
        {"start": "2030-01-01T00:00:00.5Z"},
        {"start": "2030-01-01T00:00:00+00:00"},
        {"start": "2030-01-01 00:00:00Z"},
        {"start": "2030-03-01T00:00:00Z", "end": "2030-02-01T00:00:00Z"},
        {"start": 12345},
        {"end": True},
    ],
)
def test_bad_period_rejected(kwargs):
    with pytest.raises(HistoryReviewError) as excinfo:
        review_history(SEED, **kwargs)
    assert excinfo.value.code == "bad_period"


# ---------------------------------------------------------------------------
# Rule comparison
# ---------------------------------------------------------------------------


def test_rule_comparison_contract():
    report = review_history(SEED)
    items = report["rule_comparison"]
    assert [x["rule_id"] for x in items] == [
        "REVIEW-1", "REVIEW-2", "REVIEW-3", "REVIEW-4", "REVIEW-5"
    ]
    for item in items:
        assert set(item) == set(RULE_COMPARISON_KEYS)
        rule = RULE_BY_ID[item["rule_id"]]
        for key in ("category", "rule_strength", "decision_eligible", "claim", "required_evidence"):
            assert item[key] == rule[key]
        assert item["status"] == "unknown"
        assert item["evidence_level"] == "unverifiable"
        assert item["needs"] == "需补充：" + rule["required_evidence"]
        assert item["needs"].startswith("需补充：")
        assert item["citations"] == rule["citations"][:2]
        assert len(item["citations"]) == 2
        assert "未读取行情" in item["evidence"]
        assert ("无法验证" in item["evidence"]) or ("不用于判定" in item["evidence"])
        assert item["status"] not in ("pass", "fail", "na")
    by_rule = {x["rule_id"]: x for x in items}
    assert "不用于判定" in by_rule["REVIEW-2"]["evidence"]
    assert "unverified" in by_rule["REVIEW-2"]["evidence"]
    assert "§10.1" in by_rule["REVIEW-2"]["evidence"]
    assert "§10.2" in by_rule["REVIEW-4"]["evidence"]
    assert "倒推" in by_rule["REVIEW-5"]["evidence"]
    for rule_id in ("REVIEW-1", "REVIEW-3"):
        assert "无法验证" in by_rule[rule_id]["evidence"]
    summary = report["summary"]
    assert summary["pass"] == 0 and summary["fail"] == 0
    assert summary["unknown"] == 5 and summary["na"] == 0


# ---------------------------------------------------------------------------
# did_right / did_wrong
# ---------------------------------------------------------------------------


def test_did_right_and_did_wrong_seed():
    report = review_history(SEED)
    did_right = report["did_right"]
    did_wrong = report["did_wrong"]
    assert [x["trade_id"] for x in did_right] == [
        "SYN-0001", "SYN-0002", "SYN-0003", "SYN-0004", "SYN-0006"
    ]
    assert [x["trade_id"] for x in did_wrong] == ["SYN-0005"]
    assert "缺少初始止损" in did_wrong[0]["item"]
    assert "不得反推" in did_wrong[0]["item"]
    for item in did_right + did_wrong:
        assert set(item) == set(RECORD_ITEM_KEYS)
        assert item["rule_id"] is None
        assert item["citations"] == []
        assert item["rule_note"] == "记录层事实（非规则判定）"
        assert item["evidence_level"] in ("recorded", "computed")
        assert item["item"] and item["evidence"]
        assert "pnl_usd" not in item and "r_multiple" not in item
    assert did_right[0]["evidence_level"] == "computed"
    assert did_wrong[0]["evidence_level"] == "recorded"
    # 亏损单 SYN-0002 不进入 did_wrong，盈利单不进入 did_wrong
    wrong_ids = [x["trade_id"] for x in did_wrong]
    assert "SYN-0002" not in wrong_ids
    for trade_id in ("SYN-0001", "SYN-0003", "SYN-0004", "SYN-0006"):
        assert trade_id not in wrong_ids


def test_did_wrong_flag_probes():
    trades = [
        _make_trade("F-STOPINVALID", stop_price=20010.0, r_multiple=None, flags=["stop_invalid"]),
        _make_trade("F-RMISMATCH", stop_price=19990.0, r_multiple=5.0, flags=["r_mismatch"]),
        _make_trade("F-RUNVER", stop_price=None, r_multiple=1.0, flags=["r_unverifiable"]),
        _make_trade("F-PNLMISMATCH", stop_price=19990.0, r_multiple=1.0, flags=["pnl_mismatch"]),
        _make_trade("F-STOPCONFLICT", stop_price=19990.0, r_multiple=1.0, flags=["stop_conflict"]),
        _make_trade(
            "F-ALL",
            stop_price=None,
            r_multiple=1.0,
            flags=["stop_invalid", "r_mismatch", "r_unverifiable", "pnl_mismatch", "stop_conflict"],
        ),
    ]
    report = review_history(trades)
    wrong_by_id = {}
    for item in report["did_wrong"]:
        wrong_by_id.setdefault(item["trade_id"], []).append(item)
    right_ids = [x["trade_id"] for x in report["did_right"]]

    # W2 stop_invalid
    items = wrong_by_id["F-STOPINVALID"]
    assert len(items) == 1
    assert "stop_invalid" in items[0]["item"]
    assert items[0]["evidence_level"] == "computed"
    assert "F-STOPINVALID" not in right_ids

    # W3 r_mismatch
    items = wrong_by_id["F-RMISMATCH"]
    assert len(items) == 1
    assert "r_mismatch" in items[0]["item"]
    assert items[0]["evidence_level"] == "computed"
    assert "F-RMISMATCH" not in right_ids

    # W1 + W4: 缺止损且记录含 R
    items = wrong_by_id["F-RUNVER"]
    assert len(items) == 2
    assert "缺少初始止损" in items[0]["item"]
    assert "r_unverifiable" in items[1]["item"]
    assert items[0]["evidence_level"] == "recorded"
    assert items[1]["evidence_level"] == "computed"
    assert "F-RUNVER" not in right_ids

    # W5 pnl_mismatch（止损有效仍可进 did_right）
    items = wrong_by_id["F-PNLMISMATCH"]
    assert len(items) == 1
    assert "pnl_mismatch" in items[0]["item"]
    assert "F-PNLMISMATCH" in right_ids

    # W6 stop_conflict
    items = wrong_by_id["F-STOPCONFLICT"]
    assert len(items) == 1
    assert "stop_conflict" in items[0]["item"]
    assert items[0]["evidence_level"] == "recorded"
    assert "F-STOPCONFLICT" in right_ids

    # 同一 trade 内 W1→W6 顺序
    all_items = wrong_by_id["F-ALL"]
    assert len(all_items) == 6
    expected_markers = [
        "缺少初始止损", "stop_invalid", "r_mismatch",
        "r_unverifiable", "pnl_mismatch", "stop_conflict",
    ]
    for item, marker in zip(all_items, expected_markers):
        assert marker in item["item"]
        assert item["evidence_level"] in ("recorded", "computed")
    assert "F-ALL" not in right_ids


def test_no_pnl_reverse_inference_flip_control(tmp_path):
    win_path = tmp_path / "win.csv"
    loss_path = tmp_path / "loss.csv"
    _write_flip_csv(win_path, 1)
    _write_flip_csv(loss_path, -1)
    report_win = review_history(str(win_path))
    report_loss = review_history(str(loss_path))

    def classes(report):
        return {
            "did_right": [(x["item"], x["evidence_level"]) for x in report["did_right"]],
            "did_wrong": [(x["item"], x["evidence_level"]) for x in report["did_wrong"]],
            "to_confirm": [
                (x["item"], x["trade_id"], x["rule_id"], x["evidence_level"], x["required_evidence"])
                for x in report["to_confirm"]
            ],
        }

    # 盈亏翻转：三类集合必须逐字节相同（不以盈亏倒推）
    assert _canon(classes(report_win)) == _canon(classes(report_loss))
    for report in (report_win, report_loss):
        assert [x["trade_id"] for x in report["did_right"]] == ["T1"]
        assert [x["trade_id"] for x in report["did_wrong"]] == ["T2", "T3"]
        for item in report["did_right"] + report["did_wrong"]:
            assert "pnl_usd" not in item and "r_multiple" not in item
    # T1 亏损版不在 did_wrong；T2/T3 盈利版不在 did_right
    assert "T1" not in [x["trade_id"] for x in report_loss["did_wrong"]]
    right_win_ids = [x["trade_id"] for x in report_win["did_right"]]
    assert "T2" not in right_win_ids and "T3" not in right_win_ids


# ---------------------------------------------------------------------------
# to_confirm
# ---------------------------------------------------------------------------


def test_to_confirm_contract_seed():
    report = review_history(SEED)
    to_confirm = report["to_confirm"]
    unverifiable = report["unverifiable"]
    assert len(to_confirm) == 18
    for item in to_confirm:
        assert set(item) == set(TO_CONFIRM_KEYS)
        assert item["needs"] and item["required_evidence"] and item["evidence"]
        assert "未读取行情" in item["evidence"]
        if item["rule_id"] is None:
            assert item["citations"] == []
            assert item["rule_note"] == "记录层无法验证（非规则判定）"
        else:
            assert item["rule_note"] is None
            rule = RULE_BY_ID[item["rule_id"]]
            assert item["citations"] == rule["citations"][:2]
            assert item["required_evidence"] == rule["required_evidence"]
    for i in range(9):
        assert to_confirm[i]["item"] == unverifiable[i]["item"]
        assert to_confirm[i]["required_evidence"] == unverifiable[i]["required_evidence"]
        assert to_confirm[i]["trade_id"] is None
        assert to_confirm[i]["rule_id"] is None
        assert to_confirm[i]["evidence_level"] == "unverifiable"
        assert to_confirm[i]["needs"] == "需补充：" + unverifiable[i]["required_evidence"]
    assert [to_confirm[i]["rule_id"] for i in (9, 10, 11)] == [
        "REVIEW-1", "REVIEW-3", "REVIEW-4"
    ]
    for i in (9, 10, 11):
        assert to_confirm[i]["evidence_level"] == "unverifiable"
        assert to_confirm[i]["trade_id"] is None
        assert to_confirm[i]["needs"].startswith("需补充：")
    assert [x["rule_id"] for x in to_confirm[12:]] == ["REVIEW-5"] * 6
    assert [x["trade_id"] for x in to_confirm[12:]] == [
        "SYN-0001", "SYN-0002", "SYN-0003", "SYN-0004", "SYN-0005", "SYN-0006"
    ]
    for item in to_confirm[12:]:
        assert item["evidence_level"] == "unverifiable"
        assert item["item"].startswith(f"trade {item['trade_id']}：")
        assert item["needs"].startswith("需补充：")
    merged = " ".join(x["item"] for x in to_confirm[:9])
    for keyword in ["HTF", "DOL", "清扫", "位移", "IFVG", "CISD", "SMT", "PDA", "盘前", "滑点"]:
        assert keyword in merged


# ---------------------------------------------------------------------------
# unverifiable / next_checklist
# ---------------------------------------------------------------------------


def test_unverifiable_and_next_checklist_contract():
    report = review_history(SEED)
    unverifiable = report["unverifiable"]
    assert len(unverifiable) == 9
    assert [u["item"] for u in unverifiable] == UNVERIFIABLE_ITEM_TEXTS
    for entry in unverifiable:
        assert set(entry) == {"item", "reason", "required_evidence"}
        assert entry["reason"] == "交割单未记录该信息，且未读取行情，无法验证。"
        assert entry["required_evidence"]
    merged = " ".join(u["item"] for u in unverifiable)
    for keyword in ["HTF", "DOL", "清扫", "位移", "IFVG", "CISD", "SMT", "PDA", "盘前", "滑点"]:
        assert keyword in merged

    checklist = report["next_checklist"]
    assert len(checklist) == 17
    for item in checklist:
        assert set(item) == set(NEXT_CHECKLIST_KEYS)
        assert "非交易指令" in item["why"] and "仅供复盘" in item["why"]
    for i in range(9):
        assert checklist[i]["rule_id"] is None
        assert checklist[i]["citation"] is None
        assert checklist[i]["item"].startswith("补齐证据：")
        assert unverifiable[i]["item"] in checklist[i]["item"]
        assert unverifiable[i]["required_evidence"] in checklist[i]["item"]
    questions = report["review_questions"]
    assert [x["rule_id"] for x in checklist[9:]] == ["REVIEW-2"] * 3 + ["REVIEW-4"] * 5
    for i, question in enumerate(questions):
        item = checklist[9 + i]
        assert item["item"] == f"{question['question_id']}：{question['question']}"
        assert item["citation"] == question["citations"][0]
        rule = RULE_BY_ID[item["rule_id"]]
        assert item["citation"] in rule["citations"]


# ---------------------------------------------------------------------------
# review_questions (§10.1 / §10.2)
# ---------------------------------------------------------------------------


def test_review_questions_contract():
    report = review_history(SEED)
    questions = report["review_questions"]
    assert [q["question_id"] for q in questions] == [f"Q{i}" for i in range(1, 9)]
    for q in questions:
        assert set(q) == set(REVIEW_QUESTION_KEYS)
        qid = q["question_id"]
        assert q["section"] == QUESTION_SECTION[qid]
        assert q["source_rule_ids"] == QUESTION_SOURCE_RULES[qid]
        assert q["status"] == "to_confirm"
        assert q["evidence_level"] == "unverifiable"
        assert "补充" in q["needs"]
        for keyword in QUESTION_KEYWORDS[qid]:
            assert keyword in q["question"]
        citations = q["citations"]
        assert citations
        pool = RULE_BY_ID[q["source_rule_ids"][0]]["citations"]
        for citation in citations:
            assert set(citation) == set(CITATION_KEYS)
            assert citation in pool
        for quote in QUESTION_QUOTES[qid]:
            assert any(quote in c["quote"] for c in citations)
        if qid in ("Q1", "Q2", "Q3"):
            assert any("§10.1" in c["locator"] for c in citations)
        if qid in ("Q4", "Q6"):
            assert any("§10.2" in c["locator"] for c in citations)

    md = render_history_markdown(report)
    js = json.dumps(report, ensure_ascii=False)
    for text in (js, md):
        assert "§10.1" in text and "§10.2" in text
    for keyword in ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7", "Q8", "REVIEW-2", "REVIEW-4"]:
        assert keyword in md


# ---------------------------------------------------------------------------
# OHLCV interface, rejections, visible_bars, adapter stub
# ---------------------------------------------------------------------------


def test_ohlcv_interface_and_l1_l2_rejections():
    report = review_history(SEED)
    oi = report["ohlcv_interface"]
    assert set(oi) == set(OHLCV_INTERFACE_KEYS)
    assert oi["supported"] is False
    assert oi["version"] == "v0.2"
    assert oi["no_lookahead_required"] is True
    assert "get_bars" in oi["adapter_protocol"]
    assert "visible_bars" in oi["visible_bars_function"]
    assert "v0.2" in oi["notice"]
    assert "防未来函数" in oi["notice"] and "as_of" in oi["notice"]
    assert report["market_data_read"] is False

    for bad_context in ({}, {"notes": "x"}):
        with pytest.raises(HistoryReviewError) as excinfo:
            review_history(SEED, context=bad_context)
        assert excinfo.value.code == "bad_context"
    for bad_ohlcv in ([], {"symbol": "NQZ30", "bars": []}, True):
        with pytest.raises(HistoryReviewError) as excinfo:
            review_history(SEED, ohlcv=bad_ohlcv)
        assert excinfo.value.code == "l2_not_supported"
    # context 检查先于 ohlcv；context 非 None 且 ohlcv 非 None → bad_context
    with pytest.raises(HistoryReviewError) as excinfo:
        review_history(SEED, context={}, ohlcv=[])
    assert excinfo.value.code == "bad_context"
    # 显式拒绝行情输入（不静默忽略）
    with pytest.raises(HistoryReviewError) as excinfo:
        review_history(SEED, ohlcv=[])
    assert excinfo.value.code == "l2_not_supported"


def test_visible_bars_blocks_future_bars():
    """防未来函数：只返回 timestamp <= as_of 的 bars（等号包含），不修改输入。"""
    bars = _bars()
    before = _canon(bars)
    visible = visible_bars(bars, "2030-03-01T14:05:00Z")
    assert [b["timestamp"] for b in visible] == [
        "2030-03-01T14:00:00Z", "2030-03-01T14:05:00Z"
    ]
    assert all(b["timestamp"] <= "2030-03-01T14:05:00Z" for b in visible)
    assert visible is not bars
    assert visible[0] is not bars[0]
    assert _canon(bars) == before
    assert len(bars) == 3
    # 14:09:59 仍不可见 14:10 的 bar
    earlier = visible_bars(bars, "2030-03-01T14:09:59Z")
    assert len(earlier) == 2
    assert all(b["timestamp"] <= "2030-03-01T14:09:59Z" for b in earlier)
    # as_of 早于全部 bars → []
    assert visible_bars(bars, "2030-03-01T13:59:59Z") == []
    # 空 bars → []
    assert visible_bars([], "2030-03-01T14:05:00Z") == []
    # as_of 等于最后一根 → 3 根
    assert len(visible_bars(bars, "2030-03-01T14:10:00Z")) == 3


@pytest.mark.parametrize(
    "bars, as_of",
    [
        ("not-a-list", "2030-03-01T14:05:00Z"),
        ({"timestamp": "2030-03-01T14:05:00Z"}, "2030-03-01T14:05:00Z"),
        ([{"open": 1.0}], "2030-03-01T14:05:00Z"),
        ([{"timestamp": "2030-03-01 14:05:00"}], "2030-03-01T14:05:00Z"),
        ([{"timestamp": "2030-02-30T14:05:00Z"}], "2030-03-01T14:05:00Z"),
        ([{"timestamp": 12345}], "2030-03-01T14:05:00Z"),
        ([{"timestamp": "2030-03-01T14:05:00Z"}, "not-a-dict"], "2030-03-01T14:05:00Z"),
        (_bars(), "2030-03-01"),
        (_bars(), "not-a-time"),
        (_bars(), 123),
        (_bars(), "2030-02-30T00:00:00Z"),
    ],
)
def test_visible_bars_rejects_bad_arguments(bars, as_of):
    with pytest.raises(HistoryReviewError) as excinfo:
        visible_bars(bars, as_of)
    assert excinfo.value.code == "bad_ohlcv"


class _StubAdapter:
    """测试用 stub：只返回 [start, end] 内且 timestamp <= as_of 的 bars。"""

    def __init__(self, all_bars):
        self._bars = all_bars

    def get_bars(self, symbol, start, end, *, as_of):
        return [
            bar
            for bar in visible_bars(self._bars, as_of)
            if start <= bar["timestamp"] <= end
        ]


def test_ohlcv_adapter_protocol_and_stub_no_lookahead():
    assert getattr(OHLCVAdapter, "_is_protocol", False) is True
    assert getattr(OHLCVAdapter, "_is_runtime_protocol", False) is True
    assert hasattr(OHLCVAdapter, "get_bars")
    sig = inspect.signature(OHLCVAdapter.get_bars)
    params = list(sig.parameters)
    assert params[:4] == ["self", "symbol", "start", "end"]
    assert "as_of" in sig.parameters
    assert sig.parameters["as_of"].kind == inspect.Parameter.KEYWORD_ONLY

    stub = _StubAdapter(_bars())
    assert isinstance(stub, OHLCVAdapter)
    got = stub.get_bars(
        "NQZ30",
        "2030-03-01T14:00:00Z",
        "2030-03-01T14:15:00Z",
        as_of="2030-03-01T14:05:00Z",
    )
    assert [b["timestamp"] for b in got] == [
        "2030-03-01T14:00:00Z", "2030-03-01T14:05:00Z"
    ]
    assert all(b["timestamp"] <= "2030-03-01T14:05:00Z" for b in got)
    assert all(b["timestamp"] != "2030-03-01T14:10:00Z" for b in got)


# ---------------------------------------------------------------------------
# Errors: bad ledger / bad rubric / bad template / bad period
# ---------------------------------------------------------------------------


def test_bad_ledger_data_and_ledger_errors(tmp_path):
    bad_trade = _make_trade("T-BAD")
    bad_trade["quantity"] = 0
    bad_inputs = [
        {"trades": "x"},
        [{"trade_id": "X"}],
        123,
        {"trades": [], "open_positions": "x"},
        {"trades": [], "open_positions": [{"symbol": "NQZ30"}]},
        [bad_trade],
    ]
    for bad_input in bad_inputs:
        with pytest.raises(HistoryReviewError) as excinfo:
            review_history(bad_input)
        assert excinfo.value.code == "bad_ledger_data"

    with pytest.raises(LedgerError) as excinfo:
        review_history(str(tmp_path / "nope.csv"))
    assert excinfo.value.code == "file_not_found"

    bad_csv = tmp_path / "bad.csv"
    bad_csv.write_text("foo,bar\n1,2\n", encoding="utf-8")
    with pytest.raises(LedgerError) as excinfo:
        review_history(str(bad_csv))
    assert excinfo.value.code == "missing_required_column"


def test_bad_rubric_rejected(tmp_path):
    bad_json = tmp_path / "bad_rubric.json"
    bad_json.write_text("{not json", encoding="utf-8")
    short = tmp_path / "short_rubric.json"
    short.write_text(json.dumps({"rules": RUBRIC["rules"][:37]}), encoding="utf-8")
    missing_key_rules = json.loads(json.dumps(RUBRIC["rules"]))
    del missing_key_rules[0]["required_evidence"]
    missing_key = tmp_path / "missing_key.json"
    missing_key.write_text(json.dumps({"rules": missing_key_rules}), encoding="utf-8")
    wrong_ids = json.loads(json.dumps(RUBRIC["rules"]))
    wrong_ids[-1]["rule_id"] = "REVIEW-9"
    wrong_ids_path = tmp_path / "wrong_ids.json"
    wrong_ids_path.write_text(json.dumps({"rules": wrong_ids}), encoding="utf-8")

    for path in (
        bad_json,
        short,
        missing_key,
        wrong_ids_path,
        tmp_path / "missing_rubric.json",
    ):
        with pytest.raises(HistoryReviewError) as excinfo:
            review_history(SEED, rubric_path=str(path))
        assert excinfo.value.code == "bad_rubric"

    # 校验顺序：context 先于 rubric；rubric 先于 period
    with pytest.raises(HistoryReviewError) as excinfo:
        review_history(SEED, rubric_path=str(bad_json), context={})
    assert excinfo.value.code == "bad_context"
    with pytest.raises(HistoryReviewError) as excinfo:
        review_history(SEED, rubric_path=str(bad_json), start="bad")
    assert excinfo.value.code == "bad_rubric"


# ---------------------------------------------------------------------------
# Markdown rendering
# ---------------------------------------------------------------------------


def test_markdown_first_screen_headings_and_timeline_rows():
    report = review_history(SEED)
    md = render_history_markdown(report)
    assert md.endswith("\n")
    lines = md.splitlines()
    head20 = "\n".join(lines[:20])
    for keyword in ["信息级别", "L0", "未读取行情", "不构成投资建议", "无法验证项"]:
        assert keyword in head20
    h2 = [
        "## 期间概览",
        "## 时间线",
        "## 规则对照",
        "## 做对 / 做错 / 待确认",
        "## 复盘问题（课本 §10.1 三问 / §10.2 最低要求）",
        "## 无法验证项",
        "## 下次检查表",
        "## OHLCV（v0.2 接口）",
        "## 免责声明",
    ]
    positions = []
    for heading in h2:
        found = [i for i, line in enumerate(lines) if line.strip() == heading]
        assert found, f"缺少二级标题 {heading}"
        positions.append(found[0])
    assert positions == sorted(positions)
    for heading in [
        "### 做对（记录层事实）",
        "### 做错（记录层缺陷）",
        "### 待确认（L0 无法验证）",
    ]:
        assert any(line.strip() == heading for line in lines)

    header = (
        "| time | event_type | trade_id | symbol | side | price | quantity "
        "| stop_price | pnl_usd | r_multiple | note |"
    )
    assert header in md

    def row_for(time_text, event_type, trade_id):
        for line in lines:
            if line.startswith("| ") and f"| {time_text} | {event_type} | {trade_id} |" in line:
                return [cell.strip() for cell in line.strip().strip("|").split("|")]
        return None

    entry1 = row_for("2030-01-15T14:30:00Z", "entry", "SYN-0001")
    assert entry1 is not None and len(entry1) == 11
    assert entry1[5] == "21500.2500" and entry1[7] == "21490.2500"
    assert entry1[8] == EM_DASH and entry1[9] == EM_DASH

    exit1 = row_for("2030-01-15T14:48:00Z", "exit", "SYN-0001")
    assert exit1 is not None and len(exit1) == 11
    assert exit1[5] == "21520.2500"
    assert exit1[8] == "400.00" and exit1[9] == "2.0000"

    exit5 = row_for("2030-02-11T15:05:00Z", "exit", "SYN-0005")
    assert exit5 is not None and len(exit5) == 11
    assert exit5[7] == EM_DASH and exit5[9] == EM_DASH
    assert exit5[8] == "300.00"

    for keyword in [
        "SYN-0001", "SYN-0002", "SYN-0003", "SYN-0004", "SYN-0005", "SYN-0006",
        "REVIEW-1", "REVIEW-2", "REVIEW-3", "REVIEW-4", "REVIEW-5",
        "Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7", "Q8",
        "§10.1", "§10.2", "visible_bars", "v0.2",
    ]:
        assert keyword in md

    js = json.dumps(report, ensure_ascii=False)
    for text in (js, md):
        assert "2026-" not in text
        assert ("/" + "mnt" + "/") not in text
        assert ("/" + "home" + "/") not in text
        assert ("C:" + "\\") not in text


def test_markdown_rendered_sections_detail():
    report = review_history(SEED)
    md = render_history_markdown(report)
    assert "- supported=false；version=v0.2；no_lookahead_required=true" in md
    assert (
        "- 接口：OHLCVAdapter.get_bars(symbol, start, end, *, as_of)；"
        "最小防未来函数函数：visible_bars(bars, as_of)（仅保留 timestamp <= as_of 的 bars）。"
    ) in md
    assert (
        "- Q1（§10.1；source_rule_ids=REVIEW-2；status=to_confirm；"
        "evidence_level=unverifiable）：上周的高周期前提是什么？价格最终走了哪条路径？"
    ) in md
    assert "  - 需补充：需用户补充周复盘记录：上周 HTF 前提与价格实际路径。" in md
    assert "  - 引用：XS-BOOK-10｜§10.1 L15-L15｜上周的高周期前提是什么？" in md
    assert (
        "- [ ] 补齐证据：HTF 方向与偏见（4H/1H 同向）（需：4H 与 1H 图表/盘前 HTF 偏见记录）"
    ) in md
    assert (
        "- HTF 方向与偏见（4H/1H 同向）：交割单未记录该信息，且未读取行情，无法验证。"
        "（需补：4H 与 1H 图表/盘前 HTF 偏见记录）"
    ) in md
    assert (
        "- trade SYN-0005：缺少初始止损价，r_multiple 为 null（不得反推止损或 R）"
        "（evidence_level=recorded）"
    ) in md


def test_template_placeholders_and_template_errors(tmp_path):
    template_text = TEMPLATE_PATH.read_text(encoding="utf-8")
    found = set(re.findall(r"\{\{([^{}]*)\}\}", template_text))
    expected = {
        "title", "info_level", "market_data_notice", "period_line", "info_level_notice",
        "disclaimer", "summary_line", "period_summary", "timeline_table",
        "rule_comparison_table", "did_right_list", "did_wrong_list", "to_confirm_list",
        "review_questions", "unverifiable_list", "next_checklist", "ohlcv_section",
    }
    assert found == expected
    assert len(found) == 17

    report = review_history(SEED)
    tiny = tmp_path / "tiny.md"
    tiny.write_text("X {{info_level}} Y\n", encoding="utf-8")
    assert render_history_markdown(report, template_path=str(tiny)) == "X L0 Y\n"
    no_newline = tmp_path / "no_newline.md"
    no_newline.write_text("X {{info_level}} Y", encoding="utf-8")
    assert render_history_markdown(report, template_path=str(no_newline)) == "X L0 Y\n"

    unknown = tmp_path / "unknown.md"
    unknown.write_text("{{nope_xyz}}\n", encoding="utf-8")
    with pytest.raises(HistoryReviewError) as excinfo:
        render_history_markdown(report, template_path=str(unknown))
    assert excinfo.value.code == "template_error"

    with pytest.raises(HistoryReviewError) as excinfo:
        render_history_markdown(report, template_path=str(tmp_path / "missing.md"))
    assert excinfo.value.code == "template_error"

    with pytest.raises(HistoryReviewError) as excinfo:
        render_history_markdown({})
    assert excinfo.value.code == "template_error"

    partial = dict(report)
    del partial["summary"]
    with pytest.raises(HistoryReviewError) as excinfo:
        render_history_markdown(partial)
    assert excinfo.value.code == "template_error"

    wrong_type = dict(report)
    wrong_type["timeline"] = "not-a-list"
    with pytest.raises(HistoryReviewError) as excinfo:
        render_history_markdown(wrong_type)
    assert excinfo.value.code == "template_error"


# ---------------------------------------------------------------------------
# Determinism
# ---------------------------------------------------------------------------


def test_report_and_markdown_determinism():
    """确定性：同一输入两次运行 JSON 与 Markdown 逐字节一致。"""
    report1 = review_history(SEED)
    report2 = review_history(SEED)
    assert json.dumps(report1, ensure_ascii=False, indent=2) == json.dumps(
        report2, ensure_ascii=False, indent=2
    )
    assert _canon(report1) == _canon(report2)
    markdown1 = render_history_markdown(report1)
    markdown2 = render_history_markdown(report2)
    assert markdown1 == markdown2
    assert markdown1.endswith("\n")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def test_cli_out_json_out_md_and_period_filter(tmp_path):
    report = review_history(SEED)
    expected_md = render_history_markdown(report)
    expected_json = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    out_json = tmp_path / "r.json"
    out_md = tmp_path / "r.md"
    result = _run_cli("--ledger", SEED, "--out-json", str(out_json), "--out-md", str(out_md))
    assert result.returncode == 0, result.stderr
    stdout_lines = result.stdout.strip().splitlines()
    assert len(stdout_lines) == 1
    for keyword in [
        "info_level=L0", "trades=6", "open_positions=0", "did_right=5", "did_wrong=1",
        "to_confirm=18", "rule_comparison=5", "review_questions=8", "unverifiable=9",
        "next_checklist=17",
    ]:
        assert keyword in result.stdout
    assert out_json.read_text(encoding="utf-8") == expected_json
    assert out_md.read_text(encoding="utf-8") == expected_md

    filtered = _run_cli(
        "--ledger", SEED,
        "--start", "2030-02-01T00:00:00Z",
        "--end", "2030-02-28T23:59:59Z",
        "--out-md", str(tmp_path / "feb.md"),
    )
    assert filtered.returncode == 0, filtered.stderr
    assert "trades=4" in filtered.stdout

    full = _run_cli("--ledger", SEED)
    assert full.returncode == 0, full.stderr
    assert full.stdout == expected_md

    # 两次 CLI 输出字节一致
    out_json2 = tmp_path / "r2.json"
    out_md2 = tmp_path / "r2.md"
    again = _run_cli("--ledger", SEED, "--out-json", str(out_json2), "--out-md", str(out_md2))
    assert again.returncode == 0, again.stderr
    assert out_json.read_bytes() == out_json2.read_bytes()
    assert out_md.read_bytes() == out_md2.read_bytes()


def test_cli_errors_and_help(tmp_path):
    help_result = _run_cli("--help")
    assert help_result.returncode == 0
    for flag in [
        "--ledger", "--start", "--end", "--format",
        "--out-json", "--out-md", "--rubric", "--template",
    ]:
        assert flag in help_result.stdout
    assert "--context" not in help_result.stdout
    assert "--ohlcv" not in help_result.stdout

    bad_csv = tmp_path / "bad.csv"
    bad_csv.write_text("foo,bar\n1,2\n", encoding="utf-8")
    bad = _run_cli("--ledger", str(bad_csv))
    assert bad.returncode == 2
    assert "ERROR:" in bad.stderr and "missing_required_column" in bad.stderr

    missing = _run_cli("--ledger", str(tmp_path / "nope.csv"))
    assert missing.returncode == 2
    assert "ERROR:" in missing.stderr and "file_not_found" in missing.stderr

    bad_period = _run_cli("--ledger", SEED, "--start", "2030-02-01")
    assert bad_period.returncode == 2
    assert "ERROR:" in bad_period.stderr and "bad_period" in bad_period.stderr


def test_main_callable_summary_line_exact(tmp_path, capsys):
    out_md = tmp_path / "direct.md"
    code = cli_main(["--ledger", SEED, "--out-md", str(out_md)])
    assert code == 0
    captured = capsys.readouterr()
    expected_summary = (
        "info_level=L0 trades=6 open_positions=0 did_right=5 did_wrong=1 to_confirm=18 "
        "rule_comparison=5 review_questions=8 unverifiable=9 next_checklist=17"
    )
    assert captured.out.strip() == expected_summary
    assert out_md.read_text(encoding="utf-8") == render_history_markdown(review_history(SEED))


# ---------------------------------------------------------------------------
# Forbidden wording scan
# ---------------------------------------------------------------------------


def test_no_forbidden_direction_or_promissory_words():
    report = review_history(SEED)
    markdown = render_history_markdown(report)
    blobs = {
        "report-json": json.dumps(report, ensure_ascii=False),
        "report-md": markdown,
    }
    for relative in [
        "src/premise_distill/review/history_review.py",
        "src/premise_distill/review/__init__.py",
        "templates/history-review.md",
        "tests/test_history_review.py",
    ]:
        blobs[relative] = (REPO_ROOT / relative).read_text(encoding="utf-8")

    direction_words = [
        "行情" + "显示",
        "走势" + "显示",
        "应该" + "会",
        "大概率" + "会",
        "预计" + "会涨",
        "预计" + "会跌",
        "预计" + "上涨",
        "预计" + "下跌",
    ]
    for name, text in blobs.items():
        for word in direction_words:
            assert word not in text, f"{name} 命中禁用方向词"

    promissory_words = [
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
    for name in (
        "report-json",
        "report-md",
        "src/premise_distill/review/history_review.py",
        "templates/history-review.md",
    ):
        for word in promissory_words:
            assert word not in blobs[name], f"{name} 命中收益承诺词"


# ---------------------------------------------------------------------------
# Sample consistency
# ---------------------------------------------------------------------------


def test_sample_report_matches_rendered_markdown():
    report = review_history(SEED)
    markdown = render_history_markdown(report)
    assert SAMPLE_PATH.is_file()
    sample_text = SAMPLE_PATH.read_text(encoding="utf-8")
    assert len(sample_text.splitlines()) >= 40
    assert sample_text == markdown
    for keyword in [
        "信息级别", "L0", "未读取行情", "不构成投资建议", "无法验证",
        "§10.1", "§10.2", "REVIEW-2", "REVIEW-4", "Q1", "Q8", "OHLCV", "v0.2",
        "SYN-0001", "SYN-0002", "SYN-0003", "SYN-0004", "SYN-0005", "SYN-0006",
    ]:
        assert keyword in sample_text
