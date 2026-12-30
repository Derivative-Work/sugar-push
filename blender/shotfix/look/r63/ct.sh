#!/bin/bash
# ct.sh: camera and clothes tries for the melt: <name>|<shot>|<frames>|<json for CAMTEST>
cd /home/antiai-aiclub/Projects/sugar-push; export O=renders/m5/look63/t; mkdir -p $O
t() { IFS='|' read n s f c <<< "$1"; W="--wear codex:scratch/codex/look55/s8/couple_codex.blend"; CAMTEST="$c" blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r56/look56_clear.json $W --coils clone_lead1 --traced 24 --what shot --shot $s --frames $f --out $O/$n > $O/$n.log 2>&1 && echo "T OK $n $(date +%T)" || { echo "T FAIL $n"; grep "Error\|assert" $O/$n.log | tail -3; }; }; export -f t
grep . "$1" | xargs -d '\n' -P 2 -I{} bash -c 't "$1"' _ {}
