"""Compact workspace status report for the `prime` ritual.

Prints a short, fixed-format report (branch, git sync state, uncommitted
files, recently modified files). Read-only except for `git fetch`.

Usage:
    py scripts/prime_prep.py            # text report (default)
    py scripts/prime_prep.py --json     # same data as JSON
    py scripts/prime_prep.py --no-fetch # skip `git fetch` (offline)
"""

import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RECENT_MINS = 60
MAX_LISTED = 15


def git(*args, timeout=20):
    """Run a git command in the workspace root. Returns (ok, stdout)."""
    try:
        r = subprocess.run(
            ["git", *args], cwd=ROOT, capture_output=True, text=True,
            timeout=timeout, encoding="utf-8", errors="replace",
        )
        return r.returncode == 0, r.stdout.rstrip("\n")
    except (OSError, subprocess.TimeoutExpired):
        return False, ""


def sync_state(fetch=True):
    """Describe how the local branch relates to its upstream."""
    if fetch:
        ok, _ = git("fetch", "--quiet", timeout=30)
        if not ok:
            fetch_note = " (fetch failed; remote state may be out of date)"
        else:
            fetch_note = ""
    else:
        fetch_note = " (fetch skipped)"

    ok, counts = git("rev-list", "--left-right", "--count", "HEAD...@{u}")
    if not ok:
        return "No upstream branch configured." + fetch_note
    ahead, behind = (int(n) for n in counts.split())
    if ahead == 0 and behind == 0:
        return "Git up-to-date." + fetch_note
    parts = []
    if behind:
        parts.append(f"{behind} commit(s) behind remote (user should pull)")
    if ahead:
        parts.append(f"{ahead} commit(s) not pushed")
    return "; ".join(parts) + "." + fetch_note


def uncommitted():
    """Files with uncommitted changes (modified, staged, or untracked)."""
    ok, out = git("status", "--porcelain")
    if not ok:
        return []
    return [line[3:].strip().strip('"') for line in out.splitlines() if line.strip()]


def recently_changed(mins=RECENT_MINS):
    """Non-ignored files (tracked or untracked) modified within `mins` minutes."""
    ok, out = git("ls-files", "--cached", "--others", "--exclude-standard")
    if not ok:
        return []
    cutoff = time.time() - mins * 60
    recent = []
    for rel in out.splitlines():
        try:
            if (ROOT / rel).stat().st_mtime >= cutoff:
                recent.append(rel)
        except OSError:  # deleted or unreadable
            continue
    return sorted(set(recent))


def manifest_state():
    """Say whether docs/workspace-manifest.json matches the files on disk."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    try:
        import build_manifest
        return "current" if build_manifest.is_current() else "STALE (run `py scripts/build_manifest.py`)"
    except Exception:
        return "unknown"


def build_report(fetch=True):
    _, branch = git("rev-parse", "--abbrev-ref", "HEAD")
    return {
        "workspace": ROOT.name,
        "branch": branch or "unknown",
        "sync": sync_state(fetch),
        "manifest": manifest_state(),
        "uncommitted": uncommitted(),
        "recently_changed": recently_changed(),
    }


def fmt_list(items):
    if not items:
        return "none"
    shown = ", ".join(items[:MAX_LISTED])
    extra = len(items) - MAX_LISTED
    return shown + (f" (+{extra} more)" if extra > 0 else "")


if __name__ == "__main__":
    report = build_report(fetch="--no-fetch" not in sys.argv)
    if "--json" in sys.argv:
        print(json.dumps(report))
    else:
        print(f"Workspace: {report['workspace']} (branch: {report['branch']})")
        print(f"Sync: {report['sync']}")
        print(f"Manifest: {report['manifest']}")
        print(f"Uncommitted ({len(report['uncommitted'])}): {fmt_list(report['uncommitted'])}")
        print(f"Active <{RECENT_MINS} min ({len(report['recently_changed'])}): {fmt_list(report['recently_changed'])}")
