"""M4 packed floor, part E2 (decisions 62): how long LTX-2.3 carries the people from ONE key, on wide_entrance t12.
- E2a: 1720-1752 (33), the 1720 E1H s57 key as the first frame only
- E2b: 1720-1784 (65), the same
- E2c: 1720-1784 (65), the 1720 key first and the 1736 key (E1Hr s57) as a mid key at frame 16
Part E's canvas (the 1216 tile reflected out to 1280), two stages, the depth guide at the 2015 setting's 1.0 and
part E's prompt. Seeds m4_probe_e2 (takes 63, 65; stage 2 noise +1).
Jobs: guide, ltx --run E2a, measure, sheets, videos, hall.
Usage: .venv/bin/python -I scripts/m4/probe_e2.py <job> [--run E2a] [--seed 63] [--dry-run]
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "m4"))
import m4_look as LK  # noqa: E402
import crowd_take as CT  # noqa: E402
import probe_c as PC  # noqa: E402
import probe_d3 as D3  # noqa: E402
import probe_e as E  # noqa: E402

CFG = LK.CFG
TK = CFG["crowd"]["take"]
Q = CFG["crowd"]["probe_e2"]
QE = CFG["crowd"]["probe_e"]
OUT = ROOT / "renders" / "m4" / "crowd" / "probe_e2"
SEEDS = json.loads((ROOT / "config" / "seeds.json").read_text())["m4_probe_e2"]
R = E.R
F0 = Q["frames"][0]


def frames(run):
    return list(range(F0, F0 + Q["runs"][run]["n"]))


def out_path(run, seed):
    return OUT / f"{run}_s{seed}.mp4"


def job_guide(a):
    """The depth guide over 1720-1784 (one range over all 65 frames) -> guide_65.mp4; the first 33 frames ->
    guide_33.mp4 (the same range, so E2a and E2b see the same guide)."""
    import cv2
    E.FR = list(range(F0, Q["frames"][1] + 1))
    ts = E.depth_tiles()
    gd = OUT / "guide"
    gd.mkdir(parents=True, exist_ok=True)
    for f, v in zip(E.FR, ts):
        cv2.imwrite(str(gd / f"{f:04d}.png"), E.pad(np.stack([v] * 3, -1)))
    LK.enc(gd, F0, OUT / "guide_65.mp4")
    LK.enc(gd, F0, OUT / "guide_33.mp4", n=33, fps=CFG["fps"])
    print("guide ->", (OUT / "guide_65.mp4").relative_to(ROOT), (OUT / "guide_33.mp4").relative_to(ROOT))


def graph(prompt, seed, n, first, guide, guide_strength, mids, prefix, S2):
    """crowd_take.ltx_graph_2stage without a last frame: the first frame in place, the guide, optional mid keys."""
    M = CFG["models"]["ltx"]
    G, o = LK.G, LK.G.o
    fps = CFG["models"]["ltx_fps"]
    Wc, Hc = S2["canvas"]
    g = G()
    ck = g.add("CheckpointLoaderSimple", ckpt_name=M["ckpt"])
    te = g.add("LTXAVTextEncoderLoader", text_encoder=M["text_encoder"], ckpt_name=M["ckpt"], device="default")
    ic = g.add("LoraLoaderModelOnly", model=o(ck), lora_name=M["ic_lora"], strength_model=1.0)
    icp = g.add("GetICLoRAParameters", iclora_model=o(ic))
    model = o(ic)
    vae = o(ck, 2)
    pos = g.add("CLIPTextEncode", text=prompt, clip=o(te))
    neg = g.add("CLIPTextEncode", text=CFG["negative"], clip=o(te))
    cond = g.add("LTXVConditioning", positive=o(pos), negative=o(neg), frame_rate=float(fps))
    frames_ = o(g.add("GetVideoComponents", video=o(g.add("LoadVideo", file=guide))))
    first_img = o(g.add("LoadImage", image=first))
    mid_imgs = [(o(g.add("LoadImage", image=nm)), idx, st) for nm, idx, st in mids]

    def guided(p, ng, lat):
        lat = o(g.add("LTXVImgToVideoInplace", vae=vae, image=first_img, latent=lat, strength=1.0, bypass=False))
        ag = g.add("LTXVAddGuide", positive=p, negative=ng, vae=vae, latent=lat, image=frames_, frame_idx=0,
                   strength=guide_strength, iclora_parameters=o(icp))
        p, ng, lat = o(ag, 0), o(ag, 1), o(ag, 2)
        for im, idx, st in mid_imgs:
            ag = g.add("LTXVAddGuide", positive=p, negative=ng, vae=vae, latent=lat, image=im, frame_idx=int(idx),
                       strength=float(st))
            p, ng, lat = o(ag, 0), o(ag, 1), o(ag, 2)
        return p, ng, lat

    lat1 = o(g.add("EmptyLTXVLatentVideo", width=Wc // 2, height=Hc // 2, length=n, batch_size=1))
    p1, n1, lat1 = guided(o(cond, 0), o(cond, 1), lat1)
    avae = g.add("LTXVAudioVAELoader", ckpt_name=M["ckpt"])
    alat = g.add("LTXVEmptyLatentAudio", frames_number=n, frame_rate=int(fps), batch_size=1, audio_vae=o(avae))
    av1 = g.add("LTXVConcatAVLatent", video_latent=lat1, audio_latent=o(alat))
    ks1 = g.add("KSampler", model=model, seed=seed, steps=M["steps"], cfg=M["cfg"], sampler_name=M["sampler"],
                scheduler=M["scheduler"], positive=p1, negative=n1, latent_image=o(av1), denoise=1.0)
    sep1 = g.add("LTXVSeparateAVLatent", av_latent=o(ks1))
    crop1 = g.add("LTXVCropGuides", positive=p1, negative=n1, latent=o(sep1, 0))
    um = g.add("LatentUpscaleModelLoader", model_name=S2["upscaler"])
    up_ = g.add("LTXVLatentUpsampler", samples=o(crop1, 2), upscale_model=o(um), vae=vae)
    p2, n2, lat2 = guided(o(crop1, 0), o(crop1, 1), o(up_))
    av2 = g.add("LTXVConcatAVLatent", video_latent=lat2, audio_latent=o(sep1, 1))
    guider = g.add("CFGGuider", model=model, positive=p2, negative=n2, cfg=1.0)
    s2 = g.add("SamplerCustomAdvanced", noise=o(g.add("RandomNoise", noise_seed=seed + 1)), guider=o(guider),
               sampler=o(g.add("KSamplerSelect", sampler_name=S2["sampler"])),
               sigmas=o(g.add("ManualSigmas", sigmas=S2["sigmas"])), latent_image=o(av2))
    sep2 = g.add("LTXVSeparateAVLatent", av_latent=o(s2, 0))
    crop2 = g.add("LTXVCropGuides", positive=p2, negative=n2, latent=o(sep2, 0))
    dec = g.add("VAEDecodeTiled", samples=o(crop2, 2), vae=vae, tile_size=768, overlap=64, temporal_size=4096,
                temporal_overlap=64)
    p_ = S2["pad"]
    cut = g.add("ImageCrop", image=o(dec), width=Wc - 2 * p_, height=Hc - 2 * p_, x=p_, y=p_)
    vid = g.add("CreateVideo", images=o(cut), fps=float(fps))
    g.add("SaveVideo", video=o(vid), filename_prefix=prefix, format="auto", codec="auto")
    return g.g


def job_ltx(a):
    TS = TK["two_stage"]
    S2 = {**TS, "canvas": [QE["canvas"], QE["canvas"]], "pad": QE["pad"]}
    st = LK.dial_setting(LK.YEAR_SETTING["2015"])
    up = lambda p, nm: LK.up(p, nm, a.dry_run)
    kd = ROOT / "renders" / "m4" / "crowd" / "probe_e" / "keys_pad"
    first = up(kd / "key_1720.png", "probe_e_key_1720.png")
    for run in a.run.split(","):
        R_ = Q["runs"][run]
        n = R_["n"]
        guide = up(OUT / f"guide_{n}.mp4", f"probe_e2_guide_{n}.mp4")
        mids = [(up(kd / "key_1736.png", "probe_e_key_1736.png"), R_["mid"], QE["key_strength"])] if R_["mid"] else []
        for seed in ([a.seed] if a.seed else SEEDS[0::2]):
            g = graph(QE["prompt"], seed, n, first, guide, st["guide_strength"], mids, f"m4/probe_e2_{run}_s{seed}", S2)
            LK.take("probe_e2_ltx", g, out_path(run, seed), {
                "seed": seed, "stage2_noise_seed": seed + 1, "run": run, "prompt": QE["prompt"], "negative": CFG["negative"],
                "frames": n, "span": [F0, F0 + n - 1], "tile": f"{E.NAME} t{E.TILE} 2x box {E.ROW['box']}",
                "canvas": S2["canvas"], "pad": QE["pad"],
                "guide": f"the tile's Blender depth (renders/m4/crowd/probe_e2/guide_{n}.mp4: relative inverse depth, one range "
                         "over 1720-1784, reflected out 32 px)", "guide_strength": st["guide_strength"],
                "first": str(E.key_path(1720, "chain").relative_to(ROOT)), "first_strength": 1.0,
                "mid_keys": ({"16": str(E.key_path(1736, "chain").relative_to(ROOT)), "strength": QE["key_strength"]}
                             if mids else None), "last": None, "two_stage": TS}, a.dry_run)


# ---------------------------------------------------------------- measures

def setup(run):
    E.FR = frames(run)
    E.F0, E.F1 = E.FR[0], E.FR[-1]


def masks_all(heads):
    """The near faces' masks at every 16th frame with a skin render (1720-1784)."""
    import cv2
    out = {}
    for kf in (1720, 1736, 1752, 1768, 1784):
        mp = D3.maps_at(E.NAME, E.ROW, kf)
        S_ = D3.to_run(mp["skin"], "nearest")
        inv = {v["who"]: int(c) for c, v in mp["MS"]["codes"].items()}
        for w in heads:
            if w not in inv or kf not in heads[w]:
                continue
            hx, hy, hr = heads[w][kf]
            yy, xx = np.ogrid[0:R, 0:R]
            m = (S_ == inv[w]) & ((xx - hx) ** 2 + (yy - hy) ** 2 <= hr ** 2)
            out[(w, kf)] = cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8))
    return out


