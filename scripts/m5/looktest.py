"""M5 look test (the human's question: do the models draw the hand holds?): route (b) on three 2015 shots of the
animatic's slice 1 (config/m5_looktest.json), with the class pipeline of decisions 81, 83 and 94, from the Blender
inputs blender/m5_looktest.py renders from the animatic's own scene (renders/m5/looktest/<shot>/).

- prep: per shot, the depth guide as an MP4 (M4's encoding), and at each key (the LTX window's first and last frames):
  who is seen (the skin ID render: faces with at least desc_face_px of skin), the short true descriptions (the class
  from class_short, the crowd from config/m5_crowd_cast.json), question 19's holds (a dark-skinned or mixed-role dancer
  whose head is under hold.r_px in radius, held near the render: skin_b.hold_map's mechanism), the rig's joined hands
  (renders/m3/dance/<span>/joints.npz at the scene time each song frame shows) -> <shot>/prep.json, masks/
- keys --shot S [--seeds a,b]: FLUX.2 [dev] from the Blender final frame at 0.6 with the Follow's two references (s42
  and its face), the prompt with the shot's lens, the rig's hold and the descriptions, the hold map where there are
  holds -> assets/gen/m5/looktest/<shot>_<first|last>_s<seed>.png
- measure: the skin check at each key -> renders/m5/looktest/keys_measure.json
- keysheet --shot S: each seed's keys beside Blender's, cut to the couple's hands and to the described dancers
- take --shot S --first K --last K --seed s: LTX-2.3 with the union IC-LoRA on depth at the 2015 setting from two keys
  (seed numbers or a pass's file stem) -> renders/m5/looktest/<shot>/b_k<first>-<last>_s<seed>.mp4
- check --shot S --take <mp4 name>: the skin check (scripts/m4/crowd_take.py skincheck) and the hand check
  (scripts/m4/hand_check.py, its camera and joints given from this shot: timemap.json and the M3 joints at the scene
  time) -> renders/m5/looktest/checks/
- sbs, reel, handsheet: the decision aids (renders/m5/looktest/<shot>_sbs*.mp4, review/m5_looktest_hands.mp4/.jpg)
Prompts and seeds verbatim in log/prompts/m5_looktest.md.

--round r2 (the second test, on the rig's cupped grip, decisions 107, 118, 140): config/m5_looktest2.json (with the first
config's class_short and crowd_words), seeds m5_looktest2_*, the Blender inputs of blender/m5_looktest.py --round r2,
everything into renders/m5/looktest2/ and assets/gen/m5/looktest2/, prompts in log/prompts/m5_looktest2.md. It adds:
- mid keys (a shot's "mids": name -> song frame): keyed, screened and measured as the first and last, and given to LTX
  as mid-shot image guides (decisions 107, L2 and L3); "keys"/"take" take them by name;
- the "r2" prompt: the couple placed, each hand's skin and place, the grip the rig has at that key, the ring, "every
  dancer fully clothed" in the guardrail line;
- --arm hands: the joined hands held nearer the render too (the hold map with the hands' region at hands_hold.h);
- crops: the joined hands at 4x on the same frames, Blender | keys | takes.
Usage: .venv/bin/python -I scripts/m5/looktest.py prep|keys|measure|keysheet|take|check|sbs|reel|handsheet|crops [...]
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

CFG = LK.CFG
ROUND = sys.argv[sys.argv.index("--round") + 1] if "--round" in sys.argv else ""
LC = json.loads((ROOT / "config" / "m5_looktest.json").read_text())
if ROUND:
    assert ROUND == "r2", ROUND
    LC = {**{k: LC[k] for k in ("class_short", "crowd_words", "desc_face_px")},
          **json.loads((ROOT / "config" / "m5_looktest2.json").read_text())}
    LC["class_short"] = {**LC["class_short"], **LC["class_short_r2"]}
TEST = "m5_looktest2" if ROUND else "m5_looktest"
CAMS = json.loads((ROOT / "config" / "m5_cameras.json").read_text())["shots"]
CCAST = json.loads((ROOT / "config" / "m5_crowd_cast.json").read_text())["dancers"]
MCAST = json.loads((ROOT / "config" / "m5_cast.json").read_text())["dancers"]
OUT = ROOT / LC["out"]
GEN = ROOT / LC["gen_out"]
KEY_SEEDS, TAKE_SEEDS = (LK.SEEDS[f"{TEST}_{k}"] for k in ("keys", "takes"))
PASS_SEEDS = LK.SEEDS["m5_looktest_passes"] if not ROUND else []
W, H = CFG["size"]
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
LK.PROMPT_LOG = ROOT / "log" / "prompts" / f"{TEST}.md"
REVIEW = OUT if ROUND else ROOT / "review"
UP = "m5lt2" if ROUND else "m5lt"               # (the uploads' names: ComfyUI's input folder, apart per round)
LK.OUT = OUT
SET = LK.dial_setting(LC["setting"])
LH, RH = slice(24, 45), slice(45, 66)


def gpu_guard():
    """scripts/m5/skin_screen.py's guard, copied (importing it would run skin_b, which points the prompt log at
    m5_skin.md): while a Blender process is on the GPU, free ComfyUI's models and wait (Blender's renders first)."""
    import time
    waited = False
    while True:
        r = subprocess.run(["nvidia-smi"], capture_output=True, text=True).stdout.lower()
        if "blender" not in r:
            break
        if not waited:
            print(time.strftime("%H:%M:%S"), "a Blender render is on the GPU: freeing ComfyUI's models and waiting",
                  flush=True)
            try:
                LK.free()
            except Exception as e:                       # noqa: BLE001
                print("free failed:", e, flush=True)
            waited = True
        time.sleep(15)
    if waited:
        print(time.strftime("%H:%M:%S"), "the GPU is free again", flush=True)


def sd(sid):
    return OUT / sid


def window(sid):
    a, b = CAMS[sid]["ltx_window"]
    return list(range(a, b + 1))


def shot_frames(sid):
    a, b = CAMS[sid]["frames"]
    return list(range(a, b + 1))


def key_frame(sid, which):
    fr = window(sid)
    mids = LC["shots"][sid].get("mids") or {}
    if which in mids:
        return int(mids[which])
    return fr[0] if which == "first" else fr[-1]


def key_names(sid):
    return ["first", *(LC["shots"][sid].get("mids") or {}), "last"]


def timemap(sid):
    T = json.loads((sd(sid) / "timemap.json").read_text())
    return T, {int(r[0]): (float(r[1]), np.asarray(r[2])) for r in T["rows"]}


def joints_at(sid, names):
    """The M3 joints (the animatic's class solve matches them to 0.0 m) at the scene time each window frame shows,
    linearly between the rig's frames (the tape's subframes)."""
    S = LC["shots"][sid]
    J = np.load(ROOT / "renders" / "m3" / "dance" / S["span"] / "joints.npz")
    jf = [int(x) for x in J["frames"]]
    _, rows = timemap(sid)
    out = {n: [] for n in names}
    for f in window(sid):
        t = rows[f][0]
        i = int(np.floor(t))
        u = t - i
        a, b = jf.index(i), jf.index(min(i + 1, jf[-1]))
        for n in names:
            K = J[f"kp_{n}"]
            out[n].append(K[a] * (1 - u) + K[b] * u)
    return {n: np.asarray(v, np.float64) for n, v in out.items()}


def joins(sid):
    fol, lead = LC["shots"][sid]["couple"]
    kp = joints_at(sid, [fol, lead])
    res = []
    for k, f in enumerate(window(sid)):
        F, L = kp[fol][k], kp[lead][k]
        j = []
        for ls, lsl in (("L", LH), ("R", RH)):
            for fs, fsl in (("L", LH), ("R", RH)):
                d = float(np.linalg.norm(L[lsl].mean(0) - F[fsl].mean(0)))
                if d < 0.12:
                    j.append([ls, fs, round(d, 3)])
        res.append([f, j])
    return res


def skin_meta(sid):
    return json.loads((sd(sid) / "skin" / "skin.json").read_text())


def people_ids(sid, f):
    import crowd_take as CT
    return CT.skin_ids(f, sub="people_ids", base=sd(sid))


def mixed(who):
    c = CCAST.get(who) or {}
    if who in MCAST:
        return who == "lead4"           # the class's woman who leads (decisions 44); the rest a man leading a woman
    return (c.get("role") == "lead" and c.get("sex") == "F") or (c.get("role") == "follow" and c.get("sex") == "M")


def crowd_words(who):
    c = CCAST[who]
    sex = "man" if c["sex"] == "M" else "woman"
    y = c.get("years", 40)
    age = "young " if y < 32 else "older " if y >= 58 else ""
    agen = f"of about {int(round(y / 5.0) * 5)}"
    race = c.get("race")
    if race == "mixed":
        look = f"a {age}{sex} {agen} with {'brown' if c['skin'] == 'dark' else 'light-brown'} skin"
    else:
        rw = LC["crowd_words"]["race"].get(race, "")
        dk = " " + LC["crowd_words"]["dark_skin"] if c["skin"] == "dark" and race == "african" else ""
        look = f"a{'n' if (age or rw)[:1].lower() in 'aeiou' else ''} {age}{rw} {sex} {agen}{dk}".replace("  ", " ")
    if mixed(who):
        look += ", leading" if c["role"] == "lead" else ", following"
    return look


def describe(who):
    if who in LC["class_short"]:
        return LC["class_short"][who]
    if who in CCAST:
        return crowd_words(who)
    return None


def seen_at(sid, f):
    """Each person in the skin ID render at f: their face's skin pixels in the head's disc, the head's radius and x."""
    import crowd_take as CT
    ids, M = CT.skin_ids(f, base=sd(sid))
    out = {}
    yy, xx = np.mgrid[:H, :W]
    for c, v in M["codes"].items():
        b = M["frames"][str(f)].get(c)
        if not b or len(b) < 7:
            continue
        hx, hy, hr = b[4:7]
        if not (0 <= hx < W and 0 <= hy < H):
            continue
        disc = (xx - hx) ** 2 + (yy - hy) ** 2 <= hr ** 2
        n = int(((ids == int(c)) & disc).sum())
        out[v["who"]] = {"face_px": n, "r": float(hr), "x": float(hx), "y": float(hy),
                         "skin": v["desc"].get("skin_cast") or v["desc"].get("skin"), "group": v["desc"].get("group"),
                         "box": b[:4]}
    return out


