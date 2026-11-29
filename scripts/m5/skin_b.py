"""M5 skin tone under route (b), part 2 (decisions 72; config/m5_skin.json): S2.2 and S6.3 at M4's accepted route (b)
settings, on the class in M5's working cast (blender/m5_skin.py: renders/m5/skin/shots/<shot>/), checked with the
fixed skin check (scripts/m4/crowd_take.py skincheck v2) and scripts/m4/hand_check.py; levers only if anyone is
lightened.

Route (b) as M4 has it (scripts/m4_look.py): each key the Blender final frame restyled by FLUX.2 [dev] at denoise 0.6
with the Follow's reference and face as images 1 and 2 (config frames), then LTX-2.3 with the union-control IC-LoRA on
the depth guide, the keys as its first (and last) frame, at the shot's year setting (config dial: S2.2 2015, guide 1.0
and both keys at 1.0; S6.3 2025, guide 0.7 off her silhouette at 0.45, first 0.85, the last key restyled with the lead
swapped at 0.6). Neither shot has a turn for the main couple, so no mid-turn keys (T3).

Jobs:
- prep: the depth guide as an MP4 and the 2025 setting's attention mask (m4_look.job_prep on this folder)
- keys --lever L: the keyframes, -> assets/gen/m5/skin/<shot>_<which>_<keytag>_s82.png
- take --lever L: LTX-2.3 -> renders/m5/skin/shots/<shot>/b_<lever>_s83.mp4
- check --lever L: the fixed skin check -> renders/m5/skin/checks/<shot>_<lever>.json/.jpg; the hand check
  (hand_check.py picks up every take under renders/m5/skin/shots/)
- sheet --lever L: per take, every dark-skinned dancer's face, Blender | take, with the numbers ->
  review/m5_skin_<shot>_<lever>.jpg
- restore --lever L: the last lever (logged as such), a tone restore to Blender's own tone inside the flagged people's
  skin -> b_<lever>+restore_s83.mp4
- encode --lever L: a passing take at 30 fps and at half speed, with the shot's draft audio for the 30 fps copy
- ppkeys --lever L+pp[NN]: the per-person lever, each dark-skinned dancer redrawn in L's keys by a masked pass with their
  own description, at config pp.denoise or NN/100
Levers (config/m5_skin.json levers): base, desc, descv, desc2, hold<NN>, skin<NN>, ref, ic<NN>, pp, joined with "+"
(desc+hold60).
Every prompt and seed is appended verbatim to log/prompts/m5_skin.md (m4_look.take).
Usage: .venv/bin/python -I scripts/m5/skin_b.py prep|keys|take|check|sheet|restore|encode [--shots S2.2,S6.3]
       [--lever base] [--dry-run]
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "m4"))
import m4_look as LK  # noqa: E402

CFG = LK.CFG
C5 = json.loads((ROOT / "config" / "m5_skin.json").read_text())
OUT = ROOT / C5["out"]
GEN = ROOT / C5["gen_out"]
# M5SKIN_SEEDS=m5_skin_repeat: the second seed pair (84, 85), for the best lever again
SEED_K, SEED_V = LK.SEEDS[__import__("os").environ.get("M5SKIN_SEEDS", "m5_skin")]
SUF = "" if SEED_V == LK.SEEDS["m5_skin"][1] else f"_s{SEED_V}"      # the repeat's checks and sheets keep their own names
W, H = CFG["size"]
LK.PROMPT_LOG = ROOT / "log" / "prompts" / "m5_skin.md"
LK.OUT = OUT
LK.shot_dir = lambda sid: OUT / "shots" / sid        # m4_look's prep and mask_video read this folder


def sd(sid):
    return OUT / "shots" / sid


def parts(lever):
    return lever.split("+")


def key_tag(lever):
    """The lever's part that changes the keys (desc, hold, ref); ic and the video prompt reuse the keys."""
    k = [p for p in parts(lever) if p in ("desc", "descv", "desc2", "ref") or p.startswith("hold") or p.startswith("skin")
         or p.startswith("pp")]
    k = ["desc" if p == "descv" else p for p in k]
    return "+".join(k) or "base"


