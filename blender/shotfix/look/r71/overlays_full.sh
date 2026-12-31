#!/bin/bash
# overlays_full.sh <slice>...: the text layers at 1920 x 1080, side by side
cd /home/antiai-aiclub/Projects/sugar-push; p=()
for s in "$@"; do ANIM_CONCURRENCY=5 .venv/bin/python scripts/m5/animatic.py overlays --slice $s --full & p+=($!); done; r=0; for q in "${p[@]}"; do wait $q || r=1; done; exit $r
