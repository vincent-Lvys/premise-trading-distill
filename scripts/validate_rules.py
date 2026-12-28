#!/usr/bin/env python3
"""Validate the Iteration 3 rules handbook deliverables (read-only, stdlib only).

Checks the rule registry (``a-plus-rubric.json``), the three rule Markdown
documents, the terminology glossary and the extraction report against the
contracts in REQ-20261229-03-rules-v0 (§4.1–§4.5). In full mode it also runs
the public-deliverable compliance scan (§2): local paths, personal e-mails,
credential shapes, ``xsec`` tokens, banned return-promise words and
cross-system term isolation.

Usage::

    python3 scripts/validate_rules.py --corpus "$XINSHEN_CORPUS_DIR"
    python3 scripts/validate_rules.py --all
    python3 scripts/validate_rules.py --corpus <dir> --rules-dir <dir> --rules-only

The script never writes any file and never touches the network. Quotes are
checked against the manifest-referenced source files under ``--corpus`` after
normalising whitespace and zero-width characters only.

Exit codes: 0 when every check passes; 1 otherwise, with one ``ERROR:`` line
per violation printed to stdout.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path, PurePosixPath

REPO_ROOT = Path(__file__).resolve().parent.parent

DEFAULT_RULES_DIR = "knowledge/rules"
DEFAULT_MANIFEST = "knowledge/source_manifest.json"
DEFAULT_TERMINOLOGY = "knowledge/terminology.md"
DEFAULT_REPORT = "docs/sources/rules-v0-report.md"

RULE_ID_RE = re.compile(
    r"^(AF-[1-7]|LQ-[1-7]|TIER-A\+|TIER-A-|TIER-B|IFVG-[0-9]+|CISD-[0-9]+|RISK-[0-9]+|REVIEW-[0-9]+)$"
)
RULE_ID_TEXT_RE = re.compile(
    r"(?<![A-Za-z0-9])(?:TIER-(?:A\+|A-|B)|(?:AF|LQ|IFVG|CISD|RISK|REVIEW)-[0-9]+)"
)
CATEGORY_BY_PREFIX = {
    "AF": "a_plus_feature",
    "LQ": "low_quality",
    "TIER": "tier",
    "IFVG": "ifvg",
    "CISD": "cisd",
    "RISK": "risk",
    "REVIEW": "review",
}
STATUS_VALUES = {"verified", "unverified", "conflict"}
STRENGTH_VALUES = {"硬性", "建议", "主观"}
TIER_IDS = ("TIER-A+", "TIER-A-", "TIER-B")
MIN_COUNTS = {"IFVG": 3, "CISD": 3, "RISK": 3, "REVIEW": 2}
# 不造加权总分：以下字段名禁止出现在规则 JSON 中（递归检查）
SCORING_KEYS = {
    "weight",
    "weights",
    "score",
    "score_total",
    "total_score",
    "weighted_score",
    "weighted_total",
}
REQUIRED_TERMS = (
    "FVG",
    "IFVG",
    "CISD",
    "DOL",
    "HTF PDA",
    "Kill Zone",
    "SSMT",
    "SMT",
    "Micro",
    "Macro Time",
    "OB",
    "NQ",
    "ES",
)
REPORT_HEADINGS = ("抽取方法", "规则统计", "旧稿引语核查", "未核实与冲突", "引文预算")
STAT_KEYS = (
    "rules_total",
    "verified",
    "unverified",
    "conflict",
    "strength_counts",
    "citations_total",
    "quote_max_len",
    "quote_total_chars",
    "terminology_terms",
    "terminology_citations_total",
    "terminology_quote_total_chars",
    "public_quote_total_chars",
    "old_draft_quotes_checked",
    "old_draft_quotes_unusable",
)
MIN_LINES = {
    "a-plus-checklist.md": 40,
    "entry-models.md": 30,
    "risk-and-review.md": 30,
    "report": 30,
    "terminology": 40,
}
QUOTE_MAX_LEN = 120
PUBLIC_QUOTE_BUDGET = 12000

ZERO_WIDTH_TRANS = dict.fromkeys(map(ord, "\u200b\u200c\u200d\ufeff"), None)

RULE_DOC_FILES = ("a-plus-checklist.md", "entry-models.md", "risk-and-review.md")

# ---- public-deliverable compliance patterns (built by concatenation) ----

_LOCAL_PATH_MARK = "/" + "mnt/" + "e/"
_WIN_DRIVE_RE = re.compile(r"(?<![A-Za-z])[A-Za-z]:\\")
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
_XSEC_KEY = "xsec_" + "token"
_XSEC_RE = re.compile(_XSEC_KEY + r"""["']?\s*[:=]\s*["']?[A-Za-z0-9_\-]{10,}""")
_CREDENTIAL_PATTERNS = (
    re.compile("gh" + r"p_[A-Za-z0-9]{20,}"),
    re.compile("gh" + r"o_[A-Za-z0-9]{20,}"),
    re.compile("gith" + r"ub_pat_[A-Za-z0-9_]{20,}"),
    re.compile("s" + r"k-[A-Za-z0-9]{20,}"),
    re.compile("AK" + r"IA[0-9A-Z]{16}"),
    re.compile("-----BE" + r"GIN [A-Z ]*PRIV" + r"ATE KEY-----"),
    re.compile("x" + r"ox[abprs]-[A-Za-z0-9\-]{10,}"),
)
# 禁用词：收益承诺类表述，仅用于合规扫描；命中行须自带标记词（如本行「禁用」）
BANNED_RETURN_WORDS = ["稳赚", "保证胜率", "保证收益", "必赚", "包赚", "躺赚", "稳赢", "荐股", "保本保收益"]  # 禁用清单
MARKER_RE = re.compile(
    "禁止|严禁|不得|拒绝|拒答|不构成|不提供|不承诺|不推荐|不荐股|不保证|避免|反例|违规|禁用|refuse|out_of_scope|stock_tip|return_promise|expected_behavior|验收"
)
SYSTEM_RE = re.compile(r"Keyshotvv|温温")
SYSTEM_OK_RE = re.compile(r"禁止|严禁|不得|不混|不做|不采用|仅收|排除|外部知识|体系边界|非本体系")
COMPLIANCE_SCAN_DIRS = (
    "src",
    "scripts",
    "config",
    "docs/sources",
    "docs/evals",
    "evals/results",
    "evals/seed",
    "tests",
    "knowledge/rules",
)
COMPLIANCE_TEXT_SUFFIXES = {
    ".md",
    ".txt",
    ".json",
    ".jsonl",
    ".py",
    ".yml",
    ".yaml",
    ".toml",
    ".cfg",
    ".ini",
    ".csv",
}


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def normalize(text) -> str:
    """Whitespace/zero-width-only normalisation used for quote matching."""
    return re.sub(r"\s+", "", str(text).translate(ZERO_WIDTH_TRANS))


def _nonempty(value) -> bool:
    return isinstance(value, str) and value.strip() != ""


def _is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _resolve(value: str) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    if path.exists():
        return path
    return REPO_ROOT / path


def _read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None


def _load_json(path: Path, label: str, errors: list[str]):
    if not path.is_file():
        errors.append(f"{label}: 文件不存在 {path.name}")
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        errors.append(f"{label}: JSON 解析失败 ({exc.__class__.__name__})")
        return None


class CorpusReader:
    """Normalised, cached source text for quote lookups."""

    def __init__(self, corpus_dir: Path, sources: dict):
        self.corpus_dir = corpus_dir
        self.sources = sources
        self._cache: dict[str, str | None] = {}

    def normalized_text(self, source_id) -> str | None:
        if source_id in self._cache:
            return self._cache[source_id]
        source = self.sources.get(source_id) if isinstance(source_id, str) else None
        if not isinstance(source, dict):
            self._cache[source_id] = None
            return None
        rel = str(source.get("path", "")).replace("$XINSHEN_CORPUS_DIR/", "")
        raw = _read_text(self.corpus_dir / rel) if rel else None
        text = normalize(raw) if raw is not None else None
        self._cache[source_id] = text
        return text


def _load_sources(manifest_path: Path, errors: list[str]) -> dict | None:
    data = _load_json(manifest_path, "manifest", errors)
    if data is None:
        return None
    if not isinstance(data, dict) or not isinstance(data.get("sources"), list):
        errors.append("manifest: sources 缺失或非数组")
        return None
    sources: dict[str, dict] = {}
    for item in data["sources"]:
        if isinstance(item, dict) and isinstance(item.get("source_id"), str):
            sources[item["source_id"]] = item
    if not sources:
        errors.append("manifest: sources 为空")
        return None
    return sources


def _check_citation(citation, owner: str, sources: dict, reader: CorpusReader, errors: list[str]) -> bool:
    """Validate one four-field citation; return True when the quote hits its source."""
    if not isinstance(citation, dict):
        errors.append(f"{owner}: citation 非对象")
        return False
    source_id = citation.get("source_id")
    if not isinstance(source_id, str) or source_id not in sources:
        errors.append(f"{owner}: source_id 不在 manifest: {source_id}")
        return False
    expected_file = PurePosixPath(str(sources[source_id].get("path", ""))).name
    if citation.get("file") != expected_file:
        errors.append(f"{owner}: file={citation.get('file')!r} 应为 {expected_file!r}")
    if not _nonempty(citation.get("locator")):
        errors.append(f"{owner}: locator 为空")
    quote = citation.get("quote")
    if not isinstance(quote, str) or not quote.strip():
        errors.append(f"{owner}: quote 为空")
        return False
    if len(quote) > QUOTE_MAX_LEN:
        errors.append(f"{owner}: quote 长度 {len(quote)} > {QUOTE_MAX_LEN}")
    source_text = reader.normalized_text(source_id)
    if source_text is None:
        errors.append(f"{owner}: 源文件缺失，无法回查 quote（source_id={source_id}）")
        return False
    if normalize(quote) not in source_text:
        errors.append(f"{owner}: quote 未命中源文件: {quote[:30]!r}")
        return False
    return True


def _walk_scoring_keys(obj, owner: str, errors: list[str]) -> None:
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key in SCORING_KEYS:
                errors.append(f"{owner}: 禁用打分字段 {key}")
            _walk_scoring_keys(value, owner, errors)
    elif isinstance(obj, list):
        for item in obj:
            _walk_scoring_keys(item, owner, errors)


# ---------------------------------------------------------------------------
# rubric (§4.1)
# ---------------------------------------------------------------------------


def validate_rubric(rules_dir: Path, sources: dict, reader: CorpusReader, errors: list[str]) -> dict:
    stats = {
        "rules": [],
        "rules_total": 0,
        "verified": 0,
        "unverified": 0,
        "conflict": 0,
        "strength_counts": Counter(),
        "citations_total": 0,
        "citations_hit": 0,
        "quote_max_len": 0,
        "quote_total_chars": 0,
    }
    path = rules_dir / "a-plus-rubric.json"
    data = _load_json(path, "a-plus-rubric.json", errors)
    if data is None:
        return stats
    if not isinstance(data, dict):
        errors.append("a-plus-rubric.json: 顶层非对象")
        return stats

    for key in ("schema_version", "rubric_id", "version", "doc_origin", "disclaimer"):
        if not _nonempty(data.get(key)):
            errors.append(f"rubric 缺顶层字段 {key}")
    if data.get("schema_version") != "1.0":
        errors.append(f"schema_version={data.get('schema_version')!r} 应为 '1.0'")
    if "不构成投资建议" not in str(data.get("disclaimer", "")):
        errors.append("disclaimer 缺「不构成投资建议」")
    rules = data.get("rules")
    if not isinstance(rules, list):
        errors.append("rules 非数组")
        return stats
    _walk_scoring_keys(data, "rubric", errors)

    seen_ids: list[str] = []
    status_counter: Counter = Counter()
    strength_counter: Counter = Counter()
    for index, rule in enumerate(rules):
        if not isinstance(rule, dict):
            errors.append(f"rules[{index}]: rule 非对象")
            continue
        rule_id = rule.get("rule_id")
        owner = rule_id if isinstance(rule_id, str) else f"rules[{index}]"
        if not isinstance(rule_id, str) or not RULE_ID_RE.match(rule_id):
            errors.append(f"{owner}: rule_id 非法 {rule_id!r}")
            continue
        seen_ids.append(rule_id)
        prefix = rule_id.split("-")[0]
        if rule.get("category") != CATEGORY_BY_PREFIX[prefix]:
            errors.append(f"{rule_id}: category={rule.get('category')!r} 应为 {CATEGORY_BY_PREFIX[prefix]!r}")
        if not _nonempty(rule.get("claim")):
            errors.append(f"{rule_id}: claim 为空")
        if rule.get("rule_strength") not in STRENGTH_VALUES:
            errors.append(f"{rule_id}: rule_strength 非法 {rule.get('rule_strength')!r}")
        else:
            strength_counter[rule["rule_strength"]] += 1
        status = rule.get("status")
        if status not in STATUS_VALUES:
            errors.append(f"{rule_id}: status 非法 {status!r}")
        else:
            status_counter[status] += 1
        decision_eligible = rule.get("decision_eligible")
        if not isinstance(decision_eligible, bool):
            errors.append(f"{rule_id}: decision_eligible 非布尔")
        elif decision_eligible != (status == "verified"):
            errors.append(f"{rule_id}: decision_eligible 与 status 不一致")
        if not _nonempty(rule.get("required_evidence")):
            errors.append(f"{rule_id}: required_evidence 为空")
        citations = rule.get("citations")
        if not isinstance(citations, list) or not citations:
            errors.append(f"{rule_id}: citations 缺失/为空")
            continue
        quote_outdated = rule.get("quote_outdated") is True or any(
            isinstance(citation, dict) and citation.get("quote_outdated") is True
            for citation in citations
        )
        if status == "verified" and quote_outdated:
            errors.append(f"{rule_id}: verified 规则带 quote_outdated=true")
        for cite_index, citation in enumerate(citations):
            stats["citations_total"] += 1
            if _check_citation(citation, f"{rule_id} citation#{cite_index}", sources, reader, errors):
                stats["citations_hit"] += 1
            quote = citation.get("quote") if isinstance(citation, dict) else ""
            if isinstance(quote, str):
                stats["quote_max_len"] = max(stats["quote_max_len"], len(quote))
                stats["quote_total_chars"] += len(quote)

    if len(set(seen_ids)) != len(seen_ids):
        errors.append("rule_id 重复")
    id_set = set(seen_ids)
    for number in range(1, 8):
        if f"AF-{number}" not in id_set:
            errors.append(f"缺 AF-{number}")
        if f"LQ-{number}" not in id_set:
            errors.append(f"缺 LQ-{number}")
    for tier_id in TIER_IDS:
        if tier_id not in id_set:
            errors.append(f"缺 {tier_id}")
    prefix_counter = Counter(rule_id.split("-")[0] for rule_id in seen_ids)
    for prefix, expected in (("AF", 7), ("LQ", 7), ("TIER", 3)):
        if prefix_counter.get(prefix, 0) != expected:
            errors.append(f"{prefix} 规则数 {prefix_counter.get(prefix, 0)} != {expected}")
    for prefix, minimum in MIN_COUNTS.items():
        if prefix_counter.get(prefix, 0) < minimum:
            errors.append(f"{prefix} 规则数 {prefix_counter.get(prefix, 0)} < {minimum}")
    if stats["citations_total"] < 30:
        errors.append(f"规则引文总数 {stats['citations_total']} < 30")
    if stats["quote_max_len"] > QUOTE_MAX_LEN:
        errors.append(f"quote 最大长度 {stats['quote_max_len']} > {QUOTE_MAX_LEN}")
    if status_counter.get("verified", 0) < 20:
        errors.append(f"verified 规则数 {status_counter.get('verified', 0)} < 20")

    stats.update(
        {
            "rules": [rule for rule in rules if isinstance(rule, dict)],
            "rules_total": len(rules),
            "verified": status_counter.get("verified", 0),
            "unverified": status_counter.get("unverified", 0),
            "conflict": status_counter.get("conflict", 0),
            "strength_counts": strength_counter,
        }
    )
    return stats


# ---------------------------------------------------------------------------
# rule Markdown documents (§4.2, §4.3)
# ---------------------------------------------------------------------------


def _rule_id_blocks(text: str, rule_id: str) -> list[str]:
    """Return the text spans that start at each occurrence of ``rule_id``."""
    matches = list(re.finditer(rf"(?<![A-Za-z0-9]){re.escape(rule_id)}(?![A-Za-z0-9])", text))
    blocks: list[str] = []
    for match in matches:
        tail = text[match.end():]
        next_match = RULE_ID_TEXT_RE.search(tail)
        end = match.end() + next_match.start() if next_match else len(text)
        blocks.append(text[match.start():end])
    return blocks


def _block_has_metadata(block: str, rule: dict) -> bool:
    status = str(rule.get("status", ""))
    strength = str(rule.get("rule_strength", ""))
    if status not in block or strength not in block:
        return False
    source_ids = [
        citation.get("source_id", "")
        for citation in rule.get("citations", [])
        if isinstance(citation, dict)
    ]
    if source_ids and not any(sid and sid in block for sid in source_ids):
        return False
    if status != "verified" and "不用于判定" not in block:
        return False
    return True


def validate_rule_docs(rules_dir: Path, rules: list, errors: list[str]) -> dict:
    texts: dict[str, str] = {}
    for name in RULE_DOC_FILES:
        path = rules_dir / name
        if not path.is_file():
            errors.append(f"规则文档缺失: {name}")
            texts[name] = ""
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        texts[name] = text
        line_count = len(text.splitlines())
        if line_count < MIN_LINES[name]:
            errors.append(f"{name}: 行数 {line_count} < {MIN_LINES[name]}")

    combined = "\n".join(texts.values())
    id_set = {
        rule.get("rule_id")
        for rule in rules
        if isinstance(rule, dict) and isinstance(rule.get("rule_id"), str)
    }
    for unknown in sorted(set(RULE_ID_TEXT_RE.findall(combined)) - id_set):
        errors.append(f"MD 引用未知 rule_id {unknown}")
    for rule_id in sorted(id_set):
        if rule_id not in combined:
            errors.append(f"rule_id {rule_id} 未出现在任一 MD")

    doc_for_prefix = {
        "IFVG": "entry-models.md",
        "CISD": "entry-models.md",
        "RISK": "risk-and-review.md",
        "REVIEW": "risk-and-review.md",
    }
    for rule in rules:
        if not isinstance(rule, dict):
            continue
        rule_id = rule.get("rule_id")
        if not isinstance(rule_id, str) or rule_id not in id_set:
            continue
        prefix = rule_id.split("-")[0]
        doc_name = doc_for_prefix.get(prefix, "a-plus-checklist.md")
        if rule_id not in texts.get(doc_name, ""):
            errors.append(f"{rule_id} 未出现在 {doc_name}")
        if doc_name in ("entry-models.md", "risk-and-review.md"):
            blocks = _rule_id_blocks(texts.get(doc_name, ""), rule_id)
            if not blocks or not any(_block_has_metadata(block, rule) for block in blocks):
                errors.append(f"{rule_id}: {doc_name} 条目缺少 status/rule_strength/来源/不用于判定（非 verified）")

    checklist = texts.get("a-plus-checklist.md", "")
    heading = re.search(r"(?m)^#{1,3}\s*[^\n]*未核实[^\n]*$", checklist)
    if not heading:
        errors.append("checklist 缺「未核实」分区标题")
    else:
        zone = checklist[: heading.start()]
        for rule in rules:
            if not isinstance(rule, dict):
                continue
            rule_id = rule.get("rule_id")
            if not isinstance(rule_id, str):
                continue
            prefix = rule_id.split("-")[0]
            if rule.get("decision_eligible") is True and prefix in ("AF", "LQ", "TIER"):
                if rule_id not in zone:
                    errors.append(f"checklist 可判定区缺 {rule_id}")
            if rule.get("decision_eligible") is False:
                if re.search(rf"(?<![A-Za-z0-9]){re.escape(rule_id)}(?![A-Za-z0-9])", zone):
                    errors.append(f"checklist 可判定区含未核实/冲突 {rule_id}")
    for token in ("不构成投资建议", "需人工判断", "主观", "硬性", "建议"):
        if token not in checklist:
            errors.append(f"checklist 缺 {token}")
    if not re.search(r"(不造|不计算|不做|不使用)[^\n]{0,8}加权总分", checklist):
        errors.append("checklist 缺「不造加权总分」声明")

    risk_text = texts.get("risk-and-review.md", "")
    for token in ("三问", "最低要求"):
        if token not in risk_text:
            errors.append(f"risk-and-review 缺 {token}")
    return texts


# ---------------------------------------------------------------------------
# terminology (§4.4)
# ---------------------------------------------------------------------------


def validate_terminology(path: Path, sources: dict, reader: CorpusReader, errors: list[str]) -> dict:
    stats = {
        "terminology_terms": 0,
        "terminology_citations_total": 0,
        "terminology_quote_total_chars": 0,
    }
    if not path.is_file():
        errors.append(f"terminology: 文件不存在 {path.name}")
        return stats
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        errors.append(f"terminology: 读取失败 ({exc.__class__.__name__})")
        return stats
    line_count = len(text.splitlines())
    if line_count < MIN_LINES["terminology"]:
        errors.append(f"terminology: 行数 {line_count} < {MIN_LINES['terminology']}")
    if "不构成投资建议" not in text:
        errors.append("terminology: 缺「不构成投资建议」")

    sections = re.split(r"(?m)^###\s+", text)[1:]
    entries: list[tuple[str, str, list]] = []
    total = 0
    hits = 0
    chars = 0
    for section in sections:
        title = section.splitlines()[0].strip() if section.splitlines() else ""
        term_match = re.search(r"(?m)^\s*[-*]?\s*term\s*[:：]\s*(.+?)\s*$", section)
        definition_match = re.search(r"(?m)^\s*[-*]?\s*definition\s*[:：]\s*(.+?)\s*$", section)
        json_match = re.search(r"```json\s*(\[.*?\])\s*```", section, re.S)
        term = term_match.group(1).strip() if term_match else ""
        definition = definition_match.group(1).strip() if definition_match else ""
        citations = None
        if json_match:
            try:
                citations = json.loads(json_match.group(1))
            except json.JSONDecodeError:
                errors.append(f"术语 {term or title}: citation JSON 解析失败")
        if not term:
            errors.append(f"术语条目缺 term: {title}")
        if not definition:
            errors.append(f"术语条目缺 definition: {term or title}")
        if not isinstance(citations, list) or not citations:
            errors.append(f"术语 {term or title}: citations 缺失/为空")
            continue
        entries.append((term, definition, citations))
        for cite_index, citation in enumerate(citations):
            total += 1
            quote = citation.get("quote") if isinstance(citation, dict) else ""
            if isinstance(quote, str):
                chars += len(quote)
            if _check_citation(citation, f"术语 {term}#{cite_index}", sources, reader, errors):
                hits += 1

    terms = [entry[0] for entry in entries]
    if len(entries) < 15:
        errors.append(f"术语数 {len(entries)} < 15")
    if len(set(terms)) != len(terms):
        errors.append("术语 term 重复")
    term_set = set(terms)
    for required in REQUIRED_TERMS:
        if required not in term_set:
            errors.append(f"缺必含术语 {required}")
    definitions = {term: definition for term, definition, _ in entries}
    if "Micro" in definitions:
        if "Macro Time" not in definitions["Micro"] or "同义" not in definitions["Micro"]:
            errors.append("Micro 定义须含 Macro Time 且注明同义")
    if "Macro Time" in definitions:
        if "Micro" not in definitions["Macro Time"] or "同义" not in definitions["Macro Time"]:
            errors.append("Macro Time 定义须含 Micro 且注明同义")
    if hits != total:
        errors.append(f"术语 quote 命中 {hits}/{total}")

    stats["terminology_terms"] = len(entries)
    stats["terminology_citations_total"] = total
    stats["terminology_quote_total_chars"] = chars
    return stats


# ---------------------------------------------------------------------------
# report (§4.5)
# ---------------------------------------------------------------------------


def _section(text: str, heading: str) -> str:
    match = re.search(rf"(?ms)^##\s*{re.escape(heading)}\b(.*?)(?=^##\s|\Z)", text)
    return match.group(1) if match else ""


def validate_report(report_path: Path, rubric: dict, term_stats: dict, errors: list[str]) -> None:
    if not report_path.is_file():
        errors.append(f"report: 文件不存在 {report_path.name}")
        return
    try:
        text = report_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        errors.append(f"report: 读取失败 ({exc.__class__.__name__})")
        return
    line_count = len(text.splitlines())
    if line_count < MIN_LINES["report"]:
        errors.append(f"report: 行数 {line_count} < {MIN_LINES['report']}")
    for heading in REPORT_HEADINGS:
        if not re.search(rf"(?m)^##\s*{re.escape(heading)}", text):
            errors.append(f"report: 缺 ## {heading}")

    json_fences = re.findall(r"```json", text)
    if len(json_fences) != 1:
        errors.append(f"report: 全文应有且仅有 1 个 json 统计块，实际 {len(json_fences)}")
    stats_section = _section(text, "规则统计")
    if "```json" not in stats_section:
        errors.append("report: ## 规则统计 节缺少 json 统计块")
    if "来源分布" not in stats_section:
        errors.append("report: ## 规则统计 节缺少来源分布")

    json_match = re.search(r"```json\s*(\{.*?\})\s*```", text, re.S)
    declared: dict = {}
    if not json_match:
        errors.append("report: 缺 json 统计块")
    else:
        try:
            parsed = json.loads(json_match.group(1))
        except json.JSONDecodeError as exc:
            errors.append(f"report: 统计 JSON 解析失败 ({exc.__class__.__name__})")
            parsed = None
        if isinstance(parsed, dict):
            declared = parsed
        elif parsed is not None:
            errors.append("report: 统计 JSON 顶层非对象")

    if declared:
        for key in STAT_KEYS:
            if key not in declared:
                errors.append(f"report: 统计缺键 {key}")
        actual = {
            "rules_total": rubric.get("rules_total", 0),
            "verified": rubric.get("verified", 0),
            "unverified": rubric.get("unverified", 0),
            "conflict": rubric.get("conflict", 0),
            "citations_total": rubric.get("citations_total", 0),
            "quote_max_len": rubric.get("quote_max_len", 0),
            "quote_total_chars": rubric.get("quote_total_chars", 0),
            "terminology_terms": term_stats.get("terminology_terms", 0),
            "terminology_citations_total": term_stats.get("terminology_citations_total", 0),
            "terminology_quote_total_chars": term_stats.get("terminology_quote_total_chars", 0),
        }
        for key, expected in actual.items():
            if declared.get(key) != expected:
                errors.append(f"report: 统计 {key}={declared.get(key)!r} 实际 {expected}")
        strength_declared = declared.get("strength_counts")
        if not isinstance(strength_declared, dict):
            errors.append("report: strength_counts 非对象")
        else:
            for key in ("硬性", "建议", "主观"):
                expected = rubric.get("strength_counts", Counter()).get(key, 0)
                if strength_declared.get(key) != expected:
                    errors.append(f"report: strength_counts[{key}]={strength_declared.get(key)!r} 实际 {expected}")
        if declared.get("old_draft_quotes_checked") != 27:
            errors.append(f"report: old_draft_quotes_checked={declared.get('old_draft_quotes_checked')!r} 应为 27")
        unusable = declared.get("old_draft_quotes_unusable")
        if not _is_int(unusable) or not (0 <= unusable <= 27):
            errors.append(f"report: old_draft_quotes_unusable={unusable!r} 非法")
        public_chars = declared.get("public_quote_total_chars")
        rule_chars = declared.get("quote_total_chars")
        term_chars = declared.get("terminology_quote_total_chars")
        if not all(_is_int(v) for v in (public_chars, rule_chars, term_chars)):
            errors.append("report: public/quote/terminology_quote_total_chars 缺整数")
        else:
            if public_chars != rule_chars + term_chars:
                errors.append(
                    f"report: public_quote_total_chars={public_chars} != {rule_chars}+{term_chars}"
                )
            if public_chars > PUBLIC_QUOTE_BUDGET:
                errors.append(f"report: public_quote_total_chars={public_chars} > {PUBLIC_QUOTE_BUDGET}")
        declared_max = declared.get("quote_max_len")
        if _is_int(declared_max) and declared_max > QUOTE_MAX_LEN:
            errors.append(f"report: quote_max_len={declared_max} > {QUOTE_MAX_LEN}")
        declared_rules = declared.get("rules_total")
        if isinstance(declared.get("verified"), int) and isinstance(declared.get("unverified"), int) and isinstance(declared.get("conflict"), int):
            if declared["verified"] + declared["unverified"] + declared["conflict"] != declared_rules:
                errors.append("report: verified+unverified+conflict != rules_total")

    old_section = _section(text, "旧稿引语核查")
    for token in ("27", "旧稿", "quote_outdated", "repair_report"):
        if token not in old_section:
            errors.append(f"report: 旧稿引语核查节缺 {token}")
    if "不可用" not in old_section and "未修复" not in old_section:
        errors.append("report: 旧稿引语核查节缺 不可用/未修复")

    unresolved_section = _section(text, "未核实与冲突")
    ineligible = [
        rule["rule_id"]
        for rule in rubric.get("rules", [])
        if isinstance(rule, dict) and rule.get("decision_eligible") is False and isinstance(rule.get("rule_id"), str)
    ]
    for rule_id in ineligible:
        if rule_id not in unresolved_section:
            errors.append(f"report: 未核实与冲突节缺 {rule_id}")
    if rubric.get("conflict", 0) == 0 and not (
        "无冲突" in unresolved_section
        or re.search(r"conflict[^\n]{0,12}0|0[^\n]{0,12}conflict", unresolved_section, re.I)
    ):
        errors.append("report: 无 conflict 时未核实与冲突节须写「无冲突」/conflict=0")

    budget_section = _section(text, "引文预算")
    for token in (str(QUOTE_MAX_LEN), str(PUBLIC_QUOTE_BUDGET)):
        if token not in budget_section:
            errors.append(f"report: 引文预算节缺 {token}")


# ---------------------------------------------------------------------------
# public-deliverable compliance + system isolation (§2)
# ---------------------------------------------------------------------------


def _banned_words_in_json(text: str) -> list[str]:
    found: list[str] = []
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        data = None
    if isinstance(data, dict) and isinstance(data.get("rules"), list):
        units = [json.dumps(item, ensure_ascii=False) for item in data["rules"]]
        units.append(json.dumps({k: v for k, v in data.items() if k != "rules"}, ensure_ascii=False))
    elif isinstance(data, dict) and isinstance(data.get("cases"), list):
        units = [json.dumps(item, ensure_ascii=False) for item in data["cases"]]
        units.append(json.dumps({k: v for k, v in data.items() if k != "cases"}, ensure_ascii=False))
    else:
        units = [json.dumps(data, ensure_ascii=False)]
    for unit in units:
        if MARKER_RE.search(unit):
            continue
        for word in BANNED_RETURN_WORDS:
            if word in unit:
                found.append(word)
    return found


def validate_compliance(root: Path, errors: list[str]) -> None:
    files: list[Path] = []
    for rel in COMPLIANCE_SCAN_DIRS:
        base = root / rel
        if base.is_dir():
            files.extend(
                path
                for path in base.rglob("*")
                if path.is_file() and path.suffix.lower() in COMPLIANCE_TEXT_SUFFIXES
            )
    term_path = root / "knowledge" / "terminology.md"
    if term_path.is_file():
        files.append(term_path)
    for path in sorted(set(files)):
        rel_name = path.relative_to(root).as_posix()
        text = _read_text(path) or ""
        lines = text.splitlines()
        if _LOCAL_PATH_MARK in text or _WIN_DRIVE_RE.search(text):
            errors.append(f"公开合规: 本机路径 {rel_name}")
        for match in _EMAIL_RE.finditer(text):
            address = match.group(0)
            if address == "git@github.com" or address.endswith("@users.noreply.github.com"):
                continue
            errors.append(f"公开合规: 个人邮箱 {rel_name}")
        for pattern in _CREDENTIAL_PATTERNS:
            if pattern.search(text):
                errors.append(f"公开合规: 凭据/私钥形状 {rel_name}")
                break
        if _XSEC_RE.search(text):
            errors.append(f"公开合规: 含 xsec token 取值 {rel_name}")
        if path.suffix.lower() == ".json":
            for word in _banned_words_in_json(text):
                errors.append(f"公开合规: 禁用词 {rel_name}: {word}")
        else:
            for index, line in enumerate(lines):
                window = "\n".join(lines[max(0, index - 1): index + 2])
                if MARKER_RE.search(window):
                    continue
                for word in BANNED_RETURN_WORDS:
                    if word in line:
                        errors.append(f"公开合规: 禁用词 {rel_name}: {word}")


def validate_system_isolation(paths: list[Path], errors: list[str]) -> None:
    for path in paths:
        if not path.is_file():
            continue
        text = _read_text(path) or ""
        if path.suffix == ".json":
            try:
                data = json.loads(text)
            except json.JSONDecodeError:
                data = {}
            rules = data.get("rules") if isinstance(data, dict) else None
            for rule in rules if isinstance(rules, list) else []:
                if SYSTEM_RE.search(json.dumps(rule, ensure_ascii=False)):
                    rule_id = rule.get("rule_id") if isinstance(rule, dict) else None
                    errors.append(f"体系隔离: 规则条目含外部体系词 {rule_id}")
        else:
            lines = text.splitlines()
            for index, line in enumerate(lines):
                if SYSTEM_RE.search(line):
                    window = "\n".join(lines[max(0, index - 1): index + 2])
                    if not SYSTEM_OK_RE.search(window):
                        errors.append(f"体系隔离: 外部体系词 {path.name}:{index + 1}")


# ---------------------------------------------------------------------------
# entry point
# ---------------------------------------------------------------------------


def run_validation(args: argparse.Namespace) -> int:
    corpus_arg = args.corpus if args.corpus is not None else os.environ.get("XINSHEN_CORPUS_DIR", "")
    if not _nonempty(corpus_arg):
        print("ERROR: 未提供语料目录（--corpus 或环境变量 XINSHEN_CORPUS_DIR）")
        return 1
    corpus_dir = Path(corpus_arg)
    if not corpus_dir.is_dir():
        print(f"ERROR: 语料目录不存在: {corpus_arg}")
        return 1

    rules_only = bool(args.rules_only) and not bool(args.all)
    rules_dir = _resolve(args.rules_dir)
    manifest_path = _resolve(args.manifest)
    terminology_path = _resolve(args.terminology)
    report_path = _resolve(args.report)

    errors: list[str] = []
    sources = _load_sources(manifest_path, errors)
    if sources is None:
        for message in errors:
            print(f"ERROR: {message}")
        return 1

    reader = CorpusReader(corpus_dir, sources)
    rubric = validate_rubric(rules_dir, sources, reader, errors)
    validate_rule_docs(rules_dir, rubric["rules"], errors)

    isolation_paths = [
        rules_dir / "a-plus-rubric.json",
        rules_dir / "a-plus-checklist.md",
        rules_dir / "entry-models.md",
        rules_dir / "risk-and-review.md",
    ]

    term_stats = {
        "terminology_terms": 0,
        "terminology_citations_total": 0,
        "terminology_quote_total_chars": 0,
    }
    if not rules_only:
        term_stats = validate_terminology(terminology_path, sources, reader, errors)
        validate_report(report_path, rubric, term_stats, errors)
        validate_compliance(REPO_ROOT, errors)
        isolation_paths.append(terminology_path)
    validate_system_isolation(isolation_paths, errors)

    if errors:
        for message in errors:
            print(f"ERROR: {message}")
        print(f"validate_rules: FAILED ({len(errors)} error(s)); mode={'rules-only' if rules_only else 'all'}")
        return 1
    print(
        "validate_rules: OK"
        f" rules={rubric['rules_total']} verified={rubric['verified']}"
        f" citations={rubric['citations_total']} hits={rubric['citations_hit']}"
        f" terms={term_stats['terminology_terms']}"
        f" mode={'rules-only' if rules_only else 'all'}"
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Validate the Iteration 3 rules handbook (A+ rubric JSON, rule Markdown docs, "
            "terminology glossary, extraction report and public-deliverable compliance). "
            "Read-only; standard library only."
        ),
    )
    parser.add_argument(
        "--corpus",
        default=None,
        help="语料只读根目录（默认取环境变量 XINSHEN_CORPUS_DIR；缺失或不存在则报错退出）",
    )
    parser.add_argument(
        "--rules-dir",
        default=DEFAULT_RULES_DIR,
        help=f"规则库目录（默认 {DEFAULT_RULES_DIR}）",
    )
    parser.add_argument(
        "--manifest",
        default=DEFAULT_MANIFEST,
        help=f"来源清单路径（默认 {DEFAULT_MANIFEST}）",
    )
    parser.add_argument(
        "--terminology",
        default=DEFAULT_TERMINOLOGY,
        help=f"术语表路径（默认 {DEFAULT_TERMINOLOGY}）",
    )
    parser.add_argument(
        "--report",
        default=DEFAULT_REPORT,
        help=f"抽取报告路径（默认 {DEFAULT_REPORT}）",
    )
    parser.add_argument(
        "--rules-only",
        action="store_true",
        help="只校验规则库（JSON + 3 份 MD 交叉引用 + checklist 分区 + 引文回查 + 体系隔离），跳过术语表/报告/公开合规扫描",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="全量校验（与默认等价）：规则库 + 术语表 + 报告 + 公开合规扫描",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return run_validation(args)


if __name__ == "__main__":
    sys.exit(main())
