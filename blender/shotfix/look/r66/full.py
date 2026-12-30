"""full.py <out.png> <shot:arm:seed> <first> <last> <step> [columns]: whole frames of one experiment (brighter for looking)"""
import sys, cv2, numpy as np
s, arm, seed = sys.argv[2].split(":"); a, b, st = map(int, sys.argv[3:6]); n = int(sys.argv[6]) if len(sys.argv) > 6 else 3
c = cv2.VideoCapture(f"assets/gen/m5/look/{s}_4689-4769_{arm}_s{seed}.mp4"); A = []
while True:
    ok, im = c.read()
    if not ok: break
    A.append(im)
r = []
for f in range(a, b + 1, st):
    im = np.clip((cv2.resize(A[f - 4689], (680, 385), interpolation=cv2.INTER_AREA) / 255.) ** .7 * 255, 0, 255).astype(np.uint8); cv2.putText(im, str(f), (6, 18), 0, .55, (255, 255, 255), 1); r.append(im)
while len(r) % n: r.append(r[0] * 0)
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(r[i:i + n]) for i in range(0, len(r), n)]))
