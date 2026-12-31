#!/bin/bash
# r70/go1.sh: after the guides: the prelude's points, light, and stills
cd /home/antiai-aiclub/Projects/sugar-push; export M5_LOOK=config/m5_look.json; L=renders/m5/look70; until grep -q "exited with code" $1; do sleep 3; done; sleep 3
for s in S1.1:60 S1.2:79 S1.3:79; do n=$(ls renders/m5/look/render/${s%:*}/codex/${s%:*} 2>/dev/null | wc -l); [ $n = ${s#*:} ] || { echo "GUIDE missing $s: $n"; exit 1; }; done; [ -e renders/m5/look60/pts/S1.3.json ] || { echo "no points"; exit 1; }
.venv/bin/python scripts/m5/look_cuts.py > /dev/null && for s in S1.1 S1.2 S1.3; do scripts/m5/capped.sh 12 .venv/bin/python scripts/m5/look.py prep $s 2>&1 | tail -n 1 | cut -c1-150; done
TAG=r70 ARM=st bash scripts/m5/look.sh stills S1.1 S1.3 2>&1 | grep "rror\|GUARD\|JOIN\|Power, whole"
TAG=r70 ARM=sc bash scripts/m5/look.sh stills S1.2 2>&1 | grep "rror\|GUARD\|JOIN\|Power, whole"
