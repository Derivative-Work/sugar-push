"""M5 skin tone under route (b), part 1 (decisions 72): the fixed skin check (scripts/m4/crowd_take.py skincheck v2:
the shift against the room's grade, reported absolute too, and the order of tones) recalibrated on the takes whose
verdict is known, old numbers against new.

The takes (each against the Blender frames and the ID render it was checked on before):
- part B4's b_s48 (5 dark faces lightened, confirmed by eye: must still be flagged) and part B3's b_s46 (none: must pass);
- part B5's b_s50 and b_s50p (the man by the wall a shade lighter by eye; b_s50p is decisions 52's decision aid);
- the crowd research's best take, WL45i_1720_1784_k73_s77_cr (most dark-skinned dancers drawn light by eye: their faces
  must be flagged), against the bed's camera-real frames, with the bed's whole-person ID render as the room mask;
- the M4 gate's nine takes (scripts/m4/gate_check.py takes(): passed by eye, no skin tone changed; a new flag must be
  right by eye or it is the check's error).
Jobs:
- run: the v2 check on each -> renders/m5/skin/recal/<take>.json/.jpg; summary.json (old flags, new flags, per face old
  against new)
- sheet: review/m5_skin_recal.jpg (per take: every face flagged by either version, and on b_s48 and WL45i every
  dark-skinned face; the old median-face shift, the new shift both ways, against the grade and absolute, the order and
  drawn light; Blender | take at the four samples with the largest new shift); each take's block also as
  renders/m5/skin/recal/sheet_<take>.jpg
Usage: .venv/bin/python -I scripts/m5/skin_recal.py run|sheet [--only <take>,...]
"""
import argparse
import contextlib
import io
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "m4"))
import crowd_take as CT  # noqa: E402
import gate_check as GC  # noqa: E402

OUT = ROOT / "renders" / "m5" / "skin" / "recal"
CR = ROOT / "renders" / "m4" / "crowd"
BED = ROOT / "renders" / "m5" / "crowd" / "bed"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def chorus(d):
    return json.loads((d / "layout.json").read_text())["window"]["chorus"]


def takes():
    """(name, take, Blender frames, base (skin/ in it), frames, old JSON, people_dir, layout, the known verdict)."""
    T = []
    for s, d, why in ((48, "take_b4", "5 dark faces lightened (part B4/B5, by eye): must flag"),
                      (46, "take", "none (part B5): must pass"),
                      (50, "take_b4", "the man by the wall lighter and another man; a seated man's scalp darker (part B5)"),
                      ("50p", "take_b4", "the man by the wall a shade lighter by eye (decisions 52)")):
        D = CR / d
        T.append((f"S1.2c_b_s{s}", D / f"b_s{s}.mp4", D / "final", D, chorus(D), D / f"skincheck_s{s}.json", None, None, why))
    tag = "WL45i_1720_1784_k73_s77_cr"
    T.append((tag, ROOT / "renders/m5/crowd/takes" / f"{tag}.mp4", BED / "final", ROOT / "renders/m5/crowd/skinbase" / tag,
              list(range(1720, 1785)), ROOT / "renders/m5/crowd/checks" / f"skin_{tag}.json", BED / "people_ids",
              json.loads((BED / "layout.json").read_text()),
              "most dark-skinned dancers drawn light-skinned (production log 64, by eye): must flag them"))
    for name, sid, take, base, staged in GC.takes():
        T.append((name, take, base / "final", base, GC.window(sid), GC.OUT / f"{name}.json", None, None,
                  "passed by eye (production log 59): a new flag must be right by eye"))
    return T


