"""Tests for the Iteration 10 history-review L2 (local OHLCV) engine, adapter, template and CLI.

All data is synthetic: the repository seed ``evals/seed/synthetic_ledger.csv``
(2030 dates), inline invented trade dicts, the three 2030 synthetic OHLCV CSV
fixtures under ``tests/fixtures/synthetic/`` and CSV files written under
``tmp_path``. Nothing here reads the real corpus or needs
``XINSHEN_CORPUS_DIR``.

覆盖：CsvOHLCVAdapter 构造/解析/错误、review_history L2 报告契约与 L0 兼容、
校验顺序、防未来函数（visible_bars / as_of / 截断探针 / leaky adapter /
录制适配器）、窗口与成交核对、MFE/MAE inclusive/interior 双口径与舍入、
no_data / 未平仓 / 不倒推、模板与渲染、样例与 CLI、确定性与禁用词。
"""

from __future__ import annotations

import copy
import hashlib
import inspect
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from premise_distill.ledger import LedgerError  # noqa: E402
from premise_distill.review import (  # noqa: E402
    CsvOHLCVAdapter,
    HistoryReviewError,
    OHLCVAdapter,
    render_history_markdown,
    review_history,
    visible_bars,
)
from premise_distill.review import history_review as hr  # noqa: E402
from premise_distill.review import ohlcv as ohlcv_module  # noqa: E402
from premise_distill.review.history_review import (  # noqa: E402
    AS_OF_RULE_TEXT,
    INFO_LEVEL_NOTICE_L2,
    KNOWN_PLACEHOLDERS,
    LABEL_ENGINEERING,
    L2_PLACEHOLDERS,
    LIMITATIONS,
    MARKET_DATA_NOTICE_L2,
    NOT_RULE_CITATION_TEXT,
    NO_DATA_REASONS,
    OHLCV_NOTICE_L2,
)
from premise_distill.review.ohlcv import (  # noqa: E402
    DEFAULT_MULTIPLIERS,
    ROOT_SYMBOLS,
    symbol_root,
)

SEED = "evals/seed/synthetic_ledger.csv"
L0_TEMPLATE = REPO_ROOT / "templates" / "history-review.md"
L2_TEMPLATE = REPO_ROOT / "templates" / "history-review-l2.md"
L0_SAMPLE = REPO_ROOT / "examples" / "reports" / "history-review-sample.md"
L2_SAMPLE = REPO_ROOT / "examples" / "reports" / "history-review-l2-sample.md"
FIXTURES = {
    "NQ": "tests/fixtures/synthetic/ohlcv_nq_synthetic.csv",
    "ES": "tests/fixtures/synthetic/ohlcv_es_synthetic.csv",
    "MNQ": "tests/fixtures/synthetic/ohlcv_mnq_synthetic.csv",
}
EM_DASH = "\u2014"