def hold_map(sid, f, who_list, h):
    from PIL import Image, ImageFilter
    ids, M = people_ids(sid, f)
    codes = {int(c) for c, v in M["codes"].items() if v["who"] in who_list}
    m = np.isin(ids, list(codes)).astype(np.uint8) * 255
    al = Image.fromarray(m).filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(4))
    a = np.asarray(al).astype(np.float32) / 255
    out = 1.0 - a * (1.0 - h)
    p = sd(sid) / "masks" / f"hold{int(round(h * 100))}_{f:04d}.png"
    p.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((out * 255 + 0.5).astype(np.uint8)).convert("RGB").save(p)
    return p


def hands_px(sid, f, grow_m=0.0):
    """The couple's four hands' 21 joints at f, in the frame's pixels (the shot's camera): (who, side) -> [(x, y)]."""
    T, rows = timemap(sid)
    M = np.linalg.inv(rows[f][1])
    fol, lead = LC["shots"][sid]["couple"]
    kp = joints_at(sid, [fol, lead])
    k = window(sid).index(f)
    fx = T["lens"] / T["sensor_width"] * W
    out = {}
    for n in (fol, lead):
        for sd_, sl in (("L", LH), ("R", RH)):
            p = np.c_[kp[n][k][sl], np.ones(21)] @ M.T
            out[(n, sd_)] = [(W / 2 + fx * q[0] / -q[2], H / 2 - fx * q[1] / -q[2]) for q in p if q[2] < -0.2]
    return out


def hands_map(sid, f, who_list, h, hh):
    """The hold map with the joined hands held too (--arm hands): each joined pair's two hands' joints, their hull grown
    hands_hold.grow_px and feathered, at local denoise hh; None where nothing is joined at f."""
    import cv2
    from PIL import Image
    j = next(x for ff, x in joins(sid) if ff == f)
    free = f in [key_frame(sid, w) for w in LC["shots"][sid].get("hands_free_keys", [])]     # (each hand by itself)
    if not j and not free:
        return None
    ids, M = people_ids(sid, f)
    codes = {int(c) for c, v in M["codes"].items() if v["who"] in who_list}
    base = np.isin(ids, list(codes)).astype(np.uint8) * 255
    k6 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))
    al = cv2.GaussianBlur(cv2.dilate(base, k6), (0, 0), 4).astype(np.float32) / 255
    fol, lead = LC["shots"][sid]["couple"]
    P = hands_px(sid, f)
    m = np.zeros((H, W), np.uint8)
    sets = [P[(lead, ls)] + P[(fol, fs)] for ls, fs, _ in j] + ([v for v in P.values() if v] if free else [])
    for pts in sets:
        pts = np.array(pts, np.float32)
        cv2.fillConvexPoly(m, cv2.convexHull(pts).astype(np.int32), 255)
    g = LC["hands_hold"]["grow_px"]
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * g + 1, 2 * g + 1)))
    ah = cv2.GaussianBlur(m, (0, 0), LC["hands_hold"]["feather_px"]).astype(np.float32) / 255
    out = np.minimum(1.0 - al * (1.0 - h), 1.0 - ah * (1.0 - hh))
    p = sd(sid) / "masks" / f"hands{int(round(hh * 100))}_{f:04d}.png"
    p.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((out * 255 + 0.5).astype(np.uint8)).convert("RGB").save(p)
    return p


