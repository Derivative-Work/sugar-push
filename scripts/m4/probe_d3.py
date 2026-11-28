"""M4 packed floor, part D3 (decisions 59): part D2's E1 with a clean colour source.
- source: the camera without haze or depth of field (blender/m4_crowd_take.py --what clean), each person's visible
  skin (the skin ID render) painted flat with their own tone: their median colour in the clean render, or where that
  is too dark to read (median L* under skin_min_L or fewer than skin_min_px pixels), their texture's tone in the
  flat-lit render multiplied by the region's hall grade (the per-channel median ratio clean / flat-lit over the skin
  that is well lit), then a Gaussian of sigma px at the run size. Stages: <spec>_clean, _painted, _blur (+ _paint.json)
- specs: wide_entrance t12 and balcony_28 t12 (2x, part C's tiles); the far tile wide_entrance t07 at 4x (a border
  render), as four 704 px sub-tiles of the 4x frame (people twice part D2's size at the 1216 px run size): t07q0..q3
- E1: the blurred source as the init at denoise 0.92, part D's depth control (0.75), no map. E1H: the hall's landmarks
  (the whole-person ID render's landmark code) sharp from the clean render in the init, held at hall_map in a map.
- measures: per output, the skin check on every face against the clean render, placement (YOLOX + RTMW against the
  rig's projected joints, as probe_d people), the light (median L*, b*); sheets with every dark-skinned face,
  Blender clean | D2's best | D3's outputs.
- balcony_28: the haze and the defocus put back after generation from Blender's depth: per depth bin a fit of the
  camera-real frame against the clean one (final ~ a * clean + b, low-passed), and a depth blur from the lens.
Usage: .venv/bin/python -I scripts/m4/probe_d3.py source|gen|measure|haze|sheets [--variant E1,E1H]
"""
import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "m4"))
import m4_look as LK  # noqa: E402
import probe_c as PC  # noqa: E402
import probe_c2 as C2  # noqa: E402
import probe_c_util as U  # noqa: E402
import probe_d as PD_  # noqa: E402
import probe_d2 as D2  # noqa: E402

CFG = LK.CFG
TK = CFG["crowd"]["take"]
Q = CFG["crowd"]["probe_d3"]
QD = CFG["crowd"]["probe_d"]
OUT = ROOT / "renders" / "m4" / "crowd" / "probe_d3"
GEN = LK.GEN / "probe_d3"
SEEDS = json.loads((ROOT / "config" / "seeds.json").read_text())["m4_probe_d3"]
W1, H1 = CFG["size"]
R = 1216


# ---------------------------------------------------------------- the tile specs