L0_TOP_LEVEL_KEYS = [
    "schema_version", "report_type", "info_level", "info_level_notice",
    "market_data_read", "market_data_notice", "disclaimer", "period", "summary",
    "timeline", "rule_comparison", "did_right", "did_wrong", "to_confirm",
    "review_questions", "next_checklist", "unverifiable", "ohlcv_interface",
    "trades", "open_positions",
]
L2_TOP_LEVEL_KEYS = L0_TOP_LEVEL_KEYS + ["market_data"]
MARKET_DATA_KEYS = [
    "enabled", "source", "label", "no_lookahead", "as_of_rule",
    "summary", "coverage", "limitations", "features",
]
SUMMARY_KEYS = [
    "features_total", "computed", "no_data", "trades", "open_positions",
    "fill_checks_total", "fill_checks_bar_found", "fill_checks_in_range",
]
COVERAGE_KEYS = [
    "root", "symbols", "data_start", "data_end", "bars_used",
    "features", "computed", "no_data",
]
FEATURE_KEYS = [
    "feature_id", "kind", "trade_id", "position_id", "symbol", "root", "side",
    "status", "no_data_reason", "as_of", "entry_time", "entry_price",
    "exit_time", "multiplier", "label", "not_rule_citation", "window",
    "fill_bar_checks", "excursion",
]
WINDOW_KEYS = ["first_bar", "last_bar", "bars", "minutes_span", "missing_minutes"]
FILL_CHECK_KEYS = [
    "fill_id", "action", "time", "price", "bar_timestamp", "bar_found",
    "bar_low", "bar_high", "in_range", "bar_range_position",
]
EXCURSION_KEYS = [
    "bars", "min_low", "max_high", "mfe_points", "mae_points", "mfe_usd", "mae_usd",
]
NO_DATA_WINDOW = {
    "first_bar": None, "last_bar": None, "bars": 0,
    "minutes_span": None, "missing_minutes": None,
}
NULL_EXCURSION = {
    "bars": 0, "min_low": None, "max_high": None,
    "mfe_points": None, "mae_points": None, "mfe_usd": None, "mae_usd": None,
}
OHLCV_INTERFACE_KEYS = [
    "supported", "version", "no_lookahead_required",
    "adapter_protocol", "visible_bars_function", "notice",
]
L2_H2 = [
    "## 期间概览",
    "## 行情覆盖与数据质量",
    "## 行情特征（engineering_implementation）",
    "## 时间线",
    "## 规则对照",
    "## 做对 / 做错 / 待确认",
    "## 复盘问题（课本 §10.1 三问 / §10.2 最低要求）",
    "## 无法验证项",
    "## 下次检查表",
    "## OHLCV（v0.2 接口）",
    "## 免责声明",
]
L2_H3 = [
    "### 区间极值 inclusive（含入场 bar 与出场 bar；MFE/MAE 近似上界）",
    "### 区间极值 interior（不含入场 bar 与出场 bar；MFE/MAE 严格下界）",
    "### 成交价与 1 分钟 bar 区间核对",
    "### 行情特征边界与不可核项",
    "### 做对（记录层事实）",
    "### 做错（记录层缺陷）",
    "### 待确认（L0 口径无法验证）",
]
L0_H2 = [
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
L2_SUMMARY_LINE = (
    "info_level=L2 trades=6 open_positions=0 did_right=5 did_wrong=1 to_confirm=18 "
    "rule_comparison=5 review_questions=8 unverifiable=9 next_checklist=17 "
    "market_features=6 market_computed=6 market_no_data=0"
)
L0_SUMMARY_LINE = (
    "info_level=L0 trades=6 open_positions=0 did_right=5 did_wrong=1 to_confirm=18 "
    "rule_comparison=5 review_questions=8 unverifiable=9 next_checklist=17"
)
L2_SAMPLE_KEYWORDS = [
    "信息级别", "L2", "已读取", "不构成投资建议", "engineering_implementation",
    "inclusive", "interior", "mfe_points", "mae_points", "mfe_usd", "mae_usd",
    "in_range", "bar_found", "bar_range_position", "missing_minutes",
    "visible_bars", "v0.2", "SYN-0001", "SYN-0002", "SYN-0003", "SYN-0004",
    "SYN-0005", "SYN-0006", "REVIEW-1", "REVIEW-2", "REVIEW-3", "REVIEW-4",
    "REVIEW-5", "Q1", "Q8", "§10.1", "§10.2", EM_DASH, "防未来函数",
]

# 禁用词词表：一律用字符串拼接构造，测试文件本身不得含字面量。
_PROMISE_WORDS = [
    "稳" + "赚", "保证" + "胜率", "保证" + "收益", "必" + "赚", "包" + "赚",
    "躺" + "赚", "稳" + "赢", "荐" + "股", "保本" + "保收益",
]
_DIRECTION_WORDS = [
    "行情" + "显示", "走势" + "显示", "应该" + "会", "大概率" + "会",
    "预计" + "会涨", "预计" + "会跌", "预计" + "上涨", "预计" + "下跌",
]
_LOCAL_MARKERS = [
    "/" + "mnt" + "/", "/" + "home" + "/", "/" + "Users" + "/", "C:" + "\\",
]
_CORPUS_TOKEN = "XinShen" + "Trades"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _canon(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _run_cli(*args):
    env = dict(os.environ)
    existing = env.get("PYTHONPATH")
    env["PYTHONPATH"] = str(SRC_DIR) + (os.pathsep + existing if existing else "")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run(
        [sys.executable, "-m", "premise_distill.review.history_review", *args],
        capture_output=True,
        text=True,
        cwd=str(REPO_ROOT),
        env=env,
    )


def _bar(ts, o, h, l, c, v=10.0):
    return {
        "timestamp": ts,
        "open": float(o),
        "high": float(h),
        "low": float(l),
        "close": float(c),
        "volume": float(v),
    }


def _fill(fill_id, action, time, price, quantity=1, fee=0.0, stop_price=None, source_row=0):
    return {
        "fill_id": fill_id,
        "action": action,
        "time": time,
        "price": float(price),
        "quantity": quantity,
        "fee": fee,
        "stop_price": stop_price,
        "source_row": source_row,
    }


def _trade(
    trade_id,
    symbol,
    side,
    entry_time,
    exit_time,
    entry_price,
    exit_price,
    *,
    stop_price=99.0,
    fills=None,
    pnl_usd=40.0,
    r_multiple=2.0,
):
    return {
        "trade_id": trade_id,
        "symbol": symbol,
        "root": None,
        "side": side,
        "entry_time": entry_time,
        "exit_time": exit_time,
        "entry_price": float(entry_price),
        "exit_price": float(exit_price),
        "quantity": 1,
        "stop_price": stop_price,
        "fees": 0.0,
        "pnl_usd": pnl_usd,
        "r_multiple": r_multiple,
        "fills": list(fills) if fills is not None else [],
        "flags": [],
    }


def _open_position(symbol, side, entry_time, entry_price, *, stop_price=90.0, fills=None):
    position = {
        "symbol": symbol,
        "side": side,
        "entry_time": entry_time,
        "entry_price": float(entry_price),
        "quantity": 1,
        "stop_price": stop_price,
    }
    if fills is not None:
        position["fills"] = list(fills)
    return position


def _ledger(trades=None, open_positions=None):
    return {"trades": list(trades or []), "open_positions": list(open_positions or [])}


def _write_text(path: Path, text: str) -> str:
    path.write_text(text, encoding="utf-8", newline="\n")
    return str(path)


def _write_bars_csv(path: Path, bars, *, header="ts_event,open,high,low,close,volume", fmt="Z"):
    lines = [header]
    for bar in bars:
        ts = bar["timestamp"]
        if fmt == "Z":
            ts_text = ts
        elif fmt == "space_plus":
            ts_text = ts.replace("T", " ").replace("Z", "+00:00")
        elif fmt == "T_plus":
            ts_text = ts.replace("Z", "+00:00")
        else:
            raise AssertionError(fmt)
        lines.append(
            f"{ts_text},{bar['open']!r},{bar['high']!r},{bar['low']!r},"
            f"{bar['close']!r},{bar['volume']!r}"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return str(path)


class _RecordingAdapter:
    """Records get_bars calls; returns configured bars filtered by the call window."""

    def __init__(self, roots=None, bars=None, source=None, multipliers=None):
        self.calls = []
        if roots is not None:
            self.roots = tuple(roots)
        if bars is not None:
            self.bars = [dict(bar) for bar in bars]
        if source is not None:
            self.source = source
        if multipliers is not None:
            self.multipliers = dict(multipliers)

    def get_bars(self, symbol, start, end, *, as_of):
        self.calls.append((symbol, start, end, as_of))
        bars = getattr(self, "bars", None)
        if bars is None:
            return []
        return [
            dict(bar)
            for bar in bars
            if start <= bar["timestamp"] <= end and bar["timestamp"] <= as_of
        ]


class _LeakyAdapter:
    """Ignores start/end/as_of and returns every configured bar (leaky-by-design probe)."""

    def __init__(self, bars, source=None, roots=None):
        self.bars = [dict(bar) for bar in bars]
        if source is not None:
            self.source = source
        if roots is not None:
            self.roots = tuple(roots)

    def get_bars(self, symbol, start, end, *, as_of):
        return [dict(bar) for bar in self.bars]


class _StaticAdapter:
    """Returns the configured object as-is, or raises the configured exception."""

    def __init__(self, result=None, exc=None, source=None, roots=None):
        self.result = result
        self.exc = exc
        if source is not None:
            self.source = source
        if roots is not None:
            self.roots = tuple(roots)

    def get_bars(self, symbol, start, end, *, as_of):
        if self.exc is not None:
            raise self.exc
        return self.result


def _seed_l2():
    adapter = CsvOHLCVAdapter(dict(FIXTURES))
    return review_history(SEED, ohlcv=adapter)


def _recursive_keys(value):
    keys = set()
    if isinstance(value, dict):
        for key, child in value.items():
            keys.add(key)
            keys |= _recursive_keys(child)
    elif isinstance(value, list):
        for item in value:
            keys |= _recursive_keys(item)
    return keys


def _minutes(start_ts, end_ts):
    fmt = "%Y-%m-%dT%H:%M:%SZ"
    cur = datetime.strptime(start_ts, fmt)
    end = datetime.strptime(end_ts, fmt)
    out = []
    while cur <= end:
        out.append(cur.strftime(fmt))
        cur += timedelta(minutes=1)
    return out


# ---------------------------------------------------------------------------
# 1. Adapter construction / exports / protocol
# ---------------------------------------------------------------------------


def test_package_exports_ohlcv_and_protocol():
    import premise_distill.review as pkg

    assert list(ohlcv_module.__all__) == [
        "CsvOHLCVAdapter", "DEFAULT_MULTIPLIERS", "ROOT_SYMBOLS", "symbol_root",
    ]
    assert list(hr.__all__) == [
        "review_history", "render_history_markdown", "HistoryReviewError",
        "visible_bars", "OHLCVAdapter", "main",
    ]
    assert list(pkg.__all__) == [
        "review_entry", "render_markdown", "ReviewError",
        "review_history", "render_history_markdown", "HistoryReviewError",
    ]
    assert pkg.__dir__() == sorted(pkg.__all__)
    assert pkg.CsvOHLCVAdapter is ohlcv_module.CsvOHLCVAdapter
    assert pkg.visible_bars is hr.visible_bars
    assert pkg.OHLCVAdapter is hr.OHLCVAdapter
    assert ROOT_SYMBOLS == ("NQ", "ES", "MNQ", "MES")
    assert DEFAULT_MULTIPLIERS == {"MNQ": 2.0, "NQ": 20.0, "MES": 5.0, "ES": 50.0}
    assert symbol_root("MNQZ30") == "MNQ"
    assert symbol_root("MESZ30") == "MES"
    assert symbol_root("NQZ30") == "NQ"
    assert symbol_root("ESZ30") == "ES"
    assert symbol_root("NQ.c.0") == "NQ"
    assert symbol_root(" nqz30 ") == "NQ"
    assert symbol_root("NQ") == "NQ"
    assert symbol_root("XYZ30") is None
    assert symbol_root("") is None
    assert symbol_root(123) is None
    assert issubclass(HistoryReviewError, ValueError)
    assert isinstance(CsvOHLCVAdapter({"NQ": "nonexistent-lazy.csv"}), OHLCVAdapter)
    assert not isinstance(object(), OHLCVAdapter)


def test_adapter_construct_single_and_mapping(tmp_path):
    path = _write_text(
        tmp_path / "nq.csv",
        "ts_event,open,high,low,close,volume\n"
        "2030-03-01T14:30:00Z,100.0,101.0,99.0,100.5,10\n"
        "2030-03-01T14:31:00Z,100.5,102.0,100.0,101.5,12\n",
    )
    s = "2030-03-01T14:30:00Z"
    e = "2030-03-01T14:31:00Z"
    single = CsvOHLCVAdapter(path, symbol="NQZ30")
    assert single.source == "csv"
    assert single.roots == ("NQ",)
    assert single.multipliers == {"MNQ": 2.0, "NQ": 20.0, "MES": 5.0, "ES": 50.0}
    assert [b["timestamp"] for b in single.get_bars("NQZ30", s, e, as_of=e)] == [s, e]
    mapping = CsvOHLCVAdapter({"NQ": path})
    assert mapping.roots == ("NQ",)
    assert mapping.get_bars("NQZ30", s, e, as_of=e) == single.get_bars("NQZ30", s, e, as_of=e)

    multi = CsvOHLCVAdapter({"NQ": path, "ES": path}, multipliers={"NQ": 25.5, "ES": 5})
    assert multi.roots == ("ES", "NQ")
    assert multi.multipliers == {"MNQ": 2.0, "NQ": 25.5, "MES": 5.0, "ES": 5.0}
    unconfigured = CsvOHLCVAdapter({"NQ": path}, multipliers={"ES": 5})
    assert unconfigured.multipliers["ES"] == 5.0

    pathlike = CsvOHLCVAdapter(Path(path), symbol="nqz30")
    assert pathlike.roots == ("NQ",)
    assert pathlike.get_bars("nqz30", s, e, as_of=e) == mapping.get_bars("NQZ30", s, e, as_of=e)

    lazy = CsvOHLCVAdapter({"NQ": str(tmp_path / "does_not_exist.csv")})
    assert lazy.roots == ("NQ",)
    with pytest.raises(HistoryReviewError) as excinfo:
        lazy.get_bars("NQZ30", s, e, as_of=e)
    assert excinfo.value.code == "bad_ohlcv"


def test_adapter_construct_errors(tmp_path):
    path = _write_text(
        tmp_path / "nq.csv",
        "ts_event,open,high,low,close,volume\n2030-03-01T14:30:00Z,1,2,0.5,1.5,10\n",
    )
    bad_factories = [
        ("None", lambda: CsvOHLCVAdapter(None)),
        ("int", lambda: CsvOHLCVAdapter(123)),
        ("list", lambda: CsvOHLCVAdapter(["x"])),
        ("set", lambda: CsvOHLCVAdapter({"x"})),
        ("bool", lambda: CsvOHLCVAdapter(True)),
        ("bytes", lambda: CsvOHLCVAdapter(b"x")),
        ("empty dict", lambda: CsvOHLCVAdapter({})),
        ("empty single path", lambda: CsvOHLCVAdapter("", symbol="NQZ30")),
        ("single path without symbol", lambda: CsvOHLCVAdapter(path)),
        ("single path empty symbol", lambda: CsvOHLCVAdapter(path, symbol="")),
        ("single path unknown symbol", lambda: CsvOHLCVAdapter(path, symbol="XYZ30")),
        ("single path int symbol", lambda: CsvOHLCVAdapter(path, symbol=123)),
        ("lowercase root key", lambda: CsvOHLCVAdapter({"nq": path})),
        ("unknown root key", lambda: CsvOHLCVAdapter({"XYZ": path})),
        ("empty path value", lambda: CsvOHLCVAdapter({"NQ": ""})),
        ("int path value", lambda: CsvOHLCVAdapter({"NQ": 123})),
        ("mapping plus symbol", lambda: CsvOHLCVAdapter({"NQ": path}, symbol="NQZ30")),
        ("multipliers not dict", lambda: CsvOHLCVAdapter({"NQ": path}, multipliers=[("NQ", 20.0)])),
        ("multiplier 0", lambda: CsvOHLCVAdapter({"NQ": path}, multipliers={"NQ": 0})),
        ("multiplier negative", lambda: CsvOHLCVAdapter({"NQ": path}, multipliers={"NQ": -1.0})),
        ("multiplier bool", lambda: CsvOHLCVAdapter({"NQ": path}, multipliers={"NQ": True})),
        ("multiplier str", lambda: CsvOHLCVAdapter({"NQ": path}, multipliers={"NQ": "20"})),
        ("multiplier nan", lambda: CsvOHLCVAdapter({"NQ": path}, multipliers={"NQ": float("nan")})),
        ("multiplier inf", lambda: CsvOHLCVAdapter({"NQ": path}, multipliers={"NQ": float("inf")})),
        ("multiplier unknown key", lambda: CsvOHLCVAdapter({"NQ": path}, multipliers={"XYZ": 1.0})),
    ]
    for label, factory in bad_factories:
        with pytest.raises(HistoryReviewError) as excinfo:
            factory()
        assert excinfo.value.code == "bad_ohlcv", label
        assert excinfo.value.detail, label
        assert "bad_ohlcv" in str(excinfo.value), label


# ---------------------------------------------------------------------------
# 2. CSV parsing, validation and get_bars arguments
# ---------------------------------------------------------------------------


def test_adapter_parse_formats_aliases_bom_and_filtering(tmp_path):
    rows = [
        "2030-03-01T14:30:00Z,20000.0,20010.0,19990.0,20005.0,100",
        "2030-03-01T14:31:00Z,20005.0,20020.0,20000.0,20015.0,120",
        "2030-03-01T14:32:00Z,20015.0,20015.0,20015.0,20015.0,0",
    ]
    expected = [
        {"timestamp": "2030-03-01T14:30:00Z", "open": 20000.0, "high": 20010.0,
         "low": 19990.0, "close": 20005.0, "volume": 100.0},
        {"timestamp": "2030-03-01T14:31:00Z", "open": 20005.0, "high": 20020.0,
         "low": 20000.0, "close": 20015.0, "volume": 120.0},
        {"timestamp": "2030-03-01T14:32:00Z", "open": 20015.0, "high": 20015.0,
         "low": 20015.0, "close": 20015.0, "volume": 0.0},
    ]
    s = "2030-03-01T14:30:00Z"
    e = "2030-03-01T14:32:00Z"
    header = "ts_event,open,high,low,close,volume"
    text_a = header + "\n" + "\n".join(rows) + "\n"
    text_b = header + "\n" + "\n".join(
        r.replace("T", " ").replace("Z", "+00:00") for r in rows
    ) + "\n"
    text_c = header + "\n" + "\n".join(r.replace("Z", "+00:00") for r in rows) + "\n"
    for name, text in (("a", text_a), ("b", text_b), ("c", text_c)):
        path = _write_text(tmp_path / f"fmt_{name}.csv", text)
        got = CsvOHLCVAdapter({"NQ": path}).get_bars("NQZ30", s, e, as_of=e)
        assert got == expected, name
        assert list(got[0].keys()) == [
            "timestamp", "open", "high", "low", "close", "volume",
        ]
        assert type(got[0]["timestamp"]) is str
        for key in ("open", "high", "low", "close", "volume"):
            assert type(got[0][key]) is float

    # BOM + CRLF + 乱序表头 + 额外列 + 空白 + 空格+00:00 时间戳
    alias_text = (
        "\ufeff Close , HIGH,low, open ,  TimeStamp , Volume , extra\r\n"
        "20005.0, 20010.0 , 19990.0 , 20000.0 , "
        "2030-03-01 14:30:00+00:00, 100 , x\r\n"
    )
    alias_path = _write_text(tmp_path / "alias_bom.csv", alias_text)
    got_alias = CsvOHLCVAdapter({"NQ": alias_path}).get_bars("NQZ30", s, s, as_of=s)
    assert got_alias == [
        {"timestamp": "2030-03-01T14:30:00Z", "open": 20000.0, "high": 20010.0,
         "low": 19990.0, "close": 20005.0, "volume": 100.0}
    ]

    # datetime 别名
    dt_path = _write_text(
        tmp_path / "alias_datetime.csv",
        "datetime,open,high,low,close,volume\n"
        "2030-03-01T14:30:00Z,10.0,11.0,9.0,10.5,7\n",
    )
    assert CsvOHLCVAdapter({"NQ": dt_path}).get_bars("NQZ30", s, s, as_of=s) == [
        {"timestamp": "2030-03-01T14:30:00Z", "open": 10.0, "high": 11.0,
         "low": 9.0, "close": 10.5, "volume": 7.0}
    ]

    # 一字 bar + volume=0 合法
    flat_path = _write_text(
        tmp_path / "flat.csv",
        "ts_event,open,high,low,close,volume\n2030-03-01T14:30:00Z,5,5,5,5,0\n",
    )
    assert CsvOHLCVAdapter({"NQ": flat_path}).get_bars("NQZ30", s, s, as_of=s) == [
        {"timestamp": "2030-03-01T14:30:00Z", "open": 5.0, "high": 5.0,
         "low": 5.0, "close": 5.0, "volume": 0.0}
    ]

    adapter = CsvOHLCVAdapter({"NQ": str(tmp_path / "fmt_a.csv")})
    assert len(adapter.get_bars("NQZ30", s, s, as_of=e)) == 1
    assert len(adapter.get_bars("NQZ30", "2030-03-01T14:31:00Z", e, as_of=e)) == 2
    assert len(adapter.get_bars("NQZ30", s, "2030-03-01T14:31:00Z", as_of=e)) == 2
    assert [
        b["timestamp"] for b in adapter.get_bars("NQZ30", s, e, as_of="2030-03-01T14:31:30Z")
    ] == ["2030-03-01T14:30:00Z", "2030-03-01T14:31:00Z"]
    assert adapter.get_bars(
        "NQZ30", "2030-03-01T15:00:00Z", "2030-03-01T15:01:00Z",
        as_of="2030-03-01T15:01:00Z",
    ) == []

    first = adapter.get_bars("NQZ30", s, e, as_of=e)
    second = adapter.get_bars("NQZ30", s, e, as_of=e)
    assert first == second and first is not second
    assert first[0] is not second[0]
    first[0]["open"] = -1.0
    first[0]["timestamp"] = "bogus"
    first.append({"extra": 1})
    assert adapter.get_bars("NQZ30", s, e, as_of=e) == expected


def test_adapter_bad_csv_is_deterministic_bad_ohlcv(tmp_path):
    header = "ts_event,open,high,low,close,volume"
    cases = [
        ("empty file", ""),
        ("header only", header + "\n"),
        ("missing volume", "ts_event,open,high,low,close\n2030-03-01T14:30:00Z,1,2,1,1.5\n"),
        ("no ts alias", "time,open,high,low,close,volume\n2030-03-01T14:30:00Z,1,2,1,1.5,10\n"),
        ("two ts aliases",
         "ts_event,timestamp,open,high,low,close,volume\n"
         "2030-03-01T14:30:00Z,2030-03-01T14:30:00Z,1,2,1,1.5,10\n"),
        ("dup column", "ts_event,open,open,high,low,close,volume\n2030-03-01T14:30:00Z,1,1,2,1,1.5,10\n"),
        ("col count mismatch", header + "\n2030-03-01T14:30:00Z,1,2,1,1.5\n"),
        ("blank line",
         header + "\n2030-03-01T14:30:00Z,1,2,1,1.5,10\n\n2030-03-01T14:31:00Z,1,2,1,1.5,10\n"),
        ("naive ts", header + "\n2030-03-01T14:30:00,1,2,1,1.5,10\n"),
        ("space Z", header + "\n2030-03-01 14:30:00Z,1,2,1,1.5,10\n"),
        ("plus01", header + "\n2030-03-01T14:30:00+01:00,1,2,1,1.5,10\n"),
        ("fractional sec", header + "\n2030-03-01T14:30:00.000Z,1,2,1,1.5,10\n"),
        ("non-00 seconds", header + "\n2030-03-01T14:30:30Z,1,2,1,1.5,10\n"),
        ("feb 30", header + "\n2030-02-30T14:30:00Z,1,2,1,1.5,10\n"),
        ("month 13", header + "\n2030-13-01T14:30:00Z,1,2,1,1.5,10\n"),
        ("lowercase z", header + "\n2030-03-01t14:30:00z,1,2,1,1.5,10\n"),
        ("duplicate ts",
         header + "\n2030-03-01T14:30:00Z,1,2,1,1.5,10\n2030-03-01T14:30:00Z,1,2,1,1.5,10\n"),
        ("descending ts",
         header + "\n2030-03-01T14:31:00Z,1,2,1,1.5,10\n2030-03-01T14:30:00Z,1,2,1,1.5,10\n"),
        ("open 0", header + "\n2030-03-01T14:30:00Z,0,2,0.5,1.5,10\n"),
        ("high lt low", header + "\n2030-03-01T14:30:00Z,1,1.5,2,1.2,10\n"),
        ("high lt open", header + "\n2030-03-01T14:30:00Z,2,1.5,0.5,1.2,10\n"),
        ("low gt close", header + "\n2030-03-01T14:30:00Z,1,2,1.5,1.2,10\n"),
        ("nan close", header + "\n2030-03-01T14:30:00Z,1,2,0.5,nan,10\n"),
        ("inf high", header + "\n2030-03-01T14:30:00Z,1,inf,0.5,1.0,10\n"),
        ("text price", header + "\n2030-03-01T14:30:00Z,1,abc,0.5,1.0,10\n"),
        ("negative volume", header + "\n2030-03-01T14:30:00Z,1,2,0.5,1.5,-1\n"),
        ("nan volume", header + "\n2030-03-01T14:30:00Z,1,2,0.5,1.5,nan\n"),
        ("out-of-window invalid row",
         header + "\n2030-03-01T14:30:00Z,1,2,0.5,1.5,10\n"
         "2030-03-02T14:30:00Z,1,1.0,2,1.2,10\n"),
    ]
    s = "2030-03-01T14:30:00Z"
    e = "2030-03-01T14:32:00Z"
    for label, text in cases:
        safe = re.sub(r"\W+", "_", label)
        path = _write_text(tmp_path / f"bad_{safe}.csv", text)
        adapter = CsvOHLCVAdapter({"NQ": path})
        for _attempt in range(2):
            with pytest.raises(HistoryReviewError) as excinfo:
                adapter.get_bars("NQZ30", s, e, as_of=e)
            assert excinfo.value.code == "bad_ohlcv", label
            assert excinfo.value.detail, label
            assert "bad_ohlcv" in str(excinfo.value), label

    directory = tmp_path / "is_a_dir"
    directory.mkdir()
    with pytest.raises(HistoryReviewError) as excinfo:
        CsvOHLCVAdapter({"NQ": str(directory)}).get_bars("NQZ30", s, e, as_of=e)
    assert excinfo.value.code == "bad_ohlcv"
    missing = str(tmp_path / "nope.csv")
    with pytest.raises(HistoryReviewError) as excinfo:
        CsvOHLCVAdapter({"NQ": missing}).get_bars("NQZ30", s, e, as_of=e)
    assert excinfo.value.code == "bad_ohlcv"
    binary = tmp_path / "bad_nonutf8.csv"
    binary.write_bytes(
        b"ts_event,open,high,low,close,volume\n"
        b"2030-03-01T14:30:00Z,1,2,1,1.5,10\n\xff\xfe\x00\n"
    )
    with pytest.raises(HistoryReviewError) as excinfo:
        CsvOHLCVAdapter({"NQ": str(binary)}).get_bars("NQZ30", s, e, as_of=e)
    assert excinfo.value.code == "bad_ohlcv"


def test_adapter_get_bars_argument_validation_and_signature(tmp_path):
    path = _write_text(
        tmp_path / "nq.csv",
        "ts_event,open,high,low,close,volume\n2030-03-01T14:30:00Z,1,2,0.5,1.5,10\n",
    )
    adapter = CsvOHLCVAdapter({"NQ": path})
    s = "2030-03-01T14:30:00Z"
    e = "2030-03-01T14:32:00Z"
    bad_calls = [
        ("start naive", lambda: adapter.get_bars("NQZ30", "2030-03-01T14:30:00", e, as_of=e)),
        ("start space-Z", lambda: adapter.get_bars("NQZ30", "2030-03-01 14:30:00Z", e, as_of=e)),
        ("start empty", lambda: adapter.get_bars("NQZ30", "", e, as_of=e)),
        ("start int", lambda: adapter.get_bars("NQZ30", 123, e, as_of=e)),
        ("start None", lambda: adapter.get_bars("NQZ30", None, e, as_of=e)),
        ("end +00:00", lambda: adapter.get_bars("NQZ30", s, "2030-03-01T14:32:00+00:00", as_of=e)),
        ("as_of bad", lambda: adapter.get_bars("NQZ30", s, e, as_of="bad")),
        ("as_of naive", lambda: adapter.get_bars("NQZ30", s, e, as_of="2030-03-01T14:32:00")),
        ("as_of int", lambda: adapter.get_bars("NQZ30", s, e, as_of=123)),
        ("as_of None", lambda: adapter.get_bars("NQZ30", s, e, as_of=None)),
        ("start gt end", lambda: adapter.get_bars("NQZ30", e, s, as_of=e)),
        ("unknown symbol", lambda: adapter.get_bars("XYZ30", s, e, as_of=e)),
        ("empty symbol", lambda: adapter.get_bars("", s, e, as_of=e)),
        ("int symbol", lambda: adapter.get_bars(123, s, e, as_of=e)),
        ("root not configured", lambda: adapter.get_bars("ESZ30", s, e, as_of=e)),
    ]
    for label, call in bad_calls:
        with pytest.raises(HistoryReviewError) as excinfo:
            call()
        assert excinfo.value.code == "bad_ohlcv", label

    with pytest.raises(TypeError):
        adapter.get_bars("NQZ30", s, e, e)

    get_bars_params = list(inspect.signature(CsvOHLCVAdapter.get_bars).parameters.values())
    assert [p.name for p in get_bars_params] == ["self", "symbol", "start", "end", "as_of"]
    assert get_bars_params[-1].kind is inspect.Parameter.KEYWORD_ONLY
    init_params = list(inspect.signature(CsvOHLCVAdapter.__init__).parameters.values())
    assert [p.name for p in init_params] == ["self", "sources", "symbol", "multipliers"]
    assert [p.kind is inspect.Parameter.KEYWORD_ONLY for p in init_params[2:]] == [True, True]
    rh_params = list(inspect.signature(review_history).parameters.values())
    assert [p.name for p in rh_params] == [
        "ledger_path_or_data", "start", "end", "rubric_path", "ohlcv", "context",
    ]
    assert all(p.kind is inspect.Parameter.KEYWORD_ONLY for p in rh_params[1:])
    render_params = list(inspect.signature(render_history_markdown).parameters.values())
    assert [p.name for p in render_params] == ["report", "template_path"]
    vb_params = list(inspect.signature(visible_bars).parameters.values())
    assert [p.name for p in vb_params] == ["bars", "as_of"]


# ---------------------------------------------------------------------------
# 3. ohlcv 入参、校验顺序与 L2 报告顶层契约
# ---------------------------------------------------------------------------


def test_ohlcv_type_validation_and_validation_order(tmp_path):
    trade = _trade(
        "T-ORDER", "NQZ30", "LONG",
        "2030-05-01T14:30:00Z", "2030-05-01T14:31:00Z", 100.0, 101.0,
    )
    good = _ledger([trade])
    for bad in ([], {}, {"symbol": "NQZ30", "bars": []}, True, False, 0, "csv", object()):
        with pytest.raises(HistoryReviewError) as excinfo:
            review_history(good, ohlcv=bad)
        assert excinfo.value.code == "bad_ohlcv"
        assert excinfo.value.code != "l2_not_supported"

    with pytest.raises(HistoryReviewError) as excinfo:
        review_history(good, context={}, ohlcv=[])
    assert excinfo.value.code == "bad_context"

    bad_rubric = str(tmp_path / "missing_rubric.json")
    with pytest.raises(HistoryReviewError) as excinfo:
        review_history(good, ohlcv=[], rubric_path=bad_rubric)
    assert excinfo.value.code == "bad_ohlcv"
    with pytest.raises(HistoryReviewError) as excinfo:
        review_history(good, ohlcv=_RecordingAdapter(roots=("NQ",), bars=[]), rubric_path=bad_rubric)
    assert excinfo.value.code == "bad_rubric"

    with pytest.raises(HistoryReviewError) as excinfo:
        review_history(good, ohlcv=[], start="bad")
    assert excinfo.value.code == "bad_ohlcv"
    with pytest.raises(HistoryReviewError) as excinfo:
        review_history(good, ohlcv=_RecordingAdapter(roots=("NQ",), bars=[]), start="bad")
    assert excinfo.value.code == "bad_period"

    recorder = _RecordingAdapter(roots=("NQ",), bars=[])
    with pytest.raises(HistoryReviewError) as excinfo:
        review_history({"trades": "x"}, ohlcv=recorder)
    assert excinfo.value.code == "bad_ledger_data"
    assert recorder.calls == []
    recorder = _RecordingAdapter(roots=("NQ",), bars=[])
    with pytest.raises(LedgerError) as excinfo:
        review_history(str(tmp_path / "missing_ledger.csv"), ohlcv=recorder)
    assert excinfo.value.code == "file_not_found"
    assert recorder.calls == []
    # 坏 ledger + 非法 ohlcv：ohlcv 类型检查先于 ledger
    with pytest.raises(HistoryReviewError) as excinfo:
        review_history(str(tmp_path / "missing_ledger.csv"), ohlcv=[])
    assert excinfo.value.code == "bad_ohlcv"


def test_l2_report_top_level_contract_and_l0_parity():
    r0 = review_history(SEED)
    assert list(r0.keys()) == L0_TOP_LEVEL_KEYS
    assert "market_data" not in r0
    assert r0["info_level"] == "L0"
    assert r0["market_data_read"] is False
    l0_digest = hashlib.sha256(_canon(r0).encode("utf-8")).hexdigest()
    assert l0_digest == "1e4587b9b56e5982d615fa7e1112ffd85c815d183f5ff99c919afce0b28f7e43"

    r2 = _seed_l2()
    assert list(r2.keys()) == L2_TOP_LEVEL_KEYS
    assert r2["schema_version"] == "1.0"
    assert r2["report_type"] == "history-review"
    assert r2["info_level"] == "L2"
    assert r2["market_data_read"] is True
    assert r2["info_level_notice"] == INFO_LEVEL_NOTICE_L2
    assert r2["market_data_notice"] == MARKET_DATA_NOTICE_L2
    assert r2["disclaimer"] == r0["disclaimer"]
    assert list(r2["ohlcv_interface"].keys()) == OHLCV_INTERFACE_KEYS
    interface = r2["ohlcv_interface"]
    assert interface["supported"] is True
    assert interface["version"] == "v0.2"
    assert interface["no_lookahead_required"] is True
    assert interface["adapter_protocol"] == "OHLCVAdapter.get_bars(symbol, start, end, *, as_of) -> list[dict]"
    assert interface["visible_bars_function"] == "premise_distill.review.history_review.visible_bars"
    assert interface["notice"] == OHLCV_NOTICE_L2

    for key in (
        "schema_version", "report_type", "disclaimer", "period", "summary",
        "timeline", "rule_comparison", "did_right", "did_wrong", "to_confirm",
        "review_questions", "next_checklist", "unverifiable", "trades",
        "open_positions",
    ):
        assert _canon(r2[key]) == _canon(r0[key]), key


def test_l2_market_data_keys_order_and_frozen_texts():
    r2 = _seed_l2()
    md = r2["market_data"]
    assert list(md.keys()) == MARKET_DATA_KEYS
    assert md["enabled"] is True
    assert md["source"] == "csv"
    assert md["label"] == LABEL_ENGINEERING == "engineering_implementation"
    assert md["no_lookahead"] is True
    assert md["as_of_rule"] == AS_OF_RULE_TEXT
    assert md["limitations"] == LIMITATIONS
    assert len(md["limitations"]) == 12
    assert NO_DATA_REASONS == ["root_unknown", "root_not_configured", "no_bars"]
    merged = "\n".join(LIMITATIONS + [AS_OF_RULE_TEXT, NOT_RULE_CITATION_TEXT])
    for keyword in [
        "HTF", "DOL", "清扫", "位移", "IFVG", "CISD", "SMT", "PDA", "盘前",
        "滑点", "engineering_implementation", "inclusive", "interior",
        "不构成投资建议", "visible_bars", "as_of",
    ]:
        assert keyword in merged

    assert list(md["summary"].keys()) == SUMMARY_KEYS
    for item in md["coverage"]:
        assert list(item.keys()) == COVERAGE_KEYS
    for feature in md["features"]:
        assert list(feature.keys()) == FEATURE_KEYS
        assert feature["label"] == LABEL_ENGINEERING
        assert feature["not_rule_citation"] == NOT_RULE_CITATION_TEXT
        assert list(feature["window"].keys()) == WINDOW_KEYS
        assert list(feature["fill_bar_checks"][0].keys()) == FILL_CHECK_KEYS
        assert list(feature["excursion"].keys()) == ["inclusive", "interior"]
        for key in ("inclusive", "interior"):
            assert list(feature["excursion"][key].keys()) == EXCURSION_KEYS

    forbidden_keys = {"citations", "source_id", "rule_id", "quote"}
    assert _recursive_keys(md) & forbidden_keys == set()
    serialized = _canon(r2)
    assert "2026-" not in serialized
    for marker in _LOCAL_MARKERS:
        assert marker not in serialized
    assert _CORPUS_TOKEN not in serialized


# ---------------------------------------------------------------------------
# 4. 防未来函数：visible_bars / 截断探针 / leaky adapter / 录制调用
# ---------------------------------------------------------------------------


def test_visible_bars_and_truncation_probe(tmp_path):
    bars = [
        _bar("2030-03-01T14:00:00Z", 1.0, 2.0, 0.5, 1.5),
        _bar("2030-03-01T14:05:00Z", 1.5, 2.5, 1.0, 2.0),
        _bar("2030-03-01T14:10:00Z", 2.0, 3.0, 1.5, 2.5),
    ]
    before = copy.deepcopy(bars)
    visible = visible_bars(bars, "2030-03-01T14:05:00Z")
    assert [b["timestamp"] for b in visible] == [
        "2030-03-01T14:00:00Z", "2030-03-01T14:05:00Z",
    ]
    assert visible == bars[:2] and visible is not bars
    assert visible[0] is not bars[0]
    assert bars == before
    for bad_bars, bad_as_of in (
        (tuple(bars), "2030-03-01T14:05:00Z"),
        (None, "2030-03-01T14:05:00Z"),
        (bars, "2030-03-01T14:05:00"),
        (bars, "2030-03-01 14:05:00Z"),
        (bars, 123),
        ([{"open": 1.0}], "2030-03-01T14:05:00Z"),
        ([{"timestamp": "bogus"}], "2030-03-01T14:05:00Z"),
        (["x"], "2030-03-01T14:05:00Z"),
    ):
        with pytest.raises(HistoryReviewError) as excinfo:
            visible_bars(bad_bars, bad_as_of)
        assert excinfo.value.code == "bad_ohlcv"

    fills = [
        _fill("T-TR-E", "OPEN", "2030-05-01T14:30:00Z", 100.0),
        _fill("T-TR-X", "CLOSE", "2030-05-01T14:34:00Z", 103.0),
    ]
    trade = _trade(
        "T-TR", "NQZ30", "LONG",
        "2030-05-01T14:30:00Z", "2030-05-01T14:34:00Z", 100.0, 103.0,
        stop_price=99.0, fills=fills,
    )
    window_bars = [
        _bar("2030-05-01T14:30:00Z", 100, 101.0, 99.5, 100.5),
        _bar("2030-05-01T14:31:00Z", 100.5, 102.0, 100.0, 101.5),
        _bar("2030-05-01T14:32:00Z", 101.5, 103.0, 101.0, 102.5),
        _bar("2030-05-01T14:33:00Z", 102.5, 102.8, 101.8, 102.0),
        _bar("2030-05-01T14:34:00Z", 102.0, 104.5, 101.9, 103.0),
    ]
    pre_bars = [
        _bar("2030-05-01T14:25:00Z", 90, 91, 89, 90.5),
        _bar("2030-05-01T14:29:00Z", 95, 96, 94, 95),
    ]
    future_extreme = [
        _bar("2030-05-01T14:35:00Z", 103, 999.0, 0.5, 103),
        _bar("2030-05-01T14:40:00Z", 103, 2000.0, 0.5, 103),
    ]
    future_other = [
        _bar("2030-05-01T14:35:00Z", 103, 120.0, 90.0, 103),
        _bar("2030-05-01T14:50:00Z", 103, 500.0, 1.0, 103),
    ]
    path_a = _write_bars_csv(tmp_path / "a.csv", pre_bars + window_bars + future_extreme)
    path_b = _write_bars_csv(tmp_path / "b.csv", pre_bars + window_bars + future_other)
    path_c = _write_bars_csv(tmp_path / "c.csv", window_bars)
    results = [
        review_history(_ledger([trade]), ohlcv=CsvOHLCVAdapter({"NQ": path}))["market_data"]
        for path in (path_a, path_b, path_c)
    ]
    assert _canon(results[0]) == _canon(results[1]) == _canon(results[2])
    feature = results[0]["features"][0]
    assert feature["excursion"]["inclusive"]["max_high"] == 104.5
    assert feature["excursion"]["inclusive"]["min_low"] == 99.5
    assert results[0]["coverage"][0]["data_end"] <= feature["as_of"]


def test_leaky_adapter_and_recording_adapter_call_args():
    fills = [
        _fill("T-LK-E", "OPEN", "2030-05-01T14:30:00Z", 100.0),
        _fill("T-LK-X", "CLOSE", "2030-05-01T14:34:00Z", 103.0),
    ]
    trade = _trade(
        "T-LK", "NQZ30", "LONG",
        "2030-05-01T14:30:00Z", "2030-05-01T14:34:00Z", 100.0, 103.0,
        stop_price=99.0, fills=fills,
    )
    all_bars = [
        _bar("2030-05-01T14:25:00Z", 90, 91, 89, 90.5),
        _bar("2030-05-01T14:29:00Z", 95, 96, 94, 95),
        _bar("2030-05-01T14:30:00Z", 100, 101.0, 99.5, 100.5),
        _bar("2030-05-01T14:31:00Z", 100.5, 102.0, 100.0, 101.5),
        _bar("2030-05-01T14:32:00Z", 101.5, 103.0, 101.0, 102.5),
        _bar("2030-05-01T14:33:00Z", 102.5, 102.8, 101.8, 102.0),
        _bar("2030-05-01T14:34:00Z", 102.0, 104.5, 101.9, 103.0),
        _bar("2030-05-01T14:35:00Z", 103, 999.0, 0.5, 103),
        _bar("2030-05-01T14:40:00Z", 103, 2000.0, 0.5, 103),
    ]
    recorder = _RecordingAdapter(roots=("NQ",), bars=all_bars)
    report = review_history(_ledger([trade]), ohlcv=recorder)
    assert recorder.calls == [(
        "NQZ30", "2030-05-01T14:30:00Z", "2030-05-01T14:34:00Z", "2030-05-01T14:34:00Z",
    )]
    assert report["market_data"]["source"] == "adapter"

    leaky = _LeakyAdapter(all_bars, roots=("NQ",))
    leaky_report = review_history(_ledger([trade]), ohlcv=leaky)
    assert leaky_report["market_data"]["source"] == "adapter"
    assert _canon(leaky_report["market_data"]) == _canon(report["market_data"])
    leaky_csv = _LeakyAdapter(all_bars, source="csv", roots=("NQ",))
    leaky_csv_report = review_history(_ledger([trade]), ohlcv=leaky_csv)
    assert leaky_csv_report["market_data"]["source"] == "csv"
    assert _canon(leaky_csv_report["market_data"]["features"]) == _canon(
        report["market_data"]["features"]
    )

    trade2 = _trade(
        "T-LK2", "NQZ30", "LONG",
        "2030-05-02T14:30:00Z", "2030-05-02T14:31:00Z", 100.0, 101.0,
        stop_price=99.0, fills=[],
    )
    recorder2 = _RecordingAdapter(roots=("NQ",), bars=all_bars)
    review_history(_ledger([trade, trade2]), ohlcv=recorder2)
    assert recorder2.calls == [
        ("NQZ30", "2030-05-01T14:30:00Z", "2030-05-01T14:34:00Z", "2030-05-01T14:34:00Z"),
        ("NQZ30", "2030-05-02T14:30:00Z", "2030-05-02T14:31:00Z", "2030-05-02T14:31:00Z"),
    ]

    position = _open_position(
        "NQZ30", "LONG", "2030-06-03T14:30:00Z", 100.0,
        fills=[_fill("OPEN-001-E", "OPEN", "2030-06-03T14:30:00Z", 100.0)],
    )
    recorder3 = _RecordingAdapter(roots=("NQ",), bars=all_bars)
    review_history(_ledger([], [position]), ohlcv=recorder3)
    assert recorder3.calls == [(
        "NQZ30", "2030-06-03T14:30:00Z", "9999-12-31T23:59:59Z", "9999-12-31T23:59:59Z",
    )]

    unconfigured = _RecordingAdapter(roots=("NQ",), bars=[])
    unknown_trade = _trade(
        "T-XYZ", "XYZ30", "LONG",
        "2030-06-01T14:30:00Z", "2030-06-01T14:31:00Z", 100.0, 101.0,
    )
    es_trade = _trade(
        "T-ES", "ESZ30", "LONG",
        "2030-06-01T14:30:00Z", "2030-06-01T14:31:00Z", 100.0, 101.0,
    )
    review_history(_ledger([unknown_trade, es_trade]), ohlcv=unconfigured)
    assert unconfigured.calls == []


def test_adapter_return_validation_all_bad_ohlcv():
    trade = _trade(
        "T-RET", "NQZ30", "LONG",
        "2030-05-01T14:30:00Z", "2030-05-01T14:34:00Z", 100.0, 103.0,
    )
    ledger = _ledger([trade])
    good = _bar("2030-05-01T14:30:00Z", 100, 101, 99, 100.5)
    bad_results = [
        ("tuple", (good,)),
        ("none", None),
        ("non dict bar", ["x"]),
        ("missing key", [{"timestamp": "2030-05-01T14:30:00Z"}]),
        ("space Z ts", [_bar("2030-05-01 14:30:00Z", 100, 101, 99, 100.5)]),
        ("non-00 seconds", [_bar("2030-05-01T14:30:30Z", 100, 101, 99, 100.5)]),
        ("bad calendar", [_bar("2030-02-30T14:30:00Z", 100, 101, 99, 100.5)]),
        ("lowercase z", [_bar("2030-05-01t14:30:00z", 100, 101, 99, 100.5)]),
        ("open zero", [_bar("2030-05-01T14:30:00Z", 0, 101, 99, 100.5)]),
        ("high lt low", [{"timestamp": "2030-05-01T14:30:00Z", "open": 100.0,
                          "high": 98.0, "low": 99.0, "close": 100.0, "volume": 10.0}]),
        ("high lt close", [{"timestamp": "2030-05-01T14:30:00Z", "open": 100.0,
                            "high": 101.0, "low": 99.0, "close": 102.0, "volume": 10.0}]),
        ("low gt open", [{"timestamp": "2030-05-01T14:30:00Z", "open": 98.0,
                          "high": 101.0, "low": 99.0, "close": 100.0, "volume": 10.0}]),
        ("nan close", [{"timestamp": "2030-05-01T14:30:00Z", "open": 100.0,
                        "high": 101.0, "low": 99.0, "close": float("nan"), "volume": 10.0}]),
        ("inf high", [{"timestamp": "2030-05-01T14:30:00Z", "open": 100.0,
                       "high": float("inf"), "low": 99.0, "close": 100.0, "volume": 10.0}]),
        ("negative volume", [{"timestamp": "2030-05-01T14:30:00Z", "open": 100.0,
                              "high": 101.0, "low": 99.0, "close": 100.0, "volume": -1.0}]),
        ("bool volume", [{"timestamp": "2030-05-01T14:30:00Z", "open": 100.0,
                          "high": 101.0, "low": 99.0, "close": 100.0, "volume": True}]),
        ("str open", [{"timestamp": "2030-05-01T14:30:00Z", "open": "100",
                       "high": 101.0, "low": 99.0, "close": 100.0, "volume": 10.0}]),
        ("duplicate ts", [good, dict(good)]),
        ("descending ts", [
            dict(good, timestamp="2030-05-01T14:31:00Z"),
            dict(good, timestamp="2030-05-01T14:30:00Z"),
        ]),
        ("future invalid bar", [
            good,
            {"timestamp": "2030-05-01T14:35:00Z", "open": 100.0,
             "high": 98.0, "low": 99.0, "close": 100.0, "volume": 10.0},
        ]),
    ]
    for label, result in bad_results:
        with pytest.raises(HistoryReviewError) as excinfo:
            review_history(
                ledger, ohlcv=_StaticAdapter(result=result, roots=("NQ",), source="csv")
            )
        assert excinfo.value.code == "bad_ohlcv", label

    with pytest.raises(HistoryReviewError) as excinfo:
        review_history(ledger, ohlcv=_StaticAdapter(exc=RuntimeError("boom"), roots=("NQ",)))
    assert excinfo.value.code == "bad_ohlcv"
    assert "RuntimeError" in excinfo.value.detail

    custom = HistoryReviewError("bad_ohlcv", "custom adapter detail")
    with pytest.raises(HistoryReviewError) as excinfo:
        review_history(ledger, ohlcv=_StaticAdapter(exc=custom, roots=("NQ",)))
    assert excinfo.value is custom
    assert excinfo.value.detail == "custom adapter detail"


# ---------------------------------------------------------------------------
# 5. 行情特征语义：窗口 / 成交核对 / MFE·MAE / no_data / 未平仓 / 不倒推
# ---------------------------------------------------------------------------


def _run_probe(trades, opens, bars, *, multipliers=None, roots=("NQ", "ES", "MNQ", "MES"), source=None):
    adapter = _RecordingAdapter(roots=roots, bars=bars, multipliers=multipliers, source=source)
    return review_history(_ledger(trades, opens), ohlcv=adapter), adapter


def test_long_inclusive_and_interior_excursion():
    fills = [
        _fill("T-LONG-E", "OPEN", "2030-05-01T14:30:00Z", 100.0),
        _fill("T-LONG-X", "CLOSE", "2030-05-01T14:34:00Z", 103.0),
    ]
    trade = _trade(
        "T-LONG", "NQZ30", "LONG",
        "2030-05-01T14:30:00Z", "2030-05-01T14:34:00Z", 100.0, 103.0,
        stop_price=99.0, fills=fills,
    )
    bars = [
        _bar("2030-05-01T14:25:00Z", 90, 91, 89, 90.5),
        _bar("2030-05-01T14:29:00Z", 95, 96, 94, 95),
        _bar("2030-05-01T14:30:00Z", 100, 101.0, 99.5, 100.5),
        _bar("2030-05-01T14:31:00Z", 100.5, 102.0, 100.0, 101.5),
        _bar("2030-05-01T14:32:00Z", 101.5, 103.0, 101.0, 102.5),
        _bar("2030-05-01T14:33:00Z", 102.5, 102.8, 101.8, 102.0),
        _bar("2030-05-01T14:34:00Z", 102.0, 104.5, 101.9, 103.0),
        _bar("2030-05-01T14:35:00Z", 103, 200.0, 50.0, 103),
        _bar("2030-05-01T14:40:00Z", 103, 300.0, 1.0, 103),
    ]
    report, adapter = _run_probe([trade], [], bars)
    md = report["market_data"]
    assert len(adapter.calls) == 1
    assert adapter.calls[0] == (
        "NQZ30", "2030-05-01T14:30:00Z", "2030-05-01T14:34:00Z", "2030-05-01T14:34:00Z",
    )
    feature = md["features"][0]
    assert feature["feature_id"] == "T-LONG"
    assert feature["kind"] == "trade"
    assert feature["trade_id"] == "T-LONG"
    assert feature["position_id"] is None
    assert feature["symbol"] == "NQZ30"
    assert feature["root"] == "NQ"
    assert feature["side"] == "LONG"
    assert feature["status"] == "computed"
    assert feature["no_data_reason"] is None
    assert feature["as_of"] == "2030-05-01T14:34:00Z"
    assert feature["entry_time"] == "2030-05-01T14:30:00Z"
    assert feature["entry_price"] == 100.0
    assert feature["exit_time"] == "2030-05-01T14:34:00Z"
    assert feature["multiplier"] == 20.0
    assert feature["window"] == {
        "first_bar": "2030-05-01T14:30:00Z",
        "last_bar": "2030-05-01T14:34:00Z",
        "bars": 5, "minutes_span": 5, "missing_minutes": 0,
    }
    assert feature["excursion"]["inclusive"] == {
        "bars": 5, "min_low": 99.5, "max_high": 104.5,
        "mfe_points": 4.5, "mae_points": 0.5, "mfe_usd": 90.0, "mae_usd": 10.0,
    }
    assert feature["excursion"]["interior"] == {
        "bars": 3, "min_low": 100.0, "max_high": 103.0,
        "mfe_points": 3.0, "mae_points": 0.0, "mfe_usd": 60.0, "mae_usd": 0.0,
    }
    assert feature["fill_bar_checks"] == [
        {"fill_id": "T-LONG-E", "action": "OPEN", "time": "2030-05-01T14:30:00Z",
         "price": 100.0, "bar_timestamp": "2030-05-01T14:30:00Z", "bar_found": True,
         "bar_low": 99.5, "bar_high": 101.0, "in_range": True, "bar_range_position": 0.3333},
        {"fill_id": "T-LONG-X", "action": "CLOSE", "time": "2030-05-01T14:34:00Z",
         "price": 103.0, "bar_timestamp": "2030-05-01T14:34:00Z", "bar_found": True,
         "bar_low": 101.9, "bar_high": 104.5, "in_range": True, "bar_range_position": 0.4231},
    ]
    assert md["summary"] == {
        "features_total": 1, "computed": 1, "no_data": 0, "trades": 1,
        "open_positions": 0, "fill_checks_total": 2, "fill_checks_bar_found": 2,
        "fill_checks_in_range": 2,
    }
    assert md["coverage"] == [{
        "root": "NQ", "symbols": ["NQZ30"],
        "data_start": "2030-05-01T14:30:00Z", "data_end": "2030-05-01T14:34:00Z",
        "bars_used": 5, "features": 1, "computed": 1, "no_data": 0,
    }]

    override, _ = _run_probe([trade], [], bars, multipliers={"NQ": 10.0})
    feature_ov = override["market_data"]["features"][0]
    assert (
        feature_ov["multiplier"],
        feature_ov["excursion"]["inclusive"]["mfe_usd"],
        feature_ov["excursion"]["inclusive"]["mae_usd"],
    ) == (10.0, 45.0, 5.0)
    assert (
        feature_ov["excursion"]["interior"]["mfe_usd"],
        feature_ov["excursion"]["interior"]["mae_usd"],
    ) == (30.0, 0.0)

    mes_trade = copy.deepcopy(trade)
    mes_trade["trade_id"] = "T-MES"
    mes_trade["symbol"] = "MESZ30"
    mes_report, _ = _run_probe([mes_trade], [], bars)
    mes_feature = mes_report["market_data"]["features"][0]
    assert mes_feature["root"] == "MES"
    assert mes_feature["multiplier"] == 5.0
    assert (
        mes_feature["excursion"]["inclusive"]["mfe_usd"],
        mes_feature["excursion"]["inclusive"]["mae_usd"],
    ) == (22.5, 2.5)


def test_short_gap_excursion_and_negative_mae_unclamped():
    fills = [
        _fill("T-SHORT-E", "OPEN", "2030-05-02T15:00:00Z", 100.0),
        _fill("T-SHORT-X", "CLOSE", "2030-05-02T15:05:00Z", 98.0),
    ]
    trade = _trade(
        "T-SHORT", "NQZ30", "SHORT",
        "2030-05-02T15:00:00Z", "2030-05-02T15:05:00Z", 100.0, 98.0,
        stop_price=101.0, fills=fills,
    )
    bars = [
        _bar("2030-05-02T15:00:00Z", 100, 100.2, 99.0, 99.5),
        _bar("2030-05-02T15:01:00Z", 99.5, 99.8, 98.8, 99.0),
        _bar("2030-05-02T15:03:00Z", 99.0, 99.5, 98.0, 98.5),
        _bar("2030-05-02T15:04:00Z", 98.5, 99.0, 97.5, 98.0),
        _bar("2030-05-02T15:05:00Z", 98.0, 98.6, 97.9, 98.0),
    ]
    report, _ = _run_probe([trade], [], bars)
    md = report["market_data"]
    feature = md["features"][0]
    assert feature["side"] == "SHORT"
    assert feature["window"] == {
        "first_bar": "2030-05-02T15:00:00Z",
        "last_bar": "2030-05-02T15:05:00Z",
        "bars": 5, "minutes_span": 6, "missing_minutes": 1,
    }
    assert feature["excursion"]["inclusive"] == {
        "bars": 5, "min_low": 97.5, "max_high": 100.2,
        "mfe_points": 2.5, "mae_points": 0.2, "mfe_usd": 50.0, "mae_usd": 4.0,
    }
    # interior 不含入场/出场 bar：mae_points 为负且不钳制
    assert feature["excursion"]["interior"] == {
        "bars": 3, "min_low": 97.5, "max_high": 99.8,
        "mfe_points": 2.5, "mae_points": -0.2, "mfe_usd": 50.0, "mae_usd": -4.0,
    }
    assert feature["fill_bar_checks"] == [
        {"fill_id": "T-SHORT-E", "action": "OPEN", "time": "2030-05-02T15:00:00Z",
         "price": 100.0, "bar_timestamp": "2030-05-02T15:00:00Z", "bar_found": True,
         "bar_low": 99.0, "bar_high": 100.2, "in_range": True, "bar_range_position": 0.8333},
        {"fill_id": "T-SHORT-X", "action": "CLOSE", "time": "2030-05-02T15:05:00Z",
         "price": 98.0, "bar_timestamp": "2030-05-02T15:05:00Z", "bar_found": True,
         "bar_low": 97.9, "bar_high": 98.6, "in_range": True, "bar_range_position": 0.1429},
    ]
    assert (md["summary"]["fill_checks_total"], md["summary"]["fill_checks_bar_found"],
            md["summary"]["fill_checks_in_range"]) == (2, 2, 2)


def test_gap_fill_minute_bar_not_found():
    fills = [
        _fill("T-GAP-E", "OPEN", "2030-05-03T15:02:00Z", 98.0),
        _fill("T-GAP-X", "CLOSE", "2030-05-03T15:03:00Z", 98.5),
    ]
    trade = _trade(
        "T-GAP", "NQZ30", "LONG",
        "2030-05-03T15:02:00Z", "2030-05-03T15:03:00Z", 98.0, 98.5,
        stop_price=97.0, fills=fills,
    )
    bars = [_bar("2030-05-03T15:03:00Z", 98.2, 98.5, 97.5, 98.4)]
    report, _ = _run_probe([trade], [], bars)
    md = report["market_data"]
    feature = md["features"][0]
    assert feature["status"] == "computed"
    assert feature["as_of"] == "2030-05-03T15:03:00Z"
    assert feature["window"] == {
        "first_bar": "2030-05-03T15:03:00Z",
        "last_bar": "2030-05-03T15:03:00Z",
        "bars": 1, "minutes_span": 2, "missing_minutes": 1,
    }
    assert feature["excursion"]["inclusive"] == {
        "bars": 1, "min_low": 97.5, "max_high": 98.5,
        "mfe_points": 0.5, "mae_points": 0.5, "mfe_usd": 10.0, "mae_usd": 10.0,
    }
    assert feature["excursion"]["interior"] == NULL_EXCURSION
    assert feature["fill_bar_checks"] == [
        {"fill_id": "T-GAP-E", "action": "OPEN", "time": "2030-05-03T15:02:00Z",
         "price": 98.0, "bar_timestamp": "2030-05-03T15:02:00Z", "bar_found": False,
         "bar_low": None, "bar_high": None, "in_range": None, "bar_range_position": None},
        {"fill_id": "T-GAP-X", "action": "CLOSE", "time": "2030-05-03T15:03:00Z",
         "price": 98.5, "bar_timestamp": "2030-05-03T15:03:00Z", "bar_found": True,
         "bar_low": 97.5, "bar_high": 98.5, "in_range": True, "bar_range_position": 1.0},
    ]
    assert (md["summary"]["fill_checks_total"], md["summary"]["fill_checks_bar_found"],
            md["summary"]["fill_checks_in_range"]) == (2, 1, 1)


def test_flat_bar_es_multiplier_and_position_null():
    fills = [
        _fill("T-FLAT-E", "OPEN", "2030-05-04T14:45:00Z", 5000.0),
        _fill("T-FLAT-X", "CLOSE", "2030-05-04T14:47:00Z", 5002.0),
    ]
    trade = _trade(
        "T-FLAT", "ESZ30", "LONG",
        "2030-05-04T14:45:00Z", "2030-05-04T14:47:00Z", 5000.0, 5002.0,
        stop_price=4998.0, fills=fills,
    )
    bars = [
        _bar("2030-05-04T14:44:00Z", 4990, 4995, 4985, 4990),
        _bar("2030-05-04T14:45:00Z", 5000.0, 5001.0, 4999.0, 5000.5),
        _bar("2030-05-04T14:46:00Z", 5000.5, 5002.0, 5000.0, 5001.5),
        _bar("2030-05-04T14:47:00Z", 5002.0, 5002.0, 5002.0, 5002.0),
    ]
    report, _ = _run_probe([trade], [], bars)
    md = report["market_data"]
    feature = md["features"][0]
    assert feature["root"] == "ES"
    assert feature["multiplier"] == 50.0
    assert feature["window"] == {
        "first_bar": "2030-05-04T14:45:00Z",
        "last_bar": "2030-05-04T14:47:00Z",
        "bars": 3, "minutes_span": 3, "missing_minutes": 0,
    }
    assert feature["excursion"]["inclusive"] == {
        "bars": 3, "min_low": 4999.0, "max_high": 5002.0,
        "mfe_points": 2.0, "mae_points": 1.0, "mfe_usd": 100.0, "mae_usd": 50.0,
    }
    assert feature["excursion"]["interior"] == {
        "bars": 1, "min_low": 5000.0, "max_high": 5002.0,
        "mfe_points": 2.0, "mae_points": 0.0, "mfe_usd": 100.0, "mae_usd": 0.0,
    }
    assert feature["fill_bar_checks"][0]["bar_range_position"] == 0.5
    flat_check = feature["fill_bar_checks"][1]
    assert flat_check["bar_found"] is True
    assert flat_check["in_range"] is True
    assert flat_check["bar_low"] == 5002.0 and flat_check["bar_high"] == 5002.0
    assert flat_check["bar_range_position"] is None
    assert md["coverage"] == [{
        "root": "ES", "symbols": ["ESZ30"],
        "data_start": "2030-05-04T14:45:00Z", "data_end": "2030-05-04T14:47:00Z",
        "bars_used": 3, "features": 1, "computed": 1, "no_data": 0,
    }]


def test_out_of_range_positions_and_negative_mfe_mnq():
    trade_oor = _trade(
        "T-OOR", "MNQZ30", "LONG",
        "2030-05-05T14:40:00Z", "2030-05-05T14:42:00Z", 15000.0, 15001.0,
        stop_price=14999.0,
        fills=[
            _fill("T-OOR-E", "OPEN", "2030-05-05T14:40:00Z", 15002.0),
            _fill("T-OOR-X", "CLOSE", "2030-05-05T14:42:00Z", 14998.9),
        ],
    )
    bars_oor = [
        _bar("2030-05-05T14:40:00Z", 15000, 15000.5, 14999.5, 15000.2),
        _bar("2030-05-05T14:41:00Z", 15000.2, 15000.8, 15000.0, 15000.5),
        _bar("2030-05-05T14:42:00Z", 15000.5, 15001.0, 15000.1, 15001.0),
    ]
    trade_neg = _trade(
        "T-NEG", "MNQZ30", "LONG",
        "2030-05-06T14:40:00Z", "2030-05-06T14:41:00Z", 15000.0, 14997.0,
        stop_price=14990.0,
        fills=[
            _fill("T-NEG-E", "OPEN", "2030-05-06T14:40:00Z", 15000.0),
            _fill("T-NEG-X", "CLOSE", "2030-05-06T14:41:00Z", 14997.0),
        ],
    )
    bars_neg = [
        _bar("2030-05-06T14:40:00Z", 14999.0, 14999.5, 14998.0, 14998.5),
        _bar("2030-05-06T14:41:00Z", 14998.5, 14998.8, 14996.0, 14997.0),
    ]
    report, _ = _run_probe([trade_oor, trade_neg], [], bars_oor + bars_neg)
    md = report["market_data"]
    assert [f["feature_id"] for f in md["features"]] == ["T-OOR", "T-NEG"]
    f_oor, f_neg = md["features"]
    assert f_oor["multiplier"] == 2.0
    assert f_oor["excursion"]["inclusive"] == {
        "bars": 3, "min_low": 14999.5, "max_high": 15001.0,
        "mfe_points": 1.0, "mae_points": 0.5, "mfe_usd": 2.0, "mae_usd": 1.0,
    }
    assert f_oor["excursion"]["interior"] == {
        "bars": 1, "min_low": 15000.0, "max_high": 15000.8,
        "mfe_points": 0.8, "mae_points": 0.0, "mfe_usd": 1.6, "mae_usd": 0.0,
    }
    assert f_oor["fill_bar_checks"][0]["in_range"] is False
    assert f_oor["fill_bar_checks"][0]["bar_range_position"] == 2.5
    assert f_oor["fill_bar_checks"][1]["in_range"] is False
    assert f_oor["fill_bar_checks"][1]["bar_range_position"] == -1.3333
    assert f_neg["excursion"]["inclusive"] == {
        "bars": 2, "min_low": 14996.0, "max_high": 14999.5,
        "mfe_points": -0.5, "mae_points": 4.0, "mfe_usd": -1.0, "mae_usd": 8.0,
    }
    assert f_neg["excursion"]["interior"] == NULL_EXCURSION
    assert f_neg["window"] == {
        "first_bar": "2030-05-06T14:40:00Z",
        "last_bar": "2030-05-06T14:41:00Z",
        "bars": 2, "minutes_span": 2, "missing_minutes": 0,
    }
    assert f_neg["fill_bar_checks"][0]["in_range"] is False
    assert f_neg["fill_bar_checks"][0]["bar_range_position"] == 1.3333
    assert f_neg["fill_bar_checks"][1]["in_range"] is True
    assert f_neg["fill_bar_checks"][1]["bar_range_position"] == 0.3571
    assert md["summary"] == {
        "features_total": 2, "computed": 2, "no_data": 0, "trades": 2,
        "open_positions": 0, "fill_checks_total": 4, "fill_checks_bar_found": 4,
        "fill_checks_in_range": 1,
    }
    assert md["coverage"] == [{
        "root": "MNQ", "symbols": ["MNQZ30"],
        "data_start": "2030-05-05T14:40:00Z", "data_end": "2030-05-06T14:41:00Z",
        "bars_used": 5, "features": 2, "computed": 2, "no_data": 0,
    }]


def test_rounding_half_up_decimal_and_multiplier_usd():
    fills = [
        _fill("T-ROUND-E", "OPEN", "2030-05-07T14:30:00Z", 100.0),
        _fill("T-ROUND-X", "CLOSE", "2030-05-07T14:31:00Z", 100.0),
    ]
    trade = _trade(
        "T-ROUND", "NQZ30", "LONG",
        "2030-05-07T14:30:00Z", "2030-05-07T14:31:00Z", 100.0, 100.0,
        stop_price=99.0, fills=fills,
    )
    bars = [
        {"timestamp": "2030-05-07T14:30:00Z", "open": 100.0, "high": 100.00025,
         "low": 99.99985, "close": 100.0, "volume": 10.0},
        {"timestamp": "2030-05-07T14:31:00Z", "open": 100.0, "high": 100.0001,
         "low": 99.9999, "close": 100.0, "volume": 10.0},
    ]
    report, _ = _run_probe([trade], [], bars)
    md = report["market_data"]
    feature = md["features"][0]
    inclusive = feature["excursion"]["inclusive"]
    assert inclusive["bars"] == 2
    assert Decimal(str(100.00025)) - Decimal(str(100.0)) == Decimal("0.00025")
    assert inclusive["mfe_points"] == 0.0003
    assert inclusive["mae_points"] == 0.0002
    # 先按未舍入点数乘乘数再 ROUND_HALF_UP 到 2 位
    assert inclusive["mfe_usd"] == 0.01
    assert inclusive["mae_usd"] == 0.0
    assert feature["excursion"]["interior"] == NULL_EXCURSION
    assert feature["fill_bar_checks"][0]["bar_range_position"] == 0.375
    assert feature["fill_bar_checks"][1]["bar_range_position"] == 0.5

    wide = copy.deepcopy(trade)
    wide["trade_id"] = "T-ROUND-MES"
    wide["symbol"] = "MESZ30"
    wide_report, _ = _run_probe([wide], [], bars)
    wide_feature = wide_report["market_data"]["features"][0]
    assert wide_feature["multiplier"] == 5.0
    assert wide_feature["excursion"]["inclusive"]["mfe_usd"] == 0.0
    assert wide_feature["excursion"]["inclusive"]["mae_usd"] == 0.0
    assert wide_feature["excursion"]["inclusive"]["mfe_points"] == 0.0003
    assert wide_feature["excursion"]["inclusive"]["mae_points"] == 0.0002


def test_no_data_reasons_and_counts():
    def make(tid, symbol):
        return _trade(
            tid, symbol, "LONG",
            "2030-06-01T14:30:00Z", "2030-06-01T14:32:00Z", 100.0, 101.0,
            fills=[
                _fill(tid + "-E", "OPEN", "2030-06-01T14:30:00Z", 100.0),
                _fill(tid + "-X", "CLOSE", "2030-06-01T14:32:00Z", 101.0),
            ],
        )

    recorder = _RecordingAdapter(roots=("NQ",), bars=[])
    report = review_history(
        _ledger([make("T-XYZ", "XYZ30"), make("T-ES", "ESZ30"), make("T-NQ", "NQZ30")]),
        ohlcv=recorder,
    )
    md = report["market_data"]
    assert len(recorder.calls) == 1
    assert recorder.calls[0] == (
        "NQZ30", "2030-06-01T14:30:00Z", "2030-06-01T14:32:00Z", "2030-06-01T14:32:00Z",
    )
    features = md["features"]
    assert [f["feature_id"] for f in features] == ["T-XYZ", "T-ES", "T-NQ"]
    assert [f["status"] for f in features] == ["no_data"] * 3
    assert [f["no_data_reason"] for f in features] == [
        "root_unknown", "root_not_configured", "no_bars",
    ]
    assert [f["root"] for f in features] == [None, "ES", "NQ"]
    assert [f["multiplier"] for f in features] == [None, 50.0, 20.0]
    assert [f["as_of"] for f in features] == ["2030-06-01T14:32:00Z"] * 3
    for feature in features:
        assert feature["window"] == NO_DATA_WINDOW
        assert feature["excursion"]["inclusive"] == NULL_EXCURSION
        assert feature["excursion"]["interior"] == NULL_EXCURSION
        assert len(feature["fill_bar_checks"]) == 2
        for check in feature["fill_bar_checks"]:
            assert check["bar_found"] is False
            assert check["bar_low"] is None and check["bar_high"] is None
            assert check["in_range"] is None and check["bar_range_position"] is None
    assert features[0]["fill_bar_checks"][0]["bar_timestamp"] == "2030-06-01T14:30:00Z"
    assert md["summary"] == {
        "features_total": 3, "computed": 0, "no_data": 3, "trades": 3,
        "open_positions": 0, "fill_checks_total": 6, "fill_checks_bar_found": 0,
        "fill_checks_in_range": 0,
    }
    assert md["coverage"] == [
        {"root": "ES", "symbols": ["ESZ30"], "data_start": None, "data_end": None,
         "bars_used": 0, "features": 1, "computed": 0, "no_data": 1},
        {"root": "NQ", "symbols": ["NQZ30"], "data_start": None, "data_end": None,
         "bars_used": 0, "features": 1, "computed": 0, "no_data": 1},
    ]


def test_open_position_no_bars_as_of_null():
    position = _open_position(
        "NQZ30", "LONG", "2030-06-02T14:30:00Z", 10.0, stop_price=9.0,
        fills=[_fill("OPEN-001-E", "OPEN", "2030-06-02T14:30:00Z", 10.0)],
    )
    bars = [_bar("2030-06-02T14:00:00Z", 9, 9.5, 8.5, 9)]
    report, adapter = _run_probe([], [position], bars)
    md = report["market_data"]
    feature = md["features"][0]
    assert feature["feature_id"] == "OPEN-001"
    assert feature["position_id"] == "OPEN-001"
    assert feature["kind"] == "open_position"
    assert feature["trade_id"] is None
    assert feature["exit_time"] is None
    assert feature["status"] == "no_data"
    assert feature["no_data_reason"] == "no_bars"
    assert feature["as_of"] is None
    assert feature["window"] == NO_DATA_WINDOW
    assert feature["fill_bar_checks"][0]["bar_found"] is False
    assert md["summary"] == {
        "features_total": 1, "computed": 0, "no_data": 1, "trades": 0,
        "open_positions": 1, "fill_checks_total": 1, "fill_checks_bar_found": 0,
        "fill_checks_in_range": 0,
    }
    assert md["coverage"] == [{
        "root": "NQ", "symbols": ["NQZ30"], "data_start": None, "data_end": None,
        "bars_used": 0, "features": 1, "computed": 0, "no_data": 1,
    }]
    assert adapter.calls == [(
        "NQZ30", "2030-06-02T14:30:00Z", "9999-12-31T23:59:59Z", "9999-12-31T23:59:59Z",
    )]


def test_open_positions_ids_windows_interior_and_fills():
    op1 = _open_position(
        "NQZ30", "LONG", "2030-06-03T14:30:00Z", 100.0, stop_price=95.0,
        fills=[
            _fill("OPEN-001-E", "OPEN", "2030-06-03T14:30:00Z", 100.0),
            _fill("OPEN-001-A", "ADD", "2030-06-03T14:32:00Z", 101.0),
        ],
    )
    bars_nq = [
        _bar("2030-06-03T14:20:00Z", 80, 85, 75, 80),
        _bar("2030-06-03T14:29:00Z", 88, 90, 88, 89),
        _bar("2030-06-03T14:30:00Z", 100, 102, 98, 101),
        _bar("2030-06-03T14:31:00Z", 101, 103, 99, 102),
        _bar("2030-06-03T14:32:00Z", 102, 104, 101, 103),
        _bar("2030-06-03T14:33:00Z", 103, 105, 102, 104),
        _bar("2030-06-03T14:34:00Z", 104, 106, 103, 105),
    ]
    report1, adapter1 = _run_probe([], [op1], bars_nq)
    md = report1["market_data"]
    feature = md["features"][0]
    assert feature["feature_id"] == "OPEN-001"
    assert feature["position_id"] == "OPEN-001"
    assert feature["kind"] == "open_position"
    assert feature["trade_id"] is None
    assert feature["exit_time"] is None
    assert feature["symbol"] == "NQZ30"
    assert feature["root"] == "NQ"
    assert feature["status"] == "computed"
    assert feature["as_of"] == "2030-06-03T14:34:00Z"
    # 入场前 bar 不计入
    assert feature["window"] == {
        "first_bar": "2030-06-03T14:30:00Z",
        "last_bar": "2030-06-03T14:34:00Z",
        "bars": 5, "minutes_span": 5, "missing_minutes": 0,
    }
    assert feature["excursion"]["inclusive"] == {
        "bars": 5, "min_low": 98.0, "max_high": 106.0,
        "mfe_points": 6.0, "mae_points": 2.0, "mfe_usd": 120.0, "mae_usd": 40.0,
    }
    # interior：不含入场 bar，保留最后一根 bar
    assert feature["excursion"]["interior"] == {
        "bars": 4, "min_low": 99.0, "max_high": 106.0,
        "mfe_points": 6.0, "mae_points": 1.0, "mfe_usd": 120.0, "mae_usd": 20.0,
    }
    assert feature["fill_bar_checks"] == [
        {"fill_id": "OPEN-001-E", "action": "OPEN", "time": "2030-06-03T14:30:00Z",
         "price": 100.0, "bar_timestamp": "2030-06-03T14:30:00Z", "bar_found": True,
         "bar_low": 98.0, "bar_high": 102.0, "in_range": True, "bar_range_position": 0.5},
        {"fill_id": "OPEN-001-A", "action": "ADD", "time": "2030-06-03T14:32:00Z",
         "price": 101.0, "bar_timestamp": "2030-06-03T14:32:00Z", "bar_found": True,
         "bar_low": 101.0, "bar_high": 104.0, "in_range": True, "bar_range_position": 0.0},
    ]
    assert adapter1.calls == [(
        "NQZ30", "2030-06-03T14:30:00Z", "9999-12-31T23:59:59Z", "9999-12-31T23:59:59Z",
    )]
    leaky = _LeakyAdapter(bars_nq, roots=("NQ",))
    leaky_report = review_history(_ledger([], [op1]), ohlcv=leaky)
    assert _canon(leaky_report["market_data"]) == _canon(md)

    op2 = _open_position("ESZ30", "SHORT", "2030-06-03T14:30:00Z", 5000.0, stop_price=5005.0, fills=[])
    bars_es = [
        _bar("2030-06-03T14:30:00Z", 5000, 5001, 4998, 4999.5),
        _bar("2030-06-03T14:31:00Z", 4999.5, 5000, 4997, 4998),
    ]
    report2, adapter2 = _run_probe([], [op2], bars_es)
    md2 = report2["market_data"]
    f2 = md2["features"][0]
    assert f2["feature_id"] == "OPEN-001"
    assert f2["side"] == "SHORT"
    assert f2["root"] == "ES"
    assert f2["multiplier"] == 50.0
    assert f2["as_of"] == "2030-06-03T14:31:00Z"
    assert f2["excursion"]["inclusive"] == {
        "bars": 2, "min_low": 4997.0, "max_high": 5001.0,
        "mfe_points": 3.0, "mae_points": 1.0, "mfe_usd": 150.0, "mae_usd": 50.0,
    }
    assert f2["excursion"]["interior"] == {
        "bars": 1, "min_low": 4997.0, "max_high": 5000.0,
        "mfe_points": 3.0, "mae_points": 0.0, "mfe_usd": 150.0, "mae_usd": 0.0,
    }
    assert f2["fill_bar_checks"] == []
    assert adapter2.calls == [(
        "ESZ30", "2030-06-03T14:30:00Z", "9999-12-31T23:59:59Z", "9999-12-31T23:59:59Z",
    )]

    # 多持仓 + trade 在前：特征顺序 = trades 原序 + open_positions 原序
    trade = _trade(
        "T-FIRST", "NQZ30", "LONG",
        "2030-06-03T14:30:00Z", "2030-06-03T14:31:00Z", 100.0, 101.0,
    )
    report3, _ = _run_probe([trade], [op1, copy.deepcopy(op1)], bars_nq)
    features3 = report3["market_data"]["features"]
    assert [f["feature_id"] for f in features3] == ["T-FIRST", "OPEN-001", "OPEN-002"]
    assert [f["position_id"] for f in features3] == [None, "OPEN-001", "OPEN-002"]
    assert all(f["trade_id"] is None for f in features3[1:])

    # open_position 缺省 fills 键 → 视为 []，仍可 computed
    bare = _open_position("NQZ30", "LONG", "2030-06-03T14:30:00Z", 100.0)
    assert "fills" not in bare
    report4, _ = _run_probe([], [bare], bars_nq)
    assert report4["market_data"]["features"][0]["fill_bar_checks"] == []
    assert report4["market_data"]["summary"]["fill_checks_total"] == 0


def test_trade_nonzero_seconds_floor_min():
    fills = [
        _fill("T-SEC-E", "OPEN", "2030-06-04T14:30:45Z", 100.0),
        _fill("T-SEC-X", "CLOSE", "2030-06-04T14:33:20Z", 102.0),
    ]
    trade = _trade(
        "T-SEC", "NQZ30", "LONG",
        "2030-06-04T14:30:45Z", "2030-06-04T14:33:20Z", 100.0, 102.0,
        stop_price=99.0, fills=fills,
    )
    bars = [
        _bar("2030-06-04T14:29:00Z", 99, 99.5, 98.5, 99),
        _bar("2030-06-04T14:30:00Z", 99, 100.5, 99.0, 100.0),
        _bar("2030-06-04T14:31:00Z", 100.0, 101.0, 99.5, 100.5),
        _bar("2030-06-04T14:32:00Z", 100.5, 102.0, 100.0, 101.5),
        _bar("2030-06-04T14:33:00Z", 101.5, 103.0, 101.0, 102.0),
        _bar("2030-06-04T14:34:00Z", 102.0, 150.0, 50.0, 102.5),
    ]
    report, adapter = _run_probe([trade], [], bars)
    md = report["market_data"]
    feature = md["features"][0]
    assert feature["as_of"] == "2030-06-04T14:33:20Z"
    assert feature["window"] == {
        "first_bar": "2030-06-04T14:30:00Z",
        "last_bar": "2030-06-04T14:33:00Z",
        "bars": 4, "minutes_span": 4, "missing_minutes": 0,
    }
    assert feature["excursion"]["inclusive"] == {
        "bars": 4, "min_low": 99.0, "max_high": 103.0,
        "mfe_points": 3.0, "mae_points": 1.0, "mfe_usd": 60.0, "mae_usd": 20.0,
    }
    assert feature["excursion"]["interior"] == {
        "bars": 2, "min_low": 99.5, "max_high": 102.0,
        "mfe_points": 2.0, "mae_points": 0.5, "mfe_usd": 40.0, "mae_usd": 10.0,
    }
    assert feature["fill_bar_checks"][0]["bar_timestamp"] == "2030-06-04T14:30:00Z"
    assert feature["fill_bar_checks"][0]["bar_range_position"] == 0.6667
    assert feature["fill_bar_checks"][1]["bar_timestamp"] == "2030-06-04T14:33:00Z"
    assert feature["fill_bar_checks"][1]["bar_range_position"] == 0.5
    assert adapter.calls == [(
        "NQZ30", "2030-06-04T14:30:00Z", "2030-06-04T14:33:20Z", "2030-06-04T14:33:20Z",
    )]
    leaky = _LeakyAdapter(bars, roots=("NQ",))
    leaky_report = review_history(_ledger([trade]), ohlcv=leaky)
    assert _canon(leaky_report["market_data"]) == _canon(md)


def test_no_back_inference_from_pnl_or_extreme_market():
    bars = [
        _bar("2030-05-08T14:30:00Z", 99, 100.5, 99.0, 100.0),
        _bar("2030-05-08T14:31:00Z", 100, 101.0, 99.5, 100.5),
        _bar("2030-05-08T14:32:00Z", 100.5, 102.0, 100.0, 101.5),
        _bar("2030-05-08T14:33:00Z", 101.5, 103.0, 101.0, 102.0),
        _bar("2030-05-08T14:34:00Z", 102.0, 104.5, 101.9, 103.0),
    ]
    fills = [
        _fill("T-PNL-E", "OPEN", "2030-05-08T14:30:00Z", 100.0),
        _fill("T-PNL-X", "CLOSE", "2030-05-08T14:34:00Z", 103.0),
    ]
    trade_pos = _trade(
        "T-PNL", "NQZ30", "LONG",
        "2030-05-08T14:30:00Z", "2030-05-08T14:34:00Z", 100.0, 103.0,
        stop_price=99.0, fills=fills, pnl_usd=60.0, r_multiple=3.0,
    )
    trade_neg = copy.deepcopy(trade_pos)
    trade_neg["pnl_usd"] = -999.0
    trade_neg["r_multiple"] = -50.0
    report_pos, _ = _run_probe([trade_pos], [], bars)
    report_neg, _ = _run_probe([trade_neg], [], bars)
    for key in ("market_data", "did_right", "did_wrong", "to_confirm", "rule_comparison"):
        assert _canon(report_neg[key]) == _canon(report_pos[key]), key

    # 缺止损交易 + 极端有利行情：did_wrong 与 L0 相同，rule_comparison 仍全 unknown
    fills_nostop = [
        _fill("T-NOSTOP-E", "OPEN", "2030-05-09T14:30:00Z", 100.0),
        _fill("T-NOSTOP-X", "CLOSE", "2030-05-09T14:32:00Z", 103.0),
    ]
    trade_nostop = _trade(
        "T-NOSTOP", "NQZ30", "LONG",
        "2030-05-09T14:30:00Z", "2030-05-09T14:32:00Z", 100.0, 103.0,
        stop_price=None, fills=fills_nostop, pnl_usd=60.0, r_multiple=None,
    )
    trade_stop = copy.deepcopy(trade_nostop)
    trade_stop["stop_price"] = 99.0
    trade_stop["r_multiple"] = 3.0
    extreme = [
        _bar("2030-05-09T14:30:00Z", 100, 150.0, 90.0, 140.0),
        _bar("2030-05-09T14:31:00Z", 140, 200.0, 80.0, 150.0),
        _bar("2030-05-09T14:32:00Z", 150, 300.0, 50.0, 160.0),
    ]
    l0_nostop = review_history(_ledger([trade_nostop]))
    l2_nostop, _ = _run_probe([trade_nostop], [], extreme)
    assert _canon(l2_nostop["did_wrong"]) == _canon(l0_nostop["did_wrong"])
    assert any((item.get("trade_id") or "") == "T-NOSTOP" for item in l2_nostop["did_wrong"])
    assert all(rc["status"] == "unknown" for rc in l2_nostop["rule_comparison"])
    assert (l2_nostop["summary"]["pass"], l2_nostop["summary"]["fail"]) == (0, 0)
    feature = l2_nostop["market_data"]["features"][0]
    assert feature["excursion"]["inclusive"]["max_high"] == 300.0
    assert feature["excursion"]["inclusive"]["mfe_points"] == 200.0
    l2_stop, _ = _run_probe([trade_stop], [], extreme)
    assert all(rc["status"] == "unknown" for rc in l2_stop["rule_comparison"])
    assert not any((item.get("trade_id") or "") == "T-NOSTOP" for item in l2_stop["did_wrong"])


def test_l2_fills_structure_errors():
    base_fill = {"fill_id": "F1", "action": "OPEN", "time": "2030-05-01T14:30:00Z", "price": 100.0}
    good_trade = _trade(
        "T-F", "NQZ30", "LONG",
        "2030-05-01T14:30:00Z", "2030-05-01T14:31:00Z", 100.0, 101.0,
        fills=[dict(base_fill)],
    )
    bad_fills = [
        ("fill not dict", ["x"]),
        ("missing fill_id", [{k: v for k, v in base_fill.items() if k != "fill_id"}]),
        ("missing action", [{k: v for k, v in base_fill.items() if k != "action"}]),
        ("missing time", [{k: v for k, v in base_fill.items() if k != "time"}]),
        ("missing price", [{k: v for k, v in base_fill.items() if k != "price"}]),
        ("fill_id int", [dict(base_fill, fill_id=7)]),
        ("action int", [dict(base_fill, action=7)]),
        ("time bad", [dict(base_fill, time="2030-05-01 14:30:00Z")]),
        ("time non-00 seconds ok", [dict(base_fill, time="2030-05-01T14:30:45Z")]),
        ("price bool", [dict(base_fill, price=True)]),
        ("price str", [dict(base_fill, price="100")]),
    ]
    for label, fills in bad_fills:
        trade = copy.deepcopy(good_trade)
        trade["fills"] = fills
        recorder = _RecordingAdapter(roots=("NQ",), bars=[])
        if label == "time non-00 seconds ok":
            review_history(_ledger([trade]), ohlcv=recorder)
            assert len(recorder.calls) == 1
            continue
        with pytest.raises(HistoryReviewError) as excinfo:
            review_history(_ledger([trade]), ohlcv=recorder)
        assert excinfo.value.code == "bad_ledger_data", label
        assert recorder.calls == [], label

    null_id_trade = copy.deepcopy(good_trade)
    null_id_trade["fills"] = [dict(base_fill, fill_id=None)]
    recorder = _RecordingAdapter(roots=("NQ",), bars=[])
    report = review_history(_ledger([null_id_trade]), ohlcv=recorder)
    check = report["market_data"]["features"][0]["fill_bar_checks"][0]
    assert check["fill_id"] is None
    assert check["bar_timestamp"] == "2030-05-01T14:30:00Z"

    bad_position = _open_position("NQZ30", "LONG", "2030-06-03T14:30:00Z", 100.0)
    bad_position["fills"] = "not-a-list"
    recorder = _RecordingAdapter(roots=("NQ",), bars=[])
    with pytest.raises(HistoryReviewError) as excinfo:
        review_history(_ledger([], [bad_position]), ohlcv=recorder)
    assert excinfo.value.code == "bad_ledger_data"
    assert recorder.calls == []


# ---------------------------------------------------------------------------
# 6. 模板 / 渲染 / 样例 / CLI / 确定性 / 禁用词
# ---------------------------------------------------------------------------


def test_l2_template_placeholders_headings_and_auto_select(tmp_path):
    template_text = L2_TEMPLATE.read_text(encoding="utf-8")
    placeholders = re.findall(r"\{\{(\w+)\}\}", template_text)
    unique_placeholders = set(placeholders)
    assert len(unique_placeholders) == 25
    assert unique_placeholders == set(KNOWN_PLACEHOLDERS) | set(L2_PLACEHOLDERS)
    assert len(L2_PLACEHOLDERS) == 8
    assert template_text.count("{{disclaimer}}") == 2
    for name in list(KNOWN_PLACEHOLDERS) + list(L2_PLACEHOLDERS):
        assert name in unique_placeholders, name
    assert template_text.rstrip("\n").endswith("本报告仅供学习研究，不构成投资建议。")

    h2 = [line for line in template_text.splitlines() if line.startswith("## ")]
    h3 = [line for line in template_text.splitlines() if line.startswith("### ")]
    assert h2 == L2_H2
    assert h3 == L2_H3
    assert len(h2) == 11 and len(h3) == 7

    report = _seed_l2()
    md_auto = render_history_markdown(report)
    md_explicit = render_history_markdown(report, template_path=str(L2_TEMPLATE))
    assert md_auto == md_explicit
    assert md_auto.endswith("\n")
    first20 = "\n".join(md_auto.splitlines()[:20])
    for keyword in ["信息级别", "L2", "已读取", "不构成投资建议", "engineering_implementation"]:
        assert keyword in first20, keyword
    assert (
        "source=csv；label=engineering_implementation；no_lookahead=true；"
        "features_total=6；computed=6；no_data=0"
    ) in md_auto
    assert EM_DASH in md_auto
    assert "| root | symbols | data_start | data_end | bars_used | features | computed | no_data |" in md_auto
    assert (
        "| feature_id | kind | symbol | side | status | no_data_reason | as_of | "
        "window_bars | minutes_span | missing_minutes | multiplier |"
    ) in md_auto
    assert (
        "| feature_id | fill_id | action | time | price | bar_timestamp | bar_found | "
        "bar_low | bar_high | in_range | bar_range_position |"
    ) in md_auto
    assert "20.0000" in md_auto

    # 显式 L0 模板可渲染 L2 报告（9 个 L0 ## 标题）
    md_l0_tpl = render_history_markdown(report, template_path=str(L0_TEMPLATE))
    for heading in L0_H2:
        assert heading in md_l0_tpl
    assert "## 行情覆盖与数据质量" not in md_l0_tpl

    # 临时模板
    tiny = _write_text(tmp_path / "tiny.md", "X {{info_level}} Y\n")
    assert render_history_markdown(report, template_path=tiny) == "X L2 Y\n"

    # L0 报告仍用 L0 模板
    l0_report = review_history(SEED)
    assert render_history_markdown(l0_report) == L0_SAMPLE.read_text(encoding="utf-8")

    # L0 报告配 L2 模板（显式）→ template_error
    with pytest.raises(HistoryReviewError) as excinfo:
        render_history_markdown(l0_report, template_path=str(L2_TEMPLATE))
    assert excinfo.value.code == "template_error"


def test_l2_template_errors(tmp_path):
    report = _seed_l2()

    unknown_tpl = _write_text(tmp_path / "unknown.md", "A {{nope_xyz}} B\n")
    for target in (report, review_history(SEED)):
        with pytest.raises(HistoryReviewError) as excinfo:
            render_history_markdown(target, template_path=unknown_tpl)
        assert excinfo.value.code == "template_error"

    with pytest.raises(HistoryReviewError) as excinfo:
        render_history_markdown(report, template_path=str(tmp_path / "missing.md"))
    assert excinfo.value.code == "template_error"

    missing_md = copy.deepcopy(report)
    del missing_md["market_data"]
    with pytest.raises(HistoryReviewError) as excinfo:
        render_history_markdown(missing_md)
    assert excinfo.value.code == "template_error"

    non_dict_md = copy.deepcopy(report)
    non_dict_md["market_data"] = "x"
    with pytest.raises(HistoryReviewError) as excinfo:
        render_history_markdown(non_dict_md)
    assert excinfo.value.code == "template_error"

    non_list_features = copy.deepcopy(report)
    non_list_features["market_data"]["features"] = "x"
    with pytest.raises(HistoryReviewError) as excinfo:
        render_history_markdown(non_list_features)
    assert excinfo.value.code == "template_error"

    missing_feature_key = copy.deepcopy(report)
    del missing_feature_key["market_data"]["features"][0]["window"]
    with pytest.raises(HistoryReviewError) as excinfo:
        render_history_markdown(missing_feature_key)
    assert excinfo.value.code == "template_error"

    missing_excursion_key = copy.deepcopy(report)
    del missing_excursion_key["market_data"]["features"][0]["excursion"]["inclusive"]["mfe_usd"]
    with pytest.raises(HistoryReviewError) as excinfo:
        render_history_markdown(missing_excursion_key)
    assert excinfo.value.code == "template_error"

    missing_fill_key = copy.deepcopy(report)
    del missing_fill_key["market_data"]["features"][0]["fill_bar_checks"][0]["in_range"]
    with pytest.raises(HistoryReviewError) as excinfo:
        render_history_markdown(missing_fill_key)
    assert excinfo.value.code == "template_error"

    bad_summary_type = copy.deepcopy(report)
    bad_summary_type["market_data"]["summary"]["computed"] = "6"
    with pytest.raises(HistoryReviewError) as excinfo:
        render_history_markdown(bad_summary_type)
    assert excinfo.value.code == "template_error"

    bad_feature_type = copy.deepcopy(report)
    bad_feature_type["market_data"]["features"][0]["entry_price"] = "100"
    with pytest.raises(HistoryReviewError) as excinfo:
        render_history_markdown(bad_feature_type)
    assert excinfo.value.code == "template_error"

    bad_window_type = copy.deepcopy(report)
    bad_window_type["market_data"]["features"][0]["window"]["bars"] = "5"
    with pytest.raises(HistoryReviewError) as excinfo:
        render_history_markdown(bad_window_type)
    assert excinfo.value.code == "template_error"

    # 显式 L2 模板配 L0 报告 → template_error
    with pytest.raises(HistoryReviewError) as excinfo:
        render_history_markdown(review_history(SEED), template_path=str(L2_TEMPLATE))
    assert excinfo.value.code == "template_error"


WINDOWS = {
    "NQ": [
        ("2030-01-15T14:30:00Z", "2030-01-15T14:48:00Z"),
        ("2030-01-16T15:10:00Z", "2030-01-16T15:42:00Z"),
        ("2030-02-11T14:35:00Z", "2030-02-11T15:05:00Z"),
    ],
    "ES": [
        ("2030-02-03T14:45:00Z", "2030-02-03T15:20:00Z"),
        ("2030-02-04T15:00:00Z", "2030-02-04T15:25:00Z"),
    ],
    "MNQ": [
        ("2030-02-18T14:40:00Z", "2030-02-18T15:12:00Z"),
    ],
}
FILL_MINUTES = {
    "NQ": [
        "2030-01-15T14:30:00Z", "2030-01-15T14:48:00Z",
        "2030-01-16T15:10:00Z", "2030-01-16T15:42:00Z",
        "2030-02-11T14:35:00Z", "2030-02-11T15:05:00Z",
    ],
    "ES": [
        "2030-02-03T14:45:00Z", "2030-02-03T15:20:00Z",
        "2030-02-04T15:00:00Z", "2030-02-04T15:25:00Z",
    ],
    "MNQ": [
        "2030-02-18T14:40:00Z", "2030-02-18T15:12:00Z",
    ],
}
EXIT_BY_TRADE = {
    "SYN-0001": "2030-01-15T14:48:00Z",
    "SYN-0002": "2030-01-16T15:42:00Z",
    "SYN-0003": "2030-02-03T15:20:00Z",
    "SYN-0004": "2030-02-04T15:25:00Z",
    "SYN-0005": "2030-02-11T15:05:00Z",
    "SYN-0006": "2030-02-18T15:12:00Z",
}


def test_seed_l2_anchors_and_fixtures_format():
    fixture_specs = [
        ("NQ", "ts_event,open,high,low,close,volume", r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:00\+00:00$", "space"),
        ("ES", "ts_event,open,high,low,close,volume", r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:00Z$", "Z"),
        ("MNQ", "timestamp,open,high,low,close,volume", r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:00\+00:00$", "plus"),
    ]
    fixture_minutes = {}
    for root, header, ts_pattern, mode in fixture_specs:
        path = REPO_ROOT / FIXTURES[root]
        text = path.read_text(encoding="utf-8")
        assert text.isascii(), root
        assert "@" not in text
        assert _CORPUS_TOKEN not in text
        for marker in _LOCAL_MARKERS:
            assert marker not in text
        lines = text.splitlines()
        assert lines[0] == header, root
        data_lines = lines[1:]
        assert 1 <= len(data_lines) <= 400, root
        timestamps = []
        for line in data_lines:
            cells = line.split(",")
            assert len(cells) == 6, (root, line)
            raw_ts = cells[0]
            assert re.match(ts_pattern, raw_ts), (root, raw_ts)
            assert raw_ts.startswith("2030-"), (root, raw_ts)
            if mode == "space":
                ts = raw_ts.replace(" ", "T").replace("+00:00", "Z")
            elif mode == "plus":
                ts = raw_ts.replace("+00:00", "Z")
            else:
                ts = raw_ts
            o, h, l, c, v = (float(x) for x in cells[1:])
            assert o > 0 and h > 0 and l > 0 and c > 0 and v >= 0
            assert h >= max(o, c, l) and l <= min(o, c, h), (root, line)
            timestamps.append(ts)
        assert timestamps == sorted(timestamps)
        assert len(set(timestamps)) == len(timestamps)
        fixture_minutes[root] = set(timestamps)

    total_missing = 0
    for root, windows in WINDOWS.items():
        for start_ts, end_ts in windows:
            span = _minutes(start_ts, end_ts)
            missing = [ts for ts in span if ts not in fixture_minutes[root]]
            assert len(missing) <= 1, (root, start_ts, missing)
            total_missing += len(missing)
            for fill_ts in FILL_MINUTES[root]:
                if start_ts <= fill_ts <= end_ts:
                    assert fill_ts in fixture_minutes[root], (root, fill_ts)
    assert total_missing >= 1

    report = _seed_l2()
    md = report["market_data"]
    assert md["summary"] == {
        "features_total": 6, "computed": 6, "no_data": 0, "trades": 6,
        "open_positions": 0, "fill_checks_total": 12,
        "fill_checks_bar_found": 12, "fill_checks_in_range": 12,
    }
    assert [item["root"] for item in md["coverage"]] == ["ES", "MNQ", "NQ"]
    for item in md["coverage"]:
        assert item["bars_used"] >= 1
        assert item["computed"] == item["features"]
        assert item["no_data"] == 0
    features = md["features"]
    assert [f["feature_id"] for f in features] == [
        "SYN-0001", "SYN-0002", "SYN-0003", "SYN-0004", "SYN-0005", "SYN-0006",
    ]
    assert all(f["status"] == "computed" for f in features)
    assert all(f["label"] == "engineering_implementation" for f in features)
    for feature in features:
        assert feature["as_of"] == EXIT_BY_TRADE[feature["feature_id"]]
        assert len(feature["fill_bar_checks"]) == 2
        for check in feature["fill_bar_checks"]:
            assert check["bar_found"] is True
            assert check["in_range"] is True
    assert any(f["window"]["missing_minutes"] >= 1 for f in features)
    assert md["source"] == "csv"
    assert md["enabled"] is True
    assert md["no_lookahead"] is True


def test_l2_sample_and_cli(tmp_path):
    report = _seed_l2()
    rendered = render_history_markdown(report)
    assert L2_SAMPLE.exists(), "examples/reports/history-review-l2-sample.md 缺失"
    sample_text = L2_SAMPLE.read_text(encoding="utf-8")
    assert sample_text == rendered
    lines = sample_text.splitlines()
    assert 80 <= len(lines) <= 600
    assert sample_text.endswith("\n")
    for keyword in L2_SAMPLE_KEYWORDS:
        assert keyword in sample_text, keyword
    assert "2026-" not in sample_text
    for marker in _LOCAL_MARKERS:
        assert marker not in sample_text
    assert _CORPUS_TOKEN not in sample_text

    out_md = tmp_path / "l2.md"
    out_json = tmp_path / "l2.json"
    result = _run_cli(
        "--ledger", SEED,
        "--ohlcv", "NQ=" + FIXTURES["NQ"],
        "--ohlcv", "ES=" + FIXTURES["ES"],
        "--ohlcv", "MNQ=" + FIXTURES["MNQ"],
        "--out-md", str(out_md),
        "--out-json", str(out_json),
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == L2_SUMMARY_LINE
    assert out_md.read_text(encoding="utf-8") == rendered
    json_report = json.loads(out_json.read_text(encoding="utf-8"))
    assert _canon(json_report) == _canon(report)

    # 无 --out-md：stdout 为 L2 Markdown 全文
    full = _run_cli(
        "--ledger", SEED,
        "--ohlcv", "NQ=" + FIXTURES["NQ"],
        "--ohlcv", "ES=" + FIXTURES["ES"],
        "--ohlcv", "MNQ=" + FIXTURES["MNQ"],
    )
    assert full.returncode == 0, full.stderr
    assert full.stdout == rendered

    # 2 月期间：4 笔交易 / 4 个特征
    feb_md = tmp_path / "l2_feb.md"
    feb = _run_cli(
        "--ledger", SEED,
        "--ohlcv", "NQ=" + FIXTURES["NQ"],
        "--ohlcv", "ES=" + FIXTURES["ES"],
        "--ohlcv", "MNQ=" + FIXTURES["MNQ"],
        "--start", "2030-02-01T00:00:00Z",
        "--end", "2030-02-28T23:59:59Z",
        "--out-md", str(feb_md),
    )
    assert feb.returncode == 0, feb.stderr
    assert "trades=4" in feb.stdout and "open_positions=0" in feb.stdout
    assert "market_features=4" in feb.stdout

    # --ohlcv 格式错误
    bad_specs = [
        ["--ohlcv", "NQ"],
        ["--ohlcv", "NQ="],
        ["--ohlcv", "=path"],
        ["--ohlcv", "XYZ=path"],
        ["--ohlcv", "NQ=a", "--ohlcv", "NQ=b"],
        ["--ohlcv", "nq=" + FIXTURES["NQ"]],
    ]
    for specs in bad_specs:
        bad = _run_cli("--ledger", SEED, *specs)
        assert bad.returncode == 2, specs
        assert "ERROR: bad_ohlcv:" in bad.stderr, (specs, bad.stderr)
    bad_csv = _write_text(tmp_path / "bad_ohlcv.csv", "foo,bar\n1,2\n")
    bad_file = _run_cli("--ledger", SEED, "--ohlcv", "NQ=" + bad_csv)
    assert bad_file.returncode == 2
    assert "ERROR: bad_ohlcv:" in bad_file.stderr

    # L0 CLI 输出不变
    l0_md = tmp_path / "l0.md"
    l0_result = _run_cli("--ledger", SEED, "--out-md", str(l0_md))
    assert l0_result.returncode == 0, l0_result.stderr
    assert l0_result.stdout.strip() == L0_SUMMARY_LINE
    assert l0_md.read_text(encoding="utf-8") == render_history_markdown(review_history(SEED))
    assert l0_md.read_text(encoding="utf-8") == L0_SAMPLE.read_text(encoding="utf-8")

    # --help
    help_result = _run_cli("--help")
    assert help_result.returncode == 0
    assert "--ohlcv" in help_result.stdout
    assert "ROOT=PATH" in help_result.stdout
    for root in ("NQ", "ES", "MNQ", "MES"):
        assert root in help_result.stdout
    assert "--context" not in help_result.stdout


def test_l2_determinism_and_no_leak_literals(tmp_path):
    adapter = CsvOHLCVAdapter(dict(FIXTURES))
    first = review_history(SEED, ohlcv=adapter)
    second = review_history(SEED, ohlcv=CsvOHLCVAdapter(dict(FIXTURES)))
    assert _canon(first) == _canon(second)
    md_first = render_history_markdown(first)
    md_second = render_history_markdown(second)
    assert md_first == md_second
    for payload in (_canon(first), md_first):
        assert "2026-" not in payload
        for marker in _LOCAL_MARKERS:
            assert marker not in payload
        assert _CORPUS_TOKEN not in payload

    out1_json = tmp_path / "run1.json"
    out1_md = tmp_path / "run1.md"
    out2_json = tmp_path / "run2.json"
    out2_md = tmp_path / "run2.md"
    common = [
        "--ledger", SEED,
        "--ohlcv", "NQ=" + FIXTURES["NQ"],
        "--ohlcv", "ES=" + FIXTURES["ES"],
        "--ohlcv", "MNQ=" + FIXTURES["MNQ"],
    ]
    r1 = _run_cli(*common, "--out-json", str(out1_json), "--out-md", str(out1_md))
    r2 = _run_cli(*common, "--out-json", str(out2_json), "--out-md", str(out2_md))
    assert r1.returncode == 0 and r2.returncode == 0
    assert r1.stdout == r2.stdout
    assert out1_json.read_bytes() == out2_json.read_bytes()
    assert out1_md.read_bytes() == out2_md.read_bytes()


def test_l2_no_banned_words_in_artifacts():
    banned = _PROMISE_WORDS + _DIRECTION_WORDS
    report = _seed_l2()
    artifacts = {
        "l2_markdown": render_history_markdown(report),
        "l2_json": _canon(report),
        "l2_template": L2_TEMPLATE.read_text(encoding="utf-8"),
        "nq_fixture": (REPO_ROOT / FIXTURES["NQ"]).read_text(encoding="utf-8"),
        "es_fixture": (REPO_ROOT / FIXTURES["ES"]).read_text(encoding="utf-8"),
        "mnq_fixture": (REPO_ROOT / FIXTURES["MNQ"]).read_text(encoding="utf-8"),
        "test_source": Path(__file__).read_text(encoding="utf-8"),
    }
    for name, text in artifacts.items():
        hits = [word for word in banned if word in text]
        assert hits == [], (name, hits)
