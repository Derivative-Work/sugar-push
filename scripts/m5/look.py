"""M5: the photoreal look on a cut of the video (human interventions 138: version D; settings config/m5_look.json, written by look_cuts.py). The steps of one cut, in order; GPU steps go through scripts/power_run.sh:
  1 render   look.sh render <cut>    (scratch/m5_review/r50/look51.py, not tracked yet) the look's scene (real floor, cloth, the couple's clothes and hair), path traced, on the installed dance and camera
  2 prep     look.py prep <cut>      the render's frames and the installed video's frames under one name each, padded to the generator's length; the render's flicker taken out (steady.py), then put under the hall's own light (mood.py "src")
  3 stills   look.sh stills <cut>    Wan 2.2 (VACE, arm "st") over the render, a few frames of the cut
  4 set      look.py set <cut>       the stills' pink taken out (roomcolour.py), then put under the hall's own light
  5 take     look.sh take <cut>      LTX-2.5, Layout to Render, arm "d": the dark layout gives the movement, the dark stills the look
  6 finish   look.py finish <cut>    the generator's own shimmer taken out, the floor most of all (steady.py --own; human interventions 139), then the light of the installed video laid over the take (mood.py "D")
Everything under renders/m5/look/."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

cv2.setNumThreads(1)                                                                        # (OpenCV's own threads and the forked workers below hang each other)
ROOT = Path(__file__).resolve().parents[2]
C = json.loads((ROOT / os.environ.get("M5_LOOK", "config/m5_look.json")).read_text())
O = ROOT / C["out"]
AN = ROOT / "renders/m5/animatic"
SEED = json.loads((ROOT / "config/seeds.json").read_text())["m5_looktest3"][1]


def py(*a):
    subprocess.run([str(ROOT / ".venv/bin/python"), "-I", *map(str, a)], check=True, cwd=ROOT)


def pad(src, dst, cut, ltx):
    """dst/<frame>.png for the generator's frames: the cut's own, then its last ones mirrored"""
    dst.mkdir(parents=True, exist_ok=False)
    for f in range(ltx[0], ltx[1] + 1):
        g = f if f <= cut[1] else 2 * cut[1] - f
        assert (src / f"{g:04d}.png").exists(), src / f"{g:04d}.png"
        os.symlink(src / f"{g:04d}.png", dst / f"{f:04d}.png")


def an(n):
    """the installed picture of a cut; or where it was rendered again since (S5.5 and S5.6 with her hand on the lever: human interventions 144)"""
    q = C["shots"][n].get("installed_from")
    return ROOT / q if q else AN / n / "frames"


def mask(n, v, f, o):
    """a white-on-black pass of the render ("mask": the see-through dancer; "signs": all writing), at the size o"""
    m = cv2.imread(str(O / f"render/{n}/{v}/{n}/{f:04d}.png"))[:, :, :3].min(2).astype(np.float32) / 255
    return np.clip((cv2.resize(m, o, interpolation=cv2.INTER_CUBIC) - .45) / .5, 0, 1)


def light_one(q):
    """the installed picture as the light to work under, without the milky see-through dancer it shows: where he is, the pass without him, brought to the light of the picture round him (his glow lay on the wall as a pale man
    otherwise). For the solid man's own take the other way round: his own light alone"""
    s, n, f, him, d = q
    cv2.setNumThreads(1)
    l_ = lambda x: (x.astype(np.float32) / 255) ** 2.2
    I = l_(cv2.imread(str(an(n) / f"{f:04d}.png"))[:, :, :3])
    o = (I.shape[1], I.shape[0])
    P = l_(cv2.resize(cv2.imread(str(O / f"render/{n}/codex/{n}/{f:04d}.png"))[:, :, :3], o, interpolation=cv2.INTER_CUBIC))
    k = o[0] / 1920
    r = int(9 * k) | 1
    m = cv2.GaussianBlur(cv2.dilate(mask(n, "mask", f, o), np.ones((r, r), np.uint8)), (0, 0), 3 * k)[..., None]
    b = lambda x: cv2.GaussianBlur(x, (0, 0), 90 * k)
    B = P * (b(I * (1 - m)) + 2e-4) / (b(P * (1 - m)) + 2e-4)
    if him:                                                                                 # even over him, in the colour of the room's light, and never darker than the room round him
        G = np.clip((I - .5 * B) / .5, 0, 1)
        e = lambda x, s: cv2.GaussianBlur(x, (0, 0), s * k)
        y = np.array([.0722, .7152, .2126], np.float32)
        L = e((G @ y) * m[..., 0], 60) / (e(m[..., 0], 60) + 1e-3)
        w = (I * (1 - m)).sum((0, 1)) / max(float(((I @ y) * (1 - m[..., 0])).sum()), 1e-6)
        B = np.maximum(L, 1.4 * e(I @ y, 120))[..., None] * w
    R = I * (1 - m) + B * m
    cv2.imwrite(str(d / f"{f:04d}.png"), np.clip(255 * np.clip(R, 0, 1) ** (1 / 2.2) + .5, 0, 255).astype(np.uint8))


def light(s):
    S = C["shots"][s]
    n = S.get("of", s)
    src = an(n)
    if "of" in S or "over" in S:
        src = O / f"plate/{s}"
        src.mkdir(parents=True, exist_ok=False)
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(12) as ex:
            list(ex.map(light_one, [(s, n, f, "of" in S, src) for f in range(S["cut"][0], S["cut"][1] + 1)]))
    if S.get("lift"):                                                                       # (S5.8a: the installed picture of this one shot is nearly black, some fifteen times darker than the shot before it with the same hands; decisions 260)
        src = O / f"plate/{s}"
        src.mkdir(parents=True, exist_ok=False)
        for f in range(S["cut"][0], S["cut"][1] + 1):
            x = (cv2.imread(str(an(n) / f"{f:04d}.png"))[:, :, :3].astype(np.float32) / 255) ** 2.2 * S["lift"]
            cv2.imwrite(str(src / f"{f:04d}.png"), np.clip(255 * (x / (1 + np.maximum(x - .5, 0))) ** (1 / 2.2) + .5, 0, 255).astype(np.uint8))
    pad(src, O / f"light/{s}", S["cut"], S["frames"])


def relight(s):
    """the light again, and what was put under it (after a change here); the steadied layout stays"""
    light(s)
    py("scripts/m5/mood.py", O / f"layout/{s}", O / f"light/{s}", O / f"dark/{s}", "--look", "src", *C["shots"][s].get("mood", []))


def prep(s):
    S = C["shots"][s]
    if S.get("source") == "installed":                                                      # (a prop, a window: nobody in it, the installed picture is the guide)
        t = O / f"render/{s}/codex/{s}"
        t.mkdir(parents=True, exist_ok=False)
        for f in range(S["cut"][0], S["cut"][1] + 1):
            cv2.imwrite(str(t / f"{f:04d}.png"), cv2.resize(cv2.imread(str(an(s) / f"{f:04d}.png")), (1280, 720), interpolation=cv2.INTER_CUBIC))
    n = S.get("of", s)                                                                      # ("S5.1g": the see-through dancer of S5.1 as a solid man, its own pass of the render; laid over S5.1 in finish)
    pad(O / f"render/{n}/{S.get('version', 'codex')}/{n}", O / f"raw/{s}", S["cut"], S["frames"])
    light(s)
    py("scripts/m5/steady.py", O / f"raw/{s}", O / f"{'raw' if 'of' in S or 'over' in S else 'light'}/{s}", O / f"layout/{s}")      # (movement followed in the installed picture; where the see-through dancer is in that but not in the pass, in the pass itself)
    py("scripts/m5/mood.py", O / f"layout/{s}", O / f"light/{s}", O / f"dark/{s}", "--look", "src", *C["shots"][s].get("mood", []))


def still_frames(s):
    S = C["shots"][s]
    return [S["frames"][0] if f == "first" else int(f) for f in S["stills"]]


