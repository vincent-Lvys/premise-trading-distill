"""CI gate, gitleaks configuration, Makefile and clean-copy smoke tests (Iteration 9).

The checks in this module are read-only against the repository: static contract
assertions on ``.github/workflows/ci.yml``, ``.gitleaks.toml`` and ``Makefile``
plus one clean-copy smoke that clones the repository into ``tmp_path``, overlays
the current pending set and runs the demo / eval-check / scan-history entries
with ``XINSHEN_CORPUS_DIR`` removed. No network access is used and no repository
file is written.
"""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import tomllib
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
CI_REL = ".github/workflows/ci.yml"
CI_PATH = REPO_ROOT / ".github" / "workflows" / "ci.yml"
GITLEAKS_REL = ".gitleaks.toml"
GITLEAKS_PATH = REPO_ROOT / GITLEAKS_REL
MAKEFILE_PATH = REPO_ROOT / "Makefile"
ITER7_RAW_DIR = REPO_ROOT / "docs" / "testing" / "ITER-20261229-07-tutor-v0-raw"

STEP_NAMES = [
    "Checkout",
    "Set up Python",
    "Install dependencies",
    "Run pytest",
    "Run schema evals",
    "Run full eval gate",
    "Clean clone demo and tests",
    "Repository hygiene and privacy scan (git ls-files)",
    "History scan (full history + n-gram fingerprints)",
    "Install gitleaks",
    "Run gitleaks",
]

DEMO_FILES = [
    "entry-review.md",
    "history-review.md",
    "refusal-out-of-scope.md",
    "separate-sources.md",
    "teach-answer.md",
]

BASELINE_TARGETS = ["demo", "demo-check", "skill-check", "test"]

EXPECTED_RECIPES = {
    "demo": [
        'PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/demo.py --out-dir "$(DEMO_OUT)"'
    ],
    "demo-check": [
        "PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/demo.py --check"
    ],
    "skill-check": [
        "PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_skill.py"
    ],
    "test": [
        "env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider"
    ],
    "eval": [
        "env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 evals/run_all.py --suite all"
    ],
    "eval-check": [
        "env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 evals/run_all.py --suite all --check evals/results/v0.1.0.json"
    ],
    "scan-history": [
        "PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 scripts/scan_history.py"
    ],
}

PHONY_LINE = ".PHONY: demo demo-check skill-check test eval eval-check scan-history"

CLEAN_CLONE_SUBSTRINGS = [
    "set -euo pipefail",
    'git clone --no-hardlinks . "$RUNNER_TEMP/clean-clone"',
    'cd "$RUNNER_TEMP/clean-clone"',
    "test ! -e data",
    'env -u XINSHEN_CORPUS_DIR make demo DEMO_OUT="$RUNNER_TEMP/demo-out"',
    "examples/demo/$f",
    "env -u XINSHEN_CORPUS_DIR make demo-check",
    "DEMO_CHECK PASS files=5",
    "env -u XINSHEN_CORPUS_DIR make test",
    'env -u XINSHEN_CORPUS_DIR PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 evals/run_all.py --suite all --out "$RUNNER_TEMP/clean-eval.json"',
    'cmp -s evals/results/v0.1.0.json "$RUNNER_TEMP/clean-eval.json"',
    'find "$RUNNER_TEMP/demo-out" -maxdepth 1 -type f',
    "wc -l",
    "-eq 5",
]

HYGIENE_TOKENS = [
    "git ls-files",
    "bad_name",
    "email_re",
    "allowed_email",
    "users.noreply.github.com",
    "cred_re",
    "possible credential",
    "SCANNED_FILES",
    "PROBLEMS",
]

GITLEAKS_INSTALL_TOKENS = [
    "set -euo pipefail",
    "8.18.4",
    "https://github.com/gitleaks/gitleaks/releases/download/v",
    "sha256sum -c",
    "tar -xzf",
]

GITLEAKS_RUN_COMMAND = (
    'detect --source . --config .gitleaks.toml --log-opts="--all" '
    "--no-banner --redact --exit-code 1"
)


def _load_ci():
    return yaml.safe_load(CI_PATH.read_text(encoding="utf-8"))


def _ci_steps(ci):
    job = (ci.get("jobs") or {}).get("test-and-hygiene") or {}
    return job.get("steps") or []


def _step_by_name(ci, name):
    for step in _ci_steps(ci):
        if isinstance(step, dict) and step.get("name") == name:
            return step
    raise AssertionError(f"CI step missing: {name!r}")


