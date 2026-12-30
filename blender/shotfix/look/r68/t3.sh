#!/bin/bash
# t3.sh: third test frames: the coat from close by, the corridor's first and last frame
cd /home/antiai-aiclub/Projects/sugar-push; export T=renders/m5/look68/${1:-t3} X=scratch/m5_review; mkdir -p $T
b() { set -- $1; n=$1 s=$2 f=$3; shift 3; o=$T/$n; blender -b --factory-startup -t 11 --python-exit-code 1 --python $X/r68/ins68.py -- "$@" --traced 64 --what shot --shot $s --frames $f-$f --out $o > $o.log 2>&1
  c=$(find $o -name '*.png' ! -path '*/frames/*' 2>/dev/null | wc -l); [ $c -gt 0 ] && echo "T OK $n $(date +%T)" || { echo "T FAIL $n"; grep "Error\|line " $o.log | tail -n 3 | cut -c1-220; }; }; export -f b
C="--mode cut --set cut_S11.6 --look51 $X/r68/look68_coat.json --coatfix $X/r57/coat.json:door --coat scratch/codex/look55/coat_v2/coat_door.blend" O="--mode corridor --set corridor_S11.5 --look51 $X/r68/look68_corridor.json"
printf "%s\n" "cor_a S11.5 6593 $O" "cor_m S11.5 6633 $O" "cor_b S11.5 6673 $O" "coat1 S11.6 6752 $C --dust 2" | xargs -d "\n" -P 2 -I{} bash -c 'b "{}"'
echo "T3 done $(date +%T)"
