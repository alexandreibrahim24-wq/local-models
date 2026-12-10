# AI Engineering Strategy: Fine-Tuning vs. Context Management

This document compares two primary methods for optimizing local AI model performance within this workspace: **Parametric Knowledge (Fine-Tuning)** and **Contextual Knowledge (Context Management)**.

## ⚖️ Comparison of Methods

| Feature | Fine-Tuning (Parametric) | Context Condensation (Contextual) |
| :--- | :--- | :--- |
| **Core Concept** | Baking project knowledge into model weights. | Providing a condensed briefing in the prompt. |
| **Best For** | Fixed workflows, tool definitions, and behaviors. | Changing project files, data, and current state. |
| **Inference Speed** | **High** (Minimal prompt overhead). | **Variable** (Depends on prompt size). |
| **Update Frequency**| **Low** (Requires re-training cycles). | **Real-time** (Updates every turn). |
| **Hardware Impact** | Low (Once trained, prompts stay small). | High (Large prompts increase TTFW significantly). |
| **Complexity** | High (Requires ML pipeline & Colab). | Medium (Requires prompt engineering/RAG). |

---

## 🛠️ Implementation Plans

### 1. Fine-Tuning Implementation (The "Behavior" Layer)
*Goal: Teach the model the specific "language" and "rules" of this workspace.*

1.  **Dataset Curation:** Extract "Instruction-Input-Output" triplets from successful manual sessions (e.g., "How do I run a local test?" $\rightarrow$ "Run `powershell ./scripts/test.ps1`").
2.  **Cloud Training:** Utilize Google Colab with Unsloth to perform SFT (Supervised Fine-Tuning).
3.  **Quantization:** Convert the result to `.gguf` for local use.
4.  **Validation:** Benchmark the new model against the "Baseline" to ensure it follows workflow rules without being explicitly told.

### 2. Context Condensation Implementation (The "Information" Layer)
*Goal: Minimize Time-to-First-Word (TTFW) by reducing the token count in the agent's briefing.*

1.  **Hierarchical Summarization:** Instead of sending full files, use the generated `docs/workspace-manifest.json` (built by `scripts/build_manifest.py`) as the high-level map of the project.
2.  **Token-Efficient Prompting:** Use XML tags (`<project_map>`, `<current_task>`) and remove linguistic "fluff" from system instructions.
3.  **On-Demand Context (RAG Lite):** Implement a mechanism (via scripts) that only attaches the specific file content being discussed, rather than the entire directory.

### 3. The Hybrid Approach (The "Professional" Goal)
*The optimal state for a local ML Lab.*

*   **The Strategy:** Use a **Fine-Tuned model** that already understands the project structure and command syntax, paired with a **highly condensed context** containing only the *immediate* data needed for the current task.
*   **Outcome:** This minimizes the prompt processing bottleneck (the 6-minute delay) while ensuring the model's knowledge doesn't become "stale" as the project evolves.
