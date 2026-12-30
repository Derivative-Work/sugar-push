"""M5: a missed P frame in a shot where nobody moves (S9.8, the freeze; pdrop.py --bands does the work). Lost data only shows where something moved since the last picture that arrived. So between two frames the codec gets one more, never shown: the
hands tugged a little to one side; the frame after it, where they are back at rest, loses the slices that carry them. Those bands stay where the tug had them until the next tug or the next full picture (--clean).
  .venv/bin/python scripts/m5/pdrop_still.py <in dir> <out dir> --tugs 5550:44:-4,5553:-30:6 --clean 5610 --skin <hers>,<his> [pdrop.py's options]   (tug: frame that loses its slices : px right : px down, 1920 wide)"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np


def main():
    a = sys.argv
    src, out = Path(a[1]).resolve(), Path(a[2]).resolve()

    def take(k):
        i = a.index(k)
        v = a[i + 1]
        del a[i:i + 2]
        return v
    tugs = {int(t.split(":")[0]): [int(v) for v in t.split(":")[1:]] for t in take("--tugs").split(",")}
    cleans, skin = [int(x) for x in take("--clean").split(",")], [Path(x).resolve() for x in take("--skin").split(",")]      # (each full picture ends a stretch of damage: --clean 5577,5608)
    F = sorted(int(p.stem) for p in src.glob("*.png"))
    out.mkdir(parents=True, exist_ok=False)
    for lo, hi in zip([F[0], *cleans], [*cleans, F[-1] + 1]):
        part = [f for f in F if lo <= f < hi]
        if not any(f in tugs for f in part):
            for f in part:
                shutil.copyfile((src / f"{f:04d}.png").resolve(), out / f"{f:04d}.png")
            continue
        t = Path(tempfile.mkdtemp())
        for d in ("in", "k0", "k1"):
            (t / d).mkdir()
        n, back, drop = 1000, {}, []

        def put(link, f):
            nonlocal n
            if link is not None:
                os.symlink(link, t / f"in/{n}.png")
            for i, d in enumerate(skin):
                os.symlink(d / f"{f:04d}.png", t / f"k{i}/{n}.png")
            n += 1
        for f in part:
            if f in tugs:                                                                   # the picture before it, tugged: arrives, isn't shown
                im = cv2.imread(str(src / f"{f - 1:04d}.png"))[:, :, :3]
                cv2.imwrite(str(t / f"in/{n}.png"), cv2.warpAffine(im, np.float32([[1, 0, tugs[f][0]], [0, 1, tugs[f][1]]]), (im.shape[1], im.shape[0]), borderMode=cv2.BORDER_REPLICATE))
                put(None, f)
                drop.append(n)
            back[n] = f
            put(src / f"{f:04d}.png", f)
        subprocess.run([sys.executable, str(Path(__file__).with_name("pdrop.py")), str(t / "in"), str(t / "out"), *a[3:], "--drop", ",".join(map(str, drop)), "--skin", f"{t / 'k0'},{t / 'k1'}"], check=True)
        for k, f in back.items():
            shutil.move(t / f"out/{k}.png", out / f"{f:04d}.png")
            q = cv2.imread(str(out / f"{f:04d}.png"))[:, :, :3]                             # (lost colour data left green on the fingers, which could read as sick skin: skin keeps to the warm side, its light and its blocks stay as they fell)
            L = cv2.cvtColor(q.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
            hit = cv2.dilate((np.abs(cv2.imread(str(src / f"{f:04d}.png"))[:, :, :3].astype(np.float32) - q).max(2) > 3).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(np.float32)      # (only where data was lost)
            w = hit * np.clip((L[..., 0] - 10) / 8, 0, 1) * np.clip((L[..., 2] - 5) / 4, 0, 1)
            L[..., 1] += w * np.clip(9 - L[..., 1], 0, None)
            w = np.clip((L[..., 0] - 10) / 8, 0, 1) * np.clip((L[..., 1] - 4) / 3, 0, 1)
            L[..., 2] -= w * np.clip(L[..., 2] - 26, 0, None) * .7 * hit
            cv2.imwrite(str(out / f"{f:04d}.png"), np.clip(cv2.cvtColor(L, cv2.COLOR_LAB2BGR) * 255 + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
        print("PDROP still", part[0], "to", part[-1], "|", len(drop), "tugs")


main()
