"""Frozen constants for the ledger parser (REQ-20261229-05 §4.1)."""

from __future__ import annotations

import re

SCHEMA_VERSION = "1.0"

TRADE_MODE = "trade"
FILL_MODE = "fill"

FORMATS = ("auto", "csv", "xlsx")

# Contract multiplier: dollars per point per contract.
MULTIPLIERS = {"NQ": 20, "MNQ": 2, "ES": 50, "MES": 5}

# Root-first alternation so MNQ/MES are not shadowed by NQ/ES.
SYMBOL_RE = re.compile(r"^(MNQ|MES|NQ|ES)([FGHJKMNQUVXZ]\d{1,4})?$")

TRADE_REQUIRED = (
    "symbol",
    "side",
    "entry_time",
    "entry_price",
    "exit_time",
    "exit_price",
    "quantity",
)

FILL_REQUIRED = ("symbol", "side", "action", "time", "price", "quantity")

SIDE_LONG = frozenset({"long", "l", "buy", "多", "做多", "多头", "买", "买入"})
SIDE_SHORT = frozenset({"short", "s", "sell", "空", "做空", "空头", "卖", "卖出"})

ACTION_OPEN = frozenset({"open", "entry", "开", "开仓", "开多", "开空", "建仓"})
ACTION_CLOSE = frozenset({"close", "exit", "平", "平仓", "平多", "平空", "平掉"})

FLAG_R_MISMATCH = "r_mismatch"
FLAG_R_UNVERIFIABLE = "r_unverifiable"
FLAG_PNL_MISMATCH = "pnl_mismatch"
FLAG_STOP_CONFLICT = "stop_conflict"
FLAG_STOP_INVALID = "stop_invalid"

# Sorted alphabetical order is the canonical ``flags`` output order.
ALL_FLAGS = (
    FLAG_PNL_MISMATCH,
    FLAG_R_MISMATCH,
    FLAG_R_UNVERIFIABLE,
    FLAG_STOP_CONFLICT,
    FLAG_STOP_INVALID,
)

# REQ §4.1.8: 17 rows in the table, 18 code values because bad_xlsx and
# unsupported_xlsx are listed together.
ERROR_CODES = (
    "file_not_found",
    "unsupported_format",
    "empty_file",
    "missing_required_column",
    "duplicate_column",
    "bad_encoding",
    "bad_number",
    "missing_value",
    "bad_quantity",
    "bad_side",
    "bad_action",
    "bad_timestamp",
    "unsupported_symbol",
    "duplicate_conflict",
    "unmatched_exit",
    "over_close",
    "bad_xlsx",
    "unsupported_xlsx",
)
