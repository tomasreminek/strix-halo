# Project Maya 1.2.28 · Mistral 5 Nano (NemoChonk-Nano-95B-A7B-Preview) Maya-M — depth sweep

**2026-12-18** · Hilbert (Ryzen AI Max+ 395, Radeon 8060S / gfx1151, 124 GB, no dGPU)

Project Maya v1.2.28 (`63f431a8`), `maya-nemochonk` (HIP, `-DMAYA_PREFILL_MMQ=ON`),
Mistral 5 Nano Maya-M (`IQ3_S` experts + `Q8_0` dense, 45.9 GB + 3.3 GB vision, MTP drafting auto),
`--max-context 131072`, `--kv f16`. Server `maya-nemochonk-maya-m.service`, port 8080.
Total memory footprint after load ~55 GiB on the iGPU (unified memory, UMA direct-read).

## Result — cold-prefix sweep, 256-token answers

| target words | prompt_n | cache_n | prefill tok/s | decode tok/s | wall s |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 8 192 | 8 543 | 13 | **1 179.0** | 39.1 | 13.9 |
| 8 192 (repeat) | 8 557 | 13 | **1 203.1** | 47.3 | 12.9 |
| 16 384 | 17 066 | 13 | **1 193.1** | 41.8 | 20.8 |
| 32 768 | 34 120 | 13 | **1 183.5** | 47.9 | 34.6 |
| 65 536 | 68 370 | 0 | **1 148.1** | 46.9 | 65.6 |
| 120 000 | 125 003 | 13 | **1 087.2** | 44.6 | 121.4 |
| 124 000 | 129 417 | 0 | **1 082.9** | 39.7 | 126.6 |

- Prefill is flat across the window: **0.83–0.85 ms/token up to 125 k**, 0.92 ms/token at 129 k (≈ −9 % vs 8 k).
- Decode **39–48 tok/s**, varying with MTP acceptance (104–145 of 139–180 drafts accepted).
- 130 000 target words → HTTP 400: ~136 k tokens, over the 131 072 limit. The practical maximum
  here is 124 000 target words = 129 417 tokens.
- Engine log for the 129 417-token run: `prompt 129417 tokens (0 reused) in 119509 ms, 1082.9 tok/s`.

## Method

- `records/maya-1228-20261218/bench_maya_m_sweep.py` — same protocol as the 1214 sweep:
  unique random prompt per row (size + repetition in the instruction line, fresh seed),
  `cache_n` ≈ 0, `max_tokens` 256, temperature 0; numbers come from the server `timings`
  object (`prompt_n`, `prompt_ms`, `predicted_n`, `predicted_ms`, `draft_n`), never from chunk timing.
- Raw: `maya-m-timings.json`, `maya-m-sweep.log`, `README.md` in that folder.

## Weights and config

- Hugging Face `peasantsmith/NemoChonk-Nano-95B-A7B-Preview-Maya-GGUF`, revision
  `111ec930bd54a3c1aaef1352d04a0507b722189d`, quant `Maya-M` (`maya-m`, KL 0.0197 vs Maya-L):
  `NemoChonk-Nano-95B-A7B-Preview-Maya-M-IQ3_S-00001-of-00002.gguf` (44,439,694,368 B,
  sha256 `c2afe4bb…67cf`) + `…-00002-of-00002.gguf` (1,486,456,320 B, sha256 `ed452dca…7e9f`),
  both `sha256sum -c SHA256SUMS` OK. Vision `mmproj-NemoChonk-Nano-95B-A7B-Preview-BF16.gguf`.
- `maya-nemochonk-maya-m.json` args: `--serve --backend hip --model …00001-of-00002.gguf
  --max-context 131072 --kv f16 --drafting auto --mmproj …/mmproj-BF16.gguf
  --ablate …/NemoChonk-Nano-95B-A7B-Preview-refusal-direction.gguf --ablate-default off`.
- `run-maya-m.sh` → `serve/server.py --engine maya --config maya-nemochonk-maya-m.json --port 8080`,
  systemd user unit `maya-nemochonk-maya-m` (`MemoryMax=110G`, `MemoryHigh=100G`, `MemorySwapMax=0`).
- Server defaults: temperature 1.0, top_p 1.0, min_p 0.005, `reasoning_effort high` (thinking budget 32 768).

## Comparison on this box (same hardware, same protocol family)

| Configuration | 8 k | 16 k | 32 k | 65 k | 125–130 k |
| --- | --- | --- | --- | --- | --- |
| **Mistral 5 Nano Maya-M, v1.2.28** | **1 179 / 39** | **1 193 / 42** | **1 184 / 48** | **1 148 / 47** | **1 087 / 45** · 1 083 / 40 |
| Mistral 5 Nano Maya-L, v1.2.28 | 188 / 32 @4.4 k | — | — | — | 176 / 27 @17.3 k |
| DeepSeek V4.1 Flash 1214 Maya-XS, v1.2.27 tuned | 690.7 / 26.4 | 622.3 / 15.0 | 692.3 / 25.4 | 794.1 / 25.7 | 741.1 / 26.7 @130.5 k |
| Qwen3.8 Flash-Next UD-IQ4_XS, Talus 0.1.3 + Strata | 1 346 / 56.4 | — | 1 385 / 48.3 | 1 350 / 61.5 | 1 271 / 42.9 @126.6 k |

(prefill / decode tok/s; the Qwen row is a different model and a different runtime, quoted for the
speed envelope only.)

**Maya-M is the surprise of the day.** Maya-L was slow on this APU (168–193 prefill); Maya-M, its
smaller IQ3_S quant, prefills **~6.4× faster and decodes ~1.6× faster** — within ~10–15 % of the
best Qwen3.8 Flash-Next configuration in prefill and slightly below it in decode, while being a
lossless-ish quant of a 95.2 B / 6.7 B-active MoE. DeepSeek 1214 Maya-XS is left behind on both
axes and only wins on the size of the model it carries.

## Quality — vendor claims, not measured here

From the `mistralai/NemoChonk-Nano-95B-A7B-Preview` model card (Artificial Analysis tables):

| Benchmark | Mistral 5 Nano (Max) | Qwen3.8 Flash-Next |
| --- | ---: | ---: |
| AA Intelligence Index v5.0.2 total | **35.7** | 28.2 |
| FrontierCode 2.0-AA | **28.2** | 27.1 |
| Terminal-Bench 4.1 | **32.8** | 24.2 |
| AA-Omniscience non-hallucination | **82.4** | 53.2 |

AA Coding Agent Index v2.1 total: 31.1 (GLM-5.3-Flash 36.8; Qwen3.8 Flash-Next not published at the time).
These are the vendor's cited numbers, **not** reproduced on this box. We only ran a smoke test
(Czech sentence, a `merge_intervals` Python snippet with docstrings — valid, 42.5 tok/s decode).

## What this does not prove

- No local coding-agent evaluation (SWE-style task, multi-file edit, tool loop) yet — speed is
  measured, coding quality is quoted from the model card.
- The sweep used thinking-on default (heavily truncated at 256 tokens); answer-mode decode length
  may differ slightly.
- 131 072-token context is configured and filled to 129 417 tokens; prompts above that are rejected
  by the server (HTTP 400), not silently truncated.
