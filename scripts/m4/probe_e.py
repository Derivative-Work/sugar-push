"""M4 packed floor, part E (decisions 61): LTX-2.3 between chained photographic keys on one tile.
wide_entrance t12 (the 2x box [928, 704, 1632, 1408] run at 1216 px), frames 1720-1752 (33).
- key: the new key at 1752 (part D3's E1H at seed 57 with t12's clean colour source at 1752, the 1736 E1Hr output as
  its reference); keys sheet (Blender | the three keys) -> review/m4_probe_e_keys.jpg
- guide: the tile's Blender depth per frame (probe_e/depth, 2x), cropped, as relative inverse depth normalised over the
  clip (one range for all frames, so it doesn't flicker), reflected out 32 px on every side to the 1280 canvas
- ltx --seed 59: two stages (crowd_take.py ltx_graph_2stage) on the 1280 canvas, the keys at 0 / 16 / 32 at
  crowd.probe_e.key_strength, the guide at route (b)'s 2015 strength, cropped back to 1216
- measure, sheets, videos
Usage: .venv/bin/python -I scripts/m4/probe_e.py key|guide|ltx|measure|sheets|videos [--seed 59] [--dry-run]
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "m4"))
import m4_look as LK  # noqa: E402
import crowd_take as CT  # noqa: E402
import crowd_layout as CL  # noqa: E402
import probe_c as PC  # noqa: E402
import probe_d as PD_  # noqa: E402
import probe_d3 as D3  # noqa: E402

CFG = LK.CFG
TK = CFG["crowd"]["take"]
QE = CFG["crowd"]["probe_e"]
QD = CFG["crowd"]["probe_d"]
OUT = ROOT / "renders" / "m4" / "crowd" / "probe_e"
GEN = LK.GEN / "probe_e"
SEEDS = json.loads((ROOT / "config" / "seeds.json").read_text())["m4_probe_e"]
NAME, TILE = QE["camera"], QE["tile"]
ROW = next(r for r in PD_.tiles()[NAME] if r["tile"] == TILE)
R = ROW["run"]
F0, F1 = QE["frames"]
FR = list(range(F0, F1 + 1))
NEAR = ["E01a:lead", "E02a:lead", "E02a:follow", "E03a:lead", "E03a:follow", "E04a:lead", "E04a:follow",
        "E06a:lead", "E06a:follow", "class:follow2"]


CHAIN = __import__("os").environ.get("PROBE_E_CHAIN", "chain")    # "chain": 1752 refs 1736; "anchor": 1752 refs 1720


def key_path(f, chain=None):
    k = f"{NAME}_t{TILE:02d}"
    c = chain or CHAIN
    return {1720: D3.out_path(k, "E1H", 57), 1736: D3.out_path(f"{k}_f1736", "E1Hr", 57),
            1752: D3.out_path(f"{k}_f1752", "E1Hr" if c == "chain" else "E1Ha", 57)}[f]


def job_key(a):
    ns = SimpleNamespace(frame=1752, ref=key_path(1736) if CHAIN == "chain" else key_path(1720), ref_only=True,
                         dry_run=a.dry_run, job_name="probe_e_key", ref_variant="E1Hr" if CHAIN == "chain" else "E1Ha")
    D3.job_probe_source(ns)
    D3.job_probe_gen(ns)


def blender_tile(f, size=None):
    """The take's Blender frame (1x) at f, the tile's box, scaled to the run size."""
    from PIL import Image
    x0, y0, x1, y1 = [v // 2 for v in ROW["box"]]
    im = Image.open(ROOT / "renders" / "m4" / "crowd" / "take_b4" / "final" / f"{f:04d}.png").convert("RGB")
    return im.crop((x0, y0, x1, y1)).resize((size or R, size or R), Image.LANCZOS)


def job_keys_sheet(a):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    S = 600
    sh = Image.new("RGB", (3 * S, 2 * (S + 30)), (12, 12, 12))
    d = ImageDraw.Draw(sh)
    for c, f in enumerate((1720, 1736, 1752)):
        sh.paste(blender_tile(f, S), (c * S, 30))
        d.text((c * S + 6, 4), f"Blender {f}", fill=(255, 225, 120), font=font)
        sh.paste(Image.open(key_path(f)).convert("RGB").resize((S, S), Image.LANCZOS), (c * S, S + 60))
        d.text((c * S + 6, S + 34), f"key {f}" + ("" if f == 1720 else f" (+ {f - 16} as reference)"), fill=(255, 225, 120), font=font)
    p = ROOT / "review" / "m4_probe_e_keys.jpg"
    sh.save(p, quality=85)
    print("->", p.relative_to(ROOT))


def depth_tiles():
    from PIL import Image
    x0, y0, x1, y1 = ROW["box"]
    ts = []
    for f in FR:
        d = np.asarray(Image.open(OUT / "depth" / f"{f:04d}.png")).astype(np.float32)
        d = d / (65535.0 if d.max() > 255 else 255.0)
        t = np.asarray(Image.fromarray(d[y0:y1, x0:x1]).resize((R, R), Image.BILINEAR))
        dist = QD["depth"]["near"] + (1 - t) * (QD["depth"]["far"] - QD["depth"]["near"])
        ts.append(1.0 / np.maximum(dist, 0.3))
    allv = np.stack(ts)
    lo, hi = np.percentile(allv, 1), np.percentile(allv, 97)
    return [(np.clip((v - lo) / max(1e-6, hi - lo), 0, 1) * 255 + 0.5).astype(np.uint8) for v in ts]


def pad(im):
    import cv2
    p = QE["pad"]
    return cv2.copyMakeBorder(im, p, p, p, p, cv2.BORDER_REFLECT_101)


def job_guide(a):
    import cv2
    gd = OUT / "guide"
    gd.mkdir(parents=True, exist_ok=True)
    for f, v in zip(FR, depth_tiles()):
        cv2.imwrite(str(gd / f"{f:04d}.png"), pad(np.stack([v] * 3, -1)))
    LK.enc(gd, F0, OUT / "guide_depth.mp4")
    kd = OUT / ("keys_pad" if CHAIN == "chain" else "keys_pad_anchor")
    kd.mkdir(exist_ok=True)
    for f in (1720, 1736, 1752):
        im = cv2.imread(str(key_path(f)))
        im = cv2.resize(im, (R, R), interpolation=cv2.INTER_LANCZOS4)
        cv2.imwrite(str(kd / f"key_{f}.png"), pad(im))
    print("guide and padded keys ->", gd.relative_to(ROOT), kd.relative_to(ROOT))


def out_path(seed, tag=""):
    return OUT / f"e_s{seed}{'' if CHAIN == 'chain' else '_anchor'}{tag}.mp4"


def job_ltx(a):
    TS = TK["two_stage"]
    S2 = {**TS, "canvas": [QE["canvas"], QE["canvas"]], "pad": QE["pad"]}
    st = LK.dial_setting(LK.YEAR_SETTING["2015"])
    up = lambda p, nm: LK.up(p, nm, a.dry_run)
    guide = up(OUT / "guide_depth.mp4", "probe_e_guide_depth.mp4")
    kd = OUT / ("keys_pad" if CHAIN == "chain" else "keys_pad_anchor")
    first = up(kd / "key_1720.png", "probe_e_key_1720.png")
    mid = up(kd / "key_1736.png", "probe_e_key_1736.png")
    last = up(kd / "key_1752.png", f"probe_e_key_1752_{CHAIN}.png")
    n = len(FR)
    prompt = QE["prompt"]
    for seed in ([a.seed] if a.seed else SEEDS[0::2]):
        g = CT.ltx_graph_2stage(prompt, seed, n, first, guide, st["guide_strength"], last, QE["key_strength"],
                                [(mid, QE["keys"]["1736"], QE["key_strength"])], f"m4/probe_e_s{seed}", S2)
        for k, nd in g.items():
            if nd["class_type"] == "ImageCrop":
                nd["inputs"].update({"x": QE["pad"], "y": QE["pad"], "width": R, "height": R})
        LK.take("probe_e_ltx", g, out_path(seed), {"chain": CHAIN,
            "seed": seed, "stage2_noise_seed": seed + 1, "prompt": prompt, "negative": CFG["negative"], "frames": n,
            "span": [F0, F1], "tile": f"{NAME} t{TILE} 2x box {ROW['box']}", "canvas": S2["canvas"], "pad": QE["pad"],
            "guide": "the tile's Blender depth (renders/m4/crowd/probe_e/guide_depth.mp4: relative inverse depth, one range "
                     "over the clip, reflected out 32 px)", "guide_strength": st["guide_strength"],
            "keys": {str(f): str(key_path(f).relative_to(ROOT)) for f in (1720, 1736, 1752)},
            "key_frames": QE["keys"], "key_strength": QE["key_strength"], "two_stage": TS}, a.dry_run)


# ---------------------------------------------------------------- measures

def heads_at():
    """Per near person, per frame: the head's centre and radius at the run size (the rig's skull point projected)."""
    J = np.load(ROOT / "renders" / "m4" / "crowd" / "take_b4" / "joints.npz")
    names = [str(x) for x in J["names"]]
    frames = [int(f) for f in J["frames"]]
    C = PC.cam_dict(NAME)
    x0, y0, x1, y1 = ROW["box"]
    k = R / (x1 - x0)
    fpx = C["lens"] / 36 * 2 * CFG["size"][0]
    out = {}
    for w in NEAR + ["class:lead1", "E01a:follow"]:
        if w not in names:
            continue
        P = J[f"kp_{names.index(w)}"]
        rows = {}
        for f in FR:
            p0 = P[frames.index(f)][0]
            px, z = PC.project(NAME, [p0], 2)
            rows[f] = ((px[0, 0] - x0) * k, (px[0, 1] - y0) * k, fpx * 0.12 / z[0] * k)
        out[w] = rows
    return out, J, names, frames


def face_masks(heads):
    """Each near person's face mask at the three keys (skin ID within the head disc), shifted to every frame by the
    head's move from the nearest key."""
    import cv2
    masks = {}
    for kf in (1720, 1736, 1752):
        mp = D3.maps_at(NAME, ROW, kf)
        S_ = D3.to_run(mp["skin"], "nearest")
        inv = {v["who"]: int(c) for c, v in mp["MS"]["codes"].items()}
        for w in heads:
            if w not in inv:
                continue
            hx, hy, hr = heads[w][kf]
            yy, xx = np.ogrid[0:R, 0:R]
            m = (S_ == inv[w]) & ((xx - hx) ** 2 + (yy - hy) ** 2 <= hr ** 2)
            masks[(w, kf)] = cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8))
    return masks


