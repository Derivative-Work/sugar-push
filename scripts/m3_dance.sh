#!/bin/bash
# M3 dance rig: every render and post step, in order (production log 10; written by the dance subagent as
# renders/m3/dance/logs/run_all.sh, moved here by the lead agent so it is versioned). About 12 min on the RTX 5090.
set -e
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
mkdir -p renders/m3/dance/logs
rm -rf renders/m3/dance/rotation1 renders/m3/dance/chorus1 renders/m3/dance/previews
/usr/bin/time -f "rotation1 %e s, %M KB" blender -b --factory-startup --python blender/dance.py -- --span rotation1 \
    --what solve,preview,stills,guides --cams side,overhead,line,wide --stills 1317,1337,1357,1377,1397,1416 \
    > renders/m3/dance/logs/rotation1.log 2>&1
/usr/bin/time -f "chorus1 %e s, %M KB" blender -b --factory-startup --python blender/dance.py -- --span chorus1 \
    --what solve,preview,stills,guides --stills 1436,1456,1476,1496,1516,1536 > renders/m3/dance/logs/chorus1.log 2>&1
for sp in rotation1 chorus1; do
    .venv/bin/python -I blender/dance_post.py pose --span $sp
    .venv/bin/python -I blender/dance_post.py rec --span $sp
done
.venv/bin/python -I blender/dance_post.py mp4 --span chorus1 --panels side,overhead
.venv/bin/python -I blender/dance_post.py mp4 --span chorus1 --panels wide,line
.venv/bin/python -I blender/dance_post.py mp4 --span rotation1 --panels side,line
.venv/bin/python -I blender/dance_post.py mp4 --span rotation1 --panels wide,overhead
.venv/bin/python -I blender/dance_post.py sheet
echo ALL DONE
