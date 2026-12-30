#!/bin/bash
# mv68.sh <cut> <a-b>: as r56/mv57.sh, for cuts without head places (only the whole view's movement and the floor)
cd /home/antiai-aiclub/Projects/sugar-push; s=$1; O=renders/m5/look; [ -e $O/m/$s ] && mv $O/m/$s $O/old/m_${s}_$(date +%s); mkdir -p $O/m/$s
.venv/bin/python - $s $2 <<'P'
import cv2,sys,json
from pathlib import Path
s=sys.argv[1]; a,b=map(int,sys.argv[2].split('-')); O=Path('renders/m5/look'); cv2.setNumThreads(2)
for p in (O/f'final/{s}').glob('*.png'): cv2.imwrite(str(O/f'm/{s}/{p.name}'),cv2.resize(cv2.imread(str(p)),(1280,720),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_PNG_COMPRESSION,1])
q={str(f):[300,150,360,210] for f in range(a,b+1)}; json.dump({'lead3':q,'follow3':q},open(O/f'pts/{s}_heads.json','w'))
P
m=$(HEADS=$O/pts/${s}_heads.json .venv/bin/python scratch/m5_review/r53/motion53.py $O/dark/$s $2 $O/m/$s 2>/dev/null | grep -o "kept [0-9.]* off [0-9.]*\|extra where still [0-9.]*%"  | tr '\n' ' '); f=$(.venv/bin/python scratch/m5_review/r56/ffloor.py $s $2 installed=$O/light/$s look=$O/final/$s 2>/dev/null | cut -d'|' -f2-); echo "$s $m |$f"
