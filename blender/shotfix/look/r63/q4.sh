#!/bin/bash
# q4.sh: the melt again with the copies' new hair: guides, prep, stills
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look L=renders/m5/look63
HEAVY=1 bash scratch/m5_review/r50/guard.sh "scripts/power_run.sh m5_look63_waves 'scripts/m5/capped.sh 28 bash scratch/m5_review/r63/q1b.sh' > $L/q1b.log 2>&1"
grep "J FAIL" $L/q1b.log && exit 1; grep -q "Q1 done" $L/q1b.log || { echo "renders did not finish"; exit 1; }; echo "RENDER done $(date +%T)"
.venv/bin/python scripts/m5/look_cuts.py > /dev/null
for s in S8.1 S8.2 S8.3 S8.3a S8.4; do scripts/m5/capped.sh 12 .venv/bin/python scripts/m5/look.py prep $s 2>&1 | grep rror && echo "PREP FAIL $s"; done; echo "PREP done $(date +%T)"
ARM=sc TAG=m4c1 bash scripts/m5/look.sh stills S8.1 S8.2 > $O/stills_m4c1.log 2>&1; echo "STILLS 1 $(date +%T)"
TAG=m4c2 bash scripts/m5/look.sh stills S8.3 S8.3a S8.4 > $O/stills_m4c2.log 2>&1; echo "Q4 done $(date +%T)"
