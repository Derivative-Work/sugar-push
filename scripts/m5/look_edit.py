"""M5: a stretch of the song in the photoreal look, at 1080p, with the on-screen text and the music: <first>-<last> song frames -> <out.mp4>. A cut that has its look (renders/m5/look/final/<cut>/) is taken from there; any other is
the installed video's picture, enlarged. Inserts and the montage's variants as scripts/m5/animatic.py's edit picks them. The text is the installed overlay (960 x 540, enlarged; made again at full size for the final).
  .venv/bin/python scripts/m5/look_edit.py 322-1077 renders/m5/look/reel/verse1.mp4 [--mbit 8] [--no-captions]
The sung lines are burned in over everything else (scripts/m5/captions.py; human interventions 164)."""
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import animatic as X  # noqa: E402

ROOT = X.ROOT
FIN, INS = ROOT / "renders/m5/look/final", ROOT / "renders/m5/animatic"
W, H = 1920, 1080
LOOK_INS = {"S11.3a": (6472, 6511), "S6.6a": (3661, 3680), "S4.5a": (1796, 1915)}   # inserts that exist only in the look (decisions 271, 280, 283): over the cut they stand in, once their pictures are there


def captions():
    """[(first frame, last frame, premultiplied picture, alpha)] of the sung lines"""
    C = X.json.loads((ROOT / "config/captions.json").read_text())["lines"]
    for i, c in enumerate(C):
        o = cv2.imread(str(INS / f"captions/x1/{i:02d}.png"), cv2.IMREAD_UNCHANGED).astype(np.float32)[H - 200:]
        yield c["from"], c["to"], o[:, :, :3], o[:, :, 3:] / 255


def picture(s, f, whole=False):
    p = FIN / f"lost/{f:04d}.png"                                                            # (a change of partner with the hands' slices lost: cutdrop.py)
    if p.exists() and not whole:
        return cv2.imread(str(p))[:, :, :3], True
    v = X.montage_source(f) if s not in LOOK_INS and X.montage_jobs(s) else None
    for d in ((FIN / s / f"variant_k{v}", INS / s / f"variant_k{v}/frames") if v is not None else (FIN / s, INS / s / "frames")):
        p = d / f"{f:04d}.png"
        if p.exists():
            im = cv2.imread(str(p))[:, :, :3]
            return (im if im.shape[1] == W else cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)), d.is_relative_to(FIN)
    return np.zeros((H, W, 3), np.uint8), False


def tape(im, s, f, S):
    """the paused tape's noise (animatic.py's own, at its size), on the frozen frames of the pause and the first ones after it"""
    T = X.A["tape"]
    if s not in (T["pause"]["shot"], T["slowed"]["shot"]):
        return im
    V, f0 = T["vhs"], X.shot_range(s)[0]
    i = f - f0
    fz = {r[0]: r[2] for r in X.json.loads((INS / s / "shot.json").read_text()).get("time_map", [])}
    k = 1.0 if s == T["pause"]["shot"] and fz.get(f) else 1.0 - i / V["settle_frames"] if s == T["slowed"]["shot"] and i < V["settle_frames"] else 0
    if not k:
        return im
    seed = X.json.loads((ROOT / "config/seeds.json").read_text())["m5_animatic"] + S["shots"].index(s)
    r = np.random.default_rng(seed)
    base = [(r.random() * 540, r.uniform(1.5, 4.0), int(r.integers(V["band_h"][0], V["band_h"][1]))) for _ in range(V["bands"])]
    p = X.vhs(Image.fromarray(cv2.cvtColor(cv2.resize(im, (960, 540), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)), k, np.random.default_rng([seed, f]), V, i, base)
    return cv2.resize(cv2.cvtColor(np.asarray(p), cv2.COLOR_RGB2BGR), (W, H), interpolation=cv2.INTER_CUBIC)


def main(a, b, out, mbit):
    out.parent.mkdir(parents=True, exist_ok=True)
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-ss", f"{a / 30:.4f}", "-t", f"{(b - a + 1) / 30:.4f}", "-i",
                            str(ROOT / "audio/postfilter/sugar-push-master-2026-12-31-deslopped.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-b:v", f"{mbit}M", "-maxrate", f"{mbit * 1.6}M", "-bufsize", f"{mbit * 2}M", "-vf",
                            "scale=out_color_matrix=bt709", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-map_metadata", "-1", "-movflags",
                            "+faststart", str(out)], stdin=subprocess.PIPE)
    n, CAP = {}, [] if "--no-captions" in sys.argv else [c for c in captions() if c[0] <= b and c[1] >= a]
    for k, S in ((k, S) for k, S in X.A["slices"].items() if isinstance(S, dict)):
        s0, s1 = S["frames"]
        x, y = max(a, s0), min(b, s1)
        if x > y:
            continue
        ov = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", f"{max(x - s0 - .5, 0) / 30:.4f}", "-i", str(next(p for p in (INS / f"overlays_full/{k}_overlay.mov", INS / f"overlays/{k}_overlay.mov") if p.exists())), "-frames:v", str(y - x + 1), "-vf", f"scale={W}:{H}:flags=bicubic", "-f", "rawvideo", "-pix_fmt",
                               "bgra", "-"], stdout=subprocess.PIPE, bufsize=10**8)
        order = [(s, *X.shot_range(s)) for s in S["shots"]]
        over = {f: i for s, *_ in order for f, i in X.over_inserts(s).items()}
        for f in range(x, y + 1):
            s = next((i for i, (p, q) in LOOK_INS.items() if p <= f <= q and (FIN / i / f"{f:04d}.png").exists()), None) or over.get(f) or next(s for s, p, q in order if p <= f <= q)
            im, new = picture(s, f)
            im = tape(im, s, f, S)
            n.setdefault(s, [0, 0])[0 if new else 1] += 1
            o = np.frombuffer(ov.stdout.read(W * H * 4), np.uint8).reshape(H, W, 4).astype(np.float32)
            al = o[:, :, 3:] / 255
            im = im * (1 - al) + o[:, :, :3] * al
            for p, q, c, ca in CAP:
                if p <= f <= q:
                    z = ca * min((f - p + 1) / 4, (q - f + 1) / 4, 1)
                    im[H - 200:] = im[H - 200:] * (1 - z) + c * z
            enc.stdin.write(np.clip(im + .5, 0, 255).astype(np.uint8).tobytes())
        ov.stdout.close()
        ov.wait()
    enc.stdin.close()
    assert enc.wait() == 0
    print("LOOK_EDIT", out, round(out.stat().st_size / 2**20, 1), "MiB; frames in the look, as installed:", n)


if __name__ == "__main__":
    p, q = (int(v) for v in sys.argv[1].split("-"))
    main(p, q, ROOT / sys.argv[2], float(sys.argv[sys.argv.index("--mbit") + 1]) if "--mbit" in sys.argv else 8.0)
