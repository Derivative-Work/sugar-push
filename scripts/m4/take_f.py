"""M4 packed floor, part F (decisions 64): S1.2's packed wide as a camera-real Blender take, the stand-in at the M4
gate. No generation: Blender (blender/m4_crowd_take.py --what take_f) and part C's grain.
Jobs:
- bulbs: the string lights' bulb positions (ballroom.py string_lights(): the cross strands and the rail swags, 2015)
- calib: each bulb's on-screen glow radius against its distance, from part C's balcony_28 render (bright blobs)
- search: cameras round balcony_28 (position, aim, 28-32 mm) scored over every 2nd frame of the take: no near bulb's
  glow on the main couple or on a mixed-role couple; the clock, the arch, the screen and the main couple in frame;
  the main couple's occlusion -> take_f/search.json
- roles: the couples in the chosen view that could carry a woman leading a man and a same-sex couple (mid-frame, not
  behind a bulb, not far, a plausible height for the pattern) -> take_f/roles.json; --apply writes take_f/layout.json
- checks: the main couple's occlusion per frame, each readable mixed-role couple's occlusion and size at 1720, the
  clock in frame, the clearance (take_f/checks.json from the Blender solve) -> take_f/checks_f.json
- grain, encode, sheets
Usage: .venv/bin/python -I scripts/m4/take_f.py <job> [...]
"""
import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "m4"))
import m4_look as LK  # noqa: E402
import m4_camera as MC  # noqa: E402
import crowd_layout as CL  # noqa: E402

CFG = LK.CFG
CR = CFG["crowd"]
TK = CR["take"]
QF = CR["take_f"]
BALL = CL.BALL
TB = ROOT / "renders" / "m4" / "crowd" / "take_b4"
TF = ROOT / "renders" / "m4" / "crowd" / QF["dir"]
W, H = CFG["size"]
MAIN = [f"class:{n}" for n in TK["couple"]]
LIMBS = [(1, 2), (1, 5), (2, 3), (3, 4), (5, 6), (6, 7), (1, 8), (8, 9), (9, 10), (1, 11), (11, 12), (12, 13), (0, 1), (8, 11)]


def bulbs():
    """Every string-light bulb (the ball's centre), as ballroom.py string_lights() builds them in 2015."""
    L = BALL["layout"]
    rz = L["frieze"]["rail_z"] + 0.02

    def cat(a, b, sag, n):
        a, b = np.array(a, float), np.array(b, float)
        out = []
        for k in range(n + 1):
            t = k / n
            p = a + (b - a) * t
            p[2] -= sag * 4 * t * (1 - t)
            out.append(p)
        return out
    strands = [cat((-6.88, y, rz), (6.88, y, rz), 1.05, 30) for y in L["string_cross_y"]]
    M = L["mezzanine"]
    runs = [((-6.88, -12.9), (-6.88, M["W"]["y"][1] - 0.1)), ((6.88, -12.9), (6.88, M["E"]["y"][1] - 0.1)),
            ((-6.9, -12.88), (6.9, -12.88))]
    for a, b_ in runs:
        a, b_ = np.array((*a, rz)), np.array((*b_, rz))
        Ln = np.linalg.norm(b_ - a)
        ns = max(1, round(Ln / 3.2))
        for k in range(ns):
            p0, p1 = a + (b_ - a) * k / ns, a + (b_ - a) * (k + 1) / ns
            strands.append(cat(p0, p1, 0.42, max(6, int(np.linalg.norm(p1 - p0) / 0.45))))
    pts = [p - np.array([0, 0, 0.085]) for s in strands for p in s[1:-1]]
    return np.array(pts)


def cam_of(C):
    return CL.cam_matrix(C), C["lens"]


def project(C, P):
    M, lens = cam_of(C)
    return MC.project(np.asarray(P, float), M, lens, (W, H))


def glow_r(z, C):
    """A bulb's glow radius on screen (px at 1280), from part C's calibration: a + b * (lens / z)."""
    a, b = QF["glow"]["a"], QF["glow"]["b"]
    return a + b * C["lens"] / np.maximum(z, 0.3)


