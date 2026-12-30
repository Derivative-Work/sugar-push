#!/bin/bash
# finish.sh <cuts>: each finished (light, rings, boards, the clock) as soon as its take is joined, one after another in a 12 GB cage
cd /home/antiai-aiclub/Projects/sugar-push; export M5_LOOK=${M5_LOOK:-config/m5_look.json}
for s in "$@"; do for i in $(seq 300); do grep -q "JOIN ${s}t_d" renders/m5/look68/takes.log && break; sleep 5; done; t=$(date +%s); scripts/m5/capped.sh 12 .venv/bin/python scripts/m5/look.py finish $s > renders/m5/look68/finish_$s.log 2>&1 && echo "FINISH OK $s $(( $(date +%s) - t )) s $(ls renders/m5/look/final/$s | wc -l)" || { echo "FINISH FAIL $s"; tail -n 2 renders/m5/look68/finish_$s.log | cut -c1-300; }; done
