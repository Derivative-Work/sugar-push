#!/bin/bash
# r69/q1.sh: the outro (S12.1, S12.2): guides (traced), plain renders (the light) and ring layers; the partner is the one of S11.8. As r68/q1c.sh: two lanes, two Blenders at most
cd /home/antiai-aiclub/Projects/sugar-push; export L=renders/m5/look69 X=scratch/m5_review; mkdir -p $L/traced $L/plain $L/ring $L/ringp $L/rings
B() { o=$1 n=$2 s=$3; shift 3; blender -b --factory-startup -t 11 --python-exit-code 1 "$@" --out $o > $o.log 2>&1; c=$(find $o/codex/$s -name '*.png' 2>/dev/null | wc -l); [ $c = $n ] && echo "J OK $o $c $(date +%T)" || { echo "J FAIL $o ($c of $n)"; grep "Error" $o.log | tail -n 2 | cut -c1-200; }; }; export -f B
B2() { o=$1 n=$2 s=$3; shift 3; blender -b --factory-startup -t 11 --python-exit-code 1 "$@" --out $o > $o.log 2>&1; r=$?; echo "J ring $o exit $r, $(find $o/lit $o/mask -name '*.png' 2>/dev/null | wc -l) pictures of at most $((2*n)) $(date +%T)"; }; export -f B2
j() { set -- $1; k=$1 p=$2 s=$3 a=$4 b=$5 v=$6 w=$7; n=$((b-a+1)); S="--what shot --shot $s --frames $a-$b"; [ $v = - ] || S="$S --variant $v"; K="--python $X/r50/look51.py --"; I="--python $X/r68/ins68.py --"; H="--waves clone_ --keephair clone_lead0,clone_lead1,clone_lead2,clone_lead3,clone_lead4,clone_lead5,clone_lead6 --noskin"
 W=""; [ "$w" = - ] || W="--wear codex:scratch/codex/look55/$w/couple_codex.blend --wearf"; C="--look51 $X/r56/look56_clear.json --traced 64 --rings config/m5_rings.json"; P="--look51 $X/r60/look60_plain.json"; COAT="--mode cut --set cut_S11.6 --coatfix $X/r57/coat.json:door --coat scratch/codex/look55/coat_v2/coat_door.blend --dust 2"
 case $k in
  t) B $L/traced/$p $n $s $K $C $H $W $S;;
  tc) B $L/traced/$p $n $s $K $C $H --coils clone_lead1 $W $S;;
  p) B $L/plain/$p $n $s $K $P --noskin $S;;
  cor) B $L/traced/$p $n $s $I --mode corridor --set corridor_S11.5 --look51 $X/r68/look68_corridor.json --traced 96 $S;;
  corp) B $L/plain/$p $n $s $I --mode corridor --set corridor_S11.5 --look51 $X/r68/look68_plain_corridor.json $S;;
  r) B $L/ring/$p $n $s $I --mode ring --set $p --look51 $X/r56/look56_clear.json --traced 64 $H $W $S;;
  rp) B $L/ringp/$p $n $s $I --mode ring --set $p $P --noskin $S;;
  rr) B2 $L/rings/$p $n $s $I --mode ring --set $p --look51 $X/r58/look58_ring.json --rings config/m5_rings.json --ringpass 1 --traced 64 $H $W $S;;
  rm) B2 $L/rings/$p $n $s $K --look51 $X/r58/look58_ring.json --rings config/m5_rings.json --ringpass 1 --traced 64 $H $W $S;;
  coat) B $L/traced/$p $n $s $I $COAT --look51 $X/r68/look68_coat.json --traced 96 $S;;
  coatp) B $L/plain/$p $n $s $I $COAT --look51 $X/r68/look68_plain_coat.json $S;; esac; }; export -f j
J=("tc S12.1 S12.1 7079 7159 - fd12a" "tc S12.2 S12.2 7160 7260 - fd12b" "p S12.1 S12.1 7079 7159 - -" "p S12.2 S12.2 7160 7260 - -" "rm S12.1 S12.1 7079 7159 - fd12a" "rm S12.2 S12.2 7160 7260 - fd12b")
export Q=$L/taken${1:-}; mkdir -p $Q; lane() { for x in "${J[@]}"; do mkdir "$Q/${x// /_}" 2>/dev/null || continue; j "$x"; done; }
lane & sleep 4; lane & wait; echo "Q69 done $(date +%T)"
