"""gap.py: S11.3ak4: the open gap between her thumb and her hand looked like a hole in the back of it: filled with the skin around it, a faint crease left. Only the frames the edit shows (6403-6412); the others as they were"""
import cv2, numpy as np
from pathlib import Path
R = Path("/home/antiai-aiclub/Projects/sugar-push/renders/m5/look"); D = R / "final/S11.3ak4"; rng = np.random.default_rng(41); K = [6403, 6406, 6409, 6412]; CX, CY = [1082, 1094, 1112, 1117], [395, 404, 403, 392]
for p in sorted((R / "old/S11.3ak4_gap").glob("*.png")):
    f = int(p.stem); a = cv2.imread(str(p))[:, :, :3]
    if K[0] <= f <= K[-1]:
        cx, cy = int(np.interp(f, K, CX)), int(np.interp(f, K, CY)); x0, y0 = cx - 110, cy - 110; q = a[y0:y0 + 220, x0:x0 + 220].astype(np.float32); g = cv2.GaussianBlur(q @ np.float32([.11, .59, .30]), (0, 0), 1.2)
        e = np.zeros(g.shape, np.uint8); cv2.ellipse(e, (110, 110), (30, 70), -20, 0, 360, 1, -1); lev = np.median(g[e > 0]); m = ((g < .93 * np.percentile(g[e > 0], 70)) & (e > 0)).astype(np.uint8); m = cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3))), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
        w = q.copy(); w[m > 0] = 0; k = (1 - m).astype(np.float32); s = np.zeros(g.shape, np.float32); fill = np.zeros_like(q); left = np.ones(g.shape, np.float32)
        for sg in (8, 14, 24): d = cv2.GaussianBlur(k, (0, 0), sg); v = cv2.GaussianBlur(w, (0, 0), sg) / np.maximum(d, 1e-3)[..., None]; t = np.clip((d - .12) / .15, 0, 1) * left; fill += v * t[..., None]; left -= t
        fill += v * left[..., None]; fill += (q - cv2.GaussianBlur(q, (0, 0), 1.5))[150:200, 60:120].std() * cv2.GaussianBlur(rng.standard_normal(g.shape).astype(np.float32), (0, 0), .7)[..., None] * 1.6
        s = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3)[..., None]; a[y0:y0 + 220, x0:x0 + 220] = np.clip(q * (1 - s) + (fill * .9 + q * .1) * s + .5, 0, 255).astype(np.uint8); print(f, int(m.sum()), end=" | ")
    cv2.imwrite(str(D / p.name), a, [cv2.IMWRITE_PNG_COMPRESSION, 1])