def specs():
    """{key: spec}: camera, scale s, the region (full-frame px at s), and the files at that scale."""
    out = {}
    T = PD_.tiles()
    for item in Q["tiles"]:
        name, t = item.split(":")
        row = next(r for r in T[name] if r["tile"] == int(t))
        out[f"{name}_t{int(t):02d}"] = {"camera": name, "s": 2, "box": row["box"], "row": row, "tile": int(t)}
    FA = Q["far"]
    s = FA["scale"]
    bx = [v * s // 2 for v in FA["box2x"]]
    for qi, (dx, dy) in enumerate(((0, 0), (704, 0), (0, 704), (704, 704))):
        out[f"{FA['camera']}_t{FA['tile']:02d}q{qi}"] = {
            "camera": FA["camera"], "s": s, "box": [bx[0] + dx, bx[1] + dy, bx[0] + dx + 704, bx[1] + dy + 704],
            "border": bx, "tile": FA["tile"], "quad": qi}
    return out


def load_maps(sp):
    """The region's clean render, skin IDs, whole-person IDs, flat-lit render and depth (0-1, near white) at native
    resolution, the skin json, and the region's origin in the full frame at its scale."""
    from PIL import Image
    name, s = sp["camera"], sp["s"]
    x0, y0, x1, y1 = sp["box"]
    fr = Q["frame"]
    if s == 2:
        clean = np.asarray(Image.open(OUT / name / f"clean_2x_{fr}.png").convert("RGB"))
        S_, MS = PC.ids(name, 2, "skin")
        I, M = PC.ids(name, 2)
        alb = np.asarray(Image.open(PC.PD / name / "albedo_2x.png").convert("RGB"))
        d = np.asarray(Image.open(PD_.PDd / name / f"depth_2x_{fr}.png")).astype(np.float32)
        ox, oy = 0, 0
    else:
        sf = s
        clean = np.asarray(Image.open(OUT / name / f"far_clean_{sf}x_{fr}.png").convert("RGB"))
        S_, MS = U.load(OUT / name / f"far_skin_{sf}x_{fr:04d}.png", OUT / name / f"far_skin_{sf}x_ids.json")
        I, M = U.load(OUT / name / f"far_ids_{sf}x_{fr:04d}.png", OUT / name / f"far_ids_{sf}x_ids.json")
        alb = np.asarray(Image.open(OUT / name / f"far_albedo_{sf}x_{fr}.png").convert("RGB"))
        d = np.asarray(Image.open(OUT / name / f"far_depth_{sf}x_{fr}.png")).astype(np.float32)
        ox, oy = sp["border"][0], sp["border"][1]
    d = d / (65535.0 if d.max() > 255 else 255.0)
    sl = (slice(y0 - oy, y1 - oy), slice(x0 - ox, x1 - ox))
    return {"clean": clean[sl], "skin": S_[sl], "ids": I[sl], "alb": alb[sl], "depth": d[sl], "MS": MS, "M": M,
            "origin": (x0, y0), "size": x1 - x0}


def heads(sp, mp):
    """{code: (hx, hy, hr)} at the run size, from the skin json (full-frame px at the spec's scale)."""
    k = R / mp["size"]
    x0, y0 = mp["origin"]
    fr = mp["MS"]["frames"][str(Q["frame"])]
    return {int(c): ((v[4] - x0) * k, (v[5] - y0) * k, v[6] * k) for c, v in fr.items()
            if not c.endswith("_arms") and len(v) >= 7}


def to_run(A, interp):
    from PIL import Image
    m = {"nearest": Image.NEAREST, "bilinear": Image.BILINEAR, "lanczos": Image.LANCZOS}[interp]
    if A.dtype == np.uint8:
        return np.asarray(Image.fromarray(A).resize((R, R), m))
    if A.dtype.kind in "iu":
        return np.asarray(Image.fromarray(A.astype(np.int32)).resize((R, R), m))
    return np.asarray(Image.fromarray(A.astype(np.float32)).resize((R, R), m))


def src_path(key, stage):
    return OUT / "source" / f"{key}_{stage}.png"


# ---------------------------------------------------------------- the colour source, the controls

def job_source(a):
    import cv2
    from PIL import Image
    lab = lambda x: cv2.cvtColor(x.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    for key, sp in specs().items():
        mp = load_maps(sp)
        clean, S_, alb = mp["clean"].astype(np.float32), mp["skin"], mp["alb"].astype(np.float32)
        codes = [int(c) for c in np.unique(S_) if c]
        Lc = lab(clean)[..., 0]
        # the hall's grade: clean / flat-lit over well-lit skin
        lit = np.zeros(S_.shape, bool)
        for c in codes:
            m = S_ == c
            if m.sum() >= Q["skin_min_px"] and np.median(Lc[m]) >= Q["skin_min_L"]:
                lit |= m
        grade = (np.median(clean[lit], 0) / np.maximum(1, np.median(alb[lit], 0))) if lit.sum() > 50 else np.array([0.55, 0.42, 0.30])
        painted = clean.copy()
        rows = {}
        for c in codes:
            m = S_ == c
            n = int(m.sum())
            Lm = float(np.median(Lc[m]))
            if n >= Q["skin_min_px"] and Lm >= Q["skin_min_L"]:
                col, how = np.median(clean[m], 0), "clean"
            else:
                col, how = np.median(alb[m], 0) * grade, "flat-lit x grade"
            painted[m] = col
            who = mp["MS"]["codes"].get(str(c), {}).get("who", str(c))
            rows[who] = {"px": n, "clean_L": round(Lm, 1), "source": how, "rgb": [round(float(v), 1) for v in col]}
        cr = to_run(np.clip(clean + 0.5, 0, 255).astype(np.uint8), "lanczos")
        pr = to_run(np.clip(painted + 0.5, 0, 255).astype(np.uint8), "lanczos")
        bl = cv2.GaussianBlur(pr.astype(np.float32), (0, 0), Q["sigma"])
        OUT.joinpath("source").mkdir(parents=True, exist_ok=True)
        Image.fromarray(cr).save(src_path(key, "clean"))
        Image.fromarray(pr).save(src_path(key, "painted"))
        Image.fromarray(np.clip(bl + 0.5, 0, 255).astype(np.uint8)).save(src_path(key, "blur"))
        # the hall: the landmarks sharp from the clean render, and the map
        room = (to_run(mp["ids"], "nearest") == U.ROOM_CODE).astype(np.uint8)
        al = cv2.GaussianBlur(cv2.dilate(room, np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), 4)[..., None]
        hall = cr.astype(np.float32) * al + bl * (1 - al)
        Image.fromarray(np.clip(hall + 0.5, 0, 255).astype(np.uint8)).save(src_path(key, "blur_hall"))
        Image.fromarray(((1 - al[..., 0] * (1 - Q["hall_map"])) * 255 + 0.5).astype(np.uint8)).convert("RGB").save(src_path(key, "hallmap"))
        # the depth control (part D's normalisation: relative inverse depth, 1st-97th percentile)
        t = to_run(mp["depth"].astype(np.float32), "bilinear")
        dist = QD["depth"]["near"] + (1 - t) * (QD["depth"]["far"] - QD["depth"]["near"])
        inv = 1.0 / np.maximum(dist, 0.3)
        lo, hi = np.percentile(inv, 1), np.percentile(inv, 97)
        v = (np.clip((inv - lo) / max(1e-6, hi - lo), 0, 1) * 255 + 0.5).astype(np.uint8)
        Image.fromarray(np.stack([v] * 3, -1)).save(src_path(key, "depthctrl"))
        n_cl = sum(1 for r in rows.values() if r["source"] == "clean")
        (OUT / "source" / f"{key}_paint.json").write_text(json.dumps({"grade": [round(float(g), 3) for g in grade],
                                                                       "people": rows, "landmark_px": int(room.sum())}, indent=1))
        print(f"{key}: {len(rows)} people painted ({n_cl} from the clean render, {len(rows) - n_cl} flat-lit x grade "
              f"{np.round(grade, 2)}), landmarks {int(room.sum())} px")


def prompt_for(key, sp):
    if sp["s"] == 2:
        return D2.prompt_for(sp["camera"], sp["row"])
    # a sub-tile: the people whose 2x box centre falls in its 2x area
    I, M, P_, couples, tiles_, asg = C2.assignment(sp["camera"])
    s = sp["s"]
    x0, y0, x1, y1 = [v * 2 / s for v in sp["box"]]
    mine = [p for p, v in P_.items() if x0 <= (v["box2x"][0] + v["box2x"][2]) / 2 < x1 and y0 <= (v["box2x"][1] + v["box2x"][3]) / 2 < y1]
    full = PC.tile_prompt(mine, P_, couples, False)
    i = full.find("In this section: ")
    j = full.find(". ", i)
    people = full[i + len("In this section: "):j] if i >= 0 else ""
    return LK.fill(CFG["crowd"]["probe_d2"]["prompt"].replace("{people}", people).replace("{her}", ""), "2015", "lead2")


def out_path(key, variant, seed):
    return GEN / f"{key}_{variant}_s{seed}.png"


def job_gen(a):
    st = QD["strength"]
    for key, sp in specs().items():
        if a.only and not any(key.startswith(o) for o in a.only.split(",")):
            continue
        prompt = prompt_for(key, sp)
        if a.nolist:            # a diagnostic: no per-person list, the colour alone saying who stands where
            prompt = LK.fill(CFG["crowd"]["probe_d2"]["prompt"].replace("{people}", Q["nolist_people"]).replace("{her}", ""),
                             "2015", "lead2")
        dep = LK.up(src_path(key, "depthctrl"), f"probe_d3_{key}_depth.png", a.dry_run)
        for v in a.variant.split(","):
            den = Q["denoise"]
            if v == "E1H":
                init_p, mask_p = src_path(key, "blur_hall"), src_path(key, "hallmap")
                mask = LK.up(mask_p, f"probe_d3_{key}_hallmap.png", a.dry_run)
            else:
                init_p, mask_p, mask = src_path(key, "blur"), None, None
                if v.startswith("E1d"):          # a diagnostic at another denoise (E1d85: 0.85)
                    den = int(v[3:5]) / 100
            init = LK.up(init_p, f"probe_d3_{init_p.name}", a.dry_run)
            for seed in (SEEDS[:1] if a.one_seed else SEEDS):
                out = out_path(key, v + ("N" if a.nolist else ""), seed)
                out.parent.mkdir(parents=True, exist_ok=True)
                g = D2.graph(prompt, seed, R, init, den, [(dep, st)], (), prefix=f"m4/probe_d3_{key}_{v}", mask=mask)
                LK.take("probe_d3_colour", g, out, {
                    "seed": seed, "prompt": prompt, "variant": v, "spec": key, "camera": sp["camera"], "scale": sp["s"],
                    "region": sp["box"], "frame": Q["frame"], "run_px": R,
                    "colour_source": f"{src_path(key, 'blur').relative_to(ROOT)} (clean render, skin painted, sigma {Q['sigma']})",
                    "init": str(init_p.relative_to(ROOT)), "denoise": den,
                    "denoise_map": (f"{mask_p.relative_to(ROOT)} (the hall's landmarks at {Q['hall_map']})" if mask_p else "none"),
                    "controls": [["depth", st]], "control_images": [str(src_path(key, "depthctrl").relative_to(ROOT))],
                    "controlnet": QD["controlnet"]}, a.dry_run)


# ---------------------------------------------------------------- the haze back (balcony_28)

def job_haze(a):
    """balcony_28: the camera-real frame's haze and defocus put back on each generated tile, from Blender's depth."""
    import cv2
    from PIL import Image
    name = "balcony_28"
    key = f"{name}_t12"
    sp = specs()[key]
    fin = np.asarray(Image.open(PC.PD / name / "final_2x.png").convert("RGB")).astype(np.float32)
    cln = np.asarray(Image.open(OUT / name / f"clean_2x_{Q['frame']}.png").convert("RGB")).astype(np.float32)
    d = np.asarray(Image.open(PD_.PDd / name / f"depth_2x_{Q['frame']}.png")).astype(np.float32)
    d = d / (65535.0 if d.max() > 255 else 255.0)
    dist = QD["depth"]["near"] + (1 - d) * (QD["depth"]["far"] - QD["depth"]["near"])
    lp = lambda x: cv2.GaussianBlur(x, (0, 0), 10)
    fl, cl = lp(fin), lp(cln)
    edges = np.array([0, 4, 6, 8, 10, 12, 14, 17, 20, 25, 30, 45])
    fit = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (dist >= lo) & (dist < hi)
        if m.sum() < 500:
            continue
        ab = []
        for ch in range(3):
            x, y = cl[..., ch][m], fl[..., ch][m]
            A = np.stack([x, np.ones_like(x)], 1)
            ab.append(np.linalg.lstsq(A, y, rcond=None)[0])
        fit.append(((lo + hi) / 2, [float(v[0]) for v in ab], [float(v[1]) for v in ab]))
    zs = np.array([f[0] for f in fit])
    A_ = np.array([f[1] for f in fit])
    B_ = np.array([f[2] for f in fit])
    C = CFG["crowd"]["probe_c"]["cameras"][name]
    focus = json.loads((PC.PD / "blender_probe.json").read_text())["cameras"][name]["focus_m"]
    x0, y0, x1, y1 = sp["box"]
    k = R / (x1 - x0)
    dt = cv2.resize(dist[y0:y1, x0:x1], (R, R), interpolation=cv2.INTER_LINEAR)
    a_t = np.stack([np.interp(dt, zs, A_[:, ch]) for ch in range(3)], -1)
    b_t = np.stack([np.interp(dt, zs, B_[:, ch]) for ch in range(3)], -1)
    f_m = C["lens"] / 1000
    coc = f_m ** 2 / (C["fstop"] * (focus - f_m)) * np.abs(dt - focus) / np.maximum(dt, 0.3) / 0.036 * (2 * W1) * k
    sig = coc / 2.355
    rows = {"fit": [{"z": f[0], "a": f[1], "b": f[2]} for f in fit], "focus_m": focus}
    for p in sorted(GEN.glob(f"{key}_*_s*.png")):
        if p.stem.endswith("_haze"):
            continue
        g = np.asarray(Image.open(p).convert("RGB").resize((R, R), Image.LANCZOS)).astype(np.float32)
        levels = [0, 1.5, 3, 5, 8]
        blurs = [g if s_ == 0 else cv2.GaussianBlur(g, (0, 0), s_) for s_ in levels]
        out = np.zeros_like(g)
        idx = np.interp(sig, levels, np.arange(len(levels)))
        lo_i = np.floor(idx).astype(int)
        hi_i = np.minimum(lo_i + 1, len(levels) - 1)
        w = (idx - lo_i)[..., None]
        for li in range(len(levels)):
            out += blurs[li] * (((lo_i == li)[..., None]) * (1 - w) + ((hi_i == li)[..., None]) * w)
        out = out * a_t + b_t
        q = p.with_name(p.stem + "_haze.png")
        Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8)).save(q)
        print("->", q.relative_to(ROOT))
    (OUT / "haze_fit.json").write_text(json.dumps(rows, indent=1))


