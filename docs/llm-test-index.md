# LLM test index · Hilbert / Strix Halo

Measured results, acceptance gates, and negative experiments. Start with the [master comparison](model-comparison.md) for numbers and the [live page](../strix-halo.html) for the reader-facing dashboard. **Historical recipes are not current service state.** Do not equate `llama-bench`, server decode, request wall time, and Hermes task outcomes.

## [Project Maya 1.2.28 · Mistral 5 Nano Maya-M](maya-1228-mistral5-maya-m-20261218.md)

Maya-M (`IQ3_S`, 45.9 GB + 3.3 GB vision, 131,072 ctx, MTP auto) cold sweep: **8.5k 1 179 prefill / 39.1 decode · 17.1k 1 193 / 41.8 · 34.1k 1 184 / 47.9 · 68.4k 1 148 / 46.9 · 125.0k 1 087 / 44.6 · 129.4k 1 083 / 39.7** tok/s (cache ≈ 0). ~6.4× prefill and ~1.6× decode over Maya-L on the same APU, within ~10–15 % of the Talus Qwen3.8 Flash-Next prefill. 130k target words → HTTP 400. Maya-L v1.2.28 unchanged (188 / 32 at 4.4k). Vendor AA claims (FrontierCode 28.2 vs 27.1) are not locally reproduced. [Evidence](../records/maya-1228-20261218/)

## [Project Maya 1.2.27 · DeepSeek V4.1 Flash 1214 and Mistral 5 Nano](maya-1227-1214-mistral5-20261218.md)

DeepSeek 1214: baseline (`--vram-experts 0.8`) 444.9 → 659.7 tok/s prefill and 23.7–25.7 decode across 8.2k–130.5k; tuned (`0.95`, `DS4_YOCO_CONE=1`, `MAYA_DS4_PROMPT_SKIP=2`) 690.7 / 692.3 / 794.1 / 741.1 tok/s at 8.2k / 32.7k / 65.3k / 130.5k, decode 24–27, one repeat 371 under load average 13. Mistral 5 Nano Maya-L on `maya-nemochonk` (52.7 GiB, 12 s load): decode 24.2–27.5, prefill 166.9–193.4. [Records](../records/maya-1227-20261218/).

## [HTR-Loom-Serve · DeepSeek V4.1 Flash 1214 HTR 1.65BPW, 24 Dec](htr-1214-165-20261224.md)

HTR-W1.1 1.65 BPW pack on HRX/Loom (HTR-Loom-Serve-DeepSeek `f5534b5` + loom-compat patch): prefill **1,043 tok/s @1.8k · 1,736 tok/s @5.5k · 1,600 tok/s @47.7k**, decode **29.4–34.8 tok/s**, 1,048,576 ctx, 123/124 GB RAM, cold start ~10.5 min. Speed-only, single slot.

## Current pair and Flash-Next

- **[Qwen4-35B-A3B Ciru MASTERCLASS v6.1 · Loom DFlash2, 14 Dec](qwen4-ciru-masterclass-loom-20261214.md)**: **197.78** code · **93.07** prose · **212.20** JSON tok/s. Thinking off, 4,096 cap, 9/9 finished; 4/4 exact long-context probes, 2/3 exact shared-prefix probes. [Records](../records/ciru-masterclass-20261214/).
- **[Talus 0.1.3 + Strata vision front-end, 4 Nov](talus-vision-production-20261104.md)**: the configuration actually serving — abliterated `qwen3.8-flash-next-unsloth-ud-iq4_xs`, MTP head, 131,072 ctx, two slots (chat + worker), OCR in the same process. **1058–1385 tok/s prefill, 48.3–61.5 tok/s decode** from 2k to 66k, and at full window **1 270.8 tok/s prefill / 42.86 decode at 126 600 tokens** ([128k record](talus-128k-context-20261104.md)). [A/B against Strata with identical weights](talus-v013-vs-strata-20261104.md) (1.76–1.91× prefill) and [raw records](../records/talus-vision-20261104/).
- [Strata HIP / Orca IQ3_XXS,4 Oct](strata-strix-halo.md): actual inference, correct arithmetic/Czech and 64-token canary; slow in this tested configuration, no64k/128k gate.

