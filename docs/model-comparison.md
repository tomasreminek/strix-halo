# Model comparison table · Strix Halo (measured)

## 14 Dec 2026 · [Qwen4-35B-A3B Ciru MASTERCLASS v6.1](qwen4-ciru-masterclass-loom-20261214.md)

**197.78** code · **93.07** prose · **212.20** JSON tok/s on Loom `0.3.0+ciru.1`, DFlash2. Median of three warm HTTP requests per task, not isolated decode. All nine finished with thinking off and a 4,096-token cap. With default settings and 512 tokens, code and prose produced no visible answers. Do not rank these rates against decoder-only figures.

## Historical comparisons

> Halogen service at the time of those tests: **131,072-token single slot** (`HALOGEN_CTX` and KV pool), with Ornith on a separate chat endpoint. Earlier 32k/64k worker studies are historical configurations. C&C conversion remains paused; an enabled worker service is not an active coding loop. [64k worker history](halogen-worker-64k.md) · [coexistence correction](ornith-halogen-coexistence-correction.md).


> **Correction:** the earlier coexistence failure was caused by systemd `Conflicts=ornith.service`, not demonstrated OOM. Both uncensored services passed a fresh concurrent ~62k Halogen cold prompt and Ornith short response. This is bounded evidence, not a reboot or multi-day soak. [Historical correction](ornith-halogen-coexistence-correction.md).


Every number here was measured on **Hilbert** (Ryzen AI MAX+ 395 / Radeon 8060S gfx1151, 124 GiB, one GPU job).

## Gufo + DeepSeek V4.1 Flash 1017 IQ1_M · 2026-11-01

**MEASURED, research runtime.** `franzmoca/gufo` branch `feat/ds41` (commit `7f8d6430` + local Engram patch), HIP `gfx1151`, ROCm 7.14.1. Weights are the ISTA `GSQ-RCO-IQ1_M` backbone (5 shards, 120.72 GB, SHA256-verified) with the two Engram tables taken from the Maya-S quantization as Q6_K (150.21 GiB) instead of downloading the stock 110.6 GB IQ4_NL Engram. Experts are streamed from SSD in every row except the resident attempt, which does not fit.

| Depth | Prefill tok/s | Decode tok/s |
|---|---|---|
| 32,768 | 1264 / 1268 | 23.53 / 23.55 |
| 65,536 | 1198 / 1216 | 23.34 / 23.39 |
| 131,072 | 1142 / 1127 | 22.85 / 22.75 |

Two repetitions per cell, ±2 %. **Depth is nearly free: 32k → 128k costs 10 % prefill and 3 % decode.** Serving with `-j 2` gives 24.10 tok/s at concurrency 1 and 18.88 tok/s per request at concurrency 2, i.e. **26.16 tok/s aggregate (+36 %)** because expert weights are read once per batch (`plan=batched-w2`). Prompt lookup, which `gufo bench` does not exercise, lifts copy/edit decode from **20.16 to 66.32 tok/s (3.3×)**. Quality gate **3/3** with thinking on. The earlier 2/3 came from a gate running `--think off`: `reasoning_effort: none` reproduces the "Ne" answer, the default answers "Paříž" — the miss was the disabled reasoning, not the weights. Resident is unreachable here: 114.00 GiB needed against 102.21 GiB available.

**Do not mix these rows with the `ds4` Q2 DeepSeek results below** (7.12 tok/s HTTP completion): different runtime, different quantization, different measurement method. [Full replication report](gufo-deepseek-v41-iq1m-20261101.md) · [patch and scripts](../recipes/deepseek-v41/) · [frozen logs](../records/benchmarks/gufo-iq1m-20261101/).

## Halogen V2 abliterated · flash_serve 0.18.0 · 2026-10-11

