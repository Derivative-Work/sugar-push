"""boards.py: where the cover card and the envelope are in every frame of S11.6: outlines set by eye on the first frame of the plain render, followed by the best homography from the first frame to each (nothing in the shot moves but the camera)"""
import json, sys
from pathlib import Path
import cv2
import numpy as np
R = Path("/home/antiai-aiclub/Projects/sugar-push"); D = R / "renders/m5/look68/plain/S11.6/codex/S11.6"; F = range(6674, 6754)
Q = {"card": [[68, 0], [96, 218], [239, 236], [217, 0]], "env": [[488, 474], [504, 480], [513, 487], [525, 498], [545, 513], [545, 556], [536, 552], [526, 541], [513, 520], [499, 499]]}
BOX = {"card": (30, 0, 290, 270), "env": (440, 440, 600, 600)}
g = {f: cv2.imread(str(D / f"{f}.png"))[:, :, 0:3].astype(np.float32).mean(2) for f in F}; out = {str(f): [] for f in F}; res = {}
for k, q in Q.items():
    x0, y0, x1, y1 = BOX[k]; M = np.eye(3, dtype=np.float32); q = np.array(q, np.float32)
    for f in F:
        if f > F[0]:
            t = np.log(g[F[0]] + 8); i = np.log(g[f] + 8); m = np.zeros_like(t, np.uint8); m[y0:y1, x0:x1] = 1
            # (from the first frame's coordinates to this one's)
            S = np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1]], np.float32); cc, W = cv2.findTransformECC(t[y0:y1, x0:x1], i, M @ S if f > F[0] else S, cv2.MOTION_HOMOGRAPHY, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-7), None, 5); M = (W @ np.linalg.inv(S)).astype(np.float32); res.setdefault(k, []).append(cc)
        out[str(f)].append(cv2.perspectiveTransform(q[None], M)[0].round(3).tolist())
    print(k, "worst fit", round(min(res[k]), 4), "first", out["6674"][-1][:3], "last", out["6753"][-1][:3])
(R / "scratch/m5_review/r68/boards_S11.6.json").write_text(json.dumps(out))
r = []
for f in (6674, 6713, 6753):
    im = cv2.imread(str(D / f"{f}.png"))[:, :, :3].copy(); [cv2.polylines(im, [np.round(np.array(q) * 16).astype(np.int32)], True, (0, 255, 255), 1, cv2.LINE_AA, 4) for q in out[str(f)]]; r.append(np.vstack([cv2.resize(im[0:260, 40:300], None, fx=3, fy=3), cv2.resize(im[450:580, 440:570], None, fx=6, fy=6)]))
cv2.imwrite(sys.argv[1], np.hstack(r))
