# Mistral 5 Nano Maya-M — sweep, 18. 12. 2026

Model: `NemoChonk-Nano-95B-A7B-Preview` Maya-M (IQ3_S, 45,9 GB + vision 3,3 GB),
**Project Maya v1.2.28** (HIP, gfx1151), MTP drafting auto, kv f16, ctx 131 072,
Strix Halo APU only (128 GB, no dGPU). Server: `maya-nemochonk-maya-m.service`
(`run-maya-m.sh`, port 8080). Weights SHA256 OK (`Maya-M/SHA256SUMS`).

Protocol: `bench_maya_m_sweep.py` — unique random prompt per row, `cache_n` ≈ 0,
numbers from server `timings`; `max_tokens` 256, temperature 0.

| target words | prompt_n | cache_n | prefill tok/s | decode tok/s | wall s |
| --- | ---: | ---: | ---: | ---: | ---: |
| 8 192 | 8 543 | 13 | 1 179.0 | 39.1 | 13.9 |
| 8 192 (opak.) | 8 557 | 13 | 1 203.1 | 47.3 | 12.9 |
| 16 384 | 17 066 | 13 | 1 193.1 | 41.8 | 20.8 |
| 32 768 | 34 120 | 13 | 1 183.5 | 47.9 | 34.6 |
| 65 536 | 68 370 | 0 | 1 148.1 | 46.9 | 65.6 |
| 120 000 | 125 003 | 13 | 1 087.2 | 44.6 | 121.4 |
| 124 000 | 129 417 | 0 | 1 082.9 | 39.7 | 126.6 |

Notes:
- 130 000 words → HTTP 400: the prompt tokenises to ~136 k tokens, over the 131 072 limit.
  Max practical prompt here is 124 000 target words (129 417 tokens).
- Decode fluctuates 39–48 tok/s with MTP acceptance (draft accepted 104–145 of 139–180).
- Comparison (same box, same protocol): Maya-L v1.2.28 188 / 32 at 4.4 k and 176 / 27 at 17 k;
  DeepSeek V4.1 Flash 1214 Maya-XS 1.2.27 tuned: 690 / 26 (8 k) … 741 / 27 (130 k).

Raw: `maya-m-timings.json`, `maya-m-sweep.log`.
