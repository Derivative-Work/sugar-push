#!/bin/bash
# ct.sh: test frames of the breakdown in the look's scene: the clone floor lit, and after the lights are cut
cd /home/antiai-aiclub/Projects/sugar-push; T=renders/m5/look64/t; mkdir -p $T
for x in "S9.2 5060" "S9.5 5300" "S9.5 5350" "S9.7 5450" "S9.8 5570" "S9.9 5760"; do set -- $x; W="--wear codex:scratch/codex/look55/s9/couple_codex.blend"; [ $2 -gt 5355 ] && W=""
  blender -b --factory-startup -t 16 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r56/look56_clear.json $W --waves clone_ --traced 64 --what shot --shot $1 --frames $2-$2 --out $T/$1_$2 > $T/$1_$2.log 2>&1 && echo "T OK $x" || { echo "T FAIL $x"; grep -v "^$" $T/$1_$2.log | tail -3; }; done
