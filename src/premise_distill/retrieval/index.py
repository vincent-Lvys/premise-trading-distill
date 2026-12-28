"""Persistent local FTS5 retrieval index (Iteration 4).

Contract: ``docs/requirements/REQ-20261229-04-retrieval-citations.md`` §4.1.

- ``build`` reads only ``<cleaned_dir>/chunks.jsonl`` (the ``text_index``
  field is indexed; ``text_raw`` is never read), validates every chunk against
  the source manifest, and writes a deterministic SQLite index atomically
  (a failed build never leaves an invalid index behind).
- ``index_digest`` uses the frozen formula over ``chunk_id``, ``source_id``,
  ``file``, ``locator`` and ``sha256(text_index)``.
- ``search`` is FTS5 ``trigram`` candidates + bidirectional ``term_aliases``
  expansion + short-term (``< 3`` characters) LIKE fallback, reranked by
  IDF-weighted phrase / CJK-bigram / short-token overlap.  A per-source rank
  discount (``score / (1 + 0.5 * k)`` for the k-th best chunk of one source)
  adds source diversity without hard-coding any query or source.
- Deterministic: no timestamps, no randomness; ties break on ``chunk_id``.

The module uses only the Python standard library, PyYAML and
``premise_distill.cleaning.retrieval_smoke`` helpers.
"""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import tempfile
from pathlib import Path, PurePosixPath

from premise_distill.cleaning.retrieval_smoke import normalize_text
from premise_distill.retrieval.features import (
    MIN_TRIGRAM,
    escape_like,
    extract_bigrams,
    extract_tokens,
    idf,
    query_features,
    quote_phrase,
    token_pattern,
)

__all__ = ["RetrievalIndex", "SCHEMA_VERSION"]

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_MANIFEST = REPO_ROOT / "knowledge" / "source_manifest.json"
SCHEMA_VERSION = "1.0"

_REQUIRED_FIELDS = ("chunk_id", "source_id", "file", "locator", "text_index")
_BIGRAM_WEIGHT = 1.0
_TOKEN_WEIGHT = 2.0
_IDF_POWER = 1.5
_SOURCE_DISCOUNT = 0.5
_CANDIDATE_ROWS = 50000
_LIKE_ROWS = 5000
_MAX_LIKE_TERMS = 8
_FETCH_BATCH = 500


def _resolve_path(value) -> Path:
    """Resolve ``value``: absolute as-is, else CWD-relative if present, else repo-relative."""
    path = Path(value)
    if path.is_absolute():
        return path
    if path.exists():
        return path
    return REPO_ROOT / path


def _load_term_aliases(config_path) -> dict:
    path = _resolve_path(config_path)
    if not path.is_file():
        raise FileNotFoundError(f"config not found: {path}")
    try:
        import yaml
    except ImportError as exc:  # pragma: no cover - environment dependent
        raise RuntimeError("PyYAML is required to read term_aliases") from exc
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ValueError(f"config is not valid YAML: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"config is not a YAML mapping: {path}")
    aliases = data.get("term_aliases")
    if aliases is None:
        return {}
    if not isinstance(aliases, dict):
        raise ValueError("config term_aliases must be a mapping")
    return aliases


def _load_manifest(manifest_path) -> tuple[dict[str, str], set[str]]:
    """Return ``({source_id: path}, missing_source_ids)`` from the manifest."""
    path = _resolve_path(manifest_path if manifest_path is not None else DEFAULT_MANIFEST)
    if not path.is_file():
        raise FileNotFoundError(f"manifest not found: {path}")
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"manifest is not valid JSON: {exc}") from exc
    if not isinstance(doc, dict):
        raise ValueError("manifest must be a JSON object")
    raw_sources = doc.get("sources")
    if not isinstance(raw_sources, list):
        raise ValueError("manifest.sources must be a list")
    source_paths: dict[str, str] = {}
    for entry in raw_sources:
        if not isinstance(entry, dict):
            raise ValueError("manifest source entry must be an object")
        source_id = entry.get("source_id")
        rel_path = entry.get("path")
        if not isinstance(source_id, str) or not source_id.strip():
            raise ValueError("manifest source missing source_id")
        if not isinstance(rel_path, str) or not rel_path.strip():
            raise ValueError(f"manifest source {source_id} missing path")
        if source_id in source_paths:
            raise ValueError(f"duplicate manifest source_id {source_id}")
        source_paths[source_id] = rel_path
    missing: set[str] = set()
    raw_missing = doc.get("missing")
    if isinstance(raw_missing, list):
        for entry in raw_missing:
            if isinstance(entry, dict) and isinstance(entry.get("source_id"), str):
                missing.add(entry["source_id"])
            elif isinstance(entry, str) and entry.strip():
                missing.add(entry)
    return source_paths, missing


