"""Tests for the leakage fingerprint builder and the full-history scanner (Iteration 9).

Covers ``scripts/build_leakage_fingerprints.py`` (shingle/sha256 fingerprint
generation, ``--out`` / ``--check`` round-trip, error codes) and
``scripts/scan_history.py`` (read-only ``git rev-list`` history scan,
``fingerprint_hits``, ``violations``, ``--json``, ``--max-list``, error codes),
plus the committed ``knowledge/corpus_fingerprints.json``.

Only the standard library and pytest are used; every temporary file lives
under ``tmp_path``; the real repository is only read, never written.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
SCAN = REPO_ROOT / "scripts" / "scan_history.py"
BUILD = REPO_ROOT / "scripts" / "build_leakage_fingerprints.py"
FINGERPRINTS = REPO_ROOT / "knowledge" / "corpus_fingerprints.json"

AT = chr(64)
MOUNT = "/" + "mnt" + "/"
LOCAL_PATH_RE = re.compile(
    re.escape(MOUNT) + r"[A-Za-z]/|/(?:home|Users)/[A-Za-z0-9._-]+/|(?<![A-Za-z])[A-Za-z]:\\"
)
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+" + AT + r"[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
CORPUS_TOKENS = ["XinShen" + "Trades", "transcripts" + "_fixed", "discord" + "_xinshen"]

FP_KEYS = sorted(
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

JSON_KEYS = sorted(
    [
        "schema_version",
        "ok",
        "commits",
        "blobs_total",
        "blobs_scanned",
        "blobs_skipped_binary",
        "paths_scanned",
        "current_files_scanned",
        "fingerprints_loaded",
        "fingerprint_hits",
        "path_violations",
        "email_violations",
        "credential_violations",
        "commit_message_violations",
        "violations",
    ]
)

NORMALIZE_RE = re.compile(r"[\s\u200b\u200c\u200d\ufeff]")
# 240 non-periodic chars: two distinct 120-char shingle windows at stride 96.
SYNTH_BODY = "abcd1234" * 15 + "wxyz9876" * 15


def _env(corpus=None):
    env = {key: value for key, value in os.environ.items() if key != "XINSHEN_CORPUS_DIR"}
    env["PYTHONPATH"] = str(SRC_DIR) + (
        os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else ""
    )
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if corpus is not None:
        env["XINSHEN_CORPUS_DIR"] = corpus
    return env


def _run(args, *, env=None, timeout=900, cwd=None):
    return subprocess.run(
        [sys.executable] + list(args),
        cwd=str(cwd if cwd is not None else REPO_ROOT),
        env=env if env is not None else _env(),
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=timeout,
    )


def _git(repo, args):
    return subprocess.run(
        ["git", "-C", str(repo)] + list(args),
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=120,
    )


def _init_repo(repo):
    """Create a tiny throw-away git repository under tmp_path."""
    repo.mkdir(parents=True, exist_ok=True)
    assert subprocess.run(
        ["git", "init", "-q", str(repo)], capture_output=True, text=True
    ).returncode == 0
    assert _git(repo, ["config", "user.name", "Synthetic Tester"]).returncode == 0
    assert _git(repo, ["config", "user.email", "git" + AT + "github.com"]).returncode == 0
    assert _git(repo, ["config", "commit.gpgsign", "false"]).returncode == 0


def _commit(repo, message):
    add = _git(repo, ["add", "-A"])
    assert add.returncode == 0, add.stderr
    commit = _git(repo, ["commit", "-q", "-m", message])
    assert commit.returncode == 0, commit.stderr
    return _git(repo, ["rev-parse", "HEAD"]).stdout.strip()


def _make_synthetic_fingerprints(tmp_path, body):
    """Build a real fingerprint document over a synthetic two-window corpus."""
    corpus = tmp_path / "corpus"
    corpus.mkdir()
    (corpus / "unit.txt").write_text(body, encoding="utf-8")
    manifest = {
        "sources": [
            {"source_id": "XS-V01", "type": "video_transcript", "path": "unit.txt"}
        ]
    }
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    fp_path = tmp_path / "fingerprints.json"
    proc = _run(
        [
            str(BUILD),
            "--corpus-root",
            str(corpus),
            "--manifest",
            str(manifest_path),
            "--out",
            str(fp_path),
            "--summary",
        ]
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    return corpus, manifest_path, fp_path


def _shingle_windows(body, shingle=120, stride=96):
    normalized = NORMALIZE_RE.sub("", body)
    windows = []
    for start in range(0, max(0, len(normalized) - shingle + 1), stride):
        windows.append(normalized[start : start + shingle])
    return windows


# ---------------------------------------------------------------------------
# Committed fingerprint file
# ---------------------------------------------------------------------------


def test_fingerprints_file_canonical_and_keys():
    raw = FINGERPRINTS.read_text(encoding="utf-8")
    doc = json.loads(raw)
    canon = json.dumps(doc, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
    assert raw == canon
    assert sorted(doc.keys()) == FP_KEYS
    assert doc["algorithm"] == "sha256"
    assert doc["schema_version"] == "1.0"
    assert doc["normalization"] == "remove_whitespace_and_zero_width"
    assert doc["hash_prefix_hex"] == 24
    assert doc["shingle_chars"] == 120
    assert doc["stride_chars"] == 96


def test_fingerprints_stats_and_sha256():
    raw_bytes = FINGERPRINTS.read_bytes()
    doc = json.loads(raw_bytes.decode("utf-8"))
    assert doc["source_count"] == 109
    assert doc["unit_count"] == 18960
    assert doc["normalized_chars"] == 1132971
    assert doc["window_count"] == 8624
    assert doc["fingerprint_count"] == 8494
    fps = doc["fingerprints"]
    assert isinstance(fps, list) and len(fps) == 8494
    assert doc["fingerprint_count"] == len(fps)
    assert all(re.fullmatch(r"[0-9a-f]{24}", token) for token in fps)
    assert all(fps[i] < fps[i + 1] for i in range(len(fps) - 1))
    assert len(set(fps)) == len(fps)
    assert hashlib.sha256("\n".join(fps).encode("ascii")).hexdigest() == doc["fingerprints_sha256"]
    assert doc["fingerprints_sha256"] == "d1b4c83725e31b1e3a60a75cf4f6f474a7f97536adc94f377a87a905bd9a01fd"
    assert 150000 <= len(raw_bytes) <= 300000


def test_fingerprints_hash_only_no_plaintext_or_paths():
    raw = FINGERPRINTS.read_text(encoding="utf-8")
    assert re.search(r"[\u4e00-\u9fff]", raw) is None
    for token in CORPUS_TOKENS:
        assert token not in raw
    assert LOCAL_PATH_RE.search(raw) is None
    for match in EMAIL_RE.finditer(raw):
        addr = match.group(0)
        assert addr == "git" + AT + "github.com" or addr.endswith(
            AT + "users.noreply.github.com"
        )


# ---------------------------------------------------------------------------
# scripts/build_leakage_fingerprints.py
# ---------------------------------------------------------------------------


def test_build_script_help_lists_flags():
    proc = _run([str(BUILD), "--help"])
    assert proc.returncode == 0
    text = proc.stdout + proc.stderr
    for flag in ["--corpus-root", "--manifest", "--out", "--check", "--summary"]:
        assert flag in text


def test_build_script_corpus_unset_is_bad_environment():
    proc = _run([str(BUILD), "--check", "knowledge/corpus_fingerprints.json"])
    assert proc.returncode == 2
    assert "ERROR: corpus_root_missing" in proc.stderr


def test_build_script_requires_out_or_check(tmp_path):
    proc = _run([str(BUILD), "--corpus-root", str(tmp_path)])
    assert proc.returncode == 2
    assert "ERROR: bad_argument" in proc.stderr
    proc2 = _run(
        [
            str(BUILD),
            "--corpus-root",
            str(tmp_path),
            "--out",
            str(tmp_path / "a.json"),
            "--check",
            str(tmp_path / "a.json"),
        ]
    )
    assert proc2.returncode == 2
    assert "ERROR: bad_argument" in proc2.stderr


def test_build_script_synthetic_roundtrip(tmp_path):
    body = SYNTH_BODY  # 240 chars -> exactly two 120-char shingle windows at stride 96
    corpus, manifest, fp_path = _make_synthetic_fingerprints(tmp_path, body)
    raw = fp_path.read_bytes()
    doc = json.loads(raw.decode("utf-8"))
    assert doc["source_count"] == 1
    assert doc["unit_count"] == 1
    assert doc["normalized_chars"] == 240
    assert doc["window_count"] == 2
    assert doc["fingerprint_count"] == 2
    windows = _shingle_windows(body)
    expected = sorted(
        hashlib.sha256(w.encode("utf-8")).hexdigest()[:24] for w in windows
    )
    assert doc["fingerprints"] == expected
    assert doc["fingerprints_sha256"] == hashlib.sha256(
        "\n".join(expected).encode("ascii")
    ).hexdigest()
    canon = json.dumps(doc, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
    assert raw == canon.encode("utf-8")

    again = _run(
        [
            str(BUILD),
            "--corpus-root",
            str(corpus),
            "--manifest",
            str(manifest),
            "--out",
            str(tmp_path / "again.json"),
        ]
    )
    assert again.returncode == 0
    assert (tmp_path / "again.json").read_bytes() == raw

    check = _run(
        [
            str(BUILD),
            "--corpus-root",
            str(corpus),
            "--manifest",
            str(manifest),
            "--check",
            str(fp_path),
        ]
    )
    assert check.returncode == 0, check.stdout + check.stderr
    assert (
        "FINGERPRINTS_CHECK PASS fingerprints=2 sha256=" + doc["fingerprints_sha256"]
        in check.stdout
    )


def test_build_script_summary_and_normalization(tmp_path):
    body = ("xy " * 80) + "\u200b" + "zz"  # whitespace and zero-width are removed
    corpus, manifest, fp_path = _make_synthetic_fingerprints(tmp_path, body)
    normalized = NORMALIZE_RE.sub("", body)
    proc = _run(
        [
            str(BUILD),
            "--corpus-root",
            str(corpus),
            "--manifest",
            str(manifest),
            "--check",
            str(fp_path),
        ]
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert ("fingerprints=" in proc.stdout) and ("sha256=" in proc.stdout)
    out = _run(
        [
            str(BUILD),
            "--corpus-root",
            str(corpus),
            "--manifest",
            str(manifest),
            "--out",
            str(tmp_path / "fp2.json"),
            "--summary",
        ]
    )
    assert out.returncode == 0
    expected_windows = len(_shingle_windows(body))
    assert (
        "chars=%d windows=%d" % (len(normalized), expected_windows)
    ) in out.stdout
    assert "FINGERPRINTS OK sources=1 units=1" in out.stdout


def test_build_script_tampered_check_fails(tmp_path):
    body = SYNTH_BODY
    corpus, manifest, fp_path = _make_synthetic_fingerprints(tmp_path, body)
    doc = json.loads(fp_path.read_text(encoding="utf-8"))
    doc["fingerprints_sha256"] = "0" * 64
    bad = tmp_path / "tampered.json"
    bad.write_text(
        json.dumps(doc, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    proc = _run(
        [
            str(BUILD),
            "--corpus-root",
            str(corpus),
            "--manifest",
            str(manifest),
            "--check",
            str(bad),
        ]
    )
    assert proc.returncode == 1
    assert "ERR FINGERPRINTS_CHECK:" in proc.stdout
    assert "FINGERPRINTS_CHECK FAIL" in proc.stdout
    assert body not in proc.stdout


def test_build_script_error_codes(tmp_path):
    corpus, manifest, _ = _make_synthetic_fingerprints(tmp_path, SYNTH_BODY)
    missing_dir = tmp_path / "does-not-exist"
    proc = _run([str(BUILD), "--corpus-root", str(missing_dir), "--out", str(tmp_path / "x.json")])
    assert proc.returncode == 2
    assert "ERROR: corpus_root_invalid" in proc.stderr

    not_a_dir = tmp_path / "plain.txt"
    not_a_dir.write_text("x", encoding="utf-8")
    proc = _run([str(BUILD), "--corpus-root", str(not_a_dir), "--out", str(tmp_path / "x.json")])
    assert proc.returncode == 2
    assert "ERROR: corpus_root_invalid" in proc.stderr

    proc = _run(
        [
            str(BUILD),
            "--corpus-root",
            str(corpus),
            "--manifest",
            str(tmp_path / "no-manifest.json"),
            "--out",
            str(tmp_path / "x.json"),
        ]
    )
    assert proc.returncode == 2
    assert "ERROR: manifest_invalid" in proc.stderr

    bad_manifest = tmp_path / "bad-manifest.json"
    bad_manifest.write_text(
        json.dumps(
            {
                "sources": [
                    {"source_id": "XS-V09", "type": "video_transcript", "path": "absent.txt"}
                ]
            }
        ),
        encoding="utf-8",
    )
    proc = _run(
        [
            str(BUILD),
            "--corpus-root",
            str(corpus),
            "--manifest",
            str(bad_manifest),
            "--out",
            str(tmp_path / "x.json"),
        ]
    )
    assert proc.returncode == 2
    assert "ERROR: source_file_missing: XS-V09" in proc.stderr


def test_build_script_committed_check_or_corpus_unset():
    corpus = os.environ.get("XINSHEN_CORPUS_DIR", "")
    if corpus and os.path.isdir(corpus):
        proc = _run(
            [str(BUILD), "--corpus-root", corpus, "--check", "knowledge/corpus_fingerprints.json"],
            timeout=1200,
        )
        assert proc.returncode == 0, proc.stdout[-200:] + proc.stderr[-200:]
        assert "FINGERPRINTS_CHECK PASS fingerprints=8494 sha256=" in proc.stdout
        return
    # No corpus available: the child (with XINSHEN_CORPUS_DIR removed) must
    # report the frozen corpus_root_missing error.
    proc = _run([str(BUILD), "--check", "knowledge/corpus_fingerprints.json"])
    assert proc.returncode == 2
    assert "ERROR: corpus_root_missing" in proc.stderr


# ---------------------------------------------------------------------------
# scripts/scan_history.py: real repository scan
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def real_scan():
    proc = _run([str(SCAN)], timeout=1200)
    return proc


@pytest.fixture(scope="module")
def real_json():
    proc = _run([str(SCAN), "--json"], timeout=1200)
    return proc


def test_scan_history_help_flags():
    proc = _run([str(SCAN), "--help"])
    assert proc.returncode == 0
    text = proc.stdout + proc.stderr
    for flag in ["--repo", "--fingerprints", "--json", "--max-list"]:
        assert flag in text


def test_scan_history_real_repo_passes(real_scan):
    assert real_scan.returncode == 0, real_scan.stderr
    lines = [line for line in real_scan.stdout.splitlines() if line.strip()]
    assert lines[-1] == "HISTORY_SCAN PASS"
    summary = next(
        line for line in lines if line.startswith("HISTORY_SCAN commits=")
    )
    pat = (
        r"^HISTORY_SCAN commits=\d+ blobs=\d+ blobs_skipped=\d+ paths=\d+ current_files=\d+ "
        r"fingerprints=\d+ fingerprint_hits=\d+ path_violations=\d+ email_violations=\d+ "
        r"credential_violations=\d+ commit_message_violations=\d+$"
    )
    assert re.match(pat, summary), summary
    tokens = dict(re.findall(r"(\w+)=(\d+)", summary))
    assert int(tokens["commits"]) >= 30
    assert int(tokens["blobs"]) >= 250
    assert int(tokens["paths"]) >= 250
    assert int(tokens["current_files"]) >= 250
    assert tokens["fingerprints"] == "8494"
    for key in [
        "fingerprint_hits",
        "path_violations",
        "email_violations",
        "credential_violations",
        "commit_message_violations",
    ]:
        assert tokens[key] == "0", key


def test_scan_history_real_repo_json_canonical(real_json):
    assert real_json.returncode == 0, real_json.stderr
    assert "HISTORY_SCAN" not in real_json.stdout
    doc = json.loads(real_json.stdout)
    assert sorted(doc.keys()) == JSON_KEYS
    assert doc["schema_version"] == "1.0"
    assert doc["ok"] is True
    assert doc["fingerprints_loaded"] == 8494
    assert doc["fingerprint_hits"] == 0
    for key in [
        "path_violations",
        "email_violations",
        "credential_violations",
        "commit_message_violations",
    ]:
        assert doc[key] == 0, key
    assert doc["violations"] == []
    assert doc["commits"] >= 30
    assert real_json.stdout == json.dumps(doc, ensure_ascii=False, sort_keys=True, indent=2) + "\n"


def test_scan_history_error_code_repo_not_found(tmp_path):
    proc = _run([str(SCAN), "--repo", str(tmp_path / "no-such-repo")])
    assert proc.returncode == 2
    assert "ERROR: git_repo_not_found" in proc.stderr


def test_scan_history_error_code_fingerprints_missing(tmp_path):
    proc = _run([str(SCAN), "--fingerprints", str(tmp_path / "no-fp.json")])
    assert proc.returncode == 2
    assert "ERROR: fingerprints_missing" in proc.stderr


def test_scan_history_error_code_fingerprints_invalid(tmp_path):
    bad = tmp_path / "bad-fp.json"
    bad.write_text("{}\n", encoding="utf-8")
    proc = _run([str(SCAN), "--fingerprints", str(bad)])
    assert proc.returncode == 2
    assert "ERROR: fingerprints_invalid" in proc.stderr


def test_scan_history_negative_max_list_rejected():
    proc = _run([str(SCAN), "--max-list", "-1"])
    assert proc.returncode == 2
    assert "ERROR: bad_argument" in proc.stderr


# ---------------------------------------------------------------------------
# scripts/scan_history.py: synthetic throw-away repositories
# ---------------------------------------------------------------------------


def test_scan_history_clean_tmp_repo_passes(tmp_path):
    body = SYNTH_BODY
    _, _, fp_path = _make_synthetic_fingerprints(tmp_path, body)
    repo = tmp_path / "repo"
    _init_repo(repo)
    (repo / "notes.md").write_text("hello synthetic world\n", encoding="utf-8")
    _commit(repo, "[ITER-test] clean synthetic repo")
    proc = _run([str(SCAN), "--repo", str(repo), "--fingerprints", str(fp_path)])
    assert proc.returncode == 0, proc.stdout + proc.stderr
    lines = [line for line in proc.stdout.splitlines() if line.strip()]
    assert lines[-1] == "HISTORY_SCAN PASS"
    tokens = dict(re.findall(r"(\w+)=(\d+)", lines[-2]))
    assert tokens["commits"] == "1"
    assert tokens["fingerprint_hits"] == "0"
    assert tokens["commit_message_violations"] == "0"
    assert tokens["fingerprints"] == "2"

    as_json = _run([str(SCAN), "--repo", str(repo), "--fingerprints", str(fp_path), "--json"])
    assert as_json.returncode == 0
    doc = json.loads(as_json.stdout)
    assert doc["ok"] is True
    assert doc["violations"] == []
    assert doc["fingerprints_loaded"] == 2


def test_scan_history_detects_fingerprint_hit(tmp_path):
    body = SYNTH_BODY
    _, _, fp_path = _make_synthetic_fingerprints(tmp_path, body)
    leak_window = body[96:216]  # exactly the second 120-char shingle window
    repo = tmp_path / "repo"
    _init_repo(repo)
    (repo / "leak.md").write_text("# copied\n" + leak_window + "\n", encoding="utf-8")
    _commit(repo, "[ITER-test] leaky synthetic repo")
    proc = _run([str(SCAN), "--repo", str(repo), "--fingerprints", str(fp_path)])
    assert proc.returncode == 1
    lines = proc.stdout.splitlines()
    assert lines[-1].startswith("HISTORY_SCAN FAIL violations=")
    assert any(line.startswith("VIOLATION fingerprint ") for line in lines)
    summary = dict(re.findall(r"(\w+)=(\d+)", next(l for l in lines if l.startswith("HISTORY_SCAN commits="))))
    assert int(summary["fingerprint_hits"]) >= 1

    as_json = _run([str(SCAN), "--repo", str(repo), "--fingerprints", str(fp_path), "--json"])
    assert as_json.returncode == 1
    doc = json.loads(as_json.stdout)
    assert doc["ok"] is False
    assert doc["fingerprint_hits"] >= 1
    assert any(item["kind"] == "fingerprint" for item in doc["violations"])


def test_scan_history_detects_commit_message_violation(tmp_path):
    body = SYNTH_BODY
    _, _, fp_path = _make_synthetic_fingerprints(tmp_path, body)
    repo = tmp_path / "repo"
    _init_repo(repo)
    (repo / "notes.md").write_text("clean text\n", encoding="utf-8")
    _commit(repo, "plain subject without the required marker")
    proc = _run([str(SCAN), "--repo", str(repo), "--fingerprints", str(fp_path)])
    assert proc.returncode == 1
    lines = proc.stdout.splitlines()
    assert any(line.startswith("VIOLATION commit_message ") for line in lines)
    tokens = dict(re.findall(r"(\w+)=(\d+)", next(l for l in lines if l.startswith("HISTORY_SCAN commits="))))
    assert tokens["commit_message_violations"] == "1"
    assert lines[-1] == "HISTORY_SCAN FAIL violations=1"


def test_scan_history_detects_path_email_credential_violations(tmp_path):
    body = SYNTH_BODY
    _, _, fp_path = _make_synthetic_fingerprints(tmp_path, body)
    repo = tmp_path / "repo"
    _init_repo(repo)
    (repo / "data").mkdir()
    (repo / "data" / "secret.txt").write_text("payload\n", encoding="utf-8")
    email_text = "contact: " + "analyst" + AT + "example.org\n"
    (repo / "contacts.txt").write_text(email_text, encoding="utf-8")
    credential_text = "token=" + "sk-" + "A" * 30 + "\n"
    (repo / "creds.txt").write_text(credential_text, encoding="utf-8")
    _commit(repo, "[ITER-test] violating synthetic repo")
    proc = _run([str(SCAN), "--repo", str(repo), "--fingerprints", str(fp_path)])
    assert proc.returncode == 1
    lines = proc.stdout.splitlines()
    kinds = {line.split()[1] for line in lines if line.startswith("VIOLATION ")}
    assert {"path", "email", "credential"}.issubset(kinds)
    tokens = dict(re.findall(r"(\w+)=(\d+)", next(l for l in lines if l.startswith("HISTORY_SCAN commits="))))
    assert int(tokens["path_violations"]) >= 1
    assert int(tokens["email_violations"]) >= 1
    assert int(tokens["credential_violations"]) >= 1

    as_json = _run([str(SCAN), "--repo", str(repo), "--fingerprints", str(fp_path), "--json"])
    assert as_json.returncode == 1
    doc = json.loads(as_json.stdout)
    assert doc["ok"] is False
    assert doc["path_violations"] >= 1
    assert doc["email_violations"] >= 1
    assert doc["credential_violations"] >= 1
    assert isinstance(doc["violations"], list) and doc["violations"]
    assert all(sorted(item.keys()) == ["kind", "ref"] for item in doc["violations"])
    assert all(
        isinstance(item["kind"], str) and isinstance(item["ref"], str)
        for item in doc["violations"]
    )


def test_scan_history_detects_history_blob_not_only_current_tree(tmp_path):
    body = SYNTH_BODY
    _, _, fp_path = _make_synthetic_fingerprints(tmp_path, body)
    repo = tmp_path / "repo"
    _init_repo(repo)
    leak = body[0:120]
    (repo / "old.md").write_text(leak + "\n", encoding="utf-8")
    _commit(repo, "[ITER-test] first commit with leak")
    (repo / "old.md").write_text("cleaned now\n", encoding="utf-8")
    _commit(repo, "[ITER-test] remove leak from working tree")
    proc = _run([str(SCAN), "--repo", str(repo), "--fingerprints", str(fp_path)])
    assert proc.returncode == 1
    lines = proc.stdout.splitlines()
    tokens = dict(re.findall(r"(\w+)=(\d+)", next(l for l in lines if l.startswith("HISTORY_SCAN commits="))))
    assert tokens["commits"] == "2"
    assert int(tokens["fingerprint_hits"]) >= 1
    assert any(line.startswith("VIOLATION fingerprint blob:") for line in lines)


def test_scan_history_max_list_limits_violation_lines(tmp_path):
    body = SYNTH_BODY
    _, _, fp_path = _make_synthetic_fingerprints(tmp_path, body)
    repo = tmp_path / "repo"
    _init_repo(repo)
    (repo / "a.txt").write_text("write to " + "one" + AT + "example.org\n", encoding="utf-8")
    (repo / "b.txt").write_text("write to " + "two" + AT + "example.org\n", encoding="utf-8")
    _commit(repo, "[ITER-test] two email violations")
    one = _run([str(SCAN), "--repo", str(repo), "--fingerprints", str(fp_path), "--max-list", "1"])
    assert one.returncode == 1
    violation_lines = [line for line in one.stdout.splitlines() if line.startswith("VIOLATION ")]
    assert len(violation_lines) == 1

    full = _run([str(SCAN), "--repo", str(repo), "--fingerprints", str(fp_path), "--json"])
    assert full.returncode == 1
    doc = json.loads(full.stdout)
    assert doc["email_violations"] >= 2
    assert len(doc["violations"]) >= 2


def test_scan_history_repo_inside_git_but_not_root(tmp_path):
    # A non-git directory passed via --repo must raise git_repo_not_found; a
    # plain directory that is not inside any repository works for that check.
    plain = tmp_path / "plain-dir"
    plain.mkdir()
    proc = _run([str(SCAN), "--repo", str(plain)])
    assert proc.returncode == 2
    assert "ERROR: git_repo_not_found" in proc.stderr


def test_scan_history_json_keys_are_frozen(tmp_path):
    body = SYNTH_BODY
    _, _, fp_path = _make_synthetic_fingerprints(tmp_path, body)
    repo = tmp_path / "repo"
    _init_repo(repo)
    (repo / "notes.md").write_text("hello\n", encoding="utf-8")
    _commit(repo, "[ITER-test] json keys")
    proc = _run([str(SCAN), "--repo", str(repo), "--fingerprints", str(fp_path), "--json"])
    assert proc.returncode == 0
    doc = json.loads(proc.stdout)
    assert sorted(doc.keys()) == JSON_KEYS
    again = _run([str(SCAN), "--repo", str(repo), "--fingerprints", str(fp_path), "--json"])
    assert again.stdout == proc.stdout
