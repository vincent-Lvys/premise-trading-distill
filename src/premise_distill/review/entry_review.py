"""进场分析规则引擎与报告渲染（Iteration 5 / REQ-20261229-05 §4.2 冻结契约）。

本模块只读本地规则库与交割单解析结果，不联网、不调用 LLM、不写文件
（CLI 的 ``--out-json`` / ``--out-md`` 除外）。仅使用 Python 标准库与
``premise_distill`` 包内模块。

三态语义：
- ``pass``   满足规则要求 / 低质量情形不成立；
- ``fail``   违反规则 / 低质量情形成立；
- ``unknown`` 证据不足，不得默认 pass 或 fail，必须给出 ``needs``；
- ``na``     规则不适用于本次进场分析或规则库标记不用于判定。

禁止倒推：规则状态只依赖 context 显式字段与冻结规则表，不读取
``trades[].pnl_usd`` / ``r_multiple`` 或盈亏结果影响任何 finding。

本报告仅供学习研究，不构成投资建议。
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

__all__ = ["review_entry", "render_markdown", "ReviewError", "main"]

# ---------------------------------------------------------------------------
# 常量（REQ §4.2 冻结）
# ---------------------------------------------------------------------------

REPORT_SCHEMA_VERSION = "1.0"
REPORT_TYPE = "entry-review"
GRADE_UNAVAILABLE = "无法判定"

# 冻结的 38 条 rule_id（顺序同 rubric 文件；集合须与 rubric 完全一致）
FROZEN_RULE_IDS = (
    "AF-1", "AF-2", "AF-3", "AF-4", "AF-5", "AF-6", "AF-7",
    "LQ-1", "LQ-2", "LQ-3", "LQ-4", "LQ-5", "LQ-6", "LQ-7",
    "TIER-A+", "TIER-A-", "TIER-B",
    "IFVG-1", "IFVG-2", "IFVG-3", "IFVG-4", "IFVG-5",
    "CISD-1", "CISD-2", "CISD-3", "CISD-4", "CISD-5",
    "RISK-1", "RISK-2", "RISK-3", "RISK-4", "RISK-5", "RISK-6",
    "REVIEW-1", "REVIEW-2", "REVIEW-3", "REVIEW-4", "REVIEW-5",
)

SUBJECTIVE_RULE_IDS = frozenset({"AF-7", "LQ-1", "TIER-A+", "TIER-A-", "TIER-B"})
REVIEW_FLOW_RULE_IDS = frozenset({"REVIEW-1", "REVIEW-3", "REVIEW-4", "REVIEW-5"})

# L1 下可依据用户自报字段判定的 13 条规则（REQ §4.2.3 表）
FLOW_RULE_IDS = frozenset({
    "AF-1", "AF-2", "AF-3", "AF-4", "AF-5",
    "LQ-3", "LQ-4", "LQ-5", "LQ-6", "LQ-7",
    "RISK-1", "RISK-2", "RISK-3",
})

EVIDENCE_LEVELS = (
    "recorded",
    "computed",
    "user_reported",
    "unverifiable",
    "not_applicable",
    "needs_human_judgment",
)

STATUSES = ("pass", "fail", "unknown", "na")

# L1 上下文 17 个冻结键（顺序同 REQ §4.2.2 表）
CONTEXT_KEYS = (
    "htf_bias",
    "premarket_scenario",
    "dol",
    "dol_space",
    "liquidity_sweep",
    "displacement",
    "entry_model",
    "close_confirmation",
    "stop_preset",
    "stop_structural",
    "in_plan",
    "chase_missed",
    "news_chase",
    "risk_budget_defined",
    "position_sized_by_risk",
    "stop_moved_without_structure",
    "notes",
)

ENUM_FIELDS = {
    "htf_bias": ("bullish", "bearish", "unclear", "conflict"),
    "dol": ("external", "internal", "none", "unclear"),
    "dol_space": ("enough", "too_far", "too_near", "unknown"),
    "entry_model": ("IFVG", "CISD", "none", "other"),
}

BOOL_FIELDS = (
    "liquidity_sweep",
    "displacement",
    "close_confirmation",
    "stop_preset",
    "stop_structural",
    "in_plan",
    "chase_missed",
    "news_chase",
    "risk_budget_defined",
    "position_sized_by_risk",
    "stop_moved_without_structure",
)

TEXT_FIELDS = ("premarket_scenario", "notes")
MAX_TEXT_LEN = 500

CONTEXT_KEY_SET = frozenset(CONTEXT_KEYS)

REQUIRED_TRADE_KEYS = (
    "trade_id",
    "symbol",
    "side",
    "entry_time",
    "exit_time",
    "entry_price",
    "exit_price",
    "quantity",
    "stop_price",
    "fees",
    "pnl_usd",
    "r_multiple",
    "fills",
    "flags",
)

# 每条规则的中文短标签（用于 evidence 文本；只描述规则主题，不引入外部体系）
RULE_LABELS = {
    "AF-1": "HTF 方向与偏见（4H/1H 同向）",
    "AF-2": "DOL 目标与剩余空间",
    "AF-3": "入场前流动性清扫",
    "AF-4": "清扫后强位移",
    "AF-5": "入场模型（IFVG/CISD）与实体收盘确认",
    "AF-6": "前方反向 HTF PDA 冲突检查",
    "AF-7": "入场前价格行为流畅度",
    "LQ-1": "CISD 前 K 线序列与位移质量",
    "LQ-2": "FVG 内停留与回补",
    "LQ-3": "入场前清扫/操纵腿",
    "LQ-4": "DOL 剩余空间是否过近或过远",
    "LQ-5": "HTF/LTF 方向是否反向",
    "LQ-6": "新闻/开盘瞬间追单",
    "LQ-7": "错过 setup 后追单",
    "TIER-A+": "A+ 档位评估",
    "TIER-A-": "A- 档位评估",
    "TIER-B": "B 档及其以下评估",
    "IFVG-1": "反向收盘形成 IFVG",
    "IFVG-2": "IFVG 前置条件（清扫/HTF PDA/位移）",
    "IFVG-3": "IFVG 收盘确认与回踩入场",
    "IFVG-4": "IFVG 止损与 CE 位置",
    "IFVG-5": "IFVG 目标与 2R 基准",
    "CISD-1": "CISD 关键 K 线开盘价与收盘实体",
    "CISD-2": "CISD 操纵腿与 HTF PDA",
    "CISD-3": "CISD 清扫/HTF PDA/LTF SMT 进场点",
    "CISD-4": "CISD 与 MSS 的对比确认",
    "CISD-5": "CISD 止损位与失效条件",
    "RISK-1": "开单前止损与风险预算/仓位计算",
    "RISK-2": "止损是否放在结构失效位",
    "RISK-3": "是否无新结构位移动止损/保本",
    "RISK-4": "当日波幅与距 DOL 剩余空间/时间",
    "RISK-5": "TP1/TP2 与 2R 基准、保本触发位",
    "RISK-6": "波动/止损点数与仓位调整记录",
    "REVIEW-1": "当日盘前/盘中复盘流程",
    "REVIEW-2": "周复盘记录",
    "REVIEW-3": "复盘是否基于价格实际反应",
    "REVIEW-4": "复盘文本要素",
    "REVIEW-5": "交易日志与违规记录",
}

# §4.2.5 冻结的 9 项 unverifiable 清单（item 文本、context_fields、required_evidence）
UNVERIFIABLE_ITEMS = (
    ("HTF 方向与偏见（4H/1H 同向）", ("htf_bias",), "4H 与 1H 图表/盘前 HTF 偏见记录"),
    ("DOL（流动性目标）位置与距离", ("dol", "dol_space"), "外部 DOL 标注与现价距离/剩余空间"),
    ("流动性清扫", ("liquidity_sweep",), "被清扫的流动性位置与清扫 K 线"),
    ("位移（displacement）", ("displacement",), "位移段 K 线与 FVG"),
    (
        "入场模型（IFVG/CISD）与实体收盘确认",
        ("entry_model", "close_confirmation"),
        "入场周期 K 线收盘与 IFVG/CISD 确认位",
    ),
    ("SMT（ES/NQ 相对强弱）", (), "ES/NQ 同步对比"),
    ("HTF PDA / 前方反向 PDA", (), "HTF PDA 标注与反向 PDA"),
    ("盘前情景与计划执行", ("premarket_scenario", "in_plan"), "盘前情景与计划记录"),
    ("真实成交滑点与对账单级费用", (), "对账单与行情数据"),
)

# §4.2.7 冻结的 14 个模板占位符
KNOWN_PLACEHOLDERS = (
    "info_level",
    "info_level_notice",
    "market_data_notice",
    "disclaimer",
    "grade",
    "grade_reason",
    "summary_line",
    "unverifiable_list",
    "context_section",
    "trades_table",
    "findings_table",
    "unknown_evidence_list",
    "next_checklist",
    "title",
)

TITLE_TEXT = "进场分析报告（entry-review）"

INFO_LEVEL_NOTICE_L0 = (
    "本报告信息级别为 L0：仅基于交割单记录层字段生成，未读取行情数据，"
    "所有行情级规则均无法验证。"
)
INFO_LEVEL_NOTICE_L1 = (
    "本报告信息级别为 L1：在交割单记录层基础上加入用户自报上下文；"
    "上下文为用户自报、未验证，所有行情级规则仍无法验证，不构成行情级证据。"
)
MARKET_DATA_NOTICE = (
    "未读取行情数据：本报告不对入场质量做行情级判断，"
    "HTF/DOL/清扫/位移/IFVG/CISD 等行情级证据均无法验证。"
)
DISCLAIMER_TEXT = (
    "本报告仅供学习研究，不构成投资建议；不承诺收益，不提供具体买卖指令。"
    "报告基于合成或用户提交的交割单记录与规则库生成，不代表未来结果。"
)
GRADE_REASON_TEXT = (
    "A+/A-/B 分档属于主观评估，需要人工判断；本报告未读取行情，关键条件缺少行情级证据"
    "（L1 上下文亦仅为用户自报、未验证），不得以盈亏或 R 倍数倒推档位。"
)

EM_DASH = "\u2014"


# ---------------------------------------------------------------------------
# 错误类型
# ---------------------------------------------------------------------------


class ReviewError(ValueError):
    """进场分析 / 渲染错误。

    ``code`` 取值：``bad_context``、``bad_ledger_data``、``bad_rubric``、
    ``template_error``、``unknown_rule``。
    """

    def __init__(self, code: str, detail: str) -> None:
        self.code = code
        self.detail = detail
        super().__init__(f"{code}: {detail}")


# ---------------------------------------------------------------------------
# 路径解析（不写死本机路径）
# ---------------------------------------------------------------------------


def _repo_root() -> Path:
    """按包文件位置向上解析仓库根。"""
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "knowledge" / "rules" / "a-plus-rubric.json").is_file():
            return parent
    for parent in here.parents:
        if (parent / "pyproject.toml").is_file() and (parent / "knowledge").is_dir():
            return parent
    # 标准 src 布局：<root>/src/premise_distill/review/entry_review.py
    return here.parents[3]


def _default_rubric_path() -> Path:
    return _repo_root() / "knowledge" / "rules" / "a-plus-rubric.json"


def _default_template_path() -> Path:
    return _repo_root() / "templates" / "entry-review.md"


# ---------------------------------------------------------------------------
# Rubric 加载与校验
# ---------------------------------------------------------------------------


def _load_rubric(rubric_path) -> list:
    """读取并校验规则库；任何异常 → ReviewError(code="bad_rubric")。"""
    path = Path(rubric_path) if rubric_path is not None else _default_rubric_path()
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ReviewError("bad_rubric", f"无法读取规则库文件: {exc}") from None
    try:
        doc = json.loads(text)
    except (ValueError, TypeError) as exc:
        raise ReviewError("bad_rubric", f"规则库 JSON 无法解析: {exc}") from None
    if not isinstance(doc, dict):
        raise ReviewError("bad_rubric", "规则库顶层必须是 JSON 对象")
    rules = doc.get("rules")
    if not isinstance(rules, list) or len(rules) != 38:
        got = len(rules) if isinstance(rules, list) else type(rules).__name__
        raise ReviewError("bad_rubric", f"rules 必须为 38 条规则，实得 {got}")

    seen_ids = []
    for idx, rule in enumerate(rules):
        if not isinstance(rule, dict):
            raise ReviewError("bad_rubric", f"第 {idx + 1} 条规则不是对象")
        rid = rule.get("rule_id")
        if not isinstance(rid, str) or not rid.strip():
            raise ReviewError("bad_rubric", f"第 {idx + 1} 条规则缺 rule_id")
        for key in ("category", "rule_strength", "required_evidence"):
            if not isinstance(rule.get(key), str) or not rule[key].strip():
                raise ReviewError("bad_rubric", f"{rid} 缺必需字段 {key}")
        if rule["rule_strength"] not in ("硬性", "建议", "主观"):
            raise ReviewError("bad_rubric", f"{rid} rule_strength 非法: {rule['rule_strength']}")
        if not isinstance(rule.get("decision_eligible"), bool):
            raise ReviewError("bad_rubric", f"{rid} decision_eligible 必须为布尔值")
        cites = rule.get("citations")
        if not isinstance(cites, list) or not cites:
            raise ReviewError("bad_rubric", f"{rid} 缺 citations")
        for c in cites:
            if not isinstance(c, dict) or set(c.keys()) != {"source_id", "file", "locator", "quote"}:
                raise ReviewError("bad_rubric", f"{rid} citation 必须为四字段对象")
            for field in ("source_id", "file", "locator", "quote"):
                if not isinstance(c[field], str) or not c[field].strip():
                    raise ReviewError("bad_rubric", f"{rid} citation 缺 {field}")
            if len(c["quote"]) > 120:
                raise ReviewError("bad_rubric", f"{rid} citation quote 超过 120 字符")
        seen_ids.append(rid)

    if len(set(seen_ids)) != 38 or set(seen_ids) != set(FROZEN_RULE_IDS):
        missing = sorted(set(FROZEN_RULE_IDS) - set(seen_ids))
        extra = sorted(set(seen_ids) - set(FROZEN_RULE_IDS))
        raise ReviewError(
            "bad_rubric",
            f"rule_id 集合与冻结 38 条不一致（缺 {missing}，多 {extra}，重复 {len(seen_ids) - len(set(seen_ids))}）",
        )
    return rules


# ---------------------------------------------------------------------------
# Ledger 输入解析与校验
# ---------------------------------------------------------------------------


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _validate_trade(trade, index: int) -> None:
    if not isinstance(trade, dict):
        raise ReviewError("bad_ledger_data", f"第 {index + 1} 笔 trade 不是对象")
    missing = [k for k in REQUIRED_TRADE_KEYS if k not in trade]
    if missing:
        raise ReviewError("bad_ledger_data", f"第 {index + 1} 笔 trade 缺字段 {missing}")
    for key in ("trade_id", "symbol", "side", "entry_time", "exit_time"):
        if not isinstance(trade[key], str):
            raise ReviewError("bad_ledger_data", f"第 {index + 1} 笔 trade 的 {key} 必须为字符串")
    for key in ("entry_price", "exit_price", "fees", "pnl_usd"):
        if not _is_number(trade[key]):
            raise ReviewError("bad_ledger_data", f"第 {index + 1} 笔 trade 的 {key} 必须为数值")
    for key in ("stop_price", "r_multiple"):
        if trade[key] is not None and not _is_number(trade[key]):
            raise ReviewError("bad_ledger_data", f"第 {index + 1} 笔 trade 的 {key} 必须为数值或 null")
    if not isinstance(trade["fills"], list):
        raise ReviewError("bad_ledger_data", f"第 {index + 1} 笔 trade 的 fills 必须为数组")
    if not isinstance(trade["flags"], list):
        raise ReviewError("bad_ledger_data", f"第 {index + 1} 笔 trade 的 flags 必须为数组")
    q = trade["quantity"]
    if isinstance(q, bool) or not isinstance(q, int) or q <= 0:
        raise ReviewError("bad_ledger_data", f"第 {index + 1} 笔 trade 的 quantity 必须为正整数")


def _resolve_ledger(source):
    """把三种输入形式归一为 (trades, open_positions)。"""
    if isinstance(source, (str, os.PathLike)):
        from premise_distill.ledger import parse_ledger

        doc = parse_ledger(source)
        if not isinstance(doc, dict) or not isinstance(doc.get("trades"), list):
            raise ReviewError("bad_ledger_data", "parse_ledger 返回结构不含 trades 列表")
        trades = doc["trades"]
        open_positions = doc.get("open_positions", [])
        if not isinstance(open_positions, list):
            raise ReviewError("bad_ledger_data", "open_positions 必须为数组")
    elif isinstance(source, dict):
        if not isinstance(source.get("trades"), list):
            raise ReviewError("bad_ledger_data", "dict 输入必须含 trades 数组")
        trades = source["trades"]
        open_positions = source.get("open_positions", [])
        if not isinstance(open_positions, list):
            raise ReviewError("bad_ledger_data", "open_positions 必须为数组")
    elif isinstance(source, list):
        trades = source
        open_positions = []
    else:
        raise ReviewError(
            "bad_ledger_data",
            f"不支持的 ledger 输入类型: {type(source).__name__}",
        )

    for idx, trade in enumerate(trades):
        _validate_trade(trade, idx)
    return list(trades), list(open_positions)


# ---------------------------------------------------------------------------
# L1 上下文校验与归一化
# ---------------------------------------------------------------------------


def _validate_context(context):
    """校验 context；返回 (normalized_dict_or_None, is_l1)。

    - ``None`` → (None, False)
    - dict 且全部已识别键为 null（或空字符串）→ L0
    - 任一已识别键为非 null → L1
    - 非 dict、含未列出的键（含 info_level/ohlcv/market_data/bars 等 L2 字段）、
      值域/类型越界、文本超过 500 字符 → ReviewError(code="bad_context")
    """
    if context is None:
        return None, False
    if not isinstance(context, dict):
        raise ReviewError(
            "bad_context",
            f"context 必须是 JSON 对象或 null，实得 {type(context).__name__}",
        )
    unknown = [k for k in context.keys() if not isinstance(k, str) or k not in CONTEXT_KEY_SET]
    if unknown:
        raise ReviewError(
            "bad_context",
            "context 含未定义键（v0 不支持 info_level/ohlcv/market_data/bars 等 L2 字段）: "
            + ", ".join(str(k) for k in unknown),
        )

    normalized = {}
    for key in CONTEXT_KEYS:
        value = context.get(key)
        if key in ENUM_FIELDS:
            allowed = ENUM_FIELDS[key]
            if value is None:
                normalized[key] = None
            elif isinstance(value, str) and value in allowed:
                normalized[key] = value
            else:
                raise ReviewError(
                    "bad_context",
                    f"context.{key} 值域非法（应为 {'/'.join(allowed)} 或 null）",
                )
        elif key in BOOL_FIELDS:
            if value is None:
                normalized[key] = None
            elif type(value) is bool:
                normalized[key] = value
            else:
                raise ReviewError("bad_context", f"context.{key} 必须为 JSON 布尔值或 null")
        else:  # TEXT_FIELDS
            if value is None:
                normalized[key] = None
            elif isinstance(value, str):
                if len(value) > MAX_TEXT_LEN:
                    raise ReviewError(
                        "bad_context",
                        f"context.{key} 超过 {MAX_TEXT_LEN} 字符上限（实得 {len(value)}）",
                    )
                normalized[key] = None if value == "" else value
            else:
                raise ReviewError("bad_context", f"context.{key} 必须为字符串或 null")

    is_l1 = any(v is not None for v in normalized.values())
    if not is_l1:
        return normalized, False
    return normalized, True


# ---------------------------------------------------------------------------
# 规则三态判定（REQ §4.2.3 表）
# ---------------------------------------------------------------------------


def _show(value) -> str:
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    return str(value)


def _evaluate_flow_rule(rule_id: str, ctx: dict):
    """L1 下 13 条可判定规则的条件表；返回 (status, detail_text)。"""
    if rule_id in ("AF-1", "LQ-5"):
        v = ctx["htf_bias"]
        if v in ("bullish", "bearish"):
            return "pass", f"htf_bias={v} 属于 bullish/bearish"
        if v in ("unclear", "conflict"):
            return "fail", f"htf_bias={v} 属于 unclear/conflict"
        return "unknown", f"htf_bias={_show(v)}"

    if rule_id == "AF-2":
        dol = ctx["dol"]
        space = ctx["dol_space"]
        desc = f"dol={_show(dol)}、dol_space={_show(space)}"
        if dol == "external" and space == "enough":
            return "pass", desc + "（外部 DOL 且剩余空间足够）"
        if dol in ("internal", "none") or space in ("too_far", "too_near"):
            return "fail", desc + "（目标层级或剩余空间不满足）"
        return "unknown", desc

    if rule_id in ("AF-3", "LQ-3"):
        v = ctx["liquidity_sweep"]
        if v is True:
            return "pass", "liquidity_sweep=true"
        if v is False:
            return "fail", "liquidity_sweep=false"
        return "unknown", "liquidity_sweep=null"

    if rule_id == "AF-4":
        v = ctx["displacement"]
        if v is True:
            return "pass", "displacement=true"
        if v is False:
            return "fail", "displacement=false"
        return "unknown", "displacement=null"

    if rule_id == "AF-5":
        model = ctx["entry_model"]
        confirm = ctx["close_confirmation"]
        desc = f"entry_model={_show(model)}、close_confirmation={_show(confirm)}"
        if model in ("IFVG", "CISD") and confirm is True:
            return "pass", desc
        if model in ("none", "other") or confirm is False:
            return "fail", desc
        return "unknown", desc

    if rule_id == "LQ-4":
        v = ctx["dol_space"]
        if v == "enough":
            return "pass", "dol_space=enough"
        if v in ("too_far", "too_near"):
            return "fail", f"dol_space={v}"
        return "unknown", f"dol_space={_show(v)}"

    if rule_id == "LQ-6":
        v = ctx["news_chase"]
        if v is False:
            return "pass", "news_chase=false"
        if v is True:
            return "fail", "news_chase=true"
        return "unknown", "news_chase=null"

    if rule_id == "LQ-7":
        v = ctx["chase_missed"]
        if v is False:
            return "pass", "chase_missed=false"
        if v is True:
            return "fail", "chase_missed=true"
        return "unknown", "chase_missed=null"

    if rule_id == "RISK-1":
        a = ctx["stop_preset"]
        b = ctx["risk_budget_defined"]
        c = ctx["position_sized_by_risk"]
        desc = (
            f"stop_preset={_show(a)}、risk_budget_defined={_show(b)}、"
            f"position_sized_by_risk={_show(c)}"
        )
        if a is False or b is False or c is False:
            return "fail", desc
        if a is True and b is True and c is True:
            return "pass", desc
        return "unknown", desc

    if rule_id == "RISK-2":
        v = ctx["stop_structural"]
        if v is True:
            return "pass", "stop_structural=true"
        if v is False:
            return "fail", "stop_structural=false"
        return "unknown", "stop_structural=null"

    if rule_id == "RISK-3":
        v = ctx["stop_moved_without_structure"]
        if v is False:
            return "pass", "stop_moved_without_structure=false"
        if v is True:
            return "fail", "stop_moved_without_structure=true"
        return "unknown", "stop_moved_without_structure=null"

    # 不应到达这里：FLOW_RULE_IDS 与上述分支一一对应
    raise ReviewError("unknown_rule", f"未定义判定条件的规则: {rule_id}")


def _evaluate_finding(rule: dict, ctx) -> tuple:
    """对单条规则返回 (status, evidence_level, evidence, needs)。ctx 为 None 表示 L0。"""
    rid = rule["rule_id"]
    label = RULE_LABELS.get(rid, rid)
    required = rule["required_evidence"]

    # 1) 主观规则：永不 pass/fail
    if rule["rule_strength"] == "主观" or rid in SUBJECTIVE_RULE_IDS:
        return (
            "unknown",
            "needs_human_judgment",
            f"主观规则，需人工判断「{label}」；引擎不自动判 pass 或 fail。",
            f"需人工判断并补充：{required}",
        )

    # 2) 不用于判定（decision_eligible=false）
    if rule["decision_eligible"] is False:
        rule_status = rule.get("status")
        status_note = f"status={rule_status}，" if isinstance(rule_status, str) and rule_status else ""
        return (
            "na",
            "not_applicable",
            f"规则库标记 {status_note}decision_eligible=false，不用于判定，也不适用于本次进场分析。",
            None,
        )

    # 3) 复盘流程规则：单笔进场分析不适用
    if rid in REVIEW_FLOW_RULE_IDS:
        return (
            "na",
            "not_applicable",
            f"复盘流程规则，不适用于单笔进场分析（「{label}」需完整复盘记录）。",
            None,
        )

    # 4) L1 下可判定的 13 条规则
    if ctx is not None and rid in FLOW_RULE_IDS:
        status, desc = _evaluate_flow_rule(rid, ctx)
        if status == "pass":
            return (
                "pass",
                "user_reported",
                f"用户自报：{desc}，满足「{label}」，按规则判为 pass；用户自报未验证。",
                None,
            )
        if status == "fail":
            return (
                "fail",
                "user_reported",
                f"用户自报：{desc}，不满足「{label}」，按规则判为 fail；用户自报未验证。",
                None,
            )
        return (
            "unknown",
            "unverifiable",
            f"用户上下文未提供「{label}」所需字段或为 null，未读取行情，无法验证；需补充：{required}。",
            f"需补充：{required}",
        )

    # 5) L0：全部非主观、非 na 规则为 unknown/unverifiable
    if ctx is None:
        return (
            "unknown",
            "unverifiable",
            f"记录层（L0）仅含交割单字段，未读取行情，无法验证「{label}」；需补充：{required}。",
            f"需补充：{required}",
        )

    # 6) L1：context 无对应字段或需行情级证据的规则恒 unknown/unverifiable
    return (
        "unknown",
        "unverifiable",
        f"当前用户上下文 schema 无对应字段或需行情级证据，未读取行情，无法验证「{label}」；需补充：{required}。",
        f"需补充：{required}",
    )


def _pick_citations(rule: dict) -> list:
    """取 rubric 该规则既有 citations 的前 2 条（四字段完全相等，不新增不改写）。"""
    picked = []
    for cite in rule["citations"][:2]:
        picked.append(
            {
                "source_id": cite["source_id"],
                "file": cite["file"],
                "locator": cite["locator"],
                "quote": cite["quote"],
            }
        )
    return picked


# ---------------------------------------------------------------------------
# 报告组装
# ---------------------------------------------------------------------------


def _build_unverifiable(normalized_ctx, is_l1: bool) -> list:
    items = []
    for item, fields, required in UNVERIFIABLE_ITEMS:
        if is_l1:
            provided = any(normalized_ctx.get(k) is not None for k in fields)
            reason = "交割单未记录该信息，且未读取行情，无法独立验证；相关上下文为用户自报，未验证。"
        else:
            provided = False
            reason = "交割单未记录该信息，且未读取行情，无法验证。"
        items.append(
            {
                "item": item,
                "reason": reason,
                "required_evidence": required,
                "context_fields": list(fields),
                "context_provided": provided,
            }
        )
    return items


def _build_context_assessment(normalized_ctx: dict) -> dict:
    provided = sorted(k for k, v in normalized_ctx.items() if v is not None)
    return {
        "user_reported": True,
        "verified": False,
        "notice": "以上上下文均为用户自报，尚未验证（未经独立验证），不构成行情级证据。",
        "provided_fields": provided,
        "in_plan": normalized_ctx["in_plan"],
        "stop_preset": normalized_ctx["stop_preset"],
        "premarket_scenario": normalized_ctx["premarket_scenario"],
        "notes": normalized_ctx["notes"],
    }


def _sum_money(values) -> Decimal:
    total = Decimal("0")
    for value in values:
        total += Decimal(str(value))
    return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def review_entry(ledger_path_or_data, context=None, *, rubric_path=None) -> dict:
    """对交割单运行 38 条规则三态引擎，返回确定性报告 dict（REQ §4.2.6）。

    ``ledger_path_or_data`` 可为：文件路径（``str`` / ``os.PathLike``，经
    ``parse_ledger``）、``parse_ledger`` 结果 dict、或 trade dict 列表。
    """
    rules = _load_rubric(rubric_path)
    trades, open_positions = _resolve_ledger(ledger_path_or_data)
    normalized_ctx, is_l1 = _validate_context(context)
    info_level = "L1" if is_l1 else "L0"
    eval_ctx = normalized_ctx if is_l1 else None

    findings = []
    for rule in rules:
        status, level, evidence, needs = _evaluate_finding(rule, eval_ctx)
        findings.append(
            {
                "rule_id": rule["rule_id"],
                "category": rule["category"],
                "rule_strength": rule["rule_strength"],
                "decision_eligible": rule["decision_eligible"],
                "status": status,
                "evidence": evidence,
                "evidence_level": level,
                "citations": _pick_citations(rule),
                "required_evidence": rule["required_evidence"],
                "needs": needs,
            }
        )

    status_counts = {s: 0 for s in STATUSES}
    by_level = {lv: 0 for lv in EVIDENCE_LEVELS}
    needs_human_judgment = []
    for finding in findings:
        status_counts[finding["status"]] += 1
        by_level[finding["evidence_level"]] += 1
        if finding["evidence_level"] == "needs_human_judgment":
            needs_human_judgment.append(finding["rule_id"])

    r_defined = sum(1 for t in trades if t.get("r_multiple") is not None)
    fees_usd = _sum_money(t["fees"] for t in trades)
    net_pnl_usd = _sum_money(t["pnl_usd"] for t in trades)

    summary = {
        "trades": len(trades),
        "findings": len(findings),
        "pass": status_counts["pass"],
        "fail": status_counts["fail"],
        "unknown": status_counts["unknown"],
        "na": status_counts["na"],
        "by_evidence_level": by_level,
        "needs_human_judgment": needs_human_judgment,
        "r_defined": r_defined,
        "r_undefined": len(trades) - r_defined,
        "fees_usd": float(fees_usd),
        "net_pnl_usd": float(net_pnl_usd),
    }

    report = {
        "schema_version": REPORT_SCHEMA_VERSION,
        "report_type": REPORT_TYPE,
        "info_level": info_level,
        "info_level_notice": INFO_LEVEL_NOTICE_L1 if is_l1 else INFO_LEVEL_NOTICE_L0,
        "market_data_read": False,
        "market_data_notice": MARKET_DATA_NOTICE,
        "disclaimer": DISCLAIMER_TEXT,
        "grade": GRADE_UNAVAILABLE,
        "grade_reason": GRADE_REASON_TEXT,
        "unverifiable": _build_unverifiable(normalized_ctx, is_l1),
        "findings": findings,
        "trades": list(trades),
        "open_positions": list(open_positions),
        "summary": summary,
        "context": dict(normalized_ctx) if is_l1 else None,
        "context_assessment": _build_context_assessment(normalized_ctx) if is_l1 else None,
    }
    return report


# ---------------------------------------------------------------------------
# Markdown 渲染（纯函数，整词占位符替换）
# ---------------------------------------------------------------------------


def _quantize(value, places: int) -> Decimal:
    quantum = Decimal(1).scaleb(-places)
    return Decimal(str(value)).quantize(quantum, rounding=ROUND_HALF_UP)


def _fmt_price(value) -> str:
    if value is None:
        return EM_DASH
    return format(_quantize(value, 4), "f")


def _fmt_money(value) -> str:
    if value is None:
        return EM_DASH
    return format(_quantize(value, 2), "f")


def _fmt_r(value) -> str:
    if value is None:
        return EM_DASH
    return format(_quantize(value, 4), "f")


def _require_report_keys(report) -> None:
    if not isinstance(report, dict):
        raise ReviewError("template_error", "report 必须为对象")
    needed = (
        "info_level",
        "info_level_notice",
        "market_data_notice",
        "disclaimer",
        "grade",
        "grade_reason",
        "summary",
        "unverifiable",
        "findings",
        "trades",
        "context",
        "context_assessment",
    )
    missing = [k for k in needed if k not in report]
    if missing:
        raise ReviewError("template_error", f"报告缺键: {missing}")


def _render_unverifiable_list(report: dict) -> str:
    entries = report["unverifiable"]
    if not isinstance(entries, list):
        raise ReviewError("template_error", "report.unverifiable 必须为数组")
    lines = []
    for entry in entries:
        if not isinstance(entry, dict):
            raise ReviewError("template_error", "report.unverifiable 项必须为对象")
        try:
            line = f"- {entry['item']}：{entry['reason']}（需补：{entry['required_evidence']}）"
        except KeyError as exc:
            raise ReviewError("template_error", f"unverifiable 项缺字段 {exc}") from None
        if report.get("info_level") == "L1" and entry.get("context_provided") is True:
            line += "【用户自报，未验证】"
        lines.append(line)
    return "\n".join(lines)


def _render_summary_line(report: dict) -> str:
    summary = report["summary"]
    if not isinstance(summary, dict):
        raise ReviewError("template_error", "report.summary 必须为对象")
    try:
        return (
            f"trades={summary['trades']} findings={summary['findings']} "
            f"pass={summary['pass']} fail={summary['fail']} "
            f"unknown={summary['unknown']} na={summary['na']} "
            f"grade={report['grade']}"
        )
    except KeyError as exc:
        raise ReviewError("template_error", f"summary 缺字段 {exc}") from None


def _render_trades_table(report: dict) -> str:
    trades = report["trades"]
    if not isinstance(trades, list):
        raise ReviewError("template_error", "report.trades 必须为数组")
    if not trades:
        return "（无已平仓交易）"
    header = (
        "| trade_id | symbol | side | entry_time | exit_time | entry_price | exit_price "
        "| quantity | stop_price | fees | pnl_usd | r_multiple | flags |"
    )
    separator = "|" + "|".join(["---"] * 13) + "|"
    lines = [header, separator]
    notes = []
    for trade in trades:
        if not isinstance(trade, dict):
            raise ReviewError("template_error", "trades 项必须为对象")
        try:
            flags = trade["flags"] or []
            flag_text = ",".join(str(x) for x in flags) if flags else EM_DASH
            row = [
                str(trade["trade_id"]),
                str(trade["symbol"]),
                str(trade["side"]),
                str(trade["entry_time"]),
                str(trade["exit_time"]),
                _fmt_price(trade["entry_price"]),
                _fmt_price(trade["exit_price"]),
                str(int(trade["quantity"])),
                _fmt_price(trade["stop_price"]),
                _fmt_money(trade["fees"]),
                _fmt_money(trade["pnl_usd"]),
                _fmt_r(trade["r_multiple"]),
                flag_text,
            ]
        except (KeyError, TypeError, ValueError) as exc:
            raise ReviewError("template_error", f"trades 缺字段或类型错误: {exc}") from None
        lines.append("| " + " | ".join(row) + " |")
        if trade["r_multiple"] is None:
            notes.append(
                f"注：交易 {trade['trade_id']} 缺少初始止损（stop_price 渲染为 {EM_DASH}）"
                f"或风险距离无效，r_multiple 渲染为 {EM_DASH}，不得反推。"
            )
    if notes:
        lines.append("")
        lines.extend(notes)
    return "\n".join(lines)


def _render_findings_table(report: dict) -> str:
    findings = report["findings"]
    if not isinstance(findings, list):
        raise ReviewError("template_error", "report.findings 必须为数组")
    lines = ["| rule_id | status | evidence_level | evidence | 引用 |", "|---|---|---|---|---|"]
    for finding in findings:
        if not isinstance(finding, dict):
            raise ReviewError("template_error", "findings 项必须为对象")
        try:
            evidence = str(finding["evidence"]).replace("|", "\\|").replace("\n", " ")
            cite_count = len(finding.get("citations") or [])
            lines.append(
                f"| {finding['rule_id']} | {finding['status']} | {finding['evidence_level']} "
                f"| {evidence} | {cite_count} 条 |"
            )
        except KeyError as exc:
            raise ReviewError("template_error", f"finding 缺字段 {exc}") from None
    return "\n".join(lines)


def _render_unknown_evidence_list(report: dict) -> str:
    findings = report["findings"]
    if not isinstance(findings, list):
        raise ReviewError("template_error", "report.findings 必须为数组")
    lines = []
    for finding in findings:
        if isinstance(finding, dict) and finding.get("status") == "unknown":
            needs = finding.get("needs")
            if not isinstance(needs, str) or not needs.strip():
                raise ReviewError(
                    "template_error",
                    f"unknown finding {finding.get('rule_id')} 缺 needs",
                )
            lines.append(f"- {finding['rule_id']}（{finding['evidence_level']}）：{needs}")
    return "\n".join(lines) if lines else "（无）"


def _render_next_checklist(report: dict) -> str:
    findings = report["findings"]
    if not isinstance(findings, list):
        raise ReviewError("template_error", "report.findings 必须为数组")
    lines = []
    for finding in findings:
        if isinstance(finding, dict) and finding.get("status") == "unknown":
            lines.append(f"- [ ] {finding['rule_id']}：{finding.get('required_evidence', '')}")
    return "\n".join(lines) if lines else "（无）"


def _render_context_section(report: dict) -> str:
    if report.get("info_level") != "L1":
        return "未提供用户上下文（L0）。"
    assessment = report.get("context_assessment")
    if not isinstance(assessment, dict):
        raise ReviewError("template_error", "L1 报告缺 context_assessment")

    def _bool_text(value) -> str:
        if value is True:
            return "true"
        if value is False:
            return "false"
        return EM_DASH

    def _text(value) -> str:
        return EM_DASH if value is None else str(value)

    provided = assessment.get("provided_fields") or []
    lines = [
        "user_reported=true、verified=false：以上上下文均为用户自报，未经独立验证。",
        "",
        "- provided_fields：" + (", ".join(str(x) for x in provided) if provided else EM_DASH),
        "- in_plan：" + _bool_text(assessment.get("in_plan")),
        "- stop_preset：" + _bool_text(assessment.get("stop_preset")),
        "- premarket_scenario：" + _text(assessment.get("premarket_scenario")),
        "- notes：" + _text(assessment.get("notes")),
    ]
    return "\n".join(lines)


def render_markdown(report, template_path=None) -> str:
    """用 ``templates/entry-review.md`` 渲染报告 dict（纯函数，不写文件）。

    模板仅支持 ``{{name}}`` 整词替换，无逻辑/循环/条件；未知占位符、模板缺失、
    报告缺键 → ``ReviewError(code="template_error")``。输出以 ``\\n`` 结尾。
    """
    path = Path(template_path) if template_path is not None else _default_template_path()
    try:
        template = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ReviewError("template_error", f"无法读取模板文件: {exc}") from None

    names = re.findall(r"\{\{([^{}]*)\}\}", template)
    for name in names:
        if name not in KNOWN_PLACEHOLDERS:
            raise ReviewError("template_error", f"未知占位符: {{{{{name}}}}}")

    _require_report_keys(report)

    for key in ("info_level", "info_level_notice", "market_data_notice", "disclaimer", "grade", "grade_reason"):
        if not isinstance(report[key], str):
            raise ReviewError("template_error", f"report.{key} 必须为字符串")

    values = {
        "info_level": report["info_level"],
        "info_level_notice": report["info_level_notice"],
        "market_data_notice": report["market_data_notice"],
        "disclaimer": report["disclaimer"],
        "grade": report["grade"],
        "grade_reason": report["grade_reason"],
        "summary_line": _render_summary_line(report),
        "unverifiable_list": _render_unverifiable_list(report),
        "context_section": _render_context_section(report),
        "trades_table": _render_trades_table(report),
        "findings_table": _render_findings_table(report),
        "unknown_evidence_list": _render_unknown_evidence_list(report),
        "next_checklist": _render_next_checklist(report),
        "title": TITLE_TEXT,
    }

    def _replace(match: re.Match) -> str:
        return values[match.group(1)]

    rendered = re.sub(r"\{\{([^{}]*)\}\}", _replace, template)
    if not rendered.endswith("\n"):
        rendered += "\n"
    return rendered


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python3 -m premise_distill.review.entry_review",
        description="进场分析规则引擎（L0/L1）与报告渲染（仅供学习研究，不构成投资建议）。",
    )
    parser.add_argument("--ledger", required=True, help="交割单文件路径（.csv 或 .xlsx）")
    parser.add_argument("--context", default=None, help="L1 用户上下文 JSON 文件路径（内容必须是对象）")
    parser.add_argument(
        "--format",
        choices=["auto", "csv", "xlsx"],
        default="auto",
        help="交割单格式（默认 auto，按扩展名判定）",
    )
    parser.add_argument("--out-json", default=None, help="报告 JSON 输出路径")
    parser.add_argument("--out-md", default=None, help="Markdown 报告输出路径")
    parser.add_argument("--rubric", default=None, help="规则库 JSON 路径（默认仓库内 a-plus-rubric.json）")
    parser.add_argument("--template", default=None, help="Markdown 模板路径（默认 templates/entry-review.md）")
    return parser


def main(argv=None) -> int:
    from premise_distill.ledger import LedgerError, parse_ledger

    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        context = None
        if args.context is not None:
            try:
                raw = Path(args.context).read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError) as exc:
                raise ReviewError("bad_context", f"无法读取 --context 文件: {exc}") from None
            try:
                parsed = json.loads(raw)
            except (ValueError, TypeError) as exc:
                raise ReviewError("bad_context", f"--context 不是合法 JSON: {exc}") from None
            if not isinstance(parsed, dict):
                raise ReviewError("bad_context", "--context 内容必须是 JSON 对象")
            context = parsed

        doc = parse_ledger(args.ledger, fmt=args.format)
        report = review_entry(doc, context, rubric_path=args.rubric)
        markdown = render_markdown(report, template_path=args.template)

        if args.out_json:
            out_json = Path(args.out_json)
            out_json.write_text(
                json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
                newline="\n",
            )
        if args.out_md:
            out_md = Path(args.out_md)
            out_md.write_text(markdown, encoding="utf-8", newline="\n")
            summary = report["summary"]
            print(
                f"info_level={report['info_level']} grade={report['grade']} "
                f"findings={summary['findings']} pass={summary['pass']} fail={summary['fail']} "
                f"unknown={summary['unknown']} na={summary['na']}"
            )
        else:
            sys.stdout.write(markdown)
        return 0
    except (ReviewError, LedgerError) as exc:
        print(f"ERROR: {exc.code}: {exc.detail}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
