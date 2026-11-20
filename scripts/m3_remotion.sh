#!/usr/bin/env bash
# M3 overlay kit in one command: the cue frames, the test plate, every review still and preview, the door-sign
# texture for the Blender set, and the two contact sheets. CPU only (swangle), Remotion concurrency 2, niced, since
# the Blender parts of M3 share the machine. About a minute.
#   cues    remotion/src/data/overlay_cues.json, remotion/public/data/*.json   (scripts/m3_overlay_cues.py)
#   plate   renders/m3/remotion/bg/{busy_dark,mid_grey}.png                     (scripts/m3_overlay_bg.py)
#   stills  renders/m3/remotion/stills/*.png (transparent overlays, opaque cards and textures)
#   mp4     renders/m3/remotion/mp4/*.mp4 (previews over the plate, with the review audio)
#   tex     assets/gen/tex/door_sign.png (1600x1200), renders/m3/remotion/stills/tex_status_screen_1920x1200.png
#   sheets  review/m3_overlays.jpg, review/m3_overlays_bridge.jpg              (scripts/m3_overlay_sheet.py)
# Rerun after any M2 rerun (scripts/m2.sh) or a change under remotion/.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
OUT=renders/m3/remotion
mkdir -p "$OUT/stills" "$OUT/mp4" assets/gen/tex
PY=".venv/bin/python -I"

$PY scripts/m3_overlay_cues.py | tee "$OUT/cues.log"
$PY scripts/m3_overlay_bg.py
npx tsc -p tsconfig.json
$PY scripts/m3_overlay_sheet.py jobs
nice -n 10 node remotion/render.mjs "$OUT/jobs.json" 2>&1 | grep -v -i -e "version mismatch" -e "^\s*$" | tee "$OUT/render.log"
cp "$OUT/stills/tex_door_sign_1600x1200.png" assets/gen/tex/door_sign.png

# previews: mux the review audio (config/timing.json review_audio) under each, from its first shot's start
AUDIO=$($PY -c "import json; print(json.load(open('config/timing.json'))['review_audio'])")
for row in "preview_S5.1-S5.2_year_roll S5.1" "preview_S4.1-S4.3_chorus1_counts S4.1" "preview_S8.2_slot_line_demo S8.2"; do
  read -r name shot <<<"$row"
  ss=$($PY -c "import json; print(json.load(open('timing/shot_times.json'))['shots']['$shot']['start_frame'] / 30)")
  ffmpeg -loglevel error -y -i "$OUT/mp4/$name.mp4" -ss "$ss" -i "$AUDIO" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest \
    "$OUT/mp4/$name.audio.mp4" && mv "$OUT/mp4/$name.audio.mp4" "$OUT/mp4/$name.mp4"
  echo "$OUT/mp4/$name.mp4 (audio from $ss s)"
done

$PY scripts/m3_overlay_sheet.py sheet
