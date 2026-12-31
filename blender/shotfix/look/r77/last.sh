#!/bin/bash
# last.sh : the look's own renderer (traced, 16 samples, without the per-shot clothes) on two cuts, traced for files and then trimmed; and the second round's shots trimmed. Two lanes in one cage.
cd /home/antiai-aiclub/Projects/sugar-push; export L=1; X=scratch/m5_review/r77
(export PY=scratch/m5_review/r50/look51.py PRE="--look51 scratch/m5_review/r56/look56_clear.json --traced 16"; $X/trace.sh lk1 S8.2=4600; $X/keeptest.sh lk1 S8.2=4600
 PRE="$PRE --replay renders/m5/look75/dance_far3"; $X/trace.sh lk2 S4.5a=1870; $X/keeptest.sh lk2 S4.5a=1870; unset PY PRE; $X/keeptest.sh tr2 S1.1=80 S1.3=280 S3.1=1120 S4.7a=2130) &
$X/keeptest.sh tr2 S12.3=7450 S11.6=6700 S9.8=5570 S12.2a=7300 S11.1=6300 S11.1:6=6300 S1.2=200 & wait