def setting(sid):
    return LK.dial_setting(C5["shots"][sid]["setting"])


def window(sid):
    a, b = CFG["shots"][sid]["window"]
    return list(range(a, b + 1))


def key_frame(sid, which):
    fr = window(sid)
    return fr[0] if which == "first" else fr[-1]


def key_path(sid, which, lever):
    return GEN / f"{sid}_{which}_{key_tag(lever)}_s{SEED_K}.png"


def skin_meta(sid):
    return json.loads((sd(sid) / "skin" / "skin.json").read_text())


def in_view(sid, f, min_px=None):
    """The class dancers whose head is in the frame at f and whose bones' box is at least min_px tall, left to right:
    [(dancer, x, height)]."""
    M = skin_meta(sid)
    min_px = C5["desc_min_px"] if min_px is None else min_px
    out = []
    for c, v in M["codes"].items():
        row = M["frames"][str(f)].get(c)
        if not row or len(row) < 7 or row[3] - row[1] < min_px:
            continue
        hx, hy = row[4:6]
        if 0 <= hx < W and 0 <= hy < H and v["who"] not in CFG["shots"][sid]["couple"]:
            out.append((v["who"], hx, row[3] - row[1]))
    return sorted(out, key=lambda t: t[1])


def desc_text(sid, f, v2=False):
    """The desc lever's sentence: each class dancer in view at f, by where they are in the frame (desc: people_v1;
    desc2: people, matched to what Blender shows)."""
    items = []
    people = C5["people"] if v2 else C5["people_v1"]
    for who, x, h in in_view(sid, f):
        ph = people.get(who)
        if not ph:
            continue
        where = "on the left" if x < W / 3 else "in the middle" if x < 2 * W / 3 else "on the right"
        items.append(f"{where}, {ph}")
    return C5["desc_template"].format(list="; ".join(items)) if items else ""


def dark_people(sid):
    M = skin_meta(sid)
    return sorted({v["who"] for v in M["codes"].values() if v["desc"].get("skin") == "dark"})


def people_ids(sid, f):
    import crowd_take as CT
    ids, M = CT.skin_ids(f, sub="people_ids", base=sd(sid))
    return ids, M


def hold_map(sid, f, h):
    """The hold lever's denoise map: 1 on the room, h on every dark-skinned dancer's whole person (the whole-person
    ID render at f), grown 6 px and feathered 4 px as the crowd take's maps."""
    from PIL import Image, ImageFilter
    ids, M = people_ids(sid, f)
    dark = {int(c) for c, v in M["codes"].items() if v["desc"].get("skin") == "dark"}
    m = np.isin(ids, list(dark)).astype(np.uint8) * 255
    al = Image.fromarray(m).filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(4))
    a = np.asarray(al).astype(np.float32) / 255
    out = 1.0 - a * (1.0 - h)
    p = sd(sid) / "masks" / f"hold{int(round(h * 100))}_{f:04d}.png"
    p.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((out * 255 + 0.5).astype(np.uint8)).convert("RGB").save(p)
    return p


def skin_map(sid, f, h):
    """The skin lever's denoise map: 1 on everything, h on every dark-skinned dancer's visible skin only (the skin ID
    render at f), grown 3 px and feathered 3 px, so their hair and clothes are restyled freely."""
    from PIL import Image, ImageFilter
    import crowd_take as CT
    ids, M = CT.skin_ids(f, base=sd(sid))
    dark = {int(c) for c, v in M["codes"].items() if v["desc"].get("skin") == "dark"}
    m = np.isin(ids, list(dark)).astype(np.uint8) * 255
    al = Image.fromarray(m).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(3))
    a = np.asarray(al).astype(np.float32) / 255
    out = 1.0 - a * (1.0 - h)
    p = sd(sid) / "masks" / f"skin{int(round(h * 100))}_{f:04d}.png"
    p.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((out * 255 + 0.5).astype(np.uint8)).convert("RGB").save(p)
    return p


