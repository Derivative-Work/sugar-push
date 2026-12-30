"""M5 look test 5 (human interventions 127): how to keep the look of the free version and the recorded dance. Short pieces of one cut, each arm one setting: Wan 2.2's low-noise model from the render at a sigma, or
its VACE model with the render itself (grey, or its edges) as the control over it. Usage: .venv/bin/python -I scripts/m5/look5.py run <shot> --rev <r> --span a-b --arms a1,a2 [--seed n] [--dry-run] | join ...
Arms in config/m5_looktest3.json "arms". Movement is measured by scratch/m5_review/r50/motion51.py."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import look3 as L3  # noqa: E402
import look4 as L4  # noqa: E402
import evenout as EV  # noqa: E402
import level as LV  # noqa: E402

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


def l2r(K, seed, layout, stills, prompt, neg, n, half=None):
    """LTX-2.5 with Layout to Render, its makers' two stages (960 x 544 in 8 steps, then 1920 x 1088 in 3): the layout clip gives the movement, the stills (each at its own frame, -1 = the first) the look.
    size, sig, sig2: another size and other noise steps (S8.3, human interventions 152: an old model's failure made by working as small as the old ones did)
    half: a finished half-size clip of the same frames; only the second stage is run, over it (a long take in one go at half size, then in pieces at 1080p)"""
    G, o = L3.G, L3.o
    g = G()
    ic = g.add("LTXICLoRALoaderModelOnly", model=o(g.add("UNETLoader", unet_name="ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors", weight_dtype="default")), lora_name="ltx-2.5-22b-ic-lora-layout-to-render-1.0.safetensors",
               strength_model=K.get("lora", 1.0))
    te = o(g.add("CLIPLoader", clip_name="gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors", type="ltxv", device="default"))
    vae = o(g.add("VAELoader", vae_name=K.get("vae", "ltx-2.5-video-vae-conv-bf16.safetensors")))
    cond = g.add("LTXVConditioning", positive=o(g.add("CLIPTextEncode", text=prompt, clip=te)), negative=o(g.add("CLIPTextEncode", text=neg, clip=te)), frame_rate=30.0)
    lay = o(g.add("GetVideoComponents", video=o(g.add("LoadVideo", file=layout))))
    pics = [(i, o(g.add("LoadImage", image=f))) for i, f in stills]

    def guides(lat):
        q = g.add("LTXAddVideoICLoRAGuide", positive=o(cond, 0), negative=o(cond, 1), vae=vae, latent=lat, image=lay, frame_idx=0, strength=K.get("guide", 1.0), latent_downscale_factor=o(ic, 1), crop="disabled", use_tiled_encode=False, tile_size=256, tile_overlap=64)
        for i, im in pics:
            q = g.add("LTXAddVideoICLoRAGuide", positive=o(q, 0), negative=o(q, 1), vae=vae, latent=o(q, 2), image=im, frame_idx=i, strength=K.get("still", 1.0), latent_downscale_factor=o(ic, 1), crop="center", use_tiled_encode=False, tile_size=256, tile_overlap=64)
        return q

    def sample(q, sig):
        s = g.add("SamplerCustomAdvanced", noise=o(g.add("RandomNoise", noise_seed=seed)), guider=o(g.add("CFGGuider", model=o(ic), positive=o(q, 0), negative=o(q, 1), cfg=1.0)), sampler=o(g.add("KSamplerSelect", sampler_name="euler_ancestral")),
                  sigmas=o(g.add("ManualSigmas", sigmas=sig)), latent_image=o(q, 2))
        return o(g.add("LTXVCropGuides", positive=o(q, 0), negative=o(q, 1), latent=o(s)), 2)
    one = o(g.add("VAEEncode", pixels=o(g.add("GetVideoComponents", video=o(g.add("LoadVideo", file=half)))), vae=vae)) if half else sample(guides(o(g.add("EmptyLTXVLatentVideo", width=K.get("size", [960, 544])[0], height=K.get("size", [960, 544])[1], length=n, batch_size=1))), ", ".join(str(x) for x in K.get("sig", VT.SIG)))
    if K.get("stages", 2) == 1:
        dec = g.add("VAEDecodeTiled", samples=one, vae=vae, tile_size=512, overlap=64, temporal_size=128, temporal_overlap=32)
        g.add("SaveVideo", video=o(g.add("CreateVideo", images=o(dec), fps=30.0)), filename_prefix="m5/look5_l2r", format="mp4", **{"format.codec": "h264", "format.codec.encoding": "re-encode", "format.codec.encoding.crf": 6.})
        return g.g
    two = o(g.add("LTXVLatentUpsampler", samples=one, upscale_model=o(g.add("LatentUpscaleModelLoader", model_name="ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors")), vae=vae))
    end = sample(guides(two), K.get("sig2", "0.909375, 0.725, 0.421875, 0.0"))
    dec = g.add("VAEDecodeTiled", samples=end, vae=vae, tile_size=512, overlap=64, temporal_size=128, temporal_overlap=32)
    g.add("SaveVideo", video=o(g.add("CreateVideo", images=o(dec), fps=30.0)), filename_prefix="m5/look5_l2r", format="mp4", **{"format.codec": "h264", "format.codec.encoding": "re-encode", "format.codec.encoding.crf": 6.})
    return g.g


def big(im):
    """1280 x 720 (any 16:9) on the 1920 x 1088 the add-on wants: the rows it adds repeat the edge ones"""
    return cv2.copyMakeBorder(cv2.resize(im[:, :, :3], (1920, 1080), interpolation=cv2.INTER_CUBIC), 4, 4, 0, 0, cv2.BORDER_REPLICATE)


def layout_frame(s, f, kind, src=None):
    if kind == "clay":
        return L3.rd(L3.ROOT / C["shots"][s]["clay_from"] / f"{f:04d}.png")
    y = cv2.cvtColor(L3.rd(L3.ROOT / src / s / f"{f:04d}.png")[:, :, :3] if src else L3.frame(s, f), cv2.COLOR_BGR2GRAY)     # (src: the layout under the hall's own light, human interventions 137)
    return cv2.cvtColor(np.clip((y / 255.) ** .75 * 255, 0, 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)


def run_l2r(s, a, b, arm, seed):
    K, F = C["arms"][arm], list(range(a, b + 1))
    assert (len(F) - 1) % 8 == 0
    v = OUT / f"in/{s}_{a}-{b}_{L3.REV}{arm}_layout.mp4"
    hv, first = None, C["shots"][s]["frames"][0]
    if "half" in K:
        z = C["shots"][s]["frames"]
        hv, whole = OUT / f"in/{s}_{a}-{b}_{L3.REV}{arm}_half.mp4", tk(s, z[0], z[1], K["half"], seed)
    st = [(-1 if f == "first" else int(f) - a, OUT / f"in/{s}_{a}-{b}_{L3.REV}{arm}_still{f}.png", a if f == "first" else int(f)) for f in C["shots"][s].get("stills", K["stills"]) if f == "first" or a < int(f) <= b]
    if not DRY and not tk(s, a, b, arm, seed).exists():
        pr = L3.subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1088", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "6", "-preset", "fast", "-pix_fmt", "yuv420p", str(v)], stdin=L3.subprocess.PIPE)
        for f in F:
            pr.stdin.write(big(layout_frame(s, f, K["layout"], K.get("layout_from"))).tobytes())
        pr.stdin.close()
        assert pr.wait() == 0
        if hv:                                                                              # these frames of the half-size take, 960 x 544
            L3.subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(whole), "-vf", f"trim=start_frame={a - first}:end_frame={b - first + 1},setpts=PTS-STARTPTS", "-an", "-c:v", "libx264", "-crf", "4", "-pix_fmt", "yuv420p", str(hv)], check=True)
        for _, q, f in st:
            if hv and a > first and f == a:                                                 # a later piece starts from the last finished frame of the piece before it
                e = next(x for x in GEN.glob(f"{s}_*-{a}_{L3.REV}{arm}_s{seed}.mp4"))
                im = L3.bgr(e)[-1]
                if K.get("even"):                                                               # and its contrast from the first piece's frames
                    Z = C["shots"][s]
                    one = L3.bgr(next(x for x in GEN.glob(f"{s}_{first}-*_{L3.REV}{arm}_s{seed}.mp4") if x.stem.split("_")[1] != f"{first}-{Z['frames'][1]}"))
                    lv = LV.level(im[4:1084], L3.bgr(hv)[0][2:542])
                    im = cv2.copyMakeBorder(EV.one(lv, [one[j][4:1084] for j in range(8, len(one), 16)], EV.still(L3.ROOT / Z["frames_from"], list(range(first, Z["frames"][1] + 1)))), 4, 4, 0, 0, cv2.BORDER_REPLICATE)
                    cv2.imwrite(str(q), im)
                    continue
                cv2.imwrite(str(q), big(LV.level(im[4:1084], L3.bgr(hv)[0][2:542])) if K.get("level") else im)       # its light and colour from the half-size take, so that nothing adds up from piece to piece
                continue
            cv2.imwrite(str(q), big(L3.rd((L3.ROOT / K["look_from"] if "look_from" in K else OUT / "out" / K["look"].format(s=s)) / f"{f:04d}.png")))
    prompt = C["shots"][s].get("l2r_prompt") or L3.words(s)
    neg = C["negative"] + C["shots"][s].get("negative_add", "")
    LK.take("m5l5r", l2r(K, seed, LK.up(v, "m5l5_" + v.name, DRY), [(i, LK.up(q, "m5l5_" + q.name, DRY)) for i, q, _ in st], prompt, neg, len(F), LK.up(hv, "m5l5_" + hv.name, DRY) if hv else None), tk(s, a, b, arm, seed), {"seed": seed, "prompt": prompt, "negative": neg, "shot": s, "song_frames": [a, b], "arm": arm, **K}, DRY)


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
    if C["arms"][arm]["model"] == "l2r":
        return run_l2r(s, a, b, arm, seed)
    if C["arms"][arm]["model"] == "ltx":
        return run_ltx(s, a, b, arm, seed)
    K, F = C["arms"][arm], list(range(a, b + 1))
    ps = L3.passes(s) if (L3.src(s) / "passes.json").exists() else None                        # (a stretch without passes: nothing is held)
    assert (len(F) - 1) % 4 == 0
    lo, w3 = VT.t_of(K["hold"]) / VT.t_of(K["sigma"]), lambda q: np.repeat((np.clip(q, 0, 1) * 255 + .5).astype(np.uint8)[:, :, None], 3, 2)
    base = VT.t_of(K.get("base", K["sigma"])) / VT.t_of(K["sigma"])
    p = {k: OUT / f"in/{s}_{a}-{b}_{L3.REV}{arm}_{k}.mp4" for k in ("init", "nmask", "ctl", "cmask")}
    if not DRY and not tk(s, a, b, arm, seed).exists():
        L3.video(p["init"], [L3.frame(s, f) for f in F])
        hm = []
        for f in F if ps else []:
            _, who = L3.ids(s, f)
            m = np.full((H, W), base, np.float32)
            if "main" in K:                                                                     # the main couple at a sigma of their own
                q = np.isin(who, [i for i, x in ps["people"].items() if any(n in x["rig"] for n in C["shots"][s]["held_people"])]).astype(np.uint8)
                q = cv2.GaussianBlur(cv2.dilate(q, np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), 3)
                m = m * (1 - q) + q * VT.t_of(K["main"]) / VT.t_of(K["sigma"])
            h = L3.hands(s, f, ps).astype(np.uint8)
            h = cv2.GaussianBlur(cv2.dilate(h, np.ones((25, 25), np.uint8)).astype(np.float32), (0, 0), 5)
            hm.append(np.minimum(m, 1 - h * (1 - lo)))
        if not ps and "hold_points" in C["shots"][s]:                                              # the hands, from the recorded dance (no passes needed): [[x, y, radius], ..] a frame
            pt = L3.json.loads((L3.ROOT / C["shots"][s]["hold_points"]).read_text())["hands"]
            for f in F:
                h = np.zeros((H, W), np.float32)
                for x, y, q in pt[str(f)]:
                    cv2.circle(h, (int(x), int(y)), int(q), 1., -1)
                hm.append(np.minimum(base, 1 - cv2.GaussianBlur(h, (0, 0), 7) * (1 - lo)))
        hm = hm or [np.full((H, W), base, np.float32)] * len(F)
        L3.video(p["nmask"], [w3(np.min(hm[max(0, j - 2):j + 3], 0)) for j in range(len(F))])
        if K["model"] == "vace":
            L3.video(p["ctl"], [control(L3.frame(s, f), K["control"]) for f in F])
            L3.video(p["cmask"], [w3(np.ones((H, W)))] * len(F))
    neg = C["negative"] + C["shots"][s].get("negative_add", "")
    up = {k: LK.up(v, "m5l5_" + v.name, DRY) for k, v in p.items() if K["model"] == "vace" or k in ("init", "nmask")}
    if K["model"] == "vace":
        L4.V.update(K)
        g = L4.graph(seed, up["ctl"], up["cmask"], up["init"], up["nmask"], L3.words(s, a), neg, len(F))
    else:
        L3.A.update(K)
        g = L3.wan(seed, up["init"], up["nmask"], L3.words(s, a), C["shots"][s].get("negative_add", ""))
    LK.take("m5l5", g, tk(s, a, b, arm, seed), {"seed": seed, "prompt": L3.words(s, a), "negative": neg, "shot": s, "song_frames": [a, b], "arm": arm, **K}, DRY)


def join(s, a, b, arm, seed):
    d = OUT / "out" / f"{s}t_{L3.REV}{arm}_s{seed}"
    d.mkdir(parents=True, exist_ok="half" in C["arms"][arm] or "--more" in sys.argv)                                 # (pieces of one take meet on a shared frame)
    for f, im in zip(range(a, b + 1), L3.bgr(tk(s, a, b, arm, seed))):
        if im.shape[0] == 544:
            im = cv2.resize(im[2:542], (1280, 720), interpolation=cv2.INTER_CUBIC)
        if im.shape[0] == 1088:
            (d.parent / (d.name + "_hd")).mkdir(exist_ok=True)
            cv2.imwrite(str(d.parent / (d.name + "_hd") / f"{f:04d}.png"), im[4:1084], [cv2.IMWRITE_PNG_COMPRESSION, 1])
            im = cv2.resize(im[4:1084], (1280, 720), interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(d / f"{f:04d}.png"), L4.X3.full(im) if im.shape[0] == 704 else im, [cv2.IMWRITE_PNG_COMPRESSION, 1])
    print("JOIN", d.name, len(list(d.glob("*.png"))), flush=True)


if __name__ == "__main__":
    x, y = (int(v) for v in arg("--span").split("-"))
    for r in arg("--arms").split(","):
        {"run": run, "join": join}[sys.argv[1]](sys.argv[2], x, y, r, int(arg("--seed", LK.SEEDS["m5_looktest3"][0])))
