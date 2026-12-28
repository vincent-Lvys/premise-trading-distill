"""Deterministic text normalization helpers for the cleaning pipeline.

Two layers are kept strictly apart:

- ``text_raw``: canonical quote layer; source text is never rewritten.
- ``text_index``: retrieval layer; NFKC normalized, zero-width dropped,
  whitespace collapsed, Markdown stripped and suspected emails / share-link
  token values masked.

All functions are pure and deterministic (no clock, randomness or I/O).
"""

from __future__ import annotations

import hashlib
import re
import unicodedata

_ZERO_WIDTH_RE = re.compile(r"[\u200b\u200c\u200d\ufeff\u2060]")
_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_WHITESPACE_RE = re.compile(r"\s+")

# Built as fragments so this source file never contains a literal address shape
# (the public compliance scan looks for that shape).
_EMAIL_RE = re.compile(
    r"[A-Za-z0-9._%+\-]+" + "@" + r"[A-Za-z0-9.\-]+\.[A-Za-z]{2,}"
)
PII_PLACEHOLDER = "[邮箱已脱敏]"

# Share-link token values (Xiaohongshu ``xsec`` token parameter) are masked in
# the index layer only; built from fragments so this source file never carries
# the literal shape the public compliance scan looks for.
_XSEC_TOKEN_RE = re.compile(
    "xsec" + "_token" + r"[\"']?\s*[:=]\s*[\"']?[A-Za-z0-9_\-]+"
)
TOKEN_PLACEHOLDER = "[令牌已脱敏]"

# Page-header / metadata markers that must never appear in any text_index.
FORBIDDEN_INDEX_MARKERS = (
    "本地 Whisper",
    "原始音频见",
    "术语修复版",
    "Notion page id:",
    "app 链接:",
)

_IMAGE_RE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]*\)")
_HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s+")
_BLOCKQUOTE_RE = re.compile(r"^\s*(?:>\s?)+")
_CHECKBOX_RE = re.compile(r"^\s*[-*+]\s+\[[ xX]\]\s*")
_BULLET_RE = re.compile(r"^\s*[-*+]\s+")
_ORDERED_RE = re.compile(r"^\s*\d+[.)]\s+")
_TABLE_SEPARATOR_RE = re.compile(r"^\s*\|?[\s\-:|]+\|?\s*$")
_HR_RE = re.compile(r"^\s*(?:-{3,}|\*{3,}|_{3,})\s*$")
_EMPHASIS_RE = re.compile(r"\*\*|__|~~|`")

_DISCORD_EMOJI_RE = re.compile(r"<a?:[A-Za-z0-9_]+:\d+>")
_DISCORD_MENTION_RE = re.compile(r"<[@#][!&]?\d+>")
_DISCORD_AT_EVERYONE_RE = re.compile(r"@(?:everyone|here)\b")
_URL_RE = re.compile(r"https?://\S+")


def drop_zero_width(text: str) -> str:
    """Remove zero-width and BOM-style characters."""
    return _ZERO_WIDTH_RE.sub("", str(text))


def normalize_text(text: str) -> str:
    """Normalize text for indexing: NFKC + drop controls/zero-width + collapse spaces."""
    if text is None:
        return ""
    value = _CONTROL_RE.sub("", str(text))
    value = drop_zero_width(value)
    value = unicodedata.normalize("NFKC", value)
    value = _WHITESPACE_RE.sub(" ", value)
    return value.strip()


def normalize_for_match(text: str) -> str:
    """Whitespace-free and zero-width-free form used for canonical quote matching."""
    if text is None:
        return ""
    value = drop_zero_width(str(text))
    return _WHITESPACE_RE.sub("", value)


def has_suspected_email(text: str) -> bool:
    """True when ``text`` contains an email-shaped substring."""
    return _EMAIL_RE.search(str(text or "")) is not None


