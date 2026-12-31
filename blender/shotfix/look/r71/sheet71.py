"""sheet71.py <out.jpg> <film> <cols> <width> <every> [x0,y0,x1,y1 of 1920x1088] : a film as a contact sheet"""
import sys, cv2, numpy as np
out, f, c, w, ev = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); box = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
v = cv2.VideoCapture(f"assets/gen/m5/ref71/{f}.mp4"); t = []; n = 0
while True:
    ok, a = v.read()
    if not ok: break
    if n % ev == 0:
        if box: a = a[box[1]:box[3], box[0]:box[2]]
        b = cv2.resize(a, (w, w * a.shape[0] // a.shape[1]), interpolation=cv2.INTER_AREA); cv2.putText(b, str(n), (6, 20), 0, .6, (0, 255, 255), 2); t.append(b)
    n += 1
while len(t) % c: t.append(np.zeros_like(t[0]))
cv2.imwrite(out, np.vstack([np.hstack(t[i:i + c]) for i in range(0, len(t), c)])); print(f, n)
