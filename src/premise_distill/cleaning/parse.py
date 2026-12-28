"""Manifest-driven source parsers: source file -> atomic units.

Each parser is deterministic and read-only. Units carry both layers:

- ``text_raw``: exact slice / field from the source file (canonical quote layer);
- ``text_index``: normalized, Markdown-stripped, PII-masked text (search layer).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from premise_distill.cleaning.config import compile_boilerplate
from premise_distill.cleaning.normalize import (
    discord_index,
    has_suspected_email,
    markdown_index,
    mask_pii,
    normalize_text,
    plain_index,
)

TRANSCRIPT_TS_RE = re.compile(r"^\[(\d{2}):(\d{2}):(\d{2})\]\s?(.*)$")
HEADING_RE = re.compile(r"^(#{1,3})\s+(.+?)\s*#*\s*$")
NOTION_META_RE = re.compile(r"^- (?:Notion page id|链接|app 链接):")
PUNCT_RE = re.compile(r"[，。！？、；：,.!?;:…]")
FILLER_RE = re.compile(r"这个|就是|然后|对吧|那个|所以说|就是说")
FILLER_HEAVY_MIN = 5

THIRD_PARTY_MARKERS = ("FundedNext", "Futures Elite", "IQ Capital", "Vest_Markets")
MONTHS = {
    "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
    "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12,
}


@dataclass
class ParsedUnit:
    """One atomic unit parsed from a source file (before unit_id/raw_hash)."""

    source_id: str
    source_type: str
    file: str
    locator: str
    text_raw: str
    text_index: str
    context_header: str
    flags: list[str] = field(default_factory=list)
    time_seconds: int | None = None
    timecode: str | None = None
    force_excluded_reason: str | None = None


def clean_label(text: str, limit: int = 90) -> str:
    """Collapse whitespace and bound a label used in context headers."""
    value = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(value) > limit:
        value = value[: limit - 1] + "…"
    return value


def build_context_header(source_id: str, label: str, locator: str | None = None) -> str:
    """Build the ``【来源 ...】`` header that prefixes every chunk's text_index."""
    head = f"【来源 {source_id}｜{label}"
    if locator:
        head += f"｜{locator}"
    return head + "】"


def display_heading(heading_path: str, title: str) -> str | None:
    """Shorten a heading path for the context header (drop a duplicated title)."""
    if heading_path == title:
        return None
    prefix = title + " > "
    if heading_path.startswith(prefix):
        return heading_path[len(prefix):]
    return heading_path


# ---------------------------------------------------------------------------
# Markdown sources: textbook / notion_page / official_website
# ---------------------------------------------------------------------------

_WIKI_LINK_RE = re.compile(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]")
_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]*\)")


def _clean_heading(text: str) -> str:
    value = text.strip()
    value = _WIKI_LINK_RE.sub(lambda m: (m.group(2) or m.group(1)).strip(), value)
    value = _MD_LINK_RE.sub(r"\1", value)
    value = re.sub(r"\*\*|__|~~|`", "", value)
    return re.sub(r"\s+", " ", value).strip()


def _iter_markdown_blocks(
    lines: list[str], title: str, skip: set[int]
) -> list[tuple[int, int, str]]:
    """Split lines into ``(start_idx, end_idx, heading_path)`` blocks (0-based inclusive)."""
    n = len(lines)
    headings: list[tuple[int, int, str]] = []
    for idx, line in enumerate(lines):
        if idx in skip:
            continue
        match = HEADING_RE.match(line)
        if match:
            headings.append((idx, len(match.group(1)), _clean_heading(match.group(2))))
    blocks: list[tuple[int, int, str]] = []
    first_heading = headings[0][0] if headings else n
    pre_idxs = [i for i in range(0, first_heading) if i not in skip]
    while pre_idxs and not lines[pre_idxs[0]].strip():
        pre_idxs.pop(0)
    while pre_idxs and not lines[pre_idxs[-1]].strip():
        pre_idxs.pop()
    if pre_idxs:
        blocks.append((pre_idxs[0], pre_idxs[-1], title))
    stack: list[tuple[int, str]] = []
    for pos, (idx, level, htext) in enumerate(headings):
        while stack and stack[-1][0] >= level:
            stack.pop()
        stack.append((level, htext))
        path = " > ".join(text for _, text in stack)
        start = idx
        end = headings[pos + 1][0] - 1 if pos + 1 < len(headings) else n - 1
        while end > start and not lines[end].strip():
            end -= 1
        while end > start and re.fullmatch(r"\s*(?:-{3,}|\*{3,}|_{3,})\s*", lines[end]):
            end -= 1
            while end > start and not lines[end].strip():
                end -= 1
        blocks.append((start, end, path))
    return blocks


