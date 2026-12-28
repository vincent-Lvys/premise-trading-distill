#!/usr/bin/env python3
"""Evaluation runner skeleton for the premise-trading-distill repository.

Iteration 0 ships the schema self-check only; later iterations add retrieval,
citation, refusal and workflow suites. The runner uses the Python standard
library only and never touches corpus data or the network.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_DIR = REPO_ROOT / "evals" / "schema"

VALID_TYPES = {"object", "array", "string", "number", "integer", "boolean", "null"}


def _load_schema_files():
    if not SCHEMA_DIR.is_dir():
        return [], [f"schema directory missing: {SCHEMA_DIR.relative_to(REPO_ROOT)}"]
    files = sorted(SCHEMA_DIR.glob("*.json"))
    return files, []


def _check_refs(node, base_dir, errors, filename):
    if isinstance(node, dict):
        ref = node.get("$ref")
        if isinstance(ref, str) and not ref.startswith("#") and "://" not in ref:
            target = base_dir / ref
            if not target.is_file():
                errors.append(f"{filename}: unresolved $ref target: {ref}")
        for value in node.values():
            _check_refs(value, base_dir, errors, filename)
    elif isinstance(node, list):
        for item in node:
            _check_refs(item, base_dir, errors, filename)


def _validate_schema_doc(path, doc, errors):
    name = path.name
    if not isinstance(doc, dict):
        errors.append(f"{name}: top-level JSON value must be an object")
        return
    meta = doc.get("$schema")
    if not isinstance(meta, str) or not meta.strip():
        errors.append(f"{name}: missing $schema")
    elif not meta.startswith("https://json-schema.org/"):
        errors.append(f"{name}: $schema is not a json-schema.org URL: {meta}")
    if doc.get("type") != "object":
        errors.append(f"{name}: top-level type must be 'object'")
    props = doc.get("properties")
    if not isinstance(props, dict) or not props:
        errors.append(f"{name}: properties must be a non-empty object")
        props = {}
    else:
        for key, value in props.items():
            if not isinstance(value, dict):
                errors.append(f"{name}: property '{key}' must be an object")
            elif "type" in value and value["type"] not in VALID_TYPES:
                errors.append(f"{name}: property '{key}' has unknown type {value['type']!r}")
    required = doc.get("required")
    if required is not None:
        if not isinstance(required, list) or not all(isinstance(x, str) for x in required):
            errors.append(f"{name}: required must be a list of strings")
        else:
            for key in required:
                if key not in props:
                    errors.append(f"{name}: required key '{key}' is not declared in properties")
    lower = name.lower()
    if "case" in lower:
        for key in ("id", "input", "expected"):
            if key not in props:
                errors.append(f"{name}: case schema missing property '{key}'")
    if "suite" in lower:
        for key in ("name", "version", "cases"):
            if key not in props:
                errors.append(f"{name}: suite schema missing property '{key}'")
        cases = props.get("cases")
        if isinstance(cases, dict) and cases.get("type") != "array":
            errors.append(f"{name}: cases property must be an array")
    _check_refs(doc, path.parent, errors, name)


def run_schema_suite():
    files, errors = _load_schema_files()
    if len(files) < 2:
        errors.append(f"schema files found: {len(files)} (< 2 required)")
    names = [p.name.lower() for p in files]
    if not any("case" in n for n in names):
        errors.append("no schema file with 'case' in its name")
    if not any("suite" in n for n in names):
        errors.append("no schema file with 'suite' in its name")
    for path in files:
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            errors.append(f"{path.name}: invalid JSON: {exc}")
            continue
        _validate_schema_doc(path, doc, errors)
    print("suite: schema")
    print("schema_dir:", SCHEMA_DIR.relative_to(REPO_ROOT).as_posix())
    print("schema_files:", [p.name for p in files])
    if errors:
        print("schema_errors:", errors)
        return 1
    print(f"schema self-check OK ({len(files)} files)")
    return 0


SUITES = {
    "schema": run_schema_suite,
}


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Run evaluation suites (Iteration 0: schema self-check skeleton)."
    )
    parser.add_argument(
        "--suite",
        required=True,
        choices=sorted(SUITES),
        help="Name of the evaluation suite to run.",
    )
    args = parser.parse_args(argv)
    runner = SUITES[args.suite]
    return runner()


if __name__ == "__main__":
    sys.exit(main())
