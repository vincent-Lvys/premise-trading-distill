"""复盘模块（Iteration 5 进场分析 + Iteration 6 历史复盘）。

公开 API：
- 进场分析（``premise_distill.review.entry_review``）：``review_entry``、
  ``render_markdown``、``ReviewError``；
- 历史复盘（``premise_distill.review.history_review``）：``review_history``、
  ``render_history_markdown``、``HistoryReviewError``。

采用惰性转出，避免 ``python3 -m premise_distill.review.<submodule>`` 在
runpy 执行前就把子模块导入 ``sys.modules``。
"""

__all__ = [
    "review_entry",
    "render_markdown",
    "ReviewError",
    "review_history",
    "render_history_markdown",
    "HistoryReviewError",
]

_ENTRY_REVIEW_EXPORTS = frozenset({"review_entry", "render_markdown", "ReviewError"})
_HISTORY_REVIEW_EXPORTS = frozenset(
    {
        "review_history",
        "render_history_markdown",
        "HistoryReviewError",
        "visible_bars",
        "OHLCVAdapter",
    }
)
_OHLCV_IMPORTS = frozenset({"CsvOHLCVAdapter"})


def __getattr__(name):
    if name in _ENTRY_REVIEW_EXPORTS:
        from premise_distill.review import entry_review as _entry_review

        return getattr(_entry_review, name)
    if name in _HISTORY_REVIEW_EXPORTS:
        from premise_distill.review import history_review as _history_review

        return getattr(_history_review, name)
    if name in _OHLCV_IMPORTS:
        from premise_distill.review import ohlcv as _ohlcv

        return getattr(_ohlcv, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__():
    return sorted(__all__)
