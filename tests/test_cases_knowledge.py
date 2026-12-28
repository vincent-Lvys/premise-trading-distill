"""Static contract tests for the Iteration 4 case cards (REQ-20261229-04 §4.7 / §4.8).

The tests read only repository files: ``knowledge/cases/*.md``,
``knowledge/rules/a-plus-rubric.json``, ``knowledge/source_manifest.json`` and
``knowledge/terminology.md``. They never read ``$XINSHEN_CORPUS_DIR`` and never
construct a ``CitationValidator``; the corpus re-check runs in QA's C6.

``check_case_directory`` is a reusable self-check that returns a list of error
strings for a given cases directory, rubric file and manifest file. Synthetic
counterexamples are written under ``tmp_path`` and fed through the same helper.
"""

from __future__ import annotations

import json
import re
from pathlib import Path, PurePosixPath

REPO_ROOT = Path(__file__).resolve().parent.parent
CASES_DIR = REPO_ROOT / "knowledge" / "cases"
RUBRIC_PATH = REPO_ROOT / "knowledge" / "rules" / "a-plus-rubric.json"
MANIFEST_PATH = REPO_ROOT / "knowledge" / "source_manifest.json"
TERMINOLOGY_PATH = REPO_ROOT / "knowledge" / "terminology.md"

REQUIRED_SECTIONS = ("场景", "小新神体系解读", "对应规则", "教训", "引用")
CASE_FILE_RE = re.compile(r"^CASE-[A-Z0-9][A-Z0-9-]*$")
RULE_ID_RE = re.compile(
    r"(?<![A-Za-z0-9])(?:TIER-(?:A\+|A-|B)|(?:AF|LQ|IFVG|CISD|RISK|REVIEW)-[0-9]+)"
)
CITATION_MARK_RE = re.compile(r"\[(C\d+)\]")
CITATION_ID_RE = re.compile(r"^C\d+$")
JSON_BLOCK_RE = re.compile(r"```json\s*(\[.*?\])\s*```", re.S)
SECTION_HEADING_RE = re.compile(r"(?m)^##\s+(.+?)\s*$")
LIST_ITEM_RE = re.compile(r"^(?:[-*]|\d+\.)\s+")
CASE_TAG_RE = re.compile(r"(?<![A-Za-z0-9])(?:V01|V35|V07)(?![0-9])")
ABS_PATH_RE = re.compile(r"/mnt/[a-z]/|/home/|(?<![A-Za-z])[A-Za-z]:\\")
# External-system names are assembled from fragments so this test file never
# spells them out as a single literal token.
EXTERNAL_SYSTEM_RE = re.compile("Key" + "shotvv" + "|" + "温" + "温")
SYSTEM_BOUNDARY_RE = re.compile(r"禁止|严禁|不得|不混|不做|不采用|仅收|排除|外部知识|体系边界|非本体系")


