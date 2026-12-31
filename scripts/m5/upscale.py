"""M5: SeedVR2 (ByteDance; its 7B "sharp" model, in ComfyUI) on finished frames of the look, without the text, which is rendered again at the new size instead (human interventions 164).
The graph and its tile sizes are the ones Twelve Months and Ignore All settled on (same author, MIT); the model takes one step and no prompt.
  .venv/bin/python -I scripts/m5/upscale.py run <name>:<folder of frames>:<first>-<last>[:<factor>[:<model>]] ...   (inside look3_run.sh, LOOK3=this file)
-> renders/m5/upscale/<name>/<frame>.png and renders/m5/upscale/times.jsonl"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/antiai-aiclub/Projects/sugar-push")
sys.path[:0] = [str(ROOT / "scripts/m5"), str(ROOT / "scripts")]
import cv2  # noqa: E402
import mergetest as MT  # noqa: E402

LK, OUT = MT.LK, ROOT / "renders/m5/upscale"
MODELS = {"7b": "seedvr2_7b_sharp_int8_convrot.safetensors", "3b": "seedvr2_3b_int8_convrot.safetensors"}
TILE = {"tile_size": 1536, "overlap": 128, "temporal_size": 64, "temporal_overlap": 8}
SEED = json.loads((ROOT / "config/seeds.json").read_text())["main"]


def graph(video, factor, model, prefix):
    n = lambda c, **i: {"class_type": c, "inputs": i}
    return {
        "1": n("LoadVideo", file=video), "2": n("GetVideoComponents", video=["1", 0]),
        "3": n("ResizeImageMaskNode", input=["2", 0], resize_type="scale by multiplier", scale_method="lanczos", **{"resize_type.multiplier": factor}),
        "4": n("SeedVR2Preprocess", resized_images=["3", 0]), "5": n("VAELoader", vae_name="seedvr2_ema_vae_fp16.safetensors"),
        "6": n("UNETLoader", unet_name=MODELS[model], weight_dtype="default"), "7": n("VAEEncodeTiled", pixels=["4", 0], vae=["5", 0], **TILE),
        "8": n("SeedVR2TemporalChunk", latent=["7", 0], temporal_overlap=2, chunking_mode="auto"), "9": n("SeedVR2Conditioning", model=["6", 0], vae_conditioning=["8", 0]),
        "10": n("KSampler", model=["6", 0], positive=["9", 0], negative=["9", 1], latent_image=["8", 0], seed=SEED, steps=1, cfg=1.0, sampler_name="euler", scheduler="simple", denoise=1.0),
        "11": n("SeedVR2TemporalMerge", latents=["10", 0], temporal_overlap=["8", 1]), "12": n("VAEDecodeTiled", samples=["11", 0], vae=["5", 0], **TILE),
        "13": n("SeedVR2PostProcessing", images=["12", 0], original_resized_images=["3", 0], color_correction_method="lab"), "14": n("SaveImage", images=["13", 0], filename_prefix=prefix)}


def run(job):
    name, folder, span, *r = job.split(":")
    a, b = (int(v) for v in span.split("-"))
    factor, model = float(r[0]) if r else 2.0, r[1] if len(r) > 1 else "7b"
    D = OUT / name
    if all((D / f"{f:04d}.png").exists() for f in range(a, b + 1)):
        return print("there already:", name)
    D.mkdir(parents=True, exist_ok=True)
    src = [cv2.imread(str(ROOT / folder / f"{f:04d}.png"))[:, :, :3] for f in range(a, b + 1)]
    h, w = src[0].shape[:2]
    q = OUT / f"in_{name}.mkv"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "30", "-i", "-", "-c:v", "ffv1", "-pix_fmt", "bgr0", str(q)], stdin=subprocess.PIPE)
    [p.stdin.write(im.tobytes()) for im in src]
    p.stdin.close()
    assert p.wait() == 0
    outs, s = LK.run(graph(LK.upload(q, "m5up_" + q.name), factor, model, f"m5/upscale/{name}"), timeout=3600)
    imgs = outs["14"]["images"]
    assert len(imgs) == b - a + 1, (len(imgs), b - a + 1)
    for f, im in zip(range(a, b + 1), imgs):
        (Path.home() / "ComfyUI/output" / im["subfolder"] / im["filename"]).rename(D / f"{f:04d}.png")
    row = {"name": name, "frames": b - a + 1, "from": [w, h], "to": list(cv2.imread(str(D / f"{a:04d}.png")).shape[1::-1]), "model": model, "s": round(s, 1), "s_per_frame": round(s / (b - a + 1), 2)}
    with (OUT / "times.jsonl").open("a") as fh:
        fh.write(json.dumps(row) + "\n")
    print(json.dumps(row), flush=True)


OUT.mkdir(parents=True, exist_ok=True)
for j in sys.argv[2:]:
    run(j)