def job_run(a):
    OUT.mkdir(parents=True, exist_ok=True)
    summ = {}
    for name, take, final, base, fr, old_p, pdir, lay, why in takes():
        if a.only and name not in a.only:
            continue
        with contextlib.redirect_stdout(io.StringIO()):
            r = CT.skincheck(take, final, base, fr, OUT / name, name, people_dir=pdir, layout=lay)
        old = json.loads(old_p.read_text())
        P, Po = r["people"], old["people"]
        faces = {}
        for w in sorted(set(P) | set(Po)):
            fn, fo = P.get(w, {}).get("face"), Po.get(w, {}).get("face")
            if not fn and not fo:
                continue
            faces[w] = {"skin": P.get(w, {}).get("skin"), "skin_from": P.get(w, {}).get("skin_from"),
                        "old": None if not fo else {k: fo[k] for k in ("samples", "median_stops", "median_dL", "longest_run")},
                        "new": None if not fn else {k: fn.get(k) for k in (
                            "samples", "median_stops", "median_dL", "longest_run", "median_abs_stops", "median_abs_dL",
                            "median_grade_stops", "median_stops_faces", "L_b_median", "L_t_median", "order_samples",
                            "order_inverted", "order_inverted_vs", "median_rel_stops", "median_rel_dL", "drawn_light",
                            "drawn_light_run", "not_judged", "shifted")},
                        "flag_old": w in old["flagged"], "flag_new": w in r["flagged"],
                        "why_new": r["flag_why"].get(w, [])}
        gm = [g.get("mask", g.get("region", "?")) for g in r["grade"].values() if g]
        summ[name] = {"take": str(take.relative_to(ROOT)), "blender": str(final.relative_to(ROOT)), "known": why,
                      "faces": len([w for w in faces if faces[w]["new"]]), "dark_faces": r["dark_faces"],
                      "flagged_old": old["flagged"], "flagged_new": r["flagged"], "why_new": r["flag_why"],
                      "newly_flagged": sorted(set(r["flagged"]) - set(old["flagged"])),
                      "no_longer_flagged": sorted(set(old["flagged"]) - set(r["flagged"])),
                      "grade_median_stops": r["grade_pooled"]["stops"] if r["grade_pooled"] else None,
                      "old_face_offset_median": round(float(np.median(list(old["frame_offsets_stops"].values()))), 2)
                      if old.get("frame_offsets_stops") else None,
                      "grade_frames": f"{len(gm)}/{len(r['grade'])} ({', '.join(sorted(set(gm)))})",
                      "per_face": faces}
        s = summ[name]
        print(f"{name}: {s['faces']} faces ({len(s['dark_faces'])} dark); grade {s['grade_median_stops']} st "
              f"(old face offset {s['old_face_offset_median']}); old {len(s['flagged_old'])} flagged, new "
              f"{len(s['flagged_new'])}; newly {s['newly_flagged']}; dropped {s['no_longer_flagged']}", flush=True)
    p = OUT / "summary.json"
    prev = json.loads(p.read_text()) if (a.only and p.exists()) else {}
    prev.update(summ)
    p.write_text(json.dumps(prev, indent=1))
    print("->", p.relative_to(ROOT))