def joints():
    J = np.load(TB / "joints.npz")
    names = [str(x) for x in J["names"]]
    frames = [int(f) for f in J["frames"]]
    return J, names, frames


def silhouette(C, P, scale=0.25):
    """A body's silhouette from its 18 points (capsules), at a quarter size; its mean depth; None if behind."""
    import cv2
    w, h = int(W * scale), int(H * scale)
    px, z = project(C, P[:18])
    if (z[:14] <= 0.3).any():
        return None, None
    px = px * scale
    img = np.zeros((h, w), np.uint8)
    f = C["lens"] / 36 * W * scale
    for a, b in LIMBS:
        r = max(1, int(round(f * 0.11 / ((z[a] + z[b]) / 2))))
        cv2.line(img, tuple(px[a].astype(int)), tuple(px[b].astype(int)), 1, 2 * r)
    cv2.circle(img, tuple(px[0].astype(int)), max(1, int(round(f * 0.12 / z[0]))), 1, -1)
    cv2.fillPoly(img, [np.array([px[2], px[5], px[11], px[8]]).astype(np.int32)], 1)
    return img, float(np.mean(z[[1, 8, 11]]))


def frame_eval(C, J, names, frames, f, targets, B=None):
    """At frame f: for each target couple (a list of body keys), its silhouette's share hidden by nearer bodies, its
    share under a bulb's glow (bulbs nearer than the couple), its height in px, and its share in frame."""
    import cv2
    k = frames.index(f)
    B = bulbs() if B is None else B
    bp, bz = project(C, B)
    sil = {}
    for i, n in enumerate(names):
        s, d = silhouette(C, J[f"kp_{i}"][k])
        if s is not None:
            sil[n] = (s, d)
    out = {}
    for key, members in targets.items():
        mm = np.zeros((int(H * 0.25), int(W * 0.25)), np.uint8)
        ds = []
        for n in members:
            if n in sil:
                mm |= sil[n][0]
                ds.append(sil[n][1])
        if not ds or mm.sum() == 0:
            out[key] = None
            continue
        dmin = min(ds)
        oc = np.zeros_like(mm)
        for n, (s, d) in sil.items():
            if n not in members and d < dmin - 0.3:
                oc |= s
        gl = np.zeros_like(mm)
        for (x, y), z in zip(bp, bz):
            if 0.3 < z < dmin and -100 < x < W + 100 and -100 < y < H + 100:
                cv2.circle(gl, (int(x * 0.25), int(y * 0.25)), max(1, int(glow_r(z, C) * 0.25)), 1, -1)
        P = np.concatenate([project(C, J[f"kp_{names.index(n)}"][k][:14])[0] for n in members])
        inside = float(((P[:, 0] >= 0) & (P[:, 0] < W) & (P[:, 1] >= 0) & (P[:, 1] < H)).mean())
        out[key] = {"occ": round(float((mm & oc).sum() / mm.sum()), 3), "glow": round(float((mm & gl).sum() / mm.sum()), 3),
                    "px": round(float(np.ptp(P[:, 1])), 1), "in_frame": round(inside, 2),
                    "x": round(float(P[:, 0].mean()), 1), "dist": round(dmin, 1)}
    return out


def landmarks_in(C):
    """The clock, the arch's crown and its two columns' tops, and the screen's middle, in frame?"""
    pts = {"clock": (-9.82, 0.0, 7.0), "arch_top": (0.0, 16.0, 7.0), "arch_left": (-5.0, 16.0, 4.5),
           "arch_right": (5.0, 16.0, 4.5), "screen": (0.0, 16.5, 3.5)}
    px, z = project(C, list(pts.values()))
    return {k: bool(z[i] > 0 and 10 <= px[i, 0] < W - 10 and 10 <= px[i, 1] < H - 10) for i, k in enumerate(pts)}


