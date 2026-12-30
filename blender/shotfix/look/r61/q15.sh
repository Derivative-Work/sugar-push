#!/bin/bash
# q15.sh: the five takes, then the finish of each
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look; until [ -e renders/m5/look61/go15 ]; do sleep 2; done
TAG=c3b bash scripts/m5/look.sh take S6.2c S6.4 S6.5 S6.6 S6.9 > $O/take_c3b.log 2>&1; echo "TAKES done $(date +%T)"
for s in S6.2c S6.5 S6.6 S6.9 S6.4; do scripts/m5/capped.sh 16 .venv/bin/python scripts/m5/look.py finish $s > $O/finish_$s.log 2>&1 && echo "F OK $s" || echo "F FAIL $s"; done; echo "Q15 done $(date +%T)"
