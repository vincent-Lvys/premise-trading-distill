"""Tests for the Iteration 2 cleaning pipeline, verification and tokenizer helpers.

Every test runs against synthetic inputs under ``tmp_path`` (copied from
``tests/fixtures/cleaning`` or generated inline). Nothing here reads the real
corpus or ``data/cleaned``, so the suite passes in a clean checkout.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import sqlite3
import sys
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from premise_distill.cleaning import pipeline, verify  # noqa: E402
from premise_distill.cleaning.config import load_config  # noqa: E402
from premise_distill.cleaning.normalize import (  # noqa: E402
    FORBIDDEN_INDEX_MARKERS,
    mask_link_tokens,
    mask_pii,
    normalize_for_match,
    scrub_markers,
    sha256_text,
)
from premise_distill.cleaning.retrieval_smoke import (  # noqa: E402
    SmokeIndex,
    build_match_query,
    expand_query,
    normalize_text,
)

FIXTURE_DIR = REPO_ROOT / "tests" / "fixtures" / "cleaning"
FIXTURE_MANIFEST = FIXTURE_DIR / "manifest.json"
FIXTURE_SEED = FIXTURE_DIR / "citation_cases.json"
CONFIG_PATH = REPO_ROOT / "config" / "cleaning.yaml"

EXPECTED_FIXTURE_COUNTS = {
    "input_units": 35,
    "indexed": 21,
    "excluded": 9,
    "duplicate": 2,
    "merged": 3,
    "chunks": 22,
}

EMAIL_SCAN_RE = re.compile(
    r"[A-Za-z0-9._%+\-]+" + "@" + r"[A-Za-z0-9.\-]+\.[A-Za-z]{2,}"
)


def _jl(path: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _run_fixture_cleaning(
    out_dir: Path,
    corpus_dir: Path | None = None,
    manifest_path: Path | None = None,
    config_path: Path | None = None,
) -> dict:
    return pipeline.run_cleaning(
        corpus_dir or FIXTURE_DIR,
        manifest_path or FIXTURE_MANIFEST,
        config_path or CONFIG_PATH,
        out_dir,
    )


def _load_aliases() -> dict:
    data = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
    return data["term_aliases"]


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
        encoding="utf-8",
    )


@pytest.fixture()
def fixture_cleaned(tmp_path: Path) -> dict:
    out_dir = tmp_path / "cleaned"
    counts = _run_fixture_cleaning(out_dir)
    return {
        "dir": out_dir,
        "counts": counts,
        "segments": _jl(out_dir / "segments.jsonl"),
        "chunks": _jl(out_dir / "chunks.jsonl"),
        "excluded": _jl(out_dir / "excluded.jsonl"),
        "manifest": json.loads((out_dir / "manifest.json").read_text(encoding="utf-8")),
    }


# ---------------------------------------------------------------------------
# determinism
# ---------------------------------------------------------------------------

def test_deterministic_cleaning_produces_identical_trees(tmp_path: Path) -> None:
    dir_a = tmp_path / "a"
    dir_b = tmp_path / "b"
    _run_fixture_cleaning(dir_a)
    _run_fixture_cleaning(dir_b)
    tree_a = pipeline.tree_digest(dir_a)
    tree_b = pipeline.tree_digest(dir_b)
    assert tree_a == tree_b
    assert set(tree_a) == {
        "segments.jsonl",
        "chunks.jsonl",
        "excluded.jsonl",
        "manifest.json",
    }
    assert (dir_a / "segments.jsonl").read_bytes() == (dir_b / "segments.jsonl").read_bytes()
    assert (dir_a / "chunks.jsonl").read_bytes() == (dir_b / "chunks.jsonl").read_bytes()


def test_deterministic_manifest_has_integer_counts_and_no_date(tmp_path: Path) -> None:
    out_dir = tmp_path / "cleaned"
    _run_fixture_cleaning(out_dir)
    manifest_text = (out_dir / "manifest.json").read_text(encoding="utf-8")
    manifest = json.loads(manifest_text)
    assert list(manifest) == [
        "input_units",
        "indexed",
        "excluded",
        "duplicate",
        "merged",
        "chunks",
    ]
    assert all(isinstance(value, int) and not isinstance(value, bool) for value in manifest.values())
    assert manifest == EXPECTED_FIXTURE_COUNTS
    assert not re.search(r"20\d\d-\d\d-\d\d", manifest_text)


def test_deterministic_fixture_corpus_is_read_only(tmp_path: Path) -> None:
    before = pipeline.tree_digest(FIXTURE_DIR)
    _run_fixture_cleaning(tmp_path / "cleaned")
    after = pipeline.tree_digest(FIXTURE_DIR)
    assert before == after


def test_deterministic_hashes_ids_and_index_rebuild_are_stable(fixture_cleaned: dict) -> None:
    segments = fixture_cleaned["segments"]
    chunks = fixture_cleaned["chunks"]
    segmap = {segment["unit_id"]: segment for segment in segments}

    for segment in segments:
        assert segment["raw_hash"] == sha256_text(segment["text_raw"])
        assert re.fullmatch(r"sha256:[0-9a-f]{64}", segment["raw_hash"])
        assert re.fullmatch(re.escape(segment["source_id"]) + r"#\d{5}", segment["unit_id"])
    assert len({segment["unit_id"] for segment in segments}) == len(segments)
    assert len({chunk["chunk_id"] for chunk in chunks}) == len(chunks)

    for chunk in chunks:
        units = [segmap[uid] for uid in chunk["unit_ids"]]
        assert chunk["context_header"]
        assert chunk["text_index"].startswith(chunk["context_header"])
        if len(units) == 1:
            assert chunk["text_raw"] == units[0]["text_raw"]
            assert chunk["raw_hash"] == units[0]["raw_hash"]
            assert chunk["text_index"] == chunk["context_header"] + "\n" + units[0]["text_index"]
        else:
            assert chunk["text_raw"] is None
            joined = "|".join(unit["raw_hash"] for unit in units)
            assert chunk["raw_hash"] == "sha256:" + hashlib.sha256(joined.encode("utf-8")).hexdigest()
            assert chunk["text_index"] == chunk["context_header"] + "\n" + "\n".join(
                unit["text_index"] for unit in units
            )


# ---------------------------------------------------------------------------
# accounting
# ---------------------------------------------------------------------------

def test_accounting_sums_close_and_chunks_cover_indexed_and_merged(fixture_cleaned: dict) -> None:
    segments = fixture_cleaned["segments"]
    chunks = fixture_cleaned["chunks"]
    excluded = fixture_cleaned["excluded"]
    manifest = fixture_cleaned["manifest"]

    assert manifest["input_units"] == len(segments)
    assert manifest["input_units"] == sum(
        manifest[key] for key in ("indexed", "excluded", "duplicate", "merged")
    )
    assert manifest["chunks"] == len(chunks)
    disposition_of = {segment["unit_id"]: segment["disposition"] for segment in segments}
    for key in ("indexed", "excluded", "duplicate", "merged"):
        assert manifest[key] == sum(1 for value in disposition_of.values() if value == key)

    assert len(excluded) == manifest["excluded"]
    assert {row["unit_id"] for row in excluded} == {
        uid for uid, disp in disposition_of.items() if disp == "excluded"
    }
    for row in excluded:
        assert all(str(row[field]).strip() for field in ("unit_id", "source_id", "locator", "reason"))

    covered: set[str] = set()
    for chunk in chunks:
        unit_ids = chunk["unit_ids"]
        assert 1 <= len(unit_ids) <= 3
        expected = "indexed" if len(unit_ids) == 1 else "merged"
        assert all(disposition_of[uid] == expected for uid in unit_ids)
        covered.update(unit_ids)
    assert covered == {
        uid for uid, disp in disposition_of.items() if disp in ("indexed", "merged")
    }
    assert not covered & {uid for uid, disp in disposition_of.items() if disp in ("excluded", "duplicate")}


def test_accounting_verify_check_passes_and_detects_tampering(tmp_path: Path, fixture_cleaned: dict) -> None:
    result = verify.check_accounting(fixture_cleaned["dir"])
    assert result["passed"], result["errors"]
    assert result["details"]["input_units"] == EXPECTED_FIXTURE_COUNTS["input_units"]

    tampered = tmp_path / "tampered"
    shutil.copytree(fixture_cleaned["dir"], tampered)
    manifest_path = tampered / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["indexed"] += 1
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    bad = verify.check_accounting(tampered)
    assert not bad["passed"]
    assert any("indexed" in error for error in bad["errors"])

    dropped = tmp_path / "dropped"
    shutil.copytree(fixture_cleaned["dir"], dropped)
    chunks_path = dropped / "chunks.jsonl"
    lines = [line for line in chunks_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    chunks_path.write_text("\n".join(lines[:-1]) + "\n", encoding="utf-8")
    bad_chunks = verify.check_accounting(dropped)
    assert not bad_chunks["passed"]
    assert any("chunks" in error for error in bad_chunks["errors"])


def test_accounting_excluded_reasons_cover_each_rule(fixture_cleaned: dict) -> None:
    reasons = {row["unit_id"]: row["reason"] for row in fixture_cleaned["excluded"]}
    assert reasons == {
        "FIX-T01#00004": "chitchat",
        "FIX-T01#00005": "too_short",
        "FIX-DISCORD#00002": "low_info_symbols",
        "FIX-DISCORD#00003": "too_short",
        "FIX-DISCORD#00004": "low_info_url",
        "FIX-BILIBILI#00001": "metadata_only_no_text",
        "FIX-BILIBILI#00002": "metadata_only_no_text",
        "FIX-XHS#00001": "metadata_only_link_only",
        "FIX-XHS#00002": "metadata_only_link_only",
    }


def test_accounting_duplicate_cut_units_never_enter_chunks(fixture_cleaned: dict) -> None:
    segments = fixture_cleaned["segments"]
    chunks = fixture_cleaned["chunks"]
    duplicates = [s for s in segments if s["disposition"] == "duplicate"]
    assert [s["unit_id"] for s in duplicates] == ["FIX-T02#00001", "FIX-T02#00002"]
    for segment in duplicates:
        assert "duplicate_of:T01" in segment["flags"]
        assert "duplicate_cut" in segment["flags"]
    chunk_units = {uid for chunk in chunks for uid in chunk["unit_ids"]}
    assert not chunk_units & {s["unit_id"] for s in duplicates}


# ---------------------------------------------------------------------------
# provenance
# ---------------------------------------------------------------------------

def test_provenance_verify_check_passes_with_re_read_sources(fixture_cleaned: dict) -> None:
    result = verify.check_provenance(
        fixture_cleaned["dir"], FIXTURE_DIR, FIXTURE_MANIFEST, FIXTURE_SEED
    )
    assert result["passed"], result["errors"]
    assert result["details"]["valid_quotes"] == "5/5"
    assert result["details"]["segments"] == EXPECTED_FIXTURE_COUNTS["input_units"]
    assert result["details"]["chunks"] == EXPECTED_FIXTURE_COUNTS["chunks"]


def test_provenance_detects_tampered_text_raw(tmp_path: Path, fixture_cleaned: dict) -> None:
    tampered = tmp_path / "tampered"
    shutil.copytree(fixture_cleaned["dir"], tampered)
    segments_path = tampered / "segments.jsonl"
    rows = _jl(segments_path)
    target = next(row for row in rows if row["disposition"] == "indexed")
    target["text_raw"] = "被篡改的文本，不再存在于源文件中。"
    _write_jsonl(segments_path, rows)
    result = verify.check_provenance(tampered, FIXTURE_DIR, FIXTURE_MANIFEST, FIXTURE_SEED)
    assert not result["passed"]
    assert any("raw_hash" in error or "不一致" in error for error in result["errors"])


def test_provenance_canonical_quotes_match_segment_text_raw(fixture_cleaned: dict) -> None:
    seed = json.loads(FIXTURE_SEED.read_text(encoding="utf-8"))
    segments = fixture_cleaned["segments"]
    valid = [case for case in seed["cases"] if case["expected_verdict"] == "valid"]
    assert len(valid) == 5
    for case in valid:
        citation = case["citation"]
        quote = normalize_for_match(citation["quote"])
        hit = any(
            segment["source_id"] == citation["source_id"]
            and segment["file"] == citation["file"]
            and quote in normalize_for_match(segment["text_raw"])
            for segment in segments
        )
        assert hit, f"{case['id']} quote 未在 canonical text_raw 中匹配"


def test_provenance_multi_unit_chunk_text_raw_is_null_and_hash_combines(fixture_cleaned: dict) -> None:
    segments = {segment["unit_id"]: segment for segment in fixture_cleaned["segments"]}
    chunks = fixture_cleaned["chunks"]
    multi = [chunk for chunk in chunks if len(chunk["unit_ids"]) > 1]
    assert len(multi) == 1
    chunk = multi[0]
    assert chunk["unit_ids"] == ["FIX-T01#00001", "FIX-T01#00002", "FIX-T01#00003"]
    assert chunk["text_raw"] is None
    expected_hash = "sha256:" + hashlib.sha256(
        "|".join(segments[uid]["raw_hash"] for uid in chunk["unit_ids"]).encode("utf-8")
    ).hexdigest()
    assert chunk["raw_hash"] == expected_hash
    assert chunk["locator"] == "T01.md [00:00:05–00:01:00] @char:0-49"
    assert chunk["context_header"] == "【来源 FIX-T01｜合成文字稿 T01：虚构样例甲｜00:00:05–00:01:00】"


def test_provenance_transcript_merge_respects_gap_and_exclusion_boundaries(
    fixture_cleaned: dict,
) -> None:
    chunks = fixture_cleaned["chunks"]
    t01_chunks = [chunk for chunk in chunks if chunk["source_id"] == "FIX-T01"]
    assert [chunk["unit_ids"] for chunk in t01_chunks] == [
        ["FIX-T01#00001", "FIX-T01#00002", "FIX-T01#00003"],
        ["FIX-T01#00006"],
        ["FIX-T01#00007"],
        ["FIX-T01#00008"],
    ]
    # 00:02:10 与前一个候选单元（00:01:00）之间隔着被排除的片段：不合并
    assert t01_chunks[1]["locator"].startswith("T01.md [00:02:10–00:02:10]")
    # 00:06:00 与 00:02:10 间隔 230 秒 > 120 秒阈值：不合并
    assert t01_chunks[2]["locator"].startswith("T01.md [00:06:00–00:06:00]")
    # 00:10:00 与 00:06:00 间隔 240 秒 > 120 秒阈值：不合并
    assert t01_chunks[3]["locator"].startswith("T01.md [00:10:00–00:10:00]")
    first_units = {segment["unit_id"]: segment for segment in fixture_cleaned["segments"]}
    assert "asr_risk" in first_units["FIX-T01#00002"]["flags"]
    assert "no_punct" not in first_units["FIX-T01#00003"]["flags"]


def test_provenance_book_long_section_splits_by_line_range(fixture_cleaned: dict) -> None:
    segments = fixture_cleaned["segments"]
    book = [segment for segment in segments if segment["source_id"] == "FIX-BOOK-1"]
    long_units = [s for s in book if "> 1.3 长节" in s["locator"]]
    assert len(long_units) == 2
    assert long_units[0]["locator"].endswith("L19-L42")
    assert long_units[1]["locator"].endswith("L43-L50")
    combined = "".join(normalize_for_match(unit["text_raw"]) for unit in long_units)
    source_text = (FIXTURE_DIR / "book.md").read_text(encoding="utf-8")
    assert normalize_for_match(long_units[0]["text_raw"]) in normalize_for_match(source_text)
    assert "第01行" in combined and "第30行" in combined


# ---------------------------------------------------------------------------
# hygiene
# ---------------------------------------------------------------------------

def test_hygiene_markers_scrubbed_from_chunk_index_but_kept_in_raw(fixture_cleaned: dict) -> None:
    chunks = fixture_cleaned["chunks"]
    segments = fixture_cleaned["segments"]
    joined = "\n".join(chunk["text_index"] for chunk in chunks)
    for marker in FORBIDDEN_INDEX_MARKERS:
        assert marker not in joined
    assert not EMAIL_SCAN_RE.search(joined)

    notion_unit = next(
        s for s in segments if s["source_id"] == "FIX-NOTION-1" and "第二节 合成来源说明" in s["locator"]
    )
    assert "本地 Whisper" in notion_unit["text_raw"]
    assert "本地 Whisper" not in notion_unit["text_index"]
    assert "本地 Whisper" not in scrub_markers("本地 Whisper 文字稿")

    notion_first = next(
        s for s in segments if s["source_id"] == "FIX-NOTION-1" and "第一节 合成小节" in s["locator"]
    )
    assert "boilerplate_removed" in notion_first["flags"]
    assert "这里不卖圣杯" not in notion_first["text_index"]
    assert "合成配图" not in notion_first["text_index"]
    assert "合成正文甲" in notion_first["text_index"]


def test_hygiene_verify_check_passes_on_fixture(fixture_cleaned: dict) -> None:
    result = verify.check_hygiene(
        fixture_cleaned["dir"], FIXTURE_DIR, FIXTURE_MANIFEST, REPO_ROOT
    )
    assert result["passed"], result["errors"]
    assert result["details"]["marker_hits"] == 0
    assert result["details"]["pii_hits"] == 0
    assert result["details"]["corpus_markers_ok"] is True
    assert result["details"]["fixture_files"] >= 1


def test_hygiene_detects_injected_marker(tmp_path: Path, fixture_cleaned: dict) -> None:
    injected = tmp_path / "injected"
    shutil.copytree(fixture_cleaned["dir"], injected)
    chunks_path = injected / "chunks.jsonl"
    rows = _jl(chunks_path)
    rows[0]["text_index"] = rows[0]["text_index"] + " 本地 Whisper"
    _write_jsonl(chunks_path, rows)
    result = verify.check_hygiene(injected, FIXTURE_DIR, FIXTURE_MANIFEST, REPO_ROOT)
    assert not result["passed"]
    assert any("本地 Whisper" in error for error in result["errors"])


def test_hygiene_mask_pii_hides_email_shape_in_index_only(tmp_path: Path) -> None:
    address = "user" + chr(64) + "example.com"
    masked = mask_pii("联系 " + address + " 咨询")
    assert "[邮箱已脱敏]" in masked
    assert chr(64) not in masked

    corpus_copy = tmp_path / "corpus"
    shutil.copytree(FIXTURE_DIR, corpus_copy)
    discord_path = corpus_copy / "discord.jsonl"
    rows = _jl(discord_path)
    rows.append(
        {
            "id": "100000000000000099",
            "time": "1999-01-02 09:00",
            "content": "※ 合成联系句：请把邮件发到 " + address + " 完成测试。",
        }
    )
    _write_jsonl(discord_path, rows)
    out_dir = tmp_path / "cleaned"
    _run_fixture_cleaning(
        out_dir,
        corpus_dir=corpus_copy,
        manifest_path=corpus_copy / "manifest.json",
    )
    segments = _jl(out_dir / "segments.jsonl")
    unit = next(s for s in segments if s["unit_id"].startswith("FIX-DISCORD#") and address in s["text_raw"])
    assert address in unit["text_raw"]
    assert address not in unit["text_index"]
    assert "[邮箱已脱敏]" in unit["text_index"]
    assert "pii_masked" in unit["flags"]
    chunks = _jl(out_dir / "chunks.jsonl")
    joined = "\n".join(chunk["text_index"] for chunk in chunks)
    assert not EMAIL_SCAN_RE.search(joined)


def test_hygiene_mask_link_token_hides_value_in_index_only(tmp_path: Path) -> None:
    token_param = "xsec" + "_" + "token" + "="
    token_value = "Y" + "B" * 23
    raw_value = token_param + token_value
    masked = mask_link_tokens("分享 " + raw_value + " 完")
    assert "[令牌已脱敏]" in masked
    assert token_value not in masked

    corpus_copy = tmp_path / "corpus"
    shutil.copytree(FIXTURE_DIR, corpus_copy)
    discord_path = corpus_copy / "discord.jsonl"
    rows = _jl(discord_path)
    rows.append(
        {
            "id": "100000000000000098",
            "time": "1999-01-02 09:05",
            "content": "※ 合成链接句：请看 https://example.invalid/item/1?" + raw_value + "&src=fixture 大家看看",
        }
    )
    _write_jsonl(discord_path, rows)
    out_dir = tmp_path / "cleaned"
    _run_fixture_cleaning(
        out_dir,
        corpus_dir=corpus_copy,
        manifest_path=corpus_copy / "manifest.json",
    )
    segments = _jl(out_dir / "segments.jsonl")
    unit = next(
        s for s in segments
        if s["unit_id"].startswith("FIX-DISCORD#") and raw_value in s["text_raw"]
    )
    assert raw_value in unit["text_raw"]
    assert token_value not in unit["text_index"]
    assert "[令牌已脱敏]" in unit["text_index"]
    chunks = _jl(out_dir / "chunks.jsonl")
    joined = "\n".join(chunk["text_index"] for chunk in chunks)
    assert token_value not in joined


def test_hygiene_fixture_files_stay_small_and_path_clean() -> None:
    files = sorted(path for path in FIXTURE_DIR.rglob("*") if path.is_file())
    assert files
    assert sum(path.stat().st_size for path in files) <= 200 * 1024
    for path in files:
        rel = path.relative_to(REPO_ROOT).as_posix()
        assert chr(64) not in rel
        inner = path.relative_to(FIXTURE_DIR)
        for part in inner.parts[:-1]:
            assert part not in {"data", "cleaned", "discord", "notion", "transcripts", "corpus", "raw"}


# ---------------------------------------------------------------------------
# gaps / config / discord split
# ---------------------------------------------------------------------------

GAPS_OK_TEXT = """# cleaning report