def cam_from(loc, az, pitch, lens, fstop):
    a, b = math.radians(az), math.radians(pitch)
    t = [round(loc[0] + 20 * math.cos(a) * math.cos(b), 3), round(loc[1] + 20 * math.sin(a) * math.cos(b), 3),
         round(loc[2] + 20 * math.sin(b), 3)]
    return {"loc": [round(v, 3) for v in loc], "target": t, "lens": lens, "fstop": fstop, "aim_deg": [round(az, 2), round(pitch, 2)]}


def mixed_couples():
    L = json.loads((TB / "layout.json").read_text())
    return {cid: pat for cid, pat in L["views"]["2015"]["patterns"].items()}


def job_calib(a):
    """Glow radius against distance, from part C's balcony_28 1x render at 1720: each bulb nearer than 8 m, the radius
    of the bright blob round its projected centre (luminance above 0.85 of the blob's peak... simply: the bright
    region connected to the centre, its equivalent radius)."""
    import cv2
    from PIL import Image
    C = CR["probe_c"]["cameras"]["balcony_28"]
    img = np.asarray(Image.open(ROOT / "renders" / "m4" / "crowd" / "probe_c" / "balcony_28" / "final_1x.png").convert("L")).astype(np.float32) / 255
    B = bulbs()
    px, z = project(C, B)
    rows = []
    bright = (img > 0.80).astype(np.uint8)
    n, lab_, st, cen = cv2.connectedComponentsWithStats(bright)
    for (x, y), d in zip(px, z):
        if not (0.3 < d < 12 and 0 <= x < W and 0 <= y < H):
            continue
        l_ = lab_[int(y), int(x)]
        if l_ == 0:
            continue
        r = math.sqrt(st[l_, cv2.CC_STAT_AREA] / math.pi)
        rows.append((float(d), r))
    rows = np.array(rows)
    A = np.stack([np.ones(len(rows)), C["lens"] / rows[:, 0]], 1)
    coef = np.linalg.lstsq(A, rows[:, 1], rcond=None)[0]
    # the visible glow (bloom) reaches beyond the saturated core: the halo where the image is above 0.45
    halo = (img > 0.45).astype(np.uint8)
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(halo)
    rows2 = []
    for (x, y), d in zip(px, z):
        if 0.3 < d < 12 and 0 <= x < W and 0 <= y < H and lab2[int(y), int(x)]:
            rows2.append((float(d), math.sqrt(st2[lab2[int(y), int(x)], cv2.CC_STAT_AREA] / math.pi)))
    rows2 = np.array(rows2)
    coef2 = np.linalg.lstsq(np.stack([np.ones(len(rows2)), C["lens"] / rows2[:, 0]], 1), rows2[:, 1], rcond=None)[0]
    print("core", len(rows), np.round(coef, 2), "halo", len(rows2), np.round(coef2, 2))
    print(np.round(rows2[np.argsort(rows2[:, 0])][:12], 1))
    TF.mkdir(parents=True, exist_ok=True)
    (TF / "glow_calib.json").write_text(json.dumps({"core": list(map(float, coef)), "halo": list(map(float, coef2)),
                                                     "samples": rows2.tolist()}, indent=1))


