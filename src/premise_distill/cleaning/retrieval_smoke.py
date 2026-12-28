"""Minimal FTS5 trigram retrieval helpers for the Iteration 2 ablation.

This module is the frozen interface shared by ``scripts/eval_cleaning_retrieval.py``
and the tokenizer tests. It uses the Python standard library only and never
touches the network or the corpus.

Public API
----------
- ``normalize_text(text) -> str``: whitespace / full-width normalization used
  for retrieval (never for canonical quotes).
- ``expand_query(query, term_aliases) -> list[str]``: returns the normalized
  query plus alias-expanded terms (both directions: key -> aliases and
  alias -> key + sibling aliases).
- ``build_match_query(query, term_aliases) -> str``: builds a valid FTS5 MATCH
  expression using quoted phrases that the ``trigram`` tokenizer can match
  (>= 3 character terms). Short terms (1-2 chars such as NQ/ES/OB) are
  expanded through ``term_aliases`` when possible and handled by LIKE fallback
  inside :class:`SmokeIndex`.
- ``SmokeIndex(term_aliases=None, db_path=None)``: ``add()`` / ``build()`` /
  ``search(query, limit=5)``. Candidates come from the FTS5 ``trigram``
  ``MATCH`` expression (falling back to LIKE for 1-2 char terms such as
  NQ/ES/OB) and are re-ranked with IDF-weighted trigram, CJK-bigram and short
  ASCII-term overlap (deterministic tie break by insertion order).
"""

from __future__ import annotations

import math
import re
import sqlite3
import unicodedata
from pathlib import Path

__all__ = [
    "normalize_text",
    "expand_query",
    "build_match_query",
    "SmokeIndex",
]

_ZW_RE = re.compile(r"[\u200b\u200c\u200d\ufeff]")
_WS_RE = re.compile(r"\s+")
# ASCII-ish words: letters/digits plus a few technical characters (4H/1H, A+, OI).
_ASCII_WORD_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._+/\-]*")
_CJK_CLASS = "\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff"
_CJK_RUN_RE = re.compile(f"[{_CJK_CLASS}]+")
_ASCII_ONLY_RE = re.compile(r"^[a-z0-9._+/\-]+$")
_MIN_TRIGRAM = 3
_MAX_PHRASES = 96
_MAX_LIKE_TERMS = 8
_CANDIDATE_ROWS = 50000
_LIKE_ROWS = 5000
_BIGRAM_WEIGHT = 1.0
_TOKEN_WEIGHT = 2.0
_IDF_POWER = 1.5


def normalize_text(text: str) -> str:
    """Normalize text for retrieval.

    Applies Unicode NFKC (full-width to half-width), drops zero-width
    characters and collapses all whitespace runs to a single space.
    """
    if text is None:
        return ""
    value = str(text)
    value = _ZW_RE.sub("", value)
    value = unicodedata.normalize("NFKC", value)
    value = _WS_RE.sub(" ", value)
    return value.strip()


def _flatten_alias_values(raw) -> list[str]:
    """Flatten a term_aliases value into a list of string forms."""
    out: list[str] = []

    def walk(node) -> None:
        if node is None:
            return
        if isinstance(node, str):
            out.append(node)
        elif isinstance(node, (int, float)):
            out.append(str(node))
        elif isinstance(node, (list, tuple, set)):
            for item in node:
                walk(item)
        elif isinstance(node, dict):
            for key in ("aliases", "values", "forms", "terms", "variants"):
                if key in node:
                    walk(node[key])
                    break
            else:
                for item in node.values():
                    walk(item)

    walk(raw)
    return out


def _alias_groups(term_aliases) -> list[tuple[str, list[str]]]:
    """Return deterministic ``(canonical, [forms])`` groups from the mapping."""
    if not isinstance(term_aliases, dict):
        return []
    groups: list[tuple[str, list[str]]] = []
    for key in sorted(term_aliases, key=lambda item: str(item).lower()):
        forms: list[str] = []
        seen: set[str] = set()
        for item in [str(key)] + _flatten_alias_values(term_aliases[key]):
            normalized = normalize_text(item)
            lowered = normalized.lower()
            if normalized and lowered not in seen:
                seen.add(lowered)
                forms.append(normalized)
        if forms:
            groups.append((str(key), forms))
    return groups


def _contains_token(haystack_lower: str, needle_lower: str) -> bool:
    """Case-insensitive containment with word boundaries for ASCII needles."""
    if not needle_lower:
        return False
    if _ASCII_ONLY_RE.match(needle_lower):
        pattern = r"(?<![a-z0-9])" + re.escape(needle_lower) + r"(?![a-z0-9])"
        return re.search(pattern, haystack_lower) is not None
    return needle_lower in haystack_lower


