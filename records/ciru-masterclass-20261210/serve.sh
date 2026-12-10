#!/usr/bin/env bash
# Spustí Ciru MASTERCLASS (Qwen4 35B A3B) na Loom 0.3.0 — Strix Halo preset.
# Pozor: sezer ~110 GB unified memory — před spuštěním vypnout Talus.
MODEL_DIR="${MODEL_DIR:-/mnt/c/AI-Models/Qwen4-35B-A3B-Ciru-MASTERCLASS}"
PRESET="${PRESET:-vision-dflash-1m-c8}"
PORT="${PORT:-18089}"
MEMORY_BYTES="${MEMORY_BYTES:-110000000000}"
exec ~/venvs/loom-qwen4/bin/loom-serve \
  --model="$MODEL_DIR/model.json" \
  --preset="$PRESET" \
  '--device=amdgpu://?completion_spin_ns=4294967295' \
  --pool_backing=elastic --memory_bytes=$MEMORY_BYTES \
  --listen=127.0.0.1:$PORT --heartbeat_ms=1000
