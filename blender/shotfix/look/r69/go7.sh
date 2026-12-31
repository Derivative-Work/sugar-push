#!/bin/bash
# go7.sh: the first partner's guide through all the beats, then small takes on it
cd /home/antiai-aiclub/Projects/sugar-push; export HEAVY=1; L=renders/m5/look69
bash scratch/m5_review/r50/guard.sh "scripts/power_run.sh m5_look69_ownguide 'LANES=2 CAGE_LOG=$L/cage.log scripts/m5/capped.sh 27 bash scratch/m5_review/r69/q2.sh own' > $L/ownguide.log 2>&1"; grep "J OK\|J FAIL\|Error\|Power, whole" $L/ownguide.log | cut -c1-200; grep -q "J FAIL" $L/ownguide.log && exit 1
.venv/bin/python scratch/m5_review/r69/wide_setup.py; M5_LOOK=scratch/m5_review/r69/look69w.json scripts/m5/capped.sh 12 .venv/bin/python scripts/m5/look.py prep S12.2o 2>&1 | tail -n 1 | cut -c1-150; ln -s S12.2w_set renders/m5/look/out/S12.2o_set
bash scratch/m5_review/r69/slip.sh try slips2 S12.2o:139 S12.2o:138 S12.2o:140
