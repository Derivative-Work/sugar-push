#!/bin/bash
# q6.sh: verse 3: S7.6 again from its stills on (the blurred man's head from our own render); the first try moved to old/s7_first
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look; X=$O/old/s7_first; mkdir -p $X
for s in S7.6; do for d in final/$s steady/${s}_s139 cutframes/$s cutframes/${s}_s139 hands/$s hands/${s}_s139 set/${s}_raw set/${s}_room out/${s}_set out/${s}t_d_s139_hd out/${s}t_d_s139; do [ -e $O/$d ] && mkdir -p $X/$(dirname $d) && mv $O/$d $X/$d; done
  mkdir -p $X/gen; for f in assets/gen/m5/look/${s}_*_d_s139*; do [ -e $f ] && mv $f $X/gen/; done; .venv/bin/python scripts/m5/look.py set $s 2>&1 | tail -1; done
TAG=v3t3 bash scripts/m5/look.sh take S7.6 > $O/take_v3t3.log 2>&1; echo "TAKES done $(date +%T)"
for s in S7.6; do scripts/m5/capped.sh 16 .venv/bin/python scripts/m5/look.py finish $s > $O/finish_$s.log 2>&1 && echo "F OK $s" || { echo "F FAIL $s"; tail -2 $O/finish_$s.log; }; done; echo "Q6 done $(date +%T)"
