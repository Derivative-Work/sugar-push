"""M4 packed floor, part D (decisions 57): FLUX.2 [dev] drawing from empty noise under the Fun ControlNet Union
(the bryanmcguire/comfyui-flux2fun-controlnet nodes, FLUX.2-dev-Fun-Controlnet-Union-2602) on part C2's tiles (frame
1720, wide_entrance and balcony_28 at 2x, 704 px tiles run at 1216 px), the controls drawn from the Blender build:
- pose: OpenPose COCO-18 skeletons with OpenPose's colours (left and right, so facing reads) and 21-point hands, from
  every person's bones (blender/m4_crowd_take.py --what pose: keypoints_<frame>.json), each joint drawn only where the
  person shows in the whole-person ID render (a hidden joint isn't drawn), far to near
- depth: the 2x mist depth (near white), normalised per tile
- edges: white lines on black from renders without CG texture: the whole-person and skin ID renders' boundaries, the
  depth's edges, and the flat-lit render's colour boundaries (blurred first, so stripes and knit don't draw)
Variants: D1 pose, D2 depth, D3 edges, D4 pose then depth (two applies chained). Her tile two ways: a, her references
(images 1 and 2) with the control; b, her couple left out (no skeletons, not in the list), then pasted whole from part
C's key of that tile (main couple at 0.35).
Jobs: controls, gen --variant D1 [--seed-index 0] [--strength], measure, sheets.
Usage: .venv/bin/python -I scripts/m4/probe_d.py <job> ...
"""
import argparse
import colorsys
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "m4"))
import m4_look as LK  # noqa: E402
import probe_c as PC  # noqa: E402
import probe_c2 as C2  # noqa: E402

CFG = LK.CFG
TK = CFG["crowd"]["take"]
QD = CFG["crowd"]["probe_d"]
PDd = ROOT / "renders" / "m4" / "crowd" / "probe_d"
GEN = LK.GEN / __import__("os").environ.get("PROBE_D_GEN", "probe_d")       # (part D2: probe_d2)
OUTD = ROOT / "renders" / "m4" / "crowd" / __import__("os").environ.get("PROBE_D_GEN", "probe_d")   # its measures
SEEDS = json.loads((ROOT / "config" / "seeds.json").read_text())["m4_probe_d"]
FR = PC.FR

LIMBS = [(1, 2), (1, 5), (2, 3), (3, 4), (5, 6), (6, 7), (1, 8), (8, 9), (9, 10), (1, 11), (11, 12), (12, 13), (1, 0),
         (0, 14), (14, 16), (0, 15), (15, 17)]
COLORS = [[255, 0, 0], [255, 85, 0], [255, 170, 0], [255, 255, 0], [170, 255, 0], [85, 255, 0], [0, 255, 0],
          [0, 255, 85], [0, 255, 170], [0, 255, 255], [0, 170, 255], [0, 85, 255], [0, 0, 255], [85, 0, 255],
          [170, 0, 255], [255, 0, 255], [255, 0, 170], [255, 0, 85]]
HAND_EDGES = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8), (0, 9), (9, 10), (10, 11), (11, 12),
              (0, 13), (13, 14), (14, 15), (15, 16), (0, 17), (17, 18), (18, 19), (19, 20)]


def tiles():
    return json.loads((C2.PD / "tiles.json").read_text())


def tile_crop(A, row, interp="nearest"):
    """A 2x-frame array cropped to the tile and resized to its run size."""
    from PIL import Image
    x0, y0, x1, y1 = row["box"]
    R = row["run"]
    sub = A[y0:y1, x0:x1]
    m = {"nearest": Image.NEAREST, "bilinear": Image.BILINEAR, "lanczos": Image.LANCZOS}[interp]
    if sub.dtype not in (np.uint8,):
        if sub.dtype in (np.int32, np.int64):
            return np.asarray(Image.fromarray(sub.astype(np.int32)).resize((R, R), m))
        return np.asarray(Image.fromarray(sub.astype(np.float32)).resize((R, R), m))
    return np.asarray(Image.fromarray(sub).resize((R, R), m))


def main_codes(M):
    return [int(i) for i, c in M["codes"].items() if c["who"] in PC.MAIN]


