"""M5 crowd recast (decisions 86, proposal 175): the review sheets from blender/m5_crowd_dress.py's renders.

  lineup  -> review/m5_crowd_cast.jpg: every crowd dancer as recast, front views in rows of ten couples (lead then follow),
             each labelled with slot, role, sex, age band, skin and figure (a new person's figure starred, a changed
             figure's old one after the arrow)
  faces   -> review/m5_crowd_cast_faces.jpg: every figure the recast uses, head front and 35 degrees, labelled with its
             years, race, band and skin (the eye check's sheet)
  dressed -> review/m5_crowd_dressed_S1.2.jpg (three frames and a 2x crop of the near crowd) and
             renders/m5/crowd_cast/S1.2/m5_crowd_dressed_S1.2.mp4 (the frames at 30 fps)
Usage: .venv/bin/python -I scripts/m5/crowd_cast_sheets.py lineup|faces|dressed [shot]
"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
CC = json.loads((ROOT / "config" / "m5_crowd_cast.json").read_text())
OUT = ROOT / "renders" / "m5" / "crowd_cast"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BAND_COL = {"young": (40, 120, 60), "middleage": (60, 80, 150), "old": (130, 70, 40)}


def font(sz, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, sz)


def lineup():
    meta = json.loads((OUT / "lineup" / "lineup.json").read_text())
    rows = CC["dancers"]
    per, n_rows = meta["per_row"], meta["rows"]
    W = meta["px_w"]
    cw = W / per
    lab_h = 74
    ims = [Image.open(OUT / "lineup" / f"row{r}.png").convert("RGB") for r in range(n_rows)]
    H0 = ims[0].height
    head = 70
    sheet = Image.new("RGB", (W, head + n_rows * (H0 + lab_h)), (245, 245, 245))
    d = ImageDraw.Draw(sheet)
    c = CC["counts"]
    title = (f"M5 crowd recast: {len(rows)} dancers, roles, sex and solve bodies kept. Bands after: "
             f"{c['bands_after']}; skin after: {c['skin_after']}. Before: {c['before']}. "
             f"* a new person (figs 54-75), -> the figure it replaces.")
    d.text((10, 8), title, fill=(0, 0, 0), font=font(20, True))
    d.text((10, 38), "Each cell: slot and role (L lead, F follow), sex; age band (years) and skin; figure. Rows of ten couples, "
           "lead then follow, in slot order; front views at the dressing's height and proportions.", fill=(40, 40, 40), font=font(18))
    f1, f2 = font(15, True), font(14)
    for r, im in enumerate(ims):
        y0 = head + r * (H0 + lab_h)
        sheet.paste(im, (0, y0))
        for n in meta["order"]:
            rr, cc, x = meta["cells"][n]
            if rr != r:
                continue
            R = rows[n]
            x0 = int(cc * cw) + 4
            yl = y0 + H0 + 2
            d.text((x0, yl), f"{R['slot']} {'L' if R['role'] == 'lead' else 'F'} {R['sex']}", fill=(0, 0, 0), font=f1)
            band = {"middleage": "middle"}.get(R["band"], R["band"])
            d.text((x0, yl + 19), f"{band} ({R['years']}) {R['skin']}", fill=BAND_COL[R["band"]], font=f2)
            was = R["was"]["fig"]
            d.text((x0, yl + 37), f"fig {R['fig']}{'*' if R['new_person'] else ''}"
                   + (f" <- {was}" if was != R["fig"] else " (kept)"), fill=(60, 60, 60), font=f2)
            d.text((x0, yl + 54), f"{R['method']} {R['limb_dev']:.3f}", fill=(110, 110, 110), font=font(12))
    dst = ROOT / "review" / "m5_crowd_cast.jpg"
    sheet.save(dst, quality=82, optimize=True)
    print(dst, sheet.size)


def faces():
    used = {}
    for r in CC["dancers"].values():
        used.setdefault(r["fig"], []).append(r)
    figs = [f for f in json.loads((OUT / "faces" / "faces.json").read_text())["figs"] if f in used]
    tw, th = 360, 420
    per = 8                      # figures per row (two views each)
    n_r = (len(figs) + per - 1) // per
    lab = 44
    sheet = Image.new("RGB", (per * 2 * tw // 2, 60 + n_r * (th // 2 + lab)), (245, 245, 245))
    d = ImageDraw.Draw(sheet)
    d.text((10, 10), "M5 crowd recast: every figure the recast uses, head front and 35 degrees (the eye check: nobody "
           "reads as a child, no likeness to a real person). * new person. Left out after it: figs "
           + ", ".join(str(f) for f in CC["rules"].get("exclude_eye_check", [])) + ".", fill=(0, 0, 0), font=font(18, True))
    for i, f in enumerate(figs):
        r, c = divmod(i, per)
        x0, y0 = c * tw, 60 + r * (th // 2 + lab)
        for k, v in enumerate(("front", "q")):
            im = Image.open(OUT / "faces" / f"fig{f:02d}_{v}.png").convert("RGB").resize((tw // 2, th // 2))
            sheet.paste(im, (x0 + k * tw // 2, y0))
        R = used[f][0]
        sp = CC["new_people"].get(str(f))
        race = sp["race"] if sp else R["race"]
        d.text((x0 + 4, y0 + th // 2 + 2), f"fig {f}{'*' if R['new_person'] else ''}  {R['sex']}  {R['years']} y  x{len(used[f])}",
               fill=(0, 0, 0), font=font(15, True))
        d.text((x0 + 4, y0 + th // 2 + 22), f"{race}, {R['band']}, {R['skin']}", fill=BAND_COL[R["band"]], font=font(14))
    dst = ROOT / "review" / "m5_crowd_cast_faces.jpg"
    sheet.save(dst, quality=85, optimize=True)
    print(dst, sheet.size)


def dressed(shot="S1.2"):
    od = OUT / shot
    fr = sorted((od / "final").glob("*.png"))
    ck = json.loads((od / "checks.json").read_text())
    picks = [fr[0], fr[len(fr) // 2], fr[-1]]
    ims = [Image.open(p).convert("RGB") for p in picks]
    w, h = ims[0].size
    crop_box = (int(w * 0.30), int(h * 0.50), int(w * 0.80), int(h * 1.0))     # the near floor, 2x
    crop = ims[1].crop(crop_box).resize(((crop_box[2] - crop_box[0]) * 2, (crop_box[3] - crop_box[1]) * 2), Image.LANCZOS)
    top = 64
    sheet = Image.new("RGB", (w * 3, top + h + 24 + crop.height + 10), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    feet, hands, cl = ck["feet"], ck["hands"], ck["clearance"]["dressed"]
    d.text((10, 6), f"{shot}: the recast crowd dressed on the solved motion (frames {ck['frames'][0]}-{ck['frames'][1]}, Eevee "
           f"{w}x{h}); the class at its start pose, dressed as M5 casts it.", fill=(255, 255, 255), font=font(17, True))
    d.text((10, 32), f"feet: {feet['stances']} stances, added slide max {feet['max_added_slide_cm']} cm, off the floor max "
           f"{feet['max_off_floor_cm']} cm; joined hands: {hands['joined_pairs']} pairings, max {hands['max_dressed_cm']} cm apart "
           f"({hands['max_added_cm']} cm over the solve's); bodies through bodies across couples: {cl['pairs_under_2cm']} pairs "
           f"(as solved: {ck['clearance']['as_solved']['pairs_under_2cm']})", fill=(220, 220, 220), font=font(15))
    for i, (p, im) in enumerate(zip(picks, ims)):
        sheet.paste(im, (i * w, top))
        d.text((i * w + 6, top + h + 3), f"frame {p.stem}", fill=(255, 255, 255), font=font(15))
    sheet.paste(crop, (0, top + h + 24))
    d.text((6, top + h + 28), f"frame {picks[1].stem}, the near floor at 2x", fill=(255, 255, 255), font=font(15))
    box2 = (int(w * 0.55), int(h * 0.40), int(w * 1.0), int(h * 0.90))                   # the east column, 2x
    crop2 = ims[2].crop(box2).resize(((box2[2] - box2[0]) * 2, (box2[3] - box2[1]) * 2), Image.LANCZOS)
    sheet.paste(crop2, (crop.width + 10, top + h + 24))
    d.text((crop.width + 16, top + h + 28), f"frame {picks[2].stem}, the east column at 2x", fill=(255, 255, 255), font=font(15))
    dst = ROOT / "review" / f"m5_crowd_dressed_{shot}.jpg"
    sheet.save(dst, quality=85, optimize=True)
    mp4 = od / f"m5_crowd_dressed_{shot}.mp4"
    first = int(fr[0].stem)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-start_number", str(first), "-i",
                    str(od / "final" / "%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", str(mp4)], check=True)
    print(dst, sheet.size, mp4)


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "dressed":
        dressed(*(sys.argv[2:3] or ["S1.2"]))
    else:
        {"lineup": lineup, "faces": faces}[what]()
