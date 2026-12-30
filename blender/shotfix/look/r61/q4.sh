#!/bin/bash
# q4.sh: after q3: his skin of S6.4 again (his body is "Human" without a number: the first pass was empty)
cd /home/antiai-aiclub/Projects/sugar-push; until grep -q "Q3 done" renders/m5/look61/q3.log; do sleep 4; done
.venv/bin/python - <<'P'
import json; d=json.load(open('scratch/m5_review/r61/look61_skin.json')); json.dump({"his": d["his"]}, open('scratch/m5_review/r61/look61_skin_his.json','w'), indent=1)
P
HEAVY=1 scripts/power_run.sh m5_look61_skin "scripts/m5/capped.sh 24 bash scratch/m5_review/r50/guard.sh 'blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r61/look61_skin_his.json --wear codex:scratch/codex/look55/k2/couple_codex.blend --traced 24 --what shot --shot S6.4 --frames 3440-3519 --out renders/m5/look61/skin2/S6.4 > renders/m5/look61/skin2_S6.4.log 2>&1'"
echo "Q4 done $(date +%T)"
