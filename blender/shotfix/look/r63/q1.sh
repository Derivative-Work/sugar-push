#!/bin/bash
# q1.sh: the melt: the guides of all five shots, the plain render of the two with a moved frame, the rings; two lanes (two Blenders at most)
cd /home/antiai-aiclub/Projects/sugar-push; export O=renders/m5/look L=renders/m5/look63; mkdir -p $L/anim $L/rings $O/render
B() { blender -b --factory-startup -t 11 --python-exit-code 1 "$@"; }; export -f B
j() { set -- $1; k=$1 s=$2 fr=$3; W="--wear codex:scratch/codex/look55/s8/couple_codex.blend"; case $k in
  anim) B --python blender/m5_shot.py -- --what shot --shot $s --out $L/anim > $L/anim/$s.log 2>&1; r=$?;;
  look) B --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r56/look56_clear.json $W --coils clone_lead1 --traced 64 --what shot --shot $s --frames $fr --out $O/render/$s > $O/render/$s.log 2>&1; r=$?;;
  ring) B --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r58/look58_ring.json $W --rings config/m5_rings.json --ringpass 1 --traced 64 --what shot --shot $s --frames $fr --out $L/rings/$s > $L/rings/$s.log 2>&1; r=$?;; esac
  [ $r = 0 ] && echo "J OK $k $s $(date +%T)" || echo "J FAIL $k $s"; }; export -f j
J=("look S8.3 4689-4768" "look S8.4 4850-4971" "anim S8.3" "anim S8.4" "look S8.1 4467-4567" "look S8.2 4568-4688" "look S8.3a 4769-4849" "ring S8.3 4689-4768" "ring S8.4 4850-4971")
export Q=$L/taken; mkdir -p $Q
lane() { for x in "${J[@]}"; do mkdir "$Q/${x// /_}" 2>/dev/null || continue; j "$x"; done; }
lane & sleep 4; lane & wait; echo "Q1 done $(date +%T)"
