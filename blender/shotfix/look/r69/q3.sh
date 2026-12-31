#!/bin/bash
# r69/q3.sh <first-last> ...: the ending's joined hands, path traced, for the guide; two Blenders at most
cd /home/antiai-aiclub/Projects/sugar-push; export L=renders/m5/look69 X=scratch/m5_review; mkdir -p $L/push
h() { a=${1%-*} b=${1#*-}; o=$L/push/$a; n=$((b-a+1)); blender -b --factory-startup -t 11 --python-exit-code 1 --python $X/r69/look69e.py -- --hands $X/r69/hands_S12.3.json --look51 $X/r56/look56_clear.json --traced 96 --rings config/m5_rings.json --waves clone_ --keephair clone_lead0,clone_lead1,clone_lead2,clone_lead3,clone_lead4,clone_lead5,clone_lead6 --coils clone_lead1 --wear codex:scratch/codex/look55/fd12c/couple_codex.blend --wearf --what shot --shot S12.3 --frames $1 --out $o > $o.log 2>&1
 c=$(find $o/codex/S12.3 -name '*.png' 2>/dev/null | wc -l); [ $c = $n ] && echo "H OK $1 $(date +%T)" || { echo "H FAIL $1 ($c of $n)"; grep "Error" -B2 $o.log | tail -n 4 | cut -c1-220; }; }; export -f h
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'h {}'; echo "Q3 done $(date +%T)"