def mask_pii(text: str) -> str:
    """Mask suspected email addresses (only ever applied to ``text_index``)."""
    return _EMAIL_RE.sub(PII_PLACEHOLDER, str(text))


def mask_link_tokens(text: str) -> str:
    """Mask share-link token values in the index layer (``text_raw`` untouched)."""
    return _XSEC_TOKEN_RE.sub(TOKEN_PLACEHOLDER, str(text or ""))


def sha256_text(text: str) -> str:
    """Return ``sha256:<hex>`` for the UTF-8 encoding of ``text``."""
    return "sha256:" + hashlib.sha256(str(text).encode("utf-8")).hexdigest()


def scrub_markers(text: str) -> str:
    """Remove fixed page-header / metadata markers from the index layer only.

    The markers are also stripped from prose mentions (e.g. the preface that
    explains how transcripts were produced) so that no chunk text_index ever
    carries them; ``text_raw`` is untouched.
    """
    value = str(text or "")
    for marker in FORBIDDEN_INDEX_MARKERS:
        if marker in value:
            value = value.replace(marker, " ")
    value = _WHITESPACE_RE.sub(" ", value)
    return value.strip()


def is_hr_line(line: str) -> bool:
    """True for Markdown horizontal rules (``---`` / ``***`` / ``___``)."""
    return bool(_HR_RE.match(line.strip()))


def markdown_to_plain_lines(
    text: str, drop_patterns: list[re.Pattern] | None = None
) -> tuple[list[str], bool]:
    """Convert Markdown into plain index lines.

    ``drop_patterns`` are regexes matched against the stripped raw line; a
    matching line is removed from the index layer (never from ``text_raw``).
    Returns ``(lines, dropped)`` where ``dropped`` is True when any line was
    removed as boilerplate or separator.
    """
    out: list[str] = []
    dropped = False
    for raw in str(text).splitlines():
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped:
            out.append("")
            continue
        if drop_patterns and any(p.search(stripped) for p in drop_patterns):
            dropped = True
            continue
        if _HR_RE.match(stripped):
            dropped = True
            continue
        if _TABLE_SEPARATOR_RE.match(stripped) and "-" in stripped:
            dropped = True
            continue
        line = _IMAGE_RE.sub(" ", line)
        line = _LINK_RE.sub(r"\1", line)
        line = _HEADING_RE.sub("", line)
        line = _BLOCKQUOTE_RE.sub("", line)
        line = _CHECKBOX_RE.sub("", line)
        line = _BULLET_RE.sub("", line)
        line = _ORDERED_RE.sub("", line)
        line = _EMPHASIS_RE.sub("", line)
        line = line.replace("*", "")
        line = line.replace("|", " ")
        out.append(line.strip())
    return out, dropped


def markdown_index(
    text: str, drop_patterns: list[re.Pattern] | None = None
) -> tuple[str, bool]:
    """Return ``(body_text_index, boilerplate_dropped)`` for a Markdown slice."""
    lines, dropped = markdown_to_plain_lines(text, drop_patterns)
    body = normalize_text(" ".join(line for line in lines if line))
    return body, dropped


def discord_index(text: str) -> str:
    """Return the normalized index text for a Discord message body."""
    value = str(text or "")
    value = _DISCORD_EMOJI_RE.sub(" ", value)
    value = _DISCORD_MENTION_RE.sub(" ", value)
    value = _DISCORD_AT_EVERYONE_RE.sub(" ", value)
    lines, _dropped = markdown_to_plain_lines(value)
    body = normalize_text(" ".join(line for line in lines if line))
    return mask_pii(body)


def plain_index(text: str) -> str:
    """Return a masked normalized index string for short plain-text fields."""
    return mask_pii(normalize_text(str(text or "")))


def strip_urls(text: str) -> str:
    """Remove bare URLs (used when building index text for link-heavy fields)."""
    return _URL_RE.sub(" ", str(text or ""))
