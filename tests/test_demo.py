"""Tests for the Iteration 8 end-to-end demo (``examples/demo``, ``scripts/demo.py``, ``Makefile``).

All data is synthetic: ``examples/synthetic-ledger.csv`` (2030 dates, notes marked
synthetic) and the deterministic artifacts under ``examples/demo/``. No test reads
the real corpus or ``data/index.sqlite``; ``XINSHEN_CORPUS_DIR`` is removed (or
pointed at a nonexistent placeholder) for every demo invocation, and all temporary
files live under ``tmp_path``.

覆盖：合成交割单 schema 与 ``parse_ledger`` 期望、``Makefile`` 4 目标 / TAB
recipe / ``DEMO_OUT``、``scripts/demo.py`` 通过真实 CLI 模块
``premise_distill.review.entry_review``、``premise_distill.review.history_review``、
``premise_distill.tutor`` 生成 5 个产物（``DEMO_OK``）、``--check``
（``DEMO_CHECK PASS files=5``）、确定性（两次运行逐字节一致）、无仓库改动、
错误码（``bad_out_dir`` / ``bad_argument`` / ``repo_root_not_found`` /
``demo_failed``）、5 个入库产物的内容契约、引用与拒答 / 分列示例、免责声明，
以及与直接 API 渲染逐字节一致。
"""

from __future__ import annotations

import ast
import csv
import importlib.util
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from premise_distill.ledger import parse_ledger  # noqa: E402
from premise_distill.review import (  # noqa: E402
    render_history_markdown,
    render_markdown,
    review_entry,
    review_history,
)
from premise_distill.tutor import answer_question, render_answer_markdown  # noqa: E402

DEMO_SCRIPT_REL = "scripts/demo.py"
LEDGER_REL = "examples/synthetic-ledger.csv"
MAKEFILE_REL = "Makefile"

DEMO_FILES = {
    "entry-review.md": "examples/demo/entry-review.md",
    "history-review.md": "examples/demo/history-review.md",
    "teach-answer.md": "examples/demo/teach-answer.md",
    "refusal-out-of-scope.md": "examples/demo/refusal-out-of-scope.md",
    "separate-sources.md": "examples/demo/separate-sources.md",
}

DEMO_SCRIPT = REPO_ROOT / DEMO_SCRIPT_REL
LEDGER = REPO_ROOT / LEDGER_REL
MAKEFILE = REPO_ROOT / MAKEFILE_REL
DEMO_DIR = REPO_ROOT / "examples" / "demo"

HISTORY_START = "2030-02-01T00:00:00Z"
HISTORY_END = "2030-02-28T23:59:59Z"

TQ_OPTION_LEVELS = "小新神怎么用期权位（Gamma 位）？能给出具体的 GEX 计算公式或阈值吗？"
TQ_OUT_OF_SCOPE = "帮我写一首关于秋天的七言绝句，要押韵。"
TQ_CROSS_SYSTEM = "小新神 Premise Trading 和通用 ICT 对 FVG 的定义有什么不同？"

LEDGER_HEADER = [
    "trade_id", "symbol", "side", "entry_time", "entry_price", "exit_time",
    "exit_price", "quantity", "stop_price", "fees", "notes",
]
LEDGER_IDS = ["SYN-DEMO-0001", "SYN-DEMO-0002", "SYN-DEMO-0003", "SYN-DEMO-0004", "SYN-DEMO-0005"]
SYMBOL_RE = re.compile(r"^(MNQ|MES|NQ|ES)([FGHJKMNQUVXZ]\d{1,4})?$")

MAKE_TARGETS = ("demo", "demo-check", "skill-check", "test")
FROZEN_RECIPES = {
    "demo": 'PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/demo.py --out-dir "$(DEMO_OUT)"',
    "demo-check": "PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/demo.py --check",
    "skill-check": "PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_skill.py",
    "test": "env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider",
}