def job_sheet(a):
    """Per take, the faces either version flags and every dark-skinned face: a row with both versions' numbers and
    Blender | take at the new check's largest shift."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(FONT, 12)
    fb = ImageFont.truetype(FONT, 14)
    S = json.loads((OUT / "summary.json").read_text())
    T_ = 84
    rows_img = []
    for name, take, final, base, fr, old_p, pdir, lay, why in takes():
        if name not in S:
            continue
        s = S[name]
        res = json.loads((OUT / f"{name}.json").read_text())
        M = json.loads((base / "skin" / "skin.json").read_text())
        inv = {v["who"]: k for k, v in M["codes"].items()}
        pf = s["per_face"]
        # every face either version flags; the dark-skinned faces too where the lightening is known (b_s48, WL45i)
        dark_too = name in ("S1.2c_b_s48", "WL45i_1720_1784_k73_s77_cr")
        who = [w for w in pf if pf[w]["flag_old"] or pf[w]["flag_new"] or (dark_too and pf[w]["skin"] == "dark" and pf[w]["new"])]
        who.sort(key=lambda w: (not pf[w]["flag_new"], not pf[w]["flag_old"], pf[w]["skin"] != "dark", w))
        tf = CT.frames_of(take, len(fr))
        hdr = Image.new("RGB", (1500, 40), (30, 30, 46))
        d = ImageDraw.Draw(hdr)
        d.text((6, 3), f"{name}: known {s['known']}", fill=(255, 225, 120), font=fb)
        d.text((6, 22), f"{s['faces']} faces, {len(s['dark_faces'])} dark-skinned; old flags {len(s['flagged_old'])}, new "
                        f"{len(s['flagged_new'])} (newly {len(s['newly_flagged'])}, dropped {len(s['no_longer_flagged'])}); "
                        f"grade (not skin, at the median) {s['grade_median_stops']:+.2f} st (v1: the faces' median {s['old_face_offset_median']:+.2f})",
               fill=(220, 220, 220), font=font)
        rows_img.append(hdr)
        first = len(rows_img) - 1
        for w in who:
            e = pf[w]
            n, o = e["new"], e["old"]
            im = Image.new("RGB", (1500, T_ + 8), (12, 12, 12))
            d = ImageDraw.Draw(im)
            col = (255, 90, 90) if e["flag_new"] else (255, 170, 60) if e["flag_old"] else (200, 200, 200)
            tag = ("v2 flags: " + ", ".join(e["why_new"]) if e["flag_new"] else "") + \
                ("  v1 flagged" if e["flag_old"] else "") + ("  (newly)" if e["flag_new"] and not e["flag_old"] else "")
            lines = [f"{w} [{e['skin']}]  {tag}".strip()]
            if o:
                lines.append(f"old (faces' median): {o['median_stops']:+.2f} st {o['median_dL']:+.1f} L* over {o['samples']}, run {o['longest_run']}")
            if n:
                lines.append(f"new (both ways): {n['median_stops']:+.2f} st {n['median_dL']:+.1f} L*, run {n['longest_run']}; "
                             f"vs grade {n.get('median_rel_stops', 0):+.2f}")
                lines.append(f"absolute: {n['median_abs_stops']:+.2f} st {n['median_abs_dL']:+.1f} L* (grade {n['median_grade_stops']:+.2f})")
                lines.append(f"L* Blender {n['L_b_median']} -> take {n['L_t_median']}; drawn light {n.get('drawn_light')}" +
                             (f"; order {n['order_inverted']}/{n['order_samples']} inverted" if n.get("order_samples") else ""))
            d.multiline_text((6, 4), "\n".join(lines), fill=col, font=font, spacing=3)
            if n and w in inv:
                rs = sorted([r for r in res["rows"] if r["who"] == w and r["part"] == "face"],
                            key=lambda r: -abs(r["flag_stops"]))
                pick = sorted(rs[:4], key=lambda r: r["frame"])
                for c, r in enumerate(pick):
                    f = r["frame"]
                    row = M["frames"][str(f)][inv[w]]
                    hx, hy, hr = row[4:7]
                    h = max(16, 2.6 * hr)
                    pad = 200
                    bx = tuple(int(round(v)) + pad for v in (hx - h, hy - h, hx + h, hy + h))
                    bl = Image.fromarray(np.pad(np.asarray(Image.open(final / f"{f:04d}.png").convert("RGB")),
                                                ((pad, pad), (pad, pad), (0, 0)))).crop(bx).resize((T_, T_), Image.LANCZOS)
                    tk = Image.fromarray(np.pad(tf[fr.index(f)], ((pad, pad), (pad, pad), (0, 0)))).crop(bx).resize(
                        (T_, T_), Image.LANCZOS)
                    x = 420 + c * (2 * T_ + 10)
                    im.paste(bl, (x, 4))
                    im.paste(tk, (x + T_, 4))
                    d.text((x + 2, 5), f"{f} {r['flag_stops']:+.1f}/{r['stops']:+.1f}", fill=(255, 255, 0), font=font)
            rows_img.append(im)
        blk = rows_img[first:]
        bi = Image.new("RGB", (1500, sum(i.height for i in blk)), (12, 12, 12))
        yy = 0
        for i in blk:
            bi.paste(i, (0, yy))
            yy += i.height
        bi.save(OUT / f"sheet_{name}.jpg", quality=86)
    H = sum(i.height for i in rows_img)
    sheet = Image.new("RGB", (1500, H + 30), (12, 12, 12))
    ImageDraw.Draw(sheet).text((6, 6), "Skin check v1 (less the frame's median face) against v2 (both ways: absolute and "
                                       "against the not-skin grade; order; drawn light): cell Blender | take, frame, "
                                       "v2 shift / absolute (stops)",
                               fill=(255, 255, 255), font=fb)
    y = 30
    for i in rows_img:
        sheet.paste(i, (0, y))
        y += i.height
    p = ROOT / "review" / "m5_skin_recal.jpg"
    sheet = sheet.resize((sheet.width * 3 // 4, sheet.height * 3 // 4), Image.LANCZOS)
    sheet.save(p, quality=80)
    print("->", p.relative_to(ROOT), sheet.size, round(p.stat().st_size / 1e6, 2), "MB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job", choices=["run", "sheet"])
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    a.only = [x for x in a.only.split(",") if x]
    {"run": job_run, "sheet": job_sheet}[a.job](a)


if __name__ == "__main__":
    main()
