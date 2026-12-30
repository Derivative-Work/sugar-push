#!/bin/bash
# t2.sh: second test frames: the leads' own hair and the frames moved up, the coat from close by at two depths of dust, the corridor's first and last frame
cd /home/antiai-aiclub/Projects/sugar-push; export T=renders/m5/look68/t2 X=scratch/m5_review; mkdir -p $T
b() { set -- $1; n=$1 p=$2 s=$3 f=$4; shift 4; o=$T/$n; blender -b --factory-startup -t 11 --python-exit-code 1 --python $p -- $PRE "$@" --traced 48 --what shot --shot $s --frames $f-$f --out $o > $o.log 2>&1
  c=$(find $o -name '*.png' ! -path '*/frames/*' 2>/dev/null | wc -l); [ $c -gt 0 ] && echo "T OK $n $(date +%T)" || { echo "T FAIL $n"; grep "Error\|line " $o.log | tail -n 3 | cut -c1-220; }; }; export -f b
export CAMTEST='{"S11.6": {"loc": [4.25, -14.2, 1.97], "target": [4.87, -15.6, 1.42], "rot_deg": null, "lens": 40}}'
L="$X/r50/look51.py" K="--look51 $X/r56/look56_clear.json --waves clone_" C="--look51 $X/r56/look56_clear.json --coatfix $X/r57/coat.json:door --coat scratch/codex/look55/coat_v2/coat_door.blend" D="$X/r68/ins68.py" O="--mode corridor --set corridor_S11.5 --look51 $X/r56/look56_clear.json"
printf '%s\n' "cor_a $D S11.5 6593 $O" "k0 $L S11.1 6290 $K --keephair clone_lead0 --variant 0" "cor_b $D S11.5 6673 $O" "coat1 $L S11.6 6700 $C --dust 1" "coat3 $L S11.6 6700 $C --dust 3" "k3 $L S11.3 6470 $K --keephair clone_lead3 --variant 3" "k2 $L S11.6a 6775 $K --keephair clone_lead2 --variant 2" "k4 $L S11.2 6410 $K --keephair clone_lead4 --variant 4" | xargs -d '\n' -P 2 -I{} bash -c 'b "{}"'
echo "T2 done $(date +%T)"
