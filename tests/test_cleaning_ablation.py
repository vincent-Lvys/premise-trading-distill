"""Retrieval smoke index and cleaning ablation tests (Iteration 2).

Everything here uses synthetic fixtures created in ``tmp_path``; the tests
never read the real corpus or a pre-built ``data/cleaned`` folder. All
sample texts, queries and source ids are fabricated placeholders.
"""

from __future__ import annotations

import json
import sqlite3
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from premise_distill.cleaning.retrieval_smoke import (  # noqa: E402
    SmokeIndex,
    build_match_query,
    expand_query,
    normalize_text,
)

SCRIPT = REPO_ROOT / "scripts" / "eval_cleaning_retrieval.py"

ALIASES = {
    "NQ": ["纳指", "纳斯达克100", "NQZ30"],
    "ES": ["标普500", "ESZ30"],
    "OB": ["订单块", "块状委托"],
    "Micro": ["微型", "微型合约"],
    "Macro Time": ["宏观时间"],
    "SSMT": ["SMT"],
    "SMT": ["SSMT"],
    "Kill Zone": ["KZ", "关键时段"],
}


def _make_index(rows, aliases=None):
    index = SmokeIndex(term_aliases=aliases if aliases is not None else ALIASES)
    for row_id, source_id, text in rows:
        index.add(row_id, source_id, text)
    index.build()
    return index


def test_normalize_text_fullwidth_whitespace_and_zero_width():
    raw = "  ＮＱ　样张\u200b甲类 \n\t 乙项  "
    assert normalize_text(raw) == "NQ 样张甲类 乙项"
    assert normalize_text("") == ""
    assert normalize_text(None) == ""


def test_expand_query_aliases_both_directions():
    nq_first = expand_query("NQ 样张甲", ALIASES)
    assert nq_first[0] == "NQ 样张甲"
    assert "纳指" in nq_first and "纳斯达克100" in nq_first

    # alias value in the query pulls in the key and its sibling aliases
    reverse = expand_query("纳指样例乙", ALIASES)
    assert "NQ" in reverse and "纳斯达克100" in reverse

    # short terms ES / OB expand through aliases as well
    es_expanded = expand_query("ES 和 NQ 样例", ALIASES)
    assert "标普500" in es_expanded
    ob_expanded = expand_query("OB 样例丙", ALIASES)
    assert "订单块" in ob_expanded

    # Micro / Macro Time / SSMT / SMT / Kill Zone aliases
    micro = expand_query("Micro 样例丁", ALIASES)
    assert "微型合约" in micro
    macro = expand_query("Macro Time 样例戊", ALIASES)
    assert "宏观时间" in macro
    ssmt = expand_query("SSMT 样例己", ALIASES)
    assert "SMT" in ssmt
    smt = expand_query("SMT 样例庚", ALIASES)
    assert "SSMT" in smt
    kz_expanded = expand_query("Kill Zone 样例辛", ALIASES)
    assert "KZ" in kz_expanded

    # case-insensitive ASCII matching
    lower = expand_query("nq 样例壬 es", ALIASES)
    assert "纳指" in lower and "标普500" in lower
    assert expand_query("", ALIASES) == []


def test_build_match_query_uses_quoted_trigram_phrases():
    expr = build_match_query("合成样例关键词甲 DOL", ALIASES)
    assert '"' in expr
    assert " OR " in expr
    assert "DOL" in expr
    assert "合成样" in expr or "关键词" in expr

    # NQ is a 1-2 char term: it expands into >= 3 char aliases
    nq_expr = build_match_query("NQ", ALIASES)
    assert "纳指" in nq_expr or "纳斯达克100" in nq_expr

    # The expression built by build_match_query must be valid FTS5 syntax.
    conn = sqlite3.connect(":memory:")
    conn.execute(
        "CREATE VIRTUAL TABLE t USING fts5(x, tokenize='trigram')"
    )
    conn.execute("INSERT INTO t VALUES (?)", ("合成样例关键词甲 DOL 说明文本",))
    rows = conn.execute(
        "SELECT rowid FROM t WHERE t MATCH ?", (expr,)
    ).fetchall()
    assert rows, "trigram MATCH expression did not match the indexed row"


def test_trigram_chinese_search_hits_relevant_rows():
    index = _make_index(
        [
            ("u1", "SRC-A", "合成样例甲 青焰仓库 编号丙丁"),
            ("u2", "SRC-B", "合成样例乙 NQ 样例戊 ES"),
            ("u3", "SRC-C", "合成样例丙 止损 样例己"),
        ]
    )
    hits = index.search("青焰仓库")
    assert hits and hits[0]["row_id"] == "u1"
    assert all(row["source_id"] == "SRC-A" for row in hits)

    assert index.search("样例己")[0]["row_id"] == "u3"
    assert index.search("样例戊")[0]["row_id"] == "u2"


