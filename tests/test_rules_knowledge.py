"""Tests for the Iteration 3 rules handbook validator and the real rubric contract.

Every behavioural test builds a synthetic corpus / manifest / rule registry in
``tmp_path`` so the suite never reads the real corpus and never needs
``XINSHEN_CORPUS_DIR``. The final test only reads the checked-in rubric JSON
for static contract checks and does not touch any source document.
"""

from __future__ import annotations

import importlib.util
import json
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
VALIDATOR_PATH = REPO_ROOT / "scripts" / "validate_rules.py"
REAL_RUBRIC_PATH = REPO_ROOT / "knowledge" / "rules" / "a-plus-rubric.json"


def _load_validator():
    spec = importlib.util.spec_from_file_location("validate_rules_under_test", VALIDATOR_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


VALIDATOR = _load_validator()

# ---------------------------------------------------------------------------
# synthetic corpus
# ---------------------------------------------------------------------------

TRANSCRIPT_T01 = """# T01 synthetic transcript

[00:00:01] 合成引文甲 流动性清扫之后等待收盘确认
[00:00:05] 合成引文乙 位移要快并且连续
[00:00:10] 合成引文丙 外部流动性目标是当日主要目标
[00:00:15] 合成引文丁 收盘确认才入场
"""

TRANSCRIPT_T02 = """# T02 synthetic transcript

[00:00:01] 合成引文戊 单笔风险在进场前确定
[00:00:05] 合成引文己 反向缺口需要实体收盘穿越
[00:00:10] 合成引文庚 目标至少两倍风险
[00:00:15] 合成引文辛 移动止损等待新的保护点
"""

BOOK_B01 = """# B01 synthetic book

## 5.5

合成引文壬 A+ 需要高周期前提一致
合成引文癸 低质量入场应当放弃
"""

CITATIONS = {
    "Q1": ("XS-T01", "T01.md", "[00:00:01] @char:0–27", "合成引文甲 流动性清扫之后等待收盘确认"),
    "Q2": ("XS-T01", "T01.md", "[00:00:05] @char:0–17", "合成引文乙 位移要快并且连续"),
    "Q3": ("XS-T01", "T01.md", "[00:00:10] @char:0–22", "合成引文丙 外部流动性目标是当日主要目标"),
    "Q4": ("XS-T01", "T01.md", "[00:00:15] @char:0–12", "合成引文丁 收盘确认才入场"),
    "Q5": ("XS-T02", "T02.md", "[00:00:01] @char:0–17", "合成引文戊 单笔风险在进场前确定"),
    "Q6": ("XS-T02", "T02.md", "[00:00:05] @char:0–18", "合成引文己 反向缺口需要实体收盘穿越"),
    "Q7": ("XS-T02", "T02.md", "[00:00:10] @char:0–15", "合成引文庚 目标至少两倍风险"),
    "Q8": ("XS-T02", "T02.md", "[00:00:15] @char:0–18", "合成引文辛 移动止损等待新的保护点"),
    "Q9": ("XS-B01", "B01.md", "§5.5 L5-L5", "合成引文壬 A+ 需要高周期前提一致"),
    "Q10": ("XS-B01", "B01.md", "§5.5 L6-L6", "合成引文癸 低质量入场应当放弃"),
}

MANIFEST = {
    "manifest_version": "synthetic-1.0",
    "sources": [
        {"source_id": "XS-T01", "type": "video_transcript", "path": "transcripts/T01.md"},
        {"source_id": "XS-T02", "type": "video_transcript", "path": "transcripts/T02.md"},
        {"source_id": "XS-B01", "type": "textbook", "path": "book/B01.md"},
    ],
    "missing": [],
}


def _cite(*keys: str) -> list[dict]:
    citations = []
    for key in keys:
        source_id, filename, locator, quote = CITATIONS[key]
        citations.append(
            {
                "source_id": source_id,
                "file": filename,
                "locator": locator,
                "quote": quote,
            }
        )
    return citations


def _rule(
    rule_id: str,
    category: str,
    claim: str,
    strength: str,
    citation_keys: tuple[str, ...],
    status: str = "verified",
) -> dict:
    return {
        "rule_id": rule_id,
        "category": category,
        "claim": claim,
        "rule_strength": strength,
        "status": status,
        "decision_eligible": status == "verified",
        "required_evidence": "合成证据：4H/1H 结构、DOL 位置、收盘确认截图",
        "citations": _cite(*citation_keys),
    }


def _build_rules() -> list[dict]:
    rules: list[dict] = []
    feature_strengths = ["硬性", "硬性", "建议", "硬性", "建议", "主观", "主观"]
    feature_quotes = ["Q9", "Q3", "Q1", "Q2", "Q4", "Q6", "Q8"]
    for index in range(1, 8):
        rules.append(
            _rule(
                f"AF-{index}",
                "a_plus_feature",
                f"合成 A+ 特征 {index}",
                feature_strengths[index - 1],
                (feature_quotes[index - 1],),
            )
        )
    low_quotes = ["Q10", "Q4", "Q1", "Q3", "Q9", "Q6", "Q7"]
    for index in range(1, 8):
        rules.append(
            _rule(f"LQ-{index}", "low_quality", f"合成低质量条目 {index}", "硬性", (low_quotes[index - 1],))
        )
    rules.append(_rule("TIER-A+", "tier", "合成 A+ 分档", "硬性", ("Q9", "Q3")))
    rules.append(_rule("TIER-A-", "tier", "合成 A- 分档", "建议", ("Q3",)))
    rules.append(_rule("TIER-B", "tier", "合成 B 分档", "硬性", ("Q10",)))
    for index in range(1, 4):
        rules.append(_rule(f"IFVG-{index}", "ifvg", f"合成 IFVG 规则 {index}", "硬性", ("Q6", "Q4")))
    for index in range(1, 4):
        rules.append(_rule(f"CISD-{index}", "cisd", f"合成 CISD 规则 {index}", "硬性", ("Q4", "Q6")))
    rules.append(_rule("RISK-1", "risk", "合成风控规则 1", "硬性", ("Q5",)))
    rules.append(_rule("RISK-2", "risk", "合成风控规则 2", "硬性", ("Q7",)))
    rules.append(_rule("RISK-3", "risk", "合成风控规则 3", "建议", ("Q8",)))
    rules.append(_rule("REVIEW-1", "review", "合成复盘规则 1", "建议", ("Q8",)))
    rules.append(_rule("REVIEW-2", "review", "合成复盘规则 2", "主观", ("Q5",), status="unverified"))
    return rules


def _rule_line(rule: dict) -> str:
    cite = rule["citations"][0]
    return (
        f"| {rule['rule_id']} | {cite['quote']} | {cite['source_id']} {cite['locator']} "
        f"| {rule['rule_strength']} |"
    )


def _checklist_md(rules: list[dict]) -> str:
    lines = [
        "# A+ 检查表（合成 fixture）",
        "",
        "> 仅用于测试校验脚本，不构成投资建议。",
        "",
        "## 使用说明",
        "",
        "- 每条列出 rule_id、原文短引、来源与 rule_strength。",
        "- 主观项只提示「需人工判断」，不做自动打分。",
        "- 本表不造加权总分。",
        "- 强度分为硬性、建议、主观三档。",
        "",
        "## A+ 7 特征",
        "",
        "| rule_id | 原文短引 | 来源 | rule_strength |",
        "|---|---|---|---|",
    ]
    lines += [_rule_line(rule) for rule in rules if rule["rule_id"].startswith("AF-")]
    lines += ["", "## 低质量 7 条", "", "| rule_id | 原文短引 | 来源 | rule_strength |", "|---|---|---|---|"]
    lines += [_rule_line(rule) for rule in rules if rule["rule_id"].startswith("LQ-")]
    lines += ["", "## 分档", "", "| rule_id | 说明 | 原文短引 | 来源 | rule_strength |", "|---|---|---|---|---|"]
    for rule in rules:
        if rule["rule_id"].startswith("TIER-"):
            cite = rule["citations"][0]
            lines.append(
                f"| {rule['rule_id']} | 分档说明 | {cite['quote']} | {cite['source_id']} {cite['locator']} "
                f"| {rule['rule_strength']} |"
            )
    lines += [
        "",
        "## 需人工判断项",
        "",
        "- 主观项：需人工判断，不进入自动判定。",
        "",
        "## 声明",
        "",
        "- 本检查表不造加权总分，不计算加权总分。",
        "",
        "## 未核实（不用于判定）",
        "",
        "无",
        "",
    ]
    while len(lines) < 44:
        lines.append("")
    return "\n".join(lines)


def _model_block(rule: dict) -> list[str]:
    cite = rule["citations"][0]
    block = [
        f"### {rule['rule_id']}",
        "",
        f"- 原文：「{cite['quote']}」",
        f"- 来源：{cite['source_id']} {cite['locator']}",
        f"- status: {rule['status']}",
        f"- rule_strength: {rule['rule_strength']}",
    ]
    if rule["status"] != "verified":
        block.append("- 不用于判定：该条未回源核实。")
    block += ["- 成立条件 / 确认 / 失效：合成说明。", ""]
    return block


def _entry_md(rules: list[dict]) -> str:
    lines = [
        "# 入场模型（合成 fixture）",
        "",
        "> 仅用于测试校验脚本，不构成投资建议。",
        "",
        "## IFVG 模型",
        "",
    ]
    for rule in rules:
        if rule["rule_id"].startswith("IFVG-"):
            lines += _model_block(rule)
    lines += ["## CISD 模型", ""]
    for rule in rules:
        if rule["rule_id"].startswith("CISD-"):
            lines += _model_block(rule)
    while len(lines) < 32:
        lines.append("")
    return "\n".join(lines)


def _risk_md(rules: list[dict]) -> str:
    lines = [
        "# 风控与复盘（合成 fixture）",
        "",
        "> 仅用于测试校验脚本，不构成投资建议。",
        "",
        "## 风控",
        "",
    ]
    for rule in rules:
        if rule["rule_id"].startswith("RISK-"):
            lines += _model_block(rule)
    lines += ["", "## 复盘", "", "周复盘三问：合成说明。", "", "复盘最低要求：合成说明。", ""]
    for rule in rules:
        if rule["rule_id"].startswith("REVIEW-"):
            lines += _model_block(rule)
    while len(lines) < 32:
        lines.append("")
    return "\n".join(lines)


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class Fixture:
    def __init__(self, root: Path, rules: list[dict]):
        self.root = root
        self.corpus = root / "corpus"
        self.manifest = root / "manifest.json"
        self.rules_dir = root / "rules"
        self.rules = rules

    def args(self) -> list[str]:
        return [
            "--corpus",
            str(self.corpus),
            "--manifest",
            str(self.manifest),
            "--rules-dir",
            str(self.rules_dir),
            "--rules-only",
        ]

    def load_rubric(self) -> dict:
        return json.loads((self.rules_dir / "a-plus-rubric.json").read_text(encoding="utf-8"))

    def save_rubric(self, data: dict) -> None:
        (self.rules_dir / "a-plus-rubric.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
        )


def build_fixture(root: Path) -> Fixture:
    _write(root / "corpus" / "transcripts" / "T01.md", TRANSCRIPT_T01)
    _write(root / "corpus" / "transcripts" / "T02.md", TRANSCRIPT_T02)
    _write(root / "corpus" / "book" / "B01.md", BOOK_B01)
    _write(root / "manifest.json", json.dumps(MANIFEST, ensure_ascii=False, indent=2))
    rules = _build_rules()
    fixture = Fixture(root, rules)
    fixture.rules_dir.mkdir(parents=True, exist_ok=True)
    rubric = {
        "schema_version": "1.0",
        "rubric_id": "synthetic-rubric",
        "version": "v0-test",
        "doc_origin": "synthetic fixture",
        "disclaimer": "仅用于测试，不构成投资建议。",
        "rules": rules,
    }
    fixture.save_rubric(rubric)
    _write(fixture.rules_dir / "a-plus-checklist.md", _checklist_md(rules))
    _write(fixture.rules_dir / "entry-models.md", _entry_md(rules))
    _write(fixture.rules_dir / "risk-and-review.md", _risk_md(rules))
    return fixture


def _rule_by_id(data: dict, rule_id: str) -> dict:
    for rule in data["rules"]:
        if rule.get("rule_id") == rule_id:
            return rule
    raise AssertionError(f"rule not found in fixture: {rule_id}")


def _run(fixture: Fixture, extra: list[str] | None = None) -> int:
    return VALIDATOR.main(fixture.args() + list(extra or []))


# ---------------------------------------------------------------------------
# 1. valid fixture passes
# ---------------------------------------------------------------------------


def test_synthetic_valid_fixture_passes(tmp_path, capsys):
    fixture = build_fixture(tmp_path)
    assert _run(fixture) == 0
    output = capsys.readouterr().out
    assert "ERROR:" not in output
    assert "validate_rules: OK" in output


# ---------------------------------------------------------------------------
# 2-7. required negative cases
# ---------------------------------------------------------------------------


def test_quote_not_matching_source_fails(tmp_path, capsys):
    fixture = build_fixture(tmp_path)
    data = fixture.load_rubric()
    _rule_by_id(data, "AF-1")["citations"][0]["quote"] = "合成引文不存在于任何源文件"
    fixture.save_rubric(data)
    assert _run(fixture) == 1
    output = capsys.readouterr().out
    assert "ERROR:" in output and "未命中" in output


def test_quote_longer_than_120_chars_fails(tmp_path, capsys):
    fixture = build_fixture(tmp_path)
    data = fixture.load_rubric()
    long_quote = "合成引文壬" + "补" * 120
    assert len(long_quote) > 120
    _rule_by_id(data, "AF-1")["citations"][0]["quote"] = long_quote
    fixture.save_rubric(data)
    assert _run(fixture) == 1
    output = capsys.readouterr().out
    assert "120" in output and "ERROR:" in output


def test_unverified_rule_with_decision_eligible_true_fails(tmp_path, capsys):
    fixture = build_fixture(tmp_path)
    data = fixture.load_rubric()
    _rule_by_id(data, "REVIEW-2")["decision_eligible"] = True
    fixture.save_rubric(data)
    assert _run(fixture) == 1
    output = capsys.readouterr().out
    assert "decision_eligible" in output and "ERROR:" in output


def test_missing_citations_fails(tmp_path, capsys):
    fixture = build_fixture(tmp_path)
    data = fixture.load_rubric()
    _rule_by_id(data, "AF-1")["citations"] = []
    fixture.save_rubric(data)
    assert _run(fixture) == 1
    output = capsys.readouterr().out
    assert "citations" in output and "ERROR:" in output


def test_duplicate_rule_id_fails(tmp_path, capsys):
    fixture = build_fixture(tmp_path)
    data = fixture.load_rubric()
    data["rules"][1]["rule_id"] = data["rules"][0]["rule_id"]
    fixture.save_rubric(data)
    assert _run(fixture) == 1
    output = capsys.readouterr().out
    assert "重复" in output and "ERROR:" in output


def test_source_id_not_in_manifest_fails(tmp_path, capsys):
    fixture = build_fixture(tmp_path)
    data = fixture.load_rubric()
    _rule_by_id(data, "AF-1")["citations"][0]["source_id"] = "XS-NOT-IN-MANIFEST"
    fixture.save_rubric(data)
    assert _run(fixture) == 1
    output = capsys.readouterr().out
    assert "manifest" in output and "ERROR:" in output


# ---------------------------------------------------------------------------
# additional validator coverage
# ---------------------------------------------------------------------------


def test_verified_rule_with_quote_outdated_fails(tmp_path, capsys):
    fixture = build_fixture(tmp_path)
    data = fixture.load_rubric()
    _rule_by_id(data, "AF-2")["quote_outdated"] = True
    fixture.save_rubric(data)
    assert _run(fixture) == 1
    output = capsys.readouterr().out
    assert "quote_outdated" in output and "ERROR:" in output


def test_checklist_partition_rejects_unverified_rule_in_decision_zone(tmp_path, capsys):
    fixture = build_fixture(tmp_path)
    data = fixture.load_rubric()
    rule = _rule_by_id(data, "AF-1")
    rule["status"] = "unverified"
    rule["decision_eligible"] = False
    fixture.save_rubric(data)
    assert _run(fixture) == 1
    output = capsys.readouterr().out
    assert "可判定区" in output and "AF-1" in output


def test_non_verified_rule_must_be_marked_not_for_decision(tmp_path, capsys):
    fixture = build_fixture(tmp_path)
    risk_path = fixture.rules_dir / "risk-and-review.md"
    text = risk_path.read_text(encoding="utf-8")
    assert "不用于判定" in text
    risk_path.write_text(text.replace("不用于判定", ""), encoding="utf-8")
    assert _run(fixture) == 1
    output = capsys.readouterr().out
    assert "REVIEW-2" in output and "不用于判定" in output


def test_markdown_referencing_unknown_rule_id_fails(tmp_path, capsys):
    fixture = build_fixture(tmp_path)
    risk_path = fixture.rules_dir / "risk-and-review.md"
    text = risk_path.read_text(encoding="utf-8")
    risk_path.write_text(text + "\n\n补充：REVIEW-99 为未知规则。\n", encoding="utf-8")
    assert _run(fixture) == 1
    output = capsys.readouterr().out
    assert "REVIEW-99" in output and "ERROR:" in output


def test_missing_corpus_directory_fails(tmp_path, capsys):
    fixture = build_fixture(tmp_path)
    args = fixture.args()
    args[args.index("--corpus") + 1] = str(tmp_path / "missing-corpus")
    assert VALIDATOR.main(args) == 1
    output = capsys.readouterr().out
    assert "ERROR:" in output and "语料目录" in output


# ---------------------------------------------------------------------------
# 8. static contract test on the real rubric (JSON only, no corpus reads)
# ---------------------------------------------------------------------------


def test_real_rubric_static_contract():
    assert REAL_RUBRIC_PATH.is_file(), "knowledge/rules/a-plus-rubric.json 缺失"
    data = json.loads(REAL_RUBRIC_PATH.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    assert data.get("schema_version") == "1.0"
    for key in ("rubric_id", "version", "doc_origin"):
        assert isinstance(data.get(key), str) and data[key].strip()
    assert "不构成投资建议" in str(data.get("disclaimer", ""))
    rules = data.get("rules")
    assert isinstance(rules, list) and rules

    ids = [rule["rule_id"] for rule in rules]
    assert len(set(ids)) == len(ids), "rule_id 重复"
    for rule_id in ids:
        assert VALIDATOR.RULE_ID_RE.match(rule_id), rule_id
    for number in range(1, 8):
        assert f"AF-{number}" in ids
        assert f"LQ-{number}" in ids
    for tier_id in ("TIER-A+", "TIER-A-", "TIER-B"):
        assert tier_id in ids

    counts = Counter(rule_id.split("-")[0] for rule_id in ids)
    assert counts["AF"] == 7
    assert counts["LQ"] == 7
    assert counts["TIER"] == 3
    assert counts["IFVG"] >= 3
    assert counts["CISD"] >= 3
    assert counts["RISK"] >= 3
    assert counts["REVIEW"] >= 2

    citations_total = 0
    verified = 0
    for rule in rules:
        rule_id = rule["rule_id"]
        prefix = rule_id.split("-")[0]
        assert rule.get("category") == VALIDATOR.CATEGORY_BY_PREFIX[prefix], rule_id
        assert isinstance(rule.get("claim"), str) and rule["claim"].strip()
        assert rule.get("rule_strength") in VALIDATOR.STRENGTH_VALUES, rule_id
        assert rule.get("status") in VALIDATOR.STATUS_VALUES, rule_id
        assert isinstance(rule.get("decision_eligible"), bool), rule_id
        assert rule["decision_eligible"] == (rule["status"] == "verified"), rule_id
        assert isinstance(rule.get("required_evidence"), str) and rule["required_evidence"].strip()
        citations = rule.get("citations")
        assert isinstance(citations, list) and citations, rule_id
        if rule["status"] == "verified":
            verified += 1
            assert rule.get("quote_outdated") is not True, rule_id
        for citation in citations:
            citations_total += 1
            assert set(citation) >= {"source_id", "file", "locator", "quote"}, rule_id
            assert isinstance(citation["source_id"], str) and citation["source_id"].strip()
            assert isinstance(citation["file"], str) and citation["file"].strip()
            assert isinstance(citation["locator"], str) and citation["locator"].strip()
            quote = citation["quote"]
            assert isinstance(quote, str) and quote.strip(), rule_id
            assert len(quote) <= 120, f"{rule_id} quote 超 120 字符"
            if rule["status"] == "verified":
                assert citation.get("quote_outdated") is not True, rule_id
        # no weighted-scoring fields anywhere in the rule object
        stack = [rule]
        while stack:
            current = stack.pop()
            if isinstance(current, dict):
                for key, value in current.items():
                    assert key not in VALIDATOR.SCORING_KEYS, f"{rule_id}: {key}"
                    stack.append(value)
            elif isinstance(current, list):
                stack.extend(current)

    assert citations_total >= 30
    assert verified >= 20
