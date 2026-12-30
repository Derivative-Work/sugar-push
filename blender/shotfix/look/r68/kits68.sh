#!/bin/bash
# kits68.sh: her clothes and hair (and lead3's suit) for the final chorus, one set for every partner: her hands lie a little differently in each one's; two lanes. A build that fails doesn't end: Blender hangs on its way out, on a sound call the sandbox refuses; hence the short limit.
# One build at a time: they all work in scratch/codex/look55/work and would write over each other's files
cd /home/antiai-aiclub/Projects/sugar-push; export P=$PWD
k() { set -- $1; n=$1 s=$2 f0=$3 f1=$4 v=$5; o=renders/m5/look68/kit_$n; [ -s scratch/codex/look55/$n/couple_codex.blend ] && { echo "KIT have $n"; return; }; mkdir -p renders/m5/look68
  if [ ! -s scratch/codex/look55/$n/couple.blend ]; then
  CUDA_VISIBLE_DEVICES= blender -b --factory-startup -t 11 --python-exit-code 1 --python scratch/m5_review/r68/export68.py -- --long $f0-$f1 --who follow3,lead3 --pre 45 --what shot --shot $s ${v:+--variant $v} --out $o > $o.log 2>&1 || { echo "KIT FAIL export $n"; grep "Error\|line " $o.log | tail -n 4 | cut -c1-200; return; }
  grep "EXPORT vert" $o.log; mkdir -p scratch/codex/look55/$n; cp $o/*_couple.blend scratch/codex/look55/$n/couple.blend; fi; read a b < <(grep "EXPORT saved" $o.log | awk '{print $3,$4}')
  (cd scratch/codex/look55; exec 9> work/kits.lock; flock 9; timeout -k 5 200 codex sandbox -c 'default_permissions="sugar"' -c 'permissions.sugar.extends=":workspace"' -c "permissions.sugar.filesystem=$(cat ../fs_rules.toml)" -- env PULSE_SERVER=unix:/nonexistent SDL_AUDIODRIVER=dummy SOURCE=$n/couple.blend BLEND=$PWD/$n/couple_codex.blend START=$a END=$b THREADS=20 bash out/make/run.sh build > $n/build.log 2>&1 9>&-); [ -s scratch/codex/look55/$n/couple_codex.blend ] && echo "KIT OK $n $a-$b $(date +%T)" || { echo "KIT FAIL build $n"; tail -n 3 scratch/codex/look55/$n/build.log | cut -c1-200; }; }; export -f k
printf '%s\n' "${@}" | xargs -d '\n' -P 2 -I{} bash -c 'k "{}"'; echo "KITS done $(date +%T)"
