#!/bin/bash
# ct.sh: camera tries for verse 3 (CAMTEST in look51.py): <name> <shot> <frames> <json>
cd /home/antiai-aiclub/Projects/sugar-push; export O=renders/m5/look62/t; mkdir -p $O
t() { IFS='|' read n s f c <<< "$1"; W="--wear codex:scratch/codex/look55/v3/couple_codex.blend"; CAMTEST="$c" blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r56/look56_clear.json $W --traced 24 --what shot --shot $s --frames $f --out $O/$n > $O/$n.log 2>&1 && echo "T OK $n" || { echo "T FAIL $n"; grep Error $O/$n.log | tail -2; }; }; export -f t
printf '%s\n' "${T[@]}" | cat - "$1" | grep . | xargs -d '\n' -P 2 -I{} bash -c 't "$1"' _ {}
