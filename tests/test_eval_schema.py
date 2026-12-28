"""Schema and eval-runner smoke tests (Iteration 0)."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_DIR = REPO_ROOT / "evals" / "schema"
RUN_ALL = REPO_ROOT / "evals" / "run_all.py"


def test_schema_dir_has_case_and_suite_schemas():
    files = sorted(SCHEMA_DIR.glob("*.json"))
    assert len(files) >= 2, f"expected >= 2 schema files, got {files}"
    names = [p.name.lower() for p in files]
    assert any("case" in name for name in names), names
    assert any("suite" in name for name in names), names


def test_each_schema_is_valid_json_with_dollar_schema():
    files = sorted(SCHEMA_DIR.glob("*.json"))
    assert files
    for path in files:
        doc = json.loads(path.read_text(encoding="utf-8"))
        assert isinstance(doc, dict), path.name
        assert isinstance(doc.get("$schema"), str) and doc["$schema"], path.name
        assert doc["$schema"].startswith("https://json-schema.org/"), path.name
        assert doc.get("type") == "object", path.name
        props = doc.get("properties")
        assert isinstance(props, dict) and props, path.name
        required = doc.get("required", [])
        assert isinstance(required, list), path.name
        missing = [key for key in required if key not in props]
        assert not missing, f"{path.name}: required keys missing from properties: {missing}"


def test_run_all_schema_suite_exits_zero():
    proc = subprocess.run(
        [sys.executable, str(RUN_ALL), "--suite", "schema"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "schema" in proc.stdout.lower()


def test_run_all_unknown_suite_is_rejected():
    proc = subprocess.run(
        [sys.executable, str(RUN_ALL), "--suite", "not-a-real-suite"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert proc.returncode != 0
    assert "error" in (proc.stdout + proc.stderr).lower()


def test_eval_sources_avoid_network_and_corpus_tokens():
    corpus_token = "XinShen" + "Trades"
    banned_network = ["req" + "uests", "url" + "lib", "ht" + "tpx", "soc" + "ket"]
    sources = [RUN_ALL, *sorted(SCHEMA_DIR.glob("*.json"))]
    for path in sources:
        text = path.read_text(encoding="utf-8")
        assert corpus_token not in text, f"corpus path token in {path.name}"
        if path == RUN_ALL:
            for token in banned_network:
                pattern = r"\b" + re.escape(token) + r"\b"
                assert not re.search(pattern, text), token
