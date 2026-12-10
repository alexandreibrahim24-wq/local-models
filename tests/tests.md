# Tests

Golden-set evals that check response quality. Run: `py tests/run_evals.py --label <config>` (validate files without a server: `--check-cases`).

| Suite (`tests/evals/`) | Use case | Cases |
|---|---|---|
| `candidate_scoring.jsonl` | Score candidates against a job (JSON output, score range) | 10 |
| `email_drafting.jsonl` | Draft emails with required facts, length limits, no placeholders | 10 |
| `ledger_summary.jsonl` | Answer questions from a synthetic ledger excerpt | 10 |

All cases are synthetic. Results append to `results/metrics/evals.csv`; raw responses go to `results/logs/` (git-ignored).