def job_prep(a):
    for sid in (a.shot.split(",") if a.shot else LC["shots"]):
        S = LC["shots"][sid]
        fr = window(sid)
        d = sd(sid) / "guides" / "depth"
        out = sd(sid) / "guides" / "depth.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(CFG["fps"]), "-start_number",
                        str(fr[0]), "-i", str(d / "%04d.png"), "-frames:v", str(len(fr)), "-c:v", "libx264", "-crf",
                        "8", "-pix_fmt", "yuv444p", str(out)], check=True)
        fol, lead = S["couple"]
        rep = {"window": [fr[0], fr[-1]], "shot_frames": CAMS[sid]["frames"], "keys": {}}
        J = joins(sid)
        rep["joins"] = J
        for which in key_names(sid):
            f = key_frame(sid, which)
            seen = seen_at(sid, f)
            desc, holds = [], []
            for who, v in sorted(seen.items(), key=lambda kv: kv[1]["x"]):
                if who in (fol, lead) or who.startswith("other:"):
                    continue
                small = v["r"] < S.get("hold_r_px", LC["hold"]["r_px"])
                if (small and (v["skin"] == "dark" or mixed(who))) or who in S.get("hold_also", []):
                    holds.append(who)
                if v["face_px"] >= LC["desc_face_px"]:
                    t = describe(who)
                    if t:
                        where = "on the left" if v["x"] < W / 3 else "in the middle" if v["x"] < 2 * W / 3 else "on the right"
                        desc.append((who, f"{where}, {t}"))
            for who in (S.get("describe_also") or {}).get(which, []):      # (r2: in frame with the head cut by its edge)
                if who not in [w for w, _ in desc]:
                    Mk_ = skin_meta(sid)
                    b = Mk_["frames"][str(f)][next(c for c, v in Mk_["codes"].items() if v["who"] == who)]
                    x = (max(0.0, b[0]) + min(float(W), b[2])) / 2
                    desc.append((who, ("on the left, " if x < W / 3 else "in the middle, " if x < 2 * W / 3 else "on the right, ")
                                 + describe(who)))
            hm = hold_map(sid, f, holds, LC["hold"]["h"]) if holds else None
            hh = hands_map(sid, f, holds, LC["hold"]["h"], S.get("hands_h", LC["hands_hold"]["h"])) if LC.get("hands_hold") else None
            hw = S.get("hold_words") or S.get(f"hold_words_{which}")
            rep["keys"][which] = {"frame": f, "described": [w for w, _ in desc], "desc": [t for _, t in desc],
                                  "holds": holds, "hold_map": str(hm.relative_to(ROOT)) if hm else None,
                                  "hands_map": str(hh.relative_to(ROOT)) if hh else None,
                                  "hold_words": hw, "joins": next(j for ff, j in J if ff == f),
                                  "seen": {k: {kk: (round(vv, 1) if isinstance(vv, float) else vv) for kk, vv in v.items()
                                               if kk != "box"} for k, v in seen.items()}}
        (sd(sid) / "prep.json").write_text(json.dumps(rep, indent=1))
        print(sid, json.dumps({w: {k: v for k, v in r.items() if k not in ("seen",)} for w, r in rep["keys"].items()},
                              indent=1))


def prep(sid):
    return json.loads((sd(sid) / "prep.json").read_text())


def key_prompt(sid, which):
    S = LC["shots"][sid]
    P = prep(sid)["keys"][which]
    v2 = S.get("prompt_version") == "v2"
    desc = (LC["desc_template_far"] if v2 else LC.get("desc_template", "")).format(list="; ".join(P["desc"])) if P["desc"] else ""
    lead = CFG["people"][S["lead_text"]]
    look = CFG["looks"]["2015"][0].upper() + CFG["looks"]["2015"][1:] + "."
    if S.get("prompt_version") in ("v3", "v4") or ROUND:
        fol, ld = S["couple"]
        seen = P["seen"]

        Mk = skin_meta(sid)
        code = {v["who"]: c for c, v in Mk["codes"].items()}
        fk = str(P["frame"])

        def pos(who, noun):
            """Where the rig puts them in frame: their bones' box clipped to the frame; their head in or out of it."""
            b = Mk["frames"][fk].get(code[who])
            x0, x1 = max(0.0, b[0]), min(float(W), b[2])
            x = (x0 + x1) / 2
            side = "on the left" if x < W / 3 else "in the middle" if x < 2 * W / 3 else "on the right"
            head_in = len(b) >= 7 and 0 <= b[4] < W and 0 <= b[5] - b[6] < H and b[5] + b[6] > 0
            if ROUND and S.get("prompt_version") != "r2":      # (r2b: a head whose middle is in frame is in it, its top cut or not)
                head_in = len(b) >= 7 and 0 <= b[4] < W and 0 <= b[5] < H
            return side + ("" if head_in else f", {noun} head out of frame above")
        held = set(P["holds"])
        items = [t_ for w_, t_ in zip(P["described"], P["desc"]) if w_ not in held]
        desc3 = LC["desc_template_v3"].format(list="; ".join(items)) if items else ""
        if ROUND:
            p = LC["frames_prompt_r2"].format(
                lens=S["lens_words"], frame=S.get("frame_words", ""), pos_f=pos(fol, "her"), pos_l=pos(ld, "his"),
                shoes=CFG["shoes"] if S.get("shoes") else "", lead=lead, hold=P["hold_words"], hands=S["hands_words"],
                ring=S.get("ring_words", "") if which in S.get("ring_keys", key_names(sid)) else "", desc=desc3, look=look, guardrails=CFG["guardrails"] + " " + LC["guardrails_extra"])
            return " ".join(p.split()), P
        p = LC["frames_prompt_v3"].format(lens=S["lens_words"], frame=S.get("frame_words_v3", ""), pos_f=pos(fol, "her"),
                                          pos_l=pos(ld, "his"), shoes=CFG["shoes"], lead=lead, hold=P["hold_words"],
                                          desc=desc3, look=look, guardrails=CFG["guardrails"])
        return " ".join(p.split()), P
    if v2:
        p = LC["frames_prompt_v2"].format(lens=S["lens_words"], frame=S["frame_words"], lead=lead, hold=P["hold_words"],
                                          desc=desc, look=look, guardrails=CFG["guardrails"])
    else:
        p = LC["frames_prompt"].format(lens=S["lens_words"], shoes=CFG["shoes"], lead=lead, hold=P["hold_words"],
                                       desc=desc, look=look, guardrails=CFG["guardrails"])
    return " ".join(p.split()), P


ARM = sys.argv[sys.argv.index("--arm") + 1] if "--arm" in sys.argv else ""


def key_path(sid, which, seed):
    v = LC["shots"][sid].get("prompt_version", "") + ARM
    return GEN / f"{sid}_{which}{'_' + v if v else ''}_s{seed}.png"


def heading():
    LK.PROMPT_LOG.parent.mkdir(parents=True, exist_ok=True)
    if not LK.PROMPT_LOG.exists():
        LK.PROMPT_LOG.write_text(f"# M5 look test{', the second round' if ROUND else ''}: prompts and seeds\n\nVerbatim, in the order queued "
                                 f"(scripts/m5/looktest.py{' --round r2' if ROUND else ''}; config/{TEST}.json). Models and settings: "
                                 "config/m4_look.json `models`; route (b)'s graphs from scripts/m4_look.py.\n")


