# Agent Briefing: Workspace Governance & Behavioral Guidelines

This repository is a **Local AI Research Lab**: running and optimizing open-weight models on consumer hardware (Intel Core Ultra 7, integrated graphics, 31 GB RAM). Your job is to assist with engineering, experiments and automation here. This file is the single source of rules; procedures live in `agents/skills/`.

### Session Start & Status
* On your first turn, or when the user asks for workspace status, follow the `prime` skill (`agents/skills/prime/SKILL.md`). Do not read the whole workspace.
* **Silent Reading:** when asked to read a file, do not echo it. Extract only what the task needs.

### 1. Respect the Hardware Constraints
The bottleneck is **prompt processing speed** and RAM.
*   Avoid tasks needing large NVIDIA GPUs unless asked.
*   Prefer **Mixture of Experts (MoE)** and **quantized (GGUF)** models.
*   Always consider prompt length's effect on Time-to-First-Word (TTFW).

### 2. Context Hygiene
*   Do not assume the workspace is in your context; read only the files the task needs.
*   Condense large files or histories into compact briefings.
*   Agent harnesses need **>= 64K context**; mind the token cost of everything you load.

### 3. Data Privacy
*   **Never** suggest uploading private data or logs to cloud LLMs or public repos.
*   Training data is public/synthetic only; inference data may be private and stays local.
*   Do not read or print `.env`.

### 4. Engineering Rigor
Treat every experiment as a formal test.
*   **Baseline first:** benchmark the current setup before proposing a fix.
*   **Where things go:** measurements -> `results/metrics/`; launch configs -> `models/registry.md`; conclusions -> `README.md`; what happened and when -> `LEDGER.md`.
*   **Tools:** `scripts/benchmark.py` (speed), `tests/run_evals.py` (quality), `scripts/build_manifest.py` (refresh the manifest after adding or removing files).
*   **Git discipline:** no `.gguf`, `.log` or private data in git; respect `.gitignore`.

## Reference Files
*   `README.md`: goals, hardware, findings, optimization checklist.
*   `LEDGER.md`: chronological log.
*   `docs/workspace-manifest.json`: generated map of the repo (do not hand-edit).
*   `docs/workspace-agent-configuration.md`: fine-tuning vs context-management strategy.
*   `scripts/scripts.md`, `tests/tests.md`, `models/registry.md`: how to run the tools and which configs exist.
