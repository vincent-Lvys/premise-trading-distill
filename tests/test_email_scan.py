"""Personal email and credential shape scan over all git-tracked text files.

中文说明：扫描全仓库追踪文本文件，要求个人邮箱与凭据形状 0 命中。
The regexes are assembled from fragments at runtime so this source file never
contains a literal address or credential-shaped token; only git-at-github and
addresses ending in users.noreply.github.com are allowed.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
AT = chr(64)

EMAIL_RE = re.compile(
    r"[A-Za-z0-9._%+-]+" + re.escape(AT) + r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
)
CRED_RE = re.compile(
    "|".join(
        [
            "gh" + "p_" + r"[A-Za-z0-9]{20,}",
            "github" + "_pat_" + r"[A-Za-z0-9_]{20,}",
            "-----BEGIN " + r"[A-Z ]+PRIVATE " + "KEY-----",
            "AK" + "IA" + r"[0-9A-Z]{16}",
            "sk" + "-" + r"[A-Za-z0-9]{20,}",
        ]
    )
)
ALLOWED_EXACT = {"git" + AT + "github.com"}
ALLOWED_SUFFIX = "users.noreply.github.com"


def scan_text(text: str) -> list[tuple[int, str, str]]:
    hits: list[tuple[int, str, str]] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for match in EMAIL_RE.finditer(line):
            address = match.group(0)
            if address in ALLOWED_EXACT or address.endswith(ALLOWED_SUFFIX):
                continue
            hits.append((lineno, "email", address))
        if CRED_RE.search(line):
            hits.append((lineno, "credential", "<redacted>"))
    return hits


def tracked_files() -> list[str]:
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


def test_tracked_text_files_have_zero_email_and_credential_hits():
    hits = []
    for rel in tracked_files():
        path = REPO_ROOT / rel
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for lineno, kind, detail in scan_text(text):
            hits.append(f"{rel}:{lineno}:{kind}:{detail}")
    assert not hits, "privacy scan hits: " + "; ".join(hits[:20])


def test_scanner_detects_constructed_samples():
    sample_email = "someone" + AT + "sample" + ".example"
    sample_cred = "gh" + "p_" + "A" * 36
    assert scan_text(sample_email)
    assert scan_text(sample_cred)
    assert not scan_text("git" + AT + "github.com")
    assert not scan_text("42958499+vincent-Lvys" + AT + ALLOWED_SUFFIX)
