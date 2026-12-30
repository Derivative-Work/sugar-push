#!/bin/bash
cd /home/antiai-aiclub/Projects/sugar-push; export T=renders/m5/look68/probe; mkdir -p $T
b() { set -- $1; n=$1 s=$2 f=$3; shift 3; CUDA_VISIBLE_DEVICES= blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r68/probe68.py -- --look51 scratch/m5_review/r56/look56_clear.json "$@" --what shot --shot $s --frames $f --out $T/$n > $T/$n.log 2>&1; grep -c PROBE $T/$n.log | sed "s/^/P $n /"; }; export -f b
printf '%s\n' "D S11.1 6290-6291" "k0 S11.1 6290-6291 --variant 0" "D2 S11.2 6410-6411" "k4 S11.2 6410-6411 --variant 4" "D3 S11.3 6470-6471" "k3 S11.3 6470-6471 --variant 3" | xargs -d '\n' -P 2 -I{} bash -c 'b "{}"'