def sset(s, seed=SEED):
    S = C["shots"][s]
    r, m = O / f"set/{s}_raw", O / f"set/{s}_room"
    r.mkdir(parents=True, exist_ok=False)
    for f in still_frames(s):
        p = O / f"out/{s}t_{S.get('arms', {}).get(str(f), 'st')}_s{S.get('seeds', {}).get(str(f), seed)}" / f"{f:04d}.png"
        assert p.exists(), p
        if str(f) not in S.get("fix", {}):
            os.symlink(p, r / p.name)
            continue
        a, b = (cv2.imread(str(q))[:, :, :3].astype(np.float32) for q in (p, O / f"layout/{s}/{p.name}"))
        for o in S["fix"][str(f)]:                                                          # an outline from our own render, or {"poly": outline, "shift": [dx, dy]}: from the still itself, so far beside it
            k = np.zeros(a.shape[:2], np.float32)
            cv2.fillPoly(k, [np.array(o["poly"] if isinstance(o, dict) else o, np.int32)], 1.0)
            k = cv2.GaussianBlur(k, (0, 0), 4 if isinstance(o, dict) else 2)[:, :, None]
            if isinstance(o, dict) and "tint" in o:                                         # its light taken out: the still's own brightness times this colour (an exit sign that glowed red through a man's hair)
                a = a * (1 - k) + np.clip((a @ np.float32([.11, .59, .30]))[:, :, None] * np.float32(o["tint"]), 0, 255) * k
                continue
            if isinstance(o, dict) and "hue" in o:                                          # only the colour from our own render (a coat that must be the same green in every shot), light and cloth from the still
                n = [cv2.cvtColor(q.astype(np.float32) / 255, cv2.COLOR_BGR2LAB) for q in (a, b)]
                n[0][..., 1:] = n[0][..., 1:] * (1 - o["hue"]) + cv2.GaussianBlur(n[1][..., 1:], (0, 0), 6) * o["hue"]
                a = a * (1 - k) + np.clip(cv2.cvtColor(n[0], cv2.COLOR_LAB2BGR), 0, 1) * 255 * k
                continue
            if isinstance(o, dict) and "mix" in o:                                         # this share of our own render inside the outline but not inside the ones of "but" (a room that must be the same as in the later shots, round people from the still)
                n = np.zeros(a.shape[:2], np.float32)
                cv2.fillPoly(n, [np.array(q, np.int32) for q in o["but"]], 1.0)
                q = k * (1 - np.clip(cv2.GaussianBlur(n, (0, 0), 2) * 1.6, 0, 1)[:, :, None]) * o["mix"]
                a = a * (1 - q) + b * q
                continue
            if isinstance(o, dict) and "skin" in o:                                         # one person's skin one colour, {"poly", "skin": [L, a, b]}: hands, arms and face the generator had drawn from two people; pores and shadows stay the still's
                lab = cv2.cvtColor(a.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); L_, a_, b_ = cv2.split(lab)
                w = cv2.GaussianBlur(np.clip((L_ - 24) / 8, 0, 1) if o.get("all") else np.clip((b_ - 5.5) / 3, 0, 1) * np.clip((L_ - 12) / 8, 0, 1) * np.clip((a_ - 2) / 3, 0, 1), (0, 0), 1) * k[..., 0]          # ("all": a face in blue light, whose outline is close: everything but the hair)
                m_ = lambda q: cv2.GaussianBlur(q * w, (0, 0), 14) / (cv2.GaussianBlur(w, (0, 0), 14) + 1e-3)
                n = cv2.merge([L_ + .6 * w * (o["skin"][0] - m_(L_)), a_ + .85 * w * (o["skin"][1] - m_(a_)), b_ + .85 * w * (o["skin"][2] - m_(b_))])
                a = np.where(w[..., None] > .004, np.clip(cv2.cvtColor(n, cv2.COLOR_LAB2BGR), 0, 1) * 255, a)
                continue
            if isinstance(o, dict) and "from" in o:                                         # from another still of the same frame (a door that must be the same door all through)
                a = a * (1 - k) + cv2.imread(str(O / f"out/{s}t_{o['from']}" / p.name))[:, :, :3].astype(np.float32) * k
                continue
            s_ = np.roll(a, (-o["shift"][1], -o["shift"][0]), (0, 1)) if isinstance(o, dict) else b
            a = a * (1 - k) + s_ * k
        cv2.imwrite(str(r / p.name), np.clip(a + .5, 0, 255).astype(np.uint8))
    py("scripts/m5/roomcolour.py", f"look_{s}", r, O / f"layout/{s}", m)
    py("scripts/m5/mood.py", m, O / f"light/{s}", O / f"out/{s}_set", "--look", "src", *C["shots"][s].get("mood", []))


def sign(s, f):
    """where the EXIT sign is in the picture (1920 x 1080): its housing's corners through the shot's camera"""
    x, y, z = json.loads((ROOT / "config/ballroom.json").read_text())["props"]["exit_sign"]["pos"]
    c = np.load(ROOT / json.loads((ROOT / "config/m5_cameras.json").read_text())["shots"][s]["path"], allow_pickle=True)
    M = np.linalg.inv(np.asarray(c["matrix_world"][list(c["frames"]).index(f)], float))
    k = float(c["lens"]) / (float(c["sensor_width"]) / 2)
    P = []
    for a, b in ((-.23, -.13), (.23, -.13), (.23, .13), (-.23, .13)):
        q = M @ [x + a, y + .05, z + b, 1]
        P.append([(q[0] / -q[2] * k + 1) * 960, (1 - q[1] / -q[2] * k * 16 / 9) * 540])
    return np.array(P)


def ring_masks(s, f, d, B):
    """each ring's own mask at 1920 x 1080 {whose: (mask, x, y)}: the pass shows them all white, the render's log says where each one is (B: {whose: [x0, x1, y0, y1] of the picture, y from below})"""
    m = cv2.imread(str(d / f"mask/{s}/{f:04d}.png"))
    if m is None:
        return {}
    k = np.clip((m[:, :, :3].min(2).astype(np.float32) / 255 - .12) / .7, 0, 1)
    yy, xx = np.mgrid[:1080, :1920]
    n = sorted(B)
    c = {w: ((B[w][0] + B[w][1]) * 960, (2 - B[w][2] - B[w][3]) * 540) for w in n}
    D = np.stack([np.hypot(xx - c[w][0], yy - c[w][1]) / max((B[w][1] - B[w][0]) * 960, (B[w][3] - B[w][2]) * 540, 4) for w in n])
    who = D.argmin(0)
    o = {}
    for i, w in enumerate(n):
        q = k * (who == i) * (D[i] < 2.2)
        if (q > .4).sum() >= 9:
            ys, xs = np.nonzero(q > .4)
            o[w] = (q, float(xs.mean()), float(ys.mean()))
    return o


