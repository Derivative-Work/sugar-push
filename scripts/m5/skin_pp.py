"""M5 skin, lever (a): the per-person pass on the screen's own keys (decisions 80; config/m5_skin.json `pp5`), on S2.2
and S6.3's existing builds (renders/m5/skin/shots/<shot>/; no new Blender build; the rig's renders come first,
skin_screen.gpu_guard).

- masks: per chosen key (pp5.keys) and person (lead4 at every key; the Lead where pp5.who.Lead.at lists the key), the
  pass's mask (pp5.mask): her whole-person ID region at the key's frame, grown, united with the person Mask R-CNN finds
  at her place in the key, less the other dancers' instances and the main couple's ID regions, feathered; the Lead's
  head pass inside a circle round his head -> renders/m5/skin/pp/masks/<shot>_<which>_k<seed>_<who>.png (+ _dbg.jpg)
- pass: FLUX.2 [dev] img2img on the screen3 key through that mask (SetLatentNoiseMask + DifferentialDiffusion, as
  skin_refs ppref), her portrait the only reference (the Lead: none), a prompt naming only her (pp5.who.<who>.variants),
  at each pp5.denoise on m5_skin_pp[0:2]; the result composited back over the key through the feathered mask, so nothing
  outside it changes -> assets/gen/m5/skin/pp/<shot>_<which>_k<seed>_<who>_d<NN>_<var>_s<seed>.png (raw/ the pass)
- sheet: per key, Blender | the key | the mask, then every pass, cut round the mask, with the eye (pp5.eye)
  -> review/m5_skin5_pass_<shot>_<which>_k<seed>.jpg
- measure: the skin check at each fixed key -> renders/m5/skin/pp/measure.json
- fix --shot S --which first|last --key K --lead4 <tag> [--lead <tag>]: a fixed key from the chosen passes (each pasted
  through its own mask) -> assets/gen/m5/skin/pp/fixed/<shot>_<which>_<name>.png
- take --shot S --first NAME --last NAME: LTX-2.3 at the shot's setting from two fixed keys (or screen3 keys as they
  are: k<seed>), seed m5_skin_pp[2] -> renders/m5/skin/shots/<shot>/b_pp_<first>-<last>_s114.mp4
- check --shot S --first NAME --last NAME: the skin check, the hand check, skin_b's sheet -> review/m5_skin5_take_<..>.jpg
Prompts and seeds verbatim in log/prompts/m5_skin.md under "Lever (a): the per-person pass".
Usage: .venv/bin/python -I scripts/m5/skin_pp.py masks|pass|sheet|measure|fix|take|check [...]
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
import skin_screen3 as S3  # noqa: E402

LK = SB.LK
CFG = SB.CFG
C5 = SB.C5
PP = C5["pp5"]
SEEDS = LK.SEEDS["m5_skin_pp"]
PASS_SEEDS, TAKE_SEED = SEEDS[:2], SEEDS[2]
GEN = SB.GEN / "pp"
OUT = SB.OUT / "pp"
W, H = CFG["size"]
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
HEADING = "# Lever (a): the per-person pass"
HEADING6 = "# Lever (a)'s pair, take seeds screened"


def frame_of(sid, which):
    kf = S3.key_frames(sid)
    return kf[[w for w in kf if S3.kname(w) == which][0]]


def screen_key(sid, which, k):
    kf = S3.key_frames(sid)
    return S3.key_path(sid, [w for w in kf if S3.kname(w) == which][0], k)


def jobs_keys():
    """(shot, which, key seed, who) for every pass: lead4 at every chosen key, the Lead where listed."""
    out = []
    for sid, K in PP["keys"].items():
        for which in ("first", "last"):
            for k in K.get(which, []):
                out.append((sid, which, k, "lead4"))
                if k in PP["who"]["Lead"]["at"].get(sid, {}).get(which, []):
                    out.append((sid, which, k, "Lead"))
    return out


def mask_path(sid, which, k, who):
    return OUT / "masks" / f"{sid}_{which}_k{k}_{who}.png"


def pass_name(sid, which, k, who, den, var, seed):
    return f"{sid}_{which}_k{k}_{who}_d{int(round(den * 100))}_{var}_s{seed}.png"


def ids_at(sid, f):
    ids, M = SB.people_ids(sid, f)
    return ids, {v["who"]: int(c) for c, v in M["codes"].items()}


def couple(sid):
    fol, lead = CFG["shots"][sid]["couple"]
    return fol, lead


def who_code(sid, who):
    fol, lead = couple(sid)
    return {"Follow": fol, "Lead": lead}.get(who, who)


_MRCNN = None


def instances(img):
    """Person instances in a key: Mask R-CNN v2 (COCO) on the CPU -> [(bool mask, score)]."""
    global _MRCNN
    import torch
    import torchvision
    from torchvision.models.detection import MaskRCNN_ResNet50_FPN_V2_Weights, maskrcnn_resnet50_fpn_v2
    if _MRCNN is None:
        torch.set_num_threads(8)
        _MRCNN = maskrcnn_resnet50_fpn_v2(weights=MaskRCNN_ResNet50_FPN_V2_Weights.COCO_V1).eval()
    x = torchvision.transforms.functional.to_tensor(img)
    with torch.no_grad():
        r = _MRCNN([x])[0]
    out = []
    for lab, sc, m in zip(r["labels"].tolist(), r["scores"].tolist(), r["masks"]):
        if lab == 1 and sc >= PP["mask"]["score"]:
            out.append((m[0].numpy() > 0.5, sc))
    return out


def grow(m, px):
    import cv2
    if px <= 0:
        return m.copy()
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * px + 1, 2 * px + 1))
    return cv2.dilate(m.astype(np.uint8), k).astype(bool)


def build_mask(sid, which, keyp, who, p):
    """The pass's mask (pp5.mask) for one dancer on one key image (keyp), saved to p (+ _dbg.jpg); returns its log entry."""
    import cv2
    from PIL import Image, ImageDraw
    MK = PP["mask"]
    p.parent.mkdir(parents=True, exist_ok=True)
    f = frame_of(sid, which)
    ids, codes = ids_at(sid, f)
    me = who_code(sid, who)
    reg = ids == codes[me]
    hx, hy, hr = S3.heads(sid, f)[who]
    hr = max(hr, 18)
    key = Image.open(keyp).convert("RGB")
    inst = instances(key)
    g = grow(reg, MK["grow_px"])
    # the person the key drew at her place: the instance covering most of her grown region
    cover = [(int((m & g).sum()) / max(1, int(g.sum())), i) for i, (m, sc) in enumerate(inst)]
    cover.sort(reverse=True)
    mine = cover[0][1] if cover and cover[0][0] >= MK["min_cover"] else None
    # every other instance, matched to whichever other dancer it overlaps most (Blender's ID regions)
    others = np.zeros_like(reg)
    for i, (m, sc) in enumerate(inst):
        if i == mine:
            continue
        best = max(((int((m & (ids == c)).sum()), w) for w, c in codes.items() if w != me), default=(0, None))
        if best[0] > 0:
            others |= m
    fol, lead = couple(sid)
    main = np.zeros_like(reg)
    for w in (fol, lead):
        if w != me:
            main |= ids == codes[w]
    if mine is not None:
        m = g | inst[mine][0]
        how = f"instance {mine} (covers {cover[0][0]:.0%} of her grown region)"
    else:
        m = grow(reg, int(round(hr)))
        how = f"no instance covers her ({cover[0][0]:.0%} at best): her region grown by a head radius ({hr:.0f} px)"
    m &= ~(others & ~g)
    m &= ~main
    if PP["who"][who].get("region") == "head":
        yy, xx = np.mgrid[:H, :W]
        m &= (xx - hx) ** 2 + (yy - hy) ** 2 <= (MK["head_r"] * hr) ** 2
    m = grow(m, 4)
    soft = cv2.GaussianBlur(m.astype(np.float32), (0, 0), MK["feather_px"])
    soft[soft < 0.01] = 0                         # exactly the key outside the feather
    Image.fromarray((soft * 255).astype(np.uint8)).convert("RGB").save(p)
    dbg = np.asarray(key).astype(np.float32)
    dbg[..., 0] = dbg[..., 0] * (1 - soft) + 255 * soft * 0.6 + dbg[..., 0] * soft * 0.4
    di = Image.fromarray(dbg.clip(0, 255).astype(np.uint8))
    dd = ImageDraw.Draw(di)
    cs, _ = cv2.findContours(reg.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for c in cs:
        dd.line([tuple(pt[0]) for pt in c] + [tuple(c[0][0])], fill=(0, 255, 255), width=2)
    di.save(p.with_name(p.stem + "_dbg.jpg"), quality=85)
    entry = {"frame": f, "how": how, "instances": len(inst), "px": int(m.sum()), "her_px": int(reg.sum())}
    print(p.relative_to(ROOT), entry)
    return entry


def log_masks(log):
    if log:
        lp = OUT / "masks.json"
        old = json.loads(lp.read_text()) if lp.exists() else {}
        old.update(log)
        lp.write_text(json.dumps(old, indent=1))


def job_masks(a):
    log = {}
    for sid, which, k, who in jobs_keys():
        p = mask_path(sid, which, k, who)
        if p.exists() and not a.force:
            continue
        log[p.name] = build_mask(sid, which, screen_key(sid, which, k), who, p)
    log_masks(log)


def where_of(sid, f, who):
    hx = S3.heads(sid, f)[who][0]
    return "on the left" if hx < W / 3 else "in the middle" if hx < 2 * W / 3 else "on the right"


def prompt_for(sid, f, who, var):
    Wd = PP["who"][who]
    person = Wd["person"] + Wd["variants"][var]
    t = PP["prompt_ref"] if Wd["ref"] else PP["prompt_noref"]
    return t.format(where=where_of(sid, f, who), person=person, guardrails=CFG["guardrails"])


def composite(key_p, pass_p, mask_p, out_p):
    from PIL import Image
    k = np.asarray(Image.open(key_p).convert("RGB")).astype(np.float32)
    q = np.asarray(Image.open(pass_p).convert("RGB")).astype(np.float32)
    al = np.asarray(Image.open(mask_p).convert("L")).astype(np.float32)[..., None] / 255
    o = k * (1 - al) + q * al
    Image.fromarray(o.round().clip(0, 255).astype(np.uint8)).save(out_p)
    outside = al[..., 0] == 0
    return float(np.abs(np.asarray(Image.open(out_p).convert("RGB")).astype(np.float32) - k)[outside].max())


def crop_box(mp):
    """The crop arm's box: the mask's bounding box with a margin of a third of its height, widened to at least 3:4,
    clamped to the frame."""
    from PIL import Image
    al = np.asarray(Image.open(mp).convert("L")) > 0
    ys, xs = np.where(al)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    m = int(0.33 * (y1 - y0))
    x0, x1, y0, y1 = x0 - m, x1 + m, y0 - m, y1 + m
    if (x1 - x0) < 0.75 * (y1 - y0):
        c, hw = (x0 + x1) / 2, 0.375 * (y1 - y0)
        x0, x1 = int(c - hw), int(c + hw)
    return max(0, x0), max(0, y0), min(W, x1), min(H, y1)


def crop_size(box):
    """The crop upscaled to about 1 MP, sides multiples of 16."""
    bw, bh = box[2] - box[0], box[3] - box[1]
    s = (1.0e6 / (bw * bh)) ** 0.5
    return max(16, int(round(bw * s / 16)) * 16), max(16, int(round(bh * s / 16)) * 16)


def job_pass(a):
    """--arm full: the pass on the whole key at its own size (decisions 80's lever as given); --arm crop: the same pass
    on a crop round her mask upscaled to about 1 MP (the usual detailer), scaled back and pasted through the same mask."""
    from PIL import Image
    (GEN / "raw").mkdir(parents=True, exist_ok=True)
    (OUT / "crops").mkdir(parents=True, exist_ok=True)
    seeds = [int(x) for x in a.seeds.split(",")] if a.seeds else PASS_SEEDS
    dens = [float(x) for x in a.denoise.split(",")] if a.denoise else PP["denoise"]
    sel = [t for t in jobs_keys() if not a.shot or t[0] in a.shot.split(",")]
    crop = a.arm == "crop"
    if crop and not a.dry_run and "## The crop arm" not in LK.PROMPT_LOG.read_text():
        with LK.PROMPT_LOG.open("a") as fh:
            fh.write("\n## The crop arm (a deviation, logged): the same masks, prompts (\"in the middle\" for where), "
                     "portrait and denoise, on a crop round her mask upscaled to about 1 MP, scaled back and pasted "
                     "through the same mask; seed 112, as the full arm's\n")
    for seed in seeds:
        for den in dens:
            for sid, which, k, who in sel:
                f = frame_of(sid, which)
                for var0 in PP["who"][who]["variants"]:
                    var = var0 + ("-crop" if crop else "")
                    name = pass_name(sid, which, k, who, den, var, seed)
                    out, raw = GEN / name, GEN / "raw" / name
                    if out.exists():
                        continue
                    key = screen_key(sid, which, k)
                    mp = mask_path(sid, which, k, who)
                    prompt = prompt_for(sid, f, who, var0) if not crop else \
                        (PP["prompt_ref"] if PP["who"][who]["ref"] else PP["prompt_noref"]).format(
                            where="in the middle", person=PP["who"][who]["person"] + PP["who"][who]["variants"][var0],
                            guardrails=CFG["guardrails"])
                    if not a.dry_run:
                        SS.gpu_guard()
                    refs = [LK.up(ROOT / PP["who"][who]["ref"], f"m5skin5_ref_{who}.png", a.dry_run)] \
                        if PP["who"][who]["ref"] else []
                    row = {"seed": seed, "prompt": prompt, "shot": sid, "frame": f, "who": who, "variant": var,
                           "denoise": den, "init": str(key.relative_to(ROOT)), "mask": str(mp.relative_to(ROOT)),
                           "refs": [PP["who"][who]["ref"]] if PP["who"][who]["ref"] else [],
                           "composite": str(out.relative_to(ROOT))}
                    if crop:
                        box = crop_box(mp)
                        cw, ch = crop_size(box)
                        cin = OUT / "crops" / f"{sid}_{which}_k{k}_{who}_in.png"
                        cmk = OUT / "crops" / f"{sid}_{which}_k{k}_{who}_mask.png"
                        Image.open(key).convert("RGB").crop(box).resize((cw, ch), Image.LANCZOS).save(cin)
                        Image.open(mp).convert("RGB").crop(box).resize((cw, ch), Image.LANCZOS).save(cmk)
                        r0 = LK.up(cin, f"m5skin5_{sid}_{which}_k{k}_{who}_crop.png", a.dry_run)
                        rm = LK.up(cmk, f"m5skin5_{sid}_{which}_k{k}_{who}_cropmask.png", a.dry_run)
                        row.update({"crop": list(map(int, box)), "crop_size": [cw, ch]})
                        g = LK.flux_graph(prompt, seed, cw, ch, refs=refs, init=r0, denoise=den, mask=rm,
                                          prefix=f"m5/skin5_{sid}_{which}_crop")
                        craw = raw.with_name(raw.stem + "_cropout.png")
                        LK.take("m5skin5_pass", g, craw, row, a.dry_run)
                        if a.dry_run:
                            continue
                        full = Image.open(key).convert("RGB")
                        full.paste(Image.open(craw).convert("RGB").resize((box[2] - box[0], box[3] - box[1]),
                                                                          Image.LANCZOS), box[:2])
                        full.save(raw)
                    else:
                        r0 = LK.up(key, f"m5skin5_{sid}_{which}_k{k}.png", a.dry_run)
                        rm = LK.up(mp, f"m5skin5_{sid}_{which}_k{k}_{who}_mask.png", a.dry_run)
                        g = LK.flux_graph(prompt, seed, W, H, refs=refs, init=r0, denoise=den, mask=rm,
                                          prefix=f"m5/skin5_{sid}_{which}")
                        LK.take("m5skin5_pass", g, raw, row, a.dry_run)
                    if not a.dry_run:
                        d = composite(key, raw, mp, out)
                        print(f"  composited -> {out.name} (max change outside the mask {d:.0f})", flush=True)


def passes_of(sid, which, k, who):
    out = []
    for arm in ("", "-crop"):
        for seed in PASS_SEEDS:
            for den in PP["denoise"]:
                for var0 in PP["who"][who]["variants"]:
                    var = var0 + arm
                    p = GEN / pass_name(sid, which, k, who, den, var, seed)
                    if p.exists():
                        out.append((f"{who}_d{int(round(den * 100))}_{var}_s{seed}", p))
    return out


def job_sheet(a):
    import textwrap
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(FONT, 12)
    fb = ImageFont.truetype(FONT, 14)
    done = {}
    for sid, which, k, who in jobs_keys():
        done.setdefault((sid, which, k), []).append(who)
    for (sid, which, k), whos in done.items():
        if a.shot and sid not in a.shot.split(","):
            continue
        f = frame_of(sid, which)
        rows = []
        for who in whos:
            mp = mask_path(sid, which, k, who)
            al = np.asarray(Image.open(mp).convert("L")) > 8
            ys, xs = np.where(al)
            hr = S3.heads(sid, f)[who][2]
            pad = int(max(30, hr))
            box = (max(0, xs.min() - pad), max(0, ys.min() - pad), min(W, xs.max() + pad), min(H, ys.max() + pad))
            bw, bh = box[2] - box[0], box[3] - box[1]
            sc = min(300 / bh, 230 / bw)
            cw, ch = int(bw * sc), int(bh * sc)
            blender = Image.open(SB.sd(sid) / "final" / f"{f:04d}.png").convert("RGB").crop(box)
            arr = np.asarray(blender).astype(np.float32) / 255
            lin = np.where(arr <= 0.04045, arr / 12.92, ((arr + 0.055) / 1.055) ** 2.4)
            lin = np.clip(lin * 3, 0, 1)
            blender = Image.fromarray((np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055) * 255)
                                      .astype(np.uint8))
            cells = [("Blender x3", blender), (f"screen3 key s{k}", Image.open(screen_key(sid, which, k)).convert("RGB")
                                               .crop(box)),
                     ("mask", Image.open(mp.with_name(mp.stem + "_dbg.jpg")).convert("RGB").crop(box))]
            ev = PP["eye"].get(f"{sid}_{which}_k{k}", {})
            for tag, pth in passes_of(sid, which, k, who):
                if pth.exists():
                    cells.append((tag, Image.open(pth).convert("RGB").crop(box), ev.get(tag)))
            per = 6
            for r0 in range(0, len(cells), per):
                chunk = cells[r0:r0 + per]
                row = Image.new("RGB", (per * (cw + 6), ch + 200), (12, 12, 12))
                d = ImageDraw.Draw(row)
                for j, c in enumerate(chunk):
                    row.paste(c[1].resize((cw, ch), Image.LANCZOS), (j * (cw + 6), 16))
                    d.text((j * (cw + 6) + 2, 1), c[0], fill=(255, 255, 0), font=font)
                    if len(c) > 2 and c[2]:
                        v = c[2]
                        txt = "; ".join(f"{kk}: {vv}" for kk, vv in v.items() if not kk.startswith("_"))
                        col = (140, 255, 140) if all(vv == "ok" for kk, vv in v.items() if not kk.startswith("_")) \
                            else (255, 150, 150)
                        d.multiline_text((j * (cw + 6) + 2, ch + 18), "\n".join(textwrap.wrap(txt, max(14, cw // 7))[:13]), fill=col,
                                         font=font, spacing=1)
                rows.append(row)
        sheet = Image.new("RGB", (max(r.width for r in rows), 26 + sum(r.height for r in rows)), (12, 12, 12))
        ImageDraw.Draw(sheet).text((6, 5), f"{sid} {which} key ({f}), screen3 seed {k}: lever (a), the masked pass "
                                           f"({', '.join(whos)}), her portrait the only reference; d = denoise, "
                                           "plain / lead = without / with 'leading her partner'; s = pass seed",
                                   fill=(255, 225, 120), font=fb)
        y = 26
        for r in rows:
            sheet.paste(r, (0, y))
            y += r.height
        p = ROOT / "review" / f"m5_skin5_pass_{sid}_{which}_k{k}.jpg"
        sheet.save(p, quality=86)
        print("->", p.relative_to(ROOT), sheet.size)


def job_measure(a):
    import contextlib
    import io
    import crowd_take as CT
    res = {}
    (OUT / "measure").mkdir(parents=True, exist_ok=True)
    for sid, which, k, who in jobs_keys():
        if who != "lead4":
            continue
        f = frame_of(sid, which)
        for tag, pth in passes_of(sid, which, k, who):
            if not pth.exists():
                continue
            t = f"{sid}_{which}_k{k}_{tag}"
            with contextlib.redirect_stdout(io.StringIO()):
                r = CT.skincheck(pth, SB.sd(sid) / "final", SB.sd(sid), [f], OUT / "measure" / t, t)
            res[t] = {x["who"]: {kk: x.get(kk) for kk in ("flag_stops", "flag_dL", "L_b", "L_t", "order_inverted")}
                      for x in r["rows"] if x["part"] == "face"}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "measure.json").write_text(json.dumps(res, indent=1))
    for t, v in sorted(res.items()):
        print(t, "lead4", {kk: v.get("lead4", {}).get(kk) for kk in ("flag_stops", "L_b", "L_t")})


def fixed_path(sid, which, name):
    return GEN / "fixed" / f"{sid}_{which}_{name}.png"


def job_fix(a):
    """A fixed key: the screen3 key with each chosen pass pasted back through its own mask."""
    sid, which, k = a.shot, a.which, a.key
    (GEN / "fixed").mkdir(parents=True, exist_ok=True)
    cur = screen_key(sid, which, k)
    parts = [("lead4", a.lead4)] + ([("Lead", a.lead)] if a.lead else [])
    name = f"k{k}_" + "+".join(t for w, t in parts)
    out = fixed_path(sid, which, name)
    tmp = cur
    for who, tag in parts:
        den, var, seed = tag.split("_")
        pth = GEN / "raw" / pass_name(sid, which, k, who, int(den[1:]) / 100, var, int(seed[1:]))
        composite(tmp, pth, mask_path(sid, which, k, who), out)
        tmp = out
    print("->", out.relative_to(ROOT))


def key_file(sid, which, name):
    if name.startswith("k") and name[1:].isdigit():
        return screen_key(sid, which, int(name[1:]))
    return fixed_path(sid, which, name)


def short(name):
    return name.replace("lead4_", "").replace("Lead_", "L").replace("+", "")


def take_seed(a):
    return a.seed or TAKE_SEED


def take_path(sid, first, last, seed=None):
    return SB.sd(sid) / f"b_pp_{short(first)}-{short(last)}_s{seed or TAKE_SEED}.mp4"


def sheet_prefix(seed):
    """Seed 114's takes are m5_skin5's; the take seeds screened after it (m5_skin_takes) are m5_skin6's."""
    return "m5_skin6" if seed in LK.SEEDS["m5_skin_takes"] else "m5_skin5"


def job_take(a):
    sid = a.shot
    st = SB.setting(sid)
    fr = SB.window(sid)
    kf, kl = key_file(sid, "first", a.first), key_file(sid, "last", a.last)
    first = LK.up(kf, f"m5skin5_{sid}_first_{short(a.first)}.png", a.dry_run)
    last = LK.up(kl, f"m5skin5_{sid}_last_{short(a.last)}.png", a.dry_run) if st["last_frame"] is not None else None
    guide = LK.up(SB.sd(sid) / "guides" / "depth.mp4", f"m5skin_{sid}_depth.mp4", a.dry_run)
    mask = None
    if st["others_weight"] < 1.0:
        mask = LK.up(LK.mask_video(sid, st["others_weight"]), f"m5skin_{sid}_mask_w{st['others_weight']:.2f}.mp4",
                     a.dry_run)
    prompt = LK.video_prompt(sid, st)
    if not a.dry_run:
        SS.gpu_guard()
    seed = take_seed(a)
    g = LK.ltx_graph(prompt, seed, len(fr), first=first, first_strength=st["first_frame"], guide=guide,
                     guide_strength=st["guide_strength"], mask=mask, last=last, last_strength=st["last_frame"] or 0.0,
                     fps=CFG["fps"], prefix=f"m5/skin5_{sid}_take")
    LK.take(sheet_prefix(seed).replace("_", "") + "_take", g, take_path(sid, a.first, a.last, seed),
            {"seed": seed, "prompt": prompt, "shot": sid, "frames": len(fr), "fps": CFG["fps"], "dial": st,
             "guide": "depth", "keys": [str(kf.relative_to(ROOT)), str(kl.relative_to(ROOT))]}, a.dry_run)


def job_person(a):
    """decisions 81 step 4: the crop arm's pass (pp5.who.<who>, 0.75 unless --denoise, seed m5_skin_pp[0] unless --seeds)
    for one dancer on one key of a pair, the screen3 key or a fixed one (--base k106 or a fixed key's name): its mask built
    on that key, the pass composited back -> a new fixed key <base>+<who>_d<NN>_s<seed>"""
    from PIL import Image
    sid, which, base, who = a.shot, a.which, a.base, a.who
    den = float(a.denoise) if a.denoise else 0.75
    seed = int(a.seeds) if a.seeds else PASS_SEEDS[0]
    nn = int(round(den * 100))
    keyp = key_file(sid, which, base)
    mp = OUT / "masks" / f"{sid}_{which}_{base}_{who}.png"
    if not mp.exists() or a.force:
        log_masks({mp.name: build_mask(sid, which, keyp, who, mp)})
    Wd = PP["who"][who]
    prompt = PP["prompt_ref"].format(where="in the middle", person=Wd["person"], guardrails=CFG["guardrails"])
    name = f"{sid}_{which}_{base}_{who}_d{nn}_plain-crop_s{seed}.png"
    out, raw = GEN / name, GEN / "raw" / name
    fixed = fixed_path(sid, which, f"{base}+{who}_d{nn}_s{seed}")
    if fixed.exists() and not a.force:
        print("exists", fixed.relative_to(ROOT))
        return
    box = crop_box(mp)
    cw, ch = crop_size(box)
    cin = OUT / "crops" / f"{sid}_{which}_{base}_{who}_in.png"
    cmk = OUT / "crops" / f"{sid}_{which}_{base}_{who}_mask.png"
    cin.parent.mkdir(parents=True, exist_ok=True)
    Image.open(keyp).convert("RGB").crop(box).resize((cw, ch), Image.LANCZOS).save(cin)
    Image.open(mp).convert("RGB").crop(box).resize((cw, ch), Image.LANCZOS).save(cmk)
    if not a.dry_run:
        SS.gpu_guard()
    r0 = LK.up(cin, f"m5skin6_{sid}_{which}_{who}_crop.png", a.dry_run)
    rm = LK.up(cmk, f"m5skin6_{sid}_{which}_{who}_cropmask.png", a.dry_run)
    ref = LK.up(ROOT / Wd["ref"], f"m5skin6_ref_{who}.png", a.dry_run)
    g = LK.flux_graph(prompt, seed, cw, ch, refs=[ref], init=r0, denoise=den, mask=rm, prefix=f"m5/skin6_{sid}_{which}_crop")
    craw = raw.with_name(raw.stem + "_cropout.png")
    LK.take("m5skin6_pass", g, craw, {"seed": seed, "prompt": prompt, "shot": sid, "frame": frame_of(sid, which), "who": who,
                                      "variant": "plain-crop", "denoise": den, "init": str(keyp.relative_to(ROOT)),
                                      "mask": str(mp.relative_to(ROOT)), "refs": [Wd["ref"]], "crop": list(map(int, box)),
                                      "crop_size": [cw, ch], "composite": str(fixed.relative_to(ROOT))}, a.dry_run)
    if a.dry_run:
        return
    full = Image.open(keyp).convert("RGB")
    full.paste(Image.open(craw).convert("RGB").resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS), box[:2])
    (GEN / "raw").mkdir(parents=True, exist_ok=True)
    full.save(raw)
    d = composite(keyp, raw, mp, out)
    fixed.parent.mkdir(parents=True, exist_ok=True)
    composite(keyp, raw, mp, fixed)
    print(f"  composited -> {fixed.relative_to(ROOT)} (max change outside the mask {d:.0f})", flush=True)


def job_check(a):
    import crowd_take as CT
    import hand_check as HC
    sid = a.shot
    seed = take_seed(a)
    tp = take_path(sid, a.first, a.last, seed)
    lever = "pp_" + tp.stem[len("b_pp_"):].rsplit("_s", 1)[0] + ("" if seed == TAKE_SEED else f"_s{seed}")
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
    dst = ROOT / "review" / f"{sheet_prefix(seed)}_take_{sid}_{lever[3:]}.jpg"
    src.replace(dst)
    print("->", dst.relative_to(ROOT))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job", choices=["masks", "pass", "sheet", "measure", "fix", "take", "check", "person"])
    ap.add_argument("--shot", default="")
    ap.add_argument("--which", default="")
    ap.add_argument("--key", type=int, default=0)
    ap.add_argument("--lead4", default="")
    ap.add_argument("--lead", default="")
    ap.add_argument("--seeds", default="")
    ap.add_argument("--denoise", default="")
    ap.add_argument("--first", default="")
    ap.add_argument("--last", default="")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--arm", default="full", choices=["full", "crop"])
    ap.add_argument("--base", default="", help="person: the key to pass (k<seed> or a fixed key's name)")
    ap.add_argument("--who", default="lead5", help="person: pp5.who entry")
    ap.add_argument("--seed", type=int, default=0, help="take/check: an LTX seed other than m5_skin_pp's 114")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.job == "take" and not a.dry_run and a.seed in LK.SEEDS["m5_skin_takes"]:
        if HEADING6 not in LK.PROMPT_LOG.read_text():
            with LK.PROMPT_LOG.open("a") as fh:
                fh.write(f"\n{HEADING6} (decisions 81, step 4; scripts/m5/skin_pp.py take --seed)\n\n## S2.2's best "
                         "fixed pair (first k106 as it is, last k106 with lead4's crop pass at 0.75) to LTX on seeds 115 "
                         "and 116 (m5_skin_takes); lead5's crop pass and seed 117 only if neither holds him\n")
    if a.job in ("pass", "take") and not a.dry_run:
        if HEADING not in LK.PROMPT_LOG.read_text():
            with LK.PROMPT_LOG.open("a") as fh:
                fh.write(f"\n{HEADING} (decisions 80; scripts/m5/skin_pp.py)\n\n## Lever (a): lead4 (and the Lead where "
                         "he is recast) redrawn by a masked FLUX.2 pass on the screen's own keys (config pp5.keys), her "
                         "portrait the only reference, at denoise 0.85 and 0.75 on seeds 112-113 (m5_skin_pp), each "
                         "composited back through its feathered mask; each shot's best fixed pair to LTX on seed 114\n")
    {"masks": job_masks, "pass": job_pass, "sheet": job_sheet, "measure": job_measure, "fix": job_fix,
     "take": job_take, "check": job_check, "person": job_person}[a.job](a)


if __name__ == "__main__":
    main()