def _basename(rel_path: str) -> str:
    return PurePosixPath(str(rel_path).replace("\\", "/")).name


def _read_chunks(chunks_path: Path, source_paths: dict[str, str], missing: set[str]) -> list[dict]:
    """Read and validate ``chunks.jsonl``; raise ValueError on any violation."""
    rows: list[dict] = []
    seen_ids: set[str] = set()
    with chunks_path.open(encoding="utf-8") as handle:
        for line_no, raw in enumerate(handle, start=1):
            line = raw.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"chunks.jsonl line {line_no}: invalid JSON ({exc})") from exc
            if not isinstance(row, dict):
                raise ValueError(f"chunks.jsonl line {line_no}: expected a JSON object")
            for field in _REQUIRED_FIELDS:
                value = row.get(field)
                if not isinstance(value, str) or not value.strip():
                    raise ValueError(
                        f"chunks.jsonl line {line_no}: {field} must be a non-empty string"
                    )
            chunk_id = row["chunk_id"]
            source_id = row["source_id"]
            file_name = row["file"]
            if chunk_id in seen_ids:
                raise ValueError(f"chunks.jsonl line {line_no}: duplicate chunk_id {chunk_id}")
            if source_id not in source_paths:
                raise ValueError(
                    f"chunks.jsonl line {line_no}: unknown source_id {source_id} (chunk {chunk_id})"
                )
            if source_id in missing:
                raise ValueError(
                    f"chunks.jsonl line {line_no}: source_id {source_id} is in manifest missing "
                    f"(chunk {chunk_id})"
                )
            expected_file = _basename(source_paths[source_id])
            if file_name != expected_file:
                raise ValueError(
                    f"chunks.jsonl line {line_no}: chunk {chunk_id} file {file_name!r} "
                    f"does not match manifest basename {expected_file!r} for {source_id}"
                )
            seen_ids.add(chunk_id)
            rows.append(
                {
                    "chunk_id": chunk_id,
                    "source_id": source_id,
                    "file": file_name,
                    "locator": row["locator"],
                    "text_index": row["text_index"],
                }
            )
    return rows


def compute_index_digest(rows: list[dict]) -> str:
    """Compute the frozen ``index_digest`` over chunk rows (sorted by chunk_id)."""
    lines: list[str] = []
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