def pose_image(name, row, frame=FR, leave_out=()):
    """The tile's OpenPose image at its run size."""
    import cv2
    R = row["run"]
    x0, y0, x1, y1 = row["box"]
    k = R / (x1 - x0)
    I, M = PC.ids(name, 2)
    KP = json.loads((PDd / f"keypoints_{frame}.json").read_text())
    C = PC.cam_dict(name)
    canvas = np.zeros((R, R, 3), np.uint8)
    people = []
    for code, p in KP.items():
        if int(code) in leave_out:
            continue
        body = np.array(p["body"], float)
        px, z = PC.project(name, body, 2)
        if (z <= 0.3).any():
            continue
        tx, ty = (px[:, 0] - x0) * k, (px[:, 1] - y0) * k
        if tx.max() < -50 or tx.min() > R + 50 or ty.max() < -50 or ty.min() > R + 50:
            continue
        # a joint shows where the person shows in the ID render near it (3 px at 2x)
        vis = np.zeros(18, bool)
        for j in range(18):
            xi, yi = int(round(px[j, 0])), int(round(px[j, 1]))
            if 0 <= xi < I.shape[1] and 0 <= yi < I.shape[0]:
                win = I[max(0, yi - 3):yi + 4, max(0, xi - 3):xi + 4]
                vis[j] = (win == int(code)).any()
        # the face points show if the head does
        if vis[0] or (I[max(0, int(px[0, 1]) - 6):int(px[0, 1]) + 7, max(0, int(px[0, 0]) - 6):int(px[0, 0]) + 7] == int(code)).any():
            vis[[0, 14, 15, 16, 17]] = True
        hgt = float(np.ptp(ty[:14][vis[:14]])) if vis[:14].sum() >= 2 else 0.0
        people.append((float(np.mean(z)), code, tx, ty, vis, hgt, p))
    people.sort(key=lambda r: -r[0])                       # far first, near drawn over
    for zc, code, tx, ty, vis, hgt, p in people:
        sw = int(max(2, min(8, round(0.02 * max(hgt, 40)))))
        for i, (a, b) in enumerate(LIMBS):
            if not (vis[a] and vis[b]):
                continue
            cur = canvas.copy()
            X = np.array([ty[a], ty[b]])
            Y = np.array([tx[a], tx[b]])
            mX, mY = X.mean(), Y.mean()
            length = float(np.hypot(X[0] - X[1], Y[0] - Y[1]))
            angle = float(np.degrees(np.arctan2(X[0] - X[1], Y[0] - Y[1])))
            poly = cv2.ellipse2Poly((int(mY), int(mX)), (int(length / 2), sw), int(angle), 0, 360, 1)
            cv2.fillConvexPoly(cur, poly, COLORS[i])
            canvas = cv2.addWeighted(canvas, 0.4, cur, 0.6, 0)
        for j in range(18):
            if vis[j]:
                cv2.circle(canvas, (int(tx[j]), int(ty[j])), sw, COLORS[j], -1)
        # hands, where the person is big enough for them to be seen
        for hk, wj in (("lhand", 7), ("rhand", 4)):
            if p.get(hk) is None or not vis[wj] or hgt < 140:
                continue
            hp, hz = PC.project(name, np.array(p[hk], float), 2)
            hx, hy = (hp[:, 0] - x0) * k, (hp[:, 1] - y0) * k
            for ie, (a, b) in enumerate(HAND_EDGES):
                col = [int(255 * v) for v in colorsys.hsv_to_rgb(ie / len(HAND_EDGES), 1.0, 1.0)]
                cv2.line(canvas, (int(hx[a]), int(hy[a])), (int(hx[b]), int(hy[b])), col, 2)
            for j in range(21):
                cv2.circle(canvas, (int(hx[j]), int(hy[j])), 3, (0, 0, 255), -1)
    return canvas


def depth_image(name, row, frame=FR):
    from PIL import Image
    d = np.asarray(Image.open(PDd / name / f"depth_2x_{frame}.png")).astype(np.float32)
    d /= 65535.0 if d.max() > 255 else 255.0
    t = tile_crop(d, row, "bilinear")
    # the render stores 1 - mist (near white, linear in distance); the control as relative inverse depth (MiDaS's
    # kind: the near people spread, the far room compressed), normalised in the tile
    dist = QD["depth"]["near"] + (1 - t) * (QD["depth"]["far"] - QD["depth"]["near"])
    inv = 1.0 / np.maximum(dist, 0.3)
    lo, hi = np.percentile(inv, 1), np.percentile(inv, 97)       # (a near strand of bulbs would take the range)
    v = np.clip((inv - lo) / max(1e-6, hi - lo), 0, 1)
    return (np.stack([v] * 3, -1) * 255 + 0.5).astype(np.uint8)


