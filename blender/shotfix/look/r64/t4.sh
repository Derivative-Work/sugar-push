#!/bin/bash
cd /home/antiai-aiclub/Projects/sugar-push; sed '/cut S9.2/d' scratch/m5_review/r64/t1.sh > scratch/m5_review/r64/t1b.sh; T1=$T1 bash scratch/m5_review/r64/t1b.sh
o=renders/m5/look64/$T1/S9.9; blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r64/look64_phone.json --wear codex:scratch/codex/look55/s9b/couple_codex.blend --waves clone_ --traced 64 --what shot --shot S9.9 --frames 5760-5760 --out $o > $o.log 2>&1; ls $o/codex/*/*.png
