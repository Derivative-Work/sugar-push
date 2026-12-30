#!/bin/bash
# heads.sh: S8.3's guide with the lead as either other man, only the box round his head (production log 253); two Blenders at most
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look/render
r() { blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r56/look56_clear.json --wear codex:scratch/codex/look55/s8/couple_codex.blend --waves clone_ --man $1 --traced 64 --border 270,30,660,335 --what shot --shot S8.3 --frames 4689-4768 --out $O/S8.3_$1 > $O/S8.3_$1.log 2>&1; echo "$1 exit $? $(date +%T)"; }
r silver & sleep 3; r bald & wait
