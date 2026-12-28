"""Synthetic-fixture tests for ``scripts/audit_corpus.py`` (Iteration 1).

Every fixture lives under pytest's ``tmp_path``; these tests never read the
real corpus and never touch the network. They cover the audit contract:
counts on a known fixture, deterministic stdout, the ``$XINSHEN_CORPUS_DIR``
default, non-zero exit when no corpus is available, read-only behaviour, the
stdlib-only/no-write/no-network source constraints and the structure of
``knowledge/source_manifest.json``.
"""

from __future__ import annotations

import ast
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
AUDIT_SCRIPT = REPO_ROOT / "scripts" / "audit_corpus.py"
MANIFEST_PATH = REPO_ROOT / "knowledge" / "source_manifest.json"
ENV_VAR = "XINSHEN_CORPUS_DIR"

TRANSCRIPT_ONE = (
    "# L01 · 中文文字稿\n"
    "\n"
    "> 说明行一\n"
    "> 说明行二\n"
    "\n"
    "[00:00:01] 你好世界\n"
    "[00:00:05] 第二段abc\n"
)
TRANSCRIPT_TWO = "# V01 · 中文文字稿\n\n[01:02:03] 测试\n"
TEXTBOOK_ONE = "# 第一章 示例\n\n正文甲。\n"
TEXTBOOK_TWO = "# 第二章 示例\n\n正文乙乙。\n"
NOTION_ONE = "# 页面一\n\n内容一。\n"
NOTION_TWO = "# 页面二\n\n内容二二。\n"
NOTION_README = "# 目录说明\n\n不是 Notion 页面。\n"
DISCORD_LINES = [
    '{"id": "1", "content": "甲乙"}',
    '{"id": "2", "content": "丙丁戊"}',
    "",
    '{"id": "3", "content": "己庚辛壬"}',
]

EXPECTED_TRANSCRIPT_CHARS = len("你好世界") + len("第二段abc") + len("测试")
EXPECTED_TEXTBOOK_CHARS = len(TEXTBOOK_ONE) + len(TEXTBOOK_TWO)
EXPECTED_NOTION_CHARS = len(NOTION_ONE) + len(NOTION_TWO)
EXPECTED_DISCORD_CHARS = len("甲乙") + len("丙丁戊") + len("己庚辛壬")

NETWORK_MODULES = {
    "socket",
    "urllib",
    "http",
    "ftplib",
    "smtplib",
    "telnetlib",
    "xmlrpc",
    "requests",
    "httpx",
    "aiohttp",
    "websockets",
}
FORBIDDEN_SOURCE_TOKENS = [
    "write_text",
    "write_bytes",
    "os.remove",
    "os.unlink",
    "os.rename",
    "os.replace",
    "shutil.rmtree",
    "shutil.move",
    ".mkdir",
]


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _build_fixture(root: Path) -> Path:
    """Create a minimal corpus tree that mirrors the real layout."""
    tf_dir = root / "distill_20261226" / "transcripts_fixed"
    _write(tf_dir / "L01.md", TRANSCRIPT_ONE)
    _write(tf_dir / "V01.md", TRANSCRIPT_TWO)
    _write(tf_dir / "L01.txt", "[00:00:00] 同名 txt 副本不应计数\n")

    tb_dir = root / "教学资料" / "课本"
    _write(tb_dir / "01_第一章.md", TEXTBOOK_ONE)
    _write(tb_dir / "02_第二章.md", TEXTBOOK_TWO)

    notion_dir = root / "other_platforms_20261226" / "notion"
    _write(notion_dir / "01 - 页面一.md", NOTION_ONE)
    _write(notion_dir / "02 - 页面二.md", NOTION_TWO)
    _write(notion_dir / "README.md", NOTION_README)
    _write(notion_dir / "notion_pages_index.json", "[]\n")

    dedupe_dir = root / "distill_20261226" / "dedupe"
    _write(
        dedupe_dir / "discord_xinshen_dedup.jsonl",
        "\n".join(DISCORD_LINES) + "\n",
    )
    return root


