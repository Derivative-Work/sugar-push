"""M4 packed floor, part B (decisions 46): the S1.2 take's generated side, route (b) as decisions 42 has it, on the
Blender frames blender/m4_crowd_take.py rendered (renders/m4/crowd/take/).

- prep (CPU): the depth guide as an MP4 (guides/depth.mp4), and per keyframe the restyle's denoise map
  (masks/dmap_<frame>.png): 1 everywhere, crowd.take.dmap's values on the main couple and on the mixed-role couples
  tall enough in the frame (the masks Blender rendered, grown and feathered), so FLUX.2 keeps who they are.
- keys (GPU, FLUX.2 [dev]): the keyframes restyled as route (b)'s (config frames: denoise 0.6, the Follow's
  reference and face as images 1 and 2) with the take's own prompt (crowd.take.flux_prompt: a crowded social floor
  where women lead men and some couples are two women or two men) and the denoise map. Then the front key's composite:
  the Blender frame itself in the main couple's region (her facing the camera: FLUX can flip her), the restyle
  elsewhere.
- b (GPU, LTX-2.3): route (b) with the 2015 dial setting S2.2 used (guide 1.0, first and last frames 1.0, no
  attention mask), the IC-LoRA on the depth guide, the turn's two keys as image guides (front 0.6, back 0.8: S8.4's
  T3), the take's video prompt (crowd.take.video_prompt + the 2015 setting's line). Seeds: config/seeds.json m4_crowd.
- review (CPU): renders/m4/review/S1.2_crowd.mp4 (Blender's final look beside the take, the draft audio at the clip's
  song time), review/m4_crowd_take.jpg (Blender beside the take, evenly spaced frames), review/m4_crowd_take_roles.jpg
  (every mixed-role couple big enough to read, Blender beside the take, a few frames each).
Every prompt and seed goes verbatim to log/prompts/m4_look.md (scripts/m4_look.py take()).
- check (CPU): the hand and facing check on the take and on the Blender render as its control (job_check).
- takecheck (CPU): the joined hands, the hall's landmarks and her region, Blender | take, for a check by eye;
  compare: its worst score per couple against another take's; holdvideo: the 4 worst holds in motion beside it.
- canny (CPU): the canny-edge guide (decisions 48), crowd.take.guide "canny".
Usage: .venv/bin/python -I scripts/m4/crowd_take.py prep|keys|b|check|review [--seed 41] [--dry-run]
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
import m4_camera as MC  # noqa: E402
import crowd_layout as CL  # noqa: E402

CFG = LK.CFG
TK = CFG["crowd"]["take"]
# the take's directory (config crowd.take.dir; B4 on: take_b4); M4_TAKE_DIR overrides it (a check on an older floor)
TD = ROOT / "renders" / "m4" / "crowd" / (__import__("os").environ.get("M4_TAKE_DIR") or CFG["crowd"]["take"].get("dir", "take"))
SEEDS = LK.SEEDS["m4_crowd"]


def window():
    L = json.loads((TD / "layout.json").read_text())
    return L, L["window"]["chorus"]


def key_frames():
    _, fr = window()
    return {k: fr[0] + i for k, i in TK["keys"].items()}


# a variant of a take on the same seeds (decisions 51: b_s50p, the people round the floor in the keys' mask): a suffix
# on every name built from the seed (keys, take, checks); M4_TAKE_VARIANT, e.g. "p"
VAR = __import__("os").environ.get("M4_TAKE_VARIANT", "")


def key_path(which, seed, tag=""):
    return LK.GEN / "crowd_take" / f"S1.2c_{which}{tag}_s{seed}{VAR}.png"


def hand_centres(P):
    """A body's two hand centres from its exported points (COCO-18: the wrists 4, 7 and elbows 3, 6): the wrist carried
    on along the forearm by about half a hand (hand_check joins hands by their centres, within 12 cm)."""
    out = []
    for w, e in ((4, 3), (7, 6)):
        d = P[w] - P[e]
        out.append(P[w] + 0.08 * d / max(1e-6, np.linalg.norm(d)))
    return out


def joined(pa, pb, join_m):
    """The midpoints of every lead hand and follow hand whose centres are within join_m."""
    return [(ha + hb) / 2 for ha in hand_centres(pa) for hb in hand_centres(pb) if np.linalg.norm(ha - hb) < join_m]


def couple_pairs(names):
    """(lead, follow) body keys per couple: the crowd's by slot id, the class's as the layout pairs them (nearest
    partner at the layout's frame, crowd_layout.class_couples)."""
    out = []
    ids = sorted({n.split(":")[0] for n in names if not n.startswith("class:")})
    for cid in ids:
        if f"{cid}:lead" in names and f"{cid}:follow" in names:
            out.append((f"{cid}:lead", f"{cid}:follow"))
    kp, frames = CL.load_span(CFG["crowd"]["span"])
    for ld, fo in CL.class_couples(CFG["crowd"]["frame"], kp, frames):
        if f"class:{ld}" in names and f"class:{fo}" in names:
            out.append((f"class:{ld}", f"class:{fo}"))
    return out


def job_prep(a):
    from PIL import Image, ImageFilter
    L, fr = window()
    dd = TD / "guides" / "depth"
    miss = [f for f in fr if not (dd / f"{f:04d}.png").exists()]
    if miss:
        raise SystemExit(f"{len(miss)} depth frames missing (first {miss[0]}): run blender/m4_crowd_take.py --render")
    LK.enc(dd, fr[0], TD / "guides" / "depth.mp4")
    V = TK["dmap"]
    J = np.load(TD / "joints.npz")
    names = [str(x) for x in J["names"]]
    B = CL.BALL["cameras"][TK["camera"]]
    M = CL.cam_matrix(B)
    W, H = CFG["size"]
    LIMBS = [(1, 2), (1, 5), (2, 3), (3, 4), (5, 6), (6, 7), (1, 8), (8, 9), (9, 10), (1, 11), (11, 12), (12, 13), (0, 1)]
    for which, f in key_frames().items():
        k = f - fr[0]
        # every body on the floor (the class, the instructor, the crowd), from their built joints: thick limbs, the
        # torso, a head disc; FLUX at the keyframes' denoise redrew the whole crowd's layout where only the room was
        # protected (the v1 keys)
        import cv2
        ppl = np.zeros((H // 4, W // 4), np.uint8)
        for i in range(len(names)):
            px, z = MC.project(J[f"kp_{i}"][k][:18], M, B["lens"], (W, H))
            if (z[:14] <= 0.2).any():
                continue
            CL.draw(ppl, px, z, B["lens"], W, LIMBS)
            r_ = max(1, int(round(B["lens"] / 36 * W * 0.12 / z[0] / 4)))
            cv2.circle(ppl, tuple((px[0] / 4).astype(int)), r_, 1, -1)
        Image.fromarray(ppl * 255).resize((W, H), Image.BILINEAR).save(TD / "masks" / f"people_{f:04d}.png")
        # where Blender didn't render a group's mask (a key added after the render), its bodies from the joints
        L_ = json.loads((TD / "layout.json").read_text())
        groups = {"main": [f"class:{n}" for n in TK["couple"]],
                  "mixed": [f"{cid}:{r}" for cid, pat in L_["views"]["2015"]["patterns"].items() if pat != "MW"
                            for r in ("lead", "follow")]}
        for group, keys_ in groups.items():
            p = TD / "masks" / f"{group}_{f:04d}.png"
            if p.exists():
                continue
            g_ = np.zeros((H // 4, W // 4), np.uint8)
            for key_ in keys_:
                i = names.index(key_)
                px, z = MC.project(J[f"kp_{i}"][k][:18], M, B["lens"], (W, H))
                if (z[:14] <= 0.2).any():
                    continue
                if group == "mixed" and px[:14, 1].max() - px[:14, 1].min() < TK["mask_min_px"]:
                    continue
                CL.draw(g_, px, z, B["lens"], W, LIMBS)
                r_ = max(1, int(round(B["lens"] / 36 * W * 0.12 / z[0] / 4)))
                cv2.circle(g_, tuple((px[0] / 4).astype(int)), r_, 1, -1)
            a_ = np.zeros((H, W, 4), np.uint8)
            a_[..., 3] = np.asarray(Image.fromarray(g_ * 255).resize((W, H), Image.BILINEAR))
            Image.fromarray(a_, "RGBA").save(p)
        # every couple's joined hands (decisions 47): wrists within hands_join_m of a partner's, a disc at the midpoint
        hp = np.zeros((H, W), np.uint8)
        n_join = 0
        for lead_k, fol_k in couple_pairs(names):
            pa, pb = J[f"kp_{names.index(lead_k)}"][k], J[f"kp_{names.index(fol_k)}"][k]
            for mid in joined(pa, pb, V["hands_join_m"]):
                px, z = MC.project(mid[None], M, B["lens"], (W, H))
                if z[0] <= 0.2:
                    continue
                r_ = max(5, int(round(B["lens"] / 36 * W * V["hands_radius_m"] / z[0])))
                cv2.circle(hp, tuple(px[0].astype(int)), r_, 255, -1)
                n_join += 1
        Image.fromarray(hp).save(TD / "masks" / f"hands_{f:04d}.png")
        # the room's landmarks: a key added after the render takes the nearest rendered key's mask (a still camera)
        if not (TD / "masks" / f"room_{f:04d}.png").exists():
            have = sorted(int(q.stem.split("_")[1]) for q in (TD / "masks").glob("room_*.png"))
            if have:
                near = min(have, key=lambda g: abs(g - f))
                shutil.copy(TD / "masks" / f"room_{near:04d}.png", TD / "masks" / f"room_{f:04d}.png")
        # the people round the floor (decisions 51): the seated and standing figures, from their own masks (the
        # whole-person ID render, blender/m4_crowd_take.py --what people), when crowd.take.dmap has "around"
        if "around" in V:
            pid = TD / "people_ids" / f"{f:04d}.png"
            if not pid.exists():
                raise SystemExit(f"missing {pid}: run blender/m4_crowd_take.py --render --what people")
            ids_, Mi = skin_ids(f, sub="people_ids")
            room_ids = [int(i) for i, c in Mi["codes"].items() if c["who"].startswith("room:")]
            ar = np.isin(ids_, room_ids)
            Image.fromarray((ar * 255).astype(np.uint8)).save(TD / "masks" / f"around_{f:04d}.png")
            print(f"prep: around {which} {f}: {len(set(np.unique(ids_[ar])))} people round the floor, {int(ar.sum())} px")
        out = np.full((CFG["size"][1], CFG["size"][0]), V.get("rest", 1.0), np.float32)
        for group in ("people", "around", "room", "mixed", "main", "hands"):
            p = TD / "masks" / f"{group}_{f:04d}.png"
            if not p.exists() or group not in V:
                continue
            al = Image.open(p).convert("L") if group in ("people", "hands", "around") else Image.open(p).split()[-1]
            al = al.point(lambda v: 255 if v > 8 else 0).filter(ImageFilter.MaxFilter(V["grow_px"] * 2 + 1))
            al = al.filter(ImageFilter.GaussianBlur(V["feather_px"]))
            m = np.asarray(al, np.float32) / 255
            out = np.minimum(out, 1 - m * (1 - V[group]))
        Image.fromarray((out * 255 + 0.5).astype(np.uint8)).convert("RGB").save(TD / "masks" / f"dmap_{f:04d}.png")
        print(f"prep: dmap {which} {f}: min {out.min():.2f}, area under 1: {(out < 0.99).mean():.1%}, {n_join} joined hands")
    print(f"prep: depth.mp4, {len(fr)} frames")


def job_canny(a):
    """The canny-edge guide (decisions 48) from the Blender frames: the depth guide's edges (the figures' and arms'
    silhouettes against what's behind them) and the final frame's, its contrast evened out first (CLAHE: the crowd is
    dark on a dark floor) and blurred (so the pinstripes and floorboards don't edge), white on black.
    -> guides/canny/<frame>.png, guides/canny.mp4."""
    import cv2
    _, fr = window()
    C = TK["canny"]
    out = TD / "guides" / "canny"
    out.mkdir(parents=True, exist_ok=True)
    cl = cv2.createCLAHE(clipLimit=C["clahe_clip"], tileGridSize=(C["clahe_tiles"], C["clahe_tiles"]))
    share = []
    for f in fr:
        g = cv2.cvtColor(cv2.imread(str(TD / "final" / f"{f:04d}.png")), cv2.COLOR_BGR2GRAY)
        d = cv2.imread(str(TD / "guides" / "depth" / f"{f:04d}.png"), 0)
        e1 = cv2.Canny(cv2.GaussianBlur(d, (0, 0), C["depth_sigma"]), C["depth_low"], C["depth_high"], L2gradient=True)
        e2 = cv2.Canny(cv2.GaussianBlur(cl.apply(g), (0, 0), C["image_sigma"]), C["image_low"], C["image_high"],
                       L2gradient=True)
        e = np.maximum(e1, e2)
        share.append(float(e.mean() / 255))
        cv2.imwrite(str(out / f"{f:04d}.png"), cv2.cvtColor(e, cv2.COLOR_GRAY2BGR))
    LK.enc(out, fr[0], TD / "guides" / "canny.mp4")
    print(f"canny: {len(fr)} frames, edge pixels {min(share):.1%}-{max(share):.1%} -> guides/canny.mp4")


def flux_prompt():
    return LK.fill(TK["flux_prompt"], "2015", "lead2")


def video_prompt():
    st = LK.dial_setting(LK.YEAR_SETTING["2015"])
    return LK.fill(TK["video_prompt"], "2015", "lead2") + " " + st["prompt"]


def job_keys(a):
    refs = LK.refs_for(a.dry_run)
    seed = a.seed
    F = CFG["frames"]
    prompt = flux_prompt()
    only = set(a.only.split(",")) if a.only else None
    for which, f in key_frames().items():
        if only and which not in only:
            continue
        src = TD / "final" / f"{f:04d}.png"
        r0 = LK.up(src, f"m4_crowd_take_final_{f:04d}.png", a.dry_run)
        dmap = TD / "masks" / f"dmap_{f:04d}.png"
        rm = LK.up(dmap, f"m4_crowd_take_dmap_{f:04d}.png", a.dry_run)
        g = LK.flux_graph(prompt, seed, LK.W, LK.H, refs=refs, init=r0, denoise=F["denoise"], mask=rm,
                          prefix=f"m4/crowd_take_{which}")
        LK.take("crowd_keys", g, key_path(which, seed),
                {"seed": seed, "prompt": prompt, "shot": "S1.2c", "frame": f, "denoise": F["denoise"],
                 "init": str(src.relative_to(ROOT)), "refs": ["follow_ref", "follow_face"][:len(refs)],
                 "denoise_map": str(dmap.relative_to(ROOT)), "dmap_values": TK["dmap"]}, a.dry_run)
    if not a.dry_run:
        for which in TK.get("raw_keys", ["front"]):
            if (not only or which in only) and key_path(which, seed).exists():
                composite_raw(which, seed)


def composite_raw(which, seed):
    """A turn key: the restyle with the main couple's region taken back from the Blender frame (feathered)."""
    from PIL import Image, ImageFilter
    f = key_frames()[which]
    V = TK["dmap"]
    rs = Image.open(key_path(which, seed)).convert("RGB")
    bl = Image.open(TD / "final" / f"{f:04d}.png").convert("RGB")
    al = Image.open(TD / "masks" / f"main_{f:04d}.png").split()[-1]
    al = al.point(lambda v: 255 if v > 8 else 0).filter(ImageFilter.MaxFilter(V["grow_px"] * 2 + 1))
    al = al.filter(ImageFilter.GaussianBlur(V["feather_px"]))
    Image.composite(bl, rs, al).save(key_path(which, seed, "_raw"))
    print(f"{which} key: Blender in the main couple's region ->", key_path(which, seed, "_raw").relative_to(ROOT))


def job_b(a):
    _, fr = window()
    n = len(fr)
    seed = a.seed
    ks = a.keyseed or seed                     # the keyframes' seed (B3: b_s44's keys, so only the guide changes)
    st = LK.dial_setting(LK.YEAR_SETTING["2015"])
    # the first and last frames are the restyled keys as b_s44 had them (her raw region only in the mid keys)
    first = LK.up(key_path("first", ks), f"m4_crowd_take_first_s{ks}{VAR}.png", a.dry_run)
    last = LK.up(key_path("last", ks), f"m4_crowd_take_last_s{ks}{VAR}.png", a.dry_run)
    gname = TK.get("guide", "depth")
    guide = LK.up(TD / "guides" / f"{gname}.mp4", f"m4_crowd_take_{gname}.mp4", a.dry_run)
    mids = []
    for which in [w_ for w_ in TK["keys"] if w_ not in ("first", "last")]:
        src_tag = "_raw" if which in TK.get("raw_keys", ["front"]) else ""     # (all of b_s44's mid keys)
        p = key_path(which, ks, src_tag)
        mids.append((LK.up(p, f"m4_crowd_take_{which}{src_tag}_s{ks}{VAR}.png", a.dry_run), TK["keys"][which],
                     TK["mid_strength"][which]))
    prompt = video_prompt()
    S2 = TK.get("two_stage") if a.two_stage else None
    if S2:
        # every input reflected out to the two-stage canvas (pad rows top and bottom)
        pd = TD / "pad"
        pd.mkdir(exist_ok=True)
        gname = TK.get("guide", "depth")
        gdir = TD / "guides" / gname
        pgd = pd / gname
        pgd.mkdir(exist_ok=True)
        for f in fr:
            pad_img(gdir / f"{f:04d}.png", pgd / f"{f:04d}.png", S2["pad"])
        LK.enc(pgd, fr[0], pd / f"{gname}.mp4")
        guide = LK.up(pd / f"{gname}.mp4", f"m4_crowd_take_{gname}_pad.mp4", a.dry_run)

        def padded(which, tag):
            src = key_path(which, ks, tag)
            dst = pd / src.name.replace(".png", "_pad.png")
            pad_img(src, dst, S2["pad"])
            return LK.up(dst, dst.name, a.dry_run)

        first = padded("first", "")
        last = padded("last", "")
        mids = [(padded(w_, "_raw" if w_ in TK.get("raw_keys", ["front"]) else ""), TK["keys"][w_], TK["mid_strength"][w_])
                for w_ in TK["keys"] if w_ not in ("first", "last")]
    base_neg = CFG["negative"]
    if TK.get("negative_extra"):
        LK.CFG["negative"] = base_neg + ", " + TK["negative_extra"]
    if S2:
        g = ltx_graph_2stage(prompt, seed, n, first, guide, st["guide_strength"], last, st["last_frame"], mids,
                             "m4/crowd_take_b2s", S2)
    else:
        g = LK.ltx_graph(prompt, seed, n, first=first, first_strength=st["first_frame"], guide=guide,
                         guide_strength=st["guide_strength"], last=last, last_strength=st["last_frame"],
                         prefix="m4/crowd_take_b", mids=mids)
    LK.take("crowd_b", g, TD / f"b_s{seed}{VAR}.mp4",
            {"seed": seed, "prompt": prompt, "shot": "S1.2c", "frames": n, "fps": CFG["models"]["ltx_fps"],
             "dial": st, "guide": f"{gname} ({(TD / 'guides' / f'{gname}.mp4').relative_to(ROOT)})",
             "guide_settings": TK.get(gname) if gname != "depth" else TK.get("depth_knee"),
             "mids": [(m[1], m[2]) for m in mids],
             "keys": {k: str(key_path(k, ks, "_raw" if (k in TK.get("raw_keys", []) and k not in ("first", "last"))
                                       else "").relative_to(ROOT)) for k in TK["keys"]},
             "negative": LK.CFG["negative"], "two_stage": S2},
            a.dry_run)
    LK.CFG["negative"] = base_neg


def pad_img(src, dst, pad):
    """An image reflected out by pad rows top and bottom (the two-stage canvas: decisions 48)."""
    import cv2
    im = cv2.imread(str(src))
    cv2.imwrite(str(dst), cv2.copyMakeBorder(im, pad, pad, 0, 0, cv2.BORDER_REFLECT_101))


def ltx_graph_2stage(prompt, seed, n, first, guide, guide_strength, last, last_strength, mids, prefix, S2):
    """LTX-2.3 in two stages (decisions 48; Lightricks' LTX-2.3_T2V_I2V_Two_Stage_Distilled example's chain, rebuilt):
    stage 1 at half the canvas with the first frame in place, the IC-LoRA guide and the keys (our single-stage
    KSampler, 8 steps); the guides cropped; the latent doubled by the spatial upscaler (LTXVLatentUpsampler); stage 2 at
    the full canvas with the first frame, the guide and the keys added again, refined from sigma S2.sigmas[0]
    (SamplerCustomAdvanced, CFGGuider at 1, the example's last three sigmas); cropped back to 1280 x 704. The canvas is
    1280 x 768 (inputs reflected out 32 rows top and bottom): the union IC-LoRA's reference_downscale_factor 2 needs an
    even latent at half size, and 352 rows make 11 latent rows."""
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
    frames = o(g.add("GetVideoComponents", video=o(g.add("LoadVideo", file=guide))))
    first_img = o(g.add("LoadImage", image=first))
    last_img = o(g.add("LoadImage", image=last))
    mid_imgs = [(o(g.add("LoadImage", image=nm)), idx, st) for nm, idx, st in mids]

    def guided(p, ng, lat):
        lat = o(g.add("LTXVImgToVideoInplace", vae=vae, image=first_img, latent=lat, strength=1.0, bypass=False))
        ag = g.add("LTXVAddGuide", positive=p, negative=ng, vae=vae, latent=lat, image=frames, frame_idx=0,
                   strength=guide_strength, iclora_parameters=o(icp))
        p, ng, lat = o(ag, 0), o(ag, 1), o(ag, 2)
        for im, idx, st in mid_imgs:
            ag = g.add("LTXVAddGuide", positive=p, negative=ng, vae=vae, latent=lat, image=im, frame_idx=int(idx),
                       strength=float(st))
            p, ng, lat = o(ag, 0), o(ag, 1), o(ag, 2)
        ag = g.add("LTXVAddGuide", positive=p, negative=ng, vae=vae, latent=lat, image=last_img, frame_idx=-1,
                   strength=last_strength)
        return o(ag, 0), o(ag, 1), o(ag, 2)

    # stage 1: half size
    lat1 = o(g.add("EmptyLTXVLatentVideo", width=Wc // 2, height=Hc // 2, length=n, batch_size=1))
    p1, n1, lat1 = guided(o(cond, 0), o(cond, 1), lat1)
    avae = g.add("LTXVAudioVAELoader", ckpt_name=M["ckpt"])
    alat = g.add("LTXVEmptyLatentAudio", frames_number=n, frame_rate=int(fps), batch_size=1, audio_vae=o(avae))
    av1 = g.add("LTXVConcatAVLatent", video_latent=lat1, audio_latent=o(alat))
    ks1 = g.add("KSampler", model=model, seed=seed, steps=M["steps"], cfg=M["cfg"], sampler_name=M["sampler"],
                scheduler=M["scheduler"], positive=p1, negative=n1, latent_image=o(av1), denoise=1.0)
    sep1 = g.add("LTXVSeparateAVLatent", av_latent=o(ks1))
    crop1 = g.add("LTXVCropGuides", positive=p1, negative=n1, latent=o(sep1, 0))
    # the spatial upscaler
    um = g.add("LatentUpscaleModelLoader", model_name=S2["upscaler"])
    up_ = g.add("LTXVLatentUpsampler", samples=o(crop1, 2), upscale_model=o(um), vae=vae)
    # stage 2: the full canvas, guides again, refined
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
    cut = g.add("ImageCrop", image=o(dec), width=Wc, height=Hc - 2 * S2["pad"], x=0, y=S2["pad"])
    vid = g.add("CreateVideo", images=o(cut), fps=float(fps))
    g.add("SaveVideo", video=o(vid), filename_prefix=prefix, format="auto", codec="auto")
    return g.g


def frames_of(path, n):
    import cv2
    cap = cv2.VideoCapture(str(path))
    out = []
    for _ in range(n):
        ok, img = cap.read()
        if not ok:
            break
        out.append(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    cap.release()
    return out


def job_review(a):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
    L, fr = window()
    seed = a.seed
    take = TD / f"b_s{seed}{VAR}.mp4"
    tf = frames_of(take, len(fr))
    W, H = CFG["size"]
    # the review video: Blender's final look | the take, the draft audio from the clip's song time
    rv = ROOT / CFG["out"] / "review"
    rv.mkdir(parents=True, exist_ok=True)
    s0 = L["window"]["s0"]
    out = rv / f"S1.2_crowd{a.suffix}.mp4"          # (--suffix: a take that did not pass keeps its own name)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(CFG["fps"]), "-start_number", str(fr[0]),
                    "-i", str(TD / "final" / "%04d.png"), "-i", str(take), "-ss", f"{s0 / CFG['fps']:.4f}",
                    "-i", str(ROOT / "audio" / "track" / "sugar-push-draft.wav"),
                    "-filter_complex", "[0:v]scale=960:-2[a];[1:v]scale=960:-2[b];[a][b]hstack=inputs=2[v]",
                    "-map", "[v]", "-map", "2:a", "-shortest", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", str(out)], check=True)
    print("->", out.relative_to(ROOT))
    # the sheet: Blender beside the take, evenly spaced frames
    idx = [int(round(x)) for x in np.linspace(0, len(tf) - 1, TK["sheet_frames"])]
    sh = Image.new("RGB", (2 * 960, 40 + len(idx) * (528 + 26)), (16, 16, 16))
    d = ImageDraw.Draw(sh)
    d.text((10, 10), f"S1.2 packed floor, take b_s{seed}{VAR}: Blender (route (a) look) beside the take, frames "
                     f"{fr[0]}-{fr[-1]} (song {s0}-{s0 + len(fr) - 1})", fill=(240, 240, 240), font=font)
    for r_, i in enumerate(idx):
        y = 40 + r_ * (528 + 26)
        bl = Image.open(TD / "final" / f"{fr[i]:04d}.png").convert("RGB").resize((960, 528))
        tk = Image.fromarray(tf[i]).resize((960, 528))
        sh.paste(bl, (0, y + 26))
        sh.paste(tk, (960, y + 26))
        d.text((8, y + 4), f"frame {fr[i]} (index {i}): Blender", fill=(255, 225, 120), font=small)
        d.text((968, y + 4), "take", fill=(255, 225, 120), font=small)
    p = TD / f"m4_crowd_take{a.suffix}.jpg" if a.suffix else ROOT / "review" / "m4_crowd_take.jpg"
    sh.save(p, quality=86)
    print("->", p.relative_to(ROOT))
    # the roles sheet: each mixed-role couple tall enough to read, Blender beside the take, at a few frames
    J = np.load(TD / "joints.npz")
    names = [str(x) for x in J["names"]]
    B = CL.BALL["cameras"][TK["camera"]]
    M = CL.cam_matrix(B)
    pats = L["views"]["2015"]["patterns"]
    rows = []
    for cid, pat in sorted(pats.items(), key=lambda kv: (kv[1], kv[0])):
        if pat == "MW":
            continue
        cells = []
        for i in [int(round(x)) for x in np.linspace(0, len(tf) - 1, TK["roles_frames"])]:
            P = {r: MC.project(J[f"kp_{names.index(f'{cid}:{r}')}"][i][:14], M, B["lens"], (W, H)) for r in ("lead", "follow")}
            if any((z <= 0.2).any() for _, z in P.values()):
                continue
            px = np.concatenate([P[r][0] for r in P])
            tall = max(P[r][0][:, 1].max() - P[r][0][:, 1].min() for r in P)
            x0, y0 = px.min(0) - [18, 30]
            x1, y1 = px.max(0) + [18, 18]
            if tall < TK["roles_min_px"] or x1 < 0 or x0 > W:
                continue
            box = [int(max(0, x0)), int(max(0, y0)), int(min(W, x1)), int(min(H, y1))]
            bl = Image.open(TD / "final" / f"{fr[i]:04d}.png").convert("RGB").crop(box)
            tk = Image.fromarray(tf[i]).crop(box)
            dd = ImageDraw.Draw(bl)
            for r, lab in (("lead", "L"), ("follow", "F")):
                hx, hy = P[r][0][0] - [box[0], box[1]]
                dd.text((hx - 4, max(0, hy - 30)), lab, fill=(255, 255, 0), font=small)
            cells.append((i, bl, tk))
        if cells:
            rows.append((cid, pat, cells))
    if rows:
        th = 260
        cw = []
        for cid, pat, cells in rows:
            cw.append(sum(2 * int(c[1].width * th / c[1].height) + 16 for c in cells))
        sheet = Image.new("RGB", (max(cw) + 20, 40 + len(rows) * (th + 30)), (16, 16, 16))
        d = ImageDraw.Draw(sheet)
        d.text((10, 10), f"S1.2 take b_s{seed}{VAR}: the couples that aren't a man leading a woman, Blender (L the lead, F the "
                         f"follow) | take, at {TK['roles_frames']} frames (couples under {TK['roles_min_px']} px left out)",
                fill=(240, 240, 240), font=font)
        for r_, (cid, pat, cells) in enumerate(rows):
            y = 40 + r_ * (th + 30)
            s = next(c for c in L["couples"] if c["id"] == cid)
            d.text((10, y + 4), f"{cid} {pat}: lead fig {s['lead_fig']} ({CL.sex(s['lead_fig'])}), follow fig "
                                f"{s['follow_fig']} ({CL.sex(s['follow_fig'])})", fill=(255, 225, 120), font=small)
            x = 10
            for i, bl, tk in cells:
                w_ = int(bl.width * th / bl.height)
                sheet.paste(bl.resize((w_, th)), (x, y + 24))
                sheet.paste(tk.resize((w_, th)), (x + w_, y + 24))
                d.text((x + 4, y + 26), f"{fr[i]}", fill=(255, 255, 255), font=small)
                x += 2 * w_ + 16
        p = TD / f"m4_crowd_take_roles{a.suffix}.jpg" if a.suffix else ROOT / "review" / "m4_crowd_take_roles.jpg"
        sheet.save(p, quality=86)
        print("->", p.relative_to(ROOT), [(c, p_) for c, p_, _ in rows])


def job_check(a):
    """scripts/m4/hand_check.py on the take and on its control (the Blender render itself, final.mp4), then frame by
    frame: where the take disagrees with the rig, does the control too? The estimator can't read the main couple
    where it fails on the rig's own picture; the take-only runs are the ones to check by eye (crops, Blender | take)."""
    import csv
    import hand_check as HC
    from PIL import Image, ImageDraw, ImageFont
    _, fr = window()
    if not (TD / "final.mp4").exists():
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(CFG["fps"]), "-start_number", str(fr[0]),
                        "-i", str(TD / "final" / "%04d.png"), "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p",
                        str(TD / "final.mp4")], check=True)
    tid = f"S1.2c_b_s{a.seed}{VAR}"
    ctl = "S1.2c_b4_blender" if TD.name == "take_b4" else "S1.2c_blender"     # the control: this floor's own render
    res = HC.run(f"{tid},{ctl}", force=True, make_sheet=False, quiet=True)
    for r in res:
        print(HC.line(r[4]))
    T = {int(r["frame"]): r for r in csv.DictReader(open(HC.OUT / f"{tid}.csv"))}
    C = {int(r["frame"]): r for r in csv.DictReader(open(HC.OUT / f"{ctl}.csv"))}
    out = {"take": tid, "control": f"{ctl} (the Blender render)"}
    only_frames = set()
    for key in ("her_hand_ok", "her_facing_ok", "her_head_ok", "lead_hand_ok", "lead_facing_ok"):
        wrong = [f for f in sorted(T) if T[f][key] == "0"]
        both = [f for f in wrong if C.get(f, {}).get(key) == "0"]
        only = [f for f in wrong if C.get(f, {}).get(key) == "1"]
        runs = []
        for f in only:
            if runs and f - runs[-1][1] <= 2:
                runs[-1][1] = f
            else:
                runs.append([f, f])
        known_t = sum(1 for f in T if T[f][key] in ("0", "1"))
        known_c = sum(1 for f in C if C[f][key] in ("0", "1"))
        out[key] = {"take_agree": round(1 - len(wrong) / max(1, known_t), 3),
                    "control_agree": round(1 - sum(1 for f in C if C[f][key] == "0") / max(1, known_c), 3),
                    "take_wrong": len(wrong), "control_wrong_too": len(both), "take_only": len(only), "take_only_runs": runs}
        for a_, b_ in runs:
            only_frames.add((a_ + b_) // 2)
    for who in ("her", "lead"):
        out[f"{who}_conf_median"] = {
            "hand": round(float(np.median([float(x) for f in T for x in T[f][f"{who}_hand_conf"].split(";") if x])), 2),
            "facing": round(float(np.median([float(T[f][f"{who}_facing_conf"]) for f in T if T[f][f"{who}_facing_conf"]])), 2)}
    (TD / f"handcheck_{tid}.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    # the take-only runs' middle frames, Blender | take, the couple 3x
    J = np.load(TD / "joints.npz")
    names = [str(x) for x in J["names"]]
    B = CL.BALL["cameras"][TK["camera"]]
    M = CL.cam_matrix(B)
    W, H = CFG["size"]
    tf = frames_of(TD / f"b_s{a.seed}{VAR}.mp4", len(fr))
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    tiles = []
    for f in sorted(only_frames):
        k = f - fr[0]
        pts = np.concatenate([J[f"kp_{names.index('class:' + n)}"][k][:14] for n in TK["couple"]])
        px, z = MC.project(pts, M, B["lens"], (W, H))
        bx = [int(v) for v in (px[:, 0].min() - 35, px[:, 1].min() - 30, px[:, 0].max() + 35, px[:, 1].max() + 20)]
        bl = Image.open(TD / "final" / f"{f:04d}.png").convert("RGB")
        d = ImageDraw.Draw(bl)
        for n, col in ((TK["couple"][0], (0, 255, 255)), (TK["couple"][1], (255, 0, 255))):
            p2, _ = MC.project(J[f"kp_{names.index('class:' + n)}"][k][:14], M, B["lens"], (W, H))
            d.text((p2[0, 0] - 3, p2[0, 1] - 16), "F" if n == TK["couple"][0] else "L", fill=col, font=font)
        a_, b_ = bl.crop(bx), Image.fromarray(tf[k]).crop(bx)
        h = 330
        w = int(a_.width * h / a_.height)
        t = Image.new("RGB", (2 * w, h + 18), (20, 20, 20))
        t.paste(a_.resize((w, h)), (0, 18))
        t.paste(b_.resize((w, h)), (w, 18))
        ImageDraw.Draw(t).text((4, 1), f"{f}: Blender (F the Follow, L Lead 2) | take", fill=(255, 230, 120), font=font)
        tiles.append(t)
    if tiles:
        cols = 4
        cw = max(t.width for t in tiles)
        im = Image.new("RGB", (cols * cw, ((len(tiles) + cols - 1) // cols) * 350), (10, 10, 10))
        for i, t in enumerate(tiles):
            im.paste(t, ((i % cols) * cw, (i // cols) * 350))
        p = TD / f"handcheck_{tid}.jpg"
        im.save(p, quality=86)
        print("->", p.relative_to(ROOT))


def job_takecheck(a):
    """Per take (decisions 47): the joined hands of every couple big enough (a dancer at least takecheck.min_px tall)
    through all 121 frames, scored for anything drawn into the hold (the take crop's fine texture and colour over the
    Blender crop's) and the worst laid out Blender | take; the hall's landmarks, Blender | take; her region every 8th
    frame, Blender | take, with the rig's facing and how much of her is hidden. -> renders/m4/crowd/take/
    takecheck_s<seed>_{hands,strips,room,her}.jpg and takecheck_s<seed>.json, for a check by eye."""
    import cv2
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    L, fr = window()
    seed = a.seed
    tf = frames_of(TD / f"b_s{seed}{VAR}.mp4", len(fr))
    bf = [np.asarray(Image.open(TD / "final" / f"{f:04d}.png").convert("RGB")) for f in fr]
    J = np.load(TD / "joints.npz")
    names = [str(x) for x in J["names"]]
    B = CL.BALL["cameras"][TK["camera"]]
    M = CL.cam_matrix(B)
    W, H = CFG["size"]
    TC = TK["takecheck"]
    fpx = B["lens"] / 36 * W

    def tex(img):
        g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32)
        return float(cv2.Laplacian(g, cv2.CV_32F).var())

    def sat(img):
        return float(cv2.cvtColor(img, cv2.COLOR_RGB2HSV)[..., 1].mean() / 255)

    rows = []
    for lead_k, fol_k in couple_pairs(names):
        for k in range(len(fr)):
            pa, pb = J[f"kp_{names.index(lead_k)}"][k], J[f"kp_{names.index(fol_k)}"][k]
            tall = 0.0
            for P in (pa, pb):
                px, z = MC.project(P[:14], M, B["lens"], (W, H))
                if (z > 0.2).all():
                    tall = max(tall, float(px[:, 1].max() - px[:, 1].min()))
            if tall < TC["min_px"]:
                continue
            for mid in joined(pa, pb, TK["dmap"]["hands_join_m"]):
                if True:
                    px, z = MC.project(mid[None], M, B["lens"], (W, H))
                    r_ = max(14, int(round(fpx * 0.16 / z[0])))
                    x, y = px[0].astype(int)
                    box = (max(0, x - r_), max(0, y - r_), min(W, x + r_), min(H, y + r_))
                    if box[2] - box[0] < 10 or box[3] - box[1] < 10:
                        continue
                    ct, cb = tf[k][box[1]:box[3], box[0]:box[2]], bf[k][box[1]:box[3], box[0]:box[2]]
                    score = float(np.log((tex(ct) + 1) / (tex(cb) + 1)) + 3 * max(0.0, sat(ct) - sat(cb)))
                    rows.append({"couple": lead_k.split(":")[0] if not lead_k.startswith("class:") else lead_k,
                                 "frame": fr[k], "k": k, "box": box, "tall_px": round(tall), "score": round(score, 3)})
    rows.sort(key=lambda r: -r["score"])
    couples = sorted({r["couple"] for r in rows})
    worst = []
    per = {}
    for r in rows:
        if per.get(r["couple"], 0) < TC["per_couple"]:
            worst.append(r)
            per[r["couple"]] = per.get(r["couple"], 0) + 1
        if len(worst) >= TC["sheet_n"]:
            break
    tiles = []
    for r in worst:
        b = r["box"]
        c1 = Image.fromarray(bf[r["k"]][b[1]:b[3], b[0]:b[2]]).resize((180, 180))
        c2 = Image.fromarray(tf[r["k"]][b[1]:b[3], b[0]:b[2]]).resize((180, 180))
        t = Image.new("RGB", (360, 198), (18, 18, 18))
        t.paste(c1, (0, 18))
        t.paste(c2, (180, 18))
        ImageDraw.Draw(t).text((3, 2), f"{r['couple']} {r['frame']} ({r['tall_px']} px) score {r['score']}",
                               fill=(255, 225, 120), font=font)
        tiles.append(t)
    cols = 6
    sh = Image.new("RGB", (cols * 360, 24 + ((len(tiles) + cols - 1) // cols) * 198), (10, 10, 10))
    ImageDraw.Draw(sh).text((6, 4), f"S1.2 take b_s{seed}{VAR}: the joined hands most changed from the Blender frame (Blender "
                                    f"| take), {len(rows)} hand-frames of {len(couples)} couples at least {TC['min_px']} px "
                                    f"tall, at most {TC['per_couple']} a couple", fill=(240, 240, 240), font=font)
    for i, t in enumerate(tiles):
        sh.paste(t, ((i % cols) * 360, 24 + (i // cols) * 198))
    sh.save(TD / f"takecheck_s{seed}{VAR}_hands.jpg", quality=86)
    # strips: the couples with the highest scores, every 4th frame through the clip, take above Blender
    top = []
    for r in rows:
        if r["couple"] not in top:
            top.append(r["couple"])
        if len(top) >= TC["strip_couples"]:
            break
    strips = []
    for cpl in top:
        rr = {r["k"]: r for r in rows if r["couple"] == cpl}
        ks = [k for k in range(0, len(fr), 4) if k in rr] or sorted(rr)[::4]
        st = Image.new("RGB", (len(ks) * 72, 18 + 144), (18, 18, 18))
        for j, k in enumerate(ks):
            b = rr[k]["box"]
            st.paste(Image.fromarray(tf[k][b[1]:b[3], b[0]:b[2]]).resize((72, 72)), (j * 72, 18))
            st.paste(Image.fromarray(bf[k][b[1]:b[3], b[0]:b[2]]).resize((72, 72)), (j * 72, 90))
        ImageDraw.Draw(st).text((3, 2), f"{cpl}: take (top) and Blender, every 4th joined frame {fr[ks[0]]}-{fr[ks[-1]]}",
                                fill=(255, 225, 120), font=font)
        strips.append(st)
    if strips:
        sw = max(s_.width for s_ in strips)
        im = Image.new("RGB", (sw, sum(s_.height + 6 for s_ in strips)), (10, 10, 10))
        y = 0
        for s_ in strips:
            im.paste(s_, (0, y))
            y += s_.height + 6
        im.save(TD / f"takecheck_s{seed}{VAR}_strips.jpg", quality=86)
    # the hall's landmarks
    boxes = TC["room_boxes"]
    rows_ = []
    for name, b in boxes.items():
        tiles = []
        for k in (0, len(fr) // 2, len(fr) - 1):
            c1 = Image.fromarray(bf[k][b[1]:b[3], b[0]:b[2]])
            c2 = Image.fromarray(tf[k][b[1]:b[3], b[0]:b[2]])
            w = 300
            h = int(c1.height * w / c1.width)
            t = Image.new("RGB", (2 * w, h + 16), (18, 18, 18))
            t.paste(c1.resize((w, h)), (0, 16))
            t.paste(c2.resize((w, h)), (w, 16))
            ImageDraw.Draw(t).text((3, 1), f"{name} {fr[k]}: Blender | take", fill=(255, 225, 120), font=font)
            tiles.append(t)
        rows_.append(tiles)
    im = Image.new("RGB", (3 * 600, sum(r_[0].height + 4 for r_ in rows_)), (10, 10, 10))
    y = 0
    for tiles in rows_:
        for i, t in enumerate(tiles):
            im.paste(t, (i * 600, y))
        y += tiles[0].height + 4
    im.save(TD / f"takecheck_s{seed}{VAR}_room.jpg", quality=86)
    # her, every 8th frame
    sh_ = MC.shot_camera(TK["id"])
    tiles = []
    for k in range(0, len(fr), 8):
        pts = np.concatenate([J[f"kp_{names.index('class:' + n)}"][k][:14] for n in TK["couple"]])
        px, z = MC.project(pts, M, B["lens"], (W, H))
        b = [int(v) for v in (px[:, 0].min() - 30, px[:, 1].min() - 25, px[:, 0].max() + 30, px[:, 1].max() + 15)]
        kp = sh_["kp"][TK["couple"][0]][k]
        r = kp[2] - kp[5]
        fwd = np.cross([0.0, 0.0, 1.0], r)
        ang = float(np.degrees(np.arctan2(fwd @ M[:3, 0], fwd @ M[:3, 2])))
        c1 = Image.fromarray(bf[k]).crop(b)
        c2 = Image.fromarray(tf[k]).crop(b)
        h = 260
        w = int(c1.width * h / c1.height)
        t = Image.new("RGB", (2 * w, h + 16), (18, 18, 18))
        t.paste(c1.resize((w, h)), (0, 16))
        t.paste(c2.resize((w, h)), (w, 16))
        ImageDraw.Draw(t).text((3, 1), f"{fr[k]}: her facing {ang:.0f} deg (0 camera, 180 away) | take", fill=(255, 225, 120),
                               font=font)
        tiles.append(t)
    cw = max(t.width for t in tiles)
    im = Image.new("RGB", (4 * cw, ((len(tiles) + 3) // 4) * 276), (10, 10, 10))
    for i, t in enumerate(tiles):
        im.paste(t, ((i % 4) * cw, (i // 4) * 276))
    im.save(TD / f"takecheck_s{seed}{VAR}_her.jpg", quality=86)
    per_max = {}
    for r in rows:
        if r["couple"] not in per_max or r["score"] > per_max[r["couple"]]["score"]:
            per_max[r["couple"]] = {"score": r["score"], "frame": r["frame"]}
    (TD / f"takecheck_s{seed}{VAR}.json").write_text(json.dumps({"hand_frames": len(rows), "couples": couples,
                                                            "per_couple_max": per_max, "worst": worst[:40]},
                                                           indent=1, default=int))
    print(f"takecheck s{seed}{VAR}: {len(rows)} joined-hand frames of {len(couples)} couples; worst",
          [(r["couple"], r["frame"], r["score"]) for r in worst[:8]])


def vs_dir(seed):
    """Where the reference take lives: this floor's directory, else parts B-B3's (renders/m4/crowd/take)."""
    return TD if (TD / f"b_s{seed}.mp4").exists() else ROOT / "renders" / "m4" / "crowd" / "take"


def changed_couples():
    """The couples whose motion differs from parts B-B3's floor (part B4's restaging), when on another floor."""
    old = ROOT / "renders" / "m4" / "crowd" / "take" / "layout.json"
    if TD.name == "take" or not old.exists():
        return set()
    O = {c["id"]: c for c in json.loads(old.read_text())["couples"]}
    N = json.loads((TD / "layout.json").read_text())["couples"]
    keys = ("src", "k", "turned", "theta_deg", "cx", "cy", "d_frames")
    return {c["id"] for c in N if c["id"] not in O or any(O[c["id"]].get(q) != c.get(q) for q in keys)}


def job_holdvideo(a):
    """The worst holds in motion (decisions 48: the smears flicker between keys): the take's 4 worst couples by
    takecheck, each a crop following the joined hands through the clip, the take beside the reference take
    (--vs, the best so far) and the Blender frame. -> renders/m4/crowd/take/holds_s<seed>_vs_s<vs>.mp4"""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    _, fr = window()
    R = json.loads((TD / f"takecheck_s{a.seed}{VAR}.json").read_text())
    top = sorted(R["per_couple_max"].items(), key=lambda kv: -kv[1]["score"])[:4]
    if a.couples:          # the holds named by eye (the score ranks occlusions by pinstripes high too)
        top = [(c, R["per_couple_max"].get(c, {"score": "-", "frame": "-"})) for c in a.couples.split(",")]
    tf = frames_of(TD / f"b_s{a.seed}{VAR}.mp4", len(fr))
    vf = frames_of(vs_dir(a.vs) / f"b_s{a.vs}.mp4", len(fr))     # (on another floor: changed couples differ)
    J = np.load(TD / "joints.npz")
    names = [str(x) for x in J["names"]]
    B = CL.BALL["cameras"][TK["camera"]]
    M = CL.cam_matrix(B)
    W, H = CFG["size"]
    tmp = TD / f"_holds_s{a.seed}{VAR}"
    tmp.mkdir(exist_ok=True)
    pairs = dict(couple_pairs(names))
    last = {}
    for k, f in enumerate(fr):
        canvas = Image.new("RGB", (3 * 200, 4 * 216), (12, 12, 12))
        d = ImageDraw.Draw(canvas)
        for r_, (cpl, mx) in enumerate(top):
            lead_k = f"{cpl}:lead" if not cpl.startswith("class:") else cpl
            fol_k = pairs[lead_k]
            pa, pb = J[f"kp_{names.index(lead_k)}"][k], J[f"kp_{names.index(fol_k)}"][k]
            js = joined(pa, pb, TK["dmap"]["hands_join_m"])
            if js:
                px, z = MC.project(np.array(js[:1]), M, B["lens"], (W, H))
                rr = max(25, int(B["lens"] / 36 * W * 0.25 / z[0]))
                last[cpl] = (int(px[0, 0]), int(px[0, 1]), rr)
            if cpl not in last:
                continue
            x, y, rr = last[cpl]
            box = (x - rr, y - rr, x + rr, y + rr)
            for c_, im in enumerate((Image.fromarray(tf[k]), Image.fromarray(vf[k]),
                                     Image.open(TD / "final" / f"{f:04d}.png").convert("RGB"))):
                canvas.paste(im.crop(box).resize((200, 200)), (c_ * 200, r_ * 216 + 16))
            d.text((3, r_ * 216 + 1), f"{cpl} (worst {mx['score']} at {mx['frame']}) {f}: s{a.seed}{VAR} | s{a.vs} | Blender",
                   fill=(255, 225, 120), font=font)
        canvas.save(tmp / f"{f:04d}.png")
    out = TD / f"holds_s{a.seed}{VAR}_vs_s{a.vs}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(CFG["fps"]), "-start_number", str(fr[0]),
                    "-i", str(tmp / "%04d.png"), "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(out)],
                   check=True)
    shutil.rmtree(tmp)
    print("->", out.relative_to(ROOT), [c for c, _ in top])


def job_compare(a):
    """takecheck's worst score per couple, this take against the reference take (--vs), as a table."""
    A = json.loads((TD / f"takecheck_s{a.seed}{VAR}.json").read_text())["per_couple_max"]
    V = json.loads((vs_dir(a.vs) / f"takecheck_s{a.vs}.json").read_text())["per_couple_max"]
    ch = changed_couples()
    rows = sorted(set(A) | set(V), key=lambda c: -max(A.get(c, {}).get("score", 0), V.get(c, {}).get("score", 0)))
    lines = [f"| couple | s{a.seed}{VAR} worst (frame) | s{a.vs} worst (frame) |", "|---|---|---|"]
    for c in rows:
        fa = A.get(c)
        fv = V.get(c)
        lines.append(f"| {c}{' (restaged)' if c in ch else ''} | {fa['score'] if fa else '-'} ({fa['frame'] if fa else '-'}) | "
                     f"{fv['score'] if fv else '-'} ({fv['frame'] if fv else '-'}) |")
    t = "\n".join(lines) + "\n"
    (TD / f"compare_s{a.seed}{VAR}_vs_s{a.vs}.md").write_text(t)
    print(t)


def job_overlay(a):
    """The keys against the guide (decisions 49: with the bodies freer in the keys, FLUX must not move people out of
    the canny outlines the video follows): per key, the guide's edges drawn over the restyled key, and the share of
    the guide's edge pixels on people with a key edge within 3 px (the same edge detector on the key), beside the
    Blender frame's own share. -> overlay_s<seed>.jpg"""
    import cv2
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
    C = TK["canny"]
    cl = cv2.createCLAHE(clipLimit=C["clahe_clip"], tileGridSize=(C["clahe_tiles"], C["clahe_tiles"]))
    ks = a.keyseed or a.seed
    tiles, rows = [], []
    for which, f in key_frames().items():
        kp_ = key_path(which, ks)
        if not kp_.exists():
            continue
        guide = cv2.imread(str(TD / "guides" / "canny" / f"{f:04d}.png"), 0) > 0
        ppl = cv2.imread(str(TD / "masks" / f"people_{f:04d}.png"), 0) > 127
        gp = guide & ppl

        def edges(path):
            g = cv2.cvtColor(cv2.imread(str(path)), cv2.COLOR_BGR2GRAY)
            return cv2.Canny(cv2.GaussianBlur(cl.apply(g), (0, 0), C["image_sigma"]), C["image_low"], C["image_high"],
                             L2gradient=True) > 0

        def near(e):
            d = cv2.distanceTransform((~e).astype(np.uint8), cv2.DIST_L2, 3)
            return float((d[gp] <= 3).mean()) if gp.any() else 0.0
        rk, rb = near(edges(kp_)), near(edges(TD / "final" / f"{f:04d}.png"))
        rows.append({"key": which, "frame": f, "key_on_guide": round(rk, 3), "blender_on_guide": round(rb, 3)})
        im = cv2.cvtColor(cv2.imread(str(kp_)), cv2.COLOR_BGR2RGB)
        im[guide] = (0.4 * im[guide] + 0.6 * np.array([0, 255, 255])).astype(np.uint8)
        t = Image.fromarray(im).resize((640, 352))
        ImageDraw.Draw(t).text((6, 4), f"{which} {f}: guide edges near a key edge {rk:.0%} (Blender {rb:.0%})",
                               fill=(255, 255, 0), font=font)
        tiles.append(t)
    sh = Image.new("RGB", (2 * 640, ((len(tiles) + 1) // 2) * 352))
    for i, t in enumerate(tiles):
        sh.paste(t, ((i % 2) * 640, (i // 2) * 352))
    sh.save(TD / f"overlay_s{ks}{VAR}.jpg", quality=86)
    (TD / f"overlay_s{ks}{VAR}.json").write_text(json.dumps(rows, indent=1))
    print(json.dumps(rows))


def job_look(a):
    """decisions 49's look check: the crop (x 320-960, y 352-704) at indices 30, 60, 90 as Blender | the reference take
    (--vs, from part B3's directory) | this take. -> review/m4_crowd_take_look.jpg"""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    _, fr = window()
    old = ROOT / "renders" / "m4" / "crowd" / "take"
    tf = frames_of(TD / f"b_s{a.seed}{VAR}.mp4", len(fr))
    vf = frames_of(old / f"b_s{a.vs}.mp4", len(fr))
    box = (320, 352, 960, 704)
    im = Image.new("RGB", (3 * 640, 3 * (352 + 24)), (12, 12, 12))
    d = ImageDraw.Draw(im)
    for r, i in enumerate((30, 60, 90)):
        y = r * (352 + 24)
        tiles = [(Image.open(TD / "final" / f"{fr[i]:04d}.png").convert("RGB"), "Blender (this floor)"),
                 (Image.fromarray(vf[i]), f"b_s{a.vs}"), (Image.fromarray(tf[i]), f"b_s{a.seed}{VAR}")]
        for c, (t, lab) in enumerate(tiles):
            im.paste(t.crop(box), (c * 640, y + 24))
            d.text((c * 640 + 6, y + 3), f"index {i} (frame {fr[i]}): {lab}", fill=(255, 225, 120), font=font)
    p = ROOT / "review" / "m4_crowd_take_look.jpg"
    im.save(p, quality=88)
    print("->", p.relative_to(ROOT))


def skin_ids(f, sub="skin", base=None):
    """The skin render's person map at frame f (0 where no one's skin shows) and its codes; sub "people_ids": the
    whole-person render's. base: the folder holding sub (default the take's, TD; part G: a shot's)."""
    from PIL import Image
    base = TD if base is None else base
    M = json.loads((base / sub / ("ids.json" if sub == "people_ids" else "skin.json")).read_text())
    im = np.asarray(Image.open(base / sub / f"{f:04d}.png").convert("RGB")).astype(np.int16)
    ids = np.zeros(im.shape[:2], np.int32)
    q = im // 16                                   # the codes sit mid-step on a 16-level grid
    near = (np.abs(im - (q * 16 + 8)).max(-1) <= 3) & (im.max(-1) >= 4)
    code = (q[..., 0].astype(np.int32) << 8) | (q[..., 1].astype(np.int32) << 4) | q[..., 2].astype(np.int32)
    valid = {int(i) for i in M["codes"]}
    ok = near & np.isin(code, list(valid))
    ids[ok] = code[ok]
    return ids, M


def job_skincheck(a):
    """decisions 50's standing skin-tone check on the take b_s<seed> (see skincheck)."""
    _, fr = window()
    skincheck(TD / f"b_s{a.seed}{VAR}.mp4", TD / "final", TD, fr, TD / f"skincheck_s{a.seed}{VAR}", f"b_s{a.seed}{VAR}")


_SKIN_TABLES = {}


def _tables():
    """The figure library's skins (config/m5_figure_skins.json, blender/m5_skin.py --figs) and M5's working cast."""
    if not _SKIN_TABLES:
        _SKIN_TABLES["figs"] = json.loads((ROOT / "config" / "m5_figure_skins.json").read_text())["figures"]
        _SKIN_TABLES["cast"] = json.loads((ROOT / "config" / "m5_cast.json").read_text())["dancers"]
    return _SKIN_TABLES


def skin_class(entry, layout=None):
    """The skin a person is seen in, "dark" or "light", and where that came from (decisions 72: a dancer dressed as
    someone else is checked against the person they're dressed as, never the rig's own hidden body).
    - ID renders from decisions 72 on name it (blender/m4_crowd_take.py ids_setup: the skin of the meshes that render).
    - Older ones: a dancer whose meshes are cast_<dancer>_* wears M5's cast (config/m5_cast.json's donor), clone_* the
      staged donors (config staged.lead_donor / follow_donor); otherwise the figure in the rig's name (the class's
      dance_<dancer>_figNN_rig, the room's fig_NN_*_rig) or, for a crowd dancer, the layout's lead_fig / follow_fig;
      the figure's skin from config/m5_figure_skins.json. Last, the description's texture."""
    import re
    T = _tables()
    d = entry.get("desc", {}) or {}
    if d.get("skin") and d.get("dressed"):
        return d["skin"], f"ID render ({d['dressed']}: {d.get('skin_tex')})"
    who, rig = entry.get("who", ""), entry.get("rig", "")
    name = who.split(":", 1)[1] if ":" in who else who
    meshes = d.get("meshes", [])
    fig = None
    if any(m.startswith(f"cast_{name}_") for m in meshes) and T["cast"].get(name, {}).get("donor") is not None:
        fig, why = T["cast"][name]["donor"], "M5 cast"
    elif any(m.startswith(f"clone_{name}_") for m in meshes):
        fig = CFG["staged"]["follow_donor" if name.startswith("follow") else "lead_donor"]
        why = "staged clone"
    else:
        m_ = re.search(r"fig_?(\d+)", rig)
        if m_:
            fig, why = int(m_.group(1)), "rig's figure"
        elif layout is not None and ":" in who:
            cid, role = who.split(":", 1)
            c = next((c for c in layout["couples"] if c["id"] == cid), None)
            if c is not None and c.get(f"{role}_fig") is not None:
                fig, why = c[f"{role}_fig"], "layout's figure"
    if fig is not None and str(fig) in T["figs"] and T["figs"][str(fig)]["skin"]:
        return T["figs"][str(fig)]["skin"], f"{why} {fig}"
    tex = d.get("skin_tex", "")
    return ("dark" if "darkskinned" in tex else "light"), f"texture {tex or '?'}"


def room_mask(ids, M, f, shape, people_dir=None, grow_px=6):
    """What isn't a person at frame f (the skin check's grade comes from it): the whole-person ID render where one was
    made at f (people_dir/<f>.png; the hall's landmarks code counts as room), else each person's bones' box grown by
    their head's radius (13 cm) at the sides and below and 1.6 radii above (hair), with their visible skin; then grown
    by grow_px (route (b) moves people a little off Blender's places)."""
    import cv2
    H_, W_ = shape
    person = ids > 0
    used = "boxes"
    if people_dir is not None and (people_dir / f"{f:04d}.png").exists():
        pid, _ = skin_ids(f, sub=people_dir.name, base=people_dir.parent)
        person |= pid > 0
        used = "people_ids"
    else:
        for k, row in M["frames"][str(f)].items():
            if "_" in k or len(row) < 4:
                continue
            x0, y0, x1, y1 = row[:4]
            r = row[6] if len(row) >= 7 else 0.06 * (y1 - y0)
            a, b = int(max(0, x0 - r)), int(min(W_, x1 + r + 1))
            c, e = int(max(0, y0 - 1.6 * r)), int(min(H_, y1 + r + 1))
            if a < b and c < e:
                person[c:e, a:b] = True
    if grow_px:
        person = cv2.dilate(person.astype(np.uint8), np.ones((2 * grow_px + 1,) * 2, np.uint8)) > 0
    return ~person, used


def grade_curve(Lb, Lt, room, SG, Y, eps):
    """The take's grade at one frame, from the room (what isn't a person, decisions 72), as a tone map: the room's
    tones in Blender and in the take (both low-passed by blur_px, the same pixels), matched quantile for quantile from
    SG.q[0] to SG.q[1] (a grade is a monotone map of tone; matching the two distributions needs no pixel to line up,
    and route (b) redraws the background's detail and the bulbs' bloom, so per-pixel shifts swing by over a stop in a
    mid shot). Each matched pair gives the shift in stops at that Blender L*. The tails are left out: the darkest
    pixels are noise and the brightest the bulbs and their bloom, which the take redraws, not grades. Returns {"bins":
    [[L_b, stops, quantile], ...], "stops": the shift at the median, "px": n} or None (fewer than min_px pixels)."""
    import cv2
    b = cv2.GaussianBlur(Lb, (0, 0), SG["blur_px"])[room]
    t = cv2.GaussianBlur(Lt, (0, 0), SG["blur_px"])[room]
    n = int(b.size)
    if n < SG["min_px"]:
        return None
    qs = np.linspace(SG["q"][0], SG["q"][1], SG["n_q"])
    Qb, Qt = np.quantile(b, qs), np.quantile(t, qs)
    Yv = lambda L: np.where(L > 8, ((L + 16) / 116) ** 3, L / 903.3)
    s = np.log2((Yv(Qt) + eps) / (Yv(Qb) + eps))
    bins, last = [], -1.0
    for q, lb, st in zip(qs, Qb, s):
        if lb > last + 1e-3:                  # np.interp wants increasing L*
            bins.append([round(float(lb), 2), round(float(st), 3), round(float(q), 3)])
            last = lb
    mid = float(np.log2((Yv(np.median(t)) + eps) / (Yv(np.median(b)) + eps)))
    return {"bins": bins, "stops": round(mid, 3), "px": n}


def grade_at(curve, L, eps):
    """The grade's shift in stops at Blender L* L (interpolated between bins, the end bins' beyond them), and the L*
    the take would show there if the take were only that grade."""
    xs = [c[0] for c in curve["bins"]]
    gs = [c[1] for c in curve["bins"]]
    g = float(np.interp(L, xs, gs))
    Yf = ((L + 16) / 116) ** 3 if L > 8 else L / 903.3
    Yp = max(0.0, (Yf + eps) * 2 ** g - eps)
    Lp = 116 * Yp ** (1 / 3) - 16 if Yp > 0.008856 else 903.3 * Yp
    return g, float(Lp)


def both(a, b):
    """The smaller of two shifts when they agree in sign, else none."""
    return round(float(np.sign(a) * min(abs(a), abs(b))), 2) if a * b > 0 else 0.0


def shift_mask(m, dx, dy):
    """A mask moved by (dx, dy) pixels, zero where it comes in from outside."""
    out = np.zeros_like(m)
    H_, W_ = m.shape
    ys, yd = (slice(0, H_ - dy), slice(dy, H_)) if dy >= 0 else (slice(-dy, H_), slice(0, H_ + dy))
    xs, xd = (slice(0, W_ - dx), slice(dx, W_)) if dx >= 0 else (slice(-dx, W_), slice(0, W_ + dx))
    out[yd, xd] = m[ys, xs]
    return out


def align_head(Lbp, Ltp, ids, i, hx, hy, hr, SA, P):
    """Where the take drew person i's head: the Blender frame's L* round the head (align.box head radii, the person's
    own skin left out of the template, so the match doesn't depend on the tone being measured) matched in the take
    (normalised cross-correlation) within align.search head radii. Both inputs padded by P. Returns (dx, dy, best
    score, the score in place); no shift unless the best beats the score in place by align.gain."""
    import cv2
    if hr < SA["min_hr_px"]:
        return 0, 0, None, None             # a small face: the box is mostly its neighbours, and a shift lands on them
    R = int(max(SA["min_box_px"], SA["box"] * hr))
    s = int(max(SA["min_search_px"], round(SA["search"] * hr)))
    R = min(R, P // 2)
    s = max(1, min(s, P - 1 - R))
    cx, cy = int(round(hx)) + P, int(round(hy)) + P
    if not (P <= cx < Lbp.shape[1] - P and P <= cy < Lbp.shape[0] - P):
        return 0, 0, None, None
    T = Lbp[cy - R:cy + R, cx - R:cx + R]
    S = Ltp[cy - R - s:cy + R + s, cx - R - s:cx + R + s]
    skin = np.pad(ids == i, P)[cy - R:cy + R, cx - R:cx + R]
    msk = (~cv2.dilate(skin.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)).astype(np.float32)
    if T.shape != (2 * R, 2 * R) or S.shape != (2 * R + 2 * s, 2 * R + 2 * s) or msk.mean() < 0.3 or T[msk > 0].std() < 1.0:
        return 0, 0, None, None
    # a masked, mean-removed normalised cross-correlation (OpenCV's masked TM_CCOEFF_NORMED doesn't remove the
    # search window's mean under the mask)
    Tz = (T - T[msk > 0].mean()) * msk
    num = cv2.matchTemplate(S, Tz, cv2.TM_CCORR)
    Ssum = cv2.matchTemplate(S, msk, cv2.TM_CCORR)
    Ssq = cv2.matchTemplate(S * S, msk, cv2.TM_CCORR)
    nm = float(msk.sum())
    var = np.maximum(Ssq - Ssum ** 2 / nm, 1e-6)
    ncc = num / (np.sqrt(var) * np.sqrt(float((Tz ** 2).sum())) + 1e-6)
    j = np.unravel_index(int(np.argmax(ncc)), ncc.shape)
    best, here = float(ncc[j]), float(ncc[s, s])
    edge = min(j[0], j[1]) == 0 or max(j[0], j[1]) == 2 * s
    if best - here < SA["gain"] or best < SA["min_ncc"] or edge:
        return 0, 0, round(best, 3), round(here, 3)
    return int(j[1] - s), int(j[0] - s), round(best, 3), round(here, 3)


def skincheck(take, final, base, fr, out_stem, name, people_dir=None, layout=None):
    """decisions 50's standing skin-tone check of a take (an MP4 whose frame k is the Blender frame fr[k]) against
    its own Blender frames (final/<frame>.png), with base/skin (the ID render) for who is where; part G generalised it
    from the crowd take to any shot; decisions 72 fixed how a grade is told from a skin change, and added the order and
    drawn light (log/drafts/m5_skin.md).
    - Who: every person at least skincheck.min_px tall (their bones' box) in the ID render of everyone's visible skin
      (blender/m4_crowd_take.py --what skin: the body mesh's skin with whatever is in front of it, every 4th frame),
      their skin ("dark" or "light") the one they're seen in (skin_class: a dancer dressed as someone else is checked
      against that person).
    - Where: the face (skin in a disc 13 cm round the head bone's middle, less their own forearms and hands; at least
      skincheck.min_face_px pixels, so the face is big enough to judge) and the forearms and hands (skin along them),
      eroded a pixel. A face whose head is at least align.min_hr_px in radius is measured in the take where the take
      drew it (align_head: a masked match of the head's surroundings, its own skin left out). A face sample is judged
      only where its skin fills at least min_face_frac of the head's disc (a head seen from behind is reported, not
      judged, but counts for drawn light).
    - The shift: the median CIE L* in the Blender frame and in the take, as a luminance ratio in stops (log2 (Y_take + e)
      / (Y_blender + e), e = skincheck.eps keeping near-black noise down) and as a difference in L* (which says whether
      it can be seen at all in this dark hall):
      - "abs": as measured;
      - against the grade ("rel" / "dL_rel"): the take's grade is measured on what isn't skin (grade.region "nonskin":
        the room, the clothes, the hair; or "room", no person at all, room_mask; the other is kept as grade_alt), as a
        tone map (grade_curve: the two distributions matched quantile for quantile), so a lift of the blacks or a
        darker take counts as the grade at the face's own tone; the face's shift less the grade's at its Blender L*.
        (Until decisions 72 the grade was the median shift over every face in the frame, kept as "rel_faces" for
        comparison: when most faces are lightened, that median is itself a lightening, so the dark faces' shift was
        understated and light faces read as darkened.)
      - the flags' measure ("flag_stops" / "flag_dL"): both of those the same way, the smaller (both()), so a
        mis-estimated grade, or a grade the face rightly follows, can't make a flag by itself.
    - Flagged on the face: a median flag measure of at least skincheck.median_stops and skincheck.dL L* over at least
      skincheck.min_samples judged samples, or at least run_stops and dL on skincheck.run consecutive samples the same
      way ("lighter" / "darker").
    - The order (skincheck.order): a dark-skinned face mustn't end up as light as or lighter than the light-skinned
      faces it was clearly darker than in Blender (at least order.gap_L L* and order.gap_stops darker in the same
      frame): per sample, inverted when the dark face's take L* comes within order.tie_L of those faces' median take
      L* or above it; flagged when inverted on at least order.min_samples samples and order.share of the samples it
      could be compared on.
    - Drawn light (skincheck.drawn_light): a dark-skinned person with at least drawn_light.run consecutive samples
      (back views included) lightened by drawn_light.stops and dL both ways: someone in shadow or turned away for most
      of a take, drawn light where they're seen.
    - The arms are reported, not flagged (fast hands smear, and a smear isn't a skin tone).
    -> <out_stem>.json, <out_stem>.jpg (flagged faces, Blender | take, their three largest shifts; with none flagged,
    the six largest). people_dir: a whole-person ID render (default base/people_ids where it exists); layout: a crowd
    floor's layout.json (default base/layout.json where it exists), for the crowd dancers' figures."""
    import cv2
    from PIL import Image, ImageDraw, ImageFont
    SK = TK["skincheck"]
    SG, SO, SA, SDL = SK["grade"], SK["order"], SK["align"], SK["drawn_light"]
    PADA = 256
    tf = frames_of(take, len(fr))
    M = json.loads((base / "skin" / "skin.json").read_text())
    if people_dir is None and (base / "people_ids" / "ids.json").exists():
        people_dir = base / "people_ids"
    if layout is None and (base / "layout.json").exists():
        layout = json.loads((base / "layout.json").read_text())
    tone = {}
    for c, v in M["codes"].items():
        tone[v["who"]] = skin_class(v, layout)
    ker = np.ones((2 * SK["erode_px"] + 1,) * 2, np.uint8)
    lab = lambda x: cv2.cvtColor(x.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    Y = lambda L: ((L + 16) / 116) ** 3 if L > 8 else L / 903.3
    stops = lambda lb, lt: float(np.log2((Y(lt) + SK["eps"]) / (Y(lb) + SK["eps"])))
    ita = lambda v: float(np.degrees(np.arctan2(v[0] - 50, v[2])))
    rows, crops, grades, alt = [], {}, {}, {}
    for fs in sorted([k for k in M["frames"]], key=int):
        f = int(fs)
        if f not in fr or fr.index(f) >= len(tf):
            continue
        k = fr.index(f)
        ids, _ = skin_ids(f, base=base)
        Lb = lab(np.asarray(Image.open(final / f"{f:04d}.png").convert("RGB")))
        Lt = lab(tf[k])
        H_, W_ = ids.shape
        Lbp, Ltp = (cv2.copyMakeBorder(cv2.GaussianBlur(x[..., 0], (0, 0), SA["blur_px"]), PADA, PADA, PADA, PADA,
                                       cv2.BORDER_REFLECT) for x in (Lb, Lt))
        room, used = room_mask(ids, M, f, (H_, W_), people_dir, SG["grow_px"])
        # everything that isn't skin (the room, the clothes, the hair): its tones reach the faces' own in a dim hall,
        # where the room alone sits far under them; the skin grown by grow_px (people move a little in the take)
        nonskin = ~(cv2.dilate((ids > 0).astype(np.uint8), np.ones((2 * SG["grow_px"] + 1,) * 2, np.uint8)) > 0)
        bd = SG["border_px"]
        for m_ in (room, nonskin):
            m_[:bd], m_[-bd:], m_[:, :bd], m_[:, -bd:] = False, False, False, False
        gr = grade_curve(Lb[..., 0], Lt[..., 0], room, SG, Y, SK["eps"])
        gn = grade_curve(Lb[..., 0], Lt[..., 0], nonskin, SG, Y, SK["eps"])
        if gr is not None:
            gr["mask"] = used
        alt[f] = gn if SG["region"] == "room" else gr
        g = gr if SG["region"] == "room" else gn
        if g is not None:
            g["region"] = SG["region"]
        grades[f] = g
        for i in np.unique(ids):
            row = M["frames"][fs].get(str(i))
            if i == 0 or row is None or len(row) < 7 or row[3] - row[1] < SK["min_px"]:
                continue
            m = cv2.erode((ids == i).astype(np.uint8), ker) > 0
            hx, hy, hr = row[4:7]
            disc = np.zeros((H_, W_), np.uint8)
            cv2.circle(disc, (int(round(hx)), int(round(hy))), max(2, int(round(hr))), 1, -1)
            arm = np.zeros((H_, W_), np.uint8)
            for ex, ey, wx, wy, tx, ty, ar in M["frames"][fs].get(f"{i}_arms", []):
                for p0, p1 in (((ex, ey), (wx, wy)), ((wx, wy), (tx, ty))):
                    cv2.line(arm, tuple(int(round(v)) for v in p0), tuple(int(round(v)) for v in p1), 1,
                             max(2, int(round(2 * ar))))
            who = M["codes"][str(i)]["who"]
            # where the take drew this person's head: route (b) moves people a little off Blender's places, so the
            # face region is moved to the best match of the head's surroundings (skin left out, so the match doesn't
            # depend on the tone being measured), within align.search head radii
            dx, dy, ncc, ncc0 = align_head(Lbp, Ltp, ids, i, hx, hy, hr, SA, PADA)
            # the face without the person's own forearms and hands (a hand in front of the face smears)
            for part, reg in (("face", m & (disc > 0) & (arm == 0)), ("arms", m & (arm > 0) & (disc == 0))):
                n = int(reg.sum())
                if n < SK["min_face_px" if part == "face" else "min_skin_px"]:
                    continue
                b_ = np.median(Lb[reg], axis=0)
                regt = shift_mask(reg, dx, dy) if part == "face" else reg
                if not regt.any():
                    regt = reg
                t_ = np.median(Lt[regt], axis=0)
                r = {"frame": f, "who": who, "skin": tone[who][0], "part": part, "px": round(row[3] - row[1]), "n": n,
                     "L_b": round(float(b_[0]), 1), "L_t": round(float(t_[0]), 1),
                     "b_b": round(float(b_[2]), 1), "b_t": round(float(t_[2]), 1),
                     "ITA_b": round(ita(b_), 1), "ITA_t": round(ita(t_), 1), "stops": round(stops(b_[0], t_[0]), 2)}
                r["dL_abs"] = round(r["L_t"] - r["L_b"], 1)
                if part == "face":
                    # the face's share of the head's disc: a frontal face fills about 0.3-0.5 of it, a head seen from
                    # behind shows a sliver of ear and neck, which the take's hair covers at a pixel's shift
                    r["frac"] = round(n / (np.pi * max(hr, 1.0) ** 2), 3)
                    r["shift"], r["ncc"], r["ncc0"] = [dx, dy], ncc, ncc0
                    r["judged"] = bool(r["frac"] >= SK["min_face_frac"])
                if g is not None:
                    gs, Lp = grade_at(g, float(b_[0]), SK["eps"])
                    r["grade_stops"], r["grade_L"] = round(gs, 2), round(Lp, 1)
                if alt[f] is not None:
                    r["grade_alt_stops"] = round(grade_at(alt[f], float(b_[0]), SK["eps"])[0], 2)
                rows.append(r)
                if part == "face":
                    r_ = int(max(18, 2.2 * hr))
                    crops[(who, f)] = (int(hx) - r_, int(hy) - r_, int(hx) + r_, int(hy) + r_)
    # the take-wide grade (each quantile's median over the frames), for frames whose own room is too small to measure
    allg = [c for g in grades.values() if g for c in g["bins"]]
    pooled = None
    if allg:
        pooled = {"bins": [], "stops": round(float(np.median([g["stops"] for g in grades.values() if g])), 3)}
        last = -1.0
        for q in sorted({c[2] for c in allg}):
            cs = [c for c in allg if c[2] == q]
            lb = float(np.median([c[0] for c in cs]))
            if lb > last + 1e-3:
                pooled["bins"].append([round(lb, 2), round(float(np.median([c[1] for c in cs])), 3), q])
                last = lb
    # the old offset (decisions 50-71): the frame's median face shift, kept for comparison only
    off, offL = {}, {}
    for r in rows:
        if r["part"] == "face":
            off.setdefault(r["frame"], []).append(r["stops"])
            offL.setdefault(r["frame"], []).append(r["L_t"] - r["L_b"])
    off = {f: float(np.median(v)) for f, v in off.items()}
    offL = {f: float(np.median(v)) for f, v in offL.items()}
    for r in rows:
        r["rel_faces"] = round(r["stops"] - off.get(r["frame"], 0.0), 2)
        r["dL_faces"] = round(r["L_t"] - r["L_b"] - offL.get(r["frame"], 0.0), 1)
        if "grade_stops" not in r and pooled is not None:
            gs, Lp = grade_at(pooled, r["L_b"], SK["eps"])
            r["grade_stops"], r["grade_L"], r["grade_pooled"] = round(gs, 2), round(Lp, 1), True
        r["rel"] = round(r["stops"] - r.get("grade_stops", 0.0), 2)
        r["dL_rel"] = round(r["L_t"] - r.get("grade_L", r["L_b"]), 1)
        # the flags' measure: a change both absolutely and against the grade, the same way, the smaller of the two
        # (a mis-estimated grade, or a grade the face rightly follows, can't make a flag by itself)
        r["flag_stops"] = both(r["stops"], r["rel"])
        r["flag_dL"] = both(r["dL_abs"], r["dL_rel"])
    # the order: each dark-skinned face against the light-skinned faces it was clearly darker than in Blender
    by_f = {}
    for r in rows:
        if r["part"] == "face" and r.get("judged", True):
            by_f.setdefault(r["frame"], []).append(r)
    for f, rs in by_f.items():
        for d in rs:
            if d["skin"] != "dark":
                continue
            ref = [l_ for l_ in rs if l_["skin"] == "light" and l_["L_b"] - d["L_b"] >= SO["gap_L"] and
                   stops(d["L_b"], l_["L_b"]) >= SO["gap_stops"]]
            if not ref:
                continue
            m_t = float(np.median([l_["L_t"] for l_ in ref]))
            d["order_vs"] = [l_["who"] for l_ in ref]
            d["order_ref_L_b"] = round(float(np.median([l_["L_b"] for l_ in ref])), 1)
            d["order_ref_L_t"] = round(m_t, 1)
            d["order_inverted"] = bool(d["L_t"] >= m_t - SO["tie_L"])
            d["order_inverted_pairs"] = [l_["who"] for l_ in ref if d["L_t"] >= l_["L_t"] - SO["tie_L"]]
    frames_s = sorted(int(x) for x in M["frames"])
    people, flagged, flag_why = {}, [], {}
    for who in sorted({r["who"] for r in rows}):
        out = {"skin": tone[who][0], "skin_from": tone[who][1]}
        for part in ("face", "arms"):
            rs_all = sorted([r for r in rows if r["who"] == who and r["part"] == part], key=lambda r: r["frame"])
            rs = [r for r in rs_all if r.get("judged", True)]
            nj = False
            if not rs:
                if not (rs_all and part == "face"):
                    continue
                rs, nj = rs_all, True          # summarised for the report and the drawn-light rule, never judged
            d = np.array([r["flag_stops"] for r in rs])
            best = run = 0
            for j, r in enumerate(rs):
                hit = abs(r["flag_stops"]) >= SK["run_stops"] and abs(r["flag_dL"]) >= SK["dL"]
                cont = j and frames_s.index(r["frame"]) - frames_s.index(rs[j - 1]["frame"]) == 1 and \
                    np.sign(r["flag_stops"]) == np.sign(rs[j - 1]["flag_stops"])
                run = (run + 1 if cont and run else 1) if hit else 0
                best = max(best, run)
            o = {"samples": len(rs), "median_stops": round(float(np.median(d)), 2),
                 "median_dL": round(float(np.median([r["flag_dL"] for r in rs])), 1),
                 "median_rel_stops": round(float(np.median([r["rel"] for r in rs])), 2),
                 "median_rel_dL": round(float(np.median([r["dL_rel"] for r in rs])), 1),
                 "max_abs_stops": round(float(np.abs(d).max()), 2), "longest_run": best,
                 "median_abs_stops": round(float(np.median([r["stops"] for r in rs])), 2),
                 "median_abs_dL": round(float(np.median([r["dL_abs"] for r in rs])), 1),
                 "median_grade_stops": round(float(np.median([r.get("grade_stops", 0.0) for r in rs])), 2),
                 "median_rel_alt": round(float(np.median([r["stops"] - r.get("grade_alt_stops", 0.0) for r in rs])), 2),
                 "median_stops_faces": round(float(np.median([r["rel_faces"] for r in rs])), 2),
                 "median_dL_faces": round(float(np.median([r["dL_faces"] for r in rs])), 1),
                 "L_b_median": round(float(np.median([r["L_b"] for r in rs])), 1),
                 "L_t_median": round(float(np.median([r["L_t"] for r in rs])), 1),
                 "ITA_b_median": round(float(np.median([r["ITA_b"] for r in rs])), 1),
                 "ITA_t_median": round(float(np.median([r["ITA_t"] for r in rs])), 1)}
            if part == "face":
                o["not_judged"] = len(rs_all) - len(rs)
                o["shifted"] = sum(1 for r in rs if r.get("shift", [0, 0]) != [0, 0])
                oc = [r for r in rs if "order_inverted" in r]
                o["order_samples"] = len(oc)
                o["order_inverted"] = sum(r["order_inverted"] for r in oc)
                if oc:
                    o["order_vs"] = sorted({w for r in oc for w in r["order_vs"]})
                    o["order_inverted_vs"] = sorted({w for r in oc for w in r["order_inverted_pairs"]})
            if nj:
                o["all_not_judged"] = True
                o["frac_median"] = round(float(np.median([r["frac"] for r in rs])), 3)
                out["face_not_judged"] = o
                continue
            out[part] = o
        out["px_max"] = max(r["px"] for r in rows if r["who"] == who)
        people[who] = out
        fc = out.get("face")
        why = []
        if fc and ((fc["samples"] >= SK["min_samples"] and abs(fc["median_stops"]) >= SK["median_stops"] and
                    abs(fc["median_dL"]) >= SK["dL"]) or fc["longest_run"] >= SK["run"]):
            why.append("lighter" if fc["median_stops"] > 0 else "darker")
        if fc and fc.get("order_samples") and fc["order_inverted"] >= SO["min_samples"] and \
                fc["order_inverted"] >= SO["share"] * fc["order_samples"]:
            why.append("order")
        if out["skin"] == "dark" and (fc or out.get("face_not_judged")):
            fc = fc if fc else out["face_not_judged"]
            # a dark-skinned person drawn light where they are seen, though in shadow or turned away for most of the
            # take (their median is then near zero): samples lightened past drawn_light's bars both ways
            # every sample, the back views too: hair over a sliver of cheek only ever reads darker, and a light face
            # drawn where Blender shows the back of a dark-skinned head is the recasting this rule is for
            rs_ = sorted([r for r in rows if r["who"] == who and r["part"] == "face"], key=lambda r: r["frame"])
            hit = [r["flag_stops"] >= SDL["stops"] and r["flag_dL"] >= SDL["dL"] for r in rs_]
            best = run = 0
            for j, h in enumerate(hit):
                cont = j and frames_s.index(rs_[j]["frame"]) - frames_s.index(rs_[j - 1]["frame"]) == 1
                run = (run + 1 if cont and run else 1) if h else 0
                best = max(best, run)
            fc["drawn_light"] = sum(hit)
            fc["drawn_light_run"] = best
            if best >= SDL["run"]:
                why.append("drawn light")
                out.setdefault("face", fc)
        if why:
            flagged.append(who)
            flag_why[who] = why
    flagged.sort(key=lambda w: -abs(people[w]["face"]["median_stops"]))
    faces = [w for w in people if "face" in people[w]]
    res = {"take": name, "take_path": str(take.relative_to(ROOT)), "blender": str(final.relative_to(ROOT)),
           "dir": str(base.relative_to(ROOT)), "version": 2,
           "settings": {k: v for k, v in SK.items()}, "people_measured": len(people), "faces_measured": len(faces),
           "dark_faces": sorted(w for w in faces if people[w]["skin"] == "dark"),
           "frame_offsets_stops": {str(k): round(v, 2) for k, v in off.items()},
           "grade": {str(k): v for k, v in grades.items()}, "grade_pooled": pooled,
           "grade_alt": {str(k): v for k, v in alt.items()},
           "flagged": flagged, "flag_why": flag_why, "people": people, "rows": rows}
    out_stem.with_name(out_stem.name + ".json").write_text(json.dumps(res, indent=1))   # (a shot's name has a dot)
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    show = flagged or sorted(faces, key=lambda w: -abs(people[w]["face"]["median_stops"]))[:6]
    T_ = 120
    sheet = Image.new("RGB", (3 * (2 * T_ + 8), 30 + len(show) * (T_ + 30)), (12, 12, 12))
    dr = ImageDraw.Draw(sheet)
    head = (f"{name} skin check v2: {len(flagged)} flagged of {len(faces)} faces measured" if flagged else
            f"{name} skin check v2: none flagged of {len(faces)} faces measured; the six largest shifts")
    dr.text((4, 3), head, fill=(255, 225, 120), font=font)
    dr.text((4, 16), f"against the room's grade: >= {SK['median_stops']} stops and {SK['dL']} L* over >= {SK['min_samples']}"
                     f", or {SK['run']} running; or the order inverted; Blender | take", fill=(200, 200, 200), font=font)
    for j, who in enumerate(show):
        fc = people[who]["face"]
        rs = sorted([r for r in rows if r["who"] == who and r["part"] == "face"], key=lambda r: -abs(r["rel"]))[:3]
        y = 30 + j * (T_ + 30)
        od = f"; order {fc['order_inverted']}/{fc['order_samples']}" if fc.get("order_samples") else ""
        dr.text((4, y), f"{who} [{people[who]['skin']}] {','.join(flag_why.get(who, []))}: {fc['median_stops']:+.2f} st "
                        f"{fc['median_dL']:+.1f} L* vs grade (abs {fc['median_abs_stops']:+.2f}, faces-median "
                        f"{fc['median_stops_faces']:+.2f}) over {fc['samples']}, run {fc['longest_run']}, L* "
                        f"{fc['L_b_median']}->{fc['L_t_median']}{od}", fill=(220, 220, 220), font=font)
        for c, r in enumerate(rs):
            box = crops[(who, r["frame"])]
            k = fr.index(r["frame"])
            pad = lambda im: Image.fromarray(np.pad(np.asarray(im), ((200, 200), (200, 200), (0, 0))))
            bb = tuple(v + 200 for v in box)
            bl = pad(Image.open(final / f"{r['frame']:04d}.png").convert("RGB")).crop(bb).resize((T_, T_))
            tk = pad(Image.fromarray(tf[k])).crop(bb).resize((T_, T_))
            x = c * (2 * T_ + 8)
            sheet.paste(bl, (x, y + 14))
            sheet.paste(tk, (x + T_, y + 14))
            dr.text((x + 2, y + 15), f"{r['frame']} {r['rel']:+.1f}", fill=(255, 255, 0), font=font)
    sheet.save(out_stem.with_name(out_stem.name + ".jpg"), quality=88)
    print(json.dumps({"take": res["take"], "faces_measured": len(faces), "flagged": flagged, "why": flag_why,
                      "flagged_detail": {w: people[w] for w in flagged}}, indent=1))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job", choices=["prep", "canny", "keys", "overlay", "b", "check", "takecheck", "holdvideo", "compare",
                                    "look", "skincheck", "review"])
    ap.add_argument("--only", default="", help="keys: only these keys (a test)")
    ap.add_argument("--suffix", default="", help="review: write the sheets beside the take and the video under this suffix")
    ap.add_argument("--vs", type=int, default=44, help="holdvideo, compare: the reference take's seed")
    ap.add_argument("--keyseed", type=int, default=0, help="b: the keyframes' seed (default the take's)")
    ap.add_argument("--couples", default="", help="holdvideo: these couples instead of the 4 worst scores")
    ap.add_argument("--two-stage", action="store_true", help="b: half size, the spatial upscaler, refined at full size")
    ap.add_argument("--seed", type=int, default=SEEDS[0])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.seed not in SEEDS or (a.keyseed and a.keyseed not in SEEDS):
        raise SystemExit(f"seed {a.seed} isn't in config/seeds.json m4_crowd {SEEDS}")
    {"prep": job_prep, "canny": job_canny, "keys": job_keys, "overlay": job_overlay, "b": job_b, "check": job_check,
     "takecheck": job_takecheck, "holdvideo": job_holdvideo, "compare": job_compare, "look": job_look, "skincheck": job_skincheck,
     "review": job_review}[a.job](a)


if __name__ == "__main__":
    main()
