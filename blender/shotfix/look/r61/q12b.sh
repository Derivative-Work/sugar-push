#!/bin/bash
# q12b.sh: the second half of S6.4's guide, beside q12, once S6.9's guide is there (two Blenders at most)
cd /home/antiai-aiclub/Projects/sugar-push; until grep -q "Q13 done" renders/m5/look61/q13.log; do sleep 2; done; T=renders/m5/look61/traced/S6.4_hands
HEAVY=1 scripts/power_run.sh m5_look61_sculptb "scripts/m5/capped.sh 18 bash scratch/m5_review/r50/guard.sh 'blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r56/look56_clear.json --wear codex:scratch/codex/look55/k2/couple_codex.blend --hands scratch/m5_review/r61/hands_S6.4.json --rings config/m5_rings.json --traced 64 --what shot --shot S6.4 --frames 3482-3519 --out $T > ${T}_b.log 2>&1'"; echo "Q12B done $(date +%T)"
