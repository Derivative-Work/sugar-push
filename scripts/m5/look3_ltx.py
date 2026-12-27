"""M5 look test 3, the second route: Ignore All's way of holding a look (its production log 94 to 107, read for method only) with our own exact motion in place of its optical flow.
FLUX.2 [dev] draws the cut's first frame as a photograph over the render (denoise 0.6, route (b)'s key step); that one picture is carried to later frames by the surface itself (run50.py's
co, fi and id passes), and only what the first frame doesn't show is drawn there (`holes`); LTX-2.3 goes from key to key under the render's depth (the union-control IC-LoRA).
Usage: .venv/bin/python -I scripts/m5/look3_ltx.py keys [shots] [--seed n] | carry [shots] --seed n | holes [shots] --seed n | take [shots] --seed n | join [shots] --seed n   [--dry-run]
Config config/m5_looktest3.json ("ltx"); keys and takes assets/gen/m5/looktest3/, the rest renders/m5/looktest3/; prompts log/prompts/m5_looktest3.md. LTX is 1280 x 704: 8 rows off the
top and the bottom, put back black in the joined frames."""
import json
import sys
from pathlib import Path

ARGS = list(sys.argv)
sys.argv = sys.argv[:1] + ["none"]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import look3 as L3  # noqa: E402
sys.argv = ARGS
import cv2  # noqa: E402
import numpy as np  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

LK, C, OUT, GEN, ROOT, W, H, rd = L3.LK, L3.C, L3.OUT, L3.GEN, L3.ROOT, L3.W, L3.H, L3.rd
X = C["ltx"]
FIRST = "f" if "--first" in sys.argv else ""
DRY = "--dry-run" in sys.argv
REFS = [ROOT / "assets/gen/m4/ref/follow_ref_s42.png", ROOT / "assets/gen/m4/ref/follow_face_s41.png"]


def crop(im):
    return im[8:712]


