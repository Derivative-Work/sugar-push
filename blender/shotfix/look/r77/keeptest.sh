#!/bin/bash
# keeptest.sh <round> <shot[:variant]>=<frame> ... : one frame of each shot twice, from the whole project (full) and from the kept files alone (trim: keep.py's farm mounted over the project's own path, what is written there thrown away,
# .git with it), side by side; compare.py then compares the pictures. Two Blenders at once, in a memory cage (run through scripts/power_run.sh and capped.sh).
cd /home/antiai-aiclub/Projects/sugar-push; export P=$PWD X=$PWD/scratch/m5_review/r77 N=$1; shift; mkdir -p $X/out/$N $X/farm/.git
one() { m=${1%%/*}; q=${1#*/}; s=${q%%=*}; f=${q##*=}; v=; case $s in *:*) v="--variant ${s#*:}"; s=${s%%:*};; esac; k=$s${v:+_k${v##* }}; l=$X/out/$N/$k.$m.log; o=$X/out/$N/$m/$k; [ -n "$(find $o -name "*.png" 2>/dev/null | head -n 1)" ] && { echo "KEEPTEST have $m $k"; return; }; mkdir -p $o; t=$SECONDS
  A="-b --factory-startup -t 8 --python-exit-code 1 --python ${PY:-blender/m5_shot.py} -- $PRE --what shot --shot $s $v --frames $f-$f"; B=/snap/blender/current/blender
  if [ $m = full ]; then $B $A --out scratch/m5_review/r77/out/$N/full/$k > $l 2>&1; else bwrap --dev-bind / / --overlay-src $X/farm --tmp-overlay $P --ro-bind $P/.git $P/.git --bind $o $P/renders/keeptest --chdir $P $B $A --out renders/keeptest > $l 2>&1; fi
  r=$?; echo "KEEPTEST $m $k $f rc $r $((SECONDS - t))s"; [ $r = 0 ] || grep -E "Error|No such file|missing" $l | tail -n 2; }
export -f one; for q in "$@"; do printf 'full/%s\ntrim/%s\n' $q $q; done | xargs -P ${L:-2} -I{} bash -c 'one {}'
