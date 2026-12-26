"""M5 end video (human interventions 114, 115 and 118): the push in on the joined hands (S12.3, 7418-7607, 1280 x 720) through Wan 2.2's low-noise model, scripts/m5/vidtest.py's
wan_80h (from the picture at sigma 0.80, the hands and cuffs let in from 0.56), started from the carried skin (scratch/m5_review/r48/carry48.py). The model takes 81 frames, so the
push goes in three windows that overlap by 26 and 27 frames, each mask from the render's own object numbers; the first window has four mirrored frames ahead that are thrown away
(Wan's first frames come out bright), and the joins are cross-faded over the overlap's middle.
Usage: .venv/bin/python -I scripts/m5/endvid.py prep <carried frames> | run [--seed n] [--dry-run] | join | level [--seed n]; --v2 on all of them for the second version
Prompt verbatim in log/prompts/m5_endvid.md; takes in assets/gen/m5/endvid/; inputs and the joined frames in renders/m5/endvid/."""
import json
import os
import subprocess
import sys
from pathlib import Path

os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import cv2  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/m5"))
import vidtest as VT  # noqa: E402

LK, G, o = VT.LK, VT.G, VT.o
WIN = [(7418, 7498), (7473, 7553), (7527, 7607)]
FADE = 12                                                   # frames of cross-fade, in the middle of each overlap
PAD = 4
PARTS = [ROOT / "renders/m5/ending48/push/S12.3"] + [ROOT / f"renders/m5/ending48/parts/push_{a}/S12.3" for a in range(7450, 7607, 32)]
OUT, GEN = ROOT / "renders/m5/endvid", ROOT / "assets/gen/m5/endvid"
LK.OUT = OUT
LK.PROMPT_LOG = ROOT / "log/prompts/m5_endvid.md"
ARM = "wan_80c"
SCENE = ("A slow push in on a dancing couple's joined hands in a real, faded old ballroom at night, dark, 100 mm lens, shallow focus, nothing else of them but their "
         "sleeves. From the left a Black man's arm with dark brown skin, in a black shirt with thin dark green stripes, his open hand held sideways, thumb up, the palm "
         "toward us. From the right a white woman's arm with light skin, in a navy long-sleeved shirt, her hand palm down, her fingers on his. Where they meet the two "
         "hands are one: her fingers run on into his with no gap, no edge and no line between them, as if they had grown together, his dark brown skin shading smoothly "
         "into her light skin. They hardly move. Real skin with pores, fine lines and creases, real fabric, soft light. Behind them, out of focus, dancers in dark red "
         "tops, slowing to a stop. Whole, healthy, painless skin: no redness, no cut, no scar, no stitches, no swelling. " + LK.CFG["guardrails"])
# --v2: the first takes gave a dancer behind the hands a beard, his free hand a glassy skin and his striped sleeve checks: the dancers behind are said to be women, and every hand and
# both sleeves are held near the picture, not only the joined pair and its cuffs
V2 = "--v2" in sys.argv
if V2:
    SCENE = SCENE.replace("Behind them, out of focus, dancers in dark red tops, slowing to a stop.", "Behind them, out of focus, only women, with smooth faces and short dark hair, in "
                          "plain dark red T-shirts, slowing to a stop.").replace("in a black shirt with thin dark green stripes,", "in a black shirt with thin, straight, dark green stripes,")
    assert "only women" in SCENE and "straight" in SCENE
    VT.NEG = VT.NEG + ", beard, stubble, moustache, man in the background, checked shirt, plaid"
VT.PROMPT["wan"] = SCENE
TAG = "_v2" if V2 else ""


def inp(i):
    return OUT / f"in/w{i}.mp4", OUT / f"in/w{i}_mask{TAG}.png"


