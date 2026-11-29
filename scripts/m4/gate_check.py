"""Part G (decisions 66): decisions 50's skin check on the takes the M4 gate rests on, made before the check existed.

Each take against its own Blender frames: the shot's route (a) render for the model-only takes (renders/m4/shots/<shot>/
final), the staged build's for the staged ones (renders/m4/staged/<shot>[_v3]/final, the clones included). Who is
where comes from the skin ID render of the same build from the shot's camera (blender/m4_shots.py or m4_stage.py
--what skin: blender/m4_crowd_take.py render_skin, every 4th frame of the window). The measure and the bars are
crowd_take.skincheck's (crowd.take.skincheck: people at least 80 px tall, faces of at least 40 px of skin, every 4th
frame, a face flagged at a median 0.75 stops and 5 L* past the frame's own shift, or on a run of 5 samples).

Jobs:
- check: the skin check per take -> renders/m4/checks/skin/<take>.json and .jpg (the check's own sheet);
  renders/m4/checks/skin/summary.json.
- sheets: per take, a faces sheet for the eye: every dark-skinned face in view, every flagged face and every face under
  the bar but near it (rows), at up to 6 of its samples spread over the take (Blender | take, the shift in stops and L*
  on each); the header says where the class's dark-skinned dancers are when not in view
  -> renders/m4/checks/skin/faces_<take>.jpg, copied to review/m4_gate_skin_<take>.jpg when under 2 MB.

- zoom: the flagged faces up close, and those under the bar but near it (near_bar), at their four largest shifts in
  180 px cells -> renders/m4/checks/skin/zoom_<take>.jpg.

Usage: .venv/bin/python -I scripts/m4/gate_check.py check|sheets|zoom
"""
import argparse
import contextlib
import io
import json
import shutil
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "m4"))
import crowd_take as CT  # noqa: E402

CFG = json.loads((ROOT / "config" / "m4_look.json").read_text())
R = ROOT / "renders" / "m4"
OUT = R / "checks" / "skin"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def window(sid):
    a, b = CFG["shots"][sid]["window"]
    return list(range(a, b + 1))


def takes():
    """(name, shot, take MP4, Blender frames, the build's folder (skin/ in it), staged) in the gate's order."""
    sh, st = R / "shots", R / "staged"
    T = [("S2.2_b_s41", "S2.2", sh / "S2.2" / "b_s41.mp4", sh / "S2.2", False),
         ("S6.3_b_s41", "S6.3", sh / "S6.3" / "b_s41.mp4", sh / "S6.3", False)]
    for step in ("2015", "2019-2025", "2025", "2026_melt"):
        T.append((f"S6.3_dial2_{step}", "S6.3", R / "dial_v2" / f"S6.3_{step}_s41.mp4", sh / "S6.3", False))
    for v in ("held", "melt"):
        T.append((f"S6.3_staged_v3_{v}", "S6.3", st / "S6.3_v3" / f"b_{v}_heads_v3_s41.mp4", st / "S6.3_v3", True))
    T.append(("S8.4_v3_T3_mids", "S8.4", st / "S8.4" / "b_held_v3_mids_s41.mp4", st / "S8.4", True))
    return T


def clones(base):
    rep = json.loads((base / "blender_all.json").read_text())
    return set(rep.get("clones") or [])


def visible(base, min_px=20):
    """The people whose skin shows in the ID render (at least min_px pixels at some frame), by name."""
    M = json.loads((base / "skin" / "skin.json").read_text())
    seen = set()
    for f in M["frames"]:
        ids, _ = CT.skin_ids(int(f), base=base)
        u, n = np.unique(ids, return_counts=True)
        seen |= {M["codes"][str(c)]["who"] for c, k in zip(u, n) if c and k >= min_px}
    return seen


