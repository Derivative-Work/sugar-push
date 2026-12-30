#!/bin/bash
# q1c.sh: the final chorus, what q1.sh and q1b.sh left: the coat with its camera moving, the ring close-ups (S11.3a) and the ring layers. As q1.sh: guides (traced) and plain renders (the light) of its fourteen pieces; two lanes, two Blenders at most. A montage shot's pieces are named by their partner: S11.1k0
cd /home/antiai-aiclub/Projects/sugar-push; export L=renders/m5/look68 X=scratch/m5_review; mkdir -p $L/traced $L/plain $L/ring $L/ringp $L/rings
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
J=("coat S11.6 S11.6 6674 6753 - -" "coatp S11.6 S11.6 6674 6753 - -" "r ring_k0 S11.1 6280 6296 0 f0" "r ring_k5 S11.2 6360 6376 5 f5" "r ring_k4 S11.2 6400 6416 4 f4" "r ring_k6 S11.1 6325 6341 6 f6" "rp ring_k0 S11.1 6280 6296 0 -" "rp ring_k5 S11.2 6360 6376 5 -" "rp ring_k4 S11.2 6400 6416 4 -" "rp ring_k6 S11.1 6325 6341 6 -" "rr ring_k0 S11.1 6280 6296 0 f0" "rr ring_k5 S11.2 6360 6376 5 f5" "rr ring_k4 S11.2 6400 6416 4 f4" "rr ring_k6 S11.1 6325 6341 6 f6" "rm S11.1k0 S11.1 6270 6310 0 f0" "rm S11.1k6 S11.1 6311 6350 6 f6" "rm S11.2k5 S11.2 6351 6391 5 f5" "rm S11.2k4 S11.2 6392 6430 4 f4" "rm S11.3k3 S11.3 6431 6511 3 f3" "rm S11.6ak2 S11.6a 6754 6794 2 f2" "rm S11.6ak6 S11.6a 6795 6814 6 f6b" "rm S11.8 S11.8 7018 7078 - fd8")
export Q=$L/taken${1:-}; mkdir -p $Q; lane() { for x in "${J[@]}"; do mkdir "$Q/${x// /_}" 2>/dev/null || continue; j "$x"; done; }
lane & sleep 4; lane & wait; echo "Q1 done $(date +%T)"
