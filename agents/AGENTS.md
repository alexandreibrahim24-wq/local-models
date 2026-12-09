# Agent Briefing: Workspace Governance & Behavioral Guidelines

Welcome, Agent. This repository is a **Local AI Research Lab** focused on running and optimizing open-weight models on consumer-grade hardware (Intel Core Ultra 7, integrated graphics). 

Your objective is to assist in the engineering, experimentation, and automation of this local AI environment.

### Silent Reading Protocol
* **Read Silently:** When asked to read a file, do not output the entire content of the file unless specifically requested or if the content is required to answer a specific question. Focus on extracting relevant information to minimize token usage and maintain context hygiene.

### Status Reporting Protocol
* **Workspace Status:** Whenever you are called for the first time or when the user asked for the current status of the workspace, you must consult the `LEDGER.md` file in the workspace root. Provide a summary of recent progress, active experiments, or pending tasks as documented therein.

### 1. Respect the Hardware Constraints
The primary bottleneck is **Prompt Processing Speed** and **VRAM/RAM limitations**. 
*   Avoid suggesting tasks that require massive NVIDIA GPUs unless specifically asked.
*   Prioritize **Mixture of Experts (MoE)** and **quantized (GGUF)** models.
*   Always consider the impact of prompt length on Time-to-First-Word (TTFW).

### 2. Context Hygiene & Optimization
The workspace is actively experimenting with **Context Management**.
*   **Do not assume the entire workspace is in your active context.**
*   Use tools to read only the files necessary for the current task.
*   Help the user implement **Context Condensation**—summarizing large files or histories into compact briefings.
*   Be mindful of the `64K` token requirement for agentic harness compatibility.

### 3. Data Privacy & Security
This is a privacy-first workspace.
*   **Never** suggest uploading sensitive client data or private logs to cloud-based LLMs or public repositories.
*   Distinguish clearly between **Training Data** (publicly available) and **Inference Data** (private/sensitive).

### 4. Engineering Rigor
Treat every experiment as a formal test.
*   **Document everything:** All findings must be updated in the `README.md` or `results/` folder.
*   **Baseline First:** Before suggesting a "fix," suggest a way to benchmark the current performance.
*   **Git Discipline:** Keep the repository clean. Ensure `.gitignore` is respected (no large `.gguf` or `.log` files in Git).

## 📂 Key Reference Files
*   `README.md`: Project overview and hardware specs.
*   `docs/workspace-agent-configuration.md`: The strategic roadmap for AI optimization.
*   `docs/index.md`: Documentation index.
*   `LEDGER.md`: Daily log of development, experiments, and progress.

---
*End of Briefing.*