**MEASURED.** halogen-flash-server **0.18.0** (`halogen-v2-abliterated.hgn`, 88.7 GiB), 262k ctx, 4 slots, 512k KV pool, MTP depth-2. Sustained decode **~45 tok/s** (found at 60-tok and 12.9k-token prompts, 1 000+-token generation). **MTP accepted arms 65–81 tok/s** at 13k prompts (1 024-tok generation, 3× varied prompts + 3× identical probes at 83.5–83.6 tok/s with bitwise-identical hash). Prefill ~**3 200–3 500 tok/s** across 26k–192k-token prompts. Prompt-cache reuse: first turn 3.86 s, follow-ups 0.30 s (~13× warmer). Long context: 96k-tok prefill 27.6 s, 192k-tok prefill 61.1 s, both answered; exact marker recall at 96k PASS; JSON gate PASS; 17×23 PASS. OpenAI API lives on **port 8731** (`serve_api.py`, second container); engine port 8730 is raw TCP, not HTTP. Tokenizer fix: broken `config.json`/'special_tokens_map.json` in the halogen-v2-tokenizer dir replaced in `/mnt/data/AI-Models/halogen-v2-tok-fixed/`. [Full report + raw arms](halogen-v2-0180-20261011.md).

Backend and method always stated: `llama-bench`, server/native-engine timing or end-to-end request wall time. Do not mix tables.

## Strata HIP / Orca IQ3_XXS · 2026-10-04

**MEASURED, not selected for interactive speed.** Experimental gfx1151 Strata0.1.38, MTP4, mmap and4096 GPU cache slots:64 generated tokens in157.0886s native decode (**0.4074tok/s**),218.489s total. Correct arithmetic/Czech. Capacity8192 but actual prompts27–32 tokens; no filled8k/64k/128k or main-agent gate. CPU browser QA overlapped; one sample/case, not an optimized ceiling or matched engine A/B. Full pinned-arena arm pressure-aborted, mmap completed. [Full report and raw responses](strata-strix-halo.md).

## Flash-Next: Gufo base vs CIRU Orca vs uncensored Halogen · 2026-09-25

Local engine-reported **output decode** and prompt-prefill measurements on one gfx1151 host. These are different checkpoints/quantizations and different speculation settings, not an engine-only A/B. [Full reproducible report, raw synthetic responses and limits](flash-next-gufo-ciru-halogen-20260925.md) · [evidence manifest](../records/benchmarks/flash-next-september-2026/README.md).

| Tested configuration | ~9.5k or short decode | ~62.4k decode | ~127.5k decode | Cold ~62k prefill | Ornith concurrent |
|---|---:|---:|---:|---:|---|
| Gufo, official Unsloth UD-Q4_K_XL, MTP off | 25.74 @9.5k | 22.94 cold / 22.88–22.89 warm | 21.05 cold / 20.98–20.99 warm | 45.32 s | **Not tested** |
| CIRU v4.4.1 Orca + Q8 MTP4 | 30.94 cold / 36.31 warm @47-token short prompt | 17.24 cold / 19.12 warm | **Not tested** | 207.87 s | 18.94 short / 13.75 cached ~62k; memory pressure |
| Existing abliterated HGN + Halogen 0.11.0 MTP | 32.91 cold / 36.96 warm @9.6k | 31.41 cold / 34.64 warm | 30.54 cold / 33.25–33.26 warm | 53.05 s | 30.95 cold ~62k + Ornith reply in 1.81 s |

CIRU **without MTP** on the same 47-token short prompt: 23.67 cold / 27.37 warm tok/s. All measured marker values passed; CIRU's long reply stopped naturally at 399 output tokens, Gufo/Halogen produced 420. Gufo wins cold 127.5k request wall time (113.47 s vs Halogen 125.47 s), while Halogen wins decode and cached requests; Gufo weights were retained. CIRU v4.4.1 supersedes the *runtime-specific* historical v3 result below, not the accuracy of that older measurement. The uncensored production pair is Ornith chat/task assignment plus Halogen worker; C&C project execution remains paused. No CIRU 128k result, no Gufo+Ornith result, no actual reboot test.

