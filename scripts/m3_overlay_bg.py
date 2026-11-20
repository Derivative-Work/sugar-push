"""M3 overlay kit: a dark, busy test plate to check the overlays' legibility against (never footage, never the
reference photos, decisions 3). Warm dark gradient, blurred noise at three scales, dark dancer-sized blobs, warm bokeh
and a few near-white string-light points, the worst case for ivory type. Seeded from config/seeds.json (main, salt 3).

Usage: .venv/bin/python -I scripts/m3_overlay_bg.py
  -> renders/m3/remotion/bg/busy_dark.png, renders/m3/remotion/bg/mid_grey.png, remotion/public/gen/busy_dark.png
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SEED = json.loads((ROOT / "config/seeds.json").read_text())["main"] * 1000 + 3
W, H = 1920, 1080
rng = np.random.default_rng(SEED)


def up(a, sigma):
    im = Image.fromarray(np.uint8(np.clip(a * 255, 0, 255))).resize((W, H), Image.BICUBIC)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(sigma)), dtype=np.float32) / 255


y = np.linspace(0, 1, H)[:, None, None]
top, bottom = np.array([44, 26, 40]) / 255, np.array([58, 38, 24]) / 255
img = np.broadcast_to(top * (1 - y) + bottom * y, (H, W, 3)).copy()
mod = 0.55 * up(rng.random((9, 16)), 60) + 0.3 * up(rng.random((54, 96)), 6) + 0.15 * up(rng.random((270, 480)), 1.2)
img *= (0.45 + 1.2 * mod)[..., None]

# dark figures (dancer-sized vertical blobs), blurred
fig = Image.new("L", (W, H), 0)
from PIL import ImageDraw  # noqa: E402
d = ImageDraw.Draw(fig)
for _ in range(14):
    cx, cy = rng.uniform(0, W), rng.uniform(H * 0.35, H * 0.9)
    w, h = rng.uniform(70, 180), rng.uniform(260, 520)
    d.ellipse([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=int(rng.uniform(120, 220)))
fig = np.asarray(fig.filter(ImageFilter.GaussianBlur(18)), dtype=np.float32) / 255
img *= (1 - 0.75 * fig)[..., None]

# warm bokeh and a few bright string-light points
glow = Image.new("RGB", (W, H), 0)
g = ImageDraw.Draw(glow)
for _ in range(6):  # soft warm washes: the lit floor, a lamp, so some label areas are mid-bright
    cx, cy, r = rng.uniform(0, W), rng.uniform(H * 0.3, H), rng.uniform(160, 300)
    k = rng.uniform(0.25, 0.45)
    g.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(int(255 * k), int(170 * k), int(100 * k)))
glow = glow.filter(ImageFilter.GaussianBlur(70))
g = ImageDraw.Draw(glow)
for _ in range(90):
    cx, cy, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(8, 46)
    k = rng.uniform(0.25, 0.75)
    c = tuple(int(v * k) for v in (255, 186, 112))
    g.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
glow = np.asarray(glow.filter(ImageFilter.GaussianBlur(5)), dtype=np.float32) / 255
pts = Image.new("RGB", (W, H), 0)
p = ImageDraw.Draw(pts)
for _ in range(40):
    cx, cy, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 5)
    p.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 244, 222))
pts = np.asarray(pts.filter(ImageFilter.GaussianBlur(1.2)), dtype=np.float32) / 255
img = 1 - (1 - img) * (1 - glow) * (1 - pts)  # screen

img += rng.normal(0, 0.012, (H, W, 1)).astype(np.float32)
out = Image.fromarray(np.uint8(np.clip(img, 0, 1) * 255))
for path in (ROOT / "renders/m3/remotion/bg/busy_dark.png", ROOT / "remotion/public/gen/busy_dark.png"):
    path.parent.mkdir(parents=True, exist_ok=True)
    out.save(path)
Image.new("RGB", (W, H), (128, 128, 128)).save(ROOT / "renders/m3/remotion/bg/mid_grey.png")
a = np.asarray(out, dtype=np.float32)
lum = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
print(f"busy_dark.png: seed {SEED}, mean luma {lum.mean():.1f}, p5 {np.percentile(lum, 5):.1f}, p95 {np.percentile(lum, 95):.1f}, "
      f"max {lum.max():.0f} (0-255)")
