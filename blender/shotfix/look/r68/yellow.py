"""yellow.py: S11.1's first partner: a copy at the far left got a bright yellow shirt for some frames; it takes the copies' dull rust-red, its own light kept"""
import cv2, numpy as np
from pathlib import Path
D = Path("/home/antiai-aiclub/Projects/sugar-push/renders/m5/look/final/S11.1k0")
for f in range(6270, 6300):
    p = D / f"{f:04d}.png"; a = cv2.imread(str(p))[:, :, :3]; h = cv2.cvtColor(a[340:780, :330].astype(np.float32) / 255, cv2.COLOR_BGR2HSV)
    k = ((h[..., 0] > 38) & (h[..., 0] < 75)) * np.clip((h[..., 1] - .55) / .2, 0, 1) * np.clip((h[..., 2] - .1) / .08, 0, 1); k = cv2.GaussianBlur(cv2.dilate(k.astype(np.float32), np.ones((9, 9))), (0, 0), 3)[..., None]
    if k.max() < .05: continue
    r = a[340:780, :330].astype(np.float32); y = r @ np.float32([.11, .59, .30]); a[340:780, :330] = np.clip(r * (1 - k) + y[..., None] * np.float32([.62, .66, 1.25]) * k + .5, 0, 255).astype(np.uint8); cv2.imwrite(str(p), a, [cv2.IMWRITE_PNG_COMPRESSION, 1]); print(f, round(float(k.mean()), 3), end=" ")
for f in range(6270, 6300):          # and as dark as the shirts beside it
    p = D / f"{f:04d}.png"; a = cv2.imread(str(p))[:, :, :3]; r = a[340:780, :330].astype(np.float32); k = (np.clip((r[..., 2] - 78) / 20, 0, 1) * np.clip((r[..., 2] / (r[..., 1] + 1) - 1.45) / .15, 0, 1)).astype(np.float32); k = cv2.GaussianBlur(cv2.dilate(k, np.ones((7, 7))), (0, 0), 3)[..., None]
    if k.max() < .05: continue
    a[340:780, :330] = np.clip(r * (1 - .52 * k) + .5, 0, 255).astype(np.uint8); cv2.imwrite(str(p), a, [cv2.IMWRITE_PNG_COMPRESSION, 1])
