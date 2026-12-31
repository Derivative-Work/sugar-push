"""motion51.py <shot> <render frames dir> <take dir> ... : does a take still dance the dance? For every person, the movement between frames (dense optical flow, DIS) in the take against the same in the render it was
made from, inside the person's own outline: how much of the render's movement is kept (1 = all of it), how much was added that isn't in the render (as a share of it), and the shake: the frame-to-frame jerk of the
head's centre, in pixels, take against render. The heads of the main two from the id pass (hair and face)."""
import sys, json
from pathlib import Path
import cv2, numpy as np
R = Path('/home/antiai-aiclub/Projects/sugar-push'); s = sys.argv[1]; I = R / 'renders/m5/looktest3/in' / s; P = json.load(open(I / 'passes.json')); PE = {int(k): v['rig'] for k, v in P['people'].items()}; OB = {int(k): v for k, v in P['objects'].items()}
C = json.load(open(R / 'config/m5_looktest3.json'))['shots'][s]['frames']; F = range(C[0], C[1] + 1)
if '--span' in sys.argv: i_ = sys.argv.index('--span'); F = range(*(int(v) + j for j, v in enumerate(sys.argv[i_ + 1].split('-')))); del sys.argv[i_:i_ + 2]
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); g = lambda p: cv2.GaussianBlur(cv2.createCLAHE(3, (8, 8)).apply(cv2.cvtColor(cv2.imread(str(p))[:, :, :3], cv2.COLOR_BGR2GRAY)), (0, 0), 1.0)
def ids(f): i = cv2.imread(str(I / 'id' / f'{f:04d}.png'), -1).astype(int); return i[:, :, 2] + 256 * i[:, :, 1], i[:, :, 0]
ID = {f: ids(f) for f in F}; main = {n: next(k for k, r in PE.items() if n in r and 'dance_' in r) for n in ('follow3', 'lead3')}
def hair(n): return [k for k, o in OB.items() if o['person'] == main[n] and any(h in o['name'].lower() for h in ('long0', 'afro', 'short', 'bob', 'eyebrow', 'eyelash', 'low-poly'))]
def flows(d): L = [g(Path(d) / f'{f:04d}.png') for f in F]; return [dis.calc(L[i], L[i + 1], None) for i in range(len(L) - 1)]
A = flows(sys.argv[2]); head = {n: [] for n in main}
for f in list(F)[:-1]:
    k, p = ID[f]
    for n in main:
        q = np.isin(k, hair(n)); y, x = np.nonzero(q)
        if len(y) < 50: head[n].append(None); continue
        x0, x1, y0, y1 = x.min(), x.max(), y.min(), y.min() + int((x.max() - x.min()) * 1.25); m = np.zeros(q.shape, bool); m[y0:y1, x0:x1] = True; head[n].append(cv2.erode((m & (p == main[n])).astype(np.uint8), np.ones((3, 3))) > 0)
def hv(fl, n): return np.array([np.median(f[m], 0) if m is not None and m.sum() > 40 else [np.nan] * 2 for f, m in zip(fl, head[n])])
def rot(fl, n):                                                     # how the head turns: the sideways flow of the face's side against the hair's side, and its tilt
    o = []
    for f, m in zip(fl, head[n]):
        y, x = np.nonzero(m); v = f[y, x] - np.median(f[y, x], 0); X = np.c_[x - x.mean(), y - y.mean()]; a = np.linalg.lstsq(np.c_[X, np.ones(len(X))], v, rcond=None)[0]; o.append([(a[0, 1] - a[1, 0]) / 2, a[0, 0], a[1, 1]])
    return np.array(o)
rh = {n: hv(A, n) for n in main}; rr = {n: rot(A, n) for n in main}
for d in sys.argv[3:]:
    B = flows(d); T = {}
    for f, a, b in zip(F, A, B):
        k, p = ID[f]
        for w in np.unique(p):
            if not w: continue
            m = cv2.erode((p == w).astype(np.uint8), np.ones((3, 3))) > 0
            if m.sum() < 120: continue
            bg = np.median(a[p == 0], 0); u, v = a[m] - bg, b[m] - bg; t = T.setdefault(w, np.zeros(5)); t += [(u * v).sum(), (u * u).sum(), ((v - u) ** 2).sum(), (v * v).sum(), m.sum()]
    crowd = {w: t for w, t in T.items() if w not in main.values()}; S = sum(crowd.values()); print(f"{Path(d).name:34s} crowd: kept {S[0] / S[1]:.2f}, not the dance's {S[2] / S[1]:.2f}, amount {np.sqrt(S[3] / S[1]):.2f}", end='')
    c = np.array([t[2] / t[1] for t in crowd.values() if t[1] / t[4] > .3]); print(f" | dancers off by over half: {(c > .5).sum()} of {len(c)}", end='')
    for n in main:
        t = T[main[n]]; e = hv(B, n) - rh[n]; j = lambda x: np.sqrt(np.nanmean(np.diff(x, axis=0) ** 2)); q = rot(B, n); print(f" | {n}: kept {t[0] / t[1]:.2f} off {t[2] / t[1]:.2f}, head jerk {j(hv(B, n)):.2f} px (render {j(rh[n]):.2f}), turn {j(q) * 1000:.1f} (render {j(rr[n]) * 1000:.1f})", end='')
    print(flush=True)
