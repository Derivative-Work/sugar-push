#!/bin/bash
# kits61.sh: the follow s and lead 1 s clothes and hair for rotation 2 and chorus 2
cd /home/antiai-aiclub/Projects/sugar-push; P=$PWD
for w in "r2 S6.2 2999 3359" "k2 S6.3 3360 4002"; do set -- $w; o=renders/m5/look61/kit_$1; [ -e scratch/codex/look55/$1 ] && { echo "KIT have $1"; continue; }
  CUDA_VISIBLE_DEVICES= blender -b --factory-startup -t 12 --python-exit-code 1 --python scratch/m5_review/r50/export55.py -- --long $3-$4 --who follow3,lead3 --pre 45 --what shot --shot $2 --out $o > $o.log 2>&1 || { echo "KIT FAIL export $1"; continue; }
  grep "EXPORT vert\|EXPORT saved" $o.log; mkdir -p scratch/codex/look55/$1; cp $o/*_couple.blend scratch/codex/look55/$1/couple.blend; read a b < <(grep "EXPORT saved" $o.log | awk '{print $3,$4}')
  (cd scratch/codex/look55; timeout -k 15 1500 codex sandbox -c 'default_permissions="sugar"' -c 'permissions.sugar.extends=":workspace"' -c "permissions.sugar.filesystem=$(cat ../fs_rules.toml)" -- env SOURCE=$1/couple.blend BLEND=$PWD/$1/couple_codex.blend START=$a END=$b THREADS=20 bash out/make/run.sh build > $1/build.log 2>&1); ls -la scratch/codex/look55/$1/couple_codex.blend && echo "KIT OK $1 $a-$b $(date +%T)" || echo "KIT FAIL build $1"
done
