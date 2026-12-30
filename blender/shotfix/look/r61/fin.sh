#!/bin/bash
# fin.sh: each cut finished as soon as its take is there, one at a time, in the memory cage
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look
for s in S6.1 S6.1a S6.2 S6.2c S6.2a S6.2b S6.3 S6.4 S6.5 S6.6 S6.7 S6.7a S6.8 S6.8a S6.9 S6.9a; do
  until grep -q "JOIN ${s}t_d" $O/take_c2a.log 2>/dev/null; do sleep 3; grep -q "LOOK3 done" $O/take_c2a.log 2>/dev/null && ! grep -q "JOIN ${s}t_d" $O/take_c2a.log && { echo "F MISSING $s"; continue 2; }; done
  scripts/m5/capped.sh 16 .venv/bin/python scripts/m5/look.py finish $s > $O/finish_$s.log 2>&1 && echo "F OK $s $(date +%T) $(grep RINGS $O/finish_$s.log | cut -c1-150)" || echo "F FAIL $s"
done; echo "FIN done $(date +%T)"
