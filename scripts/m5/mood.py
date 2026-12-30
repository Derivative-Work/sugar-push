"""M5: a photoreal take under our own render's light (human interventions 137: "the other takes are losing the moodiness the renders have"). The generator evens the light out and makes the lamps' amber neutral; our render of the
same frames has the hall's light as it should be: dark, amber, falling off away from the stage. Both show the same picture, so the broad light (everything wider than about "radius" px at 1920) is taken from the render, by
brightness and by colour, and the take keeps its own detail. The lamps keep their brightness. Then a gentle film curve, glow round the lamps and grain. The same for every frame of a cut.
  mood.py <take frames> <render frames> <out> --look <name>     looks in config/m5_mood.json; grain from config/seeds.json "m5_finish". PNG in, PNG out, the same names."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
C = json.loads((ROOT / "config/m5_mood.json").read_text())
SEED = json.loads((ROOT / "config/seeds.json").read_text())["m5_finish"]
Y = np.array([.0722, .7152, .2126], np.float32)          # B, G, R
lin = lambda im: (im[:, :, :3].astype(np.float32) / 255) ** 2.2
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def wide(x, r):
    """x blurred by r px (a quarter of the size is enough)"""
    h, w = x.shape[:2]
    return cv2.resize(cv2.GaussianBlur(cv2.resize(x, (w // 4, h // 4), interpolation=cv2.INTER_AREA), (0, 0), r / 4), (w, h), interpolation=cv2.INTER_LINEAR)


def mood(im, ref, L, n):
    T = lin(im)
    H, W = T.shape[:2]
    k = W / 1920
    R = np.maximum(cv2.resize(lin(ref), (W, H), interpolation=cv2.INTER_CUBIC), 0)
    yT, yR = T @ Y, R @ Y
    lamp = ss(yR, .35, .8)                                                              # the render's lamps, and only those: a bright patch of the take's floor isn't one
    lamp = np.clip(cv2.GaussianBlur(cv2.dilate(lamp, np.ones((int(9 * k) | 1,) * 2)), (0, 0), 4 * k), 0, 1) * ss(yT, .28, .6)
    e = .0015
    if "_grade" in L:                                                                   # a grade only: one brightness and one colour for the whole cut, no light moved
        a, b = (np.broadcast_to(np.float32(v), T.shape) for v in L["_grade"])
        ca, cb = a, b
    else:
        a, b = (wide(np.minimum(v, .6), L["radius"] * k) + e for v in (T, R))
        ca, cb = (wide(np.minimum(v, .6), L["tint_radius"] * k) + e for v in (T, R))
    ya, yb = a @ Y, b @ Y
    light = np.clip(yb / ya, .02, L.get("most", 2.5)) ** L["light"]                                      # how bright, at each place
    tint = ((cb / (cb @ Y)[..., None]) / (ca / (ca @ Y)[..., None])) ** L["colour"]       # and which colour the light has there
    x = T * light[..., None] * np.clip(tint, .2, 3)
    if L["pink"] < 1 and "_grade" not in L:                                              # the generator's pink rims and plum walls: no bluer against green than the render is there (a little room left)
        q = wide(np.minimum(R, .6), 12 * k) + e / 4
        cap = np.maximum(q[..., 0] / q[..., 1], .22) * 1.15 * x[..., 1]
        x[..., 0] = np.where(x[..., 0] > cap, cap + (x[..., 0] - cap) * L["pink"], x[..., 0])
    if L.get("red", 1) < 1 and "_grade" not in L:                                       # no redder against green than the render is there, a third more allowed: the generator paints red smears on hands and faces in fast movement, and nothing on anybody may read as a wound
        q = wide(np.minimum(R, .6), 10 * k) + e / 4
        cap = np.maximum(q[..., 2] / q[..., 1], 1.5) * 1.33 * x[..., 1]
        x[..., 2] = np.where(x[..., 2] > cap, cap + (x[..., 2] - cap) * L["red"], x[..., 2])
    x *= 2 ** L["ev"]
    y = x @ Y
    if L["contrast"] != 1:                                                              # round the broad light, so that the dark sides of people go down and the lit edges stay
        m = wide(y, 30 * k) + e
        q = (np.maximum(y, 1e-5) / m) ** (L["contrast"] - 1)
        x *= np.clip(q, .4, 1.6)[..., None]
        y = x @ Y
    x = np.maximum(y[..., None] + (x - y[..., None]) * L["saturation"], 0)
    if L.get("haze"):                                                                   # the hall's haze: a little of the broad light lies over everything, so that the dark isn't empty
        x = x * (1 - L["haze"]) + wide(np.minimum(R, .6), 220 * k) * L["haze"]          # (as wide as the room: nearer, somebody's sleeve lay as a grey patch on dark hair)
    c, w = np.array(L["lamps"], np.float32), yT
    if L.get("core"):                                                                   # the bulbs themselves as bright and as white as the render's
        k_ = ss(yR, .6, .92)[..., None] * L["core"]
        c, w = c * (1 - k_) + np.array([.74, .92, 1.0], np.float32) * k_, np.maximum(yT, yR * (1 + .5 * k_[..., 0]))
    if L.get("own_lamps"):                                                              # lights that aren't tungsten (the glowing line on the floor) in the render's own colour
        q = cv2.GaussianBlur(R, (0, 0), 1.5 * k)
        c, w = q / np.maximum(q.max(2, keepdims=True), 1e-4), np.maximum(yT, yR * 1.2)
        gl = np.clip(ss(cv2.GaussianBlur(yR, (0, 0), 6 * k), .03, .15), 0, 1)[..., None]   # and its glow on the boards
        x = x * (1 - gl) + np.maximum(x, .8 * q) * gl
    x = x * (1 - lamp[..., None]) + np.maximum(x * .5, w[..., None] * c) * lamp[..., None]
    g = np.maximum(x - .35, 0)                                                          # the glow round the lamps
    x += cv2.GaussianBlur(g, (0, 0), 9 * k) * np.array([.06, .2, .5], np.float32) * L["glow"] + wide(g, 60 * k) * np.array([.05, .16, .34], np.float32) * L["glow"]
    s = L["shoulder"]
    x = np.where(x > s, s + (1 - s) * (1 - np.exp(-np.maximum(x - s, 0) / (1 - s))), x)   # a soft shoulder for the lamps
    x = np.maximum(x - L["black"], 0) / (1 - L["black"])
    v = np.clip(x, 0, 1) ** (1 / 2.2)
    rng = np.random.default_rng([SEED, n])
    j = W / 1280
    g = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .75 * j) * 1.8 * j
    m = v @ Y
    return np.clip((v + g[..., None] * L["grain"] * np.clip(L.get("grain_dark", .35) + m * 1.6, 0, 1)[..., None]) * 255 + .5, 0, 255).astype(np.uint8)


def means(src, ren, F):
    """the mean light of the take and of the render, by colour, over the cut"""
    f = lambda d: np.mean([np.minimum(lin(cv2.resize(cv2.imread(str(d / n)), (480, 270), interpolation=cv2.INTER_AREA)), .6).mean((0, 1)) for n in F], 0).tolist()
    return [f(src), f(ren)]


def one(a):
    p, r, o, L = a
    cv2.setNumThreads(1)
    cv2.imwrite(str(o / p.name), mood(cv2.imread(str(p)), cv2.imread(str(r / p.name)), L, int(p.stem)), [cv2.IMWRITE_PNG_COMPRESSION, 1])


if __name__ == "__main__":
    cv2.setNumThreads(1)                                                                # (before the fork: the workers would wait for its threads for ever)
    src, ren, out = (Path(x) for x in sys.argv[1:4])
    L = {**C["looks"]["base"], **C["looks"][sys.argv[sys.argv.index("--look") + 1]]}
    if "--most" in sys.argv:                                                            # how many times brighter a place may get (a floor that came out black from above)
        L["most"] = float(sys.argv[sys.argv.index("--most") + 1])
    if "--tint" in sys.argv:                                                            # how wide the colour of the light is taken (px at 1920): very wide for a floor from above, whose dark 8-bit colours are too coarse place by place
        L["tint_radius"] = float(sys.argv[sys.argv.index("--tint") + 1])
    L["own_lamps"] = "--own-lamps" in sys.argv
    for o in ("red", "light", "pink"):                                                    # held to the render's redness, or light, less (S6.4: a dark brown hand that is black in the render came out greenish)
        if "--" + o in sys.argv:
            L[o] = float(sys.argv[sys.argv.index("--" + o) + 1])
    if "--grain" in sys.argv:                                                           # less grain where the floor is almost black
        L["grain"] = float(sys.argv[sys.argv.index("--grain") + 1])
    out.mkdir(parents=True, exist_ok=False)
    J = [(p, ren, out, L) for p in sorted(src.glob("*.png")) if (ren / p.name).exists()]
    if L.get("grade_only"):
        L["_grade"] = means(src, ren, [j[0].name for j in J[::12]])
    with ProcessPoolExecutor(12) as ex:
        list(ex.map(one, J))
    print("MOOD", len(J), "frames", out)
