---
name: experiment-logger
description: Use after completing a model experiment, benchmark, or evaluation to record findings and ensure documentation is current.
---

1. Gather the key results from the completed task (e.g., performance metrics, token speed, or evaluation scores).
2. Summarize the outcome in a concise, one-line finding (e.g., "[Model Name] [Metric] improved by X%").
3. Append a new entry to `LEDGER.md` under the current date header with the summary.
4. Update the corresponding metric in the `results/metrics/` directory (e.g., `metrics.md` or `evals.csv`) to reflect the new data.
5. **Completion Check**: Confirm that the finding is visible in both `LEDGER.md` and the relevant metrics file.