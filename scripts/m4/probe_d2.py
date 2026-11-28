"""M4 packed floor, part D2 (decisions 58): part D's controlled FLUX.2 [dev] with colour tied to place. The colour
source is the 2x Blender tile (part C's tile input: final_2x cropped and scaled to the run size) low-passed with a
Gaussian of crowd.probe_d2.sigmas px at the run size, so faces, hair and clothes become patches of their own colour
with no CG detail (blur/<camera>_t<NN>_g<sigma>.png).
- E1<ctrl>d<denoise>g<sigma>: the blurred tile as the init latent at denoise (no map), under D2's depth control (ctrl D)
  or D4's pose then depth (ctrl P), at part D's strength
- E2g<sigma>: from empty noise, the blurred tile as a control image (the union model's tile mode) at
  crowd.probe_d2.tile_strength, chained with depth at part D's strength
The prompt: part D's, the light described as the hall's own (crowd.probe_d2.prompt).
Measures and sheets: part D's (probe_d.py measure / people with PROBE_D_GEN=probe_d2), plus `light` here (the tile's
median L* and b* against the Blender tile's) and `sheets` here (each tile: Blender, the blurred source, part D's D2
and D4 at seed 55, every output; dark-skinned faces by eye).
Usage: .venv/bin/python -I scripts/m4/probe_d2.py blur|gen|light|sheets [--variant E1Dd85g18] [--tiles wide_entrance:12]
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
os.environ.setdefault("PROBE_D_GEN", "probe_d2")
import m4_look as LK  # noqa: E402
import probe_c2 as C2  # noqa: E402
import probe_d as PD_  # noqa: E402

CFG = LK.CFG
Q = CFG["crowd"]["probe_d2"]
QD = CFG["crowd"]["probe_d"]
OUT = ROOT / "renders" / "m4" / "crowd" / "probe_d2"
GEN = LK.GEN / "probe_d2"
SEEDS = json.loads((ROOT / "config" / "seeds.json").read_text())["m4_probe_d2"]


def rows(spec):
    T = PD_.tiles()
    out = []
    for item in spec.split(","):
        name, t = item.split(":")
        out.append((name, next(r for r in T[name] if r["tile"] == int(t))))
    return out


def blur_path(name, tile, g):
    return OUT / "blur" / f"{name}_t{tile:02d}_g{g}.png"


def job_blur(a):
    import cv2
    from PIL import Image
    for name, row in rows(a.tiles):
        src = np.asarray(Image.open(C2.tile_in(name, row["tile"])).convert("RGB")).astype(np.float32)
        for g in Q["sigmas"]:
            b = cv2.GaussianBlur(src, (0, 0), g)
            p = blur_path(name, row["tile"], g)
            p.parent.mkdir(parents=True, exist_ok=True)
            Image.fromarray(np.clip(b + 0.5, 0, 255).astype(np.uint8)).save(p)
            print("->", p.relative_to(ROOT))


def hall_init(name, row, g):
    """E1H (a diagnostic for the hall): the init with the hall's landmarks (part C's ID render's landmark code, grown
    and feathered) taken sharp from the Blender tile and the rest blurred, and a denoise map holding the landmarks at
    crowd.probe_d2.hall_map (1 elsewhere)."""
    import cv2
    from PIL import Image
    import probe_c as PC
    I, M = PC.ids(name, 2)
    It = PD_.tile_crop(I, row)
    m = (It == PC.U.ROOM_CODE).astype(np.uint8)
    m = cv2.dilate(m, np.ones((9, 9), np.uint8))
    a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 4)[..., None]
    sharp = np.asarray(Image.open(C2.tile_in(name, row["tile"])).convert("RGB")).astype(np.float32)
    blur = np.asarray(Image.open(blur_path(name, row["tile"], g)).convert("RGB")).astype(np.float32)
    init = sharp * a + blur * (1 - a)
    pi = OUT / "blur" / f"{name}_t{row['tile']:02d}_g{g}_hall.png"
    Image.fromarray(np.clip(init + 0.5, 0, 255).astype(np.uint8)).save(pi)
    mp = 1 - a[..., 0] * (1 - Q["hall_map"])
    pm = OUT / "blur" / f"{name}_t{row['tile']:02d}_hallmap.png"
    Image.fromarray((mp * 255 + 0.5).astype(np.uint8)).convert("RGB").save(pm)
    return pi, pm


def parse_variant(v):
    """E1Dd85g18 -> ('E1', 'D', 0.85, 18); E2g18 -> ('E2', None, None, 18); E1Hd92g18: E1 depth with the hall held."""
    if v.startswith("E1"):
        ctrl = v[2]
        d = int(v[4:6]) / 100
        g = int(v.split("g")[1])
        return "E1", ctrl, d, g
    return "E2", None, None, int(v.split("g")[1])


def prompt_for(name, row):
    I, M, P_, couples, tiles_, asg = C2.assignment(name)
    mine = [p for p, t in asg.items() if t == row["tile"]]
    import probe_c as PC
    full = PC.tile_prompt(mine, P_, couples, False)
    i = full.find("In this section: ")
    j = full.find(". ", i)
    people = full[i + len("In this section: "):j] if i >= 0 else ""
    her = (PC.her_line() + " ") if row["her"] else ""
    return LK.fill(Q["prompt"].replace("{people}", people).replace("{her}", her), "2015", "lead2")


def graph(prompt, seed, R, init, denoise, controls, refs=(), prefix="m4/probe_d2", mask=None):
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
    model = o(unet)
    if init:
        lat = o(g.add("VAEEncode", pixels=o(g.add("LoadImage", image=init)), vae=o(vae)))
        if mask:
            mk = g.add("ImageToMask", image=o(g.add("LoadImage", image=mask)), channel="red")
            lat = o(g.add("SetLatentNoiseMask", samples=lat, mask=o(mk)))
            model = o(g.add("DifferentialDiffusion", model=model))
        sigmas = o(g.add("SplitSigmasDenoise", sigmas=o(sig), denoise=denoise), 1)
    else:
        lat = o(g.add("EmptyFlux2LatentImage", width=R, height=R, batch_size=1))
        sigmas = o(sig)
    guider = g.add("BasicGuider", model=model, conditioning=o(cond))
    s = g.add("SamplerCustomAdvanced", noise=o(g.add("RandomNoise", noise_seed=seed)), guider=o(guider),
              sampler=o(g.add("KSamplerSelect", sampler_name=M["sampler"])), sigmas=sigmas, latent_image=lat)
    g.add("SaveImage", images=o(g.add("VAEDecode", samples=o(s), vae=o(vae))), filename_prefix=prefix)
    return g.g


def out_path(name, tile, variant, seed, st):
    return GEN / name / f"t{tile:02d}_{variant}_st{int(round(st * 100))}_s{seed}.png"


def job_gen(a):
    refs = LK.refs_for(a.dry_run)
    st = QD["strength"]
    seeds = SEEDS[:1] if a.one_seed else SEEDS
    for name, row in rows(a.tiles):
        i, R = row["tile"], row["run"]
        prompt = prompt_for(name, row)
        for v in a.variant.split(","):
            kind, ctrl, den, g = parse_variant(v)
            bp = blur_path(name, i, g)
            bimg = LK.up(bp, f"probe_d2_{bp.name}", a.dry_run)
            dep = PD_.ctrl_path(name, i, "depth")
            controls = []
            mask = None
            if kind == "E1" and ctrl == "H":
                pi, pm = hall_init(name, row, g)
                bp = pi
                bimg = LK.up(pi, f"probe_d2_{pi.name}", a.dry_run)
                mask = LK.up(pm, f"probe_d2_{pm.name}", a.dry_run)
            if kind == "E1":
                if ctrl == "P":
                    pp = PD_.ctrl_path(name, i, "pose")
                    controls.append((LK.up(pp, f"probe_d_{name}_{pp.name}", a.dry_run), st))
                controls.append((LK.up(dep, f"probe_d_{name}_{dep.name}", a.dry_run), st))
                init, d_ = bimg, den
            else:
                controls = [(bimg, Q["tile_strength"]), (LK.up(dep, f"probe_d_{name}_{dep.name}", a.dry_run), st)]
                init, d_ = None, 1.0
            for seed in seeds:
                out = out_path(name, i, v, seed, st)
                out.parent.mkdir(parents=True, exist_ok=True)
                gr = graph(prompt, seed, R, init, d_, controls, refs if row["her"] else (), prefix=f"m4/probe_d2_{name}_{v}",
                           mask=mask)
                LK.take("probe_d2_colour", gr, out, {
                    "seed": seed, "prompt": prompt, "variant": v, "camera": name, "frame": PD_.FR, "tile": i,
                    "tile_box_2x": row["box"], "run_px": R,
                    "colour_source": f"{C2.tile_in(name, i).relative_to(ROOT)} (final_2x's tile) Gaussian sigma {g} px",
                    "colour_image": str(bp.relative_to(ROOT)),
                    "init": str(bp.relative_to(ROOT)) if init else "empty", "denoise": d_,
                    "denoise_map": (f"the hall's landmarks at {Q['hall_map']}, 1 elsewhere" if mask else "none"),
                    "controls": ([["pose", st]] if ctrl == "P" else []) + ([["depth", st]] if kind == "E1" else
                                                                           [["tile (the blurred colour)", Q["tile_strength"]], ["depth", st]]),
                    "control_images": [str(PD_.ctrl_path(name, i, "pose").relative_to(ROOT))] * (ctrl == "P") +
                                      ([str(bp.relative_to(ROOT))] if kind == "E2" else []) + [str(dep.relative_to(ROOT))],
                    "controlnet": QD["controlnet"], "refs": (["follow_ref", "follow_face"][:len(refs)] if row["her"] else []),
                    "why": row["why"]}, a.dry_run)


def job_light(a):
    """The light: each output's median L* and b* (warmth) over the tile, beside the Blender tile's and part D's."""
    import cv2
    from PIL import Image
    lab = lambda p: cv2.cvtColor(np.asarray(Image.open(p).convert("RGB").resize((608, 608))).astype(np.float32) / 255,
                                 cv2.COLOR_RGB2LAB)
    res = {}
    for name, row in rows(a.tiles):
        i = row["tile"]
        items = [("Blender", C2.tile_in(name, i))]
        items += [(p.stem, p) for p in sorted((LK.GEN / "probe_d" / name).glob(f"t{i:02d}_D[24]_st75_s5[56].png"))]
        items += [(p.stem, p) for p in sorted((GEN / name).glob(f"t{i:02d}_*.png"))]
        for k, p in items:
            L = lab(p)
            res[f"{name}/t{i:02d}/{k}"] = {"L_median": round(float(np.median(L[..., 0])), 1),
                                           "L_p90": round(float(np.percentile(L[..., 0], 90)), 1),
                                           "b_median": round(float(np.median(L[..., 2])), 1)}
            print(f"{name} t{i:02d} {k:28s} L* median {res[f'{name}/t{i:02d}/{k}']['L_median']:5.1f} "
                  f"p90 {res[f'{name}/t{i:02d}/{k}']['L_p90']:5.1f}  b* {res[f'{name}/t{i:02d}/{k}']['b_median']:5.1f}")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "light.json").write_text(json.dumps(res, indent=1))


