#!/bin/bash
# w1.sh <tag>: one frame of two shots with the copies' new hair
cd /home/antiai-aiclub/Projects/sugar-push; T=renders/m5/look63/t/w_$1; mkdir -p $T
for x in "S8.4 4911" "S8.1 4467" "S8.2 4650"; do set -- $x; blender -b --factory-startup -t 16 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r56/look56_clear.json --wear codex:scratch/codex/look55/s8/couple_codex.blend --waves clone_ --traced 64 --what shot --shot $1 --frames $2-$2 --out $T/$1 > $T/$1.log 2>&1 && echo "W OK $1" || { echo "W FAIL $1"; tail -4 $T/$1.log; }; done