def ring_one(q):
    """for each ring of a frame: where the generated hand is against our render's there (the flow between the two pictures, flattened to their edges, its median), and whether there is a finger under it (skin where our render has it)"""
    import mood
    s, f, seed, d, B = q
    cv2.setNumThreads(1)
    R = ring_masks(s, f, d, B)
    if not R:
        return f, {}
    t = cv2.imread(str(O / f"steady/{s}_s{seed}/{f:04d}.png"))
    t = cv2.resize(t, (1920, 1080), interpolation=cv2.INTER_AREA) if t.shape[1] != 1920 else t[:1080]
    lay = cv2.resize(cv2.imread(str(O / f"layout/{s}/{f:04d}.png"))[:, :, :3], (1920, 1080), interpolation=cv2.INTER_CUBIC)
    lab = lambda x: cv2.cvtColor(x.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
    ref = cv2.imread(str(O / f"light/{s}/{f:04d}.png"))
    A = lab(mood.mood(lay, ref, {**mood.C["looks"]["base"], **mood.C["looks"]["D"], "grain": 0.0}, f))
    T = lab(cv2.imread(str(O / f"final/{s}/{f:04d}.png"))[:1080])
    o = {}
    for w, (k, x, y) in R.items():
        a, b = int(np.clip(x - 80, 0, 1920 - 160)), int(np.clip(y - 80, 0, 1080 - 160))
        e = []
        for im in (lay, t):
            z = np.log(cv2.cvtColor(im[b:b + 160, a:a + 160], cv2.COLOR_BGR2GRAY).astype(np.float32) + 4)
            z = cv2.GaussianBlur(z, (0, 0), 1.2) - cv2.GaussianBlur(z, (0, 0), 18)
            e.append(np.clip(z / (np.abs(z).mean() * 5 + 1e-3) * 127 + 128, 0, 255).astype(np.uint8))
        v = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(e[0], e[1], None)
        r = np.hypot(*np.mgrid[-80:80, -80:80]) < 45
        dx, dy = float(np.clip(np.median(v[..., 0][r]), -16, 16)), float(np.clip(np.median(v[..., 1][r]), -16, 16))
        kk = (k > .3).astype(np.uint8)
        ann = (cv2.dilate(kk, np.ones((23, 23), np.uint8)) - cv2.dilate(kk, np.ones((5, 5), np.uint8))) > 0
        hand = ann & (A[..., 0] > np.percentile(A[..., 0][ann], 45))                        # (the brighter part round the ring in our render: the finger)
        G = cv2.warpAffine(T, np.float32([[1, 0, -dx], [0, 1, -dy]]), (1920, 1080), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        g = np.abs(np.log((G[..., 0] + 4) / (A[..., 0] + 4))) + np.hypot(G[..., 1] - A[..., 1], G[..., 2] - A[..., 2]) / 28
        o[w] = (dx, dy, float((g[hand] < .55).mean()) if hand.any() else 0.)
    return f, o


def rings(s, seed=SEED):
    """the rings of the undercurrent (brief; human interventions 142, decisions 261), as rendered (props hold still while bodies drift): lit by the hall, under the same light pass as the take, laid on the generated hand, which
    lies a few pixels beside our render's; shown only where that hand has a finger there"""
    import ast
    from concurrent.futures import ProcessPoolExecutor
    d = ROOT / C["shots"][s]["rings"]
    a, b = C["shots"][s]["cut"]
    B = {}
    for l in Path(str(d) + ".log").read_text().splitlines():
        if l.startswith("RINGPASS "):
            r = l.split(" ", 2)[2]
        elif l.startswith(f"LOOK51 mask {s} "):                                             # (the song's frame is in this line; the one above has the scene's, another clock while the tape is held)
            B[int(l.split()[3])] = {n.split("_ring_")[1].split(".")[0]: v for n, v in ast.literal_eval(r)}
    only = C["shots"][s].get("rings_who")
    F = [f for f in range(a, b + 1) if f in B]
    with ProcessPoolExecutor(12) as ex:
        E = dict(ex.map(ring_one, [(s, f, seed, d, B[f]) for f in F]))
    J = {f: {} for f in F}
    X = np.arange(a - 8, b + 9)
    for w in sorted({w for e in E.values() for w in e}):
        if only and w not in only:
            continue
        v = np.array([E[f][w][2] if f in E and w in E[f] else 0. for f in X])
        on = (np.convolve(np.pad(v, 3, mode="edge"), np.ones(7) / 7, "valid") > .5).astype(np.uint8)
        for q in C["shots"][s].get("rings_off", {}).get(w, []):                             # (looked at by eye: the generator drew no finger there, over a floor as brown as skin)
            on[(X >= q[0]) & (X <= q[1])] = 0
        on = cv2.morphologyEx(cv2.morphologyEx(on[None], cv2.MORPH_CLOSE, np.ones((1, 7), np.uint8)), cv2.MORPH_OPEN, np.ones((1, 9), np.uint8))[0]
        sh = np.convolve(np.pad(on.astype(float), 2, mode="edge"), np.ones(5) / 5, "valid")
        Q = [(f, *E[f][w][:2]) for f in F if w in E[f]]
        for f, dx, dy in Q:                                                                 # the offset smoothed over the frames beside it, without the wild ones
            near = [q for q in Q if abs(q[0] - f) <= 6]
            u = np.array([q[1:] for q in near])
            g = np.exp(-.5 * ((np.array([q[0] for q in near]) - f) / 2.5) ** 2) * (np.abs(u - np.median(u, 0)).max(1) < 5)
            J[f][w] = (*((u * g[:, None]).sum(0) / g.sum() if g.sum() > 0 else np.median(u, 0)), float(sh[f - X[0]]))
        print("RINGS", s, w, "seen in", len(Q), "frames, shown in", int(sum(sh[f - X[0]] > .5 for f, _, _ in Q)), "| offset up to", round(max(float(np.hypot(*J[f][w][:2])) for f, _, _ in Q), 1), "px")
    with ProcessPoolExecutor(12) as ex:
        list(ex.map(ring_lay, [(s, f, d, B[f], J[f]) for f in F if any(q[2] > 0 for q in J[f].values())]))


def ring_lay(j):
    import mood
    s, f, d, B, Q = j
    cv2.setNumThreads(1)
    p = O / f"final/{s}/{f:04d}.png"
    im = cv2.imread(str(p)).astype(np.float32)
    lit = cv2.imread(str(d / f"lit/{s}/{f:04d}.png"))[:, :, :3]
    R = ring_masks(s, f, d, B)
    k = np.clip(sum(q[0] for q in R.values()), 0, 1)
    G = cv2.resize(cv2.imread(str(O / f"layout/{s}/{f:04d}.png"))[:, :, :3], (1920, 1080), interpolation=cv2.INTER_CUBIC)
    e = cv2.GaussianBlur(cv2.dilate(k, np.ones((9, 9), np.uint8)), (0, 0), 2)[..., None]
    n = mood.mood((G * (1 - e) + lit * e).astype(np.uint8), cv2.imread(str(O / f"light/{s}/{f:04d}.png")), {**mood.C["looks"]["base"], **mood.C["looks"]["D"], "grain": 0.0}, f).astype(np.float32)
    n = cv2.resize(n, (im.shape[1], im.shape[0])) if n.shape != im.shape else n
    y = cv2.cvtColor(lit, cv2.COLOR_BGR2GRAY).astype(np.float32) + 3                        # the metal's own play of light, which the light pass flattens
    n = np.clip(n * np.clip((y / cv2.GaussianBlur(y, (0, 0), 5)) ** .9, .35, 2.6)[..., None], 0, 255)
    if C["shots"][s].get("rings_gold"):                                                     # (a flat face that mirrors a black hall read as a hole in the finger: never darker than gold in the light of the hand round it)
        y = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 14)[..., None] * np.float32([.30, .74, 1.08]) * C["shots"][s]["rings_gold"]
        n = np.maximum(n, y * (.8 + .2 * np.clip(n.mean(2, keepdims=True) / (y.mean(2, keepdims=True) + 1), 0, 1)))
    for w, (dx, dy, show) in Q.items():
        if w not in R or show <= 0:
            continue
        M = np.float32([[1, 0, dx], [0, 1, dy]])
        z = show * cv2.warpAffine(R[w][0].astype(np.float32), M, (1920, 1080), flags=cv2.INTER_LINEAR)[..., None]
        im = im * (1 - z) + cv2.warpAffine(n, M, (1920, 1080), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) * z
    cv2.imwrite(str(p), np.clip(im + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])


def hand_one(q):
    import handcarry
    s, z, F, c, d, sh = q
    K = handcarry.load(ROOT / z["key"], ROOT / z["still"], z["frame"], ROOT / z["rest"], z["gain"], z.get("skip", ()), z.get("broad", 17))
    K["own"] = z.get("own", False)
    K["shift"], K["mid"] = sh["shift"], sh["mid"]
    for f in F:
        cv2.imwrite(str(d / f"{f:04d}.png"), handcarry.carry(f, cv2.imread(str(c / f"{f:04d}.png")), cv2.imread(str(O / f"layout/{s}/{f:04d}.png")), K), [cv2.IMWRITE_PNG_COMPRESSION, 1])


def finish(s, seed=SEED):
    a, b = C["shots"][s]["cut"]
    t = O / f"steady/{s}_s{seed}"
    c = O / f"cutframes/{s}_s{seed}"
    if not t.exists():
        py("scripts/m5/steady.py", O / f"out/{s}t_d_s{seed}_hd", O / f"{'layout' if 'of' in C['shots'][s] else 'light'}/{s}", t, "--own", "0.15", "--reach", "9", *(["--still"] if C["shots"][s].get("still_camera") else []))
    if not c.exists():
        c.mkdir(parents=True)
        for f in range(a, b + 1):
            os.symlink(t / f"{f:04d}.png", c / f"{f:04d}.png")
    z = C["shots"][s].get("still_from")
    if z:                                                                                   # (S9.5: the lamps go out between two frames and everybody stands still from there; the generator left them on: the dark start picture itself)
        d = O / f"cutframes/{s}_s{seed}_still"
        if not d.exists():
            d.mkdir(parents=True)
            o = cv2.imread(str(c / f"{a:04d}.png")).shape[1::-1]
            cv2.imwrite(str(d / "still.png"), cv2.resize(cv2.imread(str(O / f"out/{s}_set/{z['still']:04d}.png"))[:, :, :3], o, interpolation=cv2.INTER_LANCZOS4))
            for f in range(a, b + 1):
                os.symlink(d / "still.png" if f >= z["from"] else (c / f"{f:04d}.png").resolve(), d / f"{f:04d}.png")
        c = d
    z = C["shots"][s].get("erase")
    if z:                                                                                   # (S9.8: the lit edge of his other thumb, behind the first, read as a claw: the dark behind it instead)
        d = O / f"cutframes/{s}_s{seed}_erase"
        if not d.exists():
            d.mkdir(parents=True)
            g = np.random.default_rng(41)
            for f in range(a, b + 1):
                im = cv2.imread(str(c / f"{f:04d}.png"))[:, :, :3].astype(np.float32)
                q = im.shape[1] / 1920
                k = np.zeros(im.shape[:2], np.float32)
                cv2.fillPoly(k, [np.int32(np.array(z["poly"]) * q)], 1.0)
                w = (1 - cv2.dilate(k, np.ones((3, 3), np.uint8))) * (im.max(2) < z["below"])
                n = cv2.GaussianBlur(im * w[..., None], (0, 0), z["reach"] * q) / (cv2.GaussianBlur(w, (0, 0), z["reach"] * q)[..., None] + 1e-4)
                k = cv2.GaussianBlur(k, (0, 0), 1.6 * q)[..., None]
                cv2.imwrite(str(d / f"{f:04d}.png"), np.clip(im * (1 - k) + (n + g.normal(0, .8, im.shape[:2])[..., None]) * k + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
        c = d
    z = C["shots"][s].get("fuse")
    if z:                                                                                   # the hands that grow together, in the take too (it draws single fingers again): the same dissolving as in its guide
        d = O / f"fused/{s}_s{seed}"
        if not d.exists():
            d.mkdir(parents=True)
            import fuse
            for f in range(a, b + 1):
                im = cv2.imread(str(c / f"{f:04d}.png")).astype(np.float32)
                o = (im.shape[1], im.shape[0])
                A, B = (np.clip((cv2.resize(cv2.imread(str(ROOT / z[k] / f"{f:04d}.png"))[:, :, :3].min(2).astype(np.float32) / 255, o, interpolation=cv2.INTER_CUBIC) - .45) / .5, 0, 1) for k in ("hers", "his"))
                w = float(np.clip((f - z["ramp"][0]) / (z["ramp"][1] - z["ramp"][0]), 0, 1))
                cv2.imwrite(str(d / f"{f:04d}.png"), np.clip(fuse.one(im, A, B, w * w * (3 - 2 * w), z["px"]) + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
        c = d
    z = C["shots"][s].get("handkey")
    if z:                                                                                   # the skin of one sharp still carried over the hands of the whole take (human interventions 142; handcarry.py)
        d = O / f"hands/{s}_s{seed}"
        if not d.exists():
            import handcarry
            from concurrent.futures import ProcessPoolExecutor
            d.mkdir(parents=True)
            sh = {"rest": ROOT / z["rest"]}
            handcarry.shifts(list(range(a, b + 1)), c, O / f"layout/{s}", sh)
            with ProcessPoolExecutor(5) as ex:
                list(ex.map(hand_one, [(s, z, list(range(a + i, b + 1, 5)), c, d, sh) for i in range(5)]))
        c = d
    py("scripts/m5/mood.py", c, O / f"light/{s}", O / f"final/{s}", "--look", "D", *C["shots"][s].get("mood", []))


    if C["shots"][s].get("degreen"):                                                        # Codex's coat is an old grey-green; the light pass takes its colour from the installed picture, where the coat was mint: the green (and its glow on the wall) held back, inside a box
        x0, y0, x1, y1 = C["shots"][s]["degreen"]
        for f in range(a, b + 1):
            p = O / f"final/{s}/{f:04d}.png"
            im = cv2.imread(str(p))
            c = cv2.cvtColor(im[y0:y1, x0:x1].astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
            t = -2.0 - .035 * c[..., 0]
            g = np.clip((t - c[..., 1]) / 4, 0, 1)                                          # (how far past the old wool's green)
            c[..., 1] = np.where(c[..., 1] < t, t + (c[..., 1] - t) * .22, c[..., 1])
            c[..., 2] += 2.2 * g
            n = np.clip(cv2.cvtColor(c, cv2.COLOR_LAB2BGR) * 255 + .5, 0, 255)
            k = np.ones(c.shape[:2], np.float32)
            if x1 < im.shape[1]:
                k *= np.clip((x1 - x0 - np.arange(x1 - x0)) / 40, 0, 1)[None]
            im[y0:y1, x0:x1] = (im[y0:y1, x0:x1] * (1 - k[..., None]) + n * k[..., None]).astype(np.uint8)
            cv2.imwrite(str(p), im, [cv2.IMWRITE_PNG_COMPRESSION, 1])
    for q in C["shots"][s].get("patch", []):                                                # a place the generator got wrong in a way that may read as a wound: our own render there, in the same light, followed along {frame: [x, y]} (oval, rx by ry)
        import mood
        L = {**mood.C["looks"]["base"], **mood.C["looks"]["D"]}
        K = {int(f): v for f, v in q["at"].items()}
        for f in range(min(K), max(K) + 1):
            p = O / f"final/{s}/{f:04d}.png"
            im = cv2.imread(str(p)).astype(np.float32)
            H, W = im.shape[:2]
            n = mood.mood(cv2.resize(cv2.imread(str(O / f"layout/{s}/{f:04d}.png"))[:, :, :3], (W, H), interpolation=cv2.INTER_CUBIC), cv2.imread(str(O / f"light/{s}/{f:04d}.png")), L, f).astype(np.float32)
            if q.get("own"):                                                                # (a light of its own behind a door: in the installed picture's very colour, not the room's; "own": n, how far a rough patch of light is evened out)
                g = [cv2.resize(cv2.imread(str(d / f"{f:04d}.png"))[:, :, :3], (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) for d in (an(s), O / f"layout/{s}")]
                n = g[1] * (cv2.GaussianBlur(g[0], (0, 0), 9) + 2) / (cv2.GaussianBlur(g[1], (0, 0), 9) + 2) if q["own"] == 1 else np.maximum(cv2.GaussianBlur(g[0], (0, 0), q["own"]), im[:, int(K[min(K)][0]) - 75:int(K[min(K)][0]) - 55].mean(1, keepdims=True))      # (never darker than the door beside it)
            x, y = (np.interp(f, sorted(K), [K[g][i] for g in sorted(K)]) for i in (0, 1))
            yy, xx = np.mgrid[:H, :W]
            k = np.clip((1.25 - np.hypot((xx - x) / q["rx"], (yy - y) / q["ry"])) / .45, 0, 1)[..., None]
            k = k * k * (3 - 2 * k)
            if q.get("fade"):                                                               # in and out over some frames
                k = k * min(1, (f - min(K) + 1) / (q["fade"] + 1), (max(K) - f + 1) / (q["fade"] + 1))
            if q.get("soft"):                                                               # softer: only shape and colour, no hard detail of the kit's
                n = cv2.GaussianBlur(n, (0, 0), q["soft"])
            cv2.imwrite(str(p), np.clip(im * (1 - k) + n * k + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    if C["shots"][s].get("rings"):
        rings(s, seed)
    v = C["shots"][s].get("over")
    w = lambda n, f, o: mask(s, n, f, o)[..., None]
    if C["shots"][s].get("signs") or v:
        for f in range(a, b + 1):
            p = O / f"final/{s}/{f:04d}.png"
            im = cv2.imread(str(p)).astype(np.float32)
            o = (im.shape[1], im.shape[0])
            k = w("mask", f, o) if v else 0
            if C["shots"][s].get("signs") and not any(q[0] <= f <= q[1] for q in C["shots"][s].get("signs_off", [])):      # (not where our render's envelope hangs in the air while the coat goes down)
                # all writing as rendered: a generator doesn't spell
                q = w("signs", f, o) * (1 - k)
                im = im * (1 - q) + cv2.resize(cv2.imread(str(an(s) / f"{f:04d}.png")), o, interpolation=cv2.INTER_LANCZOS4).astype(np.float32) * q
            if (O / f"render/{s}/letter/{s}/{f:04d}.png").exists():                         # the envelope's letters, from the look's own render (the coat is Codex's; the installed picture has the old one)
                import mood
                q = w("letter", f, o) * (1 - k)
                if q.max() > .3:
                    n = mood.mood(cv2.resize(cv2.imread(str(O / f"layout/{s}/{f:04d}.png"))[:, :, :3], o, interpolation=cv2.INTER_LANCZOS4), cv2.imread(str(O / f"light/{s}/{f:04d}.png")), {**mood.C["looks"]["base"], **mood.C["looks"]["D"], "grain": 0.0}, f)
                    im = im * (1 - q) + n.astype(np.float32) * q
            if v:                                                                           # the see-through dancer: the solid man's take laid over this one, as in a double exposure
                g = cv2.imread(str(O / f"final/{v['cut']}/{f:04d}.png")).astype(np.float32)
                k = cv2.GaussianBlur(k, (0, 0), 1.5)
                k = (k[..., None] if k.ndim == 2 else k) * v["alpha"]
                l_ = lambda x: (x / 255) ** 2.2
                im = 255 * (l_(im) * (1 - k) + l_(g) * v.get("gain", 1) * k) ** (1 / 2.2)
            cv2.imwrite(str(p), np.clip(im + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    if C["shots"][s].get("keep_sign"):                                                      # its letters as rendered: a generator doesn't spell
        for f in range(a, b + 1):
            p = O / f"final/{s}/{f:04d}.png"
            im = cv2.imread(str(p)).astype(np.float32)
            k = np.zeros(im.shape[:2], np.float32)
            cv2.fillConvexPoly(k, np.round(sign(s, f)).astype(np.int32), 1.0)
            k = cv2.GaussianBlur(k, (0, 0), 1.5)[..., None]
            n = cv2.resize(cv2.imread(str(an(s) / f"{f:04d}.png")), (im.shape[1], im.shape[0]), interpolation=cv2.INTER_LANCZOS4)
            cv2.imwrite(str(p), np.clip(im * (1 - k) + n * k + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    if C["shots"][s].get("boards"):                                                         # printed things as rendered (the cover card, the envelope in the pocket): {frame: [outlines in 1280 x 720]}; soft edges, the take's own grain kept by its fine detail
        Q = json.loads((ROOT / C["shots"][s]["boards"]).read_text())
        for f in range(a, b + 1):
            p = O / f"final/{s}/{f:04d}.png"
            im = cv2.imread(str(p)).astype(np.float32)
            k = np.zeros(im.shape[:2], np.float32)
            for q in Q[str(f)]:
                cv2.fillPoly(k, [np.round(np.array(q) * im.shape[1] / 1280 * 16).astype(np.int32)], 1.0, cv2.LINE_AA, 4)
            k = cv2.GaussianBlur(k, (0, 0), 1.5)[..., None]
            n = cv2.resize(cv2.imread(str(an(s) / f"{f:04d}.png"))[:, :, :3], (im.shape[1], im.shape[0]), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
            cv2.imwrite(str(p), np.clip(im * (1 - k) + n * k + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    if C["shots"][s].get("curve"):
        curve(s)
    u = C["shots"][s].get("under")                                                          # a doorway in the dark (S1.1): the dim wall and door round the lit hall are our own render's (the light pass had made them black and red patches with a halo); {"over": [a, b]}: from this brightness of our render the look takes over
    if u:
        for f in range(a, b + 1):
            p = O / f"final/{s}/{f:04d}.png"
            im = cv2.imread(str(p)).astype(np.float32)
            n = cv2.resize(cv2.imread(str(an(s) / f"{f:04d}.png"))[:, :, :3], (im.shape[1], im.shape[0]), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
            q = im.shape[1] / 1920
            k = cv2.GaussianBlur(cv2.morphologyEx(n.max(2), cv2.MORPH_CLOSE, np.ones((2 * int(round(u["close"] * q)) + 1,) * 2)), (0, 0), 2 * q)
            k = np.clip((k - u["over"][0]) / (u["over"][1] - u["over"][0]), 0, 1)[..., None]
            cv2.imwrite(str(p), np.clip(im * k + n * (1 - k) + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    z = C["shots"][s].get("glow")                                                           # the slot's line on the floor (S1.2): the light pass makes it amber like the bulbs; its brightness stays, the colour is our render's
    if z:
        for f in range(a, b + 1):
            p = O / f"final/{s}/{f:04d}.png"
            im = cv2.imread(str(p)).astype(np.float32)
            q = im.shape[1] / 1280
            k = np.zeros(im.shape[:2], np.float32)
            cv2.line(k, *[tuple(int(round(v * q)) for v in u) for u in z["line"]], 1.0, int(round(z["wide"] * q)))
            v = cv2.GaussianBlur(im.max(2), (0, 0), .8 * q)
            w = (cv2.GaussianBlur(k, (0, 0), 1.5 * q) * np.clip((v - z["over"][0]) / (z["over"][1] - z["over"][0]), 0, 1))[..., None]
            c = np.float32(z["bgr"]) / max(z["bgr"])
            cv2.imwrite(str(p), np.clip(im * (1 - w) + im.max(2)[..., None] * c * w + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    if C["shots"][s].get("hold"):                                                           # the tape's pause: one picture from here to the cut's end
        for f in range(b + 1, C["shots"][s]["end"] + 1):
            os.symlink(O / f"final/{s}/{C['shots'][s]['hold']:04d}.png", O / f"final/{s}/{f:04d}.png")
    for q in C["shots"][s].get("speck", []):                                                # a pale spot of the kit's body showing through dark cloth, followed along {frame: [x, y]}: painted over from the cloth round it
        K = {int(f): v for f, v in q["at"].items()}
        for f in range(min(K), max(K) + 1):
            p = O / f"final/{s}/{f:04d}.png"
            im = cv2.imread(str(p))
            x, y = (int(round(np.interp(f, sorted(K), [K[g][i] for g in sorted(K)]))) for i in (0, 1))
            r = q["r"]
            z = im[y - r:y + r, x - r:x + r]
            g = cv2.cvtColor(z, cv2.COLOR_BGR2GRAY).astype(np.float32)
            w = np.hypot(*np.mgrid[-r:r, -r:r]) < r - 4
            m = ((g > np.median(g[w]) + q["over"]) & w).astype(np.uint8)
            if 60 < m.sum() < q["most"]:
                m = cv2.dilate(m, np.ones((11, 11), np.uint8))
                n = cv2.inpaint(z, m, 5, cv2.INPAINT_TELEA).astype(np.float32)
                k = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2)[..., None]
                im[y - r:y + r, x - r:x + r] = np.clip(z * (1 - k) + n * k + .5, 0, 255).astype(np.uint8)
                cv2.imwrite(str(p), im, [cv2.IMWRITE_PNG_COMPRESSION, 1])
    for q in C["shots"][s].get("calm", []):                                                # a red smear on a face in fast movement: no redder there than the rest of the skin (nothing on anybody may read as a wound)
        x0, y0, x1, y1 = q["box"]
        for f in range(q["frames"][0], q["frames"][1] + 1):
            p = O / f"final/{s}/{f:04d}.png"
            im = cv2.imread(str(p))
            c = cv2.cvtColor(im[y0:y1, x0:x1].astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
            m = float(np.median(c[..., 1])) + q["over"]
            c[..., 1] = np.where(c[..., 1] > m, m + (c[..., 1] - m) * .2, c[..., 1])
            n = np.clip(cv2.cvtColor(c, cv2.COLOR_LAB2BGR) * 255 + .5, 0, 255)
            k = np.zeros((y1 - y0, x1 - x0), np.float32)
            k[14:-14, 14:-14] = 1
            k = cv2.GaussianBlur(k, (0, 0), 6)[..., None]
            im[y0:y1, x0:x1] = (im[y0:y1, x0:x1] * (1 - k) + n * k).astype(np.uint8)
            cv2.imwrite(str(p), im, [cv2.IMWRITE_PNG_COMPRESSION, 1])

    smooth(s)
    piece(s)
    tone(s)
    punch(s)
    warp(s)
    rain(s)
    pulse(s)
    wake(s)


def smooth(s):
    """a lattice of small dots the generator wove into a wall far out of focus: evened out there (small differences only, so edges and lamps stay), never on her blue shirt; "smooth": [{"box", "frames"}]"""
    for q in C["shots"][s].get("smooth", []):
        x0, y0, x1, y1 = q["box"]
        for f in range(q["frames"][0], q["frames"][1] + 1):
            p = O / f"final/{s}/{f:04d}.png"
            im = cv2.imread(str(p))
            z = im[y0:y1, x0:x1]
            n = cv2.bilateralFilter(cv2.bilateralFilter(z, 41, q.get("over", 22), 12), 41, q.get("over", 22), 12)
            b = cv2.GaussianBlur(cv2.cvtColor(z, cv2.COLOR_BGR2LAB)[..., 2].astype(np.float32) - 128, (0, 0), 6)
            k = np.clip((b - 1) / 3, 0, 1)
            k *= np.clip(np.arange(x1 - x0) / 30, 0, 1)[None] if x0 else 1
            k = cv2.GaussianBlur(k, (0, 0), 3)[..., None]
            g = np.random.default_rng([SEED, f]).normal(0, 1.1, z.shape[:2])[..., None]                          # (the film's grain again)
            im[y0:y1, x0:x1] = np.clip(z * (1 - k) + (n + g) * k + .5, 0, 255).astype(np.uint8)
            cv2.imwrite(str(p), im, [cv2.IMWRITE_PNG_COMPRESSION, 1])



def piece(s):
    """a place too small for a generator to draw or spell (a sign of 25 pixels, the coat by the door): our own render of it, made some times as large, at its true size in the cut's own light. For a still camera.
    "piece": {"img", "zoom": [x0, y0 in 1280 x 720, times], "polys": [in 1920 x 1080], "sign": [x0, y0, x1, y1]: lit as in the installed picture, frame by frame, its dips "deep" times as deep}"""
    z = C["shots"][s].get("piece")
    if not z:
        return
    import mood
    L = {**mood.C["looks"]["base"], **mood.C["looks"]["D"], "grain": 0.0}
    a, b = C["shots"][s]["cut"]
    F = range(a, C["shots"][s].get("end", b) + 1)
    x0, y0, k = z["zoom"]
    q = cv2.imread(str(ROOT / z["img"]))[:, :, :3]
    q = cv2.resize(q, None, fx=1.5 / k, fy=1.5 / k, interpolation=cv2.INTER_AREA)
    x0, y0 = round(x0 * 1.5), round(y0 * 1.5)
    m = np.zeros((1080, 1920), np.float32)
    for g in z["polys"]:
        cv2.fillPoly(m, [np.array(g, np.int32)], 1.0)
    m = cv2.GaussianBlur(m, (0, 0), z.get("soft", 1.2))[..., None]
    X = z["sign"]
    pic = lambda f, d: cv2.resize(cv2.imread(str(d / f"{f:04d}.png"))[:, :, :3], (1920, 1080), interpolation=cv2.INTER_CUBIC)
    li = [pic(f, an(s))[X[1]:X[3], X[0]:X[2], 2].mean() for f in F]
    n0 = None
    for f, v in zip(F, li):
        y = pic(f, O / f"layout/{s}")
        y[y0:y0 + q.shape[0], x0:x0 + q.shape[1]] = q
        n = mood.mood(y, cv2.imread(str(O / f"light/{s}/{f:04d}.png")), L, f).astype(np.float32)
        g = (v / max(li)) ** z.get("deep", 3)
        n0 = q[X[1] - y0:X[3] - y0, X[0] - x0:X[2] - x0].astype(np.float32)
        n[X[1]:X[3], X[0]:X[2]] = 255 * (n0 / 255 * g ** (1 / 1.0))                             # (a lamp of its own: not darkened with the room)
        p = O / f"final/{s}/{f:04d}.png"
        im = cv2.imread(str(p)).astype(np.float32)
        for g in z["polys"][1:]:                                                            # (its wall as light as the wall round it)
            r = np.zeros((1080, 1920), np.uint8)
            cv2.fillPoly(r, [np.array(g, np.int32)], 1)
            e = cv2.erode(r, np.ones((7, 7), np.uint8))
            rg, ro = (r - e) > 0, (cv2.dilate(r, np.ones((9, 9), np.uint8)) - cv2.dilate(r, np.ones((3, 3), np.uint8))) > 0
            w = np.median(im[ro], 0) / np.maximum(np.median(n[rg], 0), 1)
            d = cv2.dilate(r, np.ones((9, 9), np.uint8)) > 0
            if z.get("match", True):
                n[d] *= np.clip(w, .75, 1.4)
        gr = np.random.default_rng([SEED, f]).normal(0, 1.1, m.shape[:2])[..., None]
        cv2.imwrite(str(p), np.clip(im * (1 - m) + (n + gr) * m + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])


def mosh(s):
    """the video itself fails where the hands grow together: P frames lost (pdrop.py, human interventions 145), or a codec starved of bits (mosh.py, 144): the finished cut without it stays in clean/<cut>"""
    d = O / f"clean/{s}"
    d.parent.mkdir(exist_ok=True)
    assert not d.exists(), d
    os.rename(O / f"final/{s}", d)
    z = C["shots"][s]["mosh"]
    if z.get("tool") in ("pdrop", "pdrop_still"):
        py(f"scripts/m5/{z['tool']}.py", d, O / f"final/{s}", *z["args"], "--skin", f"{ROOT / z['hers']},{ROOT / z['his']}")
    else:
        py("scripts/m5/mosh.py", d, ROOT / z["hers"], ROOT / z["his"], O / f"final/{s}", *z["args"])



def curve(s):
    """a night shot whose dark tiles and walls the generator made black (S1.3): one curve for the whole cut that gives each step of its brightness, dark to middle, the colour our own render has at the same step (share "curve"); the lights keep theirs. Runs once, on the finished pictures"""
    a, b = C["shots"][s]["cut"]
    h = C["shots"][s]["curve"]
    lum = lambda x: x @ np.float32([.11, .59, .30])
    A, B = [], []
    for f in range(a, b + 1, 6):
        for q, P in ((A, O / f"final/{s}/{f:04d}.png"), (B, an(s) / f"{f:04d}.png")):
            q.append(cv2.resize(cv2.imread(str(P))[:, :, :3], (480, 270), interpolation=cv2.INTER_AREA).astype(np.float32).reshape(-1, 3))
    A, B = (x[np.argsort(lum(x), kind="stable")] for x in (np.concatenate(A), np.concatenate(B)))
    n = 48
    A, B = (np.stack([v.mean(0) for v in np.array_split(x, n)]) for x in (A, B))
    X = np.maximum.accumulate(lum(A) + np.arange(n) * 1e-3)
    D = (B - A) * (h * np.clip((n * .97 - np.arange(n)) / (n * .12), 0, 1))[:, None]          # the brightest few hundredths stay
    for f in range(a, b + 1):
        p = O / f"final/{s}/{f:04d}.png"
        im = cv2.imread(str(p)).astype(np.float32)
        l_ = cv2.GaussianBlur(lum(im), (0, 0), 1.2)
        im += np.stack([np.interp(l_, X, D[:, c]) for c in range(3)], -1).astype(np.float32)
        cv2.imwrite(str(p), np.clip(im + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    print("CURVE", s, "black", lum(A)[0].round(1), "ours", lum(B)[0].round(1), "| step 24:", A[24].round(1), "->", B[24].round(1))


def tone(s):
    """a place in another colour (S7.4: the window across the street in the blue that her face has from her phone: the plain render has it grey through the fogged pane)"""
    for q in C["shots"][s].get("tone", []):
        x0, y0, x1, y1 = q["box"]
        k = np.zeros((1080, 1920), np.float32)
        k[y0:y1, x0:x1] = 1
        k = cv2.GaussianBlur(k, (0, 0), q.get("soft", 5))[..., None]
        for p in sorted((O / f"final/{s}").glob("*.png")):
            x = (cv2.imread(str(p))[:, :, :3].astype(np.float32) / 255) ** 2.2
            y = x * np.float32(q["bgr"])
            cv2.imwrite(str(p), np.clip((x * (1 - k) + y * k) ** (1 / 2.2) * 255 + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])


def punch(s):
    """a tighter framing of part of a shot, cut from the finished picture (S7.2 after the insert: the whisper without the hands, whose foreshortened palm read as a lump)"""
    for q in C["shots"][s].get("punch", []):
        x0, y0, w = q["box"]
        h = w * 1080 // 1920
        for f in range(q["frames"][0], q["frames"][1] + 1):
            p = O / f"final/{s}/{f}.png"
            x = cv2.imread(str(p))[:, :, :3]
            keep = O / f"noscreen/{s}_wide/{f}.png"
            keep.parent.mkdir(parents=True, exist_ok=True)
            cv2.imwrite(str(keep), x, [cv2.IMWRITE_PNG_COMPRESSION, 1])
            cv2.imwrite(str(p), cv2.resize(x[y0:y0 + h, x0:x0 + w], (1920, 1080), interpolation=cv2.INTER_CUBIC), [cv2.IMWRITE_PNG_COMPRESSION, 1])


def warp_field(q, f, h=1080, w=1920):
    """how far each place of the floor is moved in frame f: slow, long waves that grow over the shot, smaller far away, none outside the floor and none at the slot line, which stays straight"""
    k = np.zeros((h, w), np.float32)
    cv2.fillPoly(k, [np.int32(q["floor"])], 1)
    k = cv2.GaussianBlur(k, (0, 0), 38)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    if "line" in q:
        a, b = np.float32(q["line"])
        t = np.clip(((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / float(((b - a) ** 2).sum()), 0, 1)
        d = np.hypot(x - a[0] - t * (b[0] - a[0]), y - a[1] - t * (b[1] - a[1]))
        e = np.clip((d - 9) / 60, 0, 1)
        k *= e * e * (3 - 2 * e)
    top = min(p[1] for p in q["floor"])
    z = np.clip((y - top) / (h - top), 0, 1) * .8 + .2                                    # (near: longer and higher)
    g = np.clip((f - q["from"]) / (q["full"] - q["from"]), 0, 1)
    g = g * g * (3 - 2 * g)
    t = (f - q["from"]) / 30
    u = np.log(.18 + (y - top).clip(0) / (h - top)) * 9                                   # (the waves lie closer together far away)
    A = k * z * g * q["px"]
    dy = A * (np.sin(u - 1.9 * t + .0031 * x) + .6 * np.sin(.55 * u + 1.2 * t - .0052 * x + 1.3))
    dx = A * .8 * (np.sin(.8 * u + 1.4 * t + .0043 * x + .7) + .5 * np.sin(1.3 * u - .9 * t + 2.1))
    return dx.astype(np.float32), dy.astype(np.float32)


def warp(s):
    """the boards begin to run (S8.2, the brief: "warping floor"), and whoever stands on them with them"""
    for q in ([C["shots"][s]["warp"]] if "warp" in C["shots"][s] else []):
        y, x = np.mgrid[0:1080, 0:1920].astype(np.float32)
        keep = O / f"clean/{s}_flat"
        keep.mkdir(parents=True, exist_ok=True)
        for p in sorted((O / f"final/{s}").glob("*.png")):
            im = cv2.imread(str(p))[:, :, :3]
            cv2.imwrite(str(keep / p.name), im, [cv2.IMWRITE_PNG_COMPRESSION, 1])
            dx, dy = warp_field(q, int(p.stem))
            im = cv2.remap(im, x + dx, y + dy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
            if "line" in q:                                                                 # the slot line itself from our own render, crisp and pale green, behind whoever stands before it
                n = cv2.resize(cv2.imread(str(an(s) / p.name))[:, :, :3], (1920, 1080), interpolation=cv2.INTER_CUBIC).astype(np.float32)
                u, v = np.float32(q["line"])
                t = np.clip(((x - u[0]) * (v[0] - u[0]) + (y - u[1]) * (v[1] - u[1])) / float(((v - u) ** 2).sum()), -.02, 1.02)
                d = np.hypot(x - u[0] - t * (v[0] - u[0]), y - u[1] - t * (v[1] - u[1]))
                k = np.clip((22 - d) / 8, 0, 1) * np.clip((n[..., 1] - n[..., 2] - 10) / 25, 0, 1) * np.clip((n[..., 1] - 70) / 60, 0, 1)
                im = np.clip(im * (1 - k[..., None]) + n * k[..., None] + .5, 0, 255).astype(np.uint8)
            cv2.imwrite(str(p), im, [cv2.IMWRITE_PNG_COMPRESSION, 1])


def melt_uv(shape, c, R):
    y, x = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32)
    return x, y, (x - c[0]) / R, (y - c[1]) / R


def melt_ss(a, b, z):
    k = np.clip((z - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def melt_lay(o, m, q, c, crown, calm=None):
    """the head of another man's take (m) on the approved take (o), at rest: a soft outline round skull, face and neck; the wall, the sign and the suit stay the approved take's. crown: how high his hair reaches"""
    _, _, u, v = melt_uv(o.shape, c, q["head"][2])
    ss = melt_ss
    if calm:                                                                              # (a thin fitting on the wall stood on the bald man's head like a spike: the wall over him evened out)
        n = cv2.medianBlur(np.clip(m + .5, 0, 255).astype(np.uint8), 71).astype(np.float32)
        k = (1 - ss(calm - .05, calm, v))[..., None]
        m = m * (1 - k) + n * k
    k = np.maximum(1 - ss(.90, 1.04, np.hypot((u + .08) / 1.0, (v + .2) / (crown - .2))), 1 - ss(.88, 1.06, np.hypot((u - .13) / .82, (v - .38) / .72)))
    k = np.maximum(k, 1 - ss(.88, 1.04, np.hypot((u + .08) / 1.0, (v + .02) / .72)))
    k = np.maximum(k, ss(.4, .6, v) * (1 - ss(.55, .8, np.abs(u + .12)))) * (1 - ss(.86, 1.10, v))
    return o * (1 - k[..., None]) + m * k[..., None]


def melt_mix(P, Q, q, c, s, t):
    """one frame of one head running into another's (P, Q: the same frame with either man; c: the head's middle; s: 0..1 how far; t: seconds): the new man is there behind the old one's face, which is pushed forward out of the head and sags, so that for a while two
    faces share one head, and then sinks back into the new one; the head itself grows longer meanwhile. Nothing else in the picture moves"""
    R = q["head"][2]
    x, y, u, v = melt_uv(P.shape, c, R)
    ss = melt_ss
    e = (1 - ss(1.1, 2.4, np.hypot(np.maximum(u, 0), v * .8))) * ss(-1.05, -.55, u) * ss(-1.10, -.84, v) * (1 - ss(1.35, 2.1, v))      # where the picture gives way: before his face, not at the lamp behind him nor the balcony above
    b, a = float(np.sin(np.pi * s)) ** .8, q["px"]
    wob = .10 * np.sin(3.1 * v + 4.2 * t) + .05 * np.sin(5.3 * v - 3.1 * t + 1.7)
    sag = .55 + .45 * np.sin(2.3 * u + 1.1 * t + .6)                                      # (some places run down more than others)
    out = float(ss(0, .5, s) * (1 - ss(.60, .95, s)))                                     # pushed out, then drawn in again
    g = q["long"] * R * b * np.maximum(v + .75, 0)                                        # longer: everything under the top of the head goes down
    r = .05 * R * b * np.sin(6 * v + 5 * t)
    px, py_ = e * (a * out * (1 + 2 * wob) + r), e * (a * q["sag"] * out * sag * ss(-.7, .5, v) + g + a * .45 * out * ss(.15, .95, u) * (1 - ss(-.6, .1, v)))      # (his forelock goes down with the face)
    py_ = np.minimum(py_, np.maximum(v + .93, 0) * R * .85)                               # (never so far that the balcony above comes down with it)
    n = e * (1 - ss(.95, 1.5, v))                                                         # (the new man's collar stays where it is)
    qx, qy = n * (-.12 * a * out + r), n * g * .6
    A, B = (cv2.remap(m, x - i, y - j, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32) for m, i, j in ((P, px, py_), (Q, qx, qy)))
    us, vs = u - px / R, v - py_ / R                                                      # which place of the old man's picture is seen here: only his head and neck move, the wall, the door and the sign behind him don't
    own = np.maximum(1 - ss(.90, 1.06, np.hypot((us + .10) / .78, (vs + .15) / .82)), 1 - ss(.88, 1.06, np.hypot((us - .10) / .68, (vs - .34) / .60)))
    own = np.maximum(own, ss(.45, .65, vs) * (1 - ss(.45, .65, np.abs(us + .15)))) * (1 - ss(.80, .98, vs))
    f = ss(-.16, .16, float(np.interp(s, [0, .28, .5, .9, 1], [-1.3, -.15, .46, .62, 2.2])) - (u - .16 * np.abs(v) ** 1.3 + wob))      # the line between them: quickly over the back of the head and his ear (in the new man's jaw it read as a gash), then it waits before the new man's profile while the old one sinks back into it
    k = np.maximum(f, (1 - own) * ss(0, .18, s))[..., None]
    return A * (1 - k) + B * k


def melt(s):
    """S8.3: his head becomes other men's (the cut list: "Leads' faces melt into each other"), told apart by outline and hair so that it can be seen on a small screen; their heads come from takes of the same guide, everything else stays the approved take"""
    q = C["shots"][s].get("melt")
    if not q:
        return
    from concurrent.futures import ProcessPoolExecutor
    keep = O / f"clean/{s}_onehead"
    keep.mkdir(parents=True, exist_ok=False)
    F = sorted((O / f"final/{s}").glob("*.png"))
    for p in F:
        shutil.copy2(p, keep / p.name)
    with ProcessPoolExecutor(8) as ex:
        print("MELT", s, len(list(ex.map(melt_one, [(s, int(p.stem)) for p in F]))), "frames")


def melt_head(s, q, f):
    h = json.loads((O / f"pts/{s.split('m')[0]}_heads.json").read_text())[q["who"]]
    F = sorted(int(k) for k in h)
    w = np.exp(-.5 * ((np.array(F) - f) / 2.0) ** 2)
    x, y = (float((w * np.array([h[str(k)][i] for k in F])).sum() / w.sum()) * 1.5 for i in (2, 3))
    return x + q["head"][0], y + q["head"][1]


def melt_one(j):
    s, f = j
    cv2.setNumThreads(1)
    q = C["shots"][s]["melt"]
    M = [O / f"clean/{s}_onehead"] + [O / f"final/{m}" for m in q["men"]]
    n = sum(f > b for _, b in q["at"])                                                    # how many have come and gone
    im = lambda i: cv2.imread(str(M[i] / f"{f:04d}.png"))[:, :, :3].astype(np.float32)
    c, t = melt_head(s, q, f), f / 30
    man = lambda i: im(0) if i == 0 else melt_lay(im(0), im(i), q, c, q["crown"][i - 1], q["calm"][i - 1] and float(np.interp(f, *zip(*q["calm"][i - 1]))))
    z = man(n)
    if n < len(q["at"]) and f > q["at"][n][0]:
        a, b = q["at"][n]
        k = (f - a) / (b - a)
        z = melt_mix(z, man(n + 1), q, c, k * k * (3 - 2 * k) * .6 + k * .4, t)
    cv2.imwrite(str(O / f"final/{s}/{f:04d}.png"), np.clip(z + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    return f


def rain(s):
    """rain on a window (S9.1, S9.3: the generator draws none, or snow): drops and streams on the pane as optics, each bends what is behind it and catches a glint; "air": streaks falling through the light in front. The pane's corners frame by
    frame from the shot's camera ("corners": top left, top right, bottom right, bottom left, 1920 x 1080; "size" in metres). The dry picture stays in clean/<cut>_dry"""
    for q in ([C["shots"][s]["rain"]] if "rain" in C["shots"][s] else []):
        d, e = O / f"final/{s}", O / f"clean/{s}_dry"
        assert not e.exists(), e
        os.rename(d, e)
        d.mkdir()
        K = json.loads((ROOT / q["corners"]).read_text())
        g = np.random.default_rng([json.loads((ROOT / "config/seeds.json").read_text()).get("main", 41), int(sorted(K)[0])])
        U = q.get("res", 900)                                                               # px per metre on the pane
        w, h = int(q["size"][0] * U), int(q["size"][1] * U)
        F = sorted(int(p.stem) for p in e.glob("*.png"))
        n, r0 = q["drops"], q["r_mm"] * U / 1000
        P = np.stack([g.uniform(0, w, n), g.uniform(0, h, n), r0 * np.exp(g.normal(0, .42, n)).clip(.45, 2.4)], 1)
        R = [{"x": g.uniform(.04, .96) * w, "y": g.uniform(-.35, .9) * h, "v": g.uniform(.10, .42) * U / 30, "r": r0 * g.uniform(1.3, 1.9), "t": [], "ph": g.uniform(0, 6.3, 3), "go": 1.} for _ in range(q["runs"])]
        A = np.stack([g.uniform(-100, 2020, q["air"]), g.uniform(0, 1300, q["air"]), g.uniform(.35, 1., q["air"])], 1) if q.get("air") else np.zeros((0, 3))

        def dome(H, x, y, r, k=1.):
            i = int(np.ceil(r)) + 1
            x0, y0 = int(x), int(y)
            if not (i < x0 < H.shape[1] - i - 1 and i < y0 < H.shape[0] - i - 1):
                return
            yy, xx = np.mgrid[y0 - i:y0 + i + 1, x0 - i:x0 + i + 1]
            z = np.clip(1 - ((xx - x) ** 2 + ((yy - y) / 1.15) ** 2) / r ** 2, 0, 1) ** .5 * r * k
            H[y0 - i:y0 + i + 1, x0 - i:x0 + i + 1] = np.maximum(H[y0 - i:y0 + i + 1, x0 - i:x0 + i + 1], z)

        def step():
            for c in R:
                if g.random() < .06:
                    c["go"] = g.choice([.05, .4, 1., 1.7])                                  # (it sticks, then lets go)
                c["y"] += c["v"] * c["go"]
                c["x"] += .35 * c["go"] * np.sin(c["y"] / 31 + c["ph"][0]) + .25 * c["go"] * np.sin(c["y"] / 12 + c["ph"][1])
                c["t"] = (c["t"] + [(c["x"], c["y"])])[-150:]
                k = np.hypot(P[:, 0] - c["x"], P[:, 1] - c["y"]) < c["r"] + P[:, 2]         # (what it meets it takes along)
                P[k, :2] = np.stack([g.uniform(0, w, k.sum()), g.uniform(0, h, k.sum())], 1)
                P[k, 2] *= .6
                if c["y"] > h + 10:
                    c.update(x=g.uniform(.04, .96) * w, y=-5., t=[])
        for _ in range(110):
            step()
        yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32)
        for f in F:
            step()
            H = np.zeros((h, w), np.float32)
            for x, y, r in P:
                dome(H, x, y, r)
            for c in R:
                for i, (x, y) in enumerate(c["t"]):
                    dome(H, x, y, c["r"] * (.22 + .28 * i / len(c["t"])), .6)
                dome(H, c["x"], c["y"], c["r"])
            for ax, at_, hw in q.get("bars", []):                                          # (the frame and its bars stay as they are)
                a_, b_ = int(max(at_ - hw, 0) * (w if ax else h)), int(min(at_ + hw, 1) * (w if ax else h))
                H[(slice(None), slice(a_, b_)) if ax else (slice(a_, b_), slice(None))] = 0
            H = cv2.GaussianBlur(H, (0, 0), .8)
            gx, gy = cv2.Sobel(H, cv2.CV_32F, 1, 0, scale=.125), cv2.Sobel(H, cv2.CV_32F, 0, 1, scale=.125)
            gl = np.clip(-(gx * q["light"][0] + gy * q["light"][1]) - .45, 0, 1) ** 2 * (H > .4)
            on = np.clip(H / 1.2, 0, 1)
            M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(K[str(f)]))
            W = [cv2.warpPerspective(z, M, (1920, 1080), flags=cv2.INTER_AREA) for z in (gx, gy, gl, on)]
            T = (cv2.imread(str(e / f"{f:04d}.png"))[:, :, :3].astype(np.float32) / 255) ** 2.2
            sc = np.hypot(K[str(f)][1][0] - K[str(f)][0][0], K[str(f)][1][1] - K[str(f)][0][1]) / w
            b = float(q.get("bend", 16) * sc)
            X = cv2.remap(T, (xx + W[0] * b).astype(np.float32), (yy + W[1] * b).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            k = np.clip(W[3], 0, 1)[..., None]
            hole = np.clip(cv2.GaussianBlur(X.max(2), (0, 0), 14), 0, 1)
            X = T * (1 - k) + X * k * q.get("clear", 1.06) + (W[2] * (q["glint"] + 1.2 * hole))[..., None] * np.float32([1.0, .95, .88])
            if len(A):
                L = np.zeros((1080, 1920), np.float32)
                for x, y, z in A:
                    l = 26 + 60 * z
                    cv2.line(L, (int(x * 16), int(y * 16)), (int((x - .055 * l) * 16), int((y + l) * 16)), float(.25 + .75 * z * z), 1, cv2.LINE_AA, 4)
                A[:, 1] += 58 + 95 * A[:, 2]
                A[:, 0] -= .055 * (58 + 95 * A[:, 2])
                k = A[:, 1] > 1110
                A[k, 1], A[k, 0] = g.uniform(-160, -40, k.sum()), g.uniform(-60, 2040, k.sum())
                L = cv2.GaussianBlur(L, (0, 0), .9)
                X = X + L[..., None] * (q["air_k"] * (.25 + cv2.GaussianBlur(T.max(2), (0, 0), 60) / .10).clip(0, 2.2))[..., None] * np.float32([1.0, .94, .88])
            cv2.imwrite(str(d / f"{f:04d}.png"), np.clip(np.clip(X, 0, 1) ** (1 / 2.2) * 255 + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])


def wake(s):
    """a phone's screen comes on over a few frames, not between two (S9.9: out of the dark on the mark "her phone buzzes")"""
    q = C["shots"][s].get("black")
    if q:
        for f in range(q[0], q[1] + 1):
            cv2.imwrite(str(O / f"final/{s}/{f:04d}.png"), np.zeros((1080, 1920, 3), np.uint8))
    q = C["shots"][s].get("wake")
    if q:
        for i, k in enumerate(q["light"]):
            p = O / f"final/{s}/{q['from'] + i:04d}.png"
            x = (cv2.imread(str(p))[:, :, :3].astype(np.float32) / 255) ** 2.2 * k
            cv2.imwrite(str(p), np.clip(x ** (1 / 2.2) * 255 + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])


def pulse(s):
    """S9.4 (the cut list: "the building's lights pulse with the bass"): the stem's level under 160 Hz, frame by frame, turns the building's own light up and down, and what it lights; the dark round it stays. The still-burning picture stays in clean/<cut>_steady"""
    for q in ([C["shots"][s]["pulse"]] if "pulse" in C["shots"][s] else []):
        d, e = O / f"final/{s}", O / f"clean/{s}_steady"
        assert not e.exists(), e
        os.rename(d, e)
        d.mkdir()
        F = sorted(e.glob("*.png"))
        a, b = int(F[0].stem), int(F[-1].stem)
        r = 48000
        w = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{(a - 15) / 30:.4f}", "-t", f"{(b - a + 31) / 30:.4f}", "-i", str(ROOT / q["stem"]), "-af", "lowpass=f=160", "-ac", "1", "-ar", str(r), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        v = np.array([np.sqrt(np.mean(w[k * 1600:k * 1600 + 1600] ** 2)) for k in range(len(w) // 1600)])
        for k in range(1, len(v)):                                                          # (up at once, down as a lamp's glow dies)
            v[k] = max(v[k], v[k - 1] * .82)
        lo, hi = np.percentile(v, 8), np.percentile(v, 96)
        g = q["low"] + (q["high"] - q["low"]) * np.clip((v[15:15 + len(F)] - lo) / max(hi - lo, 1e-6), 0, 1)
        print("PULSE", s, "bass", [round(float(x), 4) for x in (lo, hi)], "gain", [round(float(x), 2) for x in g])
        for p, k in zip(F, g):
            x = (cv2.imread(str(p))[:, :, :3].astype(np.float32) / 255) ** 2.2
            m = cv2.GaussianBlur(x.max(2), (0, 0), 9)
            m = np.clip(cv2.GaussianBlur(np.clip(m / q["over"], 0, 1), (0, 0), 26), 0, 1)[..., None]
            cv2.imwrite(str(d / p.name), np.clip(np.clip(x * (1 + (k - 1) * m), 0, 1) ** (1 / 2.2) * 255 + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])


def screen(s):
    """the DJ's monitor: our own picture of her on its glass (a generator garbles small figures), as bright as the plain render has it, with a little of its glow round it; the finished cut without it stays in noscreen/<cut>"""
    z = C["shots"][s]["screen"]
    Q = json.loads((ROOT / z["corners"]).read_text())
    d = O / f"noscreen/{s}"
    d.parent.mkdir(exist_ok=True)
    assert not d.exists(), d
    os.rename(O / f"final/{s}", d)
    (O / f"final/{s}").mkdir()
    for p in sorted(d.glob("*.png")):
        f = int(p.stem)
        T = (cv2.imread(str(p)).astype(np.float32) / 255) ** 2.2
        F = (cv2.imread(str(ROOT / z["feed"] / p.name)).astype(np.float32) / 255) ** 2.2 * z.get("gain", .5)
        h, w = F.shape[:2]
        k = Q[str(f)]
        if "grow" in z:                                                                     # (the generated glass is a little larger than ours)
            m = np.mean([q[2:] for q in k], 0)
            k = [(u, v, m[0] + (x - m[0]) * z["grow"], m[1] + (y - m[1]) * z["grow"]) for u, v, x, y in k]
        M = cv2.getPerspectiveTransform(np.float32([[u * w, (1 - v) * h] for u, v, _, _ in k]), np.float32([[x, y] for _, _, x, y in k]))
        o = (T.shape[1], T.shape[0])
        W = cv2.GaussianBlur(cv2.warpPerspective(F, M, o, flags=cv2.INTER_AREA), (0, 0), 1.1)
        a = cv2.GaussianBlur(cv2.warpPerspective(np.ones((h, w), np.float32), M, o), (0, 0), 1.3)[..., None]
        R = T * (1 - a) + W * a + .10 * cv2.GaussianBlur(W, (0, 0), 22)
        cv2.imwrite(str(O / f"final/{s}" / p.name), np.clip(np.clip(R, 0, 1) ** (1 / 2.2) * 255 + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])


if __name__ == "__main__":
    for s in sys.argv[2:]:
        {"curve": curve, "mosh": mosh, "smooth": smooth, "piece": piece, "tone": tone, "punch": punch, "warp": warp, "melt": melt, "screen": screen, "prep": prep, "relight": relight, "set": sset, "finish": finish}[sys.argv[1]](s)
