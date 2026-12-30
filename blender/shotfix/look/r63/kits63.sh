#!/bin/bash
# kits63.sh: her clothes and hair and her partner's suit for the melt (4467-4971), the partner one of the clones (export63.py names him as the clothes' build knows him)
cd /home/antiai-aiclub/Projects/sugar-push; P=$PWD
for w in "s8 S8.3 4467 4971"; do set -- $w; o=renders/m5/look63/kit_$1; [ -e scratch/codex/look55/$1 ] && { echo "KIT have $1"; continue; }
  CUDA_VISIBLE_DEVICES= blender -b --factory-startup -t 12 --python-exit-code 1 --python scratch/m5_review/r63/export63.py -- --long $3-$4 --who follow3,lead3 --pre 45 --what shot --shot $2 --out $o > $o.log 2>&1 || { echo "KIT FAIL export $1"; tail -5 $o.log; continue; }
  grep "EXPORT named\|EXPORT vert\|EXPORT saved" $o.log; mkdir -p scratch/codex/look55/$1; cp $o/*_couple.blend scratch/codex/look55/$1/couple.blend; read a b < <(grep "EXPORT saved" $o.log | awk '{print $3,$4}')
  (cd scratch/codex/look55; timeout -k 15 1500 codex sandbox -c 'default_permissions="sugar"' -c 'permissions.sugar.extends=":workspace"' -c "permissions.sugar.filesystem=$(cat ../fs_rules.toml)" -- env SOURCE=$1/couple.blend BLEND=$PWD/$1/couple_codex.blend START=$a END=$b THREADS=20 bash out/make/run.sh build > $1/build.log 2>&1); ls -la scratch/codex/look55/$1/couple_codex.blend && echo "KIT OK $1 $a-$b $(date +%T)" || { echo "KIT FAIL build $1"; tail -12 scratch/codex/look55/$1/build.log; }
done