def _run(args: list[str], extra_env: dict[str, str] | None = None):
    env = os.environ.copy()
    env.pop(ENV_VAR, None)
    if extra_env:
        env.update(extra_env)
    return subprocess.run(
        [sys.executable, str(AUDIT_SCRIPT), *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=False,
    )


def test_json_output_matches_synthetic_fixture(tmp_path):
    root = _build_fixture(tmp_path / "corpus")
    proc = _run(["--corpus", str(root), "--json"])
    assert proc.returncode == 0, proc.stderr
    assert proc.stderr == ""
    assert len(proc.stdout.splitlines()) == 1, proc.stdout
    result = json.loads(proc.stdout)
    assert isinstance(result, dict)
    assert result["transcripts"] == 2
    assert result["segments"] == 3
    assert result["textbook_files"] == 2
    assert result["notion_pages"] == 2
    assert result["discord_dedup"] == 3
    assert result["chars_breakdown"] == {
        "transcript_segment_text": EXPECTED_TRANSCRIPT_CHARS,
        "textbook_md": EXPECTED_TEXTBOOK_CHARS,
        "notion_md": EXPECTED_NOTION_CHARS,
        "discord_content": EXPECTED_DISCORD_CHARS,
    }
    assert result["total_chars"] == (
        EXPECTED_TRANSCRIPT_CHARS
        + EXPECTED_TEXTBOOK_CHARS
        + EXPECTED_NOTION_CHARS
        + EXPECTED_DISCORD_CHARS
    )
    for key in (
        "transcripts",
        "segments",
        "textbook_files",
        "notion_pages",
        "discord_dedup",
        "total_chars",
    ):
        assert type(result[key]) is int, key


def test_json_output_is_deterministic(tmp_path):
    root = _build_fixture(tmp_path / "corpus")
    first = _run(["--corpus", str(root), "--json"])
    second = _run(["--corpus", str(root), "--json"])
    assert first.returncode == 0, first.stderr
    assert second.returncode == 0, second.stderr
    assert first.stdout.encode("utf-8") == second.stdout.encode("utf-8")


def test_default_env_var_matches_explicit_corpus(tmp_path):
    root = _build_fixture(tmp_path / "corpus")
    explicit = _run(["--corpus", str(root), "--json"])
    default = _run(["--json"], extra_env={ENV_VAR: str(root)})
    assert explicit.returncode == 0, explicit.stderr
    assert default.returncode == 0, default.stderr
    assert default.stdout == explicit.stdout


def test_missing_corpus_and_env_exits_nonzero(tmp_path):
    proc = _run(["--json"])
    assert proc.returncode != 0
    assert proc.stdout == ""
    assert ENV_VAR in proc.stderr


def test_nonexistent_corpus_dir_exits_nonzero(tmp_path):
    missing_dir = tmp_path / "does-not-exist"
    proc = _run(["--corpus", str(missing_dir), "--json"])
    assert proc.returncode != 0
    assert proc.stdout == ""


def test_human_output_lists_metrics(tmp_path):
    root = _build_fixture(tmp_path / "corpus")
    proc = _run(["--corpus", str(root)])
    assert proc.returncode == 0, proc.stderr
    assert "transcripts: 2" in proc.stdout
    assert "segments: 3" in proc.stdout
    assert "textbook_files: 2" in proc.stdout
    assert "notion_pages: 2" in proc.stdout
    assert "discord_dedup: 3" in proc.stdout
    with pytest.raises(json.JSONDecodeError):
        json.loads(proc.stdout)


def test_audit_is_read_only_over_fixture(tmp_path):
    root = _build_fixture(tmp_path / "corpus")

    def snapshot():
        return {
            p.relative_to(root).as_posix(): p.read_bytes()
            for p in sorted(root.rglob("*"))
            if p.is_file()
        }

    before = snapshot()
    proc = _run(["--corpus", str(root), "--json"])
    assert proc.returncode == 0, proc.stderr
    assert snapshot() == before


def test_audit_script_uses_stdlib_only_without_network_or_write_calls():
    source = AUDIT_SCRIPT.read_text(encoding="utf-8")
    tree = ast.parse(source)
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module.split(".")[0])
    allowed = set(sys.stdlib_module_names) | {"__future__"}
    assert modules <= allowed, sorted(modules - allowed)
    assert not (modules & NETWORK_MODULES), sorted(modules & NETWORK_MODULES)
    for token in FORBIDDEN_SOURCE_TOKENS:
        assert token not in source, token


def test_source_manifest_structure_matches_contract():
    assert MANIFEST_PATH.is_file()
    raw = MANIFEST_PATH.read_bytes()
    assert len(raw) <= 400 * 1024
    doc = json.loads(raw.decode("utf-8"))
    assert isinstance(doc, dict)
    sources = doc.get("sources")
    missing = doc.get("missing")
    assert isinstance(sources, list) and sources
    assert isinstance(missing, list) and missing

    required = ["source_id", "type", "title", "path", "sensitivity", "citation_format", "hash"]
    ids = []
    counts: dict[str, int] = {}
    for item in sources:
        assert isinstance(item, dict)
        for key in required:
            assert isinstance(item.get(key), str) and item[key].strip(), (item.get("source_id"), key)
        assert item["sensitivity"] in {"public", "internal", "restricted"}
        assert re.fullmatch(r"sha256:[0-9a-f]{64}", item["hash"]), item["source_id"]
        path = item["path"]
        assert not path.startswith("/")
        assert ".." not in path
        assert not re.match(r"^[A-Za-z]:[/\\]", path), path
        ids.append(item["source_id"])
        counts[item["type"]] = counts.get(item["type"], 0) + 1
    assert len(set(ids)) == len(ids)
    assert counts.get("video_transcript") == 65
    assert counts.get("textbook") == 13
    assert counts.get("notion_page") == 26
    assert counts.get("discord_dedup") == 1
    for background_type in (
        "x_tweets",
        "bilibili_dynamics",
        "xiaohongshu_notes",
        "official_website",
    ):
        assert counts.get(background_type, 0) >= 1, background_type
    discord = [s for s in sources if s["type"] == "discord_dedup"]
    assert discord and discord[0]["source_id"] == "XS-Discord"
    assert discord[0]["path"].endswith("dedupe/discord_xinshen_dedup.jsonl")

    missing_ids = sorted(m.get("source_id") for m in missing)
    assert missing_ids == ["XS-L24", "XS-S01", "XS-S02", "XS-S03", "XS-V08"]
    for item in missing:
        assert isinstance(item, dict)
        for key in ("source_id", "type", "title", "reason"):
            assert isinstance(item.get(key), str) and item[key].strip()
        assert item.get("status") == "missing"
    assert not (set(missing_ids) & set(ids))

    def walk(node):
        if isinstance(node, str):
            assert len(node) <= 300, len(node)
        elif isinstance(node, dict):
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    walk(doc)
