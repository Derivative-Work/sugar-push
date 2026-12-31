#!/bin/bash
# roughf2.sh: the last caption gone before "Rotate.": the last piece again, joined with the other five of rough_f
cd /home/antiai-aiclub/Projects/sugar-push; A=renders/m5/look74/audit_f; R=renders/m5/look/reel; D=$R/rough_parts/rough_f; O=$R/rough_f.mp4; B=renders/m5/look74/old/rough_f1; [ -e $B ] && exit 1
mkdir -p $B; mv $O $D/6510-8447.mp4 $A $B/; mkdir -p $A
.venv/bin/python scripts/m5/look_edit.py 6510-8447 $D/6510-8447.mp4 --mbit 14 || exit 1
ffmpeg -y -v error -f concat -safe 0 -i $D/list.txt -i audio/postfilter/sugar-push-master-2026-12-31-deslopped.wav -map 0:v -map 1:a -c:v copy -af apad=whole_dur=281.6 -c:a aac -b:a 256k -map_metadata -1 -movflags +faststart $O || exit 1
ffprobe -v error -count_packets -show_entries stream=codec_type,duration,nb_read_packets -of csv=p=0 $O
.venv/bin/python scripts/m5/audit_sheets.py $O $A 2 4 5 & scripts/m5/look_small720.sh $O $A/sugar-push-rough-cut-f-720p.mp4 & (ffmpeg -v error -xerror -i $O -f null - && echo decodes) & wait