def _content_chars(text: str) -> int:
    """Count alphanumeric / CJK characters (used for the >= 3 trigram rule)."""
    count = 0
    for char in text:
        if char.isalnum() or ("\u3400" <= char <= "\u9fff"):
            count += 1
    return count


def _quote_phrase(phrase: str) -> str:
    """Quote a phrase for FTS5 MATCH (double internal quotes)."""
    return '"' + phrase.replace('"', '""') + '"'


def _matched_groups(query_lower: str, term_aliases) -> list[list[str]]:
    groups: list[list[str]] = []
    for _key, forms in _alias_groups(term_aliases):
        if any(_contains_token(query_lower, form.lower()) for form in forms):
            groups.append(forms)
    return groups


def expand_query(query: str, term_aliases: dict) -> list[str]:
    """Return the normalized query followed by alias-expanded terms.

    Expansion is bidirectional: a query containing an alias key pulls in its
    aliases, and a query containing an alias value pulls in the key plus its
    sibling aliases. Matching is case-insensitive for ASCII terms.
    """
    normalized = normalize_text(query)
    if not normalized:
        return []
    out: list[str] = [normalized]
    seen: set[str] = {normalized.lower()}
    for forms in _matched_groups(normalized.lower(), term_aliases):
        for form in forms:
            lowered = form.lower()
            if lowered not in seen:
                seen.add(lowered)
                out.append(form)
    return out


def _analyze_query(query: str, term_aliases) -> tuple[list[str], list[str]]:
    """Split a query into trigram-safe phrases and short LIKE fallback terms."""
    normalized = normalize_text(query)
    phrases: list[str] = []
    phrase_seen: set[str] = set()
    like_terms: list[str] = []
    like_seen: set[str] = set()

    def add_phrase(value: str) -> None:
        value = value.strip()
        if not value or _content_chars(value) < _MIN_TRIGRAM:
            return
        key = value.lower()
        if key not in phrase_seen and len(phrases) < _MAX_PHRASES:
            phrase_seen.add(key)
            phrases.append(value)

    def add_like(value: str) -> None:
        value = value.strip()
        if not value:
            return
        key = value.lower()
        if key not in like_seen and len(like_terms) < _MAX_PHRASES:
            like_seen.add(key)
            like_terms.append(value)

    if not normalized:
        return phrases, like_terms

    query_lower = normalized.lower()
    # Alias expansions triggered by the query (both directions).
    for forms in _matched_groups(query_lower, term_aliases):
        for form in forms:
            if _content_chars(form) >= _MIN_TRIGRAM:
                add_phrase(form)
            elif len(form) >= 2:
                add_like(form)

    # ASCII words: quoted phrase when >= 3 content chars, LIKE fallback for
    # 2-char short terms (NQ/ES/OB/A+ ...); 1-char tokens are ignored.
    for match in _ASCII_WORD_RE.finditer(normalized):
        token = match.group(0)
        if _content_chars(token) >= _MIN_TRIGRAM:
            add_phrase(token)
        elif len(token) >= 2:
            add_like(token)

    # CJK runs: 3-char sliding windows for long runs, whole phrase for 3-4
    # chars, LIKE fallback for 2-char runs; 1-char runs are ignored.
    for match in _CJK_RUN_RE.finditer(normalized):
        run = match.group(0)
        if len(run) >= _MIN_TRIGRAM:
            if len(run) <= 4:
                add_phrase(run)
            else:
                for idx in range(len(run) - _MIN_TRIGRAM + 1):
                    add_phrase(run[idx : idx + _MIN_TRIGRAM])
        elif len(run) >= 2:
            add_like(run)

    return phrases, like_terms


def _extract_bigrams(text: str) -> list[str]:
    """Return the distinct CJK bigrams of ``text`` in first-seen order."""
    out: list[str] = []
    seen: set[str] = set()
    for match in _CJK_RUN_RE.finditer(text):
        run = match.group(0)
        for idx in range(len(run) - 1):
            bigram = run[idx : idx + 2]
            if bigram not in seen:
                seen.add(bigram)
                out.append(bigram)
    return out


def _extract_tokens(text: str) -> list[str]:
    """Return distinct lower-cased ASCII word tokens (len >= 2)."""
    out: list[str] = []
    seen: set[str] = set()
    for match in _ASCII_WORD_RE.finditer(text):
        token = match.group(0)
        if len(token) < 2 or not any(ch.isalnum() for ch in token):
            continue
        lowered = token.lower()
        if lowered not in seen:
            seen.add(lowered)
            out.append(lowered)
    return out


