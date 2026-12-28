#!/usr/bin/env python3
"""薄封装：定位仓库根并转发 ``premise_distill.tutor`` CLI。

仅使用 Python 标准库；不联网、不读行情、不调用 LLM；除被转发 CLI 显式
``--out`` 指定的路径外不写任何文件。本说明仅供学习研究，不构成投资建议。
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

MODULE = "premise_distill.tutor"
REPO_ERROR = (
    "ERROR: repo_root_not_found: 找不到 premise-trading-distill 仓库根"
    "（需要包含 src/premise_distill）；请用 --repo-root 或 PREMISE_TRADING_REPO 指定。"
)


def _is_repo_root(path: Path) -> bool:
    # 冻结标记（REQ v1.2）：同时存在 src/premise_distill/review/entry_review.py
    # 与 src/premise_distill/tutor/tutor.py（premise_distill 为 namespace package，
    # 无顶层 __init__.py）。
    package = path / "src" / "premise_distill"
    return (package / "review" / "entry_review.py").is_file() and (
        package / "tutor" / "tutor.py"
    ).is_file()


def _find_upward(start: Path):
    current = start.resolve()
    for candidate in (current, *current.parents):
        if _is_repo_root(candidate):
            return candidate
    return None


def resolve_repo_root(explicit):
    """按冻结优先级解析仓库根；显式参数或环境变量无效时不回退。"""
    if explicit is not None:
        candidate = Path(explicit).expanduser()
        if candidate.is_dir() and _is_repo_root(candidate):
            return candidate.resolve()
        return None
    env_value = os.environ.get("PREMISE_TRADING_REPO", "")
    if env_value:
        candidate = Path(env_value).expanduser()
        if candidate.is_dir() and _is_repo_root(candidate):
            return candidate.resolve()
        return None
    found = _find_upward(Path(__file__).resolve().parent)
    if found is not None:
        return found
    return _find_upward(Path.cwd())


def _build_env(repo_root: Path) -> dict:
    env = dict(os.environ)
    src = str(repo_root / "src")
    existing = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = src if not existing else src + os.pathsep + existing
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="run_teach.py",
        description="转发到 premise_distill.tutor CLI（仅供学习研究，不构成投资建议）。",
    )
    parser.add_argument("question", help="问题文本（自然语言）")
    parser.add_argument(
        "--format",
        choices=["json", "md"],
        default=None,
        help="输出格式（json/md，默认交由 CLI 决定）",
    )
    parser.add_argument("--out", default=None, help="输出文件路径（不传则写 stdout）")
    parser.add_argument("--knowledge-dir", default=None, help="知识目录路径（默认仓库 knowledge/）")
    parser.add_argument("--manifest", default=None, help="source manifest 路径")
    parser.add_argument("--template", default=None, help="Markdown 模板路径")
    parser.add_argument("--index", default=None, help="可选检索索引路径")
    corpus_group = parser.add_mutually_exclusive_group()
    corpus_group.add_argument("--corpus", default=None, metavar="PATH", help="语料根目录（只读回源校验）")
    corpus_group.add_argument(
        "--no-corpus",
        action="store_true",
        help="禁用语料回源校验（corpus_check=skipped_disabled）",
    )
    parser.add_argument("--repo-root", default=None, help="仓库根目录（需包含 src/premise_distill）")
    return parser


def main(argv=None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    repo_root = resolve_repo_root(args.repo_root)
    if repo_root is None:
        print(REPO_ERROR, file=sys.stderr)
        return 2
    cmd = [sys.executable, "-m", MODULE, args.question]
    for flag, value in (
        ("--format", args.format),
        ("--out", args.out),
        ("--knowledge-dir", args.knowledge_dir),
        ("--manifest", args.manifest),
        ("--template", args.template),
        ("--index", args.index),
        ("--corpus", args.corpus),
    ):
        if value is not None:
            cmd.extend([flag, value])
    if args.no_corpus:
        cmd.append("--no-corpus")
    completed = subprocess.run(cmd, env=_build_env(repo_root))
    return completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
