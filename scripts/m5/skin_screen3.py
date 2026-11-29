"""M5 skin, the screen with true descriptions (decisions 78; config/m5_skin.json `screen3`): route (b)'s method as it
would run in production, on S2.2 and S6.3's existing builds (renders/m5/skin/shots/<shot>/; no new Blender build;
round 26's renders come first, skin_screen.gpu_guard).

- keys: desc2's keys exactly as scripts/m5/skin_b.py makes them (M4's keyframe prompt at the shot's year, the Follow's
  two references, img2img at 0.6 from Blender's final frame, S6.3's last key with the 2025 lead swap) with the class
  described by the corrected descriptions (people, v3; S6.3's partners after rotation 1 from screen3.people_shot), the
  first and last keys of both shots on m5_skin_screen3[0:8], seed by seed -> assets/gen/m5/skin/screen3/<shot>_<which>_s<seed>.png
- measure: the skin check at each key against Blender's frame -> renders/m5/skin/screen3/measure.json
- crops: per shot and key, every criterion's person (screen3.criteria: the described dancers in view and the main
  couple), Blender | 8 seeds, cut around their head and chest -> review/m5_skin4_crops_<shot>_<which>.jpg
- sheet: per shot, each seed's two keys beside Blender's frames with the check and the eye -> review/m5_skin4_keys_<shot>.jpg
- tally: per shot and criterion, how many of the 8 keys hold (screen3.eye) -> renders/m5/skin/screen3/tally.json
- take --shot S --first A --last B: LTX-2.3 at the shot's setting from A's first key and B's last, seed
  m5_skin_screen3[8] -> renders/m5/skin/shots/<shot>/b_screen3_k<A>[-<B>]_s111.mp4
- check --shot S --first A --last B: the skin check, the hand check, skin_b's sheet -> review/m5_skin4_take_<shot>_k<..>.jpg
Prompts and seeds verbatim in log/prompts/m5_skin.md under "The screen with true descriptions".
Usage: .venv/bin/python -I scripts/m5/skin_screen3.py keys|measure|crops|sheet|tally|take|check [--shot S] [...]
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
SC = C5["screen3"]
SHOTS = ("S2.2", "S6.3")
SEEDS = LK.SEEDS["m5_skin_screen3"]
KEY_SEEDS, TAKE_SEED = SEEDS[:8], SEEDS[8]
GEN = SB.GEN / "screen3"
OUT = SB.OUT / "screen3"
W, H = CFG["size"]
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
PEOPLE_V3 = dict(C5["people"])


def people_for(sid):
    P = dict(PEOPLE_V3)
    P.update({k: v for k, v in SC["people_shot"].get(sid, {}).items() if not k.startswith("_")})
    return P


def key_frames(sid):
    fr = SB.window(sid)
    return {w: (fr[0] if w == "first" else fr[-1]) for w in C5["shots"][sid]["keys"]}


def kname(which):
    return "first" if which == "first" else "last"


def key_path(sid, which, seed):
    return GEN / f"{sid}_{kname(which)}_s{seed}.png"


def key_prompt(sid, which, f):
    F = CFG["frames"]
    S = CFG["shots"][sid]
    swap = which.endswith("_swap")
    lead_text = CFG["dial"]["lead_swap_text"] if swap else None
    prompt = LK.fill(F["prompt"], S["year"], LK.lead_of(sid), lead_text)
    SB.C5["people"] = people_for(sid)                    # desc_text reads C5["people"]
    d = SB.desc_text(sid, f, v2=True)
    pl = "Her partner is " + (lead_text or CFG["people"][LK.lead_of(sid)]) + "."
    assert pl in prompt
    return prompt.replace(pl, pl + " " + d), d, swap


def job_keys(a):
    F = CFG["frames"]
    GEN.mkdir(parents=True, exist_ok=True)
    seeds = [int(x) for x in a.seeds.split(",")] if a.seeds else KEY_SEEDS
    shots = a.shot.split(",") if a.shot else SHOTS
    for seed in seeds:
        for sid in shots:
            for which, f in key_frames(sid).items():
                out = key_path(sid, which, seed)
                if out.exists():
                    continue
                if not a.dry_run:
                    SS.gpu_guard()
                src = SB.sd(sid) / "final" / f"{f:04d}.png"
                refs = LK.refs_for(a.dry_run)
                r0 = LK.up(src, f"m5skin_{sid}_final_{f:04d}.png", a.dry_run)
                prompt, d, swap = key_prompt(sid, which, f)
                g = LK.flux_graph(prompt, seed, W, H, refs=refs, init=r0, denoise=F["denoise"],
                                  prefix=f"m5/skin4_{sid}_{kname(which)}")
                LK.take("m5skin4_keys", g, out, {"seed": seed, "prompt": prompt, "shot": sid, "frame": f,
                                                 "lead_swap": swap, "denoise": F["denoise"],
                                                 "init": str(src.relative_to(ROOT)), "refs": ["follow_ref", "follow_face"],
                                                 "desc": d, "people": "v3" + (" + screen3.people_shot" if sid in
                                                                              SC["people_shot"] else ""),
                                                 "cast": "config/m5_cast.json"}, a.dry_run)


def job_measure(a):
    import contextlib
    import io
    import crowd_take as CT
    OUT.mkdir(parents=True, exist_ok=True)
    res = {}
    for sid in SHOTS:
        for seed in KEY_SEEDS:
            for which, f in key_frames(sid).items():
                kp = key_path(sid, which, seed)
                if not kp.exists():
                    continue
                tag = f"{sid}_{kname(which)}_s{seed}"
                with contextlib.redirect_stdout(io.StringIO()):
                    r = CT.skincheck(kp, SB.sd(sid) / "final", SB.sd(sid), [f], OUT / f"key_{tag}", tag)
                row = {}
                for x in r["rows"]:
                    if x["part"] == "face":
                        row[x["who"]] = {k: x.get(k) for k in ("stops", "rel", "flag_stops", "flag_dL", "L_b", "L_t",
                                                               "judged", "order_inverted")}
                res[tag] = row
    (OUT / "measure.json").write_text(json.dumps(res, indent=1))
    bar = CFG["crowd"]["take"]["skincheck"]["drawn_light"]
    for k, v in sorted(res.items()):
        hit = {w: (x["flag_stops"], x["L_b"], x["L_t"]) for w, x in v.items()
               if x["flag_stops"] is not None and x["flag_dL"] is not None
               and (x["flag_stops"] >= bar["stops"] and x["flag_dL"] >= bar["dL"])}
        print(k, "drawn light:", hit or "-")


def heads(sid, f):
    M = SB.skin_meta(sid)
    out = {}
    for c, v in M["codes"].items():
        r = M["frames"][str(f)].get(c)
        if r and len(r) >= 7:
            out[v["who"]] = r[4:7]
    S = CFG["shots"][sid]
    fol, lead = S["couple"]
    if fol in out:
        out["Follow"] = out[fol]
    if lead in out:
        out["Lead"] = out[lead]
    return out


def job_crops(a):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(FONT, 12)
    kx, ka, kb = SC["crop_hr"]
    CW, CH = 140, 196
    for sid in (a.shot.split(",") if a.shot else SHOTS):
        for which, f in key_frames(sid).items():
            hd = heads(sid, f)
            rows = []
            for who in SC["criteria"][sid][kname(which)]:
                if who not in hd:
                    continue
                hx, hy, hr = hd[who]
                hr = max(hr, 18)
                box = (int(hx - kx * hr), int(hy - ka * hr), int(hx + kx * hr), int(hy + kb * hr))
                ims = [("Blender", SB.sd(sid) / "final" / f"{f:04d}.png")] + \
                      [(f"s{s}", key_path(sid, which, s)) for s in KEY_SEEDS]
                row = Image.new("RGB", (90 + len(ims) * (CW + 4), CH + 18), (12, 12, 12))
                d = ImageDraw.Draw(row)
                d.multiline_text((3, 3), f"{kname(which)} {f}\n{who}", fill=(255, 225, 120), font=font)
                for j, (lab_, ip) in enumerate(ims):
                    if not ip.exists():
                        continue
                    im = Image.open(ip).convert("RGB")
                    b = Image.new("RGB", (box[2] - box[0], box[3] - box[1]), (0, 0, 0))
                    b.paste(im.crop((max(0, box[0]), max(0, box[1]), min(W, box[2]), min(H, box[3]))),
                            (max(0, -box[0]), max(0, -box[1])))
                    if j == 0:                                       # Blender's dark hall, lifted to be read
                        arr = np.asarray(b).astype(np.float32) / 255
                        lin = np.where(arr <= 0.04045, arr / 12.92, ((arr + 0.055) / 1.055) ** 2.4)
                        lin = np.clip(lin * 3, 0, 1)
                        b = Image.fromarray((np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
                                             * 255).astype(np.uint8))
                    row.paste(b.resize((CW, CH)), (90 + j * (CW + 4), 16))
                    d.text((92 + j * (CW + 4), 2), lab_ + (" (x3 light)" if j == 0 else ""), fill=(255, 255, 0), font=font)
                rows.append(row)
            sheet = Image.new("RGB", (max(r.width for r in rows), sum(r.height for r in rows) + 24), (12, 12, 12))
            ImageDraw.Draw(sheet).text((4, 4), f"{sid}'s {kname(which)} key ({f}), true descriptions: each criterion's "
                                               "person, Blender | seeds 103-110", fill=(255, 255, 255), font=font)
            y = 24
            for r in rows:
                sheet.paste(r, (0, y))
                y += r.height
            p = ROOT / "review" / f"m5_skin4_crops_{sid}_{kname(which)}.jpg"
            sheet.save(p, quality=86)
            print("->", p.relative_to(ROOT), sheet.size)


def verdicts(sid, which, seed):
    return SC["eye"].get(sid, {}).get(f"{kname(which)}_s{seed}", {})


def job_sheet(a):
    import textwrap
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(FONT, 12)
    meas = json.loads((OUT / "measure.json").read_text()) if (OUT / "measure.json").exists() else {}
    for sid in (a.shot.split(",") if a.shot else SHOTS):
        kf = key_frames(sid)
        cw, ch = 400, 220
        TXT = 400
        rows = []
        for seed in KEY_SEEDS:
            im = Image.new("RGB", (TXT + len(kf) * (2 * cw + 6), ch + 22), (12, 12, 12))
            d = ImageDraw.Draw(im)
            lab_ = [f"seed {seed}"]
            for which, f in kf.items():
                v = verdicts(sid, which, seed)
                bad = {k: x for k, x in v.items() if x != "ok" and not k.startswith("_")}
                ok = [k for k, x in v.items() if x == "ok"]
                lab_.append(f"{kname(which)}: ok " + ", ".join(ok))
                for k, x in bad.items():
                    lab_ += textwrap.wrap(f"{k}: {x}", 60, initial_indent="  ", subsequent_indent="    ")
                m = meas.get(f"{sid}_{kname(which)}_s{seed}", {})
                dark = [f"{w} {x['flag_stops']:+.1f}" for w, x in m.items() if x.get("flag_stops") is not None
                        and w in SC["criteria"][sid][kname(which)]]
                if dark:
                    lab_ += textwrap.wrap("check (st): " + ", ".join(dark), 60, initial_indent="  ")
            d.multiline_text((4, 4), "\n".join(lab_), fill=(220, 220, 220), font=font, spacing=2)
            for c, (which, f) in enumerate(kf.items()):
                x = TXT + c * (2 * cw + 6)
                im.paste(Image.open(SB.sd(sid) / "final" / f"{f:04d}.png").convert("RGB").resize((cw, ch)), (x, 20))
                kp = key_path(sid, which, seed)
                if kp.exists():
                    im.paste(Image.open(kp).convert("RGB").resize((cw, ch)), (x + cw, 20))
                d.text((x + 2, 4), f"{kname(which)} ({f}): Blender | key", fill=(255, 255, 0), font=font)
            rows.append(im)
        sheet = Image.new("RGB", (rows[0].width, 28 + sum(r.height for r in rows)), (12, 12, 12))
        ImageDraw.Draw(sheet).text((6, 6), f"{sid}: desc2's keys with the true descriptions (people v3"
                                           + (", S6.3's partners" if sid in SC["people_shot"] else "")
                                           + "), the Follow's two references; the eye per criterion; the check at the key",
                                   fill=(255, 225, 120), font=ImageFont.truetype(FONT, 14))
        y = 28
        for r in rows:
            sheet.paste(r, (0, y))
            y += r.height
        p = ROOT / "review" / f"m5_skin4_keys_{sid}.jpg"
        sheet.save(p, quality=84)
        print("->", p.relative_to(ROOT), sheet.size, round(p.stat().st_size / 1e6, 2), "MB")


def job_tally(a):
    res = {}
    for sid in SHOTS:
        res[sid] = {}
        for which in key_frames(sid):
            k = kname(which)
            crit = SC["criteria"][sid][k]
            judged = [s for s in KEY_SEEDS if verdicts(sid, which, s)]
            t = {c: sum(1 for s in judged if verdicts(sid, which, s).get(c) == "ok") for c in crit}
            t["all"] = sum(1 for s in judged if all(verdicts(sid, which, s).get(c) == "ok" for c in crit))
            t["judged"] = len(judged)
            res[sid][k] = t
    (OUT / "tally.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


def take_path(sid, first, last):
    k = f"{first}" if first == last else f"{first}-{last}"
    return SB.sd(sid) / f"b_screen3_k{k}_s{TAKE_SEED}.mp4"


def job_take(a):
    sid = a.shot
    st = SB.setting(sid)
    fr = SB.window(sid)
    kw = list(key_frames(sid))
    first = LK.up(key_path(sid, kw[0], a.first), f"m5skin4_{sid}_first_k{a.first}.png", a.dry_run)
    last = None
    if st["last_frame"] is not None:
        last = LK.up(key_path(sid, kw[1], a.last), f"m5skin4_{sid}_last_k{a.last}.png", a.dry_run)
    guide = LK.up(SB.sd(sid) / "guides" / "depth.mp4", f"m5skin_{sid}_depth.mp4", a.dry_run)
    mask = None
    if st["others_weight"] < 1.0:
        mask = LK.up(LK.mask_video(sid, st["others_weight"]), f"m5skin_{sid}_mask_w{st['others_weight']:.2f}.mp4",
                     a.dry_run)
    prompt = LK.video_prompt(sid, st)
    if not a.dry_run:
        SS.gpu_guard()
    g = LK.ltx_graph(prompt, TAKE_SEED, len(fr), first=first, first_strength=st["first_frame"], guide=guide,
                     guide_strength=st["guide_strength"], mask=mask, last=last, last_strength=st["last_frame"] or 0.0,
                     fps=CFG["fps"], prefix=f"m5/skin4_{sid}_take")
    LK.take("m5skin4_take", g, take_path(sid, a.first, a.last),
            {"seed": TAKE_SEED, "prompt": prompt, "shot": sid, "frames": len(fr), "fps": CFG["fps"], "dial": st,
             "guide": "depth", "keys": [str(key_path(sid, kw[0], a.first).relative_to(ROOT)),
                                        str(key_path(sid, kw[1], a.last).relative_to(ROOT))]}, a.dry_run)


def job_check(a):
    import crowd_take as CT
    import hand_check as HC
    sid = a.shot
    tp = take_path(sid, a.first, a.last)
    lever = "screen3_" + tp.stem[len("b_screen3_"):].rsplit("_s", 1)[0]
    r = CT.skincheck(tp, SB.sd(sid) / "final", SB.sd(sid), SB.window(sid), SB.OUT / "checks" / f"{sid}_{lever}",
                     f"{sid}_{lever}")
    print(f"{sid}_{lever}: {r['faces_measured']} faces, dark {r['dark_faces']}; flagged {r['flagged']} {r['flag_why']}")
    HC.run("all", make_sheet=False, quiet=True)
    js = HC.OUT / f"m5skin_{sid}_{tp.stem}.json"
    if js.exists():
        print(HC.line(json.loads(js.read_text())))
    SB.take_path = lambda s_, lv: tp                   # noqa: E731
    SB.job_sheet(argparse.Namespace(shots=[sid], lever=lever))
    src = ROOT / "review" / f"m5_skin_{sid}_{lever}.jpg"
    dst = ROOT / "review" / f"m5_skin4_take_{sid}_{lever[len('screen3_'):]}.jpg"
    src.replace(dst)
    print("->", dst.relative_to(ROOT))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job", choices=["keys", "measure", "crops", "sheet", "tally", "take", "check"])
    ap.add_argument("--shot", default="")
    ap.add_argument("--seeds", default="")
    ap.add_argument("--first", type=int, default=0)
    ap.add_argument("--last", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.job in ("keys", "take") and not a.dry_run:
        if "# The screen with true descriptions" not in LK.PROMPT_LOG.read_text():
            with LK.PROMPT_LOG.open("a") as fh:
                fh.write("\n# The screen with true descriptions (decisions 78; scripts/m5/skin_screen3.py)\n\n## The "
                         "screen with true descriptions: desc2's first and last keys of S2.2 and S6.3 with people v3 "
                         "(S6.3's partners after rotation 1) on seeds 103-110 (m5_skin_screen3), the Follow's two "
                         "references only; each shot's best pair to LTX on seed 111\n")
    {"keys": job_keys, "measure": job_measure, "crops": job_crops, "sheet": job_sheet, "tally": job_tally,
     "take": job_take, "check": job_check}[a.job](a)


if __name__ == "__main__":
    main()
