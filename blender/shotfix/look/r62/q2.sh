#!/bin/bash
# q2.sh: after q1: links, guides prepared, stills of verse 3
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look L=renders/m5/look62; until grep -q "Q1 done" $L/q1.log; do sleep 5; done; until grep -q "Power, whole" $L/q1.log; do sleep 3; done
grep "J FAIL" $L/q1.log && exit 1
mkdir -p $O/render/S7.5a/codex; ln -sfn $PWD/$L/traced/S7.5a/codex/S7.5 $O/render/S7.5a/codex/S7.5a; ln -sfn $PWD/$L/plain/S7.5a/codex/S7.5 $L/plain/S7.5a/frames
.venv/bin/python scripts/m5/look_cuts.py > /dev/null
S="S7.1 S7.2 S7.2a S7.3 S7.4 S7.5 S7.5a S7.6"
for s in $S; do scripts/m5/capped.sh 12 .venv/bin/python scripts/m5/look.py prep $s 2>&1 | grep rror && echo "PREP FAIL $s"; done; echo "PREP done $(date +%T)"
TAG=v3a scripts/m5/look.sh stills $S > $O/stills_v3a.log 2>&1; echo "Q2 done $(date +%T)"