def _query_features(query: str, term_aliases) -> tuple[list[str], list[str], list[str], list[str]]:
    """Return ``(phrases, like_terms, bigrams, short_tokens)`` for a query.

    ``phrases`` are the trigram-matchable phrases (``>= 3`` content chars) from
    the normalized query plus matched alias forms; ``bigrams`` are CJK bigrams
    of the same text; ``short_tokens`` are 2-char ASCII terms (NQ/ES/OB/A+)
    that cannot be matched by the trigram tokenizer directly.
    """
    normalized = normalize_text(query)
    if not normalized:
        return [], [], [], []
    phrases, like_terms = _analyze_query(normalized, term_aliases)
    texts = [normalized]
    for forms in _matched_groups(normalized.lower(), term_aliases):
        texts.extend(forms)
    bigrams: list[str] = []
    bigram_seen: set[str] = set()
    for text in texts:
        for bigram in _extract_bigrams(text):
            if bigram not in bigram_seen:
                bigram_seen.add(bigram)
                bigrams.append(bigram)
    tokens: list[str] = []
    token_seen: set[str] = set()
    for text in texts:
        for token in _extract_tokens(text):
            if token not in token_seen:
                token_seen.add(token)
                tokens.append(token)
    # LIKE/alias "like terms" that are ASCII-ish 2-char terms (A+, S&P ...).
    for term in like_terms:
        lowered = term.lower()
        if lowered in token_seen or len(lowered) < 2:
            continue
        if re.fullmatch(r"[a-z0-9._+/\-&]+", lowered) and any(ch.isalnum() for ch in lowered):
            token_seen.add(lowered)
            tokens.append(lowered)
    short_tokens = [token for token in tokens if _content_chars(token) < _MIN_TRIGRAM]
    return phrases, like_terms, bigrams, short_tokens


def _idf(n_docs: int, df: int) -> float:
    """Smoothed inverse document frequency (0.0 when df is 0)."""
    if df <= 0 or n_docs <= 0:
        return 0.0
    return math.log((n_docs + 1.0) / (df + 1.0))


def _token_pattern(token: str) -> re.Pattern:
    """ASCII-word-boundary pattern for a short token (A+, NQ, S&P ...)."""
    prefix = r"(?<![a-z0-9])" if token[:1].isalnum() else ""
    suffix = r"(?![a-z0-9])" if token[-1:].isalnum() else ""
    return re.compile(prefix + re.escape(token) + suffix)


def build_match_query(query: str, term_aliases: dict) -> str:
    """Build a valid FTS5 MATCH expression (``"a" OR "b" ...``).

    Returns an empty string when nothing in the query can be matched by the
    trigram tokenizer (callers then fall back to LIKE).
    """
    phrases, _like_terms = _analyze_query(query, term_aliases)
    return " OR ".join(_quote_phrase(phrase) for phrase in phrases)


