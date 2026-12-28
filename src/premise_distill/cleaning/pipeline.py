"""Deterministic cleaning pipeline: manifest + corpus -> ``data/cleaned/``."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from premise_distill.cleaning.config import chitchat_patterns, compile_low_info, load_config
from premise_distill.cleaning.normalize import mask_link_tokens, scrub_markers, sha256_text
from premise_distill.cleaning.parse import (
    ParsedUnit,
    build_context_header,
    clean_label,
    parse_bilibili,
    parse_discord,
    parse_markdown_source,
    parse_transcript,
    parse_x,
    parse_xiaohongshu,
)

OUTPUT_FILES = ("segments.jsonl", "chunks.jsonl", "excluded.jsonl", "manifest.json")
MANIFEST_COUNT_KEYS = (
    "input_units",
    "indexed",
    "excluded",
    "duplicate",
    "merged",
    "chunks",
)
DISPOSITIONS = ("indexed", "excluded", "duplicate", "merged")


class CleaningError(RuntimeError):
    """Raised when inputs are missing or a source cannot be parsed."""


def load_manifest(manifest_path: str | Path) -> dict:
    path = Path(manifest_path)
    if not path.is_file():
        raise CleaningError(f"manifest not found: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    sources = data.get("sources")
    if not isinstance(sources, list) or not sources:
        raise CleaningError("manifest has no sources list")
    return data


def resolve_source_rel(source: dict) -> str:
    """Return the corpus-relative path of a manifest source."""
    raw = str(source.get("path") or "")
    prefix = "$XINSHEN_CORPUS_DIR/"
    if raw.startswith(prefix):
        raw = raw[len(prefix):]
    return raw


def load_duplicate_map(corpus_root: Path) -> dict[str, str]:
    """Map cut-session keys to full-session keys (e.g. V06 -> L03)."""
    mapping: dict[str, str] = {}
    candidates = [
        corpus_root.joinpath("distill_20261226", "dedupe", "duplicate_sessions.json"),
        corpus_root / "duplicate_sessions.json",
    ]
    for candidate in candidates:
        if not candidate.is_file():
            continue
        try:
            data = json.loads(candidate.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if isinstance(data, list):
            for item in data:
                if not isinstance(item, dict):
                    continue
                cut = str(item.get("cut") or "").strip()
                full = str(item.get("full") or "").strip()
                if cut and full and cut != full:
                    mapping[cut] = full
        break
    return mapping


def load_repair_times(corpus_root: Path) -> set[tuple[str, str]]:
    """Return ``(file_key, hh:mm:ss)`` pairs touched by the terminology repair log."""
    out: set[tuple[str, str]] = set()
    path = corpus_root.joinpath("distill_20261226", "repair_log.jsonl")
    if not path.is_file():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except ValueError:
            continue
        key = str(record.get("file") or "").strip()
        tc = str(record.get("time") or "").strip()
        if key and tc:
            out.add((key, tc))
    return out


def parse_sources(
    corpus_root: Path, manifest: dict, cfg: dict, repair_times: set[tuple[str, str]]
) -> list[tuple[dict, list[ParsedUnit]]]:
    """Parse every manifest source into atomic units (manifest order)."""
    parsed: list[tuple[dict, list[ParsedUnit]]] = []
    for source in manifest["sources"]:
        rel = resolve_source_rel(source)
        path = corpus_root / rel
        if not path.is_file():
            raise CleaningError(
                f"source file missing for {source.get('source_id')}: {rel}"
            )
        text = path.read_text(encoding="utf-8")
        raw_source = dict(source)
        raw_source["file"] = Path(rel).name
        stype = source.get("type")
        if stype == "video_transcript":
            units = parse_transcript(raw_source, text, repair_times)
        elif stype in ("textbook", "notion_page", "official_website"):
            units = parse_markdown_source(
                raw_source, text, cfg, notion=(stype == "notion_page")
            )
        elif stype == "discord_dedup":
            units = parse_discord(raw_source, text, int(cfg["max_chunk_chars"]))
        elif stype == "x_tweets":
            units = parse_x(raw_source, text)
        elif stype == "bilibili_dynamics":
            units = parse_bilibili(raw_source, text)
        elif stype == "xiaohongshu_notes":
            units = parse_xiaohongshu(raw_source, text)
        else:
            raise CleaningError(f"unsupported source type: {stype}")
        for unit in units:
            unit.text_index = mask_link_tokens(scrub_markers(unit.text_index))
        parsed.append((raw_source, units))
    return parsed


def classify_unit(
    unit: ParsedUnit,
    *,
    min_chars: int,
    chitchat: list[str],
    pure_symbols_re,
    pure_url_re,
) -> str | None:
    """Return an exclusion reason for a unit, or None when it is indexable."""
    if unit.force_excluded_reason:
        return unit.force_excluded_reason
    text = (unit.text_raw or "").strip()
    if not text:
        return "empty"
    if pure_url_re.match(text):
        return "low_info_url"
    if pure_symbols_re.match(text):
        return "low_info_symbols"
    if unit.source_type == "video_transcript" and any(p in text for p in chitchat):
        return "chitchat"
    if len(unit.text_index) < min_chars:
        return "too_short"
    return None


def _plan_chunks(
    candidates: list[dict],
    source_type: str,
    max_seg: int,
    max_chars: int,
    max_gap: int,
) -> list[list[dict]]:
    """Group candidate units into chunks (adjacent transcript units may merge)."""
    chunks: list[list[dict]] = []
    current: list[dict] = []
    for unit in candidates:
        if not current:
            current = [unit]
            continue
        prev = current[-1]
        body_chars = sum(len(item["text_index"]) for item in current)
        can_merge = (
            source_type == "video_transcript"
            and len(current) < max_seg
            and unit["_seq"] == prev["_seq"] + 1
            and unit["_time_seconds"] is not None
            and prev["_time_seconds"] is not None
            and unit["_time_seconds"] - prev["_time_seconds"] <= max_gap
            and body_chars + len(unit["text_index"]) <= max_chars
        )
        if can_merge:
            current.append(unit)
        else:
            chunks.append(current)
            current = [unit]
    if current:
        chunks.append(current)
    return chunks


def _make_chunk(
    source: dict,
    chunk_seq: int,
    units: list[dict],
) -> dict:
    sid = source["source_id"]
    file = source["file"]
    first, last = units[0], units[-1]
    if len(units) == 1:
        locator = first["locator"]
        raw_hash = first["raw_hash"]
        text_raw = first["text_raw"]
        context_header = first["_context_header"]
        body = first["text_index"]
    else:
        tc_first, tc_last = first["_timecode"], last["_timecode"]
        label = clean_label(source.get("title") or "")
        context_header = build_context_header(sid, label, f"{tc_first}–{tc_last}")
        locator = f"{file} [{tc_first}–{tc_last}] @char:0-{len(first['text_raw'])}"
        raw_hash = "sha256:" + hashlib.sha256(
            "|".join(unit["raw_hash"] for unit in units).encode("utf-8")
        ).hexdigest()
        text_raw = None
        body = "\n".join(unit["text_index"] for unit in units)
    flags = sorted({flag for unit in units for flag in unit["flags"]})
    return {
        "chunk_id": f"{sid}#c{chunk_seq:05d}",
        "source_id": sid,
        "file": file,
        "locator": locator,
        "raw_hash": raw_hash,
        "unit_ids": [unit["unit_id"] for unit in units],
        "text_raw": text_raw,
        "text_index": context_header + "\n" + body,
        "context_header": context_header,
        "flags": flags,
    }


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def _write_json(path: Path, obj: dict) -> None:
    path.write_text(
        json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def run_cleaning(
    corpus_root: str | Path,
    manifest_path: str | Path,
    config_path: str | Path,
    out_dir: str | Path,
) -> dict:
    """Run the full cleaning pipeline and write the four output files.

    Returns the manifest count mapping (also written to ``manifest.json``).
    """
    corpus_root = Path(corpus_root)
    out_dir = Path(out_dir)
    if not corpus_root.is_dir():
        raise CleaningError(f"corpus root not found: {corpus_root}")
    cfg = load_config(config_path)
    manifest = load_manifest(manifest_path)
    dup_map = load_duplicate_map(corpus_root)
    repair_times = load_repair_times(corpus_root)
    parsed = parse_sources(corpus_root, manifest, cfg, repair_times)

    min_chars = int(cfg["min_chars"])
    max_seg = int(cfg["max_segments_per_chunk"])
    max_chars = int(cfg["max_chunk_chars"])
    max_gap = int(cfg.get("max_time_gap_seconds", 120))
    chitchat = chitchat_patterns(cfg)
    pure_symbols_re, pure_url_re = compile_low_info(cfg)

    segments: list[dict] = []
    excluded_rows: list[dict] = []
    chunks: list[dict] = []
    counts = {"input_units": 0, "indexed": 0, "excluded": 0, "duplicate": 0, "merged": 0, "chunks": 0}

    for source, units in parsed:
        sid = source["source_id"]
        file = source["file"]
        source_type = source["type"]
        key = Path(file).stem
        dup_of = dup_map.get(key) if source_type == "video_transcript" else None

        working: list[dict] = []
        for seq, unit in enumerate(units, start=1):
            flags = list(unit.flags)
            reason: str | None = None
            if dup_of:
                flags.extend([f"duplicate_of:{dup_of}", "duplicate_cut"])
            else:
                reason = classify_unit(
                    unit,
                    min_chars=min_chars,
                    chitchat=chitchat,
                    pure_symbols_re=pure_symbols_re,
                    pure_url_re=pure_url_re,
                )
                if reason:
                    flags.append(f"excluded:{reason}")
            working.append(
                {
                    "unit_id": f"{sid}#{seq:05d}",
                    "source_id": sid,
                    "file": file,
                    "locator": unit.locator,
                    "raw_hash": sha256_text(unit.text_raw),
                    "text_raw": unit.text_raw,
                    "text_index": unit.text_index,
                    "flags": flags,
                    "disposition": "duplicate" if dup_of else ("excluded" if reason else "candidate"),
                    "_seq": seq,
                    "_time_seconds": unit.time_seconds,
                    "_timecode": unit.timecode,
                    "_context_header": unit.context_header,
                    "_reason": reason,
                }
            )

        candidates = [u for u in working if u["disposition"] == "candidate"]
        planned = _plan_chunks(candidates, source_type, max_seg, max_chars, max_gap)
        for chunk_seq, chunk_units in enumerate(planned, start=1):
            disposition = "indexed" if len(chunk_units) == 1 else "merged"
            for unit in chunk_units:
                unit["disposition"] = disposition
            chunks.append(_make_chunk(source, chunk_seq, chunk_units))

        for unit in working:
            if unit["disposition"] == "excluded":
                excluded_rows.append(
                    {
                        "unit_id": unit["unit_id"],
                        "source_id": sid,
                        "locator": unit["locator"],
                        "reason": unit["_reason"] or "excluded",
                    }
                )
            counts[unit["disposition"]] += 1
            segments.append(
                {
                    "unit_id": unit["unit_id"],
                    "source_id": sid,
                    "file": file,
                    "locator": unit["locator"],
                    "raw_hash": unit["raw_hash"],
                    "text_raw": unit["text_raw"],
                    "text_index": unit["text_index"],
                    "flags": unit["flags"],
                    "disposition": unit["disposition"],
                }
            )
        counts["input_units"] += len(working)

    counts["chunks"] = len(chunks)

    assert counts["input_units"] == len(segments)
    assert sum(counts[key] for key in DISPOSITIONS) == len(segments)

    out_dir.mkdir(parents=True, exist_ok=True)
    _write_jsonl(out_dir / "segments.jsonl", segments)
    _write_jsonl(out_dir / "chunks.jsonl", chunks)
    _write_jsonl(out_dir / "excluded.jsonl", excluded_rows)
    _write_json(out_dir / "manifest.json", {key: counts[key] for key in MANIFEST_COUNT_KEYS})
    return {key: counts[key] for key in MANIFEST_COUNT_KEYS}


def tree_digest(directory: str | Path) -> dict[str, str]:
    """Return ``{relative_path: sha256_hex}`` for every file under ``directory``."""
    root = Path(directory)
    out: dict[str, str] = {}
    for path in sorted(root.rglob("*")):
        if path.is_file():
            rel = path.relative_to(root).as_posix()
            out[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
    return out