def job_measure(a):
    import cv2
    from PIL import Image
    import hand_check as HC
    SK = TK["skincheck"]
    lab = lambda x: cv2.cvtColor(x.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    Y = lambda L: ((L + 16) / 116) ** 3 if L > 8 else L / 903.3
    heads, J, names, frames = heads_at()
    masks = face_masks(heads)
    est = HC.Estimator()
    KP = {f: {n: J[f"kp_{names.index(n)}"][frames.index(f)] for n in names} for f in FR}
    keys = {f: lab(np.asarray(Image.open(key_path(f)).convert("RGB").resize((R, R), Image.LANCZOS))) for f in (1720, 1736, 1752)}
    res = {}
    for seed in SEEDS[0::2]:
        p = out_path(seed)
        if not p.exists():
            continue
        V = CT.frames_of(p, len(FR))
        skin = {}
        for w in heads:
            row = {}
            for i, f in enumerate(FR):
                kf = min((1720, 1736, 1752), key=lambda q: abs(q - f))
                m = masks.get((w, kf))
                if m is None or m.sum() < SK["min_face_px"]:
                    continue
                dx, dy = heads[w][f][0] - heads[w][kf][0], heads[w][f][1] - heads[w][kf][1]
                m2 = cv2.warpAffine(m, np.float32([[1, 0, dx], [0, 1, dy]]), (R, R), flags=cv2.INTER_NEAREST) > 0
                if m2.sum() < SK["min_face_px"]:
                    continue
                L = float(np.median(lab(V[i])[m2][:, 0]))
                row[f] = {"L": round(L, 1)}
                if f in keys:
                    row[f]["L_key"] = round(float(np.median(keys[f][m > 0][:, 0])), 1)
            # the drift: each frame against the line between its two keys (the video's own values at the keys)
            kv = {f: row[f]["L"] for f in (1720, 1736, 1752) if f in row}
            worst = (0.0, 0.0, None)
            for f, r in row.items():
                lo_k = 1720 if f <= 1736 else 1736
                hi_k = lo_k + 16
                if lo_k in kv and hi_k in kv:
                    t = (f - lo_k) / 16
                    ref = kv[lo_k] * (1 - t) + kv[hi_k] * t
                    st_ = np.log2((Y(r["L"]) + SK["eps"]) / (Y(ref) + SK["eps"]))
                    r["dev_stops"], r["dev_L"] = round(float(st_), 2), round(r["L"] - ref, 1)
                    if abs(st_) > abs(worst[0]):
                        worst = (round(float(st_), 2), round(r["L"] - ref, 1), f)
            skin[w] = {"frames": row, "worst_dev": worst,
                       "flash": abs(worst[0]) >= SK["median_stops"] and abs(worst[1]) >= SK["dL"],
                       "key_vs_video": {f: [row[f]["L"], row[f].get("L_key")] for f in (1720, 1736, 1752) if f in row}}
        # motion: every 2nd frame, YOLOX + RTMW against the rig's projected joints, people at least 120 px tall
        motion = {}
        mp0 = D3.maps_at(NAME, ROW, 1720)
        x0, y0 = mp0["origin"]
        kk = R / mp0["size"]
        for i, f in enumerate(FR):
            if i % 2:
                continue
            img = cv2.cvtColor(V[i], cv2.COLOR_RGB2BGR)
            dets = est.det(img)
            dets = [list(map(float, b_[:4])) for b_ in (dets if dets is not None else [])]
            placed, checked, errs_all = 0, 0, []
            for w, P in KP[f].items():
                px, z = PC.project(NAME, P[:14], 2)
                if (z <= 0.3).any():
                    continue
                tx, ty = (px[:, 0] - x0) * kk, (px[:, 1] - y0) * kk
                hgt = float(np.ptp(ty))
                if hgt < QD["people_min_px"] or tx.mean() < 0 or tx.mean() > R or ty.mean() < 0 or ty.mean() > R:
                    continue
                rb = [float(tx.min()), float(ty.min()), float(tx.max()), float(ty.max())]
                best, bi = 0.0, None
                for j, db in enumerate(dets):
                    v = HC.iou(rb, db)
                    if v > best:
                        best, bi = v, j
                checked += 1
                if bi is None or best < 0.3:
                    continue
                kps, sc_ = est.pose(img, bboxes=[dets[bi]])
                pairs = [(2, 6), (5, 5), (3, 8), (6, 7), (4, 10), (7, 9), (8, 12), (11, 11), (9, 14), (12, 13), (10, 16), (13, 15)]
                e = [float(np.hypot(kps[0][b_][0] - tx[a_], kps[0][b_][1] - ty[a_])) / hgt for a_, b_ in pairs if sc_[0][b_] >= 1.5]
                if e:
                    errs_all.append(float(np.median(e)))
                    placed += np.median(e) <= 0.15
            motion[f] = {"checked": checked, "in_place": int(placed),
                         "median_joint_err": round(float(np.median(errs_all)), 3) if errs_all else None}
        res[f"s{seed}"] = {"skin": skin, "motion": motion,
                           "flashes": [w for w, v in skin.items() if v["flash"]]}
        print(f"s{seed}: skin flashes {res[f's{seed}']['flashes']}; motion in place per frame "
              f"{[m['in_place'] for m in motion.values()]} of {[m['checked'] for m in motion.values()]}; "
              f"worst deviations { {w: v['worst_dev'] for w, v in skin.items()} }")
    (OUT / f"measure{'' if CHAIN == 'chain' else '_anchor'}.json").write_text(json.dumps(res, indent=1, default=str))


def job_sheets(a):
    """Per seed: the identity strips (each near person, every 2nd frame and the keys, 2x crops round the head,
    Blender row above) -> review/m4_probe_e_identity_s<seed>.jpg; the joined holds' strips -> _holds_s<seed>.jpg;
    the per-frame skin plot -> _skin_s<seed>.jpg."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    heads, J, names, frames = heads_at()
    mj = OUT / f"measure{'' if CHAIN == 'chain' else '_anchor'}.json"
    MR = json.loads(mj.read_text()) if mj.exists() else {}
    BL = [blender_tile(f) for f in FR]
    idx = list(range(0, len(FR), 2))
    for seed in SEEDS[0::2]:
        p = out_path(seed)
        if not p.exists():
            continue
        V = [Image.fromarray(v) for v in CT.frames_of(p, len(FR))]
        TT = 86
        people = [w for w in NEAR if w in heads]
        sh = Image.new("RGB", (110 + len(idx) * TT, len(people) * (2 * TT + 14)), (10, 10, 10))
        d = ImageDraw.Draw(sh)
        for j, w in enumerate(people):
            y = j * (2 * TT + 14)
            sk = MR.get(f"s{seed}", {}).get("skin", {}).get(w, {})
            d.text((2, y + 2), w, fill=(230, 230, 230), font=font)
            if sk:
                d.text((2, y + 16), f"worst {sk['worst_dev'][0]} st", fill=(255, 120, 120) if sk.get("flash") else (200, 200, 120), font=font)
                d.text((2, y + 30), f"{sk['worst_dev'][1]} L* @{sk['worst_dev'][2]}", fill=(200, 200, 120), font=font)
            for c, i in enumerate(idx):
                f = FR[i]
                hx, hy, hr = heads[w][f]
                h = max(30, 2.2 * hr)
                bx = (int(hx - h), int(hy - h * 0.7), int(hx + h), int(hy + h * 1.3))
                sh.paste(BL[i].crop(bx).resize((TT, TT), Image.LANCZOS), (110 + c * TT, y + 12))
                cr = V[i].crop(bx).resize((TT, TT), Image.LANCZOS)
                if f in (1720, 1736, 1752):
                    ImageDraw.Draw(cr).rectangle((0, 0, TT - 1, TT - 1), outline=(255, 225, 0), width=2)
                sh.paste(cr, (110 + c * TT, y + 12 + TT))
                if j == 0:
                    d.text((110 + c * TT + 2, 0), str(f), fill=(255, 225, 120), font=font)
        pth = ROOT / "review" / f"m4_probe_e_identity_s{seed}{'' if CHAIN == 'chain' else '_anchor'}.jpg"
        sh.save(pth, quality=80)
        print("->", pth.relative_to(ROOT), f"{pth.stat().st_size / 1e6:.1f} MB")
        # joined holds: the near couples' joined hands, every 2nd frame
        pairs = CT.couple_pairs(names)
        C = PC.cam_dict(NAME)
        x0, y0, x1, y1 = ROW["box"]
        k = R / (x1 - x0)
        holds = []
        for lk, fk in pairs:
            hs = []
            for f in FR:
                pa, pb = J[f"kp_{names.index(lk)}"][frames.index(f)], J[f"kp_{names.index(fk)}"][frames.index(f)]
                js = CT.joined(pa, pb, TK["dmap"]["hands_join_m"])
                if js:
                    px, z = PC.project(NAME, [js[0]], 2)
                    hs.append((f, (px[0, 0] - x0) * k, (px[0, 1] - y0) * k, z[0]))
            ins = [h for h in hs if 40 < h[1] < R - 40 and 40 < h[2] < R - 40]
            if len(ins) >= 10:
                holds.append((np.mean([h[3] for h in ins]), lk.split(":")[0], {h[0]: h for h in ins}))
        holds.sort(key=lambda h: h[0])
        holds = holds[:5]
        sh = Image.new("RGB", (110 + len(idx) * TT, len(holds) * (2 * TT + 14)), (10, 10, 10))
        d = ImageDraw.Draw(sh)
        for j, (z, cid, hs) in enumerate(holds):
            y = j * (2 * TT + 14)
            d.text((2, y + 2), f"hold {cid}", fill=(230, 230, 230), font=font)
            last = None
            for c, i in enumerate(idx):
                f = FR[i]
                h_ = hs.get(f) or last
                if h_ is None:
                    continue
                last = h_
                r_ = max(30, C["lens"] / 36 * 2 * CFG["size"][0] * 0.16 / h_[3] * k)
                bx = (int(h_[1] - r_), int(h_[2] - r_), int(h_[1] + r_), int(h_[2] + r_))
                sh.paste(BL[i].crop(bx).resize((TT, TT), Image.LANCZOS), (110 + c * TT, y + 12))
                sh.paste(V[i].crop(bx).resize((TT, TT), Image.LANCZOS), (110 + c * TT, y + 12 + TT))
        pth = ROOT / "review" / f"m4_probe_e_holds_s{seed}{'' if CHAIN == 'chain' else '_anchor'}.jpg"
        sh.save(pth, quality=80)
        print("->", pth.relative_to(ROOT), f"{pth.stat().st_size / 1e6:.1f} MB", [h[1] for h in holds])


def job_videos(a):
    """Blender tile | generated at the tile's size, the draft's 30 fps, and a 0.5x slow version."""
    from PIL import Image
    for seed in SEEDS[0::2]:
        p = out_path(seed)
        if not p.exists():
            continue
        V = CT.frames_of(p, len(FR))
        tmp = OUT / f"_sbs_s{seed}"
        tmp.mkdir(exist_ok=True)
        for i, f in enumerate(FR):
            im = Image.new("RGB", (2 * R, R))
            im.paste(blender_tile(f), (0, 0))
            im.paste(Image.fromarray(V[i]), (R, 0))
            im.save(tmp / f"{f:04d}.png")
        sfx = "" if CHAIN == "chain" else "_anchor"
        o1 = OUT / f"sbs_s{seed}{sfx}.mp4"
        o2 = OUT / f"sbs_s{seed}{sfx}_half_speed.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-start_number", str(F0), "-i",
                        str(tmp / "%04d.png"), "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(o1)], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(o1), "-vf", "setpts=2*PTS", "-c:v", "libx264",
                        "-crf", "16", "-pix_fmt", "yuv420p", str(o2)], check=True)
        shutil.rmtree(tmp)
        print("->", o1.relative_to(ROOT), o2.relative_to(ROOT))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job", choices=["key", "keys_sheet", "guide", "ltx", "measure", "sheets", "videos"])
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    GEN.mkdir(parents=True, exist_ok=True)
    {"key": job_key, "keys_sheet": job_keys_sheet, "guide": job_guide, "ltx": job_ltx, "measure": job_measure,
     "sheets": job_sheets, "videos": job_videos}[a.job](a)


if __name__ == "__main__":
    main()
