"""本地 CSV OHLCV 行情适配器（Iteration 10 / REQ-20261229-10 §4.3 冻结契约）。

仅使用 Python 标准库（``csv`` / ``io`` / ``math`` / ``os`` / ``re`` / ``datetime``），
不联网、不调用 LLM、不写文件。本模块**不在顶层导入**
``premise_distill.review.history_review``（避免循环导入）；所有错误统一为
``HistoryReviewError(code="bad_ohlcv")``，在错误构造路径中惰性导入该异常类。

``CsvOHLCVAdapter`` 构造时只校验配置形状、不读取文件；首次 ``get_bars`` 时读取
并整文件校验 CSV（含窗口外行），解析结果按实例缓存为不可变元组，每次调用返回
新的 list 与新的 bar dict。

本报告仅供学习研究，不构成投资建议。
"""

from __future__ import annotations

import csv
import io
import math
import os
import re
from datetime import datetime

__all__ = ["CsvOHLCVAdapter", "DEFAULT_MULTIPLIERS", "ROOT_SYMBOLS", "symbol_root"]

ROOT_SYMBOLS = ("NQ", "ES", "MNQ", "MES")
DEFAULT_MULTIPLIERS = {"MNQ": 2.0, "NQ": 20.0, "MES": 5.0, "ES": 50.0}

_BAR_KEYS = ("timestamp", "open", "high", "low", "close", "volume")
_REQUIRED_COLUMNS = ("open", "high", "low", "close", "volume")
_TS_ALIASES = ("ts_event", "timestamp", "datetime")
_TS_RE = re.compile(
    r"^(\d{4})-(\d{2})-(\d{2})(T| )(\d{2}):(\d{2}):(\d{2})(Z|\+00:00)$"
)
_UTC_ARG_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$")


def _bad_ohlcv(detail: str):
    """构造 ``HistoryReviewError(code="bad_ohlcv")``（惰性导入，避免循环导入）。"""
    from premise_distill.review.history_review import HistoryReviewError

    return HistoryReviewError("bad_ohlcv", detail or "ohlcv 输入不合法")


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_canonical_utc(value) -> bool:
    """规范 UTC 时间串 ``YYYY-MM-DDTHH:MM:SSZ`` 且为真实日历时间（不要求秒为 00）。"""
    if not isinstance(value, str) or not _UTC_ARG_RE.fullmatch(value):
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


def symbol_root(symbol):
    """按 ``ROOT_SYMBOLS`` 最长前缀匹配 symbol 的 root；无法匹配返回 ``None``。"""
    if not isinstance(symbol, str):
        return None
    text = symbol.strip().upper()
    if not text:
        return None
    best = None
    for root in ROOT_SYMBOLS:
        if text.startswith(root) and (best is None or len(root) > len(best)):
            best = root
    return best


def _path_text(value, label: str) -> str:
    if isinstance(value, os.PathLike):
        fspath = os.fspath(value)
        if not isinstance(fspath, str):
            raise _bad_ohlcv(f"{label} 必须为 str 或 str 路径")
        text = fspath
    elif isinstance(value, str):
        text = value
    else:
        raise _bad_ohlcv(
            f"{label} 必须为 str 或 os.PathLike，实得 {type(value).__name__}"
        )
    if text == "":
        raise _bad_ohlcv(f"{label} 不能为空")
    return text


def _normalize_timestamp(cell: str, lineno: int) -> str:
    text = cell.strip()
    match = _TS_RE.fullmatch(text)
    if match is None:
        raise _bad_ohlcv(
            f"CSV 第 {lineno} 行时间戳格式非法（需三种 UTC 格式之一）"
        )
    year, month, day, sep, hour, minute, second, tz = match.groups()
    if sep == " " and tz == "Z":
        raise _bad_ohlcv(f"CSV 第 {lineno} 行时间戳不允许「空格 + Z」")
    if second != "00":
        raise _bad_ohlcv(f"CSV 第 {lineno} 行时间戳秒必须为 00（1 分钟 bar 起始）")
    try:
        datetime(
            int(year), int(month), int(day), int(hour), int(minute), int(second)
        )
    except ValueError:
        raise _bad_ohlcv(f"CSV 第 {lineno} 行时间戳不是真实日历时间") from None
    return f"{year}-{month}-{day}T{hour}:{minute}:{second}Z"


