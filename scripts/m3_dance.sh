#!/bin/bash
# M3 dance rig, second pass (the connection drives it; human interventions 9, decisions 12), rounds 3 to 24 (the
# leads signal first, readable by the count before, unhurried hands, under the arm with room, no snaps, no lunge, a
# right side pass under the arm, nothing through the bodies, the whip's offset hold and its triple stepped round
# the couple, the knees, hips and raised elbows planned over the span, no leg through the dancer's own, the tuck turn
# on 4 with its right foot of 5 under her, the hips' sway unhurried, a pivot foot lifting from where it turned, her feet
# uncrossed into the whip without a dip at 2, the whip's closed position open with each leaning back, the shoulders kept in
# their range, his hand on the edge of her shoulder blade with his forearm resting, her way out of the whip clear of her own
# legs, his hand over her head in the tuck turn, the whip entered as a "J" led through the connection and
# its hold smooth at 3, two whips' legs one couple at a time, her way out of the whip for every whip and his forearm off
# her arm, and every tuck turn back on round 15's later timing with its legs apart and its arms re-solved, timing giving
# way to geometry; human interventions 10 to 14, 17 to 19 and 33, decisions 16 to 33 and 68):
# every solve, render and post step, in order. Three spans: verse 1 (bars 5.1-14.3, the Follow and Lead 1), the first rotation (14.3-19.1)
# and chorus 1 (bars 19-24). The footwork is computed once, the whips in parallel (cached in cache/dance_plan/ by a hash of the code and config), and the spans and post steps run at once. renders/ is git-ignored and regenerable; the first pass's
# previews are kept in renders/m3/dance_v1_previews/ (copied before this ran) for the side-by-side, round 2's data and
# previews in renders/m3/dance_round2/, round 3's to 23's in renders/m3/dance_round3/ to dance_round23/ (round 23 is
# review/m3_dance_signals.png's "before").
set -e
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1   # one thread per process: the processes are the parallelism
JOBS=${DANCE_PLAN_JOBS:-20}
LOGS=renders/m3/dance/logs
mkdir -p "$LOGS" cache/dance_plan
t_start=$SECONDS
stamp() { echo "[m3_dance] $1: $((SECONDS - t_start)) s" | tee -a "$LOGS/pipeline.log"; }
# every background job must succeed
wait_all() { local rc=0 p; for p in "$@"; do wait "$p" || rc=1; done; [ "$rc" = 0 ]; }
: > "$LOGS/pipeline.log"
rm -rf renders/m3/dance/verse1 renders/m3/dance/rotation1 renders/m3/dance/chorus1 renders/m3/dance/previews

# the bodies' sizes, then the footwork once (Blender's own Python, so the numbers are the solve's)
DANCE_SIZES_TO="$PWD/cache/dance_plan/sizes.json" blender -b --factory-startup --python blender/dance.py -- --span verse1 \
    > "$LOGS/sizes.log" 2>&1
BLENDER_PY=$(blender -b --factory-startup --python-expr "import sys; print('BLENDER_PY=' + sys.executable)" | sed -n 's/^BLENDER_PY=//p')
DANCE_PLAN_JOBS=$JOBS "$BLENDER_PY" scripts/m3_dance_plan.py cache/dance_plan/sizes.json 2>&1 | tee "$LOGS/plan.log"
stamp "footwork"

# the three spans at once; each renders its previews and depth guide in several Blender processes (--render-jobs:
# 10 in all, two threads and about 1.8 GB of the GPU's memory each; 17 took the GPU to 30 of its 32 GB), since a
# render was mostly CPU work with the GPU waiting. When another job holds the GPU, DANCE_RENDER_MAX caps each span's
# render jobs and DANCE_SPANS_SERIAL=1 runs the spans one after another (round 24: a ComfyUI server held 29 GB of it)
RMAX=${DANCE_RENDER_MAX:-99}
rj() { echo $(( $1 < RMAX ? $1 : RMAX )); }
pids=()
run_span() {
    local n=$1; shift
    /usr/bin/time -f "$n %e s, %M KB" blender -b --factory-startup --python blender/dance.py -- --span "$n" "$@" \
        > "$LOGS/$n.log" 2>&1 &
    if [ "${DANCE_SPANS_SERIAL:-0}" = 1 ]; then wait $! || return 1; else pids+=($!); fi
}
run_span verse1 --what solve,preview,stills,guides --render-jobs "$(rj 5)" --cams side,overhead,wide,line \
    --stills 401,421,441,461,481,501,521,541,561,580,600,620,640,660,680,700,720,740,760,780,800,820,840,859,879,899,919,939,959,979,999,1019,1039,1059
run_span rotation1 --what solve,preview,stills,guides --render-jobs "$(rj 2)" --cams side,overhead,line,wide \
    --stills 1118,1158,1198,1218,1238,1258,1271,1277,1297,1317,1337,1357,1377,1397,1416
run_span chorus1 --what solve,preview,stills,guides --render-jobs "$(rj 3)" \
    --stills 1436,1456,1476,1496,1516,1536,1676,1696,1716,1736,1756,1776
wait_all "${pids[@]}"
stamp "spans"

# per-span post steps at once
pids=()
for sp in verse1 rotation1 chorus1; do
    ( .venv/bin/python -I blender/dance_post.py pose --span $sp && .venv/bin/python -I blender/dance_post.py rec --span $sp ) & pids+=($!)
done
wait_all "${pids[@]}"
# (two panel sets per span share the span's temporary frames, so one set per span at a time)
pids=()
.venv/bin/python -I blender/dance_post.py mp4 --span verse1 --panels side,overhead & pids+=($!)
.venv/bin/python -I blender/dance_post.py mp4 --span rotation1 --panels side,line & pids+=($!)
.venv/bin/python -I blender/dance_post.py mp4 --span chorus1 --panels side,overhead & pids+=($!)
wait_all "${pids[@]}"
pids=()
.venv/bin/python -I blender/dance_post.py mp4 --span verse1 --panels wide,line & pids+=($!)
.venv/bin/python -I blender/dance_post.py mp4 --span rotation1 --panels wide,overhead & pids+=($!)
.venv/bin/python -I blender/dance_post.py mp4 --span chorus1 --panels wide,line & pids+=($!)
wait_all "${pids[@]}"
stamp "videos"
pids=()
for step in versus sheet patterns conn timing signals; do
    .venv/bin/python -I blender/dance_post.py $step & pids+=($!)
done
wait_all "${pids[@]}"
stamp "sheets"
blender -b --factory-startup --python blender/dance_ballroom_test.py -- renders/m3/dance/ballroom_test \
    > "$LOGS/ballroom_test.log" 2>&1
.venv/bin/python -I blender/dance_post.py ballroom
# one continuous video of the round, all spans and four views, to send for review
.venv/bin/python scripts/m3_dance_review_video.py
stamp "done"
