#!/bin/bash
# q2.sh: after q1: links, guides prepared, stills of all
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look L=renders/m5/look61; until grep -q "Q1 done" $L/q1.log; do sleep 5; done; until grep -q "Power, whole" $L/q1.log; do sleep 3; done
for x in S6.2c:S6.2 S6.1a:S6.1 S6.7a:S6.7; do s=${x%:*}; m=${x#*:}; mkdir -p $O/render/$s/codex; ln -sfn $PWD/$L/traced/$s/codex/$m $O/render/$s/codex/$s; ln -sfn $PWD/$L/plain/$s/codex/$m $L/plain/$s/frames; done
.venv/bin/python scripts/m5/look_cuts.py 2>&1 | tail -1 | cut -c1-60
S="S6.1 S6.1a S6.2 S6.2c S6.2a S6.2b S6.3 S6.4 S6.5 S6.6 S6.7 S6.7a S6.8 S6.8a S6.9 S6.9a"
for s in $S; do scripts/m5/capped.sh 12 .venv/bin/python scripts/m5/look.py prep $s 2>&1 | grep rror && echo "PREP FAIL $s"; done; echo "PREP done $(date +%T)"
TAG=c2a scripts/m5/look.sh stills S6.1 S6.2 S6.2a S6.2b S6.3 S6.4 S6.5 S6.6 S6.7 S6.7a S6.8 S6.8a S6.9 S6.9a > $O/stills_c2a.log 2>&1
ARM=sf TAG=c2b scripts/m5/look.sh stills S6.1a S6.2c > $O/stills_c2b.log 2>&1; echo "Q2 done $(date +%T)"