def job_search(a):
    J, names, frames = joints()
    pats = mixed_couples()
    fr = list(range(QF["frames"][0], QF["frames"][1] + 1, a.step))
    targets = {"main": MAIN}
    for cid in pats:
        targets[cid] = [f"{cid}:lead", f"{cid}:follow"]
    B = bulbs()
    base = CR["probe_c"]["cameras"]["balcony_28"]
    res = []
    for dx in a.dx:
        for dy in a.dy:
            for lens in a.lens:
                for daz in a.daz:
                    for dp in a.dpitch:
                        loc = [base["loc"][0] + dx, base["loc"][1] + dy, base["loc"][2]]
                        C = cam_from(loc, base["aim_deg"][0] + daz, base["aim_deg"][1] + dp, lens, base["fstop"])
                        lm = landmarks_in(C)
                        if not (lm["clock"] and lm["arch_top"] and lm["screen"]):
                            continue
                        worst = {k: {"occ": 0, "glow": 0, "in_frame": 1, "px": 0} for k in targets}
                        for f in fr:
                            ev = frame_eval(C, J, names, frames, f, targets, B)
                            for k, v in ev.items():
                                if v is None:
                                    worst[k]["in_frame"] = 0
                                    continue
                                worst[k]["occ"] = max(worst[k]["occ"], v["occ"])
                                worst[k]["glow"] = max(worst[k]["glow"], v["glow"])
                                worst[k]["in_frame"] = min(worst[k]["in_frame"], v["in_frame"])
                                worst[k]["px"] = max(worst[k]["px"], v["px"])
                        m = worst["main"]
                        ok_main = m["in_frame"] >= 1 and m["glow"] == 0 and m["occ"] <= 0.1
                        clear = {k: v for k, v in worst.items() if k != "main" and v["in_frame"] >= 1 and v["glow"] == 0 and v["occ"] <= 0.25}
                        res.append({"cam": C, "main": m, "clear_mixed": {k: {**v, "pattern": pats[k]} for k, v in clear.items()},
                                    "landmarks": lm, "ok_main": ok_main})
                        print(f"dx {dx} dy {dy} lens {lens} daz {daz} dp {dp}: main occ {m['occ']} glow {m['glow']} in {m['in_frame']}; "
                              f"clear mixed {[(k, pats[k], round(v['px'])) for k, v in clear.items()]}", flush=True)
    TF.mkdir(parents=True, exist_ok=True)
    (TF / "search.json").write_text(json.dumps(res, indent=1))


