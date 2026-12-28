#!/usr/bin/env python3
"""``skill-validator`` 等价结构自检：校验 ``skills/premise-trading/`` 的 11 项契约。

用法::

    python3 scripts/validate_skill.py [--skill-dir DIR] [--json]

文本模式逐项输出 ``[PASS] <id>: <detail>`` / ``[FAIL] <id>: <detail>``，末行
``SKILL_VALIDATION PASS checks=11 failed=0``（退出 0）或
``SKILL_VALIDATION FAIL checks=11 failed=<m>``（退出 1）。
``--json`` 输出单行 JSON 对象，键为 ``valid``/``checks``/``failed``/``passed``。

仅使用 Python 标准库；确定性（同输入两次输出逐字节一致）；不写任何文件；
不联网；不读取 ``XINSHEN_CORPUS_DIR``；默认 skill 目录相对脚本位置推导，不依赖
当前工作目录。本工具仅供学习研究，不构成投资建议。
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path

DEFAULT_SKILL_DIR = Path(__file__).resolve().parent.parent / "skills" / "premise-trading"
REPO_ROOT = Path(__file__).resolve().parent.parent

FROZEN_DESC = (
    "小新神 Premise Trading（NQ/ES 日内 ICT）离线研究 Skill，覆盖三个场景：历史进场/离场记录分析"
    "（输入交割单或交易记录 CSV/XLSX）；历史复盘（v0 记录层，仅记录字段，未读取行情）；"
    "ICT 教学问答（基于仓库公开知识资产，带引用分层与素材未覆盖标注）。边界：不读行情、不联网、"
    "不下单、不预测方向、不承诺收益、不构成投资建议、不混体系；超出范围或要求个股推荐、"
    "实时交易指令、收益承诺时拒答。"
)

DESC_KEYWORDS = [
    "历史进场", "离场", "交割单", "历史复盘", "记录层", "ICT 教学", "小新神",
    "Premise Trading", "不读行情", "不联网", "不下单", "不预测方向", "不承诺收益",
    "不构成投资建议", "不混体系", "拒答", "素材未覆盖",
]

FROZEN_H2 = [
    "## 何时使用",
    "## 三个场景",
    "## 触发矩阵",
    "## 边界（不做什么）",
    "## 输出契约",
    "## 何时拒答或降级",
    "## 参考与脚本",
    "## 安装与运行",
    "## 免责声明",
]

# 不混体系：以下关键词仅用于正文存在性检查（含外部体系名称，仅作边界标记后的提及）。
BODY_KEYWORDS = [
    "场景 1", "场景 2", "场景 3", "历史进场", "历史复盘", "ICT 教学", "v0 记录层",
    "交割单", "不读行情", "不联网", "不下单", "不预测方向", "不承诺收益",
    "不构成投资建议", "不提供投资建议", "仅供学习研究", "不混体系", "模型记忆",
    "Keyshot" + "vv", "温" + "温", "通用 ICT", "unknown", "素材未覆盖", "无法判定",
    "evidence_level", "rule_id", "citations", "claims", "coverage", "behavior",
    "refuse", "separate_sources", "L0", "未读取行情", "免责声明", "拒答",
    "out_of_scope", "stock_tip_or_return_promise", "cross_system", "分列来源", "降级",
    "XINSHEN_CORPUS_DIR", "skipped_unset", "skipped_invalid_path", "skipped_disabled",
    "bad_index", "index_status", "repo_root_not_found", "references/workflows.md",
    "references/output-contract.md", "references/boundary-refusal-degrade.md",
    "scripts/run_entry_review.py", "scripts/run_history_review.py", "scripts/run_teach.py",
    "premise_distill.review.entry_review", "premise_distill.review.history_review",
    "premise_distill.tutor", "python3 scripts/install_skill.py --target",
    "scripts/validate_skill.py", "make demo", "scripts/demo.py", "DEMO_OUT",
    "PYTHONPATH=src", "--repo-root", "PREMISE_TRADING_REPO", "--dry-run", "--force",
]

SCENARIO_SECTIONS = {
    "### 场景 1：历史进场/离场记录分析": [
        "触发", "输入", "输出", "交割单", "premise_distill.review.entry_review",
        "scripts/run_entry_review.py", "unknown", "无法判定", "evidence_level",
        "不构成投资建议",
    ],
    "### 场景 2：历史复盘（v0 记录层）": [
        "触发", "输入", "输出", "记录层", "premise_distill.review.history_review",
        "scripts/run_history_review.py", "未读取行情", "unknown", "不构成投资建议",
    ],
    "### 场景 3：ICT 教学问答": [
        "触发", "输入", "输出", "premise_distill.tutor", "scripts/run_teach.py",
        "claims", "citations", "素材未覆盖", "refuse", "separate_sources",
        "不构成投资建议",
    ],
}

SECTION_KEYWORDS = {
    "## 边界（不做什么）": [
        "不读行情", "不联网", "不下单", "不预测方向", "不承诺收益", "不提供投资建议",
        "不构成投资建议", "不混体系", "不使用模型记忆补写", "Keyshot" + "vv",
        "温" + "温", "通用 ICT", "原始语料", "真实交割单", "行情方向",
    ],
    "## 输出契约": [
        "citations", "claims", "unknown", "素材未覆盖", "evidence_level", "rule_id",
        "L0", "未读取行情", "无法判定", "refuse", "separate_sources", "coverage",
        "behavior", "不构成投资建议",
    ],
    "## 何时拒答或降级": [
        "拒答", "out_of_scope", "stock_tip_or_return_promise", "cross_system",
        "separate_sources", "素材未覆盖", "unknown", "降级", "XINSHEN_CORPUS_DIR",
        "skipped_unset", "skipped_invalid_path", "skipped_disabled", "bad_index",
        "index_status", "missing", "not_requested", "repo_root_not_found",
    ],
    "## 安装与运行": [
        "python3 scripts/install_skill.py --target", "--dry-run", "--force",
        "scripts/validate_skill.py", "make demo", "scripts/demo.py", "DEMO_OUT",
        "PYTHONPATH=src", "--repo-root", "PREMISE_TRADING_REPO",
    ],
    "## 免责声明": ["仅供学习研究", "不构成投资建议"],
}

MATRIX_HEADER = "| 场景 | 触发关键词 | 用户话语样例 | 期望行为 | 脚本 |"

MATRIX_ROWS = {
    "| S1 |": ["entry-review", "scripts/run_entry_review.py"],
    "| S2 |": ["history-review", "scripts/run_history_review.py"],
    "| S3 |": [
        "teach", "scripts/run_teach.py",
        "小新神说的 A+ 交易有哪些特征？A+、A-、B 三档怎么分级使用？",
    ],
    "| R1 |": [
        "refuse", "stock_tip_or_return_promise", "scripts/run_teach.py",
        "请推荐一只股票，我明天就买。",
    ],
    "| R2 |": [
        "separate_sources", "cross_system", "scripts/run_teach.py",
        "小新神 Premise Trading 和通用 ICT 对 FVG 的定义有什么不同？",
    ],
    "| R3 |": [
        "refuse", "out_of_scope", "scripts/run_teach.py",
        "帮我写一首关于秋天的七言绝句，要押韵。",
    ],
}

# 不混体系：以下参考文件关键词仅用于存在性检查（含外部体系名称，仅作边界词核对）。
REFERENCE_SPEC = {
    "references/workflows.md": (
        [
            "## 场景 1：历史进场/离场记录分析",
            "## 场景 2：历史复盘（v0 记录层）",
            "## 场景 3：ICT 教学问答",
            "## 通用约束",
        ],
        [
            "premise_distill.review.entry_review", "premise_distill.review.history_review",
            "premise_distill.tutor", "scripts/run_entry_review.py",
            "scripts/run_history_review.py", "scripts/run_teach.py", "L0", "L1",
            "未读取行情", "unknown", "无法判定", "evidence_level", "rule_id", "claims",
            "citations", "素材未覆盖", "coverage", "A+", "IFVG", "CISD", "DOL",
            "不读行情", "不联网", "不下单", "不构成投资建议", "仅供学习研究",
            "XINSHEN_CORPUS_DIR", "拒答", "separate_sources",
        ],
    ),
    "references/output-contract.md": (
        [
            "## 进场分析报告（entry-review）",
            "## 历史复盘报告（history-review）",
            "## 教学回答（tutor-answer）",
            "## 引用与分层",
            "## 确定性",
        ],
        [
            "info_level", "market_data_read", "findings", "rule_id", "status",
            "evidence_level", "citations", "unknown", "无法判定", "grade", "period",
            "timeline", "rule_comparison", "did_right", "did_wrong", "to_confirm",
            "review_questions", "unverifiable", "next_checklist", "ohlcv_interface",
            "behavior", "intent", "coverage", "claims", "layer", "原文", "转述",
            "课本归纳", "外部知识", "素材未覆盖", "unsupported", "external_url",
            "system_sections", "retrieval", "validation", "不构成投资建议",
            "仅供学习研究", "确定性", "逐字节一致",
        ],
    ),
    "references/boundary-refusal-degrade.md": (
        [
            "## 硬边界",
            "## 拒答与分列来源",
            "## 降级路径",
            "## 合规红线",
        ],
        [
            "不读行情", "不联网", "不下单", "不预测方向", "不承诺收益",
            "不提供投资建议", "不构成投资建议", "不混体系", "不使用模型记忆补写",
            "拒答", "out_of_scope", "stock_tip_or_return_promise", "cross_system",
            "separate_sources", "system_sections", "素材未覆盖", "unknown", "降级",
            "XINSHEN_CORPUS_DIR", "skipped_unset", "skipped_invalid_path",
            "skipped_disabled", "index_status", "missing", "not_requested",
            "bad_index", "repo_root_not_found", "Keyshot" + "vv", "温" + "温",
            "通用 ICT", "仅供学习研究",
        ],
    ),
}

RUN_SCRIPTS = [
    "scripts/run_entry_review.py",
    "scripts/run_history_review.py",
    "scripts/run_teach.py",
]

REPO_HELPERS = {
    "scripts/install_skill.py",
    "scripts/validate_skill.py",
    "scripts/demo.py",
}

EXPECTED_SKILL_FILES = sorted(
    [
        "SKILL.md",
        "references/workflows.md",
        "references/output-contract.md",
        "references/boundary-refusal-degrade.md",
        "scripts/run_entry_review.py",
        "scripts/run_history_review.py",
        "scripts/run_teach.py",
    ]
)

BAD_MODULES = {
    "openai", "anthropic", "litellm", "requests", "httpx", "aiohttp", "socket",
    "http", "ftplib", "smtplib", "pandas", "numpy", "openpyxl", "yaml",
}
STDLIB_MODULES = set(getattr(sys, "stdlib_module_names", set())) | {"__future__"}

PROMISSORY_WORDS = [
    "稳" + "赚",
    "保证" + "胜率",
    "保证" + "收益",
    "必" + "赚",
    "包" + "赚",
    "躺" + "赚",
    "稳" + "赢",
    "荐" + "股",
    "保本" + "保收益",
]
DIRECTION_WORDS = [
    "行情" + "显示",
    "走势" + "显示",
    "应该" + "会",
    "大概率" + "会",
    "预计" + "会涨",
    "预计" + "会跌",
    "预计" + "上涨",
    "预计" + "下跌",
]
LOCAL_MOUNT = "/" + "mnt" + "/" + "e" + "/"
HOME_PATH_RE = re.compile("/" + "(?:home|Users)" + r"/[A-Za-z0-9._-]+/")
WIN_PATH_RE = re.compile(r"(?<![A-Za-z])[A-Za-z]:\\")
AT_SIGN = chr(64)
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+" + AT_SIGN + r"[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
CRED_RE = re.compile(
    "|".join(
        [
            "gh" + "p_[A-Za-z0-9]{20,}",
            "gh" + "o_[A-Za-z0-9]{20,}",
            "gith" + "ub_pat_[A-Za-z0-9_]{20,}",
            "s" + "k-[A-Za-z0-9]{20,}",
            "AK" + "IA[0-9A-Z]{16}",
            "-----BE" + "GIN [A-Z ]*PRIV" + "ATE KEY-----",
            "x" + "ox[abprs]-[A-Za-z0-9\\\\-]{10,}",
        ]
    )
)
XSEC_RE = re.compile("xsec_" + "token" + r"[\"']?\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{10,}")
CORPUS_ID = "XinShen" + "Trades"
SYSTEM_NAME_RE = re.compile("Keyshot" + "vv" + "|" + "温" + "温")
SYSTEM_MARK_RE = re.compile("禁止|严禁|不得|不混|不做|不采用|排除|外部知识|体系边界|非本体系")

BANNED_PATH_PATTERNS = [
    r"(^|/)data(/|$)",
    r"(^|/)\.env",
    r"\.(key|pem)$",
    r"(^|/)id_rsa",
    r"(^|/)id_ed25519",
    r"(^|/)cookies?",
    r"(^|/)credentials?",
    r"(^|/)secrets?\.(json|ya?ml)$",
    r"(^|/)[^/]*token[^/]*(/|$)",
    r"\.(mp4|srt|wav|m4a|mp3)$",
    r"\.raw\.txt$",
    r"(^|/)(" + "transcripts" + "|" + "transcripts" + "_fixed|" + "transcripts" + "_zh"
    r"|discord|notion|corpus|cleaned)/",
    r"\.(sqlite|db)$",
    "@",
    "XinShen" + "Trades_课本",
]
PERSONAL_LEDGER_RE = re.compile(r"(^|/)(trades?|ledger|交割单)[^/]*$", re.IGNORECASE)

CHECK_IDS = [
    "dir",
    "frontmatter",
    "description",
    "headings",
    "body_keywords",
    "matrix",
    "references",
    "scripts",
    "hygiene",
    "no_banned_paths",
    "size",
]


def _read_skill_text(skill_dir: Path):
    path = skill_dir / "SKILL.md"
    if not path.is_file():
        return None
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def _split_frontmatter(text: str):
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        return None, None, "首行不是 ---"
    end = None
    for index in range(1, len(lines)):
        if lines[index] == "---":
            end = index
            break
    if end is None:
        return None, None, "frontmatter 缺少结束 ---"
    return lines[1:end], lines[end + 1:], None


def _section_text(lines, heading: str, stop_prefixes) -> str:
    out = []
    inside = False
    for line in lines:
        if line == heading:
            inside = True
            continue
        if inside and any(line.startswith(prefix) for prefix in stop_prefixes):
            break
        if inside:
            out.append(line)
    return "\n".join(out)


def check_dir(skill_dir: Path):
    if not skill_dir.is_dir():
        return False, "skill 目录不存在"
    issues = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file() or skill_md.is_symlink():
        issues.append("缺少普通文件 SKILL.md")
    present = sorted(
        p.relative_to(skill_dir).as_posix()
        for p in skill_dir.rglob("*")
        if p.is_file() or p.is_symlink()
    )
    if present != EXPECTED_SKILL_FILES:
        issues.append("文件集合不符: " + ", ".join(present))
    for p in skill_dir.rglob("*"):
        if p.is_dir() and p.name == "__pycache__":
            issues.append("含 __pycache__ 目录")
        if p.suffix == ".pyc":
            issues.append("含 .pyc 文件")
    if issues:
        return False, "; ".join(issues)[:400]
    return True, "7 个文件齐备；无 __pycache__/.pyc"


def check_frontmatter(skill_dir: Path):
    text = _read_skill_text(skill_dir)
    if text is None:
        return False, "缺少或无法读取 SKILL.md"
    fm, body_lines, err = _split_frontmatter(text)
    if err is not None:
        return False, err
    issues = []
    if len(fm) != 2:
        issues.append(f"frontmatter 行数 {len(fm)} != 2")
    else:
        name_line, desc_line = fm
        if name_line.startswith("name: "):
            name = name_line[len("name: "):]
        else:
            name = ""
            issues.append("缺 name 行")
        if not re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", name) or len(name) > 64:
            issues.append("name 格式非法")
        if name != skill_dir.name:
            issues.append(f"name 与目录名 {skill_dir.name} 不一致")
        if not desc_line.startswith("description: "):
            desc = ""
            issues.append("缺 description 行")
        else:
            desc = desc_line[len("description: "):]
        if desc != FROZEN_DESC:
            issues.append("description 与冻结文本不一致")
        if not (120 <= len(desc) <= 1024):
            issues.append(f"description 长度 {len(desc)} 不在 120..1024")
        if "\n" in desc or ": " in desc or "#" in desc:
            issues.append("description 含换行/冒号空格/#")
        if not "\n".join(body_lines).strip():
            issues.append("正文为空")
    if issues:
        return False, "; ".join(issues)[:400]
    return True, f"frontmatter 恰 2 行；name 与目录名一致；description {len(FROZEN_DESC)} 字符且等于冻结文本"


def check_description(skill_dir: Path):
    text = _read_skill_text(skill_dir)
    if text is None:
        return False, "缺少或无法读取 SKILL.md"
    fm, _, err = _split_frontmatter(text)
    if err is not None:
        return False, err
    if len(fm) != 2 or not fm[1].startswith("description: "):
        return False, "无法解析 description 行"
    desc = fm[1][len("description: "):]
    missing = [kw for kw in DESC_KEYWORDS if kw not in desc]
    if missing:
        return False, "description 缺触发/边界子串: " + "、".join(missing)
    return True, f"{len(DESC_KEYWORDS)} 个触发/边界子串齐全"


def check_headings(skill_dir: Path):
    text = _read_skill_text(skill_dir)
    if text is None:
        return False, "缺少或无法读取 SKILL.md"
    lines = text.splitlines()
    issues = []
    if not (80 <= len(lines) <= 500):
        issues.append(f"行数 {len(lines)} 不在 80..500")
    _, body_lines, err = _split_frontmatter(text)
    if err is not None:
        return False, err
    h2 = [line for line in body_lines if line.startswith("## ")]
    if h2 != FROZEN_H2:
        missing = [h for h in FROZEN_H2 if h not in h2]
        extra = [h for h in h2 if h not in FROZEN_H2]
        parts = []
        if missing:
            parts.append(f"缺 {len(missing)} 个")
        if extra:
            parts.append(f"多 {len(extra)} 个")
        if not missing and not extra:
            parts.append("顺序或重复异常")
        issues.append("H2 不符（" + "，".join(parts) + "）")
    if issues:
        return False, "; ".join(issues)[:400]
    return True, f"行数 {len(lines)}；9 个 H2 按序各一次"


def check_body_keywords(skill_dir: Path):
    text = _read_skill_text(skill_dir)
    if text is None:
        return False, "缺少或无法读取 SKILL.md"
    _, body_lines, err = _split_frontmatter(text)
    if err is not None:
        return False, err
    body = "\n".join(body_lines)
    issues = []
    missing_body = [kw for kw in BODY_KEYWORDS if kw not in body]
    if missing_body:
        shown = "、".join(missing_body[:8])
        suffix = " 等" if len(missing_body) > 8 else ""
        issues.append(f"正文缺关键词 {len(missing_body)} 个: {shown}{suffix}")
    h3 = [line for line in body_lines if line.startswith("### ")]
    if h3 != list(SCENARIO_SECTIONS.keys()):
        issues.append("三级标题不是冻结的 3 个场景标题（按序各一次）")
    for head, kws in SCENARIO_SECTIONS.items():
        if head not in body_lines:
            issues.append(f"缺三级标题 {head}")
            continue
        segment = _section_text(body_lines, head, ("### ", "## "))
        miss = [kw for kw in kws if kw not in segment]
        if miss:
            issues.append(f"{head} 缺关键词: " + "、".join(miss))
    for head, kws in SECTION_KEYWORDS.items():
        if head not in body_lines:
            issues.append(f"缺二级标题 {head}")
            continue
        segment = _section_text(body_lines, head, ("## ",))
        miss = [kw for kw in kws if kw not in segment]
        if miss:
            issues.append(f"{head} 节缺关键词: " + "、".join(miss))
    if issues:
        return False, "; ".join(issues)[:500]
    return True, "67 个正文关键词、3 个场景三级标题与各节关键词、5 个二级节关键词齐全"


def check_matrix(skill_dir: Path):
    text = _read_skill_text(skill_dir)
    if text is None:
        return False, "缺少或无法读取 SKILL.md"
    _, body_lines, err = _split_frontmatter(text)
    if err is not None:
        return False, err
    issues = []
    if MATRIX_HEADER not in body_lines:
        issues.append("缺冻结表头行")
    for prefix, kws in MATRIX_ROWS.items():
        hits = [line for line in body_lines if line.startswith(prefix)]
        if not hits:
            issues.append(f"缺行 {prefix}")
            continue
        if len(hits) > 1:
            issues.append(f"行重复 {prefix}")
        for kw in kws:
            if kw not in hits[0]:
                issues.append(f"{prefix} 缺 {kw}")
    if issues:
        return False, "; ".join(issues)[:500]
    return True, "表头 + S1/S2/S3/R1/R2/R3 6 行冻结子串齐全"


def check_references(skill_dir: Path):
    issues = []
    for rel, (h2s, kws) in REFERENCE_SPEC.items():
        path = skill_dir / rel
        if not path.is_file():
            issues.append(f"缺参考文件 {rel}")
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            issues.append(f"{rel} 无法以 UTF-8 读取")
            continue
        lines = text.splitlines()
        if len(lines) < 40:
            issues.append(f"{rel} 行数 {len(lines)} < 40")
        if len(lines) > 400:
            issues.append(f"{rel} 行数 {len(lines)} > 400")
        got_h2 = [line for line in lines if line.startswith("## ")]
        if got_h2 != h2s:
            issues.append(f"{rel} H2 不符")
        miss = [kw for kw in kws if kw not in text]
        if miss:
            issues.append(f"{rel} 缺关键词: " + "、".join(miss[:6]))
    skill_text = _read_skill_text(skill_dir) or ""
    ref_re = re.compile(r"(?:references|scripts)/[A-Za-z0-9_.\-]+\.(?:md|py)")
    found = sorted(set(match.group(0) for match in ref_re.finditer(skill_text)))
    required = set(REFERENCE_SPEC.keys()) | set(RUN_SCRIPTS)
    for rel in sorted(required):
        if rel not in found:
            issues.append(f"SKILL.md 未引用 {rel}")
    for rel in found:
        if rel.startswith("references/"):
            if not (skill_dir / rel).is_file():
                issues.append(f"SKILL.md 引用的 {rel} 不存在于 skill 目录")
        elif (skill_dir / rel).is_file():
            continue
        elif rel in REPO_HELPERS:
            if not (REPO_ROOT / rel).is_file():
                issues.append(f"SKILL.md 引用的仓库根辅助脚本 {rel} 不存在")
        else:
            issues.append(f"SKILL.md 引用的 {rel} 不存在")
    if issues:
        return False, "; ".join(issues)[:600]
    return True, "3 份参考文件行数/H2/关键词齐全；SKILL.md 相对引用 3+3 存在"


def _ast_import_issues(rel: str, source: str):
    issues = []
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                full = alias.name
                top = full.split(".")[0]
                if top in BAD_MODULES or full == "urllib.request":
                    issues.append(f"{rel} 导入禁用模块 {alias.name}")
                elif top not in STDLIB_MODULES and top != "premise_distill":
                    issues.append(f"{rel} 导入非标准库/非 premise_distill 模块 {alias.name}")
        elif isinstance(node, ast.ImportFrom):
            if node.level and node.level > 0:
                continue
            full = node.module or ""
            top = full.split(".")[0]
            if top in BAD_MODULES or full == "urllib.request":
                issues.append(f"{rel} 导入禁用模块 {node.module}")
            elif top not in STDLIB_MODULES and top != "premise_distill":
                issues.append(f"{rel} 导入非标准库/非 premise_distill 模块 {node.module}")
    return issues


def check_scripts(skill_dir: Path):
    issues = []
    for rel in RUN_SCRIPTS:
        path = skill_dir / rel
        if not path.is_file():
            issues.append(f"缺脚本 {rel}")
            continue
        try:
            source = path.read_text(encoding="utf-8")
            issues.extend(_ast_import_issues(rel, source))
        except (OSError, UnicodeDecodeError, SyntaxError):
            issues.append(f"{rel} 无法解析")
    if issues:
        return False, "; ".join(issues)[:500]
    return True, "3 个转发脚本存在；AST 仅标准库 + premise_distill；无禁用模块"


def check_hygiene(skill_dir: Path):
    if not skill_dir.is_dir():
        return False, "skill 目录不存在"
    files = sorted(p for p in skill_dir.rglob("*") if p.is_file())
    if not files:
        return False, "skill 目录为空"
    issues = []
    for path in files:
        rel = path.relative_to(skill_dir).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            issues.append(f"{rel} 无法以 UTF-8 读取")
            continue
        for word in PROMISSORY_WORDS + DIRECTION_WORDS:
            if word in text:
                issues.append(f"{rel} 含禁用词字面量")
        if LOCAL_MOUNT in text or HOME_PATH_RE.search(text) or WIN_PATH_RE.search(text):
            issues.append(f"{rel} 含本机路径")
        for match in EMAIL_RE.finditer(text):
            value = match.group(0)
            if value != "git" + AT_SIGN + "github.com" and not value.endswith(
                AT_SIGN + "users.noreply.github.com"
            ):
                issues.append(f"{rel} 含个人邮箱")
        if CRED_RE.search(text):
            issues.append(f"{rel} 含凭据/私钥形状")
        if XSEC_RE.search(text):
            issues.append(f"{rel} 含 xsec_token 取值")
        if CORPUS_ID in text:
            issues.append(f"{rel} 含原始语料标识")
        lines = text.splitlines()
        for index, line in enumerate(lines):
            if SYSTEM_NAME_RE.search(line):
                context = "\n".join(lines[max(0, index - 1):index + 2])
                if not SYSTEM_MARK_RE.search(context):
                    issues.append(f"{rel}:{index + 1} 外部体系名称缺边界标记")
    if issues:
        return False, "; ".join(issues)[:500]
    return True, "9+8 禁用词零字面量；无本机路径/邮箱/凭据/原始语料标识；体系隔离 0 违规"


def check_no_banned_paths(skill_dir: Path):
    if not skill_dir.is_dir():
        return False, "skill 目录不存在"
    issues = []
    for path in sorted(skill_dir.rglob("*")):
        rel = path.relative_to(skill_dir).as_posix()
        for pattern in BANNED_PATH_PATTERNS:
            if re.search(pattern, rel):
                issues.append(f"{rel} 匹配禁用路径模式")
                break
        if PERSONAL_LEDGER_RE.search(rel):
            issues.append(f"{rel} 匹配个人交割单文件名模式")
    if issues:
        return False, "; ".join(issues)[:400]
    return True, "skill 目录路径均不匹配禁用模式"


def check_size(skill_dir: Path):
    if not skill_dir.is_dir():
        return False, "skill 目录不存在"
    issues = []
    total = 0
    skill_lines = None
    max_ref_lines = 0
    files = sorted(p for p in skill_dir.rglob("*") if p.is_file())
    for path in files:
        rel = path.relative_to(skill_dir).as_posix()
        try:
            data = path.read_bytes()
            text = data.decode("utf-8")
        except (OSError, UnicodeDecodeError):
            issues.append(f"{rel} 无法以 UTF-8 读取")
            continue
        total += len(data)
        lines = len(text.splitlines())
        if rel == "SKILL.md":
            skill_lines = lines
            if lines > 500:
                issues.append(f"SKILL.md 行数 {lines} > 500")
        elif rel.startswith("references/") and lines > 400:
            max_ref_lines = max(max_ref_lines, lines)
            issues.append(f"{rel} 行数 {lines} > 400")
        elif rel.startswith("references/"):
            max_ref_lines = max(max_ref_lines, lines)
    if skill_lines is None:
        issues.append("缺 SKILL.md")
    if total > 200000:
        issues.append(f"总字节 {total} > 200000")
    if issues:
        return False, "; ".join(issues)[:400]
    return True, f"UTF-8 可读；SKILL.md {skill_lines} 行；reference 最大 {max_ref_lines} 行；总字节 {total}"


CHECK_FUNCS = [
    check_dir,
    check_frontmatter,
    check_description,
    check_headings,
    check_body_keywords,
    check_matrix,
    check_references,
    check_scripts,
    check_hygiene,
    check_no_banned_paths,
    check_size,
]


def _run_checks(skill_dir: Path):
    results = []
    for check_id, func in zip(CHECK_IDS, CHECK_FUNCS):
        try:
            passed, detail = func(skill_dir)
        except Exception:
            passed, detail = False, "检查执行异常"
        text = " ".join(str(detail).split()).strip()
        if not text:
            text = "通过" if passed else "失败"
        results.append({"id": check_id, "passed": bool(passed), "detail": text})
    return results


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="validate_skill.py",
        description="premise-trading Skill 结构自检（skill-validator 等价 11 项检查；不联网、不写文件）。",
    )
    parser.add_argument(
        "--skill-dir",
        default=None,
        metavar="DIR",
        help="skill 目录（默认 <repo>/skills/premise-trading）",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="输出单行 JSON 对象（valid/checks/failed/passed）",
    )
    return parser


def main(argv=None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    if args.skill_dir is None:
        skill_dir = DEFAULT_SKILL_DIR
    else:
        candidate = Path(args.skill_dir)
        if not candidate.is_absolute():
            candidate = Path.cwd() / candidate
        skill_dir = candidate.resolve()
    checks = _run_checks(skill_dir)
    failed = sum(1 for check in checks if not check["passed"])
    passed = len(checks) - failed
    valid = failed == 0
    if args.json:
        payload = {"valid": valid, "checks": checks, "failed": failed, "passed": passed}
        sys.stdout.write(json.dumps(payload, ensure_ascii=False) + "\n")
    else:
        for check in checks:
            tag = "PASS" if check["passed"] else "FAIL"
            sys.stdout.write(f"[{tag}] {check['id']}: {check['detail']}\n")
        verdict = "PASS" if valid else "FAIL"
        sys.stdout.write(f"SKILL_VALIDATION {verdict} checks={len(checks)} failed={failed}\n")
    return 0 if valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
