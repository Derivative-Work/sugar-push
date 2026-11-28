"""M5 casting, part 1 (decisions 68): the class recast proposal's sheets and the in-view check (config/m5_cast.json;
the Blender side is blender/m5_cast.py).

Jobs:
- views: per camera (S2.2, S6.3, S8.4 from their shot cameras; wide_entrance and balcony_28b over S1.2's frames), the
  dark-skinned class dancers from the skin ID render (renders/m5/cast/<camera>/skin, every 4th frame): each one's
  visible skin, their skin with everyone else hidden (skin_dark/) and so their occlusion, their bones' box and whether
  the frame cuts them (their head's middle outside it or under 60% of their width inside; a mid shot's cut legs and crown
  don't count),
  and whether they are clearly in view: not cut, at least MIN_H px tall,
  occlusion at most MAX_OCC, at least MIN_SKIN px of skin and their face showing. -> renders/m5/cast/views.json; a still
  per camera at the final frame (every 8th) with the most dark-skinned dancers clearly in view, each marked
  -> renders/m5/cast/<camera>/marked.jpg, review/m5_cast_views.jpg (the five, one sheet).
- sheet: the casting sheet, each lane's lead and follow as now and as proposed (renders/m5/cast/lineup, the same
  frame and pose), with the figure numbers, the donor, the partner and the skin -> review/m5_cast.jpg.
Usage: .venv/bin/python -I scripts/m5/cast_check.py views|sheet
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
CAST = json.loads((ROOT / "config" / "m5_cast.json").read_text())
OUT = ROOT / "renders" / "m5" / "cast"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
CAMS = ["S2.2", "S6.3", "S8.4", "wide_entrance", "balcony_28b"]
MIN_H, MAX_OCC, MIN_SKIN, MIN_FACE = 60, 0.3, 60, 8


def decode(png, meta):
    """The ID render's person map (as scripts/m4/crowd_take.py skin_ids)."""
    from PIL import Image
    im = np.asarray(Image.open(png).convert("RGB")).astype(np.int16)
    q = im // 16
    near = (np.abs(im - (q * 16 + 8)).max(-1) <= 3) & (im.max(-1) >= 4)
    code = (q[..., 0].astype(np.int32) << 8) | (q[..., 1].astype(np.int32) << 4) | q[..., 2].astype(np.int32)
    ok = near & np.isin(code, [int(i) for i in meta["codes"]])
    ids = np.zeros(im.shape[:2], np.int32)
    ids[ok] = code[ok]
    return ids


def dark():
    return {n: r for n, r in CAST["dancers"].items() if r.get("skin") == "dark"}


def label(n):
    r = CAST["dancers"][n]
    who = r["partner"].split(":")[0].split(" (")[0] if r.get("partner") else n
    fig = f"fig {r['fig']}" + (f" -> {r['donor']}" if r.get("donor") is not None else "")
    return f"{n}, {who}, {fig}"