def job_redress(a):
    """Re-dress the couples named in crowd.take_f.redress ({id: pattern} or {id: {pattern, lead, follow}} to name the
    people, chosen to read clearly from the balcony; named people pass the same rules) on take_b4's floor ->
    take_f/layout.json:
    each dancer's person from the library pool by the pattern's sex, a plausible height on their own rig (fit(),
    crowd.heights; the pattern feasible on the couple's source rigs), at most roles.max_uses of each person, and no
    other copy of that person within crowd.repeat_apart_m on the floor or in the take's view (the camera here);
    dressed as the layout's methods do ("lbs": m4_stage's transfer on a same-sex rig in tolerance, else
    "retarget": the person's own skeleton scaled). Rotated with the couple's slot as before, never mirrored."""
    S = CL.sizes()
    L = json.loads((TB / "layout.json").read_text())
    cs = {c["id"]: c for c in L["couples"]}
    C = QF["camera"]
    uses = {}
    for c in L["couples"]:
        for role in ("lead", "follow"):
            uses.setdefault(c[f"{role}_fig"], []).append(c["id"])
    px_all, z_all = project(C, [(c["cx"], c["cy"], 1.3) for c in L["couples"]])
    pos = {c["id"]: (c["cx"], c["cy"], px_all[i], z_all[i]) for i, c in enumerate(L["couples"])}
    changed = {}
    for cid, spec in QF["redress"].items():
        pat = spec if isinstance(spec, str) else spec["pattern"]
        named = {} if isinstance(spec, str) else {r: spec[r] for r in ("lead", "follow") if r in spec}
        c = cs[cid]
        if not CL.feasible(pat, c["src"], S):
            raise SystemExit(f"{cid}: {pat} isn't feasible on its rigs {c['src']}")
        before = {r: c[f"{r}_fig"] for r in ("lead", "follow")}
        for role, want in zip(("lead", "follow"), pat):
            rig_fig = CL.src_fig(c["src"][0 if role == "lead" else 1])
            sexw = "F" if want == "W" else "M"

            def ok(p, wm, ss):
                if CL.sex(p) != sexw or len([u for u in uses.get(p, []) if u != cid]) >= CR["roles"]["max_uses"][sexw]:
                    return False
                if role == "follow" and p == c["lead_fig"]:
                    return False
                for other in uses.get(p, []):
                    if other == cid:
                        continue
                    ox, oy, opx, oz = pos[other]
                    if math.hypot(ox - c["cx"], oy - c["cy"]) < wm:
                        return False
                    if oz > 0.2 and pos[cid][3] > 0.2 and np.linalg.norm(opx - pos[cid][2]) < ss * W:
                        return False
                return True
            cands, tier = [], None
            pool = [named[role]] if role in named else CL.pool_figs()  # a named person (chosen to read clearly) or the pool
            for t_, (wm, ss) in enumerate(CR["repeat_tiers"]):      # cast()'s spacing tiers, the first that has anyone
                cands = [p for p in pool if ok(p, wm, ss)]
                if cands:
                    tier = t_
                    break
            if not cands:
                raise SystemExit(f"{cid} {role}: {pool} breaks the sex or max_uses rule")
            c[f"{role}_repeat_tier"] = tier
            fig = min(cands, key=lambda p: (CL.fit(p, rig_fig, S)["cost"], len(uses.get(p, []))))
            f_ = CL.fit(fig, rig_fig, S)
            uses.get(c[f"{role}_fig"], []).remove(cid) if cid in uses.get(c[f"{role}_fig"], []) else None
            c[f"{role}_fig"] = int(fig)
            c[f"{role}_rig_fig"] = int(rig_fig)
            c[f"{role}_fit"] = f_
            c[f"{role}_method"] = f_["method"]
            c[f"{role}_scale"] = f_["scale"]
            uses.setdefault(fig, []).append(cid)
        c["pattern"] = pat
        L["views"]["2015"]["patterns"][cid] = pat
        changed[cid] = {"pattern": pat, "before": before, "after": {r: c[f"{r}_fig"] for r in ("lead", "follow")},
                        "methods": {r: c[f"{r}_method"] for r in ("lead", "follow")},
                        "heights_m": {r: c[f"{r}_fit"]["height_m"] for r in ("lead", "follow")},
                        "scales": {r: c[f"{r}_scale"] for r in ("lead", "follow")},
                        "repeat_tiers": {r: c.get(f"{r}_repeat_tier") for r in ("lead", "follow")}}
    L["log"] = L.get("log", []) + [f"part F re-dress: {json.dumps(changed)}"]
    TF.mkdir(parents=True, exist_ok=True)
    (TF / "layout.json").write_text(json.dumps(L, indent=1))
    (TF / "redress.json").write_text(json.dumps(changed, indent=1))
    print(json.dumps(changed, indent=1))


def tjoints():
    J = np.load(TF / "joints.npz")
    return J, [str(x) for x in J["names"]], [int(f) for f in J["frames"]]