def test_short_terms_nq_es_ob_like_fallback():
    index = _make_index(
        [
            ("u1", "SRC-A", "NQ 纳指 样张甲"),
            ("u2", "SRC-B", "ES 样张乙 NQ SMT"),
            ("u3", "SRC-C", "OB 订单块 样张丙"),
            ("u4", "SRC-D", "IFVG 样张丁"),
        ]
    )
    nq_hits = index.search("NQ")
    assert {row["row_id"] for row in nq_hits} == {"u1", "u2"}
    es_hits = index.search("ES")
    assert es_hits and es_hits[0]["row_id"] == "u2"
    ob_hits = index.search("OB")
    assert ob_hits and ob_hits[0]["row_id"] == "u3"
    assert index.search("NQ", limit=1) == nq_hits[:1]


def test_alias_expansion_matches_cross_language_documents():
    index = _make_index(
        [
            ("u1", "SRC-A", "主做 NQ 样张甲"),
            ("u2", "SRC-B", "纳斯达克100 样张乙"),
            ("u3", "SRC-C", "止损 样张丙"),
        ]
    )
    # query uses the alias value "纳指" while the row contains "NQ"
    via_alias = index.search("纳指")
    assert "u1" in {row["row_id"] for row in via_alias}
    # query uses "NQ" while the row contains the alias "纳斯达克100"
    via_key = index.search("NQ")
    assert {"u1", "u2"} <= {row["row_id"] for row in via_key}


def test_smoke_index_is_deterministic_across_builds():
    rows = [
        ("u1", "SRC-A", "合成样例甲 青焰仓库 样张戊"),
        ("u2", "SRC-B", "合成样例乙 NQ 样张己 ES"),
        ("u3", "SRC-C", "合成样例丙 止损 样张庚"),
    ]
    first = _make_index(rows)
    second = _make_index(rows)
    for query in ["青焰仓库", "NQ 样张己", "止损", "ES"]:
        assert first.search(query) == second.search(query)


def test_rerank_prefers_more_matched_query_terms():
    index = _make_index(
        [
            ("u1", "SRC-A", "甲乙丙 丁"),
            ("u2", "SRC-B", "合成样例：青焰仓库编号丙丁才是关键"),
            ("u3", "SRC-C", "NQ 样例戊 ES"),
        ]
    )
    hits = index.search("青焰仓库编号丙丁是什么")
    assert hits and hits[0]["source_id"] == "SRC-B"


def test_short_token_a_plus_and_bigram_partial_match():
    index = _make_index(
        [
            ("u1", "SRC-A", "A+ 样张特征：梧桐码头清单甲"),
            ("u2", "SRC-B", "样张说明丙 怎么使用工具"),
            ("u3", "SRC-C", "丙丁也标注了 A+ 记号的样例"),
        ]
    )
    hits = index.search("A+ 样张特征")
    top_ids = [row["row_id"] for row in hits]
    assert top_ids and top_ids[0] == "u1", top_ids
    assert "u2" not in top_ids


def test_smoke_index_db_path_and_rebuild(tmp_path):
    db_file = tmp_path / "smoke.sqlite"
    index = SmokeIndex(term_aliases=ALIASES, db_path=str(db_file))
    index.add("u1", "SRC-A", "青焰仓库 样张甲")
    index.add("u2", "SRC-B", "NQ 样张乙 ES")
    index.build()
    assert db_file.is_file()
    assert index.search("青焰仓库")[0]["row_id"] == "u1"

    # rebuilding to the same path must drop stale rows
    rebuilt = SmokeIndex(term_aliases=ALIASES, db_path=str(db_file))
    rebuilt.add("u9", "SRC-C", "止损 样张己")
    rebuilt.build()
    assert rebuilt.search("青焰仓库") == []
    assert rebuilt.search("止损")[0]["row_id"] == "u9"


def test_smoke_index_rejects_add_after_build():
    index = SmokeIndex(term_aliases=ALIASES)
    index.add("u1", "SRC-A", "样张甲")
    index.build()
    try:
        index.add("u2", "SRC-A", "样张乙")
    except RuntimeError:
        return
    raise AssertionError("add() after build() should raise RuntimeError")


