"""close.py <cut> <out.png>: finished frames: his head, the hands, her face, six moments (brighter for looking)"""
import sys, os, json, cv2, numpy as np
sys.path.insert(0, "scripts/m5"); import look as L
s = sys.argv[1]; q = L.C["shots"]["S8.3"]["melt"]; P = json.load(open("renders/m5/look/pts/S8.3.json"))["hands"]; H = json.load(open("renders/m5/look/pts/S8.3_heads.json")); r = []
for f in (4696, 4710, 4720, 4732, 4740, 4762):
    im = cv2.imread(f"renders/m5/look/final/{s}/{f}.png"); x, y = L.melt_head("S8.3", q, f); h = np.array([p[:2] for p in P[str(f)]], float) * 1.5
    n = np.argsort(np.hypot(*(h - np.median(h, 0)).T))[:4]; c = h[n].mean(0); g = H["follow3"][f - 4689] if isinstance(H["follow3"], list) and len(H["follow3"]) > f - 4689 else None
    if isinstance(H["follow3"], dict): g = H["follow3"].get(str(f))
    row = [cv2.getRectSubPix(im, (420, 420), (float(x) + 40, float(y) + 30)), cv2.getRectSubPix(im, (420, 420), tuple(map(float, c)))]
    if g is not None: row.append(cv2.getRectSubPix(im, (420, 420), (float(g[0]) * 1.5, float(g[1]) * 1.5)))
    a = np.clip((np.vstack(row) / 255.) ** .65 * 255, 0, 255).astype(np.uint8); cv2.putText(a, str(f), (6, 20), 0, .6, (255, 255, 255), 1); r.append(a)
cv2.imwrite(sys.argv[2], np.hstack(r))
