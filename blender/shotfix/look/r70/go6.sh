#!/bin/bash
# r70/go6.sh: after go5.sh: the coat stand's take (S1.3), then its finish
cd /home/antiai-aiclub/Projects/sugar-push; until grep -q "exited with code" $1; do sleep 3; done; sleep 3
TAG=r70 bash scripts/m5/look.sh take S1.3 2>&1 | grep "rror\|GUARD\|JOIN\|Power, whole"
M5_LOOK=config/m5_look.json scripts/m5/capped.sh 12 nice .venv/bin/python scripts/m5/look.py finish S1.3 2>&1 | tail -2
