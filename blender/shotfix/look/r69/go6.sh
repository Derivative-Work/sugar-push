#!/bin/bash
# go6.sh: after go5.sh: three test frames of the joined hands
cd /home/antiai-aiclub/Projects/sugar-push; L=renders/m5/look69; export HEAVY=1; until grep -q "Power, whole\|GUARD" $L/stills_w.log 2>/dev/null; do sleep 5; done; sleep 8
bash scratch/m5_review/r50/guard.sh "scripts/power_run.sh m5_look69_handtest 'LANES=2 CAGE_LOG=$L/cage.log scripts/m5/capped.sh 27 bash scratch/m5_review/r69/q3.sh 7430-7430 7520-7520 7607-7607' > $L/handtest.log 2>&1"; grep "^H \|Error\|Power, whole" $L/handtest.log | cut -c1-220
