---
name: eval-analyst
description: Analyze local model benchmark and evaluation results (evals.csv, benchmark.csv, results/logs/*.jsonl), compare against baselines and workspace targets, diagnose failure patterns, and recommend the next optimization or training step.
---

# Eval & Benchmark Analyst

Use this skill to evaluate a model or configuration change against recorded baselines and decide what to change next.

## Data Sources
* **Quality metrics:** `results/metrics/evals.csv` (per-case pass/fail, `failed_checks`, `ttfw_s`, `gen_tps`)
* **Speed metrics:** `results/metrics/benchmark.csv` (context sweep: `prompt_tokens`, `cache_tokens`, `ttfw_s`, `prompt_tps`, `gen_tps`, `ram_used_gb`)
* **Summary matrix:** `results/metrics/model-matrix.md`
* **Raw completions (when diagnosing failures):** `results/logs/evals-*.jsonl`
* **Eval definitions:** `tests/evals/*.jsonl` (`candidate_scoring`, `email_drafting`, `ledger_summary`, plus any added suites)

## Procedure

1. **Locate or run the evaluation:**
   * Identify the target `--label` and the baseline `--label` in `results/metrics/evals.csv` and `results/metrics/benchmark.csv`.
   * If no run exists for the current config, run:
     * Quality: `python tests/run_evals.py --label <config>` (or validate suites offline with `--check-cases`).
     * Speed: `python scripts/benchmark.py --label <config> --contexts 4096,16384,32768,65536`.

2. **Compute metrics & deltas vs. baseline:**
   * **Quality:** Per-suite pass rate (`passed / total`) and overall pass rate, plus delta vs. baseline (e.g., `+50% on email_drafting`).
   * **Speed & Latency:** `gen_tps`, `prompt_tps`, `ttfw_s`, `cache_tokens`, and `ram_used_gb` at each context tier, compared against workspace targets (**>= 10 t/s gen**, **< 60 s TTFW**, **>= 64K ctx**).

3. **Cluster failure modes (do not just dump raw rows):**
   * Group failed cases by `failed_checks` (e.g., `not_contains: found ['[']`, `max_words`, `json_field` out of range, invalid tool schema).
   * Inspect matching entries in `results/logs/evals-*.jsonl` only for the top failure clusters to confirm root cause.

4. **Recommend the lowest-cost fix:**
   * **Runtime/flag issue** (e.g., `cache_tokens == 0`, OOM/swapping, broken tool template) -> fix `llama-server` flags (`--cache-reuse`, `q8_0` KV, `--jinja`).
   * **Prompt/rubric ambiguity** -> refine prompt or system instructions.
   * **Systematic formatting/constraint failure** (e.g., persistent `[Placeholder]` brackets or word-limit violations) -> recommend targeted synthetic SFT + GRPO using the failing `run_evals.py` checks as programmatic reward functions.

## Output Format

Provide a compact **Eval Analysis** report:
1. **Verdict:** `PASS`, `FAIL`, `IMPROVEMENT`, or `REGRESSION` (with headline delta vs. baseline).
2. **Suite & Speed Table:** Per-suite pass rates + key speed/TTFW/RAM figures vs. targets.
3. **Top Failure Patterns:** Grouped root causes (max 3–5 bullets).
4. **Next Recommended Action:** One concrete runtime, prompt, or training change to test next.
