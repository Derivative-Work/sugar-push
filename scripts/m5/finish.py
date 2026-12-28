"""M5: the film finish (human interventions 124, option 1): a picture's light brought up to a photographed scene's, then a film curve, colour, the bulbs' glow, a lens's soft edges, grain. The same for every frame of a cut.
Usage: .venv/bin/python -I scripts/m5/finish.py <frames folder> <out folder> --look <name> [--ev x] ; looks in config/m5_finish.json. PNG in, PNG out, the same names; grain from config/seeds.json "m5_finish"."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
C = json.loads((ROOT / "config/m5_finish.json").read_text())
SEED = json.loads((ROOT / "config/seeds.json").read_text())["m5_finish"]
Y = np.array([.0722, .7152, .2126], np.float32)          # B, G, R


def curve(x):
    """a filmic toe and shoulder (Narkowicz's fit of ACES)"""
    return np.clip(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0, 1)


def finish(im, L, n):
    x = np.maximum((im.astype(np.float32) / 255) ** 2.2 - L["black"], 0) * 2 ** L["ev"] * np.array(L["balance"], np.float32)
    h = np.maximum(x - L["glow_from"], 0)
    x = x + cv2.GaussianBlur(h, (0, 0), 7) * np.array([.05, .14, .42], np.float32) * L["halation"] + cv2.GaussianBlur(h, (0, 0), 45) * np.array([.08, .12, .2], np.float32) * L["bloom"]
    x = curve(x * .8)
    y = x @ Y
    x = np.clip(y[..., None] + (x - y[..., None]) * L["saturation"], 0, 1)
    w = np.clip(1 - y / .16, 0, 1)[..., None]             # the shadows lean a little cool, the lights a little warm
    x = x * (1 + w * np.array(L["shadows"], np.float32)) + w * L["lift"] * np.array([1.1, 1., .9], np.float32)
    v = np.clip(x, 0, 1) ** (1 / 2.2)
    H, W = v.shape[:2]
    yy, xx = np.mgrid[:H, :W].astype(np.float32)
    r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))
    s = np.clip((r - .75) / .6, 0, 1)[..., None]
    v = (v * (1 - s) + cv2.GaussianBlur(v, (0, 0), 1.5) * s) * (1 - L["vignette"] * np.clip(r - .45, 0, 1)[..., None] ** 1.5)
    if L["soft"]:
        v = cv2.GaussianBlur(v, (0, 0), L["soft"])
    rng = np.random.default_rng([SEED, n])
    k = W / 1280
    g = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .75 * k) * 1.8 * k
    c = cv2.GaussianBlur(rng.normal(0, 1, (H, W, 3)).astype(np.float32), (0, 0), .9 * k) * 1.1 * k
    m = v @ Y
    return np.clip((v + (g[..., None] + c) * L["grain"] * np.clip(1.15 - np.abs(m - .38) * 1.6, .25, 1)[..., None]) * 255 + .5, 0, 255).astype(np.uint8)


def one(a):
    p, o, L = a
    cv2.setNumThreads(1)
    im = cv2.imread(str(p))[:, :, :3]
    cv2.imwrite(str(o / p.name), finish(im, L, int(p.stem)), [cv2.IMWRITE_PNG_COMPRESSION, 1])


if __name__ == "__main__":
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    L = {**C["looks"]["base"], **C["looks"][sys.argv[sys.argv.index("--look") + 1]]}
    if "--ev" in sys.argv:
        L["ev"] = float(sys.argv[sys.argv.index("--ev") + 1])
    out.mkdir(parents=True, exist_ok=False)
    J = [(p, out, L) for p in sorted(src.glob("*.png"))]
    with ProcessPoolExecutor(8) as ex:
        list(ex.map(one, J))
    print("FINISH", len(J), "frames", out)
