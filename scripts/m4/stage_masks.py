"""M4 staged artifacts (decisions 37): masks and crops from the shot camera and the accepted joints (numpy, CPU).

- heads <shot> <frame>: the clones' heads (every visible dancer but the Follow) as soft white ellipses on black,
  1280x704 -> renders/m4/staged/<shot>/masks/heads_<frame>.png (for a masked FLUX.2 pass on the keyframe's clones)
- attn <shot> <weight>: per frame of the window, the dial's attention mask for the staged melt: 1 on the Follow's
  silhouette (the staged mask pass), on the clones' heads and on each joined pair of hands, `weight` elsewhere
  -> renders/m4/staged/<shot>/guides/attn_w<weight>.mp4
- faces <shot> <frame> <image> <out>: the clones' faces cropped from an image (a keyframe) side by side, the biggest
  first, for the check that they are one face.
Usage: .venv/bin/python -I scripts/m4/stage_masks.py heads S8.4 1676 | attn S8.4 0.25 | faces S8.4 1676 img out.jpg
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import m4_camera as MC  # noqa: E402

CFG = MC.CFG
ST = CFG["staged"]
import os  # noqa: E402
TAG = os.environ.get("STAGE_TAG", "")      # a staged version's folder suffix (v3: renders/m4/staged/<shot>_v3)


def sdir(sid):
    return ROOT / ST["out"] / (sid + (f"_{TAG}" if TAG else ""))
W, H = CFG["size"]
HEADPTS = [0, 14, 15, 16, 17]
LH, RH = slice(24, 45), slice(45, 66)


def heads(sh, k):
    """(cx, cy, rx, ry, name) per visible clone at window index k, biggest first."""
    out = []
    f = sh["C"]["lens"] / MC.SENSOR * W
    for n in sh["names"]:
        if n in sh["hidden"] or n == sh["fol"]:
            continue
        P = sh["kp"][n][k][HEADPTS].mean(0) + np.array([0.0, 0.0, 0.03])
        px, z = MC.project(P[None], sh["mats"][k], sh["C"]["lens"], (W, H))
        if z[0] <= 0.2:
            continue
        cx, cy = px[0]
        rx, ry = f * 0.12 / z[0], f * 0.16 / z[0]
        if -rx < cx < W + rx and -ry < cy < H + ry:
            out.append((float(cx), float(cy), float(rx), float(ry), n))
    return sorted(out, key=lambda h: -h[2])


def joined_hands(sh, k):
    """Pixel centres and radii of each joined pair of hands at window index k (hand centres under joined_m)."""
    out = []
    f = sh["C"]["lens"] / MC.SENSOR * W
    leads = [n for n in sh["names"] if n.startswith("lead") and n not in sh["hidden"]]
    fols = [n for n in sh["names"] if n.startswith("follow") and n not in sh["hidden"]]
    for ld in leads:
        for fo in fols:
            for a in (LH, RH):
                for b in (LH, RH):
                    p, q = sh["kp"][ld][k][a].mean(0), sh["kp"][fo][k][b].mean(0)
                    if np.linalg.norm(p - q) < ST["hands"]["joined_m"]:
                        px, z = MC.project(((p + q) / 2)[None], sh["mats"][k], sh["C"]["lens"], (W, H))
                        if z[0] > 0.2:
                            out.append((float(px[0, 0]), float(px[0, 1]), float(f * 0.13 / z[0])))
    return out


def ellipse_mask(items, soft=6):
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    for it in items:
        cx, cy, rx, ry = it[:4]
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
    return im.filter(ImageFilter.GaussianBlur(soft))


def cmd_heads(sid, frame):
    sh = MC.shot_camera(sid)
    k = sh["frames"].index(int(frame))
    hs = heads(sh, k)
    out = sdir(sid) / "masks" / f"heads_{int(frame):04d}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    ellipse_mask(hs).save(out)
    print(f"heads {sid} {frame}: {len(hs)} clones -> {out.relative_to(ROOT)}", json.dumps([h[4] for h in hs]))
    return out


def cmd_attn(sid, weight):
    w = float(weight)
    sh = MC.shot_camera(sid)
    sd = sdir(sid)
    tmp = sd / "guides" / f"_attn_w{w:.2f}"
    tmp.mkdir(parents=True, exist_ok=True)
    for k, f in enumerate(sh["frames"]):
        al = np.asarray(Image.open(sd / "guides" / "mask" / f"{f:04d}.png"))[..., 3].astype(np.float32) / 255
        hm = np.asarray(ellipse_mask(heads(sh, k))).astype(np.float32) / 255
        hands = [(x, y, r, r) for x, y, r in joined_hands(sh, k)]
        gm = np.asarray(ellipse_mask(hands, soft=4)).astype(np.float32) / 255
        v = np.maximum.reduce([al, hm, gm, np.full_like(al, w)])
        Image.fromarray((v * 255 + 0.5).astype(np.uint8)).convert("RGB").save(tmp / f"{f:04d}.png")
    out = sd / "guides" / f"attn_w{w:.2f}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(CFG["fps"]), "-start_number",
                    str(sh["frames"][0]), "-i", str(tmp / "%04d.png"), "-c:v", "libx264", "-crf", "8", "-pix_fmt",
                    "yuv444p", str(out)], check=True)
    for p in tmp.glob("*.png"):
        p.unlink()
    tmp.rmdir()
    print(f"attn {sid} w{w:.2f} -> {out.relative_to(ROOT)}")


def cmd_dmap(sid, frame):
    """The keyframe restyle's denoise map (DifferentialDiffusion reads a soft mask as local strength): 1 everywhere, the
    clones' heads at staged.dmap.heads and each joined pair of hands at staged.dmap.hands, so the Blender clones' one
    face and the fused shapes survive the restyle while the rest is redrawn."""
    D = ST["dmap"]
    sh = MC.shot_camera(sid)
    k = sh["frames"].index(int(frame))
    hm = np.asarray(ellipse_mask(heads(sh, k))).astype(np.float32) / 255
    hands = [(x, y, r, r) for x, y, r in joined_hands(sh, k)]
    gm = np.asarray(ellipse_mask(hands, soft=4)).astype(np.float32) / 255
    v = 1.0 - hm * (1.0 - D["heads"])
    v = np.minimum(v, 1.0 - gm * (1.0 - D["hands"]))
    out = sdir(sid) / "masks" / f"dmap_{int(frame):04d}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((v * 255 + 0.5).astype(np.uint8)).save(out)
    print(f"dmap {sid} {frame} -> {out.relative_to(ROOT)}")


def cmd_faces(sid, frame, img, out):
    sh = MC.shot_camera(sid)
    k = sh["frames"].index(int(frame))
    im = Image.open(img).convert("RGB")
    sx, sy = im.width / W, im.height / H
    tiles = []
    for cx, cy, rx, ry, n in heads(sh, k)[:8]:
        box = (int((cx - rx * 1.1) * sx), int((cy - ry * 1.1) * sy), int((cx + rx * 1.1) * sx), int((cy + ry * 1.1) * sy))
        if box[2] - box[0] < 8:
            continue
        tiles.append((n, im.crop(box).resize((160, 210))))
    sheet = Image.new("RGB", (160 * max(1, len(tiles)), 230), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    for i, (n, t) in enumerate(tiles):
        sheet.paste(t, (i * 160, 20))
        d.text((i * 160 + 4, 4), n, fill=(230, 230, 230))
    sheet.save(out)
    print(f"faces {sid} {frame}: {[n for n, _ in tiles]} -> {out}")


def cmd_donor(sid, frame, img, out):
    """The largest clone's face cropped from a restyled keyframe (1.3 x its head box), 512 px tall: the head pass's
    reference, the one face every clone head is redrawn as."""
    sh = MC.shot_camera(sid)
    k = sh["frames"].index(int(frame))
    cx, cy, rx, ry, n = heads(sh, k)[0]
    im = Image.open(img).convert("RGB")
    box = (int(cx - rx * 1.3), int(cy - ry * 1.3), int(cx + rx * 1.3), int(cy + ry * 1.3))
    box = (max(0, box[0]), max(0, box[1]), min(im.width, box[2]), min(im.height, box[3]))   # no black margins
    c = im.crop(box)
    c = c.resize((int(512 * c.width / c.height), 512), Image.LANCZOS)
    c.save(out)
    print(f"donor face {sid} {frame}: {n}, box {box} -> {out}")


if __name__ == "__main__":
    cmd, *args = sys.argv[1:]
    {"heads": cmd_heads, "attn": cmd_attn, "faces": cmd_faces, "dmap": cmd_dmap, "donor": cmd_donor}[cmd](*args)
