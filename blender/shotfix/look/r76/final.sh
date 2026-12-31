#!/bin/bash
# final.sh: the approved cut G again as the upload file: the same frames and sound, 40 Mbit/s instead of 14 (YouTube encodes it once more), sound at 320 kbit/s; two pieces at a time
cd /home/antiai-aiclub/Projects/sugar-push; D=renders/m5/look/reel/rough_parts/final; O=renders/release/sugar-push_1080p.mp4; [ -e $O ] && exit 1; mkdir -p $D; : > $D/list.txt
P=(0-1077 1078-2396 2397-3790 3791-5160 5161-6509 6510-8447); for r in ${P[@]}; do echo "file '$r.mp4'" >> $D/list.txt; done
for i in 0 2 4; do p=(); for r in ${P[$i]} ${P[$((i+1))]}; do [ -s $D/$r.mp4 ] || { nice .venv/bin/python scripts/m5/look_edit.py $r $D/$r.mp4 --mbit 40 & p+=($!); }; done; for q in ${p[@]}; do wait $q || exit 1; done; done
ffmpeg -y -v error -f concat -safe 0 -i $D/list.txt -i audio/postfilter/sugar-push-master-2026-12-31-deslopped.wav -map 0:v -map 1:a -c:v copy -af apad=whole_dur=281.6 -c:a aac -b:a 320k -map_metadata -1 -movflags +faststart $O || exit 1
ffprobe -v error -count_packets -show_entries stream=codec_type,duration,nb_read_packets,bit_rate -of csv=p=0 $O; echo "FINAL DONE"