def windows(s):
    """[(first song frame, last, LTX's frame count)]: the cut in pieces of at most X["longest"] frames that meet on one frame, each 8k+1 long (the last one padded with its last frame)"""
    a, b = C["shots"][s]["frames"]
    n = -(-(b - a) // (X["longest"] - 1))
    st = -(-((b - a) / n) // 8) * 8
    out, x = [], a
    while x < b:
        y = int(min(x + st, b))
        out.append((x, y, int(-(-(y - x) // 8) * 8 + 1)))
        x = y
    return out


def key_frames(s):
    return [w[0] for w in windows(s)] + [windows(s)[-1][1]]


def kprompt(s):
    S = C["shots"][s]
    ref = " The woman with the long straight dark-brown hair is the woman in images 1 and 2: her face, hair and build." if "follow3" in S["held_people"] else ""
    return "A photograph, nothing computer-generated. " + L3.words(s) + ref + " Every dancer keeps their own skin tone: dark skin stays dark brown, light skin light."


def key(s, seed):
    return GEN / f"{s}_key_s{seed}.png"


def keys(s, seed):
    a = C["shots"][s]["frames"][0]
    d = OUT / "keys"
    d.mkdir(parents=True, exist_ok=True)
    ps = L3.passes(s)
    im, m = d / f"{s}_{a}_render.png", d / f"{s}_{a}_hold.png"
    cv2.imwrite(str(im), crop(L3.frame(s, a)))
    h = L3.hold(s, a, ps)
    cv2.imwrite(str(m), np.repeat((crop(np.where(h < .999, np.minimum(h, 1 - (1 - h) * (1 - X["key_hold"]) / (1 - L3.LO)), 1)) * 255 + .5).clip(0, 255).astype(np.uint8)[:, :, None], 3, 2))
    refs = [LK.up(r, "m5l3_" + r.name, DRY) for r in REFS] if "follow3" in C["shots"][s]["held_people"] else []
    LK.take("m5l3k", LK.flux_graph(kprompt(s), seed, W, 704, refs=refs, init=LK.up(im, "m5l3_" + im.name, DRY), denoise=X["key_denoise"], prefix="m5/look3_key", mask=LK.up(m, "m5l3_" + m.name, DRY)),
            key(s, seed), {"seed": seed, "prompt": kprompt(s), "shot": s, "frame": a, "denoise": X["key_denoise"], "hold": X["key_hold"], "refs": [r.name for r in REFS] if refs else []}, DRY)


_T = {}


def surf(s, f, ps):
    """every pixel's place on its surface, in metres or so, objects far apart: (H, W, 4), and who (object, person)"""
    k, p = L3.ids(s, f)
    co = rd(L3.src(s) / "co" / f"{f:04d}.exr")[:, :, ::-1].astype(np.float32)
    fi = rd(L3.src(s) / "fi" / f"{f:04d}.exr")[:, :, ::-1].astype(np.float32) * 4
    w = fi + 4 * np.round((co + np.array(ps["corner"], np.float32) - fi) / 4)
    q = np.where(p[:, :, None] > 0, co * 1.7, w)
    return np.concatenate([q, np.where(p > 0, k * 50., 0)[:, :, None].astype(np.float32)], 2), k, p


def carry(s, still, f0, f, reach=.012):
    """the still of frame f0 on frame f: each pixel takes the still's colour at its own surface point, scaled by how the render's own light has changed there (smoothed 9 px); returns
    the picture and what the still doesn't show (1 = unknown)"""
    ps = L3.passes(s)
    lin = lambda im: (im.astype(np.float32) / 255) ** 2.2
    if (s, f0) not in _T:
        A, k, p = surf(s, f0, ps)
        e = np.ones((H, W), bool)
        _T[s, f0] = (cKDTree(A.reshape(-1, 4)), k)
    T, _ = _T[s, f0]
    B, k, p = surf(s, f, ps)
    r = np.where(p > 0, reach, reach * 2.5).ravel()
    d, i = T.query(B.reshape(-1, 4), k=3, distance_upper_bound=.04, workers=6)
    ok = np.isfinite(d) & (d < r[:, None])
    ii, w = np.where(ok, i, 0), np.where(ok, 1 / (d + 1e-3) ** 2, 0).astype(np.float32)
    sw = w.sum(1)
    S = lin(still).reshape(-1, 3)
    R0, R1 = (cv2.GaussianBlur(lin(L3.frame(s, x)), (0, 0), 9) + .003 for x in (f0, f))
    c = (S[ii] * w[:, :, None]).sum(1) / np.maximum(sw, 1e-9)[:, None]
    g = R1.reshape(-1, 3) / ((R0.reshape(-1, 3)[ii] * w[:, :, None]).sum(1) / np.maximum(sw, 1e-9)[:, None] + 1e-9)
    c = (c * np.clip(g, .4, 2.5)).reshape(H, W, 3)
    miss = (sw == 0).reshape(H, W)
    miss = cv2.morphologyEx(miss.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)) > 0
    # what isn't shown: the render, at the still's own exposure against it (per person or room, by object where it's known at all)
    m = np.median(np.log((cv2.GaussianBlur(lin(still), (0, 0), 9) + .003) / R0).reshape(-1, 3), 0)
    fill = lin(L3.frame(s, f)) * np.exp(m)
    small = (sw == 0).reshape(H, W) & ~miss
    c[(sw == 0).reshape(H, W)] = fill[(sw == 0).reshape(H, W)]
    if small.any():
        u8 = (np.clip(c, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)
        u8 = cv2.inpaint(u8, small.astype(np.uint8), 2, cv2.INPAINT_TELEA)
        return u8, miss
    return (np.clip(c, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8), miss


def full(still704):
    im = np.zeros((H, W, 3), np.uint8)
    im[8:712] = still704
    im[:8], im[712:] = still704[:1], still704[-1:]
    return im


def job_carry(s, seed):
    ks = key_frames(s)
    st = full(rd(key(s, seed))[:, :, :3])
    for f in ks[1:]:
        im, miss = carry(s, st, ks[0], f)
        d = OUT / "keys"
        cv2.imwrite(str(d / f"{s}_{f}_carried_s{seed}.png"), crop(im))
        m = cv2.GaussianBlur(cv2.dilate(miss.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), 3)
        h = L3.hold(s, f, L3.passes(s))
        m = np.minimum(m, np.where(h < .999, .45, 1))
        cv2.imwrite(str(d / f"{s}_{f}_holes_s{seed}.png"), np.repeat((crop(m) * 255 + .5).astype(np.uint8)[:, :, None], 3, 2))
        print("CARRY", s, ks[0], "->", f, "not shown by the first frame:", round(float(miss.mean()), 3), flush=True)


def kfile(s, f, seed):
    return key(s, seed) if f == key_frames(s)[0] else GEN / f"{s}_key{f}_s{seed}.png"


def holes(s, seed):
    refs = [LK.up(r, "m5l3_" + r.name, DRY) for r in REFS] if "follow3" in C["shots"][s]["held_people"] else []
    for f in key_frames(s)[1:]:
        a, m = OUT / "keys" / f"{s}_{f}_carried_s{seed}.png", OUT / "keys" / f"{s}_{f}_holes_s{seed}.png"
        LK.take("m5l3h", LK.flux_graph(kprompt(s), seed, W, 704, refs=refs, init=LK.up(a, "m5l3_" + a.name, DRY), denoise=X["hole_denoise"], prefix="m5/look3_hole",
                                       mask=LK.up(m, "m5l3_" + m.name, DRY)), kfile(s, f, seed), {"seed": seed, "prompt": kprompt(s), "shot": s, "frame": f, "carried_from": key_frames(s)[0],
                "denoise": X["hole_denoise"]}, DRY)


def tk(s, i, seed):
    return GEN / f"{s}_ltx{FIRST}_w{i}_s{seed}.mp4"


def fine(g):
    """the take saved at crf 4, as look3.py's (the node's own 18 leaves blocks in the dark)"""
    for n in g.values():
        if n["class_type"] == "SaveVideo":
            n["inputs"].pop("codec", None)
            n["inputs"].update({"format": "mp4", "format.codec": "h264", "format.codec.encoding": "re-encode", "format.codec.encoding.crf": 4.})
    return g


def spans(s):
    """--first: the whole cut in one take from its first picture and the depth alone (its later pictures came out with scraps of people in them and weren't used, production log 232)"""
    if not FIRST:
        return windows(s)
    a, b = C["shots"][s]["frames"]
    return [(a, b, 8 * -(-(b - a) // 8) + 1)]


def take(s, seed):
    for i, (a, b, n) in enumerate(spans(s)):
        v = OUT / f"in/{s}_depth{FIRST}_w{i}.mp4"
        if not DRY:
            fs = [min(a + j, b) for j in range(n)]
            q = [crop(cv2.cvtColor(rd(L3.src(s) / "depth" / f"{f:04d}.png"), cv2.COLOR_GRAY2BGR)) for f in fs]
            pr = L3.subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1280x704", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "8",
                                      "-pix_fmt", "yuv420p", str(v)], stdin=L3.subprocess.PIPE)
            for im in q:
                pr.stdin.write(im.tobytes())
            pr.stdin.close()
            assert pr.wait() == 0
        up = lambda f: LK.up(kfile(s, f, seed), "m5l3_" + kfile(s, f, seed).name, DRY)
        LK.take("m5l3l", fine(LK.ltx_graph(L3.words(s), seed, n, first=up(a), guide=LK.up(v, "m5l3_" + v.name, DRY), last=None if FIRST else up(b), last_strength=X["last_strength"], prefix="m5/look3_ltx")),
                tk(s, i, seed), {"seed": seed, "prompt": L3.words(s), "shot": s, "song_frames": [a, b], "first": kfile(s, a, seed).name, "last": None if FIRST else kfile(s, b, seed).name,
                                 "last_strength": X["last_strength"], "guide": "depth", "guide_strength": 1.0}, DRY)


def join(s, seed):
    d = OUT / "out" / f"{s}_ltx{FIRST}_s{seed}"
    d.mkdir(parents=True, exist_ok=False)
    for i, (a, b, n) in enumerate(spans(s)):
        L = L3.bgr(tk(s, i, seed))
        for f in range(a + (i > 0), b + 1):
            cv2.imwrite(str(d / f"{f:04d}.png"), full(L[f - a]), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    print("JOIN", s, spans(s), len(list(d.glob("*.png"))), "frames", flush=True)


if __name__ == "__main__":
    av, sd = [x for x in sys.argv[1:] if not x.startswith("--")], LK.SEEDS["m5_looktest3"][0]
    if "--seed" in sys.argv:
        sd = int(sys.argv[sys.argv.index("--seed") + 1])
        av.remove(str(sd))
    for s in (av[1].split(",") if len(av) > 1 else list(C["shots"])):
        {"keys": keys, "carry": job_carry, "holes": holes, "take": take, "join": join}[av[0]](s, sd)
