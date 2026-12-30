"""M5 look test 3 (human interventions 120, decisions 250): the generated look on six cuts that stand for the rest of the video, moving, with the look held through each cut.
The route (production log 229 and 231): Wan 2.2's low-noise model started from the render itself at sigma 0.80, so every frame has the render under it; the main couple's hands let in
only from 0.56, signs kept as rendered. What Ignore All's hybrid taught (its production log 100 to 107, read for method only), and what stands for it here:
- pieces of one cut must start from the same picture, never from a second drawing of it: a cut longer than one window goes on from the end of the window before, whose last frames are
  handed over and kept (mask 0) while the rest is made;
- the light must stay the render's: each frame's colour is scaled so that it stands to the render as it does over the whole cut (`steady`; Wan's first frames come out bright);
- the drift is measured on the surface itself (run50.py's co and id passes), not by eye alone.
Usage: .venv/bin/python -I scripts/m5/look3.py prep [shots] | run [shots] [--seed n] [--dry-run] | join [shots] [--seed n] | drift [shots] [--seed n]
--rev b: the shot's second try (its "rev": {"b": ...} in the config laid over it: prompt, soft_objects, negative_add, sigma), files named wan80b.
Config config/m5_looktest3.json. Takes assets/gen/m5/looktest3/, frames and clips renders/m5/looktest3/, prompts log/prompts/m5_looktest3.md."""
import json
import os
import subprocess
import sys
from pathlib import Path

os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import cv2  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "scripts/m5"), str(ROOT / "scripts")]
import vidtest as VT  # noqa: E402

LK, G, o = VT.LK, VT.G, VT.o
C = json.loads((ROOT / os.environ.get("M5_LOOK", "config/m5_looktest3.json")).read_text())        # (the video itself: config/m5_look.json, through scripts/m5/look.py)
OUT, GEN = ROOT / C.get("out", "renders/m5/looktest3"), ROOT / C.get("gen", "assets/gen/m5/looktest3")
LK.OUT, LK.PROMPT_LOG = OUT, ROOT / C.get("prompts", "log/prompts/m5_looktest3.md")
A = C["wan"]
W, H = 1280, 720
ARM = "wan80"
REV = sys.argv[sys.argv.index("--rev") + 1] if "--rev" in sys.argv else ""
if REV:
    ARM += REV
    A = {**A, **C.get("wan_" + REV, {})}
    C["shots"] = {s: {**v, **v["rev"][REV]} for s, v in C["shots"].items() if REV in v.get("rev", {})}
LO = VT.t_of(A["hold"]) / VT.t_of(A["sigma"])
BASE = VT.t_of(A.get("base", A["sigma"])) / VT.t_of(A["sigma"])          # (a try whose sigma is higher than the picture's own: only loose_objects are drawn from the top)
_valid = LK.validate                                                     # (the save node's nested options have dotted names, which the cached schema doesn't list; ComfyUI checks them itself)
LK.validate = lambda g, label="": _valid({k: {**n, "inputs": {a: b for a, b in n["inputs"].items() if "." not in a}} for k, n in g.items()}, label)
rd = lambda p: cv2.imread(str(p), cv2.IMREAD_UNCHANGED)


def words(s, a=None):
    """the shot's words; {face}: the lead's, another man's in each still ("faces" by the first frame of its window: the identity drift of chorus 2), and what they do together for the take"""
    S, F = C["shots"][s], C["people"]["follow"]
    return " ".join([S["prompt"].format(face=S.get("faces", {}).get(str(a), S.get("face", "")), look=C["looks"][S["year"]], follow=F, follow_cap=F[:1].upper() + F[1:]), C["photo"], LK.CFG["guardrails"]])


