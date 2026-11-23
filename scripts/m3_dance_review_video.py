#!/usr/bin/env python
"""One continuous review video of the dance rig: all spans, four views, the review audio with a click on each count 1.

Builds from the preview frames that scripts/m3_dance.sh has already rendered, so it needs no Blender and no GPU.
    .venv/bin/python scripts/m3_dance_review_video.py [--out renders/m3/dance/previews/m3_dance_review.mp4] [--jobs 20]
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "blender"))
import dance_post as DP  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

SPANS = ("verse1", "rotation1", "chorus1")
GRID = (("side", "overhead"), ("wide", "line"))
BAR = 34


def frame_job(job):
    i, span, f, lab, tmp = job
    d = DP.OUT / span / "preview"
    ims = {p: Image.open(d / p / f"{f:04d}.png").convert("RGB") for row in GRID for p in row}
    W, H = ims["side"].size
    canvas = Image.new("RGB", (W * 2, H * 2 + BAR), (16, 17, 20))
    dr = ImageDraw.Draw(canvas)
    f1, f2 = DP.font(18), DP.font(13)
    for r, row in enumerate(GRID):
        for c, p in enumerate(row):
            canvas.paste(ims[p], (c * W, BAR + r * H))
            dr.text((c * W + 8, BAR + r * H + 6), p, font=f2, fill=(230, 230, 230))
    dr.text((10, 7), f"{span}  bar {lab['bar']}.{lab['beat']}  count {lab['count8']}", font=f1, fill=(255, 255, 255))
    dr.text((330, 9), lab["main"], font=f1, fill=(255, 210, 120))
    dr.text((W * 2 - 120, 9), f"{f / 30:7.2f} s  f{f}", font=f2, fill=(180, 180, 180))
    canvas.save(Path(tmp) / f"{i:05d}.png", compress_level=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(DP.OUT / "previews" / "m3_dance_review.mp4"))
    ap.add_argument("--jobs", type=int, default=20)
    a = ap.parse_args()
    jobs, frames = [], []
    tmp = tempfile.mkdtemp(prefix="m3_review_", dir=DP.OUT)
    try:
        for span in SPANS:
            L = json.loads((DP.OUT / span / "labels.json").read_text())
            for f, lab in zip(L["frames"], L["rows"]):
                if frames and f != frames[-1] + 1:
                    raise SystemExit(f"frames not continuous at {span} f{f} (previous f{frames[-1]})")
                jobs.append((len(frames), span, f, lab, tmp))
                frames.append(f)
        with Pool(a.jobs) as pool:
            for _ in pool.imap_unordered(frame_job, jobs, chunksize=8):
                pass
        wav = Path(tmp) / "audio.wav"
        DP.audio_segment(frames[0] / 30, (frames[-1] + 1) / 30, wav)
        out = Path(a.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-i", str(Path(tmp) / "%05d.png"),
                        "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart", "-c:a", "aac", "-b:a", "192k", "-shortest", str(out)], check=True)
        print(out, len(frames), "frames", f"{len(frames) / 30:.2f} s", f"{out.stat().st_size / 1e6:.1f} MB")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