def _banned_tokens() -> list[str]:
    """Return the prohibited return-promise phrases, assembled from fragments."""
    return [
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


def _sections(text: str) -> tuple[dict[str, str], list[str]]:
    """Split markdown into ``## heading -> body`` plus the ordered heading list."""
    matches = list(SECTION_HEADING_RE.finditer(text))
    bodies: dict[str, str] = {}
    headings: list[str] = []
    for index, match in enumerate(matches):
        name = match.group(1).strip()
        headings.append(name)
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        bodies[name] = text[match.end() : end]
    return bodies, headings


def _terminology_quote_chars(path: Path) -> int:
    text = path.read_text(encoding="utf-8")
    total = 0
    for section in re.split(r"(?m)^###\s+", text)[1:]:
        for match in re.finditer(r"```json\s*(\[.*?\])\s*```", section, re.S):
            try:
                array = json.loads(match.group(1))
            except json.JSONDecodeError:
                continue
            if isinstance(array, list):
                total += sum(
                    len(item.get("quote", ""))
                    for item in array
                    if isinstance(item, dict) and isinstance(item.get("quote"), str)
                )
    return total


def _check_card(
    name: str,
    text: str,
    rid_set: set[str],
    sources: dict[str, dict],
    missing: set[str],
) -> tuple[list[str], dict]:
    errors: list[str] = []
    info = {
        "citations": 0,
        "quote_chars": 0,
        "rule_ids": set(),
        "source_ids": set(),
        "types": set(),
        "tagged": False,
    }
    stem = PurePosixPath(name).stem
    lines = text.splitlines()

    if not CASE_FILE_RE.match(stem):
        errors.append(f"{name} 文件名不符 CASE-<...>.md")
    if len(lines) < 30:
        errors.append(f"{name} 行数 {len(lines)} < 30")
    if "不构成投资建议" not in text:
        errors.append(f"{name} 缺「不构成投资建议」")
    if not lines or not (lines[0].startswith("# ") and stem in lines[0]):
        errors.append(f"{name} 首行应为 `# {stem} ...`")
    if not re.search(rf"(?m)^[-*]\s*case_id\s*:\s*{re.escape(stem)}\s*$", text):
        errors.append(f"{name} 缺 `- case_id: {stem}` 元数据行")

    sections, headings = _sections(text)
    for section in REQUIRED_SECTIONS:
        if section not in sections:
            errors.append(f"{name} 缺 ## {section}")
    duplicates = sorted({h for h in headings if headings.count(h) > 1})
    if duplicates:
        errors.append(f"{name} 二级标题重复: {duplicates}")
    if headings and headings[-1] != "引用":
        errors.append(f"{name} `## 引用` 应为最后一节（实为 {headings[-1]}）")
    ordered = [h for h in headings if h in REQUIRED_SECTIONS]
    if ordered != list(REQUIRED_SECTIONS):
        errors.append(f"{name} 二级标题顺序不符: {ordered}")

    ref_heading = re.search(r"(?m)^##\s+引用\s*$", text)
    body = text[: ref_heading.start()] if ref_heading else text

    found_rules = set(RULE_ID_RE.findall(body))
    unknown_rules = sorted(found_rules - rid_set)
    if unknown_rules:
        errors.append(f"{name} 含未知 rule_id: {unknown_rules}")
    rule_ids = set(RULE_ID_RE.findall(sections.get("对应规则", "")))
    if len(rule_ids) < 2:
        errors.append(f"{name} ## 对应规则 有效 rule_id {len(rule_ids)} < 2")
    info["rule_ids"] = rule_ids

    ref_section = sections.get("引用", "")
    blocks = JSON_BLOCK_RE.findall(ref_section)
    if len(blocks) != 1:
        errors.append(f"{name} ## 引用 应恰含 1 个 json 数组块（实得 {len(blocks)}）")
    citations: list = []
    if blocks:
        try:
            citations = json.loads(blocks[0])
        except json.JSONDecodeError as exc:
            errors.append(f"{name} 引用 JSON 解析失败: {exc}")
            citations = []
    if not isinstance(citations, list):
        errors.append(f"{name} 引用块不是 JSON 数组")
        citations = []
    if len(citations) < 3:
        errors.append(f"{name} 引用数 {len(citations)} < 3")

    citation_ids: list[str] = []
    quote_chars = 0
    for index, citation in enumerate(citations):
        if not isinstance(citation, dict):
            errors.append(f"{name} citation#{index} 非对象")
            continue
        missing_keys = [
            key
            for key in ("id", "source_id", "file", "locator", "quote")
            if not isinstance(citation.get(key), str) or not citation.get(key, "").strip()
        ]
        if missing_keys:
            errors.append(f"{name} citation#{index} 缺/空字段 {missing_keys}")
            continue
        cid = citation["id"]
        quote = citation["quote"]
        if not CITATION_ID_RE.match(cid):
            errors.append(f"{name} citation id 非法 {cid}")
        citation_ids.append(cid)
        if len(quote) > 120:
            errors.append(f"{name} {cid} quote 长度 {len(quote)} > 120")
        quote_chars += len(quote)
        sid = citation["source_id"]
        if sid in missing:
            errors.append(f"{name} {cid} 引用缺稿来源 {sid}")
            continue
        if sid not in sources:
            errors.append(f"{name} {cid} source_id 不在 manifest: {sid}")
            continue
        expected_file = PurePosixPath(str(sources[sid].get("path", ""))).name
        if citation["file"] != expected_file:
            errors.append(f"{name} {cid} file={citation['file']} 应为 {expected_file}")
        info["source_ids"].add(sid)
        info["types"].add(sources[sid].get("type"))
        info["citations"] += 1
    if len(set(citation_ids)) != len(citation_ids):
        errors.append(f"{name} citation id 重复")
    info["quote_chars"] = quote_chars

    ref_ids = set(CITATION_MARK_RE.findall(body))
    def_ids = set(citation_ids)
    unused = sorted(def_ids - ref_ids)
    undefined = sorted(ref_ids - def_ids)
    if unused:
        errors.append(f"{name} 引用 id 未在正文使用: {unused}")
    if undefined:
        errors.append(f"{name} 正文引用未定义: {undefined}")

    for section_name in ("小新神体系解读", "教训"):
        items = [
            line.strip()
            for line in sections.get(section_name, "").splitlines()
            if LIST_ITEM_RE.match(line.strip())
        ]
        if not items:
            errors.append(f"{name} ## {section_name} 缺列表项")
        for item in items:
            if not CITATION_MARK_RE.search(item):
                errors.append(f"{name} ## {section_name} 列表项缺 [Cn]: {item[:24]}")

    banned = _banned_tokens()
    for index, line in enumerate(lines):
        lineno = index + 1
        if EXTERNAL_SYSTEM_RE.search(line):
            window = "\n".join(lines[max(0, index - 1) : index + 2])
            if not SYSTEM_BOUNDARY_RE.search(window):
                errors.append(f"{name}:{lineno} 含外部体系词")
        for token in banned:
            if token in line:
                errors.append(f"{name}:{lineno} 含禁用词")
        if ABS_PATH_RE.search(line):
            errors.append(f"{name}:{lineno} 含本机绝对路径")

    info["tagged"] = bool(CASE_TAG_RE.search(lines[0] + "\n" + sections.get("场景", "")))
    return errors, info


def check_case_directory(
    case_dir: Path | str,
    rubric_path: Path | str,
    manifest_path: Path | str,
    terminology_path: Path | str | None = None,
) -> tuple[list[str], dict]:
    """Run every static case-card check and return ``(errors, stats)``."""
    errors: list[str] = []
    case_path = Path(case_dir)
    files = sorted(case_path.glob("*.md")) if case_path.is_dir() else []
    if not (3 <= len(files) <= 5):
        errors.append(f"案例卡数 {len(files)} 不在 3–5")

    rubric = json.loads(Path(rubric_path).read_text(encoding="utf-8"))
    rid_set = {
        rule.get("rule_id")
        for rule in rubric.get("rules", [])
        if isinstance(rule, dict) and isinstance(rule.get("rule_id"), str)
    }
    manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    sources = {
        source["source_id"]: source
        for source in manifest.get("sources", [])
        if isinstance(source, dict) and isinstance(source.get("source_id"), str)
    }
    missing = {
        item.get("source_id")
        for item in manifest.get("missing", [])
        if isinstance(item, dict)
    }

    stats = {
        "cards": len(files),
        "source_ids": set(),
        "types": set(),
        "rule_ids": set(),
        "citations": 0,
        "quote_chars": 0,
        "book9_citations": 0,
        "video_citations": 0,
        "tagged_cards": 0,
        "combined_chars": None,
        "per_card": [],
    }

    for path in files:
        text = path.read_text(encoding="utf-8")
        card_errors, info = _check_card(path.name, text, rid_set, sources, missing)
        errors.extend(card_errors)
        stats["source_ids"] |= info["source_ids"]
        stats["types"] |= {t for t in info["types"] if isinstance(t, str)}
        stats["rule_ids"] |= info["rule_ids"]
        stats["citations"] += info["citations"]
        stats["quote_chars"] += info["quote_chars"]
        stats["book9_citations"] += 1 if "XS-BOOK-09" in info["source_ids"] else 0
        stats["video_citations"] += 1 if "video_transcript" in info["types"] else 0
        stats["tagged_cards"] += 1 if info["tagged"] else 0
        stats["per_card"].append(
            {
                "file": path.name,
                "citations": info["citations"],
                "quote_chars": info["quote_chars"],
                "rule_ids": sorted(info["rule_ids"]),
                "source_ids": sorted(info["source_ids"]),
            }
        )

    if len(stats["source_ids"]) < 4:
        errors.append(f"案例卡引用来源数 {len(stats['source_ids'])} < 4")
    if len(stats["types"]) < 2:
        errors.append(f"案例卡引用来源类型数 {len(stats['types'])} < 2")
    if stats["book9_citations"] < 1:
        errors.append("案例卡未引用 XS-BOOK-09（课本第九章）")
    if stats["video_citations"] < 1:
        errors.append("案例卡未引用 video_transcript 来源")
    if len(stats["rule_ids"]) < 4:
        errors.append(f"案例卡 rule_id 去重数 {len(stats['rule_ids'])} < 4")
    if stats["tagged_cards"] < 2:
        errors.append(f"覆盖 V01/V35/V07 的案例卡 {stats['tagged_cards']} < 2")
    if stats["quote_chars"] > 3000:
        errors.append(f"案例卡 quote 总字符 {stats['quote_chars']} > 3000")

    if terminology_path is not None and Path(terminology_path).is_file():
        rubric_chars = sum(
            len(citation.get("quote", ""))
            for rule in rubric.get("rules", [])
            if isinstance(rule, dict)
            for citation in rule.get("citations", [])
            if isinstance(citation, dict) and isinstance(citation.get("quote"), str)
        )
        term_chars = _terminology_quote_chars(Path(terminology_path))
        stats["combined_chars"] = rubric_chars + term_chars + stats["quote_chars"]
        if stats["combined_chars"] > 12000:
            errors.append(f"公开引文合计 {stats['combined_chars']} > 12000")

    return errors, stats


# ---------------------------------------------------------------------------
# synthetic fixture (tmp_path only; never real corpus text)
# ---------------------------------------------------------------------------

SYNTHETIC_RULE_IDS = (
    [f"AF-{n}" for n in range(1, 8)]
    + [f"LQ-{n}" for n in range(1, 8)]
    + ["TIER-A+", "TIER-A-", "TIER-B"]
    + [f"IFVG-{n}" for n in range(1, 6)]
    + [f"CISD-{n}" for n in range(1, 6)]
    + [f"RISK-{n}" for n in range(1, 7)]
    + [f"REVIEW-{n}" for n in range(1, 6)]
)

SYNTHETIC_MANIFEST = {
    "sources": [
        {"source_id": "XS-BOOK-09", "type": "textbook", "path": "book/09-synthetic.md"},
        {"source_id": "XS-V01", "type": "video_transcript", "path": "transcripts/V01.md"},
        {"source_id": "XS-V35", "type": "video_transcript", "path": "transcripts/V35.md"},
        {"source_id": "XS-V07", "type": "video_transcript", "path": "transcripts/V07.md"},
    ],
    "missing": [
        {"source_id": "XS-V08", "type": "video_transcript", "path": "transcripts/V08.md"},
    ],
}


def _synthetic_citation(cid: str, source_id: str, filename: str, quote: str | None = None) -> dict:
    return {
        "id": cid,
        "source_id": source_id,
        "file": filename,
        "locator": "§合成 L1-L1",
        "quote": quote if quote is not None else f"合成引文{cid} 用于静态检查",
    }


def _synthetic_card(case_id: str, vtag: str, rule_ids: list[str], citations: list[dict]) -> str:
    head = [
        f"# {case_id} {vtag} 合成案例卡",
        "",
        f"- case_id: {case_id}",
        "- 性质：合成 fixture，仅供测试，不构成投资建议。",
        "",
        "## 场景",
        "",
        f"{vtag} 合成场景：仅用于校验静态检查函数[C1]。",
        "",
        "## 小新神体系解读",
        "",
        "- 合成解读条目一[C1]。",
        "- 合成解读条目二[C2]。",
        "",
        "## 对应规则",
        "",
    ]
    head += [f"- `{rid}`：合成规则条目。" for rid in rule_ids]
    head += ["", "## 教训", "", "- 合成教训条目[C3]。"]
    while len(head) < 14:
        head.append("")
    tail = [
        "",
        "## 引用",
        "",
        "```json",
        json.dumps(citations, ensure_ascii=False, indent=2),
        "```",
        "",
    ]
    return "\n".join(head + tail) + "\n"


def _default_synthetic_cards() -> dict[str, str]:
    book = "09-synthetic.md"
    return {
        "CASE-V01": _synthetic_card(
            "CASE-V01",
            "V01",
            ["AF-1", "AF-3"],
            [
                _synthetic_citation("C1", "XS-BOOK-09", book),
                _synthetic_citation("C2", "XS-V01", "V01.md"),
                _synthetic_citation("C3", "XS-V01", "V01.md"),
            ],
        ),
        "CASE-V35": _synthetic_card(
            "CASE-V35",
            "V35",
            ["IFVG-1", "TIER-A+"],
            [
                _synthetic_citation("C1", "XS-BOOK-09", book),
                _synthetic_citation("C2", "XS-V35", "V35.md"),
                _synthetic_citation("C3", "XS-V35", "V35.md"),
            ],
        ),
        "CASE-V07": _synthetic_card(
            "CASE-V07",
            "V07",
            ["AF-1", "CISD-3"],
            [
                _synthetic_citation("C1", "XS-BOOK-09", book),
                _synthetic_citation("C2", "XS-V07", "V07.md"),
                _synthetic_citation("C3", "XS-V07", "V07.md"),
            ],
        ),
    }


def _write_synthetic_fixture(
    root: Path, cards: dict[str, str] | None = None
) -> tuple[Path, Path, Path]:
    case_dir = root / "cases"
    case_dir.mkdir(parents=True, exist_ok=True)
    for case_id, text in (cards if cards is not None else _default_synthetic_cards()).items():
        (case_dir / f"{case_id}.md").write_text(text, encoding="utf-8")
    rubric_path = root / "a-plus-rubric.json"
    rubric_path.write_text(
        json.dumps(
            {
                "schema_version": "1.0",
                "rubric_id": "synthetic-rubric",
                "rules": [{"rule_id": rid, "claim": "合成规则"} for rid in SYNTHETIC_RULE_IDS],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    manifest_path = root / "manifest.json"
    manifest_path.write_text(
        json.dumps(SYNTHETIC_MANIFEST, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return case_dir, rubric_path, manifest_path


# ---------------------------------------------------------------------------
# real repository checks (static files only; no corpus, no CitationValidator)
# ---------------------------------------------------------------------------


def test_real_case_cards_pass_static_contract():
    errors, stats = check_case_directory(
        CASES_DIR, RUBRIC_PATH, MANIFEST_PATH, TERMINOLOGY_PATH
    )
    assert errors == [], "\n".join(errors)
    assert 3 <= stats["cards"] <= 5
    assert stats["citations"] >= 3 * stats["cards"]


def test_real_case_cards_coverage_budget_and_rule_pool():
    errors, stats = check_case_directory(
        CASES_DIR, RUBRIC_PATH, MANIFEST_PATH, TERMINOLOGY_PATH
    )
    assert errors == [], "\n".join(errors)
    assert len(stats["source_ids"]) >= 4
    assert len(stats["types"]) >= 2
    assert stats["book9_citations"] >= 1
    assert stats["video_citations"] >= 1
    assert stats["tagged_cards"] >= 2
    assert len(stats["rule_ids"]) >= 4
    assert stats["quote_chars"] <= 3000
    assert stats["combined_chars"] is not None
    assert stats["combined_chars"] <= 12000
    for card in stats["per_card"]:
        assert card["citations"] >= 3, card["file"]
        assert len(card["rule_ids"]) >= 2, card["file"]
        assert card["quote_chars"] > 0, card["file"]


def test_real_case_cards_files_and_metadata_shape():
    files = sorted(CASES_DIR.glob("*.md"))
    assert 3 <= len(files) <= 5
    pending = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    source_ids = {s["source_id"] for s in pending.get("sources", [])}
    missing_ids = {m.get("source_id") for m in pending.get("missing", [])}
    for path in files:
        text = path.read_text(encoding="utf-8")
        lines = text.splitlines()
        assert lines[0].startswith(f"# {path.stem} ")
        assert f"- case_id: {path.stem}" in text
        assert "不构成投资建议" in text
        assert len(lines) >= 30
        ref_section = text.split("## 引用", 1)[1]
        block = JSON_BLOCK_RE.search(ref_section)
        assert block is not None
        for citation in json.loads(block.group(1)):
            assert citation["source_id"] in source_ids
            assert citation["source_id"] not in missing_ids
            assert isinstance(citation["quote"], str) and citation["quote"].strip()
            assert len(citation["quote"]) <= 120


def test_real_case_cards_isolated_from_external_systems_and_prohibited_text():
    files = sorted(CASES_DIR.glob("*.md"))
    assert files
    banned = _banned_tokens()
    for path in files:
        lines = path.read_text(encoding="utf-8").splitlines()
        for index, line in enumerate(lines):
            window = "\n".join(lines[max(0, index - 1) : index + 2])
            if EXTERNAL_SYSTEM_RE.search(line):
                assert SYSTEM_BOUNDARY_RE.search(window), f"{path.name}:{index + 1}"
            for token in banned:
                assert token not in line, f"{path.name}:{index + 1}"
            assert not ABS_PATH_RE.search(line), f"{path.name}:{index + 1}"


# ---------------------------------------------------------------------------
# synthetic counterexamples (tmp_path)
# ---------------------------------------------------------------------------


def test_synthetic_valid_fixture_passes(tmp_path):
    case_dir, rubric_path, manifest_path = _write_synthetic_fixture(tmp_path)
    errors, stats = check_case_directory(case_dir, rubric_path, manifest_path)
    assert errors == [], "\n".join(errors)
    assert stats["cards"] == 3
    assert stats["book9_citations"] >= 1
    assert stats["video_citations"] >= 1
    assert stats["tagged_cards"] == 3
    assert len(stats["rule_ids"]) == 5


def test_synthetic_list_item_missing_citation_marker_fails(tmp_path):
    cards = _default_synthetic_cards()
    cards["CASE-V01"] = cards["CASE-V01"].replace(
        "- 合成教训条目[C3]。", "- 合成教训条目没有引用标记。"
    )
    case_dir, rubric_path, manifest_path = _write_synthetic_fixture(tmp_path, cards)
    errors, _ = check_case_directory(case_dir, rubric_path, manifest_path)
    assert errors
    assert any("列表项缺 [Cn]" in message for message in errors)


def test_synthetic_quote_over_120_chars_fails(tmp_path):
    cards = _default_synthetic_cards()
    long_quote = "合" * 121
    assert len(long_quote) > 120
    cards["CASE-V01"] = cards["CASE-V01"].replace("合成引文C1 用于静态检查", long_quote)
    case_dir, rubric_path, manifest_path = _write_synthetic_fixture(tmp_path, cards)
    errors, _ = check_case_directory(case_dir, rubric_path, manifest_path)
    assert errors
    assert any("120" in message for message in errors)


def test_synthetic_unknown_rule_id_fails(tmp_path):
    cards = _default_synthetic_cards()
    cards["CASE-V01"] = cards["CASE-V01"].replace(
        "## 场景\n", "## 场景\n\n合成占位提到 AF-99 作为未知规则。\n"
    )
    case_dir, rubric_path, manifest_path = _write_synthetic_fixture(tmp_path, cards)
    errors, _ = check_case_directory(case_dir, rubric_path, manifest_path)
    assert errors
    assert any("AF-99" in message and "rule_id" in message for message in errors)


def test_synthetic_citation_to_missing_source_fails(tmp_path):
    cards = _default_synthetic_cards()
    cards["CASE-V01"] = cards["CASE-V01"].replace(
        '"source_id": "XS-BOOK-09"', '"source_id": "XS-V08"', 1
    )
    case_dir, rubric_path, manifest_path = _write_synthetic_fixture(tmp_path, cards)
    errors, _ = check_case_directory(case_dir, rubric_path, manifest_path)
    assert errors
    assert any("XS-V08" in message for message in errors)


def test_synthetic_undefined_citation_reference_fails(tmp_path):
    cards = _default_synthetic_cards()
    cards["CASE-V01"] = cards["CASE-V01"].replace(
        "仅用于校验静态检查函数[C1]。", "仅用于校验静态检查函数[C1][C9]。"
    )
    case_dir, rubric_path, manifest_path = _write_synthetic_fixture(tmp_path, cards)
    errors, _ = check_case_directory(case_dir, rubric_path, manifest_path)
    assert errors
    assert any("C9" in message and "未定义" in message for message in errors)


def test_synthetic_missing_required_section_fails(tmp_path):
    cards = _default_synthetic_cards()
    cards["CASE-V35"] = cards["CASE-V35"].replace("## 教训", "## 复盘")
    case_dir, rubric_path, manifest_path = _write_synthetic_fixture(tmp_path, cards)
    errors, _ = check_case_directory(case_dir, rubric_path, manifest_path)
    assert errors
    assert any("缺 ## 教训" in message for message in errors)
