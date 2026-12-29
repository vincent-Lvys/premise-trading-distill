#!/usr/bin/env python3
"""Read-only full-history scanner for the premise-trading-distill repository.

Contract: ``docs/requirements/REQ-20261229-09-eval-release.md`` §4.6.

The scanner inspects every commit reachable from any ref (metadata), every
historical blob (paths and text) and every pending file (``git ls-files
--cached --others --exclude-standard``) for:

* forbidden paths (privacy / corpus / media / personal ledger filename shape);
* non-whitelisted e-mail addresses in commit metadata or text;
* credential / private-key shapes in text;
* n-gram leakage fingerprint hits (stride-1 windows over normalized text);
* commit subjects missing the ``[ITER-`` marker.

It never writes to the repository, never touches the network and only uses the
Python standard library plus read-only ``git`` subprocesses.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

SHINGLE_CHARS = 120
HASH_PREFIX_HEX = 24
SCHEMA_VERSION = "1.0"

EXPECTED_FINGERPRINT_KEYS = sorted(
    [
        "algorithm",
        "fingerprint_count",
        "fingerprints",
        "fingerprints_sha256",
        "hash_prefix_hex",
        "normalization",
        "schema_version",
        "shingle_chars",
        "source_count",
        "stride_chars",
        "unit_count",
        "normalized_chars",
        "window_count",
    ]
)
HEX24_RE = re.compile(r"^[0-9a-f]{24}$")
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
NORMALIZE_RE = re.compile(r"[\s\u200b\u200c\u200d\ufeff]")

AT = "@"
EMAIL_RE = re.compile(
    r"[A-Za-z0-9._%+\-]+" + AT + r"[A-Za-z0-9.\-]+\.[A-Za-z]{2,}"
)

CREDENTIAL_RES = (
    re.compile(r"gh[po]_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile("-----" + "BEGIN" + r" [A-Z ]*" + "PRIVATE" + " KEY-----"),
    re.compile(r"xox[abprs]-[A-Za-z0-9-]{10,}"),
    re.compile("xsec" + "_token" + r"\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{8,}"),
)

PATH_FORBIDDEN = (
    (re.compile(r"(^|/)data(/|$)"), "data dir"),
    (re.compile(r"(^|/)\.env"), "dotenv"),
    (re.compile(r"\.(key|pem)$"), "key file"),
    (re.compile(r"(^|/)id_rsa"), "id_rsa"),
    (re.compile(r"(^|/)id_ed25519"), "id_ed25519"),
    (re.compile(r"(^|/)cookies?"), "cookie"),
    (re.compile(r"(^|/)credentials?"), "credential name"),
    (re.compile(r"(^|/)secrets?\.(json|ya?ml)$"), "secrets file"),
    (re.compile(r"(^|/)[^/]*token[^/]*(/|$)"), "token name"),
    (re.compile(r"\.(mp4|srt|wav|m4a|mp3)$"), "media file"),
    (re.compile(r"\.raw\.txt$"), "raw transcript"),
    (
        re.compile(
            r"(^|/)(transcripts|"
            + "transcripts"
            + "_fixed"
            + r"|transcripts_zh|discord|notion|corpus|cleaned)/"
        ),
        "corpus dir",
    ),
    (re.compile(r"\.(sqlite|db)$"), "db file"),
    (re.compile(AT), "at sign"),
    (re.compile("XinShen" + "Trades_课本"), "corpus filename"),
)
LEDGER_RE = re.compile(r"(^|/)(trades?|ledger|交割单)[^/]*$", re.IGNORECASE)


class ScanError(Exception):
    """Error carrying a frozen ``ERROR: <code>: <detail>`` prefix."""

    def __init__(self, code: str, detail: str) -> None:
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail


def email_ok(addr: str) -> bool:
    return addr == "git" + AT + "github.com" or addr.endswith(AT + "users.noreply.github.com")


def forbidden_path_reason(path: str):
    for rx, label in PATH_FORBIDDEN:
        if rx.search(path):
            return label
    if path.startswith("tests/fixtures/synthetic/"):
        return None
    if LEDGER_RE.search(path):
        return "personal ledger filename"
    return None


def _git(repo_root: Path, args: list, input_bytes: bytes | None = None) -> subprocess.CompletedProcess:
    cmd = ["git", "-c", "core.quotePath=false", "-C", str(repo_root)] + args
    try:
        return subprocess.run(cmd, input=input_bytes, capture_output=True, timeout=600)
    except FileNotFoundError as exc:
        raise ScanError("git_error", "git executable not found") from exc
    except subprocess.TimeoutExpired as exc:
        raise ScanError("git_error", f"git command timed out: {args[0]}") from exc


def _resolve_repo(repo_arg) -> Path:
    if repo_arg is None:
        try:
            proc = subprocess.run(
                ["git", "-c", "core.quotePath=false", "rev-parse", "--show-toplevel"],
                capture_output=True,
                timeout=60,
            )
        except (FileNotFoundError, subprocess.TimeoutExpired) as exc:
            raise ScanError("git_repo_not_found", "cannot run git in the current directory") from exc
        if proc.returncode != 0:
            raise ScanError("git_repo_not_found", "current directory is not inside a git repository")
        return Path(proc.stdout.decode("utf-8", errors="replace").strip())
    candidate = Path(repo_arg)
    if not candidate.is_dir():
        raise ScanError("git_repo_not_found", "repository path does not exist")
    proc = _git(candidate, ["rev-parse", "--show-toplevel"])
    if proc.returncode != 0:
        raise ScanError("git_repo_not_found", "path is not inside a git repository")
    top = proc.stdout.decode("utf-8", errors="replace").strip()
    if not top:
        raise ScanError("git_repo_not_found", "repository path has no work tree")
    return Path(top)


def load_fingerprints(path: Path) -> list:
    if not path.is_file():
        raise ScanError("fingerprints_missing", f"fingerprint file not found: {path.name}")
    try:
        raw = path.read_bytes().decode("utf-8")
        doc = json.loads(raw)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ScanError("fingerprints_invalid", f"cannot parse fingerprint file: {exc}") from exc
    if not isinstance(doc, dict):
        raise ScanError("fingerprints_invalid", "fingerprint document must be an object")
    if sorted(doc.keys()) != EXPECTED_FINGERPRINT_KEYS:
        raise ScanError("fingerprints_invalid", "fingerprint document keys do not match the frozen schema")
    if doc.get("schema_version") != SCHEMA_VERSION:
        raise ScanError("fingerprints_invalid", "unsupported schema_version")
    if doc.get("algorithm") != "sha256":
        raise ScanError("fingerprints_invalid", "algorithm must be sha256")
    if doc.get("normalization") != "remove_whitespace_and_zero_width":
        raise ScanError("fingerprints_invalid", "unexpected normalization")
    if doc.get("shingle_chars") != SHINGLE_CHARS or doc.get("stride_chars") != 96:
        raise ScanError("fingerprints_invalid", "unexpected shingle_chars/stride_chars")
    if doc.get("hash_prefix_hex") != HASH_PREFIX_HEX:
        raise ScanError("fingerprints_invalid", "unexpected hash_prefix_hex")
    for key in ("source_count", "unit_count", "normalized_chars", "window_count"):
        value = doc.get(key)
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            raise ScanError("fingerprints_invalid", f"{key} must be a non-negative integer")
    fps = doc.get("fingerprints")
    if not isinstance(fps, list):
        raise ScanError("fingerprints_invalid", "fingerprints must be a list")
    count = doc.get("fingerprint_count")
    if not isinstance(count, int) or isinstance(count, bool) or count != len(fps):
        raise ScanError("fingerprints_invalid", "fingerprint_count does not match fingerprints length")
    if not fps:
        raise ScanError("fingerprints_invalid", "fingerprints must not be empty")
    for idx, token in enumerate(fps):
        if not isinstance(token, str) or not HEX24_RE.fullmatch(token):
            raise ScanError("fingerprints_invalid", f"fingerprints[{idx}] is not 24 lowercase hex")
        if idx and fps[idx - 1] >= token:
            raise ScanError("fingerprints_invalid", "fingerprints must be strictly ascending and unique")
    recorded_sha = doc.get("fingerprints_sha256")
    if not isinstance(recorded_sha, str) or not HEX64_RE.fullmatch(recorded_sha):
        raise ScanError("fingerprints_invalid", "fingerprints_sha256 is not 64 lowercase hex")
    recomputed = hashlib.sha256("\n".join(fps).encode("ascii")).hexdigest()
    if recorded_sha != recomputed:
        raise ScanError("fingerprints_invalid", "fingerprints_sha256 does not match recomputed value")
    return fps


def scan_fingerprint_windows(text: str, fingerprint_set: set) -> int:
    """Count stride-1 windows (length 120) whose hash prefix is in the set."""
    if not fingerprint_set:
        return 0
    normalized = NORMALIZE_RE.sub("", text)
    if len(normalized) < SHINGLE_CHARS:
        return 0
    hits = 0
    digest = hashlib.sha256
    last_start = len(normalized) - SHINGLE_CHARS
    for start in range(0, last_start + 1):
        window = normalized[start : start + SHINGLE_CHARS]
        token = digest(window.encode("utf-8")).hexdigest()[:HASH_PREFIX_HEX]
        if token in fingerprint_set:
            hits += 1
    return hits


def _email_hits(text: str) -> bool:
    for match in EMAIL_RE.finditer(text):
        if not email_ok(match.group(0)):
            return True
    return False


def _credential_hit(text: str) -> bool:
    for rx in CREDENTIAL_RES:
        if rx.search(text):
            return True
    return False


def _read_commit_metadata(repo_root: Path) -> list:
    proc = _git(repo_root, ["rev-list", "--all"])
    if proc.returncode != 0:
        raise ScanError("git_error", "git rev-list --all failed")
    shas = sorted(set(proc.stdout.decode("utf-8", errors="replace").split()))
    commits = []
    fmt = "%H%x1f%an%x1f%ae%x1f%cn%x1f%ce%x1f%B"
    for sha in shas:
        show = _git(repo_root, ["show", "-s", "--no-patch", "--format=" + fmt, sha])
        if show.returncode != 0:
            raise ScanError("git_error", f"git show failed for commit {sha[:12]}")
        text = show.stdout.decode("utf-8", errors="replace")
        parts = text.split("\x1f", 5)
        if len(parts) != 6:
            raise ScanError("git_error", f"unexpected commit format for {sha[:12]}")
        full_sha, author_name, author_email, committer_name, committer_email, body = parts
        if full_sha.strip() != sha:
            raise ScanError("git_error", f"commit hash mismatch for {sha[:12]}")
        commits.append(
            {
                "sha": sha,
                "an": author_name,
                "ae": author_email,
                "cn": committer_name,
                "ce": committer_email,
                "body": body,
            }
        )
    return commits


def _read_history_blobs(repo_root: Path) -> tuple:
    proc = _git(repo_root, ["rev-list", "--objects", "--all"])
    if proc.returncode != 0:
        raise ScanError("git_error", "git rev-list --objects --all failed")
    rows = []
    for line in proc.stdout.decode("utf-8", errors="replace").splitlines():
        if not line.strip():
            continue
        sha, _, path = line.partition(" ")
        rows.append((sha, path))

    unique_shas = list(dict.fromkeys(sha for sha, _ in rows))
    if not unique_shas:
        return [], {}
    check = _git(
        repo_root,
        ["cat-file", "--batch-check=%(objecttype) %(objectname)"],
        input_bytes=("\n".join(unique_shas) + "\n").encode("utf-8"),
    )
    if check.returncode != 0:
        raise ScanError("git_error", "git cat-file --batch-check failed")
    types = {}
    for line in check.stdout.decode("utf-8", errors="replace").splitlines():
        bits = line.split()
        if len(bits) == 2:
            types[bits[1]] = bits[0]
    blob_rows = [(sha, path) for sha, path in rows if types.get(sha) == "blob"]
    blob_shas = list(dict.fromkeys(sha for sha, _ in blob_rows))
    if not blob_shas:
        return blob_rows, {}
    batch = _git(
        repo_root,
        ["cat-file", "--batch"],
        input_bytes=("\n".join(blob_shas) + "\n").encode("utf-8"),
    )
    if batch.returncode != 0:
        raise ScanError("git_error", "git cat-file --batch failed")
    data = batch.stdout
    contents = {}
    pos = 0
    total = len(data)
    for sha in blob_shas:
        newline = data.find(b"\n", pos)
        if newline < 0:
            raise ScanError("git_error", "truncated git cat-file --batch output")
        header = data[pos:newline].decode("utf-8", errors="replace").split()
        if len(header) == 2 and header[1] == "missing":
            raise ScanError("git_error", f"blob object missing: {sha[:12]}")
        if len(header) != 3 or header[1] != "blob":
            raise ScanError("git_error", f"unexpected cat-file header for {sha[:12]}")
        size = int(header[2])
        start = newline + 1
        end = start + size
        if end > total:
            raise ScanError("git_error", "truncated blob content")
        contents[sha] = data[start:end]
        pos = end + 1
    return blob_rows, contents


def _read_current_files(repo_root: Path) -> list:
    proc = _git(repo_root, ["ls-files", "--cached", "--others", "--exclude-standard", "--full-name"])
    if proc.returncode != 0:
        raise ScanError("git_error", "git ls-files failed")
    paths = sorted(
        {
            rel
            for rel in proc.stdout.decode("utf-8", errors="replace").splitlines()
            if rel and (repo_root / rel).is_file()
        }
    )
    return paths


def _is_binary(data: bytes) -> bool:
    return b"\x00" in data[:8192]


def run_scan(repo_root: Path, fingerprint_list: list) -> dict:
    fingerprint_set = set(fingerprint_list)
    violations = []
    seen = set()

    def add_violation(kind: str, ref: str) -> None:
        key = (kind, ref)
        if key not in seen:
            seen.add(key)
            violations.append({"kind": kind, "ref": ref})

    counters = {
        "commits": 0,
        "blobs_total": 0,
        "blobs_scanned": 0,
        "blobs_skipped_binary": 0,
        "paths_scanned": 0,
        "current_files_scanned": 0,
        "fingerprint_hits": 0,
        "path_violations": 0,
        "email_violations": 0,
        "credential_violations": 0,
        "commit_message_violations": 0,
    }

    # 1. Commit metadata.
    commits = _read_commit_metadata(repo_root)
    counters["commits"] = len(commits)
    for commit in commits:
        sha = commit["sha"]
        ref = "commit:" + sha[:12]
        hit = False
        for field in (commit["an"], commit["ae"], commit["cn"], commit["ce"], commit["body"]):
            if _email_hits(field):
                hit = True
        if not email_ok(commit["ae"].strip()) or not email_ok(commit["ce"].strip()):
            hit = True
        if hit:
            counters["email_violations"] += 1
            add_violation("email", ref)
        subject = next((line for line in commit["body"].splitlines() if line.strip()), "")
        if "[ITER-" not in subject:
            counters["commit_message_violations"] += 1
            add_violation("commit_message", ref)

    # 2. Historical blobs.
    blob_rows, contents = _read_history_blobs(repo_root)
    blob_shas = list(dict.fromkeys(sha for sha, _ in blob_rows))
    counters["blobs_total"] = len(blob_shas)
    blob_paths = sorted({path for _, path in blob_rows if path})
    counters["paths_scanned"] = len(blob_paths)
    for sha, path in sorted(blob_rows, key=lambda item: (item[1], item[0])):
        if not path:
            continue
        reason = forbidden_path_reason(path)
        if reason:
            counters["path_violations"] += 1
            add_violation("path", "blob:" + sha[:12] + " " + path)

    sha_to_path = {}
    for sha, path in blob_rows:
        if sha not in sha_to_path or (path and not sha_to_path[sha]):
            sha_to_path[sha] = path

    for sha in sorted(blob_shas):
        content = contents.get(sha, b"")
        path = sha_to_path.get(sha, "")
        ref = "blob:" + sha[:12] + (" " + path if path else "")
        if _is_binary(content):
            counters["blobs_skipped_binary"] += 1
            continue
        counters["blobs_scanned"] += 1
        text = content.decode("utf-8", errors="replace")
        if _email_hits(text):
            counters["email_violations"] += 1
            add_violation("email", ref)
        if _credential_hit(text):
            counters["credential_violations"] += 1
            add_violation("credential", ref)
        hits = scan_fingerprint_windows(text, fingerprint_set)
        if hits:
            counters["fingerprint_hits"] += hits
            add_violation("fingerprint", ref)

    # 3. Current pending files.
    for rel in _read_current_files(repo_root):
        reason = forbidden_path_reason(rel)
        if reason:
            counters["path_violations"] += 1
            add_violation("path", "file:" + rel)
        try:
            data = (repo_root / rel).read_bytes()
        except OSError as exc:
            raise ScanError("git_error", f"cannot read file {rel}: {exc}") from exc
        if _is_binary(data):
            counters["blobs_skipped_binary"] += 1
            continue
        counters["current_files_scanned"] += 1
        text = data.decode("utf-8", errors="replace")
        ref = "file:" + rel
        if _email_hits(text):
            counters["email_violations"] += 1
            add_violation("email", ref)
        if _credential_hit(text):
            counters["credential_violations"] += 1
            add_violation("credential", ref)
        hits = scan_fingerprint_windows(text, fingerprint_set)
        if hits:
            counters["fingerprint_hits"] += hits
            add_violation("fingerprint", ref)

    violations.sort(key=lambda item: (item["kind"], item["ref"]))
    total_violations = (
        counters["fingerprint_hits"]
        + counters["path_violations"]
        + counters["email_violations"]
        + counters["credential_violations"]
        + counters["commit_message_violations"]
    )
    ok = (
        total_violations == 0
        and counters["commits"] >= 1
        and len(fingerprint_list) > 0
    )
    result = {
        "schema_version": SCHEMA_VERSION,
        "ok": bool(ok),
        "commits": counters["commits"],
        "blobs_total": counters["blobs_total"],
        "blobs_scanned": counters["blobs_scanned"],
        "blobs_skipped_binary": counters["blobs_skipped_binary"],
        "paths_scanned": counters["paths_scanned"],
        "current_files_scanned": counters["current_files_scanned"],
        "fingerprints_loaded": len(fingerprint_list),
        "fingerprint_hits": counters["fingerprint_hits"],
        "path_violations": counters["path_violations"],
        "email_violations": counters["email_violations"],
        "credential_violations": counters["credential_violations"],
        "commit_message_violations": counters["commit_message_violations"],
        "violations": violations,
    }
    return result


def summary_line(doc: dict) -> str:
    return (
        "HISTORY_SCAN"
        f" commits={doc['commits']}"
        f" blobs={doc['blobs_scanned']}"
        f" blobs_skipped={doc['blobs_skipped_binary']}"
        f" paths={doc['paths_scanned']}"
        f" current_files={doc['current_files_scanned']}"
        f" fingerprints={doc['fingerprints_loaded']}"
        f" fingerprint_hits={doc['fingerprint_hits']}"
        f" path_violations={doc['path_violations']}"
        f" email_violations={doc['email_violations']}"
        f" credential_violations={doc['credential_violations']}"
        f" commit_message_violations={doc['commit_message_violations']}"
    )


class _ArgumentParser(argparse.ArgumentParser):
    def error(self, message):  # type: ignore[override]
        print(f"ERROR: bad_argument: {message}", file=sys.stderr)
        raise SystemExit(2)


def _build_parser() -> argparse.ArgumentParser:
    parser = _ArgumentParser(
        prog="scan_history.py",
        description=(
            "Read-only full-history scan: commit metadata, every historical blob "
            "and pending files, checked for forbidden paths, e-mails, credentials, "
            "n-gram leakage fingerprints and missing [ITER- commit tags."
        ),
    )
    parser.add_argument("--repo", default=None, metavar="PATH", help="repository path (default: current git toplevel)")
    parser.add_argument(
        "--fingerprints",
        default=None,
        metavar="PATH",
        help="fingerprint JSON (default: <repo>/knowledge/corpus_fingerprints.json)",
    )
    parser.add_argument("--json", action="store_true", help="print a single canonical JSON object instead of text")
    parser.add_argument(
        "--max-list",
        type=int,
        default=20,
        metavar="N",
        help="maximum number of VIOLATION lines / violations entries to list (default: 20)",
    )
    return parser


def main(argv=None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        if args.max_list < 0:
            raise ScanError("bad_argument", "--max-list must be non-negative")
        repo_root = _resolve_repo(args.repo)
        fp_path = (
            Path(args.fingerprints)
            if args.fingerprints
            else repo_root / "knowledge" / "corpus_fingerprints.json"
        )
        fingerprint_list = load_fingerprints(fp_path)
        doc = run_scan(repo_root, fingerprint_list)
        ok = doc["ok"]
        total = (
            doc["fingerprint_hits"]
            + doc["path_violations"]
            + doc["email_violations"]
            + doc["credential_violations"]
            + doc["commit_message_violations"]
        )
        if args.json:
            sys.stdout.write(json.dumps(doc, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
            return 0 if ok else 1
        for item in doc["violations"][: args.max_list]:
            print(f"VIOLATION {item['kind']} {item['ref']}")
        print(summary_line(doc))
        if ok:
            print("HISTORY_SCAN PASS")
            return 0
        print(f"HISTORY_SCAN FAIL violations={total}")
        return 1
    except ScanError as exc:
        print(f"ERROR: {exc.code}: {exc.detail}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
