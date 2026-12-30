#!/bin/bash
# q14.sh: S6.2c, S6.4, S6.5 and S6.9 again: stills, takes, finish
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look; T=renders/m5/look61/traced/S6.4_hands
until [ $(ls $T/codex/S6.4/*.png 2>/dev/null | wc -l) = 80 ] && ! pgrep -f "^/snap/blender" > /dev/null; do sleep 3; done; sleep 3
D=$O/old/s64_soft; mkdir -p $D/assets $D/set $D/out $D/render; mv $O/render/S6.4 $D/render/; for d in raw plate light layout dark steady cutframes hands final m; do for x in $O/$d/S6.4 $O/$d/S6.4_s139; do [ -e $x ] && mkdir -p $D/$d && mv $x $D/$d/; done; done; mv $O/set/S6.4_* $D/set/; mv $O/out/S6.4* $D/out/; mv assets/gen/m5/look/S6.4_* $D/assets/ 2>/dev/null
mkdir -p $O/render/S6.4/codex; ln -s $PWD/$T/codex/S6.4 $O/render/S6.4/codex/S6.4
.venv/bin/python scripts/m5/look.py prep S6.4
TAG=c3a bash scripts/m5/look.sh stills S6.2c S6.4 S6.5 S6.9 > $O/stills_c3a.log 2>&1; echo "STILLS done $(date +%T)"
for s in S6.2c S6.4 S6.5 S6.9; do .venv/bin/python scripts/m5/look.py set $s; done; echo "SET done $(date +%T)"
