"""M5 crowd recast, K8 (decisions 89): each crowd outfit's trousers (or skirt) as a mask on its texture atlas, so the
dressing can recolour the trousers on their own (denim, black, grey, khaki) while the top keeps part A2's outfit cycle.

An outfit's texture is one atlas for the whole garment, top and trousers, so a hue turn on the material turns the jeans
too (part A2's cycle gave pastel and green jeans). The mask is a rough box round the trouser pieces (TROUSERS, in the
atlas's UV: u right, v up) and, inside it, the denim texels (blue: hue 180-245 degrees, saturation over 0.06; the skirt
and the suit by the box alone), closed over GROW px, grown 2 px and softened, at the atlas's size. Cleaned textures (assets/mpfb/clean)
where they exist, as the library uses them.
Writes renders/m5/crowd_cast/masks/<asset>_trousers.png (8-bit grey) and masks.jpg (each atlas with its mask in red).
Usage: .venv/bin/python -I scripts/m5/crowd_trouser_masks.py
"""
import colorsys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / "assets" / "mpfb" / "assets_pack" / "clothes"
C = ROOT / "assets" / "mpfb" / "clean"
OUT = ROOT / "renders" / "m5" / "crowd_cast" / "masks"
# (u0, u1, v0, v1), the trouser pieces' box; colour: whether the denim test applies inside it
TROUSERS = {"female_casualsuit01": ((0.0, 0.73, 0.0, 0.60), True),
            "female_elegantsuit01": ((0.0, 0.78, 0.45, 1.0), False),       # the skirt
            "male_casualsuit01": ((0.33, 0.745, 0.0, 1.0), True),
            "male_casualsuit02": ((0.0, 0.76, 0.0, 0.61), True),
            "male_casualsuit03": ((0.0, 0.83, 0.20, 1.0), True),
            "male_casualsuit04": ((0.0, 0.75, 0.0, 0.64), True),
            "male_casualsuit05": ((0.0, 0.62, 0.0, 0.50), True),
            "male_casualsuit06": ((0.0, 0.76, 0.0, 0.60), True),
            "male_elegantsuit01": ((0.0, 1.0, 0.0, 1.0), False)}           # the suit: all of it
GROW = 6


def atlas(name):
    p = C / f"{name}_diffuse.png"
    return p if p.exists() else A / name / f"{name}_diffuse.png"


def mask(name):
    (u0, u1, v0, v1), colour = TROUSERS[name]
    im = Image.open(atlas(name)).convert("RGB")
    W, H = im.size
    a = np.asarray(im, np.float32) / 255.0
    yy, xx = np.mgrid[0:H, 0:W]
    u, v = (xx + 0.5) / W, 1.0 - (yy + 0.5) / H
    box = (u >= u0) & (u <= u1) & (v >= v0) & (v <= v1)
    if colour:
        mx, mn = a.max(2), a.min(2)
        s = np.where(mx > 1e-4, (mx - mn) / np.maximum(mx, 1e-4), 0.0)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        h = np.zeros_like(mx)
        d = np.maximum(mx - mn, 1e-6)
        h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60.0
        den = (h >= 180) & (h <= 245) & (s > 0.06) & (mx > 0.08)
        m = box & den
    else:
        m = box
    mi = Image.fromarray((m * 255).astype(np.uint8))
    # closed (the faded denim's few non-blue texels filled), grown a little past the pieces' edges, softened
    mi = mi.filter(ImageFilter.MaxFilter(2 * GROW + 1)).filter(ImageFilter.MinFilter(2 * GROW + 1))
    mi = mi.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5))
    mm = np.asarray(mi, np.float32) / 255.0 * box          # never outside the box
    return im, Image.fromarray((mm * 255).astype(np.uint8))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tiles = []
    for name in TROUSERS:
        im, mk = mask(name)
        mk.save(OUT / f"{name}_trousers.png")
        t = im.resize((400, 400))
        red = Image.new("RGB", t.size, (255, 0, 0))
        t = Image.composite(Image.blend(t, red, 0.55), t, mk.resize((400, 400)))
        tiles.append(t)
        print(name, im.size, f"{float(np.asarray(mk).mean() / 255):.3f} of the atlas")
    W = Image.new("RGB", (400 * 5, 800), (0, 0, 0))
    for i, t in enumerate(tiles):
        W.paste(t, ((i % 5) * 400, (i // 5) * 400))
    W.save(OUT / "masks.jpg", quality=85)


if __name__ == "__main__":
    main()
