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


def prep(s):
    S = C["shots"][s]
    pad(O / f"render/{s}/codex/{s}", O / f"raw/{s}", S["cut"], S["frames"])
    pad(AN / s / "frames", O / f"light/{s}", S["cut"], S["frames"])
    py("scripts/m5/steady.py", O / f"raw/{s}", O / f"light/{s}", O / f"layout/{s}")
    py("scripts/m5/mood.py", O / f"layout/{s}", O / f"light/{s}", O / f"dark/{s}", "--look", "src", *C["shots"][s].get("mood", []))


def still_frames(s):
    S = C["shots"][s]
    return [S["frames"][0] if f == "first" else int(f) for f in S["stills"]]


def sset(s, seed=SEED):
    S = C["shots"][s]
    r, m = O / f"set/{s}_raw", O / f"set/{s}_room"
    r.mkdir(parents=True, exist_ok=False)
    for f in still_frames(s):
        p = O / f"out/{s}t_st_s{S.get('seeds', {}).get(str(f), seed)}" / f"{f:04d}.png"
        assert p.exists(), p
        if str(f) not in S.get("fix", {}):
            os.symlink(p, r / p.name)
            continue
        a, b = (cv2.imread(str(q))[:, :, :3].astype(np.float32) for q in (p, O / f"layout/{s}/{p.name}"))
        k = np.zeros(a.shape[:2], np.float32)
        for o in S["fix"][str(f)]:
            cv2.fillPoly(k, [np.array(o, np.int32)], 1.0)
        k = cv2.GaussianBlur(k, (0, 0), 2)[:, :, None]
        cv2.imwrite(str(r / p.name), np.clip(a * (1 - k) + b * k + .5, 0, 255).astype(np.uint8))
    py("scripts/m5/roomcolour.py", f"look_{s}", r, O / f"layout/{s}", m)
    py("scripts/m5/mood.py", m, O / f"light/{s}", O / f"out/{s}_set", "--look", "src", *C["shots"][s].get("mood", []))


def finish(s, seed=SEED):
    a, b = C["shots"][s]["cut"]
    t = O / f"steady/{s}_s{seed}"
    c = O / f"cutframes/{s}_s{seed}"
    if not t.exists():
        py("scripts/m5/steady.py", O / f"out/{s}t_d_s{seed}_hd", O / f"light/{s}", t, "--own", "0.15", "--reach", "9")
    if not c.exists():
        c.mkdir(parents=True)
        for f in range(a, b + 1):
            os.symlink(t / f"{f:04d}.png", c / f"{f:04d}.png")
    py("scripts/m5/mood.py", c, O / f"light/{s}", O / f"final/{s}", "--look", "D", *C["shots"][s].get("mood", []))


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
        {"prep": prep, "set": sset, "finish": finish}[sys.argv[1]](s)
