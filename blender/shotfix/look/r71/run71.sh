#!/bin/bash
# run71.sh <name> "<ref71.py arguments>" ... : ref71.py on the GPU, power logged as m5_look71_<name> (look3_run.sh starts and stops ComfyUI and gives way to other projects)
cd /home/antiai-aiclub/Projects/sugar-push; n=m5_look71_$1; shift; a=(); for x in "$@"; do a+=("\"$x\""); done; export HEAVY=1
scripts/power_run.sh $n "LOOK3=scratch/m5_review/r71/ref71.py bash scratch/m5_review/r50/look3_run.sh ${a[*]}" 2>&1 | grep --line-buffered "LOOK3\|m5ref\|rror\|Power, whole"
