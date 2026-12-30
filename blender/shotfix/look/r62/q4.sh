#!/bin/bash
# q4.sh: verse 3: the eight takes, then the finish of each
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look; S="S7.1 S7.2 S7.2a S7.3 S7.4 S7.5 S7.5a S7.6"
TAG=v3t1 bash scripts/m5/look.sh take $S > $O/take_v3t1.log 2>&1; echo "TAKES done $(date +%T)"
for s in $S; do scripts/m5/capped.sh 16 .venv/bin/python scripts/m5/look.py finish $s > $O/finish_$s.log 2>&1 && echo "F OK $s" || { echo "F FAIL $s"; tail -2 $O/finish_$s.log; }; done; echo "Q4 done $(date +%T)"