def _split_block_lines(
    lines: list[str], start: int, end: int, max_chars: int
) -> list[tuple[int, int]]:
    """Split an over-long block at line boundaries into <= max_chars parts."""
    total = sum(len(lines[i]) + 1 for i in range(start, end + 1))
    if total <= max_chars:
        return [(start, end)]
    parts: list[tuple[int, int]] = []
    cur_start: int | None = None
    cur_len = 0
    last_nonblank = -1
    for idx in range(start, end + 1):
        line = lines[idx]
        if not line.strip():
            if cur_start is not None:
                cur_len += 1
            continue
        line_len = len(line)
        if cur_start is None:
            cur_start, cur_len, last_nonblank = idx, line_len, idx
            continue
        if cur_len + line_len + 1 > max_chars:
            parts.append((cur_start, last_nonblank))
            cur_start, cur_len, last_nonblank = idx, line_len, idx
        else:
            cur_len += line_len + 1
            last_nonblank = idx
    if cur_start is not None:
        parts.append((cur_start, last_nonblank))
    return parts or [(start, end)]


def is_third_party_notion(title: str) -> bool:
    """Prop Firm manuals are third-party documents hosted in the Notion space."""
    return any(marker in title for marker in THIRD_PARTY_MARKERS)


def parse_markdown_source(
    source: dict,
    text: str,
    cfg: dict,
    *,
    notion: bool,
) -> list[ParsedUnit]:
    """Parse textbook / notion_page / official_website Markdown by heading path."""
    sid = source["source_id"]
    file = source["file"]
    title = clean_label(source.get("title") or "")
    lines = text.splitlines()
    skip: set[int] = set()
    if notion and lines and lines[0].startswith("# "):
        skip.add(0)
    if notion:
        for idx, line in enumerate(lines):
            if NOTION_META_RE.match(line.strip()):
                skip.add(idx)

    if source.get("type") == "textbook":
        origin = "doc_origin:textbook_synthesis"
    elif source.get("type") == "official_website":
        origin = "doc_origin:official_website"
    elif is_third_party_notion(title):
        origin = "doc_origin:third_party_manual"
    else:
        origin = "doc_origin:author_notion"

    drop_patterns = compile_boilerplate(cfg)
    max_chars = int(cfg["max_chunk_chars"])
    units: list[ParsedUnit] = []
    for block_start, block_end, heading in _iter_markdown_blocks(lines, title, skip):
        for part_start, part_end in _split_block_lines(
            lines, block_start, block_end, max_chars
        ):
            text_raw = "\n".join(lines[part_start:part_end + 1])
            locator = f"{file} §{heading} L{part_start + 1}-L{part_end + 1}"
            body, dropped = markdown_index(text_raw, drop_patterns)
            masked = body != mask_pii(body)
            if masked:
                body = mask_pii(body)
            flags = [origin]
            if dropped:
                flags.append("boilerplate_removed")
            if masked:
                flags.append("pii_masked")
            header = build_context_header(
                sid, title, display_heading(heading, title)
            )
            units.append(
                ParsedUnit(
                    source_id=sid,
                    source_type=source["type"],
                    file=file,
                    locator=locator,
                    text_raw=text_raw,
                    text_index=body,
                    context_header=header,
                    flags=flags,
                )
            )
    return units


# ---------------------------------------------------------------------------
# Video transcripts (repaired layer: distill_20261226/transcripts_fixed)
# ---------------------------------------------------------------------------

