"""The thumbnail options (config/thumbnails.json; human interventions 166): each drawn on the film's own frame -> renders/thumbnails/<id>.jpg (1280 x 720), and sheet.png: all of them, each with itself at the size of a phone's list beside it.
  .venv/bin/python scripts/thumbnails.py [id ...]"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent / "m5"))
import look_edit as E  # noqa: E402

X, ROOT = E.X, E.ROOT
C = json.loads((ROOT / "config/thumbnails.json").read_text())
OUT, W, H = ROOT / "renders/thumbnails", 1280, 720
IVORY, MINT = (246, 241, 231), (138, 243, 225)


def frame(f):
    """the film's picture at a song frame, 1920 x 1080, as scripts/m5/look_edit.py finds it"""
    S = next(S for S in X.A["slices"].values() if isinstance(S, dict) and S["frames"][0] <= f <= S["frames"][1])
    order = [(q, *X.shot_range(q)) for q in S["shots"]]
    over = {g: i for q, *_ in order for g, i in X.over_inserts(q).items()}
    q = next((i for i, (u, v) in E.LOOK_INS.items() if u <= f <= v and (E.FIN / i / f"{f:04d}.png").exists()), None) or over.get(f) or next(q for q, u, v in order if u <= f <= v)
    return E.picture(q, f)[0]


def base(f, gain=1.0, gamma=1.0, crop=(0, 0, 1), size=(W, H)):
    im = frame(f)
    x, y, w = int(crop[0] * 1920), int(crop[1] * 1080), int(crop[2] * 1920)
    h = round(w * size[1] / size[0])
    y = min(y, 1080 - h) if h <= 1080 else 0
    im = cv2.resize(im[y:y + h, x:x + w], size, interpolation=cv2.INTER_AREA if w >= size[0] else cv2.INTER_LANCZOS4).astype(np.float32) / 255
    im = np.clip(im, 0, 1) ** gamma * gain
    im = np.where(im > .75, .75 + .25 * np.tanh((im - .75) / .25), im)                      # (the lamps don't burn out)
    return Image.fromarray(cv2.cvtColor((im * 255 + .5).astype(np.uint8), cv2.COLOR_BGR2RGB))


def one(k, t):
    if "split" in t:
        im = Image.new("RGB", (W, H))
        for i, (f, g, c) in enumerate(t["split"]):
            im.paste(base(f, g, 1.0, c, (W // 2, H)), (i * W // 2, 0))
    else:
        im = base(t["frame"], t.get("gain", 1), t.get("gamma", 1), t.get("crop", (0, 0, 1)))
    if "shade" in t:
        side, part, dark = t["shade"]
        yy, xx = np.mgrid[:H, :W] / np.array([H, W])[:, None, None]
        d = {"bottom": 1 - yy, "top": yy, "left": xx, "right": 1 - xx}[side]
        im = Image.fromarray((np.asarray(im) * (1 - dark * np.clip(1 - d / part, 0, 1) ** .8)[..., None]).astype(np.uint8))
    for w in t.get("words", []):
        ft = ImageFont.truetype(str(ROOT / "remotion/public/fonts/Jost-VF.ttf"), w["size"])
        ft.set_variation_by_axes([700])
        glow, ink = Image.new("L", (W, H), 0), Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for i, s in enumerate(w["text"]):
            p = (w["at"][0], w["at"][1] + i * w["size"] * .98)
            a = {"l": "la", "m": "ma", "r": "ra"}[w.get("anchor", "l")]
            ImageDraw.Draw(glow).text(p, s, font=ft, fill=255, anchor=a, stroke_width=8)
            ImageDraw.Draw(ink).text(p, s, font=ft, fill=MINT if i in w.get("mint", []) else IVORY, anchor=a)
        g = np.clip(np.asarray(glow.filter(ImageFilter.GaussianBlur(11)), np.float32) / 255 * 1.25, 0, 1)[..., None] * .8
        im = Image.fromarray((np.asarray(im) * (1 - g)).astype(np.uint8))
        im.paste(ink, (0, 0), ink)
    im.save(OUT / f"{k}.jpg", quality=92, subsampling=0)
    return im


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    T = C["thumbs"]
    for k in sys.argv[1:] or T:
        one(k, T[k])
    ft = ImageFont.truetype(str(ROOT / "remotion/public/fonts/Jost-VF.ttf"), 26)
    n, cw, ch = 3, 850, 408
    S = Image.new("RGB", (n * cw, -(-len(T) // n) * ch), (24, 22, 21))
    for i, k in enumerate(T):
        im, x, y = Image.open(OUT / f"{k}.jpg"), i % n * cw, i // n * ch
        S.paste(im.resize((640, 360), Image.LANCZOS), (x + 10, y + 38))
        S.paste(im.resize((168, 94), Image.LANCZOS), (x + 662, y + 38))
        ImageDraw.Draw(S).text((x + 12, y + 2), k, font=ft, fill=IVORY)
    S.save(OUT / "sheet.png")
    print("THUMBNAILS", len(T), OUT / "sheet.png")
