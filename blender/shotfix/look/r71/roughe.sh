#!/bin/bash
# roughe.sh: after the audits: the end card, every slice's text, the whole film again (rough_e), its small copy and the stills
cd /home/antiai-aiclub/Projects/sugar-push; A=renders/m5/look71/audit_e; mkdir -p $A; [ -e renders/m5/look/reel/rough_e.mp4 ] && exit 1
bash scratch/m5_review/r71/endcard.sh || exit 1; bash scratch/m5_review/r71/overlays_full.sh slice1 slice2 || exit 1; bash scratch/m5_review/r71/overlays_full.sh slice3 slice4 || exit 1
scripts/m5/rough_cut.sh rough_e || exit 1; O=renders/m5/look/reel/rough_e.mp4
.venv/bin/python scripts/m5/audit_sheets.py $O $A 2 4 5 & scripts/m5/look_small720.sh $O $A/sugar-push-rough-cut-e-720p.mp4 & (ffmpeg -v error -xerror -i $O -f null - && echo decodes) & wait
