#!/bin/bash
# q1.sh (human interventions 148): chorus 2: the plain render of the two shots whose frame moved up, the guides of all, the rings, the skins of S6.4. Two lanes; the second starts when renders/m5/look61/lane2 is there (two Blenders at most, with the agent's tests)
cd /home/antiai-aiclub/Projects/sugar-push; export O=renders/m5/look L=renders/m5/look61; mkdir -p $L/anim $L/rings $L/skin $O/render
B() { blender -b --factory-startup -t 11 --python-exit-code 1 "$@"; }; export -f B
j() { set -- $1; k=$1 s=$2; W="--wear codex:scratch/codex/look55/$3/couple_codex.blend"; [ $3 = - ] && W=""; read a b < <(.venv/bin/python -c "import json; print(*json.load(open('config/m5_look.json'))['shots']['$s']['cut'])")
  case $k in
  anim) B --python blender/m5_shot.py -- --what shot --shot $s --out $L/anim > $L/anim/$s.log 2>&1; r=$?;;
  look) B --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r56/look56_clear.json $W --traced 64 --what shot --shot $s --frames $a-$b --out $O/render/$s > $O/render/$s.log 2>&1; r=$?;;
  ring) B --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r58/look58_ring.json $W --rings config/m5_rings.json --ringpass 1 --traced 64 --what shot --shot $s --frames $a-$b --out $L/rings/$s > $L/rings/$s.log 2>&1; r=$?;;
  skin) B --python scratch/m5_review/r50/look51.py -- --look51 scratch/m5_review/r61/look61_skin.json $W --traced 24 --what shot --shot $s --frames $a-$b --out $L/skin/$s > $L/skin/$s.log 2>&1; r=$?;; esac
  [ $r = 0 ] && echo "J OK $k $s $(date +%T)" || echo "J FAIL $k $s"; }; export -f j
J=("look S6.2 r2" "look S6.3 k2" "anim S6.3 -" "anim S6.8 -" "look S6.8 k2" "look S6.8a k2" "look S6.9 k2" "look S6.4 k2" "look S6.2a r2" "look S6.5 k2" "look S6.1 r2" "look S6.2b r2" "look S6.6 k2" "look S6.7 -" "skin S6.4 k2" "ring S6.4 k2" "ring S6.2 r2" "ring S6.3 k2" "ring S6.8 k2" "ring S6.8a k2" "ring S6.9 k2")
export Q=$L/taken; mkdir -p $Q
lane() { for x in "${J[@]}"; do mkdir "$Q/${x// /_}" 2>/dev/null || continue; j "$x"; done; }
lane & (until [ -e $L/lane2 ]; do sleep 3; done; lane) & wait; echo "Q1 done $(date +%T)"
