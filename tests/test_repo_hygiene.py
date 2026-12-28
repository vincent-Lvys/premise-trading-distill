"""Repository hygiene tests: tracked files must not include private or raw corpus paths.

The checks inspect only the git index through ``git ls-files``; when git is not
initialized yet (early bootstrap) or the index is empty, they pass vacuously.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SYNTHETIC_DIR = REPO_ROOT / "tests" / "fixtures" / "synthetic"
AT_SIGN = chr(64)

FORBIDDEN_PATH_PATTERNS = [
    re.compile(r"(^|/)data(/|$)"),
    re.compile(r"(^|/)\.env"),
    re.compile(r"\.(key|pem)$"),
    re.compile(r"(^|/)id_rsa"),
    re.compile(r"(^|/)id_ed25519"),
    re.compile(r"(^|/)cookies?"),
    re.compile(r"(^|/)credentials?"),
    re.compile(r"(^|/)secrets?\.(json|ya?ml)$"),
    re.compile(r"(^|/)[^/]*token[^/]*(/|$)"),
    re.compile(r"\.(mp4|srt|wav|m4a|mp3)$"),
    re.compile(r"\.raw\.txt$"),
    re.compile(
        r"(^|/)(transcripts|transcripts_fixed|transcripts_zh|discord|notion|corpus|cleaned)/"
    ),
    re.compile(r"\.(sqlite|db)$"),
]

PERSONAL_LEDGER_PATTERN = re.compile(r"(^|/)(trades?|ledger|交割单)[^/]*$", re.IGNORECASE)


def _git_tracked_files() -> list[str]:
    """Return files in the git index; empty when git is not initialized yet."""
    try:
        proc = subprocess.run(
            ["git", "ls-files"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
    except FileNotFoundError:
        return []
    if proc.returncode != 0:
        return []
    return [line.strip() for line in proc.stdout.splitlines() if line.strip()]


def test_git_ls_files_excludes_data_directory_secrets_and_media():
    tracked = _git_tracked_files()
    hits = []
    for path in tracked:
        for pattern in FORBIDDEN_PATH_PATTERNS:
            if pattern.search(path):
                hits.append(f"{path} (pattern {pattern.pattern})")
                break
    assert not hits, "forbidden tracked paths: " + "; ".join(hits)


def test_git_ls_files_excludes_personal_ledger_filenames():
    tracked = _git_tracked_files()
    hits = []
    for path in tracked:
        if path.startswith("tests/fixtures/synthetic/"):
            continue
        if PERSONAL_LEDGER_PATTERN.search(path):
            hits.append(path)
    assert not hits, f"personal ledger-like tracked files: {hits}"


def test_git_ls_files_excludes_at_sign_filenames():
    tracked = _git_tracked_files()
    hits = [path for path in tracked if AT_SIGN in path]
    assert not hits, f"tracked filenames containing an at-sign: {hits}"


def test_synthetic_fixture_present_and_free_of_corpus_paths():
    data_files = []
    if SYNTHETIC_DIR.is_dir():
        data_files = [
            p
            for p in SYNTHETIC_DIR.rglob("*")
            if p.is_file() and p.suffix.lower() in {".csv", ".json", ".jsonl", ".yaml", ".yml"}
        ]
    assert data_files, "no synthetic data file found"
    forbidden_tokens = ["XinShen" + "Trades", "/mnt/" + "e/", AT_SIGN]
    for path in SYNTHETIC_DIR.rglob("*"):
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for token in forbidden_tokens:
            assert token not in text, f"{path.name} contains forbidden token"
