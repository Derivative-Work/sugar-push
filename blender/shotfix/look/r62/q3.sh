#!/bin/bash
# q3.sh: verse 3: stills again: the floor of the whisper and of the banner shot, the woman left standing
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look
S() { TAG=$1 bash scripts/m5/look.sh stills "${@:2}" > $O/stills_$1.log 2>&1; echo "$1 $(date +%T)"; }
SEED=138 S v3k2 S7.2 S7.3 S7.1
ARM=sf S v3k3 S7.2 S7.1
echo "Q3 done $(date +%T)"
