#!/bin/bash
# q5.sh: the takes of chorus 2 after q4 (his skin)
cd /home/antiai-aiclub/Projects/sugar-push; until grep -q "Q4 done" renders/m5/look61/q4.log; do sleep 3; done
TAG=c2a bash scripts/m5/look.sh take S6.1 S6.1a S6.2 S6.2c S6.2a S6.2b S6.3 S6.4 S6.5 S6.6 S6.7 S6.7a S6.8 S6.8a S6.9 S6.9a > renders/m5/look/take_c2a.log 2>&1
echo "Q5 done $(date +%T)"
