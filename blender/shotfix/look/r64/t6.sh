#!/bin/bash
cd /home/antiai-aiclub/Projects/sugar-push
for w in 0.5 1.6; do o=renders/m5/look64/t6/w$w; mkdir -p $(dirname $o); blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r64/look64_phone_$w.json --wear codex:scratch/codex/look55/s9b/couple_codex.blend --waves clone_ --traced 64 --what shot --shot S9.9 --frames 5760-5760 --out $o > $o.log 2>&1; ls $o/codex/*/*.png; done
