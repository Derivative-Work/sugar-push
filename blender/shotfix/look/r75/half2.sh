#!/bin/bash
# half2.sh guide|plain: S4.5a's first half (1796-1855) again over the corrected far arms and the clothes built on them: the guide in two parts, then the plain render and the rings, two Blenders at a time
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look75/half2; X=scratch/m5_review; W=codex:scratch/codex/look55/c75/couple_codex.blend; R="--replay renders/m5/look75/dance_far3"; mkdir -p $O
P() { n=$1; shift; blender -b --factory-startup -t 10 --python-exit-code 1 --python $X/r50/look51.py -- "$@" --what shot --shot S4.5a $R > $O/$n.log 2>&1 && echo "OK $n $(date +%T)" || { echo "FAIL $n"; grep Error $O/$n.log | tail -2; }; }
G="--look51 $X/r56/look56_clear.json --wear $W --traced 64"
if [ $1 = guide ]; then P ga $G --frames 1796-1825 --out $O/ga & sleep 12; P gb $G --frames 1826-1855 --out $O/gb & wait
else P plain --look51 $X/r60/look60_plain.json --noskin --frames 1796-1855 --out $O/plain & sleep 12; P rings --look51 $X/r58/look58_ring.json --wear $W --rings config/m5_rings.json --ringpass 1 --traced 48 --frames 1796-1855 --out $O/rings & wait; fi
