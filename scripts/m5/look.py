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
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
C = json.loads((ROOT / "config/m5_look.json").read_text())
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
    I = l_(cv2.imread(str(AN / n / "frames" / f"{f:04d}.png"))[:, :, :3])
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
    src = AN / n / "frames"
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
            x = (cv2.imread(str(AN / n / "frames" / f"{f:04d}.png"))[:, :, :3].astype(np.float32) / 255) ** 2.2 * S["lift"]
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
            cv2.imwrite(str(t / f"{f:04d}.png"), cv2.resize(cv2.imread(str(AN / s / "frames" / f"{f:04d}.png")), (1280, 720), interpolation=cv2.INTER_CUBIC))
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
            if isinstance(o, dict) and "hue" in o:                                          # only the colour from our own render (a coat that must be the same green in every shot), light and cloth from the still
                n = [cv2.cvtColor(q.astype(np.float32) / 255, cv2.COLOR_BGR2LAB) for q in (a, b)]
                n[0][..., 1:] = n[0][..., 1:] * (1 - o["hue"]) + cv2.GaussianBlur(n[1][..., 1:], (0, 0), 6) * o["hue"]
                a = a * (1 - k) + np.clip(cv2.cvtColor(n[0], cv2.COLOR_LAB2BGR), 0, 1) * 255 * k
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


def finish(s, seed=SEED):
    a, b = C["shots"][s]["cut"]
    t = O / f"steady/{s}_s{seed}"
    c = O / f"cutframes/{s}_s{seed}"
    if not t.exists():
        py("scripts/m5/steady.py", O / f"out/{s}t_d_s{seed}_hd", O / f"{'layout' if 'of' in C['shots'][s] else 'light'}/{s}", t, "--own", "0.15", "--reach", "9")
    if not c.exists():
        c.mkdir(parents=True)
        for f in range(a, b + 1):
            os.symlink(t / f"{f:04d}.png", c / f"{f:04d}.png")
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
    py("scripts/m5/mood.py", c, O / f"light/{s}", O / f"final/{s}", "--look", "D", *C["shots"][s].get("mood", []))


    for q in C["shots"][s].get("patch", []):                                                # a place the generator got wrong in a way that may read as a wound: our own render there, in the same light, followed along {frame: [x, y]} (oval, rx by ry)
        import mood
        L = {**mood.C["looks"]["base"], **mood.C["looks"]["D"]}
        K = {int(f): v for f, v in q["at"].items()}
        for f in range(min(K), max(K) + 1):
            p = O / f"final/{s}/{f:04d}.png"
            im = cv2.imread(str(p)).astype(np.float32)
            H, W = im.shape[:2]
            n = mood.mood(cv2.resize(cv2.imread(str(O / f"layout/{s}/{f:04d}.png"))[:, :, :3], (W, H), interpolation=cv2.INTER_CUBIC), cv2.imread(str(O / f"light/{s}/{f:04d}.png")), L, f).astype(np.float32)
            x, y = (np.interp(f, sorted(K), [K[g][i] for g in sorted(K)]) for i in (0, 1))
            yy, xx = np.mgrid[:H, :W]
            k = np.clip((1.25 - np.hypot((xx - x) / q["rx"], (yy - y) / q["ry"])) / .45, 0, 1)[..., None]
            k = k * k * (3 - 2 * k)
            if q.get("fade"):                                                               # in and out over some frames
                k = k * min(1, (f - min(K) + 1) / (q["fade"] + 1), (max(K) - f + 1) / (q["fade"] + 1))
            if q.get("soft"):                                                               # softer: only shape and colour, no hard detail of the kit's
                n = cv2.GaussianBlur(n, (0, 0), q["soft"])
            cv2.imwrite(str(p), np.clip(im * (1 - k) + n * k + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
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
                im = im * (1 - q) + cv2.resize(cv2.imread(str(AN / s / "frames" / f"{f:04d}.png")), o, interpolation=cv2.INTER_LANCZOS4).astype(np.float32) * q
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
            n = cv2.resize(cv2.imread(str(AN / s / "frames" / f"{f:04d}.png")), (im.shape[1], im.shape[0]), interpolation=cv2.INTER_LANCZOS4)
            cv2.imwrite(str(p), np.clip(im * (1 - k) + n * k + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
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


if __name__ == "__main__":
    for s in sys.argv[2:]:
        {"prep": prep, "relight": relight, "set": sset, "finish": finish}[sys.argv[1]](s)
