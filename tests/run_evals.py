"""Run the golden-set evals in tests/evals/*.jsonl against the local server.

Each .jsonl line is one case: {"id", "system", "prompt", "checks": [...]}.
All data in the case files is synthetic (safe to commit). Results:
  - results/metrics/evals.csv    one row per case (appended)
  - results/logs/evals-<time>.jsonl  raw model responses (git-ignored)

Check types: contains, contains_any, not_contains (values, case-insensitive),
max_words / min_words (n), regex (pattern), json_keys (keys),
json_field (field + min/max or one_of).

Usage:
    py tests/run_evals.py --label "baseline ctx32k"
    py tests/run_evals.py --label "baseline" --suite candidate_scoring
    py tests/run_evals.py --check-cases        # validate case files, no server needed
"""

import argparse
import csv
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import llm_client  # noqa: E402

EVAL_DIR = Path(__file__).resolve().parent / "evals"
METRICS = ROOT / "results" / "metrics" / "evals.csv"
LOG_DIR = ROOT / "results" / "logs"
FIELDS = ["timestamp", "label", "model", "suite", "case_id", "passed", "failed_checks",
          "completion_tokens", "ttfw_s", "gen_tps", "status"]
CHECK_TYPES = {"contains", "contains_any", "not_contains", "max_words", "min_words",
               "regex", "json_keys", "json_field"}


def extract_json(text):
    """Parse the first JSON object in text (tolerates code fences and chatter)."""
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end <= start:
        return None
    try:
        return json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None


def run_check(check, text):
    """Return None if the check passes, otherwise a short failure description."""
    t, low = check["type"], text.lower()
    if t == "contains":
        miss = [v for v in check["values"] if v.lower() not in low]
        return f"contains: missing {miss}" if miss else None
    if t == "contains_any":
        return None if any(v.lower() in low for v in check["values"]) else f"contains_any: none of {check['values']}"
    if t == "not_contains":
        hit = [v for v in check["values"] if v.lower() in low]
        return f"not_contains: found {hit}" if hit else None
    if t == "max_words":
        n = len(text.split())
        return f"max_words: {n} > {check['n']}" if n > check["n"] else None
    if t == "min_words":
        n = len(text.split())
        return f"min_words: {n} < {check['n']}" if n < check["n"] else None
    if t == "regex":
        return None if re.search(check["pattern"], text.strip(), re.I | re.S) else f"regex: no match {check['pattern']!r}"
    if t in ("json_keys", "json_field"):
        obj = extract_json(text)
        if not isinstance(obj, dict):
            return f"{t}: no valid JSON object"
        if t == "json_keys":
            miss = [k for k in check["keys"] if k not in obj]
            return f"json_keys: missing {miss}" if miss else None
        value = obj.get(check["field"])
        if "one_of" in check:
            return None if value in check["one_of"] else f"json_field {check['field']}={value!r} not in {check['one_of']}"
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return f"json_field {check['field']}={value!r} is not a number"
        if not check.get("min", float("-inf")) <= value <= check.get("max", float("inf")):
            return f"json_field {check['field']}={value} outside [{check.get('min')}, {check.get('max')}]"
        return None
    return f"unknown check type {t!r}"


def load_cases(suite=None):
    suites = {}
    for path in sorted(EVAL_DIR.glob("*.jsonl")):
        if suite and path.stem != suite:
            continue
        suites[path.stem] = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return suites


def validate(suites):
    problems = []
    for name, cases in suites.items():
        ids = set()
        for c in cases:
            if c.get("id") in ids:
                problems.append(f"{name}/{c.get('id')}: duplicate id")
            ids.add(c.get("id"))
            if not c.get("prompt") or not c.get("checks"):
                problems.append(f"{name}/{c.get('id')}: needs prompt and checks")
            for chk in c.get("checks", []):
                if chk.get("type") not in CHECK_TYPES:
                    problems.append(f"{name}/{c.get('id')}: unknown check {chk.get('type')!r}")
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--label", default=None, help="Config being tested (required unless --check-cases)")
    ap.add_argument("--suite", default=None, help="Run one suite, e.g. candidate_scoring")
    ap.add_argument("--max-tokens", type=int, default=512)
    ap.add_argument("--model", default=None)
    ap.add_argument("--endpoint", default=None)
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--check-cases", action="store_true", help="Validate case files and exit")
    args = ap.parse_args()

    suites = load_cases(args.suite)
    if not suites:
        sys.exit("No eval suites found.")
    problems = validate(suites)
    if args.check_cases or problems:
        for p in problems:
            print("PROBLEM:", p)
        print(f"{sum(len(c) for c in suites.values())} cases in {len(suites)} suites;",
              f"{len(problems)} problem(s).")
        sys.exit(1 if problems else 0)
    if not args.label:
        sys.exit("--label is required (describe the config being tested).")

    cfg = llm_client.get_config(args.model, args.endpoint)
    METRICS.parent.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now()
    log_path = LOG_DIR / f"evals-{stamp:%Y%m%d-%H%M%S}.jsonl"
    new_file = not METRICS.exists()
    totals = {}

    with METRICS.open("a", newline="", encoding="utf-8") as f, log_path.open("w", encoding="utf-8") as log:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            writer.writeheader()
        for name, cases in suites.items():
            for c in cases:
                messages = ([{"role": "system", "content": c["system"]}] if c.get("system") else []) + \
                           [{"role": "user", "content": c["prompt"]}]
                row = {"timestamp": dt.datetime.now().isoformat(timespec="seconds"), "label": args.label,
                       "model": cfg["model"], "suite": name, "case_id": c["id"]}
                try:
                    r = llm_client.chat(cfg, messages, max_tokens=args.max_tokens, timeout=args.timeout)
                    fails = [m for m in (run_check(chk, r["text"]) for chk in c["checks"]) if m]
                    row.update(passed=int(not fails), failed_checks="; ".join(fails),
                               completion_tokens=r["completion_tokens"], ttfw_s=r["ttfw_s"],
                               gen_tps=r["gen_tps"], status="ok")
                    log.write(json.dumps({"suite": name, "id": c["id"], "response": r["text"], "failed": fails}) + "\n")
                except RuntimeError as e:
                    row.update(passed=0, failed_checks="", status=f"error: {str(e)[:150]}")
                    fails = [row["status"]]
                writer.writerow(row)
                f.flush()
                ok, n = totals.get(name, (0, 0))
                totals[name] = (ok + row["passed"], n + 1)
                print(f"  {'PASS' if row['passed'] else 'FAIL'}  {name}/{c['id']}" + (f"  <- {fails[0]}" if fails else ""))

    print("\nSummary:")
    for name, (ok, n) in totals.items():
        print(f"  {name}: {ok}/{n} passed")
    print(f"\nRows appended to {METRICS}\nRaw responses: {log_path}")


if __name__ == "__main__":
    main()
