#!/bin/bash
# look_render.sh <run name> <cut> ...: the look's guide renders of several cuts, two at a time (one alone leaves the card waiting), power logged as m5_look_render_<run name>. Settings per cut from config/m5_look.json.
cd /home/antiai-aiclub/Projects/sugar-push; n=$1; shift; export O=renders/m5/look SAMPLES=${SAMPLES:-64}; mkdir -p $O/render
r() { s=$1; eval "$(.venv/bin/python -c "import json; s=json.load(open('config/m5_look.json'))['shots']['$s']; w=s.get('wear','scratch/codex/look55/v1/couple_codex.blend'); print('F=%d-%d W=\"%s\" L=%s A=\"%s\"'%(s['cut'][0],s['cut'][1],'' if w=='none' else '--wear codex:'+w,s.get('scene','scratch/m5_review/r56/look56_clear.json'),s.get('args','')))")"
  [ -e $O/render/$s ] && { echo "RENDER have $s"; return; }
  blender -b --factory-startup -t 10 --python-exit-code 1 --python scratch/m5_review/r50/look51.py -- --look51 $L $W $A --traced $SAMPLES --what shot --shot $s --frames $F --out $O/render/$s > $O/render/$s.log 2>&1 && echo "RENDER OK $s $(ls $O/render/$s/codex/$s | wc -l) $(date +%T)" || echo "RENDER FAIL $s $(date +%T)"; }
export -f r; echo '#!/bin/bash' > $O/render/$n.sh; { declare -f r; echo "export -f r; printf '%s\\n' $* | xargs -P 2 -I{} bash -c 'r {}'"; } >> $O/render/$n.sh; chmod +x $O/render/$n.sh
scripts/power_run.sh m5_look_render_$n "HEAVY=1 bash scratch/m5_review/r50/guard.sh 'scripts/m5/capped.sh 26 $O/render/$n.sh'" 2>&1 | grep --line-buffered "RENDER\|GUARD\|Power, whole"
