"""feedgrade.py <render dir> <out dir>: the house camera's picture as an old monitor shows it: 1.4545 : 1, soft, little colour, a cold green cast, lines, a dark rim, its own noise"""
import cv2, numpy as np, sys
from pathlib import Path
a, b = map(Path, sys.argv[1:3]); ZM = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0; b.mkdir(parents=True, exist_ok=True); W, H = 640, 440; y, x = np.mgrid[:H, :W]; rim = 1 - .55 * (((x / W - .5) / .5) ** 2 * .5 + ((y / H - .5) / .5) ** 2 * .5) ** 2
P = sorted(a.glob("*.png")); hi = np.percentile(cv2.imread(str(P[0]))[:, :, :3], 99.8)
for p in P:
    f = int(p.stem); im = cv2.imread(str(p))[:, :, :3].astype(np.float32); h, w = im.shape[:2]; ch = int(h / ZM); c = int(ch * W / H); im = im[(h - ch) // 2:(h - ch) // 2 + ch, (w - c) // 2:(w - c) // 2 + c]; im = cv2.GaussianBlur(cv2.resize(cv2.resize(im, (320, 220), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 1.0)
    v = np.clip(im / hi, 0, 1.15); g = v @ np.array([.114, .587, .299], np.float32); g3 = g[..., None] * np.array([.98, 1.04, .90], np.float32); o = (g3 * .72 + v * .28); o = np.clip((o - .04) * 1.12, 0, 1) ** 1.25
    o *= rim[..., None]; o *= (1 - .10 * (y % 4 < 2))[..., None]; o += np.random.default_rng([41, f]).normal(0, .018, (H, W, 1)); d = (f * 3) % (H + 60) - 30; o *= (1 + .07 * np.exp(-.5 * ((y - d) / 16.) ** 2))[..., None]
    cv2.imwrite(str(b / p.name), np.clip(o * 235 + 8, 0, 255).astype(np.uint8))
print("FEED", b, len(P))
