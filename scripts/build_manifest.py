"""Generate docs/workspace-manifest.json from the actual files in the repo.

The file list comes from git (tracked + untracked, minus ignored), so the
manifest cannot drift from reality. Only the one-line folder descriptions in
DESCRIPTIONS below are hand-written.

Usage:
    py scripts/build_manifest.py           # rewrite the manifest
    py scripts/build_manifest.py --check   # exit 1 if the manifest is out of date
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "docs" / "workspace-manifest.json"

# Hand-written, one line each. Folders not listed here still appear, without a description.
DESCRIPTIONS = {
    "agents": "Agent briefing (AGENTS.md) and skills",
    "agents/skills": "Reusable agent workflows; each skill is a folder with SKILL.md",
    "data": "Datasets (contents git-ignored; only folder descriptions are tracked)",
    "docs": "Strategy docs and this manifest",
    "models": "Model weights (git-ignored) and registry.md (launch configs)",
    "notebooks": "Jupyter/Colab notebooks for ML experiments",
    "results": "Lab notebook: logs (git-ignored) and metrics (CSV + matrix)",
    "scripts": "Automation: benchmark, status report, manifest, local-model chat",
    "tests": "Golden-set evals (tests/evals/*.jsonl) and their runner",
}


def repo_files():
    out = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"],
                         cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout
    return sorted({line for line in out.splitlines() if line and (ROOT / line).exists()})


def build():
    tree = {}
    for rel in repo_files():
        node = tree
        *dirs, name = rel.split("/")
        for d in dirs:
            node = node.setdefault(d + "/", {})
        node[name] = None

    def render(node, prefix):
        entry = {}
        files = sorted(k for k, v in node.items() if v is None)
        if files:
            entry["files"] = files
        dirs = {k[:-1]: render(v, f"{prefix}{k}") for k, v in sorted(node.items()) if v is not None}
        if dirs:
            entry["dirs"] = dirs
        desc = DESCRIPTIONS.get(prefix.rstrip("/"))
        if desc:
            entry = {"description": desc, **entry}
        return entry

    top = render(tree, "")
    return {"workspace_name": ROOT.name, "root_files": top.get("files", []),
            "structure": top.get("dirs", {})}


def is_current():
    try:
        return json.loads(MANIFEST.read_text(encoding="utf-8")) == build()
    except (OSError, ValueError, subprocess.CalledProcessError):
        return False


if __name__ == "__main__":
    if "--check" in sys.argv:
        ok = is_current()
        print("Manifest is current." if ok else "Manifest is STALE: run `py scripts/build_manifest.py`.")
        sys.exit(0 if ok else 1)
    MANIFEST.write_text(json.dumps(build(), indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {MANIFEST.relative_to(ROOT)}")