## DeepSeek V4.1 Flash Q2 · second pass closed 2026-09-17

**No replicated acceleration certified.** Repeated cache80 pressure aborts qualify the historical recommendation below. Cache24 completed correct extraction/Python/Czech at 17.05372/33.32440/32.19019 seconds, but is a lower-residency fallback, not a speed winner. One exact-output prefix pair was 5.17455s live versus 8.49956s replay; repeated validation aborted, so no general or replicated gain is claimed. Mapped-memory synthetic success failed the full inference gate. Optimization ended early; model-authored game generation and browser QA are separate, still unverified gates.

## DeepSeek V4.1 Flash Q2 · single-Strix-Halo community result 2026-09-17

**User stopped the overnight experiment; no accepted mobile game build.** DeepSeek itself wrote a complete Three.js Tapper-inspired single-HTML game across three attempts: 15,316 completion tokens, 3,704.68 s total request wall, 3.9–4.2 end-to-end completion tok/s (not native decode). generate01 hit the 6,200-token limit without finishing; generate02 produced a complete game that failed real desktop/mobile QA (no customer service/return loop); repair03 completed but the owner rejected it as unplayable on a physical phone. A further DeepSeek-authored mobile repair (repair04, prompt-04-mobile.txt) was requested separately and is not an accepted result. Exact usage/timings ledger: `records/benchmarks/deepseek-v41-tapper-20260917/measurements.json`. QA for a later attempt hit a test-environment WebGL-instantiation blocker, not certified gameplay evidence. [Full measured report, outcome and exact guides](deepseek-v41-single-strix-halo.md). Marker: `DEEPSEEK_V41_COMMUNITY_20260917`.

[Full second-pass evidence and caveats](deepseek-v41-speed2-20260917.md). Marker: `DEEPSEEK_V41_SPEED2_20260917`.

## DeepSeek V4.1 Flash Q2 · 2026-09-17 overnight result (historical)

Marker: `DEEPSEEK_V41_NIGHT_20260917`. Separate HTTP task-latency experiment; **do not mix these rates with native decode in the leaderboard**.

Best-supported tested tuple for small coding and Czech chat: exact antirez V4.1 Flash Q2, ds4 baseline + host portability fix `869a09dec445def450bf2d7e6333ced5b9152753`, ROCm 7.2.4/gfx1151, SSD streaming, 80 GiB expert cache, 8192 context, one batched session, default threads, `reasoning_effort: none`. Provisional practical choice, not a universal winner or production promotion.

Three fresh-server repetitions: Python task median 29.21s (first useful answer 13.10s), bugfix 26.41s, Czech 20.41s (first answer 6.96s), JSON 11.49s, extraction 8.42s. Narrow semantic/sandbox tests pass; strict only-code formatting sometimes fails. Native tool-call API remains unverified. Highest finalist median HTTP completion tokens/wall second: **7.12**, on default reasoning (42.69s wall, first useful answer 37.65s); includes reasoning, **not native decode or useful-answer throughput**.

Engine-measured context: 7157/622, 31679/564 and 64461/556 prompt/output tokens; retrieval, sustained output and sandbox coding pass, requested word count fails. Total times 149.28/370.60/687.38s. 128k **INCONCLUSIVE**: calibration timed out at 905.52s, no final answer. MTP/DSpark unsupported; newer runtime and thread variants showed no demonstrated advantage. Cache alternatives had only one ordered trial; natural page-cache effects prevent causal claims.

[Full report, exact identity, commands, caveats and matrix](deepseek-v41-night-20260917.md). No global model/backend change.

## Master leaderboard

