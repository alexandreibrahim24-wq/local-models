"""Benchmark the local OpenAI-compatible server (Unsloth Studio / llama.cpp).

Sends a stress-test prompt at several context sizes and appends one row per
request to results/metrics/benchmark.csv:
  - prompt processing speed (tokens/sec)
  - generation speed (tokens/sec)
  - time to first word (TTFW)
  - system RAM in use after the request
  - context saturation: the sweep over --contexts shows where speed drops

A random nonce is placed at the START of every prompt so the server's prompt
cache cannot skip processing (use --allow-cache to measure cache reuse).

Usage:
    py scripts/benchmark.py --label "baseline ctx32k"
    py scripts/benchmark.py --label "kvq8 fa ctx64k" --contexts 8192,32768,65536 --runs 2
"""

import argparse
import csv
import datetime as dt
import os
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import llm_client  # noqa: E402

OUT_DEFAULT = llm_client.ROOT / "results" / "metrics" / "benchmark.csv"
FIELDS = ["timestamp", "label", "model", "target_ctx", "prompt_tokens", "cache_tokens",
          "completion_tokens", "ttfw_s", "prompt_tps", "gen_tps", "total_s",
          "ram_used_gb", "source", "status", "error"]
TARGET_GEN_TPS, TARGET_TTFW_S, TARGET_CTX = 10.0, 60.0, 65536

SENTENCES = [
    "The quarterly report shows steady growth across all regional offices.",
    "Engineers reviewed the deployment checklist before the maintenance window.",
    "Customers reported faster response times after the latest infrastructure upgrade.",
    "The committee postponed the vote until additional data became available.",
    "A small team documented the migration steps in the shared handbook.",
    "Supply chain delays were offset by earlier ordering of critical components.",
    "The training session covered security basics, backups, and incident response.",
    "Analysts compared last year's figures against the revised forecast.",
]


def build_prompt(target_tokens, nonce):
    """Filler text of roughly `target_tokens` tokens (~4 chars/token) plus a task."""
    task = "\n\nSummarize the text above in one short sentence."
    budget = max(target_tokens * 4 - len(task) - 40, 100)
    parts, size, i = [], 0, 0
    while size < budget:
        s = f"{SENTENCES[i % len(SENTENCES)]} "
        parts.append(s)
        size += len(s)
        i += 1
    return f"[run {nonce}] " + "".join(parts) + task


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--label", required=True, help="Config being tested, e.g. 'baseline ctx32k'")
    ap.add_argument("--contexts", default="4096,16384,32768,65536", help="Comma-separated prompt sizes in tokens")
    ap.add_argument("--runs", type=int, default=1, help="Requests per context size")
    ap.add_argument("--max-tokens", type=int, default=128)
    ap.add_argument("--model", default=None)
    ap.add_argument("--endpoint", default=None)
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--allow-cache", action="store_true", help="Reuse the same prompt (measures cache reuse)")
    ap.add_argument("--out", default=str(OUT_DEFAULT))
    args = ap.parse_args()

    cfg = llm_client.get_config(args.model, args.endpoint)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    new_file = not out.exists()
    sizes = [int(c) for c in args.contexts.split(",") if c.strip()]
    summary = []

    with out.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            writer.writeheader()
        for size in sizes:
            for run in range(args.runs):
                nonce = "fixed" if args.allow_cache else os.urandom(4).hex()
                row = {"timestamp": dt.datetime.now().isoformat(timespec="seconds"),
                       "label": args.label, "model": cfg["model"], "target_ctx": size}
                print(f"[{size} tokens, run {run + 1}/{args.runs}] ...", flush=True)
                try:
                    r = llm_client.chat(cfg, [{"role": "user", "content": build_prompt(size, nonce)}],
                                        max_tokens=args.max_tokens, timeout=args.timeout)
                    row.update({k: r[k] for k in ("prompt_tokens", "cache_tokens", "completion_tokens",
                                                  "ttfw_s", "prompt_tps", "gen_tps", "total_s", "source")})
                    row.update(ram_used_gb=llm_client.system_ram_used_gb(), status="ok", error="")
                    summary.append(row)
                    print(f"    prompt={r['prompt_tokens']} tok  TTFW={r['ttfw_s']}s  "
                          f"prompt={r['prompt_tps']} t/s  gen={r['gen_tps']} t/s  ({r['source']})")
                except RuntimeError as e:
                    row.update(status="error", error=str(e).replace("\n", " ")[:300])
                    print(f"    ERROR: {row['error']}")
                writer.writerow(row)
                f.flush()

    print(f"\nResults appended to {out}\n")
    print(f"{'ctx':>7} {'gen t/s':>8} {'TTFW s':>8}  vs targets (gen>={TARGET_GEN_TPS:g}, TTFW<{TARGET_TTFW_S:g}s)")
    for size in sizes:
        rows = [r for r in summary if r["target_ctx"] == size]
        if not rows:
            print(f"{size:>7} {'-':>8} {'-':>8}  FAILED (see CSV)")
            continue
        gen = [r["gen_tps"] for r in rows if r["gen_tps"]]
        gen_m = statistics.median(gen) if gen else None
        ttfw_m = statistics.median(r["ttfw_s"] for r in rows)
        ok = gen_m is not None and gen_m >= TARGET_GEN_TPS and ttfw_m < TARGET_TTFW_S
        print(f"{size:>7} {gen_m if gen_m is not None else '-':>8} {ttfw_m:>8}  {'PASS' if ok else 'below target'}")
    if max(sizes) < TARGET_CTX:
        print(f"Note: no run reached the {TARGET_CTX}-token context target.")


if __name__ == "__main__":
    main()
