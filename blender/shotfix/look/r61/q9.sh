#!/bin/bash
# q9.sh: the feet (S6.5) again: the guide with plain trainers, then stills, take and finish; after the hands' test
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look; O=renders/m5/look
D=$O/old/s65_marks; mkdir -p $D/assets $D/set $D/out $D/render; mv $O/render/S6.5 $D/render/; for d in raw plate light layout dark steady cutframes hands final m; do for x in $O/$d/S6.5 $O/$d/S6.5_s139; do [ -e $x ] && mkdir -p $D/$d && mv $x $D/$d/; done; done; mv $O/set/S6.5_* $D/set/; mv $O/out/S6.5* $D/out/; mv assets/gen/m5/look/S6.5_* $D/assets/ 2>/dev/null
HEAVY=1 scripts/power_run.sh m5_look61_feet "scripts/m5/capped.sh 24 bash scratch/m5_review/r50/guard.sh 'blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r56/look56_clear.json --wear codex:scratch/codex/look55/k2/couple_codex.blend --traced 64 --what shot --shot S6.5 --frames 3520-3600 --out $O/render/S6.5 > $O/render/S6.5.log 2>&1'"
.venv/bin/python scripts/m5/look.py prep S6.5; echo "Q9 done $(date +%T)"
