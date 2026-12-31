#!/bin/bash
# roughc2.sh: the bridge's piece of rough_c again with Codex's third pass, in two halves at once; joined; the small copy, the stills, the bridge alone; the first joins are kept beside the pieces
cd /home/antiai-aiclub/Projects/sugar-push; D=renders/m5/look/reel/rough_parts/rough_c; A=renders/m5/look71/audit_c; mkdir -p $D/first $A; mv $D/5161-6509.mp4 renders/m5/look/reel/rough_c.mp4 $D/first/; p=()
for r in 5161-5781 5782-6509; do .venv/bin/python scripts/m5/look_edit.py $r $D/$r.mp4 --mbit 14 & p+=($!); done; for q in "${p[@]}"; do wait $q || exit 1; done
sed "s/file '5161-6509.mp4'/file '5161-5781.mp4'\nfile '5782-6509.mp4'/" $D/list.txt > $D/list2.txt
ffmpeg -y -v error -f concat -safe 0 -i $D/list2.txt -i audio/postfilter/sugar-push-master-2026-12-29-deslopped.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -map_metadata -1 -movflags +faststart renders/m5/look/reel/rough_c.mp4 || exit 1
echo joined; .venv/bin/python scripts/m5/audit_sheets.py renders/m5/look/reel/rough_c.mp4 $A 2 4 5 & scripts/m5/look_small720.sh renders/m5/look/reel/rough_c.mp4 $A/sugar-push-rough-cut-c-720p.mp4 & (ffmpeg -v error -xerror -i renders/m5/look/reel/rough_c.mp4 -f null - && echo decodes) & 
ffmpeg -y -v error -ss 189.6667 -i renders/m5/look/reel/rough_c.mp4 -t 21.3333 -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -map_metadata -1 -movflags +faststart renders/m5/look71/bridge_e.mp4 & wait