def job_checks(a):
    """The checks before review: the main couple's occlusion and bulb glow every frame (from take_f's own skeletons,
    this camera), each mixed-role couple's occlusion, glow and size at 1720 and over the take, the landmarks in frame,
    the clearance and feet from the solve (take_f/checks.json) -> take_f/checks_f.json."""
    J, names, frames = tjoints()
    C = QF["camera"]
    L = json.loads((TF / "layout.json").read_text())
    pats = L["views"]["2015"]["patterns"]
    targets = {"main": MAIN, **{cid: [f"{cid}:lead", f"{cid}:follow"] for cid in pats}}
    B = bulbs()
    per = {}
    for f in range(QF["frames"][0], QF["frames"][1] + 1):
        per[f] = frame_eval(C, J, names, frames, f, targets, B)
    main = [per[f]["main"] for f in per]
    out = {"camera": C, "landmarks": landmarks_in(C),
           "main": {"occ_max": max(m["occ"] for m in main), "occ_mean": round(float(np.mean([m["occ"] for m in main])), 3),
                    "glow_max": max(m["glow"] for m in main), "in_frame_min": min(m["in_frame"] for m in main),
                    "px_at_1720": per[1720]["main"]["px"]},
           "mixed": {}}
    for cid, pat in pats.items():
        vs = [per[f][cid] for f in per if per[f][cid] is not None]
        if not vs:
            out["mixed"][cid] = {"pattern": pat, "in_view": False}
            continue
        v0 = per[1720][cid]
        out["mixed"][cid] = {"pattern": pat, "in_view": True, "at_1720": v0,
                             "occ_max": max(v["occ"] for v in vs), "occ_mean": round(float(np.mean([v["occ"] for v in vs])), 3),
                             "glow_max": max(v["glow"] for v in vs), "in_frame_min": min(v["in_frame"] for v in vs),
                             "frames_in_view": len(vs)}
    ch = json.loads((TF / "checks.json").read_text())
    out["clearance"] = ch["clearance"]
    out["feet"] = {k: ch["feet"][k] for k in ("stances", "flagged", "max_added_cm", "max_off_floor_cm")}
    out["per_frame_main"] = {str(f): per[f]["main"] for f in per}
    (TF / "checks_f.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k not in ("per_frame_main",)}, indent=1)[:4000])


def job_grain(a):
    """Part C's grain (crowd.probe_c.grain: luminance-weighted, mostly monochrome, clumped) on every frame, seed
    m4_take_f -> take_f/graded/<frame>.png."""
    import cv2
    from PIL import Image
    G_ = CR["probe_c"]["grain"]
    seed = json.loads((ROOT / "config" / "seeds.json").read_text())["m4_take_f"][0]
    rng = np.random.default_rng(seed)
    od = TF / "graded"
    od.mkdir(exist_ok=True)
    for f in range(QF["frames"][0], QF["frames"][1] + 1):
        im = np.asarray(Image.open(TF / "final_f" / f"{f:04d}.png").convert("RGB")).astype(np.float32) / 255
        n = cv2.GaussianBlur(rng.normal(0, 1, im.shape[:2]).astype(np.float32), (0, 0), G_["clump_px"])
        n /= n.std() + 1e-6
        c = cv2.GaussianBlur(rng.normal(0, 1, im.shape).astype(np.float32), (0, 0), G_["clump_px"])
        c /= c.std() + 1e-6
        amp = G_["sigma"] * (1 + G_["shadow_boost"] * (1 - im.mean(-1, keepdims=True)))
        out = im + amp * (n[..., None] * (1 - G_["chroma"]) + c * G_["chroma"])
        Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)).save(od / f"{f:04d}.png")
    print("grain ->", od.relative_to(ROOT))


def job_encode(a):
    """The take (the graded frames) as an mp4 at the timeline's rate, the same timing as the other takes (121 frames at
    crowd fps), a half-speed copy, and a side-by-side against b_s50p's wide_entrance take (for the record)."""
    fps = CFG["fps"]
    f0 = QF["frames"][0]
    o = TF / "take_f.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-start_number", str(f0), "-i",
                    str(TF / "graded" / "%04d.png"), "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", str(o)], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(o), "-vf", "setpts=2*PTS", "-c:v", "libx264", "-crf", "14",
                    "-pix_fmt", "yuv420p", str(TF / "take_f_half_speed.mp4")], check=True)
    b = TB / "b_s50p.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(o), "-i", str(b), "-filter_complex",
                    "[0:v][1:v]hstack=inputs=2[v]", "-map", "[v]", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
                    str(TF / "take_f_vs_b_s50p.mp4")], check=True)
    print("->", [p.relative_to(ROOT) for p in (o, TF / "take_f_half_speed.mp4", TF / "take_f_vs_b_s50p.mp4")])


