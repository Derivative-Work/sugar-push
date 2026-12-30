#!/bin/bash
# redo.sh <run name> <cut:first frame:arm:seed[:d]> ... : single stills again, one power run (d: from the slip's own config)
cd /home/antiai-aiclub/Projects/sugar-push; export HEAVY=1; n=$1; shift; Q=()
for c in config/m5_look.json scratch/m5_review/r68/look68d.json; do a=(); for x in "$@"; do IFS=: read s f r d z <<< "$x"; [ "$c" = config/m5_look.json ] && [ -n "$z" ] && continue; [ "$c" != config/m5_look.json ] && [ -z "$z" ] && continue; w=$f-$((f+16)); a+=("\"run $s --span $w --arms $r --seed $d\"" "\"join $s --span $w --arms $r --seed $d --more\""); done
 [ ${#a[@]} -gt 0 ] && Q+=("M5_LOOK=$c LOOK3=scripts/m5/look5.py bash scratch/m5_review/r50/look3_run.sh ${a[*]}"); done
scripts/power_run.sh $n "${Q[@]}" 2>&1 | grep --line-buffered "LOOK3\|m5l5\|JOIN\|GUARD\|rror\|Power, whole"
