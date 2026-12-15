# Scripts

This directory contains automation and utility scripts (e.g., PowerShell wrappers, benchmarking tools) used to streamline the ML workflow.

| Script | Last updated | Purpose |
|---|---|---|
| `benchmark.py` | 2026-12-09 | Sweeps prompt sizes against the local server; logs prompt/gen tokens/sec, TTFW and RAM to `results/metrics/benchmark.csv`. Needs `.env`. |
| `llm_client.py` | 2026-12-09 | Shared stdlib streaming client used by `benchmark.py` and `tests/run_evals.py`. |
| `build_manifest.py` | 2026-12-09 | Regenerates `docs/workspace-manifest.json` from the repo's files; `--check` detects drift. |
| `fetch_context.py` | 2026-12-07 | "RAG-lite" workflow to retrieve beginning context or wrap context in XML-tagging. |
| `run_inference.ps1` | N/A | **Stub (comment only).** Planned: route requests to the local server instead of Anthropic's cloud. |
| `unsloth_cli.ps1` | 2026-12-09 | Chat with a local model with a `run_command` tool in PowerShell. Reads `.env`; asks approval before each command. |
| `prime_prep.py` | 2026-12-09 | Prints a compact git sync / uncommitted / recently-changed report for the `prime` ritual. Run with `py`. |
| `git-commit-iterator.sh` | 2026-12-15 | Retrieves a repository's commit history, added to enable the `learn` skill to retrieve lessons from earlier sessions |