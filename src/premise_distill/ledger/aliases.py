"""Canonical column names, the complete frozen alias table and normalisation.

REQ-20261229-05 §4.1.2: header cells are normalised with ``strip().lower()``,
spaces and ``-`` become ``_``, repeated ``_`` are collapsed and leading and
trailing ``_`` are removed.  Chinese aliases are compared as-is.
"""

from __future__ import annotations

import re

# Canonical field -> tuple of normalised alias keys.
ALIASES: dict[str, tuple[str, ...]] = {
    "trade_id": (
        "trade_id",
        "trade_no",
        "trade_number",
        "ticket",
        "ticket_id",
        "交易编号",
        "交易id",
        "交易号",
        "订单编号",
        "编号",
    ),
    "fill_id": (
        "fill_id",
        "execution_id",
        "exec_id",
        "fill_no",
        "成交编号",
        "成交id",
        "成交号",
        "执行编号",
    ),
    "order_id": (
        "order_id",
        "order_no",
        "订单号",
        "委托编号",
        "委托号",
    ),
    "symbol": (
        "symbol",
        "ticker",
        "instrument",
        "contract",
        "contract_symbol",
        "合约",
        "合约代码",
        "代码",
        "标的",
        "品种",
    ),
    "side": (
        "side",
        "direction",
        "position_side",
        "方向",
        "多空",
        "持仓方向",
    ),
    "action": (
        "action",
        "leg",
        "leg_type",
        "open_close",
        "event",
        "开平",
        "开平标志",
        "动作",
        "类型",
    ),
    "time": (
        "time",
        "fill_time",
        "exec_time",
        "trade_time",
        "timestamp",
        "executed_at",
        "成交时间",
        "时间",
        "成交时刻",
    ),
    "price": (
        "price",
        "fill_price",
        "exec_price",
        "成交价",
        "成交价格",
        "价格",
    ),
    "entry_time": (
        "entry_time",
        "open_time",
        "entry_time_utc",
        "open_time_utc",
        "entry_at",
        "开仓时间",
        "建仓时间",
        "入场时间",
        "开仓时刻",
    ),
    "entry_price": (
        "entry_price",
        "open_price",
        "entry",
        "avg_entry_price",
        "开仓价",
        "开仓价格",
        "入场价",
        "入场价格",
        "建仓价",
    ),
    "exit_time": (
        "exit_time",
        "close_time",
        "exit_time_utc",
        "close_time_utc",
        "exit_at",
        "平仓时间",
        "离场时间",
        "出场时间",
        "平仓时刻",
    ),
    "exit_price": (
        "exit_price",
        "close_price",
        "avg_exit_price",
        "平仓价",
        "平仓价格",
        "离场价",
        "出场价",
    ),
    "quantity": (
        "quantity",
        "qty",
        "size",
        "contracts",
        "lots",
        "数量",
        "手数",
        "张数",
        "合约数",
    ),
    "stop_price": (
        "stop_price",
        "stop_loss",
        "stop_loss_price",
        "stop",
        "sl",
        "止损价",
        "止损",
        "止损位",
        "止损价格",
    ),
    "fees": (
        "fee",
        "fees",
        "commission",
        "commissions",
        "fee_usd",
        "fees_usd",
        "手续费",
        "佣金",
        "费用",
        "交易费用",
    ),
    "pnl_usd": (
        "pnl_usd",
        "pnl",
        "net_pnl",
        "realized_pnl",
        "profit",
        "profit_usd",
        "盈亏",
        "已实现盈亏",
        "净盈亏",
        "盈亏金额",
    ),
    "r_multiple": (
        "r_multiple",
        "r_mult",
        "r_multiple_recorded",
        "r",
        "r倍数",
        "r值",
    ),
    "notes": (
        "notes",
        "note",
        "remark",
        "remarks",
        "comment",
        "memo",
        "备注",
        "说明",
        "注释",
    ),
}

ALIAS_TO_FIELD: dict[str, str] = {
    alias: canonical for canonical, aliases in ALIASES.items() for alias in aliases
}

_SEPARATOR_RE = re.compile(r"[ \-]+")
_UNDERSCORE_RUN_RE = re.compile(r"_+")


def normalize_header(cell: str) -> str:
    """Normalise a header cell as frozen in REQ §4.1.2."""
    text = cell.strip().lower()
    text = _SEPARATOR_RE.sub("_", text)
    text = _UNDERSCORE_RUN_RE.sub("_", text)
    return text.strip("_")
