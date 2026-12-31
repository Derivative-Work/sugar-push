#!/bin/bash
# roughf.sh: cut F (human interventions 164): the sung lines burned in, the labels a little higher, the new master, the end card with the phone's buzz credited
cd /home/antiai-aiclub/Projects/sugar-push; A=renders/m5/look74/audit_f; mkdir -p $A; O=renders/m5/look/reel/rough_f.mp4; [ -e $O ] && exit 1
bash scratch/m5_review/r71/overlays_full.sh slice1 slice3 & (.venv/bin/python scripts/m5/captions.py && bash scratch/m5_review/r71/endcard.sh) & wait
bash scratch/m5_review/r71/overlays_full.sh slice2 slice4 || exit 1
scripts/m5/rough_cut.sh rough_f || exit 1
.venv/bin/python scripts/m5/audit_sheets.py $O $A 2 4 5 & scripts/m5/look_small720.sh $O $A/sugar-push-rough-cut-f-720p.mp4 & (ffmpeg -v error -xerror -i $O -f null - && echo decodes) & wait
