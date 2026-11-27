#!/bin/bash
# M4 look test, phase 2 (config/m4_look.json; decisions 4): every GPU step in order, one GPU job at a time.
#   scripts/m4_look.sh check      # the machine free? (no other GPU job, RAM and disk); nothing else runs without it
#   scripts/m4_look.sh blender    # cameras and pose guides (CPU), then routes (a) and the guides: 3 Blender processes
#   scripts/m4_look.sh ref        # ComfyUI up; FLUX.2 [dev]: the Follow's reference, 6 seeds; ComfyUI down
#   (review the takes; set config/m4_look.json follow.pick to the picked file name)
#   scripts/m4_look.sh gen        # ComfyUI up; FLUX.2: her face, the keyframes, the stills; /free; LTX-2.3: routes
#                                 # (b) and (c), the dial; ComfyUI down
#   scripts/m4_look.sh review     # side by sides with the draft audio, the dial row, the contact sheet (CPU)
# Each stage skips takes that already exist, so a stage reruns where it stopped. Logs: renders/m4/logs/.
# Memory (38 GB of RAM against the 32 GB card): ComfyUI as All Systems Operational ran it on this machine (its production
# log 11 and 46: no extra flags, one job at a time, FLUX freed before LTX, stopped afterwards; peak 37.0-37.3 GB used,
# swap +3 GB, nothing killed), never alongside Blender; a sampler logs RAM, swap and VRAM every 2 s, and a guard
# interrupts the queue and frees the models if available RAM stays under 1.0 GB for 10 s.
set -e
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
LOGS=renders/m4/logs
mkdir -p "$LOGS"
PY=.venv/bin/python
COMFY=~/ComfyUI
COMFY_FLAGS=${M4_COMFY_FLAGS---disable-pinned-memory}   # the lead's answer: unpinned from the first run (37 of 38 GB was too close)
stage=${1:?stage: check|blender|ref|gen|review}

check() {
    local used avail freegb
    used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1)
    avail=$(awk '/MemAvailable/ {printf "%d", $2/1048576}' /proc/meminfo)
    freegb=$(df -BG --output=avail ~ | tail -1 | tr -dc 0-9)
    echo "[m4] GPU ${used} MiB used; RAM ${avail} GB available; disk ${freegb} GB free" | tee -a "$LOGS/pipeline.log"
    nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader | tee -a "$LOGS/pipeline.log"
    if [ "$used" -gt 1500 ] || [ "$avail" -lt 30 ] || [ "$freegb" -lt 40 ]; then
        echo "[m4] the machine is busy or short: not starting" | tee -a "$LOGS/pipeline.log"; exit 1
    fi
    if curl -s -m 2 http://127.0.0.1:8188/system_stats > /dev/null; then
        echo "[m4] a ComfyUI is already up on 8188 (another project's?): not starting" | tee -a "$LOGS/pipeline.log"; exit 1
    fi
}

sampler() {   # RAM / swap / VRAM every 2 s while the given PID lives; the guard frees the models under 1 GB available
    local pid=$1 out=$2 low=0
    while kill -0 "$pid" 2> /dev/null; do
        local a s v
        a=$(awk '/MemAvailable/ {print $2}' /proc/meminfo)
        s=$(awk '/SwapTotal/ {t=$2} /SwapFree/ {f=$2} END {print t-f}' /proc/meminfo)
        v=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1)
        echo "$(date +%T) avail_kb=$a swap_used_kb=$s vram_mib=$v" >> "$out"
        if [ "$a" -lt 1048576 ]; then low=$((low + 1)); else low=0; fi
        if [ "$low" -ge 5 ]; then
            echo "$(date +%T) GUARD: under 1 GB available for 10 s: interrupt and free" >> "$out"
            curl -s -X POST http://127.0.0.1:8188/interrupt > /dev/null || true
            curl -s -X POST -H 'Content-Type: application/json' -d '{"unload_models": true, "free_memory": true}' \
                http://127.0.0.1:8188/free > /dev/null || true
            low=0
        fi
        sleep 2
    done
}

comfy_up() {
    "$COMFY/.venv/bin/python" "$COMFY/main.py" --listen 127.0.0.1 --port 8188 $COMFY_FLAGS > "$LOGS/comfy_$1.log" 2>&1 &
    COMFY_PID=$!
    sampler "$COMFY_PID" "$LOGS/mem_$1.log" &
    for _ in $(seq 120); do curl -s -m 2 http://127.0.0.1:8188/system_stats > /dev/null && break; sleep 1; done
    curl -s -m 2 http://127.0.0.1:8188/system_stats > /dev/null || { echo "[m4] ComfyUI didn't start"; kill "$COMFY_PID"; exit 1; }
    trap 'kill $COMFY_PID 2> /dev/null || true' EXIT
    echo "[m4] ComfyUI up (pid $COMFY_PID, flags '${COMFY_FLAGS}')" | tee -a "$LOGS/pipeline.log"
}

comfy_down() {
    kill "$COMFY_PID" 2> /dev/null || true
    wait "$COMFY_PID" 2> /dev/null || true
    trap - EXIT
    echo "[m4] ComfyUI stopped; $(awk '/MemAvailable/ {printf "%d", $2/1048576}' /proc/meminfo) GB available" | tee -a "$LOGS/pipeline.log"
}