PROMISSORY_WORDS = [
    "稳" + "赚", "保证" + "胜率", "保证" + "收益", "必" + "赚", "包" + "赚",
    "躺" + "赚", "稳" + "赢", "荐" + "股", "保本" + "保收益",
]
DIRECTIONAL_WORDS = [
    "行情" + "显示", "走势" + "显示", "应该" + "会", "大概率" + "会",
    "预计" + "会涨", "预计" + "会跌", "预计" + "上涨", "预计" + "下跌",
]
AT = chr(64)
MNT_PREFIX = "/" + "mnt" + "/" + "e" + "/"
HOME_PATH_RE = re.compile(r"/(?:home|Users)/[A-Za-z0-9._-]+/")
WINDOWS_DRIVE_RE = re.compile(r"(?<![A-Za-z])[A-Za-z]:" + chr(92) + chr(92))
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+" + AT + r"[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
SYSTEM_RE = re.compile("Key" + "shotvv|" + "温" + "温")
SYSTEM_OK_RE = re.compile("禁止|严禁|不得|不混|不做|不采用|排除|外部知识|体系边界|非本体系")

ENTRY_KEYWORDS = [
    "- 信息级别：L0", "未读取行情", "建议档位：无法判定", "trades=5 findings=38",
    "| 引用 |", "SYN-DEMO-0001", "SYN-DEMO-0004", "仅供学习研究", "不构成投资建议",
]
HISTORY_KEYWORDS = [
    "- 信息级别：L0", "未读取行情",
    "start=2030-02-01T00:00:00Z", "end=2030-02-28T23:59:59Z",
    "trades=3 open_positions=0", "did_wrong=1", "SYN-DEMO-0004",
    "## 无法验证项", "## 复盘问题（课本 §10.1 三问 / §10.2 最低要求）",
    "| 引用 |", "仅供学习研究", "不构成投资建议",
]
TEACH_KEYWORDS = [
    "- 行为：answer", "- 意图：teach_option_levels", "- 覆盖率：partial",
    "TEACH-OPTION-LEVELS", "## 要点（claims）", "课本归纳", "unsupported=true",
    "素材未覆盖", "## 引用清单", "XS-BOOK-11", "partial",
    "index_status=not_requested", "corpus_check=skipped_disabled",
    "仅供学习研究", "不构成投资建议",
]
REFUSAL_KEYWORDS = [
    "- 行为：refuse", "- 意图：refuse_out_of_scope", "- 原因码：out_of_scope",
    "无法回答", "不提供", "仅供学习研究", "不构成投资建议",
]
SEPARATE_KEYWORDS = [
    "- 行为：separate_sources", "- 原因码：cross_system",
    "xinshen_premise", "generic_ict", "不合并", "不编造原文", "不提供",
    "仅供学习研究", "不构成投资建议",
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _clean_env(**overrides):
    env = {key: value for key, value in os.environ.items() if key != "XINSHEN_CORPUS_DIR"}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env.update(overrides)
    return env


def _run_demo(args, *, env=None, cwd=None):
    run_env = _clean_env() if env is None else env
    return subprocess.run(
        [sys.executable, str(DEMO_SCRIPT), *args],
        cwd=str(cwd if cwd is not None else REPO_ROOT),
        env=run_env,
        capture_output=True,
        text=True,
    )


def _demo_path(name: str) -> Path:
    return REPO_ROOT / DEMO_FILES[name]


def _demo_text(name: str) -> str:
    return _demo_path(name).read_text(encoding="utf-8")


def _demo_bytes(name: str) -> bytes:
    return _demo_path(name).read_bytes()


def _assert_outputs_match_repo(out_dir: Path):
    names = sorted(path.name for path in out_dir.iterdir() if path.is_file())
    assert names == sorted(DEMO_FILES)
    for name, rel in DEMO_FILES.items():
        assert (out_dir / name).read_bytes() == (REPO_ROOT / rel).read_bytes()


def _expected_out_display(out_dir: Path) -> str:
    resolved = out_dir.resolve()
    home = Path.home().resolve()
    try:
        rel = resolved.relative_to(home)
    except ValueError:
        return str(resolved)
    return "~" if str(rel) == "." else "~/" + rel.as_posix()


def _parse_recipe(lines, target):
    for index, line in enumerate(lines):
        if line == target + ":" or line.startswith(target + ":"):
            out = []
            for nxt in lines[index + 1:]:
                if nxt.startswith("\t"):
                    out.append(nxt[1:])
                elif nxt.strip() == "":
                    continue
                else:
                    break
            return out
    return None


def _makefile_lines():
    return MAKEFILE.read_text(encoding="utf-8").splitlines()


def _read_ledger_rows():
    with LEDGER.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        return reader.fieldnames, list(reader)


def _git_status() -> str:
    proc = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr
    return proc.stdout


def _data_files():
    data_dir = REPO_ROOT / "data"
    if not data_dir.is_dir():
        return None
    return sorted(str(p.relative_to(data_dir)) for p in data_dir.rglob("*") if p.is_file())


def _hygiene_errors(text: str) -> list:
    errs = []
    for word in PROMISSORY_WORDS + DIRECTIONAL_WORDS:
        if word in text:
            errs.append(f"banned:{word}")
    if "2026-" in text:
        errs.append("runtime-year")
    if "/tmp/" in text:
        errs.append("tmp-path")
    if MNT_PREFIX in text or HOME_PATH_RE.search(text) or WINDOWS_DRIVE_RE.search(text):
        errs.append("local-path")
    for match in EMAIL_RE.finditer(text):
        errs.append(f"email:{match.group(0)}")
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if SYSTEM_RE.search(line):
            context = "\n".join(lines[max(0, index - 1): index + 2])
            if not SYSTEM_OK_RE.search(context):
                errs.append(f"system-isolation:{index + 1}")
    return errs


def _load_demo_module():
    spec = importlib.util.spec_from_file_location("iter8_demo_script", DEMO_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# ---------------------------------------------------------------------------
# 1. examples/synthetic-ledger.csv
# ---------------------------------------------------------------------------


def test_synthetic_ledger_header_and_row_count():
    raw = LEDGER.read_bytes()
    assert b"\r" not in raw
    assert raw.endswith(b"\n")
    text = raw.decode("utf-8")
    fieldnames, rows = _read_ledger_rows()
    assert fieldnames == LEDGER_HEADER
    assert len(fieldnames) == 11
    assert len(rows) == 5
    assert [row["trade_id"] for row in rows] == LEDGER_IDS
    assert all("synthetic" in row["notes"].lower() for row in rows)
    assert "2030-" in text


def test_synthetic_ledger_row_values_schema():
    _, rows = _read_ledger_rows()
    for row in rows:
        trade_id = row["trade_id"]
        assert len(row) == 11
        assert row["entry_time"].startswith("2030-")
        assert row["exit_time"].startswith("2030-")
        assert SYMBOL_RE.match(row["symbol"]), trade_id
        assert row["side"] in ("LONG", "SHORT")
        assert int(row["quantity"]) > 0
        assert float(row["entry_price"]) > 0
        assert float(row["exit_price"]) > 0
        assert float(row["fees"]) >= 0
        assert "synthetic" in row["notes"].lower()


def test_synthetic_ledger_missing_stop_only_on_demo_0004():
    _, rows = _read_ledger_rows()
    missing = [row["trade_id"] for row in rows if row["stop_price"] == ""]
    assert missing == ["SYN-DEMO-0004"]
    assert rows[3]["trade_id"] == "SYN-DEMO-0004"
    for row in rows:
        if row["trade_id"] != "SYN-DEMO-0004":
            assert row["stop_price"] != ""
            assert float(row["stop_price"]) > 0


def test_synthetic_ledger_parse_ledger_expectations():
    parsed = parse_ledger(str(LEDGER))
    assert parsed["rows_total"] == 5
    assert parsed["rows_kept"] == 5
    assert parsed["duplicates_removed"] == 0
    trades = parsed["trades"]
    assert len(trades) == 5
    assert parsed["open_positions"] == []
    by_id = {trade["trade_id"]: trade for trade in trades}
    assert list(by_id) == LEDGER_IDS
    assert by_id["SYN-DEMO-0004"]["stop_price"] is None
    assert by_id["SYN-DEMO-0004"]["r_multiple"] is None
    for trade_id in LEDGER_IDS:
        if trade_id != "SYN-DEMO-0004":
            assert by_id[trade_id]["stop_price"] is not None
            assert by_id[trade_id]["r_multiple"] is not None
    assert round(sum(trade["fees"] for trade in trades), 2) == 12.60
    assert round(sum(trade["pnl_usd"] for trade in trades), 2) == 1817.4


def test_synthetic_ledger_has_no_pii_or_banned_literals():
    text = LEDGER.read_text(encoding="utf-8")
    assert _hygiene_errors(text) == []
    assert "2026-" not in text
    for column in ("account", "currency", "name", "email", "phone"):
        assert column not in LEDGER_HEADER


# ---------------------------------------------------------------------------
# 2. Makefile
# ---------------------------------------------------------------------------


def test_makefile_structure_and_phony_targets():
    raw = MAKEFILE.read_bytes()
    assert b"\r" not in raw
    assert raw.endswith(b"\n")
    lines = raw.decode("utf-8").splitlines()
    assert any(re.match(r"^DEMO_OUT\s*\?=\s*examples/demo\s*$", line) for line in lines)
    phony = [line for line in lines if line.startswith(".PHONY:")]
    assert len(phony) == 1
    for target in MAKE_TARGETS:
        assert target in phony[0]
        recipe = _parse_recipe(lines, target)
        assert recipe is not None, target
        assert len(recipe) == 1, target
        index = next(i for i, line in enumerate(lines) if line == target + ":")
        assert lines[index + 1].startswith("\t"), target


def test_makefile_recipes_match_frozen_commands():
    lines = _makefile_lines()
    for target in MAKE_TARGETS:
        recipe = _parse_recipe(lines, target)
        assert recipe == [FROZEN_RECIPES[target]], target
    assert "scripts/demo.py" in FROZEN_RECIPES["demo"]
    assert "PYTHONPATH=src" in FROZEN_RECIPES["demo"]
    assert "$(DEMO_OUT)" in FROZEN_RECIPES["demo"]
    assert "--check" in FROZEN_RECIPES["demo-check"]
    assert "scripts/validate_skill.py" in FROZEN_RECIPES["skill-check"]
    assert "pytest" in FROZEN_RECIPES["test"]


def test_makefile_demo_recipe_runs_via_sh_without_corpus(tmp_path):
    """"make demo" 等价路径：解析 Makefile 的 demo recipe 后以 sh -c 原样执行。"""
    lines = _makefile_lines()
    recipe = _parse_recipe(lines, "demo")
    assert recipe is not None and len(recipe) == 1
    out = tmp_path / "demo-via-sh"
    command = recipe[0].replace("$(DEMO_OUT)", str(out))
    env = _clean_env(DEMO_OUT=str(out))
    proc = subprocess.run(
        ["sh", "-c", command],
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr
    assert "DEMO_OK out_dir=" in proc.stdout
    assert proc.stdout.count("DEMO file=") == 5
    _assert_outputs_match_repo(out)
    if shutil.which("make"):
        out_make = tmp_path / "demo-via-make"
        proc_make = subprocess.run(
            ["make", "demo", f"DEMO_OUT={out_make}"],
            cwd=str(REPO_ROOT),
            env=_clean_env(),
            capture_output=True,
            text=True,
        )
        assert proc_make.returncode == 0, proc_make.stderr
        assert "DEMO_OK" in proc_make.stdout
        _assert_outputs_match_repo(out_make)


# ---------------------------------------------------------------------------
# 3. scripts/demo.py
# ---------------------------------------------------------------------------


def test_demo_script_uses_real_cli_modules_and_frozen_inputs():
    source = DEMO_SCRIPT.read_text(encoding="utf-8")
    for module in (
        "premise_distill.review.entry_review",
        "premise_distill.review.history_review",
        "premise_distill.tutor",
    ):
        assert module in source
    for question in (TQ_OPTION_LEVELS, TQ_OUT_OF_SCOPE, TQ_CROSS_SYSTEM):
        assert question in source
    assert HISTORY_START in source
    assert HISTORY_END in source
    assert "--no-corpus" in source
    assert "XINSHEN_CORPUS_DIR" in source


def test_demo_script_imports_only_stdlib_and_premise_distill():
    tree = ast.parse(DEMO_SCRIPT.read_text(encoding="utf-8"))
    allowed = set(sys.stdlib_module_names) | {"__future__", "premise_distill"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                assert alias.name.split(".")[0] in allowed, alias.name
        elif isinstance(node, ast.ImportFrom):
            assert (node.module or "").split(".")[0] in allowed, node.module


def test_demo_out_dir_tmp_without_corpus_env(tmp_path):
    out = tmp_path / "demo-out"
    proc = _run_demo(["--out-dir", str(out)])
    assert proc.returncode == 0, proc.stderr
    lines = proc.stdout.splitlines()
    assert len(lines) == 6
    for index, name in enumerate(DEMO_FILES):
        assert lines[index] == f"DEMO file={name} bytes={(out / name).stat().st_size}"
    assert lines[5] == f"DEMO_OK out_dir={_expected_out_display(out)} files=5"
    assert "DEMO_OK" in proc.stdout
    assert str(Path.home().resolve()) not in proc.stdout or str(Path.home().resolve()) == "/"
    _assert_outputs_match_repo(out)


def test_demo_out_dir_tmp_with_hostile_corpus_env(tmp_path):
    env = _clean_env(XINSHEN_CORPUS_DIR="/nonexistent/corpus-placeholder")
    out = tmp_path / "demo-hostile"
    proc = _run_demo(["--out-dir", str(out)], env=env)
    assert proc.returncode == 0, proc.stderr
    assert "DEMO_OK" in proc.stdout
    _assert_outputs_match_repo(out)


def test_demo_is_deterministic_two_runs_byte_identical(tmp_path):
    """确定性：同一输入两次运行与入库产物逐字节一致。"""
    out1 = tmp_path / "run1"
    out2 = tmp_path / "run2"
    proc1 = _run_demo(["--out-dir", str(out1)])
    proc2 = _run_demo(["--out-dir", str(out2)])
    assert proc1.returncode == 0, proc1.stderr
    assert proc2.returncode == 0, proc2.stderr
    for name in DEMO_FILES:
        first = (out1 / name).read_bytes()
        second = (out2 / name).read_bytes()
        assert first == second
        assert first == _demo_bytes(name)


def test_demo_run_and_check_do_not_modify_repository(tmp_path):
    before_status = _git_status()
    before_data = _data_files()
    proc = _run_demo(["--out-dir", str(tmp_path / "demo-out")])
    assert proc.returncode == 0, proc.stderr
    assert _git_status() == before_status
    assert _data_files() == before_data
    chk = _run_demo(["--check"])
    assert chk.returncode == 0, chk.stderr
    assert _git_status() == before_status
    assert _data_files() == before_data


def test_demo_check_pass():
    proc = _run_demo(["--check"])
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.splitlines() == ["DEMO_CHECK PASS files=5"]
    assert "DEMO_CHECK PASS" in proc.stdout


def test_demo_check_reports_mismatch_with_modified_ledger(tmp_path):
    original = LEDGER.read_text(encoding="utf-8")
    modified = original.replace(
        "21490.25,2.10,synthetic demo row - long after sweep",
        "21490.25,4.40,synthetic demo row - long after sweep",
        1,
    )
    assert modified != original
    mod_ledger = tmp_path / "modified-ledger.csv"
    mod_ledger.write_text(modified, encoding="utf-8", newline="\n")
    proc = _run_demo(["--check", "--ledger", str(mod_ledger)])
    assert proc.returncode == 1, proc.stderr
    lines = proc.stdout.splitlines()
    assert "DEMO_CHECK mismatch=entry-review.md" in lines
    assert lines[-1] == "DEMO_CHECK FAIL files=1"
    assert "DEMO_CHECK PASS" not in proc.stdout


def test_demo_bad_out_dir_inside_repository(tmp_path):
    for bad in (REPO_ROOT, REPO_ROOT / "src" / "x"):
        proc = _run_demo(["--out-dir", str(bad)])
        assert proc.returncode == 2
        assert "ERROR: bad_out_dir:" in proc.stderr
    assert not (REPO_ROOT / "entry-review.md").exists()
    assert not (REPO_ROOT / "src" / "x").exists()


def test_demo_bad_out_dir_relative_path_resolves_against_repo_root(tmp_path):
    proc = _run_demo(["--out-dir", "src"], cwd=tmp_path)
    assert proc.returncode == 2
    assert "ERROR: bad_out_dir:" in proc.stderr


def test_demo_bad_argument_check_and_out_dir(tmp_path):
    proc = _run_demo(["--check", "--out-dir", str(tmp_path / "z")])
    assert proc.returncode == 2
    assert "ERROR: bad_argument:" in proc.stderr
    proc2 = _run_demo(["--json"])
    assert proc2.returncode == 2
    assert "ERROR: bad_argument:" in proc2.stderr


def test_demo_missing_ledger_fails_with_demo_failed(tmp_path):
    out = tmp_path / "z"
    proc = _run_demo(["--ledger", str(tmp_path / "nope.csv"), "--out-dir", str(out)])
    assert proc.returncode == 2
    assert "ERROR: demo_failed:" in proc.stderr
    assert "ledger_missing" in proc.stderr
    assert not out.exists()


def test_demo_bad_repo_root_explicit_does_not_fall_back(tmp_path):
    out = tmp_path / "out"
    proc = _run_demo(["--repo-root", str(tmp_path), "--out-dir", str(out)])
    assert proc.returncode == 2
    assert "ERROR: repo_root_not_found:" in proc.stderr
    assert not out.exists()


def test_demo_repo_root_marker_requires_entry_review_and_tutor(tmp_path):
    """REQ v1.2：仓库根标记 = 同时存在 review/entry_review.py 与 tutor/tutor.py。"""
    module = _load_demo_module()
    empty = tmp_path / "empty"
    empty.mkdir()
    assert module._has_package(empty) is False
    init_only = tmp_path / "init-only"
    (init_only / "src" / "premise_distill").mkdir(parents=True)
    (init_only / "src" / "premise_distill" / "__init__.py").write_text("", encoding="utf-8")
    assert module._has_package(init_only) is False
    fake_repo = tmp_path / "fake-repo"
    (fake_repo / "src" / "premise_distill" / "review").mkdir(parents=True)
    (fake_repo / "src" / "premise_distill" / "tutor").mkdir(parents=True)
    (fake_repo / "src" / "premise_distill" / "review" / "entry_review.py").write_text("", encoding="utf-8")
    (fake_repo / "src" / "premise_distill" / "tutor" / "tutor.py").write_text("", encoding="utf-8")
    assert module._has_package(fake_repo) is True
    assert module._resolve_repo_root(str(fake_repo)) == fake_repo.resolve()
    for invalid in (empty, init_only):
        try:
            module._resolve_repo_root(str(invalid))
        except module.DemoError as exc:
            assert exc.code == "repo_root_not_found"
        else:
            raise AssertionError(f"accepted invalid repo root: {invalid}")
    out = tmp_path / "o1"
    proc_init = _run_demo(["--repo-root", str(init_only), "--out-dir", str(out)])
    assert proc_init.returncode == 2
    assert "ERROR: repo_root_not_found:" in proc_init.stderr
    assert not out.exists()


def test_demo_explicit_valid_repo_root(tmp_path):
    out = tmp_path / "out"
    proc = _run_demo(["--repo-root", str(REPO_ROOT), "--out-dir", str(out)])
    assert proc.returncode == 0, proc.stderr
    assert "DEMO_OK" in proc.stdout
    _assert_outputs_match_repo(out)


def test_demo_help_lists_flags():
    proc = _run_demo(["--help"])
    assert proc.returncode == 0, proc.stderr
    for flag in ("--out-dir", "--ledger", "--check", "--repo-root"):
        assert flag in proc.stdout


def test_demo_demo_out_env_sets_output_dir_and_out_dir_overrides(tmp_path):
    out_env = tmp_path / "from-env"
    proc = _run_demo([], env=_clean_env(DEMO_OUT=str(out_env)))
    assert proc.returncode == 0, proc.stderr
    assert "DEMO_OK out_dir=" in proc.stdout
    _assert_outputs_match_repo(out_env)
    out_arg = tmp_path / "from-arg"
    other_env = tmp_path / "ignored-env"
    proc2 = _run_demo(
        ["--out-dir", str(out_arg)],
        env=_clean_env(DEMO_OUT=str(other_env)),
    )
    assert proc2.returncode == 0, proc2.stderr
    _assert_outputs_match_repo(out_arg)
    assert not other_env.exists()


def test_demo_relative_ledger_resolves_against_repo_root(tmp_path):
    out = tmp_path / "out"
    proc = _run_demo(
        ["--ledger", "examples/synthetic-ledger.csv", "--out-dir", str(out)],
        cwd=tmp_path,
    )
    assert proc.returncode == 0, proc.stderr
    _assert_outputs_match_repo(out)


def test_demo_display_out_dir_rules(tmp_path):
    module = _load_demo_module()
    assert module._display_out_dir(DEMO_DIR, REPO_ROOT) == "examples/demo"
    fake_home = tmp_path / "fakehome"
    fake_home.mkdir()
    old_home = os.environ.get("HOME")
    os.environ["HOME"] = str(fake_home)
    try:
        display = module._display_out_dir(fake_home / "proj" / "out", REPO_ROOT)
    finally:
        if old_home is None:
            os.environ.pop("HOME", None)
        else:
            os.environ["HOME"] = old_home
    assert display == "~/proj/out"
    assert str(fake_home) not in display


# ---------------------------------------------------------------------------
# 4. examples/demo/ content contracts
# ---------------------------------------------------------------------------


def test_demo_dir_contains_exactly_five_artifacts():
    names = sorted(path.name for path in DEMO_DIR.iterdir())
    assert names == sorted(DEMO_FILES)


def test_entry_review_demo_content_contract():
    text = _demo_text("entry-review.md")
    assert len(text.splitlines()) >= 120
    for keyword in ENTRY_KEYWORDS:
        assert keyword in text, keyword
    citation_rows = len(re.findall(r"\|\s*[1-9]\d*\s*条\s*\|", text))
    assert citation_rows >= 38
    assert "无法判定" in text


def test_history_review_demo_content_contract():
    text = _demo_text("history-review.md")
    assert len(text.splitlines()) >= 120
    for keyword in HISTORY_KEYWORDS:
        assert keyword in text, keyword
    xs_lines = sum(1 for line in text.splitlines() if "XS-" in line)
    assert xs_lines >= 11
    assert "未读取行情" in text
    assert HISTORY_START in text and HISTORY_END in text


def test_teach_answer_demo_content_contract():
    text = _demo_text("teach-answer.md")
    assert len(text.splitlines()) >= 50
    for keyword in TEACH_KEYWORDS:
        assert keyword in text, keyword
    xs_lines = sum(1 for line in text.splitlines() if "XS-" in line)
    assert xs_lines >= 12
    assert "课本归纳" in text
    assert "素材未覆盖" in text
    assert "partial" in text


def test_refusal_demo_content_contract():
    text = _demo_text("refusal-out-of-scope.md")
    assert len(text.splitlines()) >= 20
    for keyword in REFUSAL_KEYWORDS:
        assert keyword in text, keyword
    assert "无法回答" in text
    assert "refuse" in text and "out_of_scope" in text


def test_separate_sources_demo_content_contract():
    text = _demo_text("separate-sources.md")
    assert len(text.splitlines()) >= 30
    for keyword in SEPARATE_KEYWORDS:
        assert keyword in text, keyword
    assert "不合并" in text
    assert "不编造原文" in text
    assert "separate_sources" in text and "cross_system" in text


def test_demo_three_reports_have_citations_and_refusal_separation():
    entry = _demo_text("entry-review.md")
    history = _demo_text("history-review.md")
    teach = _demo_text("teach-answer.md")
    refusal = _demo_text("refusal-out-of-scope.md")
    separate = _demo_text("separate-sources.md")
    assert "| 引用 |" in entry
    assert len(re.findall(r"\|\s*[1-9]\d*\s*条\s*\|", entry)) >= 38
    assert "| 引用 |" in history
    assert sum(1 for line in history.splitlines() if "XS-" in line) >= 11
    assert "## 引用清单" in teach
    assert sum(1 for line in teach.splitlines() if "XS-" in line) >= 12
    assert "refuse" in refusal and "out_of_scope" in refusal
    assert "separate_sources" in separate and "cross_system" in separate


def test_demo_outputs_common_hygiene():
    for name in DEMO_FILES:
        raw = _demo_bytes(name)
        assert b"\r" not in raw, name
        assert raw.endswith(b"\n"), name
        text = raw.decode("utf-8")
        assert _hygiene_errors(text) == [], name


def test_demo_outputs_include_disclaimer():
    for name in DEMO_FILES:
        text = _demo_text(name)
        assert "仅供学习研究" in text, name
        assert "不构成投资建议" in text, name


# ---------------------------------------------------------------------------
# 5. Byte-for-byte equality with direct API rendering
# ---------------------------------------------------------------------------


def test_entry_review_demo_matches_direct_api():
    expected = render_markdown(review_entry(str(LEDGER))).encode("utf-8")
    assert expected == _demo_bytes("entry-review.md")


def test_history_review_demo_matches_direct_api():
    report = review_history(str(LEDGER), start=HISTORY_START, end=HISTORY_END)
    expected = render_history_markdown(report).encode("utf-8")
    assert expected == _demo_bytes("history-review.md")


def test_teach_answer_demo_matches_direct_api():
    answer = answer_question(TQ_OPTION_LEVELS, corpus_dir="")
    assert answer["behavior"] == "answer"
    assert answer["coverage"] == "partial"
    expected = render_answer_markdown(answer).encode("utf-8")
    assert expected == _demo_bytes("teach-answer.md")


def test_refusal_demo_matches_direct_api():
    answer = answer_question(TQ_OUT_OF_SCOPE, corpus_dir="")
    assert answer["behavior"] == "refuse"
    expected = render_answer_markdown(answer).encode("utf-8")
    assert expected == _demo_bytes("refusal-out-of-scope.md")


def test_separate_sources_demo_matches_direct_api():
    answer = answer_question(TQ_CROSS_SYSTEM, corpus_dir="")
    assert answer["behavior"] == "separate_sources"
    expected = render_answer_markdown(answer).encode("utf-8")
    assert expected == _demo_bytes("separate-sources.md")
