#!/bin/bash
# roughb2.sh: rough_b's last piece again with the new end card, joined, the small copy and the stills (the first joins are kept beside the pieces)
cd /home/antiai-aiclub/Projects/sugar-push; D=renders/m5/look/reel/rough_parts/rough_b; A=renders/m5/look71/audit_b; o=old_$(date +%H%M%S); mkdir -p $D/$o $A/$o; for f in $D/6510-7967.mp4 renders/m5/look/reel/rough_b.mp4; do [ -e $f ] && mv $f $D/$o/; done; for f in $A/*.jpg $A/*.mp4; do [ -e $f ] && mv $f $A/$o/; done
.venv/bin/python scripts/m5/look_edit.py 6510-7967 $D/6510-7967.mp4 --mbit 14 || exit 1
ffmpeg -y -v error -f concat -safe 0 -i $D/list.txt -i audio/postfilter/sugar-push-master-2026-12-29-deslopped.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -map_metadata -1 -movflags +faststart renders/m5/look/reel/rough_b.mp4 || exit 1
.venv/bin/python scripts/m5/audit_sheets.py renders/m5/look/reel/rough_b.mp4 $A 2 4 5 & scripts/m5/look_small720.sh renders/m5/look/reel/rough_b.mp4 $A/sugar-push-rough-cut-b-720p.mp4 & (ffmpeg -v error -xerror -i renders/m5/look/reel/rough_b.mp4 -f null - && echo decodes) & wait
