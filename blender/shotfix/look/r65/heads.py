"""heads.py: S8.3's guide with another man's head (production log 253): the box round his head (look51.py --man ... --border) laid into the guide as it is -> renders/m5/look/render/S8.3m2|m3/codex/...; and the installed picture, which gives the light, brightened or
darkened by as much as the new head differs from the old one -> renders/m5/look65/anim/S8.3m2|m3 (else the light step would hold white hair down to the black hair's brightness)"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2
import numpy as np
R = Path("/home/antiai-aiclub/Projects/sugar-push"); O = R / "renders/m5/look/render"; X0, Y0, X1, Y1 = 273, 33, 657, 332
def one(j):
    m, k, f = j; cv2.setNumThreads(1); n = f"{f:04d}.png"
    a, b = (cv2.imread(str(O / p / n))[:, :, :3] for p in ("S8.3/codex/S8.3", (f"S8.3_{k}" if k == "bald" or f < 4697 else f"S8.3_silver_{4697 if f < 4733 else 4733}") + "/codex/S8.3")); c = a.copy(); c[Y0:Y1, X0:X1] = b[Y0:Y1, X0:X1]
    d = np.abs(c.astype(int) - a).max(2); e = max(d[Y0:Y0 + 3, X0:X1].mean(), d[Y0:Y1, X1 - 3:X1].mean(), d[Y0:Y1, X0:X0 + 3].mean())
    cv2.imwrite(str(O / f"S8.3{m}/codex/S8.3{m}" / n), c)
    l = lambda x: (x.astype(np.float32) / 255) ** 2.2; g = lambda x: cv2.GaussianBlur(x, (0, 0), 7) + 2e-4
    I = cv2.imread(str(R / "renders/m5/look63/anim/S8.3/frames" / n))[:, :, :3]; o = (I.shape[1], I.shape[0]); q = cv2.resize(g(l(c)) / g(l(a)), o, interpolation=cv2.INTER_LINEAR)
    cv2.imwrite(str(R / f"renders/m5/look65/anim/S8.3{m}" / n), np.clip(255 * np.clip(l(I) * q, 0, 1) ** (1 / 2.2) + .5, 0, 255).astype(np.uint8)); return e, float(q.max())
for m, k in [j for j in (("m2", "silver"), ("m3", "bald")) if j[0] in sys.argv[1:]]:
    for d in (O / f"S8.3{m}/codex/S8.3{m}", R / f"renders/m5/look65/anim/S8.3{m}"): d.mkdir(parents=True, exist_ok=False)
    with ProcessPoolExecutor(10) as ex: r = list(ex.map(one, [(m, k, f) for f in range(4689, 4769)]))
    print("HEADS", m, k, len(r), "frames; at the box's edge the two renders differ by at most", round(max(x[0] for x in r), 2), "levels; most light added", round(max(x[1] for x in r), 1))