def plan(s):
    """the padded list of song frames (four mirrored ones ahead) and the windows [(start, length, frames kept from the window before)]"""
    a, b = C["shots"][s]["frames"]
    P = [a + A["pad"] - j for j in range(A["pad"])] + list(range(a, b + 1))
    if len(P) <= A["longest_single"]:
        P += [b] * (-(len(P) - 1) % 4)
        return P, [(0, len(P), 0)]
    n, w = A["window"], [(0, A["window"], 0)]
    while w[-1][0] + n < len(P):
        e = w[-1][0] + n
        q = min(e - A["overlap"], len(P) - n)
        w.append((q, n, 1 + 4 * ((e - q - 1) // 4)))
    return P, w


def src(s):
    return OUT / "in" / s


def passes(s):
    p = json.loads((src(s) / "passes.json").read_text())
    p["objects"] = {int(k): v for k, v in p["objects"].items()}
    p["people"] = {int(k): v for k, v in p["people"].items()}
    return p


def ids(s, f):
    k = rd(src(s) / "id" / f"{f:04d}.png")[:, :, ::-1].astype(int)
    return k[:, :, 0] + 256 * k[:, :, 1], k[:, :, 2]


def hands(s, f, ps):
    """the main couple's hands: the ends of the body mesh's own box, side to side"""
    P, ob = ps["people"], ps["objects"]
    k, _ = ids(s, f)
    co = rd(src(s) / "co" / f"{f:04d}.exr")[:, :, ::-1]
    who = [n for n, p in P.items() if any(h in p["rig"] for h in C["shots"][s]["held_people"])]
    body = np.isin(k, [i for i, x in ob.items() if x["person"] in who and x["skin"]])
    return body & (np.abs(co[:, :, 0] - .5) > .5 - C.get("hand_share", .11))


def hold(s, f, ps):
    """1: drawn freely; LO: from sigma 0.56 on; 0: as rendered"""
    k, who = ids(s, f)
    m = np.full((H, W), BASE, np.float32)
    q = np.isin(k, [i for i, x in ps["objects"].items() if any(n in x["name"].lower() and p in ps["people"].get(x["person"], {"rig": ""})["rig"] for n, p in C["shots"][s].get("loose_objects", []))])
    if C["shots"][s].get("loose_people"):                                                    # everybody, whole (and a little around them: new hair and clothes reach past the old outlines)
        q = cv2.dilate((who > 0).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    if q.any():
        m += (1 - BASE) * cv2.GaussianBlur(q.astype(np.float32), (0, 0), 1.5)
    for name, sg in C["shots"][s].get("soft_people", {}).items():                            # let in only from their own sigma on (the clones: one face, one haircut, one set of clothes)
        q = np.isin(who, [i for i, x in ps["people"].items() if name in x["rig"]])
        m = np.minimum(m, 1 - cv2.GaussianBlur(cv2.dilate(q.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.5) * (1 - VT.t_of(sg) / VT.t_of(A["sigma"])))
    for q, v, g, b in ((hands(s, f, ps), LO, 12, 5), (np.isin(k, [i for i, x in ps["objects"].items() if any(n in x["name"].lower() for n in C["shots"][s]["keep_objects"])]), 0., 3, 1.5),
                       (np.isin(k, [i for i, x in ps["objects"].items() if any(n in x["name"].lower() for n in C["shots"][s].get("soft_objects", []))]), LO, 1, 1.5)):
        if q.any():
            q = cv2.GaussianBlur(cv2.dilate(q.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * g + 1,) * 2)).astype(np.float32), (0, 0), b)
            m = np.minimum(m, 1 - q * (1 - v))
    return m


def video(path, it, h=None):
    q = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{h or H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "4", "-preset",
                          "fast", "-pix_fmt", "yuv444p", str(path)], stdin=subprocess.PIPE)
    for im in it:
        q.stdin.write(im.astype(np.uint8).tobytes())
    q.stdin.close()
    assert q.wait() == 0, path


def frame(s, f):
    im = rd((ROOT / C["shots"][s]["frames_from"] if "frames_from" in C["shots"][s] else src(s) / "frames") / f"{f:04d}.png")[:, :, :3]
    return im if im.shape[:2] == (H, W) else cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)


def prep(s):
    P, w = plan(s)
    ps = passes(s)
    m = {f: hold(s, f, ps) for f in sorted(set(P))}
    fs = sorted(m)
    m = {f: np.min([m[g] for g in fs if abs(g - f) <= 2], 0) for f in fs}                    # (Wan's frames go in fours)
    video(OUT / f"in/{s}_mask{REV}.mp4", (np.repeat((m[f] * 255 + .5).astype(np.uint8)[:, :, None], 3, 2) for f in P))
    print("PREP", s, len(P), "frames, windows", w, "held share", round(float(np.mean([(m[f] < .7).mean() for f in fs])), 3), flush=True)


def wan(seed, vid, mask, prompt, neg=""):
    g = G()
    m = o(g.add("ModelSamplingSD3", model=o(g.add("UNETLoader", unet_name="wan2.2_t2v_low_noise_14B_fp8_scaled.safetensors", weight_dtype="default")), shift=A["shift"]))
    te = o(g.add("CLIPLoader", clip_name="umt5_xxl_fp16.safetensors", type="wan", device="default"))
    vae = o(g.add("VAELoader", vae_name="wan_2.1_vae.safetensors"))
    lat = o(g.add("VAEEncode", pixels=o(g.add("GetVideoComponents", video=o(g.add("LoadVideo", file=vid)))), vae=vae))
    mk = o(g.add("ImageToMask", image=o(g.add("GetVideoComponents", video=o(g.add("LoadVideo", file=mask)))), channel="red"))
    lat = o(g.add("SetLatentNoiseMask", samples=lat, mask=mk))
    k = g.add("KSampler", model=o(g.add("DifferentialDiffusion", model=m)), seed=seed, steps=A["steps"], cfg=A["cfg"], sampler_name=A["sampler"], scheduler=A["scheduler"],
              positive=o(g.add("CLIPTextEncode", text=prompt, clip=te)), negative=o(g.add("CLIPTextEncode", text=C["negative"] + neg, clip=te)), latent_image=lat, denoise=round(VT.t_of(A["sigma"]), 3))
    dec = g.add("VAEDecodeTiled", samples=o(k), vae=vae, tile_size=768, overlap=64, temporal_size=4096, temporal_overlap=64)
    g.add("SaveVideo", video=o(g.add("CreateVideo", images=o(dec), fps=30.0)), filename_prefix="m5/look3", format="mp4",
          **{"format.codec": "h264", "format.codec.encoding": "re-encode", "format.codec.encoding.crf": 4.})    # (its own 18 leaves blocks in the dark)
    return g.g


def bgr(p, n=999):
    c, L = cv2.VideoCapture(str(p)), []
    while len(L) < n:
        ok, im = c.read()
        if not ok:
            return L
        L.append(im)
    return L


def take(s, i, seed):
    return GEN / f"{s}_{ARM}_w{i}_s{seed}.mp4"


def run(s, seed, dry):
    GEN.mkdir(parents=True, exist_ok=True)
    if not LK.PROMPT_LOG.exists() and not dry:
        LK.PROMPT_LOG.write_text("# M5 look test 3: prompts and seeds\n\nVerbatim, in the order queued (scripts/m5/look3.py, config/m5_looktest3.json).\n")
    P, w = plan(s)
    M = bgr(OUT / f"in/{s}_mask{REV}.mp4") if not dry else []
    for i, (q, n, kept) in enumerate(w):
        v, mv = OUT / f"in/{s}_{ARM}_w{i}_s{seed}.mp4", OUT / f"in/{s}_{ARM}_w{i}_s{seed}_mask.mp4"
        if not dry and not take(s, i, seed).exists():
            before = bgr(take(s, i - 1, seed))[q - w[i - 1][0]:][:kept] if kept else []
            assert len(before) == kept, (s, i, len(before), kept)
            video(v, before + [frame(s, f) for f in P[q + kept:q + n]])
            soft = [M[q + j] * (max((j - 1) // 4 + 1 - (kept + 3) // 4 + 4, 0) / 4) for j in range(kept)] if REV else [np.zeros((H, W, 3), np.uint8)] * kept   # (a second try lets the hand-over go
            video(mv, soft + M[q + kept:q + n])                                                                         # over its last three latent frames, a quarter, a half and three quarters)
        LK.take("m5l3", wan(seed, LK.up(v, v.name, dry), LK.up(mv, mv.name, dry), words(s), C["shots"][s].get("negative_add", "")), take(s, i, seed), {"seed": seed, "prompt": words(s), "negative": C["negative"] + C["shots"][s].get("negative_add", ""), "shot": s,
                "song_frames": [P[q], P[q + n - 1]], "window": i, "kept_from_before": kept, "arm": ARM, **{k: A[k] for k in ("sigma", "hold", "shift", "steps", "cfg", "pad")}}, dry)


def join(s, seed):
    """the windows put together (cross-faded over eight of the frames they share), the mirrored frames dropped, and the light held to the render's"""
    P, w = plan(s)
    a, b = C["shots"][s]["frames"]
    J = {}
    for i, (q, n, kept) in enumerate(w):
        L = bgr(take(s, i, seed))
        assert len(L) == n, (s, i, len(L), n)
        for j, im in enumerate(L):
            x = q + j
            t = 1. if not kept else min(max((j - (kept - 13)) / 13, 0), 1) if REV else min(max((j - (kept - 11)) / 8, 0), 1)
            J[x] = im.astype(np.float32) if t == 1 else J[x] * (1 - t) + im * t
    d = OUT / "out" / f"{s}_{ARM}_s{seed}"
    d.mkdir(parents=True, exist_ok=False)
    J = {P[x]: im for x, im in sorted(J.items(), reverse=True) if x >= A["pad"] and x < A["pad"] + b - a + 1}
    r = {f: np.log((im.mean((0, 1)) + 1) / (frame(s, f).astype(np.float32).mean((0, 1)) + 1)) for f, im in J.items()}
    mid = np.median([r[f] for f in range(a + 4, b + 1)], 0)
    g = {f: np.exp(mid - r[f]) for f in r}
    for f, im in J.items():
        cv2.imwrite(str(d / f"{f:04d}.png"), np.clip(im * g[f] + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    print("JOIN", s, len(J), "frames; light against the render", np.exp(mid[::-1]).round(3), "corrections", round(float(min(v.min() for v in g.values())), 3), "to",
          round(float(max(v.max() for v in g.values())), 3), "first four", [g[f].mean().round(3) for f in range(a, a + 4)], flush=True)


def drift(s, d, step=8, n=60000):
    """how far each person's (and the room's) look moves from the cut's middle frame: the take over the render, in log light, smoothed 3 px, compared at the same points of the surface"""
    from scipy.spatial import cKDTree
    ps, (a, b) = passes(s), C["shots"][s]["frames"]
    rng, d = np.random.default_rng(41), Path(d)
    lin = lambda im: cv2.GaussianBlur((im.astype(np.float32) / 255) ** 2.2 + .004, (0, 0), 3)

    def at(f):
        k, p = ids(s, f)
        co = rd(src(s) / "co" / f"{f:04d}.exr")[:, :, ::-1].astype(np.float32)
        e = cv2.erode((cv2.morphologyEx(k.astype(np.float32), cv2.MORPH_GRADIENT, np.ones((3, 3))) == 0).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        q = np.log(lin(rd(d / f"{f:04d}.png")[:, :, :3])) - np.log(lin(frame(s, f)))
        return np.concatenate([co * np.where(p[:, :, None] > 0, 1.7, 1), k[:, :, None] * 10.], 2), q, p, e & (k > 0)
    c0 = (a + b) // 2
    X0, Q0, _, E0 = at(c0)
    T = cKDTree(X0[E0])
    q0, res = Q0[E0], {}
    for f in sorted(set(range(a, b + 1, step)) | {b}):
        X, Q, p, E = at(f)
        i = np.flatnonzero(E)
        i = rng.choice(i, min(n, len(i)), replace=False)
        dd, j = T.query(X.reshape(-1, 4)[i], distance_upper_bound=.03, workers=4)
        ok = np.isfinite(dd)
        v = Q.reshape(-1, 3)[i[ok]] - q0[j[ok]]
        pp = p.ravel()[i[ok]]
        for w in np.unique(pp):
            z = pp == w
            if z.sum() >= 80:
                res.setdefault(int(w), {})[f] = [round(float(x), 3) for x in np.median(v[z], 0)[::-1]] + [round(float(np.median(np.abs(v[z]))), 3), int(z.sum())]
    name = lambda w: "room" if not w else ps["people"][w]["rig"]
    out = {name(w): r for w, r in res.items()}
    (OUT / "checks").mkdir(exist_ok=True)
    (OUT / f"checks/drift_{d.name}.json").write_text(json.dumps(out))
    rows = sorted(((max(np.abs(x[:3]).max() for x in r.values()), n_, len(r), max(x[4] for x in r.values())) for n_, r in out.items()), reverse=True)
    for m, n_, c, z in rows[:12]:
        print(f"DRIFT {d.name} {n_[:44]:44s} largest colour change {m:.3f} log ({np.exp(m) * 100 - 100:.0f} %) over {c} frames, {z} points", flush=True)
    return out


if __name__ == "__main__":
    av, sd = [x for x in sys.argv[1:] if not x.startswith("--")], VT.LK.SEEDS["m5_looktest3"][0]
    if "--seed" in sys.argv:
        sd = int(sys.argv[sys.argv.index("--seed") + 1])
        av.remove(str(sd))
    if REV:
        av.remove(REV)
    S = av[1].split(",") if len(av) > 1 else list(C["shots"])
    for s in S:
        {"prep": lambda: prep(s), "run": lambda: run(s, sd, "--dry-run" in sys.argv), "join": lambda: join(s, sd), "drift": lambda: drift(s, OUT / "out" / f"{s}_{ARM}_s{sd}")}[av[0]]()
