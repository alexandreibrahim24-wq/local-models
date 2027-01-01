---
name: experiment-logger
description: Record completed model experiments, benchmarks, eval runs, or Colab fine-tuning runs across models/registry.md, results/metrics/model-matrix.md, README.md, and LEDGER.md.
---

# Experiment Logger

Use this skill immediately after completing a benchmark, eval run, runtime flag test, or Colab training run so findings are traceable and reproducible.

## Where Things Go (`agents/AGENTS.md`)
* **Raw measurements (script-generated, do not hand-edit):** `results/metrics/benchmark.csv`, `results/metrics/evals.csv`
* **Compiled comparison table:** `results/metrics/model-matrix.md`
* **Models & launch configs:** `models/registry.md`
* **Chronological log:** `LEDGER.md`
* **Major conclusions & checklist:** `README.md`

## Procedure

1. **Verify raw data & label consistency:**
   * Confirm the experiment's raw rows exist in `results/metrics/benchmark.csv` and/or `results/metrics/evals.csv` under a clear `--label` (e.g., `target-64k`, `tier1-specialist-v1`).
   * For Colab training runs, capture: base model, method (QLoRA SFT / GRPO / Veritate), dataset mix, GPU + approximate Colab CU spent, and exported GGUF quant.

2. **Update `models/registry.md`:**
   * Add or update the model row (Model, Type, Quant, Role, Status) if a new model or fine-tuned export was tested.
   * Add a Launch Configuration row whose `Label` matches `--label` verbatim (recording Context, KV cache, Flash Attention, Prompt-cache reuse, and notes).

3. **Update `results/metrics/model-matrix.md`:**
   * Add or update the model's row with measured `Gen (t/s)`, `Prompt (t/s)`, qualitative result, and source/date.

4. **Append to `LEDGER.md`:**
   * Under today's `### [YYYY-MM-DD]` heading, record:
     * What single variable or training recipe was tested (`--label`).
     * Key measured delta vs. baseline (speed, TTFW, eval pass rates, RAM, or CU cost).
     * Decision / next experiment.

5. **Check `README.md` & Manifest:**
   * If an optimization checklist item in `README.md` was completed and verified, check it off.
   * If new notebooks, scripts, or docs were created, run `python scripts/build_manifest.py` so `docs/workspace-manifest.json` stays current.
   * **Privacy & git hygiene:** Never record private inference data in repo files; keep `.gguf`, `.bin`, `.safetensors`, and raw `.log` files git-ignored.

## Completion Check

Reply with:
* **One-line finding:** e.g., `tier1-specialist-v1 (Qwen3-4B Q4_K_M, ~8 CU L4): email_drafting 4/10 -> 10/10 at 14.2 t/s.`
* **Files updated:** bullet list of every modified file (`models/registry.md`, `results/metrics/model-matrix.md`, `LEDGER.md`, etc.).
