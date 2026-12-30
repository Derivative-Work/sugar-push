"""M5: the people kit's trainers without their makers' marks (the brief: labels, not logos): the photographed textures of shoes05 (three bars, a badge under the sole, green) and shoes06 (a pale side stripe, a small mark on the toe) as plain
shoes of the same cloth and colour. look51.py puts them in place of the kit's (the kit's own files stay as they are).
  .venv/bin/python scripts/m5/shoes.py -> renders/m5/look61/shoes/shoes0[56]_diffuse.png"""
from pathlib import Path

import cv2
import numpy as np

R = Path(__file__).resolve().parents[2]
K, O = R / "assets/mpfb/assets_pack/clothes", R / "renders/m5/look61/shoes"
O.mkdir(parents=True, exist_ok=True)
S = 1024 / 600


def box(m, x0, y0, x1, y1):
    k = np.zeros_like(m)
    k[int(y0 * S):int(y1 * S), int(x0 * S):int(x1 * S)] = 1
    return m & k


def swap(a, m, rgb, keep=.35, blur=9):
    """the pixels of m in another colour, keeping part of their own light and dark"""
    m = cv2.dilate(m, np.ones((7, 7), np.uint8))
    y = a.astype(np.float32).mean(2) + 1
    b = cv2.GaussianBlur(y * m, (0, 0), blur) / np.maximum(cv2.GaussianBlur(m.astype(np.float32), (0, 0), blur), 1e-3)
    n = np.array(rgb[::-1], np.float32) * np.clip((y / np.maximum(b, 1)) ** keep, .7, 1.3)[..., None]
    k = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.6)[..., None]
    return np.clip(a * (1 - k) + n * k + .5, 0, 255).astype(np.uint8)


a = cv2.imread(str(K / "shoes06/shoes06_diffuse.png"))
h = cv2.cvtColor(a, cv2.COLOR_BGR2HSV)
pale = ((h[..., 1] < 120) & (h[..., 2] > 85)).astype(np.uint8)
up = np.zeros(a.shape[:2], np.uint8)                                             # the outer cloth, without the lining and the tongue above the laces
cv2.fillPoly(up, [(np.array([[90, 195], [140, 195], [178, 262], [222, 292], [330, 292], [395, 262], [440, 195], [540, 195], [560, 330], [440, 590], [140, 590], [40, 330]]) * S).astype(np.int32)], 1)
up[int(292 * S):int(385 * S), int(240 * S):int(330 * S)] = 0
a = swap(a, pale & up, (22, 44, 92))
m = np.zeros(a.shape[:2], np.uint8)
m[int(478 * S):int(500 * S), int(270 * S):int(312 * S)] = 1
cv2.imwrite(str(O / "shoes06_diffuse.png"), cv2.inpaint(a, m, 9, cv2.INPAINT_TELEA))

a = cv2.imread(str(K / "shoes05/shoes05_diffuse.png"))
h = cv2.cvtColor(a, cv2.COLOR_BGR2HSV)
g = ((h[..., 1] > 40) & (h[..., 0] > 30) & (h[..., 0] < 95) & (h[..., 2] > 25)).astype(np.uint8)
a[g > 0] = (a[g > 0].astype(np.float32).mean(1, keepdims=True) * np.ones(3)).astype(np.uint8)
dark = (a.mean(2) < 125).astype(np.uint8)
bars = box(dark, 112, 312, 232, 438) | box(dark, 345, 312, 474, 438)
bars = cv2.morphologyEx(bars, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
q = np.zeros_like(bars)                                                            # (only inside the pale panels, not the dark heel beside them)
cv2.fillPoly(q, [(np.array([[122, 322], [205, 310], [232, 345], [228, 438], [165, 432]]) * S).astype(np.int32), (np.array([[362, 315], [452, 318], [474, 345], [446, 420], [352, 438]]) * S).astype(np.int32)], 1)
a = swap(a, bars & q, (178, 172, 165), .15)
m = np.zeros(a.shape[:2], np.uint8)
m[int(92 * S):int(128 * S), int(160 * S):int(192 * S)] = 1
a = cv2.inpaint(a, m, 9, cv2.INPAINT_TELEA)
m[:] = 0
m[int(303 * S):int(330 * S), int(268 * S):int(316 * S)] = 1
cv2.imwrite(str(O / "shoes05_diffuse.png"), cv2.inpaint(a, m, 9, cv2.INPAINT_TELEA))
print("SHOES", O)
