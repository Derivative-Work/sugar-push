#!/bin/bash
# Dial v2 (config dial_v2), one GPU job at a time: ComfyUI as scripts/m4_look.sh starts it (--disable-pinned-memory,
# the 2 s sampler and the RAM guard), the cloned-crowd keyframe, a pause for the agent's look at it (renders/m4/logs/
# dial2.proceed or dial2.abort), then /free and the LTX takes; ComfyUI stopped at the end.
set -e
cd /home/antiai-aiclub/Projects/sugar-push
L=renders/m4/logs
PY=.venv/bin/python
rm -f $L/dial2.proceed $L/dial2.abort
~/ComfyUI/.venv/bin/python ~/ComfyUI/main.py --listen 127.0.0.1 --port 8188 --disable-pinned-memory > $L/comfy_dial2.log 2>&1 &
CP=$!
trap 'kill $CP 2> /dev/null || true' EXIT
( low=0; while kill -0 $CP 2> /dev/null; do a=$(awk '/MemAvailable/ {print $2}' /proc/meminfo); s=$(awk '/SwapTotal/ {t=$2} /SwapFree/ {f=$2} END {print t-f}' /proc/meminfo); v=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1); echo "$(date +%T) avail_kb=$a swap_used_kb=$s vram_mib=$v" >> $L/mem_dial2.log; if [ "$a" -lt 1048576 ]; then low=$((low+1)); else low=0; fi; if [ $low -ge 5 ]; then echo "$(date +%T) GUARD" >> $L/mem_dial2.log; curl -s -X POST http://127.0.0.1:8188/interrupt > /dev/null; curl -s -X POST -H 'Content-Type: application/json' -d '{"unload_models": true, "free_memory": true}' http://127.0.0.1:8188/free > /dev/null; low=0; fi; sleep 2; done ) &
for _ in $(seq 120); do curl -s -m 2 http://127.0.0.1:8188/system_stats > /dev/null && break; sleep 1; done
echo "[m4] ComfyUI up (pid $CP)"
t0=$SECONDS
$PY -I scripts/m4_look.py clone 2>&1 | tee -a $L/dial2.log
echo "[m4] clone keyframe: $((SECONDS - t0)) s; waiting for the agent's look"
until [ -e $L/dial2.proceed ] || [ -e $L/dial2.abort ]; do sleep 2; done
if [ -e $L/dial2.abort ]; then echo "[m4] aborted after the clone keyframe"; exit 0; fi
if [ -s $L/dial2.proceed ]; then $PY -I scripts/m4_look.py clone 2>&1 | tee -a $L/dial2.log; fi   # a retake if the agent moved the first
curl -s -X POST -H 'Content-Type: application/json' -d '{"unload_models": true, "free_memory": true}' http://127.0.0.1:8188/free > /dev/null
$PY -I scripts/m4_look.py dial2 2>&1 | tee -a $L/dial2.log
echo "[m4] dial v2 done: $((SECONDS - t0)) s"
