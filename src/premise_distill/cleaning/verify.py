"""Verification checks for the cleaned layer (Iteration 2).

Five checks, matching REQ-20261229-02 AC1-AC4 / AC7:

- ``determinism``: re-run cleaning twice to temp dirs and compare trees; the
  cleaned dir must match the rerun; manifest.json must carry no date; the
  corpus file hashes must be identical before and after (read-only).
- ``provenance``: every segment / chunk locator is re-read against the source
  file named by the manifest (100 %), and the five seed quotes must match a
  canonical ``text_raw``.
- ``accounting``: disposition sums and chunk coverage close exactly.
- ``hygiene``: fixed header markers absent from chunk text_index (and present
  in the corpus), PII scan, public compliance scan, fixture rules, gitignore.
- ``gaps``: the report's ``## gaps`` section registers the known gaps.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

from premise_distill.cleaning.normalize import (
    FORBIDDEN_INDEX_MARKERS,
    normalize_for_match,
    sha256_text,
)
from premise_distill.cleaning.pipeline import (
    DISPOSITIONS,
    OUTPUT_FILES,
    load_manifest,
    resolve_source_rel,
    run_cleaning,
    tree_digest,
)

CHECKS = ("determinism", "provenance", "accounting", "hygiene", "gaps")

HASH_RE = re.compile(r"sha256:[0-9a-f]{64}")
DATE_RE = re.compile(r"20\d\d-\d\d-\d\d")
TRANSCRIPT_LINE_RE = re.compile(r"^\[(\d{2}):(\d{2}):(\d{2})\]\s?(.*)$")
HEADING_LINE_RE = re.compile(r"^(#{1,3})\s+(.+?)\s*$")

VIDEO_LOCATOR_RE = re.compile(
    r"^(?P<file>.+?) \[(?P<start>\d{2}:\d{2}:\d{2})–(?P<end>\d{2}:\d{2}:\d{2})\]"
    r" @char:(?P<cs>\d+)-(?P<ce>\d+)$"
)
MARKDOWN_LOCATOR_RE = re.compile(
    r"^(?P<file>.+?) §(?P<heading>.+) L(?P<start>\d+)-L(?P<end>\d+)$"
)
DISCORD_LOCATOR_RE = re.compile(r"^@(?P<id>\d{5,})(?: @char:(?P<cs>\d+)-(?P<ce>\d+))?$")
X_LOCATOR_RE = re.compile(r"^@(?P<id>[A-Za-z0-9_]+)$")
BILIBILI_LOCATOR_RE = re.compile(r"^@(?P<id>\d+)$")
XHS_LOCATOR_RE = re.compile(r"^@(?P<id>[A-Za-z0-9]+)$")

# ---- public compliance scan patterns (built by concatenation on purpose) ----
_LOCAL_PREFIX = "/" + "mnt" + "/" + "e" + "/"
_WIN_PATH_RE = re.compile(r"(?<![A-Za-z])[A-Za-z]:\\")
_EMAIL_SCAN_RE = re.compile(
    r"[A-Za-z0-9._%+\-]+" + "@" + r"[A-Za-z0-9.\-]+\.[A-Za-z]{2,}"
)
_XSEC_RE = re.compile(
    "xsec" + "_token" + r"[\"']?\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{10,}"
)
_CRED_RE = re.compile(
    "|".join(
        [
            "gh" + r"p_[A-Za-z0-9]{20,}",
            "gh" + r"o_[A-Za-z0-9]{20,}",
            "gith" + r"ub_pat_[A-Za-z0-9_]{20,}",
            "s" + r"k-[A-Za-z0-9]{20,}",
            "AK" + r"IA[0-9A-Z]{16}",
            "-----BE" + r"GIN [A-Z ]*PRIV" + r"ATE KEY-----",
            "x" + r"ox[abprs]-[A-Za-z0-9\\-]{10,}",
        ]
    )
)
# 禁用词清单（仅用于正向命中扫描；负向语境由 MARK 词判定）
_BANNED_WORDS = ("稳赚", "保证胜率", "保证收益", "必赚", "包赚", "躺赚", "稳赢", "荐股", "保本保收益")
_MARK_RE = re.compile(
    r"禁止|严禁|不得|拒绝|拒答|不构成|不提供|不承诺|不推荐|不荐股|不保证|避免|反例|违规|禁用"
    r"|refuse|out_of_scope|stock_tip|return_promise|expected_behavior|验收"
)
_COMPLIANCE_DIRS = (
    "src",
    "scripts",
    "config",
    "docs/sources",
    "docs/evals",
    "evals/results",
    "evals/seed",
    "tests",
)
_TEXT_SUFFIXES = {
    ".md", ".txt", ".json", ".jsonl", ".py", ".yml", ".yaml", ".toml", ".cfg", ".ini", ".csv",
}
_FIXTURE_FORBIDDEN_PARENTS = {
    "data", "cleaned", "discord", "notion", "transcripts", "corpus", "raw",
}
_FIXTURE_MAX_BYTES = 200 * 1024
_TRACKED_BAD_RE = re.compile(
    r"^data/|^private/|discord_xinshen_dedup\.jsonl$|(^|/)(transcripts_zh|transcripts_fixed|corpus|raw|media)/"
    r"|\.(mp4|srt|wav|mp3|m4a)$|\.raw\.txt$|\.(sqlite|sqlite3|db)$"
)

GAPS_SECTION_RE = re.compile(r"(?ims)^##\s*gaps\b(.*?)(?=^##\s|\Z)")
GAPS_NEAR_RE = re.compile(
    r"27[^\n]{0,40}(?:旧稿|quote_outdated|引语)|(?:旧稿|quote_outdated|引语)[^\n]{0,40}27"
)


def _result(passed: bool, errors: list[str], details: dict | None = None) -> dict:
    return {"passed": bool(passed), "errors": list(errors), "details": details or {}}


def _jl(path: Path) -> list[dict]:
    rows: list[dict] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def _missing_outputs(cleaned_dir: Path) -> list[str]:
    return [name for name in OUTPUT_FILES if not (cleaned_dir / name).is_file()]


def _locator_form(source_type: str, locator: str) -> bool:
    if source_type == "video_transcript":
        return bool(re.search(r"\[\d{2}:\d{2}:\d{2}", locator) and "@char:" in locator)
    if source_type in ("textbook", "notion_page"):
        return "§" in locator and bool(re.search(r"L\d+", locator))
    if source_type == "discord_dedup":
        return bool(re.search(r"@\d{5,}", locator))
    if source_type == "x_tweets":
        return "@" in locator
    return bool(locator.strip())


class _SourceCache:
    """Lazy, read-only cache of manifest source files used for provenance."""

    def __init__(self, corpus_dir: Path | None, sources: list[dict]):
        self.corpus_dir = Path(corpus_dir) if corpus_dir else None
        self.sources = {str(s.get("source_id")): s for s in sources}
        self._raw: dict[str, str] = {}
        self._lines: dict[str, list[str]] = {}
        self._transcript: dict[str, dict[str, str]] = {}
        self._discord: dict[str, dict[str, str]] = {}
        self._x: dict[str, dict[str, str]] = {}
        self._bilibili: dict[str, dict[str, list[str]]] = {}
        self._xhs: dict[str, dict[str, list[str]]] = {}

    def path(self, sid: str) -> Path:
        if self.corpus_dir is None:
            raise FileNotFoundError("corpus dir not configured")
        relative = resolve_source_rel(self.sources[sid])
        path = self.corpus_dir / relative
        if not path.is_file():
            raise FileNotFoundError(relative)
        return path

    def read_text(self, sid: str) -> str:
        if sid not in self._raw:
            self._raw[sid] = self.path(sid).read_text(encoding="utf-8")
        return self._raw[sid]

    def lines(self, sid: str) -> list[str]:
        if sid not in self._lines:
            self._lines[sid] = self.read_text(sid).splitlines()
        return self._lines[sid]

    def transcript(self, sid: str) -> dict[str, str]:
        if sid not in self._transcript:
            mapping: dict[str, str] = {}
            for line in self.lines(sid):
                match = TRANSCRIPT_LINE_RE.match(line)
                if match:
                    tc = f"{match.group(1)}:{match.group(2)}:{match.group(3)}"
                    mapping[tc] = match.group(4).strip()
            self._transcript[sid] = mapping
        return self._transcript[sid]

    def discord(self, sid: str) -> dict[str, str]:
        if sid not in self._discord:
            mapping: dict[str, str] = {}
            for line in self.read_text(sid).splitlines():
                if not line.strip():
                    continue
                record = json.loads(line)
                mid = str(record.get("id") or "").strip()
                content = record.get("content")
                mapping[mid] = "" if content is None else str(content)
            self._discord[sid] = mapping
        return self._discord[sid]

    def x(self, sid: str) -> dict[str, str]:
        if sid not in self._x:
            mapping: dict[str, str] = {}
            for line in self.read_text(sid).splitlines():
                if not line.strip():
                    continue
                record = json.loads(line)
                tid = str(record.get("id") or "").strip()
                text = record.get("text")
                mapping[tid] = "" if text is None else str(text)
            self._x[sid] = mapping
        return self._x[sid]

    def bilibili(self, sid: str) -> dict[str, list[str]]:
        if sid not in self._bilibili:
            data = json.loads(self.read_text(sid))
            items = data.get("items") if isinstance(data, dict) else data
            mapping: dict[str, list[str]] = {}
            for item in items or []:
                did = str(item.get("id") or "").strip()
                archive = item.get("archive") if isinstance(item.get("archive"), dict) else {}
                titles = []
                if archive.get("title"):
                    titles.append(str(archive["title"]))
                if item.get("text"):
                    titles.append(str(item["text"]))
                mapping[did] = titles
            self._bilibili[sid] = mapping
        return self._bilibili[sid]

    def xhs(self, sid: str) -> dict[str, list[str]]:
        if sid not in self._xhs:
            mapping: dict[str, list[str]] = {}
            for line in self.read_text(sid).splitlines():
                if not line.strip():
                    continue
                record = json.loads(line)
                nid = str(record.get("note_id") or "").strip()
                mapping.setdefault(nid, []).append(str(record.get("title") or ""))
            self._xhs[sid] = mapping
        return self._xhs[sid]


def _anchor_check(
    source_type: str,
    sid: str,
    locator: str,
    cache: _SourceCache,
    *,
    text_raw: str | None,
    require_text: bool,
    errors: list[str],
    label: str,
) -> None:
    """Re-read the source file and verify locator + (optionally) text_raw."""
    try:
        if source_type == "video_transcript":
            match = VIDEO_LOCATOR_RE.match(locator)
            if not match:
                errors.append(f"{label}: locator 形式不符")
                return
            segments = cache.transcript(sid)
            tc_start, tc_end = match.group("start"), match.group("end")
            if tc_start not in segments:
                errors.append(f"{label}: 时间码 {tc_start} 不在源文件")
            if tc_end not in segments:
                errors.append(f"{label}: 时间码 {tc_end} 不在源文件")
            if require_text and tc_start in segments and text_raw is not None:
                if normalize_for_match(text_raw) != normalize_for_match(segments[tc_start]):
                    errors.append(f"{label}: text_raw 与源文件 {tc_start} 片段不一致")
                cs, ce = int(match.group("cs")), int(match.group("ce"))
                if cs != 0 or ce != len(text_raw):
                    errors.append(f"{label}: @char 范围与 text_raw 长度不符")
        elif source_type in ("textbook", "notion_page", "official_website"):
            match = MARKDOWN_LOCATOR_RE.match(locator)
            if not match:
                errors.append(f"{label}: locator 形式不符")
                return
            lines = cache.lines(sid)
            start, end = int(match.group("start")), int(match.group("end"))
            if not (1 <= start <= end <= len(lines)):
                errors.append(f"{label}: 行范围 L{start}-L{end} 越界（共 {len(lines)} 行）")
                return
            if not match.group("heading").strip():
                errors.append(f"{label}: 标题路径为空")
            if require_text and text_raw is not None:
                slice_text = "\n".join(lines[start - 1:end])
                if normalize_for_match(slice_text) != normalize_for_match(text_raw):
                    errors.append(f"{label}: text_raw 与源文件 L{start}-L{end} 不一致")
            first_line = lines[start - 1].strip()
            heading_match = HEADING_LINE_RE.match(first_line)
            if heading_match:
                head_last = match.group("heading").split(" > ")[-1]
                clean_first = re.sub(r"[*_`#]", "", first_line)
                if head_last and head_last not in clean_first and clean_first not in head_last:
                    errors.append(f"{label}: 标题路径尾段与行首标题不符")
        elif source_type == "discord_dedup":
            match = DISCORD_LOCATOR_RE.match(locator)
            if not match:
                errors.append(f"{label}: locator 形式不符")
                return
            mapping = cache.discord(sid)
            mid = match.group("id")
            if mid not in mapping:
                errors.append(f"{label}: 消息 {mid} 不在源文件")
                return
            if require_text and text_raw is not None:
                cs, ce = match.group("cs"), match.group("ce")
                if cs is not None:
                    piece = mapping[mid][int(cs):int(ce)]
                    if normalize_for_match(piece) != normalize_for_match(text_raw):
                        errors.append(f"{label}: text_raw 与源消息 @char 切片不一致")
                elif normalize_for_match(mapping[mid]) != normalize_for_match(text_raw):
                    errors.append(f"{label}: text_raw 与源消息内容不一致")
        elif source_type == "x_tweets":
            match = X_LOCATOR_RE.match(locator)
            if not match:
                errors.append(f"{label}: locator 形式不符")
                return
            mapping = cache.x(sid)
            tid = match.group("id")
            if tid not in mapping:
                errors.append(f"{label}: 推文 {tid} 不在源文件")
                return
            if require_text and text_raw is not None:
                if normalize_for_match(mapping[tid]) != normalize_for_match(text_raw):
                    errors.append(f"{label}: text_raw 与源推文不一致")
        elif source_type == "bilibili_dynamics":
            match = BILIBILI_LOCATOR_RE.match(locator)
            if not match:
                errors.append(f"{label}: locator 形式不符")
                return
            mapping = cache.bilibili(sid)
            did = match.group("id")
            titles = mapping.get(did)
            if not titles:
                errors.append(f"{label}: 动态 {did} 不在源文件")
                return
            if require_text and text_raw is not None:
                if not any(normalize_for_match(t) == normalize_for_match(text_raw) for t in titles):
                    errors.append(f"{label}: text_raw 与动态标题不一致")
        elif source_type == "xiaohongshu_notes":
            match = XHS_LOCATOR_RE.match(locator)
            if not match:
                errors.append(f"{label}: locator 形式不符")
                return
            mapping = cache.xhs(sid)
            nid = match.group("id")
            titles = mapping.get(nid)
            if not titles:
                errors.append(f"{label}: 笔记 {nid} 不在源文件")
                return
            if require_text and text_raw is not None:
                if not any(normalize_for_match(t) == normalize_for_match(text_raw) for t in titles):
                    errors.append(f"{label}: text_raw 与笔记标题不一致")
        else:
            if not locator.strip():
                errors.append(f"{label}: locator 为空")
    except FileNotFoundError as exc:
        errors.append(f"{label}: 源文件不可读 ({exc})")


# ---------------------------------------------------------------------------
# accounting
# ---------------------------------------------------------------------------

def check_accounting(cleaned_dir: str | Path) -> dict:
    """Disposition sums, manifest counts and chunk coverage must close exactly."""
    directory = Path(cleaned_dir)
    missing = _missing_outputs(directory)
    if missing:
        return _result(False, [f"缺产出文件: {name}" for name in missing], {})
    errors: list[str] = []
    segments = _jl(directory / "segments.jsonl")
    chunks = _jl(directory / "chunks.jsonl")
    excluded_rows = _jl(directory / "excluded.jsonl")
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))

    counts = {name: 0 for name in DISPOSITIONS}
    unit_ids: list[str] = []
    excluded_ids: set[str] = set()
    for index, segment in enumerate(segments):
        uid = segment.get("unit_id")
        if not isinstance(uid, str) or not uid:
            errors.append(f"segment#{index} 缺 unit_id")
        else:
            unit_ids.append(uid)
        disposition = segment.get("disposition")
        if disposition not in DISPOSITIONS:
            errors.append(f"disposition 非法 {uid}={disposition}")
        else:
            counts[disposition] += 1
        if disposition == "excluded" and isinstance(uid, str):
            excluded_ids.add(uid)
    if len(set(unit_ids)) != len(unit_ids):
        errors.append("unit_id 不唯一")

    for key in ("input_units", "indexed", "excluded", "duplicate", "merged", "chunks"):
        if not isinstance(manifest.get(key), int) or isinstance(manifest.get(key), bool):
            errors.append(f"manifest 缺整数键 {key}")
    if manifest.get("input_units") != len(segments):
        errors.append(f"input_units={manifest.get('input_units')} ≠ len(segments)={len(segments)}")
    if sum(counts.values()) != len(segments):
        errors.append(f"去向之和 {sum(counts.values())} ≠ 总输入 {len(segments)}")
    for key in DISPOSITIONS:
        if manifest.get(key) != counts[key]:
            errors.append(f"manifest {key}={manifest.get(key)} 与实际计数 {counts[key]} 不符")
    if manifest.get("chunks") != len(chunks):
        errors.append(f"manifest chunks={manifest.get('chunks')} ≠ len(chunks)={len(chunks)}")

    if len(excluded_rows) != counts["excluded"]:
        errors.append(f"excluded.jsonl 行数 {len(excluded_rows)} ≠ excluded 计数 {counts['excluded']}")
    for index, row in enumerate(excluded_rows):
        for field in ("unit_id", "source_id", "locator", "reason"):
            if not str(row.get(field, "")).strip():
                errors.append(f"excluded 条目缺字段 #{index}:{field}")
    if {row.get("unit_id") for row in excluded_rows} != excluded_ids:
        errors.append("excluded.jsonl 的 unit_id 集合 ≠ disposition=excluded 的单元集合")

    disposition_of = {segment.get("unit_id"): segment.get("disposition") for segment in segments}
    covered: set[str] = set()
    chunk_ids: list[str] = []
    for chunk in chunks:
        cid = chunk.get("chunk_id")
        if isinstance(cid, str) and cid:
            chunk_ids.append(cid)
        else:
            errors.append("chunk 缺 chunk_id")
        units = chunk.get("unit_ids") or []
        if not isinstance(units, list) or not units:
            errors.append(f"chunk {cid} 无 unit_ids")
            continue
        if len(units) > 3:
            errors.append(f"chunk {cid} 合并 {len(units)} 段 > 3")
        expected = "indexed" if len(units) == 1 else "merged"
        for uid in units:
            if uid not in disposition_of:
                errors.append(f"chunk {cid} 引用未知 unit {uid}")
            elif disposition_of[uid] != expected:
                errors.append(f"chunk {cid} 的 unit {uid} disposition={disposition_of[uid]} 应为 {expected}")
        if covered & set(units):
            errors.append(f"chunk {cid} 与其他 chunk 重复覆盖单元")
        covered.update(units)
    if len(set(chunk_ids)) != len(chunk_ids):
        errors.append("chunk_id 不唯一")
    needed = {uid for uid, disp in disposition_of.items() if disp in ("indexed", "merged")}
    if covered != needed:
        errors.append(f"chunks 未恰好覆盖 indexed+merged 单元：缺 {len(needed - covered)} 多 {len(covered - needed)}")
    if excluded_ids & covered:
        errors.append("excluded 单元进入了 chunks")
    duplicate_ids = {uid for uid, disp in disposition_of.items() if disp == "duplicate"}
    if duplicate_ids & covered:
        errors.append("duplicate 单元进入了 chunks")

    details = {
        "input_units": len(segments),
        "indexed": counts["indexed"],
        "excluded": counts["excluded"],
        "duplicate": counts["duplicate"],
        "merged": counts["merged"],
        "chunks": len(chunks),
        "excluded_rows": len(excluded_rows),
    }
    return _result(not errors, errors, details)


# ---------------------------------------------------------------------------
# provenance
# ---------------------------------------------------------------------------

def check_provenance(
    cleaned_dir: str | Path,
    corpus_dir: str | Path | None,
    manifest_path: str | Path,
    seed_path: str | Path | None = None,
) -> dict:
    """Re-read source files via the manifest; every locator must resolve 100 %."""
    directory = Path(cleaned_dir)
    missing = _missing_outputs(directory)
    if missing:
        return _result(False, [f"缺产出文件: {name}" for name in missing], {})
    errors: list[str] = []
    try:
        manifest = load_manifest(manifest_path)
    except Exception as exc:  # noqa: BLE001 - surfaced as a check error
        return _result(False, [f"manifest 读取失败: {exc}"], {})
    sources = manifest["sources"]
    cache = _SourceCache(Path(corpus_dir) if corpus_dir else None, sources)
    if cache.corpus_dir is None:
        return _result(False, ["provenance 需要可读的语料目录（--corpus 或 XINSHEN_CORPUS_DIR）"], {})

    segments = _jl(directory / "segments.jsonl")
    chunks = _jl(directory / "chunks.jsonl")
    excluded_rows = _jl(directory / "excluded.jsonl")

    segmap: dict[str, dict] = {}
    for index, segment in enumerate(segments):
        uid = segment.get("unit_id")
        label = f"segment {uid if uid else index}"
        sid = segment.get("source_id")
        if not isinstance(sid, str) or sid not in cache.sources:
            errors.append(f"{label}: source_id 不在清单: {sid}")
            continue
        source = cache.sources[sid]
        source_type = source.get("type", "")
        if uid in segmap:
            errors.append(f"{label}: unit_id 重复")
        segmap[uid] = segment
        expected_file = Path(resolve_source_rel(source)).name
        if segment.get("file") != expected_file:
            errors.append(f"{label}: file 应为 {expected_file}")
        locator = str(segment.get("locator") or "")
        if not locator.strip():
            errors.append(f"{label}: locator 为空")
        elif not _locator_form(source_type, locator):
            errors.append(f"{label}: locator 形式不符: {locator[:60]}")
        if not isinstance(segment.get("flags"), list):
            errors.append(f"{label}: flags 非数组")
        text_raw = segment.get("text_raw")
        if not isinstance(text_raw, str):
            errors.append(f"{label}: text_raw 非字符串")
            text_raw = ""
        raw_hash = str(segment.get("raw_hash") or "")
        if not HASH_RE.fullmatch(raw_hash):
            errors.append(f"{label}: raw_hash 形式不符")
        elif raw_hash != sha256_text(text_raw):
            errors.append(f"{label}: raw_hash≠sha256(text_raw)")
        _anchor_check(
            source_type, sid, locator, cache,
            text_raw=text_raw, require_text=True, errors=errors, label=label,
        )

    for row in excluded_rows:
        uid = row.get("unit_id")
        segment = segmap.get(uid)
        if segment is None:
            errors.append(f"excluded 行引用未知 unit {uid}")
            continue
        if segment.get("source_id") != row.get("source_id"):
            errors.append(f"excluded 行 source_id 与 segment 不一致 {uid}")
        if segment.get("locator") != row.get("locator"):
            errors.append(f"excluded 行 locator 与 segment 不一致 {uid}")
        if not str(row.get("reason") or "").strip():
            errors.append(f"excluded 行缺 reason {uid}")

    for index, chunk in enumerate(chunks):
        cid = chunk.get("chunk_id")
        label = f"chunk {cid if cid else index}"
        sid = chunk.get("source_id")
        if not isinstance(sid, str) or sid not in cache.sources:
            errors.append(f"{label}: source_id 不在清单: {sid}")
            continue
        source = cache.sources[sid]
        source_type = source.get("type", "")
        expected_file = Path(resolve_source_rel(source)).name
        if chunk.get("file") != expected_file:
            errors.append(f"{label}: file 应为 {expected_file}")
        locator = str(chunk.get("locator") or "")
        if not locator.strip():
            errors.append(f"{label}: locator 为空")
        elif not _locator_form(source_type, locator):
            errors.append(f"{label}: locator 形式不符: {locator[:60]}")
        if not isinstance(chunk.get("flags"), list):
            errors.append(f"{label}: flags 非数组")
        raw_hash = str(chunk.get("raw_hash") or "")
        if not HASH_RE.fullmatch(raw_hash):
            errors.append(f"{label}: raw_hash 形式不符")
        context_header = str(chunk.get("context_header") or "")
        if not context_header.strip():
            errors.append(f"{label}: context_header 为空")
        text_index = str(chunk.get("text_index") or "")
        if context_header and not text_index.startswith(context_header):
            errors.append(f"{label}: text_index 未以 context_header 开头")

        units = chunk.get("unit_ids")
        if not isinstance(units, list) or not units:
            errors.append(f"{label}: unit_ids 为空")
            continue
        unit_records = [segmap.get(uid) for uid in units]
        if any(record is None for record in unit_records):
            errors.append(f"{label}: unit_ids 含未知单元")
            continue
        if any(record.get("source_id") != sid for record in unit_records):
            errors.append(f"{label}: unit_ids 跨 source_id")
        if any(record.get("file") != chunk.get("file") for record in unit_records):
            errors.append(f"{label}: unit_ids 跨 file")
        if len(units) == 1:
            unit = unit_records[0]
            if chunk.get("text_raw") != unit.get("text_raw"):
                errors.append(f"{label}: 单单元 text_raw 与 segment 不一致")
            if chunk.get("raw_hash") != unit.get("raw_hash"):
                errors.append(f"{label}: 单单元 raw_hash 与 segment 不一致")
            if context_header and context_header in str(chunk.get("text_raw") or ""):
                errors.append(f"{label}: 单单元 text_raw 含 context_header")
            expected_index = context_header + "\n" + str(unit.get("text_index") or "")
            if text_index != expected_index:
                errors.append(f"{label}: text_index 与 segment 重建结果不一致")
        else:
            if chunk.get("text_raw") is not None:
                errors.append(f"{label}: 多单元 text_raw 应为 null")
            expected_hash = "sha256:" + hashlib.sha256(
                "|".join(str(record.get("raw_hash") or "") for record in unit_records).encode("utf-8")
            ).hexdigest()
            if chunk.get("raw_hash") != expected_hash:
                errors.append(f"{label}: 多单元 raw_hash 组合不符")
            expected_index = context_header + "\n" + "\n".join(
                str(record.get("text_index") or "") for record in unit_records
            )
            if text_index != expected_index:
                errors.append(f"{label}: text_index 与各单元重建结果不一致")
        _anchor_check(
            source_type, sid, locator, cache,
            text_raw=chunk.get("text_raw") if len(units) == 1 else None,
            require_text=(len(units) == 1), errors=errors, label=label,
        )

    valid_total = 0
    valid_hits = 0
    if seed_path and Path(seed_path).is_file():
        seed = json.loads(Path(seed_path).read_text(encoding="utf-8"))
        cases = seed.get("cases") if isinstance(seed, dict) else []
        for case in cases or []:
            if case.get("expected_verdict") != "valid":
                continue
            valid_total += 1
            citation = case.get("citation") or {}
            quote = normalize_for_match(citation.get("quote", ""))
            hit = False
            if quote:
                for segment in segments:
                    if (
                        segment.get("source_id") == citation.get("source_id")
                        and segment.get("file") == citation.get("file")
                        and quote in normalize_for_match(segment.get("text_raw", ""))
                    ):
                        hit = True
                        break
            if hit:
                valid_hits += 1
            else:
                errors.append(f"valid quote 未在 canonical text_raw 匹配: {case.get('id')}")
    details = {
        "segments": len(segments),
        "chunks": len(chunks),
        "valid_quotes": f"{valid_hits}/{valid_total}" if valid_total else "n/a",
    }
    if valid_total and valid_hits != valid_total:
        errors.append(f"valid quote 匹配 {valid_hits}/{valid_total}（应为全部命中）")
    return _result(not errors, errors, details)


# ---------------------------------------------------------------------------
# determinism
# ---------------------------------------------------------------------------

def _corpus_snapshot(corpus_dir: Path, manifest: dict) -> dict[str, str]:
    snapshot: dict[str, str] = {}
    for source in manifest["sources"]:
        relative = resolve_source_rel(source)
        path = corpus_dir / relative
        if path.is_file():
            snapshot[relative] = hashlib.sha256(path.read_bytes()).hexdigest()
    return snapshot


def check_determinism(
    cleaned_dir: str | Path,
    corpus_dir: str | Path | None,
    config_path: str | Path,
    manifest_path: str | Path,
) -> dict:
    """Re-run cleaning twice; outputs must be byte-identical and corpus read-only."""
    directory = Path(cleaned_dir)
    missing = _missing_outputs(directory)
    if missing:
        return _result(False, [f"缺产出文件: {name}" for name in missing], {})
    errors: list[str] = []
    manifest_text = (directory / "manifest.json").read_text(encoding="utf-8")
    if DATE_RE.search(manifest_text):
        errors.append("manifest.json 含日期/时间戳")
    if not corpus_dir or not Path(corpus_dir).is_dir():
        errors.append("determinism 需要可读的语料目录（--corpus 或 XINSHEN_CORPUS_DIR）")
        return _result(False, errors, {})
    try:
        manifest = load_manifest(manifest_path)
    except Exception as exc:  # noqa: BLE001 - surfaced as a check error
        errors.append(f"manifest 读取失败: {exc}")
        return _result(False, errors, {})
    corpus_path = Path(corpus_dir)
    before = _corpus_snapshot(corpus_path, manifest)
    try:
        with tempfile.TemporaryDirectory(prefix="cleaning-det-") as tmp:
            dir_a = Path(tmp) / "a"
            dir_b = Path(tmp) / "b"
            run_cleaning(corpus_path, manifest_path, config_path, dir_a)
            run_cleaning(corpus_path, manifest_path, config_path, dir_b)
            tree_a = tree_digest(dir_a)
            tree_b = tree_digest(dir_b)
            tree_clean = tree_digest(directory)
    except Exception as exc:  # noqa: BLE001 - surfaced as a check error
        errors.append(f"重跑清洗失败: {exc}")
        return _result(False, errors, {})
    after = _corpus_snapshot(corpus_path, manifest)
    if tree_a != tree_b:
        errors.append("两次重跑输出树哈希不一致")
    if tree_a != tree_clean:
        errors.append("data/cleaned 与重跑结果不一致")
    if before != after:
        errors.append("原语料在清洗前后哈希不一致（被写入）")
    details = {
        "files": len(tree_a),
        "tree_sha256": hashlib.sha256(json.dumps(tree_a, sort_keys=True).encode()).hexdigest(),
        "corpus_diff": sum(1 for key in set(before) | set(after) if before.get(key) != after.get(key)),
    }
    return _result(not errors, errors, details)


# ---------------------------------------------------------------------------
# hygiene
# ---------------------------------------------------------------------------

def _read_or_empty(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def _banned_word_hits_text(rel: str, text: str) -> list[str]:
    errors: list[str] = []
    lines = text.splitlines()
    for index, line in enumerate(lines):
        window = "\n".join(lines[max(0, index - 1): index + 2])
        if _MARK_RE.search(window):
            continue
        for word in _BANNED_WORDS:
            if word in line:
                errors.append(f"禁用词 {rel}: {word}")
    return errors


def _banned_word_hits_json(rel: str, text: str) -> list[str]:
    errors: list[str] = []
    try:
        data = json.loads(text)
    except ValueError:
        data = None
    if isinstance(data, dict) and isinstance(data.get("cases"), list):
        units = [json.dumps(case, ensure_ascii=False) for case in data["cases"]]
        units.append(
            json.dumps({key: value for key, value in data.items() if key != "cases"}, ensure_ascii=False)
        )
    else:
        units = [json.dumps(data, ensure_ascii=False)]
    for unit in units:
        if _MARK_RE.search(unit):
            continue
        for word in _BANNED_WORDS:
            if word in unit:
                errors.append(f"禁用词 {rel}: {word}")
    return errors


def _compliance_scan(repo_root: Path) -> tuple[int, list[str]]:
    errors: list[str] = []
    scanned = 0
    for relative_dir in _COMPLIANCE_DIRS:
        base = repo_root / relative_dir
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in _TEXT_SUFFIXES:
                continue
            scanned += 1
            rel = path.relative_to(repo_root).as_posix()
            text = path.read_text(encoding="utf-8", errors="ignore")
            if _LOCAL_PREFIX in text or _WIN_PATH_RE.search(text):
                errors.append(f"本机路径 {rel}")
            for match in _EMAIL_SCAN_RE.finditer(text):
                address = match.group(0)
                if address == "git" + "@" + "github.com" or address.endswith("@" + "users.noreply.github.com"):
                    continue
                errors.append(f"个人邮箱形状 {rel}")
            if _CRED_RE.search(text):
                errors.append(f"凭据/私钥形状 {rel}")
            if _XSEC_RE.search(text):
                errors.append(f"含 xsec_token 取值 {rel}")
            if path.suffix.lower() == ".json":
                errors.extend(_banned_word_hits_json(rel, text))
            else:
                errors.extend(_banned_word_hits_text(rel, text))
    return scanned, errors


def check_hygiene(
    cleaned_dir: str | Path,
    corpus_dir: str | Path | None,
    manifest_path: str | Path,
    repo_root: str | Path | None,
    seed_path: str | Path | None = None,
) -> dict:
    """Markers / PII / compliance / fixtures / gitignore hygiene checks."""
    directory = Path(cleaned_dir)
    if not (directory / "chunks.jsonl").is_file():
        return _result(False, ["缺产出文件: chunks.jsonl"], {})
    errors: list[str] = []
    chunks = _jl(directory / "chunks.jsonl")
    joined = "\n".join(str(chunk.get("text_index") or "") for chunk in chunks)

    marker_hits = 0
    for marker in FORBIDDEN_INDEX_MARKERS:
        hits = joined.count(marker)
        if hits:
            marker_hits += hits
            errors.append(f"chunk text_index 含页眉/元数据标记: {marker} ({hits})")
    email_hits = _EMAIL_SCAN_RE.findall(joined)
    if email_hits:
        errors.append(f"chunk text_index 含邮箱形状 {len(email_hits)} 处")
    if _XSEC_RE.search(joined):
        errors.append("chunk text_index 含 xsec_token 取值形状")

    corpus_markers_ok = False
    if corpus_dir and Path(corpus_dir).is_dir():
        corpus_path = Path(corpus_dir)
        try:
            manifest = load_manifest(manifest_path)
        except Exception as exc:  # noqa: BLE001 - surfaced as a check error
            errors.append(f"manifest 读取失败: {exc}")
            manifest = None
        if manifest is not None:
            transcripts = [s for s in manifest["sources"] if s.get("type") == "video_transcript"]
            notion_pages = [s for s in manifest["sources"] if s.get("type") == "notion_page"]
            transcript_hits = {
                marker: sum(
                    1 for s in transcripts
                    if marker in _read_or_empty(corpus_path / resolve_source_rel(s))
                )
                for marker in ("本地 Whisper", "原始音频见", "术语修复版")
            }
            notion_hits = {
                marker: sum(
                    1 for s in notion_pages
                    if marker in _read_or_empty(corpus_path / resolve_source_rel(s))
                )
                for marker in ("Notion page id:", "app 链接:")
            }
            if transcript_hits["本地 Whisper"] == 0 or notion_hits["Notion page id:"] == 0:
                errors.append(
                    "页眉标记自检失败（语料中找不到标记）: "
                    f"transcript={transcript_hits['本地 Whisper']} notion={notion_hits['Notion page id:']}"
                )
            for marker, count in transcript_hits.items():
                if count == 0:
                    errors.append(f"语料中找不到文字稿页眉标记: {marker}")
            for marker, count in notion_hits.items():
                if count == 0:
                    errors.append(f"语料中找不到 Notion 元数据标记: {marker}")
            corpus_markers_ok = all(transcript_hits.values()) and all(notion_hits.values())
    else:
        errors.append("hygiene 需要可读的语料目录（--corpus 或 XINSHEN_CORPUS_DIR）")

    scanned = 0
    fixture_files = 0
    repo: Path | None = Path(repo_root) if repo_root else None
    if repo is not None and repo.is_dir():
        scanned, compliance_errors = _compliance_scan(repo)
        errors.extend(compliance_errors)

        fixtures_root = repo / "tests" / "fixtures" / "cleaning"
        files = (
            sorted(p for p in fixtures_root.rglob("*") if p.is_file())
            if fixtures_root.is_dir()
            else []
        )
        fixture_files = len(files)
        if not files:
            errors.append("tests/fixtures/cleaning/ 为空或不存在")
        else:
            total = sum(p.stat().st_size for p in files)
            if total > _FIXTURE_MAX_BYTES:
                errors.append(f"tests/fixtures/cleaning/ 过大 {total} 字节")
            for path in files:
                rel = path.relative_to(repo).as_posix()
                if "@" in rel:
                    errors.append(f"fixture 路径含 @: {rel}")
                inner = path.relative_to(fixtures_root)
                for part in inner.parts[:-1]:
                    if part in _FIXTURE_FORBIDDEN_PARENTS:
                        errors.append(f"fixture 子目录名禁用: {part}")

        if (repo / ".git").exists():
            try:
                ignored = subprocess.run(
                    ["git", "check-ignore", "-q", "data/cleaned/chunks.jsonl"],
                    cwd=str(repo), capture_output=True, text=True,
                )
                if ignored.returncode != 0:
                    errors.append("data/cleaned/chunks.jsonl 未被 gitignore")
                listed = subprocess.run(
                    ["git", "ls-files", "-z"], cwd=str(repo), capture_output=True,
                )
                tracked = [f for f in listed.stdout.decode("utf-8", "ignore").split("\0") if f]
                for tracked_path in tracked:
                    if _TRACKED_BAD_RE.search(tracked_path):
                        errors.append(f"追踪了禁用路径 {tracked_path}")
            except OSError as exc:
                errors.append(f"git 检查失败: {exc}")
    else:
        errors.append("hygiene 需要仓库根目录以执行公开合规扫描")

    details = {
        "chunks": len(chunks),
        "marker_hits": marker_hits,
        "pii_hits": len(email_hits),
        "corpus_markers_ok": corpus_markers_ok,
        "compliance_scanned": scanned,
        "fixture_files": fixture_files,
    }
    return _result(not errors, errors, details)


# ---------------------------------------------------------------------------
# gaps
# ---------------------------------------------------------------------------

def check_gaps(report_path: str | Path) -> dict:
    """The report's ``## gaps`` section must register the known gaps."""
    path = Path(report_path)
    if not path.is_file():
        return _result(False, [f"report not found: {path}"], {})
    text = path.read_text(encoding="utf-8")
    match = GAPS_SECTION_RE.search(text)
    section = match.group(1) if match else ""
    if not section.strip():
        return _result(False, ["报告缺 ## gaps 节"], {})
    errors: list[str] = []
    for token in ("L24", "V08", "S01", "S03"):
        if token not in section:
            errors.append(f"gaps 缺 {token}")
    if "S02" not in section and not re.search(r"S01[–\-]S03", section):
        errors.append("gaps 缺 S02（或 S01–S03）")
    if "小红书" not in section:
        errors.append("gaps 缺 小红书")
    if not re.search(r"B站|bilibili", section, re.I):
        errors.append("gaps 缺 B站")
    if not GAPS_NEAR_RE.search(section):
        errors.append("gaps 缺 27 条旧稿引语")
    if "344" not in section or "69" not in section:
        errors.append("gaps 缺 Discord 纯符号 344 / 69")
    if not any("X" in line and re.search(r"(?<!\d)8(?!\d)", line) for line in section.splitlines()):
        errors.append("gaps 缺 X 仅 8 条")
    return _result(not errors, errors, {"gaps_len": len(section)})


