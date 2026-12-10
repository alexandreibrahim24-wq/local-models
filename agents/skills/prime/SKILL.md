---
name: prime
description: Catch up on the local-models workspace at the start of a session. Runs
  a status script, loads the agent briefing, ledger and manifest, then reports git
  sync state, uncommitted files and recent activity. Use when the user says "prime",
  "@prime", or asks for the workspace status.
---

# Prime Ritual

Run the steps in order. Do not modify, commit, pull or delete anything.

## 1. Status script
Run `py scripts/prime_prep.py` (use bash, powershell, or cmd).
It prints five lines: Workspace, Sync, Manifest, Uncommitted, Active. Keep that output for the report.

## 2. Load context (read silently, do not echo)
1. `agents/AGENTS.md`: behavioral constraints.
2. `LEDGER.md`: project timeline. Note the last entry and any pending tasks.
3. `docs/workspace-manifest.json`: directory topology.

## 3. Report
Reply with exactly:
1. **Workspace Summary:** one line, using the latest LEDGER entry.
2. **Sync Status:** the Sync, Manifest and Uncommitted lines from the script. If anything is uncommitted, the branch is behind, or the manifest is STALE, tell the user (do not act on it).
3. **Active Files:** the Active line from the script.
4. **Ready.**
