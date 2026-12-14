# Qwen4-35B-A3B Ciru MASTERCLASS v6.1 on Strix Halo

**14 December 2026 · Single-client HTTP benchmark · Loom DFlash2**

Use the explicit non-thinking setting and allow enough output tokens. With a 4,096-token ceiling all nine short tasks finished. With the default template and a 512-token ceiling, six of nine returned **no visible answer**. Counting those six as successful throughput would misrepresent the result.

## Completed answers

Warm requests, three repeats of each prompt. The rate is the median of the three per-request rates, not a pure decoder benchmark. The wall time includes local HTTP, prefill, generation and response parsing.

| Task | Prompt tokens | Completion tokens per run | Median wall time | Median completion tok/s | Checks |
|---|---:|---:|---:|---:|---|
| Python token bucket | 48 | 598 | 3.024 s | **197.78** | 3/3 stop, Python syntax parsed |
| Unified-memory explanation | 40 | 328 | 3.524 s | **93.07** | 3/3 stop, nonempty |
| Eight-country JSON array | 45 | 219 | 1.032 s | **212.20** | 3/3 stop, expected shape |

**Pooled: 3,435 completion tokens / 23.383 s = 146.90 tok/s.** This is total output divided by summed request time, not the arithmetic mean of three medians. Within each task the three visible-answer hashes matched. Code was syntax-checked after removing any Markdown fence, not executed. JSON validation checked the list length and required keys, not individual facts. No prose quality score was assigned.

## Why the ceiling matters

| Settings | Python | Prose | JSON |
|---|---|---|---|
| Template default, 512 | 159.08 tok/s, 3/3 empty | 101.81 tok/s, 3/3 empty | 188.96 tok/s, 3/3 valid |
| Thinking off, 512 | 196.61 tok/s, 3/3 truncated | 93.07 tok/s, 3/3 stop | 212.65 tok/s, 3/3 valid |
| Thinking off, 4,096 | 197.78 tok/s, 3/3 stop | 93.07 tok/s, 3/3 stop | 212.20 tok/s, 3/3 valid |

Rates use the server's `usage.completion_tokens` even when tokens were not visible. The first six default code/prose replies exhausted the budget with `finish_reason=length`. Turning thinking off produced visible code, but 512 tokens still cut it short. In both explicit runs the client sent `enable_thinking: false` **and** `chat_template_kwargs: {"enable_thinking": false}`. The default run omitted both. This is not a controlled speedup claim against an older release or another engine.

## Context and cache probes

Each long prompt contained a single random key about one third of the way through synthetic records. Each length was tried once with a 256-token answer budget. Counts below are actual `usage.prompt_tokens`; filenames and task labels use nominal targets. The two generators used different record counts. Times are end-to-end response times, **not** time to first token.

| Template | Prompt tokens | Wall time | Exact answer |
|---|---:|---:|---|
| Thinking off | 65,636 | 16.474 s | yes |
| Thinking off | 131,170 | 33.046 s | yes |
| Default | 85,382 | 21.617 s | yes |
| Default | 170,585 | 43.597 s | yes |

A separate test varied the final key after a shared prefix, with a 48-token answer budget. The first request (15,649 tokens, none cached) was exact in 4.138 s. For the next two (15,648 tokens each) the server reported **15,585 cached tokens** each time. The second answer was exact in 0.127 s; the third hit the limit in 0.738 s and was **not exact**. That is **2/3 exact**, not evidence that caching caused the miss. Neither a million-token context, multi-client use, vision nor reliable agent operation was established. This result alone does not justify replacing the production route.

## Reproduction

- Ryzen AI MAX+ 395, Radeon 8060S (`gfx1151`), Pop!_OS 24.04, kernel `7.0.11-76070011-generic`, Python 3.12.3. No concurrent production LLM server during measurement.
- [Ciru model pack at revision 75cf6934](https://huggingface.co/ciruai/Qwen4-35B-A3B-Ciru-MASTERCLASS/tree/75cf69347241302f19d0e9e13c43bc63647ff304) — v6.1 distribution, v6.0 weights. Use the complete supplied pack and `model.json`, not a standalone requantization. All 183 files were checked, including all five GGUFs.
- Install `hrx-loom[hf]==0.3.0` in a fresh Python 3.12 environment, then install the pack's `engine/hrx_loom-0.3.0+ciru.1-py3-none-manylinux_2_39_x86_64.whl` with `--force-reinstall --no-deps`. Wheel SHA-256: `d43f39a3893f02b30bd3244d2b0e9c13d5c4e9f457232494ef9585e2f8e7d533`. The CLI reports `0.3.0`; check the installed distribution as well.

```bash
# MODEL_DIR points to the pinned model pack. Run on a free GPU.
loom-serve --model="$MODEL_DIR/model.json" --preset=vision-dflash-1m-c8 \
  '--device=amdgpu://?completion_spin_ns=4294967295' \
  --pool_backing=elastic --memory_bytes=110000000000 \
  --listen=127.0.0.1:18089 --heartbeat_ms=1000
```

Start a fresh server for each mode. Once ready, run the corresponding `bench.py` from an empty working directory. One client, sequential non-streaming requests to `/v1/chat/completions`, temperature zero. Each script starts with a 48-token-budget warm-up, then repeats the same three prompts three times. Cold warm-ups took 36.063, 35.891 and 41.812 seconds respectively and are excluded from the rates. Repeating identical prompts can benefit from caching. These medians describe these prompts, not unseen workloads.

## Evidence

[Default, 512](../records/ciru-masterclass-20261214/default/) · [Thinking off, 512](../records/ciru-masterclass-20261214/direct/) · [Thinking off, 4,096](../records/ciru-masterclass-20261214/full/)

The three directories contain the request scripts, `trials.jsonl` (37 total requests including warm-ups and probes) and `resources.jsonl`. The optional local response dump was removed; only metadata, validation flags and answer hashes are published. Resource rows are `[elapsed_s, MemAvailable_GiB, swap_used_GiB, GTT_GiB, GPU_C]`. Across 316 samples the minimum available memory was 62.56 GiB, maximum swap usage was 1.05 GiB and peak sampled GPU temperature was 75 °C. These are host observations, not per-model allocations.

[All LLM tests](llm-test-index.md) · [Comparison](model-comparison.md) · [Home](../README.md)
