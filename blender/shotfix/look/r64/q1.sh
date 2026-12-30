#!/bin/bash
# q1.sh: the breakdown: guides, plain renders (the light) and the joined hands with their masks; two lanes (two Blenders at most); a frozen shot is one picture
cd /home/antiai-aiclub/Projects/sugar-push; export R=scratch/m5_review/r64 L=renders/m5/look64 X=scratch/m5_review; mkdir -p $L/traced $L/plain $L/skin $L/rings
B() { o=$1 n=$2; shift 2; mkdir -p $(dirname $o); blender -b --factory-startup -t 11 --python-exit-code 1 "$@" --out $o > $o.log 2>&1; c=$(find $o/* -path "*/S9*/*.png" ! -path "*/frames/*" 2>/dev/null | wc -l); [ $c = $n ] && echo "J OK $o $c $(date +%T)" || { echo "J FAIL $o ($c of $n)"; grep "Error" $o.log | tail -2 | cut -c1-200; }; }; export -f B
j() { set -- $1; k=$1 s=$2 a=$3 b=$4; n=$((b-a+1)); S="--what shot --shot $s --frames $a-$b"; T="--traced 64"; W9="--waves clone_ --wear codex:scratch/codex/look55/s9/couple_codex.blend"; W9b="--waves clone_ --wear codex:scratch/codex/look55/s9b/couple_codex.blend"; K="--python $X/r50/look51.py -- --look51"; I="--python $R/ins64.py --"; P=$X/r60/look60_plain.json
 case $k in
  street) B $L/traced/$s $n $I --mode street --set street_$s --look51 $R/look64_out.json $T --waves clone_ $S;;
  streetp) B $L/plain/$s $n $I --mode street --set street_$s --look51 $P $S;;
  cut) B $L/traced/$s $n $I --mode cut --set cut_$s --look51 $X/r56/look56_clear.json $T $W9 $S;;
  cutp) B $L/plain/$s $n $I --mode cut --set cut_$s --look51 $P $S;;
  land) B $L/traced/$s $n $I --mode $5 --set $5_$s --look51 $R/look64_out.json $T $S;;
  landp) B $L/plain/$s $n $I --mode $5 --set $5_$s --look51 $P $S;;
  face) B $L/traced/$s $n $I --mode face --set face_$s --look51 $R/look64_dark.json $T $S;;
  facep) B $L/plain/$s $n $I --mode face --set face_$s --look51 $R/look64_plain_dj.json $S;;
  lit) B $L/traced/${s}_lit $n $K $X/r56/look56_clear.json $T $W9 $S;;
  dark) B $L/traced/${s}_dark $n $K $R/look64_dark.json $T $W9 $S;;
  hands) B $L/traced/$s $n $K $R/look64_dark.json $T $W9b --hands $R/hands_$s.json --rings config/m5_rings.json $S;;
  skin) B $L/skin/${s}_$5 $n $K $X/r61/look61_skin$6.json $W9b --hands $R/hands_$s.json --traced 24 $S;;
  phone) B $L/traced/$s $n $K $R/look64_phone_0.5.json $T $W9b $S;;
  phonep) B $L/plain/$s $n $K $R/look64_plain_phone.json $W9b $S;; esac; }; export -f j
J=("hands S9.8 5538 5538" "dark S9.7 5416 5416" "phone S9.9 5700 5700" "phonep S9.9 5700 5700" "skin S9.8 5538 5538 hers" "skin S9.8 5538 5538 his _his" "face S9.6 5356 5415" "street S9.1 4972 5052" "facep S9.6 5356 5415" "cut S9.2 5053 5132" "lit S9.5 5295 5345" "land S9.3 5133 5213 horizon" "dark S9.5 5346 5355" "land S9.4 5214 5294 field" "streetp S9.1 4972 5052" "cutp S9.2 5053 5132" "landp S9.3 5133 5213 horizon" "landp S9.4 5214 5294 field")
export Q=$L/taken; mkdir -p $Q
lane() { for x in "${J[@]}"; do mkdir "$Q/${x// /_}" 2>/dev/null || continue; j "$x"; done; }
lane & sleep 4; lane & wait; echo "Q1 done $(date +%T)"