def ref_sheet(sid, f):
    """The ref lever's image: each dark-skinned dancer in view at f, head and shoulders from the Blender frame, side by
    side on grey, at least 256 px tall each."""
    from PIL import Image
    M = skin_meta(sid)
    im = Image.open(sd(sid) / "final" / f"{f:04d}.png").convert("RGB")
    tiles = []
    for c, v in M["codes"].items():
        if v["desc"].get("skin") != "dark":
            continue
        row = M["frames"][str(f)].get(c)
        if not row or len(row) < 7 or row[3] - row[1] < C5["desc_min_px"]:
            continue
        hx, hy, hr = row[4:7]
        if not (0 <= hx < W and 0 <= hy < H):
            continue
        h = max(24, 2.6 * hr)
        tiles.append(im.crop((int(hx - h), int(hy - h), int(hx + h), int(hy + 2.2 * h))).resize((256, 352)))
    sheet = Image.new("RGB", (max(1, len(tiles)) * 264 + 8, 368), (90, 90, 90))
    for i, t in enumerate(tiles):
        sheet.paste(t, (8 + i * 264, 8))
    p = sd(sid) / "masks" / f"refsheet_{f:04d}.png"
    p.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(p)
    return p, len(tiles)


def job_prep(a):
    for sid in a.shots:
        LK.job_prep(argparse.Namespace(shots=[sid], fps=0))


def job_keys(a):
    F = CFG["frames"]
    for sid in a.shots:
        S = CFG["shots"][sid]
        for which in C5["shots"][sid]["keys"]:
            swap = which.endswith("_swap")
            f = key_frame(sid, "first" if which == "first" else "last")
            src = sd(sid) / "final" / f"{f:04d}.png"
            refs = LK.refs_for(a.dry_run)
            r0 = LK.up(src, f"m5skin_{sid}_final_{f:04d}.png", a.dry_run)
            lead_text = CFG["dial"]["lead_swap_text"] if swap else None
            prompt = LK.fill(F["prompt"], S["year"], LK.lead_of(sid), lead_text)
            ps = parts(a.lever)
            extra = {}
            if "desc" in ps or "descv" in ps or "desc2" in ps:
                d = desc_text(sid, f, v2="desc2" in ps)
                pl = "Her partner is " + (lead_text or CFG["people"][LK.lead_of(sid)]) + "."
                assert pl in prompt
                prompt = prompt.replace(pl, pl + " " + d)
                extra["desc"] = d
            mask = None
            for p in ps:
                if p.startswith("hold") or p.startswith("skin"):
                    h = int(p[4:]) / 100
                    mp = hold_map(sid, f, h) if p.startswith("hold") else skin_map(sid, f, h)
                    mask = LK.up(mp, f"m5skin_{sid}_{mp.name}", a.dry_run)
                    extra["denoise_map"] = str(mp.relative_to(ROOT))
                    extra["hold"] = h
            if "ref" in ps:
                rp, n = ref_sheet(sid, f)
                refs = refs + [LK.up(rp, f"m5skin_{sid}_{rp.name}", a.dry_run)]
                prompt += (" Image 3 shows the dark-skinned dancers of the class as they look in this frame: each keeps "
                           "exactly that skin tone." if n else "")
                extra["ref_sheet"] = str(rp.relative_to(ROOT))
            seed = SEED_K
            g = LK.flux_graph(prompt, seed, W, H, refs=refs, init=r0, denoise=F["denoise"], mask=mask,
                              prefix=f"m5/skin_{sid}_{which}")
            LK.take("m5skin_keys", g, key_path(sid, which, a.lever),
                    {"seed": seed, "prompt": prompt, "shot": sid, "frame": f, "lead_swap": swap, "denoise": F["denoise"],
                     "init": str(src.relative_to(ROOT)), "refs": ["follow_ref", "follow_face"] + (["ref_sheet"] if "ref" in ps else []),
                     "lever": a.lever, "key_tag": key_tag(a.lever), "cast": "config/m5_cast.json", **extra}, a.dry_run)


