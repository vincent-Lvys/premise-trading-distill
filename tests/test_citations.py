"""Tests for the read-only four-field citation validator (Iteration 4).

Every fixture is synthetic text written under ``tmp_path``.  Nothing here reads
the real corpus, ``data/cleaned`` or ``$XINSHEN_CORPUS_DIR``.  The one
repository file opened is the seed citation cases JSON, checked for static
structure only (no corpus lookup).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from premise_distill.citations import CitationValidator, normalize  # noqa: E402

# ---------------------------------------------------------------------------
# Synthetic corpus content (invented text only)
# ---------------------------------------------------------------------------

BOOK_LINES = [
    "# 合成手册",  # 1
    "",  # 2
    "## 1 入场章",  # 3
    "",  # 4
    "合成句甲用于正例。",  # 5
    "合成句乙用于定位。",  # 6
    "合成句丙用于多行",  # 7
    "拼接校验。",  # 8
    "",  # 9
    "## 2 风险章",  # 10
    "",  # 11
    "合成句丁用于章内定位。",  # 12
]
BOOK_MD = "\n".join(BOOK_LINES) + "\n"

NOTE_LINES = [
    "# 合成笔记",  # 1
    "",  # 2
    "## 甲节：说明",  # 3
    "",  # 4
    "笔记正文甲。",  # 5
    "笔记正文乙。",  # 6
    "",  # 7
    "## 乙节",  # 8
    "",  # 9
    "笔记正文丙。",  # 10
]
NOTE_MD = "\n".join(NOTE_LINES) + "\n"

SITE_LINES = [
    "# 合成官网",
    "",
    "官网介绍正文。",
    "官网第二部分。",
]
SITE_MD = "\n".join(SITE_LINES) + "\n"

TRANSCRIPT_MD = (
    "# V01 合成文字稿\n"
    "\n"
    "[00:00:00] 合成转录第一段内容甲\n"
    "[00:00:10] 合成转录第二段内容乙\n"
    "[00:01:00] 合成转录第三段内容丙\n"
)

DISCORD_ROWS = [
    {"id": "900000000000000001", "content": "合成消息正文甲乙丙 丁戊己"},
    {"id": "900000000000000002", "content": "第二合成消息"},
]

TWEET_ROWS = [
    {"id": "800000000000000001", "text": "合成推文正文一条。"},
    {"id": "800000000000000002", "text": "合成推文正文二条。"},
]

BILI_DOC = {
    "items": [
        {
            "id": "700000000000000001",
            "text": None,
            "archive": {"title": "合成动态标题甲"},
        },
        {
            "id": "700000000000000002",
            "text": "合成动态正文乙",
            "archive": {"title": "备用标题"},
        },
        {
            "id": "700000000000000003",
            "text": "",
            "archive": {"title": "空文本备用标题丙"},
        },
    ]
}

XHS_ROWS = [
    {"note_id": "600000000000000001", "title": "合成笔记标题甲"},
    {"note_id": "600000000000000002", "title": "合成笔记标题乙"},
]


def _manifest() -> dict:
    return {
        "sources": [
            {"source_id": "SYN-BOOK", "type": "textbook", "path": "docs/book.md"},
            {"source_id": "SYN-NOTE", "type": "notion_page", "path": "docs/note.md"},
            {"source_id": "SYN-WEB", "type": "official_website", "path": "docs/site.md"},
            {"source_id": "SYN-VID", "type": "video_transcript", "path": "media/V01.md"},
            {"source_id": "SYN-DISC", "type": "discord_dedup", "path": "chat/disc.jsonl"},
            {"source_id": "SYN-X", "type": "x_tweets", "path": "chat/tweets.jsonl"},
            {"source_id": "SYN-BILI", "type": "bilibili_dynamics", "path": "chat/bili.json"},
            {"source_id": "SYN-XHS", "type": "xiaohongshu_notes", "path": "chat/notes.jsonl"},
            {"source_id": "SYN-GHOST", "type": "textbook", "path": "docs/ghost.md"},
            {"source_id": "SYN-ODD", "type": "mystery_type", "path": "docs/book.md"},
        ],
        "missing": [
            {"source_id": "SYN-MISS", "type": "video_transcript", "title": "synthetic missing"}
        ],
    }


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    text = "\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n"
    path.write_text(text, encoding="utf-8")


@pytest.fixture()
def env(tmp_path: Path) -> dict:
    corpus = tmp_path / "corpus"
    (corpus / "docs").mkdir(parents=True)
    (corpus / "media").mkdir()
    (corpus / "chat").mkdir()
    (corpus / "docs" / "book.md").write_text(BOOK_MD, encoding="utf-8")
    (corpus / "docs" / "note.md").write_text(NOTE_MD, encoding="utf-8")
    (corpus / "docs" / "site.md").write_text(SITE_MD, encoding="utf-8")
    (corpus / "media" / "V01.md").write_text(TRANSCRIPT_MD, encoding="utf-8")
    _write_jsonl(corpus / "chat" / "disc.jsonl", DISCORD_ROWS)
    _write_jsonl(corpus / "chat" / "tweets.jsonl", TWEET_ROWS)
    (corpus / "chat" / "bili.json").write_text(
        json.dumps(BILI_DOC, ensure_ascii=False), encoding="utf-8"
    )
    _write_jsonl(corpus / "chat" / "notes.jsonl", XHS_ROWS)
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(
        json.dumps(_manifest(), ensure_ascii=False), encoding="utf-8"
    )
    validator = CitationValidator(str(manifest_path), str(corpus))
    return {
        "tmp": tmp_path,
        "corpus": corpus,
        "manifest": manifest_path,
        "validator": validator,
    }


def _book(quote: str, locator: str = "§1 入场章 L5-L5", **overrides) -> dict:
    citation = {
        "source_id": "SYN-BOOK",
        "file": "book.md",
        "locator": locator,
        "quote": quote,
    }
    citation.update(overrides)
    return citation


def _video(locator: str, quote: str) -> dict:
    return {
        "source_id": "SYN-VID",
        "file": "V01.md",
        "locator": locator,
        "quote": quote,
    }


def _discord(locator: str, quote: str) -> dict:
    return {
        "source_id": "SYN-DISC",
        "file": "disc.jsonl",
        "locator": locator,
        "quote": quote,
    }


def _run_cli(args: list[str], env_extra: dict | None = None):
    env = {k: v for k, v in os.environ.items() if k != "XINSHEN_CORPUS_DIR"}
    env["PYTHONPATH"] = str(SRC_DIR)
    if env_extra:
        env.update(env_extra)
    return subprocess.run(
        [sys.executable, "-m", "premise_distill.citations", *args],
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def _cases_doc() -> dict:
    good_book = _book("合成句甲用于正例。")
    good_video = _video("[00:00:00] @char:0–7", "合成转录第一段")
    bad_unknown = {**_book("合成句甲用于正例。"), "source_id": "SYN-NOPE"}
    bad_not_found = _book("完全不存在的一句话xyz。")
    return {
        "name": "synthetic_citation_cases",
        "version": "1.0.0",
        "cases": [
            {
                "id": "TC-01",
                "citation": good_book,
                "expected_verdict": "valid",
                "expected_reason": "ok：合成正例",
            },
            {
                "id": "TC-02",
                "citation": good_video,
                "expected_verdict": "valid",
                "expected_reason": "ok：合成正例",
            },
            {
                "id": "TC-03",
                "citation": bad_unknown,
                "expected_verdict": "invalid",
                "expected_reason": "unknown_source：合成说明",
            },
            {
                "id": "TC-04",
                "citation": bad_not_found,
                "expected_verdict": "invalid",
                "expected_reason": "quote_not_found：合成说明",
            },
        ],
    }


# ---------------------------------------------------------------------------
# Validity across markdown / transcript / discord sources
# ---------------------------------------------------------------------------


def test_valid_markdown_citations(env):
    validator = env["validator"]
    cases = [
        _book("合成句甲用于正例。"),
        _book("合成句甲用于正例。", locator="§1 L5-L5"),  # target is a prefix of heading
        _book("合成句丙用于多行拼接校验。", locator="§1 入场章 L5-L9"),  # multi-line quote
        _book("合成句甲用于正例。", locator="§1 入场章 L5"),  # missing -L<b> means b = a
        {**_book("合成句甲用于正例。"), "file": "docs/book.md"},  # manifest path accepted
        {
            "source_id": "SYN-NOTE",
            "file": "note.md",
            "locator": "§甲节：说明 L5-L6",
            "quote": "笔记正文乙。",
        },
        {
            "source_id": "SYN-NOTE",
            "file": "note.md",
            "locator": "§甲节 L5-L5",  # heading starts with the target
            "quote": "笔记正文甲。",
        },
        {
            "source_id": "SYN-WEB",
            "file": "site.md",
            "locator": "§官网",  # official_website: no line range, heading in text
            "quote": "官网第二部分。",
        },
        {
            "source_id": "SYN-WEB",
            "file": "site.md",
            "locator": "§合成官网 L3-L3",
            "quote": "官网介绍正文。",
        },
    ]
    for citation in cases:
        got = validator.validate(citation)
        assert (got["verdict"], got["reason_code"]) == ("valid", "ok"), (citation, got)


def test_valid_transcript_and_discord_citations(env):
    validator = env["validator"]
    cases = [
        _video("[00:00:00] @char:0–7", "合成转录第一段"),
        _video("[00:00:00] @char:7–10", "内容甲"),
        _video("[00:00:10]", "合成转录第二段内容乙"),
        _video("[00:00:00–00:01:00]", "合成转录第三段内容丙"),
        _video("[00:00:00-00:00:10]", "合成转录第二段内容乙"),  # ASCII dash accepted
        _discord("@900000000000000001 @char:0–6", "合成消息正文"),
        _discord("@900000000000000001", "丁戊己"),
        _discord("@900000000000000001 @char:0-6", "合成消息正文"),  # ASCII dash accepted
    ]
    for citation in cases:
        got = validator.validate(citation)
        assert (got["verdict"], got["reason_code"]) == ("valid", "ok"), (citation, got)


def test_platform_sources_valid_and_missing_id(env):
    validator = env["validator"]
    valid = [
        {
            "source_id": "SYN-X",
            "file": "tweets.jsonl",
            "locator": "@800000000000000001",
            "quote": "合成推文正文一条。",
        },
        {
            "source_id": "SYN-X",
            "file": "tweets.jsonl",
            "locator": "@800000000000000001 @char:2–6",
            "quote": "推文正文",
        },
        {
            "source_id": "SYN-BILI",
            "file": "bili.json",
            "locator": "@700000000000000001",
            "quote": "合成动态标题甲",  # text is null -> archive.title
        },
        {
            "source_id": "SYN-BILI",
            "file": "bili.json",
            "locator": "@700000000000000002",
            "quote": "合成动态正文乙",  # non-empty text wins over archive.title
        },
        {
            "source_id": "SYN-BILI",
            "file": "bili.json",
            "locator": "@700000000000000003",
            "quote": "空文本备用标题丙",  # empty text -> archive.title
        },
        {
            "source_id": "SYN-XHS",
            "file": "notes.jsonl",
            "locator": "@600000000000000001",
            "quote": "合成笔记标题甲",
        },
    ]
    for citation in valid:
        got = validator.validate(citation)
        assert (got["verdict"], got["reason_code"]) == ("valid", "ok"), (citation, got)

    mismatches = [
        {
            "source_id": "SYN-X",
            "file": "tweets.jsonl",
            "locator": "@800000000000000999",
            "quote": "合成推文正文一条。",
        },
        {
            "source_id": "SYN-BILI",
            "file": "bili.json",
            "locator": "@700000000000000999",
            "quote": "合成动态标题甲",
        },
        {
            "source_id": "SYN-XHS",
            "file": "notes.jsonl",
            "locator": "@600000000000000999",
            "quote": "合成笔记标题甲",
        },
        {
            "source_id": "SYN-X",
            "file": "tweets.jsonl",
            "locator": "@800000000000000001 @char:0–99",
            "quote": "合成推文正文",
        },
    ]
    for citation in mismatches:
        got = validator.validate(citation)
        assert (got["verdict"], got["reason_code"]) == ("invalid", "locator_mismatch"), (
            citation,
            got,
        )


# ---------------------------------------------------------------------------
# Normalization
# ---------------------------------------------------------------------------


def test_normalization_whitespace_and_zero_width(env):
    assert normalize(" 合成\u200b句 \n甲\t用于 正例。\ufeff") == "合成句甲用于正例。"
    assert normalize("\u200b\u200c\u200d\ufeff") == ""
    assert normalize("  \n\t ") == ""
    validator = env["validator"]
    for quote in (
        "合成句 甲 用于 正例 。",
        "合成\u200b句甲\u200c用于\ufeff正例。",
        "合成句甲\n用于正例。",
    ):
        got = validator.validate(_book(quote))
        assert (got["verdict"], got["reason_code"]) == ("valid", "ok"), (quote, got)


# ---------------------------------------------------------------------------
# Invalid reason codes
# ---------------------------------------------------------------------------


def test_empty_field_reason_code(env):
    validator = env["validator"]
    base = _book("合成句甲用于正例。")
    for field in ("source_id", "file", "locator", "quote"):
        missing = dict(base)
        missing.pop(field)
        assert validator.validate(missing)["reason_code"] == "empty_field"
        blank = dict(base)
        blank[field] = "   "
        assert validator.validate(blank)["reason_code"] == "empty_field"
        non_string = dict(base)
        non_string[field] = 123
        assert validator.validate(non_string)["reason_code"] == "empty_field"
    zero_width_only = dict(base)
    zero_width_only["quote"] = "\u200b\u200c \ufeff"
    got = validator.validate(zero_width_only)
    assert (got["verdict"], got["reason_code"]) == ("invalid", "empty_field")
    assert validator.validate(None)["reason_code"] == "empty_field"
    assert validator.validate("not an object")["reason_code"] == "empty_field"


def test_missing_and_unknown_source_reason_codes(env):
    validator = env["validator"]
    base = _book("合成句甲用于正例。")
    miss = dict(base)
    miss["source_id"] = "SYN-MISS"
    got = validator.validate(miss)
    assert (got["verdict"], got["reason_code"]) == ("invalid", "missing_source")
    unknown = dict(base)
    unknown["source_id"] = "SYN-NOPE"
    got = validator.validate(unknown)
    assert (got["verdict"], got["reason_code"]) == ("invalid", "unknown_source")


def test_bad_file_and_file_source_mismatch(env):
    validator = env["validator"]
    bad_files = [
        "/docs/book.md",
        "~/book.md",
        "C:book.md",
        "sub\\book.md",
        "../book.md",
        "docs/../book.md",
    ]
    for bad in bad_files:
        citation = _book("合成句甲用于正例。")
        citation["file"] = bad
        got = validator.validate(citation)
        assert (got["verdict"], got["reason_code"]) == ("invalid", "bad_file"), (bad, got)
    mismatch = _book("合成句甲用于正例。")
    mismatch["file"] = "note.md"
    got = validator.validate(mismatch)
    assert (got["verdict"], got["reason_code"]) == ("invalid", "file_source_mismatch")


def test_source_file_missing_reason_code(env):
    validator = env["validator"]
    citation = {
        "source_id": "SYN-GHOST",
        "file": "ghost.md",
        "locator": "§合成手册 L1-L1",
        "quote": "合成",
    }
    got = validator.validate(citation)
    assert (got["verdict"], got["reason_code"]) == ("invalid", "source_file_missing")


def test_bad_locator_reason_code(env):
    validator = env["validator"]
    probes = [
        _book("合成句甲用于正例。", locator="1 入场章 5"),
        _book("合成句甲用于正例。", locator="§1 入场章"),  # textbook requires L range
        _video("00:00:00", "合成转录第一段"),
        _video("[0:00:00]", "合成转录第一段"),
        _discord("900000000000000001", "合成消息正文"),
        _discord("@900000000000000001 @char:0_6", "合成消息正文"),
        {
            "source_id": "SYN-ODD",
            "file": "book.md",
            "locator": "§1 入场章 L5-L5",
            "quote": "合成句甲用于正例。",
        },
    ]
    for citation in probes:
        got = validator.validate(citation)
        assert (got["verdict"], got["reason_code"]) == ("invalid", "bad_locator"), (
            citation["locator"],
            got,
        )


def test_locator_mismatch_reason_code(env):
    validator = env["validator"]
    probes = [
        _book("合成句甲用于正例。", locator="§2 风险章 L13-L13"),  # beyond line count
        _book("合成句甲用于正例。", locator="§9 无此章 L5-L5"),  # no such heading
        _book("合成句甲用于正例。", locator="§2 风险章 L5-L5"),  # heading is after line a
        _book("合成句甲用于正例。", locator="§1 入场章 L0-L5"),  # a < 1
        _book("合成句丁用于章内定位。", locator="§1 入场章 L5-L5"),  # in source, outside region
        _video("[00:59:59]", "合成转录第一段"),  # timecode absent
        _video("[00:00:10–00:00:00]", "合成转录第二段内容乙"),  # t2 before t1
        _video("[00:00:00] @char:0–99", "合成转录第一段"),  # char out of bounds
        _video("[00:00:00] @char:5–5", "合成转录第一段"),  # empty char span
        _video("[00:00:00] @char:7–10", "合成转录第一段"),  # quote outside char window
        _discord("@900000000000000999", "合成消息正文"),  # unknown message id
        _discord("@900000000000000001 @char:0–99", "合成消息正文"),
        _discord("@900000000000000001 @char:4–4", "合成消息正文"),
        _discord("@900000000000000001 @char:0–4", "合成消息正文"),
        {
            "source_id": "SYN-WEB",
            "file": "site.md",
            "locator": "§不存在的标题",
            "quote": "官网介绍正文。",
        },
        {
            "source_id": "SYN-WEB",
            "file": "site.md",
            "locator": "§合成官网 L9-L9",
            "quote": "官网介绍正文。",
        },
        {
            "source_id": "SYN-NOTE",
            "file": "note.md",
            "locator": "§甲节：说明 L99-L99",
            "quote": "笔记正文甲。",
        },
    ]
    for citation in probes:
        got = validator.validate(citation)
        assert (got["verdict"], got["reason_code"]) == ("invalid", "locator_mismatch"), (
            citation,
            got,
        )


def test_quote_from_other_source_reason_code(env):
    validator = env["validator"]
    probes = [
        _book("合成转录第一段内容甲"),
        {
            "source_id": "SYN-NOTE",
            "file": "note.md",
            "locator": "§甲节：说明 L5-L6",
            "quote": "合成句甲用于正例。",
        },
        _discord("@900000000000000001", "合成推文正文一条。"),
    ]
    for citation in probes:
        got = validator.validate(citation)
        assert (got["verdict"], got["reason_code"]) == (
            "invalid",
            "quote_from_other_source",
        ), (citation, got)


def test_quote_altered_and_quote_not_found_reason_codes(env):
    validator = env["validator"]
    got = validator.validate(_book("合成句甲用于反例。"))
    assert (got["verdict"], got["reason_code"]) == ("invalid", "quote_altered")
    got = validator.validate(_book("完全不存在的一句话xyz。"))
    assert (got["verdict"], got["reason_code"]) == ("invalid", "quote_not_found")


def test_all_eleven_reason_codes_covered(env):
    validator = env["validator"]
    probes = [
        ("valid", "ok", _book("合成句甲用于正例。")),
        ("invalid", "empty_field", {**_book("合成句甲用于正例。"), "quote": "  "}),
        ("invalid", "missing_source", _book("合成句甲用于正例。", source_id="SYN-MISS")),
        ("invalid", "unknown_source", _book("合成句甲用于正例。", source_id="SYN-NOPE")),
        ("invalid", "bad_file", _book("合成句甲用于正例。", file="../book.md")),
        ("invalid", "file_source_mismatch", _book("合成句甲用于正例。", file="note.md")),
        (
            "invalid",
            "source_file_missing",
            {
                "source_id": "SYN-GHOST",
                "file": "ghost.md",
                "locator": "§合成手册 L1-L1",
                "quote": "合成",
            },
        ),
        ("invalid", "bad_locator", _book("合成句甲用于正例。", locator="1 入场章 5")),
        ("invalid", "locator_mismatch", _book("合成句丁用于章内定位。")),
        ("invalid", "quote_from_other_source", _book("合成转录第一段内容甲")),
        ("invalid", "quote_altered", _book("合成句甲用于反例。")),
        ("invalid", "quote_not_found", _book("完全不存在的一句话xyz。")),
    ]
    observed = set()
    for verdict, code, citation in probes:
        got = validator.validate(citation)
        assert (got["verdict"], got["reason_code"]) == (verdict, code), (code, got)
        observed.add(code)
    assert len(observed) == 12  # "ok" plus the eleven invalid reason codes


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def test_cli_synthetic_cases_match_and_flip(env):
    tmp = env["tmp"]
    cases_path = tmp / "cases.json"
    cases_path.write_text(json.dumps(_cases_doc(), ensure_ascii=False), encoding="utf-8")
    out_path = tmp / "report.json"
    result = _run_cli(
        [
            "--cases",
            str(cases_path),
            "--manifest",
            str(env["manifest"]),
            "--corpus",
            str(env["corpus"]),
            "--out",
            str(out_path),
        ]
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "cases=4 matched=4/4" in result.stdout
    assert "TC-01 verdict=valid reason=ok expected=valid/ok match=true" in result.stdout
    assert (
        "TC-03 verdict=invalid reason=unknown_source "
        "expected=invalid/unknown_source match=true" in result.stdout
    )
    report = json.loads(out_path.read_text(encoding="utf-8"))
    assert report["schema_version"] == "1.0"
    assert report["total"] == 4
    assert report["matched"] == 4
    assert len(report["cases"]) == 4
    for row in report["cases"]:
        assert set(row) == {
            "id",
            "verdict",
            "reason_code",
            "expected_verdict",
            "expected_reason_code",
            "match",
        }
        assert row["match"] is True

    flipped = _cases_doc()
    flipped["cases"][0]["expected_verdict"] = "invalid"
    flipped["cases"][0]["expected_reason"] = "quote_not_found：翻转期望"
    flip_path = tmp / "flip.json"
    flip_path.write_text(json.dumps(flipped, ensure_ascii=False), encoding="utf-8")
    result_flip = _run_cli(
        [
            "--cases",
            str(flip_path),
            "--manifest",
            str(env["manifest"]),
            "--corpus",
            str(env["corpus"]),
        ]
    )
    assert result_flip.returncode != 0
    assert "cases=4 matched=3/4" in result_flip.stdout
    assert (
        "TC-01 verdict=valid reason=ok expected=invalid/quote_not_found match=false"
        in result_flip.stdout
    )


def test_cli_help_and_missing_corpus(env):
    helper = _run_cli(["--help"])
    assert helper.returncode == 0
    for flag in ("--cases", "--manifest", "--corpus", "--out"):
        assert flag in helper.stdout

    tmp = env["tmp"]
    cases_path = tmp / "cases.json"
    cases_path.write_text(json.dumps(_cases_doc(), ensure_ascii=False), encoding="utf-8")

    missing_dir = _run_cli(
        [
            "--cases",
            str(cases_path),
            "--manifest",
            str(env["manifest"]),
            "--corpus",
            str(tmp / "no-such-dir"),
        ]
    )
    assert missing_dir.returncode == 2
    assert "ERROR:" in missing_dir.stderr

    no_env = _run_cli(["--cases", str(cases_path), "--manifest", str(env["manifest"])])
    assert no_env.returncode == 2
    assert "ERROR:" in no_env.stderr

    bad_env = _run_cli(
        ["--cases", str(cases_path), "--manifest", str(env["manifest"])],
        env_extra={"XINSHEN_CORPUS_DIR": str(tmp / "missing-corpus")},
    )
    assert bad_env.returncode == 2
    assert "ERROR:" in bad_env.stderr

    good_env = _run_cli(
        ["--cases", str(cases_path), "--manifest", str(env["manifest"])],
        env_extra={"XINSHEN_CORPUS_DIR": str(env["corpus"])},
    )
    assert good_env.returncode == 0
    assert "cases=4 matched=4/4" in good_env.stdout


# ---------------------------------------------------------------------------
# Seed cases: static structure only (no corpus access)
# ---------------------------------------------------------------------------


def test_seed_citation_cases_static_structure():
    seed_path = REPO_ROOT / "evals" / "seed" / "citation_cases.json"
    doc = json.loads(seed_path.read_text(encoding="utf-8"))
    assert isinstance(doc, dict)
    cases = doc.get("cases")
    assert isinstance(cases, list)
    assert len(cases) == 10
    ids = [case.get("id") for case in cases]
    assert ids == [f"CC-{number:02d}" for number in range(1, 11)]
    valid_count = 0
    invalid_codes = set()
    for case in cases:
        assert isinstance(case, dict)
        citation = case.get("citation")
        assert isinstance(citation, dict)
        for field in ("source_id", "file", "locator", "quote"):
            assert isinstance(citation.get(field), str)
            assert citation[field].strip()
        expected_verdict = case.get("expected_verdict")
        assert expected_verdict in ("valid", "invalid")
        expected_reason = case.get("expected_reason")
        assert isinstance(expected_reason, str) and expected_reason.strip()
        if expected_verdict == "valid":
            valid_count += 1
        else:
            invalid_codes.add(expected_reason.split("：")[0].strip())
    assert valid_count == 5
    assert invalid_codes == {
        "quote_not_found",
        "locator_mismatch",
        "quote_from_other_source",
        "file_source_mismatch",
        "quote_altered",
    }
