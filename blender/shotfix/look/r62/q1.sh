#!/bin/bash
# q1.sh: verse 3: the plain render of the three shots with a moved camera, the guides of all, the rings; two lanes (two Blenders at most)
cd /home/antiai-aiclub/Projects/sugar-push; export O=renders/m5/look L=renders/m5/look62; mkdir -p $L/anim $L/rings $L/traced $L/plain $O/render
B() { blender -b --factory-startup -t 11 --python-exit-code 1 "$@"; }; export -f B
j() { set -- $1; k=$1 s=$2 fr=$3; W="--wear codex:scratch/codex/look55/v3/couple_codex.blend"; case $k in
  anim) B --python blender/m5_shot.py -- --what shot --shot $s --out $L/anim > $L/anim/$s.log 2>&1; r=$?;;
  look) B --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r56/look56_clear.json $W --coils lead1 --traced 64 --what shot --shot $s --frames $fr --out $O/render/$s > $O/render/$s.log 2>&1; r=$?;;
  bare) B --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r56/look56_clear.json --traced 64 --what shot --shot $s --frames $fr --out $O/render/$s > $O/render/$s.log 2>&1; r=$?;;
  ring) B --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r58/look58_ring.json $W --rings config/m5_rings.json --ringpass 1 --traced 64 --what shot --shot $s --frames $fr --out $L/rings/$s > $L/rings/$s.log 2>&1; r=$?;;
  phone) bash scratch/m5_review/r62/ph.sh $fr $L/$s/S7.5a $(if [ $s = traced ]; then echo "--look51 scratch/m5_review/r56/look56_clear.json $W --traced 64"; else echo "--look51 scratch/m5_review/r60/look60_plain.json"; fi) | grep -q "^P OK"; r=$?;; esac
  [ $r = 0 ] && echo "J OK $k $s $(date +%T)" || echo "J FAIL $k $s"; }; export -f j
J=("look S7.3 4144-4224" "look S7.2 4084-4143" "anim S7.3" "look S7.1 4003-4083" "anim S7.1" "look S7.6 4406-4466" "phone traced 4306-4345" "look S7.5 4346-4405" "bare S7.4 4225-4305" "anim S7.4" "phone plain 4306-4345" "ring S7.2 4084-4143" "ring S7.3 4144-4224" "ring S7.5 4346-4405")
export Q=$L/taken; mkdir -p $Q
lane() { for x in "${J[@]}"; do mkdir "$Q/${x// /_}" 2>/dev/null || continue; j "$x"; done; }
lane & sleep 4; lane & wait; echo "Q1 done $(date +%T)"