def person_mask(sid, f, who, grow=9, feather=6):
    """One person's whole-person ID region at f, grown and feathered: 1 on them, 0 elsewhere (the pp pass's map)."""
    from PIL import Image, ImageFilter
    ids, M = people_ids(sid, f)
    code = next(int(c) for c, v in M["codes"].items() if v["who"] == who)
    m = (ids == code).astype(np.uint8) * 255
    if not m.any():
        return None
    al = Image.fromarray(m).filter(ImageFilter.MaxFilter(2 * grow + 1)).filter(ImageFilter.GaussianBlur(feather))
    p = sd(sid) / "masks" / f"pp_{who}_{f:04d}.png"
    p.parent.mkdir(parents=True, exist_ok=True)
    al.convert("RGB").save(p)
    return p


def job_ppkeys(a):
    """The per-person lever (pp, "regional prompting" by passes): from a lever's keys (--lever desc2+pp starts from
    desc2's), each dark-skinned dancer in view at the key's frame redrawn in turn by a masked FLUX.2 pass on their own
    whole-person region (people_ids, grown 9 px, feathered 6) at config pp.denoise, with a prompt naming only them
    (config people), chained person to person -> the lever's key."""
    PP = C5["pp"]
    for sid in a.shots:
        for which in C5["shots"][sid]["keys"]:
            f = key_frame(sid, "first" if which == "first" else "last")
            base_lever = "+".join(p for p in parts(a.lever) if not p.startswith("pp"))
            ppd = [int(p[2:]) / 100 for p in parts(a.lever) if p.startswith("pp") and p[2:]]
            den = ppd[0] if ppd else PP["denoise"]
            cur = key_path(sid, which, base_lever)
            dst = key_path(sid, which, a.lever)
            if dst.exists():
                print(f"skip {dst} (exists)")
                continue
            dark = [w for w, x, h in in_view(sid, f) if w in dark_people(sid)]
            steps = []
            for i, who in enumerate(dark):
                mp = person_mask(sid, f, who)
                if mp is None:
                    continue
                x = next(x for w, x, h in in_view(sid, f) if w == who)
                where = "on the left" if x < W / 3 else "in the middle" if x < 2 * W / 3 else "on the right"
                prompt = PP["prompt"].format(where=where, person=C5["people"][who], guardrails=CFG["guardrails"])
                out = dst if i == len(dark) - 1 else dst.with_name(dst.stem + f"_pp{i}_{who}.png")
                r0 = LK.up(cur, f"m5skin_pp_{sid}_{which}_{i}_in.png", a.dry_run)
                rm = LK.up(mp, f"m5skin_pp_{sid}_{which}_{who}.png", a.dry_run)
                g = LK.flux_graph(prompt, SEED_K, W, H, init=r0, denoise=den, mask=rm,
                                  prefix=f"m5/skin_pp_{sid}_{which}")
                LK.take("m5skin_ppkeys", g, out, {"seed": SEED_K, "prompt": prompt, "shot": sid, "frame": f,
                                                  "who": who, "denoise": den, "init": str(cur.relative_to(ROOT)),
                                                  "mask": str(mp.relative_to(ROOT)), "lever": a.lever}, a.dry_run)
                cur = out
                steps.append(who)
            print(sid, which, "pp:", steps)


def take_path(sid, lever):
    return sd(sid) / f"b_{lever}_s{SEED_V}.mp4"