def job_sheets(a):
    """Per tile: Blender, its two blurred colour sources, part D's D2 and D4 (seed 55), then every D2 output, each
    at 608 px. Then each tile's dark-skinned faces (heads at least 9 px at the run size), Blender | part D D4 s55 |
    every output. Sheets over 2 MB go to renders/m4/crowd/probe_d2/sheets/."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    MR = json.loads((OUT / "measure.json").read_text()) if (OUT / "measure.json").exists() else {}
    PR = json.loads((OUT / "people.json").read_text()) if (OUT / "people.json").exists() else {}
    LT = json.loads((OUT / "light.json").read_text()) if (OUT / "light.json").exists() else {}

    def save(im, nm):
        p = ROOT / "review" / nm
        im.save(p, quality=82)
        if p.stat().st_size > 2_000_000:
            q = OUT / "sheets" / nm
            q.parent.mkdir(parents=True, exist_ok=True)
            p.replace(q)
            p = q
        print("->", p.relative_to(ROOT), f"{p.stat().st_size / 1e6:.1f} MB")

    for name, row in rows(a.tiles):
        i, R = row["tile"], row["run"]
        ims = [("Blender tile", Image.open(C2.tile_in(name, i)))]
        ims += [(f"colour source g{g}", Image.open(blur_path(name, i, g))) for g in Q["sigmas"]]
        for v in ("D2", "D4"):
            p = LK.GEN / "probe_d" / name / f"t{i:02d}_{v}_st75_s55.png"
            if p.exists():
                ims.append((f"part D {v} s55", Image.open(p)))
        for p in sorted((GEN / name).glob(f"t{i:02d}_*.png")):
            _, _, var, st, seed = PD_.parse(p)
            key = f"{name}/t{i:02d}/{var}/st{st}/s{seed}"
            m, pr, lt = MR.get(key, {}), PR.get(key, {}), LT.get(f"{name}/t{i:02d}/{p.stem}", {})
            faces = [r for r in m.get("people", []) if "rel" in r]
            lab_ = (f"{var} s{seed}: place {pr.get('in_place', '-')}/{pr.get('checked', '-')}, skin flags "
                    f"{len(m.get('skin_flagged', []))}/{len(faces)}, L* {lt.get('L_median', '-')}")
            ims.append((lab_, Image.open(p)))
        S = 608
        cols = 4
        nrow = (len(ims) + cols - 1) // cols
        sh = Image.new("RGB", (cols * S, nrow * (S + 22)), (12, 12, 12))
        d = ImageDraw.Draw(sh)
        for j, (lab_, im) in enumerate(ims):
            x, y = (j % cols) * S, (j // cols) * (S + 22)
            sh.paste(im.convert("RGB").resize((S, S), Image.LANCZOS), (x, y + 22))
            d.text((x + 4, y + 3), lab_[:80], fill=(255, 225, 120), font=font)
        save(sh, f"m4_probe_d2_{name}_t{i:02d}.jpg")
        # dark-skinned faces
        I, S_, M, heads = C2.tile_maps(name, row)
        gens = [("part D D4 s55", LK.GEN / "probe_d" / name / f"t{i:02d}_D4_st75_s55.png")]
        gens += [(PD_.parse(p)[2] + f" s{PD_.parse(p)[4]}", p) for p in sorted((GEN / name).glob(f"t{i:02d}_*.png"))]
        gims = [(lab_, Image.open(p).convert("RGB").resize((R, R), Image.LANCZOS)) for lab_, p in gens if Path(p).exists()]
        bl = Image.open(C2.tile_in(name, i)).convert("RGB")
        dark = []
        for code, (hx, hy, hr) in heads.items():
            c = M["codes"].get(str(code), {})
            if "darkskinned" not in c.get("desc", {}).get("skin_tex", "") or not (S_ == code).any() or hr < 9:
                continue
            h = max(26, 2.6 * hr)
            if h <= hx <= R - h and h <= hy <= R - h:
                dark.append((c["who"], (int(hx - h), int(hy - h), int(hx + h), int(hy + h))))
        if not dark:
            continue
        TT = 110
        sh = Image.new("RGB", (150 + (1 + len(gims)) * TT, 18 + len(dark) * (TT + 2)), (10, 10, 10))
        d = ImageDraw.Draw(sh)
        for c, (lab_, _) in enumerate([("Blender", None)] + gims):
            d.text((150 + c * TT + 2, 2), lab_[:16], fill=(255, 225, 120), font=fs)
        for j, (w, bx) in enumerate(dark):
            y = 18 + j * (TT + 2)
            d.text((2, y + 2), w, fill=(220, 220, 220), font=fs)
            for c, im in enumerate([bl] + [g for _, g in gims]):
                sh.paste(im.crop(bx).resize((TT, TT), Image.LANCZOS), (150 + c * TT, y))
        save(sh, f"m4_probe_d2_{name}_t{i:02d}_dark.jpg")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job", choices=["blur", "gen", "light", "sheets"])
    ap.add_argument("--tiles", default="wide_entrance:12,balcony_28:12,wide_entrance:7")
    ap.add_argument("--variant", default="E1Dd85g18")
    ap.add_argument("--one-seed", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    {"blur": job_blur, "gen": job_gen, "light": job_light, "sheets": job_sheets}[a.job](a)


if __name__ == "__main__":
    main()
