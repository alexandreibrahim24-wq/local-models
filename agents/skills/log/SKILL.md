---
name: log
description: End-of-session ritual for the local-models workspace. Captures debugging lessons, updates LEDGER.md, syncs docs and workspace-manifest.json, checks privacy/gitignore hygiene, and commits/pushes changes. Run at the end of a session or after completing a meaningful chunk of work.
---

# Log Ritual (`local-models`)

Run these checks in order at the end of a session or after finishing a chunk of work.

## 0. Capture lessons (`learn`)

Skip if the session was pure conversation or a minor edit. Otherwise follow `agents/skills/learn/SKILL.md` to append any debugging lessons, root causes, or reusable ML/tooling patterns to `LESSONS.md` (append-only). Do not commit yet; Check 4 handles git.

## 1. Update `LEDGER.md` (and lab records)

Append to `LEDGER.md` under today's `### [YYYY-MM-DD]` heading (create the heading if it does not exist yet; keep chronological order, oldest to newest):

```markdown
### [YYYY-MM-DD]

*   <High-level summary of the session's work, experiments, or decisions.>
*   **Added:**
    *   `path/to/file`: <brief purpose>
*   **Updated:**
    *   `path/to/file`: <what changed>
*   Next objective: <clear next step for the next session>
```

If experiments, benchmarks, or evals were run this session, verify that:
*   Speed/quality measurements are recorded in `results/metrics/` (`benchmark.csv`, `evals.csv`, `model-matrix.md`).
*   Any new models or launch flags are recorded in `models/registry.md`.

If the session was pure conversation with no files changed or decisions made, note that and skip to Check 4.

## 2. Sync manifest & check context drift

1.  **Manifest sync:** If any files or directories were added, removed, or renamed, run `python scripts/build_manifest.py` (or `py scripts/build_manifest.py`) so `docs/workspace-manifest.json` stays current.
2.  **Index & context drift:** Check whether any core docs are now out of date:
    *   `docs/index.md` — new documents added to `docs/`.
    *   `models/registry.md` — new models, quantizations, or launch configs.
    *   `README.md` — optimization checklist progress or major findings.
    *   `agents/AGENTS.md` — only if workspace rules, privacy rules, or core tool routing changed.
    *   For minor mechanical updates (e.g., adding a new doc to `docs/index.md`), apply directly; for strategy or rule changes, propose the specific edit for approval first.

## 3. Privacy & `.gitignore` check

Run `git status` and inspect every untracked or modified file before staging. Verify **none** of the following will be committed:
*   Model weights (`*.gguf`, `*.bin`, `*.safetensors`)
*   Raw logs (`*.log`, `results/logs/*.jsonl` unless intentionally tracked)
*   Secrets or environment files (`.env`)
*   Private or raw local datasets (`data/raw/`, personal documents)

If anything sensitive or oversized appears in `git status`, stop and flag it to the user before staging.

## 4. Save + back up

```powershell
git add -A
git commit -m "<type>: <plain one-line summary of the session>"
git pull --rebase --autostash
git push
```

*   Use conventional prefixes: `docs:`, `exp:`, `scripts:`, `skills:`, `evals:`, `fix:`, `chore:`.
*   If the push is rejected because the remote is ahead, pull with `--rebase --autostash` and retry.
*   If a merge conflict occurs, do not dump raw conflict markers—summarize both sides in plain English, propose a merged version, and apply on approval.
*   If offline or network-restricted, commit locally and note that the next `/log` (or manual `git push`) will sync to the remote.

## Report

Reply with one compact summary block:
1.  **Lessons:** added to `LESSONS.md` or skipped.
2.  **Ledger:** summary of the `LEDGER.md` entry written.
3.  **Context & Manifest:** docs updated and manifest status (`python scripts/prime_prep.py` should show `Manifest: current`).
4.  **Git & Privacy Check:** confirmed clean of weights/logs/private data, plus commit/push status.

End with: **Ready for the next `@prime`.**
