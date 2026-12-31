#!/bin/bash
# roughe3.sh: one word group on the disclosure page: the end card and the last piece again, joined with the other five of rough_e
cd /home/antiai-aiclub/Projects/sugar-push; A=renders/m5/look71/audit_e; R=renders/m5/look/reel; D=$R/rough_parts/rough_e; O=$R/rough_e.mp4; B=renders/m5/look71/old/rough_e2; [ -e $B ] && exit 1
bash scratch/m5_review/r71/endcard.sh || exit 1; mkdir -p $B; mv $O $D/6510-8447.mp4 $A $B/; mkdir -p $A
.venv/bin/python scripts/m5/look_edit.py 6510-8447 $D/6510-8447.mp4 --mbit 14 || exit 1
ffmpeg -y -v error -f concat -safe 0 -i $D/list.txt -i audio/postfilter/sugar-push-master-2026-12-29-deslopped.wav -map 0:v -map 1:a -c:v copy -af apad=whole_dur=281.6 -c:a aac -b:a 256k -map_metadata -1 -movflags +faststart $O || exit 1
ffprobe -v error -count_packets -show_entries stream=codec_type,duration,nb_read_packets -of csv=p=0 $O
.venv/bin/python scripts/m5/audit_sheets.py $O $A 2 4 5 & scripts/m5/look_small720.sh $O $A/sugar-push-rough-cut-e-720p.mp4 & (ffmpeg -v error -xerror -i $O -f null - && echo decodes) & wait