def job_take(a):
    for sid in a.shots:
        st = setting(sid)
        fr = window(sid)
        n = len(fr)
        keys = C5["shots"][sid]["keys"]
        first = LK.up(key_path(sid, "first", a.lever), f"m5skin_{sid}_first_{key_tag(a.lever)}.png", a.dry_run)
        last = None
        if st["last_frame"] is not None:
            lk = [k for k in keys if k != "first"][0]
            last = LK.up(key_path(sid, lk, a.lever), f"m5skin_{sid}_{lk}_{key_tag(a.lever)}.png", a.dry_run)
        guide = LK.up(sd(sid) / "guides" / "depth.mp4", f"m5skin_{sid}_depth.mp4", a.dry_run)
        mask = None
        if st["others_weight"] < 1.0:
            mask = LK.up(LK.mask_video(sid, st["others_weight"]), f"m5skin_{sid}_mask_w{st['others_weight']:.2f}.mp4",
                         a.dry_run)
        prompt = LK.video_prompt(sid, st)
        ps = parts(a.lever)
        extra = {}
        if "descv" in ps:
            d = desc_text(sid, fr[0])
            prompt += " " + d
            extra["desc"] = d
        ic = 1.0
        for p in ps:
            if p.startswith("ic"):
                ic = int(p[2:]) / 100
        g = LK.ltx_graph(prompt, SEED_V, n, first=first, first_strength=st["first_frame"], guide=guide,
                         guide_strength=st["guide_strength"], mask=mask, last=last, last_strength=st["last_frame"] or 0.0,
                         fps=CFG["fps"], prefix=f"m5/skin_{sid}_{a.lever}", ic_strength=ic)
        LK.take("m5skin_take", g, take_path(sid, a.lever),
                {"seed": SEED_V, "prompt": prompt, "shot": sid, "frames": n, "fps": CFG["fps"], "dial": st,
                 "guide": "depth", "ic_strength": ic, "lever": a.lever,
                 "keys": [str(key_path(sid, k, a.lever).relative_to(ROOT)) for k in keys], **extra}, a.dry_run)


# ---------------------------------------------------------------- checks (CPU)

def check_stem(sid, lever):
    return OUT / "checks" / f"{sid}_{lever}{SUF}"


def job_check(a):
    import crowd_take as CT
    (OUT / "checks").mkdir(parents=True, exist_ok=True)
    for sid in a.shots:
        p = take_path(sid, a.lever) if not a.take else Path(a.take)
        name = f"{sid}_{a.lever}{SUF}"
        r = CT.skincheck(p, sd(sid) / "final", sd(sid), window(sid), check_stem(sid, a.lever), name)
        dk = [w for w in r["dark_faces"]]
        print(f"{name}: {r['faces_measured']} faces, dark {dk}; flagged {r['flagged']} {r['flag_why']}")
    import hand_check as HC
    HC.run("all", make_sheet=False, quiet=True)
    for sid in a.shots:
        tid = f"m5skin_{sid}_{take_path(sid, a.lever).stem}"
        js = HC.OUT / f"{tid}.json"
        if js.exists():
            print(HC.line(json.loads(js.read_text())))