| Model (quant) | Backend / runtime | pp512 | pp16k | tg64 / decode | Server decode (prose) | Verdict |
|---|---|---:|---:|---|---|---|
| **Qwen3.8 Flash-Next V2 abliterated native HGN** | **flash_serve 0.18.0 ROCm** · MTP depth-2, 262k ctx, 512k KV pool | — | 3 200–3 500 (server prefill, 26k–192k prompts) | **45** sustained · **65–81 MTP accepted** · 83.5 cached ident. | 15.7 @~96k sustained · 96k/192k prefill PASS · marker recall PASS | **Current Halogen V2 winner** · fastest uncensored sustained decode on this box |
| **Qwen3.8-Flash-Next Abliterated native HGN** | **Halogen 0.11.0 ROCm** · patched experts + 727-tensor overlay | — | — | **40.68** warm 3-prompt mean (36.91–46.20 on sustained rows) | retrieval PASS 8k/16k/32k/60k/123.7k · 2×26.5k PASS | **Preferred main candidate** · no material speed regression; broad quality benchmark still needed |
| **Qwen3.8-Flash-Next native HGN** | **Halogen 0.11.0 ROCm** · quality overlay | — | — | **44.66** short serving | **40.08 @64k · 38.03 @~126k** | **Aligned performance reference** · identity review required |
| **Qwen3.8-Flash-Next Orca Q4_K_M + MTP7** | Nathanw **v0.7.6** Vulkan | — | — | **35.26** varied | **27.69 @64k · 25.89 sustained @126k** | **Uncensored winner / fallback** |
| Qwen3.8-Flash-Next AP-IQ4_XS | Nathanw v0.7.3 Vulkan | 428 | 373 | 30.1 t/s | 29.4–30.5 EN/CZ | Superseded overall winner |
| **Qwen3.8-27B ROCmFP4 FAST** (+MTP n-max 2) | Laurent Vulkan HIP | 61 | 56 | 14.1 | **20.2** CZ (73% acc) | **Full agent winner** (cache-reuse) |
| **Qwen3.8-27B heretic-ara + MTP** | HIP ROCmFPX | 335* | 308* | 14.4 → **18.9** MTP | — | Uncensored worker |
| **Qwen3.8-27B cyjin IQ4_XS** | Nathanw | 334 | 308 | 13.3 | 13.3 | Dropped (slower than heretic) |
| **GLM-5.3-Flash AJ-IQ2_XXS (320B MoE)** | Unsloth MIX ROCm gfx1151 | ~100† | — | **14.63** | 14.4 @128k KV | Big-MoE winner (128k KV on this box) |
| **Signal 3.8-27B AP-Q4_K_XL** | Nathanw v0.7.3 Vulkan0 | **190.9** | **183.1** | **11.9** t/s | 19.3 CZ / 29.2 code (probe) | 2026-09-12 measured · MTP acc 0.60–0.90 |
| **Ornith 1.5-9B Q4_0 ROCMFP4** | Vulkan0 (local build) | **990.7** | **842.8** | **40.7** t/s | 34.2–38.9 (probe) | 2026-09-12 measured · fastest 27B-worker prefill |
| **Nex N2.5-mini ROCmFP4 STRIX_LEAN** | HaloFPX Vulkan0 | 650 | 581 | **81.6** t/s | 78.5 @8k | **Quality REJECT** (CZ/EN garbage; weights deleted) |
| **CIRU-STRIX-Orca (historical v3)** | CIRU v3 ROCm + PLE + MTP depth-6 | ~24 | — | **3.3** t/s decode · MTP acc 0.25–0.32 | — | **REJECT in v3 2026-09-12**; distinct [v4.4.1 retest](flash-next-gufo-ciru-halogen-20260925.md) |

\* cyjin/heretic numbers measured on qwen38-27b.md three-arm control rows.
\† GLM short-prompt prefill ~99–103 t/s (server, Unsloth MIX b10715).

## Detail 2026-09-12 kanban sweep (full numbers)

