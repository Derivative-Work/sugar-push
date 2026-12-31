#!/bin/bash
# endcard.sh: the end card (credits, disclosure, the series' card; Cards.tsx END_HOLD) as frames, into the look's S12.4; the ones before are kept in look71/old
cd /home/antiai-aiclub/Projects/sugar-push; D=renders/m5/look71/endcard; F=renders/m5/look/final/S12.4; o=renders/m5/look71/old/endcard_$(date +%d%H%M%S); mkdir -p $o/final; [ -d $D ] && mv $D $o/; mv $F/*.png $o/final/; mkdir -p $D/png
ANIM_CONCURRENCY=8 nice node remotion/kit_render.mjs EndCard-S12-4 $D/endcard.mp4 1 '{}' && ffmpeg -y -v error -i $D/endcard.mp4 $D/png/%05d.png || exit 1
i=7608; for p in $D/png/*.png; do cp $p $F/$i.png; i=$((i+1)); done; echo "$(ls $F | wc -l) frames, last $((i-1))"
