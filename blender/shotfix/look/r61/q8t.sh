#!/bin/bash
# q8t.sh: S6.4 with the sculpted hands of S5.8a, the new lead's skin: three frames, after q7
cd /home/antiai-aiclub/Projects/sugar-push; T=renders/m5/look61/s64_hands_test; mkdir -p $T
HEAVY=1 scripts/power_run.sh m5_look61_hands_t "scripts/m5/capped.sh 24 bash scratch/m5_review/r50/guard.sh 'blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r56/look56_clear.json --wear codex:scratch/codex/look55/k2/couple_codex.blend --hands scratch/m5_review/r61/hands_S6.4.json --rings config/m5_rings.json --traced 64 --what shot --shot S6.4 --frames 3445,3480,3510 --out $T > $T.log 2>&1'"; echo "Q8T done $(date +%T)"
