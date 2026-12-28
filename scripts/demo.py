#!/usr/bin/env python3
"""Iteration 8 end-to-end demo runner.

Generates the five deterministic demo artifacts (entry review, history review,
teaching answer, out-of-scope refusal, separate-sources example) through the
real public CLI module paths of ``premise_distill``, with the corpus
environment variable removed so the run works on a clean checkout.

Only the Python standard library is used. The script does not read market
data, does not use the network, and writes only inside the requested output
directory (or a temporary directory in ``--check`` mode).

Usage:
    python3 scripts/demo.py [--out-dir DIR] [--ledger PATH] [--check] [--repo-root DIR]
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ARTIFACTS = (
    "entry-review.md",
    "history-review.md",
    "teach-answer.md",
    "refusal-out-of-scope.md",
    "separate-sources.md",
)

TQ_OPTION_LEVELS = "小新神怎么用期权位（Gamma 位）？能给出具体的 GEX 计算公式或阈值吗？"
TQ_OUT_OF_SCOPE = "帮我写一首关于秋天的七言绝句，要押韵。"
TQ_CROSS_SYSTEM = "小新神 Premise Trading 和通用 ICT 对 FVG 的定义有什么不同？"

HISTORY_START = "2030-02-01T00:00:00Z"
HISTORY_END = "2030-02-28T23:59:59Z"

DEFAULT_OUT_REL = ("examples", "demo")
DEFAULT_LEDGER_REL = ("examples", "synthetic-ledger.csv")


class DemoError(Exception):
    """Error carrying one of the frozen demo error codes."""

    def __init__(self, code: str, detail: str) -> None:
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail


class _ArgumentParser(argparse.ArgumentParser):
    """ArgumentParser that maps usage errors to the bad_argument error code."""

    def error(self, message: str):  # type: ignore[override]
        raise DemoError("bad_argument", message)


def _build_parser() -> argparse.ArgumentParser:
    parser = _ArgumentParser(
        prog="demo.py",
        description=(
            "Generate the five deterministic Iteration 8 demo artifacts with the "
            "real premise_distill CLI modules (no corpus, no market data)."
        ),
    )
    parser.add_argument(
        "--out-dir",
        default=None,
        metavar="DIR",
        help=(
            "output directory; relative paths resolve against the repository root "
            "(default: examples/demo, or the DEMO_OUT environment variable)"
        ),
    )
    parser.add_argument(
        "--ledger",
        default=None,
        metavar="PATH",
        help=(
            "synthetic ledger CSV; relative paths resolve against the repository "
            "root (default: examples/synthetic-ledger.csv)"
        ),
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help=(
            "generate in a system temporary directory and compare byte-for-byte "
            "with examples/demo/ (writes nothing in the repository)"
        ),
    )
    parser.add_argument(
        "--repo-root",
        default=None,
        metavar="DIR",
        help=(
            "repository root containing src/premise_distill/review/entry_review.py "
            "and src/premise_distill/tutor/tutor.py "
            "(default: derived from this script's location)"
        ),
    )
    return parser


def _has_package(root: Path) -> bool:
    # The repository ships ``premise_distill`` as a namespace package (no
    # top-level __init__.py); the frozen repo-root marker is the presence of
    # both public entry points under src/premise_distill.
    package = root / "src" / "premise_distill"
    return (package / "review" / "entry_review.py").is_file() and (
        package / "tutor" / "tutor.py"
    ).is_file()


def _resolve_repo_root(value: str | None) -> Path:
    if value is not None:
        raw = Path(value).expanduser()
        if not raw.is_absolute():
            raw = Path.cwd() / raw
        root = raw.resolve()
        if not _has_package(root):
            raise DemoError(
                "repo_root_not_found",
                f"not a premise-trading-distill repository root: {_display_path(root)}",
            )
        return root
    derived = Path(__file__).resolve().parent.parent
    if not _has_package(derived):
        raise DemoError(
            "repo_root_not_found",
            f"not a premise-trading-distill repository root: {_display_path(derived)}",
        )
    return derived


def _resolve_ledger(value: str | None, repo_root: Path) -> Path:
    if value is None:
        return (repo_root.joinpath(*DEFAULT_LEDGER_REL)).resolve()
    raw = Path(value).expanduser()
    if not raw.is_absolute():
        raw = repo_root / raw
    return raw.resolve()


def _resolve_out_dir(value: str | None, repo_root: Path) -> Path:
    if value is None or value == "":
        return (repo_root.joinpath(*DEFAULT_OUT_REL)).resolve()
    raw = Path(value).expanduser()
    if not raw.is_absolute():
        raw = repo_root / raw
    return raw.resolve()


def _within(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
    except ValueError:
        return False
    return True


def _display_path(path: Path) -> str:
    resolved = path.resolve()
    home = Path.home().resolve()
    try:
        rel = resolved.relative_to(home)
    except ValueError:
        return str(resolved)
    if str(rel) == ".":
        return "~"
    return "~/" + rel.as_posix()


def _check_out_dir(out_dir: Path, repo_root: Path) -> None:
    root = repo_root.resolve()
    demo_dir = (root / "examples" / "demo").resolve()
    if _within(out_dir, root) and not _within(out_dir, demo_dir):
        raise DemoError(
            "bad_out_dir",
            "output directory must be outside the repository or under "
            f"examples/demo: {_display_path(out_dir)}",
        )
    if out_dir.exists() and not out_dir.is_dir():
        raise DemoError(
            "bad_out_dir",
            f"output path exists and is not a directory: {_display_path(out_dir)}",
        )


def _display_out_dir(out_dir: Path, repo_root: Path) -> str:
    resolved = out_dir.resolve()
    demo_dir = (repo_root.resolve() / "examples" / "demo").resolve()
    if resolved == demo_dir:
        return "examples/demo"
    return _display_path(resolved)


def _child_env(repo_root: Path) -> dict:
    env = {key: value for key, value in os.environ.items() if key != "XINSHEN_CORPUS_DIR"}
    src = str(repo_root / "src")
    existing = env.get("PYTHONPATH")
    env["PYTHONPATH"] = src + (os.pathsep + existing if existing else "")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def _commands(ledger: Path, out_dir: Path) -> list:
    python = sys.executable
    return [
        (
            "entry-review.md",
            [
                python, "-m", "premise_distill.review.entry_review",
                "--ledger", str(ledger),
                "--out-md", str(out_dir / "entry-review.md"),
            ],
        ),
        (
            "history-review.md",
            [
                python, "-m", "premise_distill.review.history_review",
                "--ledger", str(ledger),
                "--start", HISTORY_START,
                "--end", HISTORY_END,
                "--out-md", str(out_dir / "history-review.md"),
            ],
        ),
        (
            "teach-answer.md",
            [
                python, "-m", "premise_distill.tutor", TQ_OPTION_LEVELS,
                "--format", "md",
                "--no-corpus",
                "--out", str(out_dir / "teach-answer.md"),
            ],
        ),
        (
            "refusal-out-of-scope.md",
            [
                python, "-m", "premise_distill.tutor", TQ_OUT_OF_SCOPE,
                "--format", "md",
                "--no-corpus",
                "--out", str(out_dir / "refusal-out-of-scope.md"),
            ],
        ),
        (
            "separate-sources.md",
            [
                python, "-m", "premise_distill.tutor", TQ_CROSS_SYSTEM,
                "--format", "md",
                "--no-corpus",
                "--out", str(out_dir / "separate-sources.md"),
            ],
        ),
    ]


def _generate(repo_root: Path, ledger: Path, out_dir: Path) -> None:
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise DemoError(
            "demo_failed",
            f"out_dir: {exc.__class__.__name__}: {_display_path(out_dir)}",
        ) from None
    env = _child_env(repo_root)
    for name, command in _commands(ledger, out_dir):
        try:
            proc = subprocess.run(
                command,
                cwd=str(repo_root),
                env=env,
                capture_output=True,
                text=True,
            )
        except OSError as exc:
            raise DemoError(
                "demo_failed",
                f"{name}: spawn_failed: {exc.__class__.__name__}",
            ) from None
        if proc.returncode != 0:
            raise DemoError("demo_failed", f"{name}: exit {proc.returncode}")


def _run_generate(repo_root: Path, ledger: Path, out_dir: Path) -> int:
    _check_out_dir(out_dir, repo_root)
    if not ledger.is_file():
        raise DemoError("demo_failed", f"ledger_missing: {_display_path(ledger)}")
    _generate(repo_root, ledger, out_dir)
    lines = []
    for name in ARTIFACTS:
        path = out_dir / name
        try:
            size = path.stat().st_size
        except OSError:
            raise DemoError("demo_failed", f"{name}: missing_output") from None
        lines.append(f"DEMO file={name} bytes={size}")
    lines.append(f"DEMO_OK out_dir={_display_out_dir(out_dir, repo_root)} files=5")
    sys.stdout.write("\n".join(lines) + "\n")
    return 0


def _run_check(repo_root: Path, ledger: Path) -> int:
    if not ledger.is_file():
        raise DemoError("demo_failed", f"ledger_missing: {_display_path(ledger)}")
    base = repo_root / "examples" / "demo"
    mismatched = []
    with tempfile.TemporaryDirectory(prefix="premise-demo-check-") as tmp:
        out_dir = Path(tmp)
        _generate(repo_root, ledger, out_dir)
        for name in ARTIFACTS:
            expected = base / name
            actual = out_dir / name
            if not expected.is_file() or expected.read_bytes() != actual.read_bytes():
                mismatched.append(name)
    for name in mismatched:
        sys.stdout.write(f"DEMO_CHECK mismatch={name}\n")
    if mismatched:
        sys.stdout.write(f"DEMO_CHECK FAIL files={len(mismatched)}\n")
        return 1
    sys.stdout.write("DEMO_CHECK PASS files=5\n")
    return 0


def run(argv=None) -> int:
    args = _build_parser().parse_args(argv)
    if args.check and args.out_dir is not None:
        raise DemoError("bad_argument", "--check and --out-dir are mutually exclusive")
    repo_root = _resolve_repo_root(args.repo_root)
    ledger = _resolve_ledger(args.ledger, repo_root)
    if args.check:
        return _run_check(repo_root, ledger)
    out_value = args.out_dir if args.out_dir is not None else os.environ.get("DEMO_OUT")
    out_dir = _resolve_out_dir(out_value, repo_root)
    return _run_generate(repo_root, ledger, out_dir)


def main(argv=None) -> int:
    try:
        return run(argv)
    except DemoError as exc:
        sys.stderr.write(f"ERROR: {exc.code}: {exc.detail}\n")
        return 2


if __name__ == "__main__":
    sys.exit(main())