def _parse_number(cell: str, lineno: int, column: str) -> float:
    text = cell.strip()
    try:
        value = float(text)
    except (TypeError, ValueError):
        raise _bad_ohlcv(f"CSV 第 {lineno} 行 {column} 不是数值") from None
    if not math.isfinite(value):
        raise _bad_ohlcv(f"CSV 第 {lineno} 行 {column} 不是有限数值")
    return value


def _parse_csv_text(text: str) -> tuple:
    """整文件解析并校验 CSV；返回不可变 ``(ts, o, h, l, c, v)`` 元组。"""
    if not isinstance(text, str) or text == "":
        raise _bad_ohlcv("CSV 文件为空")
    if text.startswith("\ufeff"):
        text = text[1:]
    if text == "":
        raise _bad_ohlcv("CSV 文件为空")
    try:
        rows = list(csv.reader(io.StringIO(text, newline="")))
    except csv.Error as exc:
        raise _bad_ohlcv(f"CSV 解析失败: {type(exc).__name__}") from None
    if not rows:
        raise _bad_ohlcv("CSV 缺少表头")

    header = [cell.strip().lower() for cell in rows[0]]
    ts_positions = [i for i, name in enumerate(header) if name in _TS_ALIASES]
    if not ts_positions:
        raise _bad_ohlcv("CSV 表头缺少时间戳列（ts_event / timestamp / datetime）")
    if len(ts_positions) > 1:
        raise _bad_ohlcv("CSV 表头包含多个时间戳列别名")
    ts_index = ts_positions[0]

    column_index = {}
    for name in _REQUIRED_COLUMNS:
        count = header.count(name)
        if count == 0:
            raise _bad_ohlcv(f"CSV 表头缺少必需列 {name}")
        if count > 1:
            raise _bad_ohlcv(f"CSV 表头必需列 {name} 重复")
        column_index[name] = header.index(name)

    if len(rows) < 2:
        raise _bad_ohlcv("CSV 只有表头，没有数据行")
    width = len(header)
    bars = []
    prev_ts = None
    for lineno, row in enumerate(rows[1:], start=2):
        if len(row) != width:
            raise _bad_ohlcv(
                f"CSV 第 {lineno} 行列数与表头列数 {width} 不一致"
            )
        ts = _normalize_timestamp(row[ts_index], lineno)
        o = _parse_number(row[column_index["open"]], lineno, "open")
        h = _parse_number(row[column_index["high"]], lineno, "high")
        l = _parse_number(row[column_index["low"]], lineno, "low")
        c = _parse_number(row[column_index["close"]], lineno, "close")
        v = _parse_number(row[column_index["volume"]], lineno, "volume")
        if not (o > 0 and h > 0 and l > 0 and c > 0):
            raise _bad_ohlcv(
                f"CSV 第 {lineno} 行 open/high/low/close 必须 > 0"
            )
        if v < 0:
            raise _bad_ohlcv(f"CSV 第 {lineno} 行 volume 必须 >= 0")
        if h < max(o, c, l):
            raise _bad_ohlcv(
                f"CSV 第 {lineno} 行 high 小于 max(open, close, low)"
            )
        if l > min(o, c, h):
            raise _bad_ohlcv(
                f"CSV 第 {lineno} 行 low 大于 min(open, close, high)"
            )
        if prev_ts is not None and not (ts > prev_ts):
            raise _bad_ohlcv(f"CSV 第 {lineno} 行时间戳未严格递增")
        prev_ts = ts
        bars.append((ts, o, h, l, c, v))
    if not bars:
        raise _bad_ohlcv("CSV 没有数据行")
    return tuple(bars)


