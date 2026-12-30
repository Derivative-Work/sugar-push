#!/bin/bash
# ph.sh <frames> <out> <look args...>: her phone on the chair (S7.5a)
cd /home/antiai-aiclub/Projects/sugar-push; f=$1 o=$2; shift 2; mkdir -p $(dirname $o); blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r60/ins60.py -- --mode phone --set phone_S7.5a "$@" --what shot --shot S7.5 --frames $f --out $o > $o.log 2>&1 && echo "P OK $o" || { echo "P FAIL $o"; grep "Error" $o.log | tail -3; }; grep "INS60" $o.log | cut -c1-3000