- [Ornith 1.5 9B Abliterated](ornith-abliterated-20260921.md): loader, Hermes tool loop, 63k and 117.8k retrieval.
- [Halogen V2 abliterated · flash_serve 0.18.0, 11 Oct](halogen-v2-0180-20261011.md): sustained decode ~45 tok/s, MTP-accepted 65–81 tok/s, prefill 3.2–3.5k tok/s, cache reuse 13×, 96k/192k prefill + exact marker recall PASS. Port 8730 is raw TCP (engine); OpenAI API on 8731.
- [Ornith + Halogen coexistence correction](ornith-halogen-coexistence-correction.md): earlier systemd conflict, not proven OOM; historical slot configuration.
- [Halogen 64k worker proof](halogen-worker-64k.md): synthetic code/retrieval and worker policy; 64k setting is historical, current slot is 131,072.
- [Gufo PR #91 versus Halogen complete HTTP test, 28 Sep](gufo-pr91-halogen-e2e-20260928.md): fork stock/PR A/B and current abliterated HGN worker; cold, cached, decode, three marker depths. [18 synthetic response records](../records/benchmarks/gufo-pr91-halogen-20260928/).
- [Gufo **native container** base vs CIRU v4.4.1 Orca vs abliterated Halogen, 24–25 Sep](flash-next-gufo-ciru-halogen-20260925.md): different checkpoint/runtime configurations, 9k/62k/127k and Ornith concurrent controls. Do not attribute the native Gufo cold win to PR #91. [Synthetic response records and fixture](../records/benchmarks/flash-next-september-2026/README.md).
- [Native Halogen reference](qwen38-halogen.md) and [abliterated expert/overlay A/B](qwen38-halogen-abliterated.md): performance, quality and context gates. [Historical native summary](../records/benchmarks/qwen38-halogen-2026-09-16/halogen-native-summary.json) · [abliterated sweep](../records/benchmarks/qwen38-halogen-abliterated-2026-09-21/summary.json).
- [Flash-Next llama.cpp / Orca / AP-IQ4](qwen38-flash-next.md): Nathanw versions, MTP, 64k and 126k. [Chat + worker split](qwen-flash-next-chat-and-worker.md).
- [Signal Flash-Next compatibility](signal-38-flash-next-2026-09-20.md): distinguish loader/schema failures from speed measurements.
- [Worker-context synthetic proof records](../records/benchmarks/worker-context-proof/summary.json).

## DeepSeek V4.1 Flash (671B-class MoE, single host)

- [Gufo + ISTA IQ1_M backbone + Maya-S Engram drop-in, 1 Nov](gufo-deepseek-v41-iq1m-20261101.md): **24 tok/s decode and 1.2-1.3k tok/s prefill across 32k-128k context** on one Ryzen AI MAX+ 395. 120.72 GB IQ1_M backbone + 150.21 GiB Q6_K Engram borrowed from the Maya-S quantization, so the 110.6 GB stock Engram is never downloaded. Two request slots (`-j 2`) raise aggregate output **+36 %**; prompt lookup is **3.3x** on copy/edit work. QA gate **3/3** with thinking on (the earlier 2/3 came from a gate that ran `--think off`; reasoning models must be graded with reasoning enabled). Full replication recipe, [patch and scripts](../recipes/deepseek-v41/), [frozen logs](../records/benchmarks/gufo-iq1m-20261101/). **Research runtime, not production, and not comparable with the `ds4` Q2 rows below** - different runtime, different weights, different measurement method.

## Other models and negative gates

- [Qwen3.8 27B](qwen38-27b.md): ROCmFP4 FAST, MTP and heretic/cyjin comparisons.
- [GLM-5.3-Flash](glm-53-flash.md): ROCm vs Vulkan and 128k KV / 64k window.
- [Nex N2.5 Mini](nex-n25-mini.md): fast bench but rejected for Czech/English quality.
- [Kanban 12 Sep: Signal 27B / Ornith / CIRU v3](kanban-2026-09-12.md): historical CIRU v3 result must not be merged with v4.4.1.
- [K2 Horizon 3.7B/7B loader sweep](k2-horizon-candidates-20260921.md): blocked, not speed/quality benchmarks; also records MiniCPM5 and Bonsai gates.
- [DeepSeek V4.1 single-host inference and model-authored game QA](deepseek-v41-single-strix-halo.md), [overnight tasks](deepseek-v41-night-20260917.md), [second-pass speed experiments](deepseek-v41-speed2-20260917.md). [Tapper attempt measurements](../records/benchmarks/deepseek-v41-tapper-20260917/measurements.json). No accepted mobile game build and no certified replicated speedup.
- **Vendored DGX Spark project removed 2026-11-01.** `deepseek-v41-flash/` was a third-party NVIDIA DGX Spark implementation (v0.5.0, CUDA-only) vendored into this repo; its own test report recorded no GPU inference on gfx1151 and every gate was blocked, so the 23 MB copy was deleted. Only the owner's own Maya work was kept: [Maya AMD results](maya-amd-results.md), [EXL3 disk plan](exl3-disk-plan.md), [bench harness](../recipes/maya-bench/), [ops units](../recipes/maya-ops/).
- [Qwen Orca bilikaz recipe screening](../records/screenings/qwen-bilikaz-20260914/README.md): read-only metadata/compaction observation; no A/B throughput improvement established.

See [hardware and measurement rules](00-hardware.md). The page includes historical inline cards; this index is the entry point to complete reports and evidence. Private operational journals and raw user sessions are intentionally excluded.
