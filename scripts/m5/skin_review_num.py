# Lead agent's review (production log 66): a coarse, independent skin number per dark-skinned dancer: the median L*
# and ITA of skin-coloured pixels (r > g > b) in the head box (the top 18% of the person's ID mask, widened 20% a
# side): in Blender the person's own pixels, in the take the whole box (route (b) moves people). Per sampled frame.
# Usage: skin_review_num.py <shot> <take,take,...> <who,who,...>
import json, sys, subprocess
import numpy as np
from pathlib import Path
from PIL import Image
ROOT = Path("/home/antiai-aiclub/Projects/sugar-push")
shot = sys.argv[1]; takes = sys.argv[2].split(","); who_list = sys.argv[3].split(",")
SD = ROOT / "renders/m5/skin/shots" / shot
M = json.loads((SD / "people_ids/ids.json").read_text())
codes = {v["who"]: v["rgb"] for v in M["codes"].values()}
f0 = int(sorted((SD / "final").glob("*.png"))[0].stem)
def lab(rgb):
    c = rgb / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    X = c @ np.array([0.4124, 0.2126, 0.0193]); Y = c @ np.array([0.3576, 0.7152, 0.1192]); Z = c @ np.array([0.1805, 0.0722, 0.9505])
    X, Y, Z = X / 0.9505, Y, Z / 1.089
    f = lambda t: np.where(t > 0.008856, np.cbrt(t), 7.787 * t + 16 / 116)
    L = 116 * f(Y) - 16; b = 200 * (f(Y) - f(Z))
    return L, b
def frames(take):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(SD / f"b_{take}.mp4"), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, 704, 1280, 3)
TK = {t: frames(t) for t in takes}
def skin_stat(img):
    a = img.reshape(-1, 3).astype(float)
    r, g, b = a[:, 0], a[:, 1], a[:, 2]
    m = (r > g) & (g > b) & (r - b > 12) & (r > 25) & (r - g < 90)
    if m.sum() < 30: return None
    L, bb = lab(a[m]);  ita = np.degrees(np.arctan2(L - 50, bb))
    return float(np.median(L)), float(np.median(ita)), int(m.sum())
for who in who_list:
    rgb = np.array(codes[who]); res = {t: [] for t in ["blender"] + takes}
    for p in sorted((SD / "people_ids").glob("*.png")):
        f = int(p.stem)
        im = np.asarray(Image.open(p).convert("RGB")).astype(int)
        m = np.abs(im - rgb).max(-1) <= 3
        if m.sum() < 400: continue
        ys, xs = np.nonzero(m); y0, y1 = ys.min(), ys.max(); h = y1 - y0
        top = ys < y0 + 0.18 * h
        if top.sum() < 50: continue
        x0, x1 = np.percentile(xs[top], [2, 98]); yb = y0 + 0.18 * h
        w = (x1 - x0) * 0.2
        box = (int(max(0, x0 - w)), int(max(0, y0 - 0.03 * h)), int(min(1279, x1 + w)), int(min(703, yb)))
        bl = np.asarray(Image.open(SD / "final" / f"{f:04d}.png").convert("RGB"))
        # Blender: only this person's pixels; takes: the whole box (the take may move people)
        sub = bl[box[1]:box[3], box[0]:box[2]][m[box[1]:box[3], box[0]:box[2]]]
        s = skin_stat(sub.reshape(-1, 1, 3))
        if s: res["blender"].append(s[:2])
        for t in takes:
            s = skin_stat(TK[t][f - f0][box[1]:box[3], box[0]:box[2]])
            if s: res[t].append(s[:2])
    line = f"{shot} {who:8s}"
    for t, v in res.items():
        if v:
            a = np.array(v); line += f" | {t}: L* {np.median(a[:,0]):5.1f} ITA {np.median(a[:,1]):6.1f} (n{len(a)})"
    print(line)
