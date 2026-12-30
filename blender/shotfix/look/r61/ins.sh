#!/bin/bash
# ins.sh: the three small shots, one Blender at a time; then the second lane of q1.sh may start
cd /home/antiai-aiclub/Projects/sugar-push; export L=renders/m5/look61; mkdir -p $L/plain $L/traced
b() { o=$1 m=$2 s=$3 h=$4 f=$5; shift 5; blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r60/ins60.py -- --mode $m --set $s "$@" --what shot --shot $h --frames $f --out $o > $o.log 2>&1 && echo "I OK $o $(date +%T)" || echo "I FAIL $o"; }
T="--look51 scratch/m5_review/r56/look56_clear.json --traced 64" P="--look51 scratch/m5_review/r60/look60_plain.json" R="--rings scratch/m5_review/r61/rings_band.json"
b $L/traced/S6.2c band band_S6.2c S6.2 3140-3171 $R $T; b $L/plain/S6.2c band band_S6.2c S6.2 3140-3171 $R $P
b $L/traced/S6.1a note note_S6.1a S6.1 3104-3139 $T; b $L/plain/S6.1a note note_S6.1a S6.1 3104-3139 $P
b $L/traced/S6.7a clock clock_S6.7a S6.7 3722-3761 $T; b $L/plain/S6.7a clock clock_S6.7a S6.7 3722-3761 $P; echo "INS done"; touch $L/lane2
