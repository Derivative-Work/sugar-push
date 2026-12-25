"""M5 merge test (human interventions 109, decisions 239 and 241): does the generated look keep the merged hands? Stills only: FLUX.2 [dev]
from the Blender frame at 0.6, route (b)'s key step (scripts/m4_look.py's graph), on S9.8 (5538) and S12.2a (7300), whose inputs
blender/m5_mergetest.py renders at 1280 x 704 (renders/m5/mergetest/in/<shot>/).
Two arms on the same seeds (config/seeds.json m5_mergetest):
- plain: 0.6 everywhere, the merge only in the picture and the words;
- held: the joined hands held near the render as well, at local denoise 0.5 (scripts/m5/looktest.py's --arm hands mechanism: the hull of
  the joined hands' 21 joints each, projected through the shot's camera, grown 12 px, feathered 6 px).
Round 2 (keys --round2; on seed 134, whose held stills grew a stray cuff and a ghost wrist outside the hold):
- mid65, mid80: the same hold at local denoise 0.65 and 0.8, its hull taking in a third of each forearm (both cuffs), grown 20 px; in S9.8
  everything outside it is kept as rendered (black).
Usage: .venv/bin/python -I scripts/m5/mergetest.py mask | keys [--round2] [--dry-run] | sheet
Prompts and seeds verbatim in log/prompts/m5_mergetest.md; stills in assets/gen/m5/mergetest/; sheets in renders/m5/mergetest/."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import m4_look as LK  # noqa: E402

CFG = LK.CFG
W, H = CFG["size"]
OUT = ROOT / "renders/m5/mergetest"
GEN = ROOT / "assets/gen/m5/mergetest"
LK.OUT = OUT
LK.PROMPT_LOG = ROOT / "log/prompts/m5_mergetest.md"
SEEDS = LK.SEEDS["m5_mergetest"]
DENOISE, HANDS_H, GROW, FEATHER = 0.6, 0.5, 12, 6
LH, RH = slice(24, 45), slice(45, 66)
ARMS2 = {"mid65": 0.65, "mid80": 0.8}
ELBOW, WRIST = {"Left": 6, "Right": 3}, {"Left": 7, "Right": 4}
REAL = ("real skin with pores and fine lines, real fabric with creases, photographic depth of field and light, nothing computer-generated.")
CLEAN = ("Whole, healthy, painless skin: no redness, no cut, no scar, no stitches, no swelling. " + CFG["guardrails"])
LOOK = "The room: " + CFG["looks"]["2026"] + "."
SHOTS = {
    "S9.8": {"f": 5538, "joints": "freeze", "refs": False, "crop": (400, 200, 860, 520),
             "pairs": [("lead1", "Left", "follow3", "Right"), ("lead1", "Right", "follow3", "Left")],
             "prompt": ("Photograph taken on a 100 mm lens in a ballroom with every light out: the whole picture is black but for two joined hands "
                        "in one narrow sliver of street light, " + REAL + " On the left a white man's hand held sideways like holding a cup, thumb "
                        "up, the back of the hand toward the camera, its wrist lost in the dark; from the right a white woman's smaller hand, a "
                        "navy cuff at the wrist, her fingers inside his. Where they meet the two hands are one: her skin runs on into his with no "
                        "gap, no edge and no line between them, as if they had grown together, both the same light skin. Quiet, tender, slightly "
                        "wrong. Nothing else can be seen; no faces, no bodies, no room. " + CLEAN)},
    "S12.2a": {"f": 7300, "joints": "final", "refs": True, "crop": (500, 100, 860, 380),
               "pairs": [("lead1", "Left", "follow3", "Right")],
               "prompt": ("Photograph in a real, faded old ballroom at night, taken on a 100 mm lens, dark: " + REAL + " A close shot at chest "
                          "height of a dancing couple's joined hands, their heads out of frame above. On the left, her partner: a Black man with "
                          "dark brown skin, in a black shirt with thin dark green stripes, his arm reaching across, his open hand held sideways, "
                          "thumb up. On the right the woman in images 1 and 2, a white woman with light skin, in a navy long-sleeved shirt, her "
                          "arm reaching to him, her hand palm down, her fingers on his. Where they meet the two hands are one: her fingers run on "
                          "into his with no gap, no edge and no line between them, as if they had grown together, his dark brown skin shading "
                          "smoothly into her light skin. Quiet, tender, slightly wrong. Their other hands hang free at the lower corners: his dark "
                          "brown at the left, hers light at the right. Behind them, soft and out of focus, women in dark red tops dancing. "
                          "Every dancer fully clothed. " + LOOK + " " + CLEAN)},
}


def src(s):
    return OUT / "in" / s / s / "frames" / f"{SHOTS[s]['f']:04d}.png"


def mask_path(s, arm="held"):
    return OUT / "masks" / (f"{s}_hands{int(HANDS_H * 100)}.png" if arm == "held" else f"{s}_{arm}.png")


def job_mask():
    import cv2
    for s, S in SHOTS.items():
        C = np.load(ROOT / f"renders/m5/cameras/{s}/camera.npz")
        i = [int(x) for x in C["frames"]].index(S["f"])
        M = np.linalg.inv(np.asarray(C["matrix_world"][i], float))
        J = np.load(ROOT / f"renders/m3/dance/{S['joints']}/joints.npz")
        fr = [int(x) for x in J["frames"]]
        k = fr.index(int(round(float(C["rig_frames"][i])))) if int(round(float(C["rig_frames"][i]))) in fr else 0
        fx = float(C["lens"]) / float(C["sensor_width"]) * W
        m = np.zeros((H, W), np.uint8)
        for ln, ls, fn, fs in S["pairs"]:
            q = np.concatenate([np.asarray(J["kp_" + n])[k][LH if sd == "Left" else RH, :3] for n, sd in ((ln, ls), (fn, fs))])
            p = np.c_[q, np.ones(len(q))] @ M.T
            xy = np.c_[W / 2 + fx * p[:, 0] / -p[:, 2], H / 2 - fx * p[:, 1] / -p[:, 2]].astype(np.float32)
            cv2.fillConvexPoly(m, cv2.convexHull(xy).astype(np.int32), 255)
        m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * GROW + 1, 2 * GROW + 1)))
        a = cv2.GaussianBlur(m, (0, 0), FEATHER).astype(np.float32) / 255
        out = 1.0 - a * (1.0 - HANDS_H)
        mask_path(s).parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray((out * 255 + 0.5).astype(np.uint8)).convert("RGB").save(mask_path(s))
        m2 = np.zeros((H, W), np.uint8)          # (round 2: the hands and a third of each forearm)
        for ln, ls, fn, fs in S["pairs"]:
            q = []
            for n, sd in ((ln, ls), (fn, fs)):
                K = np.asarray(J["kp_" + n])[k][:, :3]
                q += [K[LH if sd == "Left" else RH], (K[WRIST[sd]] + (K[ELBOW[sd]] - K[WRIST[sd]]) / 3)[None]]
            q = np.concatenate(q)
            p = np.c_[q, np.ones(len(q))] @ M.T
            xy = np.c_[W / 2 + fx * p[:, 0] / -p[:, 2], H / 2 - fx * p[:, 1] / -p[:, 2]].astype(np.float32)
            cv2.fillConvexPoly(m2, cv2.convexHull(xy).astype(np.int32), 255)
        m2 = cv2.dilate(m2, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
        a2 = cv2.GaussianBlur(m2, (0, 0), 10).astype(np.float32) / 255
        far = 0.0 if s == "S9.8" else 1.0
        for arm, h in ARMS2.items():
            Image.fromarray(((far + a2 * (h - far)) * 255 + 0.5).astype(np.uint8)).convert("RGB").save(mask_path(s, arm))
        ys, xs = np.where(m > 0)
        print("MASK", s, "rig frame", fr[k], "box", xs.min(), ys.min(), xs.max(), ys.max(), "share", round(float((m > 0).mean()), 4))


def out_path(s, arm, seed):
    return GEN / f"{s}_{arm}_s{seed}.png"


def job_keys(dry, second=False):
    GEN.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    if not LK.PROMPT_LOG.exists() and not dry:
        LK.PROMPT_LOG.write_text("# M5 merge test: prompts and seeds\n\nVerbatim, in the order queued (scripts/m5/mergetest.py). Models and settings: "
                                 "config/m4_look.json `models`; the graph is scripts/m4_look.py's flux_graph.\n")
    refs = LK.refs_for(dry)
    for seed in (SEEDS[:1] if second else SEEDS):
        for s, S in SHOTS.items():
            r0 = LK.up(src(s), f"m5mt_{s}_{S['f']:04d}.png", dry)
            for arm in (ARMS2 if second else ("plain", "held")):
                mk = LK.up(mask_path(s, arm), f"m5mt_{s}_{arm}.png", dry) if arm != "plain" else None
                g = LK.flux_graph(S["prompt"], seed, W, H, refs=refs if S["refs"] else (), init=r0, denoise=DENOISE, mask=mk,
                                  prefix=f"m5/mergetest_{s}_{arm}")
                LK.take("m5mt_keys", g, out_path(s, arm, seed), {
                    "seed": seed, "prompt": S["prompt"], "shot": s, "frame": S["f"], "arm": arm, "denoise": DENOISE,
                    "init": str(src(s).relative_to(ROOT)), "refs": ["follow_ref_s42", "follow_face_s41"] if S["refs"] else [],
                    "hands_h": {"held": HANDS_H, **ARMS2}.get(arm)}, dry)


def job_sheet():
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    for s, S in SHOTS.items():
        pics = [("Blender", src(s))] + [(f"{a}, seed {q}", out_path(s, a, q)) for a in ("plain", "held", *ARMS2) for q in SEEDS]
        pics = [(n, p) for n, p in pics if p.exists()]
        x0, y0, x1, y1 = S["crop"]
        cw = 640
        ch = round(cw * (y1 - y0) / (x1 - x0))
        fh = round(cw * H / W)
        for lift in (1.0, 2.0):
            im = Image.new("RGB", (cw * len(pics), fh + ch))
            for i, (n, p) in enumerate(pics):
                a = Image.open(p).convert("RGB")
                b = [a.resize((cw, fh), Image.LANCZOS), a.crop(S["crop"]).resize((cw, ch), Image.LANCZOS)]
                if lift != 1.0:
                    b = [Image.fromarray(np.clip(np.asarray(q).astype(float) * lift, 0, 255).astype(np.uint8)) for q in b]
                ImageDraw.Draw(b[0]).text((8, 6), n, font=font, fill=(255, 255, 0))
                im.paste(b[0], (i * cw, 0))
                im.paste(b[1], (i * cw, fh))
            im.save(OUT / f"{s}_sheet{'_x2' if lift != 1 else ''}.png")


if __name__ == "__main__":
    j = sys.argv[1]
    {"mask": job_mask, "keys": lambda: job_keys("--dry-run" in sys.argv, "--round2" in sys.argv), "sheet": job_sheet}[j]()
