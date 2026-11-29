"""M5 skin, a photographic reference per class dancer (decisions 77; config/m5_skin.json `refs`), on the existing S2.2
build (renders/m5/skin/shots/S2.2/; no new Blender build; round 26's renders come first, skin_screen.gpu_guard).

- src: each dancer's portrait source from their own Blender render (config refs.who: the frame where they are seen
  best): their whole-person ID region cut from the final frame onto a plain warm-grey backdrop, their light scaled so
  their face's median L* sits at their own skin texture's (the MakeHuman diffuse map: the tone as cast, under even
  light), cropped head and chest and scaled to 832 x 1088 -> renders/m5/skin/refs/src_<who>.png (+ _face.png, the face
  region for the measure)
- portraits: FLUX.2 [dev] from that source at refs.denoise (img2img), described as cast (refs.who.<who>.phrase), on
  m5_skin_refs[0:3] -> assets/gen/m5/skin/refs/<who>_s<seed>.png
- pmeasure: each portrait's face (the source's face region): median L* and ITA against the skin texture's
  -> renders/m5/skin/refs/portraits.json
- psheet: review/m5_skin3_portraits.jpg (per dancer: the source and every seed, the numbers, the eye's verdict, the pick)
- keys: S2.2's keys at 521, 593 (a mid key: the instructor and lead6 are in view only mid-shot) and 625, as desc2's with
  the picked portraits of the dancers in view as reference images after the Follow's two, the description cut to who is
  where (refs.short), on m5_skin_refs[3:7] -> assets/gen/m5/skin/refs_keys/S2.2_<which>_s<seed>.png
- measure, sheet: the check at each key; review/m5_skin3_keys.jpg (every key's lane 4, lead5, the instructor and lead6)
- take --first S --mid S --last S: LTX-2.3 at the 2015 setting from those keys (the mid key an image guide at
  refs.mid_strength), seed m5_skin_refs[7] -> renders/m5/skin/shots/S2.2/b_refs_k<S>-<S>-<S>_s102.mp4
- check: the skin check, the hand check and skin_b's sheet -> review/m5_skin3_take_<...>.jpg
Prompts and seeds verbatim in log/prompts/m5_skin.md under "Reference per class dancer".
Usage: .venv/bin/python -I scripts/m5/skin_refs.py src|portraits|pmeasure|psheet|keys|measure|sheet|take|check [...]
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "m4"))
sys.path.insert(0, str(ROOT / "scripts" / "m5"))
import skin_b as SB  # noqa: E402
import skin_screen as SS  # noqa: E402

LK = SB.LK
CFG = SB.CFG
C5 = SB.C5
RC = C5["refs"]
SID = "S2.2"
SD = SB.sd(SID)
SEEDS = LK.SEEDS["m5_skin_refs"]
P_SEEDS, K_SEEDS, T_SEED = SEEDS[:3], SEEDS[3:7], SEEDS[7]
REFS = SB.GEN / "refs"
KEYS = SB.GEN / "refs_keys"
OUT = SB.OUT / "refs"
PW, PH = RC["size"]
W, H = CFG["size"]
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
KEYF = {"first": 521, "mid": RC["mid_frame"], "last": 625}
JUDGE = ("lead4", "follow4", "lead5", "instructor", "lead6")


def Yv(L):
    L = np.asarray(L, np.float64)
    return np.where(L > 8, ((L + 16) / 116) ** 3, L / 903.3)


def Lv(Y):
    Y = np.asarray(Y, np.float64)
    return np.where(Y > 0.008856, 116 * np.cbrt(Y) - 16, 903.3 * Y)


def lab(img):
    import cv2
    return cv2.cvtColor(np.asarray(img).astype(np.float32) / 255, cv2.COLOR_RGB2LAB)


def tex_tone(tex):
    from PIL import Image
    p = next((ROOT / "assets" / "mpfb" / "assets_pack" / "skins").glob(f"*/{tex}"))
    t = lab(Image.open(p).convert("RGB")).reshape(-1, 3)
    m = t[:, 0] > 5
    L, a, b = np.median(t[m], 0)
    return float(L), float(np.degrees(np.arctan2(L - 50, b)))


# ---------------------------------------------------------------- the portraits

def job_src(a):
    import cv2
    import crowd_take as CT
    from PIL import Image
    OUT.mkdir(parents=True, exist_ok=True)
    rep = {}
    for who, w in RC["who"].items():
        f = w["frame"]
        pid, PM = CT.skin_ids(f, sub="people_ids", base=SD)
        sid, SM = CT.skin_ids(f, base=SD)
        code = next(int(c) for c, v in PM["codes"].items() if v["who"] == who)
        scode = next(int(c) for c, v in SM["codes"].items() if v["who"] == who)
        tex = SM["codes"][str(scode)]["desc"]["skin_tex"]
        hx, hy, hr = SM["frames"][str(f)][str(scode)][4:7]
        img = np.asarray(Image.open(SD / "final" / f"{f:04d}.png").convert("RGB")).astype(np.float32) / 255
        lin = np.where(img <= 0.04045, img / 12.92, ((img + 0.055) / 1.055) ** 2.4)
        person = cv2.dilate((pid == code).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)
        person = np.maximum(cv2.GaussianBlur(person, (0, 0), 1.5), 0) * (cv2.GaussianBlur(person, (0, 0), 1.5) > 0.05)
        yy, xx = np.mgrid[:H, :W]
        face = (sid == scode) & ((xx - hx) ** 2 + (yy - hy) ** 2 <= hr ** 2)
        meas = face if face.sum() > 20 else (sid == scode)          # a face turned away: whatever skin of theirs shows
        Lf = float(np.median(lab(img * 255)[..., 0][meas])) if meas.sum() > 20 else None
        tL, tITA = tex_tone(tex)
        k = float(Yv(tL) / Yv(Lf)) if Lf else RC["default_gain"]
        bg = (np.array(RC["backdrop"], np.float32) / 255)
        bgl = np.where(bg <= 0.04045, bg / 12.92, ((bg + 0.055) / 1.055) ** 2.4)
        comp = person[..., None] * np.clip(lin * k, 0, 1) + (1 - person[..., None]) * bgl
        srgb = np.where(comp <= 0.0031308, comp * 12.92, 1.055 * np.power(comp, 1 / 2.4) - 0.055)
        # head and chest, the portrait's aspect, padded with the backdrop where the frame ends
        wbox = RC["width_hr"] * hr
        hbox = wbox * PH / PW
        x0, y0 = hx - wbox / 2, hy - RC["above_hr"] * hr
        canvas = np.ones((int(np.ceil(hbox)) + 2, int(np.ceil(wbox)) + 2, 3), np.float32) * bg
        fmask = np.zeros(canvas.shape[:2], np.float32)
        X0, Y0 = int(round(x0)), int(round(y0))
        sx0, sy0 = max(0, X0), max(0, Y0)
        sx1, sy1 = min(W, X0 + canvas.shape[1]), min(H, Y0 + canvas.shape[0])
        canvas[sy0 - Y0:sy1 - Y0, sx0 - X0:sx1 - X0] = srgb[sy0:sy1, sx0:sx1]
        fmask[sy0 - Y0:sy1 - Y0, sx0 - X0:sx1 - X0] = face[sy0:sy1, sx0:sx1]
        out = Image.fromarray(np.clip(canvas * 255 + 0.5, 0, 255).astype(np.uint8)).resize((PW, PH), Image.LANCZOS)
        out.save(OUT / f"src_{who}.png")
        Image.fromarray((fmask * 255).astype(np.uint8)).resize((PW, PH), Image.NEAREST).save(OUT / f"src_{who}_face.png")
        rep[who] = {"frame": f, "skin_tex": tex, "tex_L": round(tL, 1), "tex_ITA": round(tITA, 1),
                    "face_L_blender": None if Lf is None else round(Lf, 1), "gain_stops": round(float(np.log2(k)), 2),
                    "head_radius_px": round(hr, 1), "upscale": round(PW / wbox, 2), "face_px": int(face.sum())}
    (OUT / "src.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))


def portrait_path(who, seed, den=None, var=""):
    den = RC["denoise"] if den is None else den
    tag = ("" if den == RC["denoise"] else f"_d{int(round(den * 100))}") + (f"_{var}" if var else "")
    return REFS / f"{who}_s{seed}{tag}.png"


def job_portraits(a):
    REFS.mkdir(parents=True, exist_ok=True)
    who_list = a.who.split(",") if a.who else list(RC["who"])
    seeds = [int(x) for x in a.seeds.split(",")] if a.seeds else P_SEEDS
    den = a.denoise or RC["denoise"]
    for seed in seeds:
        for who in who_list:
            out = portrait_path(who, seed, den, a.var)
            if out.exists():
                continue
            if not a.dry_run:
                SS.gpu_guard()
            src = OUT / f"src_{who}.png"
            r0 = LK.up(src, f"m5skin3_src_{who}.png", a.dry_run)
            phrase = RC["who"][who]["phrase"] if not a.var else RC["who"][who][f"phrase_{a.var}"]
            prompt = RC["portrait_prompt"].format(person=phrase, guardrails=CFG["guardrails"])
            g = LK.flux_graph(prompt, seed, PW, PH, init=r0, denoise=den, prefix=f"m5/skin3_{who}")
            LK.take("m5skin3_portrait", g, out, {"seed": seed, "prompt": prompt, "who": who, "denoise": den, "variant": a.var,
                                                 "init": str(src.relative_to(ROOT)), "size": [PW, PH]}, a.dry_run)


def face_from_landmarks(img, est):
    """The face where the portrait drew it: the whole-body estimator's 68 face points (COCO-WholeBody 23-90, the hand
    check's RTMW), the hull of the jaw and brows less the eyes and the mouth; None if no face is found."""
    import cv2
    dets = est.det(img)
    if dets is None or not len(dets):
        return None
    b = max((list(map(float, d[:4])) for d in dets), key=lambda d: (d[2] - d[0]) * (d[3] - d[1]))
    kps, sc = est.pose(img, bboxes=[b])
    k, s_ = kps[0], sc[0]
    face = k[23:91]
    if float(np.median(s_[23:91])) < 2.0:
        return None
    m = np.zeros(img.shape[:2], np.uint8)
    cv2.fillConvexPoly(m, cv2.convexHull(face[:27].astype(np.int32)), 1)       # jaw and brows
    for grp in (face[36:42], face[42:48], face[48:60]):                       # the eyes, the mouth
        cv2.fillConvexPoly(m, cv2.convexHull(grp.astype(np.int32)), 0)
    return m.astype(bool)


