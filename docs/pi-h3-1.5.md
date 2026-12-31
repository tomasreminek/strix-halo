# pi-H3 1.5 on Strix Halo (ROCm / gfx1151)

Distilled **pi-H3 1.5** (4-step DWD adapter) in ComfyUI **0.50.0**, PyTorch **2.12.0+rocm7.13**,
Radeon 8060S `gfx1151` (124 GB unified RAM). Video **with native audio** (stereo AAC), 24 fps, dense attention
(BlockSparseAttention / Spark-Attn skipped), seed 4890, Czech dialogue in the prompt.

- Base: `minimax_h3_fl2va_pruned_int8_convrot.safetensors` (20.97 GB, `models/diffusion_models`)
- Text encoder: `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` (15.69 GB, runs on CPU, ~2 min load)
- VAE: `minimax_h3_video_vae_int8_convrot.safetensors` + `minimax_h3_audio_vae_fp32.safetensors`
- Adapter: `pi_h3_1_5_4step_dwd_adapter_int8_convrot.safetensors` (2.19 GB, `models/loras`, HF `Lakonik/pi-H3`)
- Nodes: ComfyUI-piFlow (`Load LakonLab Adapter`, `pi-Flow Scheduler`, `DWD Decode`, `MiniMaxH3SigmaShift` video 12 / audio 3)
- Sampler: 4 steps, euler, `min_raw_t 0`, `max_raw_t 1.0`, `final_step_size_scale 0.5`, shift 12 / 3
- `MiniMaxH3ImageToVideo`: `length` must be 4n+1 (243 = 10 s, 361 = 15 s)

## Measured wall time (one job at a time, FIFO queue)

| resolution | canvas | length | steps | wall time |
|---|---|---|---|---|
| **480p** | 864×480 | 10 s (243 f) | 4 | **10:25 – 10:51** (8 runs, median ~10:47) |
| **720p** | 1280×736 | 10 s (243 f) | 4 | **33:33** |
| **768p** | 1344×768 | 10 s (243 f) | 4 | **41:10** |
| **1080p** | 1920×1088 | 10 s (243 f) | 4 | **2:33:01** |
| **480p** | 864×480 | 15 s (361 f) | 4 | **24:26** |
| **720p** | 1280×736 | 15 s (361 f) | 4 | **1:20:24** |
| **768p** | 1344×768 | 15 s (361 f) | 4 | **OOM-killed at ~4 min** (host OOM killer) |
| **1080p** | 1920×1088 | 15 s (361 f) | 4 | not run (dropped from queue by the restart after the OOM) |

480p 10 s individual runs (same settings, different prompts):
10:32 (Prague, first run), 10:25 (Family Guy), 10:27 (Matrix), 10:39 (Simpsons), 10:47 (Moana),
10:51 (Aladdin), 10:51 (Princess Mononoke), 10:51 (Friends).

Scaling vs 480p 10 s (~10:45): 720p **3.1×**, 768p **3.8×**, 1080p **14.2×**.
Scaling vs length (same resolution, 243 → 361 frames = 1.49× more frames): 480p **2.3×**, 720p **2.4×** —
time grows faster than linearly with frame count (dense attention over 361 frames).

Cost split at 480p: 4 sampler steps ≈ 7 min (~105 s/step), model load ≈ 2.5 min (text encoder on CPU),
DWD decode + mux ≈ 1 min. Prompt format (`integrated_multimodal_description: [Shot 1] … overall_soundscape: … non_diegetic_music: …`)
and named main characters matter for quality.

## Notes

- **15 s at 768p+ does not fit in RAM** on this box with dense attention (124 GB unified, ~115 GB usable for the
  process): the 768p 15 s job was killed by the OOM killer ~4 min in, right after the 720p 15 s job had finished.
  Untested workarounds: chunked / block-sparse attention, lower canvas, or two 7.5 s jobs stitched.
- 1080p (1920×1080) is above the officially trained range (480p / 768p) — expect longer times and softer quality.
- FLUX Video Upscale (Comfy partner node) is cloud-only and needs a Comfy account login (`Unauthorized: Please login first`).
- Local SeedVR2 7B int8 upscale (1080p) was tried: 1-step sampler 3:48, then tiled VAE decode ran >45 min without output → interrupted on gfx1151.
- Model licence: MiniMax H3 (see upstream); pi-H3 adapters: Lakonik/pi-H3.
