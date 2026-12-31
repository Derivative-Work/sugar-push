#!/bin/bash
# go4.sh: the two dance shots' stills again, tight (sc), then the wide's guides, partner by partner
cd /home/antiai-aiclub/Projects/sugar-push; export HEAVY=1
TAG=tight69 ARM=sc bash scripts/m5/look.sh stills S12.1 S12.2 > renders/m5/look69/stills_sc.log 2>&1 || true; [ -s renders/m5/look69/stills_sc.log ] && grep "rror\|GUARD\|JOIN\|Power, whole" renders/m5/look69/stills_sc.log | cut -c1-200
bash scratch/m5_review/r50/guard.sh "scripts/power_run.sh m5_look69_wide 'LANES=2 CAGE_LOG=renders/m5/look69/cage.log scripts/m5/capped.sh 27 bash scratch/m5_review/r69/q2.sh' > renders/m5/look69/wide.log 2>&1"
grep "J OK\|J FAIL\|Error\|Q2\|Power, whole" renders/m5/look69/wide.log