class CsvOHLCVAdapter:
    """本地 CSV 行情适配器（每 root 一个 CSV 文件；构造不读文件）。

    - 单文件形式：``CsvOHLCVAdapter(path, symbol="NQZ30")``；
    - 映射形式：``CsvOHLCVAdapter({"NQ": path, ...})``（键须为 ``ROOT_SYMBOLS``）；
    - ``multipliers`` 可按 root 覆盖默认合约乘数（``DEFAULT_MULTIPLIERS``）。
    """

    source = "csv"

    def __init__(self, sources, *, symbol=None, multipliers=None):
        if isinstance(sources, (str, os.PathLike)):
            if not isinstance(symbol, str):
                raise _bad_ohlcv("单文件形式 sources 必须提供非空 symbol 字符串")
            root = symbol_root(symbol)
            if root is None:
                raise _bad_ohlcv(f"symbol 无法匹配 root: {symbol!r}")
            config = {root: _path_text(sources, "sources 路径")}
        elif isinstance(sources, dict):
            if symbol is not None:
                raise _bad_ohlcv("映射形式 sources 不得同时提供 symbol")
            if not sources:
                raise _bad_ohlcv("sources 映射不能为空")
            config = {}
            for key, value in sources.items():
                if not isinstance(key, str) or key not in ROOT_SYMBOLS:
                    raise _bad_ohlcv(
                        f"sources 键必须为 ROOT_SYMBOLS 之一（大写精确）: {key!r}"
                    )
                config[key] = _path_text(value, f"sources[{key!r}] 路径")
        else:
            raise _bad_ohlcv(
                f"sources 必须为路径或映射，实得 {type(sources).__name__}"
            )

        merged = dict(DEFAULT_MULTIPLIERS)
        if multipliers is not None:
            if not isinstance(multipliers, dict):
                raise _bad_ohlcv("multipliers 必须为 dict 或 None")
            for key, value in multipliers.items():
                if not isinstance(key, str) or key not in ROOT_SYMBOLS:
                    raise _bad_ohlcv(
                        f"multipliers 键必须为 ROOT_SYMBOLS 之一: {key!r}"
                    )
                if not _is_number(value) or not math.isfinite(value) or value <= 0:
                    raise _bad_ohlcv(f"multipliers[{key!r}] 必须为有限正数")
                merged[key] = float(value)

        self._sources = dict(config)
        self._cache = {}
        self.roots = tuple(sorted(self._sources.keys()))
        self.multipliers = merged

    def _load(self, root: str) -> tuple:
        path = self._sources[root]
        cached = self._cache.get(path)
        if cached is not None:
            return cached
        try:
            with open(path, "rb") as handle:
                raw = handle.read()
        except OSError:
            raise _bad_ohlcv(
                "无法读取 CSV 行情文件（不存在、不可读或不是普通文件）"
            ) from None
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            raise _bad_ohlcv("CSV 行情文件不是合法 UTF-8 编码") from None
        bars = _parse_csv_text(text)
        self._cache[path] = bars
        return bars

    def get_bars(self, symbol, start, end, *, as_of) -> list:
        """返回 ``start <= timestamp <= end`` 且 ``timestamp <= as_of`` 的 bars（新 list/dict）。"""
        if not isinstance(symbol, str) or symbol.strip() == "":
            raise _bad_ohlcv("symbol 必须为非空字符串")
        root = symbol_root(symbol)
        if root is None:
            raise _bad_ohlcv(f"symbol 无法匹配 root: {symbol!r}")
        if root not in self._sources:
            raise _bad_ohlcv(f"root {root} 未配置行情文件")
        for label, value in (("start", start), ("end", end), ("as_of", as_of)):
            if not _is_canonical_utc(value):
                raise _bad_ohlcv(
                    f"{label} 必须为规范 UTC 时间串 YYYY-MM-DDTHH:MM:SSZ 且为真实日历时间，实得 {value!r}"
                )
        if start > end:
            raise _bad_ohlcv(f"start ({start}) 不得晚于 end ({end})")

        bars = self._load(root)
        result = []
        for ts, o, h, l, c, v in bars:
            if start <= ts <= end and ts <= as_of:
                result.append(
                    {
                        "timestamp": ts,
                        "open": o,
                        "high": h,
                        "low": l,
                        "close": c,
                        "volume": v,
                    }
                )
        return result