def job_measure(a):
    """Per take: each near face's median L* every frame (its face mask from the nearest skin render, moved with the
    head), against frame 0 (the 1720 key), with Blender's own change over the same frames (the take's 1x frame) taken
    off, so a face turning into or out of a bulb's light isn't a flash; the pose match every 2nd frame (part E's)."""
    import cv2
    import hand_check as HC
    SK = TK["skincheck"]
    lab = lambda x: cv2.cvtColor(x.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    Y = lambda L: ((L + 16) / 116) ** 3 if L > 8 else L / 903.3
    stops = lambda a_, b_: float(np.log2((Y(a_) + SK["eps"]) / (Y(b_) + SK["eps"])))
    est = HC.Estimator()
    res = {}
    for run in Q["runs"]:
        setup(run)
        heads, J, names, jfr = E.heads_at()
        masks = masks_all(heads)
        BL = [lab(np.asarray(E.blender_tile(f))) for f in E.FR]
        for seed in SEEDS[0::2]:
            p = out_path(run, seed)
            if not p.exists():
                continue
            V = CT.frames_of(p, len(E.FR))
            LV = [lab(v) for v in V]
            skin = {}
            for w in heads:
                rows = {}
                for i, f in enumerate(E.FR):
                    kf = min((1720, 1736, 1752, 1768, 1784), key=lambda q: abs(q - f))
                    m = masks.get((w, kf))
                    if m is None or m.sum() < SK["min_face_px"]:
                        continue
                    dx, dy = heads[w][f][0] - heads[w][kf][0], heads[w][f][1] - heads[w][kf][1]
                    m2 = cv2.warpAffine(m, np.float32([[1, 0, dx], [0, 1, dy]]), (R, R), flags=cv2.INTER_NEAREST) > 0
                    if m2.sum() < SK["min_face_px"]:
                        continue
                    rows[f] = (float(np.median(LV[i][m2][:, 0])), float(np.median(BL[i][m2][:, 0])))
                if F0 not in rows:
                    skin[w] = {"frames": {}, "worst": None, "flash": False}
                    continue
                g0, b0 = rows[F0]
                fr_rows, worst = {}, (0.0, 0.0, None)
                for f, (g_, b_) in rows.items():
                    rel = stops(g_, g0) - stops(b_, b0)
                    dL = (g_ - g0) - (b_ - b0)
                    fr_rows[f] = {"L": round(g_, 1), "L_blender": round(b_, 1), "rel_stops": round(rel, 2), "rel_dL": round(dL, 1)}
                    if abs(rel) > abs(worst[0]):
                        worst = (round(rel, 2), round(dL, 1), f)
                first_flag = next((f for f, r in sorted(fr_rows.items())
                                   if abs(r["rel_stops"]) >= SK["median_stops"] and abs(r["rel_dL"]) >= SK["dL"]), None)
                skin[w] = {"frames": fr_rows, "worst": worst, "flash": first_flag is not None, "first_flag": first_flag}
            motion = {}
            mp0 = D3.maps_at(E.NAME, E.ROW, 1720)
            x0, y0 = mp0["origin"]
            kk = R / mp0["size"]
            for i, f in enumerate(E.FR):
                if i % 2:
                    continue
                img = cv2.cvtColor(V[i], cv2.COLOR_RGB2BGR)
                dets = est.det(img)
                dets = [list(map(float, b_[:4])) for b_ in (dets if dets is not None else [])]
                placed = checked = 0
                for n_ in names:
                    P = J[f"kp_{names.index(n_)}"][jfr.index(f)]
                    px, z = PC.project(E.NAME, P[:14], 2)
                    if (z <= 0.3).any():
                        continue
                    tx, ty = (px[:, 0] - x0) * kk, (px[:, 1] - y0) * kk
                    hgt = float(np.ptp(ty))
                    if hgt < CFG["crowd"]["probe_d"]["people_min_px"] or not (0 < tx.mean() < R and 0 < ty.mean() < R):
                        continue
                    checked += 1
                    rb = [float(tx.min()), float(ty.min()), float(tx.max()), float(ty.max())]
                    best, bi = 0.0, None
                    for j, db in enumerate(dets):
                        v = HC.iou(rb, db)
                        if v > best:
                            best, bi = v, j
                    if bi is None or best < 0.3:
                        continue
                    kps, sc_ = est.pose(img, bboxes=[dets[bi]])
                    pr = [(2, 6), (5, 5), (3, 8), (6, 7), (4, 10), (7, 9), (8, 12), (11, 11), (9, 14), (12, 13), (10, 16), (13, 15)]
                    e_ = [float(np.hypot(kps[0][b_][0] - tx[a_], kps[0][b_][1] - ty[a_])) / hgt for a_, b_ in pr if sc_[0][b_] >= 1.5]
                    placed += bool(e_) and np.median(e_) <= 0.15
                motion[f] = {"checked": checked, "in_place": int(placed)}
            res[f"{run}_s{seed}"] = {"skin": skin, "motion": motion, "flashes": {w: v.get("first_flag") for w, v in skin.items() if v["flash"]}}
            ip = [m["in_place"] for m in motion.values()]
            print(f"{run} s{seed}: flashes {res[f'{run}_s{seed}']['flashes']}; in place per 2nd frame {ip} of {list(motion.values())[0]['checked']}; "
                  f"worst { {w: v['worst'] for w, v in skin.items() if v.get('worst')} }")
    (OUT / "measure.json").write_text(json.dumps(res, indent=1, default=str))


def job_sheets(a):
    """Per take: identity strips (each near person's head every 2nd frame, every 4th for 65 frames, Blender above)
    -> review/m4_probe_e2_identity_<run>_s<seed>.jpg; the hall (the top of the tile and its left wall every 8th
    frame) -> review/m4_probe_e2_hall.jpg."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    MR = json.loads((OUT / "measure.json").read_text()) if (OUT / "measure.json").exists() else {}
    hall_rows = []
    for run in Q["runs"]:
        setup(run)
        heads, J, names, jfr = E.heads_at()
        BLi = [E.blender_tile(f) for f in E.FR]
        step = 2 if len(E.FR) <= 33 else 4
        idx = list(range(0, len(E.FR), step))
        if idx[-1] != len(E.FR) - 1:
            idx.append(len(E.FR) - 1)
        for seed in SEEDS[0::2]:
            p = out_path(run, seed)
            if not p.exists():
                continue
            V = [Image.fromarray(v) for v in CT.frames_of(p, len(E.FR))]
            TT = 80
            people = [w for w in E.NEAR if w in heads]
            sh = Image.new("RGB", (120 + len(idx) * TT, 14 + len(people) * (2 * TT + 6)), (10, 10, 10))
            d = ImageDraw.Draw(sh)
            for c, i in enumerate(idx):
                d.text((120 + c * TT + 2, 1), str(E.FR[i]), fill=(255, 225, 120), font=font)
            for j, w in enumerate(people):
                y = 14 + j * (2 * TT + 6)
                sk = MR.get(f"{run}_s{seed}", {}).get("skin", {}).get(w, {})
                d.text((2, y + 2), w, fill=(230, 230, 230), font=font)
                if sk.get("worst"):
                    d.text((2, y + 16), f"worst {sk['worst'][0]} st", fill=(255, 120, 120) if sk.get("flash") else (200, 200, 120), font=font)
                    d.text((2, y + 30), f"{sk['worst'][1]} L* @{sk['worst'][2]}", fill=(200, 200, 120), font=font)
                for c, i in enumerate(idx):
                    f = E.FR[i]
                    hx, hy, hr = heads[w][f]
                    h = max(30, 2.2 * hr)
                    bx = (int(hx - h), int(hy - h * 0.7), int(hx + h), int(hy + h * 1.3))
                    sh.paste(BLi[i].crop(bx).resize((TT, TT), Image.LANCZOS), (120 + c * TT, y))
                    cr = V[i].crop(bx).resize((TT, TT), Image.LANCZOS)
                    if i == 0 or (Q["runs"][run]["mid"] and i == Q["runs"][run]["mid"]):
                        ImageDraw.Draw(cr).rectangle((0, 0, TT - 1, TT - 1), outline=(255, 225, 0), width=2)
                    sh.paste(cr, (120 + c * TT, y + TT))
            pth = ROOT / "review" / f"m4_probe_e2_identity_{run}_s{seed}.jpg"
            sh.save(pth, quality=80)
            print("->", pth.relative_to(ROOT), f"{pth.stat().st_size / 1e6:.1f} MB")
            # the hall: the tile's top band and its left wall, every 8th frame
            band = [V[i].crop((0, 0, R, 300)).resize((304, 75)) for i in range(0, len(E.FR), 8)]
            hall_rows.append((f"{run} s{seed}", band))
    if hall_rows:
        n = max(len(b) for _, b in hall_rows)
        sh = Image.new("RGB", (130 + n * 304, len(hall_rows) * 80), (10, 10, 10))
        d = ImageDraw.Draw(sh)
        for j, (lab_, band) in enumerate(hall_rows):
            d.text((2, j * 80 + 30), lab_, fill=(230, 230, 230), font=font)
            for c, im in enumerate(band):
                sh.paste(im, (130 + c * 304, j * 80))
        pth = ROOT / "review" / "m4_probe_e2_hall.jpg"
        sh.save(pth, quality=82)
        print("->", pth.relative_to(ROOT), f"{pth.stat().st_size / 1e6:.1f} MB")


def job_holds(a):
    """The near couples' joined holds every 4th frame, Blender above the take, for the 65-frame takes ->
    review/m4_probe_e2_holds_<run>_s<seed>.jpg."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    for run in ("E2b", "E2c"):
        setup(run)
        heads, J, names, jfr = E.heads_at()
        BLi = [E.blender_tile(f) for f in E.FR]
        idx = list(range(0, len(E.FR), 4))
        C = PC.cam_dict(E.NAME)
        x0, y0, x1, y1 = E.ROW["box"]
        k = R / (x1 - x0)
        holds = []
        for lk, fk in CT.couple_pairs(names):
            hs = {}
            for f in E.FR:
                pa, pb = J[f"kp_{names.index(lk)}"][jfr.index(f)], J[f"kp_{names.index(fk)}"][jfr.index(f)]
                js = CT.joined(pa, pb, TK["dmap"]["hands_join_m"])
                if js:
                    px, z = PC.project(E.NAME, [js[0]], 2)
                    hx, hy = (px[0, 0] - x0) * k, (px[0, 1] - y0) * k
                    if 40 < hx < R - 40 and 40 < hy < R - 40:
                        hs[f] = (hx, hy, z[0])
            if len(hs) >= 20:
                holds.append((np.mean([h[2] for h in hs.values()]), lk.split(":")[0], hs))
        holds.sort(key=lambda h: h[0])
        holds = holds[:5]
        for seed in SEEDS[0::2]:
            p = out_path(run, seed)
            if not p.exists():
                continue
            V = [Image.fromarray(v) for v in CT.frames_of(p, len(E.FR))]
            TT = 80
            sh = Image.new("RGB", (100 + len(idx) * TT, len(holds) * (2 * TT + 6)), (10, 10, 10))
            d = ImageDraw.Draw(sh)
            for j, (z, cid, hs) in enumerate(holds):
                y = j * (2 * TT + 6)
                d.text((2, y + 2), f"hold {cid}", fill=(230, 230, 230), font=font)
                last = None
                for c, i in enumerate(idx):
                    h_ = hs.get(E.FR[i]) or last
                    if h_ is None:
                        continue
                    last = h_
                    r_ = max(30, C["lens"] / 36 * 2 * CFG["size"][0] * 0.16 / h_[2] * k)
                    bx = (int(h_[0] - r_), int(h_[1] - r_), int(h_[0] + r_), int(h_[1] + r_))
                    sh.paste(BLi[i].crop(bx).resize((TT, TT), Image.LANCZOS), (100 + c * TT, y))
                    sh.paste(V[i].crop(bx).resize((TT, TT), Image.LANCZOS), (100 + c * TT, y + TT))
            pth = ROOT / "review" / f"m4_probe_e2_holds_{run}_s{seed}.jpg"
            sh.save(pth, quality=80)
            print("->", pth.relative_to(ROOT), [h[1] for h in holds])


def job_videos(a):
    from PIL import Image
    for run in Q["runs"]:
        setup(run)
        for seed in SEEDS[0::2]:
            p = out_path(run, seed)
            if not p.exists():
                continue
            V = CT.frames_of(p, len(E.FR))
            tmp = OUT / f"_sbs_{run}_s{seed}"
            tmp.mkdir(exist_ok=True)
            for i, f in enumerate(E.FR[:len(V)]):
                im = Image.new("RGB", (2 * R, R))
                im.paste(E.blender_tile(f), (0, 0))
                im.paste(Image.fromarray(V[i]), (R, 0))
                im.save(tmp / f"{f:04d}.png")
            o1, o2 = OUT / f"sbs_{run}_s{seed}.mp4", OUT / f"sbs_{run}_s{seed}_half_speed.mp4"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-start_number", str(F0), "-i",
                            str(tmp / "%04d.png"), "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(o1)], check=True)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(o1), "-vf", "setpts=2*PTS", "-c:v", "libx264",
                            "-crf", "16", "-pix_fmt", "yuv420p", str(o2)], check=True)
            shutil.rmtree(tmp)
            print("->", o1.relative_to(ROOT), o2.relative_to(ROOT))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job", choices=["guide", "ltx", "measure", "sheets", "videos", "holds"])
    ap.add_argument("--run", default="E2a,E2b,E2c")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    {"guide": job_guide, "ltx": job_ltx, "measure": job_measure, "sheets": job_sheets, "videos": job_videos, "holds": job_holds}[a.job](a)


if __name__ == "__main__":
    main()
