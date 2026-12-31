#!/bin/bash
# maskrun71.sh <name> "<mask71.py arguments>" ... : as run71.sh, for mask71.py
cd /home/antiai-aiclub/Projects/sugar-push; n=m5_look71_$1; shift; a=(); for x in "$@"; do a+=("\"$x\""); done; export HEAVY=1
scripts/power_run.sh $n "LOOK3=scratch/m5_review/r71/mask71.py bash scratch/m5_review/r50/look3_run.sh ${a[*]}" 2>&1 | grep --line-buffered "LOOK3\|m5ref\|rror\|Power, whole"
