#!/bin/bash
# look_small720.sh <in.mp4> <out.mp4> [start second]: as look_small.sh, at 1280x720, for a whole film under 30 MiB
i=$1; o=$2; ss=${3:-0}; D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$i" 2>/dev/null | python3 -c "print(float(input())-$ss)"); VB=$(python3 -c "print(int(28.2*1024*1024*8/$D/1000-165))"); T=$(mktemp -d)
for p in 1 2; do if [ $p = 1 ]; then x="-an -f null /dev/null"; else x="-c:a aac -b:a 160k -movflags +faststart -map_metadata -1 -map_chapters -1 $o"; fi
  ffmpeg -y -loglevel error -ss $ss -i "$i" -map 0:v -map 0:a -vf scale=1280:720:flags=lanczos -c:v libx264 -preset slow -tune film -aq-mode 3 -b:v ${VB}k -pass $p -passlogfile $T/p -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 $x 2>&1 | grep -v "QT chapter"; done
echo "$o $VB kbit/s $(stat -c %s $o) bytes, frames $(ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=nb_read_packets -of csv=p=0 $o)"