def _write_eval_fixture(base: Path) -> dict:
    cleaned = base / "cleaned"
    cleaned.mkdir()
    segments = [
        {"unit_id": "u1", "source_id": "SRC-A", "text_raw": "合成样例甲 青焰仓库 编号丙丁"},
        {"unit_id": "u2", "source_id": "SRC-B", "text_raw": "合成样例乙 NQ 样例戊 ES"},
        {"unit_id": "u3", "source_id": "SRC-C", "text_raw": "合成样例丙 止损 样张己"},
        {"unit_id": "u4", "source_id": "SRC-D", "text_raw": "IFVG 样张庚"},
    ]
    chunks = [
        {"chunk_id": "c1", "source_id": "SRC-A", "text_index": "【样张甲】合成样例甲 青焰仓库 编号丙丁"},
        {"chunk_id": "c2", "source_id": "SRC-B", "text_index": "【样张乙】NQ 样例戊 ES"},
        {"chunk_id": "c3", "source_id": "SRC-C", "text_index": "【样张丙】止损 样张己"},
    ]
    (cleaned / "segments.jsonl").write_text(
        "\n".join(json.dumps(row, ensure_ascii=False) for row in segments) + "\n",
        encoding="utf-8",
    )
    (cleaned / "chunks.jsonl").write_text(
        "\n".join(json.dumps(row, ensure_ascii=False) for row in chunks) + "\n",
        encoding="utf-8",
    )
    queries = {
        "name": "retrieval_queries",
        "version": "1.0.0",
        "cases": [
            {"id": "Q1", "query": "青焰仓库 编号丙丁", "expected_source_ids": ["SRC-A"]},
            {"id": "Q2", "query": "NQ 样例戊", "expected_source_ids": ["SRC-B"]},
            {"id": "Q3", "query": "止损 样张己", "expected_source_ids": ["SRC-C"]},
            {"id": "Q4", "query": "无题虚构样例", "expected_source_ids": ["SRC-A"]},
        ],
    }
    queries_path = base / "queries.json"
    queries_path.write_text(json.dumps(queries, ensure_ascii=False), encoding="utf-8")
    config_path = base / "cleaning.yaml"
    config_path.write_text(
        "term_aliases:\n"
        "  NQ:\n"
        "    - 纳指\n"
        "    - 纳斯达克100\n"
        "  ES:\n"
        "    - 标普500\n",
        encoding="utf-8",
    )
    return {
        "cleaned": cleaned,
        "queries": queries_path,
        "config": config_path,
    }


def test_eval_script_end_to_end_is_deterministic(tmp_path):
    fixture = _write_eval_fixture(tmp_path)
    out_a = tmp_path / "out-a.json"
    out_b = tmp_path / "out-b.json"
    for out_path in (out_a, out_b):
        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--queries",
                str(fixture["queries"]),
                "--raw",
                "--cleaned",
                "--cleaned-dir",
                str(fixture["cleaned"]),
                "--config",
                str(fixture["config"]),
                "--out",
                str(out_path),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        assert proc.returncode == 0, proc.stdout + proc.stderr
    assert out_a.read_bytes() == out_b.read_bytes()

    doc = json.loads(out_a.read_text(encoding="utf-8"))
    retrieval = doc["retrieval"]
    assert retrieval["queries"] == 4
    assert len(retrieval["results"]) == 4
    assert retrieval["raw_recall_at_5"] == 3 / 4
    assert retrieval["cleaned_recall_at_5"] == 3 / 4
    for row in retrieval["results"]:
        assert len(row["raw_top_source_ids"]) <= 5
        assert len(row["cleaned_top_source_ids"]) <= 5
        assert isinstance(row["raw_hit"], bool)
        assert isinstance(row["cleaned_hit"], bool)
    by_id = {row["id"]: row for row in retrieval["results"]}
    assert by_id["Q1"]["raw_hit"] and by_id["Q1"]["cleaned_hit"]
    assert "SRC-A" in by_id["Q1"]["cleaned_top_source_ids"]
    assert not by_id["Q4"]["raw_hit"] and not by_id["Q4"]["cleaned_hit"]

    forbidden = {"text", "text_raw", "text_index", "quote", "content"}

    def walk(node):
        if isinstance(node, dict):
            for key, value in node.items():
                assert key not in forbidden, key
                walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)
        elif isinstance(node, str):
            assert len(node) <= 300

    walk(doc)


def test_eval_script_rejects_missing_inputs(tmp_path):
    fixture = _write_eval_fixture(tmp_path)
    (fixture["cleaned"] / "chunks.jsonl").unlink()
    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--queries",
            str(fixture["queries"]),
            "--raw",
            "--cleaned",
            "--cleaned-dir",
            str(fixture["cleaned"]),
            "--config",
            str(fixture["config"]),
            "--out",
            str(tmp_path / "out.json"),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert proc.returncode != 0
