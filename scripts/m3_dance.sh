#!/bin/bash
# M3 dance rig, second pass (the connection drives it; human interventions 9, decisions 12), rounds 3 to 14 (the
# leads signal first, readable by the count before, unhurried hands, under the arm with room, no snaps, no lunge, a
# right side pass under the arm, nothing through the bodies, the whip's offset hold and its triple stepped round
# the couple, the knees, hips and raised elbows planned over the span, no leg through the dancer's own; human interventions 10 to 14,
# decisions 16 to 24):
# every solve, render and post step, in order. Three spans: verse 1 (bars 5.1-14.3, the Follow and Lead 1), the first rotation (14.3-19.1)
# and chorus 1 (bars 19-24). About 2 h 50 min (each span's plan runs the whip step search again on one core, about 30 min, and the spans run in turn). renders/ is git-ignored and regenerable; the first pass's
# previews are kept in renders/m3/dance_v1_previews/ (copied before this ran) for the side-by-side, round 2's data and
# previews in renders/m3/dance_round2/, round 3's to 13's in renders/m3/dance_round3/ to dance_round13/ (round 13 is
# review/m3_dance_signals.png's "before").
set -e
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
mkdir -p renders/m3/dance/logs
rm -rf renders/m3/dance/verse1 renders/m3/dance/rotation1 renders/m3/dance/chorus1 renders/m3/dance/previews
/usr/bin/time -f "verse1 %e s, %M KB" blender -b --factory-startup --python blender/dance.py -- --span verse1 \
    --what solve,preview,stills,guides --cams side,overhead,wide,line \
    --stills 401,421,441,461,481,501,521,541,561,580,600,620,640,660,680,700,720,740,760,780,800,820,840,859,879,899,919,939,959,979,999,1019,1039,1059 \
    > renders/m3/dance/logs/verse1.log 2>&1
/usr/bin/time -f "rotation1 %e s, %M KB" blender -b --factory-startup --python blender/dance.py -- --span rotation1 \
    --what solve,preview,stills,guides --cams side,overhead,line,wide \
    --stills 1118,1158,1198,1218,1238,1258,1271,1277,1297,1317,1337,1357,1377,1397,1416 \
    > renders/m3/dance/logs/rotation1.log 2>&1
/usr/bin/time -f "chorus1 %e s, %M KB" blender -b --factory-startup --python blender/dance.py -- --span chorus1 \
    --what solve,preview,stills,guides --stills 1436,1456,1476,1496,1516,1536,1676,1696,1716,1736,1756,1776 \
    > renders/m3/dance/logs/chorus1.log 2>&1
for sp in verse1 rotation1 chorus1; do
    .venv/bin/python -I blender/dance_post.py pose --span $sp
    .venv/bin/python -I blender/dance_post.py rec --span $sp
done
.venv/bin/python -I blender/dance_post.py mp4 --span verse1 --panels side,overhead
.venv/bin/python -I blender/dance_post.py mp4 --span verse1 --panels wide,line
.venv/bin/python -I blender/dance_post.py mp4 --span rotation1 --panels side,line
.venv/bin/python -I blender/dance_post.py mp4 --span rotation1 --panels wide,overhead
.venv/bin/python -I blender/dance_post.py mp4 --span chorus1 --panels side,overhead
.venv/bin/python -I blender/dance_post.py mp4 --span chorus1 --panels wide,line
.venv/bin/python -I blender/dance_post.py versus
.venv/bin/python -I blender/dance_post.py sheet
.venv/bin/python -I blender/dance_post.py patterns
.venv/bin/python -I blender/dance_post.py conn
.venv/bin/python -I blender/dance_post.py timing
.venv/bin/python -I blender/dance_post.py signals
blender -b --factory-startup --python blender/dance_ballroom_test.py -- renders/m3/dance/ballroom_test \
    > renders/m3/dance/logs/ballroom_test.log 2>&1
.venv/bin/python -I blender/dance_post.py ballroom
echo ALL DONE
