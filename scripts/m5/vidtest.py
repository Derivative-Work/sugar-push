"""M5 video test (human interventions 114, decisions 246): which local video model keeps S12.2a's joined hands and gives them real skin.
Input: the shot with decisions 243's hands, 1280 x 704, song frames 7261-7341 (81 frames, both models' count), as rendered.
Arms (config/seeds.json m5_vidtest):
- ltx_n: LTX-2.3 distilled with the 3DREAL-light IC-LoRA, the render as its reference, from full noise (the LoRA's own way; the pack's
  LTX-2.3_V2V_ICLoRA_Single_Stage_Distilled chain: sampler, sigmas, CFG 1);
- ltx_909, ltx_725: the same, started from the encoded render at sigma 0.909 and 0.725 (that schedule's last three and two steps);
- ltx_nk: ltx_n with one accepted still (production log 227, S12.2a_mid65_s134, frame 7300) held at its own frame;
- wan_56, wan_68, wan_80: Wan 2.2 T2V 14B's low-noise expert alone, no LoRA, started from the encoded render at that sigma (shift 5,
  KSampler denoise 0.203, 0.298, 0.444; 10 steps, CFG 3.5);
- wan_80h: wan_80 with the joined hands and both cuffs let in only from sigma 0.56 on (a grey latent noise mask and Differential Diffusion).
Round 2 (human interventions 115: the carried still is the fallback):
- wan_80c: wan_80h started from the carried version (scratch/m5_review/r46_vid/carry.py: one still's skin on the render's surface) instead of the render;
- wan_80p, wan_80cp: wan_80h and wan_80c with four frames ahead of the shot (its first ones mirrored) that are thrown away: Wan's first frames come out bright.
Usage: .venv/bin/python -I scripts/m5/vidtest.py prep | prep2 <carried frames> | run [arm,...] [--seed n] [--dry-run] | sheet
Prompts verbatim in log/prompts/m5_vidtest.md; takes in assets/gen/m5/vidtest/; sheets and clips in renders/m5/vidtest/."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "scripts/m5"), str(ROOT / "scripts")]
import mergetest as MT  # noqa: E402

LK = MT.LK
G, o = LK.G, LK.G.o
W, H, N, F0, KEY = 1280, 704, 81, 7261, 7300
SRC = ROOT / "renders/m5/hands43/S12.2a/frames_1280x704"
OUT, GEN = ROOT / "renders/m5/vidtest", ROOT / "assets/gen/m5/vidtest"
STILL = ROOT / "assets/gen/m5/handstest/S12.2a_mid65_s134.png"
IN, MASK = OUT / "in/S12.2a.mp4", OUT / "in/hands_mask.png"
LK.OUT = OUT
LK.PROMPT_LOG = ROOT / "log/prompts/m5_vidtest.md"
SEEDS = LK.SEEDS["m5_vidtest"]
SIG = [1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0]
ARMS = {"ltx_n": {"start": 0}, "ltx_909": {"start": 5}, "ltx_725": {"start": 6}, "ltx_nk": {"start": 0, "key": True},
        "wan_56": {"sigma": .56}, "wan_68": {"sigma": .68}, "wan_80": {"sigma": .80}, "wan_80h": {"sigma": .80, "hold": .56}}
ARMS2 = {"wan_80c": {"sigma": .80, "hold": .56, "src": "carried"}, "wan_80p": {"sigma": .80, "hold": .56, "pad": 4}, "wan_80cp": {"sigma": .80, "hold": .56, "src": "carried", "pad": 4}}
SHIFT, STEPS, CFG_W = 5.0, 10, 3.5
SCENE = ("A close shot at chest height of a dancing couple's joined hands in a real, faded old ballroom at night, dark, 100 mm lens, shallow focus, "
         "their heads out of frame above. On the left a Black man with dark brown skin, in a black shirt with thin dark green stripes, his arm reaching "
         "across, his open hand held sideways, thumb up, the palm toward us. On the right a white woman with light skin, in a navy long-sleeved shirt, her "
         "hand palm down, her fingers on his. Where they meet the two hands are one: her fingers run on into his with no gap, no edge and no line "
         "between them, as if they had grown together, his dark brown skin shading smoothly into her light skin. They sway slowly. Real skin with pores, "
         "fine lines and creases, real fabric, soft light. Behind them, out of focus, dancers in dark red tops. Whole, healthy, painless skin: no "
         "redness, no cut, no scar, no stitches, no swelling. " + LK.CFG["guardrails"])
PROMPT = {"ltx": "3DREAL. Make it photorealistic. " + SCENE, "wan": SCENE}
NEG = "computer graphics, 3D render, plastic skin, waxy skin, smooth doll skin, cartoon, video game, wound, blood, stitches, scar, text, watermark"


def t_of(s):
    """KSampler's denoise for a start sigma under ModelSamplingSD3's shift"""
    return s / (SHIFT - (SHIFT - 1) * s)


def prep():
    IN.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-start_number", str(F0), "-i", str(SRC / "%04d.png"), "-frames:v", str(N),
                    "-c:v", "libx264", "-crf", "4", "-preset", "slow", "-pix_fmt", "yuv444p", str(IN)], check=True)
    import cv2
    C = np.load(ROOT / "renders/m5/cameras/S12.2a/camera.npz")
    J = np.load(ROOT / "renders/m3/dance/final/joints.npz")
    fr = [int(x) for x in J["frames"]]
    cf = [int(x) for x in C["frames"]]
    m = np.zeros((H, W), np.uint8)
    fx = float(C["lens"]) / float(C["sensor_width"]) * W
    for f in range(F0, F0 + N):                       # (one mask for the whole shot: everywhere the joined hands and a third of each forearm go)
        i = cf.index(f)
        M = np.linalg.inv(np.asarray(C["matrix_world"][i], float))
        k = fr.index(int(round(float(C["rig_frames"][i]))))
        q = []
        for n, sd in (("lead1", "Left"), ("follow3", "Right")):
            K = np.asarray(J["kp_" + n])[k][:, :3]
            q += [K[MT.LH if sd == "Left" else MT.RH], (K[MT.WRIST[sd]] + (K[MT.ELBOW[sd]] - K[MT.WRIST[sd]]) / 3)[None]]
        q = np.concatenate(q)
        p = np.c_[q, np.ones(len(q))] @ M.T
        xy = np.c_[W / 2 + fx * p[:, 0] / -p[:, 2], H / 2 - fx * p[:, 1] / -p[:, 2]].astype(np.float32)
        cv2.fillConvexPoly(m, cv2.convexHull(xy).astype(np.int32), 255)
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
    a = cv2.GaussianBlur(m, (0, 0), 10).astype(np.float32) / 255
    A = ARMS["wan_80h"]
    lo = t_of(A["hold"]) / t_of(A["sigma"])           # (Differential Diffusion: a region of grey m joins when the schedule's time is down to m of its start)
    Image.fromarray(((1 - a * (1 - lo)) * 255 + .5).astype(np.uint8)).convert("RGB").save(MASK)
    ys, xs = np.where(m > 0)
    print("PREP", IN.relative_to(ROOT), IN.stat().st_size, "mask box", xs.min(), ys.min(), xs.max(), ys.max(), "hands' grey", round(lo, 3))


def prep2(d):
    """the inputs of round 2: the carried frames (folder d), and both sources with four mirrored frames ahead"""
    for name, src in (("carried", Path(d)), ("carried_pad", Path(d)), ("render_pad", SRC)):
        fs = ([F0 + 4 - i for i in range(4)] if name.endswith("pad") else []) + list(range(F0, F0 + N))
        lst = OUT / f"in/{name}.txt"
        lst.write_text("".join(f"file '{(src if src.is_absolute() else ROOT / src) / f'{f:04d}.png'}'\nduration 0.0333333333\n" for f in fs))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-vsync", "0", "-r", "30", "-c:v", "libx264", "-crf", "4", "-preset", "slow", "-pix_fmt", "yuv444p",
                        str(OUT / f"in/{name}.mp4")], check=True)
        print("PREP2", name, len(fs), "wanted,", len(frames(OUT / f"in/{name}.mp4", 999)), "in the file")


def ltx(arm, seed, vid, still):
    A, M = ARMS[arm], LK.CFG["models"]["ltx"]
    g = G()
    ck = g.add("CheckpointLoaderSimple", ckpt_name=M["ckpt"])
    te = g.add("LTXAVTextEncoderLoader", text_encoder=M["text_encoder"], ckpt_name=M["ckpt"], device="default")
    ic = g.add("LTXICLoRALoaderModelOnly", model=o(ck), lora_name="ltx-2.3-3DREAL-light.safetensors", strength_model=1.0)
    vae = o(ck, 2)
    cond = g.add("LTXVConditioning", positive=o(g.add("CLIPTextEncode", text=PROMPT["ltx"], clip=o(te))), negative=o(g.add("CLIPTextEncode", text=NEG, clip=o(te))), frame_rate=30.0)
    im = o(g.add("GetVideoComponents", video=o(g.add("LoadVideo", file=vid))))
    lat = o(g.add("VAEEncode", pixels=im, vae=vae)) if A["start"] else o(g.add("EmptyLTXVLatentVideo", width=W, height=H, length=N, batch_size=1))
    ag = g.add("LTXAddVideoICLoRAGuide", positive=o(cond, 0), negative=o(cond, 1), vae=vae, latent=lat, image=im, frame_idx=0, strength=1.0,
               latent_downscale_factor=o(ic, 1), crop="disabled", use_tiled_encode=False, tile_size=256, tile_overlap=64)
    if A.get("key"):
        ag = g.add("LTXVAddGuide", positive=o(ag, 0), negative=o(ag, 1), vae=vae, latent=o(ag, 2), image=o(g.add("LoadImage", image=still)), frame_idx=KEY - F0, strength=1.0)
    p, n = o(ag, 0), o(ag, 1)
    al = g.add("LTXVEmptyLatentAudio", frames_number=N, frame_rate=30, batch_size=1, audio_vae=o(g.add("LTXVAudioVAELoader", ckpt_name=M["ckpt"])))
    av = g.add("LTXVConcatAVLatent", video_latent=o(ag, 2), audio_latent=o(al))
    s = g.add("SamplerCustomAdvanced", noise=o(g.add("RandomNoise", noise_seed=seed)), guider=o(g.add("CFGGuider", model=o(ic), positive=p, negative=n, cfg=1.0)),
              sampler=o(g.add("KSamplerSelect", sampler_name="euler_ancestral_cfg_pp")), sigmas=o(g.add("ManualSigmas", sigmas=", ".join(str(x) for x in SIG[A["start"]:]))), latent_image=o(av))
    cr = g.add("LTXVCropGuides", positive=p, negative=n, latent=o(g.add("LTXVSeparateAVLatent", av_latent=o(s)), 0))
    dec = g.add("VAEDecodeTiled", samples=o(cr, 2), vae=vae, tile_size=768, overlap=64, temporal_size=4096, temporal_overlap=64)
    g.add("SaveVideo", video=o(g.add("CreateVideo", images=o(dec), fps=30.0)), filename_prefix=f"m5/vidtest_{arm}", format="auto", codec="auto")
    return g.g


def wan(arm, seed, vid, mask):
    A = {**ARMS, **ARMS2}[arm]
    g = G()
    m = o(g.add("ModelSamplingSD3", model=o(g.add("UNETLoader", unet_name="wan2.2_t2v_low_noise_14B_fp8_scaled.safetensors", weight_dtype="default")), shift=SHIFT))
    te = o(g.add("CLIPLoader", clip_name="umt5_xxl_fp16.safetensors", type="wan", device="default"))
    vae = o(g.add("VAELoader", vae_name="wan_2.1_vae.safetensors"))
    im = o(g.add("GetVideoComponents", video=o(g.add("LoadVideo", file=vid))))
    lat = o(g.add("VAEEncode", pixels=im, vae=vae))
    if A.get("hold"):
        lat = o(g.add("SetLatentNoiseMask", samples=lat, mask=o(g.add("ImageToMask", image=o(g.add("LoadImage", image=mask)), channel="red"))))
        m = o(g.add("DifferentialDiffusion", model=m))
    k = g.add("KSampler", model=m, seed=seed, steps=STEPS, cfg=CFG_W, sampler_name="euler", scheduler="simple", positive=o(g.add("CLIPTextEncode", text=PROMPT["wan"], clip=te)),
              negative=o(g.add("CLIPTextEncode", text=NEG, clip=te)), latent_image=lat, denoise=round(t_of(A["sigma"]), 3))
    dec = g.add("VAEDecodeTiled", samples=o(k), vae=vae, tile_size=768, overlap=64, temporal_size=4096, temporal_overlap=64)
    if A.get("pad"):
        dec = g.add("ImageFromBatch", image=o(dec), batch_index=A["pad"], length=N)
    g.add("SaveVideo", video=o(g.add("CreateVideo", images=o(dec), fps=30.0)), filename_prefix=f"m5/vidtest_{arm}", format="auto", codec="auto")
    return g.g


def path(arm, seed):
    return GEN / f"S12.2a_{arm}_s{seed}.mp4"


def run(arms, seed, dry):
    GEN.mkdir(parents=True, exist_ok=True)
    if not LK.PROMPT_LOG.exists() and not dry:
        LK.PROMPT_LOG.write_text("# M5 video test: prompts and seeds\n\nVerbatim, in the order queued (scripts/m5/vidtest.py; the arms are described there).\n")
    vid, still, mask = LK.up(IN, "m5vt_S12.2a.mp4", dry), LK.up(STILL, "m5vt_key.png", dry), LK.up(MASK, "m5vt_mask.png", dry)
    fam = None
    for arm in arms:
        f = arm.split("_")[0]
        if fam and f != fam and not dry:
            LK.free()
        fam = f
        A = {**ARMS, **ARMS2}[arm]
        v = vid
        if A.get("src") or A.get("pad"):
            nm = f"{A.get('src', 'render')}{'_pad' if A.get('pad') else ''}.mp4"
            v = LK.up(OUT / "in" / nm, f"m5vt_{nm}", dry)
        LK.take("m5vt", ltx(arm, seed, vid, still) if f == "ltx" else wan(arm, seed, v, mask), path(arm, seed),
                {"seed": seed, "prompt": PROMPT[f], "negative": NEG, "shot": "S12.2a", "frames": [F0, F0 + N - 1], "arm": arm, **A}, dry)


def frames(p, n=N):
    import cv2
    c, L = cv2.VideoCapture(str(p)), []
    while len(L) < n:
        ok, im = c.read()
        if not ok:
            break
        L.append(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
    return L


def sheet():
    """a row per take: the hands (brightened alike) at five frames; the render first"""
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
    pick, box, cw, ch = (0, 20, 39, 60, 80), (500, 90, 870, 390), 480, 389
    rows = [("render", IN)] + [(p.stem[7:], p) for p in sorted(GEN.glob("S12.2a_*.mp4"))]
    im = Image.new("RGB", (cw * len(pick), ch * len(rows)))
    for r, (n, p) in enumerate(rows):
        L = frames(p)
        for i, f in enumerate(pick):
            if f < len(L):
                c = Image.fromarray(L[f]).crop(box).resize((cw, ch), Image.LANCZOS)
                c = Image.fromarray((np.clip(np.asarray(c) / 255. * 1.6, 0, 1) ** .8 * 255).astype(np.uint8))
                ImageDraw.Draw(c).text((8, 6), f"{n}, {F0 + f}", font=font, fill=(255, 255, 0))
                im.paste(c, (i * cw, r * ch))
    im.save(OUT / "S12.2a_sheet.png")
    print("SHEET", len(rows), im.size)


if __name__ == "__main__":
    av = [a for a in sys.argv[1:] if not a.startswith("--")]
    sd = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else SEEDS[0]
    av = [a for a in av if a != str(sd)]
    {"prep": prep, "prep2": lambda: prep2(av[1]), "run": lambda: run(av[1].split(",") if len(av) > 1 else list(ARMS), sd, "--dry-run" in sys.argv), "sheet": sheet}[av[0]]()
