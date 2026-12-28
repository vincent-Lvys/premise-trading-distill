"""Deterministic query feature extraction for the local retrieval layer.

Only the Python standard library and the frozen helpers in
``premise_distill.cleaning.retrieval_smoke`` are used (``normalize_text`` and
``expand_query``); there is no network / LLM code and no filesystem access.

The analysis mirrors the Iteration 2 smoke index so the persisted
``RetrievalIndex`` ranks queries with the same features:

- ``phrases``: trigram-matchable phrases (>= 3 content characters) from the
  normalized query and every alias form in matched ``term_aliases`` groups.
- ``like_terms``: 2-character ASCII terms (NQ/ES/OB/A+ ...) and 2-character
  CJK runs that the trigram tokenizer cannot match; they use a LIKE fallback.
- ``bigrams``: distinct CJK bigrams used for the IDF-weighted rerank.
- ``short_tokens``: 2-character ASCII tokens matched with word boundaries.
"""

from __future__ import annotations

import math
import re

from premise_distill.cleaning.retrieval_smoke import expand_query, normalize_text

__all__ = [
    "normalize_text",
    "expand_query",
    "ASCII_WORD_RE",
    "CJK_RUN_RE",
    "MAX_PHRASES",
    "MIN_TRIGRAM",
    "analyze_query",
    "content_chars",
    "escape_like",
    "extract_bigrams",
    "extract_tokens",
    "idf",
    "query_features",
    "quote_phrase",
    "token_pattern",
]

# ASCII-ish words: letters/digits plus a few technical characters (4H/1H, A+, OI).
ASCII_WORD_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._+/\-]*")
_CJK_CLASS = "\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff"
CJK_RUN_RE = re.compile(f"[{_CJK_CLASS}]+")
_ASCII_LIKE_RE = re.compile(r"^[a-z0-9._+/\-&]+$")
MIN_TRIGRAM = 3
MAX_PHRASES = 96


def content_chars(text: str) -> int:
    """Count alphanumeric / CJK characters (used for the >= 3 trigram rule)."""
    count = 0
    for char in text:
        if char.isalnum() or ("\u3400" <= char <= "\u9fff"):
            count += 1
    return count


def extract_bigrams(text: str) -> list[str]:
    """Return the distinct CJK bigrams of ``text`` in first-seen order."""
    out: list[str] = []
    seen: set[str] = set()
    for match in CJK_RUN_RE.finditer(text):
        run = match.group(0)
        for idx in range(len(run) - 1):
            bigram = run[idx : idx + 2]
            if bigram not in seen:
                seen.add(bigram)
                out.append(bigram)
    return out


def extract_tokens(text: str) -> list[str]:
    """Return distinct lower-cased ASCII word tokens (length >= 2)."""
    out: list[str] = []
    seen: set[str] = set()
    for match in ASCII_WORD_RE.finditer(text):
        token = match.group(0)
        if len(token) < 2 or not any(ch.isalnum() for ch in token):
            continue
        lowered = token.lower()
        if lowered not in seen:
            seen.add(lowered)
            out.append(lowered)
    return out


def analyze_query(normalized: str, alias_forms: list[str]) -> tuple[list[str], list[str]]:
    """Split a normalized query plus alias forms into phrases and LIKE terms."""
    phrases: list[str] = []
    phrase_seen: set[str] = set()
    like_terms: list[str] = []
    like_seen: set[str] = set()

    def add_phrase(value: str) -> None:
        value = value.strip()
        if not value or content_chars(value) < MIN_TRIGRAM:
            return
        key = value.lower()
        if key not in phrase_seen and len(phrases) < MAX_PHRASES:
            phrase_seen.add(key)
            phrases.append(value)

    def add_like(value: str) -> None:
        value = value.strip()
        if not value:
            return
        key = value.lower()
        if key not in like_seen and len(like_terms) < MAX_PHRASES:
            like_seen.add(key)
            like_terms.append(value)

    for form in alias_forms:
        if content_chars(form) >= MIN_TRIGRAM:
            add_phrase(form)
        elif len(form) >= 2:
            add_like(form)

    for match in ASCII_WORD_RE.finditer(normalized):
        token = match.group(0)
        if content_chars(token) >= MIN_TRIGRAM:
            add_phrase(token)
        elif len(token) >= 2:
            add_like(token)

    for match in CJK_RUN_RE.finditer(normalized):
        run = match.group(0)
        if len(run) >= MIN_TRIGRAM:
            if len(run) <= 4:
                add_phrase(run)
            else:
                for idx in range(len(run) - MIN_TRIGRAM + 1):
                    add_phrase(run[idx : idx + MIN_TRIGRAM])
        elif len(run) >= 2:
            add_like(run)

    return phrases, like_terms


def query_features(
    query: str, term_aliases: dict | None
) -> tuple[list[str], list[str], list[str], list[str]]:
    """Return ``(phrases, like_terms, bigrams, short_tokens)`` for ``query``.

    ``expand_query`` performs the bidirectional alias expansion (a query that
    contains an alias key or any of its values pulls in the whole group), so
    alias forms take part in phrase matching, bigram scoring and short-token
    scoring exactly like the normalized query itself.
    """
    expanded = expand_query(query, term_aliases or {})
    if not expanded:
        return [], [], [], []
    normalized = expanded[0]
    alias_forms = expanded[1:]
    phrases, like_terms = analyze_query(normalized, alias_forms)

    texts = [normalized] + alias_forms
    bigrams: list[str] = []
    bigram_seen: set[str] = set()
    for text in texts:
        for bigram in extract_bigrams(text):
            if bigram not in bigram_seen:
                bigram_seen.add(bigram)
                bigrams.append(bigram)

    tokens: list[str] = []
    token_seen: set[str] = set()
    for text in texts:
        for token in extract_tokens(text):
            if token not in token_seen:
                token_seen.add(token)
                tokens.append(token)
    # LIKE/alias terms that are ASCII-ish 2-char terms (A+, S&P ...).
    for term in like_terms:
        lowered = term.lower()
        if lowered in token_seen or len(lowered) < 2:
            continue
        if _ASCII_LIKE_RE.match(lowered) and any(ch.isalnum() for ch in lowered):
            token_seen.add(lowered)
            tokens.append(lowered)

    short_tokens = [token for token in tokens if content_chars(token) < MIN_TRIGRAM]
    return phrases, like_terms, bigrams, short_tokens


def idf(n_docs: int, df: int) -> float:
    """Smoothed inverse document frequency (0.0 when ``df`` is 0)."""
    if df <= 0 or n_docs <= 0:
        return 0.0
    return math.log((n_docs + 1.0) / (df + 1.0))


def token_pattern(token: str) -> re.Pattern:
    """ASCII-word-boundary pattern for a short token (A+, NQ, S&P ...)."""
    prefix = r"(?<![a-z0-9])" if token[:1].isalnum() else ""
    suffix = r"(?![a-z0-9])" if token[-1:].isalnum() else ""
    return re.compile(prefix + re.escape(token) + suffix)


def quote_phrase(phrase: str) -> str:
    """Quote a phrase for FTS5 MATCH (double internal quotes)."""
    return '"' + phrase.replace('"', '""') + '"'


def escape_like(term: str) -> str:
    """Escape LIKE wildcards for ``ESCAPE '\\'``."""
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
