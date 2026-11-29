#!/usr/bin/env python
"""One continuous review video of the dance rig: all spans, four views, the review audio with a click on each count 1.

Builds from the preview frames that scripts/m3_dance.sh has already rendered, so it needs no Blender and no GPU.
    .venv/bin/python scripts/m3_dance_review_video.py [--out renders/m3/dance/previews/m3_dance_review.mp4] [--jobs 20]

--clips (round 25): moments of the round from the pipeline's preview frames, two views side by side, each at full speed and
then at half speed (the audio slowed to match, its pitch kept), from a JSON list of clips ({title, b0, b1, cams}: beats on the
grid, the clip's frames found in whichever span holds them):
    .venv/bin/python scripts/m3_dance_review_video.py --clips scripts/m3_dance_review_clips.json \
        --out renders/m3/dance/previews/m3_dance_round25_new_span.mp4

--compare (round 24): two rounds side by side, clip by clip, each clip at full speed and then at half speed (the audio
slowed to match, its pitch kept), from clip folders rendered for both rounds: <root>/vid/<span>_<b0>_<follow>/ with the
frames as <frame>.png and a frames.json ({frames, counts, label_lead, label_follow, main}), as a review render writes them
(round 24: scratch/m3_dance/r24/tuck_side_cam.py, every tuck turn from the side camera).
    .venv/bin/python scripts/m3_dance_review_video.py --compare <before_root> <after_root> --labels "round 23,round 24" \
        --title "tuck turns" --out renders/m3/dance/previews/m3_dance_round24_tucks_r23_r24.mp4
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

SPANS = ("verse1", "rotation1", "chorus1", "chorus1_tail", "verse2", "rotation2", "chorus2", "verse3")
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


def compare_job(job):
    i, pa, pb, head, sub, la, lb, tmp = job
    A, B = Image.open(pa).convert("RGB"), Image.open(pb).convert("RGB")
    W, H = A.size
    canvas = Image.new("RGB", (W * 2, H + BAR), (16, 17, 20))
    canvas.paste(A, (0, BAR))
    canvas.paste(B, (W, BAR))
    dr = ImageDraw.Draw(canvas)
    f1, f2 = DP.font(17), DP.font(14)
    dr.text((10, 8), head, font=f1, fill=(255, 255, 255))
    dr.text((W * 2 - 230, 9), sub, font=f2, fill=(255, 210, 120))
    for x, lab in ((0, la), (W, lb)):
        dr.rectangle((x, BAR, x + 12 + 8 * len(lab), BAR + 22), fill=(0, 0, 0))
        dr.text((x + 6, BAR + 3), lab, font=f2, fill=(255, 255, 0))
    dr.line((W, BAR, W, BAR + H), fill=(16, 17, 20), width=2)
    canvas.save(Path(tmp) / f"{i:05d}.png", compress_level=1)


def compare(a):
    """Two rounds side by side, every clip both have, in song order, each at full speed and then half speed."""
    ra, rb = Path(a.compare[0]), Path(a.compare[1])
    la, lb = a.labels.split(",")
    order = {s: k for k, s in enumerate(SPANS)}
    names = sorted({p.name for p in (ra / "vid").iterdir() if (p / "frames.json").exists()} &
                   {p.name for p in (rb / "vid").iterdir() if (p / "frames.json").exists()},
                   key=lambda n: (order.get(n.rsplit("_", 2)[0], 9), int(n.rsplit("_", 2)[1]), n))
    tmp = Path(tempfile.mkdtemp(prefix="m3_compare_", dir=DP.OUT))
    try:
        segs = []
        for k, nm in enumerate(names):
            ja, jb = (json.loads((r / "vid" / nm / "frames.json").read_text()) for r in (ra, rb))
            if ja["frames"] != jb["frames"]:
                raise SystemExit(f"{nm}: the two rounds' clips cover different frames")
            span, b0 = nm.rsplit("_", 2)[0], int(nm.rsplit("_", 2)[1])     # (span names with "_" in them: round 26)
            who = f"{jb['label_lead']} + {jb['label_follow']}" + ("  (the main couple)" if jb.get("main") else "")
            head = f"{a.title}: {span} beat {b0}, {who}"
            for speed, rep in (("full speed", 1), ("half speed", 2)):
                d = tmp / f"s{k:02d}_{rep}"
                d.mkdir()
                jobs = []
                for f, c in zip(ja["frames"], ja["counts"]):
                    for _ in range(rep):
                        jobs.append((len(jobs), ra / "vid" / nm / f"{f:04d}.png", rb / "vid" / nm / f"{f:04d}.png", head,
                                     f"count {c:4.2f}   {speed}", la, lb, d))
                with Pool(a.jobs) as pool:
                    for _ in pool.imap_unordered(compare_job, jobs, chunksize=8):
                        pass
                wav = d / "audio.wav"
                DP.audio_segment(ja["frames"][0] / 30, (ja["frames"][-1] + 1) / 30, wav)
                mp4 = tmp / f"s{k:02d}_{rep}.mp4"
                af = ["-af", "atempo=0.5"] if rep == 2 else []
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-i", str(d / "%05d.png"), "-i", str(wav),
                                *af, "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", str(mp4)], check=True)
                segs.append(mp4)
                shutil.rmtree(d)
        lst = tmp / "list.txt"
        lst.write_text("".join(f"file '{p}'\n" for p in segs))
        out = Path(a.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                        "-movflags", "+faststart", str(out)], check=True)
        print(out, len(names), "clips", f"{out.stat().st_size / 1e6:.1f} MB")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def clip_job(job):
    i, paths, names, head, sub, tmp = job
    ims = [Image.open(p_).convert("RGB") for p_ in paths]
    W, H = ims[0].size
    canvas = Image.new("RGB", (W * len(ims), H + BAR), (16, 17, 20))
    dr = ImageDraw.Draw(canvas)
    f1, f2 = DP.font(17), DP.font(14)
    for k, (im, nm) in enumerate(zip(ims, names)):
        canvas.paste(im, (k * W, BAR))
        dr.rectangle((k * W, BAR, k * W + 12 + 8 * len(nm), BAR + 22), fill=(0, 0, 0))
        dr.text((k * W + 6, BAR + 3), nm, font=f2, fill=(255, 255, 0))
    dr.text((10, 8), head, font=f1, fill=(255, 255, 255))
    dr.text((W * len(ims) - 300, 9), sub, font=f2, fill=(255, 210, 120))
    canvas.save(Path(tmp) / f"{i:05d}.png", compress_level=1)


def clips(a):
    """Moments of the round, two views side by side, each at full speed and then half speed (see the module docstring)."""
    import dance_steps as DS
    g = DS.Grid()
    where, labs = {}, {}
    for span in SPANS:
        lp = DP.OUT / span / "labels.json"
        if not lp.exists():
            continue
        L = json.loads(lp.read_text())
        for f, lab in zip(L["frames"], L["rows"]):
            where.setdefault(f, span)
            labs.setdefault(f, lab)
    spec = json.loads(Path(a.clips).read_text())["clips"]
    tmp = Path(tempfile.mkdtemp(prefix="m3_clips_", dir=DP.OUT))
    try:
        segs = []
        for k, cl in enumerate(spec):
            f0, f1 = int(round(g.time(cl["b0"]) * 30)), int(round(g.time(cl["b1"]) * 30))
            frames = [f for f in range(f0, f1) if f in where]
            if not frames:
                raise SystemExit(f"clip {cl['title']}: no frames rendered for beats {cl['b0']}-{cl['b1']}")
            for speed, rep in (("full speed", 1), ("half speed", 2)):
                d = tmp / f"s{k:02d}_{rep}"
                d.mkdir()
                jobs = []
                for f in frames:
                    lab = labs[f]
                    paths = [DP.OUT / where[f] / a.frames_dir / c / f"{f:04d}.png" for c in cl["cams"]]
                    sub = f"bar {lab['bar']}.{lab['beat']}  count {lab['count8']}  {speed}"
                    for _ in range(rep):
                        jobs.append((len(jobs), paths, cl["cams"], cl["title"], sub, d))
                with Pool(a.jobs) as pool:
                    for _ in pool.imap_unordered(clip_job, jobs, chunksize=8):
                        pass
                wav = d / "audio.wav"
                DP.audio_segment(frames[0] / 30, (frames[-1] + 1) / 30, wav)
                mp4 = tmp / f"s{k:02d}_{rep}.mp4"
                af = ["-af", "atempo=0.5"] if rep == 2 else []
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-i", str(d / "%05d.png"), "-i", str(wav),
                                *af, "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", str(mp4)], check=True)
                segs.append(mp4)
                shutil.rmtree(d)
        lst = tmp / "list.txt"
        lst.write_text("".join(f"file '{p}'\n" for p in segs))
        out = Path(a.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                        "-movflags", "+faststart", str(out)], check=True)
        print(out, len(spec), "clips", f"{out.stat().st_size / 1e6:.1f} MB")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(DP.OUT / "previews" / "m3_dance_review.mp4"))
    ap.add_argument("--jobs", type=int, default=20)
    ap.add_argument("--compare", nargs=2, default=None, metavar=("BEFORE_ROOT", "AFTER_ROOT"),
                    help="two rounds' clip folders side by side (see the module docstring)")
    ap.add_argument("--labels", default="before,after")
    ap.add_argument("--title", default="compare")
    ap.add_argument("--clips", default=None, help="a JSON list of clips from the preview frames (see the module docstring)")
    ap.add_argument("--frames-dir", default="preview", help="--clips: each span's folder of views (preview; or a skeleton "
                    "drawing of the views when the GPU is taken)")
    a = ap.parse_args()
    if a.compare:
        return compare(a)
    if a.clips:
        return clips(a)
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
