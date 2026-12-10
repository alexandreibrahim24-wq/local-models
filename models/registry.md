# Model Registry

Single place for **which models exist here and how each was launched**. Weights (`.gguf`) are not stored in git.
Measured speeds live in `results/metrics/` (`benchmark.csv`, `model-matrix.md`), not here.

## Models

| Model | Type | Quant | Role | Status |
|---|---|---|---|---|
| Gemma-4-26B-A4B-it-qat-GGUF | MoE | UD-Q4_K_XL | Main assistant (chosen 2026-12-04) | Fine at low context; fails at high context |
| Qwen3.5-9B | dense | Q4_K_M | Tested | Slow generation; not ideal for bulk work |
| Qwen2.5-Coder-3B | dense | Q4_K_M | Tested | Context window too small for an entire workspace, useful if receiving handoff files as a subagent |
| Inkling-2-Mini | MoE | UD-IQ4_XS | Tested | Slow generation; model size also prevents a large context window on current setup |

## Launch configurations

Record every configuration benchmarked, then pass the same text as `--label` to `scripts/benchmark.py`
so the CSV rows can be traced back to a row here.

| Label | Model | Context | KV cache | Flash attention | Prompt-cache reuse | Notes |
|---|---|---|---|---|---|---|
| `baseline-32k` | Gemma-4-26B-A4B UD-Q4_K_XL | 50K | default (f16) | on | off | Current setup |
| `target-64k` | Gemma-4-26B-A4B UD-Q4_K_XL | 64K | quantized (q8_0) | on | on | **Planned, untested.** Goal of the README optimization tasks |

Reference llama.cpp flags for `target-64k` (confirm against `llama-server --help` for your build; Unsloth Studio exposes equivalent settings in its UI):

```
-c 65536  --cache-type-k q8_0 --cache-type-v q8_0  -fa on  --cache-reuse 256
```

## Procedure (baseline first)

1. Launch with the `baseline-32k` settings and run `py scripts/benchmark.py --label baseline-32k --contexts 4096,16384,32768`.
2. Run `py tests/run_evals.py --label baseline-32k`.
3. Change ONE setting, add a row above, repeat both commands with the new label, and compare.
4. Log the outcome in `LEDGER.md`; update the checklist in `README.md`.
