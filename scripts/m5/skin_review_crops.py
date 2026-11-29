# Lead agent's review (production log 66): crops of each dark-skinned class dancer, Blender | takes, cut round the head
# from the whole-person ID render. Usage: skin_review_crops.py <out.jpg> <shot> <take,take,...> <who,who,...>
import json, sys, subprocess
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path("/home/antiai-aiclub/Projects/sugar-push")
OUT = Path(sys.argv[1])
shot = sys.argv[2]; takes = sys.argv[3].split(","); who_list = sys.argv[4].split(",")
SD = ROOT / "renders/m5/skin/shots" / shot
M = json.loads((SD / "people_ids/ids.json").read_text())
codes = {v["who"]: (int(k), v["rgb"]) for k, v in M["codes"].items()}
idf = sorted(int(p.stem) for p in (SD / "people_ids").glob("*.png"))
f0 = int(sorted((SD / "final").glob("*.png"))[0].stem)
def frames(take):
    p = SD / f"b_{take}.mp4"
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, 704, 1280, 3)
TK = {t: frames(t) for t in takes}
rows = []
for who in who_list:
    code, rgb = codes[who]
    picks = []
    for f in idf:
        im = np.asarray(Image.open(SD / "people_ids" / f"{f:04d}.png").convert("RGB")).astype(int)
        m = (np.abs(im - np.array(rgb)).max(-1) <= 3)
        if m.sum() < 400: continue
        ys, xs = np.nonzero(m)
        # the head: top 22% of the person's height
        y0, y1 = ys.min(), ys.max(); h = y1 - y0
        top = ys < y0 + 0.30 * h
        cx = int(np.median(xs[top])); cy = int(y0 + 0.13 * h)
        picks.append((f, cx, cy, h))
    if not picks: continue
    sel = [picks[i] for i in np.linspace(0, len(picks) - 1, min(5, len(picks))).astype(int)]
    for f, cx, cy, h in sel:
        r = max(48, int(0.22 * h))
        tiles = []
        bl = Image.open(SD / "final" / f"{f:04d}.png").convert("RGB")
        W, H = bl.size
        sx, sy = 1280 / W, 704 / H
        box = (cx - r, cy - r, cx + r, cy + r)
        tiles.append(bl.resize((1280, 704)).crop(tuple(int(v) for v in (box[0]*sx, box[1]*sy, box[2]*sx, box[3]*sy))).resize((200, 200)))
        for t in takes:
            fr = TK[t][f - f0]
            tiles.append(Image.fromarray(fr).crop(tuple(int(v) for v in (box[0]*sx, box[1]*sy, box[2]*sx, box[3]*sy))).resize((200, 200)))
        row = Image.new("RGB", (200 * len(tiles) + 160, 200), (20, 20, 20))
        d = ImageDraw.Draw(row); d.text((5, 5), f"{shot} {who}\nf{f}", fill=(255, 255, 0))
        for i, t in enumerate(tiles): row.paste(t, (160 + 200 * i, 0))
        rows.append(row)
hdr = Image.new("RGB", (rows[0].width, 20), (0, 0, 0)); d = ImageDraw.Draw(hdr)
for i, n in enumerate(["blender"] + takes): d.text((165 + 200 * i, 4), n, fill=(255, 255, 255))
sheet = Image.new("RGB", (rows[0].width, 20 + 200 * len(rows)))
sheet.paste(hdr, (0, 0))
for i, r in enumerate(rows): sheet.paste(r, (0, 20 + 200 * i))
sheet.save(OUT, quality=88); print(OUT, sheet.size)
