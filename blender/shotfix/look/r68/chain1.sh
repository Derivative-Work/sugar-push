#!/bin/bash
# chain1.sh: waits for q1b's run to end (its power summary), then q1c.sh, two Blenders in the 27 GB cage
cd /home/antiai-aiclub/Projects/sugar-push; until grep -q "Power, whole run" renders/m5/look68/q1b.log 2>/dev/null; do sleep 5; done; sleep 5
HEAVY=1 bash scratch/m5_review/r50/guard.sh "scripts/power_run.sh m5_look68_coatring 'LANES=2 CAGE_LOG=renders/m5/look68/cage.log scripts/m5/capped.sh 27 bash scratch/m5_review/r68/q1c.sh c' > renders/m5/look68/q1c.log 2>&1"; grep "J \|Power, whole" renders/m5/look68/q1b.log renders/m5/look68/q1c.log | cut -d: -f2- | cut -c1-180