def _write_index(out_path: Path, rows: list[dict], aliases: dict, digest: str) -> None:
    """Write the SQLite index to a temp file and atomically replace ``out_path``."""
    parent = out_path.parent
    if str(parent) not in ("", "."):
        parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".retrieval-index-", suffix=".tmp", dir=str(parent))
    os.close(fd)
    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(tmp_name)
        cur = conn.cursor()
        cur.execute("CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT)")
        cur.execute(
            "CREATE VIRTUAL TABLE chunks_fts USING fts5("
            "chunk_id UNINDEXED, source_id UNINDEXED, file UNINDEXED, locator UNINDEXED, "
            "text_index, tokenize='trigram')"
        )
        cur.execute(
            "CREATE TABLE term_stats ("
            "kind TEXT NOT NULL, term TEXT NOT NULL, df INTEGER NOT NULL, "
            "PRIMARY KEY (kind, term)) WITHOUT ROWID"
        )
        bigram_df: dict[str, int] = {}
        token_df: dict[str, int] = {}
        ordered = sorted(rows, key=lambda item: item["chunk_id"])
        for seq, row in enumerate(ordered, start=1):
            text = normalize_text(row["text_index"])
            cur.execute(
                "INSERT INTO chunks_fts(rowid, chunk_id, source_id, file, locator, text_index) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    seq,
                    row["chunk_id"],
                    row["source_id"],
                    row["file"],
                    row["locator"],
                    text,
                ),
            )
            lowered = text.lower()
            for bigram in set(extract_bigrams(lowered)):
                bigram_df[bigram] = bigram_df.get(bigram, 0) + 1
            for token in set(extract_tokens(lowered)):
                token_df[token] = token_df.get(token, 0) + 1
        cur.executemany(
            "INSERT INTO term_stats(kind, term, df) VALUES (?, ?, ?)",
            [("bigram", term, df) for term, df in sorted(bigram_df.items())],
        )
        cur.executemany(
            "INSERT INTO term_stats(kind, term, df) VALUES (?, ?, ?)",
            [("token", term, df) for term, df in sorted(token_df.items())],
        )
        meta = {
            "schema_version": SCHEMA_VERSION,
            "chunks": str(len(rows)),
            "sources": str(len({row["source_id"] for row in rows})),
            "index_digest": digest,
            "term_aliases": json.dumps(aliases, ensure_ascii=False, sort_keys=True),
        }
        cur.executemany(
            "INSERT INTO meta(key, value) VALUES (?, ?)", sorted(meta.items())
        )
        conn.commit()
        conn.close()
        conn = None
        os.replace(tmp_name, out_path)
    except BaseException:
        if conn is not None:
            try:
                conn.close()
            except Exception:  # pragma: no cover - best effort cleanup
                pass
        try:
            os.unlink(tmp_name)
        except OSError:  # pragma: no cover - best effort cleanup
            pass
        raise


def _to_int(value) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


