#!/usr/bin/env python3
"""follow.py <shot> <song frame> "x,y;x,y;..." : where these points of the film are in every other frame of the shot. Run it with ../tools/blender-5.2.6-linux-x64/5.2/python/bin/python3.13 (it has numpy).
Prints JSON {song frame: [[x, y, doubt], ...]}, 1920 x 1080; doubt = how many px a point misses itself by when followed back again: over about 6, don't trust it (it went behind something): mark the point anew on a later frame."""
import json, sys, numpy as np
from pathlib import Path
s, f0 = sys.argv[1], int(sys.argv[2]); p0 = np.array([[float(v) for v in q.split(",")] for q in sys.argv[3].split(";")]); z = np.load(Path(__file__).parent / s / "flow.npz"); a = int(z["first"]); W, B = z["forward"].astype(float), z["backward"].astype(float)
def at(F, p):
    x, y = np.clip(p[:, 0] / 4 - .375, 0, 478.99), np.clip(p[:, 1] / 4 - .375, 0, 268.99); i, j = x.astype(int), y.astype(int); u, v = (x - i)[:, None], (y - j)[:, None]
    return (F[j, i] * (1 - u) + F[j, i + 1] * u) * (1 - v) + (F[j + 1, i] * (1 - u) + F[j + 1, i + 1] * u) * v
out = {f0: [[*q, 0.0] for q in p0.round(1).tolist()]}
for d in (1, -1):
    p, e, f = p0.copy(), np.zeros(len(p0)), f0
    while a <= f + d <= a + len(W):
        k = f - a if d > 0 else f - a - 1; q = p + at(W[k] if d > 0 else B[k], p); r = q + at(B[k] if d > 0 else W[k], q); e = np.maximum(e * .98, np.hypot(*(r - p).T)); p, f = q, f + d
        out[f] = [[round(x, 1), round(y, 1), round(float(w), 1)] for (x, y), w in zip(p, e)]
print(json.dumps({str(k): out[k] for k in sorted(out)}))
