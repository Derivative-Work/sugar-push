#!/bin/bash
# Round 27, phase D on the arm-model solve: the count-keyed hand, the full measure (hand-only ok11, 6 parts), its cut-wrist reading, the
# arm-skin read on every pose, the sleeves, D27's export, the his-turn file, the bake check, the timeline beside QH8c3 and the key sheets.
#   bash scratch/m3_dance/grip2/m23/final27.sh <m23/spline27_x.json>
set -e
cd /home/antiai-aiclub/Projects/sugar-push
ROWS=$1; [ -f "$ROWS" ] || { echo "no rows $ROWS"; exit 1; }
M23=scratch/m3_dance/grip2/m23; M20=scratch/m3_dance/grip2/m20; L=$M23/logs; PY=.venv/bin/python
for d in $M20/palm_hs27 $M20/swivel_mhs27; do [ ! -e $d ] || { echo "$d exists: archive it first"; exit 1; }; done
[ "$(ps aux | grep -c '[m]2_lectern')" = "0" ] && NW=8 || NW=3          # (8 workers while m2_lectern is not rendering: the coordinator, round 27)
ulimit -v 12000000
export NUMBA_NUM_THREADS=4
$PY $M23/keys27.py rows=$ROWS out=palm_hs27 2>&1 | grep -v Warn | tail -1
CH=$M20/palm_hs27/lead2__follow3__main__holdon.json
pids=""
for i in $(seq 0 $((NW-1))); do
  $PY $M20/swivelfix20.py $CH lead2__follow3 reachrows=$M23/reach_QH8a6_hold25.json "tucks=lead2/follow3 at 60" turnkey=holddeg hold=999 part=$i/$NW out=swivel_mhs27 > $L/sf27b_p$i.log 2>&1 &
  pids="$pids $!"
done
wait $pids          # (the measure's parts alone)
$PY $M23/arm27.py read rows=$ROWS frames=1232:1275 out=arm27read_D27_a.json > $L/arm27read_D27_a.log 2>&1 &
$PY $M23/arm27.py read rows=$ROWS frames=1276:1320 out=arm27read_D27_b.json > $L/arm27read_D27_b.log 2>&1 &
$PY $M20/swivelfix20.py $CH lead2__follow3 reachrows=$M23/reach_QH8a6_hold25.json "tucks=lead2/follow3 at 60" turnkey=holddeg hold=999 mergeparts=$NW out=swivel_mhs27 > $L/sf27b_merge.log 2>&1
tail -n 1 $L/sf27b_merge.log | cut -c1-600
$PY $M23/cut27.py $M20/swivel_mhs27/lead2__follow3__main__holdon.json out=cut27_D27.json > $L/cut27_D27.log 2>&1; tail -n 1 $L/cut27_D27.log
wait
$PY $M23/sleeve27.py rows=$ROWS out=sleeve27_D27.json 2>&1 | grep -v Warn | tail -1
$PY $M23/export27.py rows=$ROWS chain=$CH tag=D27 2>&1 | grep -v Warn | tail -3 | cut -c1-1500
$PY $M23/mid27.py chain=$CH elbows=$M20/arm_paths/elbowout21_lead2__follow3_60_D27_turn.json out=mid27_D27.json > $L/mid27_D27.log 2>&1; grep -v Warn $L/mid27_D27.log | tail -3 | cut -c1-900
$PY $M20/export21b.py scratch/m3_dance/r42/out/reach_QH8a6.json "D27=$M20/arm_paths/elbowout21_lead2__follow3_60_D27_turn.json|-|scratch/m3_dance/r42/out/reach_QH8a6.json" 2>&1 | tail -2
$PY $M23/exitexport23.py QH8a6 60 path=$M23/histurn27_D27_60_path.json tag=_D27 2>&1 | tail -1
$PY $M23/check27.py tag=D27 runs=D27:$M23/kp27_D27_QH8a6.npz,QH8c3:scratch/m3_dance/r42/rx/QH8c3r/joints.npz 2>&1 | tail -1 | cut -c1-300
$PY $M23/note27.py tag=D27 2>&1 | tail -25
$PY $M23/armlead27.py tag=D27 runs=D27:$M23/kp27_D27_QH8a6.npz,QH8c3:scratch/m3_dance/r42/rx/QH8c3r/joints.npz png=renders/m5/grip2/round27/armlead27_D27_QH8c3.png 2>&1 | tail -1
TT=$($PY -c "import json; r=json.load(open('$ROWS'))['rows']; print(round(r[-1]['hand_turn_about_his_fingers_cum_deg']))")
for part in "a 2.75:4.75" "b 5.0:7.0"; do set -- $part
  ( ulimit -v 6000000; $PY $M20/palm20.py lead2__follow3 sheet chain=$CH jpg=d27_keys_$1_lead2__follow3_60.jpg dir=round27 counts=$2:0.25 rows=0,1,2 "title=Round_27:_D27,_her_hand_on_his_as_the_continuous_solve_gives_it,_counts_${2/:/-}_(QH8a6_at_60,_his_hand_as_played)" "subtitle=Keyed_by_count_(20_frames_a_count),_one_key_a_frame._Her_hand_turns_on_his_about_his_fingers'_line,_clockwise_from_above,_${TT}_degrees_in_all_over_2.75-7.0,_her_elbow_on_her_right_throughout._Contact_by_hand_plus_forearm_skin_both_ways._Her_fingers_lightly_bent_(8,5,3)." 2>&1 | tail -1 )
done
echo FINAL27_DONE
