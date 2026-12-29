#!/bin/bash
# look.sh render|stills|take <cut> ... : the GPU steps of scripts/m5/look.py for one or more cuts, one after another, power logged as m5_look_<step>_<cuts>[_$TAG]. Stops when another project works (guard.sh, look3_run.sh).
cd /home/antiai-aiclub/Projects/sugar-push; mkdir -p renders/m5/look/in assets/gen/m5/look; k=$1; shift; n=m5_look_${k}_$(echo "$*" | tr ' .' '_-')${TAG:+_$TAG}; q=(); O=renders/m5/look; export M5_LOOK=config/m5_look.json HEAVY=1
f() { .venv/bin/python -c "import json; s=json.load(open('config/m5_look.json'))['shots']['$1']; print($2)"; }
if [ $k = render ]; then
  for s in "$@"; do w=$(f $s "s.get('wear','')"); W="--wear codex:${w:-scratch/codex/look55/v1/couple_codex.blend}"; [ "$w" = none ] && W=""; L=$(f $s "s.get('scene','scratch/m5_review/r56/look56_clear.json')"); q+=("bash scratch/m5_review/r50/guard.sh 'blender -b --factory-startup -t 12 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 $L $W --traced ${SAMPLES:-96} --what shot --shot $s --frames ${FRAMES:-$(f $s "'%d-%d'%tuple(s['cut'])")} --out $O/render/$s 2>&1 | grep --line-buffered \"LOOK51\\|rror\\|File\"'"); done
else
  a=(); for s in "$@"; do
    if [ $k = stills ]; then for w in ${WINDOWS:-$(f $s "' '.join('%d-%d'%(x,x+16) for x in s['windows'])")}; do a+=("\"run $s --span $w --arms ${ARM:-st} --seed ${SEED:-139}\"" "\"join $s --span $w --arms ${ARM:-st} --seed ${SEED:-139} --more\""); done
    else w=$(f $s "'%d-%d'%tuple(s['frames'])"); a+=("\"run $s --span $w --arms d --seed ${SEED:-139}\"" "\"join $s --span $w --arms d --seed ${SEED:-139}\""); fi; done
  q=("LOOK3=scripts/m5/look5.py bash scratch/m5_review/r50/look3_run.sh ${a[*]}")
fi
scripts/power_run.sh $n "${q[@]}" 2>&1 | grep --line-buffered "LOOK51\|LOOK3\|m5l5\|JOIN\|GUARD\|rror\|Power, whole"