def _escape_like(term: str) -> str:
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class SmokeIndex:
    """Minimal FTS5 trigram index with IDF-weighted reranking."""

    def __init__(self, term_aliases=None, db_path=None):
        self.term_aliases = dict(term_aliases) if isinstance(term_aliases, dict) else {}
        self.db_path = str(db_path) if db_path is not None else None
        self._pending: list[tuple[str, str, str]] = []
        self._conn: sqlite3.Connection | None = None
        self._built = False
        self._df2: dict[str, int] = {}
        self._dftok: dict[str, int] = {}

    # -- construction -----------------------------------------------------
    def add(self, row_id: str, source_id: str, text: str) -> None:
        if self._built:
            raise RuntimeError("SmokeIndex.add() cannot be called after build()")
        self._pending.append((str(row_id), str(source_id), normalize_text(text)))

    def build(self) -> "SmokeIndex":
        if self.db_path:
            path = Path(self.db_path)
            if path.exists():
                path.unlink()
            parent = path.parent
            if str(parent) not in ("", "."):
                parent.mkdir(parents=True, exist_ok=True)
            self._conn = sqlite3.connect(self.db_path)
        else:
            self._conn = sqlite3.connect(":memory:")
        cur = self._conn.cursor()
        cur.execute(
            "CREATE VIRTUAL TABLE smoke_fts USING fts5("
            "row_id UNINDEXED, source_id UNINDEXED, text, tokenize='trigram')"
        )
        df2: dict[str, int] = {}
        dftok: dict[str, int] = {}
        for seq, (row_id, source_id, text) in enumerate(self._pending, start=1):
            cur.execute(
                "INSERT INTO smoke_fts(rowid, row_id, source_id, text) VALUES (?, ?, ?, ?)",
                (seq, row_id, source_id, text),
            )
            lowered = text.lower()
            for bigram in set(_extract_bigrams(lowered)):
                df2[bigram] = df2.get(bigram, 0) + 1
            for token in set(_extract_tokens(lowered)):
                dftok[token] = dftok.get(token, 0) + 1
        self._df2 = df2
        self._dftok = dftok
        self._conn.commit()
        self._built = True
        return self

    # -- search -----------------------------------------------------------
    def _count_phrase(self, phrase: str) -> int:
        """Document frequency of an exact phrase via the trigram index."""
        assert self._conn is not None
        try:
            row = self._conn.execute(
                "SELECT COUNT(*) FROM smoke_fts WHERE smoke_fts MATCH ?",
                (_quote_phrase(phrase),),
            ).fetchone()
        except sqlite3.OperationalError:
            return 0
        return int(row[0]) if row else 0

    def search(self, query: str, limit: int = 5) -> list[dict]:
        if limit <= 0:
            return []
        if not self._built:
            self.build()
        assert self._conn is not None
        normalized = normalize_text(query)
        if not normalized:
            return []
        n_docs = len(self._pending)
        if n_docs == 0:
            return []
        phrases, like_terms, bigrams, short_tokens = _query_features(
            normalized, self.term_aliases
        )

        # --- feature weights from document frequencies -------------------
        phrase_weights: list[tuple[str, float]] = []
        match_terms: list[str] = []
        for phrase in phrases:
            df = self._count_phrase(phrase)
            if df > 0:
                match_terms.append(phrase)
                phrase_weights.append((phrase.lower(), _idf(n_docs, df) ** _IDF_POWER))
        bigram_weights: list[tuple[str, float]] = []
        for bigram in bigrams:
            df = self._df2.get(bigram, 0)
            if df > 0:
                bigram_weights.append((bigram, _BIGRAM_WEIGHT * (_idf(n_docs, df) ** _IDF_POWER)))
        token_weights: list[tuple[re.Pattern, float]] = []
        for token in short_tokens:
            df = self._dftok.get(token, 0)
            if df <= 0 and len(token) >= 3:
                df = self._count_phrase(token)
            if df > 0:
                token_weights.append(
                    (_token_pattern(token), _TOKEN_WEIGHT * (_idf(n_docs, df) ** _IDF_POWER))
                )

        # --- candidate rows from FTS5 MATCH + LIKE for short terms -------
        candidates: set[int] = set()
        if match_terms:
            match_expr = " OR ".join(_quote_phrase(phrase) for phrase in match_terms)
            try:
                cur = self._conn.execute(
                    "SELECT rowid FROM smoke_fts WHERE smoke_fts MATCH ? "
                    "ORDER BY bm25(smoke_fts), rowid LIMIT ?",
                    (match_expr, _CANDIDATE_ROWS),
                )
                for (seq,) in cur.fetchall():
                    candidates.add(int(seq))
            except sqlite3.OperationalError:
                pass
        for term in like_terms[:_MAX_LIKE_TERMS]:
            pattern = "%" + _escape_like(term) + "%"
            try:
                cur = self._conn.execute(
                    "SELECT rowid FROM smoke_fts WHERE text LIKE ? ESCAPE '\\' LIMIT ?",
                    (pattern, _LIKE_ROWS),
                )
                for (seq,) in cur.fetchall():
                    candidates.add(int(seq))
            except sqlite3.Error:
                pass

        if not candidates:
            rows = self._like_search(like_terms, limit)
            return [
                {"row_id": row_id, "source_id": source_id}
                for row_id, source_id in rows[:limit]
            ]

        # --- IDF-weighted rerank (deterministic tie break by insertion) --
        scored: list[tuple[float, int, str, str]] = []
        for seq in candidates:
            if seq < 1 or seq > n_docs:
                continue
            row_id, source_id, text = self._pending[seq - 1]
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
            scored.append((-score, seq, row_id, source_id))
        scored.sort()
        return [
            {"row_id": row_id, "source_id": source_id}
            for _neg, _seq, row_id, source_id in scored[:limit]
        ]

    def _like_search(self, terms: list[str], limit: int) -> list[tuple[str, str]]:
        """Rank rows by how many short terms they contain, then insertion order."""
        assert self._conn is not None
        terms = [term for term in terms if term]
        if not terms or limit <= 0:
            return []
        score_sql = " + ".join(
            "CASE WHEN text LIKE ? ESCAPE '\\' THEN 1 ELSE 0 END" for _ in terms
        )
        where_sql = " OR ".join("text LIKE ? ESCAPE '\\'" for _ in terms)
        params: list = []
        for term in terms:
            params.append("%" + _escape_like(term) + "%")
        params.extend(params[:])
        params.append(int(limit))
        sql = (
            f"SELECT row_id, source_id FROM smoke_fts WHERE {where_sql} "
            f"ORDER BY ({score_sql}) DESC, rowid ASC LIMIT ?"
        )
        try:
            rows = self._conn.execute(sql, params).fetchall()
        except sqlite3.Error:
            return []
        return [(str(row_id), str(source_id)) for row_id, source_id in rows]

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None
            self._built = False
