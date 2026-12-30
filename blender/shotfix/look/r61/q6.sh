#!/bin/bash
# q6.sh: after the takes: his skin of S6.4 (his body is called cast_lead1_Human)
cd /home/antiai-aiclub/Projects/sugar-push; until grep -q "Q5 done" renders/m5/look61/q5.log; do sleep 3; done
HEAVY=1 scripts/power_run.sh m5_look61_skin_b "scripts/m5/capped.sh 24 bash scratch/m5_review/r50/guard.sh 'blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r61/look61_skin_his.json --wear codex:scratch/codex/look55/k2/couple_codex.blend --traced 24 --what shot --shot S6.4 --frames 3440-3519 --out renders/m5/look61/skin2/S6.4 > renders/m5/look61/skin2_S6.4b.log 2>&1'"
echo "Q6 done $(date +%T)"
