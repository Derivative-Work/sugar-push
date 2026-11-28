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
Usage: .venv/bin/python -I scripts/m4/crowd_take.py prep|keys|b|check|review [--seed 41] [--dry-run]
"""
import argparse
import json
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
        out = np.ones((CFG["size"][1], CFG["size"][0]), np.float32)
        for group in ("people", "mixed", "main"):
            p = TD / "masks" / f"{group}_{f:04d}.png"
            if not p.exists():
                continue
            al = Image.open(p).convert("L") if group == "people" else Image.open(p).split()[-1]
            al = al.point(lambda v: 255 if v > 8 else 0).filter(ImageFilter.MaxFilter(V["grow_px"] * 2 + 1))
            al = al.filter(ImageFilter.GaussianBlur(V["feather_px"]))
            m = np.asarray(al, np.float32) / 255
            out = np.minimum(out, 1 - m * (1 - V[group]))
        Image.fromarray((out * 255 + 0.5).astype(np.uint8)).convert("RGB").save(TD / "masks" / f"dmap_{f:04d}.png")
        print(f"prep: dmap {which} {f}: min {out.min():.2f}, area under 1: {(out < 0.99).mean():.1%}")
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
        composite_front(seed)


def composite_front(seed):
    """The front key: the restyle with the main couple's region taken back from the Blender frame (feathered)."""
    from PIL import Image, ImageFilter
    f = key_frames()["front"]
    V = TK["dmap"]
    rs = Image.open(key_path("front", seed)).convert("RGB")
    bl = Image.open(TD / "final" / f"{f:04d}.png").convert("RGB")
    al = Image.open(TD / "masks" / f"main_{f:04d}.png").split()[-1]
    al = al.point(lambda v: 255 if v > 8 else 0).filter(ImageFilter.MaxFilter(V["grow_px"] * 2 + 1))
    al = al.filter(ImageFilter.GaussianBlur(V["feather_px"]))
    Image.composite(bl, rs, al).save(key_path("front", seed, "_raw"))
    print("front key: Blender in the main couple's region ->", key_path("front", seed, "_raw").relative_to(ROOT))


def job_b(a):
    _, fr = window()
    n = len(fr)
    seed = a.seed
    st = LK.dial_setting(LK.YEAR_SETTING["2015"])
    first = LK.up(key_path("first", seed), f"m4_crowd_take_first_s{seed}.png", a.dry_run)
    last = LK.up(key_path("last", seed), f"m4_crowd_take_last_s{seed}.png", a.dry_run)
    guide = LK.up(TD / "guides" / "depth.mp4", "m4_crowd_take_depth.mp4", a.dry_run)
    mids = []
    for which, src_tag, strength in [("front", "_raw", TK["mid_strength"]["front"]),
                                     ("back", "", TK["mid_strength"]["back"])] + \
            [(w_, "", TK["mid_strength"][w_]) for w_ in TK["keys"] if w_ not in ("first", "front", "back", "last")]:
        p = key_path(which, seed, src_tag)
        mids.append((LK.up(p, f"m4_crowd_take_{which}{src_tag}_s{seed}.png", a.dry_run), TK["keys"][which], strength))
    prompt = video_prompt()
    g = LK.ltx_graph(prompt, seed, n, first=first, first_strength=st["first_frame"], guide=guide,
                     guide_strength=st["guide_strength"], last=last, last_strength=st["last_frame"],
                     prefix="m4/crowd_take_b", mids=mids)
    LK.take("crowd_b", g, TD / f"b_s{seed}.mp4",
            {"seed": seed, "prompt": prompt, "shot": "S1.2c", "frames": n, "fps": CFG["models"]["ltx_fps"],
             "dial": st, "guide": "depth (renders/m4/crowd/take/guides/depth.mp4)",
             "mids": [(m[1], m[2]) for m in mids], "keys": {k: str(key_path(k, seed).relative_to(ROOT)) for k in TK["keys"]}},
            a.dry_run)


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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job", choices=["prep", "keys", "b", "check", "review"])
    ap.add_argument("--seed", type=int, default=SEEDS[0])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.seed not in SEEDS:
        raise SystemExit(f"seed {a.seed} isn't in config/seeds.json m4_crowd {SEEDS}")
    {"prep": job_prep, "keys": job_keys, "b": job_b, "check": job_check, "review": job_review}[a.job](a)


if __name__ == "__main__":
    main()