def job_sheet(a):
    """Per take: every dark-skinned dancer measured (rows), at up to 6 samples spread over the take, Blender | take,
    each with its shift against the grade and absolute (stops) and L* Blender -> take; the light-skinned faces it was
    compared with listed; flagged rows in red."""
    from PIL import Image, ImageDraw, ImageFont
    import crowd_take as CT
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
    for sid in a.shots:
        res = json.loads(check_stem(sid, a.lever).with_name(check_stem(sid, a.lever).name + ".json").read_text())
        fr = window(sid)
        take = ROOT / res["take_path"]
        tf = CT.frames_of(take, len(fr))
        M = skin_meta(sid)
        inv = {v["who"]: k for k, v in M["codes"].items()}
        P = res["people"]
        dark = [w for w in P if P[w]["skin"] == "dark" and "face" in P[w]]
        # dark-skinned dancers in view but not measured (under the size bars): shown too, unmeasured
        seen_dark = [w for w in dark_people(sid) if w not in dark and any(
            len(M["frames"][f_].get(inv[w], [])) >= 7 and 0 <= M["frames"][f_][inv[w]][4] < W and
            0 <= M["frames"][f_][inv[w]][5] < H for f_ in M["frames"])]
        rows_w = sorted(dark, key=lambda w: (w not in res["flagged"], w)) + seen_dark
        T_ = 150
        n_c = 6
        sheet = Image.new("RGB", (230 + n_c * (2 * T_ + 6), 50 + len(rows_w) * (T_ + 10)), (12, 12, 12))
        d = ImageDraw.Draw(sheet)
        d.text((6, 4), f"{sid} {a.lever} ({res['take_path']}): every dark-skinned dancer, Blender | take; "
                       f"{len(res['flagged'])} flagged of {res['faces_measured']} faces: {', '.join(res['flagged']) or 'none'}",
               fill=(255, 225, 120), font=fb)
        d.text((6, 26), "cell: frame, shift against the grade / absolute (stops), L* Blender>take; the grade is the tone map of "
                        "everything that isn't skin (skin check v2)", fill=(200, 200, 200), font=font)
        pad = 220
        cache = {}
        for j, w in enumerate(rows_w):
            y = 50 + j * (T_ + 10)
            fc = P.get(w, {}).get("face")
            col = (255, 90, 90) if w in res["flagged"] else (220, 220, 220)
            if fc:
                lab = (f"{w} (dark-skinned)\n{', '.join(res['flag_why'].get(w, [])) or 'not flagged'}\n"
                       f"vs grade {fc['median_stops']:+.2f} st\n{fc['median_dL']:+.1f} L*\nabsolute {fc['median_abs_stops']:+.2f} st\n"
                       f"L* {fc['L_b_median']} > {fc['L_t_median']}\nover {fc['samples']}, run {fc['longest_run']}" +
                       (f"\norder {fc['order_inverted']}/{fc['order_samples']}" if fc.get("order_samples") else "\norder: no lighter face"))
                rs = sorted([r for r in res["rows"] if r["who"] == w and r["part"] == "face"], key=lambda r: r["frame"])
                pick = [rs[int(round(i))] for i in np.linspace(0, len(rs) - 1, min(n_c, len(rs)))]
            else:
                lab = f"{w} (dark-skinned)\nnot measured:\nunder the size bars\n(80 px tall, 40 px\nof face skin)"
                fs = [int(f_) for f_ in sorted(M["frames"], key=int) if len(M["frames"][f_].get(inv[w], [])) >= 7]
                pick = [{"frame": fs[int(round(i))]} for i in np.linspace(0, len(fs) - 1, min(n_c, len(fs)))] if fs else []
            d.multiline_text((6, y + 2), lab, fill=col, font=font, spacing=2)
            for c, r in enumerate(pick):
                f = r["frame"]
                row = M["frames"][str(f)][inv[w]]
                hx, hy, hr = row[4:7]
                h = max(20, 2.4 * hr)
                bx = tuple(int(round(v)) + pad for v in (hx - h, hy - h, hx + h, hy + h))
                if f not in cache:
                    bl = np.asarray(Image.open(sd(sid) / "final" / f"{f:04d}.png").convert("RGB"))
                    cache[f] = tuple(Image.fromarray(np.pad(x, ((pad, pad), (pad, pad), (0, 0)))) for x in (bl, tf[fr.index(f)]))
                x = 230 + c * (2 * T_ + 6)
                sheet.paste(cache[f][0].crop(bx).resize((T_, T_), Image.LANCZOS), (x, y))
                sheet.paste(cache[f][1].crop(bx).resize((T_, T_), Image.LANCZOS), (x + T_, y))
                t = f"{f}" + (f" {r['rel']:+.2f}/{r['stops']:+.2f} L {r['L_b']:.0f}>{r['L_t']:.0f}" if "rel" in r else "")
                d.text((x + 2, y + 1), t, fill=(255, 255, 0), font=font)
        p = ROOT / "review" / f"m5_skin_{sid}_{a.lever}{SUF}.jpg"
        sheet.save(p, quality=88)
        print("->", p.relative_to(ROOT), sheet.size, round(p.stat().st_size / 1e6, 2), "MB")


