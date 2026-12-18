#!/usr/bin/env python3
"""Cold-prefix Mistral 5 Nano (NemoChonk-Nano-95B-A7B-Preview, Maya-L MXFP4) sweep
against the running maya-nemochonk server on :8081.

Prompts are unique per size; numbers come from the server's `timings` object.
"""
import json
import random
import sys
import time
import urllib.request
from pathlib import Path

OUT = Path(__file__).with_name("nemochonk-timings.json")
BASE = "http://127.0.0.1:8081"
MODEL = "nemochonk-nano-95b"
SIZES = [2048, 8192, 32768]
WORDS = ("river stone light copper field signal mountain paper window engine harbor "
         "winter fabric number garden silver bridge market gravel shoreline current").split()


def run(size, rep=0):
    rng = random.Random(size * 7 + rep + 500)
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
        row = run(size)
        rows.append(row)
        OUT.write_text(json.dumps(rows, indent=2) + "\n")
        t = row["timings"] or {}
        print(f'{size}: prompt_n={t.get("prompt_n")} cache_n={t.get("cache_n")} '
              f'prefill={t.get("prompt_per_second"):.1f} decode={t.get("predicted_per_second"):.2f} '
              f'draft={t.get("draft_n")}/{t.get("draft_n_accepted")} wall={row["wall_s"]}s', flush=True)
        if not row["timings"]:
            sys.exit("no timings")


if __name__ == "__main__":
    main()