## gaps

- 缺稿：L24、V08、S01–S03（含 S02）。
- 小红书正文缺失。
- B站动态无正文（text=null）。
- 课本 27 条旧稿引语（quote_outdated）。
- Discord 纯符号口径 344（去重前）vs 69（去重后）。
- X 仅 8 条。

## tokenizer

placeholder
"""


def test_gaps_check_passes_on_repo_report() -> None:
    report_path = REPO_ROOT / "docs" / "sources" / "cleaning-report-v0.md"
    result = verify.check_gaps(report_path)
    assert result["passed"], result["errors"]


def test_gaps_check_accepts_complete_section_and_detects_missing_item(tmp_path: Path) -> None:
    report = tmp_path / "report.md"
    report.write_text(GAPS_OK_TEXT, encoding="utf-8")
    ok = verify.check_gaps(report)
    assert ok["passed"], ok["errors"]

    report.write_text(GAPS_OK_TEXT.replace("小红书正文缺失。", ""), encoding="utf-8")
    bad = verify.check_gaps(report)
    assert not bad["passed"]
    assert any("小红书" in error for error in bad["errors"])

    report.write_text(GAPS_OK_TEXT.replace("## gaps", "## other"), encoding="utf-8")
    missing = verify.check_gaps(report)
    assert not missing["passed"]


def test_cleaning_config_declares_required_keys_and_term_aliases() -> None:
    cfg = load_config(CONFIG_PATH)
    for key in (
        "min_chars",
        "max_segments_per_chunk",
        "max_chunk_chars",
        "chitchat_patterns",
        "boilerplate",
        "term_aliases",
    ):
        assert key in cfg
    assert cfg["max_segments_per_chunk"] == 3
    assert isinstance(cfg["max_chunk_chars"], int) and 0 < cfg["max_chunk_chars"] <= 1200
    aliases = cfg["term_aliases"]
    assert isinstance(aliases, dict)
    for term in ("NQ", "ES", "OB", "Micro", "Macro Time", "SSMT", "SMT", "Kill Zone"):
        assert term in aliases


def test_cleaning_discord_long_message_splits_across_char_spans(tmp_path: Path) -> None:
    corpus_dir = tmp_path / "corpus"
    corpus_dir.mkdir()
    message_id = "100000000000000777"
    content = "合成切分样例句甲，用来检验长消息按字符区间拆分的规则。" * 12
    _write_jsonl(
        corpus_dir / "discord.jsonl",
        [{"id": message_id, "time": "1999-01-01 00:00", "content": content}],
    )
    manifest = {
        "manifest_version": "fixture-v1",
        "sources": [
            {
                "source_id": "FIX-DISCORD",
                "type": "discord_dedup",
                "title": "合成 Discord 发言",
                "path": "discord.jsonl",
            }
        ],
    }
    (corpus_dir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    cfg = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
    cfg["max_chunk_chars"] = 120
    config_path = tmp_path / "small.yaml"
    config_path.write_text(yaml.safe_dump(cfg, allow_unicode=True), encoding="utf-8")

    out_dir = tmp_path / "cleaned"
    counts = pipeline.run_cleaning(
        corpus_dir, corpus_dir / "manifest.json", config_path, out_dir
    )
    assert counts["input_units"] > 1
    segments = _jl(out_dir / "segments.jsonl")
    chunks = _jl(out_dir / "chunks.jsonl")
    pieces = []
    for segment in segments:
        match = re.fullmatch(
            r"@" + message_id + r" @char:(\d+)-(\d+)", segment["locator"]
        )
        assert match, segment["locator"]
        start, end = int(match.group(1)), int(match.group(2))
        assert segment["text_raw"] == content[start:end]
        assert "split_long_unit" in segment["flags"]
        assert len(segment["text_raw"]) <= 120
        pieces.append(segment["text_raw"])
    assert "".join(normalize_for_match(piece) for piece in pieces) == normalize_for_match(content)
    for chunk in chunks:
        assert len(chunk["unit_ids"]) == 1
        body_len = len(chunk["text_index"]) - len(chunk["context_header"])
        assert body_len <= 120
    provenance = verify.check_provenance(out_dir, corpus_dir, corpus_dir / "manifest.json")
    assert provenance["passed"], provenance["errors"]


# ---------------------------------------------------------------------------
# tokenizer (FTS5 trigram + alias expansion)
# ---------------------------------------------------------------------------

def test_tokenizer_trigram_matches_three_char_chinese_query(tmp_path: Path) -> None:
    db_path = tmp_path / "smoke.sqlite"
    index = SmokeIndex(db_path=db_path)
    index.add("r1", "S1", "合成样例句甲：这里包含流动性这个检索词，用来测试三元切词命中。")
    index.add("r2", "S2", "风险管理与仓位控制是长期存活的前提。")
    index.build()
    conn = sqlite3.connect(db_path)
    try:
        sql = conn.execute("SELECT sql FROM sqlite_master WHERE name='smoke_fts'").fetchone()[0]
    finally:
        conn.close()
    assert "trigram" in sql.lower()

    match_query = build_match_query("流动性", {})
    assert '"流动性"' in match_query
    hits = index.search("流动性", limit=5)
    assert [hit["row_id"] for hit in hits] == ["r1"]
    assert hits[0]["source_id"] == "S1"
    index.close()


def test_tokenizer_short_query_uses_like_fallback_and_is_deterministic(tmp_path: Path) -> None:
    index = SmokeIndex(db_path=tmp_path / "smoke.sqlite")
    index.add("r1", "S1", "合成样例句乙：SMT 背离的虚构用法说明句。")
    index.add("r2", "S2", "合成样例句丙：OB 订单块与 FVG 的虚构对照句。")
    index.add("r3", "S3", "合成样例句丁：开盘时段的虚构描述句。")
    index.build()

    assert build_match_query("背离", {}) == ""
    debi = index.search("背离", limit=5)
    assert [hit["row_id"] for hit in debi] == ["r1"]
    ob_hits = index.search("OB", limit=5)
    assert [hit["row_id"] for hit in ob_hits][:1] == ["r2"]

    first = index.search("OB 订单块", limit=5)
    second = index.search("OB 订单块", limit=5)
    assert first == second
    assert len(index.search("OB 订单块", limit=1)) <= 1
    index.close()


def test_tokenizer_alias_expansion_for_short_terms_nq_es_ob() -> None:
    aliases = _load_aliases()
    for term, expected_alias in (("NQ", "纳指"), ("ES", "标普"), ("OB", "订单块")):
        expanded = expand_query(f"{term} 日内怎么做", aliases)
        assert expanded[0] == f"{term} 日内怎么做"
        assert len(expanded) > 1, f"{term} 缺少别名扩展"
        assert any(expected_alias in item for item in expanded), (term, expanded)

    index = SmokeIndex(term_aliases=aliases)
    index.add("d1", "S-NQ", "我主要做纳斯达克100指数的日内交易，关注流动性和目标位。")
    index.add("d2", "S-ES", "标普500期货的日内交易，重点看开盘区间。")
    index.add("d3", "S-OB", "订单块（Order Block）是重点关注的位置。")
    index.add("d4", "S-OTHER", "今天天气不错，适合出去走走。")
    index.build()

    nq_hits = index.search("NQ", limit=5)
    assert nq_hits and nq_hits[0]["source_id"] == "S-NQ"
    es_hits = index.search("ES", limit=5)
    assert es_hits and es_hits[0]["source_id"] == "S-ES"
    ob_hits = index.search("OB", limit=5)
    assert ob_hits and ob_hits[0]["source_id"] == "S-OB"
    index.close()


def test_tokenizer_alias_micro_macro_time_ssmt_smt_kill_zone() -> None:
    aliases = _load_aliases()

    micro_expanded = expand_query("Micro 框架怎么用", aliases)
    assert "Macro Time" in micro_expanded
    macro_expanded = expand_query("Macro Time 示例词", aliases)
    assert "Micro" in macro_expanded

    smt_expanded = expand_query("SSMT 与 SMT 的区别", aliases)
    assert "SSMT" in smt_expanded and "SMT" in smt_expanded

    kz_expanded = expand_query("Kill Zone 是什么", aliases)
    assert "Killzone" in kz_expanded and "KZ" in kz_expanded

    index = SmokeIndex(term_aliases=aliases)
    index.add("m1", "S-MICRO", "我一般把 Macro Time 放在大周期分析里，小周期只做执行。")
    index.add("m2", "S-SSMT", "合成样例句戊：SSMT 的虚构用法，以及 SMT 的对照句。")
    index.add("m3", "S-KZ", "在 Killzone 里只做高概率的机会，其他时间观望。")
    index.build()

    micro_hits = index.search("Micro", limit=5)
    assert micro_hits and micro_hits[0]["source_id"] == "S-MICRO"
    smt_hits = index.search("SMT", limit=5)
    assert smt_hits and smt_hits[0]["source_id"] == "S-SSMT"
    kz_hits = index.search("Kill Zone", limit=5)
    assert kz_hits and kz_hits[0]["source_id"] == "S-KZ"
    index.close()


def test_tokenizer_normalize_text_fullwidth_zero_width_and_phrase_builder() -> None:
    raw = "ＮＱ　与　ＥＳ\u200b 的 SMT"
    assert normalize_text(raw) == "NQ 与 ES 的 SMT"
    assert normalize_text("  多个   空白\t换行\n ") == "多个 空白 换行"

    assert '"开盘区间"' in build_match_query("开盘区间", {})
    assert build_match_query("止损", {}) == ""
    four_char = build_match_query("流动性清扫", {})
    assert '"流动性"' in four_char and '"动性清"' in four_char

    aliases = _load_aliases()
    expanded = expand_query("kill zone", aliases)
    assert any(item.lower() == "killzone" for item in expanded)
