#!/bin/bash
# roughd.sh: rough_d = rough_c with the phone shot drawn again (S10.3) and the longer end card with the series' card: only those two pieces are cut again; then the small copy, the stills, the bridge alone
cd /home/antiai-aiclub/Projects/sugar-push; C=renders/m5/look/reel/rough_parts/rough_c; D=renders/m5/look/reel/rough_parts/rough_d; A=renders/m5/look71/audit_d; O=renders/m5/look/reel/rough_d.mp4; mkdir -p $D $A; p=()
[ -e $O ] && { echo "$O is there already"; exit 1; }
for r in 5782-6509 6510-8357; do [ -e $D/$r.mp4 ] && continue; .venv/bin/python scripts/m5/look_edit.py $r $D/$r.mp4 --mbit 14 & p+=($!); done; for q in "${p[@]}"; do wait $q || exit 1; done
: > $D/list.txt; for r in 0-1077 1078-2396 2397-3790 3791-5160 5161-5781; do echo "file '../rough_c/$r.mp4'" >> $D/list.txt; done; for r in 5782-6509 6510-8357; do echo "file '$r.mp4'" >> $D/list.txt; done
ffmpeg -y -v error -f concat -safe 0 -i $D/list.txt -i audio/postfilter/sugar-push-master-2026-12-29-deslopped.wav -map 0:v -map 1:a -c:v copy -af apad=whole_dur=278.6 -c:a aac -b:a 256k -map_metadata -1 -movflags +faststart $O || exit 1
ffprobe -v error -count_packets -show_entries stream=codec_type,duration,nb_read_packets -of csv=p=0 $O; cp docs/audit_prompt.txt docs/sources.md docs/youtube_description.txt $A/
.venv/bin/python scripts/m5/audit_sheets.py $O $A 2 4 5 & scripts/m5/look_small720.sh $O $A/sugar-push-rough-cut-d-720p.mp4 & (ffmpeg -v error -xerror -i $O -f null - && echo decodes) & wait