def dark_people(base, staged):
    """The dark-skinned people the build shows: the class's darkskinned MakeHuman skins whose skin is in view (the
    shot's hidden dancers left out), less the staged build's clones (who wear the white donors' bodies and the lead
    donor's face; decisions 37)."""
    M = json.loads((base / "skin" / "skin.json").read_text())
    cl = clones(base) if staged else set()
    vis = visible(base)
    return sorted(v["who"] for v in M["codes"].values()
                  if CT.skin_class(v)[0] == "dark" and v["who"] not in cl and v["who"] in vis)


def dark_status(base, staged, sid):
    """Each dark-skinned dancer of the class and why they are or aren't on the sheet: in view, hidden (the shot's
    cleared lane, renders/m4/shots/<shot>/hidden.json), a clone (the staged build) or out of frame (their bones' box
    never inside the frame at the ID render's frames)."""
    M = json.loads((base / "skin" / "skin.json").read_text())
    hidden = set(json.loads((R / "shots" / sid / "hidden.json").read_text())["hidden"])
    cl = clones(base) if staged else set()
    vis = visible(base)
    W, H = M["size"]
    out = {}
    for k, v in M["codes"].items():
        # the skin the person is seen in (decisions 72: a dressed dancer is their donor, never the hidden body); a
        # clone's own body is still listed here when it is dark, so the sheet can say it is a clone
        own = v.get("desc", {}).get("skin_tex_hidden") or v.get("desc", {}).get("skin_tex", "")   # (older renders: skin_tex)
        if CT.skin_class(v)[0] != "dark" and not ("darkskinned" in own and v["who"] in cl):
            continue
        w = v["who"]
        inside = any(len(M["frames"][f].get(k, [])) >= 4 and M["frames"][f][k][2] > 0 and M["frames"][f][k][0] < W and
                     M["frames"][f][k][3] > 0 and M["frames"][f][k][1] < H for f in M["frames"])
        out[w] = ("hidden" if w in hidden else "a clone (the white donors' body and face)" if w in cl else
                  "in view" if w in vis else "in frame, skin never showing" if inside else "out of frame")
    return out


def job_check(a):
    OUT.mkdir(parents=True, exist_ok=True)
    summ = {}
    for name, sid, take, base, staged in takes():
        with contextlib.redirect_stdout(io.StringIO()):
            r = CT.skincheck(take, base / "final", base, window(sid), OUT / name, name)
        P = r["people"]
        summ[name] = {"take": str(take.relative_to(ROOT)), "blender": str((base / "final").relative_to(ROOT)),
                      "staged": staged, "faces_measured": r["faces_measured"], "flagged": r["flagged"],
                      "dark_in_build": dark_people(base, staged), "dark_status": dark_status(base, staged, sid),
                      "near_bar": near_bar(r),
                      "faces": {w: {k: P[w]["face"][k] for k in ("samples", "median_stops", "median_dL", "max_abs_stops",
                                                                  "longest_run", "L_b_median")}
                                for w in P if "face" in P[w]}}
        print(name, "faces", r["faces_measured"], "flagged", r["flagged"], "dark", summ[name]["dark_in_build"])
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1))
    print("->", (OUT / "summary.json").relative_to(ROOT))