def parse_transcript(
    source: dict, text: str, repair_times: set[tuple[str, str]]
) -> list[ParsedUnit]:
    """Parse one ``[hh:mm:ss] text`` line into one atomic unit."""
    sid = source["source_id"]
    file = source["file"]
    title = clean_label(source.get("title") or "")
    key = Path(file).stem
    units: list[ParsedUnit] = []
    for line in text.splitlines():
        match = TRANSCRIPT_TS_RE.match(line)
        if not match:
            continue
        hour, minute, second, raw = match.groups()
        tc = f"{hour}:{minute}:{second}"
        text_raw = raw.strip()
        time_seconds = int(hour) * 3600 + int(minute) * 60 + int(second)
        flags = ["doc_origin:transcript_fixed_v6"]
        if not PUNCT_RE.search(text_raw):
            flags.append("no_punct")
        if (key, tc) in repair_times:
            flags.append("asr_risk")
        if len(FILLER_RE.findall(text_raw)) >= FILLER_HEAVY_MIN:
            flags.append("filler_heavy")
        body = normalize_text(text_raw)
        masked = body != mask_pii(body)
        if masked:
            body = mask_pii(body)
            flags.append("pii_masked")
        units.append(
            ParsedUnit(
                source_id=sid,
                source_type=source["type"],
                file=file,
                locator=f"{file} [{tc}–{tc}] @char:0-{len(text_raw)}",
                text_raw=text_raw,
                text_index=body,
                context_header=build_context_header(sid, title, tc),
                flags=flags,
                time_seconds=time_seconds,
                timecode=tc,
            )
        )
    return units


# ---------------------------------------------------------------------------
# Discord (deduplicated author messages)
# ---------------------------------------------------------------------------

def _split_content_offsets(text: str, max_chars: int) -> list[tuple[int, int]]:
    """Split over-long text into <= max_chars spans, preferring sentence breaks.

    Returns ``(start, end)`` character offsets such that ``text[start:end]`` is
    the exact, whitespace-trimmed piece.
    """
    spans: list[tuple[int, int]] = []
    total = len(text)
    pos = 0
    while pos < total:
        while pos < total and text[pos].isspace():
            pos += 1
        if pos >= total:
            break
        if total - pos <= max_chars:
            end = total
        else:
            hard_end = pos + max_chars
            end = 0
            for sep in ("\n\n", "\n", "。", "！", "？", "；", ". ", "! ", "? ", "; ", " "):
                idx = text.rfind(sep, pos, hard_end)
                if idx > pos:
                    end = idx + len(sep)
                    break
            if end <= pos:
                end = hard_end
        while end > pos and text[end - 1].isspace():
            end -= 1
        if end <= pos:
            end = min(total, pos + max_chars)
        spans.append((pos, end))
        pos = end
    return spans


def parse_discord(source: dict, text: str, max_chars: int) -> list[ParsedUnit]:
    """Parse Discord JSONL messages; over-long messages split on char spans."""
    sid = source["source_id"]
    file = source["file"]
    units: list[ParsedUnit] = []
    for line in text.splitlines():
        if not line.strip():
            continue
        record = json.loads(line)
        message_id = str(record.get("id") or "").strip()
        content = record.get("content")
        content = "" if content is None else str(content)
        time_label = str(record.get("time") or "").strip()
        header = build_context_header(
            sid, "Discord 本人发言", time_label or f"@{message_id}"
        )
        if len(content) <= max_chars:
            spans = [(0, len(content))]
        else:
            spans = _split_content_offsets(content, max_chars) or [(0, len(content))]
        split = len(spans) > 1
        for start, end in spans:
            piece = content[start:end]
            body = discord_index(piece)
            flags = ["doc_origin:author_discord"]
            if has_suspected_email(piece):
                flags.append("pii_masked")
            if split:
                flags.append("split_long_unit")
            units.append(
                ParsedUnit(
                    source_id=sid,
                    source_type=source["type"],
                    file=file,
                    locator=(
                        f"@{message_id} @char:{start}-{end}" if split else f"@{message_id}"
                    ),
                    text_raw=piece,
                    text_index=body,
                    context_header=header,
                    flags=flags,
                )
            )
    return units


