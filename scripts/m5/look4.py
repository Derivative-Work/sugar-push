"""M5 look test 4 (human interventions 124, option 4): Wan 2.2's VACE model steered by our depth, from one realistic still of the cut's first frame.
- still: FLUX.2 [dev] over the first frame of a Wan take that already has the cast right (look3.py), at a low denoise, so it adds the photograph and not other people; the hands held.
- run: every window starts from given frames (the still, or the last frames of the window before) and goes on under the depth; under it all the render itself from a high sigma, the hands let in from 0.56.
Usage: .venv/bin/python -I scripts/m5/look4.py still <shot> --rev <r> --from <take's frames folder> [--seed n] | run <shot> --rev <r> [--seed n] | join <shot> --rev <r> [--seed n]   [--dry-run]
Config config/m5_looktest3.json ("vace", and look3.py's shots with the tries of --rev); prompts log/prompts/m5_looktest3.md."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import look3 as L3  # noqa: E402
import look3_ltx as X3  # noqa: E402

cv2, np, LK, VT, C, OUT, GEN, H, W, G, o = L3.cv2, L3.np, L3.LK, L3.VT, L3.C, L3.OUT, L3.GEN, L3.H, L3.W, L3.G, L3.o
V = C["vace"]
DRY = "--dry-run" in sys.argv
R = L3.REV
LO = VT.t_of(V["hold"]) / VT.t_of(V["sigma"])


def arg(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


def still(s, seed):
    return GEN / f"{s}_still{R}_s{seed}.png"


def job_still(s, seed):
    a = C["shots"][s]["frames"][0]
    src = L3.rd(Path(arg("--from")) / f"{a:04d}.png")[:, :, :3]
    d = OUT / "keys"
    im, m = d / f"{s}_{a}_take{R}.png", d / f"{s}_{a}_takehold{R}.png"
    cv2.imwrite(str(im), X3.crop(src))
    h = L3.hands(s, a, L3.passes(s)).astype(np.uint8)
    h = cv2.GaussianBlur(cv2.dilate(h, np.ones((21, 21), np.uint8)).astype(np.float32), (0, 0), 5)
    cv2.imwrite(str(m), np.repeat((X3.crop(1 - h * (1 - V["still_hands"])) * 255 + .5).astype(np.uint8)[:, :, None], 3, 2))
    refs = [LK.up(r, "m5l3_" + r.name, DRY) for r in X3.REFS]
    LK.take("m5l4k", LK.flux_graph(X3.kprompt(s), seed, W, 704, refs=refs, init=LK.up(im, "m5l4_" + im.name, DRY), denoise=V["still_denoise"], prefix="m5/look4_still", mask=LK.up(m, "m5l4_" + m.name, DRY)),
            still(s, seed), {"seed": seed, "prompt": X3.kprompt(s), "shot": s, "frame": a, "over": str(arg("--from")), "denoise": V["still_denoise"], "hands": V["still_hands"], "refs": [r.name for r in X3.REFS]}, DRY)


def windows(s):
    """[(first song frame, frames, how many of them are given)], each 4k+1 long"""
    a, b = C["shots"][s]["frames"]
    n, g, w = V["window"], V["given"], []
    x = a
    while True:
        m = min(n, -(-(b - x) // 4) * 4 + 1)
        w.append((x, m, 1 if x == a else g))
        if x + m - 1 >= b:
            return w
        x = x + m - g


def take(s, i, seed):
    return GEN / f"{s}_vace{R}_w{i}_s{seed}.mp4"


def graph(seed, ctl, cmask, init, nmask, prompt, neg, n):
    g = G()
    m = o(g.add("ModelSamplingSD3", model=o(g.add("UNETLoader", unet_name="wan2.2_fun_vace_low_noise_14B_fp8_scaled.safetensors", weight_dtype="default")), shift=V["shift"]))
    te = o(g.add("CLIPLoader", clip_name="umt5_xxl_fp16.safetensors", type="wan", device="default"))
    vae = o(g.add("VAELoader", vae_name="wan_2.1_vae.safetensors"))
    im = lambda f: o(g.add("GetVideoComponents", video=o(g.add("LoadVideo", file=f))))
    mk = lambda f: o(g.add("ImageToMask", image=im(f), channel="red"))
    w = g.add("WanVaceToVideo", positive=o(g.add("CLIPTextEncode", text=prompt, clip=te)), negative=o(g.add("CLIPTextEncode", text=neg, clip=te)), vae=vae, width=W, height=H, length=n, batch_size=1,
              strength=V["strength"], control_video=im(ctl), control_masks=mk(cmask))
    lat = o(g.add("SetLatentNoiseMask", samples=o(g.add("VAEEncode", pixels=im(init), vae=vae)), mask=mk(nmask)))
    k = g.add("KSampler", model=o(g.add("DifferentialDiffusion", model=m)), seed=seed, steps=V["steps"], cfg=V["cfg"], sampler_name=V["sampler"], scheduler=V["scheduler"], positive=o(w, 0), negative=o(w, 1),
              latent_image=lat, denoise=round(VT.t_of(V["sigma"]), 3))
    dec = g.add("VAEDecodeTiled", samples=o(k), vae=vae, tile_size=768, overlap=64, temporal_size=4096, temporal_overlap=64)
    g.add("SaveVideo", video=o(g.add("CreateVideo", images=o(dec), fps=30.0)), filename_prefix="m5/look4", format="mp4", **{"format.codec": "h264", "format.codec.encoding": "re-encode", "format.codec.encoding.crf": 4.})
    return g.g


def run(s, seed):
    b = C["shots"][s]["frames"][1]
    ps, w3 = L3.passes(s), lambda q: np.repeat((np.clip(q, 0, 1) * 255 + .5).astype(np.uint8)[:, :, None], 3, 2)
    for i, (x, n, given) in enumerate(windows(s)):
        F = [min(x + j, b) for j in range(n)]
        p = {k: OUT / f"in/{s}_vace{R}_w{i}_s{seed}_{k}.mp4" for k in ("ctl", "cmask", "init", "nmask")}
        if not DRY and not take(s, i, seed).exists():
            first = [X3.full(L3.rd(still(s, seed))[:, :, :3])] if i == 0 else L3.bgr(take(s, i - 1, seed))[-given:]
            dep = [cv2.cvtColor(L3.rd(L3.src(s) / "depth" / f"{f:04d}.png"), cv2.COLOR_GRAY2BGR) for f in F[given:]]
            L3.video(p["ctl"], first + dep)
            L3.video(p["cmask"], [w3(np.full((H, W), float(j >= given)))for j in range(n)])
            L3.video(p["init"], first + [L3.frame(s, f) for f in F[given:]])
            hm = []
            for j, f in enumerate(F):
                h = L3.hands(s, f, ps).astype(np.uint8)
                h = cv2.GaussianBlur(cv2.dilate(h, np.ones((25, 25), np.uint8)).astype(np.float32), (0, 0), 5)
                hm.append(1 - h * (1 - LO))
            hm = [np.min(hm[max(0, j - 2):j + 3], 0) * (0. if j < given else 1.) for j in range(n)]
            L3.video(p["nmask"], [w3(q) for q in hm])
        up = {k: LK.up(v, "m5l4_" + v.name, DRY) for k, v in p.items()}
        neg = C["negative"] + C["shots"][s].get("negative_add", "")
        LK.take("m5l4", graph(seed, up["ctl"], up["cmask"], up["init"], up["nmask"], L3.words(s), neg, n), take(s, i, seed), {"seed": seed, "prompt": L3.words(s), "negative": neg, "shot": s, "song_frames": [F[0], F[-1]],
                "window": i, "given": given, "still": still(s, seed).name, **{k: V[k] for k in ("sigma", "hold", "shift", "steps", "cfg", "strength")}}, DRY)


def join(s, seed):
    b = C["shots"][s]["frames"][1]
    d = OUT / "out" / f"{s}_vace{R}_s{seed}"
    d.mkdir(parents=True, exist_ok=False)
    J = {}
    for i, (x, n, given) in enumerate(windows(s)):
        for j, im in enumerate(L3.bgr(take(s, i, seed))):
            t = 1. if i == 0 or j >= given else j / given
            J[x + j] = im.astype(np.float32) if t == 1 else J[x + j] * (1 - t) + im * t
    for f, im in J.items():
        if f <= b:
            cv2.imwrite(str(d / f"{f:04d}.png"), np.clip(im + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    print("JOIN", s, windows(s), len(list(d.glob("*.png"))), "frames", flush=True)


if __name__ == "__main__":
    sd = int(arg("--seed", LK.SEEDS["m5_looktest3"][0]))
    {"still": job_still, "run": run, "join": join}[sys.argv[1]](sys.argv[2], sd)