def edges_image(name, row):
    import cv2
    from PIL import Image
    x0, y0, x1, y1 = row["box"]
    I, _ = PC.ids(name, 2)
    S_, _ = PC.ids(name, 2, "skin")
    alb = np.asarray(Image.open(PC.PD / name / "albedo_2x.png").convert("RGB"))
    d = np.asarray(Image.open(PDd / name / f"depth_2x_{FR}.png")).astype(np.float32)
    d = d / (65535.0 if d.max() > 255 else 255.0)
    sl = (slice(y0, y1), slice(x0, x1))
    ids_ = I[sl]
    e = np.zeros(ids_.shape, bool)
    for A in (ids_, S_[sl]):
        e |= (np.abs(np.diff(A, axis=0, prepend=A[:1])) > 0) | (np.abs(np.diff(A, axis=1, prepend=A[:, :1])) > 0)
    dd = d[sl]
    dd8 = (np.clip((dd - dd.min()) / max(1e-6, np.ptp(dd)), 0, 1) * 255).astype(np.uint8)
    e |= cv2.Canny(cv2.GaussianBlur(dd8, (0, 0), 1.0), 8, 24) > 0
    a = cv2.GaussianBlur(alb[sl], (0, 0), 3.0)
    e |= cv2.Canny(cv2.cvtColor(a, cv2.COLOR_RGB2GRAY), 30, 80) > 0
    e = cv2.dilate(e.astype(np.uint8), np.ones((2, 2), np.uint8))
    R = row["run"]
    v = np.asarray(Image.fromarray(e * 255).resize((R, R), Image.BILINEAR))
    v = (v > 60).astype(np.uint8) * 255
    return np.stack([v] * 3, -1)


def ctrl_path(name, tile, kind, tag=""):
    return PDd / name / "controls" / f"t{tile:02d}_{kind}{tag}.png"


def job_controls(a):
    from PIL import Image
    for name, rows in tiles().items():
        _, M = PC.ids(name, 2)
        mc = main_codes(M)
        for row in rows:
            i = row["tile"]
            p = ctrl_path(name, i, "pose")
            p.parent.mkdir(parents=True, exist_ok=True)
            Image.fromarray(pose_image(name, row)).save(p)
            if row["her"]:
                Image.fromarray(pose_image(name, row, leave_out=mc)).save(ctrl_path(name, i, "pose", "_nomain"))
            Image.fromarray(depth_image(name, row)).save(ctrl_path(name, i, "depth"))
            Image.fromarray(edges_image(name, row)).save(ctrl_path(name, i, "edges"))
            print(name, i, "controls")


def prompt_for(name, row, her_mode):
    """Part C's per-person list under a photograph framing (crowd.probe_d.prompt), the room's line and the
    guardrails; her line in her tile (a); her couple left out of the list in (b)."""
    I, M, P_, couples, tiles_, asg = C2.assignment(name)
    mine = [p for p, t in asg.items() if t == row["tile"]]
    if her_mode == "b":
        mine = [p for p in mine if P_[p]["who"] not in PC.MAIN]
    full = PC.tile_prompt(mine, P_, couples, False)
    i = full.find("In this section: ")
    j = full.find(". ", i)
    people = full[i + len("In this section: "):j] if i >= 0 else ""
    her = (PC.her_line() + " ") if her_mode == "a" else ""
    return LK.fill(QD["prompt"].replace("{people}", people).replace("{her}", her), "2015", "lead2")


