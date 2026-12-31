"""ref71.py: a filmed-looking reference for the bridge's animation (human interventions 156): Codex draws well and animates hands badly, so it gets real movement to draw over.
still <name,..> [--seeds a,b] : FLUX.2 [dev] turns Codex's own frame into a photograph (reference picture); film <name,..> [--seeds a,b] : LTX-2.5 from that still (and later ones), its makers' two stages, 30 fps
Jobs in ref71.json. Prompts and seeds verbatim in log/prompts/m5_ref71.md. The pictures are only a guide for the drawing and never on screen."""
import json, sys
from pathlib import Path
ROOT = Path("/home/antiai-aiclub/Projects/sugar-push"); sys.path[:0] = [str(ROOT / "scripts/m5"), str(ROOT / "scripts")]
import cv2, numpy as np  # noqa: E402
import mergetest as MT  # noqa: E402
LK = MT.LK; _v = LK.validate; LK.validate = lambda g, label="": _v({k: {**n, "inputs": {a: b for a, b in n["inputs"].items() if "." not in a}} for k, n in g.items()}, label)   # as look3.py
G, o = LK.G, LK.G.o; GEN = ROOT / "assets/gen/m5/ref71"; IN = ROOT / "renders/m5/look71/in"; LK.OUT = ROOT / "renders/m5/look71"; LK.PROMPT_LOG = ROOT / "log/prompts/m5_ref71.md"
J = json.loads((ROOT / "scratch/m5_review/r71/ref71.json").read_text()); DRY = "--dry-run" in sys.argv
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
fill = lambda t: " ".join(t.replace("{woman}", J["woman"]).replace("{photo}", J["photo"]).split())


def still(n, seed):
    S = J["stills"][n]; refs = []
    for i, r in enumerate(S["refs"]):
        p = ROOT / r["file"].replace("{seed}", str(seed)); im = cv2.imread(str(p))[:, :, :3]
        for x0, y0, x1, y1 in r.get("blank", []): im[y0:y1, x0:x1] = r.get("fill", [34, 25, 29])
        if "crop" in r: x0, y0, x1, y1 = r["crop"]; im = im[y0:y1, x0:x1]
        q = IN / f"{n}_{i}_s{seed}.png"; cv2.imwrite(str(q), im); refs.append(LK.up(q, "m5ref_" + q.name, DRY))
    LK.take("m5ref", LK.flux_graph(fill(S["prompt"]), seed, 1280, 720, refs=refs, prefix="m5/ref71"), GEN / f"{n}_s{seed}.png", {"seed": seed, "prompt": fill(S["prompt"]), "still": n, "refs": [r["file"] for r in S["refs"]]}, DRY)


def i2v(prompt, neg, seed, n, pics):
    g = G(); m = o(g.add("UNETLoader", unet_name="ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors", weight_dtype="default"))
    te = o(g.add("CLIPLoader", clip_name="gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors", type="ltxv", device="default"))
    vae, avae = o(g.add("VAELoader", vae_name="ltx-2.5-video-vae-conv-bf16.safetensors")), o(g.add("VAELoader", vae_name="ltx-2.5-audio-vae-bf16.safetensors"))
    cond = g.add("LTXVConditioning", positive=o(g.add("CLIPTextEncode", text=prompt, clip=te)), negative=o(g.add("CLIPTextEncode", text=neg, clip=te)), frame_rate=30.0)
    P = [(i, w, o(g.add("LTXVPreprocess", image=o(g.add("LoadImage", image=f)), img_compression=18))) for i, w, f in pics]

    def stage(lat, aud, sig, sd):
        p, q = o(cond, 0), o(cond, 1)
        for i, w, im in P:
            a = g.add("LTXVAddGuide", positive=p, negative=q, vae=vae, latent=lat, image=im, frame_idx=i, strength=w); p, q, lat = o(a, 0), o(a, 1), o(a, 2)
        s = g.add("SamplerCustomAdvanced", noise=o(g.add("RandomNoise", noise_seed=sd)), guider=o(g.add("CFGGuider", model=m, positive=p, negative=q, cfg=1.0)), sampler=o(g.add("KSamplerSelect", sampler_name="euler_ancestral")),
                  sigmas=o(g.add("ManualSigmas", sigmas=sig)), latent_image=o(g.add("LTXVConcatAVLatent", video_latent=lat, audio_latent=aud)))
        z = g.add("LTXVSeparateAVLatent", av_latent=o(s)); return o(g.add("LTXVCropGuides", positive=p, negative=q, latent=o(z, 0)), 2), o(z, 1)
    v, a = stage(o(g.add("EmptyLTXVLatentVideo", width=960, height=544, length=n, batch_size=1)), o(g.add("LTXVEmptyLatentAudio", frames_number=n, frame_rate=30, batch_size=1, audio_vae=avae)), "1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0", seed)
    v = o(g.add("LTXVLatentUpsampler", samples=v, upscale_model=o(g.add("LatentUpscaleModelLoader", model_name="ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors")), vae=vae))
    v, _ = stage(v, a, "0.909375, 0.725, 0.421875, 0.0", seed + 1)
    dec = g.add("VAEDecodeTiled", samples=v, vae=vae, tile_size=512, overlap=64, temporal_size=128, temporal_overlap=32)
    g.add("SaveVideo", video=o(g.add("CreateVideo", images=o(dec), fps=30.0)), filename_prefix="m5/ref71", format="mp4", **{"format.codec": "h264", "format.codec.encoding": "re-encode", "format.codec.encoding.crf": 6.})
    return g.g


def film(n, seed):
    F = J["films"][n]; pics = []; assert (F["frames"] - 1) % 8 == 0
    for i, w, f in F["stills"]:
        im = cv2.imread(str(GEN / f"{f}.png")); im = cv2.copyMakeBorder(cv2.resize(im, (1920, 1080), interpolation=cv2.INTER_CUBIC), 4, 4, 0, 0, cv2.BORDER_REPLICATE); q = IN / f"film_{n}_{i}_{f}.png"; cv2.imwrite(str(q), im)
        pics.append((i, w, LK.up(q, "m5ref_" + q.name, DRY)))
    LK.take("m5ref", i2v(fill(F["prompt"]), J["negative"], seed, F["frames"], pics), GEN / f"{n}_film_s{seed}.mp4", {"seed": seed, "prompt": fill(F["prompt"]), "negative": J["negative"], "film": n, "frames": F["frames"], "stills": F["stills"]}, DRY)


GEN.mkdir(parents=True, exist_ok=True); IN.mkdir(parents=True, exist_ok=True)
if not LK.PROMPT_LOG.exists(): LK.PROMPT_LOG.write_text("# M5, the bridge's filmed reference: prompts and seeds\n\nVerbatim, in the order queued (scratch/m5_review/r71/ref71.py, copied to blender/shotfix/look/r71/).\n")
for n in sys.argv[2].split(",") if __name__ == "__main__" else ():
    for sd in arg("--seeds", "138,139").split(","): {"still": still, "film": film}[sys.argv[1]](n, int(sd))
