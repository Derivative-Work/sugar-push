#!/bin/bash
# plain.sh: after the guide: S4.5a's plain render (the light the take is put under) and its rings (decisions 261), two Blenders at a time
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look75; X=scratch/m5_review
P() { blender -b --factory-startup -t 10 --python-exit-code 1 --python $X/r50/look51.py -- "$@" --what shot --shot S4.5a > $O/$N.log 2>&1 && echo "OK $N $(date +%T)" || { echo "FAIL $N"; grep Error $O/$N.log | tail -2; }; }
(N=plain; P --look51 $X/r60/look60_plain.json --noskin --frames 1796-1915 --out $O/plain) & sleep 12
(N=rings; P --look51 $X/r58/look58_ring.json --wear codex:scratch/codex/look55/c1/couple_codex.blend --rings config/m5_rings.json --ringpass 1 --traced 48 --frames 1796-1915 --out $O/rings) & wait
