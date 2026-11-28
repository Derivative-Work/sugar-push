#!/bin/bash
# M4 staged artifacts (decisions 37): the staged depth guide, her mask and route (a) for S8.4 and S6.3, two Blender
# processes at once (no ComfyUI), with a 2 s memory sampler.
set -e
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
L=renders/m4/logs
( while true; do echo "$(date +%T) avail_kb=$(awk '/MemAvailable/ {print $2}' /proc/meminfo) swap_used_kb=$(awk '/SwapTotal/ {t=$2} /SwapFree/ {f=$2} END {print t-f}' /proc/meminfo) vram_mib=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1)" >> $L/mem_stage.log; sleep 2; done ) &
SP=$!
pids=()
for s in S8.4 S6.3; do
    OMP_NUM_THREADS=2 /usr/bin/time -f "$s %e s, %M KB" blender -b --factory-startup -t 4 --python blender/m4_stage.py -- \
        --shot "$s" --what depth,mask,final > "$L/stage_$s.log" 2>&1 & pids+=($!)
done
rc=0; for p in "${pids[@]}"; do wait "$p" || rc=1; done
kill $SP
grep -h "M4STAGE \(depth\|mask\|final\)\|joints_max_dev\|%M\| s, " $L/stage_S8.4.log $L/stage_S6.3.log | cut -c1-200
exit $rc
