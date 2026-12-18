#!/usr/bin/env python3
"""Try one DeepSeek 1214 speed variant: edit args, restart service, probe 8k + 32k."""
import json
import random
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

CFG = Path("/home/tomasreminek/Projekty/maya-1227/maya-128k.json")
BASE = "http://127.0.0.1:8080"
WORDS = ("river stone light copper field signal mountain paper window engine harbor "
         "winter fabric number garden silver bridge market gravel shoreline current").split()


def set_args(pairs):
    d = json.loads(CFG.read_text())
    args = d["args"]
    for flag, val in pairs.items():
        if flag in args:
            args[args.index(flag) + 1] = val
        else:
            args += [flag, val]
    CFG.write_text(json.dumps(d, indent=2) + "\n")


def wait_ready(timeout=240):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            h = json.load(urllib.request.urlopen(BASE + "/health", timeout=3))
            if h.get("status") == "ok" and not h.get("unloaded"):
                return h
        except Exception:
            pass
        time.sleep(3)
    raise SystemExit("service not ready")


def probe(size, rep=0, max_tokens=128):
    rng = random.Random(size * 3 + rep + 777)
    body = " ".join(rng.choice(WORDS) for _ in range(int(size * 0.995)))
    text = (f"Variant probe {size} {rep}. Read this list carefully.\n" + body +
            "\nWrite an analytical paragraph about the patterns you see.")
    payload = {"model": "deepseek-v4.1-flash-1214", "messages": [{"role": "user", "content": text}],
               "max_tokens": max_tokens, "temperature": 0, "stream": False,
               "enable_thinking": False}
    req = urllib.request.Request(BASE + "/v1/chat/completions", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=1200) as r:
        data = json.load(r)
    return {"target": size, "prompt_n": data["timings"]["prompt_n"],
            "cache_n": data["timings"]["cache_n"],
            "prefill": round(data["timings"]["prompt_per_second"], 1),
            "decode": round(data["timings"]["predicted_per_second"], 2),
            "wall": round(time.time() - t0, 1)}


def main():
    variant = sys.argv[1]
    pairs = dict(zip(sys.argv[2::2], sys.argv[3::2]))
    if pairs:
        set_args(pairs)
    subprocess.run(["systemctl", "--user", "restart", "maya-1214-server"], check=True)
    h = wait_ready()
    print(f"[{variant}] ready: {h['version']} {h['model']} ctx={h['max_context']}", flush=True)
    out = {"variant": variant, "args": json.loads(CFG.read_text())["args"],
           "variant_pairs": pairs, "probes": []}
    for size in (8192, 32768):
        row = probe(size)
        out["probes"].append(row)
        print(f'[{variant}] {row}', flush=True)
    path = Path(__file__).parent / f"variant-{variant}.json"
    path.write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
