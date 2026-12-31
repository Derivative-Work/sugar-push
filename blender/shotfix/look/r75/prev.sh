#!/bin/bash
# prev.sh <name> <samples> <frames> ...: test frames of S4.5a in the look's scene, a few samples
cd /home/antiai-aiclub/Projects/sugar-push; n=$1; s=$2; f=$3; shift 3
blender -b --factory-startup -t 10 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r56/look56_clear.json --wear codex:scratch/codex/look55/c1/couple_codex.blend --traced $s --what shot --shot S4.5a --frames $f --out renders/m5/look75/$n "$@"