def job_keys(a):
    heading()
    GEN.mkdir(parents=True, exist_ok=True)
    seeds = [int(x) for x in a.seeds.split(",")] if a.seeds else KEY_SEEDS[:LC["keys_seeds"]]
    for seed in seeds:
        for sid in (a.shot.split(",") if a.shot else LC["shots"]):
            for which in ([w for w in key_names(sid) if not a.which or w in a.which.split(",")]):
                out = key_path(sid, which, seed)
                if out.exists():
                    continue
                if ARM == "hands" and not prep(sid)["keys"][which]["hands_map"]:
                    print(f"{out.name}: nothing joined at this key, no hands arm")
                    continue
                f = key_frame(sid, which)
                prompt, P = key_prompt(sid, which)
                if not a.dry_run:
                    gpu_guard()
                src = sd(sid) / "final" / f"{f:04d}.png"
                refs = LK.refs_for(a.dry_run)
                r0 = LK.up(src, f"{UP}_{sid}_final_{f:04d}.png", a.dry_run)
                mk = None
                hm = P["hands_map"] if ARM == "hands" else P["hold_map"]
                if hm:
                    mk = LK.up(ROOT / hm, f"{UP}_{sid}_hold{ARM}_{f:04d}.png", a.dry_run)
                g = LK.flux_graph(prompt, seed, W, H, refs=refs, init=r0, denoise=LC["denoise"], mask=mk,
                                  prefix=f"m5/{TEST[3:]}_{sid}_{which}")
                LK.take(f"{UP}_keys", g, out, {"seed": seed, "prompt": prompt, "shot": sid, "frame": f,
                                              "denoise": LC["denoise"], "init": str(src.relative_to(ROOT)),
                                              "refs": ["follow_ref_s42", "follow_face_s41"],
                                              "hold": {"who": P["holds"], "h": LC["hold"]["h"], "map": hm,
                                                       **({"hands_h": LC["shots"][sid].get("hands_h", LC["hands_hold"]["h"])} if ARM == "hands" else {})},
                                              "described": P["described"]}, a.dry_run)


def job_measure(a):
    import contextlib
    import io
    import crowd_take as CT
    res = {}
    for sid in (a.shot.split(",") if a.shot else LC["shots"]):
        for p in sorted(GEN.glob(f"{sid}_*.png")):
            parts = p.stem.split("_")
            which = parts[1]
            f = key_frame(sid, which)
            with contextlib.redirect_stdout(io.StringIO()):
                r = CT.skincheck(p, sd(sid) / "final", sd(sid), [f], OUT / "keys_measure" / p.stem, p.stem)
            res[p.stem] = {x["who"]: {k: x.get(k) for k in ("flag_stops", "flag_dL", "L_b", "L_t", "judged")}
                           for x in r["rows"] if x["part"] == "face"}
    old = json.loads((OUT / "keys_measure.json").read_text()) if (OUT / "keys_measure.json").exists() else {}
    old.update(res)
    (OUT / "keys_measure.json").write_text(json.dumps(old, indent=1))
    bar = CFG["crowd"]["take"]["skincheck"]["drawn_light"]
    for k, v in sorted(res.items()):
        hit = {w: (x["flag_stops"], x["L_b"], x["L_t"]) for w, x in v.items() if x["flag_stops"] is not None
               and x["flag_dL"] is not None and x["flag_stops"] >= bar["stops"] and x["flag_dL"] >= bar["dL"]}
        print(k, "drawn light:", hit or "-")


def key_file(sid, which, k):
    """A key by seed (the shot's current prompt version), by tag (v3_s118: <shot>_<which>_<tag>.png) or by a pass's
    full name."""
    import re
    if str(k).isdigit():
        return key_path(sid, which, int(k))
    if re.fullmatch(r"([vr]\d+[a-z]*_)?s\d+", str(k)):
        return GEN / f"{sid}_{which}_{k}.png"
    return GEN / f"{k}.png"


def take_path(sid, first, last, seed, mids=()):
    if ROUND:
        m = "-".join(k for _, k in mids)
        return sd(sid) / f"b_k{first}{'-' + m if m else ''}-{last}_s{seed}.mp4"
    return sd(sid) / f"b_k{first}-{last}_s{seed}.mp4"


def job_take(a):
    heading()
    sid = a.shot
    fr = window(sid)
    kf, kl = key_file(sid, "first", a.first), key_file(sid, "last", a.last)
    first = LK.up(kf, f"{UP}_{sid}_first_{a.first}.png", a.dry_run)
    last = LK.up(kl, f"{UP}_{sid}_last_{a.last}.png", a.dry_run)
    guide = LK.up(sd(sid) / "guides" / "depth.mp4", f"{UP}_{sid}_depth.mp4", a.dry_run)
    mids = [tuple(x.split("=")) for x in a.mids.split(",") if x]                 # name=key (r2)
    mid_in = []
    for m, k in mids:
        kp = key_file(sid, m, k)
        mid_in.append((LK.up(kp, f"{UP}_{sid}_{m}_{k}.png", a.dry_run), key_frame(sid, m) - fr[0], LC["mid_strength"]))
    S = LC["shots"][sid]
    prompt = LK.fill(S["video"].replace("{lead}", "{lead1}"), "2015", "lead1",
                     CFG["people"][S["lead_text"]]) + " " + SET["prompt"]
    if ROUND:
        prompt += " " + LC["guardrails_extra"]
    prompt = " ".join(prompt.split())
    seeds = [int(x) for x in a.seeds.split(",")] if a.seeds else [a.seed]
    for seed in seeds:
        if not a.dry_run:
            gpu_guard()
            LK.free()            # (FLUX and LTX don't fit together: the first takes faulted on LTX's load with FLUX resident)
        g = LK.ltx_graph(prompt, seed, len(fr), first=first, first_strength=SET["first_frame"], guide=guide,
                         guide_strength=SET["guide_strength"], mask=None, last=last, last_strength=SET["last_frame"],
                         fps=CFG["fps"], prefix=f"m5/{TEST[3:]}_{sid}_take", mids=mid_in)
        LK.take(f"{UP}_take", g, take_path(sid, a.first, a.last, seed, mids),
                {"seed": seed, "prompt": prompt, "shot": sid, "frames": len(fr), "window": [fr[0], fr[-1]],
                 "fps": CFG["fps"], "dial": SET, "guide": "depth (union IC-LoRA)",
                 "keys": [str(kf.relative_to(ROOT)), str(kl.relative_to(ROOT))],
                 **({"mids": [[str(key_file(sid, m, k).relative_to(ROOT)), key_frame(sid, m) - fr[0], LC["mid_strength"]]
                              for m, k in mids]} if mids else {})}, a.dry_run)


# ---------------------------------------------------------------- the checks

