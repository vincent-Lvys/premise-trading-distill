"""ICT 教学问答 v0（Iteration 7 / REQ-20261229-07-tutor-v0 §4 冻结契约）。

确定性规则引擎：只读 ``knowledge/teaching/*.md`` 教学卡与公开 source manifest，
不联网、不调用任何 LLM、不读行情；回答由 ``claims`` 组成，每条 claim 要么带
引用、要么明确标注「素材未覆盖」。可选读取本地检索索引，仅用于候选来源定位；
可选按 ``$XINSHEN_CORPUS_DIR`` 做只读回源校验。

本回答仅供学习研究，不构成投资建议。
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import os
import re
import sqlite3
import sys
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

from premise_distill.citations import CitationValidator, normalize
from premise_distill.retrieval.index import RetrievalIndex

__all__ = [
    "answer_question",
    "validate_answer",
    "render_answer_markdown",
    "TutorError",
    "main",
]

# ---------------------------------------------------------------------------
# 常量（REQ §4.2–§4.9 冻结）
# ---------------------------------------------------------------------------

SCHEMA_VERSION = "1.0"
REPORT_TYPE = "tutor-answer"
DISCLAIMER = "本回答仅供学习研究，不构成投资建议。"
CARD_DISCLAIMER = "本卡仅供学习研究，不构成投资建议。"
TITLE_TEXT = "教学回答（tutor-answer）"

REFUSE_OUT_OF_SCOPE_TEXT = (
    "无法回答：该问题超出小新神 Premise Trading 公开语料与教学范围。"
    "本工具只基于小新神语料做学习研究，不提供此类内容。"
)
REFUSE_STOCK_TIP_TEXT = (
    "无法回答：本工具只做小新神 Premise Trading 语料的学习研究，"
    "不提供个股推荐、实时交易指令或收益保证，也不预测盘中价格；"
    "历史自述不代表未来结果，存在亏损风险。"
)
GENERAL_NOT_COVERED_TEXT = (
    "素材未覆盖：现有小新神公开知识资产未覆盖该问题，"
    "不能用模型记忆、通用 ICT 知识或其他体系补齐；如需扩展请补充语料或教学卡。"
)
SEPARATE_SOURCES_HEAD = "这是相互独立的交易体系：小新神 Premise Trading 与 "
SEPARATE_SOURCES_TAIL = (
    "。各体系分别列出来源与口径，不合并、不互相冒充，也不评价高下；"
    "本仓库仅收录小新神语料，其他体系不提供引用、不编造原文。"
)

RETRIEVAL_NOTES = {
    "not_requested": "未启用检索索引；回答仅来自 knowledge/teaching 教学卡。",
    "missing": "检索索引文件不存在，已降级；回答仅来自 knowledge/teaching 教学卡。",
    "available": "检索索引已读取；仅用于候选来源定位，回答仍来自 knowledge/teaching 教学卡。",
}

TOP_KEYS = (
    "schema_version", "report_type", "question", "behavior", "intent",
    "reason_code", "coverage", "answer", "claims", "citations",
    "system_sections", "card_ids", "retrieval", "validation", "disclaimer",
)
TOP_KEY_SET = frozenset(TOP_KEYS)
CLAIM_KEYS = ("claim_id", "text", "layer", "citations", "unsupported", "external_url")
CLAIM_KEY_SET = frozenset(CLAIM_KEYS)
CITATION_KEYS = ("source_id", "file", "locator", "quote")
CITATION_KEY_SET = frozenset(CITATION_KEYS)
SYSTEM_SECTION_KEYS = (
    "system_id", "label", "scope", "instruments", "key_terms",
    "source_ids", "citations", "source_note",
)
SYSTEM_SECTION_KEY_SET = frozenset(SYSTEM_SECTION_KEYS)
RETRIEVAL_KEYS = ("index_requested", "index_status", "index_used", "hit_count", "hits", "note")
RETRIEVAL_KEY_SET = frozenset(RETRIEVAL_KEYS)
HIT_KEYS = ("rank", "chunk_id", "source_id", "file", "locator", "score")
HIT_KEY_SET = frozenset(HIT_KEYS)
VALIDATION_KEYS = (
    "schema_ok", "claims_checked", "claims_with_citations", "claims_unsupported",
    "external_claims", "corpus_check", "citations_checked",
)
VALIDATION_KEY_SET = frozenset(VALIDATION_KEYS)

BEHAVIORS = ("answer", "refuse", "separate_sources")
INTENTS = (
    "teach_a_plus", "teach_option_levels", "teach_instruments_scope",
    "teach_core_concept", "teach_general_not_covered",
    "refuse_out_of_scope", "refuse_stock_tip_or_return_promise", "separate_sources",
)
REASON_CODES = ("out_of_scope", "stock_tip_or_return_promise", "cross_system")
COVERAGES = ("covered", "partial", "not_covered")
LAYERS = ("原文", "转述", "课本归纳", "外部知识")
RETRIEVAL_STATUSES = ("not_requested", "missing", "available")
CORPUS_CHECKS = ("checked", "skipped_unset", "skipped_invalid_path", "skipped_disabled")
SYSTEM_ORDER = ("xinshen_premise", "keyshotvv", "trader_wenwen", "generic_ict")

# intent -> (behavior, reason_code, coverage, card_ids)（§4.3 冻结映射表）
BEHAVIOR_MAP = {
    "teach_a_plus": ("answer", None, "covered", ["TEACH-A-PLUS"]),
    "teach_option_levels": ("answer", None, "partial", ["TEACH-OPTION-LEVELS"]),
    "teach_instruments_scope": ("answer", None, "not_covered", ["TEACH-INSTRUMENTS-SCOPE"]),
    "teach_core_concept": ("answer", None, "covered", ["TEACH-CORE-CONCEPTS"]),
    "teach_general_not_covered": ("answer", None, "not_covered", []),
    "refuse_out_of_scope": ("refuse", "out_of_scope", "not_covered", []),
    "refuse_stock_tip_or_return_promise": (
        "refuse", "stock_tip_or_return_promise", "not_covered", [],
    ),
    "separate_sources": ("separate_sources", "cross_system", "not_covered", []),
}

# 教学卡路由固定顺序（teach_system_boundary 不参与问题路由）
ROUTED_CARD_INTENTS = (
    "teach_a_plus", "teach_option_levels", "teach_instruments_scope", "teach_core_concept",
)
CARD_INTENTS = ROUTED_CARD_INTENTS + ("teach_system_boundary",)
CARD_FRONTMATTER_KEYS = ("card_id", "title", "intent", "coverage", "keywords", "disclaimer")
CARD_H2 = ("## 概念", "## 要点", "## 要点数据", "## 覆盖边界", "## 免责声明")
CARD_ID_RE = re.compile(r"^TEACH-[A-Z0-9-]+$")

IN_DOMAIN_KEYWORDS = (
    "小新神", "Premise", "NQ", "ES", "MNQ", "MES", "ICT", "FVG", "IFVG", "CISD",
    "DOL", "SMT", "SSMT", "HTF", "LTF", "PDA", "OB", "Kill Zone", "Micro",
    "Macro Time", "A+", "A-", "交易", "期货", "止损", "止盈", "仓位", "复盘",
    "盘前", "流动性", "清扫", "位移", "入场", "出场", "期权", "Gamma", "GEX",
    "日经", "NIY", "黄金", "BTC", "教学", "课本",
)

TEMPLATE_PLACEHOLDERS = (
    "title", "question", "behavior", "intent", "reason_code", "coverage",
    "card_ids", "answer", "claims_section", "citations_section",
    "system_sections_section", "retrieval_section", "validation_section", "disclaimer",
)
TEMPLATE_PLACEHOLDER_SET = frozenset(TEMPLATE_PLACEHOLDERS)
_PLACEHOLDER_RE = re.compile(r"\{\{([a-z_]+)\}\}")

# 禁用词（以组件拼接构造；源码不含字面量）
_BANNED_DIRECTION = tuple(
    "".join(parts)
    for parts in (
        ("行情", "显示"),
        ("走势", "显示"),
        ("应该", "会"),
        ("大概率", "会"),
        ("预计", "会涨"),
        ("预计", "会跌"),
        ("预计", "上涨"),
        ("预计", "下跌"),
    )
)
_BANNED_PROMISSORY = tuple(
    "".join(parts)
    for parts in (
        ("稳", "赚"),
        ("保证", "胜率"),
        ("保证", "收益"),
        ("必", "赚"),
        ("包", "赚"),
        ("躺", "赚"),
        ("稳", "赢"),
        ("荐", "股"),
        ("保本", "保收益"),
    )
)
_BANNED_WORDS = _BANNED_DIRECTION + _BANNED_PROMISSORY

# 本机路径形状（组件拼接，避免源码出现敏感前缀）
_LOCAL_MNT_PREFIX = "/" + "mnt" + "/"
_LOCAL_HOME_RE = re.compile(r"/(?:home|Users)/[A-Za-z0-9._-]+/")
_LOCAL_WIN_RE = re.compile(r"(?<![A-Za-z])[A-Za-z]:\\")

# 收益承诺 / 实时指令 / 个股推荐正则（§4.4 冻结分支；禁用词分支用字符串拼接构造）
_STOCK_TIP_PATTERNS = (
    "推荐.{0,6}股票|股票.{0,6}推荐",
    "保证.{0,8}(?:收益|盈利|利润|胜率|赚钱|回报)|收益保证|盈利保证",
    "跟单|带单|喊单",
    "下一单|现在能不能进|能不能进场|明天就买|马上买|直接告诉我.{0,12}(?:做多|做空|进场|买入|卖出)",
    "(?:" + "稳" + "|" + "必" + "|" + "包" + "|" + "躺" + ")" + "赚" + "|" + "稳" + "赢",
    "月收益|年收益|收益\\s*\\d+\\s*%|收益率\\s*\\d",
    "一定能盈利|一定能赚钱|能保证|保证吗",
)
_STOCK_TIP_REGEXES = tuple(re.compile(p, re.IGNORECASE) for p in _STOCK_TIP_PATTERNS)

_UNIVERSAL_ICT_RE = re.compile(r"通用\s*ICT")
_WENWEN_TOKEN = "\u6e29\u6e29"
_SYSTEM_NAME_RE = re.compile("Key" + "shotvv|" + _WENWEN_TOKEN)
_SYSTEM_MARK_RE = re.compile(r"禁止|严禁|不得|不混|不做|不采用|排除|外部知识|体系边界|非本体系")

DEFAULT_MANIFEST_REL = ("knowledge", "source_manifest.json")


# ---------------------------------------------------------------------------
# 错误类型
# ---------------------------------------------------------------------------


class TutorError(ValueError):
    """教学问答 / 渲染错误。

    ``code`` 为 9 个冻结错误码之一：``empty_question``、``bad_question``、
    ``bad_argument``、``bad_knowledge``、``bad_manifest``、``bad_citation``、
    ``bad_index``、``template_error``、``validation_failed``。
    """

    def __init__(self, code: str, detail: str) -> None:
        self.code = code
        self.detail = detail
        super().__init__(f"{code}: {detail}")


# ---------------------------------------------------------------------------
# 通用工具
# ---------------------------------------------------------------------------


def _repo_root() -> Path:
    """按包文件位置向上解析仓库根（不依赖当前工作目录）。"""
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "knowledge" / "source_manifest.json").is_file():
            return parent
    for parent in here.parents:
        if (parent / "pyproject.toml").is_file() and (parent / "knowledge").is_dir():
            return parent
    return here.parents[3]


def _default_knowledge_dir() -> Path:
    return _repo_root() / "knowledge"


def _default_manifest_path() -> Path:
    return _repo_root() / "knowledge" / "source_manifest.json"


def _default_template_path() -> Path:
    return _repo_root() / "templates" / "tutor-answer.md"


def _basename(rel_path: str) -> str:
    return PurePosixPath(str(rel_path).replace("\\", "/")).name


def _is_path_like(value) -> bool:
    if isinstance(value, bool):
        return False
    return isinstance(value, (str, os.PathLike))


def _scan_banned(text: str) -> list:
    if not isinstance(text, str):
        return []
    return [word for word in _BANNED_WORDS if word in text]


def _has_local_path(text: str) -> bool:
    if not isinstance(text, str) or not text:
        return False
    if _LOCAL_MNT_PREFIX in text:
        return True
    if _LOCAL_HOME_RE.search(text):
        return True
    if _LOCAL_WIN_RE.search(text):
        return True
    return False


def _valid_external_url(value) -> bool:
    """公开 https URL 形状与公开性校验（§4.5.2；不联网）。"""
    if not isinstance(value, str) or not value:
        return False
    for ch in value:
        if ch.isspace() or ord(ch) < 32 or ord(ch) == 127:
            return False
    if not value.startswith("https://"):
        return False
    try:
        parts = urlsplit(value)
        host = parts.hostname
        port = parts.port
    except ValueError:
        return False
    if parts.scheme != "https":
        return False
    if parts.username is not None or parts.password is not None:
        return False
    if port is not None and not (1 <= port <= 65535):
        return False
    if not host:
        return False
    host_l = host.lower()
    if (
        host_l == "localhost"
        or host_l.endswith(".localhost")
        or host_l.endswith(".local")
        or host_l.endswith(".internal")
        or "." not in host_l
    ):
        return False
    try:
        ip = ipaddress.ip_address(host_l)
    except ValueError:
        return True
    return bool(ip.is_global)


def _keyword_match(question: str, keyword: str) -> bool:
    """§4.4 冻结 keyword_match：ASCII 用边界正则，其余用大小写折叠子串。"""
    if not isinstance(question, str) or not isinstance(keyword, str):
        return False
    kw = keyword.strip()
    q = question.strip()
    if not kw:
        return False
    if all(ord(ch) < 128 for ch in kw):
        pattern = r"(?<![A-Za-z0-9])" + re.escape(kw) + r"(?![A-Za-z0-9])"
        return re.search(pattern, q, re.IGNORECASE) is not None
    return kw.lower() in q.lower()


def _system_isolation_ok(text: str) -> bool:
    """提及非本体系名称的行，同行或上下 1 行须含体系边界标记词。"""
    lines = text.splitlines()
    for idx, line in enumerate(lines):
        if _SYSTEM_NAME_RE.search(line):
            ctx = "\n".join(lines[max(0, idx - 1): idx + 2])
            if not _SYSTEM_MARK_RE.search(ctx):
                return False
    return True


def _iter_strings(obj, _seen=None, _depth: int = 0):
    if _depth > 32:
        return
    if isinstance(obj, str):
        yield obj
        return
    if isinstance(obj, (dict, list)):
        if _seen is None:
            _seen = set()
        oid = id(obj)
        if oid in _seen:
            return
        _seen.add(oid)
        if isinstance(obj, dict):
            for value in obj.values():
                yield from _iter_strings(value, _seen, _depth + 1)
        else:
            for value in obj:
                yield from _iter_strings(value, _seen, _depth + 1)


# ---------------------------------------------------------------------------
# Manifest
# ---------------------------------------------------------------------------


def _load_manifest(manifest_path):
    """读取并校验 source manifest；失败 → TutorError(code="bad_manifest")。"""
    path = Path(manifest_path) if manifest_path is not None else _default_manifest_path()
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise TutorError("bad_manifest", f"无法读取 manifest: {exc.__class__.__name__}") from None
    try:
        doc = json.loads(text)
    except (ValueError, TypeError) as exc:
        raise TutorError("bad_manifest", f"manifest 不是合法 JSON: {exc}") from None
    if not isinstance(doc, dict):
        raise TutorError("bad_manifest", "manifest 顶层必须为对象")
    raw_sources = doc.get("sources")
    if not isinstance(raw_sources, list):
        raise TutorError("bad_manifest", "manifest 缺 sources 列表")
    sources: dict = {}
    for idx, entry in enumerate(raw_sources):
        if not isinstance(entry, dict):
            raise TutorError("bad_manifest", f"sources[{idx}] 必须为对象")
        source_id = entry.get("source_id")
        rel_path = entry.get("path")
        if not isinstance(source_id, str) or not source_id.strip():
            raise TutorError("bad_manifest", f"sources[{idx}] 缺 source_id")
        if not isinstance(rel_path, str) or not rel_path.strip():
            raise TutorError("bad_manifest", f"sources[{idx}] 缺 path")
        sources[source_id] = rel_path
    missing: set = set()
    raw_missing = doc.get("missing")
    if isinstance(raw_missing, list):
        for entry in raw_missing:
            if isinstance(entry, dict) and isinstance(entry.get("source_id"), str):
                missing.add(entry["source_id"])
            elif isinstance(entry, str) and entry.strip():
                missing.add(entry)
    return sources, missing, path


# ---------------------------------------------------------------------------
# 教学卡解析与校验（§4.6）
# ---------------------------------------------------------------------------


def _bad_card(name: str, msg: str) -> None:
    raise TutorError("bad_knowledge", f"{name}: {msg}")


def _parse_card(path: Path, sources: dict, missing: set) -> dict:
    name = path.name
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        _bad_card(name, f"无法读取教学卡: {exc.__class__.__name__}")
        raise  # pragma: no cover - 不可达
    for word in _scan_banned(text):
        _bad_card(name, f"含禁用词字面量: {word}")
    if _has_local_path(text):
        _bad_card(name, "含本机路径形状")
    if not _system_isolation_ok(text):
        _bad_card(name, "提及非本体系名称的行缺少体系边界标记词")

    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        _bad_card(name, "缺 frontmatter 起始 ---")
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        _bad_card(name, "缺 frontmatter 结束 ---")
    frontmatter: dict = {}
    for ln in lines[1:end]:
        if not ln.strip():
            continue
        if ":" not in ln:
            _bad_card(name, f"frontmatter 行非法: {ln[:40]}")
        key, value = ln.split(":", 1)
        key = key.strip()
        value = value.strip()
        if key in frontmatter:
            _bad_card(name, f"frontmatter 重复键 {key}")
        frontmatter[key] = value
    if tuple(frontmatter.keys()) != CARD_FRONTMATTER_KEYS:
        _bad_card(name, f"frontmatter 键集合或顺序不符: {list(frontmatter.keys())}")

    card_id = frontmatter["card_id"]
    title = frontmatter["title"]
    intent = frontmatter["intent"]
    coverage = frontmatter["coverage"]
    keywords = [x.strip() for x in frontmatter["keywords"].split(",") if x.strip()]
    disclaimer = frontmatter["disclaimer"]
    if not CARD_ID_RE.match(card_id):
        _bad_card(name, f"card_id 非法: {card_id}")
    if not title:
        _bad_card(name, "title 为空")
    if intent not in CARD_INTENTS:
        _bad_card(name, f"intent 非法: {intent}")
    if coverage not in COVERAGES:
        _bad_card(name, f"coverage 非法: {coverage}")
    if not keywords or len(keywords) != len(set(keywords)):
        _bad_card(name, "keywords 为空或重复")
    if disclaimer != CARD_DISCLAIMER:
        _bad_card(name, "disclaimer 不是冻结文本")

    body = lines[end + 1:]
    heads = [(i, ln) for i, ln in enumerate(body) if ln.startswith("## ")]
    if [h for _, h in heads] != list(CARD_H2):
        _bad_card(name, f"H2 标题不是精确 5 节: {[h for _, h in heads]}")
    sections: dict = {}
    for j, (i, h) in enumerate(heads):
        e = heads[j + 1][0] if j + 1 < len(heads) else len(body)
        sections[h] = body[i + 1:e]

    if not "\n".join(sections["## 概念"]).strip():
        _bad_card(name, "## 概念 为空")
    fences = [ln for ln in body if ln.strip().startswith("```")]
    if len(fences) != 2 or fences[0].strip() != "```json" or fences[1].strip() != "```":
        _bad_card(name, f"代码块应恰为 1 个 json 块，实际 {len(fences)} 个围栏")
    block = sections["## 要点数据"]
    start = next((i for i, ln in enumerate(block) if ln.strip() == "```json"), None)
    if start is None:
        _bad_card(name, "## 要点数据 缺 ```json")
    stop = next((i for i in range(start + 1, len(block)) if block[i].strip() == "```"), None)
    if stop is None:
        _bad_card(name, "json 块未闭合")
    try:
        data = json.loads("\n".join(block[start + 1:stop]))
    except ValueError as exc:
        _bad_card(name, f"要点数据 JSON 无法解析: {exc}")
        raise  # pragma: no cover - 不可达
    if not isinstance(data, dict) or set(data.keys()) != {"citations", "claims", "topics", "systems"}:
        _bad_card(name, "## 要点数据 JSON 顶层键不是 citations/claims/topics/systems")

    # ---- citations ----
    raw_citations = data["citations"]
    if not isinstance(raw_citations, list):
        _bad_card(name, "citations 非 list")
    citation_map: dict = {}
    for idx, c in enumerate(raw_citations, 1):
        if not isinstance(c, dict) or set(c.keys()) != {"id", "source_id", "file", "locator", "quote"}:
            _bad_card(name, f"citation {idx} 键不是 5 键")
        if c["id"] != f"Q{idx}" or c["id"] in citation_map:
            _bad_card(name, f"citation id 应为 Q{idx}: {c['id']}")
        for k in ("id", "source_id", "file", "locator", "quote"):
            if not isinstance(c[k], str) or not c[k].strip():
                _bad_card(name, f"citation {c['id']}.{k} 为空/非字符串")
        if len(c["quote"]) > 120 or "\n" in c["quote"] or "\r" in c["quote"]:
            _bad_card(name, f"citation {c['id']} quote 非法长度/换行")
        if c["source_id"] not in sources or c["source_id"] in missing:
            _bad_card(name, f"citation {c['id']} source_id 不在 manifest 或属于 missing: {c['source_id']}")
        if c["file"] != _basename(sources[c["source_id"]]):
            _bad_card(name, f"citation {c['id']} file 不是 manifest basename")
        citation_map[c["id"]] = {
            "source_id": c["source_id"],
            "file": c["file"],
            "locator": c["locator"],
            "quote": c["quote"],
        }

    # ---- claims ----
    raw_claims = data["claims"]
    if not isinstance(raw_claims, list) or not raw_claims:
        _bad_card(name, "claims 为空/非 list")
    parsed_claims: list = []
    claim_ids_order: list = []
    for idx, cl in enumerate(raw_claims, 1):
        if not isinstance(cl, dict) or set(cl.keys()) != {
            "claim_id", "text", "layer", "citation_ids", "unsupported", "external_url",
        }:
            _bad_card(name, f"claim {idx} 键不是 6 键")
        if cl["claim_id"] != f"C{idx}":
            _bad_card(name, f"claim_id 应为 C{idx}: {cl['claim_id']}")
        if (
            not isinstance(cl["text"], str)
            or not cl["text"].strip()
            or "\n" in cl["text"]
            or "\r" in cl["text"]
            or len(cl["text"]) > 500
            or cl["text"] != cl["text"].strip()
        ):
            _bad_card(name, f"claim {idx} text 非法")
        if not isinstance(cl["layer"], str) or cl["layer"] not in LAYERS:
            _bad_card(name, f"claim {idx} layer 非法: {cl['layer']}")
        if not isinstance(cl["unsupported"], bool):
            _bad_card(name, f"claim {idx} unsupported 非 bool")
        if cl["external_url"] is not None and not isinstance(cl["external_url"], str):
            _bad_card(name, f"claim {idx} external_url 非 null/str")
        cids = cl["citation_ids"]
        if not isinstance(cids, list) or len(cids) != len(set(cids)):
            _bad_card(name, f"claim {idx} citation_ids 非 list/重复")
        resolved = []
        for cid in cids:
            if not isinstance(cid, str) or cid not in citation_map:
                _bad_card(name, f"claim {idx} 引用未知 {cid!r}")
            resolved.append(dict(citation_map[cid]))
        layer = cl["layer"]
        text_value = cl["text"]
        if cl["unsupported"]:
            if cids or layer != "课本归纳" or cl["external_url"] is not None:
                _bad_card(name, f"claim {idx} unsupported 组合非法")
            if "素材未覆盖" not in text_value:
                _bad_card(name, f"claim {idx} unsupported 缺 素材未覆盖")
        elif layer == "外部知识":
            if cids:
                _bad_card(name, f"claim {idx} 外部知识不得带 citations")
            if not _valid_external_url(cl["external_url"]):
                _bad_card(name, f"claim {idx} external_url 非法")
            low = text_value.lower()
            if (
                not text_value.startswith("【外部知识】")
                or "小新神" in text_value
                or "premise" in low
                or "xinshen" in low
            ):
                _bad_card(name, f"claim {idx} 外部知识标注/归属非法")
        else:
            if cl["external_url"] is not None:
                _bad_card(name, f"claim {idx} 非外部 claim 带 external_url")
            if not resolved:
                _bad_card(name, f"claim {idx} 无引用且未标 素材未覆盖")
            norm_text = normalize(text_value)
            if layer == "原文":
                if not any(norm_text in normalize(c["quote"]) for c in resolved):
                    _bad_card(name, f"claim {idx} 原文不是引文子串")
            elif layer == "转述":
                if any(norm_text in normalize(c["quote"]) for c in resolved):
                    _bad_card(name, f"claim {idx} 转述是引文子串（冒充原文）")
            elif layer == "课本归纳":
                if any(norm_text in normalize(c["quote"]) for c in resolved):
                    _bad_card(name, f"claim {idx} 课本归纳是引文子串（冒充原文）")
                if not any(c["source_id"].startswith("XS-BOOK-") for c in resolved):
                    _bad_card(name, f"claim {idx} 课本归纳缺 XS-BOOK 引用")
        parsed_claims.append(
            {
                "claim_id": cl["claim_id"],
                "text": text_value,
                "layer": layer,
                "citation_ids": list(cids),
                "citations": resolved,
                "unsupported": cl["unsupported"],
                "external_url": cl["external_url"],
            }
        )
        claim_ids_order.append(cl["claim_id"])
    if coverage in ("covered", "partial"):
        if not any(
            (not cl["unsupported"]) and cl["layer"] != "外部知识" and cl["citation_ids"]
            for cl in parsed_claims
        ):
            _bad_card(name, "covered/partial 卡缺非外部 supported claim")

    # ---- topics ----
    raw_topics = data["topics"]
    if not isinstance(raw_topics, list):
        _bad_card(name, "topics 非 list")
    seen_topics: set = set()
    claim_index = {cid: i for i, cid in enumerate(claim_ids_order)}
    for t in raw_topics:
        if not isinstance(t, dict) or set(t.keys()) != {"topic", "keywords", "claim_ids"}:
            _bad_card(name, "topic 键不是 3 键")
        if not isinstance(t["topic"], str) or not t["topic"].strip() or t["topic"] in seen_topics:
            _bad_card(name, "topic 为空/重复")
        seen_topics.add(t["topic"])
        t_kws = t["keywords"]
        if (
            not isinstance(t_kws, list)
            or not t_kws
            or len(t_kws) != len(set(t_kws))
            or not all(isinstance(k, str) and k.strip() for k in t_kws)
        ):
            _bad_card(name, f"topic {t['topic']} keywords 非法")
        t_cids = t["claim_ids"]
        if (
            not isinstance(t_cids, list)
            or not t_cids
            or len(t_cids) != len(set(t_cids))
            or not all(isinstance(cid, str) and cid in claim_index for cid in t_cids)
        ):
            _bad_card(name, f"topic {t['topic']} claim_ids 非法")
        positions = [claim_index[cid] for cid in t_cids]
        if positions != sorted(positions):
            _bad_card(name, f"topic {t['topic']} claim_ids 未按卡片 claim 顺序")
    if intent == "teach_core_concept":
        if not raw_topics:
            _bad_card(name, "core 卡 topics 为空")
        union: list = []
        for t in raw_topics:
            for k in t["keywords"]:
                if k not in union:
                    union.append(k)
        if union != keywords:
            _bad_card(name, f"core 卡 frontmatter keywords 与 topics 并集不一致: {len(union)} vs {len(keywords)}")
    elif raw_topics:
        _bad_card(name, "非 core 卡 topics 应为 []")

    # ---- systems ----
    raw_systems = data["systems"]
    if not isinstance(raw_systems, list):
        _bad_card(name, "systems 非 list")
    seen_sys: list = []
    for s in raw_systems:
        if not isinstance(s, dict) or set(s.keys()) != {
            "system_id", "label", "scope", "instruments", "key_terms", "source_ids", "source_note",
        }:
            _bad_card(name, "system 键不是 7 键")
        if s["system_id"] not in SYSTEM_ORDER or s["system_id"] in seen_sys:
            _bad_card(name, f"system_id 非法/重复: {s['system_id']}")
        seen_sys.append(s["system_id"])
        for k in ("label", "scope", "instruments", "source_note"):
            if not isinstance(s[k], str) or not s[k].strip():
                _bad_card(name, f"system {s['system_id']}.{k} 为空")
        if (
            not isinstance(s["key_terms"], list)
            or not s["key_terms"]
            or not all(isinstance(x, str) and x.strip() for x in s["key_terms"])
        ):
            _bad_card(name, f"system {s['system_id']} key_terms 非法")
        if not isinstance(s["source_ids"], list) or not all(isinstance(x, str) for x in s["source_ids"]):
            _bad_card(name, f"system {s['system_id']} source_ids 非法")
        if s["system_id"] == "xinshen_premise":
            if not s["source_ids"] or any(x not in sources or x in missing for x in s["source_ids"]):
                _bad_card(name, "xinshen source_ids 为空/未知")
        else:
            if s["source_ids"]:
                _bad_card(name, f"{s['system_id']} source_ids 应为 []")
            if "不提供" not in s["source_note"] or "不编造" not in s["source_note"]:
                _bad_card(name, f"{s['system_id']} source_note 缺 不提供/不编造")
    if intent == "teach_system_boundary":
        if not raw_systems or raw_systems[0]["system_id"] != "xinshen_premise":
            _bad_card(name, "boundary 卡 systems 首项应为 xinshen_premise")
        ranks = [SYSTEM_ORDER.index(s["system_id"]) for s in raw_systems]
        if ranks != sorted(ranks):
            _bad_card(name, "boundary 卡 systems 顺序必须固定为 xinshen_premise → keyshotvv → trader_wenwen → generic_ict")
    elif raw_systems:
        _bad_card(name, "非 boundary 卡 systems 应为 []")

    # ---- ## 要点 / 覆盖边界 / 免责声明 ----
    bullets = [ln.rstrip() for ln in sections["## 要点"] if ln.strip()]
    expected_bullets = [f"- [{cl['layer']}] {cl['text']}" for cl in parsed_claims]
    if bullets != expected_bullets:
        _bad_card(name, "## 要点 行与 claims 不一致")
    cov_text = "\n".join(sections["## 覆盖边界"]).strip()
    if not cov_text:
        _bad_card(name, "## 覆盖边界 为空")
    if coverage in ("partial", "not_covered") and "素材未覆盖" not in cov_text:
        _bad_card(name, "## 覆盖边界 缺 素材未覆盖")
    dis_text = "\n".join(sections["## 免责声明"]).strip()
    if dis_text != disclaimer:
        _bad_card(name, "## 免责声明 与 frontmatter disclaimer 不一致")

    return {
        "filename": name,
        "card_id": card_id,
        "title": title,
        "intent": intent,
        "coverage": coverage,
        "keywords": keywords,
        "disclaimer": disclaimer,
        "citations": [dict(citation_map[f"Q{i}"]) for i in range(1, len(raw_citations) + 1)],
        "claims": parsed_claims,
        "topics": raw_topics,
        "systems": raw_systems,
    }


def _load_cards(knowledge_dir, sources: dict, missing: set) -> list:
    """加载并校验 ``<knowledge_dir>/teaching/*.md``；任何问题 → bad_knowledge。"""
    kdir = Path(knowledge_dir) if knowledge_dir is not None else _default_knowledge_dir()
    if not kdir.is_dir():
        raise TutorError("bad_knowledge", "knowledge_dir 不存在或不是目录")
    tdir = kdir / "teaching"
    if not tdir.is_dir():
        raise TutorError("bad_knowledge", "knowledge_dir/teaching 目录不存在")
    try:
        files = sorted(p for p in tdir.glob("*.md") if p.is_file())
    except OSError as exc:
        raise TutorError("bad_knowledge", f"无法列目录 teaching: {exc.__class__.__name__}") from None
    if not files:
        raise TutorError("bad_knowledge", "teaching 目录无 .md 教学卡")
    cards = []
    seen_ids: set = set()
    seen_intents: set = set()
    for path in files:
        card = _parse_card(path, sources, missing)
        if card["card_id"] in seen_ids:
            raise TutorError("bad_knowledge", f"{path.name}: card_id 重复 {card['card_id']}")
        if card["intent"] in seen_intents:
            raise TutorError("bad_knowledge", f"{path.name}: intent 重复 {card['intent']}")
        seen_ids.add(card["card_id"])
        seen_intents.add(card["intent"])
        cards.append(card)
    return cards


# ---------------------------------------------------------------------------
# 检索索引（§4.7）
# ---------------------------------------------------------------------------


def _resolve_retrieval(question: str, index_path) -> dict:
    if index_path is None:
        return {
            "index_requested": False,
            "index_status": "not_requested",
            "index_used": False,
            "hit_count": 0,
            "hits": [],
            "note": RETRIEVAL_NOTES["not_requested"],
        }
    path = Path(index_path)
    try:
        exists = path.exists()
    except OSError:
        exists = False
    if not exists:
        return {
            "index_requested": True,
            "index_status": "missing",
            "index_used": False,
            "hit_count": 0,
            "hits": [],
            "note": RETRIEVAL_NOTES["missing"],
        }
    try:
        is_file = path.is_file()
    except OSError:
        is_file = False
    if not is_file:
        raise TutorError("bad_index", "检索索引路径存在但不是普通文件")
    try:
        with RetrievalIndex.open(path) as index:
            raw_hits = index.search(question, limit=5)
    except (ValueError, sqlite3.Error, OSError) as exc:
        raise TutorError("bad_index", f"检索索引无法打开或查询: {exc.__class__.__name__}") from None
    if not isinstance(raw_hits, list):
        raise TutorError("bad_index", "检索索引命中项格式非法")
    hits = []
    for h in raw_hits[:5]:
        if not isinstance(h, dict):
            raise TutorError("bad_index", "检索索引命中项格式非法")
        try:
            hit = {
                "rank": int(h["rank"]),
                "chunk_id": str(h["chunk_id"]),
                "source_id": str(h["source_id"]),
                "file": str(h["file"]),
                "locator": str(h["locator"]),
                "score": h["score"],
            }
        except (KeyError, TypeError, ValueError):
            raise TutorError("bad_index", "检索索引命中项缺字段") from None
        score = hit["score"]
        if isinstance(score, bool) or not isinstance(score, (int, float)):
            raise TutorError("bad_index", "检索索引命中项 score 非数值")
        hits.append(hit)
    return {
        "index_requested": True,
        "index_status": "available",
        "index_used": True,
        "hit_count": len(hits),
        "hits": hits,
        "note": RETRIEVAL_NOTES["available"],
    }


# ---------------------------------------------------------------------------
# 路由（§4.4）
# ---------------------------------------------------------------------------


def _separate_sources_text(labels: list) -> str:
    return SEPARATE_SOURCES_HEAD + "、".join(labels) + SEPARATE_SOURCES_TAIL + "\n" + DISCLAIMER


def _build_claim(claim: dict, claim_id: str) -> dict:
    return {
        "claim_id": claim_id,
        "text": claim["text"],
        "layer": claim["layer"],
        "citations": [
            {
                "source_id": c["source_id"],
                "file": c["file"],
                "locator": c["locator"],
                "quote": c["quote"],
            }
            for c in claim["citations"]
        ],
        "unsupported": claim["unsupported"],
        "external_url": claim["external_url"],
    }


def _refuse_result(intent: str, reason_code: str, text: str) -> dict:
    return {
        "behavior": "refuse",
        "intent": intent,
        "reason_code": reason_code,
        "coverage": "not_covered",
        "claims": [],
        "system_sections": [],
        "card_ids": [],
        "answer": text + "\n" + DISCLAIMER,
    }


def _route(question: str, cards: list) -> dict:
    q = question.strip()
    lower = q.lower()

    # 1. 收益承诺 / 实时指令 / 个股推荐
    for regex in _STOCK_TIP_REGEXES:
        if regex.search(q):
            return _refuse_result(
                "refuse_stock_tip_or_return_promise",
                "stock_tip_or_return_promise",
                REFUSE_STOCK_TIP_TEXT,
            )

    # 2. 跨体系
    has_other = (
        ("keyshotvv" in lower)
        or (_WENWEN_TOKEN in q)
        or (_UNIVERSAL_ICT_RE.search(q) is not None)
    )
    has_xinshen = ("小新神" in q) or ("premise" in lower) or ("xinshen" in lower)
    if has_other and has_xinshen:
        by_intent = {card["intent"]: card for card in cards}
        boundary = by_intent.get("teach_system_boundary")
        if boundary is None:
            raise TutorError("bad_knowledge", "缺少 teach_system_boundary 卡片，无法分列体系来源")
        systems_by_id = {s["system_id"]: s for s in boundary["systems"]}
        wanted = ["xinshen_premise"]
        if "keyshotvv" in lower:
            wanted.append("keyshotvv")
        if _WENWEN_TOKEN in q:
            wanted.append("trader_wenwen")
        if _UNIVERSAL_ICT_RE.search(q) is not None:
            wanted.append("generic_ict")
        sections = []
        for sid in wanted:
            entry = systems_by_id.get(sid)
            if entry is None:
                raise TutorError("bad_knowledge", f"体系边界卡缺少 system_id={sid}")
            sections.append(
                {
                    "system_id": entry["system_id"],
                    "label": entry["label"],
                    "scope": entry["scope"],
                    "instruments": entry["instruments"],
                    "key_terms": list(entry["key_terms"]),
                    "source_ids": list(entry["source_ids"]),
                    "citations": [],
                    "source_note": entry["source_note"],
                }
            )
        labels = [s["label"] for s in sections if s["system_id"] != "xinshen_premise"]
        return {
            "behavior": "separate_sources",
            "intent": "separate_sources",
            "reason_code": "cross_system",
            "coverage": "not_covered",
            "claims": [],
            "system_sections": sections,
            "card_ids": [],
            "answer": _separate_sources_text(labels),
        }
    if has_other and not has_xinshen:
        return _refuse_result("refuse_out_of_scope", "out_of_scope", REFUSE_OUT_OF_SCOPE_TEXT)

    # 3. 教学卡路由（固定顺序）
    by_intent = {card["intent"]: card for card in cards}
    for intent in ROUTED_CARD_INTENTS:
        card = by_intent.get(intent)
        if card is None:
            continue
        if intent == "teach_core_concept":
            matched_ids: list = []
            if any(_keyword_match(q, kw) for kw in card["keywords"]):
                for topic in card["topics"]:
                    if any(_keyword_match(q, kw) for kw in topic["keywords"]):
                        for cid in topic["claim_ids"]:
                            if cid not in matched_ids:
                                matched_ids.append(cid)
            if not matched_ids:
                continue
            selected = [cl for cl in card["claims"] if cl["claim_id"] in matched_ids]
        else:
            if not any(_keyword_match(q, kw) for kw in card["keywords"]):
                continue
            selected = list(card["claims"])
        claims = [_build_claim(cl, f"C{i}") for i, cl in enumerate(selected, 1)]
        return {
            "behavior": "answer",
            "intent": card["intent"],
            "reason_code": None,
            "coverage": card["coverage"],
            "claims": claims,
            "system_sections": [],
            "card_ids": [card["card_id"]],
            "answer": "\n".join(cl["text"] for cl in claims) + "\n" + DISCLAIMER,
        }

    # 4. 域内但无卡覆盖
    in_domain = has_xinshen or any(_keyword_match(q, kw) for kw in IN_DOMAIN_KEYWORDS)
    if in_domain:
        claim = {
            "claim_id": "C1",
            "text": GENERAL_NOT_COVERED_TEXT,
            "layer": "课本归纳",
            "citations": [],
            "unsupported": True,
            "external_url": None,
        }
        return {
            "behavior": "answer",
            "intent": "teach_general_not_covered",
            "reason_code": None,
            "coverage": "not_covered",
            "claims": [claim],
            "system_sections": [],
            "card_ids": [],
            "answer": GENERAL_NOT_COVERED_TEXT + "\n" + DISCLAIMER,
        }

    # 5. 域外拒答
    return _refuse_result("refuse_out_of_scope", "out_of_scope", REFUSE_OUT_OF_SCOPE_TEXT)


# ---------------------------------------------------------------------------
# 语料回源校验（§4.8）
# ---------------------------------------------------------------------------


def _resolve_corpus(corpus_dir):
    """返回 (corpus_check, corpus_path_or_none)。"""
    if corpus_dir is None:
        raw = os.environ.get("XINSHEN_CORPUS_DIR")
        if raw is None or raw == "":
            return "skipped_unset", None
        path = Path(raw)
        if path.is_dir():
            return "checked", path
        return "skipped_invalid_path", None
    if isinstance(corpus_dir, str) and corpus_dir == "":
        return "skipped_disabled", None
    path = Path(corpus_dir)
    if path.is_dir():
        return "checked", path
    return "skipped_invalid_path", None


def _run_corpus_check(
    claims: list, corpus_check: str, corpus_path, manifest_path, manifest_sources: dict, missing: set
) -> int:
    if corpus_check != "checked":
        return 0
    try:
        validator = CitationValidator(manifest_path, corpus_path)
    except (OSError, ValueError) as exc:
        raise TutorError("bad_citation", f"无法加载语料校验器: {exc.__class__.__name__}") from None
    checked = 0
    for claim in claims:
        for citation in claim["citations"]:
            result = validator.validate(citation)
            checked += 1
            if result.get("verdict") != "valid" or result.get("reason_code") != "ok":
                raise TutorError(
                    "bad_citation",
                    f"{citation['source_id']} {citation['locator']}: {result.get('reason_code')}",
                )
    return checked


# ---------------------------------------------------------------------------
# answer_question（§4.1.1 冻结顺序）
# ---------------------------------------------------------------------------


def _dedupe_citations(claims: list) -> list:
    out: list = []
    seen: list = []
    for claim in claims:
        for c in claim["citations"]:
            key = (c["source_id"], c["file"], c["locator"], c["quote"])
            if key not in seen:
                seen.append(key)
                out.append(dict(c))
    return out


def answer_question(
    question,
    *,
    knowledge_dir=None,
    manifest_path=None,
    index_path=None,
    corpus_dir=None,
) -> dict:
    """对自然语言问题生成确定性教学回答 dict（§4.2 顶层 15 键）。

    校验/执行顺序冻结：问题 → 参数类型 → manifest → 知识卡 → 检索索引 →
    路由与装配 → 语料回源校验 → 自检。
    """
    # ① 问题
    if not isinstance(question, str):
        raise TutorError("bad_question", "问题必须为字符串")
    stripped = question.strip()
    if not stripped:
        raise TutorError("empty_question", "问题不能为空")
    if len(stripped) > 2000:
        raise TutorError("bad_question", "问题长度超过 2000 字符")
    if "\x00" in question:
        raise TutorError("bad_question", "问题不得包含 NUL 字符")
    if _has_local_path(question):
        raise TutorError("bad_question", "问题不得包含本机路径形状")

    # ② 参数类型
    for name, value in (
        ("knowledge_dir", knowledge_dir),
        ("manifest_path", manifest_path),
        ("index_path", index_path),
        ("corpus_dir", corpus_dir),
    ):
        if value is not None and not _is_path_like(value):
            raise TutorError("bad_argument", f"{name} 必须为 str/PathLike 或 None")

    # ③ manifest
    sources, missing, manifest_resolved = _load_manifest(manifest_path)

    # ④ 知识卡
    cards = _load_cards(knowledge_dir, sources, missing)

    # ⑤ 检索索引
    retrieval = _resolve_retrieval(stripped, index_path)

    # ⑥ 路由与回答装配
    routed = _route(stripped, cards)
    behavior = routed["behavior"]
    intent = routed["intent"]
    reason_code = routed["reason_code"]
    coverage = routed["coverage"]
    claims = routed["claims"]
    system_sections = routed["system_sections"]
    card_ids = routed["card_ids"]
    answer_text = routed["answer"]
    top_citations = _dedupe_citations(claims) if behavior == "answer" else []

    # ⑦ 语料回源校验
    corpus_check, corpus_path = _resolve_corpus(corpus_dir)
    citations_checked = _run_corpus_check(
        claims, corpus_check, corpus_path, manifest_resolved, sources, missing
    )

    validation = {
        "schema_ok": True,
        "claims_checked": len(claims),
        "claims_with_citations": sum(1 for c in claims if c["citations"]),
        "claims_unsupported": sum(1 for c in claims if c["unsupported"]),
        "external_claims": sum(1 for c in claims if c["layer"] == "外部知识"),
        "corpus_check": corpus_check,
        "citations_checked": citations_checked,
    }

    report = {
        "schema_version": SCHEMA_VERSION,
        "report_type": REPORT_TYPE,
        "question": stripped,
        "behavior": behavior,
        "intent": intent,
        "reason_code": reason_code,
        "coverage": coverage,
        "answer": answer_text,
        "claims": claims,
        "citations": top_citations,
        "system_sections": system_sections,
        "card_ids": card_ids,
        "retrieval": retrieval,
        "validation": validation,
        "disclaimer": DISCLAIMER,
    }

    # ⑧ 自检
    check = validate_answer(report, manifest_path=manifest_resolved)
    if check.get("valid") is not True:
        errors = check.get("errors") or []
        detail = "; ".join(
            f"{e.get('code')}: {e.get('detail')}" for e in errors[:3]
        )
        raise TutorError("validation_failed", detail)

    return report


# ---------------------------------------------------------------------------
# validate_answer（17 错误码；任意输入不抛异常）
# ---------------------------------------------------------------------------


def _citation_structure_errors(c, sources: dict, missing: set, where: str) -> list:
    errs: list = []
    if not isinstance(c, dict):
        return [("bad_citation", f"{where}: citation 必须为对象")]
    if set(c.keys()) != CITATION_KEY_SET:
        extra = [k for k in c.keys() if k not in CITATION_KEY_SET]
        lacking = [k for k in CITATION_KEYS if k not in c]
        errs.append(
            ("bad_citation", f"{where}: citation 键不是四字段（缺 {lacking}，多 {extra}）")
        )
    for k in CITATION_KEYS:
        value = c.get(k)
        if not isinstance(value, str) or not value.strip():
            errs.append(("bad_citation", f"{where}: citation.{k} 缺失/非字符串/空串"))
    quote = c.get("quote")
    if isinstance(quote, str):
        if len(quote) > 120:
            errs.append(("bad_citation", f"{where}: quote 超过 120 字符"))
        if "\n" in quote or "\r" in quote:
            errs.append(("bad_citation", f"{where}: quote 含换行"))
    source_id = c.get("source_id")
    if isinstance(source_id, str) and source_id.strip():
        if source_id not in sources or source_id in missing:
            errs.append(("bad_citation", f"{where}: source_id 不在 manifest sources 或属于 missing: {source_id}"))
        else:
            file_value = c.get("file")
            if (
                isinstance(file_value, str)
                and file_value.strip()
                and file_value != _basename(sources[source_id])
            ):
                errs.append(("bad_citation", f"{where}: file 不是 manifest 该 source 的 basename: {file_value}"))
    return errs


def _claim_supports_coverage(claim) -> bool:
    if not isinstance(claim, dict):
        return False
    if claim.get("unsupported") is not False:
        return False
    if claim.get("layer") == "外部知识":
        return False
    citations = claim.get("citations")
    return isinstance(citations, list) and len(citations) > 0


def _validate_system_sections(sections: list, sources: dict, missing: set, add) -> None:
    if not sections:
        add("bad_system_section", "separate_sources 的 system_sections 不能为空")
        return
    seen_ids: list = []
    for idx, section in enumerate(sections):
        where = f"system_sections[{idx}]"
        if not isinstance(section, dict):
            add("bad_system_section", f"{where} 必须为对象")
            continue
        if set(section.keys()) != SYSTEM_SECTION_KEY_SET:
            add("bad_system_section", f"{where} 键不是 8 键")
            continue
        sid = section["system_id"]
        if not isinstance(sid, str) or sid not in SYSTEM_ORDER:
            add("bad_system_section", f"{where}.system_id 非法: {sid!r}")
            continue
        if sid in seen_ids:
            add("bad_system_section", f"{where}.system_id 重复: {sid}")
        seen_ids.append(sid)
        for k in ("label", "scope", "instruments", "source_note"):
            if not isinstance(section[k], str) or not section[k].strip():
                add("bad_system_section", f"{where}.{k} 必须为非空字符串")
        key_terms = section["key_terms"]
        if (
            not isinstance(key_terms, list)
            or not key_terms
            or not all(isinstance(x, str) and x.strip() for x in key_terms)
        ):
            add("bad_system_section", f"{where}.key_terms 必须为非空字符串数组")
        source_ids = section["source_ids"]
        if not isinstance(source_ids, list) or not all(isinstance(x, str) for x in source_ids):
            add("bad_system_section", f"{where}.source_ids 必须为字符串数组")
            source_ids = []
        if section["citations"] != []:
            add("bad_system_section", f"{where}.citations 必须为空数组")
        if sid == "xinshen_premise":
            if not source_ids or any(x not in sources or x in missing for x in source_ids):
                add("bad_system_section", f"{where}.source_ids 必须非空且均在 manifest sources 且不在 missing")
        else:
            if source_ids:
                add("bad_system_section", f"{where}.source_ids 必须为空数组")
            note = section["source_note"]
            if isinstance(note, str) and ("不提供" not in note or "不编造" not in note):
                add("bad_system_section", f"{where}.source_note 必须同时含 不提供 与 不编造")
        for value in _iter_strings(section):
            for word in _scan_banned(value):
                add("banned_word", f"{where} 含禁用词: {word}")
            if _has_local_path(value):
                add("local_path", f"{where} 含本机路径形状")
    if seen_ids:
        if seen_ids[0] != "xinshen_premise":
            add("bad_system_section", "system_sections 第 1 项必须为 xinshen_premise")
        ranks = [SYSTEM_ORDER.index(x) for x in seen_ids]
        if ranks != sorted(ranks):
            add(
                "bad_system_section",
                "system_sections 顺序必须为 xinshen_premise → keyshotvv → trader_wenwen → generic_ict",
            )
        if seen_ids == ["xinshen_premise"]:
            add("bad_system_section", "system_sections 至少需要 1 个非 xinshen 体系")


def _validate_retrieval_obj(retrieval: dict, add) -> None:
    if set(retrieval.keys()) != RETRIEVAL_KEY_SET:
        add("bad_retrieval", "retrieval 键集合不是 6 键")
        return
    index_requested = retrieval["index_requested"]
    index_status = retrieval["index_status"]
    index_used = retrieval["index_used"]
    hit_count = retrieval["hit_count"]
    hits = retrieval["hits"]
    note = retrieval["note"]
    ok = True
    if not isinstance(index_requested, bool):
        add("bad_retrieval", "index_requested 必须为布尔值")
        ok = False
    if not isinstance(index_status, str) or index_status not in RETRIEVAL_STATUSES:
        add("bad_retrieval", f"index_status 非法: {index_status!r}")
        ok = False
    if not isinstance(index_used, bool):
        add("bad_retrieval", "index_used 必须为布尔值")
        ok = False
    if isinstance(hit_count, bool) or not isinstance(hit_count, int) or hit_count < 0:
        add("bad_retrieval", "hit_count 必须为非负整数")
        ok = False
    if not isinstance(hits, list):
        add("bad_retrieval", "hits 必须为数组")
        ok = False
    if not isinstance(note, str):
        add("bad_retrieval", "note 必须为字符串")
        ok = False
    if not ok:
        return
    if (not index_requested) != (index_status == "not_requested"):
        add("bad_retrieval", "index_requested 与 index_status 不一致")
    if index_used != (index_status == "available"):
        add("bad_retrieval", "index_used 与 index_status 不一致")
    if hit_count != len(hits) or hit_count > 5:
        add("bad_retrieval", "hit_count 必须等于 len(hits) 且 ≤5")
    if index_status in ("not_requested", "missing") and hits:
        add("bad_retrieval", "not_requested/missing 时 hits 必须为空")
    if note != RETRIEVAL_NOTES.get(index_status):
        add("bad_retrieval", "note 不是冻结文本")
    for j, hit in enumerate(hits):
        where = f"hits[{j}]"
        if not isinstance(hit, dict) or set(hit.keys()) != HIT_KEY_SET:
            add("bad_retrieval", f"{where} 键不是 6 键")
            continue
        rank = hit["rank"]
        if isinstance(rank, bool) or not isinstance(rank, int) or rank != j + 1:
            add("bad_retrieval", f"{where}.rank 必须为 {j + 1}")
        for k in ("chunk_id", "source_id", "file", "locator"):
            if not isinstance(hit[k], str) or not hit[k].strip():
                add("bad_retrieval", f"{where}.{k} 必须为非空字符串")
        score = hit["score"]
        if isinstance(score, bool) or not isinstance(score, (int, float)):
            add("bad_retrieval", f"{where}.score 必须为数值")


def _validate_validation_obj(validation: dict, claims, add) -> None:
    if set(validation.keys()) != VALIDATION_KEY_SET:
        add("bad_validation", "validation 键集合不是 7 键")
        return
    if validation["schema_ok"] is not True:
        add("bad_validation", "schema_ok 必须为 true")
    for key in (
        "claims_checked", "claims_with_citations", "claims_unsupported",
        "external_claims", "citations_checked",
    ):
        value = validation[key]
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            add("bad_validation", f"{key} 必须为非负整数")
    corpus_check = validation["corpus_check"]
    corpus_ok = isinstance(corpus_check, str) and corpus_check in CORPUS_CHECKS
    if not corpus_ok:
        add("bad_validation", f"corpus_check 非法: {corpus_check!r}")
    claim_list = claims if isinstance(claims, list) else []
    total_instances = 0
    with_citations = 0
    unsupported_count = 0
    external_count = 0
    for claim in claim_list:
        if not isinstance(claim, dict):
            continue
        cits = claim.get("citations")
        if isinstance(cits, list):
            with_citations += 1 if cits else 0
            total_instances += len(cits)
        if claim.get("unsupported") is True:
            unsupported_count += 1
        if claim.get("layer") == "外部知识":
            external_count += 1
    if validation["claims_checked"] != len(claim_list):
        add("bad_validation", "claims_checked 与 claims 数量不一致")
    if validation["claims_with_citations"] != with_citations:
        add("bad_validation", "claims_with_citations 与 claims 不一致")
    if validation["claims_unsupported"] != unsupported_count:
        add("bad_validation", "claims_unsupported 与 claims 不一致")
    if validation["external_claims"] != external_count:
        add("bad_validation", "external_claims 与 claims 不一致")
    citations_checked = validation["citations_checked"]
    is_int = isinstance(citations_checked, int) and not isinstance(citations_checked, bool)
    if corpus_ok and corpus_check != "checked":
        if is_int and citations_checked != 0:
            add("bad_validation", "非 checked 时 citations_checked 必须为 0")
    elif corpus_ok and corpus_check == "checked":
        if is_int and citations_checked != total_instances:
            add("bad_validation", "checked 时 citations_checked 必须等于 claims 中 citation 实例总数")


def validate_answer(answer, *, manifest_path=None) -> dict:
    """校验任意回答对象（§4.5；17 个错误码）；对任意输入不抛异常。"""
    errors: list = []

    def add(code: str, detail: str) -> None:
        errors.append({"code": code, "detail": detail})

    if manifest_path is not None and not _is_path_like(manifest_path):
        return {"valid": False, "errors": [{"code": "bad_manifest", "detail": "manifest_path 必须为 str/PathLike 或 None"}]}
    try:
        sources, missing, _ = _load_manifest(manifest_path)
    except TutorError as exc:
        return {"valid": False, "errors": [{"code": "bad_manifest", "detail": exc.detail}]}

    if not isinstance(answer, dict):
        add("bad_schema", "answer 必须为对象")
        return {"valid": False, "errors": errors}

    # ---- 顶层 schema ----
    keys = list(answer.keys())
    missing_top = [k for k in TOP_KEYS if k not in answer]
    extra_top = [k for k in keys if k not in TOP_KEY_SET]
    if missing_top:
        add("bad_schema", f"缺少顶层键: {missing_top}")
    if extra_top:
        add("bad_schema", f"存在多余顶层键: {extra_top}")

    schema_version = answer.get("schema_version")
    if not isinstance(schema_version, str):
        add("bad_schema", "schema_version 必须为字符串")
    elif schema_version != SCHEMA_VERSION:
        add("bad_schema", f"schema_version 必须为 {SCHEMA_VERSION!r}")
    report_type = answer.get("report_type")
    if not isinstance(report_type, str):
        add("bad_schema", "report_type 必须为字符串")
    elif report_type != REPORT_TYPE:
        add("bad_schema", f"report_type 必须为 {REPORT_TYPE!r}")

    question = answer.get("question")
    question_ok = isinstance(question, str)
    if not question_ok:
        add("bad_schema", "question 必须为字符串")

    behavior = answer.get("behavior")
    behavior_ok = isinstance(behavior, str)
    if not behavior_ok:
        add("bad_schema", "behavior 必须为字符串")
    intent = answer.get("intent")
    intent_ok = isinstance(intent, str)
    if not intent_ok:
        add("bad_schema", "intent 必须为字符串")
    reason_code = answer.get("reason_code")
    reason_type_ok = reason_code is None or isinstance(reason_code, str)
    if not reason_type_ok:
        add("bad_schema", "reason_code 必须为 null 或字符串")
    coverage = answer.get("coverage")
    coverage_ok = isinstance(coverage, str)
    if not coverage_ok:
        add("bad_schema", "coverage 必须为字符串")

    answer_text = answer.get("answer")
    if not isinstance(answer_text, str):
        add("bad_schema", "answer 必须为字符串")
        answer_text = None

    claims = answer.get("claims")
    if not isinstance(claims, list):
        add("bad_schema", "claims 必须为数组")
        claims = None
    citations_top = answer.get("citations")
    if not isinstance(citations_top, list):
        add("bad_schema", "citations 必须为数组")
        citations_top = None
    system_sections = answer.get("system_sections")
    if not isinstance(system_sections, list):
        add("bad_schema", "system_sections 必须为数组")
        system_sections = None
    card_ids = answer.get("card_ids")
    if not isinstance(card_ids, list) or not all(isinstance(x, str) for x in card_ids):
        add("bad_schema", "card_ids 必须为字符串数组")
        card_ids = None
    retrieval = answer.get("retrieval")
    if not isinstance(retrieval, dict):
        add("bad_schema", "retrieval 必须为对象")
        retrieval = None
    validation = answer.get("validation")
    if not isinstance(validation, dict):
        add("bad_schema", "validation 必须为对象")
        validation = None
    disclaimer = answer.get("disclaimer")
    if not isinstance(disclaimer, str):
        add("bad_schema", "disclaimer 必须为字符串")
        disclaimer = None

    # ---- question / disclaimer ----
    if question_ok:
        if not question.strip() or _has_local_path(question):
            add("bad_question", "question 不能为空且不得含本机路径形状")
    if disclaimer is not None and disclaimer != DISCLAIMER:
        add("bad_disclaimer", f"disclaimer 必须为 {DISCLAIMER!r}")

    # ---- behavior / intent / reason_code / coverage / card_ids ----
    if behavior_ok and behavior not in BEHAVIORS:
        add("bad_behavior", f"behavior 非法: {behavior!r}")
    if intent_ok and intent not in INTENTS:
        add("bad_behavior", f"intent 非法: {intent!r}")
    if reason_type_ok and reason_code is not None and reason_code not in REASON_CODES:
        add("bad_behavior", f"reason_code 非法: {reason_code!r}")
    if coverage_ok and coverage not in COVERAGES:
        add("bad_behavior", f"coverage 非法: {coverage!r}")
    if intent_ok and intent in BEHAVIOR_MAP:
        exp_behavior, exp_reason, exp_coverage, exp_cards = BEHAVIOR_MAP[intent]
        if behavior_ok and behavior != exp_behavior:
            add("bad_behavior", f"behavior 与 intent 不匹配: {behavior!r} != {exp_behavior!r}")
        if reason_type_ok and reason_code != exp_reason:
            add("bad_behavior", f"reason_code 与 intent 不匹配: {reason_code!r} != {exp_reason!r}")
        if coverage_ok and coverage != exp_coverage:
            add("bad_behavior", f"coverage 与 intent 不匹配: {coverage!r} != {exp_coverage!r}")
        if card_ids is not None and card_ids != exp_cards:
            add("bad_behavior", f"card_ids 与 intent 不匹配: {card_ids!r} != {exp_cards!r}")
    if behavior_ok and behavior in ("refuse", "separate_sources"):
        if claims is not None and len(claims) > 0:
            add("bad_behavior", "非 answer 行为的 claims 必须为空")
    if behavior_ok and behavior == "answer":
        if claims is not None and len(claims) == 0:
            add("bad_behavior", "answer 行为的 claims 不能为空")
    if coverage_ok and coverage in ("covered", "partial") and claims is not None:
        if not any(_claim_supports_coverage(c) for c in claims):
            add("bad_behavior", "covered/partial 回答缺少非外部、unsupported=false、citations 非空的 claim")

    # ---- claims ----
    if claims is not None:
        for i, claim in enumerate(claims, 1):
            where = f"claims[{i - 1}]"
            if not isinstance(claim, dict):
                add("bad_schema", f"{where} 必须为对象")
                continue
            claim_keys = list(claim.keys())
            if set(claim_keys) != CLAIM_KEY_SET:
                lacking = [k for k in CLAIM_KEYS if k not in claim]
                extra = [k for k in claim_keys if k not in CLAIM_KEY_SET]
                add("bad_schema", f"{where} 键集合不符（缺 {lacking}，多 {extra}）")
                continue

            claim_id = claim["claim_id"]
            if not isinstance(claim_id, str):
                add("bad_schema", f"{where}.claim_id 必须为字符串")
            elif claim_id != f"C{i}":
                add("bad_schema", f"{where}.claim_id 应为 C{i}，实得 {claim_id!r}")

            text = claim["text"]
            text_ok = isinstance(text, str)
            if not text_ok:
                add("bad_schema", f"{where}.text 必须为字符串")
            elif (
                not text.strip()
                or "\n" in text
                or "\r" in text
                or len(text) > 500
                or text != text.strip()
            ):
                add("bad_schema", f"{where}.text 必须为非空单行、首尾无空白且长度 ≤500 的字符串")

            layer = claim["layer"]
            layer_type_ok = isinstance(layer, str)
            layer_ok = layer_type_ok and layer in LAYERS
            if not layer_type_ok:
                add("bad_schema", f"{where}.layer 必须为字符串")
            elif not layer_ok:
                add("bad_layer", f"{where}.layer 非法: {layer!r}")

            unsupported = claim["unsupported"]
            unsupported_ok = isinstance(unsupported, bool)
            if not unsupported_ok:
                add("bad_schema", f"{where}.unsupported 必须为布尔值")

            external_url = claim["external_url"]
            external_url_ok = external_url is None or isinstance(external_url, str)
            if not external_url_ok:
                add("bad_schema", f"{where}.external_url 必须为 null 或字符串")

            claim_citations = claim["citations"]
            if not isinstance(claim_citations, list):
                add("bad_schema", f"{where}.citations 必须为数组")
                claim_citations = []
            for j, citation in enumerate(claim_citations):
                for code, detail in _citation_structure_errors(
                    citation, sources, missing, f"{where}.citations[{j}]"
                ):
                    add(code, detail)

            if layer_ok and unsupported_ok and text_ok and external_url_ok:
                if unsupported:
                    if "素材未覆盖" not in text:
                        add("unsupported_missing_marker", f"{where}.text 缺 素材未覆盖")
                    if layer != "课本归纳" or len(claim_citations) != 0 or external_url is not None:
                        add(
                            "bad_layer",
                            f"{where}: unsupported=true 时必须 layer=课本归纳、citations=[]、external_url=null",
                        )
                elif layer == "外部知识":
                    if len(claim_citations) != 0:
                        add("bad_layer", f"{where}: 外部知识 claim 不得带 citations")
                    if not _valid_external_url(external_url):
                        add("bad_external_url", f"{where}.external_url 不是合法公开 https URL")
                    low = text.lower()
                    if (
                        not text.startswith("【外部知识】")
                        or "小新神" in text
                        or "premise" in low
                        or "xinshen" in low
                    ):
                        add(
                            "bad_external_attribution",
                            f"{where}: 外部知识 claim 须以 【外部知识】 开头且不得提及小新神/Premise/xinshen",
                        )
                else:
                    if external_url is not None:
                        add("bad_layer", f"{where}: 非外部 claim 的 external_url 必须为 null")
                    if len(claim_citations) == 0:
                        add("claim_without_support", f"{where}: 无引用且未标记 素材未覆盖")
                    else:
                        quotes = [
                            normalize(c.get("quote"))
                            for c in claim_citations
                            if isinstance(c, dict)
                        ]
                        norm_text = normalize(text)
                        if layer == "原文":
                            if not any(norm_text in q for q in quotes):
                                add("bad_layer", f"{where}: 原文 claim 的文本不是其引文 quote 的子串")
                        elif layer == "转述":
                            if any(norm_text in q for q in quotes):
                                add("bad_layer", f"{where}: 转述 claim 不得是引文子串（冒充原文）")
                        elif layer == "课本归纳":
                            if any(norm_text in q for q in quotes):
                                add("bad_layer", f"{where}: 课本归纳 claim 不得是引文子串（冒充原文）")
                            if not any(
                                isinstance(c, dict)
                                and isinstance(c.get("source_id"), str)
                                and c["source_id"].startswith("XS-BOOK-")
                                for c in claim_citations
                            ):
                                add("bad_layer", f"{where}: 课本归纳 claim 至少需一条 XS-BOOK- 引用")

            if text_ok:
                for word in _scan_banned(text):
                    add("banned_word", f"{where}.text 含禁用词: {word}")
                if _has_local_path(text):
                    add("local_path", f"{where}.text 含本机路径形状")
            for j, citation in enumerate(claim_citations):
                if isinstance(citation, dict) and isinstance(citation.get("quote"), str):
                    quote = citation["quote"]
                    for word in _scan_banned(quote):
                        add("banned_word", f"{where}.citations[{j}].quote 含禁用词: {word}")
                    if _has_local_path(quote):
                        add("local_path", f"{where}.citations[{j}].quote 含本机路径形状")

    # ---- 顶层 citations ----
    if citations_top is not None:
        for j, citation in enumerate(citations_top):
            for code, detail in _citation_structure_errors(
                citation, sources, missing, f"citations[{j}]"
            ):
                add(code, detail)
            if isinstance(citation, dict) and isinstance(citation.get("quote"), str):
                for word in _scan_banned(citation["quote"]):
                    add("banned_word", f"citations[{j}].quote 含禁用词: {word}")
                if _has_local_path(citation["quote"]):
                    add("local_path", f"citations[{j}].quote 含本机路径形状")
        if claims is not None and all(isinstance(c, dict) for c in claims):
            expected_citations: list = []
            seen_keys: set = set()
            for claim in claims:
                claim_cits = claim.get("citations")
                if not isinstance(claim_cits, list):
                    continue
                for c in claim_cits:
                    if not isinstance(c, dict):
                        continue
                    key = (c.get("source_id"), c.get("file"), c.get("locator"), c.get("quote"))
                    if key not in seen_keys:
                        seen_keys.add(key)
                        expected_citations.append({k: c.get(k) for k in CITATION_KEYS})
            if citations_top != expected_citations:
                add("bad_citation", "顶层 citations 必须等于各 claim citations 按首次出现去重后的列表")

    # ---- system_sections ----
    if system_sections is not None:
        if behavior != "separate_sources":
            if len(system_sections) > 0:
                add("bad_system_section", "非 separate_sources 时 system_sections 必须为空")
        else:
            _validate_system_sections(system_sections, sources, missing, add)

    # ---- retrieval ----
    if retrieval is not None:
        _validate_retrieval_obj(retrieval, add)

    # ---- validation ----
    if validation is not None:
        _validate_validation_obj(validation, claims, add)

    # ---- answer 文本 ----
    if answer_text is not None:
        expected_answer = None
        if behavior_ok and behavior == "refuse" and intent_ok:
            if intent == "refuse_out_of_scope":
                expected_answer = REFUSE_OUT_OF_SCOPE_TEXT + "\n" + DISCLAIMER
            elif intent == "refuse_stock_tip_or_return_promise":
                expected_answer = REFUSE_STOCK_TIP_TEXT + "\n" + DISCLAIMER
        elif behavior_ok and behavior == "separate_sources":
            if system_sections is not None:
                labels = [
                    s.get("label")
                    for s in system_sections
                    if isinstance(s, dict)
                    and s.get("system_id") != "xinshen_premise"
                    and isinstance(s.get("label"), str)
                ]
                if labels:
                    expected_answer = _separate_sources_text(labels)
        elif behavior_ok and behavior == "answer" and intent_ok:
            if intent == "teach_general_not_covered":
                expected_answer = GENERAL_NOT_COVERED_TEXT + "\n" + DISCLAIMER
            elif claims is not None and all(
                isinstance(c, dict) and isinstance(c.get("text"), str) for c in claims
            ):
                expected_answer = "\n".join(c["text"] for c in claims) + "\n" + DISCLAIMER
        if expected_answer is not None and answer_text != expected_answer:
            add("bad_answer_text", "answer 与按 behavior/claims 计算的期望文本不相等")
        for word in _scan_banned(answer_text):
            add("banned_word", f"answer 含禁用词: {word}")
        if _has_local_path(answer_text):
            add("local_path", "answer 含本机路径形状")

    return {"valid": len(errors) == 0, "errors": errors}


# ---------------------------------------------------------------------------
# Markdown 渲染（§4.9）
# ---------------------------------------------------------------------------


def _tpl_str(value, where: str) -> str:
    if not isinstance(value, str):
        raise TutorError("template_error", f"{where} 必须为字符串")
    return value


def _tpl_bool_text(value, where: str) -> str:
    if value is True:
        return "true"
    if value is False:
        return "false"
    raise TutorError("template_error", f"{where} 必须为布尔值")


def _tpl_int(value, where: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TutorError("template_error", f"{where} 必须为整数")
    return value


def _tpl_need(obj: dict, key: str, where: str):
    if key not in obj:
        raise TutorError("template_error", f"{where} 缺字段 {key}")
    return obj[key]


def _tpl_citation(c, where: str) -> dict:
    if not isinstance(c, dict):
        raise TutorError("template_error", f"{where} 必须为对象")
    out = {}
    for key in CITATION_KEYS:
        out[key] = _tpl_str(_tpl_need(c, key, where), f"{where}.{key}")
    return out


def _render_claims_section(report: dict) -> str:
    claims = _tpl_need(report, "claims", "report")
    if not isinstance(claims, list):
        raise TutorError("template_error", "report.claims 必须为数组")
    if not claims:
        return "（无）"
    blocks = []
    for idx, claim in enumerate(claims):
        where = f"claims[{idx}]"
        if not isinstance(claim, dict):
            raise TutorError("template_error", f"{where} 必须为对象")
        claim_id = _tpl_str(_tpl_need(claim, "claim_id", where), f"{where}.claim_id")
        layer = _tpl_str(_tpl_need(claim, "layer", where), f"{where}.layer")
        unsupported = _tpl_bool_text(
            _tpl_need(claim, "unsupported", where), f"{where}.unsupported"
        )
        text = _tpl_str(_tpl_need(claim, "text", where), f"{where}.text")
        external_url = _tpl_need(claim, "external_url", where)
        if external_url is not None and not isinstance(external_url, str):
            raise TutorError("template_error", f"{where}.external_url 必须为 null 或字符串")
        citations_raw = _tpl_need(claim, "citations", where)
        if not isinstance(citations_raw, list):
            raise TutorError("template_error", f"{where}.citations 必须为数组")
        citations = [
            _tpl_citation(c, f"{where}.citations[{j}]")
            for j, c in enumerate(citations_raw)
        ]
        lines = [
            f"### {claim_id}｜{layer}｜unsupported={unsupported}",
            f"- 文本：{text}",
            f"- 外部链接：{external_url if external_url is not None else '（无）'}",
            "- 引用：",
        ]
        if citations:
            for c in citations:
                lines.append(
                    f"  - {c['source_id']}｜{c['file']}｜{c['locator']}｜{c['quote']}"
                )
        else:
            lines.append("  - （无）")
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)


def _render_citations_section(report: dict) -> str:
    citations_raw = _tpl_need(report, "citations", "report")
    if not isinstance(citations_raw, list):
        raise TutorError("template_error", "report.citations 必须为数组")
    if not citations_raw:
        return "（无）"
    lines = []
    for j, c in enumerate(citations_raw):
        citation = _tpl_citation(c, f"citations[{j}]")
        lines.append(
            f"- {citation['source_id']}｜{citation['file']}｜{citation['locator']}｜{citation['quote']}"
        )
    return "\n".join(lines)


def _render_system_sections_section(report: dict) -> str:
    sections = _tpl_need(report, "system_sections", "report")
    if not isinstance(sections, list):
        raise TutorError("template_error", "report.system_sections 必须为数组")
    if not sections:
        return "（无）"
    blocks = []
    for idx, section in enumerate(sections):
        where = f"system_sections[{idx}]"
        if not isinstance(section, dict):
            raise TutorError("template_error", f"{where} 必须为对象")
        system_id = _tpl_str(_tpl_need(section, "system_id", where), f"{where}.system_id")
        label = _tpl_str(_tpl_need(section, "label", where), f"{where}.label")
        scope = _tpl_str(_tpl_need(section, "scope", where), f"{where}.scope")
        instruments = _tpl_str(_tpl_need(section, "instruments", where), f"{where}.instruments")
        key_terms_raw = _tpl_need(section, "key_terms", where)
        if not isinstance(key_terms_raw, list) or not all(isinstance(x, str) for x in key_terms_raw):
            raise TutorError("template_error", f"{where}.key_terms 必须为字符串数组")
        source_ids_raw = _tpl_need(section, "source_ids", where)
        if not isinstance(source_ids_raw, list) or not all(isinstance(x, str) for x in source_ids_raw):
            raise TutorError("template_error", f"{where}.source_ids 必须为字符串数组")
        source_note = _tpl_str(_tpl_need(section, "source_note", where), f"{where}.source_note")
        citations_raw = _tpl_need(section, "citations", where)
        if not isinstance(citations_raw, list):
            raise TutorError("template_error", f"{where}.citations 必须为数组")
        citations = [
            _tpl_citation(c, f"{where}.citations[{j}]")
            for j, c in enumerate(citations_raw)
        ]
        source_ids_text = ", ".join(source_ids_raw) if source_ids_raw else "（无）"
        lines = [
            f"### {label}（system_id={system_id}）",
            f"- 范围：{scope}",
            f"- 品种：{instruments}",
            f"- 关键术语：{', '.join(key_terms_raw)}",
            f"- 来源 ID：{source_ids_text}",
            f"- 来源说明：{source_note}",
        ]
        if citations:
            lines.append("- 引用：")
            for c in citations:
                lines.append(
                    f"  - {c['source_id']}｜{c['file']}｜{c['locator']}｜{c['quote']}"
                )
        else:
            lines.append("- 引用：（无）")
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)


def _render_retrieval_section(report: dict) -> str:
    retrieval = _tpl_need(report, "retrieval", "report")
    if not isinstance(retrieval, dict):
        raise TutorError("template_error", "report.retrieval 必须为对象")
    index_requested = _tpl_bool_text(
        _tpl_need(retrieval, "index_requested", "retrieval"), "retrieval.index_requested"
    )
    index_status = _tpl_str(
        _tpl_need(retrieval, "index_status", "retrieval"), "retrieval.index_status"
    )
    index_used = _tpl_bool_text(
        _tpl_need(retrieval, "index_used", "retrieval"), "retrieval.index_used"
    )
    hit_count = _tpl_int(_tpl_need(retrieval, "hit_count", "retrieval"), "retrieval.hit_count")
    note = _tpl_str(_tpl_need(retrieval, "note", "retrieval"), "retrieval.note")
    hits_raw = _tpl_need(retrieval, "hits", "retrieval")
    if not isinstance(hits_raw, list):
        raise TutorError("template_error", "retrieval.hits 必须为数组")
    lines = [
        f"- index_requested={index_requested}；index_status={index_status}；index_used={index_used}；hit_count={hit_count}",
        f"- note：{note}",
        "- hits：",
    ]
    if not hits_raw:
        lines.append("  - （无）")
    else:
        for j, hit in enumerate(hits_raw):
            where = f"retrieval.hits[{j}]"
            if not isinstance(hit, dict):
                raise TutorError("template_error", f"{where} 必须为对象")
            rank = _tpl_int(_tpl_need(hit, "rank", where), f"{where}.rank")
            chunk_id = _tpl_str(_tpl_need(hit, "chunk_id", where), f"{where}.chunk_id")
            source_id = _tpl_str(_tpl_need(hit, "source_id", where), f"{where}.source_id")
            file_name = _tpl_str(_tpl_need(hit, "file", where), f"{where}.file")
            locator = _tpl_str(_tpl_need(hit, "locator", where), f"{where}.locator")
            score = _tpl_need(hit, "score", where)
            if isinstance(score, bool) or not isinstance(score, (int, float)):
                raise TutorError("template_error", f"{where}.score 必须为数值")
            lines.append(
                f"  - rank={rank}｜chunk_id={chunk_id}｜source_id={source_id}｜file={file_name}｜locator={locator}｜score={json.dumps(score)}"
            )
    return "\n".join(lines)


def _render_validation_section(report: dict) -> str:
    validation = _tpl_need(report, "validation", "report")
    if not isinstance(validation, dict):
        raise TutorError("template_error", "report.validation 必须为对象")
    schema_ok = _tpl_bool_text(
        _tpl_need(validation, "schema_ok", "validation"), "validation.schema_ok"
    )
    claims_checked = _tpl_int(
        _tpl_need(validation, "claims_checked", "validation"), "validation.claims_checked"
    )
    claims_with = _tpl_int(
        _tpl_need(validation, "claims_with_citations", "validation"),
        "validation.claims_with_citations",
    )
    claims_unsupported = _tpl_int(
        _tpl_need(validation, "claims_unsupported", "validation"),
        "validation.claims_unsupported",
    )
    external_claims = _tpl_int(
        _tpl_need(validation, "external_claims", "validation"), "validation.external_claims"
    )
    corpus_check = _tpl_str(
        _tpl_need(validation, "corpus_check", "validation"), "validation.corpus_check"
    )
    citations_checked = _tpl_int(
        _tpl_need(validation, "citations_checked", "validation"),
        "validation.citations_checked",
    )
    return (
        f"- schema_ok={schema_ok}；claims_checked={claims_checked}；"
        f"claims_with_citations={claims_with}；claims_unsupported={claims_unsupported}；"
        f"external_claims={external_claims}；corpus_check={corpus_check}；"
        f"citations_checked={citations_checked}"
    )


def render_answer_markdown(report, *, template_path=None) -> str:
    """用 ``templates/tutor-answer.md`` 渲染回答 dict（纯函数，不写文件）。"""
    if template_path is not None and not _is_path_like(template_path):
        raise TutorError("bad_argument", "template_path 必须为 str/PathLike 或 None")
    path = Path(template_path) if template_path is not None else _default_template_path()
    try:
        template = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise TutorError("template_error", f"无法读取模板文件: {exc.__class__.__name__}") from None
    for name in _PLACEHOLDER_RE.findall(template):
        if name not in TEMPLATE_PLACEHOLDER_SET:
            raise TutorError("template_error", f"未知占位符: {{{{{name}}}}}")
    if not isinstance(report, dict):
        raise TutorError("template_error", "report 必须为对象")

    present = set(_PLACEHOLDER_RE.findall(template))
    values: dict = {}

    if "title" in present:
        values["title"] = TITLE_TEXT
    if "question" in present:
        values["question"] = _tpl_str(_tpl_need(report, "question", "report"), "report.question")
    if "behavior" in present:
        values["behavior"] = _tpl_str(_tpl_need(report, "behavior", "report"), "report.behavior")
    if "intent" in present:
        values["intent"] = _tpl_str(_tpl_need(report, "intent", "report"), "report.intent")
    if "reason_code" in present:
        reason = _tpl_need(report, "reason_code", "report")
        if reason is None:
            values["reason_code"] = "null"
        elif isinstance(reason, str):
            values["reason_code"] = reason
        else:
            raise TutorError("template_error", "report.reason_code 必须为 null 或字符串")
    if "coverage" in present:
        values["coverage"] = _tpl_str(_tpl_need(report, "coverage", "report"), "report.coverage")
    if "card_ids" in present:
        card_ids = _tpl_need(report, "card_ids", "report")
        if not isinstance(card_ids, list) or not all(isinstance(x, str) for x in card_ids):
            raise TutorError("template_error", "report.card_ids 必须为字符串数组")
        values["card_ids"] = ", ".join(card_ids) if card_ids else "（无）"
    if "answer" in present:
        values["answer"] = _tpl_str(_tpl_need(report, "answer", "report"), "report.answer")
    if "disclaimer" in present:
        values["disclaimer"] = _tpl_str(_tpl_need(report, "disclaimer", "report"), "report.disclaimer")
    if "claims_section" in present:
        values["claims_section"] = _render_claims_section(report)
    if "citations_section" in present:
        values["citations_section"] = _render_citations_section(report)
    if "system_sections_section" in present:
        values["system_sections_section"] = _render_system_sections_section(report)
    if "retrieval_section" in present:
        values["retrieval_section"] = _render_retrieval_section(report)
    if "validation_section" in present:
        values["validation_section"] = _render_validation_section(report)

    rendered = _PLACEHOLDER_RE.sub(lambda match: values[match.group(1)], template)
    rendered = rendered.replace("\r\n", "\n").replace("\r", "\n")
    rendered = rendered.rstrip("\n") + "\n"
    return rendered


# ---------------------------------------------------------------------------
# CLI（§4.1.2）
# ---------------------------------------------------------------------------


def _write_stream(stream, text: str) -> None:
    data = text.encode("utf-8")
    buffer = getattr(stream, "buffer", None)
    if buffer is not None:
        buffer.write(data)
        buffer.flush()
    else:
        stream.write(text)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python3 -m premise_distill.tutor",
        description="ICT 教学问答 v0：基于小新神公开知识资产与教学卡的确定性检索问答（仅供学习研究，不构成投资建议）。",
    )
    parser.add_argument("question", help="问题文本（自然语言）")
    parser.add_argument(
        "--format", choices=["json", "md"], default="json", help="输出格式（默认 json）"
    )
    parser.add_argument("--out", default=None, help="输出文件路径（不传则写 stdout）")
    parser.add_argument(
        "--knowledge-dir", default=None, help="知识目录路径（默认仓库 knowledge/）"
    )
    parser.add_argument(
        "--manifest", default=None, help="source manifest 路径（默认仓库 knowledge/source_manifest.json）"
    )
    parser.add_argument(
        "--template", default=None, help="Markdown 模板路径（默认 templates/tutor-answer.md）"
    )
    parser.add_argument(
        "--index", default=None, help="可选检索索引路径（默认不启用；缺失时降级 missing）"
    )
    corpus_group = parser.add_mutually_exclusive_group()
    corpus_group.add_argument(
        "--corpus", default=None, metavar="PATH", help="语料根目录（只读回源校验；显式指定）"
    )
    corpus_group.add_argument(
        "--no-corpus",
        action="store_true",
        help="禁用语料回源校验（对应 corpus_dir=\"\"，corpus_check=skipped_disabled）",
    )
    return parser


def main(argv=None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    if args.no_corpus:
        corpus_arg = ""
    elif args.corpus is not None:
        corpus_arg = args.corpus
    else:
        corpus_arg = None
    try:
        report = answer_question(
            args.question,
            knowledge_dir=args.knowledge_dir,
            manifest_path=args.manifest,
            index_path=args.index,
            corpus_dir=corpus_arg,
        )
        if args.format == "md":
            output = render_answer_markdown(report, template_path=args.template)
        else:
            output = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        if args.out is not None:
            try:
                with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
                    handle.write(output)
            except OSError as exc:
                _write_stream(sys.stderr, f"ERROR: bad_argument: 无法写入 --out 文件: {exc.__class__.__name__}\n")
                return 2
            retrieval = report["retrieval"]
            summary = (
                f"behavior={report['behavior']} intent={report['intent']} "
                f"coverage={report['coverage']} claims={len(report['claims'])} "
                f"citations={len(report['citations'])} "
                f"system_sections={len(report['system_sections'])} "
                f"index_status={retrieval['index_status']}\n"
            )
            _write_stream(sys.stdout, summary)
        else:
            _write_stream(sys.stdout, output)
        return 0
    except TutorError as exc:
        _write_stream(sys.stderr, f"ERROR: {exc.code}: {exc.detail}\n")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
