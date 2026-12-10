# Qwen4-35B-A3B Ciru MASTERCLASS · Loom 0.3.0 DFlash2 (2026-12-10)

Marker: `CIRU_MASTERCLASS_LOOM_20261210`

## Question

`ciruai/Qwen4-35B-A3B-Ciru-MASTERCLASS` claims **185 tok/s single-stream and 615 tok/s pooled**
on the same hardware as this box (Ryzen AI Max+ 395, 128 GB unified, gfx1151), via the Loom
engine with DFlash2 speculative decoding, vision and 1M context, from a 42.9 GB pack. Does it
reproduce here, and where does it sit against the running production engine (Talus +
Qwen3.8-Flash-Next UD-IQ4_XS)?

## Result

Warm single-stream decode, `temperature 0`, 512 max tokens, one task run twice with a warm-up
request before timing, preset `vision-dflash-1m-c8`, Talus stopped during measurement:

| task | MASTERCLASS tok/s | Talus baseline | delta |
|---|---:|---:|---:|
| code (Python token bucket) | **196.9** | ~150 | **+31 %** |
| json (8 EU countries, JSON-only) | **211.4** | ~150 | **+41 %** |
| prose (dense explanatory paragraph) | **93.6** | ~110 | **−15 %** |
| pooled | 148.1 | — | — |

- The author's 185 tok/s claim **reproduces and is exceeded** on structured output (211.4 on
  JSON-only). This is a 35B-class MoE (3B active) answering faster than our 27B-class dense
  production engine.
- **DFlash2 acceptance is the whole story.** On code and JSON the drafter is accepted heavily and
  decode runs ~200 tok/s. On natural prose acceptance collapses and the model falls **below**
  Talus. Structured workloads: clear win. Czech/English chat prose: Talus stays ahead.
- Verdict on this box: **worker/code engine, not a chat replacement** — vision and 1M context come
  along for free either way.

## How to run it (verified recipe)

```bash
# 1. venv — Loom wheel is manylinux_2_39 (needs glibc >= 2.39), Python 3.12
uv venv --python 3.12 ~/venvs/loom-qwen4
uv pip install --python ~/venvs/loom-qwen4/bin/python 'hrx-loom[hf]==0.3.0'

# 2. weights (40 GiB) — core split is the winner-v5e GGUF pair + PLE shard
hf download ciruai/Qwen4-35B-A3B-Ciru-MASTERCLASS \
  --local-dir /mnt/c/AI-Models/Qwen4-35B-A3B-Ciru-MASTERCLASS

# 3. serve (port 18089 here, Talus keeps 18087)
~/venvs/loom-qwen4/bin/loom-serve \
  --model=/mnt/c/AI-Models/Qwen4-35B-A3B-Ciru-MASTERCLASS/model.json \
  --preset=vision-dflash-1m-c8 \
  --device='amdgpu://?completion_spin_ns=4294967295' \
  --pool_backing=elastic --memory_bytes=110000000000 \
  --listen=127.0.0.1:18089 --heartbeat_ms=1000
```

Ready signal is a single-line JSON log event `{"event":"ready","address":"127.0.0.1:18089","models":1}`.
Presets live in `model.json`: `vision-dflash-1m-c8` (flagship 1M ctx, 8 streams),
`vision-dflash-256k`, `vision-ar` (target-only, no speculation), `he-fast-c32/c64` (concurrency).

## Method

`bench.py` in this repo's [`records/`](../records/ciru-masterclass-20261210/) — three fixed
prompts (code / prose / JSON), `max_tokens 512`, `temperature 0`, 2 passes per task with the
faster (warm) pass reported, preceded by one throwaway warm-up request. `bench.sh` stops
`talus-qwen.service`, starts `loom-serve`, waits on `/v1/models`, runs the bench, restores Talus.
It runs as a `no_agent` cron script so a scheduled measurement does not depend on the engine it
just stopped.

## Pitfalls

- **The first request after server start costs ~7 tok/s.** Kernel compilation and DFlash drafter
  load ride on it — without a warm-up the first measured task reports garbage (the first run of
  this session recorded code at 7.6 tok/s for exactly this reason).
- `GET /v1/models` can return an **empty `data[]`** even though the model answers under its
  canonical id. Client code must not read `data[0].id` blindly.
- Weights live in GTT/unified memory: **host RSS stays ~0.5 GB**, so a cgroup `MemoryMax` does not
  cap model loading — the elastic pool grows on demand. With Talus resident (37 GB) the box still
  fits the 40 GB of weights; the flagship preset was nevertheless measured with Talus stopped.
- `pkill -f loom-serve` from a shell whose own command line contains the pattern kills the shell —
  use `pkill -f "loom[-]serve"`.
- HF `hf download --include` patterns that match nothing complete "successfully" with zero files;
  verify with `du` (this bit us fetching the third-party uncensored variant, whose real files
  carry an `AD-` infix).

## Context

- Model card: <https://huggingface.co/ciruai/Qwen4-35B-A3B-Ciru-MASTERCLASS> (v6.0, Apache-2.0,
  0-ULP lossless pack, DFlash2 drafter, vision, 1M context, 8 streams).
- Tome's standing decision (2026-12-10): **MASTERCLASS even censored beats an uncensored
  third-party variant**; alignment gaps are handled at the prompt layer, not by giving up the
  DFlash2 speed, which only exists for this pack.
- Nightly reproduction: cron `ciru-masterclass-bench` (2026-12-11 03:00, no_agent).
- Talus baseline source: [Talus vision production record](talus-vision-production-20261104.md);
  task-level baselines (~150 code / ~110 prose at short prompts) come from the same serving
  pattern measured in chat and worker use.