def hand_setup():
    """scripts/m4/hand_check.py on this test's shots: its camera and joints given from the shot (timemap.json, the M3
    joints at the scene time), its outputs in renders/m5/looktest/checks."""
    import hand_check as HC
    MC = HC.MC
    _sc = MC.shot_camera

    def shot_camera(sid):
        if sid not in LC["shots"]:
            return _sc(sid)
        T, rows = timemap(sid)
        fol, lead = LC["shots"][sid]["couple"]
        J = np.load(ROOT / "renders" / "m3" / "dance" / LC["shots"][sid]["span"] / "joints.npz")
        names = [str(n) for n in J["names"]]
        kp = joints_at(sid, [fol, lead])
        fr = window(sid)
        mats = np.array([rows[f][1] for f in fr])
        return dict(sid=sid, S={"couple": [fol, lead]}, C={"lens": T["lens"] * 36.0 / T["sensor_width"]},
                    names=names, kp=kp, frames=fr, mats=mats, size=tuple(T["size"]), hidden=[], side=1, fol=fol,
                    lead=lead)
    MC.shot_camera = shot_camera
    HC.OUT = OUT / "checks"
    HC.OUT.mkdir(parents=True, exist_ok=True)
    return HC


def job_check(a):
    import crowd_take as CT
    sid = a.shot
    tp = sd(sid) / a.take
    name = f"{sid}_{tp.stem}"
    r = CT.skincheck(tp, sd(sid) / "final", sd(sid), window(sid), OUT / "checks" / f"skin_{name}", name)
    print(f"{name}: {r['faces_measured']} faces, dark {r['dark_faces']}; flagged {r['flagged']} {r['flag_why']}")
    HC = hand_setup()
    HC.TAKES = [(name, sid, tp, f"../m5/{OUT.name}/{sid}")]
    HC.run(name, force=True, make_sheet=True, quiet=True)
    js = HC.OUT / f"{name}.json"
    if js.exists():
        print(HC.line(json.loads(js.read_text())))
    fl = HC.OUT / "flagged.jpg"
    if fl.exists():
        fl.replace(HC.OUT / f"hands_flagged_{name}.jpg")


# ---------------------------------------------------------------- the crop-arm pass (decisions 81)

_MRCNN = None


def instances(img):
    global _MRCNN
    import torch
    import torchvision
    from torchvision.models.detection import MaskRCNN_ResNet50_FPN_V2_Weights, maskrcnn_resnet50_fpn_v2
    if _MRCNN is None:
        torch.set_num_threads(8)
        _MRCNN = maskrcnn_resnet50_fpn_v2(weights=MaskRCNN_ResNet50_FPN_V2_Weights.COCO_V1).eval()
    with torch.no_grad():
        r = _MRCNN([torchvision.transforms.functional.to_tensor(img)])[0]
    return [(m[0].numpy() > 0.5, sc) for lab, sc, m in zip(r["labels"].tolist(), r["scores"].tolist(), r["masks"])
            if lab == 1 and sc >= LC["pass"]["score"]]


def grow(m, px):
    import cv2
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * px + 1, 2 * px + 1))
    return cv2.dilate(m.astype(np.uint8), k).astype(bool)


def pass_mask(sid, which, keyp, who, out):
    import cv2
    from PIL import Image
    PS = LC["pass"]
    f = key_frame(sid, which)
    ids, M = people_ids(sid, f)
    codes = {v["who"]: int(c) for c, v in M["codes"].items()}
    reg = ids == codes[who]
    inst = instances(Image.open(keyp).convert("RGB"))
    g = grow(reg, PS["grow_px"])
    cover = sorted(((int((m & g).sum()) / max(1, int(g.sum())), i) for i, (m, _) in enumerate(inst)), reverse=True)
    mine = cover[0][1] if cover and cover[0][0] >= PS["min_cover"] else None
    others = np.zeros_like(reg)
    for i, (m, _) in enumerate(inst):
        if i != mine and any(int((m & (ids == c)).sum()) for w, c in codes.items() if w != who):
            others |= m
    fol, lead = LC["shots"][sid]["couple"]
    main = (ids == codes[fol]) | (ids == codes[lead])
    m = (g | inst[mine][0]) if mine is not None else grow(reg, 20)
    m &= ~(others & ~g)
    m &= ~main
    m = grow(m, 4)
    soft = cv2.GaussianBlur(m.astype(np.float32), (0, 0), PS["feather_px"])
    soft[soft < 0.01] = 0
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((soft * 255).astype(np.uint8)).convert("RGB").save(out)
    return {"cover": round(cover[0][0], 3) if cover else None, "px": int(m.sum())}


def crop_box(mp):
    from PIL import Image
    al = np.asarray(Image.open(mp).convert("L")) > 0
    ys, xs = np.where(al)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    mg = int(0.33 * (y1 - y0))
    x0, x1, y0, y1 = x0 - mg, x1 + mg, y0 - mg, y1 + mg
    if (x1 - x0) < 0.75 * (y1 - y0):
        c, hw = (x0 + x1) / 2, 0.375 * (y1 - y0)
        x0, x1 = int(c - hw), int(c + hw)
    return max(0, x0), max(0, y0), min(W, x1), min(H, y1)


def crop_size(box):
    bw, bh = box[2] - box[0], box[3] - box[1]
    s = (1.0e6 / (bw * bh)) ** 0.5
    return max(16, int(round(bw * s / 16)) * 16), max(16, int(round(bh * s / 16)) * 16)


def job_pass(a):
    from PIL import Image
    heading()
    sid, which, who = a.shot, a.which, a.who
    PS = LC["pass"]
    seed = a.seed or PASS_SEEDS[0]
    keyp = key_file(sid, which, a.base)
    name = f"{sid}_{which}_{a.base}+{who}_s{seed}"
    mp = sd(sid) / "masks" / f"pass_{name}.png"
    info = pass_mask(sid, which, keyp, who, mp)
    box = crop_box(mp)
    cw, ch = crop_size(box)
    cin, cmk = sd(sid) / "masks" / f"crop_{name}.png", sd(sid) / "masks" / f"cropmask_{name}.png"
    Image.open(keyp).convert("RGB").crop(box).resize((cw, ch), Image.LANCZOS).save(cin)
    Image.open(mp).convert("RGB").crop(box).resize((cw, ch), Image.LANCZOS).save(cmk)
    ref = PS["portraits"].get(who)
    person = PS["people"].get(who) or describe(who)
    prompt = (PS["prompt_ref"] if ref else PS["prompt_noref"]).format(person=person, guardrails=CFG["guardrails"])
    if not a.dry_run:
        gpu_guard()
    r0 = LK.up(cin, f"m5lt_pass_{name}_in.png", a.dry_run)
    rm = LK.up(cmk, f"m5lt_pass_{name}_mask.png", a.dry_run)
    refs = [LK.up(ROOT / ref, f"m5lt_ref_{who}.png", a.dry_run)] if ref else []
    g = LK.flux_graph(prompt, seed, cw, ch, refs=refs, init=r0, denoise=PS["denoise"], mask=rm,
                      prefix=f"m5/looktest_pass_{sid}")
    craw = GEN / "raw" / f"{name}_crop.png"
    craw.parent.mkdir(parents=True, exist_ok=True)
    LK.take("m5lt_pass", g, craw, {"seed": seed, "prompt": prompt, "shot": sid, "frame": key_frame(sid, which),
                                   "who": who, "denoise": PS["denoise"], "init": str(keyp.relative_to(ROOT)),
                                   "mask": str(mp.relative_to(ROOT)), "refs": [ref] if ref else [],
                                   "crop": list(map(int, box)), "crop_size": [cw, ch], "mask_info": info}, a.dry_run)
    if a.dry_run:
        return
    k = np.asarray(Image.open(keyp).convert("RGB")).astype(np.float32)
    full = Image.open(keyp).convert("RGB")
    full.paste(Image.open(craw).convert("RGB").resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS), box[:2])
    al = np.asarray(Image.open(mp).convert("L")).astype(np.float32)[..., None] / 255
    o = k * (1 - al) + np.asarray(full).astype(np.float32) * al
    Image.fromarray(o.round().clip(0, 255).astype(np.uint8)).save(GEN / f"{name}.png")
    print("->", (GEN / f"{name}.png").relative_to(ROOT), info)