def job_sheets(a):
    """A contact sheet of every 12th frame; the mixed-role couples marked at 1720 (boxes from the skeletons, the
    pattern named); copies under 2 MB to review/m4_take_f_*.jpg."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    fr = list(range(QF["frames"][0], QF["frames"][1] + 1, 12))
    S = (640, 352)
    cols = 3
    sh = Image.new("RGB", (cols * S[0], ((len(fr) + cols - 1) // cols) * (S[1] + 22)), (12, 12, 12))
    d = ImageDraw.Draw(sh)
    for i, f in enumerate(fr):
        x, y = (i % cols) * S[0], (i // cols) * (S[1] + 22)
        sh.paste(Image.open(TF / "graded" / f"{f:04d}.png").convert("RGB").resize(S, Image.LANCZOS), (x, y + 22))
        d.text((x + 4, y + 2), str(f), fill=(255, 225, 120), font=font)

    def save(im, nm):
        p = TF / "sheets" / nm
        p.parent.mkdir(exist_ok=True)
        im.save(p, quality=86)
        if p.stat().st_size < 2_000_000:
            shutil.copy(p, ROOT / "review" / nm)
            print("->", (ROOT / "review" / nm).relative_to(ROOT))
        else:
            print("->", p.relative_to(ROOT), "(over 2 MB: kept out of review/)")
    save(sh, "m4_take_f_contact.jpg")
    J, names, frames = tjoints()
    C = QF["camera"]
    L = json.loads((TF / "layout.json").read_text())
    pats = L["views"]["2015"]["patterns"]
    CK = json.loads((TF / "checks_f.json").read_text())
    im = Image.open(TF / "graded" / "1720.png").convert("RGB").resize((2 * W, 2 * H), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    k = frames.index(1720)
    cps = {c["id"]: c for c in L["couples"]}
    readable = QF.get("readable", [])
    for cid, pat in list(pats.items()) + [("main", "main couple")]:
        mem = MAIN if cid == "main" else [f"{cid}:lead", f"{cid}:follow"]
        P = np.concatenate([project(C, J[f"kp_{names.index(n)}"][k][:14])[0] for n in mem]) * 2
        if not ((P[:, 0] > 0) & (P[:, 0] < 2 * W) & (P[:, 1] > 0) & (P[:, 1] < 2 * H)).any():
            continue
        x0, y0 = P.min(0) - 12
        x1, y1 = P.max(0) + 12
        col = (255, 225, 0) if cid == "main" else (0, 255, 200) if cid in readable else (255, 120, 255)
        d.rectangle((x0, y0, x1, y1), outline=col, width=3 if cid in readable or cid == "main" else 1)
        info = CK["mixed"].get(cid, {}).get("at_1720") if cid != "main" else CK["per_frame_main"]["1720"]
        lab_ = ("main couple" if cid == "main" else f"{cid} {pat}") + (" (re-dressed)" if cid in QF["redress"] else "") + \
            (" (counted)" if cid in readable else "") + (f": {info['px']:.0f} px, occ {info['occ']}" if info else "")
        d.text((x0, max(0, y0 - 20)), lab_, fill=col, font=font)
        if cid in readable:                                 # each dancer's head: role and sex
            for r in ("lead", "follow"):
                hx, hy = project(C, J[f"kp_{names.index(f'{cid}:{r}')}"][k][:1])[0][0] * 2
                d.ellipse((hx - 5, hy - 5, hx + 5, hy + 5), outline=col, width=2)
                d.text((hx + 8, hy - 8), f"{r} {CL.sex(cps[cid][f'{r}_fig'])}", fill=col, font=font)
    save(im.resize((W + W // 2, H + H // 2), Image.LANCZOS), "m4_take_f_roles_1720.jpg")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job", choices=["calib", "search", "redress", "checks", "grain", "encode", "sheets"])
    ap.add_argument("--step", type=int, default=4)
    ap.add_argument("--dx", type=float, nargs="+", default=[0.0])
    ap.add_argument("--dy", type=float, nargs="+", default=[0.0])
    ap.add_argument("--lens", type=float, nargs="+", default=[28.0])
    ap.add_argument("--daz", type=float, nargs="+", default=[0.0])
    ap.add_argument("--dpitch", type=float, nargs="+", default=[0.0])
    a = ap.parse_args()
    {"calib": job_calib, "search": job_search, "redress": job_redress, "checks": job_checks, "grain": job_grain,
     "encode": job_encode, "sheets": job_sheets}[a.job](a)


if __name__ == "__main__":
    main()
