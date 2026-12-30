#!/bin/bash
# silver.sh <from> <to>: heads.sh's silver head again from where the memory cage stopped it (12 GB were too few for the beard), one Blender
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look/render
blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r56/look56_clear.json --wear codex:scratch/codex/look55/s8/couple_codex.blend --waves clone_ --man silver --traced 64 --border 270,30,660,335 --what shot --shot S8.3 --frames $1-$2 --out $O/S8.3_silver_$1 > $O/S8.3_silver_$1.log 2>&1; echo "silver $1 exit $? $(date +%T)"