# ---------------------------------------------------------------- measures

def job_measure(a):
    import cv2
    from PIL import Image
    import hand_check as HC
    est = HC.Estimator()
    SK = TK["skincheck"]
    lab = lambda x: cv2.cvtColor(x.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    Y = lambda L: ((L + 16) / 116) ** 3 if L > 8 else L / 903.3
    KP = json.loads((PD_.PDd / f"keypoints_{Q['frame']}.json").read_text())
    res = {}
    for key, sp in specs().items():
        mp = load_maps(sp)
        Sr, Ir = to_run(mp["skin"], "nearest"), to_run(mp["ids"], "nearest")
        hd = heads(sp, mp)
        ref = np.asarray(Image.open(src_path(key, "clean")).convert("RGB"))
        if sp["camera"] == "balcony_28":
            fin = np.asarray(Image.open(PC.PD / "balcony_28" / "final_2x.png").convert("RGB"))
            x0, y0, x1, y1 = sp["box"]
            ref_haze = np.asarray(Image.fromarray(fin[y0:y1, x0:x1]).resize((R, R), Image.LANCZOS))
        Lref = lab(ref)
        dark = {int(c): "darkskinned" in v.get("desc", {}).get("skin_tex", "") for c, v in mp["MS"]["codes"].items()}
        who = {int(c): v["who"] for c, v in mp["MS"]["codes"].items()}
        outs = sorted(GEN.glob(f"{key}_*_s*.png"))
        d2 = None
        if sp["s"] == 2:
            d2 = LK.GEN / "probe_d2" / sp["camera"] / f"t{sp['tile']:02d}_E1Dd92g18_st75_s57.png"
        for p in outs + ([d2] if d2 is not None and d2.exists() else []):
            g = np.asarray(Image.open(p).convert("RGB").resize((R, R), Image.LANCZOS))
            Lr = Lref
            if p.stem.endswith("_haze"):
                Lr = lab(ref_haze)
            Lg = lab(g)
            faces = []
            for code, (hx, hy, hr) in hd.items():
                m = Sr == code
                if not m.any():
                    continue
                yy, xx = np.ogrid[0:R, 0:R]
                reg = cv2.erode((m & ((xx - hx) ** 2 + (yy - hy) ** 2 <= hr ** 2)).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
                if reg.sum() < SK["min_face_px"]:
                    continue
                lb, lt = float(np.median(Lr[reg][:, 0])), float(np.median(Lg[reg][:, 0]))
                faces.append({"who": who.get(int(code), str(code)), "dark": dark.get(int(code), False), "n": int(reg.sum()),
                              "L_b": round(lb, 1), "L_t": round(lt, 1),
                              "stops": float(np.log2((Y(lt) + SK["eps"]) / (Y(lb) + SK["eps"])))})
            if faces:
                o_s = float(np.median([r["stops"] for r in faces]))
                o_l = float(np.median([r["L_t"] - r["L_b"] for r in faces]))
                for r in faces:
                    r["rel"] = round(r["stops"] - o_s, 2)
                    r["dL_rel"] = round(r["L_t"] - r["L_b"] - o_l, 1)
                    r["flag"] = abs(r["rel"]) >= SK["median_stops"] and abs(r["dL_rel"]) >= SK["dL"]
            # placement
            img = cv2.cvtColor(g, cv2.COLOR_RGB2BGR)
            dets = est.det(img)
            dets = [list(map(float, b_[:4])) for b_ in (dets if dets is not None else [])]
            kk = R / mp["size"]
            x0, y0 = mp["origin"]
            placed = checked = 0
            for code in np.unique(Ir):
                if code in (0, U.ROOM_CODE) or str(code) not in KP:
                    continue
                ys, xs = np.nonzero(Ir == code)
                if len(ys) < 200 or np.ptp(ys) < QD["people_min_px"]:
                    continue
                checked += 1
                rb = [float(xs.min()), float(ys.min()), float(xs.max()), float(ys.max())]
                best, bi = 0.0, None
                for i, db in enumerate(dets):
                    v = HC.iou(rb, db)
                    if v > best:
                        best, bi = v, i
                if bi is None or best < 0.5:
                    continue
                kps, sc_ = est.pose(img, bboxes=[dets[bi]])
                px, z = PC.project(sp["camera"], np.array(KP[str(code)]["body"], float), sp["s"])
                tx, ty = (px[:, 0] - x0) * kk, (px[:, 1] - y0) * kk
                errs = [float(np.hypot(kps[0][b_][0] - tx[a_], kps[0][b_][1] - ty[a_]))
                        for a_, b_ in [(2, 6), (5, 5), (8, 12), (11, 11), (9, 14), (12, 13), (10, 16), (13, 15)] if sc_[0][b_] >= 1.5]
                if errs and np.median(errs) / max(1, np.ptp(ys)) <= 0.15:
                    placed += 1
            Lall = Lg
            res[f"{key}/{p.stem}"] = {
                "faces": faces, "flagged": [r["who"] for r in faces if r.get("flag")],
                "dark_flagged": [r["who"] for r in faces if r.get("flag") and r["dark"]],
                "dark_faces": sum(r["dark"] for r in faces), "in_place": placed, "checked": checked,
                "L_median": round(float(np.median(Lall[..., 0])), 1), "b_median": round(float(np.median(Lall[..., 2])), 1),
                "ref_L_median": round(float(np.median(Lr[..., 0])), 1), "ref_b_median": round(float(np.median(Lr[..., 2])), 1)}
            r_ = res[f"{key}/{p.stem}"]
            print(f"{key} {p.stem}: {r_['in_place']}/{r_['checked']} in place; skin flags {len(r_['flagged'])}/{len(faces)} "
                  f"(dark {len(r_['dark_flagged'])}/{r_['dark_faces']}); L* {r_['L_median']} (ref {r_['ref_L_median']}), "
                  f"b* {r_['b_median']} (ref {r_['ref_b_median']})")
    (OUT / "measure.json").write_text(json.dumps(res, indent=1))


def job_sheets(a):
    """Per spec: the stages (clean, painted, blurred, hall init), D2's best, every output; then every dark-skinned
    face, Blender clean | D2 E1 0.92 s57 | each D3 output. Sheets over 2 MB go to renders/m4/crowd/probe_d3/sheets."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    MR = json.loads((OUT / "measure.json").read_text()) if (OUT / "measure.json").exists() else {}

    def save(im, nm):
        p = ROOT / "review" / nm
        im.save(p, quality=82)
        if p.stat().st_size > 2_000_000:
            q = OUT / "sheets" / nm
            q.parent.mkdir(parents=True, exist_ok=True)
            p.replace(q)
            p = q
        print("->", p.relative_to(ROOT), f"{p.stat().st_size / 1e6:.1f} MB")

    S = 520
    for key, sp in specs().items():
        ims = [(f"{key} clean (Blender, no haze, no defocus)", Image.open(src_path(key, "clean"))),
               ("skin painted", Image.open(src_path(key, "painted"))), (f"blurred sigma {Q['sigma']}", Image.open(src_path(key, "blur"))),
               ("E1H init", Image.open(src_path(key, "blur_hall")))]
        d2 = None
        if sp["s"] == 2:
            d2 = LK.GEN / "probe_d2" / sp["camera"] / f"t{sp['tile']:02d}_E1Dd92g18_st75_s57.png"
        else:
            p2 = LK.GEN / "probe_d2" / sp["camera"] / f"t{sp['tile']:02d}_E1Dd92g18_st75_s57.png"
            if p2.exists():
                q = sp["quad"]
                im = Image.open(p2).convert("RGB")
                h = im.size[0] // 2
                d2 = im.crop(((q % 2) * h, (q // 2) * h, (q % 2) * h + h, (q // 2) * h + h)).resize((R, R), Image.LANCZOS)
        if d2 is not None:
            m = MR.get(f"{key}/{d2.stem}", {}) if isinstance(d2, Path) else {}
            ims.append((f"D2 E1 0.92 s57: flags {len(m.get('flagged', []))}/{len(m.get('faces', []))}" if m else "D2 E1 0.92 s57 (its quarter)",
                        Image.open(d2) if isinstance(d2, Path) else d2))
        for p in sorted(GEN.glob(f"{key}_*_s*.png")):
            m = MR.get(f"{key}/{p.stem}", {})
            ims.append((f"{p.stem[len(key) + 1:]}: place {m.get('in_place', '-')}/{m.get('checked', '-')}, flags "
                        f"{len(m.get('flagged', []))}/{len(m.get('faces', []))} (dark {len(m.get('dark_flagged', []))}/{m.get('dark_faces', '-')}), "
                        f"L* {m.get('L_median', '-')}", Image.open(p)))
        cols = 4
        nrow = (len(ims) + cols - 1) // cols
        sh = Image.new("RGB", (cols * S, nrow * (S + 22)), (12, 12, 12))
        d = ImageDraw.Draw(sh)
        for j, (lab_, im) in enumerate(ims):
            x, y = (j % cols) * S, (j // cols) * (S + 22)
            sh.paste(im.convert("RGB").resize((S, S), Image.LANCZOS), (x, y + 22))
            d.text((x + 4, y + 3), lab_[:72], fill=(255, 225, 120), font=font)
        save(sh, f"m4_probe_d3_{key}.jpg")
        # dark-skinned faces
        mp = load_maps(sp)
        Sr = to_run(mp["skin"], "nearest")
        hd = heads(sp, mp)
        cols_ = [("Blender clean", Image.open(src_path(key, "clean")).convert("RGB"))]
        if d2 is not None:
            cols_.append(("D2 E1 0.92 s57", (Image.open(d2) if isinstance(d2, Path) else d2).convert("RGB").resize((R, R))))
        cols_ += [(p.stem[len(key) + 1:], Image.open(p).convert("RGB").resize((R, R))) for p in sorted(GEN.glob(f"{key}_*_s*.png"))]
        dark = []
        for code, (hx, hy, hr) in hd.items():
            c = mp["MS"]["codes"].get(str(code), {})
            if "darkskinned" not in c.get("desc", {}).get("skin_tex", "") or not (Sr == code).any() or hr < 8:
                continue
            h = max(28, 2.6 * hr)
            if h <= hx <= R - h and h <= hy <= R - h:
                dark.append((c["who"], (int(hx - h), int(hy - h), int(hx + h), int(hy + h))))
        if not dark:
            continue
        TT = 104
        sh = Image.new("RGB", (140 + len(cols_) * TT, 16 + len(dark) * (TT + 2)), (10, 10, 10))
        d = ImageDraw.Draw(sh)
        for c, (lab_, _) in enumerate(cols_):
            d.text((140 + c * TT + 2, 2), lab_[:17], fill=(255, 225, 120), font=fs)
        for j, (w, bx) in enumerate(dark):
            y = 16 + j * (TT + 2)
            d.text((2, y + 2), w, fill=(220, 220, 220), font=fs)
            for c, (_, im) in enumerate(cols_):
                sh.paste(im.crop(bx).resize((TT, TT), Image.LANCZOS), (140 + c * TT, y))
        save(sh, f"m4_probe_d3_{key}_dark.jpg")


# ---------------------------------------------------------------- the identity probe (1736)

def maps_at(name, row, fr):
    """wide_entrance's 2x maps at frame fr (the clean render, skin and whole-person IDs, depth), cropped to the tile."""
    from PIL import Image
    if fr == Q["frame"]:
        sp = {"camera": name, "s": 2, "box": row["box"]}
        return load_maps(sp)
    x0, y0, x1, y1 = row["box"]
    cp = OUT / name / f"clean_2x_{fr}.png"
    clean = np.asarray(Image.open(cp).convert("RGB")) if cp.exists() else None      # (part E2's later frames: IDs only)
    S_, MS = U.load(OUT / name / f"skin_2x_{fr:04d}.png", OUT / name / "skin_2x_ids.json")
    I, M = U.load(OUT / name / f"ids_2x_{fr:04d}.png", OUT / name / "ids_2x_ids.json")
    dp = PD_.PDd / name / f"depth_2x_{fr}.png"
    if not dp.exists():
        dp = ROOT / "renders" / "m4" / "crowd" / "probe_e" / "depth" / f"{fr:04d}.png"
    d = np.asarray(Image.open(dp)).astype(np.float32)
    d = d / (65535.0 if d.max() > 255 else 255.0)
    sl = (slice(y0, y1), slice(x0, x1))
    return {"clean": clean[sl] if clean is not None else None, "skin": S_[sl], "ids": I[sl], "alb": None, "depth": d[sl], "MS": MS, "M": M,
            "origin": (x0, y0), "size": x1 - x0}


def job_probe_source(a):
    """t12's colour source at crowd.probe_d3.frames_wide[1] (1736), as job_source at 1720, except where a person's
    skin is too dark or small to read in the clean render: there the colour their 1720 source painted them (by who
    they are; the flat-lit render exists at 1720 only)."""
    import cv2
    from PIL import Image
    lab = lambda x: cv2.cvtColor(x.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    fr = getattr(a, "frame", None) or Q["frames_wide"][1]
    name, t = "wide_entrance", 12
    row = next(r for r in PD_.tiles()[name] if r["tile"] == t)
    key = f"{name}_t{t:02d}_f{fr}"
    mp = maps_at(name, row, fr)
    p1720 = json.loads((OUT / "source" / f"{name}_t{t:02d}_paint.json").read_text())["people"]
    clean, S_ = mp["clean"].astype(np.float32), mp["skin"]
    Lc = lab(clean)[..., 0]
    painted = clean.copy()
    rows = {}
    for c in [int(c) for c in np.unique(S_) if c]:
        m = S_ == c
        who = mp["MS"]["codes"].get(str(c), {}).get("who", str(c))
        Lm = float(np.median(Lc[m]))
        if m.sum() >= Q["skin_min_px"] and Lm >= Q["skin_min_L"]:
            col, how = np.median(clean[m], 0), f"clean ({fr})"
        elif who in p1720:
            col, how = np.array(p1720[who]["rgb"]), "its 1720 colour"
        else:
            col, how = np.median(clean[m], 0), f"clean ({fr}, dark)"
        painted[m] = col
        rows[who] = {"px": int(m.sum()), "clean_L": round(Lm, 1), "source": how, "rgb": [round(float(v), 1) for v in col]}
    cr = to_run(np.clip(clean + 0.5, 0, 255).astype(np.uint8), "lanczos")
    pr = to_run(np.clip(painted + 0.5, 0, 255).astype(np.uint8), "lanczos")
    bl = cv2.GaussianBlur(pr.astype(np.float32), (0, 0), Q["sigma"])
    Image.fromarray(cr).save(src_path(key, "clean"))
    Image.fromarray(pr).save(src_path(key, "painted"))
    Image.fromarray(np.clip(bl + 0.5, 0, 255).astype(np.uint8)).save(src_path(key, "blur"))
    room = (to_run(mp["ids"], "nearest") == U.ROOM_CODE).astype(np.uint8)
    al = cv2.GaussianBlur(cv2.dilate(room, np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), 4)[..., None]
    hall = cr.astype(np.float32) * al + bl * (1 - al)
    Image.fromarray(np.clip(hall + 0.5, 0, 255).astype(np.uint8)).save(src_path(key, "blur_hall"))
    Image.fromarray(((1 - al[..., 0] * (1 - Q["hall_map"])) * 255 + 0.5).astype(np.uint8)).convert("RGB").save(src_path(key, "hallmap"))
    tt = to_run(mp["depth"].astype(np.float32), "bilinear")
    dist = QD["depth"]["near"] + (1 - tt) * (QD["depth"]["far"] - QD["depth"]["near"])
    inv = 1.0 / np.maximum(dist, 0.3)
    lo, hi = np.percentile(inv, 1), np.percentile(inv, 97)
    v = (np.clip((inv - lo) / max(1e-6, hi - lo), 0, 1) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(np.stack([v] * 3, -1)).save(src_path(key, "depthctrl"))
    (OUT / "source" / f"{key}_paint.json").write_text(json.dumps({"people": rows}, indent=1))
    print(key, {h: sum(1 for r in rows.values() if r["source"] == h) for h in set(r["source"] for r in rows.values())})


def job_probe_gen(a):
    """E1H at 1736 on t12, the same prompt as 1720 (seeds 57, 58); and E1Hr (seed 57): the 1720 E1H s57 output as a
    reference image (ReferenceLatent, as the Follow's references)."""
    fr = getattr(a, "frame", None) or Q["frames_wide"][1]
    name, t = "wide_entrance", 12
    row = next(r for r in PD_.tiles()[name] if r["tile"] == t)
    key = f"{name}_t{t:02d}_f{fr}"
    prompt = D2.prompt_for(name, row)
    st = QD["strength"]
    dep = LK.up(src_path(key, "depthctrl"), f"probe_d3_{key}_depth.png", a.dry_run)
    init = LK.up(src_path(key, "blur_hall"), f"probe_d3_{key}_blur_hall.png", a.dry_run)
    mask = LK.up(src_path(key, "hallmap"), f"probe_d3_{key}_hallmap.png", a.dry_run)
    ref_p = getattr(a, "ref", None) or out_path(f"{name}_t{t:02d}", "E1H", SEEDS[0])
    runs = [("E1H", s_, ()) for s_ in SEEDS] + [(getattr(a, "ref_variant", None) or "E1Hr", SEEDS[0],
                                                 (LK.up(ref_p, f"probe_d3_ref_{ref_p.name}", a.dry_run),))]
    if getattr(a, "ref_only", False):           # part E's chained key: only the run with the previous key as reference
        runs = runs[-1:]
    if getattr(a, "plain_only", False):         # part E's diagnostic: the key at seed 57 with no reference
        runs = runs[:1]
    for v, seed, refs in runs:
        out = out_path(key, v, seed)
        g = D2.graph(prompt, seed, R, init, Q["denoise"], [(dep, st)], refs, prefix=f"m4/probe_d3_{key}_{v}", mask=mask)
        LK.take(getattr(a, "job_name", None) or "probe_d3_identity", g, out, {
            "seed": seed, "prompt": prompt, "variant": v, "spec": key, "camera": name, "frame": fr, "run_px": R,
            "tile_box_2x": row["box"], "init": str(src_path(key, "blur_hall").relative_to(ROOT)), "denoise": Q["denoise"],
            "denoise_map": f"{src_path(key, 'hallmap').relative_to(ROOT)} (the hall's landmarks at {Q['hall_map']})",
            "controls": [["depth", st]], "control_images": [str(src_path(key, "depthctrl").relative_to(ROOT))],
            "controlnet": QD["controlnet"], "refs": [str(ref_p.relative_to(ROOT))] if refs else []}, a.dry_run)


def job_probe_sheet(a):
    """review/m4_probe_d3_identity_t12.jpg: each near person cropped at 2x round their head (each frame's own
    position): Blender 1720 | 1720 s57 | 1736 s57 | 1736 s57 + ref | 1720 s58 | 1736 s58."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    name, t = "wide_entrance", 12
    row = next(r for r in PD_.tiles()[name] if r["tile"] == t)
    f0, f1 = Q["frames_wide"]
    hd = {}
    for fr in (f0, f1):
        mp = maps_at(name, row, fr)
        k = R / mp["size"]
        x0, y0 = mp["origin"]
        hd[fr] = {mp["MS"]["codes"][c]["who"]: ((v[4] - x0) * k, (v[5] - y0) * k, v[6] * k)
                  for c, v in mp["MS"]["frames"][str(fr)].items() if not c.endswith("_arms") and len(v) >= 7}
    k0, k1 = f"{name}_t{t:02d}", f"{name}_t{t:02d}_f{f1}"
    cols = [("Blender 1720", src_path(k0, "clean"), f0), ("1720 s57", out_path(k0, "E1H", 57), f0),
            ("1736 s57", out_path(k1, "E1H", 57), f1), ("1736 s57 + ref", out_path(k1, "E1Hr", 57), f1),
            ("1720 s58", out_path(k0, "E1H", 58), f0), ("1736 s58", out_path(k1, "E1H", 58), f1)]
    ims = [(lab_, Image.open(p).convert("RGB").resize((R, R), Image.LANCZOS) if p.exists() else None, fr) for lab_, p, fr in cols]
    who = ["E01a:lead", "E01a:follow", "E02a:lead", "E02a:follow", "E03a:lead", "E03a:follow", "E04a:lead",
           "E04a:follow", "E06a:lead", "E06a:follow", "class:follow2"]
    TT = 200
    inside = lambda v: 40 <= v[0] <= R - 40 and 40 <= v[1] <= R - 40
    rows_ = [w for w in who if w in hd[f0] and w in hd[f1] and inside(hd[f0][w]) and inside(hd[f1][w])]
    sh = Image.new("RGB", (130 + len(ims) * TT, 20 + len(rows_) * (TT + 2)), (10, 10, 10))
    d = ImageDraw.Draw(sh)
    for c, (lab_, _, _) in enumerate(ims):
        d.text((130 + c * TT + 3, 3), lab_, fill=(255, 225, 120), font=font)
    for j, w in enumerate(rows_):
        y = 20 + j * (TT + 2)
        d.text((3, y + 3), w, fill=(220, 220, 220), font=font)
        for c, (lab_, im, fr) in enumerate(ims):
            if im is None:
                continue
            hx, hy, hr = hd[fr][w]
            h = max(36, 2.2 * hr)
            cr = im.crop((int(hx - h), int(hy - h * 0.7), int(hx + h), int(hy + h * 1.3))).resize((TT, TT), Image.LANCZOS)
            dd = ImageDraw.Draw(cr)
            dd.polygon([(TT // 2 - 6, 0), (TT // 2 + 6, 0), (TT // 2, 8)], fill=(255, 255, 0))      # the person's head below
            sh.paste(cr, (130 + c * TT, y))
    p = ROOT / "review" / "m4_probe_d3_identity_t12.jpg"
    sh.save(p, quality=85)
    print("->", p.relative_to(ROOT), f"{p.stat().st_size / 1e6:.1f} MB", rows_)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job", choices=["source", "gen", "measure", "haze", "sheets", "probe_source", "probe_gen", "probe_sheet"])
    ap.add_argument("--variant", default="E1,E1H")
    ap.add_argument("--only", default="")
    ap.add_argument("--one-seed", action="store_true")
    ap.add_argument("--nolist", action="store_true", help="gen: without the per-person list (a diagnostic)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    {"source": job_source, "gen": job_gen, "measure": job_measure, "haze": job_haze, "sheets": job_sheets,
     "probe_source": job_probe_source, "probe_gen": job_probe_gen, "probe_sheet": job_probe_sheet}[a.job](a)


if __name__ == "__main__":
    main()
