# Project Ledger

This file serves as a chronological log of all development work, experiments, and milestones achieved within this workspace.

## 📅 Progress Log

*Use this section to document daily activities, findings, and decisions.*

### [2027-12-04]
*   Creation and initialization of workspace and repository.
*   Chose `Gemma-4-26B-A4B-it-qat-GGUF:UD-Q4_K_XL` as the main assitant model.
*   Workspace planning and goal-setting completed.

### [2027-12-05]
*   Added a full structure for the workspace, with all necessary subfolders.
*   Created `agents/AGENTS.md` as the main file to load the "brain" of this workspace.

### [2026-12-07]
*   Initialized workspace documentation structure.
*   Created context files for all subdirectories.
*   Added `LEDGER.md` reference to `agents/AGENTS.md`.
*   Created `docs/workspace-mainifest.json`, a condensed context file for the directory.
*   Started on the first batch of scripts for workspace operational efficiency (from `scripts`: `benchmark.py`, `fetch_context.py`, `run_inference.ps1`, and `unsloth_cli.ps1`).
*   `fetch_context.py` is a very light RAG script for less processing time when figuring out context upon inference.
*   `unsloth_cli.ps1` is a configured script to run and chat to harnessed, but limited, models through Powershell without a coding agent layer.

### [2026-12-09]
*   Created `@prime` skill to catch up in workspace and load the agent's "brain". Skill is not perfect, and models execute incorrect commands through Unsloth.
*   Added `agents/skills/prime/SKILL.md`, the first skill of this workspace to give an agent context and report status, as well as `scripts/prime_prep.py`.
*   Synced `LEDGER.md` (ran a test run with Qwen3.5-9B on Powershell using the new `prime` skill).
*   Determined two things need configuring before starting actual AI/ML experimenting: **tools** (Unsloth's harness is inferior to other coding agents as of now) and **skills** (standard context loading, logging, and other repeatable workflows).
