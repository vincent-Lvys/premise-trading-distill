#!/usr/bin/env python3
"""安装 ``skills/premise-trading/`` 到显式指定的 skills 目录（仅标准库、不联网）。

用法::

    python3 scripts/install_skill.py --target DIR [--dry-run] [--force] [--json] [--repo-root DIR]

安全语义：``--target`` 必填；只写入 ``<target>/premise-trading/``；内容相同则
``UNCHANGED`` 且不重写；内容不同且无 ``--force`` 报 ``target_conflict`` 退出 2；
``--force`` 只替换本 skill 目录；目标位于当前仓库内或安装目录为符号链接时拒绝；
输出以 ``~`` 缩写展示主目录路径，不回显用户主目录绝对路径。
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

SKILL_NAME = "premise-trading"
REPO_ERROR_DETAIL = "找不到 premise-trading-distill 仓库根（需要包含 src/premise_distill）；请用 --repo-root 指定。"


class InstallError(Exception):
    def __init__(self, code: str, detail: str) -> None:
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail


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


def _resolve_repo_root(explicit):
    if explicit is not None:
        candidate = Path(explicit).expanduser()
        if candidate.is_dir() and _is_repo_root(candidate):
            return candidate.resolve()
        return None
    found = _find_upward(Path(__file__).resolve().parent)
    if found is not None:
        return found
    return _find_upward(Path.cwd())


def _display(path: Path) -> str:
    """把路径展示为 ``~`` 缩写形式；不在主目录下则原样绝对路径。"""
    try:
        abs_path = Path(os.path.abspath(str(path)))
    except OSError:
        return str(path)
    home = Path.home()
    candidates = [(home, abs_path)]
    try:
        candidates.append((home.resolve(), abs_path.resolve()))
    except OSError:
        pass
    for base, cand in candidates:
        try:
            rel = cand.relative_to(base)
        except ValueError:
            continue
        return "~" if str(rel) == "." else "~/" + rel.as_posix()
    return str(abs_path)


def _collect_source_files(source: Path) -> list[str]:
    rels: list[str] = []
    for dirpath, dirnames, filenames in os.walk(source, followlinks=False):
        base = Path(dirpath)
        for name in dirnames + filenames:
            if (base / name).is_symlink():
                raise InstallError("source_missing", f"源目录含符号链接: {_display(base / name)}")
        for name in filenames:
            entry = base / name
            if not entry.is_file():
                raise InstallError("source_missing", f"源目录含非普通文件: {_display(entry)}")
            rels.append(entry.relative_to(source).as_posix())
    return sorted(rels)


def _read_tree(root: Path):
    """读取目录树为 {相对路径: 字节}；不是普通目录或含符号链接/特殊文件时返回 None。"""
    if root.is_symlink() or not root.is_dir():
        return None
    files: dict[str, bytes] = {}
    try:
        for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
            base = Path(dirpath)
            for name in list(dirnames):
                if (base / name).is_symlink():
                    return None
            for name in filenames:
                entry = base / name
                if entry.is_symlink() or not entry.is_file():
                    return None
                files[entry.relative_to(root).as_posix()] = entry.read_bytes()
    except OSError:
        return None
    return files


def _write_tree(install_dir: Path, files: dict) -> None:
    install_dir.mkdir(parents=True, exist_ok=True)
    for rel, data in sorted(files.items()):
        dest = install_dir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="install_skill.py",
        description="把 skills/premise-trading/ 安装到指定 skills 目录（不联网、不写仓库）。",
    )
    parser.add_argument(
        "--target",
        default=None,
        metavar="DIR",
        help="目标 skills 目录（必填，例如 ~/.claude/skills）",
    )
    parser.add_argument("--dry-run", action="store_true", help="只计算并报告，不创建/修改/删除任何文件")
    parser.add_argument(
        "--force",
        action="store_true",
        help="内容不同时仅替换 <target>/premise-trading/，不动其它条目",
    )
    parser.add_argument("--json", action="store_true", help="stdout 输出单行 JSON 结果")
    parser.add_argument("--repo-root", default=None, metavar="DIR", help="仓库根目录（需包含 src/premise_distill）")
    return parser


def _emit(args, action: str, display_install: str, files: int) -> int:
    if args.json:
        payload = {
            "action": action,
            "target": display_install,
            "files": files,
            "dry_run": bool(args.dry_run),
            "force": bool(args.force),
        }
        print(json.dumps(payload, ensure_ascii=False))
        return 0
    if args.dry_run:
        print(f"DRY_RUN {action} {display_install} files={files}")
        return 0
    labels = {"installed": "INSTALLED", "unchanged": "UNCHANGED", "replaced": "REPLACED"}
    print(f"{labels[action]} {display_install} files={files}")
    return 0


def _run(args) -> int:
    if args.target is None:
        raise InstallError(
            "missing_target",
            "请显式指定 --target <skills 目录>（例如 ~/.claude/skills）。",
        )
    if not args.target.strip():
        raise InstallError("bad_argument", "--target 不能为空。")

    repo_root = _resolve_repo_root(args.repo_root)
    if repo_root is None:
        raise InstallError("repo_root_not_found", REPO_ERROR_DETAIL)

    source = repo_root / "skills" / SKILL_NAME
    if not source.is_dir() or source.is_symlink():
        raise InstallError("source_missing", f"源目录不存在: {_display(source)}")
    try:
        rels = _collect_source_files(source)
        if "SKILL.md" not in rels:
            raise InstallError("source_missing", f"源目录缺少 SKILL.md: {_display(source)}")
        source_bytes = {rel: (source / rel).read_bytes() for rel in rels}
    except OSError as exc:
        raise InstallError("source_missing", f"无法读取源目录: {exc.__class__.__name__}") from None

    try:
        target_abs = Path(os.path.abspath(str(Path(args.target).expanduser())))
    except OSError as exc:
        raise InstallError("bad_target", f"无法解析目标路径: {exc.__class__.__name__}") from None

    if target_abs.is_symlink() and not target_abs.exists():
        raise InstallError("bad_target", f"目标为失效符号链接: {_display(target_abs)}")
    if target_abs.exists() and not target_abs.is_dir():
        raise InstallError("bad_target", f"目标已存在且不是目录: {_display(target_abs)}")

    install_dir = target_abs / SKILL_NAME
    repo_resolved = repo_root.resolve()

    def _inside_repo(path: Path) -> bool:
        try:
            resolved = path.resolve()
        except OSError:
            return False
        return resolved == repo_resolved or repo_resolved in resolved.parents

    if _inside_repo(target_abs) or _inside_repo(install_dir):
        raise InstallError(
            "bad_target",
            "目标位于当前仓库内，拒绝写入；请使用仓库外的目录（例如 ~/.claude/skills 或系统临时目录）。",
        )
    if install_dir.is_symlink():
        raise InstallError("bad_target", f"安装目录是符号链接，拒绝写入: {_display(install_dir)}")

    display_install = _display(install_dir)
    files = len(rels)

    if not install_dir.exists():
        state = "install"
    else:
        existing = _read_tree(install_dir)
        state = "unchanged" if existing is not None and existing == source_bytes else "conflict"

    if state == "unchanged":
        action = "would_unchanged" if args.dry_run else "unchanged"
        return _emit(args, action, display_install, files)
    if state == "conflict" and not args.force:
        raise InstallError(
            "target_conflict",
            f"{display_install} 已存在且内容不同；使用 --force 仅替换本 skill 目录。",
        )
    if args.dry_run:
        action = "would_install" if state == "install" else "would_replace"
        return _emit(args, action, display_install, files)

    try:
        if state == "install":
            target_abs.mkdir(parents=True, exist_ok=True)
            _write_tree(install_dir, source_bytes)
            return _emit(args, "installed", display_install, files)
        if install_dir.is_dir() and not install_dir.is_symlink():
            shutil.rmtree(install_dir)
        else:
            install_dir.unlink()
        _write_tree(install_dir, source_bytes)
        return _emit(args, "replaced", display_install, files)
    except OSError as exc:
        raise InstallError("io_error", f"写入目标失败: {exc.__class__.__name__}") from None


def main(argv=None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        return _run(args)
    except InstallError as exc:
        print(f"ERROR: {exc.code}: {exc.detail}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
