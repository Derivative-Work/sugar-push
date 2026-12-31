#!/bin/bash
# roughg.sh: cut G: the like on the window (S2.6) and the whole sugar push from the side (S4.5a): the first two pieces again, joined with rough_f's other four (hard links)
cd /home/antiai-aiclub/Projects/sugar-push; A=renders/m5/look75/audit_g; R=renders/m5/look/reel; F=$R/rough_parts/rough_f; D=$R/rough_parts/rough_g; O=$R/rough_g.mp4; [ -e $O ] && exit 1
mkdir -p $D $A; cp $F/list.txt $D/; for r in 2397-3790 3791-5160 5161-6509 6510-8447; do [ -e $D/$r.mp4 ] || ln $F/$r.mp4 $D/ || exit 1; done; p=()
for r in 0-1077 1078-2396; do [ -s $D/$r.mp4 ] || { nice .venv/bin/python scripts/m5/look_edit.py $r $D/$r.mp4 --mbit 14 & p+=($!); }; done; for q in "${p[@]}"; do wait $q || exit 1; done
ffmpeg -y -v error -f concat -safe 0 -i $D/list.txt -i audio/postfilter/sugar-push-master-2026-12-31-deslopped.wav -map 0:v -map 1:a -c:v copy -af apad=whole_dur=281.6 -c:a aac -b:a 256k -map_metadata -1 -movflags +faststart $O || exit 1
ffprobe -v error -count_packets -show_entries stream=codec_type,duration,nb_read_packets -of csv=p=0 $O
.venv/bin/python scripts/m5/audit_sheets.py $O $A 2 4 5 & scripts/m5/look_small720.sh $O $A/sugar-push-rough-cut-g-720p.mp4 & (ffmpeg -v error -xerror -i $O -f null - && echo decodes) & wait