def job_restore(a):
    """The last lever, logged as such (decisions 72): a tone restore to Blender's own tone. For each person the check
    flags as lighter or darker, inside their skin as Blender's ID render has it (every 4th frame, the nearest ID frame
    for the frames between; eroded erode_px, feathered feather_px), the take's L* is moved by the face's own measured
    shift against the grade at the nearest sample, so the person's skin sits at Blender's tone under the take's grade.
    The move is never past Blender's tone (it only removes the measured shift), never above max_stops, and only on
    flagged people; chroma (a*, b*) is left as drawn. -> b_<lever>+restore_s83.mp4 and its log row."""
    import cv2
    import crowd_take as CT
    from PIL import Image
    R = C5["restore"]
    for sid in a.shots:
        res = json.loads((OUT / "checks" / f"{sid}_{a.lever}.json").read_text())
        fr = window(sid)
        take = ROOT / res["take_path"]
        tf = CT.frames_of(take, len(fr))
        M = skin_meta(sid)
        inv = {v["who"]: int(k) for k, v in M["codes"].items()}
        who = [w for w in res["flagged"] if set(res["flag_why"][w]) & {"lighter", "darker", "order", "drawn light"}]
        if a.who:                          # only the people whose flag the eye confirmed as a tone change
            who = [w for w in who if w in a.who.split(",")]
        idf = sorted(int(f) for f in M["frames"])
        rows = {}
        for r in res["rows"]:
            if r["part"] == "face" and r["who"] in who:
                rows.setdefault(r["who"], {})[r["frame"]] = r
        od = sd(sid) / f"_restore_{a.lever}"
        od.mkdir(exist_ok=True)
        moves = {}
        for k, f in enumerate(fr):
            img = tf[k].astype(np.float32) / 255
            lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB)
            fi = min(idf, key=lambda x: abs(x - f))
            ids, _ = CT.skin_ids(fi, base=sd(sid))
            for w in who:
                rs = rows.get(w)
                if not rs:
                    continue
                fs = min(rs, key=lambda x: abs(x - f))
                r = rs[fs]
                # the target: Blender's own tone under the take's grade (grade_L); the move takes off the measured
                # shift only, capped
                dL = r["grade_L"] - r["L_t"]
                cap = abs(r["L_t"] - r["L_b"]) if np.sign(r["L_t"] - r["L_b"]) == -np.sign(dL) else abs(dL)
                dL = float(np.sign(dL) * min(abs(dL), cap))
                Ycur = ((r["L_t"] + 16) / 116) ** 3
                Ynew = ((r["L_t"] + dL + 16) / 116) ** 3
                if abs(np.log2((Ynew + 1e-4) / (Ycur + 1e-4))) > R["max_stops"]:
                    dL = 0.0
                m = (ids == inv[w]).astype(np.uint8)
                dx, dy = r.get("shift", [0, 0])
                m = CT.shift_mask(m, int(dx), int(dy))          # where the check found the face in the take
                if R["erode_px"]:
                    m = cv2.erode(m, np.ones((2 * R["erode_px"] + 1,) * 2, np.uint8))
                mf = cv2.GaussianBlur(m.astype(np.float32), (0, 0), R["feather_px"])
                lab[..., 0] = np.clip(lab[..., 0] + dL * mf, 0, 100)
                moves.setdefault(w, []).append(round(dL, 1))
            out = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
            Image.fromarray(np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8)).save(od / f"{f:04d}.png")
        dst = take_path(sid, f"{a.lever}+restore")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(CFG["fps"]), "-start_number", str(fr[0]),
                        "-i", str(od / "%04d.png"), "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", str(dst)],
                       check=True)
        summ = {w: {"frames": len(v), "dL_median": float(np.median(v)), "dL_range": [min(v), max(v)]} for w, v in moves.items()}
        (OUT / "checks" / f"{sid}_{a.lever}+restore_moves.json").write_text(json.dumps(summ, indent=1))
        print(sid, "restore ->", dst.relative_to(ROOT), summ)


def job_encode(a):
    """A passing take: 30 fps with the shot's draft audio (from the shot's own song time, as the M4 reviews), and half
    speed (silent)."""
    for sid in a.shots:
        src = take_path(sid, a.lever) if not a.take else Path(a.take).resolve()
        t0 = CFG["shots"][sid]["song"][0]          # the shot's own song time, as scripts/m4_review.py
        dst = src.with_name(src.stem + "_30fps.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-ss", f"{t0:.3f}", "-i",
                        str(ROOT / "audio" / "track" / "sugar-push-draft.wav"), "-map", "0:v", "-map", "1:a", "-shortest",
                        "-r", "30", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                        str(dst)], check=True)
        half = src.with_name(src.stem + "_half_speed.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-vf", "setpts=2.0*PTS", "-r", "30", "-an",
                        "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", str(half)], check=True)
        print(sid, "->", dst.relative_to(ROOT), half.relative_to(ROOT), "(audio from", t0, "s)")


