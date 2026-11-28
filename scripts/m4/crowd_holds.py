"""M4 packed floor, part B3: named holds, a crop following each couple's joined hands, takes side by side with the
Blender frame (for the smears found by eye: decisions 48).
Usage: .venv/bin/python -I scripts/m4/crowd_holds.py --takes 45,44 --holds W02a:1699,E01a:1803 --out <jpg>"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "m4"))
sys.argv, _argv = sys.argv[:1], sys.argv
import crowd_take as CT  # noqa: E402
sys.argv = _argv
MC, CL = CT.MC, CT.CL
TD, TK = CT.TD, CT.TK


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--takes", default="45,44")
    ap.add_argument("--holds", required=True, help="couple:frame,... (each shown at frame-8, frame, frame+8)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--tile", type=int, default=150)
    a = ap.parse_args()
    _, fr = CT.window()
    seeds = [int(x) for x in a.takes.split(",")]
    vids = {s: CT.frames_of(TD / f"b_s{s}.mp4", len(fr)) for s in seeds}
    J = np.load(TD / "joints.npz")
    names = [str(x) for x in J["names"]]
    B = CL.BALL["cameras"][TK["camera"]]
    M = CL.cam_matrix(B)
    W, H = CT.CFG["size"]
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    pairs = dict(CT.couple_pairs(names))
    holds = [(h.split(":")[0], int(h.split(":")[1])) for h in a.holds.split(",")]
    cols = 1 + len(seeds)
    T = int(a.tile)
    im = Image.new("RGB", (3 * cols * T + 2 * 8, len(holds) * (T + 16)), (12, 12, 12))
    d = ImageDraw.Draw(im)
    for r, (cpl, f0) in enumerate(holds):
        lead_k = cpl if cpl.startswith("class:") else f"{cpl}:lead"
        fol_k = pairs[lead_k]
        for j, f in enumerate((f0 - 8, f0, f0 + 8)):
            k = min(max(f - fr[0], 0), len(fr) - 1)
            pa, pb = J[f"kp_{names.index(lead_k)}"][k], J[f"kp_{names.index(fol_k)}"][k]
            js = CT.joined(pa, pb, TK["dmap"]["hands_join_m"]) or [(pa[4] + pb[7]) / 2]
            px, z = MC.project(np.array(js[:1]), M, B["lens"], (W, H))
            rr = max(25, int(B["lens"] / 36 * W * 0.25 / z[0]))
            box = (int(px[0, 0]) - rr, int(px[0, 1]) - rr, int(px[0, 0]) + rr, int(px[0, 1]) + rr)
            x0 = j * (cols * T + 8)
            tiles = [Image.fromarray(vids[s][k]) for s in seeds] + [Image.open(TD / "final" / f"{fr[k]:04d}.png").convert("RGB")]
            for c, t in enumerate(tiles):
                im.paste(t.crop(box).resize((T, T)), (x0 + c * T, r * (T + 16) + 16))
            d.text((x0 + 3, r * (T + 16) + 1), f"{cpl} {fr[k]}: " + " | ".join(f"s{s}" for s in seeds) + " | Blender",
                   fill=(255, 225, 120), font=font)
    im.save(a.out, quality=88)
    print("->", a.out)


if __name__ == "__main__":
    main()
