#!/bin/bash
# look_at.sh: the melt again, a sheet of the cut and six frames close
cd /home/antiai-aiclub/Projects/sugar-push; bash scratch/m5_review/r65/again.sh; .venv/bin/python scratch/m5_review/r65/sheet.py melt.png 4694,4698,4702,4705,4708,4711,4714,4717,4720,4725,4730,4734,4738,4742,4745,4748,4751,4754,4760,4768 &
.venv/bin/python - ${1:-4705 4710 4716 4741 4746 4751} <<'P'
import cv2,numpy as np,sys
T='/tmp/claude-1000/s/302920549350/scratchpad/'; F=[int(x) for x in sys.argv[1:]]
r=[np.clip((cv2.imread(f"renders/m5/look/final/S8.3/{f}.png")[70:570,(360 if f<4730 else 440):(1000 if f<4730 else 1080)]/255.)**.7*255,0,255).astype(np.uint8) for f in F]
cv2.imwrite(T+'close.png',np.vstack([np.hstack(r[:3]),np.hstack(r[3:])]))
P
wait
