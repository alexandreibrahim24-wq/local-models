# Scripts

This directory contains automation and utility scripts (e.g., PowerShell wrappers, benchmarking tools) used to streamline the ML workflow.

| Script | Last updated | Purpose |
|---|---|---|---|
| `benchmark.py` | N/A | Custom script to measure tokens/sec as a way to trace model performance. |
| `fetch_context.py` | 2026-12-07 | "RAG-lite" workflow to retrieve beginning context or wrap context in XML-tagging. |
| `run_inference.ps1` | N/A | Powershell script to route requests to local server instead of Anthropic's cloud. |
| `unsloth_cli.ps1` | 2026-12-07 | Script to run a model harnessed with tools in a Powershell chat interface. |
| `prime_prep.py` | 2026-12-09 | Script that retrieves stale files for agents to look at during `prime` ritual |