# ---------------------------------------------------------------------------
# X / Bilibili / Xiaohongshu background sources
# ---------------------------------------------------------------------------

def _tweet_date(created_at: str) -> str:
    value = str(created_at or "").strip()
    if not value:
        return ""
    try:
        return datetime.strptime(value, "%a %b %d %H:%M:%S %z %Y").strftime("%Y-%m-%d")
    except ValueError:
        pass
    match = re.search(r"\b([A-Z][a-z]{2}) (\d{1,2})\b.*?\b(\d{4})\b", value)
    if match and match.group(1) in MONTHS:
        return f"{match.group(3)}-{MONTHS[match.group(1)]:02d}-{int(match.group(2)):02d}"
    return ""


def parse_x(source: dict, text: str) -> list[ParsedUnit]:
    """Parse one JSONL tweet record into one atomic unit."""
    sid = source["source_id"]
    file = source["file"]
    units: list[ParsedUnit] = []
    for line in text.splitlines():
        if not line.strip():
            continue
        record = json.loads(line)
        tweet_id = str(record.get("id") or "").strip()
        tweet_text = record.get("text")
        tweet_text = "" if tweet_text is None else str(tweet_text)
        body, _dropped = markdown_index(tweet_text)
        masked = body != mask_pii(body)
        if masked:
            body = mask_pii(body)
        flags = ["doc_origin:author_x"]
        if masked:
            flags.append("pii_masked")
        if str(record.get("replying_to") or "").strip() not in ("", "None"):
            flags.append("x_reply")
        date = _tweet_date(record.get("created_at"))
        units.append(
            ParsedUnit(
                source_id=sid,
                source_type=source["type"],
                file=file,
                locator=f"@{tweet_id}",
                text_raw=tweet_text,
                text_index=body,
                context_header=build_context_header(sid, "X 推文", date or f"@{tweet_id}"),
                flags=flags,
            )
        )
    return units


def parse_bilibili(source: dict, text: str) -> list[ParsedUnit]:
    """Parse Bilibili dynamics (video uploads with text=null, title only)."""
    sid = source["source_id"]
    file = source["file"]
    data = json.loads(text)
    items = data.get("items") if isinstance(data, dict) else data
    units: list[ParsedUnit] = []
    for item in items or []:
        dynamic_id = str(item.get("id") or "").strip()
        archive = item.get("archive") if isinstance(item.get("archive"), dict) else {}
        title_text = archive.get("title") or item.get("text") or ""
        text_raw = str(title_text).strip()
        date = str(item.get("pub_time") or "")[:10]
        units.append(
            ParsedUnit(
                source_id=sid,
                source_type=source["type"],
                file=file,
                locator=f"@{dynamic_id}",
                text_raw=text_raw,
                text_index=plain_index(text_raw),
                context_header=build_context_header(sid, "B站动态", date or f"@{dynamic_id}"),
                flags=["doc_origin:platform_metadata", "metadata_only"],
                force_excluded_reason="metadata_only_no_text",
            )
        )
    return units


def parse_xiaohongshu(source: dict, text: str) -> list[ParsedUnit]:
    """Parse Xiaohongshu note links (title only; link token fields are never read)."""
    sid = source["source_id"]
    file = source["file"]
    units: list[ParsedUnit] = []
    for line in text.splitlines():
        if not line.strip():
            continue
        record = json.loads(line)
        note_id = str(record.get("note_id") or "").strip()
        title_text = str(record.get("title") or "").strip()
        date = str(record.get("date") or "")[:10]
        units.append(
            ParsedUnit(
                source_id=sid,
                source_type=source["type"],
                file=file,
                locator=f"@{note_id}",
                text_raw=title_text,
                text_index=plain_index(title_text),
                context_header=build_context_header(sid, "小红书笔记", date or f"@{note_id}"),
                flags=["doc_origin:platform_metadata", "metadata_only"],
                force_excluded_reason="metadata_only_link_only",
            )
        )
    return units
