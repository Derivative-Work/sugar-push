#!/bin/bash
# fin.sh <cut> <arm>: the frames of an experiment's take, finished like any cut
cd /home/antiai-aiclub/Projects/sugar-push; export M5_LOOK=scratch/m5_review/r66/look66.json
[ -e renders/m5/look/out/$1t_$2_s139_hd ] || .venv/bin/python -I scripts/m5/look5.py join $1 --span 4689-4769 --arms $2 --seed 139; scripts/m5/capped.sh 12 .venv/bin/python scripts/m5/look.py finish $1; ls renders/m5/look/final/$1 | wc -l