def job_pmeasure(a):
    from PIL import Image
    import hand_check as HC
    est = HC.Estimator()
    src = json.loads((OUT / "src.json").read_text())
    res = {}
    for p in sorted(REFS.glob("*_s*.png")):
        who = p.stem.split("_s")[0]
        if who not in RC["who"]:
            continue
        img = np.asarray(Image.open(p).convert("RGB"))
        face = face_from_landmarks(img, est)
        how = "landmarks"
        if face is None or face.sum() < 200:      # no face found: the source's face region
            face = np.asarray(Image.open(OUT / f"src_{who}_face.png")) > 127
            how = "source"
        L = lab(Image.open(p).convert("RGB"))
        v = np.median(L[face], 0)
        ita = float(np.degrees(np.arctan2(v[0] - 50, v[2])))
        res[p.stem] = {"who": who, "face": how, "face_L": round(float(v[0]), 1), "face_ITA": round(ita, 1),
                       "tex_L": src[who]["tex_L"], "tex_ITA": src[who]["tex_ITA"],
                       "dL": round(float(v[0]) - src[who]["tex_L"], 1), "dITA": round(ita - src[who]["tex_ITA"], 1)}
    (OUT / "portraits.json").write_text(json.dumps(res, indent=1))
    for k, v in res.items():
        print(k, v)


