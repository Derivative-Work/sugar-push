#!/bin/bash
# chain3.sh: S4.5a over the corrected far arms: what was made before to old/, guide, light and rings of both halves joined, prep, the first still again (seeds 138, 139)
cd /home/antiai-aiclub/Projects/sugar-push; O=renders/m5/look75; L=renders/m5/look; B=$O/old/S4.5a_take1
until [ -f log/render_logs/m5_look75_half_plain_power.json ]; do sleep 2; done
[ $(ls $O/half2/plain/codex/S4.5a | wc -l) = 60 ] && [ $(ls $O/half2/rings/lit/S4.5a | wc -l) -gt 0 ] || { echo "plain or rings missing"; exit 1; }
.venv/bin/python scratch/m5_review/r75/despeck2.py || exit 1
mkdir -p $B/{out,assets}; for d in raw layout light dark final; do mkdir -p $B/$d; mv $L/$d/S4.5a $B/$d/; done; mv $L/set/S4.5a_raw $L/set/S4.5a_room $B/; mv $L/steady/S4.5a_s139 $B/steady; mv $L/out/S4.5a_set $L/out/S4.5at_d_s139 $L/out/S4.5at_d_s139_hd $B/out/
mkdir -p $B/still1796; for f in $(seq 1796 1812); do mv $L/out/S4.5at_st_s138/$f.png $B/still1796/; done; mv assets/gen/m5/look/S4.5a_1796-1812_st_s138.mp4 $B/assets/; for x in assets/gen/m5/look/S4.5a_1796-1916_d*; do mv $x $B/assets/; done
mkdir -p $B/in; mv $L/in/S4.5a_1796-1812_* $L/in/S4.5a_1796-1916_* $B/in/; mv $L/render/S4.5a/codex/S4.5a $B/render; mv $O/light/S4.5a $B/installed
mkdir -p $L/render/S4.5a/codex/S4.5a $O/light/S4.5a; ln $O/guide_clean2/*.png $L/render/S4.5a/codex/S4.5a/; ln $O/plain_clean2/*.png $O/light/S4.5a/
mkdir -p $B/rings_first; for d in lit mask; do mkdir -p $B/rings_first/$d; for x in $O/rings/$d/S4.5a/*.png; do f=$(basename $x .png); [ $f -le 1855 ] && mv $x $B/rings_first/$d/; done; ln $O/half2/rings/$d/S4.5a/*.png $O/rings/$d/S4.5a/; done; ls $O/rings/lit/S4.5a | wc -l
.venv/bin/python scripts/m5/look_cuts.py > /dev/null && .venv/bin/python scripts/m5/look.py prep S4.5a || exit 1
echo "PREP OK $(date +%T)"
for s in 138 139; do SEED=$s TAG=h$s WINDOWS=1796-1812 scripts/m5/look.sh stills S4.5a; done; echo "STILLS DONE $(date +%T)"
