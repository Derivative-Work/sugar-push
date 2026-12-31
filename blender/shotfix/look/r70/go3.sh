#!/bin/bash
# r70/go3.sh: after go2.sh: the hall's take
cd /home/antiai-aiclub/Projects/sugar-push; until grep -q "exited with code" $1; do sleep 3; done; sleep 3
TAG=r70 bash scripts/m5/look.sh take S1.2 2>&1 | grep "rror\|GUARD\|JOIN\|Power, whole"
