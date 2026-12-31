#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
timeout --kill-after=10s 20m python3 make/draw.py
timeout --kill-after=10s 20m ffmpeg -hide_banner -loglevel error -nostdin -y \
    -threads 1 -filter_threads 1 -framerate 30 -start_number 5782 -i frames/%d.png \
    -an -frames:v 488 -vf 'scale=in_range=full:out_range=limited:out_color_matrix=bt709,setsar=1' \
    -c:v libx264 -threads 4 -x264-params 'lookahead_threads=1' -preset slow -crf 14 -pix_fmt yuv420p \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movie_timescale 30000 -video_track_timescale 30000 -movflags +faststart bridge.mp4
timeout 60 python3 make/draw.py --verify
