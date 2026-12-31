#!/bin/bash
# r69/q2.sh [test]: the ending's wide (7261-7417): a guide for every partner over his own beat and four frames either side where the shot has them; two lanes, two Blenders at most
cd /home/antiai-aiclub/Projects/sugar-push; export L=renders/m5/look69 X=scratch/m5_review; mkdir -p $L/wide
j() { set -- $1; p=$1 s=$2 a=$3 b=$4 w=$5; F=""; [ $p = own ] || F="--face $p"; o=$L/wide/${p}_$a; n=$((b-a+1)); blender -b --factory-startup -t 11 --python-exit-code 1 --python $X/r69/look69e.py -- $F --look51 $X/r56/look56_clear.json --traced 64 --rings config/m5_rings.json --waves clone_ --keephair clone_lead0,clone_lead1,clone_lead2,clone_lead3,clone_lead4,clone_lead5,clone_lead6 --noskin --coils clone_lead1 --wear codex:scratch/codex/look55/$w/couple_codex.blend --wearf --what shot --shot $s --frames $a-$b --out $o > $o.log 2>&1
 c=$(find $o/codex/$s -name '*.png' 2>/dev/null | wc -l); [ $c = $n ] && echo "J OK $o $c $(date +%T)" || { echo "J FAIL $o ($c of $n)"; grep "Error" $o.log | tail -n 3 | cut -c1-200; }; }; export -f j
J=("own S12.2a 7261 7285 fd12c" "18 S12.2a 7278 7305 fd12c" "44 S12.2a 7298 7326 fd12c" "24 S12.2a 7319 7342 fd12c" "32 S12.3 7343 7367 fd12c" "50 S12.3 7360 7387 fd12c" "36 S12.3 7380 7407 fd12c" "own S12.3 7400 7417 fd12c")
[ "$1" = test ] && J=("own S12.2a 7265 7265 fd12c" "18 S12.2a 7290 7290 fd12c")
[ "$1" = own ] && J=("own S12.2a 7286 7314 fd12c" "own S12.2a 7315 7342 fd12c" "own S12.3 7343 7371 fd12c" "own S12.3 7372 7399 fd12c")
export Q=$L/takenw${1:-}; mkdir -p $Q; lane() { for x in "${J[@]}"; do mkdir "$Q/${x// /_}" 2>/dev/null || continue; j "$x"; done; }
lane & sleep 4; lane & wait; echo "Q2 done $(date +%T)"
