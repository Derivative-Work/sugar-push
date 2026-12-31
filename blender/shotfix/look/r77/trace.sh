#!/bin/bash
# trace.sh <round> <shot[:variant]>=<frame> ... : keeptest.sh's full render under strace: every file of the project it opens, and (missing.txt) those keep.py would let go. Two at once; through power_run.sh and capped.sh.
cd /home/antiai-aiclub/Projects/sugar-push; export P=$PWD X=$PWD/scratch/m5_review/r77 N=$1; shift; mkdir -p $X/out/$N
one() { q=$1; s=${q%%=*}; f=${q##*=}; v=; case $s in *:*) v="--variant ${s#*:}"; s=${s%%:*};; esac; k=$s${v:+_k${v##* }}; l=$X/out/$N/$k.full.log; o=$X/out/$N/full/$k; [ -e $o ] && { echo "TRACE have $k"; return; }; mkdir -p $o; t=$SECONDS
  strace -f -qq --signal=none -e trace=open,openat -e status=successful -s 400 -o $X/out/$N/$k.st /snap/blender/current/blender -b --factory-startup -t 8 --python-exit-code 1 --python ${PY:-blender/m5_shot.py} -- $PRE --what shot --shot $s $v --frames $f-$f --out scratch/m5_review/r77/out/$N/full/$k > $l 2>&1; r=$?
  grep -oE "\"$P/[^\"]+\", O_RDONLY[^)]*" $X/out/$N/$k.st | grep -v O_DIRECTORY | sed -E "s|^\"$P/||; s|\", O_.*||" | python3 -I -c "import sys,os; [print(os.path.normpath(l.strip())) for l in sys.stdin]" | sort -u > $X/out/$N/$k.opened
  grep -vxFf $X/keep.txt $X/out/$N/$k.opened | grep -vE "__pycache__|scratch/m5_review/r77/|\.git/" > $X/out/$N/$k.missing; echo "TRACE $k rc $r $((SECONDS - t))s opened $(wc -l < $X/out/$N/$k.opened), not kept $(wc -l < $X/out/$N/$k.missing)"; }
export -f one; printf '%s\n' "$@" | xargs -P ${L:-2} -I{} bash -c 'one {}'
sort -u $X/out/$N/*.missing > $X/out/$N/missing.txt; echo "TRACE DONE $(wc -l < $X/out/$N/missing.txt) missing in all"
