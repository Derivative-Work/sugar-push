"""slipsheet.py <out> <shot:seed[:arm]> ...: the partner across every change of beat, from the takes"""
import cv2, sys, numpy as np
G = "assets/gen/m5/look/"; B = (7281.5, 7301.5, 7322.5, 7342.5, 7363.5, 7383.5, 7403.5)
def grab(p):
    c = cv2.VideoCapture(p); o = []
    while True:
        ok, a = c.read()
        if not ok: return o
        o.append(a)
rows = []
for x in sys.argv[2:]:
    s, e, *r_ = x.split(":"); v = grab(f"{G}{s}_7261-7421_{r_[0] if r_ else 'lo'}_s{e}.mp4")
    for half in (B[:4], B[4:]):
        r = []
        for b in half:
            for d in (-6, -2, 0, 2, 6):
                f = int(b + d + .5); a = v[f - 7261]; k = a.shape[1] / 1280; cx = 780 - (f - 7261) * 140 / 156; x0 = int((cx - 190) * k); q = cv2.resize(a[int(170 * k):int(620 * k), x0:x0 + int(330 * k)], (128, 175))
                q = np.clip(255 * (q / 255.) ** .7, 0, 255).astype(np.uint8); cv2.putText(q, str(f), (2, 10), 0, .33, (255, 255, 255), 1); r.append(q)
        while len(r) < 20: r.append(np.zeros((175, 128, 3), np.uint8))
        rows.append(np.hstack(r))
cv2.imwrite(sys.argv[1], np.vstack(rows))
