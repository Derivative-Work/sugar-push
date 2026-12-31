#!/bin/bash
# go8.sh: after go7.sh: the joined hands' guide, 7418-7607, two Blenders at most
cd /home/antiai-aiclub/Projects/sugar-push; L=renders/m5/look69; export HEAVY=1; T=$1; until grep -q "exited with code" $T; do sleep 4; done; sleep 3
bash scratch/m5_review/r50/guard.sh "scripts/power_run.sh m5_look69_pushguide 'LANES=2 CAGE_LOG=$L/cage.log scripts/m5/capped.sh 27 bash scratch/m5_review/r69/q3.sh 7418-7465 7466-7513 7514-7560 7561-7607' > $L/pushguide.log 2>&1"; grep "^H \|Error\|Power, whole" $L/pushguide.log | cut -c1-220
