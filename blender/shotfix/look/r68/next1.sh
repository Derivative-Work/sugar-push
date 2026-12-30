#!/bin/bash
# next1.sh: the slip at full detail (seed 139), then the coat's dust
cd /home/antiai-aiclub/Projects/sugar-push; bash scratch/m5_review/r68/drift.sh full 139 > renders/m5/look68/slip_full.log 2>&1; tail -1 renders/m5/look68/slip_full.log | cut -c1-200; sleep 3
HEAVY=1 scripts/power_run.sh m5_look68_dust "LOOK3=scratch/m5_review/r68/dust68.py bash scratch/m5_review/r50/look3_run.sh ''" > renders/m5/look68/dust.log 2>&1; tail -2 renders/m5/look68/dust.log | cut -c1-200; ls assets/gen/m5/dust68