def job_sheets(a):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(FONT, 12)
    S = json.loads((OUT / "summary.json").read_text())
    T_ = 140
    for name, sid, take, base, staged in takes():
        res = json.loads((OUT / f"{name}.json").read_text())
        fr = window(sid)
        tf = CT.frames_of(take, len(fr))
        M = json.loads((base / "skin" / "skin.json").read_text())
        inv = {v["who"]: k for k, v in M["codes"].items()}
        dark = S[name]["dark_in_build"]
        near = S[name]["near_bar"]
        who_rows = [w for w in dark] + [w for w in res["flagged"] if w not in dark] + [w for w in near if w not in dark]
        # for context when nothing is dark or flagged: the three largest median shifts
        if not who_rows:
            who_rows = sorted(S[name]["faces"], key=lambda w: -abs(S[name]["faces"][w]["median_stops"]))[:3]
        rows = res["rows"]
        cells_n = 6
        sheet = Image.new("RGB", (190 + cells_n * (2 * T_ + 6), 34 + len(who_rows) * (T_ + 8)), (12, 12, 12))
        d = ImageDraw.Draw(sheet)
        ds = "; ".join(f"{w} {st_}" for w, st_ in S[name]["dark_status"].items()) or "none"
        d.text((4, 3), f"{name} against {res['blender']}: {len(res['flagged'])} flagged of {res['faces_measured']} faces "
                       f"measured, {len(near)} under the bar but near it; the class's dark-skinned dancers: {ds}",
               fill=(255, 225, 120), font=font)
        d.text((4, 18), "each cell Blender | take, frame, the face's shift past the frame's own (stops, L*); faces under "
                        "80 px tall or 40 px of skin aren't measured (blank)", fill=(200, 200, 200), font=font)
        pad = 200
        imgs = {}
        for j, w in enumerate(who_rows):
            y = 34 + j * (T_ + 8)
            fc = S[name]["faces"].get(w)
            tag = ("dark-skinned" if w in dark else "") + (", flagged" if w in res["flagged"] else "") + \
                (", under the bar" if w in near and w not in res["flagged"] else "")
            lab = f"{w} {tag.strip(', ')}\n" + (f"face {fc['median_stops']:+.2f} stops\n{fc['median_dL']:+.1f} L* median\n"
                                                 f"over {fc['samples']}, run {fc['longest_run']}\nL* {fc['L_b_median']} in Blender"
                                                 if fc else "not measured\n(under the size bars)")
            d.multiline_text((4, y + 4), lab, fill=(255, 90, 90) if w in res["flagged"] else (220, 220, 220), font=font)
            rs = sorted([r for r in rows if r["who"] == w and r["part"] == "face"], key=lambda r: r["frame"])
            if rs:
                pick = [rs[int(round(i))] for i in np.linspace(0, len(rs) - 1, min(cells_n, len(rs)))]
            else:   # not measured: show where they are at a few frames anyway, by the ID render's head
                code = inv.get(w)
                fs = [f for f in sorted(M["frames"], key=int) if code and len(M["frames"][f].get(code, [])) >= 7]
                pick = [{"frame": int(fs[int(round(i))]), "rel": None, "dL_rel": None}
                        for i in np.linspace(0, len(fs) - 1, min(cells_n, len(fs)))] if fs else []
            for c, r in enumerate(pick):
                f = r["frame"]
                row = M["frames"][str(f)][inv[w]]
                hx, hy, hr = row[4:7]
                h = max(16, 2.4 * hr)
                bx = tuple(int(round(v)) + pad for v in (hx - h, hy - h, hx + h, hy + h))
                if f not in imgs:
                    bl = np.asarray(Image.open(base / "final" / f"{f:04d}.png").convert("RGB"))
                    tk = tf[fr.index(f)]
                    imgs[f] = tuple(Image.fromarray(np.pad(x, ((pad, pad), (pad, pad), (0, 0)))) for x in (bl, tk))
                x = 190 + c * (2 * T_ + 6)
                sheet.paste(imgs[f][0].crop(bx).resize((T_, T_), Image.LANCZOS), (x, y))
                sheet.paste(imgs[f][1].crop(bx).resize((T_, T_), Image.LANCZOS), (x + T_, y))
                t = f"{f}" + ("" if r["rel"] is None else f" {r['rel']:+.2f} {r['dL_rel']:+.0f}")
                flag = r["rel"] is not None and abs(r["rel"]) >= CT.TK["skincheck"]["median_stops"] and \
                    abs(r["dL_rel"]) >= CT.TK["skincheck"]["dL"]
                d.text((x + 2, y + 1), t, fill=(255, 80, 80) if flag else (255, 255, 0), font=font)
        p = OUT / f"faces_{name}.jpg"
        sheet.save(p, quality=90)
        msg = p.relative_to(ROOT)
        if p.stat().st_size < 2_000_000:
            q = ROOT / "review" / f"m4_gate_skin_{name}.jpg"
            shutil.copy(p, q)
            msg = q.relative_to(ROOT)
        print("->", msg, f"({len(who_rows)} rows)")