def prep(d):
    d = Path(d)
    (OUT / "in").mkdir(parents=True, exist_ok=True)
    A = VT.ARMS2[ARM]
    lo = VT.t_of(A["hold"]) / VT.t_of(A["sigma"])
    for i, (a, b) in enumerate(WIN):
        fs = ([a + PAD - j for j in range(PAD)] if i == 0 else []) + list(range(a, b + 1))
        q = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1280x720", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "4",
                              "-preset", "slow", "-pix_fmt", "yuv444p", str(inp(i)[0])], stdin=subprocess.PIPE)
        for f in fs:
            q.stdin.write(Image.open(ROOT / d / f"{f:04d}.png").convert("RGB").tobytes())
        q.stdin.close()
        assert q.wait() == 0
        m = np.zeros((720, 1280), np.uint8)
        for f in range(a, b + 1, 5):
            s = next(p for p in PARTS if (p / "id" / f"{f:04d}.exr").exists())
            ids = json.loads((s / "rp/ids.json").read_text())
            k = np.round(cv2.imread(str(s / "id" / f"{f:04d}.exr"), cv2.IMREAD_UNCHANGED)[:, :, 0] * 64).astype(int)
            p = cv2.morphologyEx(np.isin(k, [v["id"] for n, v in ids.items() if n.startswith("hands43_") and n.count("_") == 2]).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
            if V2:
                m |= np.isin(k, [v["id"] for n, v in ids.items() if n.startswith("hands43_") or "suit" in n]).astype(np.uint8) * 255
            m |= ((p > 0) | (np.isin(k, [v["id"] for n, v in ids.items() if "suit" in n]) & (cv2.distanceTransform(1 - p, cv2.DIST_L2, 5) < 90))).astype(np.uint8) * 255
        m = cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))), (0, 0), 10).astype(np.float32) / 255
        Image.fromarray(((1 - m * (1 - lo)) * 255 + .5).astype(np.uint8)).convert("RGB").save(inp(i)[1])
        print("PREP", i, a, b, len(fs), "wanted,", len(VT.frames(inp(i)[0], 999)), "in the file; hold share", round(float((m > .5).mean()), 3), flush=True)


def take(i, seed):
    return GEN / f"S12.3_{ARM}{TAG}_w{i}_s{seed}.mp4"


def run(seed, dry):
    GEN.mkdir(parents=True, exist_ok=True)
    if not LK.PROMPT_LOG.exists() and not dry:
        LK.PROMPT_LOG.write_text("# M5 end video: prompts and seeds\n\nVerbatim, in the order queued (scripts/m5/endvid.py; the arm is scripts/m5/vidtest.py's).\n")
    for i, (a, b) in enumerate(WIN):
        v, mk = LK.up(inp(i)[0], f"m5ev_w{i}.mp4", dry), LK.up(inp(i)[1], f"m5ev_w{i}_mask{TAG}.png", dry)
        VT.ARMS2["w"] = {**VT.ARMS2[ARM], **({"pad": PAD} if i == 0 else {})}
        LK.take("m5ev", VT.wan("w", seed, v, mk), take(i, seed), {"seed": seed, "prompt": SCENE, "negative": VT.NEG, "shot": "S12.3", "frames": [a, b], "arm": ARM + TAG,
                "window": i, **VT.ARMS2["w"]}, dry)


def join(seed):
    d = OUT / f"s{seed}{TAG}"
    d.mkdir(parents=True, exist_ok=False)
    L = [VT.frames(take(i, seed), 999) for i in range(3)]
    print("JOIN", [len(x) for x in L])
    for f in range(WIN[0][0], WIN[-1][1] + 1):
        c = [(i, f - a) for i, (a, b) in enumerate(WIN) if a <= f <= b]
        if len(c) == 1:
            im = L[c[0][0]][c[0][1]]
        else:
            (i, x), (j, y) = c
            mid = (WIN[j][0] + WIN[i][1]) / 2
            t = min(max((f - mid) / FADE + .5, 0), 1)
            im = np.clip(L[i][x].astype(np.float32) * (1 - t) + L[j][y].astype(np.float32) * t + .5, 0, 255).astype(np.uint8)
        Image.fromarray(im).save(d / f"{f:04d}.png", compress_level=1)


def level(seed):
    """the first four frames after the cut come out brighter than the rest (the mirrored frames ahead take only part of it): each colour is scaled so that it stands to the
    input as it does over the next nine frames; every other frame is copied"""
    d, e = OUT / f"s{seed}{TAG}", OUT / f"s{seed}{TAG}_level"
    e.mkdir(parents=True, exist_ok=False)
    a, src = WIN[0][0], VT.frames(inp(0)[0], 999)[PAD:]
    rd = lambda f: np.asarray(Image.open(d / f"{f:04d}.png").convert("RGB"), np.float32)
    off = np.median([rd(f).mean((0, 1)) - src[f - a].mean((0, 1)) for f in range(a + 4, a + 13)], 0)
    for f in range(a, WIN[-1][1] + 1):
        im = rd(f)
        if f < a + 4:
            g = (src[f - a].mean((0, 1)) + off) / im.mean((0, 1))
            im = np.clip(im * g + .5, 0, 255)
            print("LEVEL", f, g.round(3), flush=True)
        Image.fromarray(im.astype(np.uint8)).save(e / f"{f:04d}.png", compress_level=1)


if __name__ == "__main__":
    sd = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else VT.SEEDS[0]
    {"prep": lambda: prep(sys.argv[2]), "run": lambda: run(sd, "--dry-run" in sys.argv), "join": lambda: join(sd), "level": lambda: level(sd)}[sys.argv[1]]()