# ---------------------------------------------------------------- the decision aids

def hands_box(sid, f, pad=1.0, rows=None):
    """A box round the couple's hands at f (the rig's hand centres, projected): their joined hands, or both pairs."""
    HC = hand_setup()
    if rows is None:
        _, rows = HC.rig(sid)
    r = rows[window(sid).index(f)]
    pts = [r[w]["hand_px"][s] for w in ("her", "lead") for s in ("L", "R")]
    if r["joins"]:
        pts = [j[2] for j in r["joins"]] + pts[:0]
    P = np.array(pts, float)
    c = P.mean(0)
    span = max(np.ptp(P[:, 0]), np.ptp(P[:, 1]), 0.12 * W) * (1 + pad)
    span = max(span, 0.16 * W)
    x0, y0 = c[0] - span / 2, c[1] - span / 2 * 0.75
    return [int(x0), int(y0), int(x0 + span), int(y0 + span * 0.75)]


def cut(im, box, size):
    from PIL import Image
    b = Image.new("RGB", (box[2] - box[0], box[3] - box[1]))
    b.paste(im.crop((max(0, box[0]), max(0, box[1]), min(im.width, box[2]), min(im.height, box[3]))),
            (max(0, -box[0]), max(0, -box[1])))
    return b.resize(size, Image.LANCZOS)


def lift(im):
    from PIL import Image
    a = np.asarray(im).astype(np.float32) / 255
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    lin = np.clip(lin * 2, 0, 1)
    return Image.fromarray((np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055) * 255)
                           .astype(np.uint8))


def job_keysheet(a):
    """Per shot: each seed's first and last keys beside Blender's frame (the frame, then the hands and every described
    or held dancer cut out), with the check's numbers at the key."""
    import textwrap
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(FONT, 13)
    meas = json.loads((OUT / "keys_measure.json").read_text()) if (OUT / "keys_measure.json").exists() else {}
    for sid in (a.shot.split(",") if a.shot else LC["shots"]):
        P = prep(sid)
        HC = hand_setup()
        _, hrows = HC.rig(sid)
        for which in key_names(sid):
            f = key_frame(sid, which)
            K = P["keys"][which]
            tag = a.tag or (LC["shots"][sid].get("prompt_version") or "")
            keys_ = sorted(p for p in GEN.glob(f"{sid}_{which}_{tag + '_' if tag else ''}s*.png") if "+" not in p.stem)
            bl = Image.open(sd(sid) / "final" / f"{f:04d}.png").convert("RGB")
            held = set(K["holds"])
            flagged = set()
            bar = CFG["crowd"]["take"]["skincheck"]["drawn_light"]
            for p_ in keys_:
                for w_, x_ in meas.get(p_.stem, {}).items():
                    if x_.get("flag_stops") is not None and x_.get("flag_dL") is not None and \
                            x_["flag_stops"] >= bar["stops"] and x_["flag_dL"] >= bar["dL"] and \
                            K["seen"].get(w_, {}).get("skin") == "dark":
                        flagged.add(w_)
            who = [w for w in K["described"] if w in K["seen"] and w not in held] + sorted(flagged)
            who = list(dict.fromkeys(who))
            cols = [("Blender", bl, True)] + [(p_.stem[len(f"{sid}_{which}_"):], Image.open(p_).convert("RGB"), False)
                                              for p_ in keys_]
            fw, fh = 440, 242
            hb = hands_box(sid, f, rows=hrows)
            cw = 220
            rows_ = [("frame", None), ("hands", hb)] + [(w, None) for w in who]
            heights = {"frame": fh, "hands": int(cw * 0.75)}
            sheet = Image.new("RGB", (120 + len(cols) * (fw + 6), 30 + sum(heights.get(r[0], 160) + 18 for r in rows_)),
                              (12, 12, 12))
            d = ImageDraw.Draw(sheet)
            d.text((6, 6), f"{sid} {which} key ({f}): Blender (lifted x2 in the cut-outs) | seeds; holds: "
                           f"{', '.join(K['holds']) or 'none'}; the rig's joins: {K['joins']}", fill=(255, 225, 120),
                   font=font)
            y = 30
            for rn, box in rows_:
                hgt = heights.get(rn, 160)
                d.text((4, y + 4), rn, fill=(255, 255, 0), font=font)
                for j, (lab, im, isb) in enumerate(cols):
                    x = 120 + j * (fw + 6)
                    if rn == "frame":
                        sheet.paste(im.resize((fw, fh), Image.LANCZOS), (x, y + 16))
                        d.text((x + 2, y + 1), lab, fill=(255, 255, 0), font=font)
                    elif rn == "hands":
                        sheet.paste(cut(lift(im) if isb else im, hb, (cw * 2, hgt)), (x, y + 16))
                    else:
                        v = K["seen"][rn]
                        r_ = max(v["r"], 14)
                        bx = [int(v["x"] - 2.6 * r_), int(v["y"] - 1.8 * r_), int(v["x"] + 2.6 * r_), int(v["y"] + 4.2 * r_)]
                        sheet.paste(cut(lift(im) if isb else im, bx, (int(hgt * 5.2 / 6.0), hgt)), (x, y + 16))
                        if not isb:
                            m = meas.get(f"{sid}_{which}_{lab}", {}).get(rn)
                            if m and m.get("flag_stops") is not None:
                                d.text((x + int(hgt * 5.2 / 6.0) + 4, y + 20), f"{m['flag_stops']:+.2f} st\nL {m['L_b']}>{m['L_t']}",
                                       fill=(200, 200, 200), font=font)
                        else:
                            txt = describe(rn) or rn
                            d.multiline_text((x + int(hgt * 5.2 / 6.0) + 4, y + 20),
                                             "\n".join(textwrap.wrap(txt, 26)[:6]) + f"\nr {v['r']:.0f} px",
                                             fill=(200, 200, 200), font=font)
                y += hgt + 18
            pth = REVIEW / f"{TEST}_keys_{sid}_{which}{'_' + tag if tag else ''}.jpg"
            sheet.save(pth, quality=86)
            print("->", pth.relative_to(ROOT), sheet.size)


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def job_sbs(a):
    """Per shot: Blender (the animatic's scene at 1280 x 704) | the best take | a second take, trimmed to the shot,
    labelled, at speed and at half speed -> renders/m5/looktest/<shot>_sbs.mp4, _sbs_half.mp4."""
    import tempfile
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(FONT, 26)
    sid = a.shot
    fr = window(sid)
    sf = shot_frames(sid)
    takes = [x for x in a.take.split(",") if x]
    labels = a.labels.split("|") if a.labels else takes
    import crowd_take as CT
    tfs = [CT.frames_of(sd(sid) / t, len(fr)) for t in takes]
    tw, th = (960, 528) if ROUND else (640, 352)
    with tempfile.TemporaryDirectory() as td:
        for k, f in enumerate(sf):
            i = fr.index(f)
            ims = [Image.open(sd(sid) / "final" / f"{f:04d}.png").convert("RGB")] + [Image.fromarray(x[i]) for x in tfs]
            labs = ["Blender (the animatic's scene)"] + labels
            canvas = Image.new("RGB", (len(ims) * tw + (len(ims) - 1) * 4, th + 40), (10, 10, 10))
            dr = ImageDraw.Draw(canvas)
            for j, im in enumerate(ims):
                canvas.paste(im.resize((tw, th), Image.LANCZOS), (j * (tw + 4), 40))
                dr.text((j * (tw + 4) + 8, 6), labs[j], fill=(255, 235, 140), font=font)
            dr.text((canvas.width - 150, 6), f"{sid} {f}", fill=(200, 200, 200), font=font)
            canvas.save(Path(td) / f"{k:04d}.png")
        base = OUT / f"{sid}_sbs"
        ffmpeg("-framerate", "30", "-i", str(Path(td) / "%04d.png"), "-c:v", "libx264", "-crf", "16", "-pix_fmt",
               "yuv420p", str(base) + ".mp4")
        ffmpeg("-i", str(base) + ".mp4", "-vf", "setpts=2*PTS", "-r", "30", "-c:v", "libx264", "-crf", "16",
               "-pix_fmt", "yuv420p", str(base) + "_half.mp4")
    print("->", base.relative_to(ROOT), "(.mp4, _half.mp4)")