def near_bar(res):
    """Faces under the flag's bar but near it, for the eye ("under the bar but drifting"): a median of at least 0.5
    stops and 4 L* the same way, or at least the bar's 0.75 stops and 5 L* on fewer samples than it needs."""
    SK = CT.TK["skincheck"]
    out = []
    for w, P in res["people"].items():
        fc = P.get("face")
        if not fc or w in res["flagged"]:
            continue
        m, dl = fc["median_stops"], fc["median_dL"]
        if (abs(m) >= 0.5 and abs(dl) >= 4 and m * dl > 0) or \
                (fc["samples"] < SK["min_samples"] and abs(m) >= SK["median_stops"] and abs(dl) >= SK["dL"]):
            out.append(w)
    return sorted(out)


def job_zoom(a):
    """The flagged faces up close, for the eye: per take, each flagged person at the four samples with the largest
    shift, 180 px cells (Blender | take), a wider crop (3.2 head radii) so the hair and who is in front show
    -> renders/m4/checks/skin/zoom_<take>.jpg."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(FONT, 13)
    T_ = 180
    for name, sid, take, base, staged in takes():
        res = json.loads((OUT / f"{name}.json").read_text())
        near = near_bar(res)
        who = res["flagged"] + near
        if not who:
            continue
        fr = window(sid)
        tf = CT.frames_of(take, len(fr))
        M = json.loads((base / "skin" / "skin.json").read_text())
        inv = {v["who"]: k for k, v in M["codes"].items()}
        sheet = Image.new("RGB", (4 * (2 * T_ + 6), len(who) * (T_ + 22)), (12, 12, 12))
        d = ImageDraw.Draw(sheet)
        pad = 300
        for j, w in enumerate(who):
            y = j * (T_ + 22)
            fc = res["people"][w]["face"]
            d.text((4, y + 3), f"{name}: {w} ({'flagged' if w in res['flagged'] else 'under the bar'}), face "
                               f"{fc['median_stops']:+.2f} stops {fc['median_dL']:+.1f} L* median over "
                               f"{fc['samples']}, run {fc['longest_run']} (Blender | take)",
                   fill=(255, 225, 120) if w in res["flagged"] else (150, 220, 255), font=font)
            rs = sorted([r for r in res["rows"] if r["who"] == w and r["part"] == "face"], key=lambda r: -abs(r["rel"]))[:4]
            for c, r in enumerate(sorted(rs, key=lambda r: r["frame"])):
                f = r["frame"]
                hx, hy, hr = M["frames"][str(f)][inv[w]][4:7]
                h = max(24, 3.2 * hr)
                bx = tuple(int(round(v)) + pad for v in (hx - h, hy - h, hx + h, hy + h))
                bl = Image.fromarray(np.pad(np.asarray(Image.open(base / "final" / f"{f:04d}.png").convert("RGB")),
                                            ((pad, pad), (pad, pad), (0, 0))))
                tk = Image.fromarray(np.pad(tf[fr.index(f)], ((pad, pad), (pad, pad), (0, 0))))
                x = c * (2 * T_ + 6)
                sheet.paste(bl.crop(bx).resize((T_, T_), Image.LANCZOS), (x, y + 20))
                sheet.paste(tk.crop(bx).resize((T_, T_), Image.LANCZOS), (x + T_, y + 20))
                d.text((x + 3, y + 21), f"{f} {r['rel']:+.2f} {r['dL_rel']:+.0f}", fill=(255, 255, 0), font=font)
        p = OUT / f"zoom_{name}.jpg"
        sheet.save(p, quality=90)
        print("->", p.relative_to(ROOT))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job", choices=["check", "sheets", "zoom"])
    a = ap.parse_args()
    {"check": job_check, "sheets": job_sheets, "zoom": job_zoom}[a.job](a)


if __name__ == "__main__":
    main()
