"""carry.py <rp dir> <still.png> <key frame> <out dir> [frames a-b] (human interventions 114, the third route): one accepted still carried through S12.2a by
the render's own surface points (pass46.py). For every pixel of the two dancers: the same point of the undeformed surface is looked up in the key frame, and
the still's change over the render there (a ratio in linear light) is applied to this frame's render. So the shape, the motion and the light stay the render's, and
only the skin and cloth come from the still. Points the key frame doesn't show take the ratio of the nearest shown skin, smoothed; everything else stays the render."""
import os, sys
os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import cv2, numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
R = Path(__file__).resolve().parents[3]; rp, still, kf, out = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), Path(sys.argv[4]); out.mkdir(parents=True, exist_ok=True)
SRC = R / "renders/m5/hands43/S12.2a/frames_1280x704"; E = .004; REACH = .004; FAR = .06
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); dis = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055)
rd = lambda p: lin(cv2.cvtColor(cv2.imread(str(p)), cv2.COLOR_BGR2RGB).astype(np.float32) / 255)


IDS = [v["id"] for v in __import__("json").load(open(rp / "ids.json")).values()]


def pts(f):
    a, k = (cv2.imread(str(rp.parent / d / f"{f:04d}.exr"), cv2.IMREAD_UNCHANGED)[:, :, ::-1].astype(np.float32) for d in ("rp", "id")); k = np.round(k[:, :, 0] * 64).astype(int)
    k = np.where(np.isin(k, IDS), k, 0) + 0; a = a + k[:, :, None] * np.array([10, 0, 0], np.float32); return a, k > 0                 # (objects 10 m apart)


Pk, Ok = pts(kf); Rk, Sk = rd(SRC / f"{kf:04d}.png"), rd(still)
q = np.clip((Sk + E) / (Rk + E), 1 / 8, 8).astype(np.float32); lq = np.log(q)
HANDS = [v["id"] for n, v in __import__("json").load(open(rp / "ids.json")).items() if n.startswith("hands43_")]; PAIR = [v['id'] for n, v in __import__('json').load(open(rp / 'ids.json')).items() if n.startswith('hands43_') and n.count('_') == 2]; SHIRT = [v['id'] for n, v in __import__('json').load(open(rp / 'ids.json')).items() if 'suit' in n]; kid = np.where(Ok, np.round((Pk[:, :, 0] - 1) / 10).astype(int), 0)
In = np.zeros_like(Ok)                                                           # (the still draws outlines a few pixels off: no lookups from an object's rim)
for hand, px in ((True, 5), (False, 15)):
    reg = (Ok & (np.isin(kid, HANDS) == hand)); In |= cv2.erode(reg.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (px, px))) > 0
yy, xx = np.nonzero(In); T = cKDTree(Pk[In]); print("KEY", kf, len(yy), "points", flush=True)
w = In.astype(np.float32); soft = np.stack([cv2.GaussianBlur(lq[:, :, c] * w, (0, 0), 9) for c in range(3)], 2) / np.maximum(cv2.GaussianBlur(w, (0, 0), 9), 1e-3)[:, :, None]
fs = range(*(lambda a, b: (int(a), int(b) + 1))(*sys.argv[5].split("-"))) if len(sys.argv) > 5 else sorted(int(p.stem) for p in rp.glob("[0-9]*.exr"))
for f in fs:
    P, O = pts(f); I = rd(SRC / f"{f:04d}.png"); d, i = T.query(P[O], k=4, distance_upper_bound=FAR, workers=4)
    ok = np.isfinite(d); ii = np.where(ok, i, 0); wt = np.where(ok, 1 / (d + 2e-4) ** 2, 0); s = wt.sum(1, keepdims=True); wt = wt / np.maximum(s, 1e-9)
    fine = (lq[yy[ii], xx[ii]] * wt[:, :, None]).sum(1); low = (soft[yy[ii], xx[ii]] * wt[:, :, None]).sum(1)
    near = np.clip((REACH - np.where(ok[:, 0], d[:, 0], 1)) / (REACH * .5), 0, 1)[:, None]; v = fine * near + low * (1 - near); v[s[:, 0] == 0] = 0
    L = np.zeros_like(I); L[O] = v; m = O.astype(np.float32); L = np.stack([cv2.GaussianBlur(L[:, :, c], (0, 0), .7) for c in range(3)], 2) / np.maximum(cv2.GaussianBlur(m, (0, 0), .7), .05)[:, :, None]
    c3 = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); gap = (c3 > 0) & ~O                  # (the one-pixel line where the two hands' numbers meet)
    if gap.any(): bl = np.stack([cv2.GaussianBlur(L[:, :, c] * m, (0, 0), 2) for c in range(3)], 2) / np.maximum(cv2.GaussianBlur(m, (0, 0), 2), .05)[:, :, None]; L[gap] = bl[gap]; m = c3
    edge = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)), (0, 0), 1.2)[:, :, None]
    k_ = np.where(O, np.round((P[:, :, 0] - 1) / 10).astype(int), 0); pair = cv2.morphologyEx(np.isin(k_, PAIR).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) > 0; dd = cv2.distanceTransform((~pair).astype(np.uint8), cv2.DIST_L2, 5)
    edge = edge * np.clip((150 - dd) / 90, 0, 1)[:, :, None] * (pair | (np.isin(k_, SHIRT)))[:, :, None]        # (the joined hands and their sleeves near them; the rest of the still isn't held to the render)
    J = (I + E) * np.exp(L * edge) - E; cv2.imwrite(str(out / f"{f:04d}.png"), cv2.cvtColor((np.clip(dis(J), 0, 1) * 255 + .5).astype(np.uint8), cv2.COLOR_RGB2BGR))
    print("CARRY", f, "found", round(float((d[:, 0] < REACH).mean()), 3), flush=True)
