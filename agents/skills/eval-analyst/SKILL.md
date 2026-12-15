---
name: eval-analyst
description: Use to analyze model evaluation results and compare them against established baselines to determine performance trends.
---

1. Locate the latest evaluation run files in `tests/evals/` or `results/logs/`.
2. Execute `python tests/run_evals.py` if the evaluation has not yet been performed.
3. Parse the resulting `.jsonl` file to extract key performance metrics (e.g., accuracy, latency, or scoring).
4. Compare the current metrics against the historical baseline stored in `results/metrics/evals.csv`.
5. Generate a brief summary report stating whether the results are a "Pass", "Fail", or "Trend Improvement/Regression".
6. **Completion Check**: Provide the comparison delta (e.g., "+2% accuracy vs baseline") and the final status.