# ---------------------------------------------------------------------------
# dispatcher
# ---------------------------------------------------------------------------

def run_check(
    name: str,
    *,
    cleaned_dir: str | Path,
    corpus_dir: str | Path | None,
    config_path: str | Path,
    manifest_path: str | Path,
    report_path: str | Path,
    repo_root: str | Path | None,
    seed_path: str | Path | None,
) -> dict:
    """Run a single named check and return ``{passed, errors, details, name}``."""
    if name == "determinism":
        result = check_determinism(cleaned_dir, corpus_dir, config_path, manifest_path)
    elif name == "provenance":
        result = check_provenance(cleaned_dir, corpus_dir, manifest_path, seed_path)
    elif name == "accounting":
        result = check_accounting(cleaned_dir)
    elif name == "hygiene":
        result = check_hygiene(cleaned_dir, corpus_dir, manifest_path, repo_root, seed_path)
    elif name == "gaps":
        result = check_gaps(report_path)
    else:
        result = _result(False, [f"未知检查项: {name}"], {})
    result["name"] = name
    return result


def run_checks(
    names: list[str] | tuple[str, ...],
    *,
    cleaned_dir: str | Path,
    corpus_dir: str | Path | None,
    config_path: str | Path,
    manifest_path: str | Path,
    report_path: str | Path,
    repo_root: str | Path | None,
    seed_path: str | Path | None,
) -> list[dict]:
    """Run checks in the requested order; ``all`` expands to the five checks in order."""
    ordered: list[str] = []
    for name in names:
        if name == "all":
            ordered.extend(CHECKS)
        else:
            ordered.append(name)
    return [
        run_check(
            name,
            cleaned_dir=cleaned_dir,
            corpus_dir=corpus_dir,
            config_path=config_path,
            manifest_path=manifest_path,
            report_path=report_path,
            repo_root=repo_root,
            seed_path=seed_path,
        )
        for name in ordered
    ]


def default_corpus_dir() -> str | None:
    """Return ``$XINSHEN_CORPUS_DIR`` when set and non-empty."""
    value = os.environ.get("XINSHEN_CORPUS_DIR", "").strip()
    return value or None


def format_result(result: dict) -> str:
    """Format one check result as a single status line."""
    name = result.get("name", "?")
    status = "PASS" if result.get("passed") else "FAIL"
    details = result.get("details") or {}
    detail_text = " ".join(f"{key}={value}" for key, value in details.items())
    line = f"verify {name}: {status}"
    if detail_text:
        line += f" ({detail_text})"
    return line
