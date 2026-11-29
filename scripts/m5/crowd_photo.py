"""M5 photographic crowd, research part 1 (decisions 63 option 1, 68 stage 5): keys, key chains and takes on the test
bed (blender/m5_crowd.py: part F's packed M4 floor, the class in M5's working cast, the one-tile camera of
config/m5_crowd.json), all at the take's own 1280 x 704, one tile.

Jobs:
- source --frame F: part D3's colour source for the whole frame (the clean render, each person's visible skin painted
  flat with their own tone, a Gaussian of `sigma`; the hall's landmarks sharp in the init and held at hall_map; the depth
  control), renders/m5/crowd/source/<F>_{painted,blur,blur_hall,hallmap,depthctrl}.png
- screen: thread 2, the first key's seed screen: part D3's E1H (the init at denoise 0.92, the depth control at 0.75)
  over the seeds m5_crowd_screen, each scored with the standing checks against Blender (the skin check's per-face test,
  each person's clothes colour, the hall, the light); the best kept -> screen.json, review sheet
- warp: Blender's exact correspondence (people_ids + rest: each pixel is a known point on a known person) carries a key
  to another frame, relit by Blender's own change of light there; holes where the surface wasn't seen
- chain --variant V: thread 1, the next keys from the first: R0 (part E: the previous key as a reference image), WR (the
  warped previous key as the reference), WI<p> (the warped previous key as the init, held at p/100 on the people
  and lower on the hall, the holes drawn fresh), WIR<p> (both), PR (each person's crop from the first key on one
  reference sheet)
- ltx: LTX-2.3 in two stages (route (b)'s canvas, 1280 x 768 with 32 rows reflected), the keys at their frames, the
  bed's depth as the IC-LoRA guide at the 2015 setting
- measure: identity (below), the skin check (crowd_take.skincheck against the clean renders), the light
- post: the haze and the defocus put back from Blender's depth (a fit of the camera-real frame against the clean one
  per depth bin, as part D3's balcony), then part C's grain (seed m5_crowd_grain); encode at 30 fps and half speed
- sheets: keys, identity strips, the contact sheet

Identity, plainly: a person is the same person at frame t when their visible surface, compared point for point with
the same surface points at the first frame (Blender's correspondence), relit by Blender's own change of light, and
low-passed (sigma 2 px, so a pixel or two of drift doesn't count), differs by a median CIE76 dE under `id_dE`; the
by-eye strips decide.
Usage: .venv/bin/python -I scripts/m5/crowd_photo.py <job> [...]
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
import m4_look as LK  # noqa: E402
import probe_c_util as U  # noqa: E402

CFG = LK.CFG
CR = CFG["crowd"]
QD = CR["probe_d"]
SK = CR["take"]["skincheck"]
C5 = json.loads((ROOT / "config" / "m5_crowd.json").read_text())
BED = ROOT / C5["bed"]
OUT = ROOT / "renders" / "m5" / "crowd"
GEN = ROOT / "assets" / "gen" / "m5" / "crowd"
SRC = OUT / "source"
SEEDS = json.loads((ROOT / "config" / "seeds.json").read_text())
W, H = CFG["size"]
P5 = C5.get("photo", {})
# the prompt log and the takes' record are M5's own
LK.PROMPT_LOG = ROOT / "log" / "prompts" / "m5_crowd.md"
LK.OUT = OUT
MAIN = ["class:follow3", "class:lead2"]


def lab(x):
    import cv2
    return cv2.cvtColor(np.asarray(x).astype(np.float32) / 255, cv2.COLOR_RGB2LAB)


def img(p):
    from PIL import Image
    return np.asarray(Image.open(p).convert("RGB"))


def save(a, p):
    from PIL import Image
    p.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(np.asarray(a, np.float32) + 0.5, 0, 255).astype(np.uint8)).save(p)
    return p


# ---------------------------------------------------------------- the bed's maps

_META = {}


def meta(kind):
    if kind not in _META:
        _META[kind] = json.loads((BED / {"skin": "skin/skin.json", "ids": "people_ids/ids.json",
                                         "rest": "rest/rest.json"}[kind]).read_text())
    return _META[kind]


def ids_at(f, kind="ids"):
    """The person code per pixel at frame f (0 nobody; U.ROOM_CODE the hall's landmarks in the people render)."""
    sub = "people_ids" if kind == "ids" else "skin"
    return U.decode(BED / sub / f"{f:04d}.png", meta(kind))


def who_of(kind="ids"):
    return {int(c): v["who"] for c, v in meta(kind)["codes"].items()}


CAST = json.loads((ROOT / "config" / "m5_cast.json").read_text())


def dark_of():
    """Dark-skinned by the library's skin texture; the class by M5's working cast (the ID render's description reads the
    texture of the dancer's own hidden body, not the cast's, and M5's new people's MPFB skins aren't named
    darkskinned)."""
    out = {}
    for c, v in meta("skin")["codes"].items():
        w = v["who"]
        if w.startswith("class:") and w[6:] in CAST["dancers"]:
            out[int(c)] = CAST["dancers"][w[6:]].get("skin") == "dark"
        else:
            out[int(c)] = "darkskinned" in v.get("desc", {}).get("skin_tex", "")
    return out


def depth_m(f):
    """The bed's mist depth at f in metres (near white, crowd.probe_d.depth)."""
    from PIL import Image
    d = np.asarray(Image.open(BED / "depth" / f"{f:04d}.png")).astype(np.float32)
    d = d / (65535.0 if d.max() > 255 else 255.0)
    return QD["depth"]["near"] + (1 - d) * (QD["depth"]["far"] - QD["depth"]["near"])


def rest_at(f):
    """Each pixel's rest-shape position on its person, in metres in their rig's space (nan where nobody)."""
    import cv2
    r = cv2.imread(str(BED / "rest" / f"{f:04d}.png"), cv2.IMREAD_UNCHANGED)[..., ::-1].astype(np.float32) / 65535.0
    ids = ids_at(f)
    out = np.full(r.shape, np.nan, np.float32)
    for rn, m in meta("rest")["people"].items():
        sel = ids == m["code"]
        if not sel.any():
            continue
        mn, mx = np.array(m["min"], np.float32), np.array(m["max"], np.float32)
        out[sel] = (mn + r[sel] * (mx - mn)) * m["rig_scale"]
    out[r.sum(-1) == 0] = np.nan
    return out, ids


# ---------------------------------------------------------------- the colour source (part D3's, whole frame)

def src(f, stage):
    return SRC / f"{f:04d}_{stage}.png"


def job_source(a):
    import cv2
    Q3 = CR["probe_d3"]
    for f in [int(v) for v in a.frames.split(",")]:
        clean = img(BED / "clean" / f"{f:04d}.png").astype(np.float32)
        alb = img(BED / "albedo" / f"{f:04d}.png").astype(np.float32)
        S_ = ids_at(f, "skin")
        Ids = ids_at(f)
        Lc = lab(clean)[..., 0]
        codes = [int(c) for c in np.unique(S_) if c]
        lit_ = np.zeros(S_.shape, bool)
        for c in codes:
            m = S_ == c
            if m.sum() >= Q3["skin_min_px"] and np.median(Lc[m]) >= Q3["skin_min_L"]:
                lit_ |= m
        grade = (np.median(clean[lit_], 0) / np.maximum(1, np.median(alb[lit_], 0))) if lit_.sum() > 50 else np.array([0.6, 0.45, 0.22])
        painted = clean.copy()
        rows = {}
        W_ = who_of("skin")
        for c in codes:
            m = S_ == c
            Lm = float(np.median(Lc[m]))
            if m.sum() >= Q3["skin_min_px"] and Lm >= Q3["skin_min_L"]:
                col, how = np.median(clean[m], 0), "clean"
            else:
                col, how = np.median(alb[m], 0) * grade, "flat-lit x grade"
            painted[m] = col
            rows[W_.get(c, str(c))] = {"px": int(m.sum()), "clean_L": round(Lm, 1), "source": how,
                                       "rgb": [round(float(v), 1) for v in col]}
        bl = cv2.GaussianBlur(painted, (0, 0), P5["sigma"])
        save(painted, src(f, "painted"))
        save(bl, src(f, "blur"))
        room = (Ids == U.ROOM_CODE).astype(np.uint8)
        al = cv2.GaussianBlur(cv2.dilate(room, np.ones((7, 7), np.uint8)).astype(np.float32), (0, 0), 3)[..., None]
        save(clean * al + bl * (1 - al), src(f, "blur_hall"))
        save(np.repeat(((1 - al * (1 - Q3["hall_map"])) * 255), 3, -1), src(f, "hallmap"))
        dist = depth_m(f)
        inv = 1.0 / np.maximum(dist, 0.3)
        lo, hi = np.percentile(inv, 1), np.percentile(inv, 99.9)   # (97 as part D clips every near dancer to white in a whole frame)
        v = np.clip((inv - lo) / max(1e-6, hi - lo), 0, 1) * 255
        save(np.stack([v] * 3, -1), src(f, "depthctrl"))
        (SRC / f"{f:04d}_paint.json").write_text(json.dumps({"grade": [round(float(g), 3) for g in grade],
                                                             "people": rows, "landmark_px": int(room.sum())}, indent=0))
        n_cl = sum(1 for r in rows.values() if r["source"] == "clean")
        print(f"source {f}: {len(rows)} people painted ({n_cl} from the clean render), grade {np.round(grade, 2)}, "
              f"landmarks {int(room.sum())} px")


# ---------------------------------------------------------------- FLUX.2 graph (part D2's, any size)

def key_graph(prompt, seed, init, denoise, controls, refs=(), prefix="m5/crowd", mask=None):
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
    for im, strength in controls:
        cond = g.add("Flux2FunControlNetApply", conditioning=o(cond), controlnet=o(cn), vae=o(vae), strength=strength,
                     control_image=o(g.add("LoadImage", image=im)))
    sig = g.add("Flux2Scheduler", steps=M["steps"], width=W, height=H)
    model = o(unet)
    lat = o(g.add("VAEEncode", pixels=o(g.add("LoadImage", image=init)), vae=o(vae)))
    if mask:
        mk = g.add("ImageToMask", image=o(g.add("LoadImage", image=mask)), channel="red")
        lat = o(g.add("SetLatentNoiseMask", samples=lat, mask=o(mk)))
        model = o(g.add("DifferentialDiffusion", model=model))
    sigmas = o(g.add("SplitSigmasDenoise", sigmas=o(sig), denoise=denoise), 1)
    guider = g.add("BasicGuider", model=model, conditioning=o(cond))
    s = g.add("SamplerCustomAdvanced", noise=o(g.add("RandomNoise", noise_seed=seed)), guider=o(guider),
              sampler=o(g.add("KSamplerSelect", sampler_name=M["sampler"])), sigmas=sigmas, latent_image=lat)
    g.add("SaveImage", images=o(g.add("VAEDecode", samples=o(s), vae=o(vae))), filename_prefix=prefix)
    return g.g


def prompt(people=None):
    return LK.fill(P5["prompt"].replace("{people}", people or P5["people"]), "2015", "lead2")


def key_path(f, variant, seed):
    return GEN / "keys" / f"{f:04d}_{variant}_s{seed}.png"


def gen_key(f, variant, seed, init_p, mask_p, refs=(), denoise=None, dry=False, extra=None, people=None):
    dep = LK.up(src(f, "depthctrl"), f"m5c_{f}_depth.png", dry)
    init = LK.up(init_p, f"m5c_{init_p.name}", dry)
    mask = LK.up(mask_p, f"m5c_{mask_p.name}", dry) if mask_p else None
    up_refs = [LK.up(r, f"m5c_ref_{r.name}", dry) for r in refs]
    den = P5["denoise"] if denoise is None else denoise
    out = key_path(f, variant, seed)
    pr = prompt(people)
    g = key_graph(pr, seed, init, den, [(dep, QD["strength"])], up_refs, prefix=f"m5/crowd_{f}_{variant}", mask=mask)
    row = {"seed": seed, "prompt": pr, "variant": variant, "frame": f, "size": [W, H], "camera": C5["camera"]["name"],
           "init": str(init_p.relative_to(ROOT)), "denoise": den,
           "denoise_map": str(mask_p.relative_to(ROOT)) if mask_p else "none",
           "controls": [["depth", QD["strength"]]], "control_images": [str(src(f, "depthctrl").relative_to(ROOT))],
           "controlnet": QD["controlnet"], "refs": [str(r.relative_to(ROOT)) for r in refs], "model": CFG["models"]["flux"]}
    row.update(extra or {})
    return LK.take("m5_crowd_key", g, out, row, dry)


# ---------------------------------------------------------------- the standing checks on a still (against Blender)

def still_checks(f, key_img):
    """The skin check's per-face test (decisions 50's bars, the frame's own shift taken off), each person's clothes
    colour (their whole-person pixels less their skin, eroded, median L*a*b*; dE76 less the frame's median shift), the
    hall's landmarks (median dE), and the light (median L*, b*), the key against the bed's clean render at f."""
    import cv2
    ref = img(BED / "clean" / f"{f:04d}.png")
    Lr, Lg = lab(ref), lab(key_img)
    S_ = ids_at(f, "skin")
    Ids = ids_at(f)
    sm = meta("skin")["frames"].get(str(f), {})
    Y = lambda L: ((L + 16) / 116) ** 3 if L > 8 else L / 903.3
    who, dark = who_of("skin"), dark_of()
    faces = []
    yy, xx = np.mgrid[0:H, 0:W]
    for c, v in sm.items():
        if c.endswith("_arms") or len(v) < 7 or v[3] - v[1] < SK["min_px"]:
            continue
        code = int(c)
        hx, hy, hr = v[4:7]
        reg = cv2.erode(((S_ == code) & ((xx - hx) ** 2 + (yy - hy) ** 2 <= hr ** 2)).astype(np.uint8),
                        np.ones((3, 3), np.uint8)) > 0
        if reg.sum() < SK["min_face_px"]:
            continue
        lb, lt = float(np.median(Lr[reg][:, 0])), float(np.median(Lg[reg][:, 0]))
        faces.append({"who": who.get(code, c), "dark": dark.get(code, False), "n": int(reg.sum()), "L_b": round(lb, 1),
                      "L_t": round(lt, 1), "stops": float(np.log2((Y(lt) + SK["eps"]) / (Y(lb) + SK["eps"]))),
                      "px": round(v[3] - v[1])})
    if faces:
        o_s = float(np.median([r["stops"] for r in faces]))
        o_l = float(np.median([r["L_t"] - r["L_b"] for r in faces]))
        for r in faces:
            r["rel"] = round(r["stops"] - o_s, 2)
            r["dL_rel"] = round(r["L_t"] - r["L_b"] - o_l, 1)
            r["flag"] = abs(r["rel"]) >= SK["median_stops"] and abs(r["dL_rel"]) >= SK["dL"]
            r["stops"] = round(r["stops"], 2)
    clothes = []
    wi = who_of()
    for code in np.unique(Ids):
        if code in (0, U.ROOM_CODE):
            continue
        m = cv2.erode(((Ids == code) & (S_ != code)).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        if m.sum() < 300:
            continue
        clothes.append({"who": wi.get(int(code), str(code)), "n": int(m.sum()),
                        "lab_b": np.median(Lr[m], 0).round(1).tolist(), "lab_t": np.median(Lg[m], 0).round(1).tolist()})
    if clothes:
        off = np.median([np.subtract(r["lab_t"], r["lab_b"]) for r in clothes], 0)
        for r in clothes:
            r["dE"] = round(float(np.linalg.norm(np.subtract(r["lab_t"], r["lab_b"]) - off)), 1)
    room = cv2.erode((Ids == U.ROOM_CODE).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    hall = float(np.median(np.linalg.norm(Lr[room] - Lg[room], axis=1))) if room.any() else None
    return {"faces": faces, "flagged": [r["who"] for r in faces if r.get("flag")],
            "dark_flagged": [r["who"] for r in faces if r.get("flag") and r["dark"]],
            "dark_faces": sum(r["dark"] for r in faces), "clothes": clothes,
            "recoloured": [r["who"] for r in clothes if r["dE"] >= P5["clothes_dE"]],
            "clothes_dE_median": round(float(np.median([r["dE"] for r in clothes])), 1) if clothes else None,
            "hall_dE": round(hall, 1) if hall is not None else None,
            "L": [round(float(np.median(Lg[..., 0])), 1), round(float(np.median(Lr[..., 0])), 1)],
            "b": [round(float(np.median(Lg[..., 2])), 1), round(float(np.median(Lr[..., 2])), 1)]}


def score(m):
    """Lower is better: a dark-skinned face flagged counts three, any other face one, a person recoloured a fifth."""
    return 3 * len(m["dark_flagged"]) + (len(m["flagged"]) - len(m["dark_flagged"])) + 0.2 * len(m["recoloured"]) + \
        0.05 * (m["clothes_dE_median"] or 0)


def job_screen(a):
    f = P5["first"]
    seeds = SEEDS["m5_crowd_screen"][:a.n] if a.n else SEEDS["m5_crowd_screen"]
    res = {}
    for s in seeds:
        p = gen_key(f, "E1H", s, src(f, "blur_hall"), src(f, "hallmap"), dry=a.dry_run, extra={"job": "seed screen"})
        if a.dry_run or p is None:
            continue
        m = still_checks(f, img(p))
        m["score"] = round(score(m), 2)
        res[str(s)] = m
        print(f"screen s{s}: score {m['score']}; skin flags {len(m['flagged'])}/{len(m['faces'])} (dark "
              f"{len(m['dark_flagged'])}/{m['dark_faces']}) {m['flagged']}; clothes dE median {m['clothes_dE_median']}, "
              f"recoloured {len(m['recoloured'])}/{len(m['clothes'])}; hall dE {m['hall_dE']}; L* {m['L']}", flush=True)
    if res:
        best = min(res, key=lambda k: res[k]["score"])
        (OUT / "screen.json").write_text(json.dumps({"frame": f, "best": int(best), "runs": res}, indent=1))
        print("best seed", best)


# ---------------------------------------------------------------- the warp (Blender's exact correspondence)

def correspond(fa, fb, tau=None):
    """For every pixel of frame fb: the pixel of frame fa showing the same surface point (people: the same person's
    nearest rest-shape point within tau metres; the hall: the same pixel where nobody covers it at either frame), or -1.
    Returns (src_y, src_x, kind) with kind 1 person, 2 hall, 0 hole."""
    from scipy.spatial import cKDTree
    import cv2
    tau = tau or P5["warp_tau_m"]
    ra, ia = rest_at(fa)
    rb, ib = rest_at(fb)
    sy = np.full((H, W), -1, np.int32)
    sx = np.full((H, W), -1, np.int32)
    kind = np.zeros((H, W), np.uint8)
    for code in np.unique(ib):
        if code in (0, U.ROOM_CODE):
            continue
        mb = (ib == code) & np.isfinite(rb[..., 0])
        ma = cv2.erode((ia == code).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        ma &= np.isfinite(ra[..., 0])
        if ma.sum() < 4 or not mb.any():
            continue
        ya, xa = np.nonzero(ma)
        yb, xb = np.nonzero(mb)
        d, i = cKDTree(ra[ya, xa]).query(rb[yb, xb], distance_upper_bound=tau)
        ok = np.isfinite(d)
        sy[yb[ok], xb[ok]] = ya[i[ok]]
        sx[yb[ok], xb[ok]] = xa[i[ok]]
        kind[yb[ok], xb[ok]] = 1
    bg = np.isin(ib, (0, U.ROOM_CODE)) & np.isin(ia, (0, U.ROOM_CODE))
    yy, xx = np.mgrid[0:H, 0:W]
    sy[bg], sx[bg], kind[bg] = yy[bg], xx[bg], 2
    return sy, sx, kind


def relight(fa, fb, sy, sx, kind, luma=False):
    """Blender's own change of light at each surface point between fa and fb: the clean renders' ratio in linear
    light, low-passed (sigma 2 px), clipped to [0.5, 2]. luma (the WK chain): one ratio for all three channels from the
    luminance, low-passed at sigma 4 and clipped to [0.7, 1.4] (per channel, the WJ chain's colours drifted from key to
    key)."""
    import cv2
    lin = lambda x: (x.astype(np.float32) / 255) ** 2.2
    A = lin(img(BED / "clean" / f"{fa:04d}.png"))
    B = lin(img(BED / "clean" / f"{fb:04d}.png"))
    r = np.ones((H, W, 3), np.float32)
    ok = kind == 1
    if luma:
        yA = cv2.GaussianBlur(A @ np.array([0.2126, 0.7152, 0.0722], np.float32), (0, 0), 4)
        yB = cv2.GaussianBlur(B @ np.array([0.2126, 0.7152, 0.0722], np.float32), (0, 0), 4)
        q = np.clip((yB[ok] + 0.004) / (yA[sy[ok], sx[ok]] + 0.004), 0.7, 1.4)
        r[ok] = q[:, None]
        return r
    A = cv2.GaussianBlur(A, (0, 0), 2)
    B = cv2.GaussianBlur(B, (0, 0), 2)
    r[ok] = (B[ok] + 0.004) / (A[sy[ok], sx[ok]] + 0.004)
    return np.clip(r, 0.5, 2.0)


def warp(key, fa, fb, relit=True):
    """key (frame fa) carried to frame fb: (image, have) with have the pixels it covers."""
    sy, sx, kind = correspond(fa, fb)
    out = np.zeros((H, W, 3), np.float32)
    have = kind > 0
    k = key.astype(np.float32)
    out[have] = k[sy[have], sx[have]]
    if relit:
        r = relight(fa, fb, sy, sx, kind)
        lin = (out / 255) ** 2.2 * r
        out = np.where(have[..., None], np.clip(lin, 0, 1) ** (1 / 2.2) * 255, out)
    return out, have, kind


# ---------------------------------------------------------------- the warp, second form (WJ<p>)

def correspond2(fa, fb, erode_a=2, bg_margin=6):
    """As correspond, for a generated key whose people don't sit exactly in Blender's silhouettes (FLUX draws hair,
    clothes and outlines a few pixels off): a person's pixel at fb takes the nearest of that person's surface points seen
    well inside their silhouette at fa (eroded erode_a px), with no distance limit, and records the distance (over
    warp_tau_m: a surface not seen at fa, its colour only borrowed from the nearest one); the hall is carried only
    where nobody stands within bg_margin px at either frame. Returns (src_y, src_x, kind, dist): kind 1 a person
    matched, 3 a person borrowed, 2 the hall, 0 a hole."""
    from scipy.spatial import cKDTree
    import cv2
    ra, ia = rest_at(fa)
    rb, ib = rest_at(fb)
    sy = np.full((H, W), -1, np.int32)
    sx = np.full((H, W), -1, np.int32)
    kind = np.zeros((H, W), np.uint8)
    dist = np.full((H, W), np.inf, np.float32)
    k = np.ones((2 * erode_a + 1,) * 2, np.uint8)
    for code in np.unique(ib):
        if code in (0, U.ROOM_CODE):
            continue
        mb = (ib == code) & np.isfinite(rb[..., 0])
        ma = (cv2.erode((ia == code).astype(np.uint8), k) > 0) & np.isfinite(ra[..., 0])
        if ma.sum() < 4 or not mb.any():
            continue
        ya, xa = np.nonzero(ma)
        yb, xb = np.nonzero(mb)
        d, i = cKDTree(ra[ya, xa]).query(rb[yb, xb])
        sy[yb, xb], sx[yb, xb], dist[yb, xb] = ya[i], xa[i], d
        kind[yb, xb] = np.where(d < P5["warp_tau_m"], 1, 3)
    pa = ~np.isin(ia, (0, U.ROOM_CODE))
    pb = ~np.isin(ib, (0, U.ROOM_CODE))
    near = cv2.dilate((pa | pb).astype(np.uint8), np.ones((2 * bg_margin + 1,) * 2, np.uint8)) > 0
    bg = ~pb & ~near
    yy, xx = np.mgrid[0:H, 0:W]
    sy[bg], sx[bg], kind[bg] = yy[bg], xx[bg], 2
    return sy, sx, kind, dist


def build_warped2(variant, seed, f, prev):
    """WJ: the previous keys (newest first) carried by correspond2; a matched point from the newest key that saw it,
    a borrowed colour only where no key saw the point; the rest from the colour source."""
    out = np.zeros((H, W, 3), np.float32)
    best = np.full((H, W), 9, np.uint8)        # 1 matched, 3 borrowed, 2 hall, 9 none
    luma = variant.startswith(("WK", "WL"))
    for fp, kp in prev:
        sy, sx, kd, _ = correspond2(fp, f)
        r = relight(fp, f, sy, sx, np.where(kd == 3, 1, kd), luma)
        k = img(kp).astype(np.float32)
        v = np.zeros((H, W, 3), np.float32)
        hv = kd > 0
        v[hv] = k[sy[hv], sx[hv]]
        v = np.where(hv[..., None], np.clip((v / 255) ** 2.2 * r, 0, 1) ** (1 / 2.2) * 255, v)
        take = (kd == 1) & (best != 1) | ((kd == 2) & (best == 9)) | ((kd == 3) & (best == 9))
        out[take] = v[take]
        best[take] = kd[take]
    if P5.get("warp_fill", "source") == "inpaint":
        # the hall uncovered where someone stood: the key's own hall round it, inpainted (the Blender source's darker
        # hall stayed as a halo behind people at 0.92 in the first WJ keys)
        import cv2
        hole = (best == 9).astype(np.uint8)
        out = cv2.inpaint(np.clip(out + 0.5, 0, 255).astype(np.uint8), hole, 7, cv2.INPAINT_TELEA).astype(np.float32)
    else:
        fill = img(src(f, "blur_hall")).astype(np.float32)
        out[best == 9] = fill[best == 9]
    d = GEN / "chain" / variant
    save(out, d / f"{f:04d}_s{seed}_warped.png")
    vis = np.zeros((H, W, 3), np.float32)
    vis[best == 1] = (0, 255, 0)
    vis[best == 3] = (255, 160, 0)
    vis[best == 2] = (60, 60, 160)
    save(vis, d / f"{f:04d}_s{seed}_have.png")
    return out, best


def warp_map2(best, f, wp, wb, wborrow=1.0):
    """People matched at wp, the hall at wb (landmarks no higher than hall_map), borrowed colours and holes at 1, and
    each person's outline (2 px either side) free, so no cut-out edge is copied; feathered 2 px."""
    import cv2
    m = np.ones((H, W), np.float32)
    m[best == 1] = wp
    m[best == 2] = wb
    m[best == 3] = wborrow
    Ids = ids_at(f)
    m[(Ids == U.ROOM_CODE) & (best == 2)] = min(wb, CR["probe_d3"]["hall_map"])
    pb = (~np.isin(Ids, (0, U.ROOM_CODE))).astype(np.uint8)
    edge = (cv2.dilate(pb, np.ones((5, 5), np.uint8)) - cv2.erode(pb, np.ones((5, 5), np.uint8))) > 0
    m[edge] = 1.0
    return cv2.GaussianBlur(m, (0, 0), 2)


def chain_path(variant, seed, f):
    return GEN / "chain" / variant / f"{f:04d}_s{seed}.png"


def build_warped(variant, seed, f, prev):
    """The previous keys (newest first) carried to f, each filling what the newer ones couldn't; the rest from the
    colour source. -> (filled image, have-mask, kind of the newest), saved under chain/<variant>/."""
    out = np.zeros((H, W, 3), np.float32)
    have = np.zeros((H, W), bool)
    kind0 = None
    for fp, kp in prev:
        wv, hv, kd = warp(img(kp), fp, f)
        if kind0 is None:
            kind0 = kd
        new = hv & ~have
        out[new] = wv[new]
        have |= hv
    fill = img(src(f, "blur_hall")).astype(np.float32)
    out[~have] = fill[~have]
    d = GEN / "chain" / variant
    save(out, d / f"{f:04d}_s{seed}_warped.png")
    save(np.repeat(have[..., None] * 255.0, 3, -1), d / f"{f:04d}_s{seed}_have.png")
    return out, have, kind0


def warp_map(have, kind, f, wp, wb):
    """The denoise map for a warped init: the people carried over at wp, the hall at wb (the landmarks no higher than
    hall_map), the holes at 1, feathered 3 px."""
    import cv2
    m = np.ones((H, W), np.float32)
    ppl = have & (kind == 1)
    hall = have & (kind == 2)
    m[ppl] = wp
    m[hall] = wb
    Ids = ids_at(f)
    m[(Ids == U.ROOM_CODE) & have] = min(wb, CR["probe_d3"]["hall_map"])
    m = cv2.GaussianBlur(m, (0, 0), 3)
    return m


def person_sheet(key, f, size=1024):
    """PR: each person in the first key at least 120 px tall, cropped round their box, on one sheet (a reference)."""
    from PIL import Image
    Ids = ids_at(f)
    crops = []
    for code in np.unique(Ids):
        if code in (0, U.ROOM_CODE):
            continue
        ys, xs = np.nonzero(Ids == code)
        if len(ys) < 800 or np.ptp(ys) < 120:
            continue
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        crops.append((-(y1 - y0), Image.fromarray(key[y0:y1 + 1, x0:x1 + 1])))
    crops.sort(key=lambda c: c[0])
    crops = [c for _, c in crops[:24]]
    n = int(np.ceil(np.sqrt(len(crops))))
    cell = size // max(1, n)
    sh = Image.new("RGB", (size, size), (20, 18, 16))
    for i, c in enumerate(crops):
        c.thumbnail((cell, cell))
        sh.paste(c, ((i % n) * cell, (i // n) * cell))
    return np.asarray(sh), len(crops)


def job_chain(a):
    f0 = P5["first"]
    step = a.step or P5["key_step"]
    seed = a.seed or json.loads((OUT / "screen.json").read_text())["best"]
    key0 = key_path(f0, "E1H", seed)
    frames = list(range(f0, f0 + step * a.keys + 1, step))[: a.keys + 1]
    s_chain = SEEDS["m5_crowd_chain"][0]
    for v in a.variant.split(","):
        prev = [(f0, key0)]
        for f in frames[1:]:
            d = GEN / "chain" / v
            d.mkdir(parents=True, exist_ok=True)
            out = chain_path(v, seed, f)
            extra = {"job": f"key chain {v}", "chain_seed_of_first_key": seed, "previous_keys": [str(p.relative_to(ROOT)) for _, p in prev]}
            if v == "R0":                       # part E's: the previous key as it is, as a reference
                refs, init_p, mask_p, den = (prev[-1][1],), src(f, "blur_hall"), src(f, "hallmap"), None
            elif v == "PR":
                sh, n = person_sheet(img(key0), f0)
                rp = save(sh, d / f"{f:04d}_s{seed}_people_ref.png")
                refs, init_p, mask_p, den = (rp,), src(f, "blur_hall"), src(f, "hallmap"), None
                extra["people_on_sheet"] = n
            elif v.startswith(("WJ", "WK", "WL")):   # the second warp: interiors held, outlines and unseen surfaces free
                P5["warp_fill"] = "inpaint" if v.endswith("i") else "source"
                # WJ: the newest key first; WK: the first key first (every key from the original, so nothing compounds),
                # then the newest for what the first never saw; and the light carried as luminance only
                order = list(reversed(prev)) if v.startswith("WJ") else prev[:1] + list(reversed(prev[1:]))
                wimg, best = build_warped2(v, seed, f, order)
                pct = int(v[2:].rstrip("i"))
                # WL: as WK, the borrowed colours (surfaces no key saw) held at warp_borrow too, not drawn freely (WK's
                # later keys drifted to other, redder people where the borrowed share grew)
                wbor = P5["warp_borrow"] if v.startswith("WL") else 1.0
                m = warp_map2(best, f, pct / 100, P5["warp_hall"], wbor)
                mp_ = save(np.repeat(m[..., None] * 255, 3, -1), d / f"{f:04d}_s{seed}_map.png")
                refs, init_p, mask_p, den = (), d / f"{f:04d}_s{seed}_warped.png", mp_, P5["denoise"]
                extra["warp_borrowed"] = wbor
                extra["warp_people"], extra["warp_hall"] = pct / 100, P5["warp_hall"]
                extra["warp"] = "correspond2: interiors eroded 2 px, the hall 6 px clear of anyone, outlines free" + \
                    ("; the uncovered hall inpainted from the key's own" if v.endswith("i") else "; the uncovered hall from the colour source") + \
                    ("; the first key carried first, the light as luminance only" if v.startswith(("WK", "WL")) else "")
                extra["matched_share_of_people"] = round(float((best == 1).sum() / max(1, ((best == 1) | (best == 3)).sum())), 3)
            else:
                wimg, have, kind = build_warped(v, seed, f, list(reversed(prev)))
                wp_ = d / f"{f:04d}_s{seed}_warped.png"
                if v == "WR":
                    refs, init_p, mask_p, den = (wp_,), src(f, "blur_hall"), src(f, "hallmap"), None
                else:                           # WI<p>, WIR<p>
                    pct = int(v.lstrip("WIR"))
                    m = warp_map(have, kind, f, pct / 100, P5["warp_hall"])
                    mp_ = save(np.repeat(m[..., None] * 255, 3, -1), d / f"{f:04d}_s{seed}_map.png")
                    refs = (wp_,) if v.startswith("WIR") else ()
                    init_p, mask_p, den = wp_, mp_, P5["denoise"]
                    extra["warp_people"], extra["warp_hall"] = pct / 100, P5["warp_hall"]
                extra["warped_cover"] = round(float(have.mean()), 3)
            row_seed = s_chain
            p = gen_key(f, f"{v}", row_seed, init_p, mask_p, refs, den, a.dry_run, extra)
            if p is None:
                break
            q = chain_path(v, seed, f)
            if Path(p) != q:
                q.write_bytes(Path(p).read_bytes())
            prev.append((f, q))
            print(f"chain {v} {f}: done", flush=True)


# ---------------------------------------------------------------- identity

def identity(frames_imgs, f0, frames, who_keep=None):
    """Per person, per frame: the median dE76 of their low-passed colour against the same surface points at f0
    (Blender's correspondence, relit), over the pixels seen at both. -> {who: {frame: [dE, px]}}"""
    import cv2
    Lp = {f: lab(cv2.GaussianBlur(im.astype(np.float32), (0, 0), 2)) for f, im in zip(frames, frames_imgs)}
    base = frames_imgs[0].astype(np.float32)
    out = {}
    wi = who_of()
    for f in frames[1:]:
        sy, sx, kind = correspond(f0, f)
        r = relight(f0, f, sy, sx, kind)
        b = base.copy()
        cw = np.zeros((H, W, 3), np.float32)
        ok = kind == 1
        cw[ok] = b[sy[ok], sx[ok]]
        lin = (cw / 255) ** 2.2 * r
        cw = np.clip(lin, 0, 1) ** (1 / 2.2) * 255
        Lc = lab(cv2.GaussianBlur(cw, (0, 0), 2))
        Ids = ids_at(f)
        okm = cv2.erode(ok.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        for code in np.unique(Ids):
            if code in (0, U.ROOM_CODE):
                continue
            w = wi.get(int(code), str(code))
            if who_keep is not None and w not in who_keep:
                continue
            m = (Ids == code) & okm
            if m.sum() < 150:
                continue
            dE = np.linalg.norm(Lp[f][m] - Lc[m], axis=1)
            out.setdefault(w, {})[f] = [round(float(np.median(dE)), 1), int(m.sum())]
    return out


def people_rows(f0):
    """The people big enough to judge at f0 (at least skincheck.min_px tall by their bones' box), with their distance
    (the depth at their head) and size, nearest first; rows: front (nearest 10), middle (the next), far."""
    sm = meta("skin")["frames"][str(f0)]
    wi = who_of("skin")
    dist = depth_m(f0)
    rows = []
    for c, v in sm.items():
        if c.endswith("_arms") or len(v) < 7:
            continue
        if v[3] - v[1] < SK["min_px"]:
            continue
        hx, hy = int(np.clip(v[4], 0, W - 1)), int(np.clip(v[5], 0, H - 1))
        if not (0 <= v[4] < W and 0 <= v[5] < H):
            continue
        rows.append((float(dist[hy, hx]), wi.get(int(c), c), round(v[3] - v[1])))
    rows.sort()
    return rows


def job_measure_keys(a):
    """Every chain's keys against its first key (identity per person) and against Blender (the still checks)."""
    f0 = P5["first"]
    seed = a.seed or json.loads((OUT / "screen.json").read_text())["best"]
    key0 = img(key_path(f0, "E1H", seed))
    rows = people_rows(f0)
    res = {"people": rows, "variants": {}}
    for v in a.variant.split(","):
        fs = sorted(int(p.stem.split("_")[0]) for p in (GEN / "chain" / v).glob(f"*_s{seed}.png"))
        if not fs:
            continue
        ims = [key0] + [img(chain_path(v, seed, f)) for f in fs]
        idt = identity(ims, f0, [f0] + fs)
        chk = {f: still_checks(f, im) for f, im in zip(fs, ims[1:])}
        res["variants"][v] = {"frames": fs, "identity": idt,
                              "checks": {str(f): {k: c[k] for k in ("flagged", "dark_flagged", "dark_faces", "recoloured",
                                                                    "clothes_dE_median", "hall_dE", "L")} for f, c in chk.items()}}
        print(v, {f: (len(c["flagged"]), len(c["recoloured"]), c["clothes_dE_median"]) for f, c in chk.items()})
        for i, (d_, w, px) in enumerate(rows[:30]):
            if w in idt:
                print(f"  {i:2d} {w:16s} {d_:5.1f} m {px:4d} px", [idt[w].get(f, ['-'])[0] for f in fs])
    (OUT / "keys_measure.json").write_text(json.dumps(res, indent=1))


# ---------------------------------------------------------------- LTX-2.3 between the keys

def chain_keys(variant, seed, f0, f1):
    """[(frame, path)]: the first key and the chain's keys up to f1."""
    ks = [(f0, key_path(f0, "E1H", seed))]
    if variant != "none":
        for p in sorted((GEN / "chain" / variant).glob(f"*_s{seed}.png")):
            f = int(p.stem.split("_")[0])
            if f0 < f <= f1:
                ks.append((f, p))
    return ks


def pad_rows(im):
    import cv2
    p = CR["take"]["two_stage"]["pad"]
    return cv2.copyMakeBorder(np.ascontiguousarray(im), p, p, 0, 0, cv2.BORDER_REFLECT_101)


def guide(f0, f1):
    """The bed's depth over the span as relative inverse depth on one range (so it doesn't flicker), reflected out
    32 rows top and bottom (route (b)'s canvas) -> guide_<f0>_<f1>.mp4"""
    import cv2
    out = OUT / f"guide_{f0}_{f1}.mp4"
    if out.exists():
        return out
    d = OUT / "guide" / f"{f0}_{f1}"
    d.mkdir(parents=True, exist_ok=True)
    inv = [1.0 / np.maximum(depth_m(f), 0.3) for f in range(f0, f1 + 1)]
    allv = np.stack(inv)
    lo, hi = np.percentile(allv, 1), np.percentile(allv, 99.9)
    for f, v in zip(range(f0, f1 + 1), inv):
        u = (np.clip((v - lo) / max(1e-6, hi - lo), 0, 1) * 255 + 0.5).astype(np.uint8)
        cv2.imwrite(str(d / f"{f:04d}.png"), pad_rows(np.stack([u] * 3, -1)))
    LK.enc(d, f0, out)
    return out


def ltx_path(tag, seed):
    return OUT / "takes" / f"{tag}_s{seed}.mp4"


def job_ltx(a):
    import cv2
    import crowd_take as CT
    S2 = dict(CR["take"]["two_stage"])
    st = LK.dial_setting(LK.YEAR_SETTING["2015"])
    seed0 = a.seed or json.loads((OUT / "screen.json").read_text())["best"]
    f0 = P5["first"]
    f1 = a.end
    n = f1 - f0 + 1
    assert (n - 1) % 8 == 0, "LTX takes 8k + 1 frames"
    ks = chain_keys(a.variant, seed0, f0, f1)
    if a.only_first:
        ks = ks[:1]
    kd = OUT / "keys_pad"
    kd.mkdir(parents=True, exist_ok=True)
    ups = []
    for f, p in ks:
        q = kd / f"{a.variant}_{p.stem}_{f}.png"
        cv2.imwrite(str(q), pad_rows(cv2.imread(str(p))))
        ups.append((f, LK.up(q, f"m5c_kpad_{q.name}", a.dry_run)))
    gd = LK.up(guide(f0, f1), f"m5c_guide_{f0}_{f1}.mp4", a.dry_run)
    if not a.dry_run:
        LK.free()
    first = ups[0][1]
    if ups[-1][0] == f1 and len(ups) > 1:
        last, mids = ups[-1][1], [(nm, f - f0, P5["key_strength"]) for f, nm in ups[1:-1]]
        last_st = P5["key_strength"]
    else:                                   # no key at the end: the first key again at strength 0 (no pull)
        last, mids, last_st = first, [(nm, f - f0, P5["key_strength"]) for f, nm in ups[1:]], 0.0
    tag = f"{a.variant}{'_first' if a.only_first else ''}_{f0}_{f1}_k{seed0}"
    for seed in ([a.ltx_seed] if a.ltx_seed else SEEDS["m5_crowd_ltx"][0::2][: a.n or 1]):
        g = CT.ltx_graph_2stage(P5["ltx_prompt"], seed, n, first, gd, st["guide_strength"], last, last_st, mids,
                                f"m5/crowd_ltx_{tag}_s{seed}", S2)
        LK.take("m5_crowd_ltx", g, ltx_path(tag, seed), {
            "seed": seed, "stage2_noise_seed": seed + 1, "prompt": P5["ltx_prompt"], "negative": CFG["negative"],
            "frames": n, "span": [f0, f1], "canvas": S2["canvas"], "pad": S2["pad"], "camera": C5["camera"]["name"],
            "guide": f"the bed's depth (renders/m5/crowd/guide_{f0}_{f1}.mp4: relative inverse depth, one range, reflected out 32 rows)",
            "guide_strength": st["guide_strength"], "keys": {str(f): str(p.relative_to(ROOT)) for f, p in ks},
            "key_strength": P5["key_strength"], "last_strength": last_st, "two_stage": S2}, a.dry_run)


# ---------------------------------------------------------------- measures on a take

def every_frames(f0, f1):
    w0 = C5["window"][0]
    return [f for f in range(f0, f1 + 1) if (f - w0) % C5["every"] == 0]


def skin_base(f0, f1, tag):
    """A folder holding the bed's skin ID render cut to the take's span (crowd_take.skincheck reads every frame its
    skin.json lists)."""
    b = OUT / "skinbase" / tag
    (b / "skin").mkdir(parents=True, exist_ok=True)
    M = json.loads((BED / "skin" / "skin.json").read_text())
    M["frames"] = {k: v for k, v in M["frames"].items() if f0 <= int(k) <= f1}
    (b / "skin" / "skin.json").write_text(json.dumps(M))
    for k in M["frames"]:
        q = b / "skin" / f"{int(k):04d}.png"
        if not q.exists():
            q.symlink_to(BED / "skin" / f"{int(k):04d}.png")
    return b


def job_measure(a):
    import crowd_take as CT
    p = Path(a.take).resolve()
    f0 = P5["first"]
    f1 = a.end
    fr = list(range(f0, f1 + 1))
    V = CT.frames_of(p, len(fr))
    tag = p.stem
    ef = every_frames(f0, f1)
    idt = identity([V[f - f0] for f in ef], ef[0], ef)
    rows = people_rows(f0)
    ref = Path(a.ref).resolve() if a.ref else BED / "clean"
    sk = CT.skincheck(p, ref, skin_base(f0, f1, tag), fr, OUT / "checks" / f"skin_{tag}", tag)
    res = {"take": str(p.relative_to(ROOT)), "frames": [f0, f1], "people": rows, "identity": idt,
           "skin_flagged": sk["flagged"], "faces_measured": sk["faces_measured"]}
    (OUT / "checks").mkdir(exist_ok=True)
    (OUT / "checks" / f"measure_{tag}.json").write_text(json.dumps(res, indent=1))
    hold = summarise(idt, rows, ef)
    (OUT / "checks" / f"hold_{tag}.json").write_text(json.dumps(hold, indent=1))
    print(json.dumps({k: v for k, v in hold.items() if k != "people"}, indent=0))


def summarise(idt, rows, ef):
    """Rows by distance: front (the nearest 10 judged), middle (the next 20), far (the rest); per person the last frame
    from which every later measured frame stays under id_dE (holds to the end) or the first frame over it."""
    thr = P5["id_dE"]
    out = {"people": {}, "rows": {}}
    for i, (d_, w, px) in enumerate(rows):
        r = "front" if i < 10 else "middle" if i < 30 else "far"
        s = idt.get(w, {})
        fs = [f for f in ef[1:] if f in s]
        if not fs:
            continue
        over = [f for f in fs if s[f][0] > thr]
        out["people"][w] = {"row": r, "dist_m": round(d_, 1), "px": px, "dE": [s[f][0] for f in fs],
                            "first_over": over[0] if over else None, "max_dE": max(s[f][0] for f in fs)}
    for r in ("front", "middle", "far"):
        ps = [v for v in out["people"].values() if v["row"] == r]
        if not ps:
            continue
        ends = {}
        for f in ef[1:]:
            ends[f] = sum(1 for v in ps if v["first_over"] is None or v["first_over"] > f)
        out["rows"][r] = {"n": len(ps), "holding_at": ends, "median_max_dE": float(np.median([v["max_dE"] for v in ps]))}
    return out


# ---------------------------------------------------------------- the camera-real look back, grain, encode

def job_post(a):
    """The haze and the depth of field put back from Blender's depth (the camera-real frame against the clean one per
    depth bin, final ~ a * clean + b low-passed, from the clean frames in the span; a lens blur from the camera's lens,
    f-stop and the focus on the Follow's head), then part C's grain (seed m5_crowd_grain) -> <take>_post/ frames,
    <take>_cr.mp4 (30 fps) and _half_speed.mp4."""
    import cv2
    import crowd_take as CT
    p = Path(a.take).resolve()
    f0, f1 = P5["first"], a.end
    fr = list(range(f0, f1 + 1))
    V = CT.frames_of(p, len(fr))
    lp = lambda x: cv2.GaussianBlur(x, (0, 0), 10)
    edges = np.array([0, 3, 4, 5, 6, 8, 10, 12, 14, 17, 20, 25, 30, 45])
    acc = {}
    for f in every_frames(f0, f1):
        fin = lp(img(BED / "final" / f"{f:04d}.png").astype(np.float32))
        cln = lp(img(BED / "clean" / f"{f:04d}.png").astype(np.float32))
        dist = depth_m(f)
        for lo, hi in zip(edges[:-1], edges[1:]):
            m = (dist >= lo) & (dist < hi)
            if m.sum() < 300:
                continue
            acc.setdefault((lo, hi), []).append((cln[m][::7], fin[m][::7]))
    fit = []
    for (lo, hi), parts in sorted(acc.items()):
        x = np.concatenate([q[0] for q in parts])
        y = np.concatenate([q[1] for q in parts])
        ab = [np.linalg.lstsq(np.stack([x[:, c], np.ones(len(x))], 1), y[:, c], rcond=None)[0] for c in range(3)]
        fit.append(((lo + hi) / 2, [float(v[0]) for v in ab], [float(v[1]) for v in ab]))
    zs = np.array([q[0] for q in fit])
    A_ = np.array([q[1] for q in fit])
    B_ = np.array([q[2] for q in fit])
    Cm = C5["camera"]
    J = np.load(BED / "joints.npz")
    names = [str(x) for x in J["names"]]
    frames = [int(x) for x in J["frames"]]
    her = J[f"kp_{names.index(MAIN[0])}"]
    G_ = CR["probe_c"]["grain"]
    rng = np.random.default_rng(SEEDS["m5_crowd_grain"][0])
    od = OUT / "takes" / f"{p.stem}_post"
    od.mkdir(parents=True, exist_ok=True)
    fm = Cm["lens"] / 1000
    for i, f in enumerate(fr):
        g = V[i].astype(np.float32)
        dt = depth_m(f)
        focus = float(np.linalg.norm(her[frames.index(f)][0] - np.array(Cm["loc"])))
        coc = fm ** 2 / (Cm["fstop"] * (focus - fm)) * np.abs(dt - focus) / np.maximum(dt, 0.3) / 0.036 * W
        sig = coc / 2.355
        levels = [0, 1, 2, 3.5, 5]
        blurs = [g if s_ == 0 else cv2.GaussianBlur(g, (0, 0), s_) for s_ in levels]
        idx = np.interp(sig, levels, np.arange(len(levels)))
        lo_i = np.floor(idx).astype(int)
        hi_i = np.minimum(lo_i + 1, len(levels) - 1)
        w = (idx - lo_i)[..., None]
        out = np.zeros_like(g)
        for li in range(len(levels)):
            out += blurs[li] * (((lo_i == li)[..., None]) * (1 - w) + ((hi_i == li)[..., None]) * w)
        a_t = np.stack([np.interp(dt, zs, A_[:, c]) for c in range(3)], -1)
        b_t = np.stack([np.interp(dt, zs, B_[:, c]) for c in range(3)], -1)
        out = np.clip(out * a_t + b_t, 0, 255) / 255
        n_ = cv2.GaussianBlur(rng.normal(0, 1, out.shape[:2]).astype(np.float32), (0, 0), G_["clump_px"])
        n_ /= n_.std() + 1e-6
        c_ = cv2.GaussianBlur(rng.normal(0, 1, out.shape).astype(np.float32), (0, 0), G_["clump_px"])
        c_ /= c_.std() + 1e-6
        amp = G_["sigma"] * (1 + G_["shadow_boost"] * (1 - out.mean(-1, keepdims=True)))
        out = out + amp * (n_[..., None] * (1 - G_["chroma"]) + c_ * G_["chroma"])
        save(np.clip(out, 0, 1) * 255, od / f"{f:04d}.png")
    (od / "post.json").write_text(json.dumps({"fit": [{"z": q[0], "a": q[1], "b": q[2]} for q in fit],
                                              "lens": Cm["lens"], "fstop": Cm["fstop"], "grain": G_,
                                              "grain_seed": SEEDS["m5_crowd_grain"][0]}, indent=1))
    o1 = OUT / "takes" / f"{p.stem}_cr.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(CFG["fps"]), "-start_number", str(f0), "-i",
                    str(od / "%04d.png"), "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", str(o1)], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(o1), "-vf", "setpts=2*PTS", "-r", str(CFG["fps"]),
                    "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p",
                    str(OUT / "takes" / f"{p.stem}_cr_half_speed.mp4")], check=True)
    print("->", o1.relative_to(ROOT))


# ---------------------------------------------------------------- sheets

def font(n):
    from PIL import ImageFont
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", n)


def heads_every(f0, f1):
    """{who: {frame: (hx, hy, hr)}} at the skin render's frames, from its json."""
    sm = meta("skin")["frames"]
    wi = who_of("skin")
    out = {}
    for f in every_frames(f0, f1):
        for c, v in sm.get(str(f), {}).items():
            if c.endswith("_arms") or len(v) < 7:
                continue
            out.setdefault(wi.get(int(c), c), {})[f] = tuple(v[4:7])
    return out


def job_strips(a):
    """Identity strips: each chosen person (a.who, or the middle rows: the 11th to 30th nearest judged at the first
    frame, then the front 10), their head every 4th frame, Blender's clean frame above the take, with the identity dE
    under each crop -> review/m5_crowd_identity_<tag>[_<part>].jpg"""
    from PIL import Image, ImageDraw
    import crowd_take as CT
    p = Path(a.take).resolve()
    f0, f1 = P5["first"], a.end
    V = CT.frames_of(p, f1 - f0 + 1)
    ef = every_frames(f0, f1)
    hd = heads_every(f0, f1)
    hold = json.loads((OUT / "checks" / f"hold_{p.stem}.json").read_text()) if (OUT / "checks" / f"hold_{p.stem}.json").exists() else {"people": {}}
    rows = people_rows(f0)
    part = a.part or "middle"
    sel = [w for i, (d_, w, px) in enumerate(rows) if (part == "front" and i < 10) or (part == "middle" and 10 <= i < 30)]
    if a.who:
        sel = a.who.split(",")
    TT = 76
    sh = Image.new("RGB", (150 + len(ef) * TT, len(sel) * (2 * TT + 14) + 18), (10, 10, 10))
    d = ImageDraw.Draw(sh)
    ft = font(10)
    for c, f in enumerate(ef):
        d.text((150 + c * TT + 2, 2), str(f), fill=(255, 225, 120), font=ft)
    for j, w in enumerate(sel):
        y = 18 + j * (2 * TT + 14)
        hp = hold["people"].get(w, {})
        d.text((2, y + 2), w, fill=(230, 230, 230), font=ft)
        if hp:
            d.text((2, y + 16), f"{hp['row']} {hp['dist_m']} m {hp['px']} px", fill=(200, 200, 200), font=ft)
            d.text((2, y + 30), f"max dE {hp['max_dE']}", fill=(255, 120, 120) if hp["max_dE"] > P5["id_dE"] else (160, 220, 160), font=ft)
        for c, f in enumerate(ef):
            if f not in hd.get(w, {}):
                continue
            hx, hy, hr = hd[w][f]
            h = max(22, 2.4 * hr)
            bx = (int(hx - h), int(hy - h * 0.7), int(hx + h), int(hy + h * 1.6))
            bl = Image.open(BED / "clean" / f"{f:04d}.png").convert("RGB").crop(bx).resize((TT, TT), Image.LANCZOS)
            tk = Image.fromarray(V[f - f0]).crop(bx).resize((TT, TT), Image.LANCZOS)
            sh.paste(bl, (150 + c * TT, y))
            sh.paste(tk, (150 + c * TT, y + TT))
            dd = hold["people"].get(w, {}).get("dE")
            if dd and c >= 1 and c - 1 < len(dd):
                d.text((150 + c * TT + 2, y + 2 * TT), f"{dd[c - 1]}", fill=(255, 120, 120) if dd[c - 1] > P5["id_dE"] else (160, 220, 160), font=ft)
    q = ROOT / "review" / f"m5_crowd_identity_{a.name or p.stem}_{part}.jpg"
    sh.save(q, quality=80)
    print("->", q.relative_to(ROOT), f"{q.stat().st_size / 1e6:.2f} MB")


def job_contact(a):
    """Every 12th frame of the take (and the frame after the last key), Blender's camera-real frame beside it."""
    from PIL import Image, ImageDraw
    import crowd_take as CT
    p = Path(a.take).resolve()
    f0, f1 = P5["first"], a.end
    V = CT.frames_of(p, f1 - f0 + 1)
    fs = list(range(f0, f1 + 1, 12))
    S = (640, 352)
    sh = Image.new("RGB", (2 * S[0], len(fs) * (S[1] + 16)), (10, 10, 10))
    d = ImageDraw.Draw(sh)
    for j, f in enumerate(fs):
        y = j * (S[1] + 16)
        sh.paste(Image.open(BED / "final" / f"{f:04d}.png").convert("RGB").resize(S, Image.LANCZOS), (0, y + 16))
        sh.paste(Image.fromarray(V[f - f0]).resize(S, Image.LANCZOS), (S[0], y + 16))
        d.text((4, y + 2), f"{f}: Blender camera-real | {p.stem}", fill=(255, 225, 120), font=font(12))
    q = ROOT / "review" / f"m5_crowd_contact_{a.name or p.stem}.jpg"
    sh.save(q, quality=80)
    print("->", q.relative_to(ROOT), f"{q.stat().st_size / 1e6:.2f} MB")


def job_keys_sheet(a):
    """Blender clean | each chain's keys, at the key frames, half size -> review/m5_crowd_keys_<variants>.jpg"""
    from PIL import Image, ImageDraw
    seed = a.seed or json.loads((OUT / "screen.json").read_text())["best"]
    f0 = P5["first"]
    vs = a.variant.split(",")
    fs = sorted({f for v in vs for f, _ in chain_keys(v, seed, f0, a.end)})
    S = (640, 352)
    sh = Image.new("RGB", (len(fs) * S[0], (len(vs) + 1) * (S[1] + 16)), (10, 10, 10))
    d = ImageDraw.Draw(sh)
    for c, f in enumerate(fs):
        sh.paste(Image.open(BED / "clean" / f"{f:04d}.png").convert("RGB").resize(S, Image.LANCZOS), (c * S[0], 16))
        d.text((c * S[0] + 4, 2), f"Blender clean {f}", fill=(255, 225, 120), font=font(12))
        for r, v in enumerate(vs):
            kk = dict(chain_keys(v, seed, f0, a.end))
            if f in kk:
                y = (r + 1) * (S[1] + 16)
                sh.paste(Image.open(kk[f]).convert("RGB").resize(S, Image.LANCZOS), (c * S[0], y + 16))
                d.text((c * S[0] + 4, y + 2), f"{v} {f}", fill=(255, 225, 120), font=font(12))
    q = ROOT / "review" / f"m5_crowd_keys_{'_'.join(vs)}.jpg"
    sh.save(q, quality=78)
    print("->", q.relative_to(ROOT), f"{q.stat().st_size / 1e6:.2f} MB")


def job_holds(a):
    """The joined holds nearest the camera (and the main couple's), every 4th frame, Blender's clean frame above the
    take: the by-eye hand check where hands are big enough to judge -> review/m5_crowd_holds_<tag>.jpg"""
    from PIL import Image, ImageDraw
    import crowd_take as CT
    import take_f as T
    p = Path(a.take).resolve()
    f0, f1 = P5["first"], a.end
    V = CT.frames_of(p, f1 - f0 + 1)
    ef = every_frames(f0, f1)
    J = np.load(BED / "joints.npz")
    names = [str(x) for x in J["names"]]
    frames = [int(x) for x in J["frames"]]
    Cm = C5["camera"]
    holds = []
    for lk, fk in CT.couple_pairs(names):
        hs = {}
        for f in ef:
            js = CT.joined(J[f"kp_{names.index(lk)}"][frames.index(f)], J[f"kp_{names.index(fk)}"][frames.index(f)],
                           CR["take"]["dmap"]["hands_join_m"])
            if js:
                px, z = T.project(Cm, [js[0]])
                if 30 < px[0, 0] < W - 30 and 30 < px[0, 1] < H - 30 and z[0] > 0.5:
                    hs[f] = (px[0, 0], px[0, 1], z[0])
        if len(hs) >= len(ef) // 3:
            holds.append((np.mean([h[2] for h in hs.values()]), lk.split(":")[0] if not lk.startswith("class") else lk, hs,
                          lk in MAIN or fk in MAIN))
    holds.sort(key=lambda h: (not h[3], h[0]))
    holds = holds[:7]
    TT = 76
    sh = Image.new("RGB", (130 + len(ef) * TT, len(holds) * (2 * TT + 8)), (10, 10, 10))
    d = ImageDraw.Draw(sh)
    lens_px = Cm["lens"] / 36 * W
    for j, (z, cid, hs, main) in enumerate(holds):
        y = j * (2 * TT + 8)
        d.text((2, y + 2), f"hold {cid}" + (" (main)" if main else ""), fill=(230, 230, 230), font=font(10))
        d.text((2, y + 16), f"{z:.1f} m", fill=(200, 200, 200), font=font(10))
        for c, f in enumerate(ef):
            if f not in hs:
                continue
            hx, hy, hz = hs[f]
            r_ = max(20, lens_px * 0.18 / hz)
            bx = (int(hx - r_), int(hy - r_), int(hx + r_), int(hy + r_))
            sh.paste(Image.open(BED / "clean" / f"{f:04d}.png").convert("RGB").crop(bx).resize((TT, TT), Image.LANCZOS), (130 + c * TT, y))
            sh.paste(Image.fromarray(V[f - f0]).crop(bx).resize((TT, TT), Image.LANCZOS), (130 + c * TT, y + TT))
    q = ROOT / "review" / f"m5_crowd_holds_{a.name or p.stem}.jpg"
    sh.save(q, quality=80)
    print("->", q.relative_to(ROOT), f"{q.stat().st_size / 1e6:.2f} MB", [(h[1], round(h[0], 1)) for h in holds])


def job_calib(a):
    """The identity measure's floor: Blender's own clean frames measured as if they were a take (the same people by
    construction: what is left is the relighting's error, motion blur and the low-pass) -> checks/hold_blender_clean.json"""
    f0, f1 = P5["first"], a.end
    ef = every_frames(f0, f1)
    idt = identity([img(BED / "clean" / f"{f:04d}.png") for f in ef], ef[0], ef)
    rows = people_rows(f0)
    hold = summarise(idt, rows, ef)
    (OUT / "checks").mkdir(exist_ok=True)
    (OUT / "checks" / "hold_blender_clean.json").write_text(json.dumps(hold, indent=1))
    for r, v in hold["rows"].items():
        print(r, v["n"], "median max dE", round(v["median_max_dE"], 1))
    allv = [x for p_ in hold["people"].values() for x in p_["dE"]]
    print("all samples: median", np.median(allv), "p90", np.percentile(allv, 90), "p95", np.percentile(allv, 95))


def job_screen_sheet(a):
    """Every judged face (the 30 largest), Blender's clean frame | each screened seed, with the skin numbers; dark-skinned
    people marked -> review/m5_crowd_screen_faces.jpg; and every seed whole -> review/m5_crowd_screen.jpg"""
    from PIL import Image, ImageDraw, ImageEnhance
    d_ = json.loads((OUT / "screen.json").read_text())
    f = d_["frame"]
    seeds = list(d_["runs"])
    ims = {s: Image.open(key_path(f, "E1H", int(s))).convert("RGB") for s in seeds}
    ref = Image.open(BED / "clean" / f"{f:04d}.png").convert("RGB")
    sm = meta("skin")["frames"][str(f)]
    wi = {v: int(k) for k, v in who_of("skin").items()}
    faces = sorted(d_["runs"][seeds[0]]["faces"], key=lambda r: -r["px"])[:30]
    TT = 92
    sh = Image.new("RGB", (190 + (len(seeds) + 2) * TT, 18 + len(faces) * (TT + 2)), (10, 10, 10))
    dr = ImageDraw.Draw(sh)
    ft = font(10)
    for c, lab_ in enumerate(["Blender", "Blender x3"] + [f"s{s} ({d_['runs'][s]['score']})" for s in seeds]):
        dr.text((190 + c * TT + 2, 3), lab_, fill=(255, 225, 120), font=ft)
    for j, r in enumerate(faces):
        v = sm[str(wi[r["who"]])]
        hx, hy, hr = v[4:7]
        h = max(18, 2.0 * hr)
        bx = (int(hx - h), int(hy - h), int(hx + h), int(hy + h))
        y = 18 + j * (TT + 2)
        dr.text((2, y + 2), f"{r['who']} {r['px']} px", fill=(255, 170, 90) if r["dark"] else (220, 220, 220), font=ft)
        dr.text((2, y + 16), "dark-skinned" if r["dark"] else "light-skinned", fill=(200, 200, 200), font=ft)
        bl = ref.crop(bx).resize((TT, TT), Image.LANCZOS)
        sh.paste(bl, (190, y))
        sh.paste(ImageEnhance.Brightness(bl).enhance(3.0), (190 + TT, y))
        for c, s in enumerate(seeds):
            sh.paste(ims[s].crop(bx).resize((TT, TT), Image.LANCZOS), (190 + (c + 2) * TT, y))
            fr_ = next((q for q in d_["runs"][s]["faces"] if q["who"] == r["who"]), None)
            if fr_:
                dr.text((190 + (c + 2) * TT + 2, y + TT - 12), f"{fr_['rel']:+.1f} {fr_['dL_rel']:+.0f}",
                        fill=(255, 90, 90) if fr_["flag"] else (150, 230, 150), font=ft)
    q = ROOT / "review" / "m5_crowd_screen_faces.jpg"
    sh.save(q, quality=82)
    print("->", q.relative_to(ROOT), f"{q.stat().st_size / 1e6:.2f} MB")
    S = (640, 352)
    sh = Image.new("RGB", (3 * S[0], ((len(seeds) + 1 + 2) // 3) * (S[1] + 16)), (10, 10, 10))
    dr = ImageDraw.Draw(sh)
    for i, (lab_, im) in enumerate([("Blender clean 1720", ref)] + [(f"s{s}: score {d_['runs'][s]['score']}, skin flags "
                                                                     f"{len(d_['runs'][s]['flagged'])}/{len(d_['runs'][s]['faces'])}, clothes dE "
                                                                     f"{d_['runs'][s]['clothes_dE_median']}", ims[s]) for s in seeds]):
        x, y = (i % 3) * S[0], (i // 3) * (S[1] + 16)
        sh.paste(im.resize(S, Image.LANCZOS), (x, y + 16))
        dr.text((x + 4, y + 2), lab_, fill=(255, 225, 120), font=font(11))
    q = ROOT / "review" / "m5_crowd_screen.jpg"
    sh.save(q, quality=80)
    print("->", q.relative_to(ROOT), f"{q.stat().st_size / 1e6:.2f} MB")


def job_skinhold(a):
    """Thread 2's second lever (part D3's open question 66): the first key with each person's skin held. The init is
    the E1H init with every person's visible skin (the skin ID render, grown 2 px) in their own painted tone, unblurred;
    the denoise map holds that skin at h (of the key's 0.92) and the hall's landmarks at hall_map, the rest free.
    -> keys/<f>_E1HS<h>_s<seed>.png, measured as the screen."""
    import cv2
    f = P5["first"]
    S_ = ids_at(f, "skin")
    skin = cv2.dilate((S_ > 0).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    init = img(src(f, "blur_hall")).astype(np.float32)
    pt = img(src(f, "painted")).astype(np.float32)
    init[skin] = pt[skin]
    ip = save(init, src(f, "blur_hall_skin"))
    hm = img(src(f, "hallmap"))[..., 0].astype(np.float32) / 255
    res = json.loads((OUT / "skinhold.json").read_text()) if (OUT / "skinhold.json").exists() else {}
    for h in [float(v) for v in a.holds.split(",")]:
        m = hm.copy()
        m[skin] = np.minimum(m[skin], h)
        m = cv2.GaussianBlur(m, (0, 0), 1.5)
        mp = save(np.repeat(m[..., None] * 255, 3, -1), src(f, f"skinmap{int(h * 100)}"))
        for sd in [int(v) for v in a.seeds.split(",")]:
            v = f"E1HS{int(h * 100)}"
            p = gen_key(f, v, sd, ip, mp, dry=a.dry_run, extra={"job": "skin hold", "skin_hold": h})
            if a.dry_run or p is None:
                continue
            m_ = still_checks(f, img(p))
            m_["score"] = round(score(m_), 2)
            res[f"{v}_s{sd}"] = m_
            print(f"{v} s{sd}: score {m_['score']}; skin flags {len(m_['flagged'])}/{len(m_['faces'])} (dark "
                  f"{len(m_['dark_flagged'])}/{m_['dark_faces']}); clothes dE {m_['clothes_dE_median']}, recoloured "
                  f"{len(m_['recoloured'])}; L* {m_['L']}", flush=True)
    (OUT / "skinhold.json").write_text(json.dumps(res, indent=1))


def job_sigma(a):
    """Thread 2, a third lever: the colour source blurred less (a.holds as sigmas, px), so each face's own tone survives
    as a patch the size of a head; the first key as E1H at seeds a.seeds -> keys/<f>_E1Hg<sigma>_s<seed>.png"""
    import cv2
    f = P5["first"]
    pt = img(src(f, "painted")).astype(np.float32)
    clean = img(BED / "clean" / f"{f:04d}.png").astype(np.float32)
    Ids = ids_at(f)
    room = (Ids == U.ROOM_CODE).astype(np.uint8)
    al = cv2.GaussianBlur(cv2.dilate(room, np.ones((7, 7), np.uint8)).astype(np.float32), (0, 0), 3)[..., None]
    res = json.loads((OUT / "sigma.json").read_text()) if (OUT / "sigma.json").exists() else {}
    for sg in [float(v) for v in a.holds.split(",")]:
        bl = cv2.GaussianBlur(pt, (0, 0), sg)
        ip = save(clean * al + bl * (1 - al), src(f, f"blur_hall_g{int(sg)}"))
        for sd in [int(v) for v in a.seeds.split(",")]:
            v = f"E1Hg{int(sg)}"
            p = gen_key(f, v, sd, ip, src(f, "hallmap"), dry=a.dry_run, extra={"job": "sigma", "sigma": sg})
            if a.dry_run or p is None:
                continue
            m_ = still_checks(f, img(p))
            m_["score"] = round(score(m_), 2)
            res[f"{v}_s{sd}"] = m_
            print(f"{v} s{sd}: score {m_['score']}; skin flags {len(m_['flagged'])}/{len(m_['faces'])} (dark "
                  f"{len(m_['dark_flagged'])}/{m_['dark_faces']}); clothes dE {m_['clothes_dE_median']}, recoloured "
                  f"{len(m_['recoloured'])}; L* {m_['L']}", flush=True)
    (OUT / "sigma.json").write_text(json.dumps(res, indent=1))


def job_mix(a):
    """Thread 2, a fourth lever: the crowd's mix said in the prompt (config photo.people_mix: the floor's own share of
    dark-skinned dancers and its ages), which binds nobody to a place but moves the model's idea of who is at a social
    dance; the colour source then has dark-skinned people to give the dark patches to. E1H otherwise."""
    f = P5["first"]
    res = json.loads((OUT / "mix.json").read_text()) if (OUT / "mix.json").exists() else {}
    for sd in [int(v) for v in a.seeds.split(",")]:
        p = gen_key(f, "E1HM", sd, src(f, "blur_hall"), src(f, "hallmap"), dry=a.dry_run,
                    extra={"job": "mix"}, people=P5["people_mix"])
        if a.dry_run or p is None:
            continue
        m_ = still_checks(f, img(p))
        m_["score"] = round(score(m_), 2)
        res[f"E1HM_s{sd}"] = m_
        print(f"E1HM s{sd}: score {m_['score']}; skin flags {len(m_['flagged'])}/{len(m_['faces'])} (dark "
              f"{len(m_['dark_flagged'])}/{m_['dark_faces']}); clothes dE {m_['clothes_dE_median']}, recoloured "
              f"{len(m_['recoloured'])}; L* {m_['L']}", flush=True)
    (OUT / "mix.json").write_text(json.dumps(res, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job")
    ap.add_argument("--frames", default="")
    ap.add_argument("--variant", default="R0,WR,WI50,WI65,PR")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--step", type=int, default=0)
    ap.add_argument("--keys", type=int, default=1)
    ap.add_argument("-n", type=int, default=0)
    ap.add_argument("--end", type=int, default=1784)
    ap.add_argument("--take", default="")
    ap.add_argument("--ref", default="")
    ap.add_argument("--ltx-seed", type=int, default=0)
    ap.add_argument("--only-first", action="store_true")
    ap.add_argument("--part", default="")
    ap.add_argument("--who", default="")
    ap.add_argument("--name", default="")
    ap.add_argument("--holds", default="0.65,0.75")
    ap.add_argument("--seeds", default="73,70")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    {"source": job_source, "screen": job_screen, "chain": job_chain, "measure_keys": job_measure_keys, "ltx": job_ltx,
     "measure": job_measure, "post": job_post, "strips": job_strips, "contact": job_contact,
     "keys_sheet": job_keys_sheet, "holds": job_holds, "calib": job_calib,
     "screen_sheet": job_screen_sheet, "skinhold": job_skinhold, "sigma": job_sigma, "mix": job_mix}[a.job](a)


if __name__ == "__main__":
    main()
