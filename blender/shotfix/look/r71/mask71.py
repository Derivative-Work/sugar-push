"""mask71.py run <film> "<thing>=<how many>" ... : SAM 3.1 finds a thing by name in every frame of a film and follows it; one mask video per object in assets/gen/m5/ref71/masks/. Through look3_run.sh"""
import sys
from pathlib import Path
ROOT = Path("/home/antiai-aiclub/Projects/sugar-push"); sys.argv, A = [sys.argv[0]] + ["still", ""], sys.argv[1:]
sys.path.insert(0, str(ROOT / "scratch/m5_review/r71")); import ref71 as R  # noqa: E402
LK, G, o, GEN = R.LK, R.G, R.o, R.GEN; (GEN / "masks").mkdir(exist_ok=True); DRY = "--dry-run" in A
films = A[1].split(","); things = [a for a in A[2:] if "=" in a]
for film in films:
    v = LK.up(GEN / f"{film}.mp4", f"m5ref_{film}.mp4", DRY)
    for th in things:
        name, n = th.split("="); name = name.replace("_", " ")
        for i in range(int(n)):
            g = G(); ck = g.add("CheckpointLoaderSimple", ckpt_name="sam3.1_multiplex_fp16.safetensors"); im = o(g.add("GetVideoComponents", video=o(g.add("LoadVideo", file=v))))
            tr = g.add("SAM3_VideoTrack", images=im, model=o(ck), conditioning=o(g.add("CLIPTextEncode", text=name, clip=o(ck, 1))), detection_threshold=.4, max_objects=int(n), detect_interval=1)
            m = o(g.add("MaskToImage", mask=o(g.add("SAM3_TrackToMask", track_data=o(tr), object_indices=str(i)))))
            g.add("SaveVideo", video=o(g.add("CreateVideo", images=m, fps=30.0)), filename_prefix="m5/ref71m", format="mp4", **{"format.codec": "h264", "format.codec.encoding": "re-encode", "format.codec.encoding.crf": 4.})
            LK.take("m5ref", g.g, GEN / "masks" / f"{film}_{name.replace(' ', '-')}{i}.mp4", {"film": film, "sam3": name, "object": i, "seed": None, "prompt": name}, DRY)