def ctrl_graph(prompt, seed, R, controls, refs=(), prefix="m4/probe_d"):
    """FLUX.2 [dev] from empty noise: text, guidance, her references (if any), each control applied in turn
    (Flux2FunControlNetApply, chained), then the picture."""
    M = CFG["models"]["flux"]
    g = LK.G()
    o = LK.G.o
    unet = g.add("UNETLoader", unet_name=M["unet"], weight_dtype="default")
    clip = g.add("CLIPLoader", clip_name=M["clip"], type="flux2", device="default")
    vae = g.add("VAELoader", vae_name=M["vae"])
    cond = g.add("CLIPTextEncode", text=prompt, clip=o(clip))
    cond = g.add("FluxGuidance", conditioning=o(cond), guidance=M["guidance"])
    for r in refs:
        lr = g.add("LoadImage", image=r)
        sc = g.add("ImageScaleToTotalPixels", image=o(lr), upscale_method="area", megapixels=1.0, resolution_steps=1)
        cond = g.add("ReferenceLatent", conditioning=o(cond), latent=o(g.add("VAEEncode", pixels=o(sc), vae=o(vae))))
    cn = g.add("Flux2FunControlNetLoader", controlnet_name=QD["controlnet"])
    for img, strength in controls:
        cond = g.add("Flux2FunControlNetApply", conditioning=o(cond), controlnet=o(cn), vae=o(vae), strength=strength,
                     control_image=o(g.add("LoadImage", image=img)))
    sig = g.add("Flux2Scheduler", steps=M["steps"], width=R, height=R)
    lat = g.add("EmptyFlux2LatentImage", width=R, height=R, batch_size=1)
    guider = g.add("BasicGuider", model=o(unet), conditioning=o(cond))
    s = g.add("SamplerCustomAdvanced", noise=o(g.add("RandomNoise", noise_seed=seed)), guider=o(guider),
              sampler=o(g.add("KSamplerSelect", sampler_name=M["sampler"])), sigmas=o(sig), latent_image=o(lat))
    g.add("SaveImage", images=o(g.add("VAEDecode", samples=o(s), vae=o(vae))), filename_prefix=prefix)
    return g.g


VARIANTS = {"D1": ["pose"], "D2": ["depth"], "D3": ["edges"], "D4": ["pose", "depth"]}


def out_path(name, tile, variant, seed, strength, her_mode=""):
    return GEN / name / f"t{tile:02d}_{variant}{her_mode}_st{int(round(strength * 100))}_s{seed}.png"


def job_gen(a):
    refs = LK.refs_for(a.dry_run)
    strength = a.strength or QD["strength"]
    seeds = [SEEDS[a.seed_index]] if a.seed_index is not None else SEEDS
    for name, rows in tiles().items():
        if a.camera and name != a.camera:
            continue
        for row in rows:
            if a.tiles and str(row["tile"]) not in a.tiles.split(","):
                continue
            i, R = row["tile"], row["run"]
            for her_mode in (("a", "b") if row["her"] else ("",)):
                if a.her and row["her"] and her_mode not in a.her:
                    continue
                prompt = prompt_for(name, row, her_mode)
                ctrls = []
                for kind in VARIANTS[a.variant]:
                    tag = "_nomain" if (kind == "pose" and her_mode == "b") else ""
                    p = ctrl_path(name, i, kind, tag)
                    ctrls.append((LK.up(p, f"probe_d_{name}_{p.name}", a.dry_run), strength))
                for seed in seeds:
                    out = out_path(name, i, a.variant, seed, strength, her_mode)
                    out.parent.mkdir(parents=True, exist_ok=True)
                    g = ctrl_graph(prompt, seed, R, ctrls, refs if her_mode == "a" else (),
                                   prefix=f"m4/probe_d_{name}_{a.variant}")
                    LK.take("probe_d_control", g, out, {
                        "seed": seed, "prompt": prompt, "variant": a.variant, "controls": VARIANTS[a.variant],
                        "control_images": [str(ctrl_path(name, i, k, "_nomain" if (k == "pose" and her_mode == "b") else "").relative_to(ROOT))
                                           for k in VARIANTS[a.variant]],
                        "strength": strength, "controlnet": QD["controlnet"], "camera": name, "frame": FR, "tile": i,
                        "tile_box_2x": row["box"], "run_px": R, "latent": "empty, full denoise",
                        "her": her_mode or None, "refs": (["follow_ref", "follow_face"][:len(refs)] if her_mode == "a" else []),
                        "why": row["why"]}, a.dry_run)
                    if her_mode == "b" and not a.dry_run:
                        composite_main(name, row, out)


