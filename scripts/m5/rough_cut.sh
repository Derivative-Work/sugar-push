#!/bin/bash
# rough_cut.sh <name> [mbit]: the whole song and the end card (0-8447) as it stands, in six pieces at once, joined, with the music laid once -> renders/m5/look/reel/<name>.mp4
cd "$(dirname "$(readlink -f "$0")")/../.."; n=$1; m=${2:-14}; D=renders/m5/look/reel/rough_parts/$n; mkdir -p "$D"; : > "$D/list.txt"; p=()
for r in 0-1077 1078-2396 2397-3790 3791-5160 5161-6509 6510-8447; do
  nice .venv/bin/python scripts/m5/look_edit.py $r "$D/$r.mp4" --mbit "$m" & p+=($!); echo "file '$r.mp4'" >> "$D/list.txt"; done
for q in "${p[@]}"; do wait "$q" || { echo "a piece failed"; exit 1; }; done
ffmpeg -y -v error -f concat -safe 0 -i "$D/list.txt" -i audio/postfilter/sugar-push-master-2026-12-31-deslopped.wav -map 0:v -map 1:a -c:v copy -af apad=whole_dur=281.6 -c:a aac -b:a 256k -map_metadata -1 -movflags +faststart "renders/m5/look/reel/$n.mp4" && ffprobe -v error -count_packets -show_entries stream=codec_type,duration,nb_read_packets -of csv=p=0 "renders/m5/look/reel/$n.mp4"
