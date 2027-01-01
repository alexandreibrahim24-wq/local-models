---
name: context-optimizer
description: Recommend model tier, quantization, KV-cache/llama-server flags, and context-condensation tactics tailored to the local-models hardware constraints (Intel Core Ultra 7 255U, 31 GB shared RAM, iGPU Vulkan).
---

# Context & Quantization Optimizer

Use this skill before launching a new workload, debugging slow Time-to-First-Word (TTFW), or selecting a model/quantization for a task.

## Hardware Baseline
* **CPU / iGPU:** Intel Core Ultra 7 255U (4-core Xe-LPG iGPU, 15W nominal TDP, ~30–40 GB/s effective sustained Vulkan bandwidth).
* **Memory:** 31 GB shared RAM (reserve ~6–8 GB for Windows + IDE; target **<= 24 GB** total for model weights + KV cache to avoid SSD paging).
* **Targets (`README.md`):** Generation >= 10 t/s, TTFW < 60 s, context >= 64K for IDE/coding agents.

## Procedure

1. **Classify the task into the 3-tier architecture** (see `docs/agentic-training-and-deployment-roadmap.md` and `models/registry.md`):
   * **Tier 3 — Micro-Router / Triage (0.6B–1.7B dense):** `Qwen3-0.6B` or `Qwen3-1.7B` (`Q8_0` / `Q4_K_M`, ~0.6–1.2 GB RAM, 30–60+ t/s). Use for routing, classification, or pre-filtering.
   * **Tier 1 — Fast Bulk & Specialist (3B–4B dense):** `Qwen3-4B` or `Qwen2.5-Coder-3B` (`Q4_K_M`, ~2.0–2.6 GB weights + ~1 GB KV at 8K–16K ctx, 12–16 t/s). Use for bulk candidate scoring, email drafting, ledger Q&A, and narrow coding handoffs.
   * **Tier 2 — Main Agentic & Coding Brain (26B–30B sparse MoE, 3B–4B active):** `Qwen3-Coder-30B-A3B` or `Gemma-4-26B-A4B` (`UD-Q4_K_XL` / `Q4_K_M`, ~16–19 GB weights + ~4–6 GB `q8_0` KV at 64K ctx). Use for multi-step tool calling, IDE/CLI agents, and complex local private-doc synthesis.
   * *Avoid dense 9B+ models* for interactive loops (~4–5 t/s memory-bandwidth ceiling).

2. **Check RAM & KV-cache budget:**
   * Never load Tier 1 and Tier 2 simultaneously at 64K context. Tier 1 + Tier 3 can coexist (~4 GB); load Tier 2 solo (~22–25 GB).
   * For any context >= 32K, require **quantized KV cache** (`--cache-type-k q8_0 --cache-type-v q8_0`) and **Flash Attention** (`-fa on`) to cut KV memory in half.

3. **Eliminate the prompt-processing (TTFW) bottleneck:**
   * Enable KV prompt-cache reuse (`--cache-reuse 256`) so static prefixes are not re-prefilled every turn.
   * Enable `--jinja` for accurate native tool-calling templates (Qwen3 / Gemma 4).
   * Enforce **prompt-prefix discipline**: place static system instructions and `docs/workspace-manifest.json` at the top of the prompt; keep volatile timestamps, logs, and dynamic file snippets at the end so cache hits stay high.
   * For large directories or multi-file tasks, use `python scripts/fetch_context.py` (XML-wrapped on-demand retrieval) instead of loading full folders.

4. **Check measured baselines:**
   * Consult `models/registry.md` and `results/metrics/benchmark.csv` to verify whether the recommended config has already been benchmarked; if not, suggest running `python scripts/benchmark.py --label <config>`.

## Output Format

End with a concise **Recommended Setup** block:
* **Tier & Model:** `<model and quantization>`
* **Estimated RAM:** `<weights + KV cache estimate> / 31 GB`
* **Launch Flags (`llama-server` / Unsloth Studio):** exact flags (`-c`, `-fa`, `--cache-type-k/v`, `--cache-reuse`, `--jinja`)
* **Context Strategy:** prefix layout + whether to use `scripts/fetch_context.py` or `docs/workspace-manifest.json`
* **Expected Performance:** estimated gen t/s and cached vs. cold TTFW
