#!/bin/bash
cd /home/antiai-aiclub/Projects/sugar-push; until grep -q "Q6 done" renders/m5/look61/q6.log; do sleep 2; done; bash scratch/m5_review/r61/q9.sh; bash scratch/m5_review/r61/q10.sh; echo "LANE B done $(date +%T)"
