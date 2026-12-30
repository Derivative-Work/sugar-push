#!/bin/bash
# q13.sh: S6.9 again: the new lead's hair as short coils in the guide
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look
HEAVY=1 scripts/power_run.sh m5_look61_curls "scripts/m5/capped.sh 18 bash scratch/m5_review/r50/guard.sh 'blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r56/look56_clear.json --wear codex:scratch/codex/look55/k2/couple_codex.blend --coils lead1 --traced 64 --what shot --shot S6.9 --frames 3939-4002 --out $O/render/S6.9 > $O/render/S6.9.log 2>&1'"
.venv/bin/python scripts/m5/look.py prep S6.9; echo "Q13 done $(date +%T)"
