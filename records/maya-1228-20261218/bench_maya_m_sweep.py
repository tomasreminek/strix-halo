#!/usr/bin/env python3
"""Cold-prefix sweep: Mistral 5 Nano (NemoChonk-Nano-95B-A7B) Maya-M on Project Maya v1.2.28.

Every prompt is unique (size + repetition in the instruction line, fresh random
seed), so cache_n must stay ~0; the prefill/decode numbers come from the
server's own `timings` object, never from chunk timing.
"""
import json
import random
import sys
import time
import urllib.request
from pathlib import Path

OUT = Path(__file__).with_name("maya-m-timings.json")
BASE = "http://127.0.0.1:8080"
MODEL = "nemochonk-nano-95b"
SIZES = [8192, 16384, 32768, 65536, 130000]
WORDS = ("river stone light copper field signal mountain paper window engine harbor "
         "winter fabric number garden silver bridge market gravel shoreline current").split()


def run(size, rep):
    rng = random.Random(size * 10 + rep)
    body = " ".join(rng.choice(WORDS) for _ in range(int(size * 0.995)))
    text = (f"Prompt {size} repetition {rep}. Read this list carefully.\n" + body +
            "\nWrite an analytical paragraph about the patterns you see.")
    payload = {"model": MODEL, "messages": [{"role": "user", "content": text}],
               "max_tokens": 256, "temperature": 0, "stream": False}
    req = urllib.request.Request(BASE + "/v1/chat/completions", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    t0 = time.monotonic()
    with urllib.request.urlopen(req, timeout=1800) as response:
        data = json.load(response)
    return {"target": size, "rep": rep, "wall_s": round(time.monotonic() - t0, 3),
            "timings": data.get("timings"), "usage": data.get("usage"),
            "finish_reason": data.get("choices", [{}])[0].get("finish_reason"),
            "content_chars": len(data.get("choices", [{}])[0].get("message", {}).get("content") or "")}


def main():
    rows = []
    for size in SIZES:
        row = run(size, 0)
        rows.append(row)
        OUT.write_text(json.dumps(rows, indent=2) + "\n")
        t = row["timings"] or {}
        print(f'{size}: prompt_n={t.get("prompt_n")} cache_n={t.get("cache_n")} '
              f'prefill={t.get("prompt_per_second"):.1f} decode={t.get("predicted_per_second"):.2f} '
              f'wall={row["wall_s"]}s', flush=True)
        if not row["timings"]:
            sys.exit("no timings")
    row = run(8192, 1)
    rows.append(row)
    OUT.write_text(json.dumps(rows, indent=2) + "\n")
    t = row["timings"] or {}
    print(f'8192 rep1: prefill={t.get("prompt_per_second"):.1f} decode={t.get("predicted_per_second"):.2f} '
          f'wall={row["wall_s"]}s', flush=True)


if __name__ == "__main__":
    main()
