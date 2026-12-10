#!/usr/bin/env python3
"""Rychlý bench Ciru MASTERCLASS: smoke + 3× generování, výstup JSON."""
import json, sys, time, urllib.request

BASE = f"http://127.0.0.1:{sys.argv[1] if len(sys.argv) > 1 else '18089'}/v1"
# Loom umí v /v1/models vyprázdnit data[] — model odpovídá pod kanonickým ID i tak
MODEL = "Qwen4-35B-A3B-Ciru-MASTERCLASS"
try:
    MODEL = json.loads(urllib.request.urlopen(f"{BASE}/models", timeout=10).read())["data"][0]["id"]
except Exception:
    pass

PROMPTS = [
    ("code",  "Implement a Python function `token_bucket(capacity, refill_per_sec)` with `allow(n)` method. Return only code."),
    ("prose", "Write a dense paragraph explaining why unified memory helps local LLM inference. Be concrete."),
    ("json",  "Output a JSON array of 8 EU countries with name, capital, population_millions fields. JSON only."),
]

def run(p, max_tok):
    body = json.dumps({"model": MODEL, "messages": [{"role": "user", "content": p}],
                       "max_tokens": max_tok, "temperature": 0}).encode()
    req = urllib.request.Request(f"{BASE}/chat/completions", data=body,
                                 headers={"Content-Type": "application/json"})
    t0 = time.perf_counter()
    r = json.loads(urllib.request.urlopen(req, timeout=600).read())
    dt = time.perf_counter() - t0
    u = r.get("usage", {})
    return u.get("completion_tokens", 0), dt, r["choices"][0].get("finish_reason")

# Zahřátí: kompilace kernelů + DFlash draftera platíme u requestu nula, ne v kódu
try:
    run("Warm up. Say hello in one short sentence.", 48)
    print("warmup ok", flush=True)
except Exception as e:
    print("warmup FAILED:", e, flush=True)

out = {"model": MODEL, "results": []}
for name, p in PROMPTS:
    best = (0, 1, None)
    for _ in range(2):  # 2× přez, bereme rychlejší (teplé) kolo
        n, dt, fin = run(p, 512)
        if n and (n / dt) > (best[0] / best[1] if best[1] else 0):
            best = (n, dt, fin)
    n, dt, fin = best
    out["results"].append({"task": name, "tokens": n, "seconds": round(dt, 2),
                           "tok_s": round(n / dt, 1) if n else 0,
                           "finish": fin})
    print(f"{name}: {n} tok / {dt:.1f}s = {n/dt:.1f} tok/s", flush=True)

tot_t = sum(r["tokens"] for r in out["results"])
tot_s = sum(r["seconds"] for r in out["results"])
out["pooled_tok_s"] = round(tot_t / tot_s, 1) if tot_s else 0
print(json.dumps(out, indent=1))
