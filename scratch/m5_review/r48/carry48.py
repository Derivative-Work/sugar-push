"""carry48.py <key.json> <out dir> <frames a-b|a,b,..> <part dir> [<part dir> ...] : scratch/m5_review/r46_vid/carry.py for the new push (human interventions 115: the carried skin is the
fallback). The key may come from another shot: the surface points are matched by object name with each run's own middle taken back out, so points are the body's own rest position.
key.json: {"rp": dir with ids.json and <f>.exr (id beside it), "render": png, "still": png, "frame": n}. Part dir: <..>/S12.3 with frames, rp, id. Out: png at the part's size."""
import os, sys, json
os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import cv2, numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
K = json.load(open(sys.argv[1])); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); parts = [Path(p) for p in sys.argv[4:]]
E = .004; REACH = .004; FAR = .06
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); dis = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055)
rd = lambda p: lin(cv2.cvtColor(cv2.imread(str(p)), cv2.COLOR_BGR2RGB).astype(np.float32) / 255)
NAMES = sorted(json.load(open(Path(K["rp"]) / "ids.json"))); num = {n: i + 1 for i, n in enumerate(NAMES)}
PAIR = [i for n, i in num.items() if n.startswith("hands43_") and n.count("_") == 2]; HANDS = [i for n, i in num.items() if n.startswith("hands43_")]; SHIRT = [i for n, i in num.items() if "suit" in n]


def pts(rp, f):
    ids = json.load(open(rp / "ids.json")); a, k = (cv2.imread(str(rp.parent / d / f"{f:04d}.exr"), cv2.IMREAD_UNCHANGED)[:, :, ::-1].astype(np.float32) for d in ("rp", "id")); k = np.round(k[:, :, 0] * 64).astype(int)
    o = np.zeros(k.shape, int)
    for n, v in ids.items():
        q = k == v["id"]
        if n in num: a[q] += np.array(v["mid"], np.float32) - v["off"]; o[q] = num[n]
    a[o == 0] = 0; return a + o[:, :, None] * np.array([10, 0, 0], np.float32), o                                        # (objects 10 m apart)


Pk, Ok = pts(Path(K["rp"]), K["frame"]); Rk, Sk = rd(K["render"]), rd(K["still"]); lq = np.log(np.clip((Sk + E) / (Rk + E), 1 / 8, 8).astype(np.float32)); In = np.zeros(Ok.shape, bool)
for hand, px in ((True, 5), (False, 15)):                                         # (the still draws outlines a few pixels off: no lookups from an object's rim)
    reg = (Ok > 0) & (np.isin(Ok, HANDS) == hand); In |= cv2.erode(reg.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (px, px))) > 0
yy, xx = np.nonzero(In); T = cKDTree(Pk[In]); w = In.astype(np.float32); soft = np.stack([cv2.GaussianBlur(lq[:, :, c] * w, (0, 0), 9) for c in range(3)], 2) / np.maximum(cv2.GaussianBlur(w, (0, 0), 9), 1e-3)[:, :, None]
if K.get("hi"):                                                                    # (thin bright lines where the still draws a finger's edge a few pixels off: brightness over the smooth skin is held to hi, under it to lo)
    dl = lq - soft; y_ = dl @ np.array([.2126, .7152, .0722], np.float32); y5 = cv2.medianBlur(y_.astype(np.float32), 5); y2 = np.clip(np.where(y_ > y5 + .05, y5, y_), -K["lo"], K["hi"]); lq = lq + (y2 - y_)[:, :, None]
fs = range(*(lambda a, b: (int(a), int(b) + 1))(*sys.argv[3].split("-"))) if "-" in sys.argv[3] else [int(x) for x in sys.argv[3].split(",")]
for f in fs:
    p = next(d for d in parts if (d / "rp" / f"{f:04d}.exr").exists()); P, o = pts(p / "rp", f); O = o > 0; I = rd(p / "frames" / f"{f:04d}.png"); s_ = I.shape[1] / 1280
    near_pair = cv2.morphologyEx(np.isin(o, PAIR).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) > 0; dd = cv2.distanceTransform((~near_pair).astype(np.uint8), cv2.DIST_L2, 5)
    use = O & (np.isin(o, PAIR) | np.isin(o, SHIRT)); d, i = T.query(P[use], k=4, distance_upper_bound=FAR, workers=6); ok = np.isfinite(d); ii = np.where(ok, i, 0); wt = np.where(ok, 1 / (d + 2e-4) ** 2, 0); s = wt.sum(1, keepdims=True); wt = wt / np.maximum(s, 1e-9)
    fine = (lq[yy[ii], xx[ii]] * wt[:, :, None]).sum(1); low = (soft[yy[ii], xx[ii]] * wt[:, :, None]).sum(1); near = np.clip((REACH - np.where(ok[:, 0], d[:, 0], 1)) / (REACH * .5), 0, 1)[:, None]; v = fine * near + low * (1 - near); v[s[:, 0] == 0] = 0
    L = np.zeros_like(I); L[use] = v; m = use.astype(np.float32); L = np.stack([cv2.GaussianBlur(L[:, :, c], (0, 0), .7) for c in range(3)], 2) / np.maximum(cv2.GaussianBlur(m, (0, 0), .7), .05)[:, :, None]
    c3 = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); gap = (c3 > 0) & ~use
    if gap.any(): bl = np.stack([cv2.GaussianBlur(L[:, :, c] * m, (0, 0), 2) for c in range(3)], 2) / np.maximum(cv2.GaussianBlur(m, (0, 0), 2), .05)[:, :, None]; L[gap] = bl[gap]; m = c3
    edge = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)), (0, 0), 1.2)[:, :, None] * np.clip((K.get("sleeve", 150) - dd) / 90, 0, 1)[:, :, None]          # (the joined hands and their sleeves near them)
    J = (I + E) * np.exp(L * edge) - E; cv2.imwrite(str(out / f"{f:04d}.png"), cv2.cvtColor((np.clip(dis(J), 0, 1) * 255 + .5).astype(np.uint8), cv2.COLOR_RGB2BGR))
    pr = np.isin(o[use], PAIR); print("CARRY", f, "found on the hands", round(float((d[pr, 0] < REACH).mean()), 3), "median mm", round(float(np.median(d[pr, 0]) * 1000), 2), flush=True)
