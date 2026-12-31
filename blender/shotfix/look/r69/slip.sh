#!/bin/bash
# slip.sh try <name> <shot:seed> ... | full <shot> <seed>: the ending's partners slipping into one another: small takes (576x320); the chosen one scaled to 960x544 and redrawn by the second stage from 0.725 (as r66, r68)
cd /home/antiai-aiclub/Projects/sugar-push; export M5_LOOK=scratch/m5_review/r69/look69w.json HEAVY=1 LOOK3=scripts/m5/look5.py; G=assets/gen/m5/look; k=$1; shift; L=scratch/m5_review/r50/look3_run.sh; W=7261-7421
run() { n=$1; shift; a=(); for x in "$@"; do a+=("\"$x\""); done; scripts/power_run.sh $n "LOOK3=scripts/m5/look5.py bash $L ${a[*]}" 2>&1 | grep --line-buffered "LOOK3\|m5l5\|JOIN\|GUARD\|rror\|Power, whole"; }
case $k in
 try) n=$1; shift; q=(); for x in "$@"; do q+=("run ${x%:*} --span $W --arms lo --seed ${x#*:}"); done; run m5_look69_$n "${q[@]}";;
 full) s=$1 e=$2; ffmpeg -y -loglevel error -i $G/${s}_${W}_lo_s$e.mp4 -vf scale=960:544:flags=lanczos -c:v libx264 -crf 4 -pix_fmt yuv420p -an $G/${s}_${W}_lh_s$e.mp4; run m5_look69_full_${s//./-}_s$e "run $s --span $W --arms hl --seed $e" "join $s --span $W --arms hl --seed $e";;
esac
