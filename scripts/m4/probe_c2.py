"""M4 packed floor, part C2 (decisions 55): FLUX.2 [dev] as an editor on a few of part C's tiles (frame 1720, the
2x Blender renders of wide_entrance and balcony_28). The Blender tile goes in as a reference image (image 1, at the
tile's run size; her references as images 2 and 3 in her tile), with an instruction to make it a photograph of the
same people:
- V1: drawn from empty noise (EmptyFlux2LatentImage at the run size, full denoise)
- V2: the same reference and instruction, plus the render's own latent as the start at denoise 0.75 (no map)
- V1L: V1 with a lighter instruction ("make it look like a photograph, change nothing else")
Jobs:
- pick: the tiles per camera (crowd.probe_c2.picks: nearest faces, a middle group, a far group, the main couple,
  a mixed-role couple, dark-skinned people) from part C's tile set and assignment -> probe_c2/tiles.json
- gen --variant V1|V2|V1L: every picked tile x crowd.probe_c2 seeds
- measure: per tile x variant x seed: each assigned person's placement (the shift of their region by phase
  correlation of gradients, and the distance from their matte's edge to the nearest edge in the output), the skin
  check on their face (shifted by that placement), -> probe_c2/measure.json
- sheets: per tile, the Blender tile beside every output at full run size; per camera, 2x crops of faces and hands
-> review/m4_probe_c2_*.jpg
Usage: .venv/bin/python -I scripts/m4/probe_c2.py pick|gen|measure|sheets [--variant V1] [--dry-run]
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "m4"))
import m4_look as LK  # noqa: E402
import probe_c as PC  # noqa: E402

CFG = LK.CFG
TK = CFG["crowd"]["take"]
Q = CFG["crowd"]["probe_c2"]
PD = ROOT / "renders" / "m4" / "crowd" / "probe_c2"
GEN = LK.GEN / "probe_c2"
SEEDS = json.loads((ROOT / "config" / "seeds.json").read_text())["m4_probe_c2"]


# ---------------------------------------------------------------- tiles

def assignment(name):
    I, M = PC.ids(name, 2)
    PJ = json.loads((PC.PD / name / "people.json").read_text())
    P_ = {int(k): v for k, v in PJ["people"].items()}
    couples = [{**c, "codes": [int(x) if x is not None else None for x in c["codes"]]} for c in PJ["couples"]]
    tiles = PC.tile_grid()
    asg, _ = PC.assign(I, P_, couples, tiles, PC.P["tiles"]["margin_px"])
    return I, M, P_, couples, tiles, asg


def job_pick(a):
    """Per camera, the small tiles that hold: the nearest faces, a middle-distance group, a far group, the main couple,
    a mixed-role couple, dark-skinned people (each the best by its rule, repeats dropped)."""
    out = {}
    for name in Q["cameras"]:
        I, M, P_, couples, tiles, asg = assignment(name)
        S_, MS = PC.ids(name, 2, "skin")
        fr = MS["frames"][str(PC.FR)]
        head = {int(k): v[6] for k, v in fr.items() if not k.endswith("_arms") and len(v) >= 7}
        small = sorted({i for i in asg.values() if tiles[i]["kind"] == "small"})
        per = {i: [p for p, t in asg.items() if t == i] for i in small}
        inv = {v["who"]: k for k, v in P_.items()}
        her = asg.get(inv.get(PC.MAIN[0]))
        heads = lambda i: [head.get(p, 0) for p in per[i] if head.get(p, 0) > 0]
        allh = [h for i in small for h in heads(i)]
        med = float(np.median(allh)) if allh else 0
        picks = {}
        cand = [i for i in small if i != her and heads(i)]
        picks["nearest faces"] = max(cand, key=lambda i: max(heads(i)))
        picks["middle group"] = min([i for i in cand if len(per[i]) >= 3], key=lambda i: abs(np.median(heads(i)) - med))
        picks["far group"] = min([i for i in cand if len(per[i]) >= 4], key=lambda i: np.median(heads(i)))
        picks["main couple"] = her
        mixed = [i for i in small for c in couples if c["pattern"] != "MW" and any(x in per[i] for x in c["codes"] if x)]
        pref = [i for i in mixed if any(P_[p]["who"].split(":")[0] in ("C0", "E04a") for p in per[i])]
        picks["mixed-role couple"] = (pref or mixed or [None])[0]
        dark = lambda i: sum(1 for p in per[i] if P_[p]["skin"] == "dark brown" and head.get(p, 0) > 0)
        pref = [i for i in small if inv.get("E02a:follow") in per[i]]
        picks["dark-skinned people"] = (pref or [max(small, key=dark)])[0]
        seen, rows = set(), []
        for why, i in picks.items():
            if i is None:
                continue
            if i in seen:
                next(r for r in rows if r["tile"] == i)["why"].append(why)
                continue
            seen.add(i)
            rows.append({"tile": i, "why": [why], "box": tiles[i]["box"], "run": tiles[i]["run"], "her": i == her,
                         "people": [P_[p]["who"] for p in per[i]]})
        out[name] = rows
        print(name, [(r["tile"], r["why"], len(r["people"])) for r in rows])
    PD.mkdir(parents=True, exist_ok=True)
    (PD / "tiles.json").write_text(json.dumps(out, indent=1))


def tile_people_text(name, tile):
    """Part C's per-person words for the tile's assigned people (couples with their roles)."""
    I, M, P_, couples, tiles, asg = assignment(name)
    mine = [p for p, t in asg.items() if t == tile]
    full = PC.tile_prompt(mine, P_, couples, False)
    i = full.find("In this section: ")
    j = full.find(". ", i)
    return full[i + len("In this section: "):j] if i >= 0 else ""


def her_text():
    return PC.her_line().replace("images 1 and 2", "images 2 and 3")


def prompt_for(name, tile, her, variant):
    T = Q["prompts"]["light" if variant == "V1L" else "edit"]
    people = tile_people_text(name, tile)
    text = T.replace("{people}", people).replace("{her}", (her_text() + " ") if her else "")
    return LK.fill(text, "2015", "lead2")


def edit_graph(prompt, seed, R, image1, extra_refs, init=None, denoise=1.0, prefix="m4/probe_c2"):
    """FLUX.2 [dev] in edit mode: the text, guidance, image 1 (the Blender tile) as a reference latent at its own
    size, any further references (scaled to about 1 MP, as m4_look.flux_graph), then the picture from empty noise
    (or from `init`'s latent at `denoise`)."""
    M = CFG["models"]["flux"]
    g = LK.G()
    unet = g.add("UNETLoader", unet_name=M["unet"], weight_dtype="default")
    clip = g.add("CLIPLoader", clip_name=M["clip"], type="flux2", device="default")
    vae = g.add("VAELoader", vae_name=M["vae"])
    cond = g.add("CLIPTextEncode", text=prompt, clip=LK.G.o(clip))
    cond = g.add("FluxGuidance", conditioning=LK.G.o(cond), guidance=M["guidance"])
    li = g.add("LoadImage", image=image1)
    enc = g.add("VAEEncode", pixels=LK.G.o(li), vae=LK.G.o(vae))
    cond = g.add("ReferenceLatent", conditioning=LK.G.o(cond), latent=LK.G.o(enc))
    for r in extra_refs:
        lr = g.add("LoadImage", image=r)
        sc = g.add("ImageScaleToTotalPixels", image=LK.G.o(lr), upscale_method="area", megapixels=1.0, resolution_steps=1)
        er = g.add("VAEEncode", pixels=LK.G.o(sc), vae=LK.G.o(vae))
        cond = g.add("ReferenceLatent", conditioning=LK.G.o(cond), latent=LK.G.o(er))
    sig = g.add("Flux2Scheduler", steps=M["steps"], width=R, height=R)
    if init:
        lat = LK.G.o(g.add("VAEEncode", pixels=LK.G.o(g.add("LoadImage", image=init)), vae=LK.G.o(vae)))
        sigmas = LK.G.o(g.add("SplitSigmasDenoise", sigmas=LK.G.o(sig), denoise=denoise), 1)
    else:
        lat = LK.G.o(g.add("EmptyFlux2LatentImage", width=R, height=R, batch_size=1))
        sigmas = LK.G.o(sig)
    guider = g.add("BasicGuider", model=LK.G.o(unet), conditioning=LK.G.o(cond))
    s = g.add("SamplerCustomAdvanced", noise=LK.G.o(g.add("RandomNoise", noise_seed=seed)), guider=LK.G.o(guider),
              sampler=LK.G.o(g.add("KSamplerSelect", sampler_name=M["sampler"])), sigmas=sigmas, latent_image=lat)
    dec = g.add("VAEDecode", samples=LK.G.o(s), vae=LK.G.o(vae))
    g.add("SaveImage", images=LK.G.o(dec), filename_prefix=prefix)
    return g.g


def tile_in(name, tile):
    return PC.GEN / "tiles" / name / "tiles_b75" / f"in_{tile:02d}.png"


def out_path(name, tile, variant, seed):
    return GEN / name / f"t{tile:02d}_{variant}_s{seed}.png"


def job_gen(a):
    T = json.loads((PD / "tiles.json").read_text())
    refs = LK.refs_for(a.dry_run)
    v = a.variant
    for name in Q["cameras"]:
        if a.camera and name != a.camera:
            continue
        for row in T[name]:
            if a.tiles and str(row["tile"]) not in a.tiles.split(","):
                continue
            i, R = row["tile"], row["run"]
            src = tile_in(name, i)
            up = LK.up(src, f"probe_c2_{name}_t{i:02d}.png", a.dry_run)
            prompt = prompt_for(name, i, row["her"], v)
            for seed in (SEEDS[:1] if a.one_seed else SEEDS):
                out = out_path(name, i, v, seed)
                out.parent.mkdir(parents=True, exist_ok=True)
                kw = {"init": up, "denoise": Q["v2_denoise"]} if v == "V2" else {}
                g = edit_graph(prompt, seed, R, up, refs if row["her"] else (), prefix=f"m4/probe_c2_{name}_{v}", **kw)
                LK.take("probe_c2_edit", g, out, {"seed": seed, "prompt": prompt, "variant": v, "camera": name,
                                                   "frame": PC.FR, "tile": i, "tile_box_2x": row["box"], "run_px": R,
                                                   "image1": str(src.relative_to(ROOT)),
                                                   "refs": ["blender_tile"] + (["follow_ref", "follow_face"][:len(refs)]
                                                                               if row["her"] else []),
                                                   "latent": ("render, denoise %.2f, no map" % Q["v2_denoise"]) if v == "V2"
                                                   else "empty, full denoise", "why": row["why"]}, a.dry_run)


# ---------------------------------------------------------------- measures

def tile_maps(name, row):
    """The tile's whole-person and skin ID maps and its people's heads, at the run size."""
    from PIL import Image
    x0, y0, x1, y1 = row["box"]
    R = row["run"]
    k = R / (x1 - x0)
    I, M = PC.ids(name, 2)
    S_, MS = PC.ids(name, 2, "skin")
    rs = lambda A: np.asarray(Image.fromarray(A[y0:y1, x0:x1].astype(np.int32)).resize((R, R), Image.NEAREST))
    fr = MS["frames"][str(PC.FR)]
    heads = {int(c): ((v[4] - x0) * k, (v[5] - y0) * k, v[6] * k) for c, v in fr.items()
             if not c.endswith("_arms") and len(v) >= 7}
    return rs(I), rs(S_), M, heads


def job_measure(a):
    import cv2
    from PIL import Image
    T = json.loads((PD / "tiles.json").read_text())
    SK = TK["skincheck"]
    lab = lambda x: cv2.cvtColor(x.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    Y = lambda L: ((L + 16) / 116) ** 3 if L > 8 else L / 903.3
    res = {}
    for name in Q["cameras"]:
        for row in T[name]:
            i, R = row["tile"], row["run"]
            bl = np.asarray(Image.open(tile_in(name, i)).convert("RGB"))
            I, S_, M, heads = tile_maps(name, row)
            who = {int(c): v["who"] for c, v in M["codes"].items()}
            dark = {int(c): "darkskinned" in v.get("desc", {}).get("skin_tex", "") for c, v in M["codes"].items()}
            gb = cv2.GaussianBlur(cv2.cvtColor(bl, cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 1.5)
            gxb = np.hypot(cv2.Sobel(gb, cv2.CV_32F, 1, 0), cv2.Sobel(gb, cv2.CV_32F, 0, 1))
            Lb = lab(bl)
            for v in ("V1", "V2", "V1L"):
                for seed in SEEDS:
                    p = out_path(name, i, v, seed)
                    if not p.exists():
                        continue
                    gen = np.asarray(Image.open(p).convert("RGB").resize((R, R), Image.LANCZOS))
                    gg = cv2.GaussianBlur(cv2.cvtColor(gen, cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 1.5)
                    gxg = np.hypot(cv2.Sobel(gg, cv2.CV_32F, 1, 0), cv2.Sobel(gg, cv2.CV_32F, 0, 1))
                    edges = cv2.Canny(gg.astype(np.uint8), 20, 60) > 0
                    dist = cv2.distanceTransform((~edges).astype(np.uint8), cv2.DIST_L2, 3)
                    Lg = lab(gen)
                    people = []
                    for code in np.unique(I):
                        if code in (0, PC.U.ROOM_CODE):
                            continue
                        m = I == code
                        if m.sum() < 400:
                            continue
                        ys, xs = np.nonzero(m)
                        pad = 24
                        bx = (max(0, xs.min() - pad), max(0, ys.min() - pad), min(R, xs.max() + pad), min(R, ys.max() + pad))
                        win = cv2.createHanningWindow((bx[2] - bx[0], bx[3] - bx[1]), cv2.CV_32F)
                        (dx, dy), resp = cv2.phaseCorrelate(gxb[bx[1]:bx[3], bx[0]:bx[2]], gxg[bx[1]:bx[3], bx[0]:bx[2]], win)
                        bd = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
                        ed = float(np.median(dist[bd]))
                        row_p = {"who": who.get(int(code), str(code)), "px": int(ys.max() - ys.min()),
                                 "shift_px": round(float(np.hypot(dx, dy)), 1), "dx": round(float(dx), 1),
                                 "dy": round(float(dy), 1), "corr": round(float(resp), 2), "edge_px": round(ed, 1),
                                 "dark": dark.get(int(code), False)}
                        h = heads.get(int(code))
                        fm = (S_ == code)
                        if h is not None:
                            yy, xx = np.ogrid[0:R, 0:R]
                            fm = fm & ((xx - h[0]) ** 2 + (yy - h[1]) ** 2 <= h[2] ** 2)
                        fm = cv2.erode(fm.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
                        if fm.sum() >= SK["min_face_px"]:
                            sh = np.float32([[1, 0, dx], [0, 1, dy]])
                            fm2 = cv2.warpAffine(fm.astype(np.uint8), sh, (R, R), flags=cv2.INTER_NEAREST) > 0
                            lb, lt = float(np.median(Lb[fm][:, 0])), float(np.median(Lg[fm2][:, 0])) if fm2.sum() else float("nan")
                            row_p.update({"face_px": int(fm.sum()), "L_b": round(lb, 1), "L_t": round(lt, 1),
                                          "stops": float(np.log2((Y(lt) + SK["eps"]) / (Y(lb) + SK["eps"])))})
                        people.append(row_p)
                    faces = [r for r in people if "stops" in r]
                    if faces:
                        o_s = float(np.median([r["stops"] for r in faces]))
                        o_l = float(np.median([r["L_t"] - r["L_b"] for r in faces]))
                        for r in faces:
                            r["rel"] = round(r["stops"] - o_s, 2)
                            r["dL_rel"] = round(r["L_t"] - r["L_b"] - o_l, 1)
                            r["stops"] = round(r["stops"], 2)
                            r["flag"] = abs(r["rel"]) >= SK["median_stops"] and abs(r["dL_rel"]) >= SK["dL"]
                    # a shift is only a measurement where the correlation found the person (a clear peak, and
                    # within the window); otherwise the person is counted as not found in place
                    for r in people:
                        r["found"] = r["corr"] >= Q["min_corr"] and r["shift_px"] <= Q["max_shift_px"]
                    sh_ = [r["shift_px"] for r in people if r["found"]]
                    res[f"{name}/t{i:02d}/{v}/s{seed}"] = {
                        "people": people, "median_shift_px": round(float(np.median(sh_)), 1) if sh_ else None,
                        "max_shift_px": round(float(max(sh_)), 1) if sh_ else None,
                        "median_edge_px": round(float(np.median([r["edge_px"] for r in people])), 1) if people else None,
                        "skin_flagged": [r["who"] for r in faces if r.get("flag")],
                        "not_found": [r["who"] for r in people if not r["found"]],
                        "within_4px": sum(1 for r in people if r["found"] and r["shift_px"] <= 4), "measured": len(people)}
                    print(f"{name} t{i:02d} {v} s{seed}: {res[f'{name}/t{i:02d}/{v}/s{seed}']['within_4px']}/{len(people)} within 4 px, "
                          f"{len(res[f'{name}/t{i:02d}/{v}/s{seed}']['not_found'])} not found; shift median {res[f'{name}/t{i:02d}/{v}/s{seed}']['median_shift_px']} "
                          f"max {res[f'{name}/t{i:02d}/{v}/s{seed}']['max_shift_px']}, edge {res[f'{name}/t{i:02d}/{v}/s{seed}']['median_edge_px']}, "
                          f"skin flagged {res[f'{name}/t{i:02d}/{v}/s{seed}']['skin_flagged']}")
    (PD / "measure.json").write_text(json.dumps(res, indent=1))


def job_sheets(a):
    """Per tile: the Blender tile and every output at full run size, labelled with placement and skin. Per camera:
    2x crops of every measured face and of the hands in the tiles (Blender | each output)."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 28)
    fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    T = json.loads((PD / "tiles.json").read_text())
    MR = json.loads((PD / "measure.json").read_text()) if (PD / "measure.json").exists() else {}
    for name in Q["cameras"]:
        crops = []
        for row in T[name]:
            i, R = row["tile"], row["run"]
            outs = [(v, s, out_path(name, i, v, s)) for v in ("V1", "V2", "V1L") for s in SEEDS if out_path(name, i, v, s).exists()]
            cols = 3
            rows_n = (len(outs) + 1 + cols - 1) // cols
            sh = Image.new("RGB", (cols * R, rows_n * (R + 40)), (12, 12, 12))
            d = ImageDraw.Draw(sh)
            ims = [("Blender tile " + ", ".join(row["why"]), Image.open(tile_in(name, i)).convert("RGB"))]
            for v, s, p in outs:
                m = MR.get(f"{name}/t{i:02d}/{v}/s{s}", {})
                lab_ = f"{v} s{s}: shift {m.get('median_shift_px')} (max {m.get('max_shift_px')}) px, edge {m.get('median_edge_px')} px" + \
                       (f", skin flags {m['skin_flagged']}" if m.get("skin_flagged") else "")
                ims.append((lab_, Image.open(p).convert("RGB").resize((R, R), Image.LANCZOS)))
            for j, (lab_, im) in enumerate(ims):
                x, y = (j % cols) * R, (j // cols) * (R + 40)
                sh.paste(im, (x, y + 40))
                d.text((x + 6, y + 4), lab_, fill=(255, 225, 120), font=font)
            p = ROOT / "review" / f"m4_probe_c2_{name}_t{i:02d}.jpg"
            sh.save(p, quality=86)
            print("->", p.relative_to(ROOT))
            # faces (2x) for the crop sheet
            I, S_, M, heads = tile_maps(name, row)
            for code, (hx, hy, hr) in heads.items():
                dk_ = "darkskinned" in M["codes"].get(str(code), {}).get("desc", {}).get("skin_tex", "")
                if not (S_ == code).any() or hr < (6 if dk_ else 12):        # every dark-skinned face; the rest if near
                    continue
                h = max(24, 2.4 * hr)
                if not (h <= hx <= R - h and h <= hy <= R - h):
                    continue
                bx = (int(hx - h), int(hy - h), int(hx + h), int(hy + h))
                tiles_ = [ims[0][1].crop(bx)] + [im.crop(bx) for _, im in ims[1:]]
                dk = "darkskinned" in M["codes"][str(code)].get("desc", {}).get("skin_tex", "")
                flags = []
                for v, s, _ in outs:
                    m = MR.get(f"{name}/t{i:02d}/{v}/s{s}", {})
                    r = next((r for r in m.get("people", []) if r["who"] == M["codes"][str(code)]["who"]), {})
                    flags.append(f"{v} s{s}: {r.get('rel', '-')}/{r.get('dL_rel', '-')}" + (" !" if r.get("flag") else ""))
                crops.append((f"t{i:02d} {M['codes'][str(code)]['who']}{' (dark)' if dk else ''}", tiles_, flags))
        if not crops:
            continue
        TT = 150
        n = max(len(c[1]) for c in crops)
        sh = Image.new("RGB", (190 + n * TT, len(crops) * (TT + 4)), (12, 12, 12))
        d = ImageDraw.Draw(sh)
        heads_ = ["Blender"] + [f"{v} s{s}" for v in ("V1", "V2", "V1L") for s in SEEDS]
        for j, (lab_, tl, flags) in enumerate(crops):
            y = j * (TT + 4)
            d.text((2, y + 2), lab_[:30], fill=(220, 220, 220), font=fs)
            for c, t in enumerate(tl):
                sh.paste(t.resize((TT - 2, TT - 2), Image.LANCZOS), (190 + c * TT, y))
                if c and c - 1 < len(flags):
                    d.text((190 + c * TT + 2, y + TT - 16), flags[c - 1], fill=(255, 255, 0), font=fs)
        p = ROOT / "review" / f"m4_probe_c2_{name}_faces.jpg"
        sh.save(p, quality=88)
        print("->", p.relative_to(ROOT))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job", choices=["pick", "gen", "measure", "sheets"])
    ap.add_argument("--variant", default="V1", choices=["V1", "V2", "V1L"])
    ap.add_argument("--tiles", default="", help="gen: only these tile numbers")
    ap.add_argument("--one-seed", action="store_true")
    ap.add_argument("--camera", default="")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    {"pick": job_pick, "gen": job_gen, "measure": job_measure, "sheets": job_sheets}[a.job](a)


if __name__ == "__main__":
    main()
