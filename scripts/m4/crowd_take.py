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
- takecheck (CPU): the joined hands, the hall's landmarks and her region, Blender | take, for a check by eye.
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
TD = ROOT / "renders" / "m4" / "crowd" / "take"
SEEDS = LK.SEEDS["m4_crowd"]


def window():
    L = json.loads((TD / "layout.json").read_text())
    return L, L["window"]["chorus"]


def key_frames():
    _, fr = window()
    return {k: fr[0] + i for k, i in TK["keys"].items()}


def key_path(which, seed, tag=""):
    return LK.GEN / "crowd_take" / f"S1.2c_{which}{tag}_s{seed}.png"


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
        out = np.full((CFG["size"][1], CFG["size"][0]), V.get("rest", 1.0), np.float32)
        for group in ("people", "room", "mixed", "main", "hands"):
            p = TD / "masks" / f"{group}_{f:04d}.png"
            if not p.exists() or group not in V:
                continue
            al = Image.open(p).convert("L") if group in ("people", "hands") else Image.open(p).split()[-1]
            al = al.point(lambda v: 255 if v > 8 else 0).filter(ImageFilter.MaxFilter(V["grow_px"] * 2 + 1))
            al = al.filter(ImageFilter.GaussianBlur(V["feather_px"]))
            m = np.asarray(al, np.float32) / 255
            out = np.minimum(out, 1 - m * (1 - V[group]))
        Image.fromarray((out * 255 + 0.5).astype(np.uint8)).convert("RGB").save(TD / "masks" / f"dmap_{f:04d}.png")
        print(f"prep: dmap {which} {f}: min {out.min():.2f}, area under 1: {(out < 0.99).mean():.1%}, {n_join} joined hands")
    print(f"prep: depth.mp4, {len(fr)} frames")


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
    for which, f in key_frames().items():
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
    st = LK.dial_setting(LK.YEAR_SETTING["2015"])
    first = LK.up(key_path("first", seed), f"m4_crowd_take_first_s{seed}.png", a.dry_run)
    last = LK.up(key_path("last", seed), f"m4_crowd_take_last_s{seed}.png", a.dry_run)
    guide = LK.up(TD / "guides" / "depth.mp4", "m4_crowd_take_depth.mp4", a.dry_run)
    mids = []
    for which in [w_ for w_ in TK["keys"] if w_ not in ("first", "last")]:
        src_tag = "_raw" if which in TK.get("raw_keys", ["front"]) else ""
        p = key_path(which, seed, src_tag)
        mids.append((LK.up(p, f"m4_crowd_take_{which}{src_tag}_s{seed}.png", a.dry_run), TK["keys"][which],
                     TK["mid_strength"][which]))
    prompt = video_prompt()
    base_neg = CFG["negative"]
    if TK.get("negative_extra"):
        LK.CFG["negative"] = base_neg + ", " + TK["negative_extra"]
    g = LK.ltx_graph(prompt, seed, n, first=first, first_strength=st["first_frame"], guide=guide,
                     guide_strength=st["guide_strength"], last=last, last_strength=st["last_frame"],
                     prefix="m4/crowd_take_b", mids=mids)
    LK.take("crowd_b", g, TD / f"b_s{seed}.mp4",
            {"seed": seed, "prompt": prompt, "shot": "S1.2c", "frames": n, "fps": CFG["models"]["ltx_fps"],
             "dial": st, "guide": "depth (renders/m4/crowd/take/guides/depth.mp4)",
             "mids": [(m[1], m[2]) for m in mids], "keys": {k: str(key_path(k, seed).relative_to(ROOT)) for k in TK["keys"]},
             "negative": LK.CFG["negative"]},
            a.dry_run)
    LK.CFG["negative"] = base_neg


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
    take = TD / f"b_s{seed}.mp4"
    tf = frames_of(take, len(fr))
    W, H = CFG["size"]
    # the review video: Blender's final look | the take, the draft audio from the clip's song time
    rv = ROOT / CFG["out"] / "review"
    rv.mkdir(parents=True, exist_ok=True)
    s0 = L["window"]["s0"]
    out = rv / "S1.2_crowd.mp4"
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
    d.text((10, 10), f"S1.2 packed floor, take b_s{seed}: Blender (route (a) look) beside the take, frames "
                     f"{fr[0]}-{fr[-1]} (song {s0}-{s0 + len(fr) - 1})", fill=(240, 240, 240), font=font)
    for r_, i in enumerate(idx):
        y = 40 + r_ * (528 + 26)
        bl = Image.open(TD / "final" / f"{fr[i]:04d}.png").convert("RGB").resize((960, 528))
        tk = Image.fromarray(tf[i]).resize((960, 528))
        sh.paste(bl, (0, y + 26))
        sh.paste(tk, (960, y + 26))
        d.text((8, y + 4), f"frame {fr[i]} (index {i}): Blender", fill=(255, 225, 120), font=small)
        d.text((968, y + 4), "take", fill=(255, 225, 120), font=small)
    p = ROOT / "review" / "m4_crowd_take.jpg"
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
        d.text((10, 10), f"S1.2 take b_s{seed}: the couples that aren't a man leading a woman, Blender (L the lead, F the "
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
        p = ROOT / "review" / "m4_crowd_take_roles.jpg"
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
    tid = f"S1.2c_b_s{a.seed}"
    res = HC.run(f"{tid},S1.2c_blender", force=True, make_sheet=False, quiet=True)
    for r in res:
        print(HC.line(r[4]))
    T = {int(r["frame"]): r for r in csv.DictReader(open(HC.OUT / f"{tid}.csv"))}
    C = {int(r["frame"]): r for r in csv.DictReader(open(HC.OUT / "S1.2c_blender.csv"))}
    out = {"take": tid, "control": "S1.2c_blender (the Blender render)"}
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
    tf = frames_of(TD / f"b_s{a.seed}.mp4", len(fr))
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
    tf = frames_of(TD / f"b_s{seed}.mp4", len(fr))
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
    ImageDraw.Draw(sh).text((6, 4), f"S1.2 take b_s{seed}: the joined hands most changed from the Blender frame (Blender "
                                    f"| take), {len(rows)} hand-frames of {len(couples)} couples at least {TC['min_px']} px "
                                    f"tall, at most {TC['per_couple']} a couple", fill=(240, 240, 240), font=font)
    for i, t in enumerate(tiles):
        sh.paste(t, ((i % cols) * 360, 24 + (i // cols) * 198))
    sh.save(TD / f"takecheck_s{seed}_hands.jpg", quality=86)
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
        im.save(TD / f"takecheck_s{seed}_strips.jpg", quality=86)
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
    im.save(TD / f"takecheck_s{seed}_room.jpg", quality=86)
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
    im.save(TD / f"takecheck_s{seed}_her.jpg", quality=86)
    (TD / f"takecheck_s{seed}.json").write_text(json.dumps({"hand_frames": len(rows), "couples": couples,
                                                            "worst": worst[:40]}, indent=1, default=int))
    print(f"takecheck s{seed}: {len(rows)} joined-hand frames of {len(couples)} couples; worst",
          [(r["couple"], r["frame"], r["score"]) for r in worst[:8]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job", choices=["prep", "keys", "b", "check", "takecheck", "review"])
    ap.add_argument("--seed", type=int, default=SEEDS[0])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.seed not in SEEDS:
        raise SystemExit(f"seed {a.seed} isn't in config/seeds.json m4_crowd {SEEDS}")
    {"prep": job_prep, "keys": job_keys, "b": job_b, "check": job_check, "takecheck": job_takecheck,
     "review": job_review}[a.job](a)


if __name__ == "__main__":
    main()
