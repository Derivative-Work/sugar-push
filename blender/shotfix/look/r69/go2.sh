#!/bin/bash
# go2.sh: the outro's two dance shots: prepared, then their stills
cd /home/antiai-aiclub/Projects/sugar-push; export M5_LOOK=config/m5_look.json
for s in S12.1 S12.2; do scripts/m5/capped.sh 12 .venv/bin/python scripts/m5/look.py prep $s > renders/m5/look69/prep_$s.log 2>&1 && echo "PREP OK $s" || { echo "PREP FAIL $s"; tail -n 3 renders/m5/look69/prep_$s.log; }; done
TAG=r69 ARM=st bash scripts/m5/look.sh stills S12.1 S12.2 > renders/m5/look69/stills.log 2>&1; grep "rror\|GUARD\|JOIN\|Power, whole" renders/m5/look69/stills.log | cut -c1-200
