#!/bin/bash
# q5.sh: verse 3: the whisper's third still, then three cuts again from their stills on; the first tries moved to old/s7_first
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look; X=$O/old/s7_first; mkdir -p $X
SEED=138 WINDOWS="4132-4148" TAG=v3k5 bash scripts/m5/look.sh stills S7.2 > $O/stills_v3k5.log 2>&1; echo "STILL done $(date +%T)"
for s in S7.1 S7.2 S7.5; do for d in final/$s steady/${s}_s139 cutframes/$s cutframes/${s}_s139 hands/$s hands/${s}_s139 set/${s}_raw set/${s}_room out/${s}_set out/${s}t_d_s139_hd out/${s}t_d_s139; do [ -e $O/$d ] && mkdir -p $X/$(dirname $d) && mv $O/$d $X/$d; done
  mkdir -p $X/gen; for f in assets/gen/m5/look/${s}_*_d_s139*; do [ -e $f ] && mv $f $X/gen/; done; .venv/bin/python scripts/m5/look.py set $s 2>&1 | tail -1; done
.venv/bin/python scripts/m5/look.py tone S7.5a
TAG=v3t2 bash scripts/m5/look.sh take S7.1 S7.2 S7.5 > $O/take_v3t2.log 2>&1; echo "TAKES done $(date +%T)"
for s in S7.1 S7.2 S7.5; do scripts/m5/capped.sh 16 .venv/bin/python scripts/m5/look.py finish $s > $O/finish_$s.log 2>&1 && echo "F OK $s" || { echo "F FAIL $s"; tail -2 $O/finish_$s.log; }; done; echo "Q5 done $(date +%T)"
