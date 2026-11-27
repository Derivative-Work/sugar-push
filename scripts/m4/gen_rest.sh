#!/bin/bash
# the rest of `scripts/m4_look.sh gen` on the ComfyUI already up (pid 1463832, --disable-pinned-memory, sampler on),
# after the keyframe restyle fix (v2, denoise 0.6)
set -e
cd /home/antiai-aiclub/Projects/sugar-push
PY=.venv/bin/python
t0=$SECONDS
$PY -I scripts/m4_look.py frames 2>&1 | tee -a renders/m4/logs/gen.log
echo "[m4] FLUX keyframes done: $((SECONDS - t0)) s"
curl -s -X POST -H 'Content-Type: application/json' -d '{"unload_models": true, "free_memory": true}' http://127.0.0.1:8188/free > /dev/null
echo "[m4] FLUX freed"
for j in b c dial; do $PY -I scripts/m4_look.py $j 2>&1 | tee -a renders/m4/logs/gen.log; echo "[m4] LTX $j done: $((SECONDS - t0)) s"; done
