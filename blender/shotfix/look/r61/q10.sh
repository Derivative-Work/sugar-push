#!/bin/bash
# q10.sh: the door's corner of S6.7 eight times as large (EXIT, the notice, Codex's coat): twenty-five pixels of sign don't spell by themselves; after q9
cd /home/antiai-aiclub/Projects/sugar-push; T=renders/m5/look61/door67; mkdir -p $T
HEAVY=1 scripts/power_run.sh m5_look61_door "scripts/m5/capped.sh 24 bash scratch/m5_review/r50/guard.sh 'blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r56/look56_clear.json --coatfix scratch/m5_review/r57/coat.json:door --coat scratch/codex/look55/coat_v2/coat_door.blend --zoom 220,488,8 --traced 128 --what shot --shot S6.7 --frames 3681-3681 --out $T > $T.log 2>&1'"; echo "Q10 done $(date +%T)"