| Model | llama-bench pp512 (runs) | llama-bench pp16k (runs) | llama-bench tg64 (runs) | API probe prefill/decode (cold, warm, CZ, code, refusal) |
|---|---|---|---|---|
| Signal 3.8-27B AP-Q4_K_XL | 190.9 / 172.4 | 183.1 / 164.8 | 11.88 / 11.18 | 207.6→92.2 / 18.6–29.2 · refused=false |
| Ornith 1.5-9B Q4_0 ROCMFP4 | 990.7 / 694.8 | 842.8 / 560.2 | 40.72 / 36.51 | 750.8→287.6 / 34.2–38.9 · refused=false |
| CIRU-STRIX-Orca | — invalid JSON (bench) — | — | — | partial: 5.8 / 9.5 t/s (1 task) |

Evidence: `records/benchmarks/kanban-2026-09-12/` (bench JSON + probe JSON + server logs; CIRU: ciru-strix-orca-server2.log).

## CIRU-STRIX-Orca retest 2026-09-12 (verdict)

Isolated server (CIRU v3 + PLE + MTP depth-6), n_ctx_slot 262144. Server timings:

| run | prompt eval | decode | draft acceptance |
|---|---|---|---|
| task 0 (593 tok) | 24.10 t/s | 3.26 t/s | 0.32 |
| task 19 (4 tok warm) | 2.96 t/s | 3.40 t/s | 0.25 |
| czech prose (89 tok) | 4.74 t/s | 6.96 t/s | 0.27 |

Decode ~3 t/s with MTP acceptance below 33% — deeper-than-expected draft overhead on RDNA3.5. Two subsequent tasks timed out (cancelled at 40+s + 90+s), server ended memory-pressured (104/24 GiB used). **Rejected for any production chat route**; not merged into any winner table.

## K2 Horizon candidate sweep · 2026-09-21

Three requested K2 Horizon candidates were tested serially on Hilbert with the ROCm llama.cpp build. None passed the loader gate; no Hermes route was changed. [Full report with exact files, SHA-256 hashes, commands and raw loader errors](k2-horizon-candidates-20260921.md).

| Candidate | Artifact / gate | Verdict |
|---|---|---|
| `darkc0de/K2-Horizon-3.7B-heretic-xortron` | Safetensors + custom Transformers code; no GGUF | **BLOCKED** preflight |
| `geantendormi/K2-Horizon-7B-Uno-Uncensored-GGUF` | `unknown model architecture: 'k2-horizon'` | **BLOCKED** loader |
| `kingjones777/K2-Horizon-7B-ROCmFP4-GGUF` | Tensor type 100 in `blk.0.attn_k.weight` unsupported by loader | **BLOCKED** loader |

The same sweep records the preceding MiniCPM5 Q8_0 and Bonsai 2 Hermes-agent gates. Neither passed the main-agent acceptance bar.

## Ornith 1.5 9B Abliterated · main-agent gate · 2026-09-21

**Promoted as the current small uncensored local main-agent candidate.** The `Q4_0_ROCMFP4_STRIX_LEAN` artifact passed the model-specific ROCmFPX loader, short direct responses, direct tool calls, a full Hermes no-tool turn, a full Hermes tool loop, 63,029-token retrieval, and a 117,830-token retrieval at a 131,072 slot. [Full report with hash, runtime, exact gates and the Halogen coexistence failure](ornith-abliterated-20260921.md).

| Model | Runtime | Main gates | Verdict |
|---|---|---|---|
| **Ornith 1.5 9B Abliterated Q4_0_ROCMFP4_STRIX_LEAN** | ROCmFPX/b10715-derived Strix build | loader PASS · Hermes tool loop PASS · 63k retrieval PASS · 117.8k retrieval PASS | **Current local main candidate** |

The older coexistence rejection is superseded: a prior stop was a systemd conflict, not demonstrated OOM. A subsequent 2026-09-25 test ran the current abliterated Halogen worker at 62,437 prompt tokens alongside a responding Ornith service. Halogen decoded 420 tokens at 30.95 tok/s after 54.40 s prefill; Ornith replied in 1.81 s. Both services were active afterward. [Full current evidence and caveats](flash-next-gufo-ciru-halogen-20260925.md). Neither a real reboot nor a multi-day soak was performed.
