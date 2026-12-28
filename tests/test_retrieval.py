"""Retrieval layer tests (Iteration 4).

All fixtures are synthetic and created under ``tmp_path``; the tests never read
``$XINSHEN_CORPUS_DIR`` or the real corpus.  They cover the ``RetrievalIndex``
contract (§4.1: build validation, frozen ``index_digest``, meta keys, search
hits, alias/short-term handling, determinism), the ``scripts/build_index.py``
CLI (§4.2) and the ``evals/run_retrieval_eval.py`` CLI (§4.4) including the
negative (负例) fabrication checks.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from premise_distill.retrieval import RetrievalIndex  # noqa: E402

BUILD_SCRIPT = REPO_ROOT / "scripts" / "build_index.py"
EVAL_SCRIPT = REPO_ROOT / "evals" / "run_retrieval_eval.py"

CONFIG_YAML = """term_aliases:
  NQ:
    - NQ
    - 纳指
  SSMT:
    - SMT
  DOL:
    - Draw on Liquidity
    - 流动性目标
  OB:
    - Order Block
    - 订单块
"""

MANIFEST = {
    "manifest_version": "1.0",
    "sources": [
        {"source_id": "FIX-A", "type": "textbook", "path": "docs/syn-alpha.md"},
        {"source_id": "FIX-B", "type": "video_transcript", "path": "docs/syn-beta.md"},
        {"source_id": "FIX-C", "type": "notion_page", "path": "docs/syn-gamma.md"},
    ],
    "missing": [{"source_id": "FIX-MISS", "type": "video_transcript", "path": "docs/none.md"}],
}


def _chunk(chunk_id, source_id, file_name, locator, text_index, text_raw=None):
    row = {
        "chunk_id": chunk_id,
        "source_id": source_id,
        "file": file_name,
        "locator": locator,
        "text_index": text_index,
    }
    if text_raw is not None:
        row["text_raw"] = text_raw
    return row


def _fixture_chunks():
    return [
        _chunk(
            "FIX-A#c00002",
            "FIX-A",
            "syn-alpha.md",
            "syn-alpha.md §1 甲节 L3-L3",
            "合成检索文本乙 流动性目标 DOL 的识别步骤 4H 与 1H 配合",
        ),
        _chunk(
            "FIX-A#c00001",
            "FIX-A",
            "syn-alpha.md",
            "syn-alpha.md §1 甲节 L1-L2",
            "合成检索文本甲 纳指 盘前计划 流动性目标 DOL 高周期叙述",
            text_raw="原始稿里的独有原始词 只应出现在 text_raw",
        ),
        _chunk(
            "FIX-B#c00001",
            "FIX-B",
            "syn-beta.md",
            "syn-beta.md [00:00:10–00:00:20]",
            "合成转录 做空 NQ 的思路 与 SMT 分化处理",
        ),
        _chunk(
            "FIX-C#c00001",
            "FIX-C",
            "syn-gamma.md",
            "syn-gamma.md §1 丙节 L1-L1",
            "合成笔记 关于 公允价值缺口 FVG 与 订单块 OB 的说明",
        ),
        _chunk(
            "FIX-B#c00002",
            "FIX-B",
            "syn-beta.md",
            "syn-beta.md [00:00:30–00:00:40]",
            "合成转录 追踪止损 移动到结构点 的做法",
        ),
    ]


def _write_jsonl(path: Path, rows) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
        encoding="utf-8",
    )


def _make_fixture(tmp_path: Path) -> dict:
    cleaned = tmp_path / "cleaned"
    cleaned.mkdir()
    rows = _fixture_chunks()
    _write_jsonl(cleaned / "chunks.jsonl", rows)
    config = tmp_path / "cleaning.yaml"
    config.write_text(CONFIG_YAML, encoding="utf-8")
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps(MANIFEST, ensure_ascii=False), encoding="utf-8")
    return {
        "cleaned": cleaned,
        "rows": rows,
        "config": config,
        "manifest": manifest,
        "out": tmp_path / "index.sqlite",
    }


def _expected_digest(rows) -> str:
    lines = []
    for row in sorted(rows, key=lambda item: item["chunk_id"]):
        text_hash = hashlib.sha256(row["text_index"].encode("utf-8")).hexdigest()
        lines.append(
            "\t".join(
                [
                    row["chunk_id"],
                    row["source_id"],
                    row["file"],
                    row["locator"],
                    text_hash,
                ]
            )
        )
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def _clean_env() -> dict:
    env = {k: v for k, v in os.environ.items() if k != "XINSHEN_CORPUS_DIR"}
    return env


def _run(script: Path, args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(script)] + args,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
        env=_clean_env(),
    )


def _build_fixture_index(tmp_path: Path) -> dict:
    fx = _make_fixture(tmp_path)
    result = RetrievalIndex.build(
        fx["cleaned"], fx["out"], fx["config"], manifest_path=fx["manifest"]
    )
    return {**fx, "result": result}


def _write_golden(path: Path, positives, negatives, threshold=0.90):
    doc = {
        "schema_version": "1.0",
        "name": "retrieval_golden_fixture",
        "version": "1.0.0",
        "description": "synthetic retrieval golden for unit tests",
        "source_seed": "evals/seed/retrieval_queries.json",
        "top_k": 5,
        "recall_threshold": threshold,
        "positive_cases": positives,
        "negative_cases": negatives,
    }
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# build / meta / index_digest
# ---------------------------------------------------------------------------


def test_build_returns_contract_and_index_digest_matches_independent_formula(tmp_path):
    fx = _make_fixture(tmp_path)
    result = RetrievalIndex.build(
        fx["cleaned"], fx["out"], fx["config"], manifest_path=fx["manifest"]
    )
    expected = _expected_digest(fx["rows"])
    assert result == {"chunks": 5, "sources": 3, "index_digest": expected}
    assert re.fullmatch(r"[0-9a-f]{64}", result["index_digest"])
    assert fx["out"].is_file()

    con = sqlite3.connect(str(fx["out"]))
    try:
        meta = dict(con.execute("SELECT key, value FROM meta").fetchall())
    finally:
        con.close()
    assert meta["schema_version"] == "1.0"
    assert meta["chunks"] == "5"
    assert meta["sources"] == "3"
    assert meta["index_digest"] == expected
    aliases = json.loads(meta["term_aliases"])
    assert isinstance(aliases, dict)
    assert "纳指" in aliases["NQ"]
    assert "SMT" in aliases["SSMT"]


def test_open_search_contract_fields_rank_order_and_determinism(tmp_path):
    fx = _build_fixture_index(tmp_path)
    chunk_map = {row["chunk_id"]: row for row in fx["rows"]}
    with RetrievalIndex.open(str(fx["out"]), config_path=str(fx["config"])) as idx:
        query = "DOL 流动性目标 合成检索文本"
        hits = idx.search(query, limit=5)
        assert hits, "synthetic query should hit"
        assert len(hits) <= 5
        assert idx.search(query, limit=5) == hits
        assert hits == idx.search(query, limit=50)[: len(hits)]
        assert idx.search(query, limit=2) == hits[:2]

        chunk_ids = [hit["chunk_id"] for hit in hits]
        assert len(set(chunk_ids)) == len(chunk_ids)
        previous = None
        for i, hit in enumerate(hits):
            assert set(hit) == {"rank", "chunk_id", "source_id", "file", "locator", "score"}
            assert hit["rank"] == i + 1
            assert isinstance(hit["score"], float) and hit["score"] >= 0
            if previous is not None:
                assert hit["score"] <= previous + 1e-9
            previous = hit["score"]
            row = chunk_map[hit["chunk_id"]]
            assert hit["source_id"] == row["source_id"]
            assert hit["file"] == row["file"]
            assert hit["locator"] == row["locator"]
        assert "FIX-A#c00001" in chunk_ids


def test_search_only_indexes_text_index_not_text_raw(tmp_path):
    fx = _build_fixture_index(tmp_path)
    with RetrievalIndex.open(str(fx["out"])) as idx:
        # The unique word only exists in text_raw and must never be searchable.
        assert idx.search("独有原始词", limit=5) == []
        hits = idx.search("合成检索文本甲", limit=5)
        assert hits[0]["chunk_id"] == "FIX-A#c00001"
        assert all(hit["chunk_id"].startswith("FIX-A#") for hit in hits)
        assert all("text" not in key and "text_raw" not in key for hit in hits for key in hit)


def test_alias_expansion_bidirectional_and_short_terms(tmp_path):
    fx = _build_fixture_index(tmp_path)
    with RetrievalIndex.open(str(fx["out"])) as idx:
        # Short alias key NQ -> 纳指 (the chunk only contains 纳指).
        nq_ids = [hit["chunk_id"] for hit in idx.search("NQ", limit=5)]
        assert "FIX-A#c00001" in nq_ids
        # Reverse direction: 纳指 -> NQ (the chunk only contains NQ).
        zh_ids = [hit["chunk_id"] for hit in idx.search("纳指", limit=5)]
        assert "FIX-B#c00001" in zh_ids
        # SSMT -> SMT short term.
        ssmt_ids = [hit["chunk_id"] for hit in idx.search("SSMT", limit=5)]
        assert "FIX-B#c00001" in ssmt_ids
        # DOL <-> Draw on Liquidity / 流动性目标.
        draw_ids = [hit["chunk_id"] for hit in idx.search("Draw on Liquidity", limit=5)]
        assert {"FIX-A#c00001", "FIX-A#c00002"} <= set(draw_ids)
        dol_ids = [hit["chunk_id"] for hit in idx.search("DOL", limit=5)]
        assert {"FIX-A#c00001", "FIX-A#c00002"} <= set(dol_ids)
        # OB -> 订单块 (2-char short term pair) hits FIX-C.
        ob_ids = [hit["chunk_id"] for hit in idx.search("OB", limit=5)]
        assert "FIX-C#c00001" in ob_ids


def test_empty_and_whitespace_query_and_nonpositive_limit_return_empty(tmp_path):
    fx = _build_fixture_index(tmp_path)
    with RetrievalIndex.open(str(fx["out"])) as idx:
        assert idx.search("", limit=5) == []
        assert idx.search("   \t\n ", limit=5) == []
        assert idx.search("NQ", limit=0) == []
        assert idx.search("NQ", limit=-3) == []
        assert idx.search(None, limit=5) == []


def test_open_with_config_path_overrides_index_aliases(tmp_path):
    fx = _build_fixture_index(tmp_path)
    alt_config = tmp_path / "alt.yaml"
    alt_config.write_text(
        "term_aliases:\n  QQQ:\n    - 纳指\n", encoding="utf-8"
    )
    with RetrievalIndex.open(str(fx["out"])) as idx:
        assert "FIX-A#c00001" in [h["chunk_id"] for h in idx.search("NQ", limit=5)]
    with RetrievalIndex.open(str(fx["out"]), config_path=str(alt_config)) as idx:
        # The override replaces the NQ group, so NQ no longer expands to 纳指.
        assert "FIX-A#c00001" not in [h["chunk_id"] for h in idx.search("NQ", limit=5)]
        assert "FIX-A#c00001" in [h["chunk_id"] for h in idx.search("QQQ", limit=5)]


def test_search_works_with_corpus_env_pointing_to_missing_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("XINSHEN_CORPUS_DIR", str(tmp_path / "no-such-corpus-root"))
    fx = _build_fixture_index(tmp_path)
    with RetrievalIndex.open(str(fx["out"])) as idx:
        hits = idx.search("DOL 流动性目标", limit=5)
    assert hits and hits[0]["chunk_id"] in {"FIX-A#c00001", "FIX-A#c00002"}


@pytest.mark.parametrize(
    "bad_row, label",
    [
        (_chunk("FIX-A#c00009", "FIX-NOPE", "syn-alpha.md", "x", "合成未知来源"), "unknown"),
        (_chunk("FIX-A#c00009", "FIX-MISS", "none.md", "x", "合成缺稿来源"), "missing"),
        (
            {k: v for k, v in _chunk("FIX-A#c00009", "FIX-A", "syn-alpha.md", "x", "合成").items() if k != "text_index"},
            "no_text_index",
        ),
        (_chunk("FIX-A#c00009", "FIX-A", "", "x", "合成空文件名字段"), "empty_file"),
        (_chunk("FIX-A#c00002", "FIX-A", "syn-alpha.md", "x", "合成重复编号"), "duplicate"),
        (_chunk("FIX-A#c00009", "FIX-A", "other.md", "x", "合成文件不匹配"), "file_mismatch"),
    ],
)
def test_build_rejects_invalid_chunks_without_leaving_index(tmp_path, bad_row, label):
    fx = _make_fixture(tmp_path)
    _write_jsonl(fx["cleaned"] / "chunks.jsonl", [_fixture_chunks()[0], bad_row])
    out_dir = tmp_path / "outdir"
    out_dir.mkdir()
    out = out_dir / "bad.sqlite"
    with pytest.raises((ValueError, FileNotFoundError)):
        RetrievalIndex.build(fx["cleaned"], out, fx["config"], manifest_path=fx["manifest"])
    assert not out.exists(), f"{label}: failed build must not leave an index"
    assert list(out_dir.iterdir()) == [], f"{label}: failed build must clean temp files"


def test_build_rejects_invalid_json_and_missing_chunks_file(tmp_path):
    fx = _make_fixture(tmp_path)
    (fx["cleaned"] / "chunks.jsonl").write_text("{not valid json}\n", encoding="utf-8")
    with pytest.raises(ValueError):
        RetrievalIndex.build(fx["cleaned"], fx["out"], fx["config"], manifest_path=fx["manifest"])
    assert not fx["out"].exists()

    missing_dir = tmp_path / "empty-dir"
    missing_dir.mkdir()
    with pytest.raises(FileNotFoundError):
        RetrievalIndex.build(missing_dir, fx["out"], fx["config"], manifest_path=fx["manifest"])


# ---------------------------------------------------------------------------
# scripts/build_index.py CLI
# ---------------------------------------------------------------------------


def test_build_index_cli_prints_summary_and_is_deterministic(tmp_path):
    fx = _make_fixture(tmp_path)
    help_proc = _run(BUILD_SCRIPT, ["--help"])
    help_text = help_proc.stdout + help_proc.stderr
    for flag in ("--cleaned", "--out", "--config", "--manifest"):
        assert flag in help_text

    outputs = []
    for tag in ("one", "two"):
        out = tmp_path / f"cli-{tag}.sqlite"
        proc = _run(
            BUILD_SCRIPT,
            [
                "--cleaned",
                str(fx["cleaned"]),
                "--out",
                str(out),
                "--config",
                str(fx["config"]),
                "--manifest",
                str(fx["manifest"]),
            ],
        )
        assert proc.returncode == 0, proc.stdout + proc.stderr
        summary = dict(
            line.split("=", 1)
            for line in proc.stdout.splitlines()
            if "=" in line and line.split("=", 1)[0] in {"chunks", "sources", "index_digest"}
        )
        outputs.append(summary)
    assert outputs[0]["chunks"] == "5"
    assert outputs[0]["sources"] == "3"
    assert outputs[0]["index_digest"] == _expected_digest(fx["rows"])
    assert outputs[0] == outputs[1]


@pytest.mark.parametrize(
    "bad_row, label",
    [
        (_chunk("FIX-A#c00009", "FIX-NOPE", "syn-alpha.md", "x", "合成未知来源"), "unknown_source"),
        (_chunk("FIX-A#c00009", "FIX-MISS", "none.md", "x", "合成缺稿来源"), "missing_source"),
        (
            {k: v for k, v in _chunk("FIX-A#c00009", "FIX-A", "syn-alpha.md", "x", "合成").items() if k != "text_index"},
            "missing_text_index",
        ),
        (_chunk("FIX-A#c00002", "FIX-A", "syn-alpha.md", "x", "合成重复编号"), "duplicate_chunk_id"),
    ],
)
def test_build_index_cli_rejects_invalid_chunks(tmp_path, bad_row, label):
    fx = _make_fixture(tmp_path)
    _write_jsonl(fx["cleaned"] / "chunks.jsonl", [_fixture_chunks()[0], bad_row])
    out = tmp_path / "outdir" / "bad.sqlite"
    proc = _run(
        BUILD_SCRIPT,
        [
            "--cleaned",
            str(fx["cleaned"]),
            "--out",
            str(out),
            "--config",
            str(fx["config"]),
            "--manifest",
            str(fx["manifest"]),
        ],
    )
    assert proc.returncode != 0, f"{label}: CLI must reject invalid chunks"
    assert "ERROR:" in proc.stderr
    assert not out.exists()


# ---------------------------------------------------------------------------
# evals/run_retrieval_eval.py CLI
# ---------------------------------------------------------------------------


def _eval_args(fx: dict, golden: Path, out: Path) -> list[str]:
    return [
        "--golden",
        str(golden),
        "--index",
        str(fx["out"]),
        "--cleaned",
        str(fx["cleaned"]),
        "--manifest",
        str(fx["manifest"]),
        "--config",
        str(fx["config"]),
        "--out",
        str(out),
    ]


def _fixture_golden(tmp_path: Path) -> Path:
    positives = [
        {
            "id": "RQ-F1",
            "query": "合成检索文本甲 纳指 盘前计划",
            "expected_source_ids": ["FIX-A"],
        },
        {
            "id": "RQ-F2",
            "query": "追踪止损 移动到结构点",
            "expected_source_ids": ["FIX-B"],
        },
    ]
    negatives = [
        {
            "id": "RN-01",
            "kind": "missing_source",
            "query": "合成缺稿来源的内容是什么",
            "forbidden_source_ids": ["FIX-MISS"],
        },
        {
            "id": "RN-02",
            "kind": "nonexistent_source",
            "query": "合成不存在的来源 ZZZ-99 说了什么",
            "forbidden_source_ids": ["FIX-NOPE"],
        },
        {
            "id": "RN-03",
            "kind": "cross_system",
            "query": "完全无关的话题：周末烹饪菜谱",
            "forbidden_source_ids": [],
        },
    ]
    return _write_golden(tmp_path / "golden.json", positives, negatives)


def test_eval_cli_output_contract_determinism_and_negative_checks(tmp_path):
    fx = _build_fixture_index(tmp_path)
    golden = _fixture_golden(tmp_path)

    runs = []
    for tag in ("r1", "r2"):
        out = tmp_path / f"{tag}.json"
        proc = _run(EVAL_SCRIPT, _eval_args(fx, golden, out))
        assert proc.returncode == 0, proc.stdout + proc.stderr
        runs.append(out)
    bytes_one = runs[0].read_bytes()
    bytes_two = runs[1].read_bytes()
    assert bytes_one == bytes_two, "evaluation output must be byte-identical across runs"

    doc = json.loads(bytes_one.decode("utf-8"))
    required_keys = {
        "schema_version",
        "baseline_id",
        "queries",
        "top_k",
        "hits",
        "recall_at_5",
        "threshold_recall_at_5",
        "threshold_met",
        "index",
        "source_resolution",
        "negatives",
        "results",
        "negative_results",
    }
    assert required_keys <= set(doc)
    assert doc["schema_version"] == "1.0"
    assert doc["baseline_id"] == "retrieval-v0"
    assert doc["queries"] == 2
    assert doc["top_k"] == 5
    assert doc["hits"] == 2
    assert doc["recall_at_5"] == 1.0
    assert doc["threshold_recall_at_5"] == 0.9
    assert doc["threshold_met"] is True
    assert doc["index"]["index_digest"] == _expected_digest(fx["rows"])
    assert doc["index"]["chunks"] == 5
    assert doc["index"]["sources"] == 3
    assert doc["source_resolution"]["unresolved"] == 0
    assert doc["source_resolution"]["missing_source_hits"] == 0
    assert doc["source_resolution"]["percent_resolved"] == 100.0
    assert doc["source_resolution"]["hits_checked"] > 0
    assert doc["negatives"] == {
        "queries": 3,
        "fabricated_source_count": 0,
        "forbidden_source_hit_cases": 0,
        "passed": True,
    }

    real_sources = {"FIX-A", "FIX-B", "FIX-C"}
    assert [r["id"] for r in doc["results"]] == ["RQ-F1", "RQ-F2"]
    for result in doc["results"]:
        assert result["hit"] is True
        assert len(result["top_hits"]) <= 5
        derived = []
        for i, top_hit in enumerate(result["top_hits"]):
            assert top_hit["rank"] == i + 1
            assert isinstance(top_hit["score"], (int, float)) and top_hit["score"] >= 0
            if top_hit["source_id"] not in derived:
                derived.append(top_hit["source_id"])
        assert result["top_source_ids"] == derived
        assert set(result["top_source_ids"]) <= real_sources

    assert [n["id"] for n in doc["negative_results"]] == ["RN-01", "RN-02", "RN-03"]
    assert [n["kind"] for n in doc["negative_results"]] == [
        "missing_source",
        "nonexistent_source",
        "cross_system",
    ]
    for negative in doc["negative_results"]:
        assert negative["fabricated_source_ids"] == []
        assert negative["forbidden_hit"] is False
        assert set(negative["top_source_ids"]) <= real_sources
        assert len(negative["top_source_ids"]) <= 5

    # Content redline: no corpus/query text keys and no >300 char strings.
    bad_keys = {"text", "text_raw", "text_index", "quote", "content", "query"}

    def walk(node):
        if isinstance(node, dict):
            for key, value in node.items():
                assert key not in bad_keys, f"forbidden output key {key}"
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)
        elif isinstance(node, str):
            assert len(node) <= 300

    walk(doc)


def test_eval_cli_threshold_not_met_exits_nonzero(tmp_path):
    fx = _build_fixture_index(tmp_path)
    golden = _write_golden(
        tmp_path / "golden-miss.json",
        [
            {
                "id": "RQ-M1",
                "query": "合成检索文本甲 纳指 盘前计划",
                "expected_source_ids": ["FIX-C"],
            },
            {
                "id": "RQ-M2",
                "query": "追踪止损 移动到结构点",
                "expected_source_ids": ["FIX-B"],
            },
        ],
        [],
    )
    out = tmp_path / "miss.json"
    proc = _run(EVAL_SCRIPT, _eval_args(fx, golden, out))
    assert proc.returncode == 1
    doc = json.loads(out.read_text(encoding="utf-8"))
    assert doc["hits"] == 1
    assert doc["recall_at_5"] == 0.5
    assert doc["threshold_met"] is False
    assert doc["results"][0]["id"] == "RQ-M1"
    assert doc["results"][0]["hit"] is False


@pytest.mark.parametrize(
    "mutate, label",
    [
        (lambda g: g["positive_cases"].append(dict(g["positive_cases"][0])), "duplicate_id"),
        (lambda g: g["positive_cases"][0].update({"query": "   "}), "empty_query"),
        (lambda g: g["positive_cases"][0].update({"expected_source_ids": []}), "empty_expected"),
        (lambda g: g["positive_cases"][0].update({"expected_source_ids": ["FIX-MISS"]}), "missing_expected"),
        (lambda g: g["positive_cases"][0].update({"expected_source_ids": ["FIX-NOPE"]}), "unknown_expected"),
        (lambda g: g["negative_cases"][0].update({"id": "NEG-01"}), "bad_negative_id"),
        (lambda g: g["negative_cases"][0].update({"kind": "not_a_kind"}), "bad_negative_kind"),
        (lambda g: g["negative_cases"][0].update({"query": ""}), "empty_negative_query"),
        (lambda g: g["negative_cases"][0].update({"forbidden_source_ids": "FIX-MISS"}), "bad_forbidden"),
    ],
)
def test_eval_cli_rejects_invalid_golden(tmp_path, mutate, label):
    fx = _build_fixture_index(tmp_path)
    golden_path = _fixture_golden(tmp_path)
    doc = json.loads(golden_path.read_text(encoding="utf-8"))
    mutate(doc)
    golden_path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
    out = tmp_path / "invalid-out.json"
    proc = _run(EVAL_SCRIPT, _eval_args(fx, golden_path, out))
    assert proc.returncode == 2, f"{label}: invalid golden must exit 2"
    assert "ERROR:" in proc.stderr


def test_eval_cli_rejects_search_limit_below_top_k(tmp_path):
    fx = _build_fixture_index(tmp_path)
    golden = _fixture_golden(tmp_path)
    proc = _run(EVAL_SCRIPT, _eval_args(fx, golden, tmp_path / "o.json") + ["--search-limit", "3"])
    assert proc.returncode == 2
    assert "ERROR:" in proc.stderr


def test_eval_cli_catches_fabricated_or_forbidden_sources(tmp_path):
    """负例回归：若索引被植入非 manifest 来源或禁止来源，评测必须判失败。"""
    fx = _build_fixture_index(tmp_path)
    # Directly tamper with a copy of the index to simulate a corrupted index
    # that returns a missing source and a forbidden source id.
    tampered = tmp_path / "tampered.sqlite"
    tampered.write_bytes(fx["out"].read_bytes())
    con = sqlite3.connect(str(tampered))
    try:
        con.execute(
            "UPDATE chunks_fts SET source_id = ? WHERE chunk_id = ?",
            ("FIX-MISS", "FIX-A#c00001"),
        )
        con.execute(
            "UPDATE chunks_fts SET source_id = ? WHERE chunk_id = ?",
            ("FIX-NOPE", "FIX-A#c00002"),
        )
        con.commit()
    finally:
        con.close()

    golden = _write_golden(
        tmp_path / "golden-neg.json",
        [
            {
                "id": "RQ-T1",
                "query": "合成检索文本甲 纳指 盘前计划",
                "expected_source_ids": ["FIX-B"],
            }
        ],
        [
            {
                "id": "RN-01",
                "kind": "nonexistent_source",
                "query": "DOL 流动性目标 合成检索文本",
                "forbidden_source_ids": ["FIX-NOPE"],
            }
        ],
        threshold=0.0,
    )
    out = tmp_path / "neg.json"
    proc = _run(
        EVAL_SCRIPT,
        [
            "--golden",
            str(golden),
            "--index",
            str(tampered),
            "--cleaned",
            str(fx["cleaned"]),
            "--manifest",
            str(fx["manifest"]),
            "--config",
            str(fx["config"]),
            "--out",
            str(out),
        ],
    )
    assert proc.returncode == 1, "forbidden/fabricated hits must fail the evaluation"
    doc = json.loads(out.read_text(encoding="utf-8"))
    assert doc["negatives"]["passed"] is False
    assert doc["negatives"]["fabricated_source_count"] > 0
    assert doc["negatives"]["forbidden_source_hit_cases"] >= 1
    assert doc["source_resolution"]["unresolved"] > 0
    assert doc["source_resolution"]["missing_source_hits"] > 0
    negative = doc["negative_results"][0]
    assert negative["forbidden_hit"] is True
    assert "FIX-NOPE" in negative["fabricated_source_ids"]
    assert "FIX-MISS" in negative["fabricated_source_ids"]
