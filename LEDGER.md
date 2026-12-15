# Project Ledger

This file serves as a chronological log of all development work, experiments, and milestones achieved within this workspace.

## 📅 Progress Log

*Use this section to document daily activities, findings, and decisions.*

### [2026-12-04]
*   Creation and initialization of workspace and repository.
*   Chose `Gemma-4-26B-A4B-it-qat-GGUF:UD-Q4_K_XL` as the main assistant model.
*   Workspace planning and goal-setting completed.

### [2026-12-05]
*   Added a full structure for the workspace, with all necessary subfolders.
*   Created `agents/AGENTS.md` as the main file to load the "brain" of this workspace.

### [2026-12-07]
*   Initialized workspace documentation structure.
*   Created context files for all subdirectories.
*   Added `LEDGER.md` reference to `agents/AGENTS.md`.
*   Created `docs/workspace-manifest.json`, a condensed context file for the directory.
*   Started on the first batch of scripts for workspace operational efficiency (from `scripts`: `benchmark.py`, `fetch_context.py`, `run_inference.ps1`, and `unsloth_cli.ps1`).
*   `fetch_context.py` is a very light RAG script for less processing time when figuring out context upon inference.
*   `unsloth_cli.ps1` is a configured script to run and chat to harnessed, but limited, models through Powershell without a coding agent layer.

### [2026-12-09]
*   Created `@prime` skill to catch up in workspace and load the agent's "brain". Skill is not perfect, and models execute incorrect commands through Unsloth.
*   Added `agents/skills/prime/SKILL.md`, the first skill of this workspace to give an agent context and report status, as well as `scripts/prime_prep.py`.
*   Synced `LEDGER.md` (ran a test run with Qwen3.5-9B on Powershell using the new `prime` skill).
*   Determined two things need configuring before starting actual AI/ML experimenting: **tools** (Unsloth's harness is inferior to other coding agents as of now) and **skills** (standard context loading, logging, and other repeatable workflows).

### [2026-12-10]

*   Completed the most of the necessary initial setup of the workspace, with necessary scripts, eval pipelines, and logging methods. Skills and tools still need to be configured.
*   **Updated:**
    *   Updated `README.md` with detailed folder documentation and specific instructions to use benchmarking tools. 
    *   Updated `agents/AGENTS.md` to be more concise and mandatorily use `prime` skill upon session starts, which itself was also refined.
    *   `docs/workspace-manifest.json` was modified structurely to be more clear. `docs/workspace-agent-configuration.md` was truncated.
    *   Additional sections added to `.gitignore` (new model weights and other files).
    *   **In `scripts`:**
        *   `benchmark.py` was fully written to log token processing speed at different context length for models.
        *   `prime_prep.py` was changed to provide a more comprehensive report of workspace status through code.
        *   `unsloth_cli.ps1` was changed to ask for tool permission from user, and also general error handling.
*   **Added:**
    *   `models/registry.md` logs every model and its launch configuration.
    *   `results/metrics/model-matrix.md` is a compiled section of the models used so far and their results. In `results/metrics`, `benchmark.csv` and `evals.csv` are the results for workspace efficiency and speed-to-quality efficiency respectively, with the first batch of findings coming from Qwen2.5-coder-3B with Q4_K_M quantization. The entire log of the eval run is in `results/logs/evals-20261210-162819.jsonl`.
    *   `build_manifest.py` was created to automatically sync `docs/workspace-manifest.json` to the workspace structure.
    *   `llm_client.py` was added to chat with models using OpenAI-API-compatible endpoints, retrieving necessary info upon inference.
    *   The first synthetic eval sets were added to `tests/evals`, details in `test/tests.md`.

### [2026-12-15]

*   Added 2 new agent skills for logging and learning from mistakes: `log`, and `learn`(in `agents/skills`).
*   `learn` will create a new file called `LESSONS.md` at the repo root when used the first time.
*   Created beta versions of 4 new skills for workspace efficieny: `context-optimizer`, `eval-analyst`, `experiment-logger`, `manifest-sync`.
*   Added `scripts/git-commit-iterator.sh` as a way to view commit history easily using `learn` skill. Updated `scripts/scripts.md`.
*   Next objective: start on model evals and determine the distribution of workspace functions to different assistant local AI models (`Gemma-4-26B-A3B-it-qat-GGUF` is the current assistant, but the assistant should be mixed between other models).
