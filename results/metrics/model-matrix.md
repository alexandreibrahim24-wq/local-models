# Model Testing Matrix

Moved here from `README.md`. Rows marked "not measured" have no benchmark yet: run `py scripts/benchmark.py --label <config>` (raw rows go to `benchmark.csv`) and replace them with the numbers.
Launch settings per model: `models/registry.md`.

| Model | Type | Result | Gen (t/s) | Prompt (t/s) | Source |
|---|---|---|---|---|---|
| Qwen3.5-9B | dense | Slow generation; not ideal for bulk | 4.5 | 13.8 | Unsloth logs, 2026-11-23 |
| Qwen2.5-Coder-3B | dense | Fast generation, context window caps at 32k tokens, not optimal for an entire workspace | 9.1-15.4 | 33.7-176.2 | benchmark test, 2026-12-10 |
| Inkling-2-Mini | MoE | Caching/context not configured; very slow on setup | 3.5 | 2.2 | Unsloth logs, 2026-11-23 |
| Gemma-4-26B-A4B | MoE | Fine at low context; fails at high context | 6.2–8.9 | 55–122 | Unsloth logs, 2026-11-24 |

**Why Mixture of Experts (MoE)?** Only a few billion parameters are active per token, so generation is faster while the full weights still fit in 31 GB RAM.

## Targets

Generation >= 10 t/s, time to first word < 60 s, context >= 64K. The Gemma-4-26B-A4B figures above are below the generation target.
