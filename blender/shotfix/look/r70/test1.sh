#!/bin/bash
# test1.sh: the prelude (S1.1 to S1.3): single frames of the guides (traced), two Blenders at most
cd /home/antiai-aiclub/Projects/sugar-push; export T=renders/m5/look70/test
b() { s=$1 f=$2 a=$3; W="--waves clone_ --noskin"; blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r56/look56_clear.json --traced 64 $a --what shot --shot $s --frames $f --out $T/${s}_${f%%-*} > $T/${s}_${f%%-*}.log 2>&1 && echo "OK $s $f $(date +%T)" || { echo "FAIL $s $f $(date +%T)"; grep "Error" $T/${s}_${f%%-*}.log | tail -n 3 | cut -c1-250; }; }; export -f b
C="--coatfix scratch/m5_review/r57/coat.json:s13 --coat scratch/codex/look55/coat_v2/coat_s13.blend --dust 0"
printf '%s\n' "S1.3|258-258|$C" "S1.2|203-203|" "S1.1|163-163|" "S1.3|300-300|$C" | xargs -P 2 -I{} bash -c 'IFS="|" read -r s f a <<< "{}"; b "$s" "$f" "$a"'