t0=$SECONDS
stamp() { echo "[m4] $1: $((SECONDS - t0)) s" | tee -a "$LOGS/pipeline.log"; }

case "$stage" in
check) check ;;
blender)
    check
    # the dance's footwork cache is keyed on config/seeds.json among others (dance_steps._feet_cache_path), so M4's new
    # seed names invalidate it: rebuilt once as scripts/m3_dance.sh builds it (sizes, then the whips in parallel; CPU,
    # minutes on 20 processes). Deterministic: blender/m4_shots.py prints the window's joints against round 23's
    BLENDER_PY=$(blender -b --factory-startup --python-expr "import sys; print('BLENDER_PY=' + sys.executable)" | sed -n 's/^BLENDER_PY=//p')
    DANCE_SIZES_TO="$PWD/cache/dance_plan/sizes.json" blender -b --factory-startup --python blender/dance.py -- --span verse1 \
        > "$LOGS/footwork_sizes.log" 2>&1
    OMP_NUM_THREADS=1 DANCE_PLAN_JOBS=${DANCE_PLAN_JOBS:-20} "$BLENDER_PY" scripts/m3_dance_plan.py cache/dance_plan/sizes.json \
        2>&1 | tee "$LOGS/footwork.log"
    stamp "footwork cache"
    $PY -I scripts/m4_camera.py --pose --sheet | tee "$LOGS/camera.log"
    # gate: the rebuilt footwork must reproduce round 23's joints exactly over every window before anything renders
    pids=()
    for s in S2.2 S6.3 S8.4; do
        OMP_NUM_THREADS=1 blender -b --factory-startup --python blender/m4_shots.py -- --shot "$s" --dry \
            > "$LOGS/gate_$s.log" 2>&1 & pids+=($!)
    done
    rc=0; for p in "${pids[@]}"; do wait "$p" || rc=1; done; [ "$rc" = 0 ]
    $PY -I - "$LOGS" <<'PYEOF' | tee -a "$LOGS/pipeline.log"
import json, re, sys
from pathlib import Path
bad = []
for s in ("S2.2", "S6.3", "S8.4"):
    line = next(l for l in (Path(sys.argv[1]) / f"gate_{s}.log").read_text().splitlines() if l.startswith("M4SHOT setup"))
    r = json.loads(line[len("M4SHOT setup "):])
    print(f"[m4] gate {s}: joints vs round 23 {r['joints_max_dev_m']}, camera {r['camera_dev_m']}, solve {r['solve_s']} s")
    if max(r["joints_max_dev_m"].values()) > 1e-6 or r["camera_dev_m"] > 1e-6:
        bad.append(s)
if bad:
    print(f"[m4] GATE FAILED: {bad} differ from round 23; not rendering")
    sys.exit(1)
PYEOF
    stamp "gate: round 23's joints reproduced"
    stamp "cameras, framing, pose guides"
    # three shots at once, each one Blender process (about 1 GB of RAM each to set up; Eevee on the GPU)
    sampler $$ "$LOGS/mem_blender.log" & SAMPLER=$!
    pids=()
    for s in S2.2 S6.3 S8.4; do
        OMP_NUM_THREADS=2 /usr/bin/time -f "$s %e s, %M KB" blender -b --factory-startup -t 4 --python blender/m4_shots.py -- \
            --shot "$s" --what depth,mask,final > "$LOGS/blender_$s.log" 2>&1 & pids+=($!)
    done
    rc=0; for p in "${pids[@]}"; do wait "$p" || rc=1; done
    kill "$SAMPLER" 2> /dev/null || true
    [ "$rc" = 0 ]
    grep -h '"joints_max_dev_m"' "$LOGS"/blender_S*.log | sed -n 's/.*"joints_max_dev_m": \({[^}]*}\).*/joints vs round 23: \1/p' \
        | tee -a "$LOGS/pipeline.log"
    $PY -I scripts/m4_look.py prep | tee -a "$LOGS/prep.log"
    stamp "routes (a), depth and mask guides"
    ;;
ref)
    check; comfy_up ref
    $PY -I scripts/m4_look.py ref | tee -a "$LOGS/ref.log"
    comfy_down; stamp "the Follow's reference"
    $PY -I scripts/m4_review.py --refs | tee -a "$LOGS/ref.log"
    ;;
gen)
    check; comfy_up gen
    $PY -I scripts/m4_look.py face | tee -a "$LOGS/gen.log"
    $PY -I scripts/m4_look.py frames | tee -a "$LOGS/gen.log"
    $PY -I scripts/m4_look.py stills | tee -a "$LOGS/gen.log"
    stamp "FLUX.2: face, keyframes, stills"
    curl -s -X POST -H 'Content-Type: application/json' -d '{"unload_models": true, "free_memory": true}' \
        http://127.0.0.1:8188/free > /dev/null
    $PY -I scripts/m4_look.py b | tee -a "$LOGS/gen.log"
    $PY -I scripts/m4_look.py c | tee -a "$LOGS/gen.log"
    $PY -I scripts/m4_look.py dial | tee -a "$LOGS/gen.log"
    comfy_down; stamp "LTX-2.3: routes (b) and (c), the dial"
    ;;
review)
    $PY -I scripts/m4_review.py | tee "$LOGS/review.log"
    stamp "review"
    ;;
*) echo "unknown stage $stage"; exit 1 ;;
esac
