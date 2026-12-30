#!/bin/bash
# ti.sh <mode> <setting> <shot> <frames> <samples> <out name> [more]
cd /home/antiai-aiclub/Projects/sugar-push; m=$1 s=$2 h=$3 f=$4 k=$5 o=renders/m5/look61/ti/$6; shift 6; [ -e $o ] && mv $o $o.$(date +%s)
scripts/m5/capped.sh 12 blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r60/ins60.py -- --mode $m --set $s --look51 scratch/m5_review/r56/look56_clear.json --traced $k "$@" --what shot --shot $h --frames $f --out $o > $o.log 2>&1 && echo "TI OK $s $(date +%T)" || { echo "TI FAIL $s"; grep -B3 Error $o.log | tail -5 | cut -c1-200; }; grep "INS60" $o.log | grep -v "hair\|pinch" | cut -c1-160 | head -8