def job_handstrip(a):
    """For the eye, frame by frame through the holds: the couple's hands cut out every --step frames over the shot,
    Blender | each take, in rows of 8 -> renders/m5/looktest/eye/<shot>_hands_<n>.jpg (scratch-like, kept with the
    test)."""
    from PIL import Image, ImageDraw, ImageFont
    import crowd_take as CT
    font = ImageFont.truetype(FONT, 13)
    sid = a.shot
    fr = window(sid)
    takes = [x for x in a.take.split(",") if x]
    tfs = [CT.frames_of(sd(sid) / t, len(fr)) for t in takes]
    HC = hand_setup()
    _, hrows = HC.rig(sid)
    step = a.step or 2
    fs = [f for f in shot_frames(sid)][::step]
    cw, ch = 300, 225
    per = 8
    (OUT / "eye").mkdir(parents=True, exist_ok=True)
    for n0 in range(0, len(fs), per):
        chunk = fs[n0:n0 + per]
        im = Image.new("RGB", (60 + len(chunk) * (cw + 3), (1 + len(takes)) * (ch + 16)), (12, 12, 12))
        d = ImageDraw.Draw(im)
        for r_, lab in enumerate(["Blender"] + takes):
            d.text((2, r_ * (ch + 16) + ch // 2), lab[:9], fill=(255, 255, 0), font=font)
        for j, f in enumerate(chunk):
            i = fr.index(f)
            hb = hands_box(sid, f, rows=hrows)
            bl = lift(Image.open(sd(sid) / "final" / f"{f:04d}.png").convert("RGB"))
            ims = [bl] + [Image.fromarray(x[i]) for x in tfs]
            for r_, x in enumerate(ims):
                im.paste(cut(x, hb, (cw, ch)), (60 + j * (cw + 3), r_ * (ch + 16) + 16))
            jn = hrows[i]["joins"]
            d.text((60 + j * (cw + 3) + 2, 1), f"{f} rig: " + (",".join(f"{x[0]}{x[1]}" for x in jn) or "none"),
                   fill=(255, 255, 0), font=font)
        out = OUT / "eye" / f"{sid}_hands_{a.tag or 'takes'}_{n0 // per:02d}.jpg"
        im.save(out, quality=88)
    print("->", OUT / "eye", len(range(0, len(fs), per)), "sheets")


def job_handsheet(a):
    """review/m5_looktest_hands.jpg: per shot, the hold's key moments (--moments S:f,f;S:f), the hands cut out,
    Blender beside the takes named in --take (S=take1+take2;S=...)."""
    from PIL import Image, ImageDraw, ImageFont
    import crowd_take as CT
    font = ImageFont.truetype(FONT, 15)
    fb = ImageFont.truetype(FONT, 18)
    takes = {x.split("=")[0]: x.split("=")[1].split("+") for x in a.take.split(";") if x}
    labels = {x.split("=")[0]: x.split("=")[1].split("+") for x in a.labels.split(";") if x} if a.labels else {}
    moms = {x.split(":")[0]: [int(v) for v in x.split(":")[1].split(",")] for x in a.moments.split(";") if x}
    cw, ch = 300, 225
    blocks = []
    for sid, fs in moms.items():
        fr = window(sid)
        tl = takes.get(sid, [])
        tfs = [CT.frames_of(sd(sid) / t, len(fr)) for t in tl]
        HC = hand_setup()
        _, hrows = HC.rig(sid)
        labs = ["Blender"] + labels.get(sid, tl)
        blk = Image.new("RGB", (200 + len(fs) * (cw + 4), 34 + len(labs) * (ch + 18)), (12, 12, 12))
        d = ImageDraw.Draw(blk)
        d.text((6, 0), f"{sid}: {CAMS[sid]['picture']}   (rig: LR = his left hand in her right, RL = his right in her left; "
                       "Blender lifted x2)", fill=(255, 225, 120), font=fb)
        for r_, lab in enumerate(labs):
            d.multiline_text((6, 34 + r_ * (ch + 18) + ch // 2 - 10), lab.replace(" ", "\n", 2)[:60], fill=(255, 255, 0),
                             font=font)
        for j, f in enumerate(fs):
            i = fr.index(f)
            hb = hands_box(sid, f, rows=hrows)
            ims = [lift(Image.open(sd(sid) / "final" / f"{f:04d}.png").convert("RGB"))] + [Image.fromarray(x[i]) for x in tfs]
            jn = hrows[i]["joins"]
            d.text((200 + j * (cw + 4), 34 - 16), f"frame {f}   rig: " + (" + ".join(f"{x[0]}{x[1]}" for x in jn) or "no hold"),
                   fill=(220, 220, 220), font=font)
            for r_, x in enumerate(ims):
                blk.paste(cut(x, hb, (cw, ch)), (200 + j * (cw + 4), 34 + r_ * (ch + 18) + 2))
        blocks.append(blk)
    sheet = Image.new("RGB", (max(b.width for b in blocks), sum(b.height + 10 for b in blocks)), (30, 30, 30))
    y = 0
    for b in blocks:
        sheet.paste(b, (0, y))
        y += b.height + 10
    pth = REVIEW / f"{TEST}_hands.jpg"
    sheet.save(pth, quality=88)
    print("->", pth.relative_to(ROOT), sheet.size)


def hands_centre(sid, f):
    """The joined hands' middle at f in the frame's pixels (the rig's joins; with none, his left and her right hand)."""
    fol, lead = LC["shots"][sid]["couple"]
    P = hands_px(sid, f)
    j = next(x for ff, x in joins(sid) if ff == f) or [["L", "R", 0]]
    pts = [q for ls, fs, _ in j for q in P[(lead, ls)] + P[(fol, fs)]]
    return np.array(pts).mean(0)


def job_crops(a):
    """The joined hands at 4x (--step for another factor) on the same frames: a row each for Blender (lifted x2), the keys
    (--keys tags; only at the key frames) and the takes -> <out>/<shot>_hands4x_<tag>.jpg. S["crop_px"]: the box cut."""
    from PIL import Image, ImageDraw, ImageFont
    import crowd_take as CT
    font = ImageFont.truetype(FONT, 22)
    sid = a.shot
    fr = window(sid)
    fs = [int(x) for x in a.frames.split(",")]
    z = a.step or 4
    bw, bh = LC["shots"][sid]["crop_px"]
    takes = [x for x in a.take.split(",") if x]
    tfs = [CT.frames_of(sd(sid) / t, len(fr)) for t in takes]
    tags = [x for x in a.keys.split(",") if x]
    byf = {key_frame(sid, w): w for w in key_names(sid)}
    rows = ["Blender x2"] + [f"key {t}" for t in tags] + [t.rsplit("_", 1)[-1][:-4] + " take" for t in takes]
    cw, ch = bw * z, bh * z
    im = Image.new("RGB", (150 + len(fs) * (cw + 6), 40 + len(rows) * (ch + 6)), (12, 12, 12))
    d = ImageDraw.Draw(im)
    for r, lab in enumerate(rows):
        d.multiline_text((6, 40 + r * (ch + 6) + ch // 2), lab.replace(" ", "\n"), fill=(255, 255, 0), font=font)
    for j, f in enumerate(fs):
        c = hands_centre(sid, f)
        bx = [int(c[0] - bw / 2), int(c[1] - bh / 2)]
        bx += [bx[0] + bw, bx[1] + bh]
        jn = next(x for ff, x in joins(sid) if ff == f)
        x = 150 + j * (cw + 6)
        d.text((x, 8), f"{sid} {f}  rig: " + (" + ".join(q[0] + q[1] for q in jn) or "no hold"), fill=(255, 255, 0), font=font)
        ims = [lift(Image.open(sd(sid) / "final" / f"{f:04d}.png").convert("RGB"))]
        for t in tags:
            kp = GEN / f"{sid}_{byf[f]}_{t}.png" if f in byf else None
            ims.append(Image.open(kp).convert("RGB") if kp is not None and kp.exists() else None)
        ims += [Image.fromarray(t[fr.index(f)]) for t in tfs]
        for r, q in enumerate(ims):
            if q is not None:
                im.paste(cut(q, bx, (cw, ch)), (x, 40 + r * (ch + 6)))
    out = OUT / f"{sid}_hands{z}x{'_' + a.tag if a.tag else ''}.jpg"
    if out.exists():
        raise SystemExit(f"{out} exists: give another --tag")
    im.save(out, quality=90)
    print("->", out.relative_to(ROOT), im.size)


def job_reel(a):
    """review/m5_looktest_hands.mp4: the three shots' side-by-sides at half speed, each led by a 1.5 s card."""
    import tempfile
    from PIL import Image, ImageDraw, ImageFont
    fb = ImageFont.truetype(FONT, 34)
    font = ImageFont.truetype(FONT, 24)
    parts = []
    with tempfile.TemporaryDirectory() as td:
        for sid in a.shot.split(","):
            src = OUT / f"{sid}_sbs_half.mp4"
            wh = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                 "stream=width,height", "-of", "csv=p=0", str(src)], capture_output=True, text=True).stdout.strip()
            w_, h_ = (int(v) for v in wh.split(","))
            card = Image.new("RGB", (w_, h_), (8, 8, 8))
            d = ImageDraw.Draw(card)
            d.text((40, h_ // 2 - 60), f"{sid}: {CAMS[sid]['picture']}", fill=(255, 230, 150), font=fb)
            d.text((40, h_ // 2), (a.labels.split("|")[a.shot.split(',').index(sid)] if a.labels else "")[:150],
                   fill=(220, 220, 220), font=font)
            d.text((40, h_ // 2 + 40), "half speed; Blender | best take | second take", fill=(180, 180, 180), font=font)
            cp = Path(td) / f"card_{sid}.png"
            card.save(cp)
            cv = Path(td) / f"card_{sid}.mp4"
            ffmpeg("-loop", "1", "-i", str(cp), "-t", "1.5", "-r", "30", "-c:v", "libx264", "-crf", "16", "-pix_fmt",
                   "yuv420p", str(cv))
            parts += [cv, src]
        lst = Path(td) / "list.txt"
        lst.write_text("".join(f"file '{p}'\n" for p in parts))
        out = REVIEW / f"{TEST}_hands.mp4"
        ffmpeg("-f", "concat", "-safe", "0", "-i", str(lst), "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
               "-r", "30", str(out))
    print("->", out.relative_to(ROOT))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job")
    ap.add_argument("--shot", default="")
    ap.add_argument("--seeds", default="")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--first", default="")
    ap.add_argument("--last", default="")
    ap.add_argument("--take", default="")
    ap.add_argument("--labels", default="")
    ap.add_argument("--moments", default="")
    ap.add_argument("--tag", default="")
    ap.add_argument("--step", type=int, default=0)
    ap.add_argument("--which", default="")
    ap.add_argument("--who", default="")
    ap.add_argument("--base", default="")
    ap.add_argument("--round", default="")
    ap.add_argument("--arm", default="")
    ap.add_argument("--mids", default="")
    ap.add_argument("--frames", default="")
    ap.add_argument("--keys", default="")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    {"prep": job_prep, "keys": job_keys, "measure": job_measure, "take": job_take, "check": job_check,
     "keysheet": job_keysheet, "sbs": job_sbs, "handstrip": job_handstrip, "handsheet": job_handsheet,
     "reel": job_reel, "pass": job_pass, "crops": job_crops}[a.job](a)


if __name__ == "__main__":
    main()
