#!/bin/bash
# probe.sh <tag> <frame>: the lead's head as either other man, close, one frame each; two Blenders at most
cd /home/antiai-aiclub/Projects/sugar-push; O=scratch/m5_review/r65/probe_$1; mkdir -p $O
r() { blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r56/look56_clear.json --wear codex:scratch/codex/look55/s8/couple_codex.blend --waves clone_ --man $1 --traced 48 --zoom ${Z:-270,40,3.5} --what shot --shot S8.3 --frames $2-$2 --out $O/$1 > $O/$1.log 2>&1; echo "$1 exit $?"; }
for m in ${M:-silver bald}; do r $m $2 & sleep 3; done; wait