def job_psheet(a):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(FONT, 13)
    meas = json.loads((OUT / "portraits.json").read_text())
    eye = RC.get("eye", {})
    pick = RC.get("pick", {})
    tw, th = 260, 340
    rows = []
    for who in RC["who"]:
        ps = sorted(REFS.glob(f"{who}_s*.png"))
        im = Image.new("RGB", (220 + (1 + len(ps)) * (tw + 6), th + 70), (12, 12, 12))
        d = ImageDraw.Draw(im)
        d.multiline_text((4, 4), f"{who}\n" + "\n".join(__import__("textwrap").wrap(RC["who"][who]["phrase"], 28)),
                         fill=(255, 225, 120), font=font)
        im.paste(Image.open(OUT / f"src_{who}.png").convert("RGB").resize((tw, th)), (220, 22))
        d.text((222, 4), f"source (Blender {RC['who'][who]['frame']})", fill=(200, 200, 200), font=font)
        for j, p in enumerate(ps):
            x = 220 + (j + 1) * (tw + 6)
            im.paste(Image.open(p).convert("RGB").resize((tw, th)), (x, 22))
            m = meas.get(p.stem, {})
            picked = pick.get(who) == p.name
            d.text((x + 2, 4), p.stem + ("  PICKED" if picked else ""), fill=(120, 255, 120) if picked else (255, 255, 0),
                   font=font)
            if m:
                d.text((x + 2, th + 24), f"face L* {m['face_L']} (cast {m['tex_L']}), ITA {m['face_ITA']} ({m['tex_ITA']})",
                       fill=(220, 220, 220), font=font)
            e = eye.get(p.stem, "")
            d.multiline_text((x + 2, th + 40), "\n".join(__import__("textwrap").wrap(e, 36)[:2]),
                             fill=(255, 140, 140) if e.startswith("no") else (200, 255, 200), font=font)
        rows.append(im)
    Wd = max(r.width for r in rows)
    sheet = Image.new("RGB", (Wd, 30 + sum(r.height for r in rows)), (12, 12, 12))
    ImageDraw.Draw(sheet).text((6, 6), "Working portraits (never on screen): FLUX.2 [dev] from each dancer's own Blender "
                                       "render, described as cast; face L* and ITA against the cast's skin texture",
                               fill=(255, 255, 255), font=font)
    y = 30
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height
    p = ROOT / "review" / "m5_skin3_portraits.jpg"
    sheet.save(p, quality=86)
    print("->", p.relative_to(ROOT), sheet.size)


