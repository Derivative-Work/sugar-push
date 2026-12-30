#!/bin/bash
# gen.sh stills|take <tag> [arms] [seed]: S10.6's hand through the generator, power logged
cd /home/antiai-aiclub/Projects/sugar-push; export M5_LOOK=scratch/m5_review/r67/look67.json HEAVY=1; k=$1; n=m5_look67_${k}_$2; A=${3:-st}; D=${4:-139}; a=()
if [ $k = stills ]; then for r in ${A//,/ }; do for w in ${WINDOWS:-6209-6225 6225-6241 6253-6269}; do a+=("\"run ${S:-S10.6b} --span $w --arms $r --seed $D\"" "\"join ${S:-S10.6b} --span $w --arms $r --seed $D --more\""); done; done
else a=("\"run ${S:-S10.6b} --span 6209-6273 --arms $A --seed $D\"" "\"join ${S:-S10.6b} --span 6209-6273 --arms $A --seed $D\""); fi
scripts/power_run.sh $n "LOOK3=scripts/m5/look5.py bash scratch/m5_review/r50/look3_run.sh ${a[*]}" 2>&1 | grep --line-buffered "LOOK3\|m5l5\|JOIN\|rror\|Power, whole"
