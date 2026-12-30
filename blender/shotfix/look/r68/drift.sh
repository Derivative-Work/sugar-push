#!/bin/bash
# drift.sh still|try|full <seed> : S11.3's slip: the wrong man's still; small takes (576x320) of three seeds; the chosen one scaled to 960x544 and redrawn by the second stage from 0.725 (as r66)
cd /home/antiai-aiclub/Projects/sugar-push; export M5_LOOK=scratch/m5_review/r68/look68d.json HEAVY=1 LOOK3=scripts/m5/look5.py; G=assets/gen/m5/look; k=$1 s=${2:-139}; L=scratch/m5_review/r50/look3_run.sh
run() { n=$1; shift; a=(); for x in "$@"; do a+=("\"$x\""); done; scripts/power_run.sh $n "LOOK3=scripts/m5/look5.py bash $L ${a[*]}" 2>&1 | grep --line-buffered "LOOK3\|m5l5\|JOIN\|GUARD\|rror\|Power, whole"; }
case $k in
 still) run m5_look68_slipstill "run S11.3kc --span 6463-6479 --arms sf --seed 139" "join S11.3kc --span 6463-6479 --arms sf --seed 139 --more";;
 try) run m5_look68_sliptry "run S11.3kd --span 6431-6479 --arms lo --seed 138" "run S11.3kd --span 6431-6479 --arms lo --seed 139" "run S11.3kd --span 6431-6479 --arms lo --seed 140";;
 try2) run m5_look68_slip3try "run S11.3ke --span 6431-6479 --arms lo --seed 138" "run S11.3ke --span 6431-6479 --arms lo --seed 139" "run S11.3ke --span 6431-6479 --arms lo --seed 140";;
 full) ffmpeg -y -loglevel error -i $G/S11.3ke_6431-6479_lo_s$s.mp4 -vf scale=960:544:flags=lanczos -c:v libx264 -crf 4 -pix_fmt yuv420p -an $G/S11.3ke_6431-6479_lh_s$s.mp4; run m5_look68_slipfull$s "run S11.3ke --span 6431-6479 --arms hl --seed $s" "join S11.3ke --span 6431-6479 --arms hl --seed $s";;
esac