def composite_main(name, row, out):
    """(b): her couple pasted whole from part C's key of the tile (bodies 0.75, the main couple at 0.35), over the
    generated tile: their whole-person matte, grown 3 px into the background, feathered 1.5 px."""
    import cv2
    from PIL import Image
    R = row["run"]
    I, M = PC.ids(name, 2)
    It = tile_crop(I, row)
    m = np.isin(It, main_codes(M)).astype(np.uint8)
    g_ = cv2.dilate(m, np.ones((7, 7), np.uint8)) > 0
    g_ &= (It == 0) | (m > 0)
    al = np.maximum(cv2.GaussianBlur(g_.astype(np.float32), (0, 0), 1.5), m.astype(np.float32))[..., None]
    key = np.asarray(Image.open(PC.GEN / "tiles" / name / "tiles_b75" / f"tile_{row['tile']:02d}_s{PC.SEED}.png").convert("RGB")
                     .resize((R, R), Image.LANCZOS)).astype(np.float32)
    gen = np.asarray(Image.open(out).convert("RGB").resize((R, R), Image.LANCZOS)).astype(np.float32)
    comp = gen * (1 - al) + key * al
    Image.fromarray(np.clip(comp + 0.5, 0, 255).astype(np.uint8)).save(out.with_name(out.stem + "_comp.png"))


# ---------------------------------------------------------------- measures and sheets

def outputs():
    if __import__("os").environ.get("PROBE_D_BASELINE"):          # the Blender tiles themselves (the measure's control)
        return sorted((GEN / "baseline").glob("*/t*_s*.png"))
    return sorted(p for p in GEN.glob("*/t*_s*.png") if not p.stem.endswith("_comp"))


def parse(p):
    name = p.parent.name
    st = p.stem.split("_")
    tile = int(st[0][1:])
    return name, tile, st[1], int(st[2][2:]), int(st[3][1:])


