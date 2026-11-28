#!/bin/bash
# ComfyUI for an M4 step, as scripts/m4_look.sh starts it: --disable-pinned-memory, a 2 s RAM/swap/VRAM sampler and a
# guard that interrupts and frees under 1 GB available for 10 s. Writes renders/m4/logs/comfy.pid; stop with comfy_down.sh.
set -e
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
L=renders/m4/logs; tag=${1:-staged}
curl -s -m 2 http://127.0.0.1:8188/system_stats > /dev/null && { echo "a ComfyUI is already up on 8188"; exit 1; }
nohup ~/ComfyUI/.venv/bin/python ~/ComfyUI/main.py --listen 127.0.0.1 --port 8188 --disable-pinned-memory > $L/comfy_$tag.log 2>&1 &
CP=$!; echo $CP > $L/comfy.pid
nohup bash -c "low=0; while kill -0 $CP 2> /dev/null; do a=\$(awk '/MemAvailable/ {print \$2}' /proc/meminfo); s=\$(awk '/SwapTotal/ {t=\$2} /SwapFree/ {f=\$2} END {print t-f}' /proc/meminfo); v=\$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1); echo \"\$(date +%T) avail_kb=\$a swap_used_kb=\$s vram_mib=\$v\" >> $L/mem_$tag.log; if [ \$a -lt 1048576 ]; then low=\$((low+1)); else low=0; fi; if [ \$low -ge 5 ]; then echo \"\$(date +%T) GUARD\" >> $L/mem_$tag.log; curl -s -X POST http://127.0.0.1:8188/interrupt > /dev/null; curl -s -X POST -H 'Content-Type: application/json' -d '{\"unload_models\": true, \"free_memory\": true}' http://127.0.0.1:8188/free > /dev/null; low=0; fi; sleep 2; done" > /dev/null 2>&1 &
for _ in $(seq 120); do curl -s -m 2 http://127.0.0.1:8188/system_stats > /dev/null && break; sleep 1; done
curl -s -m 2 http://127.0.0.1:8188/system_stats > /dev/null && echo "ComfyUI up (pid $CP)" || { echo "ComfyUI didn't start"; kill $CP; exit 1; }