# ---------------------------------------------------------------- the keys

def in_view(f):
    return {w for w, x, h in SB.in_view(SID, f, min_px=RC["in_view_px"])}


def key_path(which, seed):
    return KEYS / f"{SID}_{which}_s{seed}.png"


def key_prompt(f, refs_who):
    """desc2's keyframe prompt with the class's description cut to who is where: each referenced dancer named by
    what they wear and their image's number, the others in view in a few words."""
    F = CFG["frames"]
    prompt = LK.fill(F["prompt"], CFG["shots"][SID]["year"], LK.lead_of(SID))
    pl = "Her partner is " + CFG["people"][LK.lead_of(SID)] + "."
    bits = []
    for i, who in enumerate(refs_who):
        bits.append(RC["short"][who].format(n=i + 3))
    others = [w for w in sorted(in_view(f)) if w not in refs_who and w in RC["others"]]
    for w in others:
        bits.append(RC["others"][w])
    text = RC["key_template"].format(list="; ".join(bits))
    assert pl in prompt
    return prompt.replace(pl, pl + " " + text)


def job_keys(a):
    F = CFG["frames"]
    KEYS.mkdir(parents=True, exist_ok=True)
    seeds = [int(x) for x in a.seeds.split(",")] if a.seeds else K_SEEDS
    whiches = a.which.split(",") if a.which else list(KEYF)
    for seed in seeds:
        for which in whiches:
            f = KEYF[which]
            out = key_path(which, seed)
            if out.exists():
                continue
            if not a.dry_run:
                SS.gpu_guard()
            src = SD / "final" / f"{f:04d}.png"
            refs = LK.refs_for(a.dry_run)
            refs_who = [w for w in RC["ref_order"] if w in in_view(f) and RC.get("pick", {}).get(w)]
            for w in refs_who:
                refs.append(LK.up(REFS / RC["pick"][w], f"m5skin3_ref_{w}.png", a.dry_run))
            r0 = LK.up(src, f"m5skin3_final_{f:04d}.png", a.dry_run)
            prompt = key_prompt(f, refs_who)
            g = LK.flux_graph(prompt, seed, W, H, refs=refs, init=r0, denoise=F["denoise"], prefix=f"m5/skin3_{which}")
            LK.take("m5skin3_keys", g, out, {"seed": seed, "prompt": prompt, "shot": SID, "frame": f, "which": which,
                                             "denoise": F["denoise"], "init": str(src.relative_to(ROOT)),
                                             "refs": ["follow_ref", "follow_face"] + [f"{w}: {RC['pick'][w]}" for w in refs_who],
                                             "cast": "config/m5_cast.json"}, a.dry_run)


