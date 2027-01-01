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

### [2026-12-31]

*   Added `Veritate` (open-source byte-level INT8/ternary transformer training, inference, and Project MRI interpretability engine by Carpathian, LLC) to the workspace (git-ignored) and synced `Veritate-Trainers`.
*   Created `notebooks/veritate_80m_chat50mb_colab.ipynb` — a disconnect-proof Colab training notebook with Google Drive checkpoint symlinking, automatic `--resume`, `config.json` shape patching for `export.py`, and `veritate.bin` export.
*   Trained the first from-scratch 80M byte-level model (`anubis_80m`: `hidden=768, layers=12, ffn=3072, heads=12, seq=1024`) on `chat_50mb` in Colab (6,400 steps / ~104.9M tokens in 47.1 min at ~42.2k tok/s; train CE `3.35` -> `0.0405`, val CE `0.0391`), exported the 82 MB INT8 `veritate.bin`, and deployed it locally to `Veritate/models/anubis_80m/`.

### [2027-01-01]

*   Completed a requirements alignment and research phase on training and deploying useful local agentic models on the current setup (Intel Core Ultra 7 255U, 31 GB RAM, `llama.cpp` Vulkan, 200 Google Colab compute units/month) following the Veritate 80M `chat_50mb` experiment (`notebooks/veritate_80m_chat50mb_colab.ipynb`).
*   **Added:**
    *   `docs/agentic-training-and-deployment-roadmap.md`: Research report and 3-month phased roadmap covering:
        *   Compute scaling boundaries for from-scratch pretraining (Veritate) vs. post-training (Unsloth QLoRA SFT + GRPO) under a 200 CU/month budget.
        *   Mandatory `llama.cpp` runtime unlocks (`--cache-reuse 256`, `q8_0` KV cache, Flash Attention, `--jinja`) to fix the 10+ minute 32K prefill bottleneck observed in `results/metrics/benchmark.csv`.
        *   3-tier local model architecture fitting in 31 GB RAM (Tier 1: `Qwen3-4B` bulk/voice specialist; Tier 2: `Qwen3-Coder-30B-A3B` or `Gemma-4-26B-A4B` coding/agentic brain; Tier 3: `Qwen3-0.6B`/`1.7B` micro-router).
        *   Privacy-preserving hybrid training data strategy combining curated Hugging Face datasets (`xLAM-60k`, `ToolACE`, `When2Call`, structured-JSON replay) with custom synthetic and public personal data.
        *   Intel NPU/OpenVINO role and 16 GB / 24 GB eGPU upgrade thresholds.
*   **Updated:**
    *   **In `agents/skills/`** (expanded and tailored 5 workspace skills):
        *   `log/SKILL.md`: More thorough end-of-session checks (`LEDGER.md` format, `results/metrics/` & `models/registry.md` verification, `build_manifest.py` sync, privacy/`.gitignore` weight & log gate, PowerShell git save/push flow).
        *   `context-optimizer/SKILL.md`: Grounded in Core Ultra 7 255U / 31 GB RAM / Vulkan limits, 3-tier model selection, KV-cache & `llama-server` flags (`-fa on`, `q8_0` KV, `--cache-reuse 256`, `--jinja`), prompt-prefix discipline, and `scripts/fetch_context.py`.
        *   `eval-analyst/SKILL.md`: Wired to `results/metrics/evals.csv`, `benchmark.csv`, and `results/logs/evals-*.jsonl`, with targets (>= 10 t/s, < 60 s TTFW, >= 64K ctx), `failed_checks` clustering, and fix routing (runtime vs. prompt vs. SFT/GRPO).
        *   `experiment-logger/SKILL.md`: Enforced `--label` traceability across `models/registry.md`, `results/metrics/model-matrix.md`, `README.md`, and `LEDGER.md`, including Colab CU/dataset logging and privacy/`.gitignore` checks.
        *   `manifest-sync/SKILL.md`: Added `build_manifest.py --check` drift detection, `git diff` hygiene verification, and directory index-doc checks (`docs/index.md`, `scripts/scripts.md`, `tests/tests.md`).
    *   `docs/index.md`: Indexed `agentic-training-and-deployment-roadmap.md`.
    *   `docs/workspace-manifest.json`: Synced manifest via `scripts/build_manifest.py`.
*   Next objective: Execute Month 1, Week 1 — benchmark `target-64k` runtime flags locally and prepare the first `Qwen3-4B` plumbing and Tier 1 specialist (SFT + GRPO) runs on Colab L4.

