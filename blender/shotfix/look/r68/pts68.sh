#!/bin/bash
# pts68.sh: the hands' places for every piece with the main couple near; the rest get none
cd /home/antiai-aiclub/Projects/sugar-push; export T=renders/m5/look68/pts; mkdir -p $T
b() { set -- $1; p=$1 s=$2 f=$3; shift 3; PTS=$p CUDA_VISIBLE_DEVICES= blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r68/pts68.py -- --look51 scratch/m5_review/r56/look56_clear.json --noskin "$@" --what shot --shot $s --frames $f --out $T/$p > $T/$p.log 2>&1 && echo "PTS OK $p" || { echo "PTS FAIL $p"; grep "Error" $T/$p.log | tail -n 2 | cut -c1-200; }; }; export -f b
printf '%s\n' "S11.1k0 S11.1 6270-6310 --variant 0" "S11.1k6 S11.1 6311-6350 --variant 6" "S11.2k5 S11.2 6351-6391 --variant 5" "S11.2k4 S11.2 6392-6430 --variant 4" "S11.3k3 S11.3 6431-6511 --variant 3" "S11.6ak2 S11.6a 6754-6794 --variant 2" "S11.6ak6 S11.6a 6795-6814 --variant 6" "S11.8 S11.8 7018-7078" "S11.8a S11.8a 7048-7067" | xargs -d '\n' -P ${LANES:-2} -I{} bash -c 'b "{}"'
.venv/bin/python -c "
import json
for p,a,b in (('S11.4',6512,6592),('S11.5',6593,6673),('S11.6',6674,6753),('S11.7',6815,6915),('S11.7a',6916,7017)): json.dump({'hands':{f:[] for f in range(a,b+9)},'heads':{}},open(f'renders/m5/look60/pts/{p}.json','w'))"; echo "PTS done"