def job_measure(a):
    import contextlib
    import io
    import crowd_take as CT
    res = {}
    for seed in K_SEEDS:
        for which, f in KEYF.items():
            kp = key_path(which, seed)
            if not kp.exists():
                continue
            tag = f"{which}_s{seed}"
            with contextlib.redirect_stdout(io.StringIO()):
                r = CT.skincheck(kp, SD / "final", SD, [f], OUT / f"key_{tag}", tag)
            res[tag] = {w: {k: x.get(k) for k in ("stops", "flag_stops", "L_b", "L_t", "order_inverted", "judged")}
                        for x in r["rows"] for w in [x["who"]] if x["part"] == "face" and w in JUDGE}
    (OUT / "keys_measure.json").write_text(json.dumps(res, indent=1))
    for k, v in sorted(res.items()):
        print(k, {w: (x["flag_stops"], x["L_b"], x["L_t"]) for w, x in v.items()})


def job_sheet(a):
    import textwrap
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(FONT, 12)
    meas = json.loads((OUT / "keys_measure.json").read_text()) if (OUT / "keys_measure.json").exists() else {}
    eye = RC.get("keys_eye", {})
    x0, y0, x1, y1 = RC["crop"]
    cw, ch = (x1 - x0) // 2, (y1 - y0) // 2
    TXT = 380
    rows = []
    for seed in K_SEEDS:
        im = Image.new("RGB", (TXT + 3 * (2 * cw + 6), ch + 24), (12, 12, 12))
        d = ImageDraw.Draw(im)
        lab_ = [f"seed {seed}"]
        for which, f in KEYF.items():
            m = meas.get(f"{which}_s{seed}", {})
            lab_.append(f"{which} ({f}): " + ", ".join(f"{w} {x['flag_stops']:+.1f}" for w, x in m.items()))
            if eye.get(f"{which}_s{seed}"):
                lab_ += textwrap.wrap("eye: " + eye[f"{which}_s{seed}"], 56, subsequent_indent="  ")
        if eye.get(f"s{seed}"):
            lab_ += textwrap.wrap("verdict: " + eye[f"s{seed}"], 56)
        d.multiline_text((4, 4), "\n".join(lab_), fill=(220, 220, 220), font=font, spacing=2)
        for c, (which, f) in enumerate(KEYF.items()):
            x = TXT + c * (2 * cw + 6)
            im.paste(Image.open(SD / "final" / f"{f:04d}.png").convert("RGB").crop((x0, y0, x1, y1)).resize((cw, ch)), (x, 20))
            kp = key_path(which, seed)
            if kp.exists():
                im.paste(Image.open(kp).convert("RGB").crop((x0, y0, x1, y1)).resize((cw, ch)), (x + cw, 20))
            d.text((x + 2, 4), f"{which} key ({f}): Blender | key", fill=(255, 255, 0), font=font)
        rows.append(im)
    sheet = Image.new("RGB", (rows[0].width, 30 + sum(r.height for r in rows)), (12, 12, 12))
    ImageDraw.Draw(sheet).text((6, 6), "S2.2's keys with a reference portrait per class dancer in view (after the Follow's "
                                       "two), the description cut to who is where; the check at the key; the eye",
                               fill=(255, 225, 120), font=ImageFont.truetype(FONT, 14))
    y = 30
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height
    p = ROOT / "review" / "m5_skin3_keys.jpg"
    sheet.save(p, quality=84)
    print("->", p.relative_to(ROOT), sheet.size, round(p.stat().st_size / 1e6, 2), "MB")


# ---------------------------------------------------------------- the take

def take_path(s1, s2, s3):
    return SD / f"b_refs_k{s1}-{s2}-{s3}_s{T_SEED}.mp4"


def job_take(a):
    st = SB.setting(SID)
    fr = SB.window(SID)
    first = LK.up(key_path("first", a.first), f"m5skin3_first_k{a.first}.png", a.dry_run)
    last = LK.up(key_path("last", a.last), f"m5skin3_last_k{a.last}.png", a.dry_run)
    mid = LK.up(key_path("mid", a.mid), f"m5skin3_mid_k{a.mid}.png", a.dry_run) if a.mid else None
    guide = LK.up(SD / "guides" / "depth.mp4", "m5skin_S2.2_depth.mp4", a.dry_run)
    prompt = LK.video_prompt(SID, st)
    if not a.dry_run:
        SS.gpu_guard()
    g = LK.ltx_graph(prompt, T_SEED, len(fr), first=first, first_strength=st["first_frame"], guide=guide,
                     guide_strength=st["guide_strength"], mask=None, last=last, last_strength=st["last_frame"] or 0.0,
                     fps=CFG["fps"], prefix="m5/skin3_take",
                     mids=[(mid, KEYF["mid"] - fr[0], RC["mid_strength"])] if mid else [])
    LK.take("m5skin3_take", g, take_path(a.first, a.mid, a.last),
            {"seed": T_SEED, "prompt": prompt, "shot": SID, "frames": len(fr), "fps": CFG["fps"], "dial": st,
             "guide": "depth", "keys": {w: str(key_path(w, s).relative_to(ROOT))
                                        for w, s in (("first", a.first), ("mid", a.mid), ("last", a.last)) if s},
             "mid_frame": KEYF["mid"], "mid_strength": RC["mid_strength"]}, a.dry_run)


