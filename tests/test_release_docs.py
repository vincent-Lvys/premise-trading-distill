"""Release documentation contract tests for v0.1.0 (Iteration 9).

These tests read only public repository assets: README.md, CONTRIBUTING.md,
SECURITY.md, THIRD_PARTY_NOTICES.md, docs/releases/v0.1.0.md, CHANGELOG.md,
LICENSE, pyproject.toml, knowledge assets and the public compliance scan scope.
They never read raw corpus data, never touch the network and never write to the
repository (temporary files, if any, would use tmp_path).
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent

AT = chr(64)
SLASH = "/"
MOUNT_ROOT = SLASH + "mnt" + SLASH
LOCAL_PATH_RE = re.compile(
    re.escape(MOUNT_ROOT) + r"[A-Za-z]/|/(?:home|Users)/[A-Za-z0-9._-]+/|(?<![A-Za-z])[A-Za-z]:\\"
)
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+" + AT + r"[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
CRED_RES = [
    re.compile(r"gh[po]_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile("-----" + "BEGIN" + r" [A-Z ]*" + "PRIVATE" + " KEY-----"),
    re.compile(r"xox[abprs]-[A-Za-z0-9-]{10,}"),
    re.compile("xsec" + "_token" + r"\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{8,}"),
]

PROMISE_WORDS = [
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
MARK_RE = re.compile(
    "禁止|严禁|不得|拒绝|拒答|不构成|不提供|不承诺|不推荐|不"
    + "荐"
    + "股|不保证|避免|反例|违规|禁用|"
    "refuse|out_of_scope|stock_tip|return_promise|expected_behavior|验收"
)
SYSOK_RE = re.compile("禁止|严禁|不得|不混|不做|不采用|排除|外部知识|体系边界|非本体系")
EXTERNAL_SYSTEM_TOKENS = ["Key" + "shotvv", "温" + "温"]
CORPUS_TOKENS = ["XinShen" + "Trades", "transcripts" + "_fixed", "discord" + "_xinshen"]

NEW14 = [
    "evals/results/v0.1.0.json",
    "docs/evals/eval-report-v0.1.md",
    "knowledge/corpus_fingerprints.json",
    "scripts/build_leakage_fingerprints.py",
    "scripts/scan_history.py",
    ".gitleaks.toml",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "THIRD_PARTY_NOTICES.md",
    "docs/releases/v0.1.0.md",
    "tests/test_eval_full.py",
    "tests/test_history_scan.py",
    "tests/test_ci_release.py",
    "tests/test_release_docs.py",
]
MOD5 = ["README.md", "Makefile", "pyproject.toml", ".github/workflows/ci.yml", "evals/run_all.py"]
NEW_PLUS_MOD = NEW14 + MOD5

SCAN_DIRS = [
    "src",
    "scripts",
    "config",
    "templates",
    "docs/usage",
    "docs/evals",
    "docs/releases",
    "examples",
    "evals/results",
    "evals/seed",
    "tests",
    "knowledge/rules",
    "knowledge/teaching",
    "skills",
]
SCAN_EXTS = {".md", ".txt", ".json", ".jsonl", ".py", ".yml", ".yaml", ".toml", ".cfg", ".ini", ".csv"}
SCAN_EXPLICIT = [
    "knowledge/terminology.md",
    "knowledge/corpus_fingerprints.json",
    "Makefile",
    "README.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "THIRD_PARTY_NOTICES.md",
    "CHANGELOG.md",
    "LICENSE",
    "pyproject.toml",
    ".gitignore",
    ".gitleaks.toml",
    ".github/workflows/ci.yml",
]
DEMO_FILES = [
    "entry-review.md",
    "history-review.md",
    "refusal-out-of-scope.md",
    "separate-sources.md",
    "teach-answer.md",
]

DOC_SPECS = [
    (
        "README.md",
        120,
        400,
        [
            "## 项目简介",
            "## 三个能力",
            "## 当前状态",
            "## 快速开始",
            "## 安装 Skill",
            "## 可选：接入真实语料",
            "## 目录结构",
            "## 评测与门禁",
            "## 边界、隐私与语料不入库",
            "## 许可证",
            "## 贡献与安全",
            "## 免责声明",
        ],
        [
            "premise-trading-distill",
            "v0.1.0",
            "MIT",
            "CC BY 4.0",
            "LICENSE",
            "CHANGELOG.md",
            "CONTRIBUTING.md",
            "SECURITY.md",
            "THIRD_PARTY_NOTICES.md",
            "docs/evals/eval-report-v0.1.md",
            "evals/results/v0.1.0.json",
            "python3 -m pip install pytest PyYAML",
            "pytest",
            "python3 evals/run_all.py --suite all",
            "make demo",
            "python3 scripts/install_skill.py --target ~/.claude/skills",
            "skills/premise-trading/SKILL.md",
            "XINSHEN_CORPUS_DIR",
            "scripts/clean_corpus.py",
            "scripts/build_index.py",
            "data/cleaned/",
            "data/index.sqlite",
            "scripts/scan_history.py",
            "knowledge/corpus_fingerprints.json",
            "gitleaks",
            "历史进场/离场记录分析",
            "历史复盘",
            "ICT 教学",
            "素材未覆盖",
            "不构成投资建议",
            "仅供学习研究",
            "不读行情",
            "不联网",
            "不下单",
            "不预测方向",
            "不承诺收益",
            "不混体系",
            "禁用词",
            "recall@5",
            "1.00",
            "100%",
            "15/15",
            "7,373",
            "12,000",
            "120",
            "68",
            "CitationValidator",
            "原始语料",
            "不入库",
            "合成",
        ],
    ),
    (
        "CONTRIBUTING.md",
        50,
        250,
        [
            "## 开发流程",
            "## 提交规范",
            "## 需求、测试与审校",
            "## 分支与合并",
            "## 合规红线",
            "## 本地检查",
        ],
        [
            "Conventional Commits",
            "[ITER-",
            "REQ-",
            "docs/requirements/",
            "docs/testing/",
            "docs/reviews/",
            "docs/iterations/",
            "QA",
            "领域审校",
            "合规审校",
            "独立测试",
            "CHANGELOG.md",
            "pytest",
            "evals/run_all.py --suite all",
            "scripts/scan_history.py",
            "gitleaks",
            "make demo",
            "不构成投资建议",
            "原始语料",
            "个人数据",
            "凭据",
            "禁止",
            "不混体系",
            "noreply",
            "待提交",
        ],
    ),
    (
        "SECURITY.md",
        40,
        150,
        [
            "## 支持的版本",
            "## 报告漏洞",
            "## 处理流程",
            "## 范围与边界",
            "## 安全实践",
        ],
        [
            "v0.1.0",
            "0.1.x",
            "GitHub Security Advisories",
            "漏洞",
            "私密报告",
            "不要在公开",
            "凭据",
            "原始语料",
            "个人数据",
            "XINSHEN_CORPUS_DIR",
            "gitleaks",
            "scripts/scan_history.py",
            "不构成投资建议",
            "安全",
        ],
    ),
    (
        "THIRD_PARTY_NOTICES.md",
        40,
        150,
        [
            "## 第三方内容与权利",
            "## 引文与引用预算",
            "## 第三方软件依赖",
            "## 外部参考链接",
            "## 不包含的内容",
        ],
        [
            "短引",
            "原作者",
            "CC BY 4.0",
            "MIT",
            "引文预算",
            "7,373",
            "12,000",
            "120",
            "68",
            "原视频",
            "文字稿",
            "Discord",
            "Notion",
            "课本",
            "完整",
            "原始语料",
            "个人交割单",
            "dependencies = []",
            "第三方代码依赖",
            "标准库",
            "pytest",
            "PyYAML",
            "gitleaks",
            "不构成投资建议",
            "仅供学习研究",
        ],
    ),
    (
        "docs/releases/v0.1.0.md",
        40,
        150,
        [
            "## 版本概述",
            "## 主要交付",
            "## 评测与门禁摘要",
            "## 安装与试用",
            "## 验证命令",
            "## 已知限制",
            "## 免责声明",
        ],
        [
            "v0.1.0",
            "2026-12-29",
            "历史进场",
            "历史复盘",
            "ICT 教学",
            "evals/results/v0.1.0.json",
            "docs/evals/eval-report-v0.1.md",
            "python3 evals/run_all.py --suite all",
            "make demo",
            "pytest",
            "python3 scripts/install_skill.py --target ~/.claude/skills",
            "recall@5",
            "1.00",
            "100%",
            "15/15",
            "禁用词",
            "7,373",
            "原始语料",
            "不混体系",
            "不构成投资建议",
            "仅供学习研究",
            "git ls-remote --tags origin v0.1.0",
            "gh release view v0.1.0",
            "CI",
            "gitleaks",
            "指纹",
            "合成",
        ],
    ),
]
DOC_IDS = [spec[0] for spec in DOC_SPECS]

LICENSE_SHA256 = "fb9a74e746beb7e3adde6419138fc44d134031d7cb9444de31e9f2d10afda498"
LICENSE_CLAUSES = [
    "MIT License",
    "Copyright (c) 2026 premise-trading-distill contributors",
    "Permission is hereby granted",
    'THE SOFTWARE IS PROVIDED "AS IS"',
    "Creative Commons Attribution 4.0",
    "https://creativecommons.org/licenses/by/4.0/",
    "Short quotations from third-party source material remain the property of their",
]

ITER_TOKENS = [
    "ITER-20261228-00-iteration0",
    "ITER-20261229-01-sources-audit",
    "ITER-20261229-02-cleaning-v0",
    "ITER-20261229-03-rules-v0",
    "ITER-20261229-04-retrieval-citations",
    "ITER-20261229-05-ledger-entry-review",
    "ITER-20261229-06-history-review",
    "ITER-20261229-07-tutor-v0",
    "ITER-20261229-08-skill-demo",
    "ITER-20261229-09-eval-release",
]
CHANGELOG_RELEASE_KEYWORDS = [
    "evals/run_all.py",
    "evals/results/v0.1.0.json",
    "docs/evals/eval-report-v0.1.md",
    "scripts/scan_history.py",
    "knowledge/corpus_fingerprints.json",
    "gitleaks",
    "README.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "THIRD_PARTY_NOTICES.md",
    "v0.1.0",
    "指纹",
    "CI",
]

RELEASE_UNRELEASED_MARKER = "## [Unreleased]"
RELEASE_VERSION_MARKER = "## [0.1.0] - 2026-12-29"


def read_text(rel: str) -> str:
    return (REPO_ROOT / rel).read_text(encoding="utf-8")


def email_ok(addr: str) -> bool:
    return addr == "git" + AT + "github.com" or addr.endswith(AT + "users.noreply.github.com")


def scan_scope() -> list[str]:
    out: set[str] = set()
    for name in SCAN_DIRS:
        base = REPO_ROOT / name
        if not base.is_dir():
            continue
        for path in base.rglob("*"):
            if path.is_file() and path.suffix in SCAN_EXTS and "__pycache__" not in path.parts:
                out.add(path.relative_to(REPO_ROOT).as_posix())
    for rel in SCAN_EXPLICIT:
        if (REPO_ROOT / rel).is_file():
            out.add(rel)
    return sorted(out)


def changelog_sections() -> tuple[str, str, str]:
    text = read_text("CHANGELOG.md")
    iu = text.find(RELEASE_UNRELEASED_MARKER)
    iv = text.find(RELEASE_VERSION_MARKER)
    assert iu >= 0, "missing [Unreleased] section"
    assert iv >= 0, "missing [0.1.0] - 2026-12-29 section"
    assert iu < iv, "[Unreleased] must come before [0.1.0] - 2026-12-29"
    return text, text[iu:iv], text[iv:]


def collect_citations() -> tuple[list[dict], list[dict], list[dict], list[dict]]:
    rubric_doc = json.loads(read_text("knowledge/rules/a-plus-rubric.json"))
    rubric_cits = [
        cit
        for rule in rubric_doc.get("rules", [])
        for cit in rule.get("citations", [])
        if isinstance(cit, dict) and isinstance(cit.get("quote"), str)
    ]

    term_cits: list[dict] = []
    term_text = read_text("knowledge/terminology.md")
    for block in re.findall(r"```json\n(.*?)```", term_text, re.S):
        try:
            arr = json.loads(block)
        except Exception:
            continue
        if isinstance(arr, list):
            term_cits += [c for c in arr if isinstance(c, dict) and isinstance(c.get("quote"), str)]

    case_cits: list[dict] = []
    for path in sorted((REPO_ROOT / "knowledge/cases").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        for block in re.findall(r"```json\n(.*?)```", text, re.S):
            try:
                arr = json.loads(block)
            except Exception:
                continue
            if isinstance(arr, list):
                case_cits += [c for c in arr if isinstance(c, dict) and isinstance(c.get("quote"), str)]

    teach_cits: list[dict] = []
    for path in sorted((REPO_ROOT / "knowledge/teaching").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        marker = re.search(r"^## 要点数据\s*$", text, re.M)
        if not marker:
            continue
        blocks = re.findall(r"```json\n(.*?)```", text[marker.end():], re.S)
        if not blocks:
            continue
        try:
            doc = json.loads(blocks[0])
        except Exception:
            continue
        teach_cits += [c for c in doc.get("citations", []) if isinstance(c, dict) and isinstance(c.get("quote"), str)]
    return rubric_cits, term_cits, case_cits, teach_cits


def scan_compliance() -> tuple[dict[str, list], int]:
    violations: dict[str, list] = {
        "promise": [],
        "direction": [],
        "local_path": [],
        "email": [],
        "credential": [],
        "new_file_literal": [],
        "isolation": [],
        "corpus_token": [],
        "hash_only": [],
        "disclaimer": [],
    }
    files = scan_scope()
    for rel in files:
        path = REPO_ROOT / rel
        try:
            text = path.read_bytes().decode("utf-8", errors="replace")
        except OSError:
            continue
        lines = text.splitlines()
        if rel.endswith(".json"):
            units: list[str] = []
            try:
                doc = json.loads(text)
            except Exception:
                doc = None
            if isinstance(doc, list):
                units = [json.dumps(el, ensure_ascii=False) for el in doc]
            elif isinstance(doc, dict):
                units = [json.dumps(value, ensure_ascii=False) for value in doc.values()]
            if units:
                for unit in units:
                    if not MARK_RE.search(unit):
                        for word in PROMISE_WORDS:
                            if word in unit:
                                violations["promise"].append((rel, word))
            else:
                for idx, line in enumerate(lines):
                    ctx = "\n".join(lines[max(0, idx - 1):idx + 2])
                    if not MARK_RE.search(ctx):
                        for word in PROMISE_WORDS:
                            if word in line:
                                violations["promise"].append((rel, idx + 1, word))
        else:
            for idx, line in enumerate(lines):
                ctx = "\n".join(lines[max(0, idx - 1):idx + 2])
                if not MARK_RE.search(ctx):
                    for word in PROMISE_WORDS:
                        if word in line:
                            violations["promise"].append((rel, idx + 1, word))
        for idx, line in enumerate(lines, 1):
            for word in DIRECTION_WORDS:
                if word in line:
                    violations["direction"].append((rel, idx, word))
            if LOCAL_PATH_RE.search(line):
                violations["local_path"].append((rel, idx))
            for addr in EMAIL_RE.findall(line):
                if not email_ok(addr):
                    violations["email"].append((rel, idx))
            for rx in CRED_RES:
                if rx.search(line):
                    violations["credential"].append((rel, idx))
                    break

    for rel in NEW_PLUS_MOD:
        path = REPO_ROOT / rel
        if not path.is_file():
            continue
        text = path.read_bytes().decode("utf-8", errors="replace")
        for word in PROMISE_WORDS + DIRECTION_WORDS:
            if word in text:
                violations["new_file_literal"].append((rel, word))
        for tok in CORPUS_TOKENS:
            if tok in text:
                violations["corpus_token"].append((rel, tok))

    changelog_path = REPO_ROOT / "CHANGELOG.md"
    if changelog_path.is_file():
        text = changelog_path.read_text(encoding="utf-8")
        idx = text.find("## [0.1.0]")
        section = text[idx:] if idx >= 0 else ""
        for word in PROMISE_WORDS + DIRECTION_WORDS:
            if word in section:
                violations["new_file_literal"].append(("CHANGELOG.md[0.1.0]", word))
        for tok in CORPUS_TOKENS:
            if tok in section:
                violations["corpus_token"].append(("CHANGELOG.md[0.1.0]", tok))

    for rel in NEW_PLUS_MOD + ["CHANGELOG.md"]:
        path = REPO_ROOT / rel
        if not path.is_file():
            continue
        text = path.read_bytes().decode("utf-8", errors="replace")
        if rel == "CHANGELOG.md":
            idx = text.find("## [0.1.0]")
            text = text[idx:] if idx >= 0 else ""
        lines = text.splitlines()
        for idx, line in enumerate(lines):
            if any(tok in line for tok in EXTERNAL_SYSTEM_TOKENS):
                ctx = "\n".join(lines[max(0, idx - 1):idx + 2])
                if not SYSOK_RE.search(ctx):
                    violations["isolation"].append((rel, idx + 1))

    fingerprints = REPO_ROOT / "knowledge/corpus_fingerprints.json"
    if fingerprints.is_file():
        text = fingerprints.read_bytes().decode("utf-8", errors="replace")
        violations["hash_only"] = re.findall(r"[\u4e00-\u9fff]", text)

    disclaimer_files = ["README.md", "docs/evals/eval-report-v0.1.md", "docs/releases/v0.1.0.md"] + [
        "examples/demo/" + name for name in DEMO_FILES
    ]
    for rel in disclaimer_files:
        path = REPO_ROOT / rel
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for phrase in ["仅供学习研究", "不构成投资建议"]:
            if phrase not in text:
                violations["disclaimer"].append((rel, phrase))
    return violations, len(files)


def _doc_spec(rel: str):
    for spec in DOC_SPECS:
        if spec[0] == rel:
            return spec
    raise AssertionError("unknown doc spec: " + rel)


@pytest.mark.parametrize("rel", DOC_IDS)
def test_doc_exists_utf8_lf_trailing_newline(rel):
    path = REPO_ROOT / rel
    assert path.is_file(), f"missing release document: {rel}"
    raw = path.read_bytes()
    text = raw.decode("utf-8")
    assert "\r" not in text, f"CRLF found in {rel}"
    assert text.endswith("\n"), f"{rel} must end with a newline"
    assert not text.endswith("\n\n"), f"{rel} has extra trailing blank line"


@pytest.mark.parametrize("rel", DOC_IDS)
def test_doc_line_count_in_range(rel):
    _, lo, hi, _, _ = _doc_spec(rel)
    lines = read_text(rel).splitlines()
    assert lo <= len(lines) <= hi, f"{rel} lines={len(lines)} not in {lo}..{hi}"


@pytest.mark.parametrize("rel", DOC_IDS)
def test_doc_h2_headings_exact_and_ordered(rel):
    _, _, _, h2s, _ = _doc_spec(rel)
    got = [line for line in read_text(rel).splitlines() if line.startswith("## ")]
    assert got == h2s, f"{rel} H2 headings mismatch: {got!r}"


@pytest.mark.parametrize("rel", DOC_IDS)
def test_doc_required_keywords(rel):
    _, _, _, _, keywords = _doc_spec(rel)
    text = read_text(rel)
    missing = [kw for kw in keywords if kw not in text]
    assert not missing, f"{rel} missing keywords: {missing!r}"


@pytest.mark.parametrize("rel", DOC_IDS)
def test_doc_disclaimers(rel):
    text = read_text(rel)
    assert "不构成投资建议" in text, f"{rel} missing 不构成投资建议"
    if rel in {"README.md", "THIRD_PARTY_NOTICES.md", "docs/releases/v0.1.0.md"}:
        assert "仅供学习研究" in text, f"{rel} missing 仅供学习研究"


def test_license_sha256_unchanged():
    data = (REPO_ROOT / "LICENSE").read_bytes()
    assert hashlib.sha256(data).hexdigest() == LICENSE_SHA256


def test_license_required_clauses():
    text = read_text("LICENSE")
    for clause in LICENSE_CLAUSES:
        assert clause in text, f"LICENSE missing clause: {clause!r}"
    assert "MIT" in text
    assert "CC BY 4.0" in text


def test_changelog_min_length_and_header():
    text = read_text("CHANGELOG.md")
    assert len(text.splitlines()) >= 100, "CHANGELOG.md must have at least 100 lines"
    assert "\r" not in text
    assert text.endswith("\n")
    for header in ["# Changelog", "Keep a Changelog", "语义化版本"]:
        assert header in text, f"CHANGELOG.md missing header: {header!r}"


def test_changelog_unreleased_is_empty_placeholder():
    _, unreleased, _ = changelog_sections()
    assert "### Added" in unreleased
    assert "（暂无）" in unreleased
    assert "ITER-" not in unreleased, "Unreleased section must not contain ITER- tokens"


def test_changelog_release_section_has_added_and_security():
    _, _, release = changelog_sections()
    assert "### Added" in release
    assert "### Security" in release
    assert release.index("### Added") < release.index("### Security")


def test_changelog_release_section_iter_tokens():
    _, _, release = changelog_sections()
    missing = [tok for tok in ITER_TOKENS if ("- **" + tok) not in release]
    assert not missing, f"missing ITER bullets in [0.1.0]: {missing!r}"


def test_changelog_release_section_keywords():
    _, _, release = changelog_sections()
    missing = [kw for kw in CHANGELOG_RELEASE_KEYWORDS if kw not in release]
    assert not missing, f"[0.1.0] missing keywords: {missing!r}"


def test_changelog_release_section_no_banned_literals():
    _, _, release = changelog_sections()
    hits = [word for word in PROMISE_WORDS + DIRECTION_WORDS if word in release]
    assert not hits, f"[0.1.0] contains banned literals: {hits!r}"


def test_pyproject_version_and_dependencies():
    text = read_text("pyproject.toml")
    assert 'version = "0.1.0"' in text
    assert "dependencies = []" in text
    try:
        import tomllib
    except ModuleNotFoundError:  # pragma: no cover - Python 3.10 fallback
        tomllib = None
    if tomllib is not None:
        doc = tomllib.loads(text)
        project = doc.get("project", {})
        assert project.get("name") == "premise-trading-distill"
        assert project.get("version") == "0.1.0"
        assert project.get("dependencies") == []
        assert project.get("requires-python") == ">=3.10"
        assert project.get("license") == {"text": "MIT"}
        dev = (project.get("optional-dependencies") or {}).get("dev")
        assert dev == ["pytest>=8", "PyYAML>=6.0"]
    else:  # pragma: no cover
        assert re.search(r'version\s*=\s*"0\.1\.0"', text)
        assert re.search(r"dependencies\s*=\s*\[\]", text)


def test_release_notes_verification_commands():
    text = read_text("docs/releases/v0.1.0.md")
    assert "git ls-remote --tags origin v0.1.0" in text
    assert "gh release view v0.1.0" in text
    assert "python3 scripts/scan_history.py" in text
    assert "2026-12-29" in text


def test_release_notes_are_used_as_notes_file():
    changelog = read_text("CHANGELOG.md")
    notes = read_text("docs/releases/v0.1.0.md")
    assert "docs/releases/v0.1.0.md" in changelog
    assert "--notes-file" in changelog
    assert "v0.1.0" in notes
    assert "## [0.1.0] - 2026-12-29" in changelog


def test_readme_three_capabilities_and_boundaries():
    text = read_text("README.md")
    for phrase in [
        "历史进场/离场记录分析",
        "历史复盘",
        "ICT 教学",
        "素材未覆盖",
        "不读行情",
        "不联网",
        "不下单",
        "不预测方向",
        "不承诺收益",
        "不混体系",
        "禁用词",
        "recall@5",
        "1.00",
        "100%",
        "15/15",
        "7,373",
        "12,000",
        "120",
        "68",
        "原始语料",
        "不入库",
        "合成",
        "仅供学习研究",
        "不构成投资建议",
    ]:
        assert phrase in text, f"README.md missing phrase: {phrase!r}"


def test_public_compliance_scan_zero_violations():
    violations, files_scanned = scan_compliance()
    offenders = {name: items[:5] for name, items in violations.items() if items}
    assert not offenders, f"compliance violations in public scan: {offenders!r}"
    assert files_scanned >= 120, f"files_scanned={files_scanned} < 120"


def test_new_deliverables_have_no_privacy_leaks_or_corpus_tokens():
    owned = [
        "CONTRIBUTING.md",
        "SECURITY.md",
        "THIRD_PARTY_NOTICES.md",
        "docs/releases/v0.1.0.md",
        "tests/test_release_docs.py",
    ]
    missing_owned = [rel for rel in owned if not (REPO_ROOT / rel).is_file()]
    assert not missing_owned, f"missing release-doc deliverables: {missing_owned!r}"
    scanned = 0
    problems: list[str] = []
    for rel in NEW_PLUS_MOD + ["CHANGELOG.md"]:
        path = REPO_ROOT / rel
        if not path.is_file():
            continue
        scanned += 1
        text = path.read_text(encoding="utf-8")
        for lineno, line in enumerate(text.splitlines(), 1):
            if LOCAL_PATH_RE.search(line):
                problems.append(f"{rel}:{lineno}: local path")
            for addr in EMAIL_RE.findall(line):
                if not email_ok(addr):
                    problems.append(f"{rel}:{lineno}: non-whitelisted email")
            for rx in CRED_RES:
                if rx.search(line):
                    problems.append(f"{rel}:{lineno}: credential-shaped text")
                    break
        if rel in NEW_PLUS_MOD:
            for tok in CORPUS_TOKENS:
                if tok in text:
                    problems.append(f"{rel}: corpus token")
    assert scanned >= len(owned)
    assert not problems, problems[:20]


def test_citation_budget_counts_and_chars():
    rubric, term, case, teach = collect_citations()
    assert (len(rubric), len(term), len(case), len(teach)) == (148, 37, 72, 61)
    quotes = [c["quote"] for c in rubric + term + case + teach]
    assert len(quotes) == 318
    total_chars = sum(len(q) for q in quotes)
    assert total_chars == 7373
    assert total_chars <= 12000
    max_len = max(len(q) for q in quotes)
    assert max_len == 68
    assert max_len <= 120


def test_citation_pool_structure_matches_manifest():
    manifest = json.loads(read_text("knowledge/source_manifest.json"))
    sources = {s["source_id"]: s for s in manifest.get("sources", [])}
    missing_sources = {m["source_id"] for m in manifest.get("missing", [])}
    prefix_by_type = {
        "video_transcript": "[",
        "textbook": "§",
        "notion_page": "§",
        "official_website": "§",
    }
    citations = [c for pool in collect_citations() for c in pool]
    problems: list[str] = []
    for cit in citations:
        sid = cit.get("source_id")
        file_name = cit.get("file")
        locator = cit.get("locator")
        quote = cit.get("quote")
        if not isinstance(sid, str) or sid not in sources or sid in missing_sources:
            problems.append(f"bad source_id: {sid!r}")
            continue
        source = sources[sid]
        expected_file = source["path"].split("/")[-1]
        if not isinstance(file_name, str) or file_name != expected_file:
            problems.append(f"file mismatch for {sid}: {file_name!r} != {expected_file!r}")
        expected_prefix = prefix_by_type.get(source.get("type"), AT)
        if not isinstance(locator, str) or not locator.startswith(expected_prefix):
            problems.append(f"locator prefix mismatch for {sid}: {locator!r}")
        if not isinstance(quote, str) or not (1 <= len(quote) <= 120) or "\n" in quote or "\r" in quote:
            problems.append(f"bad quote for {sid}")
        extra = set(cit) - {"source_id", "file", "locator", "quote", "id"}
        if extra:
            problems.append(f"unexpected keys for {sid}: {sorted(extra)!r}")
    assert not problems, problems[:20]


def test_external_system_mentions_require_marker():
    problems: list[str] = []
    for rel in NEW_PLUS_MOD + ["CHANGELOG.md"]:
        path = REPO_ROOT / rel
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        if rel == "CHANGELOG.md":
            idx = text.find("## [0.1.0]")
            text = text[idx:] if idx >= 0 else ""
        lines = text.splitlines()
        for idx, line in enumerate(lines):
            if any(tok in line for tok in EXTERNAL_SYSTEM_TOKENS):
                ctx = "\n".join(lines[max(0, idx - 1):idx + 2])
                if not SYSOK_RE.search(ctx):
                    problems.append(f"{rel}:{idx + 1}")
    assert not problems, f"external system mention without boundary marker: {problems!r}"