def job_compare(a):
    """The levers side by side, for the eye: per shot, one row per take (Blender first), three frames (first, middle,
    last), each with the take's skin-check verdict on the dark-skinned dancers -> review/m5_skin_levers_<shot>.jpg."""
    from PIL import Image, ImageDraw, ImageFont
    import crowd_take as CT
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    levers = [l for l in a.levers.split(",") if l]
    w_, h_ = 512, 282
    for sid in a.shots:
        fr = window(sid)
        pick = [fr[0], fr[len(fr) // 2], fr[-1]]
        rows = [("Blender (route (a), the M5 cast)", [Image.open(sd(sid) / "final" / f"{f:04d}.png").convert("RGB") for f in pick], "")]
        for lv in levers:
            tp = take_path(sid, lv)
            if not tp.exists():
                continue
            tf = CT.frames_of(tp, len(fr))
            js = OUT / "checks" / f"{sid}_{lv}.json"
            v = ""
            if js.exists():
                r = json.loads(js.read_text())
                dk = [w for w in r["flagged"] if r["people"][w]["skin"] == "dark"]
                why = r["flag_why"]
                v = "skin check, dark-skinned flagged: " + (", ".join(f"{w} ({'/'.join(why[w])})" for w in dk) or "none")
            rows.append((f"{lv}", [Image.fromarray(tf[fr.index(f)]) for f in pick], v))
        sheet = Image.new("RGB", (3 * w_ + 8, len(rows) * (h_ + 22)), (12, 12, 12))
        d = ImageDraw.Draw(sheet)
        for i, (lab, ims, v) in enumerate(rows):
            y = i * (h_ + 22)
            d.text((4, y + 3), f"{sid} {lab}   {v}", fill=(255, 225, 120), font=font)
            for c, im in enumerate(ims):
                sheet.paste(im.resize((w_, h_), Image.LANCZOS), (c * (w_ + 4), y + 20))
        p = ROOT / "review" / f"m5_skin_levers_{sid}.jpg"
        sheet.save(p, quality=86)
        print("->", p.relative_to(ROOT), sheet.size, round(p.stat().st_size / 1e6, 2), "MB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job", choices=["prep", "keys", "ppkeys", "take", "check", "sheet", "restore", "encode", "compare"])
    ap.add_argument("--levers", default="base,desc,descv,hold60,hold40,desc+hold40,desc+hold60,skin60,desc+skin60,ref,desc+ref,desc+ic70",
                    help="compare: the takes, in order")
    ap.add_argument("--shots", default="S2.2,S6.3")
    ap.add_argument("--lever", default="base")
    ap.add_argument("--take", default="", help="check, encode: another take file")
    ap.add_argument("--who", default="", help="restore: only these people (the flags the eye confirmed)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    a.shots = [s for s in a.shots.split(",") if s]
    if not LK.PROMPT_LOG.exists():
        LK.PROMPT_LOG.write_text("# M5 skin tone under route (b): prompts and seeds\n\nVerbatim, in the order queued "
                                 "(scripts/m5/skin_b.py through scripts/m4_look.py take()). Models and settings: "
                                 "config/m4_look.json `models`, `frames`, `dial`; the test's own: config/m5_skin.json. "
                                 "Seeds: config/seeds.json m5_skin (82 the keyframes, 83 the LTX takes).\n")
    {"prep": job_prep, "keys": job_keys, "ppkeys": job_ppkeys, "take": job_take, "check": job_check, "sheet": job_sheet,
     "restore": job_restore, "encode": job_encode, "compare": job_compare}[a.job](a)


if __name__ == "__main__":
    main()
