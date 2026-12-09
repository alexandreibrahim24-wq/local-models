# Prime Ritual

## Phase 1: Automated Synchronization
1. **Run Preparation Script:** Execute `python scripts/prime_prep.py`.
2. **Git Sync:** Run `git pull --rebase --autostash`.
3. **Deterministic Cleanup:**
   - **If `stale_files` is NOT empty:** List them in the report with a message urging the user to commit them.
   - **If `recently_changed` is NOT empty:** List them in the report and **do not** modify them.

## Phase 2: Context Loading
1. **Load `agents/AGENTS.md`** (Behavioral constraints).
2. **Load `LEDGER.md`** (Project timeline).
3. **Load `docs/workspace-manifest.json`** (Directory topology).

## Phase 3: Report
Provide a concise report:
1. **Workspace Summary:** (One line)
2. **Sync Status:** (e.g., "Git up-to-date." or "2 files uncomitted from previous session: <`1st file name`>, <`2nd file name`>)
3. **Active Files:** (List files touched < 1hr ago)
4. **"Ready."**
