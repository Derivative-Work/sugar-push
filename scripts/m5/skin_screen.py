"""M5 skin, lead4's follow-up (decisions 74; config/m5_skin.json `screen`): S2.2's lead4 under route (b) with desc2,
on the existing S2.2 build (renders/m5/skin/shots/S2.2/; no new Blender build: the footwork cache is the rig's until
round 25 lands).

Two arms, the same seeds (config/seeds.json m5_skin_screen: 86-93 the keys, 94 the LTX takes):
- desc2: desc2's first and last keys (521, 625) as scripts/m5/skin_b.py makes them, from the Blender frames;
- hair: the same, from source frames where lead4's hair is darkened in 2D to a dark charcoal grey, a stand-in for the
  cast's hair pass (decisions 70, question 11);
- hairw (added after the hair arm's first seeds drew the same keys as desc2): the hair arm's source frames with lead4
  described as they show her (config screen.hairw_lead4: short black hair), as desc2's rule would read after the
  hair pass. Her hair is her whole-person ID region (people_ids) less her skin
  with its holes filled (eyes, brows, lips), within 1.9 head radii of her head and above her chin, less the green
  shirt (a* < -3 and b* > 0); its linear light scaled so its 90th percentile sits at screen.hair_L90 L* (about lead5's
  black hair with a sheen), feathered 2 px. Nothing else in the frame changes.
Jobs:
- hair: the darkened source frames -> renders/m5/skin/shots/S2.2/source_hair/<f>.png, masks, review/m5_skin2_hair.jpg
- keys --arm desc2|hair: the keys on the 8 screen seeds -> assets/gen/m5/skin/screen/S2.2_<which>_<arm>_s<seed>.png
- measure: the skin check at each key (crowd_take.skincheck on the key image at its frame, against Blender's frame),
  lead4, follow4 and lead5's numbers -> renders/m5/skin/screen/measure.json
- sheet: per arm, every key's lane 4 and lead5, Blender | key, the numbers and the eye's verdicts (config screen.eye)
  -> review/m5_skin2_keys_<arm>.jpg
- take --arm A --seed S [--seed2 S2]: LTX-2.3 from that key pair (or S's first key and S2's last) at the 2015
  setting, seed 94 -> renders/m5/skin/shots/S2.2/b_screen_<arm>_k<S>[-<S2>]_s94.mp4
- check --arm A --seed S: the skin check and the hand check on the take; sheet as skin_b's -> review/m5_skin2_take_*.jpg
- s63: S6.3's desc2 takes (seeds 83, 85) by eye, where lead4 is: every 4th frame, the take's left half beside
  Blender's, to find her wherever the take put her -> review/m5_skin2_s63_lead4_s<seed>.jpg
Every prompt and seed is appended verbatim to log/prompts/m5_skin.md (m4_look.take), under the screen's heading.
Usage: .venv/bin/python -I scripts/m5/skin_screen.py hair|keys|measure|sheet|take|check|s63 [--arm desc2|hair] [--seed N]
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "m4"))
sys.path.insert(0, str(ROOT / "scripts" / "m5"))
import skin_b as SB  # noqa: E402  (sets m4_look's prompt log and output folder to M5 skin's)

LK = SB.LK
CFG = SB.CFG
C5 = SB.C5
SC = C5["screen"]
SID = "S2.2"
SD = SB.sd(SID)
GEN = SB.GEN / "screen"
OUT = SB.OUT / "screen"
SEEDS = LK.SEEDS["m5_skin_screen"]
KEY_SEEDS, TAKE_SEED = SEEDS[:8], SEEDS[8]
W, H = CFG["size"]
WHO = ("lead4", "follow4", "lead5")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def frames():
    return SB.window(SID)


def key_frames():
    fr = frames()
    return {"first": fr[0], "last": fr[-1]}


def key_path(which, arm, seed):
    return GEN / f"{SID}_{which}_{arm}_s{seed}.png"


def source(f, arm):
    return (SD / "final" if arm == "desc2" else SD / "source_hair") / f"{f:04d}.png"


def people_for(arm):
    """hairw: the hair arm with lead4 described as the darkened source shows her (screen.hairw_lead4), as desc2's own
    rule (describe what Blender shows) would read after the cast's hair pass."""
    P = dict(C5["people"])
    if arm == "hairw":
        P["lead4"] = SC["hairw_lead4"]
    return P


