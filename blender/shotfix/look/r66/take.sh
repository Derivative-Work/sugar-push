#!/bin/bash
# take.sh <tag> <shot:arm[:seed]> ... : S8.3's experiments, one after another, power logged
cd /home/antiai-aiclub/Projects/sugar-push; export M5_LOOK=scratch/m5_review/r66/look66.json HEAVY=1; n=m5_look66_$1; shift; a=()
for x in "$@"; do IFS=: read s r d <<< "$x"; a+=("\"run $s --span ${SPAN:-4689-4769} --arms $r --seed ${d:-139}\""); done
scripts/power_run.sh $n "LOOK3=scripts/m5/look5.py bash scratch/m5_review/r50/look3_run.sh ${a[*]}" 2>&1 | grep --line-buffered "LOOK3\|m5l5\|rror\|Power, whole"