class RetrievalIndex:
    """Local FTS5 trigram index over ``data/cleaned/chunks.jsonl`` ``text_index``."""

    def __init__(self, conn: sqlite3.Connection, path: Path, meta: dict, term_aliases: dict):
        self._conn: sqlite3.Connection | None = conn
        self.index_path = str(path)
        self.meta: dict[str, str] = dict(meta)
        self.term_aliases: dict = dict(term_aliases) if isinstance(term_aliases, dict) else {}
        self.index_digest: str = str(self.meta.get("index_digest", ""))
        self.chunk_count: int = _to_int(self.meta.get("chunks"))
        self.source_count: int = _to_int(self.meta.get("sources"))
        self._df_cache: dict[tuple[str, str], int] = {}

    # -- construction -----------------------------------------------------
    @classmethod
    def build(cls, cleaned_dir, out_path, config_path, manifest_path=None) -> dict:
        """Build the SQLite index from ``<cleaned_dir>/chunks.jsonl``.

        Returns ``{"chunks": int, "sources": int, "index_digest": str}``.
        Raises ``FileNotFoundError`` / ``ValueError`` on missing files or any
        contract violation; a failed build leaves no index at ``out_path``.
        """
        cleaned = _resolve_path(cleaned_dir)
        chunks_path = cleaned / "chunks.jsonl"
        if not chunks_path.is_file():
            raise FileNotFoundError(f"chunks.jsonl not found: {chunks_path}")
        aliases = _load_term_aliases(config_path)
        source_paths, missing = _load_manifest(manifest_path)
        rows = _read_chunks(chunks_path, source_paths, missing)
        digest = compute_index_digest(rows)
        out = Path(out_path)
        _write_index(out, rows, aliases, digest)
        return {
            "chunks": len(rows),
            "sources": len({row["source_id"] for row in rows}),
            "index_digest": digest,
        }

    @classmethod
    def open(cls, index_path, config_path=None) -> "RetrievalIndex":
        """Open an existing index; ``config_path`` overrides ``meta.term_aliases``."""
        path = Path(index_path)
        if not path.is_file():
            raise FileNotFoundError(f"index not found: {path}")
        uri = path.resolve().as_uri() + "?mode=ro"
        conn: sqlite3.Connection | None = None
        try:
            conn = sqlite3.connect(uri, uri=True)
            meta_rows = conn.execute("SELECT key, value FROM meta").fetchall()
        except sqlite3.Error as exc:
            if conn is not None:
                conn.close()
            raise ValueError(f"cannot open retrieval index: {exc}") from exc
        meta = {str(key): str(value) for key, value in meta_rows}
        if meta.get("schema_version") != SCHEMA_VERSION:
            conn.close()
            raise ValueError(
                f"unsupported index schema_version: {meta.get('schema_version')!r}"
            )
        try:
            if config_path is not None and str(config_path).strip():
                aliases = _load_term_aliases(config_path)
            else:
                raw = meta.get("term_aliases", "{}")
                aliases = json.loads(raw)
                if not isinstance(aliases, dict):
                    raise ValueError("index meta.term_aliases must be a JSON object")
        except BaseException:
            conn.close()
            raise
        return cls(conn=conn, path=path, meta=meta, term_aliases=aliases)

    # -- helpers ----------------------------------------------------------
    def _require_conn(self) -> sqlite3.Connection:
        if self._conn is None:
            raise RuntimeError("RetrievalIndex is closed")
        return self._conn

    def _count_phrase(self, phrase: str) -> int:
        """Document frequency of an exact phrase via the trigram index."""
        conn = self._require_conn()
        try:
            row = conn.execute(
                "SELECT COUNT(*) FROM chunks_fts WHERE chunks_fts MATCH ?",
                (quote_phrase(phrase),),
            ).fetchone()
        except sqlite3.OperationalError:
            return 0
        return int(row[0]) if row else 0

    def _term_df(self, kind: str, term: str) -> int:
        key = (kind, term)
        cached = self._df_cache.get(key)
        if cached is not None:
            return cached
        conn = self._require_conn()
        row = conn.execute(
            "SELECT df FROM term_stats WHERE kind = ? AND term = ?", (kind, term)
        ).fetchone()
        df = int(row[0]) if row else 0
        self._df_cache[key] = df
        return df

    def _fetch_rows(self, rowids) -> dict[int, tuple[str, str, str, str, str]]:
        conn = self._require_conn()
        out: dict[int, tuple[str, str, str, str, str]] = {}
        ordered = sorted(set(int(seq) for seq in rowids))
        for start in range(0, len(ordered), _FETCH_BATCH):
            batch = ordered[start : start + _FETCH_BATCH]
            placeholders = ",".join("?" * len(batch))
            cur = conn.execute(
                "SELECT rowid, chunk_id, source_id, file, locator, text_index "
                f"FROM chunks_fts WHERE rowid IN ({placeholders})",
                batch,
            )
            for rowid, chunk_id, source_id, file_name, locator, text in cur.fetchall():
                out[int(rowid)] = (
                    str(chunk_id),
                    str(source_id),
                    str(file_name),
                    str(locator),
                    str(text),
                )
        return out

    # -- search -----------------------------------------------------------
    def search(self, query, limit: int = 5) -> list[dict]:
        """Return up to ``limit`` hits ordered by score desc, then ``chunk_id`` asc."""
        try:
            limit = int(limit)
        except (TypeError, ValueError):
            return []
        if limit <= 0:
            return []
        if query is None:
            return []
        if not isinstance(query, str):
            query = str(query)
        normalized = normalize_text(query)
        if not normalized:
            return []
        conn = self._require_conn()
        n_docs = self.chunk_count
        if n_docs <= 0:
            return []

        phrases, like_terms, bigrams, short_tokens = query_features(
            normalized, self.term_aliases
        )

        # --- feature weights from document frequencies -------------------
        phrase_weights: list[tuple[str, float]] = []
        match_terms: list[str] = []
        for phrase in phrases:
            df = self._count_phrase(phrase)
            if df > 0:
                match_terms.append(phrase)
                phrase_weights.append((phrase.lower(), idf(n_docs, df) ** _IDF_POWER))
        bigram_weights: list[tuple[str, float]] = []
        for bigram in bigrams:
            df = self._term_df("bigram", bigram)
            if df > 0:
                bigram_weights.append(
                    (bigram, _BIGRAM_WEIGHT * (idf(n_docs, df) ** _IDF_POWER))
                )
        token_weights: list[tuple[object, float]] = []
        for token in short_tokens:
            df = self._term_df("token", token)
            if df <= 0 and len(token) >= MIN_TRIGRAM:
                df = self._count_phrase(token)
            if df > 0:
                token_weights.append(
                    (token_pattern(token), _TOKEN_WEIGHT * (idf(n_docs, df) ** _IDF_POWER))
                )

        # --- candidates: FTS5 trigram MATCH + LIKE for short terms --------
        candidates: set[int] = set()
        if match_terms:
            match_expr = " OR ".join(quote_phrase(phrase) for phrase in match_terms)
            try:
                cur = conn.execute(
                    "SELECT rowid FROM chunks_fts WHERE chunks_fts MATCH ? "
                    "ORDER BY bm25(chunks_fts), rowid LIMIT ?",
                    (match_expr, _CANDIDATE_ROWS),
                )
                for (seq,) in cur.fetchall():
                    candidates.add(int(seq))
            except sqlite3.OperationalError:
                pass
        for term in like_terms[:_MAX_LIKE_TERMS]:
            pattern = "%" + escape_like(term) + "%"
            try:
                cur = conn.execute(
                    "SELECT rowid FROM chunks_fts WHERE text_index LIKE ? ESCAPE '\\' LIMIT ?",
                    (pattern, _LIKE_ROWS),
                )
                for (seq,) in cur.fetchall():
                    candidates.add(int(seq))
            except sqlite3.Error:
                pass

        if not candidates:
            return []

        # --- IDF-weighted rerank ------------------------------------------
        rows = self._fetch_rows(candidates)
        scored: list[tuple[str, str, str, str, float]] = []
        for _seq, (chunk_id, source_id, file_name, locator, text) in rows.items():
            lowered = text.lower()
            score = 0.0
            for phrase, weight in phrase_weights:
                if phrase in lowered:
                    score += weight
            for bigram, weight in bigram_weights:
                if bigram in lowered:
                    score += weight
            for pattern, weight in token_weights:
                if pattern.search(lowered):
                    score += weight
            scored.append((source_id, chunk_id, file_name, locator, score))

        # --- per-source rank discount (source diversity) ------------------
        by_source: dict[str, list[tuple[str, str, str, str, float]]] = {}
        for item in scored:
            by_source.setdefault(item[0], []).append(item)
        adjusted: list[tuple[float, str, str, str, str]] = []
        for source_items in by_source.values():
            source_items.sort(key=lambda item: (-item[4], item[1]))
            for rank_in_source, (source_id, chunk_id, file_name, locator, score) in enumerate(
                source_items
            ):
                final_score = score / (1.0 + _SOURCE_DISCOUNT * rank_in_source)
                adjusted.append((final_score, chunk_id, source_id, file_name, locator))
        adjusted.sort(key=lambda item: (-item[0], item[1]))

        hits: list[dict] = []
        for idx, (score, chunk_id, source_id, file_name, locator) in enumerate(
            adjusted[:limit], start=1
        ):
            hits.append(
                {
                    "rank": idx,
                    "chunk_id": chunk_id,
                    "source_id": source_id,
                    "file": file_name,
                    "locator": locator,
                    "score": float(score),
                }
            )
        return hits

    # -- lifecycle --------------------------------------------------------
    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None

    def __enter__(self) -> "RetrievalIndex":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def __del__(self):  # pragma: no cover - garbage-collection safety net
        try:
            self.close()
        except Exception:
            pass
