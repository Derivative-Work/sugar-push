"""motion53.py <render dir> <first-last> <take dir> ... : motion51/headlock51 for a view with a still camera and no person passes. The floor's band is cut in cells of 40 px; a cell counts where the render moves. kept / off as
in motion51 (per whole view, and the share of moving cells off by over half); extra = movement where the render stands still; heads: the main two's, from their head bones (renders/m5/look55/long_heads.json)."""
import sys, json
from pathlib import Path
import cv2, numpy as np
R = Path('/home/antiai-aiclub/Projects/sugar-push'); a, b = (int(v) for v in sys.argv[2].split('-')); F = list(range(a, b + 1)); import os; HB = json.load(open(R / os.environ.get('HEADS', 'renders/m5/look55/long_heads.json')))
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); Y0, Y1 = 200, 600
def g(p): return cv2.GaussianBlur(cv2.createCLAHE(3, (8, 8)).apply(cv2.cvtColor(cv2.imread(str(p))[:, :, :3], cv2.COLOR_BGR2GRAY)), (0, 0), 1.0)
def box(n, f): x0, y0, x1, y1 = HB[n][str(f)]; return int(np.clip((x0 + x1) / 2 - 48, 0, 1184)), int(np.clip((y0 + y1) / 2 - 48, 0, 624))
def hd(im, n, f): x, y = box(n, f); q = im[y:y + 96, x:x + 96].astype(np.float32); q = cv2.GaussianBlur(q, (0, 0), 1.2); return np.hypot(cv2.Sobel(q, cv2.CV_32F, 1, 0), cv2.Sobel(q, cv2.CV_32F, 0, 1))
def cells(z): return z[Y0:Y1, :1280].reshape((Y1 - Y0) // 40, 40, 32, 40).sum((1, 3))
W = np.zeros((96, 96), np.uint8); cv2.ellipse(W, (48, 48), (30, 38), 0, 0, 360, 255, -1)
for d in sys.argv[3:]:
    pa = pb = None; S = np.zeros(4); ex = []; C = []; T = {'lead3': [], 'follow3': []}
    for f in F:
        A, B = g(Path(sys.argv[1]) / f'{f:04d}.png'), g(Path(d) / f'{f:04d}.png')
        if pa is not None:
            u, v = dis.calc(pa, A, None), dis.calc(pb, B, None); m = np.hypot(u[..., 0], u[..., 1]) > .5; m[:Y0] = m[Y1:] = False; k = (cv2.dilate(m.astype(np.uint8), np.ones((15, 15))) == 0); k[:Y0] = k[Y1:] = False
            S += [(u * v).sum(2)[m].sum(), (u * u).sum(2)[m].sum(), ((v - u) ** 2).sum(2)[m].sum(), 0]; ex.append((np.hypot(v[..., 0], v[..., 1])[k] > .5).mean()); C.append((cells((u * u).sum(2) * m), cells(((v - u) ** 2).sum(2) * m), cells(m.astype(float))))
        for n in T:
            M = np.eye(2, 3, dtype=np.float32)
            try: cc, M = cv2.findTransformECC(hd(A, n, f), hd(B, n, f), M, cv2.MOTION_EUCLIDEAN, (3, 100, 1e-4), W, 5)
            except cv2.error: cc = 0
            c = M[:, :2] @ [48, 48] + M[:, 2] - [48, 48]; T[n].append((c[0], c[1], np.degrees(np.arctan2(M[1, 0], M[0, 0])), cc))
        pa, pb = A, B
    N = max(len(C) // 30, 1); q = [tuple(sum(x[i] for x in C[j * len(C) // N:(j + 1) * len(C) // N]) for i in range(3)) for j in range(N)]; r = np.concatenate([(y / np.maximum(x, 1e-6))[z > 2000] for x, y, z in q]) if q else np.array([])
    print(f"{Path(d).parent.name}/{Path(d).name:28s} kept {S[0] / S[1]:.2f} off {S[2] / S[1]:.2f} | extra where still {100 * np.mean(ex):.1f}% | cells (a second each) off by over half {(r > .5).sum()} of {len(r)}", end='')
    for n, t in T.items(): t = np.array(t); D = np.diff(t[:, :3], axis=0); ok = np.minimum(t[1:, 3], t[:-1, 3]) > .3; print(f" | {n} head: shake {np.sqrt((D[ok, :2] ** 2).sum(1).mean()):.2f} px {np.sqrt((D[ok, 2] ** 2).mean()):.2f} deg, matched {ok.mean():.2f}, worst {np.hypot(*D[ok, :2].T).max():.1f} px at {F[1:][int(np.argmax(np.where(ok, np.hypot(D[:, 0], D[:, 1]), 0)))]}", end='')
    print(flush=True)
