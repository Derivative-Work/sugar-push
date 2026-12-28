"""M5 look test 5 (human interventions 127): how to keep the look of the free version and the recorded dance. Short pieces of one cut, each arm one setting: Wan 2.2's low-noise model from the render at a sigma, or
its VACE model with the render itself (grey, or its edges) as the control over it. Usage: .venv/bin/python -I scripts/m5/look5.py run <shot> --rev <r> --span a-b --arms a1,a2 [--seed n] [--dry-run] | join ...
Arms in config/m5_looktest3.json "arms". Movement is measured by scratch/m5_review/r50/motion51.py."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import look3 as L3  # noqa: E402
import look4 as L4  # noqa: E402

cv2, np, LK, VT, C, OUT, GEN, H, W = L3.cv2, L3.np, L3.LK, L3.VT, L3.C, L3.OUT, L3.GEN, L3.H, L3.W
arg = L4.arg
DRY = "--dry-run" in sys.argv


def control(im, kind):
    y = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    if kind == "gray":
        return cv2.cvtColor(np.clip((y / 255.) ** .75 * 255, 0, 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)
    y = cv2.bilateralFilter(cv2.createCLAHE(3, (8, 8)).apply(y), 7, 40, 5)
    return cv2.cvtColor(cv2.Canny(y, 60, 150), cv2.COLOR_GRAY2BGR)


def ltx(K, seed, vid, still, ctl, prompt, neg, n):
    """LTX-2.3 distilled, 1280 x 704: the render as the 3DREAL-light LoRA's reference, or its edges through the union-control LoRA; from noise or from the encoded render (start: how many of the schedule's first steps
    are left out); a still in the look we want held at the first frame"""
    G, o, M = L3.G, L3.o, LK.CFG["models"]["ltx"]
    g = G()
    lora = {"edge": M["ic_lora"], "render": "ltx-2.3-3DREAL-light.safetensors", "layout": "ltx-2.5-22b-ic-lora-layout-to-render-1.0.safetensors"}[K["ref"]]
    if K.get("base") == "25":                                    # LTX-2.5 (human interventions 128, 129): its own encoder and decoders, as in the node pack's workflows; the 2.3 LoRAs run on it
        ck = g.add("UNETLoader", unet_name="ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors", weight_dtype="default")
        te = g.add("CLIPLoader", clip_name="gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors", type="ltxv", device="default")
        vae, avae = o(g.add("VAELoader", vae_name=K.get("vae", "ltx-2.5-video-vae-conv-bf16.safetensors"))), o(g.add("VAELoader", vae_name="ltx-2.5-audio-vae-bf16.safetensors"))
    else:
        ck = g.add("CheckpointLoaderSimple", ckpt_name=M["ckpt"])
        te = g.add("LTXAVTextEncoderLoader", text_encoder=M["text_encoder"], ckpt_name=M["ckpt"], device="default")
        vae, avae = o(ck, 2), o(g.add("LTXVAudioVAELoader", ckpt_name=M["ckpt"]))
    ic = g.add("LTXICLoRALoaderModelOnly", model=o(ck), lora_name=lora, strength_model=K.get("lora", 1.0))
    cond = g.add("LTXVConditioning", positive=o(g.add("CLIPTextEncode", text=("3DREAL. Make it photorealistic. " if K["ref"] == "render" else "") + prompt, clip=o(te))), negative=o(g.add("CLIPTextEncode", text=neg, clip=o(te))), frame_rate=30.0)
    im = lambda f: o(g.add("GetVideoComponents", video=o(g.add("LoadVideo", file=f))))
    rv = im(vid)
    lat = o(g.add("VAEEncode", pixels=rv, vae=vae)) if K["start"] else o(g.add("EmptyLTXVLatentVideo", width=1280, height=704, length=n, batch_size=1))
    ag = g.add("LTXAddVideoICLoRAGuide", positive=o(cond, 0), negative=o(cond, 1), vae=vae, latent=lat, image=im(ctl) if K["ref"] == "edge" else rv, frame_idx=0, strength=K.get("guide", 1.0), latent_downscale_factor=o(ic, 1), crop="disabled",
               use_tiled_encode=False, tile_size=256, tile_overlap=64)
    if K.get("still"):
        ag = g.add("LTXVAddGuide", positive=o(ag, 0), negative=o(ag, 1), vae=vae, latent=o(ag, 2), image=o(g.add("LoadImage", image=still)), frame_idx=0, strength=K["still"])
    p, q = o(ag, 0), o(ag, 1)
    al = g.add("LTXVEmptyLatentAudio", frames_number=n, frame_rate=30, batch_size=1, audio_vae=avae)
    av = g.add("LTXVConcatAVLatent", video_latent=o(ag, 2), audio_latent=o(al))
    s = g.add("SamplerCustomAdvanced", noise=o(g.add("RandomNoise", noise_seed=seed)), guider=o(g.add("CFGGuider", model=o(ic), positive=p, negative=q, cfg=1.0)), sampler=o(g.add("KSamplerSelect", sampler_name="euler_ancestral" if K.get("base") == "25" else "euler_ancestral_cfg_pp")),
              sigmas=o(g.add("ManualSigmas", sigmas=", ".join(str(x) for x in VT.SIG[K["start"]:]))), latent_image=o(av))
    cr = g.add("LTXVCropGuides", positive=p, negative=q, latent=o(g.add("LTXVSeparateAVLatent", av_latent=o(s)), 0))
    dec = g.add("VAEDecodeTiled", samples=o(cr, 2), vae=vae, tile_size=768, overlap=64, temporal_size=4096, temporal_overlap=64)
    g.add("SaveVideo", video=o(g.add("CreateVideo", images=o(dec), fps=30.0)), filename_prefix="m5/look5_ltx", format="mp4", **{"format.codec": "h264", "format.codec.encoding": "re-encode", "format.codec.encoding.crf": 4.})
    return g.g


def run_ltx(s, a, b, arm, seed):
    K, F = C["arms"][arm], list(range(a, b + 1))
    assert (len(F) - 1) % 8 == 0
    p = {k: OUT / f"in/{s}_{a}-{b}_{L3.REV}{arm}_{k}" for k in ("ref.mp4", "ctl.mp4", "still.png")}
    if not DRY and not tk(s, a, b, arm, seed).exists():
        L3.video(p["ref.mp4"], [L3.frame(s, f)[8:712] for f in F], 704)
        L3.video(p["ctl.mp4"], [control(L3.frame(s, f), "edge")[8:712] for f in F], 704)
        cv2.imwrite(str(p["still.png"]), L3.rd(OUT / "out" / K["look"] / f"{a:04d}.png")[8:712, :, :3])
    up = {k: LK.up(v, "m5l5_" + v.name, DRY) for k, v in p.items()}
    neg = C["negative"] + C["shots"][s].get("negative_add", "")
    LK.take("m5l5l", ltx(K, seed, up["ref.mp4"], up["still.png"], up["ctl.mp4"], L3.words(s), neg, len(F)), tk(s, a, b, arm, seed), {"seed": seed, "prompt": L3.words(s), "negative": neg, "shot": s, "song_frames": [a, b], "arm": arm, **K}, DRY)


def tk(s, a, b, arm, seed):
    return GEN / f"{s}_{a}-{b}_{L3.REV}{arm}_s{seed}.mp4"


def run(s, a, b, arm, seed):
    if C["arms"][arm]["model"] == "ltx":
        return run_ltx(s, a, b, arm, seed)
    K, ps, F = C["arms"][arm], L3.passes(s), list(range(a, b + 1))
    assert (len(F) - 1) % 4 == 0
    lo, w3 = VT.t_of(K["hold"]) / VT.t_of(K["sigma"]), lambda q: np.repeat((np.clip(q, 0, 1) * 255 + .5).astype(np.uint8)[:, :, None], 3, 2)
    base = VT.t_of(K.get("base", K["sigma"])) / VT.t_of(K["sigma"])
    p = {k: OUT / f"in/{s}_{a}-{b}_{L3.REV}{arm}_{k}.mp4" for k in ("init", "nmask", "ctl", "cmask")}
    if not DRY and not tk(s, a, b, arm, seed).exists():
        L3.video(p["init"], [L3.frame(s, f) for f in F])
        hm = []
        for f in F:
            _, who = L3.ids(s, f)
            m = np.full((H, W), base, np.float32)
            if "main" in K:                                                                     # the main couple at a sigma of their own
                q = np.isin(who, [i for i, x in ps["people"].items() if any(n in x["rig"] for n in C["shots"][s]["held_people"])]).astype(np.uint8)
                q = cv2.GaussianBlur(cv2.dilate(q, np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), 3)
                m = m * (1 - q) + q * VT.t_of(K["main"]) / VT.t_of(K["sigma"])
            h = L3.hands(s, f, ps).astype(np.uint8)
            h = cv2.GaussianBlur(cv2.dilate(h, np.ones((25, 25), np.uint8)).astype(np.float32), (0, 0), 5)
            hm.append(np.minimum(m, 1 - h * (1 - lo)))
        L3.video(p["nmask"], [w3(np.min(hm[max(0, j - 2):j + 3], 0)) for j in range(len(F))])
        if K["model"] == "vace":
            L3.video(p["ctl"], [control(L3.frame(s, f), K["control"]) for f in F])
            L3.video(p["cmask"], [w3(np.ones((H, W)))] * len(F))
    neg = C["negative"] + C["shots"][s].get("negative_add", "")
    up = {k: LK.up(v, "m5l5_" + v.name, DRY) for k, v in p.items() if K["model"] == "vace" or k in ("init", "nmask")}
    if K["model"] == "vace":
        L4.V.update(K)
        g = L4.graph(seed, up["ctl"], up["cmask"], up["init"], up["nmask"], L3.words(s), neg, len(F))
    else:
        L3.A.update(K)
        g = L3.wan(seed, up["init"], up["nmask"], L3.words(s), C["shots"][s].get("negative_add", ""))
    LK.take("m5l5", g, tk(s, a, b, arm, seed), {"seed": seed, "prompt": L3.words(s), "negative": neg, "shot": s, "song_frames": [a, b], "arm": arm, **K}, DRY)


def join(s, a, b, arm, seed):
    d = OUT / "out" / f"{s}t_{L3.REV}{arm}_s{seed}"
    d.mkdir(parents=True, exist_ok=False)
    for f, im in zip(range(a, b + 1), L3.bgr(tk(s, a, b, arm, seed))):
        cv2.imwrite(str(d / f"{f:04d}.png"), L4.X3.full(im) if im.shape[0] == 704 else im, [cv2.IMWRITE_PNG_COMPRESSION, 1])
    print("JOIN", d.name, len(list(d.glob("*.png"))), flush=True)


if __name__ == "__main__":
    x, y = (int(v) for v in arg("--span").split("-"))
    for r in arg("--arms").split(","):
        {"run": run, "join": join}[sys.argv[1]](sys.argv[2], x, y, r, int(arg("--seed", LK.SEEDS["m5_looktest3"][0])))
