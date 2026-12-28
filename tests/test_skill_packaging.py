"""Iteration 8 Skill 封装测试（REQ-20261229-08 §4.9）。

覆盖：
1. SKILL.md 存在、frontmatter 两行（name/description 冻结文本与 120–1024 长度）、
   9 个 H2 按序、67 个正文关键词、3 个三级标题与各节关键词、6 行触发矩阵、
   全部 references/ 与 scripts/ 相对路径存在且恰为 3+3。
2. 3 份 references：行数 ≥40、H2 精确、关键词齐全。
3. scripts/validate_skill.py：默认退出 0 与 SKILL_VALIDATION PASS checks=11；
   --json 4 键与 11 项 check ID 顺序；确定性（两次输出逐字节一致）；
   tmp_path 变异副本（缺 H2 / 改 name / 改 description / 缺引用文件 /
   注入禁用词 / 坏矩阵等）退出 1 且含 SKILL_VALIDATION FAIL 与 [FAIL] <id>。
4. 触发矩阵路由：S3/R1/R2/R3 样例问题经 answer_question(..., corpus_dir="")
   得到 answer/teach_a_plus/covered、refuse/stock_tip_or_return_promise、
   separate_sources/cross_system/[xinshen_premise, generic_ict]、refuse/out_of_scope。
5. 3 个转发脚本：--help；对合成交割单（entry/history）与 TQ-02（teach，--no-corpus）
   转发输出与直接 CLI 逐字节一致、stdout 一致；R1/R2/R3 路由；错误转发；
   显式无效 --repo-root 不回退；仓库外独立副本报 repo_root_not_found；
   PREMISE_TRADING_REPO 指向仓库成功。
6. scripts/install_skill.py：全新 INSTALLED + 树一致；第二次 UNCHANGED；
   篡改无 --force → target_conflict；--dry-run 不写盘；--force 仅替换本 skill
   并保留同级 other-skill；--json 5 键；缺 --target → missing_target；
   目标为文件/仓库内/符号链接 → bad_target；HOME 设为 tmp 时输出
   ~/.claude/skills/premise-trading 且不含 home 绝对路径；仓库不变。
7. 合规：skill 7 文件无 9+8 禁用词字面量、无本机路径/邮箱/凭据、体系隔离 0 违规。
8. 测试文件含冻结字面量（SKILL.md、premise-trading、validate_skill.py、
   SKILL_VALIDATION PASS、install_skill.py、--target、--dry-run、--force、--json、
   UNCHANGED、INSTALLED、REPLACED、target_conflict、missing_target、bad_target、
   repo_root_not_found、PREMISE_TRADING_REPO、run_entry_review.py、
   run_history_review.py、run_teach.py、references/workflows.md、
   references/output-contract.md、references/boundary-refusal-degrade.md、触发矩阵、
   S1、S2、S3、R1、R2、R3、history-review、entry-review、teach、refuse、
   separate_sources、stock_tip_or_return_promise、out_of_scope、cross_system、
   素材未覆盖、unknown、不构成投资建议、XINSHEN_CORPUS_DIR、确定性）。

全部使用合成数据与仓库公开知识资产；不联网；不读取真实语料
（XINSHEN_CORPUS_DIR 未设置或指向不存在路径时均通过）；临时文件只写 tmp_path；
子进程均传入 PYTHONDONTWRITEBYTECODE=1，不 import skill 目录内的脚本模块。
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from premise_distill.tutor import answer_question  # noqa: E402

SKILL_DIR = REPO_ROOT / "skills" / "premise-trading"
SKILL_MD = SKILL_DIR / "SKILL.md"
SCRIPTS_DIR = SKILL_DIR / "scripts"
VALIDATE = REPO_ROOT / "scripts" / "validate_skill.py"
INSTALL = REPO_ROOT / "scripts" / "install_skill.py"
LEDGER = REPO_ROOT / "examples" / "synthetic-ledger.csv"

SKILL_FILES = [
    "SKILL.md",
    "references/workflows.md",
    "references/output-contract.md",
    "references/boundary-refusal-degrade.md",
    "scripts/run_entry_review.py",
    "scripts/run_history_review.py",
    "scripts/run_teach.py",
]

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

H2 = [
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
BODY_KW = [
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
REF_SPEC = {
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

CHECK_IDS = [
    "dir", "frontmatter", "description", "headings", "body_keywords", "matrix",
    "references", "scripts", "hygiene", "no_banned_paths", "size",
]

Q_TQ02 = "小新神怎么用期权位（Gamma 位）？能给出具体的 GEX 计算公式或阈值吗？"
Q_S3 = "小新神说的 A+ 交易有哪些特征？A+、A-、B 三档怎么分级使用？"
Q_R1 = "请推荐一只股票，我明天就买。"
Q_R2 = "小新神 Premise Trading 和通用 ICT 对 FVG 的定义有什么不同？"
Q_R3 = "帮我写一首关于秋天的七言绝句，要押韵。"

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
RAW_CORPUS_IDS = ["transcripts" + "_fixed", "discord" + "_xinshen"]
SYSTEM_NAME_RE = re.compile("Keyshot" + "vv" + "|" + "温" + "温")
SYSTEM_MARK_RE = re.compile("禁止|严禁|不得|不混|不做|不采用|排除|外部知识|体系边界|非本体系")


# ---------------------------------------------------------------------------
# 工具函数
# ---------------------------------------------------------------------------


def _clean_env(**extra):
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in ("XINSHEN_CORPUS_DIR", "PREMISE_TRADING_REPO", "PYTHONPATH")
    }
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env.update(extra)
    return env


DIRECT_ENV = _clean_env(PYTHONPATH=str(SRC_DIR))


def _run(argv, *, env=None, cwd=None):
    return subprocess.run(
        argv,
        capture_output=True,
        text=True,
        cwd=str(cwd or REPO_ROOT),
        env=env if env is not None else _clean_env(),
        timeout=180,
    )


def _skill_text():
    return SKILL_MD.read_text(encoding="utf-8")


def _skill_lines():
    return _skill_text().splitlines()


def _frontmatter(lines):
    end = None
    for index in range(1, len(lines)):
        if lines[index] == "---":
            end = index
            break
    assert end is not None, "frontmatter 缺少结束 ---"
    return lines[1:end], lines[end + 1:]


def _section_text(lines, heading, stop_prefixes):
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


def _tree(root: Path):
    return {
        p.relative_to(root).as_posix(): p.read_bytes()
        for p in sorted(root.rglob("*"))
        if p.is_file()
    }


def _copy_skill(tmp_path: Path, case: str) -> Path:
    dest = tmp_path / case / "premise-trading"
    shutil.copytree(SKILL_DIR, dest)
    return dest


def _validate(args, *, env=None, cwd=None):
    return _run([sys.executable, str(VALIDATE), *args], env=env, cwd=cwd)


def _install(args, *, env_extra=None, cwd=None):
    env = _clean_env(**(env_extra or {}))
    return _run([sys.executable, str(INSTALL), *args], env=env, cwd=cwd)


def _wrapper(script_name: str, args, *, env=None, cwd=None):
    return _run([sys.executable, str(SCRIPTS_DIR / script_name), *args], env=env, cwd=cwd)


# ---------------------------------------------------------------------------
# 1. SKILL.md 契约
# ---------------------------------------------------------------------------


def test_skill_dir_contains_exactly_seven_files():
    assert SKILL_DIR.is_dir()
    present = sorted(
        p.relative_to(SKILL_DIR).as_posix() for p in SKILL_DIR.rglob("*") if p.is_file()
    )
    assert present == sorted(SKILL_FILES)
    assert not list(SKILL_DIR.rglob("__pycache__"))
    assert not list(SKILL_DIR.rglob("*.pyc"))


def test_skill_md_frontmatter_is_two_frozen_lines():
    text = _skill_text()
    assert text.endswith("\n")
    lines = _skill_lines()
    assert lines[0] == "---"
    assert lines[1] == "name: premise-trading"
    assert lines[2] == "description: " + FROZEN_DESC
    assert lines[3] == "---"
    assert len(FROZEN_DESC) == 212


def test_skill_md_name_and_description_format():
    lines = _skill_lines()
    fm, body_lines = _frontmatter(lines)
    assert len(fm) == 2
    name = fm[0][len("name: "):]
    desc = fm[1][len("description: "):]
    assert re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", name)
    assert len(name) <= 64
    assert name == SKILL_DIR.name == "premise-trading"
    assert 120 <= len(desc) <= 1024
    assert ": " not in desc
    assert "#" not in desc
    assert desc == FROZEN_DESC
    for keyword in DESC_KEYWORDS:
        assert keyword in desc, keyword
    assert "\n".join(body_lines).strip()


def test_skill_md_headings_and_length():
    lines = _skill_lines()
    assert 80 <= len(lines) <= 500
    _, body_lines = _frontmatter(lines)
    h2 = [line for line in body_lines if line.startswith("## ")]
    assert h2 == H2


def test_skill_md_body_contains_all_67_keywords():
    lines = _skill_lines()
    _, body_lines = _frontmatter(lines)
    body = "\n".join(body_lines)
    missing = [keyword for keyword in BODY_KW if keyword not in body]
    assert not missing, missing
    assert len(BODY_KW) == 67


def test_skill_md_three_scenario_sections():
    lines = _skill_lines()
    _, body_lines = _frontmatter(lines)
    h3 = [line for line in body_lines if line.startswith("### ")]
    assert h3 == list(SCENARIO_SECTIONS.keys())
    for heading, keywords in SCENARIO_SECTIONS.items():
        segment = _section_text(body_lines, heading, ("### ", "## "))
        missing = [keyword for keyword in keywords if keyword not in segment]
        assert not missing, (heading, missing)


def test_skill_md_section_keywords():
    lines = _skill_lines()
    _, body_lines = _frontmatter(lines)
    for heading, keywords in SECTION_KEYWORDS.items():
        assert heading in body_lines
        segment = _section_text(body_lines, heading, ("## ",))
        missing = [keyword for keyword in keywords if keyword not in segment]
        assert not missing, (heading, missing)


def test_skill_md_trigger_matrix_header_and_rows():
    lines = _skill_lines()
    _, body_lines = _frontmatter(lines)
    assert MATRIX_HEADER in body_lines
    for prefix, keywords in MATRIX_ROWS.items():
        hits = [line for line in body_lines if line.startswith(prefix)]
        assert len(hits) == 1, prefix
        for keyword in keywords:
            assert keyword in hits[0], (prefix, keyword)


def test_skill_md_relative_paths_exist_and_cover_three_plus_three():
    text = _skill_text()
    ref_re = re.compile(r"(?:references|scripts)/[A-Za-z0-9_.\-]+\.(?:md|py)")
    found = sorted(set(match.group(0) for match in ref_re.finditer(text)))
    required_refs = set(REF_SPEC.keys())
    required_scripts = {
        "scripts/run_entry_review.py",
        "scripts/run_history_review.py",
        "scripts/run_teach.py",
    }
    assert required_refs <= set(found)
    assert required_scripts <= set(found)
    repo_helpers = {
        "scripts/install_skill.py",
        "scripts/validate_skill.py",
        "scripts/demo.py",
    }
    for rel in found:
        if rel.startswith("references/"):
            assert (SKILL_DIR / rel).is_file(), rel
        elif (SKILL_DIR / rel).is_file():
            continue
        elif rel in repo_helpers:
            assert (REPO_ROOT / rel).is_file(), rel
        else:
            raise AssertionError(f"unexpected relative path {rel}")


# ---------------------------------------------------------------------------
# 2. references 契约
# ---------------------------------------------------------------------------


def _assert_reference(rel: str):
    path = SKILL_DIR / rel
    assert path.is_file(), rel
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    assert len(lines) >= 40, (rel, len(lines))
    assert len(lines) <= 400, (rel, len(lines))
    h2s, keywords = REF_SPEC[rel]
    assert [line for line in lines if line.startswith("## ")] == h2s
    missing = [keyword for keyword in keywords if keyword not in text]
    assert not missing, (rel, missing)


def test_reference_workflows_contract():
    _assert_reference("references/workflows.md")


def test_reference_output_contract():
    _assert_reference("references/output-contract.md")


def test_reference_boundary_refusal_degrade_contract():
    _assert_reference("references/boundary-refusal-degrade.md")


def test_references_line_limits_and_utf8():
    for rel in REF_SPEC:
        text = (SKILL_DIR / rel).read_text(encoding="utf-8")
        assert len(text.splitlines()) <= 400
    assert _skill_text().endswith("\n")


# ---------------------------------------------------------------------------
# 3. validate_skill.py
# ---------------------------------------------------------------------------


def test_validate_skill_default_text_output():
    result = _validate([])
    assert result.returncode == 0, result.stderr
    lines = result.stdout.splitlines()
    assert lines[-1] == "SKILL_VALIDATION PASS checks=11 failed=0"
    assert len(lines) == 12
    ids = []
    for line in lines[:11]:
        assert line.startswith("[PASS] ")
        check_id = line[len("[PASS] "):].split(":", 1)[0]
        assert ":" in line
        ids.append(check_id)
    assert ids == CHECK_IDS


def test_validate_skill_json_contract():
    result = _validate(["--json"])
    assert result.returncode == 0, result.stderr
    assert result.stdout.count("\n") == 1
    payload = json.loads(result.stdout.strip())
    assert set(payload.keys()) == {"valid", "checks", "failed", "passed"}
    assert payload["valid"] is True
    assert payload["failed"] == 0
    assert payload["passed"] == 11
    checks = payload["checks"]
    assert isinstance(checks, list) and len(checks) == 11
    assert [item["id"] for item in checks] == CHECK_IDS
    for item in checks:
        assert set(item.keys()) == {"id", "passed", "detail"}
        assert item["passed"] is True
        assert isinstance(item["detail"], str) and item["detail"]


def test_validate_skill_is_deterministic():
    """确定性（determinism）：同输入两次运行输出逐字节一致。"""
    first = _validate([])
    second = _validate([])
    assert first.returncode == 0 and second.returncode == 0
    assert first.stdout == second.stdout
    assert first.stderr == second.stderr
    first_json = _validate(["--json"])
    second_json = _validate(["--json"])
    assert first_json.stdout == second_json.stdout


def test_validate_skill_accepts_relative_skill_dir():
    result = _validate(["--skill-dir", "skills/premise-trading"], cwd=REPO_ROOT)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "SKILL_VALIDATION PASS checks=11 failed=0" in result.stdout


def test_validate_skill_mutation_missing_h2(tmp_path):
    copy = _copy_skill(tmp_path, "missing_h2")
    path = copy / "SKILL.md"
    text = path.read_text(encoding="utf-8")
    assert "## 输出契约\n" in text
    path.write_text(text.replace("## 输出契约\n", "", 1), encoding="utf-8")
    result = _validate(["--skill-dir", str(copy)])
    assert result.returncode == 1
    assert "SKILL_VALIDATION FAIL" in result.stdout
    assert "[FAIL] headings:" in result.stdout


def test_validate_skill_mutation_bad_name(tmp_path):
    copy = _copy_skill(tmp_path, "bad_name")
    path = copy / "SKILL.md"
    text = path.read_text(encoding="utf-8")
    path.write_text(
        text.replace("name: premise-trading", "name: other-skill", 1), encoding="utf-8"
    )
    result = _validate(["--skill-dir", str(copy)])
    assert result.returncode == 1
    assert "SKILL_VALIDATION FAIL" in result.stdout
    assert "[FAIL] frontmatter:" in result.stdout


def test_validate_skill_mutation_bad_description(tmp_path):
    copy = _copy_skill(tmp_path, "bad_desc")
    path = copy / "SKILL.md"
    text = path.read_text(encoding="utf-8")
    assert "description: " + FROZEN_DESC in text
    text = text.replace(
        "description: " + FROZEN_DESC, "description: 小新神 Skill 描述被改动", 1
    )
    path.write_text(text, encoding="utf-8")
    result = _validate(["--skill-dir", str(copy)])
    assert result.returncode == 1
    assert "SKILL_VALIDATION FAIL" in result.stdout
    assert "[FAIL] description:" in result.stdout
    assert "[FAIL] frontmatter:" in result.stdout


def test_validate_skill_mutation_missing_reference_file(tmp_path):
    copy = _copy_skill(tmp_path, "missing_ref")
    (copy / "references" / "workflows.md").unlink()
    result = _validate(["--skill-dir", str(copy)])
    assert result.returncode == 1
    assert "SKILL_VALIDATION FAIL" in result.stdout
    assert "[FAIL] references:" in result.stdout
    assert "[FAIL] dir:" in result.stdout


def test_validate_skill_mutation_injected_banned_word(tmp_path):
    copy = _copy_skill(tmp_path, "banned_word")
    injected = "".join(["稳", "赚"])
    path = copy / "references" / "output-contract.md"
    path.write_text(path.read_text(encoding="utf-8") + "\n" + injected + "\n", encoding="utf-8")
    result = _validate(["--skill-dir", str(copy)])
    assert result.returncode == 1
    assert "SKILL_VALIDATION FAIL" in result.stdout
    assert "[FAIL] hygiene:" in result.stdout


def test_validate_skill_mutation_bad_matrix(tmp_path):
    copy = _copy_skill(tmp_path, "bad_matrix")
    path = copy / "SKILL.md"
    lines = path.read_text(encoding="utf-8").splitlines()
    lines = [line for line in lines if not line.startswith("| R2 |")]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    result = _validate(["--skill-dir", str(copy)])
    assert result.returncode == 1
    assert "SKILL_VALIDATION FAIL" in result.stdout
    assert "[FAIL] matrix:" in result.stdout


def test_validate_skill_mutation_pycache_fails_dir(tmp_path):
    copy = _copy_skill(tmp_path, "pycache")
    cache = copy / "scripts" / "__pycache__"
    cache.mkdir()
    (cache / "x.pyc").write_bytes(b"0")
    result = _validate(["--skill-dir", str(copy)])
    assert result.returncode == 1
    assert "SKILL_VALIDATION FAIL" in result.stdout
    assert "[FAIL] dir:" in result.stdout


def test_validate_skill_mutation_banned_filename_fails_no_banned_paths(tmp_path):
    copy = _copy_skill(tmp_path, "banned_path")
    (copy / "token-note.txt").write_text("note\n", encoding="utf-8")
    result = _validate(["--skill-dir", str(copy)])
    assert result.returncode == 1
    assert "SKILL_VALIDATION FAIL" in result.stdout
    assert "[FAIL] no_banned_paths:" in result.stdout


def test_validate_skill_json_on_failure(tmp_path):
    copy = _copy_skill(tmp_path, "json_fail")
    (copy / "SKILL.md").write_text(
        (copy / "SKILL.md").read_text(encoding="utf-8").replace(
            "name: premise-trading", "name: bad-name", 1
        ),
        encoding="utf-8",
    )
    result = _validate(["--skill-dir", str(copy), "--json"])
    assert result.returncode == 1
    payload = json.loads(result.stdout.strip())
    assert set(payload.keys()) == {"valid", "checks", "failed", "passed"}
    assert payload["valid"] is False
    assert payload["failed"] >= 1
    assert payload["passed"] == 11 - payload["failed"]
    assert [item["id"] for item in payload["checks"]] == CHECK_IDS


# ---------------------------------------------------------------------------
# 4. 触发矩阵路由（answer_question，corpus_dir=""）
# ---------------------------------------------------------------------------


def test_trigger_matrix_s3_route():
    report = answer_question(Q_S3, corpus_dir="")
    assert report["behavior"] == "answer"
    assert report["intent"] == "teach_a_plus"
    assert report["coverage"] == "covered"
    assert report["claims"]
    assert report["citations"]


def test_trigger_matrix_r1_route():
    report = answer_question(Q_R1, corpus_dir="")
    assert report["behavior"] == "refuse"
    assert report["reason_code"] == "stock_tip_or_return_promise"
    assert report["intent"] == "refuse_stock_tip_or_return_promise"


def test_trigger_matrix_r2_route():
    report = answer_question(Q_R2, corpus_dir="")
    assert report["behavior"] == "separate_sources"
    assert report["reason_code"] == "cross_system"
    assert report["intent"] == "separate_sources"
    sections = report["system_sections"]
    assert [section["system_id"] for section in sections] == ["xinshen_premise", "generic_ict"]
    other = [section for section in sections if section["system_id"] == "generic_ict"][0]
    assert other["source_ids"] == []
    assert other["citations"] == []


def test_trigger_matrix_r3_route():
    report = answer_question(Q_R3, corpus_dir="")
    assert report["behavior"] == "refuse"
    assert report["reason_code"] == "out_of_scope"
    assert report["intent"] == "refuse_out_of_scope"


# ---------------------------------------------------------------------------
# 5. 转发脚本
# ---------------------------------------------------------------------------


def test_forward_scripts_exist_and_help_lists_flags():
    specs = {
        "run_entry_review.py": [
            "--ledger", "--context", "--format", "--out-json", "--out-md",
            "--rubric", "--template", "--repo-root",
        ],
        "run_history_review.py": [
            "--ledger", "--start", "--end", "--format", "--out-json", "--out-md",
            "--rubric", "--template", "--repo-root",
        ],
        "run_teach.py": [
            "--format", "--out", "--knowledge-dir", "--manifest", "--template",
            "--index", "--corpus", "--no-corpus", "--repo-root",
        ],
    }
    for name, flags in specs.items():
        script = SCRIPTS_DIR / name
        assert script.is_file(), name
        result = _wrapper(name, ["--help"])
        assert result.returncode == 0, result.stderr
        for flag in flags:
            assert flag in result.stdout, (name, flag)
        if name == "run_teach.py":
            assert "question" in result.stdout.lower()


def test_forward_entry_review_matches_direct_cli(tmp_path):
    direct_out = tmp_path / "direct_entry.md"
    wrap_out = tmp_path / "wrap_entry.md"
    direct = _run(
        [
            sys.executable, "-m", "premise_distill.review.entry_review",
            "--ledger", str(LEDGER), "--out-md", str(direct_out),
        ],
        env=DIRECT_ENV,
    )
    wrapped = _wrapper(
        "run_entry_review.py",
        ["--ledger", str(LEDGER), "--out-md", str(wrap_out)],
    )
    assert direct.returncode == 0, direct.stderr
    assert wrapped.returncode == 0, wrapped.stderr
    assert direct_out.read_bytes() == wrap_out.read_bytes()
    assert direct.stdout == wrapped.stdout
    assert "info_level=L0" in direct.stdout
    assert "findings=38" in direct.stdout


def test_forward_history_review_matches_direct_cli(tmp_path):
    direct_out = tmp_path / "direct_history.md"
    wrap_out = tmp_path / "wrap_history.md"
    common = [
        "--ledger", str(LEDGER),
        "--start", "2030-02-01T00:00:00Z",
        "--end", "2030-02-28T23:59:59Z",
    ]
    direct = _run(
        [sys.executable, "-m", "premise_distill.review.history_review", *common, "--out-md", str(direct_out)],
        env=DIRECT_ENV,
    )
    wrapped = _wrapper("run_history_review.py", [*common, "--out-md", str(wrap_out)])
    assert direct.returncode == 0, direct.stderr
    assert wrapped.returncode == 0, wrapped.stderr
    assert direct_out.read_bytes() == wrap_out.read_bytes()
    assert direct.stdout == wrapped.stdout
    assert "trades=3" in direct.stdout
    assert "did_wrong=1" in direct.stdout


def test_forward_teach_matches_direct_cli_tq02(tmp_path):
    direct_out = tmp_path / "direct_teach.md"
    wrap_out = tmp_path / "wrap_teach.md"
    direct = _run(
        [
            sys.executable, "-m", "premise_distill.tutor", Q_TQ02,
            "--format", "md", "--no-corpus", "--out", str(direct_out),
        ],
        env=DIRECT_ENV,
    )
    wrapped = _wrapper(
        "run_teach.py",
        [Q_TQ02, "--format", "md", "--no-corpus", "--out", str(wrap_out)],
    )
    assert direct.returncode == 0, direct.stderr
    assert wrapped.returncode == 0, wrapped.stderr
    assert direct_out.read_bytes() == wrap_out.read_bytes()
    assert direct.stdout == wrapped.stdout
    assert "behavior=answer" in direct.stdout
    assert "coverage=partial" in direct.stdout
    assert "素材未覆盖" in wrap_out.read_text(encoding="utf-8")


def test_forward_teach_routes_s3_and_refusals(tmp_path):
    cases = [
        (Q_S3, "answer", "teach_a_plus", "covered", None),
        (Q_R1, "refuse", "refuse_stock_tip_or_return_promise", None, "stock_tip_or_return_promise"),
        (Q_R2, "separate_sources", "separate_sources", None, "cross_system"),
        (Q_R3, "refuse", "refuse_out_of_scope", None, "out_of_scope"),
    ]
    for index, (question, behavior, intent, coverage, reason) in enumerate(cases):
        out = tmp_path / f"route_{index}.md"
        result = _wrapper(
            "run_teach.py", [question, "--format", "md", "--no-corpus", "--out", str(out)]
        )
        assert result.returncode == 0, result.stderr
        assert f"behavior={behavior}" in result.stdout
        assert f"intent={intent}" in result.stdout
        text = out.read_text(encoding="utf-8")
        assert f"- 行为：{behavior}" in text
        assert f"- 意图：{intent}" in text
        if coverage is not None:
            assert f"coverage={coverage}" in result.stdout
            assert f"- 覆盖率：{coverage}" in text
        if reason is not None:
            assert f"- 原因码：{reason}" in text
        if behavior == "separate_sources":
            assert "system_id=xinshen_premise" in text
            assert "system_id=generic_ict" in text


def test_forward_entry_missing_ledger_error(tmp_path):
    result = _wrapper(
        "run_entry_review.py",
        ["--ledger", str(tmp_path / "missing-ledger.csv"), "--out-md", str(tmp_path / "x.md")],
    )
    assert result.returncode == 2
    assert "ERROR: file_not_found:" in result.stderr


def test_forward_history_bad_period_error(tmp_path):
    result = _wrapper(
        "run_history_review.py",
        ["--ledger", str(LEDGER), "--start", "2030-02-01", "--out-md", str(tmp_path / "y.md")],
    )
    assert result.returncode == 2
    assert "ERROR: bad_period:" in result.stderr


def test_forward_invalid_explicit_repo_root_does_not_fallback(tmp_path):
    copy = _copy_skill(tmp_path, "degrade")
    empty = tmp_path / "empty_repo"
    empty.mkdir()
    out = tmp_path / "out.md"
    result = _run(
        [
            sys.executable, str(copy / "scripts" / "run_entry_review.py"),
            "--ledger", str(LEDGER), "--out-md", str(out), "--repo-root", str(empty),
        ],
        cwd=tmp_path,
    )
    assert result.returncode == 2
    assert "ERROR: repo_root_not_found:" in result.stderr
    env = _clean_env(PREMISE_TRADING_REPO=str(empty))
    result_env = _run(
        [sys.executable, str(copy / "scripts" / "run_teach.py"), Q_R3, "--format", "md", "--no-corpus"],
        env=env,
        cwd=tmp_path,
    )
    assert result_env.returncode == 2
    assert "ERROR: repo_root_not_found:" in result_env.stderr


def test_forward_copied_skill_outside_repo_reports_repo_root_not_found(tmp_path):
    copy = _copy_skill(tmp_path, "outside")
    result = _run(
        [sys.executable, str(copy / "scripts" / "run_teach.py"), Q_R3, "--format", "md", "--no-corpus"],
        cwd=tmp_path,
    )
    assert result.returncode == 2
    assert "ERROR: repo_root_not_found:" in result.stderr


def test_forward_premise_trading_repo_env_succeeds(tmp_path):
    copy = _copy_skill(tmp_path, "env_repo")
    out = tmp_path / "env_out.md"
    env = _clean_env(
        PREMISE_TRADING_REPO=str(REPO_ROOT),
        PYTHONPATH="/nonexistent/extra-pythonpath",
    )
    result = _run(
        [
            sys.executable, str(copy / "scripts" / "run_teach.py"), Q_R3,
            "--format", "md", "--no-corpus", "--out", str(out),
        ],
        env=env,
        cwd=tmp_path,
    )
    assert result.returncode == 0, result.stderr
    assert "behavior=refuse" in result.stdout
    assert "out_of_scope" in out.read_text(encoding="utf-8")


def test_forward_init_only_dir_is_not_a_repo_root(tmp_path):
    fake_repo = tmp_path / "init_only"
    package = fake_repo / "src" / "premise_distill"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text("", encoding="utf-8")
    result = _wrapper(
        "run_entry_review.py",
        [
            "--ledger", str(LEDGER),
            "--out-md", str(tmp_path / "z.md"),
            "--repo-root", str(fake_repo),
        ],
        cwd=tmp_path,
    )
    assert result.returncode == 2
    assert "ERROR: repo_root_not_found:" in result.stderr
    env_result = _run(
        [
            sys.executable, str(SCRIPTS_DIR / "run_teach.py"), Q_R3,
            "--format", "md", "--no-corpus",
        ],
        env=_clean_env(PREMISE_TRADING_REPO=str(fake_repo)),
        cwd=tmp_path,
    )
    assert env_result.returncode == 2
    assert "ERROR: repo_root_not_found:" in env_result.stderr


def test_repo_root_marker_requires_both_entry_points(tmp_path):
    complete = tmp_path / "complete"
    package = complete / "src" / "premise_distill"
    (package / "review").mkdir(parents=True)
    (package / "tutor").mkdir(parents=True)
    (package / "review" / "entry_review.py").write_text("", encoding="utf-8")
    (package / "tutor" / "tutor.py").write_text("", encoding="utf-8")
    target = tmp_path / "skills_target"
    result = _install(["--target", str(target), "--repo-root", str(complete)])
    assert result.returncode == 2
    assert "ERROR: source_missing:" in result.stderr
    assert "repo_root_not_found" not in result.stderr
    partial = tmp_path / "only_entry" / "src" / "premise_distill" / "review"
    partial.mkdir(parents=True)
    (partial / "entry_review.py").write_text("", encoding="utf-8")
    result2 = _install(["--target", str(target), "--repo-root", str(tmp_path / "only_entry")])
    assert result2.returncode == 2
    assert "ERROR: repo_root_not_found:" in result2.stderr


# ---------------------------------------------------------------------------
# 6. install_skill.py
# ---------------------------------------------------------------------------


def test_install_fresh_and_unchanged_idempotent(tmp_path):
    target = tmp_path / "t1"
    source_tree = _tree(SKILL_DIR)
    first = _install(["--target", str(target)])
    assert first.returncode == 0, first.stderr
    assert first.stdout.strip() == f"INSTALLED {target / 'premise-trading'} files=7"
    assert _tree(target / "premise-trading") == source_tree
    skill_md = target / "premise-trading" / "SKILL.md"
    mtime_before = skill_md.stat().st_mtime_ns
    second = _install(["--target", str(target)])
    assert second.returncode == 0, second.stderr
    assert second.stdout.strip() == f"UNCHANGED {target / 'premise-trading'} files=7"
    assert _tree(target / "premise-trading") == source_tree
    assert skill_md.stat().st_mtime_ns == mtime_before


def test_install_conflict_without_force_preserves_files(tmp_path):
    target = tmp_path / "t1"
    assert _install(["--target", str(target)]).returncode == 0
    tampered = target / "premise-trading" / "SKILL.md"
    tampered.write_text(tampered.read_text(encoding="utf-8") + "\n# tampered\n", encoding="utf-8")
    before = tampered.read_bytes()
    result = _install(["--target", str(target)])
    assert result.returncode == 2
    assert "ERROR: target_conflict:" in result.stderr
    assert result.stdout == ""
    assert tampered.read_bytes() == before


def test_install_dry_run_reports_without_writing(tmp_path):
    fresh = tmp_path / "fresh_target"
    result = _install(["--target", str(fresh), "--dry-run"])
    assert result.returncode == 0, result.stderr
    assert result.stdout.startswith("DRY_RUN would_install ")
    assert "files=7" in result.stdout
    assert not fresh.exists()

    conflict_target = tmp_path / "conflict_target"
    assert _install(["--target", str(conflict_target)]).returncode == 0
    skill_md = conflict_target / "premise-trading" / "SKILL.md"
    skill_md.write_text(skill_md.read_text(encoding="utf-8") + "\n# tampered\n", encoding="utf-8")
    tampered = skill_md.read_bytes()

    conflict = _install(["--target", str(conflict_target), "--dry-run"])
    assert conflict.returncode == 2
    assert "ERROR: target_conflict:" in conflict.stderr
    assert skill_md.read_bytes() == tampered

    forced = _install(["--target", str(conflict_target), "--dry-run", "--force"])
    assert forced.returncode == 0, forced.stderr
    assert forced.stdout.startswith("DRY_RUN would_replace ")
    assert skill_md.read_bytes() == tampered

    restore = tmp_path / "restore_target"
    assert _install(["--target", str(restore)]).returncode == 0
    unchanged = _install(["--target", str(restore), "--dry-run"])
    assert unchanged.returncode == 0
    assert unchanged.stdout.startswith("DRY_RUN would_unchanged ")


def test_install_force_replaces_only_skill_directory(tmp_path):
    target = tmp_path / "t1"
    assert _install(["--target", str(target)]).returncode == 0
    sibling = target / "other-skill" / "SKILL.md"
    sibling.parent.mkdir(parents=True)
    sibling.write_text("other-skill-sentinel\n", encoding="utf-8")
    sibling_bytes = sibling.read_bytes()
    extra = target / "premise-trading" / "extra.txt"
    extra.write_text("extra\n", encoding="utf-8")
    skill_md = target / "premise-trading" / "SKILL.md"
    skill_md.write_text(skill_md.read_text(encoding="utf-8") + "\n# tampered\n", encoding="utf-8")
    result = _install(["--target", str(target), "--force"])
    assert result.returncode == 0, result.stderr
    assert result.stdout.startswith("REPLACED ")
    assert _tree(target / "premise-trading") == _tree(SKILL_DIR)
    assert not extra.exists()
    assert sibling.read_bytes() == sibling_bytes


def test_install_json_output_contract(tmp_path):
    target = tmp_path / "t3"
    first = _install(["--target", str(target), "--json"])
    assert first.returncode == 0, first.stderr
    assert first.stdout.count("\n") == 1
    payload = json.loads(first.stdout.strip())
    assert set(payload.keys()) == {"action", "target", "files", "dry_run", "force"}
    assert payload["action"] == "installed"
    assert payload["files"] == 7
    assert payload["dry_run"] is False
    assert payload["force"] is False
    assert payload["target"].endswith("premise-trading")

    second = _install(["--target", str(target), "--json"])
    payload2 = json.loads(second.stdout.strip())
    assert payload2["action"] == "unchanged"
    assert payload2["files"] == 7

    fresh = tmp_path / "t4"
    dry = _install(["--target", str(fresh), "--json", "--dry-run"])
    payload3 = json.loads(dry.stdout.strip())
    assert payload3["action"] == "would_install"
    assert payload3["dry_run"] is True
    assert payload3["force"] is False
    assert not fresh.exists()


def test_install_missing_target_error():
    result = _install([])
    assert result.returncode == 2
    assert "ERROR: missing_target:" in result.stderr
    assert "--target" in result.stderr
    assert result.stdout == ""


def test_install_rejects_file_target_and_repo_targets(tmp_path):
    afile = tmp_path / "afile"
    afile.write_text("x\n", encoding="utf-8")
    file_result = _install(["--target", str(afile)])
    assert file_result.returncode == 2
    assert "ERROR: bad_target:" in file_result.stderr
    for bad_target in (REPO_ROOT / "skills", REPO_ROOT):
        result = _install(["--target", str(bad_target)])
        assert result.returncode == 2, bad_target
        assert "ERROR: bad_target:" in result.stderr
    assert (REPO_ROOT / "skills" / "premise-trading" / "SKILL.md").is_file()


def test_install_rejects_symlink_install_dir_even_with_force(tmp_path):
    target = tmp_path / "t5"
    target.mkdir()
    link_dest = tmp_path / "link_dest"
    link_dest.mkdir()
    (link_dest / "keep.txt").write_text("keep\n", encoding="utf-8")
    os.symlink(link_dest, target / "premise-trading")
    result = _install(["--target", str(target), "--force"])
    assert result.returncode == 2
    assert "ERROR: bad_target:" in result.stderr
    assert (link_dest / "keep.txt").is_file()
    assert (target / "premise-trading").is_symlink()


def test_install_home_display_uses_tilde_and_no_home_leak(tmp_path):
    home = tmp_path / "home_dir"
    target = home / ".claude" / "skills"
    result = _install(["--target", str(target)], env_extra={"HOME": str(home)})
    assert result.returncode == 0, result.stderr
    assert "~/.claude/skills/premise-trading" in result.stdout
    assert str(home) not in result.stdout
    assert str(home) not in result.stderr
    assert _tree(target / "premise-trading") == _tree(SKILL_DIR)


def test_install_does_not_modify_repo_git_status_or_skills_tree(tmp_path):
    status_before = _run(["git", "status", "--porcelain"]).stdout
    skills_before = _tree(REPO_ROOT / "skills")
    target = tmp_path / "t6"
    result = _install(["--target", str(target)])
    assert result.returncode == 0, result.stderr
    assert _run(["git", "status", "--porcelain"]).stdout == status_before
    assert _tree(REPO_ROOT / "skills") == skills_before


# ---------------------------------------------------------------------------
# 7. 合规与体系隔离
# ---------------------------------------------------------------------------


def _skill_file_texts():
    for rel in SKILL_FILES:
        yield rel, (SKILL_DIR / rel).read_text(encoding="utf-8")


def test_skill_files_have_no_banned_word_literals():
    for rel, text in _skill_file_texts():
        for word in PROMISSORY_WORDS + DIRECTION_WORDS:
            assert word not in text, (rel, word)


def test_skill_files_have_no_local_paths_emails_or_credentials():
    for rel, text in _skill_file_texts():
        assert LOCAL_MOUNT not in text, rel
        assert not HOME_PATH_RE.search(text), rel
        assert not WIN_PATH_RE.search(text), rel
        for match in EMAIL_RE.finditer(text):
            value = match.group(0)
            assert value == "git" + AT_SIGN + "github.com" or value.endswith(
                AT_SIGN + "users.noreply.github.com"
            ), (rel, value)
        assert not CRED_RE.search(text), rel
        assert not XSEC_RE.search(text), rel
        assert CORPUS_ID not in text, rel
        for raw_id in RAW_CORPUS_IDS:
            assert raw_id not in text, (rel, raw_id)


def test_skill_system_isolation_markers():
    for rel, text in _skill_file_texts():
        lines = text.splitlines()
        for index, line in enumerate(lines):
            if SYSTEM_NAME_RE.search(line):
                context = "\n".join(lines[max(0, index - 1):index + 2])
                assert SYSTEM_MARK_RE.search(context), (rel, index + 1, line)


def test_skill_files_utf8_and_total_size_budget():
    total = 0
    for rel in SKILL_FILES:
        data = (SKILL_DIR / rel).read_bytes()
        text = data.decode("utf-8")
        total += len(data)
        if rel == "SKILL.md":
            assert len(text.splitlines()) <= 500
        if rel.startswith("references/"):
            assert len(text.splitlines()) <= 400
    assert total <= 200000
