#!/bin/bash
# q2.sh: after q1: guides prepared, stills of the melt
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look L=renders/m5/look63; until grep -q "Power, whole" $L/q1.log; do sleep 5; done
grep "J FAIL" $L/q1.log && exit 1; grep -q "Q1 done" $L/q1.log || { echo "Q1 did not finish"; exit 1; }
.venv/bin/python scripts/m5/look_cuts.py > /dev/null
S="S8.1 S8.2 S8.3 S8.3a S8.4"
for s in $S; do scripts/m5/capped.sh 12 .venv/bin/python scripts/m5/look.py prep $s 2>&1 | grep rror && echo "PREP FAIL $s"; done; echo "PREP done $(date +%T)"
TAG=m4a scripts/m5/look.sh stills $S > $O/stills_m4a.log 2>&1; echo "Q2 done $(date +%T)"
