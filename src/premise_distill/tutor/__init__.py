"""ICT 教学问答 v0（premise_distill.tutor）公开包入口（REQ-20261229-07 §4.1.1）。

惰性转出：``answer_question``、``validate_answer``、``render_answer_markdown``、
``TutorError``。导入包本身不会加载 ``tutor.py``；首次访问导出名时再导入。
仅使用 Python 标准库与 ``premise_distill`` 包内模块；本模块导入时不读环境变量、
不构造校验器、不联网。本回答仅供学习研究，不构成投资建议。
"""

from __future__ import annotations

import importlib

__all__ = ["answer_question", "validate_answer", "render_answer_markdown", "TutorError"]

_EXPORTS = frozenset(__all__)


def __getattr__(name: str):
    if name in _EXPORTS:
        module = importlib.import_module(".tutor", __name__)
        value = getattr(module, name)
        globals()[name] = value
        return value
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted(__all__)