def _step_text(step):
    parts = [str(step.get("name", "")), str(step.get("uses", "")), str(step.get("run", ""))]
    with_block = step.get("with") or {}
    for key, value in with_block.items():
        parts.append(f"{key}={value}")
    return "\n".join(parts)


def _parse_makefile(text):
    lines = text.splitlines()
    recipes = {}
    for index, line in enumerate(lines):
        if (
            line.endswith(":")
            and not line.startswith("\t")
            and not line.startswith("#")
            and " " not in line[:-1]
        ):
            target = line[:-1]
            commands = []
            cursor = index + 1
            while cursor < len(lines) and lines[cursor].startswith("\t"):
                commands.append(lines[cursor][1:])
                cursor += 1
            recipes[target] = commands
    return recipes


MAKE_DIRECTORY_NOISE_RE = re.compile(
    r"^make(?:\[\d+\])?: (?:Entering|Leaving) directory "
)


def _strip_make_directory_lines(stdout):
    """Drop GNU make ``-C`` directory banner lines from captured stdout.

    GNU make prints ``make: Entering directory '...'`` and
    ``make: Leaving directory '...'`` on stdout when invoked with ``-C``.
    Those two banner lines are make noise rather than script output, so they
    are removed before the exact last-line assertions; all other lines are
    preserved unchanged.
    """
    return "\n".join(
        line
        for line in stdout.splitlines()
        if not MAKE_DIRECTORY_NOISE_RE.match(line)
    )


def _gitleaks_doc():
    return tomllib.loads(GITLEAKS_PATH.read_text(encoding="utf-8"))