def job_crops(a):
    """For the eye: every judged dancer in view at each key, Blender's frame beside each seed's key, cut around their
    head and chest (the skin IDs' head circle) -> review/m5_skin3_crops.jpg"""
    import crowd_take as CT
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(FONT, 12)
    seeds = [int(x) for x in a.seeds.split(",")] if a.seeds else K_SEEDS
    CW, CH = 150, 210
    rows = []
    for which, f in KEYF.items():
        _, SM = CT.skin_ids(f, base=SD)
        inv = {v["who"]: c for c, v in SM["codes"].items()}
        fr = SM["frames"][str(f)]
        seen = in_view(f)
        for who in JUDGE:
            c = inv.get(who)
            if c is None or c not in fr or who not in seen:
                continue
            hx, hy, hr = fr[c][4:7]
            hr = max(hr, 18)
            box = (int(hx - 2.6 * hr), int(hy - 1.8 * hr), int(hx + 2.6 * hr), int(hy + 5.5 * hr))
            ims = [("Blender", SD / "final" / f"{f:04d}.png")] + [(f"s{s}", key_path(which, s)) for s in seeds]
            row = Image.new("RGB", (120 + len(ims) * (CW + 4), CH + 18), (12, 12, 12))
            d = ImageDraw.Draw(row)
            d.multiline_text((3, 3), f"{which} {f}\n{who}", fill=(255, 225, 120), font=font)
            for j, (lab_, ip) in enumerate(ims):
                if not ip.exists():
                    continue
                im = Image.open(ip).convert("RGB")
                b = Image.new("RGB", (box[2] - box[0], box[3] - box[1]), (0, 0, 0))
                b.paste(im.crop((max(0, box[0]), max(0, box[1]), min(W, box[2]), min(H, box[3]))),
                        (max(0, -box[0]), max(0, -box[1])))
                row.paste(b.resize((CW, CH)), (120 + j * (CW + 4), 16))
                d.text((122 + j * (CW + 4), 2), lab_, fill=(255, 255, 0), font=font)
            rows.append(row)
    rw, rh = max(r.width for r in rows), rows[0].height
    ncol = 2
    sheet = Image.new("RGB", (ncol * (rw + 10), -(-len(rows) // ncol) * rh + 24), (12, 12, 12))
    ImageDraw.Draw(sheet).text((4, 4), "S2.2's keys with references: each judged dancer at each key, Blender | seeds",
                               fill=(255, 255, 255), font=font)
    for i, r in enumerate(rows):
        sheet.paste(r, ((i % ncol) * (rw + 10), 24 + (i // ncol) * rh))
    out = Path(a.out) if a.out else ROOT / "review" / "m5_skin3_crops.jpg"
    sheet.save(out, quality=86)
    print("->", out, sheet.size)


def ppref_path(which, seed, den):
    return KEYS / f"{SID}_{which}_s{seed}_ppref{int(round(den * 100))}.png"


def job_ppref(a):
    """A probe past the screen: the per-person pass of production log 66 (skin_b ppkeys: each dancer redrawn in turn by a
    masked FLUX.2 pass on their own whole-person region) with their own portrait as its only reference, so no binding
    of images to people is left to FLUX; on a screened key (--seeds, --which), at refs.pp_denoise (or --denoise), each
    pass on the key's own seed -> refs_keys/S2.2_<which>_s<seed>_ppref<NN>.png"""
    den = a.denoise or RC["pp_denoise"]
    seeds = [int(x) for x in a.seeds.split(",")] if a.seeds else K_SEEDS
    whiches = a.which.split(",") if a.which else list(KEYF)
    for seed in seeds:
        for which in whiches:
            f = KEYF[which]
            cur, dst = key_path(which, seed), ppref_path(which, seed, den)
            if dst.exists():
                continue
            todo = [w for w in RC["ref_order"] if w in in_view(f) and RC["pick"].get(w)]
            for i, who in enumerate(todo):
                mp = SB.person_mask(SID, f, who)
                if mp is None:
                    continue
                x = next(x for w, x, h in SB.in_view(SID, f) if w == who)
                where = "on the left" if x < W / 3 else "in the middle" if x < 2 * W / 3 else "on the right"
                prompt = RC["pp_prompt"].format(where=where, person=C5["people"][who], guardrails=CFG["guardrails"])
                out = dst if i == len(todo) - 1 else dst.with_name(dst.stem + f"_{i}_{who}.png")
                if not a.dry_run:
                    SS.gpu_guard()
                r0 = LK.up(cur, f"m5skin3_ppref_{which}_{i}_in.png", a.dry_run)
                rm = LK.up(mp, f"m5skin3_ppref_{which}_{who}.png", a.dry_run)
                ref = LK.up(REFS / RC["pick"][who], f"m5skin3_ref_{who}.png", a.dry_run)
                g = LK.flux_graph(prompt, seed, W, H, refs=[ref], init=r0, denoise=den, mask=rm,
                                  prefix=f"m5/skin3_ppref_{which}")
                LK.take("m5skin3_ppref", g, out, {"seed": seed, "prompt": prompt, "shot": SID, "frame": f, "who": who,
                                                  "denoise": den, "init": str(cur.relative_to(ROOT)),
                                                  "mask": str(mp.relative_to(ROOT)), "refs": [RC["pick"][who]]},
                        a.dry_run)
                cur = out


def job_check(a):
    import crowd_take as CT
    import hand_check as HC
    tp = take_path(a.first, a.mid, a.last)
    lever = f"refs_k{a.first}-{a.mid}-{a.last}"
    r = CT.skincheck(tp, SD / "final", SD, SB.window(SID), SB.OUT / "checks" / f"{SID}_{lever}", f"{SID}_{lever}")
    print(f"{SID}_{lever}: {r['faces_measured']} faces, dark {r['dark_faces']}; flagged {r['flagged']} {r['flag_why']}")
    HC.run("all", make_sheet=False, quiet=True)
    js = HC.OUT / f"m5skin_{SID}_{tp.stem}.json"
    if js.exists():
        print(HC.line(json.loads(js.read_text())))
    SB.take_path = lambda sid, lv: tp                   # noqa: E731
    SB.job_sheet(argparse.Namespace(shots=[SID], lever=lever))
    src = ROOT / "review" / f"m5_skin_{SID}_{lever}.jpg"
    dst = ROOT / "review" / f"m5_skin3_take_{lever[5:]}.jpg"
    src.replace(dst)
    print("->", dst.relative_to(ROOT))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job", choices=["src", "portraits", "pmeasure", "psheet", "keys", "measure", "sheet", "crops", "ppref", "take", "check"])
    ap.add_argument("--who", default="")
    ap.add_argument("--seeds", default="")
    ap.add_argument("--which", default="")
    ap.add_argument("--denoise", type=float, default=0.0)
    ap.add_argument("--var", default="", help="portraits: a phrase variant (refs.who.<who>.phrase_<var>)")
    ap.add_argument("--first", type=int, default=0)
    ap.add_argument("--mid", type=int, default=0)
    ap.add_argument("--last", type=int, default=0)
    ap.add_argument("--out", default="")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.job in ("portraits", "keys", "take") and not a.dry_run:
        if "# Reference per class dancer" not in LK.PROMPT_LOG.read_text():
            with LK.PROMPT_LOG.open("a") as fh:
                fh.write("\n# Reference per class dancer (decisions 77; scripts/m5/skin_refs.py)\n\n## Reference per "
                         "class dancer: working portraits of lead4, lead5, follow4 and the instructor (seeds 95-97), "
                         "S2.2's keys with them as references (98-101), the LTX take (102)\n")
    {"src": job_src, "portraits": job_portraits, "pmeasure": job_pmeasure, "psheet": job_psheet, "keys": job_keys,
     "measure": job_measure, "sheet": job_sheet, "crops": job_crops, "ppref": job_ppref, "take": job_take, "check": job_check}[a.job](a)


if __name__ == "__main__":
    main()
