#!/bin/bash
# t1.sh: one test frame of every shot of the final chorus in the look's scene; two lanes, two Blenders at most
cd /home/antiai-aiclub/Projects/sugar-push; export T=renders/m5/look68/t1; mkdir -p $T
b() { set -- $1; s=$1 f=$2; shift 2; o=$T/${s}_$f; blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r56/look56_clear.json --waves clone_ --traced 48 "$@" --what shot --shot $s --frames $f-$f --out $o > $o.log 2>&1
  n=$(find $o -name '*.png' ! -path '*/frames/*' 2>/dev/null | wc -l); [ $n -gt 0 ] && echo "T OK $s $f $(date +%T)" || { echo "T FAIL $s $f"; grep "Error\|line " $o.log | tail -n 3 | cut -c1-220; }; }; export -f b
C="--coatfix scratch/m5_review/r57/coat.json:door --coat scratch/codex/look55/coat_v2/coat_door.blend --dust 1"
printf '%s\n' "S11.1 6290 --variant 0" "S11.6 6700 $C" "S11.7 6860" "S11.1 6330 --variant 6" "S11.2 6370 --variant 5" "S11.2 6410 --variant 4" "S11.3 6470 --variant 3" "S11.6a 6775 --variant 2" "S11.4 6550" "S11.7a 6960" "S11.8 7040" "S11.8a 7056" | xargs -d '\n' -P 2 -I{} bash -c 'b "{}"'
echo "T1 done $(date +%T)"