def job_views(a):
    import cv2
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(FONT, 16)
    D = dark()
    res = {}
    stills = []
    for cam in CAMS:
        base = OUT / cam
        if not (base / "skin" / "skin.json").exists():
            print(cam, "not rendered")
            continue
        M = json.loads((base / "skin" / "skin.json").read_text())
        Md = json.loads((base / "skin_dark" / "dark_ids.json").read_text())
        W, H = M["size"]
        inv = {v["who"]: k for k, v in M["codes"].items()}
        per = {}
        for fs in sorted(M["frames"], key=int):
            f = int(fs)
            ids = decode(base / "skin" / f"{f:04d}.png", M)
            idd = decode(base / "skin_dark" / f"dark_{f:04d}.png", Md)
            row = {}
            for n in D:
                k = inv.get(n)
                b = M["frames"][fs].get(k) if k else None
                if not b or len(b) < 4:
                    row[n] = None
                    continue
                x0, y0, x1, y1 = b[:4]
                # not cut by the frame: the head inside it and most of the body's width (a mid shot cuts the legs)
                hx, hy, hr = b[4:7] if len(b) >= 7 else ((x0 + x1) / 2, y0, 0)
                head_in = 0 <= hx <= W and 0 <= hy <= H          # the head bone's middle (the face is checked below)
                wx = (min(x1, W) - max(x0, 0)) / max(x1 - x0, 1)
                inside = bool(head_in and wx >= 0.6)
                vis = (ids == int(k))
                px, po = int(vis.sum()), int((idd == int(k)).sum())
                face = 0
                if len(b) >= 7:
                    disc = np.zeros((H, W), np.uint8)
                    cv2.circle(disc, (int(round(b[4])), int(round(b[5]))), max(2, int(round(b[6]))), 1, -1)
                    face = int((vis & (disc > 0)).sum())
                occ = round(1 - px / po, 3) if po else None
                clear = bool(inside and y1 - y0 >= MIN_H and po and occ <= MAX_OCC and px >= MIN_SKIN and face >= MIN_FACE)
                row[n] = {"box": [round(v) for v in b[:4]], "h": round(y1 - y0), "inside": inside, "skin_px": px,
                          "skin_alone_px": po, "occ": occ, "face_px": face, "clear": clear}
            per[f] = row
        frames = sorted(per)
        n_clear = {f: [n for n, v in per[f].items() if v and v["clear"]] for f in frames}
        share = round(sum(1 for f in frames if n_clear[f]) / len(frames), 3)
        best_by = {n: max(frames, key=lambda f: (per[f][n] or {}).get("clear", False) * 1e6 +
                          ((per[f][n] or {}).get("skin_px", 0)))
                   for n in D}
        finals = sorted(int(p.stem) for p in (base / "final").glob("*.png"))
        fbest = max(finals, key=lambda f: (len(n_clear.get(f, [])),
                                            sum((per.get(f, {}).get(n) or {}).get("skin_px", 0) for n in n_clear.get(f, []))))
        res[cam] = {"frames_checked": len(frames), "share_with_a_dark_dancer_clearly_in_view": share,
                    "dark_dancers_ever_clear": sorted({n for f in frames for n in n_clear[f]}),
                    "per_dancer": {n: {"frames_clear": sum(1 for f in frames if (per[f][n] or {}).get("clear")),
                                       "frames_in_frame": sum(1 for f in frames if (per[f][n] or {}).get("inside")),
                                       "best": per[best_by[n]][n], "best_frame": best_by[n]} for n in D},
                    "marked_frame": fbest, "at_marked": per.get(fbest), "per_frame": {str(f): per[f] for f in frames}}
        im = Image.open(base / "final" / f"{fbest:04d}.png").convert("RGB")
        d = ImageDraw.Draw(im)
        for n, v in (per.get(fbest) or {}).items():
            if not v or not (v["skin_px"] > 0):
                continue
            col = (60, 255, 120) if v["clear"] else (255, 190, 60)
            x0, y0, x1, y1 = v["box"]
            d.rectangle((x0 - 6, y0 - 6, x1 + 6, y1 + 6), outline=col, width=3)
            t = f"{label(n)}" + ("" if v["clear"] else f" (occ {v['occ']}, {'cut' if not v['inside'] else 'small/hidden'})")
            d.text((max(0, x0 - 6), max(0, y0 - 26)), t, fill=col, font=font, stroke_width=2, stroke_fill=(0, 0, 0))
        d.text((10, H - 30), f"{cam}, frame {fbest}: dark-skinned class dancers clearly in view (green) {len(n_clear.get(fbest, []))}; "
                             f"a dark dancer clearly in view at {share:.0%} of {len(frames)} frames checked",
               fill=(255, 255, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0))
        im.save(base / "marked.jpg", quality=90)
        stills.append((cam, im))
        print(cam, "share", share, "ever clear", res[cam]["dark_dancers_ever_clear"], "marked", fbest, n_clear.get(fbest))
    (OUT / "views.json").write_text(json.dumps(res, indent=1))
    if stills:
        from PIL import Image as I_
        tw, th = 960, 528
        sh = I_.new("RGB", (2 * tw, ((len(stills) + 1) // 2) * th), (16, 16, 16))
        for i, (cam, im) in enumerate(stills):
            sh.paste(im.resize((tw, th), I_.LANCZOS), ((i % 2) * tw, (i // 2) * th))
        p = ROOT / "review" / "m5_cast_views.jpg"
        sh.save(p, quality=86)
        print("->", p.relative_to(ROOT), f"{p.stat().st_size / 1e6:.2f} MB")


def job_sheet(a):
    """Two lanes a row; per lane its lead and follow, each now | as proposed, the captions under the images."""
    from PIL import Image, ImageDraw, ImageFont
    f1 = ImageFont.truetype(FONT, 16)
    f2 = ImageFont.truetype(FONT, 13)
    L = OUT / "lineup"
    info = json.loads((L / "lineup.json").read_text())
    tw, th = 170, 306
    lanes = sorted({r["lane"] for r in CAST["dancers"].values() if "lane" in r})
    blocks = [(f"lead{i}", f"follow{i}") for i in lanes] + [("instructor", None)]
    bw, bh = 4 * tw + 30, 56 + th + 52
    head = 40
    cols = 2
    sh = Image.new("RGB", (cols * bw, head + ((len(blocks) + cols - 1) // cols) * bh), (18, 18, 18))
    d = ImageDraw.Draw(sh)
    C = CAST["counts"]
    d.text((8, 8), f"M5 casting, part 1 (proposal): now | as proposed, frame {info['frame']}, the same pose (bodies and dance "
                   f"unchanged). Dark-skinned: {C['dark_now']} of 14 now, {C['dark_proposed']} proposed ({C['dark_leads']} "
                   f"leads, {C['dark_follows']} follows)", fill=(255, 225, 120), font=f1)
    for b, pair in enumerate(blocks):
        x0, y0 = (b % cols) * bw, head + (b // cols) * bh
        R0 = CAST["dancers"][pair[0]]
        lane = f"lane {R0['lane']}" if "lane" in R0 else "the instructor"
        d.text((x0 + 6, y0 + 4), f"{lane}: {pair[0]}" + (f" | {pair[1]}" if pair[1] else ""), fill=(235, 235, 235), font=f1)
        d.text((x0 + 6, y0 + 26), R0.get("partner", "the instructor (unchanged)")[:100], fill=(190, 190, 190), font=f2)
        for c, n in enumerate(pair):
            if n is None:
                continue
            R = CAST["dancers"][n]
            for k, which in enumerate(("now", "new")):
                changed = which == "new" and R.get("donor") is not None
                src = L / ("new" if changed else "now") / f"{n}.png"
                x = x0 + (2 * c + k) * tw + (14 if c else 0)
                sh.paste(Image.open(src).convert("RGB").resize((tw, th), Image.LANCZOS), (x, y0 + 50))
                if which == "now":
                    t1, t2 = f"now: fig {R['fig']}", f"{R['skin_now']}"
                elif changed:
                    t1, t2 = f"dressed as fig {R['donor']}", f"{R['skin']}, {R['fit']['dev'] * 100:.1f}% {R['fit']['worst']}"
                else:
                    t1, t2 = "unchanged", R["skin"]
                col = (120, 255, 160) if changed else (230, 230, 230)
                d.text((x + 4, y0 + 52 + th), t1, fill=col, font=f2)
                d.text((x + 4, y0 + 68 + th), t2, fill=col, font=f2)
    p = ROOT / "review" / "m5_cast.jpg"
    sh.save(p, quality=88)
    print("->", p.relative_to(ROOT), sh.size, f"{p.stat().st_size / 1e6:.2f} MB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job", choices=["views", "sheet"])
    a = ap.parse_args()
    {"views": job_views, "sheet": job_sheet}[a.job](a)


if __name__ == "__main__":
    main()
