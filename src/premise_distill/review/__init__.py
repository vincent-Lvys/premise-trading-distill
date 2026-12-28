"""进场分析模块（Iteration 5）。

公开 API：``review_entry``、``render_markdown``、``ReviewError``
（转出 ``premise_distill.review.entry_review`` 的同名对象）。

采用惰性转出，避免 ``python3 -m premise_distill.review.entry_review`` 在
runpy 执行前就把子模块导入 ``sys.modules``。
"""

__all__ = ["review_entry", "render_markdown", "ReviewError"]


def __getattr__(name):
    if name in __all__:
        from premise_distill.review import entry_review as _entry_review

        return getattr(_entry_review, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__():
    return sorted(__all__)
