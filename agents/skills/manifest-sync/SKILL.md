---
name: manifest-sync
description: Synchronize docs/workspace-manifest.json with the repository's current file system structure using scripts/build_manifest.py and verify related directory index docs.
---

# Manifest Sync

`docs/workspace-manifest.json` is the generated topology map used by `@prime` and local models for low-token navigation. **Never hand-edit `docs/workspace-manifest.json`.**

## Procedure

1. **Check for drift:**
   * Run `python scripts/build_manifest.py --check` (or `python scripts/prime_prep.py` to check whether `Manifest: STALE`).
   * If already current and no files changed, report `Manifest: current` and stop.

2. **Regenerate the manifest:**
   * Run `python scripts/build_manifest.py`.

3. **Verify the diff & hygiene:**
   * Run `git diff docs/workspace-manifest.json` and review all added/removed entries.
   * Confirm no git-ignored artifacts (`.gguf`, `.bin`, `.safetensors`, `.env`, raw logs, or private data) appear in the manifest. If any do, update `.gitignore` before continuing.

4. **Check directory index docs (optional quick check):**
   * If files were added or removed in `docs/`, `scripts/`, or `tests/evals/`, check whether `docs/index.md`, `scripts/scripts.md`, or `tests/tests.md` should be updated to match.

5. **Confirm sync:**
   * Re-run `python scripts/build_manifest.py --check` (or `python scripts/prime_prep.py`) and verify `Manifest: current`.

## Completion Check

Reply with a short confirmation listing:
* Added/removed paths reflected in `docs/workspace-manifest.json`.
* Final verification status (`Manifest: current`).