def _pending_files(repo_root):
    pending = set()
    for args in (
        ["ls-files", "--cached", "--others", "--exclude-standard"],
        ["ls-files"],
    ):
        proc = subprocess.run(
            ["git", *args],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        assert proc.returncode == 0, proc.stderr[-400:]
        pending.update(line.strip() for line in proc.stdout.splitlines() if line.strip())
    return sorted(pending)


def _credential_patterns():
    return [
        re.compile("gh" + "p_" + r"[A-Za-z0-9]{20,}"),
        re.compile("gh" + "o_" + r"[A-Za-z0-9]{20,}"),
        re.compile("github" + "_pat_" + r"[A-Za-z0-9_]{20,}"),
        re.compile("sk" + "-" + r"[A-Za-z0-9]{20,}"),
        re.compile("AK" + "IA" + r"[0-9A-Z]{16}"),
        re.compile("-----" + "BEGIN" + r" [A-Z ]*" + "PRIVATE" + " KEY-----"),
        re.compile("xox" + r"[abprs]-" + r"[A-Za-z0-9-]{10,}"),
        re.compile("xsec" + "_token" + r"\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{8,}"),
    ]


def test_ci_workflow_parses_with_expected_triggers_and_permissions():
    ci = _load_ci()
    assert isinstance(ci, dict)
    assert ci.get("name") == "CI"
    on_block = ci.get("on")
    if on_block is None:
        on_block = ci.get(True)
    assert isinstance(on_block, dict)
    assert on_block["push"]["branches"] == ["main"]
    assert "pull_request" in on_block
    assert "workflow_dispatch" in on_block
    assert ci.get("permissions") == {"contents": "read"}
    assert ci.get("concurrency") == {
        "group": "ci-${{ github.ref }}",
        "cancel-in-progress": True,
    }
    jobs = ci.get("jobs") or {}
    assert sorted(jobs) == ["test-and-hygiene"]
    assert jobs["test-and-hygiene"].get("runs-on") == "ubuntu-latest"


def test_ci_step_names_and_order_match_frozen_contract():
    ci = _load_ci()
    names = [step.get("name") for step in _ci_steps(ci)]
    assert names == STEP_NAMES
    assert len(names) == 11


def test_ci_checkout_and_python_setup_contract():
    ci = _load_ci()
    checkout = _step_by_name(ci, "Checkout")
    assert checkout.get("uses") == "actions/checkout@v4"
    assert str((checkout.get("with") or {}).get("fetch-depth")) == "0"
    setup = _step_by_name(ci, "Set up Python")
    assert setup.get("uses") == "actions/setup-python@v5"
    assert str((setup.get("with") or {}).get("python-version")) == "3.12"


def test_ci_install_dependencies_and_core_steps_contract():
    ci = _load_ci()
    install_run = _step_by_name(ci, "Install dependencies").get("run", "")
    assert "python -m pip install --upgrade pip" in install_run
    assert "python -m pip install pytest PyYAML" in install_run
    assert install_run.count("pip install") == 2
    assert "python -m pytest -q" in _step_by_name(ci, "Run pytest").get("run", "")
    assert "python evals/run_all.py --suite schema" in _step_by_name(
        ci, "Run schema evals"
    ).get("run", "")


def test_ci_full_eval_gate_step_contract():
    run_text = _step_by_name(_load_ci(), "Run full eval gate").get("run", "")
    assert (
        'python evals/run_all.py --suite all --out "$RUNNER_TEMP/eval-v0.1.0.json"'
        in run_text
    )
    assert (
        'cmp -s evals/results/v0.1.0.json "$RUNNER_TEMP/eval-v0.1.0.json"' in run_text
    )
    assert (
        "ERROR: eval results differ from committed evals/results/v0.1.0.json"
        in run_text
    )
    assert "exit 1" in run_text


def test_ci_clean_clone_step_contract():
    run_text = _step_by_name(_load_ci(), "Clean clone demo and tests").get("run", "")
    for needle in CLEAN_CLONE_SUBSTRINGS:
        assert needle in run_text, f"clean clone step missing substring: {needle!r}"
    for name in DEMO_FILES:
        assert name in run_text, f"clean clone step missing demo artifact: {name}"


def test_ci_hygiene_step_retains_inline_scanner_and_compiles():
    step = _step_by_name(
        _load_ci(), "Repository hygiene and privacy scan (git ls-files)"
    )
    step_text = _step_text(step)
    for token in HYGIENE_TOKENS:
        assert token in step_text, f"hygiene step missing token: {token!r}"
    run_text = step.get("run", "")
    assert '["git", "ls-files"]' in run_text
    start = run_text.index("<<'PY'") + len("<<'PY'")
    end = run_text.index("\nPY", start)
    code = run_text[start:end]
    compile(code, "<ci-hygiene-scan>", "exec")
    assert "sys.exit(1 if problems else 0)" in code
    assert "allowed_email" in code and "users.noreply.github.com" in code


def test_ci_history_scan_and_gitleaks_steps_contract():
    ci = _load_ci()
    history_run = _step_by_name(
        ci, "History scan (full history + n-gram fingerprints)"
    ).get("run", "")
    assert "python3 scripts/scan_history.py" in history_run

    install_text = _step_text(_step_by_name(ci, "Install gitleaks"))
    for token in GITLEAKS_INSTALL_TOKENS:
        assert token in install_text, f"Install gitleaks missing token: {token!r}"
    assert "VER=8.18.4" in install_text
    assert "https://github.com/gitleaks/gitleaks/releases/download/v${VER}" in install_text
    assert "gitleaks_${VER}_linux_x64.tar.gz" in install_text
    assert "gitleaks_${VER}_checksums.txt" in install_text
    assert 'sha256sum -c -' in install_text
    assert '"$RUNNER_TEMP/gitleaks/gitleaks" version' in install_text

    run_text = _step_by_name(ci, "Run gitleaks").get("run", "")
    assert GITLEAKS_RUN_COMMAND in run_text
    assert '--log-opts="--all"' in run_text
    assert '"$RUNNER_TEMP/gitleaks/gitleaks"' in run_text
    assert "--redact" in run_text


def test_ci_forbidden_patterns_and_env_isolation():
    ci_text = CI_PATH.read_text(encoding="utf-8")
    assert "secrets." not in ci_text
    assert "${{ secrets." not in ci_text
    assert "XINSHEN_CORPUS_DIR" in ci_text
    assert ci_text.count("XINSHEN_CORPUS_DIR") == ci_text.count(
        "env -u XINSHEN_CORPUS_DIR"
    )
    assert "data/index.sqlite" not in ci_text
    assert "data/cleaned" not in ci_text

    ci = _load_ci()
    steps = _ci_steps(ci)
    other_steps = "\n".join(
        _step_text(step) for step in steps if step.get("name") != "Install gitleaks"
    )
    assert "curl " not in other_steps
    assert "wget " not in other_steps
    non_install = "\n".join(
        _step_text(step) for step in steps if step.get("name") != "Install dependencies"
    )
    assert "pip install" not in non_install

    install_run = _step_by_name(ci, "Install gitleaks").get("run", "")
    assert "curl -fsSL" in install_run
    assert install_run.count("gitleaks_${VER}_checksums.txt") >= 1


def test_gitleaks_toml_is_narrow_allowlist():
    doc = _gitleaks_doc()
    assert sorted(doc.keys()) == ["allowlist", "extend"]
    assert doc["extend"] == {"useDefault": True}
    allowlist = doc["allowlist"]
    assert sorted(allowlist.keys()) == ["description", "paths", "regexes"]
    assert isinstance(allowlist["description"], str)
    assert allowlist["description"].strip() != ""
    assert isinstance(allowlist["paths"], list) and len(allowlist["paths"]) == 1
    assert isinstance(allowlist["regexes"], list) and len(allowlist["regexes"]) == 1
    for key in ("stopwords", "commits", "regexTarget", "conditions"):
        assert key not in allowlist


def test_gitleaks_path_regex_matches_only_two_iter7_raw_logs():
    allowlist = _gitleaks_doc()["allowlist"]
    path_regex = allowlist["paths"][0]
    assert path_regex == r"docs/testing/ITER-20261229-07-tutor-v0-raw/EXTRA-(first|final)\.log$"
    compiled = re.compile(path_regex)
    prefix = "docs/testing/ITER-20261229-07-tutor-v0-raw/"
    assert compiled.search(prefix + "EXTRA-first.log")
    assert compiled.search(prefix + "EXTRA-final.log")
    for other in (
        prefix + "EXTRA-other.log",
        prefix + "EXTRA-first.log.bak",
        prefix,
        "README.md",
        "src/premise_distill/tutor/tutor.py",
        GITLEAKS_REL,
    ):
        assert not compiled.search(other), f"path regex over-matches {other!r}"


def test_gitleaks_regex_matches_exact_api_sha_digest_only():
    api_key = "api" + "_" + "sha" + "="
    token_re = re.compile(re.escape(api_key) + r"([0-9a-f]{64})")
    tokens = []
    for log_name in ("EXTRA-first.log", "EXTRA-final.log"):
        log_text = (ITER7_RAW_DIR / log_name).read_text(encoding="utf-8")
        found = token_re.findall(log_text)
        assert len(found) == 1, f"{log_name} api digest occurrences: {len(found)}"
        tokens.append(found[0])
    assert tokens[0] == tokens[1]

    allowlist = _gitleaks_doc()["allowlist"]
    secret_regex = allowlist["regexes"][0]
    assert secret_regex == "^" + tokens[0] + "$"
    compiled = re.compile(secret_regex)
    assert compiled.search(tokens[0])
    assert not compiled.search("0" * 64)
    assert not compiled.search("x" + tokens[0])
    assert not compiled.search(tokens[0] + "0")
    assert not re.search(r"[.*+]", tokens[0])

    sample = REPO_ROOT / "examples" / "reports" / "teach-sample.md"
    assert tokens[0] == hashlib.sha256(sample.read_bytes()).hexdigest()


def test_makefile_phony_demo_out_and_recipes_exact():
    text = MAKEFILE_PATH.read_text(encoding="utf-8")
    assert "\r" not in text
    assert text.endswith("\n")
    lines = text.splitlines()
    phony = [line for line in lines if line.startswith(".PHONY:")]
    assert phony == [PHONY_LINE]
    assert "DEMO_OUT ?= examples/demo" in lines
    for line in lines:
        assert not line.startswith("    "), f"space-indented line: {line!r}"
    recipes = _parse_makefile(text)
    assert list(recipes.keys()) == list(EXPECTED_RECIPES.keys())
    for target, expected in EXPECTED_RECIPES.items():
        assert recipes[target] == expected, f"recipe mismatch for {target}"
        assert len(recipes[target]) == 1


def test_makefile_baseline_recipes_match_d0cc94d():
    current = _parse_makefile(MAKEFILE_PATH.read_text(encoding="utf-8"))
    for target in BASELINE_TARGETS:
        assert current[target] == EXPECTED_RECIPES[target]
    proc = subprocess.run(
        ["git", "show", "d0cc94d:Makefile"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    if proc.returncode == 0:
        baseline = _parse_makefile(proc.stdout)
        for target in BASELINE_TARGETS:
            assert baseline[target] == EXPECTED_RECIPES[target]
            assert current[target] == baseline[target]


def test_ci_referenced_release_artifacts_exist():
    for rel in (
        "evals/run_all.py",
        "evals/results/v0.1.0.json",
        "scripts/scan_history.py",
        "scripts/demo.py",
        ".gitleaks.toml",
    ):
        assert (REPO_ROOT / rel).is_file(), f"missing CI-referenced file: {rel}"


def test_release_notes_exist_and_commands_match_contract():
    notes_path = REPO_ROOT / "docs" / "releases" / "v0.1.0.md"
    assert notes_path.is_file()
    text = notes_path.read_text(encoding="utf-8")
    assert "v0.1.0" in text
    assert "git ls-remote --tags origin v0.1.0" in text
    assert "gh release view v0.1.0" in text


def test_pyproject_release_version_and_dependencies():
    doc = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    project = doc["project"]
    assert project["name"] == "premise-trading-distill"
    assert project["version"] == "0.1.0"
    assert project["dependencies"] == []
    assert project["requires-python"] == ">=3.10"


def test_local_gitleaks_fallback_stdlib_scan_over_pending_files_is_clean():
    pending = _pending_files(REPO_ROOT)
    assert pending
    assert "tests/test_ci_release.py" in pending
    patterns = _credential_patterns()
    hits = []
    for rel in pending:
        path = REPO_ROOT / rel
        if not path.is_file():
            continue
        data = path.read_bytes()
        if b"\x00" in data[:8192]:
            continue
        text = data.decode("utf-8", errors="replace")
        for pattern in patterns:
            if pattern.search(text):
                hits.append(rel)
                break
    assert not hits, f"possible credential shapes in pending files: {hits[:10]}"


def test_clean_copy_smoke_demo_eval_check_and_history_scan(tmp_path):
    clean = tmp_path / "clean-clone"
    clone = subprocess.run(
        ["git", "clone", "--no-hardlinks", str(REPO_ROOT), str(clean)],
        cwd=str(tmp_path),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
        timeout=120,
    )
    assert clone.returncode == 0, clone.stderr[-400:]

    pending = _pending_files(REPO_ROOT)
    assert pending
    for rel in pending:
        assert not rel.startswith("data/"), f"pending set contains data path: {rel}"
        src = REPO_ROOT / rel
        if not src.is_file():
            continue
        dst = clean / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    assert not (clean / "data").exists()

    env = dict(os.environ)
    env.pop("XINSHEN_CORPUS_DIR", None)
    env["PYTHONDONTWRITEBYTECODE"] = "1"

    make_bin = shutil.which("make")
    recipes = _parse_makefile((clean / "Makefile").read_text(encoding="utf-8"))

    def run_target(target, demo_out=None, timeout=600):
        if make_bin:
            command = [make_bin, "-C", str(clean), target]
            if demo_out is not None:
                command.append("DEMO_OUT=" + str(demo_out))
        else:
            recipe = recipes[target][0]
            if demo_out is not None:
                recipe = recipe.replace("$(DEMO_OUT)", str(demo_out))
            command = ["sh", "-c", recipe]
        return subprocess.run(
            command,
            cwd=str(clean),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
            timeout=timeout,
        )

    demo_out = tmp_path / "demo-out"
    result = run_target("demo", demo_out=demo_out)
    assert result.returncode == 0, result.stdout[-400:] + result.stderr[-400:]
    demo_stdout = _strip_make_directory_lines(result.stdout)
    assert "DEMO_OK" in demo_stdout
    produced = sorted(p.name for p in demo_out.iterdir() if p.is_file())
    assert produced == sorted(DEMO_FILES)
    for name in DEMO_FILES:
        expected = (REPO_ROOT / "examples" / "demo" / name).read_bytes()
        assert (demo_out / name).read_bytes() == expected, f"artifact differs: {name}"

    result = run_target("demo-check")
    assert result.returncode == 0, result.stderr[-400:]
    assert "DEMO_CHECK PASS files=5" in _strip_make_directory_lines(result.stdout)

    result = run_target("eval-check")
    assert result.returncode == 0, result.stdout[-600:] + result.stderr[-600:]
    eval_lines = _strip_make_directory_lines(result.stdout).splitlines()
    assert eval_lines
    assert eval_lines[-1].strip() == "EVAL_CHECK PASS suites=11 suite=all"

    result = run_target("scan-history")
    assert result.returncode == 0, result.stdout[-600:] + result.stderr[-600:]
    scan_stdout = _strip_make_directory_lines(result.stdout)
    scan_lines = scan_stdout.splitlines()
    assert scan_lines
    assert scan_lines[-1].strip() == "HISTORY_SCAN PASS"
    assert "fingerprint_hits=0" in scan_stdout
