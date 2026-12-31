#!/bin/bash
# fix.sh : after the shoes: the look's two cuts trimmed again (side by side), then S1.1 on a frame it has, whole and trimmed (side by side)
cd /home/antiai-aiclub/Projects/sugar-push; X=scratch/m5_review/r77; export PY=scratch/m5_review/r50/look51.py; A="--look51 scratch/m5_review/r56/look56_clear.json --traced 16"
L=1 PRE="$A" $X/keeptest.sh lk1b S8.2=4600 & L=1 PRE="$A --replay renders/m5/look75/dance_far3" $X/keeptest.sh lk2b S4.5a=1870 & wait
unset PY; L=2 $X/keeptest.sh s11t S1.1=133
