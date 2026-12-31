#!/bin/bash
# go1.sh: her clothes for the outro's two dance shots, then their renders
cd /home/antiai-aiclub/Projects/sugar-push; export HEAVY=1
bash scratch/m5_review/r50/guard.sh "scripts/power_run.sh m5_look69_guides 'LANES=2 CAGE_LOG=renders/m5/look69/cage.log scripts/m5/capped.sh 27 bash scratch/m5_review/r68/kits68.sh \"fd12a S12.1 7079 7159\" \"fd12b S12.2 7160 7260\"; LANES=2 CAGE_LOG=renders/m5/look69/cage.log scripts/m5/capped.sh 27 bash scratch/m5_review/r69/q1.sh' > renders/m5/look69/guides.log 2>&1"
grep "KIT\|J OK\|J FAIL\|J ring\|Q69\|Power, whole" renders/m5/look69/guides.log
