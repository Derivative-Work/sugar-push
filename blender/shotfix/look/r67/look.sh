#!/bin/bash
# look.sh <out.png> <shot:frame> ...: the bridge's frames, three in a row
cd /home/antiai-aiclub/Projects/sugar-push; T=/tmp/claude-1000/s/302920549350/scratchpad; o=$1; shift; a=(); for x in "$@"; do a+=("BridgeLook-S10-$x"); done
node scratch/m5_review/r67/stills.mjs $T/br "${a[@]}" 2>&1 | tail -n 5
.venv/bin/python - $o "$@" <<'P'
import cv2,numpy as np,sys
T='/tmp/claude-1000/s/302920549350/scratchpad'; r=[cv2.resize(cv2.imread(f"{T}/br/BridgeLook-S10-{x.replace(':','_')}.png"),(840,472),interpolation=cv2.INTER_AREA) for x in sys.argv[2:]]
while len(r)%3: r.append(r[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(r[i:i+3]) for i in range(0,len(r),3)]))
P
