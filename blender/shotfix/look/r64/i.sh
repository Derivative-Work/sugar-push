#!/bin/bash
# i.sh <mode> <cut> <host shot> <frames> <out> <look51 args...>: one of the breakdown's own shots, staged in another shot's hall
cd /home/antiai-aiclub/Projects/sugar-push; m=$1 c=$2 h=$3 f=$4 o=$5; shift 5; mkdir -p $(dirname $o)
blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r64/ins64.py -- --mode $m --set ${m}_$c "$@" --what shot --shot $h --frames $f --out $o > $o.log 2>&1; n=$(find $o/codex -name '*.png' 2>/dev/null | wc -l); [ $n = $((${f#*-} - ${f%-*} + 1)) ] && echo "I OK $c $o $n" || { echo "I FAIL $c ($n pictures)"; grep "Error\|line " $o.log | tail -4 | cut -c1-220; }; grep "INS6" $o.log | cut -c1-300
