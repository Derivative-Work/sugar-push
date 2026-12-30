"""masks98.py: the outlines of the two hands in S9.8, drawn by eye on the traced picture (1280 x 720): everybody stands still in it, one outline holds for the shot"""
import cv2, numpy as np, os
from pathlib import Path
R = Path("/home/antiai-aiclub/Projects/sugar-push"); L = R / "renders/m5/look64"
P = {"his": [(488,158),(520,135),(545,115),(560,95),(572,76),(585,60),(598,47),(613,55),(611,75),(601,95),(599,115),(625,128),(648,136),(634,158),(655,178),(680,188),(693,200),(691,216),(674,245),(665,262),(663,279),(640,292),(610,288),(560,276),(500,271),(456,259),(465,225),(478,185)],
     "hers": [(632,158),(645,130),(660,110),(685,95),(720,97),(760,112),(778,122),(775,140),(760,155),(753,180),(751,209),(720,205),(690,198),(660,180)]}
a = cv2.imread(str(L / "traced/S9.8/codex/S9.8/5538.png"))[:, :, :3]; v = np.clip(a * 1.4, 0, 255).astype(np.uint8)
for k, q in P.items():
    m = np.zeros(a.shape[:2], np.uint8); q = np.array([(x, y + 200) for x, y in q], np.int32); cv2.fillPoly(m, [q], 255); m = cv2.GaussianBlur(m, (0, 0), 1); d = L / f"skin2/S9.8/{k}"; d.mkdir(parents=True); cv2.imwrite(str(d / "5538.png"), np.dstack([m] * 3)); cv2.polylines(v, [q], True, (0, 255, 255) if k == "his" else (255, 0, 255), 1)
    for f in range(5539, 5615): os.symlink(d / "5538.png", d / f"{f:04d}.png")
cv2.imwrite("/tmp/claude-1000/s/302920549350/scratchpad/st/mk.jpg", cv2.resize(v[220:520, 420:820], None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC))
