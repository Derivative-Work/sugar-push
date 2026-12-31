#!/bin/bash
# go3.sh: her clothes for the ending's wide, and a frame of two partners as a test
cd /home/antiai-aiclub/Projects/sugar-push; export HEAVY=1
bash scratch/m5_review/r50/guard.sh "scripts/power_run.sh m5_look69_widetest 'LANES=1 CAGE_LOG=renders/m5/look69/cage.log scripts/m5/capped.sh 20 bash scratch/m5_review/r68/kits68.sh \"fd12c S12.2a 7261 7342\"; LANES=2 CAGE_LOG=renders/m5/look69/cage.log scripts/m5/capped.sh 27 bash scratch/m5_review/r69/q2.sh test' > renders/m5/look69/widetest.log 2>&1"
grep "KIT\|J OK\|J FAIL\|Error\|Q2\|Power, whole" renders/m5/look69/widetest.log