def gpu_guard():
    """Round 25's Blender renders come first: when a Blender process is on the GPU, free ComfyUI's models and wait
    until it has gone (logged)."""
    waited = False
    while True:
        r = subprocess.run(["nvidia-smi"], capture_output=True, text=True).stdout.lower()
        if "blender" not in r:
            break
        if not waited:
            print(time.strftime("%H:%M:%S"), "a Blender render is on the GPU: freeing ComfyUI's models and waiting",
                  flush=True)
            try:
                LK.free()
            except Exception as e:                       # noqa: BLE001
                print("free failed:", e, flush=True)
            waited = True
        time.sleep(15)
    if waited:
        print(time.strftime("%H:%M:%S"), "the GPU is free again", flush=True)


# ---------------------------------------------------------------- the hair arm's source frames

def hair_mask(f):
    import cv2
    import crowd_take as CT
    from PIL import Image
    pid, PM = CT.skin_ids(f, sub="people_ids", base=SD)
    sid, SM = CT.skin_ids(f, base=SD)
    code = next(int(c) for c, v in PM["codes"].items() if v["who"] == "lead4")
    scode = next(int(c) for c, v in SM["codes"].items() if v["who"] == "lead4")
    hx, hy, hr = SM["frames"][str(f)][str(scode)][4:7]
    img = np.asarray(Image.open(SD / "final" / f"{f:04d}.png").convert("RGB"))
    lab = cv2.cvtColor(img.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    yy, xx = np.mgrid[:H, :W]
    near = (xx - hx) ** 2 + (yy - hy) ** 2 <= (SC["hair_radius"] * hr) ** 2
    skin = (sid == scode).astype(np.uint8)
    # the face with its holes (eyes, brows, lashes, lips: other meshes) filled
    filled = skin.copy()
    ff = np.zeros((H + 2, W + 2), np.uint8)
    inv = (1 - skin).astype(np.uint8)
    cv2.floodFill(inv, ff, (0, 0), 0)
    filled = np.maximum(filled, inv)
    filled = cv2.dilate(filled, np.ones((5, 5), np.uint8)).astype(bool)
    shirt = (lab[..., 1] < -3) & (lab[..., 2] > 0)
    m = (pid == code) & ~filled & near & (yy < hy + SC["hair_below"] * hr) & ~shirt
    return m, img, lab, (hx, hy, hr)


def job_hair(a):
    import cv2
    from PIL import Image, ImageDraw, ImageFont
    (SD / "source_hair").mkdir(exist_ok=True)
    (SD / "masks").mkdir(exist_ok=True)
    Yv = lambda L: np.where(L > 8, ((L + 16) / 116) ** 3, L / 903.3)   # noqa: E731
    rep, tiles = {}, []
    for which, f in key_frames().items():
        m, img, lab, (hx, hy, hr) = hair_mask(f)
        L = lab[..., 0][m]
        p90 = float(np.percentile(L, 90))
        k = float(Yv(np.array(SC["hair_L90"])) / Yv(np.array(p90)))
        lin = np.where(img / 255 <= 0.04045, img / 255 / 12.92, ((img / 255 + 0.055) / 1.055) ** 2.4)
        a_ = cv2.GaussianBlur(m.astype(np.float32), (0, 0), SC["feather_px"])
        a_ = np.maximum(a_, m.astype(np.float32))[..., None]
        lin2 = lin * (1 - a_ + a_ * k)
        srgb = np.where(lin2 <= 0.0031308, lin2 * 12.92, 1.055 * np.power(lin2, 1 / 2.4) - 0.055)
        out = np.clip(srgb * 255 + 0.5, 0, 255).astype(np.uint8)
        Image.fromarray(out).save(SD / "source_hair" / f"{f:04d}.png")
        Image.fromarray(m.astype(np.uint8) * 255).save(SD / "masks" / f"hair_lead4_{f:04d}.png")
        lab2 = cv2.cvtColor(out.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
        rep[str(f)] = {"px": int(m.sum()), "L_before": [round(float(v), 1) for v in np.percentile(L, [50, 90, 99])],
                       "L_after": [round(float(v), 1) for v in np.percentile(lab2[..., 0][m], [50, 90, 99])],
                       "scale": round(k, 3), "stops": round(float(np.log2(k)), 2),
                       "changed_outside": int((np.abs(out.astype(int) - img.astype(int)).max(-1) > 0)[
                           ~(cv2.dilate(m.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool))].sum())}
        r_ = int(3 * hr)
        box = (int(hx) - r_, int(hy) - r_, int(hx) + r_, int(hy) + r_)
        tiles.append((f, Image.fromarray(img).crop(box).resize((360, 360)), Image.fromarray(out).crop(box).resize((360, 360))))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "hair.json").write_text(json.dumps(rep, indent=1))
    font = ImageFont.truetype(FONT, 14)
    sheet = Image.new("RGB", (2 * 740, 400), (12, 12, 12))
    d = ImageDraw.Draw(sheet)
    for i, (f, b, h) in enumerate(tiles):
        sheet.paste(b, (i * 740, 30))
        sheet.paste(h, (i * 740 + 370, 30))
        r = rep[str(f)]
        d.text((i * 740 + 4, 6), f"{f}: Blender | lead4's hair darkened ({r['stops']:+.2f} stops; L* p50/p90/p99 "
                                 f"{r['L_before']} -> {r['L_after']})", fill=(255, 225, 120), font=font)
    sheet.save(ROOT / "review" / "m5_skin2_hair.jpg", quality=88)
    print(json.dumps(rep), "-> review/m5_skin2_hair.jpg")


# ---------------------------------------------------------------- keys

def job_keys(a):
    """desc2's keys exactly as skin_b.py job_keys makes them (the Follow's references, M4's keyframe prompt with the
    class described, denoise 0.6), from the arm's source frames, on the screen's seeds."""
    F = CFG["frames"]
    S = CFG["shots"][SID]
    seeds = [int(x) for x in a.seeds.split(",")] if a.seeds else KEY_SEEDS
    GEN.mkdir(parents=True, exist_ok=True)
    for seed in seeds:
        for which, f in key_frames().items():
            out = key_path(which, a.arm, seed)
            if out.exists():
                continue
            if not a.dry_run:
                gpu_guard()
            src = source(f, a.arm)
            refs = LK.refs_for(a.dry_run)
            r0 = LK.up(src, f"m5skin2_{a.arm}_{f:04d}.png", a.dry_run)
            prompt = LK.fill(F["prompt"], S["year"], LK.lead_of(SID))
            SB.C5["people"] = people_for(a.arm)            # (desc_text reads C5["people"])
            d = SB.desc_text(SID, f, v2=True)
            pl = "Her partner is " + CFG["people"][LK.lead_of(SID)] + "."
            assert pl in prompt
            prompt = prompt.replace(pl, pl + " " + d)
            g = LK.flux_graph(prompt, seed, W, H, refs=refs, init=r0, denoise=F["denoise"], prefix=f"m5/skin2_{which}")
            LK.take("m5skin2_keys", g, out, {"seed": seed, "prompt": prompt, "shot": SID, "frame": f, "arm": a.arm,
                                             "denoise": F["denoise"], "init": str(src.relative_to(ROOT)),
                                             "refs": ["follow_ref", "follow_face"], "desc": d,
                                             "cast": "config/m5_cast.json"}, a.dry_run)


# ---------------------------------------------------------------- the check at the key

def job_measure(a):
    import contextlib
    import io
    import crowd_take as CT
    OUT.mkdir(parents=True, exist_ok=True)
    res = json.loads((OUT / "measure.json").read_text()) if (OUT / "measure.json").exists() else {}
    for arm in ("desc2", "hair", "hairw"):
        for seed in KEY_SEEDS:
            for which, f in key_frames().items():
                kp = key_path(which, arm, seed)
                if not kp.exists():
                    continue
                tag = f"{arm}_{which}_s{seed}"
                with contextlib.redirect_stdout(io.StringIO()):
                    r = CT.skincheck(kp, SD / "final", SD, [f], OUT / f"key_{tag}", tag)
                row = {}
                for who in WHO:
                    rr = [x for x in r["rows"] if x["who"] == who and x["part"] == "face"]
                    if rr:
                        x = rr[0]
                        row[who] = {k: x.get(k) for k in ("stops", "rel", "flag_stops", "flag_dL", "L_b", "L_t", "frac",
                                                          "judged", "order_inverted", "order_ref_L_t", "shift")}
                res[tag] = row
    (OUT / "measure.json").write_text(json.dumps(res, indent=1))
    for k, v in sorted(res.items()):
        print(k, {w: (x["flag_stops"], x["L_b"], x["L_t"], x.get("order_inverted")) for w, x in v.items()})


def job_sheet(a):
    """Per arm: one row per seed, the first and last keys beside Blender's frames, cut to where lane 4 (lead4 leading
    follow4) and lead5 dance (config screen.crop), with the check's numbers at the key and the eye's verdict (config
    screen.eye)."""
    import textwrap
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(FONT, 12)
    fb = ImageFont.truetype(FONT, 14)
    meas = json.loads((OUT / "measure.json").read_text())
    eye = SC.get("eye", {})
    x0, y0, x1, y1 = SC["crop"]
    TXT = 360
    cw, ch = (x1 - x0) // 2, (y1 - y0) // 2
    for arm in (a.arm.split(",") if a.arm else ("desc2", "hair", "hairw")):
        rows = []
        for seed in KEY_SEEDS:
            if not any(key_path(w, arm, seed).exists() for w in ("first", "last")):
                continue
            im = Image.new("RGB", (TXT + 4 * cw + 12, ch + 26), (12, 12, 12))
            d = ImageDraw.Draw(im)
            ev = eye.get(f"{arm}_s{seed}", {})
            lab = [f"{arm}, seed {seed}"]
            for which, f in key_frames().items():
                m = meas.get(f"{arm}_{which}_s{seed}", {})
                lab.append(f"{which} ({f}), the check:")
                for who in WHO:
                    x = m.get(who)
                    if x:
                        lab.append(f"  {who} {x['flag_stops']:+.2f} st, L* {x['L_b']:.0f}>{x['L_t']:.0f}"
                                   + (" ORDER" if x.get("order_inverted") else ""))
                if ev.get(which):
                    lab += textwrap.wrap("eye: " + ev[which], 50, initial_indent="  ", subsequent_indent="    ")
            if ev.get("verdict"):
                lab += textwrap.wrap("verdict: " + ev["verdict"], 50)
            d.multiline_text((4, 4), "\n".join(lab), fill=(255, 120, 120) if ev.get("verdict", "").startswith("fails")
                             else (220, 220, 220), font=font, spacing=2)
            for c, (which, f) in enumerate(key_frames().items()):
                kp = key_path(which, arm, seed)
                bl = Image.open(SD / "final" / f"{f:04d}.png").convert("RGB").crop((x0, y0, x1, y1)).resize((cw, ch))
                x = TXT + c * (2 * cw + 6)
                im.paste(bl, (x, 22))
                if kp.exists():
                    im.paste(Image.open(kp).convert("RGB").crop((x0, y0, x1, y1)).resize((cw, ch)), (x + cw, 22))
                d.text((x + 2, 4), f"{which} key ({f}): Blender | key, seed {seed}", fill=(255, 255, 0), font=font)
            rows.append(im)
        head = Image.new("RGB", (rows[0].width, 30), (30, 30, 46))
        ImageDraw.Draw(head).text((6, 6), f"S2.2 desc2 keys, arm '{arm}'"
                                  + {"desc2": "", "hair": " (lead4's hair darkened in the source frames)",
                                     "hairw": " (lead4's hair darkened, and described as short black hair)"}[arm]
                                  + ": lane 4 (lead4, green shirt, leads follow4, mauve) and lead5 (striped shirt); "
                                    "the check at the key (both-ways shift, L*) and the eye", fill=(255, 225, 120), font=fb)
        sheet = Image.new("RGB", (rows[0].width, 30 + sum(r.height for r in rows)), (12, 12, 12))
        sheet.paste(head, (0, 0))
        y = 30
        for r in rows:
            sheet.paste(r, (0, y))
            y += r.height
        p = ROOT / "review" / f"m5_skin2_keys_{arm}.jpg"
        sheet.save(p, quality=84)
        print("->", p.relative_to(ROOT), sheet.size, round(p.stat().st_size / 1e6, 2), "MB")


# ---------------------------------------------------------------- takes

def take_path(arm, seed, seed2=0):
    k = f"{seed}" if not seed2 or seed2 == seed else f"{seed}-{seed2}"
    return SD / f"b_screen_{arm}_k{k}_s{TAKE_SEED}.mp4"


def job_take(a):
    st = SB.setting(SID)
    fr = frames()
    s2 = a.seed2 or a.seed                          # a mixed pair: the first key of one seed, the last of another
    first = LK.up(key_path("first", a.arm, a.seed), f"m5skin2_{a.arm}_first_k{a.seed}.png", a.dry_run)
    last = LK.up(key_path("last", a.arm, s2), f"m5skin2_{a.arm}_last_k{s2}.png", a.dry_run)
    guide = LK.up(SD / "guides" / "depth.mp4", "m5skin_S2.2_depth.mp4", a.dry_run)
    prompt = LK.video_prompt(SID, st)
    if not a.dry_run:
        gpu_guard()
    g = LK.ltx_graph(prompt, TAKE_SEED, len(fr), first=first, first_strength=st["first_frame"], guide=guide,
                     guide_strength=st["guide_strength"], mask=None, last=last, last_strength=st["last_frame"] or 0.0,
                     fps=CFG["fps"], prefix=f"m5/skin2_{a.arm}_k{a.seed}")
    LK.take("m5skin2_take", g, take_path(a.arm, a.seed, s2),
            {"seed": TAKE_SEED, "prompt": prompt, "shot": SID, "frames": len(fr), "fps": CFG["fps"], "dial": st,
             "guide": "depth", "arm": a.arm, "keys": [str(key_path("first", a.arm, a.seed).relative_to(ROOT)),
                                                     str(key_path("last", a.arm, s2).relative_to(ROOT))]}, a.dry_run)


def job_check(a):
    """The skin check and the hand check on a screen take, and skin_b's sheet of every dark-skinned dancer."""
    import crowd_take as CT
    tp = take_path(a.arm, a.seed, a.seed2)
    lever = "screen_" + tp.stem[len("b_screen_"):].rsplit("_s", 1)[0]
    stem = SB.OUT / "checks" / f"{SID}_{lever}"
    r = CT.skincheck(tp, SD / "final", SD, frames(), stem, f"{SID}_{lever}")
    print(f"{SID}_{lever}: {r['faces_measured']} faces, dark {r['dark_faces']}; flagged {r['flagged']} {r['flag_why']}")
    import hand_check as HC
    HC.run("all", make_sheet=False, quiet=True)
    js = HC.OUT / f"m5skin_{SID}_{tp.stem}.json"
    if js.exists():
        print(HC.line(json.loads(js.read_text())))
    # skin_b's per-dancer sheet, named for the screen
    SB.take_path = lambda sid, lv: tp                   # noqa: E731
    SB.job_sheet(argparse.Namespace(shots=[SID], lever=lever))
    src = ROOT / "review" / f"m5_skin_{SID}_{lever}.jpg"
    dst = ROOT / "review" / f"m5_skin2_take_{lever[len('screen_'):]}.jpg"
    src.replace(dst)
    print("->", dst.relative_to(ROOT))


def job_s63(a):
    """S6.3's desc2 takes by eye, to find lead4 wherever the take put her: every 4th frame, Blender's frame and the
    take's side by side at full width (scaled), lane 4's Blender place boxed for orientation."""
    import crowd_take as CT
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(FONT, 13)
    sd = SB.sd("S6.3")
    fr = SB.window("S6.3")
    M = json.loads((sd / "skin" / "skin.json").read_text())
    inv = {v["who"]: k for k, v in M["codes"].items()}
    for seed in (83, 85):
        tf = CT.frames_of(sd / f"b_desc2_s{seed}.mp4", len(fr))
        pick = fr[::8] + ([fr[-1]] if (len(fr) - 1) % 8 else [])
        w_, h_ = 640, 352
        sheet = Image.new("RGB", (2 * w_ + 6, len(pick) * (h_ + 18)), (12, 12, 12))
        d = ImageDraw.Draw(sheet)
        for i, f in enumerate(pick):
            bl = Image.open(sd / "final" / f"{f:04d}.png").convert("RGB")
            tk = Image.fromarray(tf[fr.index(f)])
            row = M["frames"][str(f)].get(inv["lead4"], [])
            for j, im in enumerate((bl, tk)):
                im2 = im.resize((w_, h_))
                if len(row) >= 7:
                    hx, hy, hr = (v / 2 for v in row[4:7])
                    ImageDraw.Draw(im2).rectangle((hx - 2 * hr, hy - 2 * hr, hx + 2 * hr, hy + 2 * hr), outline=(255, 60, 60))
                sheet.paste(im2, (j * (w_ + 6), i * (h_ + 18) + 18))
            d.text((4, i * (h_ + 18) + 2), f"S6.3 frame {f}: Blender | desc2 take s{seed} (red: lead4's Blender place)",
                   fill=(255, 225, 120), font=font)
        p = ROOT / "review" / f"m5_skin2_s63_lead4_s{seed}.jpg"
        sheet.save(p, quality=82)
        print("->", p.relative_to(ROOT), sheet.size, round(p.stat().st_size / 1e6, 2), "MB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job", choices=["hair", "keys", "measure", "sheet", "take", "check", "s63"])
    ap.add_argument("--arm", default="desc2")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--seed2", type=int, default=0, help="take, check: the last key's seed, when it isn't --seed's")
    ap.add_argument("--seeds", default="", help="keys: only these seeds")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.job in ("keys", "take") and not a.dry_run:
        with LK.PROMPT_LOG.open("a") as fh:
            if "## Lead4's follow-up" not in LK.PROMPT_LOG.read_text():
                fh.write("\n# Lead4's follow-up (decisions 74; scripts/m5/skin_screen.py)\n\n## Lead4's follow-up: "
                         "desc2's S2.2 keys screened on seeds 86-93 (m5_skin_screen), as built and with lead4's hair "
                         "darkened in the source frames; the best key pair of each to LTX on seed 94\n")
    {"hair": job_hair, "keys": job_keys, "measure": job_measure, "sheet": job_sheet, "take": job_take,
     "check": job_check, "s63": job_s63}[a.job](a)


if __name__ == "__main__":
    main()
