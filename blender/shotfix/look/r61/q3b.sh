#!/bin/bash
# q3b.sh: in place of the rest of q3 (seed 138 had already given the faces): what is still wanted
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look; while pgrep -f "power_run.sh m5_look_stills" > /dev/null; do sleep 3; done
S() { TAG=$1 bash scripts/m5/look.sh stills "${@:2}" > $O/stills_$1.log 2>&1; }
SEED=138 WINDOWS="3939-3955" S c2k S6.9
ARM=st S c2l S6.2c
echo "Q3 done (b) $(date +%T)" >> renders/m5/look61/q3.log
