#!/bin/bash
# q12.sh: S6.4's guide with the sculpted hands, whole; after the door
cd /home/antiai-aiclub/Projects/sugar-push; until grep -q "LANE B done" renders/m5/look61/laneB.log; do sleep 2; done; T=renders/m5/look61/traced/S6.4_hands; mkdir -p $T
HEAVY=1 scripts/power_run.sh m5_look61_sculpt "scripts/m5/capped.sh 20 bash scratch/m5_review/r50/guard.sh 'blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r56/look56_clear.json --wear codex:scratch/codex/look55/k2/couple_codex.blend --hands scratch/m5_review/r61/hands_S6.4.json --rings config/m5_rings.json --traced 64 --what shot --shot S6.4 --frames 3440-3519 --out $T > $T.log 2>&1'"; echo "Q12 done $(date +%T)"
