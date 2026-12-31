#!/bin/bash
# go5.sh: after go4.sh: the hands' places in the wide, its frames laid out and prepared; the takes of S12.1 and S12.2; the wide's eight stills
cd /home/antiai-aiclub/Projects/sugar-push; L=renders/m5/look69; 
grep -q "J FAIL" $L/wide.log && { echo "guides failed"; grep "J FAIL" $L/wide.log; exit 1; }
p() { PTS=$1 CUDA_VISIBLE_DEVICES= LANES=1 CAGE_LOG=$L/cage.log scripts/m5/capped.sh 13 blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r69/pts69e.py -- --look51 scratch/m5_review/r56/look56_clear.json --noskin --what shot --shot $1 --frames $2 --out $L/pts/$1 > $L/pts/$1.log 2>&1 && echo "PTS OK $1" || { echo "PTS FAIL $1"; grep "Error" $L/pts/$1.log | tail -n 2 | cut -c1-200; exit 1; }; }
p S12.2a 7261-7342 & P1=$!; p S12.3 7343-7417 & P2=$!; wait $P1 && wait $P2 || exit 1
.venv/bin/python scratch/m5_review/r69/wide_asm.py && .venv/bin/python scripts/m5/look_cuts.py > /dev/null || exit 1
M5_LOOK=config/m5_look.json scripts/m5/capped.sh 12 .venv/bin/python scripts/m5/look.py prep S12.2w > $L/prep_S12.2w.log 2>&1 && echo "PREP OK" || { echo "PREP FAIL"; tail -n 3 $L/prep_S12.2w.log; exit 1; }
TAG=r69 bash scripts/m5/look.sh take S12.1 S12.2 > $L/take.log 2>&1; grep "rror\|GUARD\|JOIN\|Power, whole" $L/take.log | cut -c1-200
TAG=r69 ARM=sc bash scripts/m5/look.sh stills S12.2w > $L/stills_w.log 2>&1; grep "rror\|GUARD\|JOIN\|Power, whole" $L/stills_w.log | cut -c1-200
