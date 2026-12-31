"""prep71.py: song frame -> film frame for each shot, and the measurements that say whether a film can be drawn over: how far fingertip nails (dark red) and skin move, seen as jumps between frames"""
import cv2, numpy as np, sys
def fr(f):
    v = cv2.VideoCapture(f"assets/gen/m5/ref71/{f}.mp4"); o = []
    while True:
        ok, a = v.read()
        if not ok: return o
        o.append(a)
for f in sys.argv[1:]:
    F = fr(f); g = [cv2.cvtColor(cv2.resize(a, (960, 544)), cv2.COLOR_BGR2GRAY) for a in F]; d = cv2.DISOpticalFlow_create(1); m = []
    for a, b in zip(g, g[1:]): q = d.calc(a, b, None); m.append(float(np.percentile(np.hypot(q[..., 0], q[..., 1]), 97)) * 2)
    print(f, len(F), "movement px/frame (97th percentile, 1080p):", " ".join(f"{x:.1f}" for x in m[::3]))
