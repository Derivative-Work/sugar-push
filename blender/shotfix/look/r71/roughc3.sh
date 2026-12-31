#!/bin/bash
# roughc3.sh: slice2's text again (OpenAI's line off the cutaway), its two pieces of rough_c again, joined; the small copy and the stills; the ones before are kept beside
cd /home/antiai-aiclub/Projects/sugar-push; D=renders/m5/look/reel/rough_parts/rough_c; A=renders/m5/look71/audit_c; mkdir -p $D/second $A/first; bash scratch/m5_review/r71/overlays_full.sh slice2 || exit 1
mv $D/2397-3790.mp4 $D/3791-5160.mp4 renders/m5/look/reel/rough_c.mp4 $D/second/; mv $A/*.jpg $A/*.mp4 $A/first/; p=()
for r in 2397-3790 3791-5160; do .venv/bin/python scripts/m5/look_edit.py $r $D/$r.mp4 --mbit 14 & p+=($!); done; for q in "${p[@]}"; do wait $q || exit 1; done
ffmpeg -y -v error -f concat -safe 0 -i $D/list2.txt -i audio/postfilter/sugar-push-master-2026-12-29-deslopped.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -map_metadata -1 -movflags +faststart renders/m5/look/reel/rough_c.mp4 || exit 1
echo joined; .venv/bin/python scripts/m5/audit_sheets.py renders/m5/look/reel/rough_c.mp4 $A 2 4 5 & scripts/m5/look_small720.sh renders/m5/look/reel/rough_c.mp4 $A/sugar-push-rough-cut-c-720p.mp4 & (ffmpeg -v error -xerror -i renders/m5/look/reel/rough_c.mp4 -f null - && echo decodes) & wait
