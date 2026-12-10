"""Minimal OpenAI-compatible streaming client (stdlib only).

Shared by scripts/benchmark.py and tests/run_evals.py. Reads connection
settings from the workspace .env (never printed):
    UNSLOTH_AUTH_TOKEN, OPENAI_COMPATIBLE_ENDPOINT, UNSLOTH_MODEL
"""

import ctypes
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_env(path=ROOT / ".env"):
    """Load KEY=VALUE lines into os.environ without overriding existing values."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        val = val.strip().strip('"').strip("'")
        if val:
            os.environ.setdefault(key.strip(), val)


def get_config(model=None, endpoint=None):
    """Return connection settings or exit with a clear message."""
    load_env()
    model = model or os.environ.get("UNSLOTH_MODEL", "")
    endpoint = (endpoint or os.environ.get("OPENAI_COMPATIBLE_ENDPOINT", "")).rstrip("/")
    api_key = os.environ.get("UNSLOTH_AUTH_TOKEN", "")
    missing = [n for n, v in (("OPENAI_COMPATIBLE_ENDPOINT", endpoint),
                              ("UNSLOTH_MODEL (or --model)", model)) if not v]
    if missing:
        sys.exit(f"Missing configuration: {', '.join(missing)}. Set it in .env (see .env.example).")
    if "/" not in model:  # same convention as scripts/unsloth_cli.ps1
        model = f"unsloth/{model}"
    return {"base_url": endpoint, "api_key": api_key, "model": model}


def system_ram_used_gb():
    """System-wide RAM in use (GB). Windows only; None elsewhere."""
    if os.name != "nt":
        return None

    class MemStatus(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
    m = MemStatus()
    m.dwLength = ctypes.sizeof(MemStatus)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
        return None
    return round((m.ullTotalPhys - m.ullAvailPhys) / 1024**3, 2)


def chat(cfg, messages, max_tokens=256, temperature=0.0, timeout=900):
    """Send one streaming chat request and return text plus speed stats.

    Speeds come from the server's own `timings` block when present (llama.cpp),
    otherwise from wall-clock time (source="wall_clock", less accurate).
    TTFW is the time to the first streamed token (content or reasoning).
    """
    payload = {"model": cfg["model"], "messages": messages, "max_tokens": max_tokens,
               "temperature": temperature, "stream": True,
               "stream_options": {"include_usage": True}}
    req = urllib.request.Request(
        cfg["base_url"] + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {cfg['api_key']}", "Content-Type": "application/json"},
    )
    text, timings, usage = [], None, None
    ttfw = None
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            for raw in resp:
                line = raw.decode("utf-8", errors="replace").strip()
                if not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if data == "[DONE]":
                    break
                chunk = json.loads(data)
                timings = chunk.get("timings", timings)
                usage = chunk.get("usage", usage)
                for choice in chunk.get("choices") or []:
                    delta = choice.get("delta") or {}
                    piece = delta.get("content") or ""
                    thinking = delta.get("reasoning_content") or ""
                    if (piece or thinking) and ttfw is None:
                        ttfw = time.perf_counter() - start
                    text.append(piece)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:300]
        raise RuntimeError(f"HTTP {e.code}: {body}") from None
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise RuntimeError(f"Request failed: {e}") from None

    total = time.perf_counter() - start
    ttfw = ttfw if ttfw is not None else total
    usage = usage or {}
    result = {"text": "".join(text), "ttfw_s": round(ttfw, 2), "total_s": round(total, 2),
              "prompt_tokens": usage.get("prompt_tokens"),
              "completion_tokens": usage.get("completion_tokens"),
              "cache_tokens": None, "prompt_tps": None, "gen_tps": None, "source": "wall_clock"}
    if timings:
        result["source"] = "server_timings"
        result["cache_tokens"] = timings.get("cache_n")
        result["prompt_tps"] = round(timings.get("prompt_per_second") or 0, 1) or None
        result["gen_tps"] = round(timings.get("predicted_per_second") or 0, 1) or None
        result["completion_tokens"] = result["completion_tokens"] or timings.get("predicted_n")
        if result["prompt_tokens"] is None and timings.get("prompt_n") is not None:
            result["prompt_tokens"] = timings["prompt_n"] + (timings.get("cache_n") or 0)
    else:  # wall-clock estimate
        gen_time = total - ttfw
        if result["completion_tokens"] and gen_time > 0.05:
            result["gen_tps"] = round(result["completion_tokens"] / gen_time, 1)
        if result["prompt_tokens"] and ttfw > 0:
            result["prompt_tps"] = round(result["prompt_tokens"] / ttfw, 1)
    return result
