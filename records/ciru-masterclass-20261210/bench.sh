#!/usr/bin/env bash
# Noční benchmark Ciru MASTERCLASS — BEZ LLM (no_agent cron).
# Veškerý noise jde do logu; na stdout jen finální české shrnutí (doručí se do chatu).
set -uo pipefail
cd ~/Projekty/ciru-masterclass
STAMP=$(date +%F-%H%M)
mkdir -p bench
LOG=bench/run-$STAMP.log
MODEL=/mnt/c/AI-Models/Qwen4-35B-A3B-Ciru-MASTERCLASS

{
  echo "== Ciru bench $STAMP =="
  if [ ! -f "$MODEL/model.json" ]; then echo "MODEL NENI STAŽEN"; exit 1; fi

  echo "-- stop Talus"
  systemctl --user stop talus-qwen.service; sleep 5

  echo "-- start loom-serve (vision-dflash-1m-c8)"
  PORT=18089 PRESET=vision-dflash-1m-c8 MEMORY_BYTES=110000000000 \
    bash serve.sh > bench/serve-$STAMP.log 2>&1 &
  SERVE_PID=$!
  UP=0
  for i in $(seq 1 180); do
    curl -sf http://127.0.0.1:18089/v1/models >/dev/null 2>&1 && { UP=1; break; }
    kill -0 $SERVE_PID 2>/dev/null || break
    sleep 5
  done
  if [ "$UP" != "1" ]; then
    echo "LOOM NENABEHL — tail:"; tail -20 bench/serve-$STAMP.log
  else
    echo "-- bench"
    python3 bench.py 18089 > bench/bench-$STAMP.json 2>&1 || true
    cat bench/bench-$STAMP.json
  fi

  echo "-- cleanup"
  kill $SERVE_PID 2>/dev/null; pkill -f "loom[-]serve" 2>/dev/null; sleep 8
  systemctl --user start talus-qwen.service
  TALUS=0
  for i in $(seq 1 36); do
    curl -sf http://127.0.0.1:18087/v1/models >/dev/null 2>&1 && { TALUS=1; break; }
    sleep 5
  done
  echo "-- talus: $([ $TALUS = 1 ] && echo OK || echo NENI_OK)"
  echo "== hotovo =="
} >> "$LOG" 2>&1

# --- finální shrnutí na stdout (= co uvidí Tom v chatu) ---
python3 - "$LOG" <<'PY'
import json, re, sys
log = open(sys.argv[1]).read()
if "MODEL NENI STAŽEN" in log:
    print("❌ Noční benchmark MASTERCLASS: model nebyl stažen."); sys.exit()
j = None
for m in re.finditer(r'^\{', log, re.M):
    try:
        j = json.JSONDecoder().raw_decode(log[m.start():])[0]
        break
    except Exception:
        continue
talus = "✅ Talus po běhu OK." if "talus: OK" in log else "❌ Talus po běhu NEBEŽÍ — zkontrolovat talus-qwen.service!"
if not j or "results" not in j:
    tail = "\n".join(log.strip().splitlines()[-15:])
    print(f"❌ Noční benchmark MASTERCLASS se neuskutečnil.\n{talus}\n```\n{tail}\n```"); sys.exit()
rows = "\n".join(f"- {r['task']}: **{r['tok_s']} tok/s** ({r['tokens']} tok, {r['finish']})" for r in j["results"])
print(f"📊 Bench Ciru MASTERCLASS (vision-dflash-1m-c8)\n{rows}\n- **pooled: {j['pooled_tok_s']} tok/s**\n"
      f"Pro srovnání — Talus Qwen3.8: kód ~150, prose ~110 tok/s.\n{talus}")
PY