def job_measure(a):
    """Per output: each person's placement (box shift by gradient phase correlation against the Blender tile, edge
    distance from their matte to the output's edges), and the skin check on their face (part C2's measure)."""
    import cv2
    from PIL import Image
    SK = TK["skincheck"]
    lab = lambda x: cv2.cvtColor(x.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    Y = lambda L: ((L + 16) / 116) ** 3 if L > 8 else L / 903.3
    T = tiles()
    res = {}
    for p in outputs():
        name, tile, var, st, seed = parse(p)
        row = next(r for r in T[name] if r["tile"] == tile)
        R = row["run"]
        bl = np.asarray(Image.open(C2.tile_in(name, tile)).convert("RGB"))
        I, S_, M, heads = C2.tile_maps(name, row)
        who = {int(c): v["who"] for c, v in M["codes"].items()}
        dark = {int(c): "darkskinned" in v.get("desc", {}).get("skin_tex", "") for c, v in M["codes"].items()}
        her_b = var.endswith("b")
        q = p.with_name(p.stem + "_comp.png") if her_b else p
        gen = np.asarray(Image.open(q).convert("RGB").resize((R, R), Image.LANCZOS))
        gr = lambda im: cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 1.5)
        gb, gg = gr(bl), gr(gen)
        gxb = np.hypot(cv2.Sobel(gb, cv2.CV_32F, 1, 0), cv2.Sobel(gb, cv2.CV_32F, 0, 1))
        gxg = np.hypot(cv2.Sobel(gg, cv2.CV_32F, 1, 0), cv2.Sobel(gg, cv2.CV_32F, 0, 1))
        dist = cv2.distanceTransform((~(cv2.Canny(gg.astype(np.uint8), 20, 60) > 0)).astype(np.uint8), cv2.DIST_L2, 3)
        Lb, Lg = lab(bl), lab(gen)
        people = []
        for code in np.unique(I):
            if code in (0, PC.U.ROOM_CODE):
                continue
            m = I == code
            if m.sum() < 400:
                continue
            ys, xs = np.nonzero(m)
            bx = (max(0, xs.min() - 24), max(0, ys.min() - 24), min(R, xs.max() + 24), min(R, ys.max() + 24))
            win = cv2.createHanningWindow((bx[2] - bx[0], bx[3] - bx[1]), cv2.CV_32F)
            (dx, dy), resp = cv2.phaseCorrelate(gxb[bx[1]:bx[3], bx[0]:bx[2]], gxg[bx[1]:bx[3], bx[0]:bx[2]], win)
            bd = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
            r = {"who": who.get(int(code), str(code)), "px": int(np.ptp(ys)), "shift_px": round(float(np.hypot(dx, dy)), 1),
                 "corr": round(float(resp), 2), "edge_px": round(float(np.median(dist[bd])), 1), "dark": dark.get(int(code), False)}
            r["found"] = r["corr"] >= CFG["crowd"]["probe_c2"]["min_corr"] and r["shift_px"] <= CFG["crowd"]["probe_c2"]["max_shift_px"]
            h = heads.get(int(code))
            fm = S_ == code
            if h is not None:
                yy, xx = np.ogrid[0:R, 0:R]
                fm = fm & ((xx - h[0]) ** 2 + (yy - h[1]) ** 2 <= h[2] ** 2)
            fm = cv2.erode(fm.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
            if fm.sum() >= SK["min_face_px"]:
                fm2 = cv2.warpAffine(fm.astype(np.uint8), np.float32([[1, 0, dx], [0, 1, dy]]), (R, R),
                                     flags=cv2.INTER_NEAREST) > 0 if r["found"] else fm
                lb, lt = float(np.median(Lb[fm][:, 0])), float(np.median(Lg[fm2][:, 0]))
                r.update({"L_b": round(lb, 1), "L_t": round(lt, 1), "stops": float(np.log2((Y(lt) + SK["eps"]) / (Y(lb) + SK["eps"])))})
            people.append(r)
        faces = [r for r in people if "stops" in r and np.isfinite(r["stops"])]     # (a face shifted off the tile: none)
        if faces:
            o_s = float(np.median([r["stops"] for r in faces]))
            o_l = float(np.median([r["L_t"] - r["L_b"] for r in faces]))
            for r in faces:
                r["rel"] = round(r["stops"] - o_s, 2)
                r["dL_rel"] = round(r["L_t"] - r["L_b"] - o_l, 1)
                r["stops"] = round(r["stops"], 2)
                r["flag"] = abs(r["rel"]) >= SK["median_stops"] and abs(r["dL_rel"]) >= SK["dL"]
        found = [r for r in people if r["found"]]
        key = f"{name}/t{tile:02d}/{var}/st{st}/s{seed}"
        res[key] = {"people": people, "measured": len(people), "found": len(found),
                    "within_4px": sum(1 for r in found if r["shift_px"] <= 4),
                    "within_8px": sum(1 for r in found if r["shift_px"] <= 8),
                    "median_edge_px": round(float(np.median([r["edge_px"] for r in people])), 1) if people else None,
                    "skin_flagged": [r["who"] for r in faces if r.get("flag")]}
        print(f"{key}: {res[key]['within_4px']}/{len(people)} within 4 px, {res[key]['within_8px']} within 8, "
              f"edge {res[key]['median_edge_px']}, skin flagged {res[key]['skin_flagged']}")
    OUTD.mkdir(parents=True, exist_ok=True)
    (OUTD / "measure.json").write_text(json.dumps(res, indent=1))


def job_people(a):
    """Placement by people (the gradient correlation can't match a render to a photograph): YOLOX (rtmlib, as
    hand_check) finds the people in the output tile; each Blender person at least crowd.probe_d.people_min_px tall
    (their matte's box, visible part) is matched to a detection by IoU; RTMW whole-body on the matched box gives their
    shoulders, hips, knees and ankles, compared with the rig's projected joints (error as a share of their height).
    A person is 'in place' with IoU >= 0.5 and joint error <= 15% of their height. Detections no Blender person
    matches, on the floor's part of the tile, are 'extra'. -> people.json, printed per output."""
    import cv2
    from PIL import Image
    sys.path.insert(0, str(ROOT / "scripts" / "m4"))
    import hand_check as HC
    est = HC.Estimator()
    T = tiles()
    res = {}
    for p in outputs():
        name, tile, var, st, seed = parse(p)
        row = next(r for r in T[name] if r["tile"] == tile)
        R = row["run"]
        x0, y0, x1, y1 = row["box"]
        k = R / (x1 - x0)
        I, M = PC.ids(name, 2)
        It = tile_crop(I, row)
        KP = json.loads((PDd / f"keypoints_{FR}.json").read_text())
        q = p.with_name(p.stem + "_comp.png") if var.endswith("b") else p
        img = cv2.cvtColor(np.asarray(Image.open(q).convert("RGB").resize((R, R), Image.LANCZOS)), cv2.COLOR_RGB2BGR)
        dets = est.det(img)
        dets = [list(map(float, b[:4])) for b in (dets if dets is not None else [])]
        people, used = [], set()
        for code in np.unique(It):
            if code in (0, PC.U.ROOM_CODE) or str(code) not in KP:
                continue
            ys, xs = np.nonzero(It == code)
            if len(ys) < 200 or np.ptp(ys) < QD["people_min_px"]:
                continue
            rb = [float(xs.min()), float(ys.min()), float(xs.max()), float(ys.max())]
            best, bi = 0.0, None
            for i, db in enumerate(dets):
                v = HC.iou(rb, db)
                if v > best:
                    best, bi = v, i
            r = {"who": KP[str(code)]["who"], "px": int(np.ptp(ys)), "iou": round(best, 2)}
            if bi is not None and best >= 0.3:
                used.add(bi)
                kps, sc = est.pose(img, bboxes=[dets[bi]])
                body = np.array(KP[str(code)]["body"], float)
                px, z = PC.project(name, body, 2)
                tx, ty = (px[:, 0] - x0) * k, (px[:, 1] - y0) * k
                # COCO-18 shoulders, hips, knees, ankles -> WholeBody's 6/5, 12/11, 14/13, 16/15 (right/left)
                pairs = [(2, 6), (5, 5), (8, 12), (11, 11), (9, 14), (12, 13), (10, 16), (13, 15)]
                errs = []
                for a_, b_ in pairs:
                    xi, yi = int(round(px[a_, 0])), int(round(px[a_, 1]))
                    seen = 0 <= xi < I.shape[1] and 0 <= yi < I.shape[0] and (I[max(0, yi - 3):yi + 4, max(0, xi - 3):xi + 4] == code).any()
                    if seen and sc[0][b_] >= 1.5:
                        errs.append(float(np.hypot(kps[0][b_][0] - tx[a_], kps[0][b_][1] - ty[a_])))
                r["joint_err"] = round(float(np.median(errs)) / max(1, r["px"]), 3) if errs else None
            r["in_place"] = r["iou"] >= 0.5 and r.get("joint_err") is not None and r["joint_err"] <= 0.15
            people.append(r)
        floor = It > 0
        extra = 0
        for i, db in enumerate(dets):
            if i in used:
                continue
            cx, cy = int((db[0] + db[2]) / 2), int((db[1] + db[3]) / 2)
            if 0 <= cy < R and 0 <= cx < R and (db[3] - db[1]) >= QD["people_min_px"]:
                extra += 1
        key = f"{name}/t{tile:02d}/{var}/st{st}/s{seed}"
        res[key] = {"people": people, "checked": len(people), "in_place": sum(r["in_place"] for r in people),
                    "detections": len(dets), "extra": extra}
        print(f"{key}: {res[key]['in_place']}/{len(people)} in place (IoU>=0.5, joints<=15%), {extra} extra people")
    OUTD.mkdir(parents=True, exist_ok=True)
    (OUTD / ("people_baseline.json" if __import__("os").environ.get("PROBE_D_BASELINE") else "people.json")).write_text(json.dumps(res, indent=1))


def job_sheets(a):
    """Per tile: Blender | the controls | every output (her tile (b): the composite), at full run size, the pose
    skeleton drawn faintly over each output (so a person off their skeleton shows); per camera, 2x crops of every
    dark-skinned face and the near faces and the hands, Blender | each output."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 28)
    fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    MR = json.loads((OUTD / "measure.json").read_text()) if (OUTD / "measure.json").exists() else {}
    for name, rows in tiles().items():
        crops = []
        for row in rows:
            i, R = row["tile"], row["run"]
            outs = [p for p in outputs() if parse(p)[0] == name and parse(p)[1] == i]
            if not outs:
                continue
            pose = np.asarray(Image.open(ctrl_path(name, i, "pose")).convert("RGB")).astype(np.float32)
            ims = [("Blender tile: " + ", ".join(row["why"]), Image.open(C2.tile_in(name, i)).convert("RGB"))]
            for k_ in ("pose", "depth", "edges"):
                ims.append((f"control: {k_}", Image.open(ctrl_path(name, i, k_)).convert("RGB")))
            for p in outs:
                _, _, var, st, seed = parse(p)
                q = p.with_name(p.stem + "_comp.png") if var.endswith("b") else p
                g = np.asarray(Image.open(q).convert("RGB").resize((R, R), Image.LANCZOS)).astype(np.float32)
                m = MR.get(f"{name}/t{i:02d}/{var}/st{st}/s{seed}", {})
                lab_ = f"{var} {st / 100:.2f} s{seed}: {m.get('within_4px')}/{m.get('measured')} in place, flags {len(m.get('skin_flagged', []))}"
                ims.append((lab_, Image.fromarray(g.astype(np.uint8))))
                over = np.where(pose.sum(-1, keepdims=True) > 30, 0.55 * g + 0.45 * pose, g)
                ims.append((lab_ + " + pose", Image.fromarray(over.astype(np.uint8))))
            cols = 4
            nrow = (len(ims) + cols - 1) // cols
            sh = Image.new("RGB", (cols * R, nrow * (R + 40)), (12, 12, 12))
            d = ImageDraw.Draw(sh)
            for j, (lab_, im) in enumerate(ims):
                x, y = (j % cols) * R, (j // cols) * (R + 40)
                sh.paste(im.resize((R, R)), (x, y + 40))
                d.text((x + 6, y + 4), lab_[:70], fill=(255, 225, 120), font=font)
            pth = ROOT / "review" / f"m4_probe_d_{name}_t{i:02d}.jpg"
            sh.resize((sh.width // 2, sh.height // 2), Image.LANCZOS).save(pth, quality=88)
            print("->", pth.relative_to(ROOT))
            # faces
            I, S_, M, heads = C2.tile_maps(name, row)
            gens = [(parse(p)[2] + f" s{parse(p)[4]}", Image.open(p.with_name(p.stem + "_comp.png") if parse(p)[2].endswith("b") else p)
                     .convert("RGB").resize((R, R), Image.LANCZOS)) for p in outs]
            for code, (hx, hy, hr) in heads.items():
                dk = "darkskinned" in M["codes"].get(str(code), {}).get("desc", {}).get("skin_tex", "")
                if not (S_ == code).any() or hr < (6 if dk else 12):
                    continue
                h = max(24, 2.4 * hr)
                if not (h <= hx <= R - h and h <= hy <= R - h):
                    continue
                bx = (int(hx - h), int(hy - h), int(hx + h), int(hy + h))
                flags = []
                for p in outs:
                    _, _, var, st, seed = parse(p)
                    r = next((r for r in MR.get(f"{name}/t{i:02d}/{var}/st{st}/s{seed}", {}).get("people", [])
                              if r["who"] == M["codes"][str(code)]["who"]), {})
                    flags.append(f"{var} s{seed}: {r.get('rel', '-')}/{r.get('dL_rel', '-')}" + (" !" if r.get("flag") else ""))
                crops.append((f"t{i:02d} {M['codes'][str(code)]['who']}{' (dark)' if dk else ''}",
                              [ims[0][1].crop(bx)] + [g.crop(bx) for _, g in gens], flags))
        if not crops:
            continue
        TT = 150
        n = max(len(c[1]) for c in crops)
        sh = Image.new("RGB", (190 + n * TT, len(crops) * (TT + 4)), (12, 12, 12))
        d = ImageDraw.Draw(sh)
        for j, (lab_, tl, flags) in enumerate(crops):
            y = j * (TT + 4)
            d.text((2, y + 2), lab_[:30], fill=(220, 220, 220), font=fs)
            for c, t in enumerate(tl):
                sh.paste(t.resize((TT - 2, TT - 2), Image.LANCZOS), (190 + c * TT, y))
                if c and c - 1 < len(flags):
                    d.text((190 + c * TT + 2, y + TT - 16), flags[c - 1], fill=(255, 255, 0), font=fs)
        pth = ROOT / "review" / f"m4_probe_d_{name}_faces.jpg"
        sh.save(pth, quality=86)
        print("->", pth.relative_to(ROOT))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job", choices=["controls", "gen", "measure", "people", "sheets"])
    ap.add_argument("--variant", default="D1", choices=list(VARIANTS))
    ap.add_argument("--strength", type=float, default=0.0)
    ap.add_argument("--seed-index", type=int, default=None)
    ap.add_argument("--camera", default="")
    ap.add_argument("--tiles", default="")
    ap.add_argument("--her", default="", help="gen: her tile's modes to run (a, b, ab)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    {"controls": job_controls, "gen": job_gen, "measure": job_measure, "people": job_people, "sheets": job_sheets}[a.job](a)


if __name__ == "__main__":
    main()
