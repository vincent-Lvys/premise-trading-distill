"""历史复盘（L0 记录层 / L2 本地 OHLCV 行情）报告引擎与 Markdown 渲染。

L0（Iteration 6 / REQ-20261229-06 §4 冻结契约）：只读本地规则库与交割单解析结果
（``premise_distill.ledger.parse_ledger``），``ohlcv=None`` 时输出与 v0.1.0 逐字节
一致；L2（Iteration 10 / REQ-20261229-10 §4 冻结契约）：``ohlcv=<适配器>`` 时在 L0
字段基础上追加 ``market_data``（工程实现行情特征，非规则判定）。

本模块不联网、不调用 LLM、不写文件（CLI 的 ``--out-json`` / ``--out-md`` 除外）。
仅使用 Python 标准库与 ``premise_distill`` 包内模块。

边界：
- L0 报告声明 ``info_level="L0"``、``market_data_read=false``、``未读取行情``；
- L2 报告声明 ``info_level="L2"``、``market_data_read=true``，所有行情读取经
  ``visible_bars(bars, as_of)`` 截断（仅保留 ``timestamp <= as_of`` 的 bars，防未来函数）；
  行情特征标 ``engineering_implementation``，不是规则判定、不是小新神原文引用；
- ``review_history`` 不接受 L1 用户上下文（``context`` 非 None → ``bad_context``）；
  ``ohlcv`` 非 None 且不是可用适配器 → ``bad_ohlcv``（``l2_not_supported`` 为历史/保留码，
  不再抛出）；
- ``did_right`` / ``did_wrong`` 只依据记录层字段（``stop_price``、``r_multiple`` 是否为
  null、``flags``），不读取盈亏数值或 R 倍数正负，也不因行情特征改变，禁止以盈亏倒推；
- ``OHLCVAdapter`` 冻结 v0.2 适配接口。

本报告仅供学习研究，不构成投资建议。
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Protocol, runtime_checkable

from premise_distill.ledger import LedgerError, parse_ledger
from premise_distill.review.ohlcv import (
    DEFAULT_MULTIPLIERS,
    ROOT_SYMBOLS,
    CsvOHLCVAdapter,
    symbol_root,
)

__all__ = [
    "review_history",
    "render_history_markdown",
    "HistoryReviewError",
    "visible_bars",
    "OHLCVAdapter",
    "main",
]

# ---------------------------------------------------------------------------
# 常量（REQ §4 冻结）
# ---------------------------------------------------------------------------

REPORT_SCHEMA_VERSION = "1.0"
REPORT_TYPE = "history-review"

# 冻结的 38 条 rule_id（与 rubric 集合完全一致；顺序用于确定性校验）
FROZEN_RULE_IDS = (
    "AF-1", "AF-2", "AF-3", "AF-4", "AF-5", "AF-6", "AF-7",
    "LQ-1", "LQ-2", "LQ-3", "LQ-4", "LQ-5", "LQ-6", "LQ-7",
    "TIER-A+", "TIER-A-", "TIER-B",
    "IFVG-1", "IFVG-2", "IFVG-3", "IFVG-4", "IFVG-5",
    "CISD-1", "CISD-2", "CISD-3", "CISD-4", "CISD-5",
    "RISK-1", "RISK-2", "RISK-3", "RISK-4", "RISK-5", "RISK-6",
    "REVIEW-1", "REVIEW-2", "REVIEW-3", "REVIEW-4", "REVIEW-5",
)

# 复盘对照的 5 条规则（冻结顺序）
REVIEW_RULE_IDS = ("REVIEW-1", "REVIEW-2", "REVIEW-3", "REVIEW-4", "REVIEW-5")

# §4.2 冻结文本常量
TITLE_TEXT = "历史复盘报告（history-review）"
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

# REQ-20261229-10 §4.2 / §4.4 冻结文本常量
INFO_LEVEL_NOTICE_L2 = "本报告信息级别为 L2：在 L0 记录层字段基础上，读取本地 OHLCV 行情并输出工程实现（engineering_implementation）行情特征；行情特征不代表规则判定，不改变 rule_comparison / did_right / did_wrong / to_confirm 状态，所有行情读取经 visible_bars(as_of) 截断（防未来函数），HTF/DOL/清扫/位移/IFVG/CISD 等仍需人工判断或素材未覆盖。"
MARKET_DATA_NOTICE_L2 = "已读取本地 OHLCV 行情（L2）：行情来源与覆盖见 market_data；行情特征仅作事实证据（engineering_implementation），不判断入场质量或行情方向，不输出交易指令，HTF/DOL/清扫/位移/IFVG/CISD 等仍需人工判断或素材未覆盖。"
OHLCV_NOTICE_L2 = "L2 已启用本地 OHLCV 行情读取（CsvOHLCVAdapter 或注入的 OHLCVAdapter 实现）：所有行情读取经 visible_bars(as_of=...) 截断（仅保留 timestamp <= as_of 的 bars，防未来函数）；行情特征标 engineering_implementation，不是规则引用。"
NOT_RULE_CITATION_TEXT = "工程实现特征：不是规则判定，不是小新神原文引用，不改变 rule_comparison / did_right / did_wrong / to_confirm 状态。"
LABEL_ENGINEERING = "engineering_implementation"
AS_OF_RULE_TEXT = "每笔已平仓交易 as_of=exit_time，查询 start=floor_min(entry_time)、end=as_of；每个未平仓持仓先以 start=floor_min(entry_time)、end=as_of=9999-12-31T23:59:59Z 查询，取 [floor_min(entry_time), 数据末] 最后一根可见 bar 的 timestamp 作为该持仓 as_of（无 bar 则 as_of=null）；所有返回 bars 一律经 visible_bars(bars, as_of) 截断（仅保留 timestamp <= as_of 的 bars）；symbol 无法匹配 root 或 root 未配置时不调用适配器，记为 no_data。"
NO_DATA_REASONS = ["root_unknown", "root_not_configured", "no_bars"]
LIMITATIONS = ["行情特征为工程实现（engineering_implementation），不是小新神原文规则引用，也不是规则判定。", "HTF 方向与偏见、DOL、流动性清扫、位移、IFVG/CISD、SMT、HTF PDA、盘前情景等语料口径仍需人工判断或素材未覆盖，本报告不自动判定。", "MFE/MAE 的 inclusive 为近似上界（含入场 bar 与出场 bar 的整根高低），interior 为严格下界（不含入场 bar 与出场 bar）；两者都不是成交时点可实现的精确值。", "未复权连续合约：主力切换日可能产生价格跳空，MFE/MAE 与 bar 区间核对可能受换月影响。", "数据缺口不计入可核项：窗口内缺失的 1 分钟 bar 计入 missing_minutes，不插值、不补 bar；缺口分钟的成交 bar_found=false。", "本报告不按盈亏或行情特征倒推 did_right / did_wrong / to_confirm，不输出 A+/A-/B 档位或交易指令。", "成交量仅作展示，不做异常判定；不校验 tick 规则与撮合细节。", "真实成交滑点、盘前情景与计划执行仍需对账单与人工复盘，行情特征不替代对账单。", "行情来源为本地 CSV 或注入的适配器；本报告不联网、不调用 LLM，market_data 不含文件路径。", "不做跨品种（SMT）对比；每个 symbol 只按其 root 匹配行情数据。", "时间口径为 UTC；交易所时区、半日市与休市日历不做推断，仅以数据中的 bar 为准。", "行情特征只是历史事实的工程实现，不是对未来走势的判断，也不构成投资建议。"]

RULE_NOTE_RECORD_FACT = "记录层事实（非规则判定）"
RULE_NOTE_UNVERIFIABLE = "记录层无法验证（非规则判定）"

EM_DASH = "\u2014"
FULLWIDTH_BAR = "\uff5c"  # ｜

# §4.5.1 / §4.5.3 项键
RECORD_ITEM_KEYS = (
    "item", "trade_id", "rule_id", "evidence", "evidence_level", "citations", "rule_note",
)
TO_CONFIRM_KEYS = (
    "item", "trade_id", "rule_id", "rule_note", "evidence",
    "evidence_level", "citations", "needs", "required_evidence",
)
TIMELINE_KEYS = (
    "time", "event_type", "trade_id", "symbol", "side", "price",
    "quantity", "stop_price", "pnl_usd", "r_multiple", "note",
)
RULE_COMPARISON_KEYS = (
    "rule_id", "category", "rule_strength", "decision_eligible", "claim", "status",
    "evidence_level", "evidence", "citations", "required_evidence", "needs",
)
REVIEW_QUESTION_KEYS = (
    "question_id", "section", "question", "source_rule_ids", "citations",
    "status", "evidence_level", "needs",
)
UNVERIFIABLE_KEYS = ("item", "reason", "required_evidence")
NEXT_CHECKLIST_KEYS = ("item", "rule_id", "citation", "why")
OHLCV_INTERFACE_KEYS = (
    "supported", "version", "no_lookahead_required",
    "adapter_protocol", "visible_bars_function", "notice",
)
PERIOD_KEYS = (
    "start", "end", "filter_field", "inclusive",
    "matched_trades", "total_trades", "matched_open_positions", "total_open_positions",
)
SUMMARY_KEYS = (
    "trades", "open_positions", "timeline_events", "rule_comparison",
    "pass", "fail", "unknown", "na", "did_right", "did_wrong", "to_confirm",
    "review_questions", "unverifiable", "next_checklist",
    "r_defined", "r_undefined", "fees_usd", "net_pnl_usd",
)
TOP_LEVEL_KEYS = (
    "schema_version", "report_type", "info_level", "info_level_notice",
    "market_data_read", "market_data_notice", "disclaimer", "period", "summary",
    "timeline", "rule_comparison", "did_right", "did_wrong", "to_confirm",
    "review_questions", "next_checklist", "unverifiable", "ohlcv_interface",
    "trades", "open_positions",
)

# §4.1.1 trade 校验键（与 entry_review 相同口径）
REQUIRED_TRADE_KEYS = (
    "trade_id", "symbol", "side", "entry_time", "exit_time",
    "entry_price", "exit_price", "quantity", "stop_price", "fees",
    "pnl_usd", "r_multiple", "fills", "flags",
)
# open_position 渲染/过滤所需键（parse_ledger 输出齐全）
REQUIRED_OPEN_POSITION_KEYS = (
    "symbol", "side", "entry_time", "entry_price", "quantity", "stop_price",
)

# §4.7 固定 9 项无法验证项（item, required_evidence）
UNVERIFIABLE_ITEMS = (
    ("HTF 方向与偏见（4H/1H 同向）", "4H 与 1H 图表/盘前 HTF 偏见记录"),
    ("DOL（流动性目标）位置与距离", "外部 DOL 标注与现价距离/剩余空间"),
    ("流动性清扫", "被清扫的流动性位置与清扫 K 线"),
    ("位移（displacement）", "位移段 K 线与 FVG"),
    ("入场模型（IFVG/CISD）与实体收盘确认", "入场周期 K 线收盘与 IFVG/CISD 确认位"),
    ("SMT（ES/NQ 相对强弱）", "ES/NQ 同步对比"),
    ("HTF PDA / 前方反向 PDA", "HTF PDA 标注与反向 PDA"),
    ("盘前情景与计划执行", "盘前情景与计划记录"),
    ("真实成交滑点与对账单级费用", "对账单与行情数据"),
)
UNVERIFIABLE_REASON = "交割单未记录该信息，且未读取行情，无法验证。"

# §4.6 复盘问题冻结表（Q1–Q8；引用为 rubric 既有 citations 的四字段精确子集）
# 每条 citation 元组为 (source_id, locator, quote)，file 从 rubric 原样取回。
REVIEW_QUESTION_SPECS = (
    {
        "question_id": "Q1",
        "section": "§10.1",
        "question": "上周的高周期前提是什么？价格最终走了哪条路径？",
        "source_rule_ids": ["REVIEW-2"],
        "citations": (
            ("XS-BOOK-10", "§10.1 L15-L15", "上周的高周期前提是什么？"),
        ),
        "needs": "需用户补充周复盘记录：上周 HTF 前提与价格实际路径。",
    },
    {
        "question_id": "Q2",
        "section": "§10.1",
        "question": "哪些交易是系统内？哪些交易是系统外？系统外为何发生？",
        "source_rule_ids": ["REVIEW-2"],
        "citations": (
            ("XS-BOOK-10", "§10.1 L16-L16", "哪些交易是系统内？哪些是系统外？"),
        ),
        "needs": "需用户补充周复盘记录：系统内/系统外交易清单与系统外原因。",
    },
    {
        "question_id": "Q3",
        "section": "§10.1",
        "question": "下周的三种情景是什么？先扫上 / 先扫下各自怎么做？",
        "source_rule_ids": ["REVIEW-2"],
        "citations": (
            ("XS-BOOK-10", "§10.1 L17-L17", "下周的三种情景是什么？"),
        ),
        "needs": "需用户补充下周三种情景计划与先扫上/先扫下的应对。",
    },
    {
        "question_id": "Q4",
        "section": "§10.2",
        "question": "大周期分析：偏见是怎么建立的？",
        "source_rule_ids": ["REVIEW-4"],
        "citations": (
            ("XS-V14", "[00:46:31] @char:23–46", "你需要包含进去自己的大周期的分析如何建立的偏见"),
            ("XS-BOOK-10", "§10.2 L63-L63", "大周期分析：偏见是怎么建立的？"),
        ),
        "needs": "需用户补充复盘文本：大周期偏见如何建立。",
    },
    {
        "question_id": "Q5",
        "section": "§10.2",
        "question": "你是如何把大周期偏见运用到小周期里面去的？",
        "source_rule_ids": ["REVIEW-4"],
        "citations": (
            ("XS-V14", "[00:46:31] @char:59–75", "你是如何把它运用到小周期里面去的"),
        ),
        "needs": "需用户补充复盘文本：大周期偏见如何应用到小周期。",
    },
    {
        "question_id": "Q6",
        "section": "§10.2",
        "question": "为什么在这个位置入场？",
        "source_rule_ids": ["REVIEW-4"],
        "citations": (
            ("XS-BOOK-10", "§10.2 L65-L65", "为什么在这个位置入场？"),
        ),
        "needs": "需用户补充复盘文本：为何在此位置入场。",
    },
    {
        "question_id": "Q7",
        "section": "§10.2",
        "question": "止损理由是什么？问题出在哪里？",
        "source_rule_ids": ["REVIEW-4"],
        "citations": (
            ("XS-V14", "[00:46:31] @char:7–23", "你都不可能只是只是写着一两句话的"),
            ("XS-V14", "[00:46:58] @char:90–102", "赚钱的单子不代表你做的好"),
        ),
        "needs": "需用户补充复盘文本：止损理由与问题出在哪里。",
    },
    {
        "question_id": "Q8",
        "section": "§10.2",
        "question": "持仓过程中的情绪与管理如何？有没有可以改进的地方？",
        "source_rule_ids": ["REVIEW-4"],
        "citations": (
            ("XS-V14", "[00:46:58] @char:49–59", "有没有可以改进的地方"),
            ("XS-V14", "[00:46:58] @char:36–47", "然后记录一下自己的情绪"),
        ),
        "needs": "需用户补充复盘文本：持仓过程中的情绪、管理与改进项。",
    },
)

# §4.5.3 第 10–12 项（REVIEW-1 / REVIEW-3 / REVIEW-4）
RULE_TO_CONFIRM_ITEMS = (
    (
        "REVIEW-1",
        "每日复盘五步框架（流动性地图 → 开盘操纵 → 反转与进场模型 → 假想交易管理 → 结果与 Delivery 评分）是否完成",
        "记录层（L0）仅含交割单字段，未读取行情，无法验证「每日复盘五步框架」是否完成",
    ),
    (
        "REVIEW-3",
        "复盘是否基于价格实际反应，而不是给价格写剧本",
        "记录层（L0）仅含交割单字段，未读取行情，无法验证复盘是否基于价格实际反应",
    ),
    (
        "REVIEW-4",
        "复盘文本是否写全《课本》§10.2 合格复盘最低要求（见 review_questions Q4–Q8）",
        "记录层（L0）仅含交割单字段，未读取行情，无法验证复盘文本是否写全《课本》§10.2 合格复盘最低要求",
    ),
)

# §4.9 冻结的 17 个模板占位符
KNOWN_PLACEHOLDERS = (
    "title",
    "info_level",
    "market_data_notice",
    "period_line",
    "info_level_notice",
    "disclaimer",
    "summary_line",
    "period_summary",
    "timeline_table",
    "rule_comparison_table",
    "did_right_list",
    "did_wrong_list",
    "to_confirm_list",
    "review_questions",
    "unverifiable_list",
    "next_checklist",
    "ohlcv_section",
)

# REQ-20261229-10 §4.5 冻结的 8 个 L2 模板占位符（顺序冻结）
L2_PLACEHOLDERS = (
    "market_data_source_line",
    "market_data_as_of_rule",
    "market_data_coverage_table",
    "market_data_features_table",
    "market_data_inclusive_table",
    "market_data_interior_table",
    "market_data_fill_checks_table",
    "market_data_limitations",
)
ALL_PLACEHOLDERS = KNOWN_PLACEHOLDERS + L2_PLACEHOLDERS

# REQ-20261229-10 §4.4 冻结键集合与键序
MARKET_DATA_KEYS = (
    "enabled", "source", "label", "no_lookahead", "as_of_rule",
    "summary", "coverage", "limitations", "features",
)
MARKET_SUMMARY_KEYS = (
    "features_total", "computed", "no_data", "trades", "open_positions",
    "fill_checks_total", "fill_checks_bar_found", "fill_checks_in_range",
)
MARKET_COVERAGE_KEYS = (
    "root", "symbols", "data_start", "data_end", "bars_used",
    "features", "computed", "no_data",
)
MARKET_FEATURE_KEYS = (
    "feature_id", "kind", "trade_id", "position_id", "symbol", "root", "side",
    "status", "no_data_reason", "as_of", "entry_time", "entry_price", "exit_time",
    "multiplier", "label", "not_rule_citation", "window", "fill_bar_checks", "excursion",
)
MARKET_WINDOW_KEYS = ("first_bar", "last_bar", "bars", "minutes_span", "missing_minutes")
FILL_CHECK_KEYS = (
    "fill_id", "action", "time", "price", "bar_timestamp", "bar_found",
    "bar_low", "bar_high", "in_range", "bar_range_position",
)
EXCURSION_KEYS = (
    "bars", "min_low", "max_high", "mfe_points", "mae_points", "mfe_usd", "mae_usd",
)

# 行情方向词零容忍：本模块不出现任何无依据的方向性描述（词表不在此写死）。

_UTC_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$")
_PLACEHOLDER_RE = re.compile(r"\{\{([^{}]*)\}\}")


# ---------------------------------------------------------------------------
# 错误类型
# ---------------------------------------------------------------------------


class HistoryReviewError(ValueError):
    """历史复盘 / 渲染错误。

    ``code`` 取值：``bad_context``、``l2_not_supported``（历史/保留错误码，
    ``review_history`` 不再抛出）、``bad_period``、``bad_ledger_data``、
    ``bad_rubric``、``template_error``、``bad_ohlcv``。
    """

    def __init__(self, code: str, detail: str) -> None:
        self.code = code
        self.detail = detail
        super().__init__(f"{code}: {detail}")


# ---------------------------------------------------------------------------
# 通用校验工具
# ---------------------------------------------------------------------------


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_canonical_utc(value) -> bool:
    """是否为规范 UTC 时间串 YYYY-MM-DDTHH:MM:SSZ 且为真实日历时间。"""
    if not isinstance(value, str) or not _UTC_RE.fullmatch(value):
        return False
    try:
        datetime(
            int(value[0:4]),
            int(value[5:7]),
            int(value[8:10]),
            int(value[11:13]),
            int(value[14:16]),
            int(value[17:19]),
        )
    except ValueError:
        return False
    return True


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
    # 标准 src 布局：<root>/src/premise_distill/review/history_review.py
    return here.parents[3]


def _default_rubric_path() -> Path:
    return _repo_root() / "knowledge" / "rules" / "a-plus-rubric.json"


def _default_template_path() -> Path:
    return _repo_root() / "templates" / "history-review.md"


def _default_l2_template_path() -> Path:
    return _repo_root() / "templates" / "history-review-l2.md"


# ---------------------------------------------------------------------------
# Rubric 加载与校验
# ---------------------------------------------------------------------------


def _load_rubric(rubric_path) -> list:
    """读取并校验规则库；任何异常 → HistoryReviewError(code="bad_rubric")。"""
    path = Path(rubric_path) if rubric_path is not None else _default_rubric_path()
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise HistoryReviewError("bad_rubric", f"无法读取规则库文件: {exc}") from None
    try:
        doc = json.loads(text)
    except (ValueError, TypeError) as exc:
        raise HistoryReviewError("bad_rubric", f"规则库 JSON 无法解析: {exc}") from None
    if not isinstance(doc, dict):
        raise HistoryReviewError("bad_rubric", "规则库顶层必须是 JSON 对象")
    rules = doc.get("rules")
    if not isinstance(rules, list) or len(rules) != 38:
        got = len(rules) if isinstance(rules, list) else type(rules).__name__
        raise HistoryReviewError("bad_rubric", f"rules 必须为 38 条规则，实得 {got}")

    seen_ids = []
    for idx, rule in enumerate(rules):
        if not isinstance(rule, dict):
            raise HistoryReviewError("bad_rubric", f"第 {idx + 1} 条规则不是对象")
        rid = rule.get("rule_id")
        if not isinstance(rid, str) or not rid.strip():
            raise HistoryReviewError("bad_rubric", f"第 {idx + 1} 条规则缺 rule_id")
        for key in ("category", "rule_strength", "required_evidence", "claim"):
            if not isinstance(rule.get(key), str) or not rule[key].strip():
                raise HistoryReviewError("bad_rubric", f"{rid} 缺必需字段 {key}")
        if rule["rule_strength"] not in ("硬性", "建议", "主观"):
            raise HistoryReviewError(
                "bad_rubric", f"{rid} rule_strength 非法: {rule['rule_strength']}"
            )
        if not isinstance(rule.get("decision_eligible"), bool):
            raise HistoryReviewError("bad_rubric", f"{rid} decision_eligible 必须为布尔值")
        cites = rule.get("citations")
        if not isinstance(cites, list) or not cites:
            raise HistoryReviewError("bad_rubric", f"{rid} 缺 citations")
        for c in cites:
            if not isinstance(c, dict) or set(c.keys()) != {
                "source_id", "file", "locator", "quote"
            }:
                raise HistoryReviewError("bad_rubric", f"{rid} citation 必须为四字段对象")
            for field in ("source_id", "file", "locator", "quote"):
                if not isinstance(c[field], str) or not c[field].strip():
                    raise HistoryReviewError("bad_rubric", f"{rid} citation 缺 {field}")
            if len(c["quote"]) > 120:
                raise HistoryReviewError("bad_rubric", f"{rid} citation quote 超过 120 字符")
        seen_ids.append(rid)

    if len(set(seen_ids)) != 38 or set(seen_ids) != set(FROZEN_RULE_IDS):
        missing = sorted(set(FROZEN_RULE_IDS) - set(seen_ids))
        extra = sorted(set(seen_ids) - set(FROZEN_RULE_IDS))
        raise HistoryReviewError(
            "bad_rubric",
            f"rule_id 集合与冻结 38 条不一致（缺 {missing}，多 {extra}，重复 {len(seen_ids) - len(set(seen_ids))}）",
        )

    rules_by_id = {rule["rule_id"]: rule for rule in rules}
    _validate_frozen_question_citations(rules_by_id)
    return rules


def _validate_frozen_question_citations(rules_by_id: dict) -> None:
    """复盘问题冻结引用必须是 rubric 既有 citations（四字段完全相等）。"""
    for spec in REVIEW_QUESTION_SPECS:
        for rule_id in spec["source_rule_ids"]:
            rule = rules_by_id.get(rule_id)
            if not isinstance(rule, dict):
                raise HistoryReviewError("bad_rubric", f"规则库缺少 {rule_id}")
            pool = rule.get("citations") or []
            for source_id, locator, quote in spec["citations"]:
                found = any(
                    c.get("source_id") == source_id
                    and c.get("locator") == locator
                    and c.get("quote") == quote
                    for c in pool
                    if isinstance(c, dict)
                )
                if not found:
                    raise HistoryReviewError(
                        "bad_rubric",
                        f"{rule_id} 的既有 citations 缺少冻结引用 {source_id} {locator}",
                    )


def _copy_citation(cite: dict) -> dict:
    return {
        "source_id": cite["source_id"],
        "file": cite["file"],
        "locator": cite["locator"],
        "quote": cite["quote"],
    }


def _pick_citations(rule: dict) -> list:
    """取 rubric 该规则既有 citations 的前 2 条（四字段完全相等，不新增不改写）。"""
    return [_copy_citation(cite) for cite in rule["citations"][:2]]


def _find_question_citation(rule: dict, source_id: str, locator: str, quote: str) -> dict:
    for cite in rule["citations"]:
        if (
            cite["source_id"] == source_id
            and cite["locator"] == locator
            and cite["quote"] == quote
        ):
            return _copy_citation(cite)
    raise HistoryReviewError(
        "bad_rubric", f"{rule['rule_id']} 的既有 citations 缺少冻结引用 {source_id} {locator}"
    )


# ---------------------------------------------------------------------------
# Ledger 输入解析与校验
# ---------------------------------------------------------------------------


def _validate_trade(trade, index: int) -> None:
    if not isinstance(trade, dict):
        raise HistoryReviewError("bad_ledger_data", f"第 {index + 1} 笔 trade 不是对象")
    missing = [k for k in REQUIRED_TRADE_KEYS if k not in trade]
    if missing:
        raise HistoryReviewError("bad_ledger_data", f"第 {index + 1} 笔 trade 缺字段 {missing}")
    for key in ("trade_id", "symbol", "side", "entry_time", "exit_time"):
        if not isinstance(trade[key], str):
            raise HistoryReviewError(
                "bad_ledger_data", f"第 {index + 1} 笔 trade 的 {key} 必须为字符串"
            )
    for key in ("entry_price", "exit_price", "fees", "pnl_usd"):
        if not _is_number(trade[key]):
            raise HistoryReviewError(
                "bad_ledger_data", f"第 {index + 1} 笔 trade 的 {key} 必须为数值"
            )
    for key in ("stop_price", "r_multiple"):
        if trade[key] is not None and not _is_number(trade[key]):
            raise HistoryReviewError(
                "bad_ledger_data", f"第 {index + 1} 笔 trade 的 {key} 必须为数值或 null"
            )
    if not isinstance(trade["fills"], list):
        raise HistoryReviewError("bad_ledger_data", f"第 {index + 1} 笔 trade 的 fills 必须为数组")
    if not isinstance(trade["flags"], list):
        raise HistoryReviewError("bad_ledger_data", f"第 {index + 1} 笔 trade 的 flags 必须为数组")
    q = trade["quantity"]
    if isinstance(q, bool) or not isinstance(q, int) or q <= 0:
        raise HistoryReviewError(
            "bad_ledger_data", f"第 {index + 1} 笔 trade 的 quantity 必须为正整数"
        )


def _validate_open_position(position, index: int) -> None:
    if not isinstance(position, dict):
        raise HistoryReviewError("bad_ledger_data", f"第 {index + 1} 个 open_position 不是对象")
    missing = [k for k in REQUIRED_OPEN_POSITION_KEYS if k not in position]
    if missing:
        raise HistoryReviewError(
            "bad_ledger_data", f"第 {index + 1} 个 open_position 缺字段 {missing}"
        )
    for key in ("symbol", "side", "entry_time"):
        if not isinstance(position[key], str):
            raise HistoryReviewError(
                "bad_ledger_data", f"第 {index + 1} 个 open_position 的 {key} 必须为字符串"
            )
    if not _is_number(position["entry_price"]):
        raise HistoryReviewError(
            "bad_ledger_data", f"第 {index + 1} 个 open_position 的 entry_price 必须为数值"
        )
    if position["stop_price"] is not None and not _is_number(position["stop_price"]):
        raise HistoryReviewError(
            "bad_ledger_data", f"第 {index + 1} 个 open_position 的 stop_price 必须为数值或 null"
        )
    q = position["quantity"]
    if isinstance(q, bool) or not isinstance(q, int) or q <= 0:
        raise HistoryReviewError(
            "bad_ledger_data", f"第 {index + 1} 个 open_position 的 quantity 必须为正整数"
        )


def _resolve_ledger(source) -> tuple:
    """把三种输入形式归一为 (trades, open_positions)。"""
    if isinstance(source, (str, os.PathLike)):
        doc = parse_ledger(source)
        if not isinstance(doc, dict) or not isinstance(doc.get("trades"), list):
            raise HistoryReviewError("bad_ledger_data", "parse_ledger 返回结构不含 trades 列表")
        trades = doc["trades"]
        open_positions = doc.get("open_positions", [])
        if not isinstance(open_positions, list):
            raise HistoryReviewError("bad_ledger_data", "open_positions 必须为数组")
    elif isinstance(source, dict):
        if not isinstance(source.get("trades"), list):
            raise HistoryReviewError("bad_ledger_data", "dict 输入必须含 trades 数组")
        trades = source["trades"]
        open_positions = source.get("open_positions", [])
        if not isinstance(open_positions, list):
            raise HistoryReviewError("bad_ledger_data", "open_positions 必须为数组")
    elif isinstance(source, list):
        trades = source
        open_positions = []
    else:
        raise HistoryReviewError(
            "bad_ledger_data", f"不支持的 ledger 输入类型: {type(source).__name__}"
        )

    for idx, trade in enumerate(trades):
        _validate_trade(trade, idx)
    for idx, position in enumerate(open_positions):
        _validate_open_position(position, idx)
    return list(trades), list(open_positions)


# ---------------------------------------------------------------------------
# 期间校验与过滤
# ---------------------------------------------------------------------------


def _validate_period_bound(value, field: str):
    if value is None:
        return None
    if not _is_canonical_utc(value):
        raise HistoryReviewError(
            "bad_period",
            f"{field} 必须为规范 UTC 时间串 YYYY-MM-DDTHH:MM:SSZ 且为真实日历时间，实得 {value!r}",
        )
    return value


def _filter_by_entry_time(items: list, start, end) -> list:
    filtered = []
    for item in items:
        entry_time = item["entry_time"]
        if start is not None and entry_time < start:
            continue
        if end is not None and entry_time > end:
            continue
        filtered.append(item)
    return filtered


# ---------------------------------------------------------------------------
# 报告组装
# ---------------------------------------------------------------------------


def _build_unverifiable() -> list:
    return [
        {
            "item": item,
            "reason": UNVERIFIABLE_REASON,
            "required_evidence": required,
        }
        for item, required in UNVERIFIABLE_ITEMS
    ]


def _rule_comparison_evidence(rule_id: str, required: str) -> str:
    if rule_id == "REVIEW-1":
        return (
            "记录层（L0）仅含交割单字段，未读取行情，无法验证「每日复盘五步框架」是否完成；"
            f"需补充：{required}。"
        )
    if rule_id == "REVIEW-2":
        return (
            "规则库标记 status=unverified、decision_eligible=false，不用于判定；"
            "记录层（L0）未读取行情，无法验证《课本》§10.1 周复盘三问的记录；"
            "仅作为 review_questions Q1–Q3 的问题结构引用。"
        )
    if rule_id == "REVIEW-3":
        return (
            "记录层（L0）仅含交割单字段，未读取行情，无法验证复盘是否基于价格实际反应"
            f"而非给价格写剧本；需补充：{required}。"
        )
    if rule_id == "REVIEW-4":
        return (
            "记录层（L0）仅含交割单字段，未读取行情，无法验证复盘文本是否写全"
            f"《课本》§10.2 合格复盘最低要求；需补充：{required}。"
        )
    if rule_id == "REVIEW-5":
        return (
            "记录层（L0）仅含交割单字段，未读取行情，无法验证过程与结果是否分开评价；"
            f"不得以盈亏或 R 倍数倒推；需补充：{required}。"
        )
    raise HistoryReviewError("bad_rubric", f"非复盘规则: {rule_id}")


def _build_rule_comparison(rules_by_id: dict) -> list:
    items = []
    for rule_id in REVIEW_RULE_IDS:
        rule = rules_by_id.get(rule_id)
        if not isinstance(rule, dict):
            raise HistoryReviewError("bad_rubric", f"规则库缺少 {rule_id}")
        required = rule["required_evidence"]
        items.append(
            {
                "rule_id": rule_id,
                "category": rule["category"],
                "rule_strength": rule["rule_strength"],
                "decision_eligible": rule["decision_eligible"],
                "claim": rule["claim"],
                "status": "unknown",
                "evidence_level": "unverifiable",
                "evidence": _rule_comparison_evidence(rule_id, required),
                "citations": _pick_citations(rule),
                "required_evidence": required,
                "needs": "需补充：" + required,
            }
        )
    return items


def _build_review_questions(rules_by_id: dict) -> list:
    questions = []
    for spec in REVIEW_QUESTION_SPECS:
        rule_id = spec["source_rule_ids"][0]
        rule = rules_by_id.get(rule_id)
        if not isinstance(rule, dict):
            raise HistoryReviewError("bad_rubric", f"规则库缺少 {rule_id}")
        citations = [
            _find_question_citation(rule, source_id, locator, quote)
            for source_id, locator, quote in spec["citations"]
        ]
        questions.append(
            {
                "question_id": spec["question_id"],
                "section": spec["section"],
                "question": spec["question"],
                "source_rule_ids": list(spec["source_rule_ids"]),
                "citations": citations,
                "status": "to_confirm",
                "evidence_level": "unverifiable",
                "needs": spec["needs"],
            }
        )
    return questions


def _build_next_checklist(unverifiable: list, review_questions: list) -> list:
    items = []
    for entry in unverifiable:
        items.append(
            {
                "item": f"补齐证据：{entry['item']}（需：{entry['required_evidence']}）",
                "rule_id": None,
                "citation": None,
                "why": "L0 记录层无法验证，下次复盘前补充对应证据后再核对（非交易指令，仅供复盘）。",
            }
        )
    for question in review_questions:
        items.append(
            {
                "item": f"{question['question_id']}：{question['question']}",
                "rule_id": question["source_rule_ids"][0],
                "citation": _copy_citation(question["citations"][0]),
                "why": (
                    f"复盘问题（{question['section']} 对照），"
                    "需在复盘文本中作答（非交易指令，仅供复盘）。"
                ),
            }
        )
    return items


def _build_timeline(trades: list, open_positions: list) -> list:
    events = []
    for trade in trades:
        events.append(
            {
                "time": trade["entry_time"],
                "event_type": "entry",
                "trade_id": trade["trade_id"],
                "symbol": trade["symbol"],
                "side": trade["side"],
                "price": trade["entry_price"],
                "quantity": trade["quantity"],
                "stop_price": trade["stop_price"],
                "pnl_usd": None,
                "r_multiple": None,
                "note": "入场（记录层加权均价）",
            }
        )
        events.append(
            {
                "time": trade["exit_time"],
                "event_type": "exit",
                "trade_id": trade["trade_id"],
                "symbol": trade["symbol"],
                "side": trade["side"],
                "price": trade["exit_price"],
                "quantity": trade["quantity"],
                "stop_price": trade["stop_price"],
                "pnl_usd": trade["pnl_usd"],
                "r_multiple": trade["r_multiple"],
                "note": "出场（flat-to-flat 平仓，含记录层净已实现盈亏与 R）",
            }
        )
    for position in open_positions:
        events.append(
            {
                "time": position["entry_time"],
                "event_type": "open_position",
                "trade_id": None,
                "symbol": position["symbol"],
                "side": position["side"],
                "price": position["entry_price"],
                "quantity": position["quantity"],
                "stop_price": position["stop_price"],
                "pnl_usd": None,
                "r_multiple": None,
                "note": "未平仓持仓（未计入已平仓交易，未实现盈亏不在此列）",
            }
        )
    rank = {"entry": 0, "exit": 1, "open_position": 2}
    events.sort(
        key=lambda e: (
            e["time"],
            rank[e["event_type"]],
            e["trade_id"] or "",
            e["symbol"] or "",
        )
    )
    return events


def _record_item(item: str, trade_id: str, evidence: str, evidence_level: str) -> dict:
    return {
        "item": item,
        "trade_id": trade_id,
        "rule_id": None,
        "evidence": evidence,
        "evidence_level": evidence_level,
        "citations": [],
        "rule_note": RULE_NOTE_RECORD_FACT,
    }


def _evaluate_record_facts(trade: dict) -> tuple:
    """按 §4.5.2 冻结判定表评估单笔 trade（只读记录层字段，不读取盈亏数值/正负）。"""
    trade_id = trade["trade_id"]
    flags = trade["flags"]
    stop_price = trade["stop_price"]
    r_multiple = trade["r_multiple"]

    did_right = []
    did_wrong = []

    # R1：stop_price 非 null、r_multiple 非 null，且 flags 不含 stop_invalid / r_mismatch
    if (
        stop_price is not None
        and r_multiple is not None
        and "stop_invalid" not in flags
        and "r_mismatch" not in flags
    ):
        did_right.append(
            _record_item(
                f"trade {trade_id}：已记录初始止损价，R 倍数可由代码按入场价与止损价计算（不采用记录 R，不反推）",
                trade_id,
                "记录层字段：stop_price 与 r_multiple 均为非 null，且 flags 不含 stop_invalid 与 r_mismatch；不以盈亏数值作为判定依据。",
                "computed",
            )
        )

    # W1：stop_price 为 null
    if stop_price is None:
        did_wrong.append(
            _record_item(
                f"trade {trade_id}：缺少初始止损价，r_multiple 为 null（不得反推止损或 R）",
                trade_id,
                "记录层字段：stop_price 为 null，r_multiple 保持 null；不得反推缺失的止损或 R 倍数。",
                "recorded",
            )
        )
    # W2：flags 含 stop_invalid
    if "stop_invalid" in flags:
        did_wrong.append(
            _record_item(
                f"trade {trade_id}：止损价未位于入场价的风险侧（stop_invalid），r_multiple 为 null",
                trade_id,
                "parse_ledger 的 flags 含 stop_invalid：止损价未位于入场价的风险侧，代码不计算 r_multiple（保持 null）。",
                "computed",
            )
        )
    # W3：flags 含 r_mismatch
    if "r_mismatch" in flags:
        did_wrong.append(
            _record_item(
                f"trade {trade_id}：记录 R 与代码计算不一致（r_mismatch），输出以代码计算为准",
                trade_id,
                "parse_ledger 的 flags 含 r_mismatch：记录 R 与代码按入场价与止损价计算的结果不一致，输出以代码计算为准。",
                "computed",
            )
        )
    # W4：flags 含 r_unverifiable
    if "r_unverifiable" in flags:
        did_wrong.append(
            _record_item(
                f"trade {trade_id}：记录含 R 值但缺少止损无法验证（r_unverifiable），r_multiple 为 null",
                trade_id,
                "parse_ledger 的 flags 含 r_unverifiable：记录含 R 值但缺少止损，无法验证，r_multiple 保持 null。",
                "computed",
            )
        )
    # W5：flags 含 pnl_mismatch
    if "pnl_mismatch" in flags:
        did_wrong.append(
            _record_item(
                f"trade {trade_id}：记录盈亏与代码计算不一致（pnl_mismatch），输出以代码计算为准",
                trade_id,
                "parse_ledger 的 flags 含 pnl_mismatch：记录盈亏与代码计算结果不一致，输出以代码计算为准。",
                "computed",
            )
        )
    # W6：flags 含 stop_conflict
    if "stop_conflict" in flags:
        did_wrong.append(
            _record_item(
                f"trade {trade_id}：同周期多次入场止损价不一致（stop_conflict），保留首个非空止损价",
                trade_id,
                "parse_ledger 的 flags 含 stop_conflict：同周期多次入场止损价不一致，保留首个非空止损价。",
                "recorded",
            )
        )

    return did_right, did_wrong


def _build_did_right_and_wrong(trades: list) -> tuple:
    did_right = []
    did_wrong = []
    for trade in trades:
        right_items, wrong_items = _evaluate_record_facts(trade)
        did_right.extend(right_items)
        did_wrong.extend(wrong_items)
    return did_right, did_wrong


def _build_to_confirm(
    unverifiable: list,
    rules_by_id: dict,
    trades: list,
    open_positions: list,
) -> list:
    items = []

    # 1–9：与 unverifiable[0..8] 逐项对齐
    for entry in unverifiable:
        items.append(
            {
                "item": entry["item"],
                "trade_id": None,
                "rule_id": None,
                "rule_note": RULE_NOTE_UNVERIFIABLE,
                "evidence": (
                    f"记录层（L0）仅含交割单字段，未读取行情，无法验证「{entry['item']}」；"
                    f"需补充：{entry['required_evidence']}。"
                ),
                "evidence_level": "unverifiable",
                "citations": [],
                "needs": "需补充：" + entry["required_evidence"],
                "required_evidence": entry["required_evidence"],
            }
        )

    # 10–12：REVIEW-1 / REVIEW-3 / REVIEW-4
    for rule_id, item_text, evidence_prefix in RULE_TO_CONFIRM_ITEMS:
        rule = rules_by_id.get(rule_id)
        if not isinstance(rule, dict):
            raise HistoryReviewError("bad_rubric", f"规则库缺少 {rule_id}")
        required = rule["required_evidence"]
        items.append(
            {
                "item": item_text,
                "trade_id": None,
                "rule_id": rule_id,
                "rule_note": None,
                "evidence": f"{evidence_prefix}；需补充：{required}。",
                "evidence_level": "unverifiable",
                "citations": _pick_citations(rule),
                "needs": "需补充：" + required,
                "required_evidence": required,
            }
        )

    # 13..13+N-1：每笔 trade 的 REVIEW-5
    rule5 = rules_by_id.get("REVIEW-5")
    if not isinstance(rule5, dict):
        raise HistoryReviewError("bad_rubric", "规则库缺少 REVIEW-5")
    required5 = rule5["required_evidence"]
    for trade in trades:
        trade_id = trade["trade_id"]
        items.append(
            {
                "item": f"trade {trade_id}：是否系统内交易、是否按规则执行、过程与结果是否分开评价",
                "trade_id": trade_id,
                "rule_id": "REVIEW-5",
                "rule_note": None,
                "evidence": (
                    f"记录层（L0）仅含交割单字段，未读取行情，无法验证 trade {trade_id} "
                    f"是否系统内交易、是否按规则执行、过程与结果是否分开评价；需补充：{required5}。"
                ),
                "evidence_level": "unverifiable",
                "citations": _pick_citations(rule5),
                "needs": "需补充：" + required5,
                "required_evidence": required5,
            }
        )

    # 末段：每个 open_position 一项（recorded）
    for position in open_positions:
        items.append(
            {
                "item": (
                    f"未平仓持仓 {position['symbol']} {position['side']}"
                    f"（entry_time={position['entry_time']}）：尚未平仓，需平仓后补充复盘"
                ),
                "trade_id": None,
                "rule_id": None,
                "rule_note": RULE_NOTE_UNVERIFIABLE,
                "evidence": (
                    "记录层（L0）未读取行情：open_positions 中该持仓尚未平仓，未实现盈亏不计入 trades；"
                    "需补充：平仓成交记录与对账单。"
                ),
                "evidence_level": "recorded",
                "citations": [],
                "needs": "需补充：平仓成交记录与对账单后再复盘",
                "required_evidence": "平仓成交记录与对账单",
            }
        )

    return items


def _sum_money(values) -> Decimal:
    total = Decimal("0")
    for value in values:
        total += Decimal(str(value))
    return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _build_ohlcv_interface() -> dict:
    return {
        "supported": False,
        "version": "v0.2",
        "no_lookahead_required": True,
        "adapter_protocol": "OHLCVAdapter.get_bars(symbol, start, end, *, as_of) -> list[dict]",
        "visible_bars_function": "premise_distill.review.history_review.visible_bars",
        "notice": OHLCV_NOTICE,
    }


def _build_ohlcv_interface_l2() -> dict:
    return {
        "supported": True,
        "version": "v0.2",
        "no_lookahead_required": True,
        "adapter_protocol": "OHLCVAdapter.get_bars(symbol, start, end, *, as_of) -> list[dict]",
        "visible_bars_function": "premise_distill.review.history_review.visible_bars",
        "notice": OHLCV_NOTICE_L2,
    }


def _is_usable_adapter(ohlcv) -> bool:
    return isinstance(ohlcv, OHLCVAdapter) and callable(getattr(ohlcv, "get_bars", None))


def review_history(
    ledger_path_or_data,
    *,
    start=None,
    end=None,
    rubric_path=None,
    ohlcv=None,
    context=None,
) -> dict:
    """生成期间复盘报告 dict（L0 记录层；``ohlcv=<适配器>`` 时为 L2 报告）。

    ``ledger_path_or_data`` 可为：文件路径（``str`` / ``os.PathLike``，经
    ``parse_ledger``）、``parse_ledger`` 结果 dict、或 trade dict 列表。

    校验顺序（冻结）：① context → bad_context；② ohlcv 类型（非 None 且不是
    可用适配器）→ bad_ohlcv（``l2_not_supported`` 不再抛出）；③ rubric →
    bad_rubric；④ start/end → bad_period；⑤ ledger → bad_ledger_data 或
    LedgerError（原样传播）；⑥ L2 适配器读取与特征组装（bad_ohlcv / L2 才检查的
    fills 结构 → bad_ledger_data）。
    """
    # ① 不接受 L1 用户上下文
    if context is not None:
        raise HistoryReviewError(
            "bad_context", "v0 记录层复盘不接受 L1 用户上下文（context 必须为 None）"
        )
    # ② ohlcv 入参：None → L0；可用适配器 → L2；其余非 None → bad_ohlcv
    if ohlcv is not None and not _is_usable_adapter(ohlcv):
        raise HistoryReviewError(
            "bad_ohlcv",
            "ohlcv 必须为 None 或满足 OHLCVAdapter 协议（get_bars 可调用）的适配器",
        )
    # ③ 规则库
    rules = _load_rubric(rubric_path)
    rules_by_id = {rule["rule_id"]: rule for rule in rules}
    # ④ 期间参数
    start_value = _validate_period_bound(start, "start")
    end_value = _validate_period_bound(end, "end")
    if start_value is not None and end_value is not None and start_value > end_value:
        raise HistoryReviewError(
            "bad_period", f"start ({start_value}) 不得晚于 end ({end_value})"
        )
    # ⑤ 交割单输入
    all_trades, all_open_positions = _resolve_ledger(ledger_path_or_data)
    # ⑥ 期间过滤（按 entry_time 闭区间，保持原排序）
    trades = _filter_by_entry_time(all_trades, start_value, end_value)
    open_positions = _filter_by_entry_time(all_open_positions, start_value, end_value)

    period = {
        "start": start_value,
        "end": end_value,
        "filter_field": "entry_time",
        "inclusive": True,
        "matched_trades": len(trades),
        "total_trades": len(all_trades),
        "matched_open_positions": len(open_positions),
        "total_open_positions": len(all_open_positions),
    }

    unverifiable = _build_unverifiable()
    rule_comparison = _build_rule_comparison(rules_by_id)
    review_questions = _build_review_questions(rules_by_id)
    next_checklist = _build_next_checklist(unverifiable, review_questions)
    timeline = _build_timeline(trades, open_positions)
    did_right, did_wrong = _build_did_right_and_wrong(trades)
    to_confirm = _build_to_confirm(unverifiable, rules_by_id, trades, open_positions)

    status_counts = {"pass": 0, "fail": 0, "unknown": 0, "na": 0}
    for item in rule_comparison:
        status_counts[item["status"]] += 1
    r_defined = sum(1 for trade in trades if trade["r_multiple"] is not None)
    fees_usd = _sum_money(trade["fees"] for trade in trades)
    net_pnl_usd = _sum_money(trade["pnl_usd"] for trade in trades)

    summary = {
        "trades": len(trades),
        "open_positions": len(open_positions),
        "timeline_events": len(timeline),
        "rule_comparison": len(rule_comparison),
        "pass": status_counts["pass"],
        "fail": status_counts["fail"],
        "unknown": status_counts["unknown"],
        "na": status_counts["na"],
        "did_right": len(did_right),
        "did_wrong": len(did_wrong),
        "to_confirm": len(to_confirm),
        "review_questions": len(review_questions),
        "unverifiable": len(unverifiable),
        "next_checklist": len(next_checklist),
        "r_defined": r_defined,
        "r_undefined": len(trades) - r_defined,
        "fees_usd": float(fees_usd),
        "net_pnl_usd": float(net_pnl_usd),
    }

    report = {
        "schema_version": REPORT_SCHEMA_VERSION,
        "report_type": REPORT_TYPE,
        "info_level": "L0",
        "info_level_notice": INFO_LEVEL_NOTICE_L0,
        "market_data_read": False,
        "market_data_notice": MARKET_DATA_NOTICE,
        "disclaimer": DISCLAIMER_TEXT,
        "period": period,
        "summary": summary,
        "timeline": timeline,
        "rule_comparison": rule_comparison,
        "did_right": did_right,
        "did_wrong": did_wrong,
        "to_confirm": to_confirm,
        "review_questions": review_questions,
        "next_checklist": next_checklist,
        "unverifiable": unverifiable,
        "ohlcv_interface": _build_ohlcv_interface(),
        "trades": list(trades),
        "open_positions": list(open_positions),
    }
    if ohlcv is not None:
        market_data = _build_market_data(ohlcv, trades, open_positions)
        report["info_level"] = "L2"
        report["info_level_notice"] = INFO_LEVEL_NOTICE_L2
        report["market_data_read"] = True
        report["market_data_notice"] = MARKET_DATA_NOTICE_L2
        report["ohlcv_interface"] = _build_ohlcv_interface_l2()
        report["market_data"] = market_data
    return report


# ---------------------------------------------------------------------------
# OHLCV 适配接口与防未来函数（v0 最小可测实现）
# ---------------------------------------------------------------------------


@runtime_checkable
class OHLCVAdapter(Protocol):
    """v0.2 OHLCV 适配接口（冻结签名）。

    实现方必须只返回 ``timestamp <= as_of`` 的 bars（防未来函数）。
    """

    def get_bars(self, symbol: str, start: str, end: str, *, as_of: str) -> list[dict]:
        ...


def visible_bars(bars, as_of) -> list:
    """防未来函数纯函数：只返回 ``timestamp <= as_of`` 的 bars 浅拷贝新列表。

    - 不修改输入列表与输入 bar；
    - 等号包含（``timestamp == as_of`` 可见）；
    - 参数非法 → ``HistoryReviewError(code="bad_ohlcv")``。
    """
    if not isinstance(bars, list):
        raise HistoryReviewError(
            "bad_ohlcv", f"bars 必须为 list，实得 {type(bars).__name__}"
        )
    if not _is_canonical_utc(as_of):
        raise HistoryReviewError(
            "bad_ohlcv",
            f"as_of 必须为规范 UTC 时间串 YYYY-MM-DDTHH:MM:SSZ 且为真实日历时间，实得 {as_of!r}",
        )
    visible = []
    for index, bar in enumerate(bars):
        if not isinstance(bar, dict):
            raise HistoryReviewError("bad_ohlcv", f"bars[{index}] 必须为 dict")
        if "timestamp" not in bar:
            raise HistoryReviewError("bad_ohlcv", f"bars[{index}] 缺 timestamp")
        timestamp = bar["timestamp"]
        if not _is_canonical_utc(timestamp):
            raise HistoryReviewError(
                "bad_ohlcv",
                f"bars[{index}].timestamp 必须为规范 UTC 时间串 YYYY-MM-DDTHH:MM:SSZ，实得 {timestamp!r}",
            )
        if timestamp <= as_of:
            visible.append(dict(bar))
    return visible


# ---------------------------------------------------------------------------
# L2 行情特征组装（REQ-20261229-10 §4.4，全部为 engineering_implementation）
# ---------------------------------------------------------------------------

_OPEN_POSITION_END = "9999-12-31T23:59:59Z"


def _floor_min(timestamp: str) -> str:
    """规范 UTC 串的秒置 00（同分钟起始时间串）。"""
    return timestamp[:17] + "00Z"


def _minutes_between(start_ts: str, end_ts: str) -> int:
    start_dt = datetime.strptime(start_ts, "%Y-%m-%dT%H:%M:%SZ")
    end_dt = datetime.strptime(end_ts, "%Y-%m-%dT%H:%M:%SZ")
    return int((end_dt - start_dt).total_seconds()) // 60


def _adapter_roots(adapter):
    roots = getattr(adapter, "roots", None)
    if isinstance(roots, (tuple, list, set, frozenset)) and all(
        isinstance(item, str) for item in roots
    ):
        return roots
    return None


def _resolve_multiplier(adapter, root):
    if root is None:
        return None
    adapter_multipliers = getattr(adapter, "multipliers", None)
    if isinstance(adapter_multipliers, dict) and root in adapter_multipliers:
        value = adapter_multipliers[root]
    else:
        value = DEFAULT_MULTIPLIERS.get(root)
    if not _is_number(value) or not math.isfinite(value) or value <= 0:
        raise HistoryReviewError(
            "bad_ohlcv", f"root {root} 的合约乘数必须为有限正数"
        )
    return float(value)


def _feature_fills(kind: str, item: dict, where: str) -> list:
    if kind == "trade":
        fills = item["fills"]
    elif "fills" in item:
        fills = item["fills"]
        if not isinstance(fills, list):
            raise HistoryReviewError("bad_ledger_data", f"{where} 的 fills 必须为数组")
    else:
        fills = []
    for index, fill in enumerate(fills):
        label = f"{where} fills[{index}]"
        if not isinstance(fill, dict):
            raise HistoryReviewError("bad_ledger_data", f"{label} 必须为对象")
        for key in ("fill_id", "action", "time", "price"):
            if key not in fill:
                raise HistoryReviewError("bad_ledger_data", f"{label} 缺字段 {key}")
        if fill["fill_id"] is not None and not isinstance(fill["fill_id"], str):
            raise HistoryReviewError(
                "bad_ledger_data", f"{label}.fill_id 必须为字符串或 null"
            )
        if not isinstance(fill["action"], str):
            raise HistoryReviewError("bad_ledger_data", f"{label}.action 必须为字符串")
        if not _is_canonical_utc(fill["time"]):
            raise HistoryReviewError(
                "bad_ledger_data", f"{label}.time 必须为规范 UTC 时间串"
            )
        if not _is_number(fill["price"]):
            raise HistoryReviewError("bad_ledger_data", f"{label}.price 必须为数值")
    return fills


def _validate_adapter_bars(result, where: str) -> list:
    """校验适配器 ``get_bars`` 返回值（含 as_of 之后的 bar：非法同样 bad_ohlcv）。"""
    if not isinstance(result, list):
        raise HistoryReviewError(
            "bad_ohlcv",
            f"{where} get_bars 必须返回 list，实得 {type(result).__name__}",
        )
    bars = []
    prev_ts = None
    for index, bar in enumerate(result):
        label = f"{where} get_bars 返回 bars[{index}]"
        if not isinstance(bar, dict):
            raise HistoryReviewError("bad_ohlcv", f"{label} 必须为 dict")
        for key in ("timestamp", "open", "high", "low", "close", "volume"):
            if key not in bar:
                raise HistoryReviewError("bad_ohlcv", f"{label} 缺键 {key}")
        ts = bar["timestamp"]
        if not _is_canonical_utc(ts) or ts[17:19] != "00":
            raise HistoryReviewError(
                "bad_ohlcv",
                f"{label}.timestamp 必须为整分钟规范 UTC 串 YYYY-MM-DDTHH:MM:00Z",
            )
        o = bar["open"]
        h = bar["high"]
        l = bar["low"]
        c = bar["close"]
        v = bar["volume"]
        for key, value in (
            ("open", o), ("high", h), ("low", l), ("close", c), ("volume", v)
        ):
            if not _is_number(value) or not math.isfinite(value):
                raise HistoryReviewError("bad_ohlcv", f"{label}.{key} 必须为有限数值")
        if not (o > 0 and h > 0 and l > 0 and c > 0):
            raise HistoryReviewError(
                "bad_ohlcv", f"{label} open/high/low/close 必须 > 0"
            )
        if v < 0:
            raise HistoryReviewError("bad_ohlcv", f"{label}.volume 必须 >= 0")
        if h < max(o, c, l):
            raise HistoryReviewError(
                "bad_ohlcv", f"{label} high 小于 max(open, close, low)"
            )
        if l > min(o, c, h):
            raise HistoryReviewError(
                "bad_ohlcv", f"{label} low 大于 min(open, close, high)"
            )
        if prev_ts is not None and not (ts > prev_ts):
            raise HistoryReviewError("bad_ohlcv", f"{label}.timestamp 必须严格递增")
        prev_ts = ts
        bars.append(
            {
                "timestamp": ts,
                "open": float(o),
                "high": float(h),
                "low": float(l),
                "close": float(c),
                "volume": float(v),
            }
        )
    return bars


def _call_adapter(adapter, symbol: str, start: str, end: str, as_of: str, where: str) -> list:
    try:
        result = adapter.get_bars(symbol, start, end, as_of=as_of)
    except HistoryReviewError:
        raise
    except Exception as exc:  # noqa: BLE001
        raise HistoryReviewError(
            "bad_ohlcv", f"{where} 适配器 get_bars 抛出异常 {type(exc).__name__}"
        ) from None
    return _validate_adapter_bars(result, where)


def _bar_range_position(price: float, bar_low: float, bar_high: float):
    if bar_high == bar_low:
        return None
    low_dec = Decimal(str(bar_low))
    high_dec = Decimal(str(bar_high))
    price_dec = Decimal(str(price))
    position = (price_dec - low_dec) / (high_dec - low_dec)
    return float(position.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))


def _excursion_stats(bars: list, side: str, entry_price: float, multiplier) -> dict:
    if not bars:
        return {
            "bars": 0,
            "min_low": None,
            "max_high": None,
            "mfe_points": None,
            "mae_points": None,
            "mfe_usd": None,
            "mae_usd": None,
        }
    min_low = min(float(bar["low"]) for bar in bars)
    max_high = max(float(bar["high"]) for bar in bars)
    entry_dec = Decimal(str(entry_price))
    max_high_dec = Decimal(str(max_high))
    min_low_dec = Decimal(str(min_low))
    if side == "SHORT":
        mfe = entry_dec - min_low_dec
        mae = max_high_dec - entry_dec
    else:
        mfe = max_high_dec - entry_dec
        mae = entry_dec - min_low_dec
    mfe_points = float(mfe.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))
    mae_points = float(mae.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))
    if multiplier is None:
        mfe_usd = None
        mae_usd = None
    else:
        multiplier_dec = Decimal(str(multiplier))
        mfe_usd = float(
            (mfe * multiplier_dec).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        )
        mae_usd = float(
            (mae * multiplier_dec).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        )
    return {
        "bars": len(bars),
        "min_low": min_low,
        "max_high": max_high,
        "mfe_points": mfe_points,
        "mae_points": mae_points,
        "mfe_usd": mfe_usd,
        "mae_usd": mae_usd,
    }


def _build_fill_bar_checks(fills: list, inclusive_bars: list) -> list:
    bar_by_timestamp = {bar["timestamp"]: bar for bar in inclusive_bars}
    checks = []
    for fill in fills:
        bar_timestamp = _floor_min(fill["time"])
        price = float(fill["price"])
        bar = bar_by_timestamp.get(bar_timestamp)
        if bar is None:
            bar_found = False
            bar_low = None
            bar_high = None
            in_range = None
            position = None
        else:
            bar_found = True
            bar_low = float(bar["low"])
            bar_high = float(bar["high"])
            in_range = bool(bar_low <= price <= bar_high)
            position = _bar_range_position(price, bar_low, bar_high)
        checks.append(
            {
                "fill_id": fill["fill_id"],
                "action": fill["action"],
                "time": fill["time"],
                "price": price,
                "bar_timestamp": bar_timestamp,
                "bar_found": bar_found,
                "bar_low": bar_low,
                "bar_high": bar_high,
                "in_range": in_range,
                "bar_range_position": position,
            }
        )
    return checks


def _build_market_feature(
    adapter,
    item: dict,
    kind: str,
    feature_id: str,
    where: str,
) -> tuple:
    symbol = item["symbol"]
    side = item["side"]
    entry_time = item["entry_time"]
    entry_price = float(item["entry_price"])
    if kind == "trade":
        trade_id = feature_id
        position_id = None
        exit_time = item["exit_time"]
    else:
        trade_id = None
        position_id = feature_id
        exit_time = None
    root = symbol_root(symbol)
    multiplier = _resolve_multiplier(adapter, root)
    fills = _feature_fills(kind, item, where)
    start = _floor_min(entry_time)

    adapter_roots = _adapter_roots(adapter)
    no_call_reason = None
    if root is None:
        no_call_reason = "root_unknown"
    elif adapter_roots is not None and root not in adapter_roots:
        no_call_reason = "root_not_configured"

    inclusive_bars = []
    as_of = None
    status = "no_data"
    no_data_reason = no_call_reason
    if no_call_reason is None:
        if kind == "trade":
            as_of = exit_time
            raw_bars = _call_adapter(
                adapter, symbol, start, as_of, as_of=as_of, where=where
            )
            visible = visible_bars(raw_bars, as_of)
            inclusive_bars = [bar for bar in visible if bar["timestamp"] >= start]
        else:
            raw_bars = _call_adapter(
                adapter, symbol, start, _OPEN_POSITION_END,
                as_of=_OPEN_POSITION_END, where=where,
            )
            candidates = [bar for bar in raw_bars if bar["timestamp"] >= start]
            if candidates:
                as_of = candidates[-1]["timestamp"]
                visible = visible_bars(raw_bars, as_of)
                inclusive_bars = [bar for bar in visible if bar["timestamp"] >= start]
            else:
                as_of = None
                inclusive_bars = []
        if inclusive_bars:
            status = "computed"
            no_data_reason = None
        else:
            status = "no_data"
            no_data_reason = "no_bars"
    elif kind == "trade":
        as_of = exit_time

    if kind == "trade":
        exit_floor = _floor_min(exit_time)
        interior_bars = [
            bar for bar in inclusive_bars if start < bar["timestamp"] < exit_floor
        ]
    elif as_of is None:
        interior_bars = []
    else:
        interior_bars = [
            bar for bar in inclusive_bars if start < bar["timestamp"] <= as_of
        ]

    if status == "computed":
        minutes_span = _minutes_between(start, _floor_min(as_of)) + 1
        window = {
            "first_bar": inclusive_bars[0]["timestamp"],
            "last_bar": inclusive_bars[-1]["timestamp"],
            "bars": len(inclusive_bars),
            "minutes_span": minutes_span,
            "missing_minutes": minutes_span - len(inclusive_bars),
        }
    else:
        window = {
            "first_bar": None,
            "last_bar": None,
            "bars": 0,
            "minutes_span": None,
            "missing_minutes": None,
        }

    feature = {
        "feature_id": feature_id,
        "kind": kind,
        "trade_id": trade_id,
        "position_id": position_id,
        "symbol": symbol,
        "root": root,
        "side": side,
        "status": status,
        "no_data_reason": no_data_reason,
        "as_of": as_of,
        "entry_time": entry_time,
        "entry_price": entry_price,
        "exit_time": exit_time,
        "multiplier": multiplier,
        "label": LABEL_ENGINEERING,
        "not_rule_citation": NOT_RULE_CITATION_TEXT,
        "window": window,
        "fill_bar_checks": _build_fill_bar_checks(fills, inclusive_bars),
        "excursion": {
            "inclusive": _excursion_stats(
                inclusive_bars, side, entry_price, multiplier
            ),
            "interior": _excursion_stats(interior_bars, side, entry_price, multiplier),
        },
    }
    return feature, inclusive_bars


def _build_market_data(adapter, trades: list, open_positions: list) -> dict:
    source = "csv" if getattr(adapter, "source", None) == "csv" else "adapter"
    features = []
    feature_bars = []
    for trade in trades:
        feature_id = trade["trade_id"]
        feature, bars = _build_market_feature(
            adapter, trade, "trade", feature_id, f"trade {feature_id}"
        )
        features.append(feature)
        feature_bars.append(bars)
    for index, position in enumerate(open_positions):
        feature_id = f"OPEN-{index + 1:03d}"
        feature, bars = _build_market_feature(
            adapter, position, "open_position", feature_id,
            f"open_position {feature_id}",
        )
        features.append(feature)
        feature_bars.append(bars)

    fill_checks_total = 0
    fill_checks_bar_found = 0
    fill_checks_in_range = 0
    for feature in features:
        for check in feature["fill_bar_checks"]:
            fill_checks_total += 1
            if check["bar_found"] is True:
                fill_checks_bar_found += 1
            if check["in_range"] is True:
                fill_checks_in_range += 1

    summary = {
        "features_total": len(features),
        "computed": sum(1 for f in features if f["status"] == "computed"),
        "no_data": sum(1 for f in features if f["status"] == "no_data"),
        "trades": sum(1 for f in features if f["kind"] == "trade"),
        "open_positions": sum(1 for f in features if f["kind"] == "open_position"),
        "fill_checks_total": fill_checks_total,
        "fill_checks_bar_found": fill_checks_bar_found,
        "fill_checks_in_range": fill_checks_in_range,
    }

    coverage = []
    roots = sorted({f["root"] for f in features if f["root"] is not None})
    for root in roots:
        indexes = [i for i, f in enumerate(features) if f["root"] == root]
        root_features = [features[i] for i in indexes]
        computed_indexes = [
            i for i in indexes if features[i]["status"] == "computed"
        ]
        if computed_indexes:
            starts = []
            ends = []
            timestamps = set()
            for index in computed_indexes:
                starts.append(features[index]["window"]["first_bar"])
                ends.append(features[index]["window"]["last_bar"])
                for bar in feature_bars[index]:
                    timestamps.add(bar["timestamp"])
            data_start = min(starts)
            data_end = max(ends)
            bars_used = len(timestamps)
        else:
            data_start = None
            data_end = None
            bars_used = 0
        coverage.append(
            {
                "root": root,
                "symbols": sorted({f["symbol"] for f in root_features}),
                "data_start": data_start,
                "data_end": data_end,
                "bars_used": bars_used,
                "features": len(root_features),
                "computed": sum(
                    1 for f in root_features if f["status"] == "computed"
                ),
                "no_data": sum(1 for f in root_features if f["status"] == "no_data"),
            }
        )

    return {
        "enabled": True,
        "source": source,
        "label": LABEL_ENGINEERING,
        "no_lookahead": True,
        "as_of_rule": AS_OF_RULE_TEXT,
        "summary": summary,
        "coverage": coverage,
        "limitations": list(LIMITATIONS),
        "features": features,
    }


# ---------------------------------------------------------------------------
# Markdown 渲染（纯函数，整词占位符替换）
# ---------------------------------------------------------------------------


def _quantize(value, places: int) -> Decimal:
    quantum = Decimal(1).scaleb(-places)
    try:
        return Decimal(str(value)).quantize(quantum, rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError):
        raise HistoryReviewError("template_error", f"数值无法格式化: {value!r}") from None


def _number_field(value, where: str):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise HistoryReviewError(
            "template_error", f"{where} 必须为数值，实得 {type(value).__name__}"
        )
    return value


def _int_field(value, where: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise HistoryReviewError(
            "template_error", f"{where} 必须为整数，实得 {type(value).__name__}"
        )
    return value


def _str_field(value, where: str) -> str:
    if not isinstance(value, str):
        raise HistoryReviewError(
            "template_error", f"{where} 必须为字符串，实得 {type(value).__name__}"
        )
    return value


def _bool_text(value, where: str) -> str:
    if value is True:
        return "true"
    if value is False:
        return "false"
    raise HistoryReviewError(
        "template_error", f"{where} 必须为布尔值，实得 {type(value).__name__}"
    )


def _dash_text(value, where: str) -> str:
    if value is None:
        return EM_DASH
    return _str_field(value, where)


def _fmt_price(value, where: str) -> str:
    if value is None:
        return EM_DASH
    number = _number_field(value, where)
    return format(_quantize(number, 4), "f")


def _fmt_money(value, where: str) -> str:
    if value is None:
        return EM_DASH
    number = _number_field(value, where)
    return format(_quantize(number, 2), "f")


def _fmt_r(value, where: str) -> str:
    if value is None:
        return EM_DASH
    number = _number_field(value, where)
    return format(_quantize(number, 4), "f")


def _fmt_quantity(value, where: str) -> str:
    return str(_int_field(value, where))


def _need(obj: dict, key: str, where: str):
    if key not in obj:
        raise HistoryReviewError("template_error", f"{where} 缺字段 {key}")
    return obj[key]


def _require_dict(report: dict, key: str) -> dict:
    value = _need(report, key, "report")
    if not isinstance(value, dict):
        raise HistoryReviewError("template_error", f"report.{key} 必须为对象")
    return value


def _require_list(report: dict, key: str) -> list:
    value = _need(report, key, "report")
    if not isinstance(value, list):
        raise HistoryReviewError("template_error", f"report.{key} 必须为数组")
    return value


def _require_report_keys(report) -> None:
    if not isinstance(report, dict):
        raise HistoryReviewError("template_error", "report 必须为对象")
    missing = [k for k in TOP_LEVEL_KEYS if k not in report]
    if missing:
        raise HistoryReviewError("template_error", f"报告缺键: {missing}")
    for key in ("info_level", "info_level_notice", "market_data_notice", "disclaimer",
                "schema_version", "report_type"):
        if not isinstance(report[key], str):
            raise HistoryReviewError("template_error", f"report.{key} 必须为字符串")
    if not isinstance(report["market_data_read"], bool):
        raise HistoryReviewError("template_error", "report.market_data_read 必须为布尔值")
    for key in ("timeline", "rule_comparison", "did_right", "did_wrong", "to_confirm",
                "review_questions", "next_checklist", "unverifiable", "trades",
                "open_positions"):
        if not isinstance(report[key], list):
            raise HistoryReviewError("template_error", f"report.{key} 必须为数组")
    _require_dict(report, "period")
    _require_dict(report, "summary")
    _require_dict(report, "ohlcv_interface")


def _render_period_line(report: dict) -> str:
    period = _require_dict(report, "period")
    start = _dash_text(_need(period, "start", "period"), "period.start")
    end = _dash_text(_need(period, "end", "period"), "period.end")
    filter_field = _str_field(_need(period, "filter_field", "period"), "period.filter_field")
    inclusive = _bool_text(_need(period, "inclusive", "period"), "period.inclusive")
    return f"start={start} end={end} filter_field={filter_field} inclusive={inclusive}"


def _summary_int(summary: dict, key: str) -> int:
    return _int_field(_need(summary, key, "summary"), f"summary.{key}")


def _render_summary_line(report: dict) -> str:
    summary = _require_dict(report, "summary")
    ordered = (
        "trades", "open_positions", "timeline_events", "rule_comparison",
        "pass", "fail", "unknown", "na", "did_right", "did_wrong", "to_confirm",
        "review_questions", "unverifiable", "next_checklist",
        "r_defined", "r_undefined",
    )
    parts = [f"{key}={_summary_int(summary, key)}" for key in ordered]
    fees = _fmt_money(
        _number_field(_need(summary, "fees_usd", "summary"), "summary.fees_usd"),
        "summary.fees_usd",
    )
    net = _fmt_money(
        _number_field(_need(summary, "net_pnl_usd", "summary"), "summary.net_pnl_usd"),
        "summary.net_pnl_usd",
    )
    parts.append(f"fees_usd={fees}")
    parts.append(f"net_pnl_usd={net}")
    return " ".join(parts)


def _render_period_summary(report: dict) -> str:
    period = _require_dict(report, "period")
    summary = _require_dict(report, "summary")
    start = _dash_text(_need(period, "start", "period"), "period.start")
    end = _dash_text(_need(period, "end", "period"), "period.end")
    matched_trades = _int_field(
        _need(period, "matched_trades", "period"), "period.matched_trades"
    )
    total_trades = _int_field(
        _need(period, "total_trades", "period"), "period.total_trades"
    )
    matched_open = _int_field(
        _need(period, "matched_open_positions", "period"), "period.matched_open_positions"
    )
    total_open = _int_field(
        _need(period, "total_open_positions", "period"), "period.total_open_positions"
    )
    fees = _fmt_money(
        _number_field(_need(summary, "fees_usd", "summary"), "summary.fees_usd"),
        "summary.fees_usd",
    )
    net = _fmt_money(
        _number_field(_need(summary, "net_pnl_usd", "summary"), "summary.net_pnl_usd"),
        "summary.net_pnl_usd",
    )
    lines = [
        f"- 期间：start={start}，end={end}，按 entry_time 闭区间过滤",
        f"- 交易笔数（期间内 / 全部）：{matched_trades} / {total_trades}",
        f"- 未平仓持仓（期间内 / 全部）：{matched_open} / {total_open}",
        f"- 时间线事件数：{_summary_int(summary, 'timeline_events')}",
        (
            f"- 规则对照（REVIEW-1..5）：pass={_summary_int(summary, 'pass')} "
            f"fail={_summary_int(summary, 'fail')} unknown={_summary_int(summary, 'unknown')} "
            f"na={_summary_int(summary, 'na')}"
        ),
        (
            f"- 做对 / 做错 / 待确认：{_summary_int(summary, 'did_right')} / "
            f"{_summary_int(summary, 'did_wrong')} / {_summary_int(summary, 'to_confirm')}"
        ),
        (
            f"- 复盘问题：{_summary_int(summary, 'review_questions')}；"
            f"无法验证项：{_summary_int(summary, 'unverifiable')}；"
            f"下次检查表：{_summary_int(summary, 'next_checklist')}"
        ),
        (
            f"- R 已定义 / 未定义：{_summary_int(summary, 'r_defined')} / "
            f"{_summary_int(summary, 'r_undefined')}"
        ),
        f"- 费用合计（USD）：{fees}；净已实现盈亏（USD）：{net}",
    ]
    return "\n".join(lines)


def _render_timeline_table(report: dict) -> str:
    events = _require_list(report, "timeline")
    if not events:
        return "（无时间线事件）"
    header = (
        "| time | event_type | trade_id | symbol | side | price | quantity "
        "| stop_price | pnl_usd | r_multiple | note |"
    )
    separator = "|---|---|---|---|---|---|---|---|---|---|---|"
    lines = [header, separator]
    for idx, event in enumerate(events):
        where = f"timeline[{idx}]"
        if not isinstance(event, dict):
            raise HistoryReviewError("template_error", f"{where} 必须为对象")
        time_text = _str_field(_need(event, "time", where), f"{where}.time")
        event_type = _str_field(
            _need(event, "event_type", where), f"{where}.event_type"
        )
        trade_id = _dash_text(_need(event, "trade_id", where), f"{where}.trade_id")
        symbol = _str_field(_need(event, "symbol", where), f"{where}.symbol")
        side = _str_field(_need(event, "side", where), f"{where}.side")
        price = _fmt_price(_need(event, "price", where), f"{where}.price")
        quantity = _fmt_quantity(_need(event, "quantity", where), f"{where}.quantity")
        stop_price = _fmt_price(
            _need(event, "stop_price", where), f"{where}.stop_price"
        )
        pnl_usd = _fmt_money(_need(event, "pnl_usd", where), f"{where}.pnl_usd")
        r_multiple = _fmt_r(_need(event, "r_multiple", where), f"{where}.r_multiple")
        note = _str_field(_need(event, "note", where), f"{where}.note")
        lines.append(
            f"| {time_text} | {event_type} | {trade_id} | {symbol} | {side} | "
            f"{price} | {quantity} | {stop_price} | {pnl_usd} | {r_multiple} | {note} |"
        )
    return "\n".join(lines)


def _render_rule_comparison_table(report: dict) -> str:
    entries = _require_list(report, "rule_comparison")
    lines = [
        "| rule_id | status | evidence_level | decision_eligible | evidence | 引用 |",
        "|---|---|---|---|---|---|",
    ]
    for idx, entry in enumerate(entries):
        where = f"rule_comparison[{idx}]"
        if not isinstance(entry, dict):
            raise HistoryReviewError("template_error", f"{where} 必须为对象")
        rule_id = _str_field(_need(entry, "rule_id", where), f"{where}.rule_id")
        status = _str_field(_need(entry, "status", where), f"{where}.status")
        evidence_level = _str_field(
            _need(entry, "evidence_level", where), f"{where}.evidence_level"
        )
        decision = _bool_text(
            _need(entry, "decision_eligible", where), f"{where}.decision_eligible"
        )
        evidence_raw = _str_field(_need(entry, "evidence", where), f"{where}.evidence")
        evidence = evidence_raw.replace("|", " ").replace("\r", " ").replace("\n", " ")
        citations = _need(entry, "citations", where)
        if not isinstance(citations, list):
            raise HistoryReviewError("template_error", f"{where}.citations 必须为数组")
        lines.append(
            f"| {rule_id} | {status} | {evidence_level} | {decision} | "
            f"{evidence} | {len(citations)} 条 |"
        )
    return "\n".join(lines)


def _render_record_list(entries: list, where: str) -> str:
    if not entries:
        return "（无）"
    lines = []
    for idx, entry in enumerate(entries):
        label = f"{where}[{idx}]"
        if not isinstance(entry, dict):
            raise HistoryReviewError("template_error", f"{label} 必须为对象")
        item = _str_field(_need(entry, "item", label), f"{label}.item")
        level = _str_field(
            _need(entry, "evidence_level", label), f"{label}.evidence_level"
        )
        lines.append(f"- {item}（evidence_level={level}）")
    return "\n".join(lines)


def _render_to_confirm_list(report: dict) -> str:
    entries = _require_list(report, "to_confirm")
    if not entries:
        return "（无）"
    lines = []
    for idx, entry in enumerate(entries):
        label = f"to_confirm[{idx}]"
        if not isinstance(entry, dict):
            raise HistoryReviewError("template_error", f"{label} 必须为对象")
        item = _str_field(_need(entry, "item", label), f"{label}.item")
        level = _str_field(
            _need(entry, "evidence_level", label), f"{label}.evidence_level"
        )
        needs = _str_field(_need(entry, "needs", label), f"{label}.needs")
        lines.append(f"- {item}（evidence_level={level}）：{needs}")
    return "\n".join(lines)


def _render_review_questions(report: dict) -> str:
    questions = _require_list(report, "review_questions")
    if not questions:
        return "（无）"
    blocks = []
    for idx, question in enumerate(questions):
        label = f"review_questions[{idx}]"
        if not isinstance(question, dict):
            raise HistoryReviewError("template_error", f"{label} 必须为对象")
        question_id = _str_field(
            _need(question, "question_id", label), f"{label}.question_id"
        )
        section = _str_field(_need(question, "section", label), f"{label}.section")
        question_text = _str_field(
            _need(question, "question", label), f"{label}.question"
        )
        source_rule_ids = _need(question, "source_rule_ids", label)
        if not isinstance(source_rule_ids, list):
            raise HistoryReviewError(
                "template_error", f"{label}.source_rule_ids 必须为数组"
            )
        rule_ids_text = ",".join(
            _str_field(value, f"{label}.source_rule_ids") for value in source_rule_ids
        )
        status = _str_field(_need(question, "status", label), f"{label}.status")
        evidence_level = _str_field(
            _need(question, "evidence_level", label), f"{label}.evidence_level"
        )
        needs = _str_field(_need(question, "needs", label), f"{label}.needs")
        citations = _need(question, "citations", label)
        if not isinstance(citations, list):
            raise HistoryReviewError("template_error", f"{label}.citations 必须为数组")
        block = [
            f"- {question_id}（{section}；source_rule_ids={rule_ids_text}；"
            f"status={status}；evidence_level={evidence_level}）：{question_text}",
            f"  - 需补充：{needs}",
        ]
        for cidx, citation in enumerate(citations):
            clabel = f"{label}.citations[{cidx}]"
            if not isinstance(citation, dict):
                raise HistoryReviewError("template_error", f"{clabel} 必须为对象")
            source_id = _str_field(
                _need(citation, "source_id", clabel), f"{clabel}.source_id"
            )
            locator = _str_field(
                _need(citation, "locator", clabel), f"{clabel}.locator"
            )
            quote = _str_field(_need(citation, "quote", clabel), f"{clabel}.quote")
            block.append(
                f"  - 引用：{source_id}{FULLWIDTH_BAR}{locator}{FULLWIDTH_BAR}{quote}"
            )
        blocks.append("\n".join(block))
    return "\n".join(blocks)


def _render_unverifiable_list(report: dict) -> str:
    entries = _require_list(report, "unverifiable")
    if not entries:
        return "（无）"
    lines = []
    for idx, entry in enumerate(entries):
        label = f"unverifiable[{idx}]"
        if not isinstance(entry, dict):
            raise HistoryReviewError("template_error", f"{label} 必须为对象")
        item = _str_field(_need(entry, "item", label), f"{label}.item")
        reason = _str_field(_need(entry, "reason", label), f"{label}.reason")
        required = _str_field(
            _need(entry, "required_evidence", label), f"{label}.required_evidence"
        )
        lines.append(f"- {item}：{reason}（需补：{required}）")
    return "\n".join(lines)


def _render_next_checklist(report: dict) -> str:
    entries = _require_list(report, "next_checklist")
    if not entries:
        return "（无）"
    lines = []
    for idx, entry in enumerate(entries):
        label = f"next_checklist[{idx}]"
        if not isinstance(entry, dict):
            raise HistoryReviewError("template_error", f"{label} 必须为对象")
        item = _str_field(_need(entry, "item", label), f"{label}.item")
        lines.append(f"- [ ] {item}")
    return "\n".join(lines)


def _render_ohlcv_section(report: dict) -> str:
    oi = _require_dict(report, "ohlcv_interface")
    for key in OHLCV_INTERFACE_KEYS:
        _need(oi, key, "ohlcv_interface")
    supported = _bool_text(oi["supported"], "ohlcv_interface.supported")
    version = _str_field(oi["version"], "ohlcv_interface.version")
    no_lookahead = _bool_text(
        oi["no_lookahead_required"], "ohlcv_interface.no_lookahead_required"
    )
    _str_field(oi["adapter_protocol"], "ohlcv_interface.adapter_protocol")
    _str_field(oi["visible_bars_function"], "ohlcv_interface.visible_bars_function")
    notice = _str_field(oi["notice"], "ohlcv_interface.notice")
    lines = [
        f"- supported={supported}；version={version}；no_lookahead_required={no_lookahead}",
        (
            "- 接口：OHLCVAdapter.get_bars(symbol, start, end, *, as_of)；"
            "最小防未来函数函数：visible_bars(bars, as_of)（仅保留 timestamp <= as_of 的 bars）。"
        ),
        f"- {notice}",
    ]
    return "\n".join(lines)


def _dict_at(obj: dict, key: str, where: str) -> dict:
    value = _need(obj, key, where)
    if not isinstance(value, dict):
        raise HistoryReviewError("template_error", f"{where}.{key} 必须为对象")
    return value


def _list_at(obj: dict, key: str, where: str) -> list:
    value = _need(obj, key, where)
    if not isinstance(value, list):
        raise HistoryReviewError("template_error", f"{where}.{key} 必须为数组")
    return value


def _optional_str(value, where: str):
    if value is None:
        return None
    return _str_field(value, where)


def _optional_number(value, where: str):
    if value is None:
        return None
    return _number_field(value, where)


def _optional_int(value, where: str):
    if value is None:
        return None
    return _int_field(value, where)


def _optional_bool(value, where: str):
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    raise HistoryReviewError(
        "template_error", f"{where} 必须为布尔值或 null，实得 {type(value).__name__}"
    )


def _dash_int(value, where: str) -> str:
    if value is None:
        return EM_DASH
    return str(_int_field(value, where))


def _require_all_keys(obj: dict, keys, where: str) -> None:
    for key in keys:
        _need(obj, key, where)


def _validate_market_data(market_data) -> None:
    """校验 L2 报告 ``market_data`` 的 9 键与全部子结构/类型；不符 → template_error。"""
    if not isinstance(market_data, dict):
        raise HistoryReviewError("template_error", "report.market_data 必须为对象")
    _require_all_keys(market_data, MARKET_DATA_KEYS, "market_data")
    if not isinstance(market_data["enabled"], bool):
        raise HistoryReviewError("template_error", "market_data.enabled 必须为布尔值")
    _str_field(market_data["source"], "market_data.source")
    _str_field(market_data["label"], "market_data.label")
    if not isinstance(market_data["no_lookahead"], bool):
        raise HistoryReviewError(
            "template_error", "market_data.no_lookahead 必须为布尔值"
        )
    _str_field(market_data["as_of_rule"], "market_data.as_of_rule")

    summary = market_data["summary"]
    if not isinstance(summary, dict):
        raise HistoryReviewError("template_error", "market_data.summary 必须为对象")
    _require_all_keys(summary, MARKET_SUMMARY_KEYS, "market_data.summary")
    for key in MARKET_SUMMARY_KEYS:
        _int_field(summary[key], f"market_data.summary.{key}")

    coverage = market_data["coverage"]
    if not isinstance(coverage, list):
        raise HistoryReviewError("template_error", "market_data.coverage 必须为数组")
    for index, item in enumerate(coverage):
        where = f"market_data.coverage[{index}]"
        if not isinstance(item, dict):
            raise HistoryReviewError("template_error", f"{where} 必须为对象")
        _require_all_keys(item, MARKET_COVERAGE_KEYS, where)
        _str_field(item["root"], f"{where}.root")
        if not isinstance(item["symbols"], list):
            raise HistoryReviewError("template_error", f"{where}.symbols 必须为数组")
        for symbol in item["symbols"]:
            _str_field(symbol, f"{where}.symbols")
        _optional_str(item["data_start"], f"{where}.data_start")
        _optional_str(item["data_end"], f"{where}.data_end")
        for key in ("bars_used", "features", "computed", "no_data"):
            _int_field(item[key], f"{where}.{key}")

    limitations = market_data["limitations"]
    if not isinstance(limitations, list):
        raise HistoryReviewError("template_error", "market_data.limitations 必须为数组")
    for index, item in enumerate(limitations):
        _str_field(item, f"market_data.limitations[{index}]")

    features = market_data["features"]
    if not isinstance(features, list):
        raise HistoryReviewError("template_error", "market_data.features 必须为数组")
    for index, feature in enumerate(features):
        where = f"market_data.features[{index}]"
        if not isinstance(feature, dict):
            raise HistoryReviewError("template_error", f"{where} 必须为对象")
        _require_all_keys(feature, MARKET_FEATURE_KEYS, where)
        for key in (
            "feature_id", "kind", "symbol", "side", "status",
            "entry_time", "label", "not_rule_citation",
        ):
            _str_field(feature[key], f"{where}.{key}")
        for key in (
            "trade_id", "position_id", "root", "no_data_reason", "as_of", "exit_time"
        ):
            _optional_str(feature[key], f"{where}.{key}")
        _number_field(feature["entry_price"], f"{where}.entry_price")
        _optional_number(feature["multiplier"], f"{where}.multiplier")

        window = feature["window"]
        if not isinstance(window, dict):
            raise HistoryReviewError("template_error", f"{where}.window 必须为对象")
        _require_all_keys(window, MARKET_WINDOW_KEYS, f"{where}.window")
        _optional_str(window["first_bar"], f"{where}.window.first_bar")
        _optional_str(window["last_bar"], f"{where}.window.last_bar")
        _int_field(window["bars"], f"{where}.window.bars")
        _optional_int(window["minutes_span"], f"{where}.window.minutes_span")
        _optional_int(window["missing_minutes"], f"{where}.window.missing_minutes")

        checks = feature["fill_bar_checks"]
        if not isinstance(checks, list):
            raise HistoryReviewError(
                "template_error", f"{where}.fill_bar_checks 必须为数组"
            )
        for cindex, check in enumerate(checks):
            cwhere = f"{where}.fill_bar_checks[{cindex}]"
            if not isinstance(check, dict):
                raise HistoryReviewError("template_error", f"{cwhere} 必须为对象")
            _require_all_keys(check, FILL_CHECK_KEYS, cwhere)
            _optional_str(check["fill_id"], f"{cwhere}.fill_id")
            _str_field(check["action"], f"{cwhere}.action")
            _str_field(check["time"], f"{cwhere}.time")
            _number_field(check["price"], f"{cwhere}.price")
            _str_field(check["bar_timestamp"], f"{cwhere}.bar_timestamp")
            if not isinstance(check["bar_found"], bool):
                raise HistoryReviewError(
                    "template_error", f"{cwhere}.bar_found 必须为布尔值"
                )
            _optional_number(check["bar_low"], f"{cwhere}.bar_low")
            _optional_number(check["bar_high"], f"{cwhere}.bar_high")
            _optional_bool(check["in_range"], f"{cwhere}.in_range")
            _optional_number(
                check["bar_range_position"], f"{cwhere}.bar_range_position"
            )

        excursion = feature["excursion"]
        if not isinstance(excursion, dict):
            raise HistoryReviewError("template_error", f"{where}.excursion 必须为对象")
        for ekey in ("inclusive", "interior"):
            if ekey not in excursion:
                raise HistoryReviewError(
                    "template_error", f"{where}.excursion 缺键 {ekey}"
                )
            block = excursion[ekey]
            if not isinstance(block, dict):
                raise HistoryReviewError(
                    "template_error", f"{where}.excursion.{ekey} 必须为对象"
                )
            _require_all_keys(block, EXCURSION_KEYS, f"{where}.excursion.{ekey}")
            _int_field(block["bars"], f"{where}.excursion.{ekey}.bars")
            for key in (
                "min_low", "max_high", "mfe_points", "mae_points", "mfe_usd", "mae_usd"
            ):
                _optional_number(block[key], f"{where}.excursion.{ekey}.{key}")


def _render_market_data_source_line(market_data: dict) -> str:
    source = _str_field(market_data["source"], "market_data.source")
    label = _str_field(market_data["label"], "market_data.label")
    no_lookahead = _bool_text(market_data["no_lookahead"], "market_data.no_lookahead")
    summary = market_data["summary"]
    return (
        f"source={source}；label={label}；no_lookahead={no_lookahead}；"
        f"features_total={_summary_int(summary, 'features_total')}；"
        f"computed={_summary_int(summary, 'computed')}；"
        f"no_data={_summary_int(summary, 'no_data')}"
    )


def _render_market_data_coverage_table(market_data: dict) -> str:
    coverage = market_data["coverage"]
    if not coverage:
        return "（无覆盖项）"
    lines = [
        "| root | symbols | data_start | data_end | bars_used | features | computed | no_data |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for index, item in enumerate(coverage):
        where = f"market_data.coverage[{index}]"
        root = _str_field(item["root"], f"{where}.root")
        symbols = ", ".join(
            _str_field(symbol, f"{where}.symbols") for symbol in item["symbols"]
        )
        data_start = _dash_text(item["data_start"], f"{where}.data_start")
        data_end = _dash_text(item["data_end"], f"{where}.data_end")
        bars_used = _int_field(item["bars_used"], f"{where}.bars_used")
        features = _int_field(item["features"], f"{where}.features")
        computed = _int_field(item["computed"], f"{where}.computed")
        no_data = _int_field(item["no_data"], f"{where}.no_data")
        lines.append(
            f"| {root} | {symbols} | {data_start} | {data_end} | {bars_used} | "
            f"{features} | {computed} | {no_data} |"
        )
    return "\n".join(lines)


def _render_market_data_features_table(market_data: dict) -> str:
    features = market_data["features"]
    if not features:
        return "（无行情特征）"
    lines = [
        "| feature_id | kind | symbol | side | status | no_data_reason | as_of | window_bars | minutes_span | missing_minutes | multiplier |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for index, feature in enumerate(features):
        where = f"market_data.features[{index}]"
        feature_id = _str_field(feature["feature_id"], f"{where}.feature_id")
        kind = _str_field(feature["kind"], f"{where}.kind")
        symbol = _str_field(feature["symbol"], f"{where}.symbol")
        side = _str_field(feature["side"], f"{where}.side")
        status = _str_field(feature["status"], f"{where}.status")
        reason = _dash_text(feature["no_data_reason"], f"{where}.no_data_reason")
        as_of = _dash_text(feature["as_of"], f"{where}.as_of")
        window = feature["window"]
        window_bars = _int_field(window["bars"], f"{where}.window.bars")
        minutes_span = _dash_int(window["minutes_span"], f"{where}.window.minutes_span")
        missing_minutes = _dash_int(
            window["missing_minutes"], f"{where}.window.missing_minutes"
        )
        multiplier = _fmt_price(feature["multiplier"], f"{where}.multiplier")
        lines.append(
            f"| {feature_id} | {kind} | {symbol} | {side} | {status} | {reason} | "
            f"{as_of} | {window_bars} | {minutes_span} | {missing_minutes} | {multiplier} |"
        )
    return "\n".join(lines)


def _render_excursion_table(market_data: dict, key: str) -> str:
    features = market_data["features"]
    if not features:
        return "（无行情特征）"
    lines = [
        "| feature_id | bars | min_low | max_high | mfe_points | mae_points | mfe_usd | mae_usd |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for index, feature in enumerate(features):
        where = f"market_data.features[{index}]"
        feature_id = _str_field(feature["feature_id"], f"{where}.feature_id")
        block = feature["excursion"][key]
        w = f"{where}.excursion.{key}"
        bars = _int_field(block["bars"], f"{w}.bars")
        min_low = _fmt_price(block["min_low"], f"{w}.min_low")
        max_high = _fmt_price(block["max_high"], f"{w}.max_high")
        mfe_points = _fmt_r(block["mfe_points"], f"{w}.mfe_points")
        mae_points = _fmt_r(block["mae_points"], f"{w}.mae_points")
        mfe_usd = _fmt_money(block["mfe_usd"], f"{w}.mfe_usd")
        mae_usd = _fmt_money(block["mae_usd"], f"{w}.mae_usd")
        lines.append(
            f"| {feature_id} | {bars} | {min_low} | {max_high} | {mfe_points} | "
            f"{mae_points} | {mfe_usd} | {mae_usd} |"
        )
    return "\n".join(lines)


def _render_market_data_fill_checks_table(market_data: dict) -> str:
    features = market_data["features"]
    rows = []
    for f_index, feature in enumerate(features):
        where = f"market_data.features[{f_index}]"
        feature_id = _str_field(feature["feature_id"], f"{where}.feature_id")
        for c_index, check in enumerate(feature["fill_bar_checks"]):
            rows.append((feature_id, check, f"{where}.fill_bar_checks[{c_index}]"))
    if not rows:
        return "（无成交核对项）"
    lines = [
        "| feature_id | fill_id | action | time | price | bar_timestamp | bar_found | bar_low | bar_high | in_range | bar_range_position |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for feature_id, check, where in rows:
        fill_id = _dash_text(check["fill_id"], f"{where}.fill_id")
        action = _str_field(check["action"], f"{where}.action")
        time_text = _str_field(check["time"], f"{where}.time")
        price = _fmt_price(check["price"], f"{where}.price")
        bar_timestamp = _str_field(
            check["bar_timestamp"], f"{where}.bar_timestamp"
        )
        bar_found = _bool_text(check["bar_found"], f"{where}.bar_found")
        bar_low = _fmt_price(check["bar_low"], f"{where}.bar_low")
        bar_high = _fmt_price(check["bar_high"], f"{where}.bar_high")
        in_range_value = check["in_range"]
        if in_range_value is None:
            in_range = EM_DASH
        else:
            in_range = _bool_text(in_range_value, f"{where}.in_range")
        position = _fmt_price(
            check["bar_range_position"], f"{where}.bar_range_position"
        )
        lines.append(
            f"| {feature_id} | {fill_id} | {action} | {time_text} | {price} | "
            f"{bar_timestamp} | {bar_found} | {bar_low} | {bar_high} | {in_range} | {position} |"
        )
    return "\n".join(lines)


def _render_market_data_limitations(market_data: dict) -> str:
    items = market_data["limitations"]
    if not items:
        return "（无）"
    return "\n".join(
        f"- {_str_field(item, 'market_data.limitations[]')}" for item in items
    )


def render_history_markdown(report, template_path=None) -> str:
    """渲染报告 dict（纯函数，不写文件）。

    ``template_path is None`` 时：L2 报告（``info_level=="L2"``）自动使用
    ``templates/history-review-l2.md``，其余使用 ``templates/history-review.md``；
    显式 ``template_path`` 始终优先。占位符白名单 25 个（17 个 L0 + 8 个 L2）；
    未知占位符、模板缺失、报告缺键、L2 子结构缺键/类型不符 → ``template_error``。
    输出以 ``\\n`` 结尾。
    """
    if template_path is not None:
        path = Path(template_path)
    elif isinstance(report, dict) and report.get("info_level") == "L2":
        path = _default_l2_template_path()
    else:
        path = _default_template_path()
    try:
        template = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise HistoryReviewError("template_error", f"无法读取模板文件: {exc}") from None

    placeholder_names = _PLACEHOLDER_RE.findall(template)
    for name in placeholder_names:
        if name not in ALL_PLACEHOLDERS:
            raise HistoryReviewError("template_error", f"未知占位符: {{{{{name}}}}}")

    _require_report_keys(report)

    is_l2_report = report.get("info_level") == "L2"
    uses_l2_placeholder = any(name in L2_PLACEHOLDERS for name in placeholder_names)
    if is_l2_report:
        if "market_data" not in report:
            raise HistoryReviewError("template_error", "L2 报告缺 market_data")
        _validate_market_data(report["market_data"])
    elif uses_l2_placeholder:
        raise HistoryReviewError(
            "template_error", "非 L2 报告不能使用 L2 占位符模板"
        )

    values = {
        "title": TITLE_TEXT,
        "info_level": report["info_level"],
        "market_data_notice": report["market_data_notice"],
        "period_line": _render_period_line(report),
        "info_level_notice": report["info_level_notice"],
        "disclaimer": report["disclaimer"],
        "summary_line": _render_summary_line(report),
        "period_summary": _render_period_summary(report),
        "timeline_table": _render_timeline_table(report),
        "rule_comparison_table": _render_rule_comparison_table(report),
        "did_right_list": _render_record_list(_require_list(report, "did_right"), "did_right"),
        "did_wrong_list": _render_record_list(_require_list(report, "did_wrong"), "did_wrong"),
        "to_confirm_list": _render_to_confirm_list(report),
        "review_questions": _render_review_questions(report),
        "unverifiable_list": _render_unverifiable_list(report),
        "next_checklist": _render_next_checklist(report),
        "ohlcv_section": _render_ohlcv_section(report),
    }
    if is_l2_report and uses_l2_placeholder:
        market_data = report["market_data"]
        values.update(
            {
                "market_data_source_line": _render_market_data_source_line(market_data),
                "market_data_as_of_rule": _str_field(
                    market_data["as_of_rule"], "market_data.as_of_rule"
                ),
                "market_data_coverage_table": _render_market_data_coverage_table(
                    market_data
                ),
                "market_data_features_table": _render_market_data_features_table(
                    market_data
                ),
                "market_data_inclusive_table": _render_excursion_table(
                    market_data, "inclusive"
                ),
                "market_data_interior_table": _render_excursion_table(
                    market_data, "interior"
                ),
                "market_data_fill_checks_table": _render_market_data_fill_checks_table(
                    market_data
                ),
                "market_data_limitations": _render_market_data_limitations(market_data),
            }
        )

    rendered = _PLACEHOLDER_RE.sub(lambda match: values[match.group(1)], template)
    if not rendered.endswith("\n"):
        rendered += "\n"
    return rendered


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python3 -m premise_distill.review.history_review",
        description=(
            "历史复盘（L0 记录层 / L2 本地 OHLCV 行情）报告引擎与 Markdown 渲染"
            "（仅供学习研究，不构成投资建议）。"
        ),
    )
    parser.add_argument("--ledger", required=True, help="交割单文件路径（.csv 或 .xlsx）")
    parser.add_argument(
        "--start",
        default=None,
        help="期间起始时间（规范 UTC，YYYY-MM-DDTHH:MM:SSZ；按 entry_time 闭区间）",
    )
    parser.add_argument(
        "--end",
        default=None,
        help="期间结束时间（规范 UTC，YYYY-MM-DDTHH:MM:SSZ；按 entry_time 闭区间）",
    )
    parser.add_argument(
        "--format",
        choices=["auto", "csv", "xlsx"],
        default="auto",
        help="交割单格式（默认 auto，按扩展名判定）",
    )
    parser.add_argument("--out-json", default=None, help="报告 JSON 输出路径")
    parser.add_argument("--out-md", default=None, help="Markdown 报告输出路径")
    parser.add_argument(
        "--rubric", default=None, help="规则库 JSON 路径（默认仓库内 a-plus-rubric.json）"
    )
    parser.add_argument(
        "--template",
        default=None,
        help=(
            "Markdown 模板路径（默认按信息级别自动选择：L0 用 templates/history-review.md，"
            "L2 用 templates/history-review-l2.md）"
        ),
    )
    parser.add_argument(
        "--ohlcv",
        action="append",
        default=None,
        metavar="ROOT=PATH",
        help=(
            "本地 OHLCV CSV 行情文件（可重复）：ROOT=PATH，ROOT ∈ {NQ, ES, MNQ, MES}"
            "（大写精确），如 --ohlcv NQ=tests/fixtures/synthetic/ohlcv_nq_synthetic.csv；"
            "PATH 相对当前工作目录解析；给出后启用 L2"
        ),
    )
    return parser


def _build_csv_adapter(ohlcv_args):
    """解析可重复 ``--ohlcv ROOT=PATH``；格式错误 → HistoryReviewError(bad_ohlcv)。"""
    if not ohlcv_args:
        return None
    mapping = {}
    for spec in ohlcv_args:
        if not isinstance(spec, str) or "=" not in spec:
            raise HistoryReviewError(
                "bad_ohlcv", f"--ohlcv 必须为 ROOT=PATH 形式，实得 {spec!r}"
            )
        root, path = spec.split("=", 1)
        if root not in ROOT_SYMBOLS:
            raise HistoryReviewError(
                "bad_ohlcv",
                f"--ohlcv ROOT 必须为 {list(ROOT_SYMBOLS)} 之一（大写精确），实得 {root!r}",
            )
        if path == "":
            raise HistoryReviewError("bad_ohlcv", f"--ohlcv {root}= 的 PATH 不能为空")
        if root in mapping:
            raise HistoryReviewError("bad_ohlcv", f"--ohlcv ROOT 重复: {root}")
        mapping[root] = path
    return CsvOHLCVAdapter(mapping)


def main(argv=None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        adapter = _build_csv_adapter(args.ohlcv)
        doc = parse_ledger(args.ledger, fmt=args.format)
        report = review_history(
            doc,
            start=args.start,
            end=args.end,
            rubric_path=args.rubric,
            ohlcv=adapter,
        )
        markdown = render_history_markdown(report, template_path=args.template)

        if args.out_json:
            Path(args.out_json).write_text(
                json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
                newline="\n",
            )
        if args.out_md:
            Path(args.out_md).write_text(markdown, encoding="utf-8", newline="\n")
            summary = report["summary"]
            line = (
                f"info_level={report['info_level']} trades={summary['trades']} "
                f"open_positions={summary['open_positions']} did_right={summary['did_right']} "
                f"did_wrong={summary['did_wrong']} to_confirm={summary['to_confirm']} "
                f"rule_comparison={summary['rule_comparison']} "
                f"review_questions={summary['review_questions']} "
                f"unverifiable={summary['unverifiable']} next_checklist={summary['next_checklist']}"
            )
            if report["info_level"] == "L2":
                market_summary = report["market_data"]["summary"]
                line += (
                    f" market_features={market_summary['features_total']}"
                    f" market_computed={market_summary['computed']}"
                    f" market_no_data={market_summary['no_data']}"
                )
            print(line)
        else:
            sys.stdout.write(markdown)
        return 0
    except (HistoryReviewError, LedgerError) as exc:
        print(f"ERROR: {exc.code}: {exc.detail}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
