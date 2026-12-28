"""CLI 入口：``python3 -m premise_distill.tutor``（REQ-20261229-07 §4.1.2）。

被 ``import premise_distill.tutor.__main__`` 时不得触发退出；仅在作为
``__main__`` 运行时调用 ``main()`` 并以返回值作为退出码。仅供学习研究，
不构成投资建议。
"""

from .tutor import main

if __name__ == "__main__":
    raise SystemExit(main())
