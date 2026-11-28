"""M4 look test, the generated side (config/m4_look.json, decisions 4): a small ComfyUI client and the API graphs for
FLUX.2 [dev] (the Follow's reference, route (b)'s keyframes, route (c)'s stills) and LTX-2.3 (route (b): the depth guide
through the union-control IC-LoRA; route (c): plain image-to-video; the artifact dial on route (b)).

The graphs are this project's own, built here from ComfyUI's templates' node chains (Comfy Org, MIT:
video_ltx2_3_ic_lora, video_ltx2_3_i2v, image_flux2_fp8 in comfyui_workflow_templates 0.11.89) and checked offline
against the node schemas scripts/comfy_schema.py dumps (`validate`). One job at a time; every prompt and seed is
appended verbatim to log/prompts/m4_look.md as it is queued, and every take to renders/m4/takes.jsonl.

The ComfyUI server runs separately (scripts/m4_look.sh starts and stops it):
    ~/ComfyUI/.venv/bin/python ~/ComfyUI/main.py --listen 127.0.0.1 --port 8188
Usage:
    .venv/bin/python -I scripts/m4_look.py graphs              # write comfy/api/m4/*.api.json (placeholders), no server
    .venv/bin/python -I scripts/m4_look.py validate            # check them against cache/comfy_schema.json
    .venv/bin/python -I scripts/m4_look.py prep                # guide and mask videos from the Blender frames (CPU)
    .venv/bin/python -I scripts/m4_look.py ref|face|frames|stills|b|c|dial [--shots ...] [--dry-run]
--dry-run builds and validates the job's graphs with its real inputs and prompts, writes them to renders/m4/dry/, and
submits nothing (nothing is logged to log/prompts).
"""
import argparse
import datetime
import json
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "config" / "m4_look.json").read_text())
SEEDS = json.loads((ROOT / "config" / "seeds.json").read_text())
HOST = "http://127.0.0.1:8188"
CLIENT = "sugar-push-m4"
OUT = ROOT / CFG["out"]
GEN = ROOT / CFG["gen_out"]
API = ROOT / "comfy" / "api" / "m4"
PROMPT_LOG = ROOT / "log" / "prompts" / "m4_look.md"
SCHEMA = ROOT / "cache" / "comfy_schema.json"
W, H = CFG["size"]


# ---------------------------------------------------------------- client

def _req(path, data=None, headers=None, timeout=60):
    rq = urllib.request.Request(HOST + path, data=data, headers=headers or {})
    with urllib.request.urlopen(rq, timeout=timeout) as r:
        return r.read()


def upload(path, name):
    """A local file into ComfyUI's input folder under `name` (LoadImage / LoadVideo read it by that name)."""
    b = uuid.uuid4().hex
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{name}\"\r\n"
            f"Content-Type: application/octet-stream\r\n\r\n").encode() + Path(path).read_bytes() + \
        f"\r\n--{b}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--{b}--\r\n".encode()
    return json.loads(_req("/upload/image", body, {"Content-Type": f"multipart/form-data; boundary={b}"}))["name"]


def run(graph, timeout=1800):
    """Queue one graph and wait for it; returns (outputs, seconds)."""
    t0 = time.time()
    r = json.loads(_req("/prompt", json.dumps({"prompt": graph, "client_id": CLIENT}).encode(),
                        {"Content-Type": "application/json"}))
    if r.get("node_errors"):
        raise RuntimeError(f"node errors: {json.dumps(r['node_errors'])[:2000]}")
    pid = r["prompt_id"]
    while time.time() - t0 < timeout:
        h = json.loads(_req(f"/history/{pid}")).get(pid)
        if h:
            st = h.get("status", {})
            if st.get("status_str") == "error":
                raise RuntimeError(f"failed: {json.dumps(st.get('messages'))[:2000]}")
            if st.get("completed"):
                return h["outputs"], time.time() - t0
        time.sleep(1.0)
    _req("/interrupt", b"{}", {"Content-Type": "application/json"})
    raise TimeoutError(f"{pid} not done after {timeout} s (interrupted)")


def fetch(outputs, dest):
    """The file the graph saved (type "output"), copied to dest. LoadVideo's previews of its input also appear in the
    history's outputs (type "input"): the first M4 run fetched those for two route (b) takes and the dial."""
    for node in outputs.values():
        for key in ("images", "videos", "gifs"):
            for it in node.get(key, []):
                if "filename" in it and it.get("type") == "output":
                    q = urllib.parse.urlencode({k: it.get(k, "") for k in ("filename", "subfolder", "type")})
                    dest = Path(dest)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(_req(f"/view?{q}", timeout=300))
                    return dest
    raise RuntimeError(f"no file in outputs: {json.dumps(outputs)[:500]}")


def free():
    """Unload the models between families (FLUX <-> LTX): one model family in memory at a time."""
    _req("/free", json.dumps({"unload_models": True, "free_memory": True}).encode(),
         {"Content-Type": "application/json"})


# ---------------------------------------------------------------- graphs

class G:
    """An API-format graph: add(class, **inputs) returns the node id; out(id, i) a link."""

    def __init__(self):
        self.g, self.n = {}, 0

    def add(self, cls, **inputs):
        self.n += 1
        k = str(self.n)
        self.g[k] = {"class_type": cls, "inputs": inputs}
        return k

    @staticmethod
    def o(k, i=0):
        return [k, i]


def flux_graph(prompt, seed, w, h, refs=(), init=None, denoise=1.0, prefix="m4/flux", mask=None):
    """FLUX.2 [dev] (image_flux2_fp8's chain): text, guidance, a reference latent per image in `refs` (uploaded names,
    each scaled to about 1 MP), the latent empty or `init` encoded, Flux2Scheduler's sigmas (split at `denoise` when
    starting from `init`), euler, SamplerCustomAdvanced, decode, save."""
    M = CFG["models"]["flux"]
    g = G()
    unet = g.add("UNETLoader", unet_name=M["unet"], weight_dtype="default")
    clip = g.add("CLIPLoader", clip_name=M["clip"], type="flux2", device="default")
    vae = g.add("VAELoader", vae_name=M["vae"])
    cond = g.add("CLIPTextEncode", text=prompt, clip=G.o(clip))
    cond = g.add("FluxGuidance", conditioning=G.o(cond), guidance=M["guidance"])
    for r in refs:
        li = g.add("LoadImage", image=r)
        sc = g.add("ImageScaleToTotalPixels", image=G.o(li), upscale_method="area", megapixels=1.0, resolution_steps=1)
        enc = g.add("VAEEncode", pixels=G.o(sc), vae=G.o(vae))
        cond = g.add("ReferenceLatent", conditioning=G.o(cond), latent=G.o(enc))
    sig = g.add("Flux2Scheduler", steps=M["steps"], width=w, height=h)
    model = G.o(unet)
    if init:
        li = g.add("LoadImage", image=init)
        enc = g.add("VAEEncode", pixels=G.o(li), vae=G.o(vae))
        lat = G.o(enc)
        if mask:     # only the masked region is redrawn (a soft mask: DifferentialDiffusion reads it as local denoise)
            mk = g.add("ImageToMask", image=G.o(g.add("LoadImage", image=mask)), channel="red")
            lat = G.o(g.add("SetLatentNoiseMask", samples=lat, mask=G.o(mk)))
            model = G.o(g.add("DifferentialDiffusion", model=model))
        sp = g.add("SplitSigmasDenoise", sigmas=G.o(sig), denoise=denoise)
        sigmas = G.o(sp, 1)
    else:
        lat = G.o(g.add("EmptyFlux2LatentImage", width=w, height=h, batch_size=1))
        sigmas = G.o(sig)
    guider = g.add("BasicGuider", model=model, conditioning=G.o(cond))
    s = g.add("SamplerCustomAdvanced", noise=G.o(g.add("RandomNoise", noise_seed=seed)), guider=G.o(guider),
              sampler=G.o(g.add("KSamplerSelect", sampler_name=M["sampler"])), sigmas=sigmas, latent_image=lat)
    dec = g.add("VAEDecode", samples=G.o(s), vae=G.o(vae))
    g.add("SaveImage", images=G.o(dec), filename_prefix=prefix)
    return g.g


def ltx_graph(prompt, seed, n, first=None, first_strength=1.0, guide=None, guide_strength=1.0, mask=None,
              last=None, last_strength=1.0, fps=None, prefix="m4/ltx", preprocess=False, ic_strength=1.0, mids=()):
    """LTX-2.3 single stage at 1280x704 (video_ltx2_3_ic_lora's chain): the distilled checkpoint, the Gemma encoder,
    LTXVConditioning, an empty video latent of n = 8k+1 frames, the first frame in place (LTXVImgToVideoInplace),
    the guide video through the union-control IC-LoRA (LTXVAddGuide with GetICLoRAParameters, optional attention mask
    video), an optional last-frame keyframe, an empty audio latent (the model is audio-video; the sound is dropped),
    KSampler (8 steps, CFG 1, euler_ancestral, linear_quadratic), crop the guides, tiled decode, save."""
    assert (n - 1) % 8 == 0, f"LTX needs 8k+1 frames, not {n}"
    M = CFG["models"]["ltx"]
    fps = fps or CFG["models"]["ltx_fps"]
    g = G()
    ck = g.add("CheckpointLoaderSimple", ckpt_name=M["ckpt"])
    te = g.add("LTXAVTextEncoderLoader", text_encoder=M["text_encoder"], ckpt_name=M["ckpt"], device="default")
    model = G.o(ck)
    if guide:
        ic = g.add("LoraLoaderModelOnly", model=G.o(ck), lora_name=M["ic_lora"], strength_model=ic_strength)
        model = G.o(ic)
        icp = g.add("GetICLoRAParameters", iclora_model=G.o(ic))
    pos = g.add("CLIPTextEncode", text=prompt, clip=G.o(te))
    neg = g.add("CLIPTextEncode", text=CFG["negative"], clip=G.o(te))
    cond = g.add("LTXVConditioning", positive=G.o(pos), negative=G.o(neg), frame_rate=float(fps))
    p, ng = G.o(cond, 0), G.o(cond, 1)
    lat = G.o(g.add("EmptyLTXVLatentVideo", width=W, height=H, length=n, batch_size=1))
    vae = G.o(ck, 2)
    if first:
        img = G.o(g.add("LoadImage", image=first))
        if preprocess:
            img = G.o(g.add("LTXVPreprocess", image=img, img_compression=18))
        lat = G.o(g.add("LTXVImgToVideoInplace", vae=vae, image=img, latent=lat, strength=first_strength, bypass=False))
    if guide:
        frames = G.o(g.add("GetVideoComponents", video=G.o(g.add("LoadVideo", file=guide))))
        kw = dict(positive=p, negative=ng, vae=vae, latent=lat, image=frames, frame_idx=0, strength=guide_strength,
                  iclora_parameters=G.o(icp))
        if mask:
            mframes = G.o(g.add("GetVideoComponents", video=G.o(g.add("LoadVideo", file=mask))))
            kw["attention_mask"] = G.o(g.add("ImageToMask", image=mframes, channel="red"))
        ag = g.add("LTXVAddGuide", **kw)
        p, ng, lat = G.o(ag, 0), G.o(ag, 1), G.o(ag, 2)
    for name, idx, strength in mids:      # mid-shot image guides (the turn test: her front and back mid-turn)
        mi = G.o(g.add("LoadImage", image=name))
        ag = g.add("LTXVAddGuide", positive=p, negative=ng, vae=vae, latent=lat, image=mi, frame_idx=int(idx),
                   strength=float(strength))
        p, ng, lat = G.o(ag, 0), G.o(ag, 1), G.o(ag, 2)
    if last:
        li = G.o(g.add("LoadImage", image=last))
        ag = g.add("LTXVAddGuide", positive=p, negative=ng, vae=vae, latent=lat, image=li, frame_idx=-1,
                   strength=last_strength)
        p, ng, lat = G.o(ag, 0), G.o(ag, 1), G.o(ag, 2)
    avae = g.add("LTXVAudioVAELoader", ckpt_name=M["ckpt"])
    alat = g.add("LTXVEmptyLatentAudio", frames_number=n, frame_rate=int(fps), batch_size=1, audio_vae=G.o(avae))
    av = g.add("LTXVConcatAVLatent", video_latent=lat, audio_latent=G.o(alat))
    ks = g.add("KSampler", model=model, seed=seed, steps=M["steps"], cfg=M["cfg"], sampler_name=M["sampler"],
               scheduler=M["scheduler"], positive=p, negative=ng, latent_image=G.o(av), denoise=1.0)
    sep = g.add("LTXVSeparateAVLatent", av_latent=G.o(ks))
    crop = g.add("LTXVCropGuides", positive=p, negative=ng, latent=G.o(sep, 0))
    dec = g.add("VAEDecodeTiled", samples=G.o(crop, 2), vae=vae, tile_size=768, overlap=64, temporal_size=4096,
                temporal_overlap=64)
    vid = g.add("CreateVideo", images=G.o(dec), fps=float(fps))
    g.add("SaveVideo", video=G.o(vid), filename_prefix=prefix, format="auto", codec="auto")
    return g.g


def validate(graph, label=""):
    """Every node class exists, every required input is given, links point at real outputs of the right type, and
    model-file combos name installed files (cache/comfy_schema.json, from scripts/comfy_schema.py)."""
    S = json.loads(SCHEMA.read_text())["nodes"]
    errs = []
    for k, nd in graph.items():
        sc = S.get(nd["class_type"])
        if sc is None or "error" in sc:
            errs.append(f"{k} {nd['class_type']}: unknown class")
            continue
        req, opt = sc["required"], sc["optional"]
        for name in req:
            if name not in nd["inputs"]:
                errs.append(f"{k} {nd['class_type']}: missing {name}")
        for name, v in nd["inputs"].items():
            if name not in req and name not in opt:
                errs.append(f"{k} {nd['class_type']}: unknown input {name}")
                continue
            want = req.get(name, opt.get(name))
            if isinstance(v, list) and len(v) == 2 and isinstance(v[0], str):
                src = graph.get(v[0])
                if src is None:
                    errs.append(f"{k}.{name}: link to missing node {v[0]}")
                    continue
                outs = S[src["class_type"]]["outputs"]
                if v[1] >= len(outs):
                    errs.append(f"{k}.{name}: {src['class_type']} has no output {v[1]}")
                elif want not in ("*",) and outs[v[1]] not in want.split(",") and want != "COMBO":
                    errs.append(f"{k}.{name}: wants {want}, gets {outs[v[1]]} from {src['class_type']}")
            elif want == "COMBO" and name in sc.get("combos", {}) and nd["class_type"] not in ("LoadImage", "LoadVideo"):
                if v not in sc["combos"][name]:
                    errs.append(f"{k} {nd['class_type']}.{name}: {v!r} not among {sc['combos'][name][:8]}")
    if errs:
        raise SystemExit(f"graph {label} invalid:\n  " + "\n  ".join(errs))
    return True


# ---------------------------------------------------------------- prompts

def cap(s):
    return s[:1].upper() + s[1:]


def fill(text, year, lead="lead1", lead_text=None):
    P = CFG["people"]
    return text.format(look=cap(CFG["looks"][year]) + ".", follow=cap(P["follow"]),
                       lead1=lead_text or P["lead1"], lead2=lead_text or P["lead2"], people="Her partner is " +
                       (lead_text or P[lead]) + ".", slot=cap(CFG["slot"]), guardrails=CFG["guardrails"],
                       shoes=CFG["shoes"])


def lead_of(sid):
    return "lead1" if CFG["shots"][sid]["couple"][1] == "lead3" else "lead2"


def dial_setting(name):
    return next(s for s in CFG["dial"]["settings"] if s["name"] == name)


YEAR_SETTING = {"2015": "2015", "2025": "2025", "2026": "2026 melt"}


# ---------------------------------------------------------------- logging

def log_take(job, row):
    """Append the take's prompt, seed and settings verbatim (log/prompts/m4_look.md) and its row (takes.jsonl)."""
    PROMPT_LOG.parent.mkdir(parents=True, exist_ok=True)
    new = not PROMPT_LOG.exists()
    with PROMPT_LOG.open("a") as f:
        if new:
            f.write("# M4 look test: prompts and seeds\n\nVerbatim, in the order queued (scripts/m4_look.py). "
                    "Models and settings: config/m4_look.json `models`; graphs: comfy/api/m4/.\n")
        f.write(f"\n## {row['out']}\n\n- job: {job}; seed {row['seed']}; {datetime.datetime.now().isoformat(timespec='seconds')}\n")
        for k, v in row.items():
            if k not in ("prompt", "out", "seed"):
                f.write(f"- {k}: {json.dumps(v)}\n")
        f.write(f"\n```\n{row['prompt']}\n```\n")
    with (OUT / "takes.jsonl").open("a") as f:
        f.write(json.dumps({"job": job, **row}) + "\n")


def take(job, graph, out, row, dry):
    validate(graph, out)
    if dry:
        d = OUT / "dry"
        d.mkdir(parents=True, exist_ok=True)
        (d / (Path(out).name + ".api.json")).write_text(json.dumps(graph, indent=1))
        print(f"[dry] {job} -> {out} ({len(graph)} nodes, valid)")
        return None
    if Path(out).exists():
        print(f"skip {out} (exists)")
        return out
    log_take(job, {**row, "out": str(Path(out).relative_to(ROOT))})
    outputs, dt = run(graph)
    fetch(outputs, out)
    with (OUT / "takes.jsonl").open("a") as f:
        f.write(json.dumps({"job": job, "done": str(Path(out).relative_to(ROOT)), "s": round(dt, 1)}) + "\n")
    print(f"{job} {Path(out).name}: {dt:.1f} s", flush=True)
    return out


def up(path, name, dry):
    if not Path(path).exists() and not dry:
        raise SystemExit(f"missing input {path}")
    return name if dry else upload(path, name)


# ---------------------------------------------------------------- jobs

def shot_dir(sid):
    return OUT / "shots" / sid


def window(sid, fps=None):
    """First and last song frame, and LTX's frame count: the window's at 30 fps; at another rate (the 24 fps
    comparison) the 8k+1 count that covers the shot's length."""
    a, b = CFG["shots"][sid]["window"]
    if not fps or fps == CFG["fps"]:
        return a, b, b - a + 1
    S = CFG["shots"][sid]
    need = (S["song_frames"][1] - S["song_frames"][0]) / CFG["fps"] * fps
    return a, b, 8 * int(-(-(need - 1) // 8)) + 1


def fps_tag(fps):
    return "" if not fps or fps == CFG["fps"] else f"_fps{fps}"


def job_ref(a):
    w, h = CFG["follow"]["ref_size"]
    for seed in SEEDS["m4_ref"]:
        out = GEN / "ref" / f"follow_ref_s{seed}.png"
        g = flux_graph(CFG["follow"]["ref_prompt"], seed, w, h, prefix="m4/follow_ref")
        take("ref", g, out, {"seed": seed, "prompt": CFG["follow"]["ref_prompt"], "size": [w, h],
                             "model": CFG["models"]["flux"]}, a.dry_run)


def picked_ref(dry):
    pk = CFG["follow"]["pick"]
    if not pk:
        if dry:
            return GEN / "ref" / f"follow_ref_s{SEEDS['m4_ref'][0]}.png"
        raise SystemExit("config/m4_look.json follow.pick is not set: review the reference takes and set it first")
    return GEN / "ref" / pk


def refs_for(dry):
    """The uploaded names of the Follow's references: the picked full length, then its face (once made)."""
    ref = picked_ref(dry)
    names = [up(ref, "m4_follow_ref.png", dry)]
    face = GEN / "ref" / f"follow_face_s{SEEDS['m4_face'][0]}.png"
    if face.exists() or dry:
        names.append(up(face, "m4_follow_face.png", dry))
    return names


def job_face(a):
    ref = picked_ref(a.dry_run)
    r = up(ref, "m4_follow_ref.png", a.dry_run)
    seed = SEEDS["m4_face"][0]
    g = flux_graph(CFG["follow"]["face_prompt"], seed, 1024, 1280, refs=[r], prefix="m4/follow_face")
    take("face", g, GEN / "ref" / f"follow_face_s{seed}.png",
         {"seed": seed, "prompt": CFG["follow"]["face_prompt"], "refs": [str(ref.relative_to(ROOT))]}, a.dry_run)


def keyframe_jobs():
    """Route (b)'s keyframes: (shot, which, frame, lead swap) for each shot's year setting and every dial setting."""
    jobs = set()
    for sid, S in CFG["shots"].items():
        st = dial_setting(YEAR_SETTING[S["year"]])
        a_, b_, _ = window(sid)
        jobs.add((sid, "first", a_, False))
        if st["last_frame"] is not None:
            jobs.add((sid, "last", b_, st["lead_swap"]))
    ds = CFG["dial"]["shot"]
    a_, b_, _ = window(ds)
    for st in CFG["dial"]["settings"]:
        if st["last_frame"] is not None:
            jobs.add((ds, "last", b_, st["lead_swap"]))
    return sorted(jobs)


def keyframe_path(sid, which, swap):
    return GEN / "frames" / f"{sid}_{which}{'_swap' if swap else ''}_s{SEEDS['m4_frames'][0]}.png"


def job_frames(a):
    refs = refs_for(a.dry_run)
    only = set(a.only.split(",")) if a.only else None
    F = CFG["frames"]
    for sid, which, f, swap in keyframe_jobs():
        if a.shots and sid not in a.shots:
            continue
        if only and f"{sid}_{which}{'_swap' if swap else ''}" not in only:
            continue
        S = CFG["shots"][sid]
        src = shot_dir(sid) / "final" / f"{f:04d}.png"
        r0 = up(src, f"m4_{sid}_final_{f:04d}.png", a.dry_run)
        prompt = fill(F["prompt"], S["year"], lead_of(sid), CFG["dial"]["lead_swap_text"] if swap else None)
        seed = SEEDS["m4_frames"][0]
        g = flux_graph(prompt, seed, W, H, refs=refs, init=r0, denoise=F["denoise"], prefix=f"m4/{sid}_{which}")
        take("frames", g, keyframe_path(sid, which, swap),
             {"seed": seed, "prompt": prompt, "shot": sid, "frame": f, "lead_swap": swap, "denoise": F["denoise"],
              "init": str(src.relative_to(ROOT)), "refs": ["follow_ref", "follow_face"][:len(refs)], "version": "v2"},
             a.dry_run)


def job_stills(a):
    refs = refs_for(a.dry_run)
    for sid in (a.shots or CFG["shots"]):
        S = CFG["shots"][sid]
        prompt = fill(CFG["stills"][sid], S["year"], lead_of(sid))
        for seed in SEEDS["m4_stills"]:
            g = flux_graph(prompt, seed, W, H, refs=refs, prefix=f"m4/{sid}_still")
            take("stills", g, GEN / "stills" / f"{sid}_s{seed}.png",
                 {"seed": seed, "prompt": prompt, "shot": sid, "refs": ["follow_ref", "follow_face"][:len(refs)]},
                 a.dry_run)


def video_prompt(sid, setting):
    S = CFG["shots"][sid]
    return fill(CFG["video"][sid], S["year"], lead_of(sid)) + " " + setting["prompt"]


def mask_video(sid, w, fps=None):
    return shot_dir(sid) / "guides" / f"mask_w{w:.2f}{fps_tag(fps)}.mp4"


def route_b(a, sid, setting, seeds, out_of, tag):
    fps = a.fps or CFG["models"]["ltx_fps"]
    ft = fps_tag(fps)
    _, _, n = window(sid, fps)
    sd = shot_dir(sid)
    first = up(keyframe_path(sid, "first", False), f"m4_{sid}_first.png", a.dry_run)
    guide = up(sd / "guides" / f"depth{ft}.mp4", f"m4_{sid}_depth{ft}.mp4", a.dry_run)
    mask = None
    if setting["others_weight"] < 1.0:
        mask = up(mask_video(sid, setting["others_weight"], fps),
                  f"m4_{sid}_mask_w{setting['others_weight']:.2f}{ft}.mp4", a.dry_run)
    last = None
    if setting["last_frame"] is not None:
        last = up(keyframe_path(sid, "last", setting["lead_swap"]),
                  f"m4_{sid}_last{'_swap' if setting['lead_swap'] else ''}.png", a.dry_run)
    prompt = video_prompt(sid, setting)
    for seed in seeds:
        g = ltx_graph(prompt, seed, n, first=first, first_strength=setting["first_frame"], guide=guide,
                      guide_strength=setting["guide_strength"], mask=mask, last=last,
                      last_strength=setting["last_frame"] or 0.0, fps=fps, prefix=f"m4/{sid}_{tag}")
        out = out_of(seed)
        if ft:
            out = out.with_name(out.stem + ft + out.suffix)
        take(tag, g, out, {"seed": seed, "prompt": prompt, "shot": sid, "frames": n, "fps": fps, "dial": setting,
                           "guide": "depth" + ft}, a.dry_run)


def job_b(a):
    for sid in (a.shots or CFG["shots"]):
        st = dial_setting(YEAR_SETTING[CFG["shots"][sid]["year"]])
        seeds = SEEDS["m4_b"][:a.first] if a.first else SEEDS["m4_b"]
        route_b(a, sid, st, seeds, lambda s, sid=sid: shot_dir(sid) / f"b_s{s}.mp4", "b")


def job_c(a):
    for sid in (a.shots or CFG["shots"]):
        S = CFG["shots"][sid]
        _, _, n = window(sid)
        st = dial_setting(YEAR_SETTING[S["year"]])
        prompt = video_prompt(sid, st)
        for ss in SEEDS["m4_stills"]:
            src = GEN / "stills" / f"{sid}_s{ss}.png"
            first = up(src, f"m4_{sid}_still_s{ss}.png", a.dry_run)
            for seed in SEEDS["m4_c"]:
                g = ltx_graph(prompt, seed, n, first=first, first_strength=1.0, preprocess=True,
                              prefix=f"m4/{sid}_c")
                take("c", g, shot_dir(sid) / f"c_still{ss}_s{seed}.mp4",
                     {"seed": seed, "prompt": prompt, "shot": sid, "still": str(src.relative_to(ROOT)), "frames": n,
                      "fps": CFG["models"]["ltx_fps"]}, a.dry_run)


def job_dial(a):
    sid = CFG["dial"]["shot"]
    seed = SEEDS[CFG["dial"]["seed_key"]]
    for st in CFG["dial"]["settings"]:
        slug = st["name"].replace(" ", "_")
        route_b(a, sid, st, seed, lambda s, slug=slug: OUT / "dial" / f"{sid}_{slug}_s{s}.mp4", "dial")


def job_prep(a):
    """The guide videos LTX loads: the depth frames as an MP4, and per dial weight the Follow's mask (alpha) lifted
    to the weight off her silhouette (1 on her). CPU (ffmpeg, numpy)."""
    from PIL import Image
    for sid in (a.shots or CFG["shots"]):
        sd = shot_dir(sid)
        a_, b_, n = window(sid)
        dd = sd / "guides" / "depth"
        miss = [f for f in range(a_, b_ + 1) if not (dd / f"{f:04d}.png").exists()]
        if miss:
            raise SystemExit(f"{sid}: {len(miss)} depth frames missing (first {miss[0]}): run blender/m4_shots.py")
        enc(dd, a_, sd / "guides" / "depth.mp4")
        if a.fps and a.fps != CFG["fps"]:
            enc(dd, a_, sd / "guides" / f"depth{fps_tag(a.fps)}.mp4", a.fps, window(sid, a.fps)[2])
        weights = sorted({s["others_weight"] for s in CFG["dial"]["settings"] + CFG.get("dial_v2", {}).get("settings", [])
                          if s.get("others_weight", 1.0) < 1.0})
        md = sd / "guides" / "mask"
        for w in weights:
            tmp = sd / "guides" / f"_mask_w{w:.2f}"
            tmp.mkdir(exist_ok=True)
            for f in range(a_, b_ + 1):
                al = np.asarray(Image.open(md / f"{f:04d}.png"))[..., 3].astype(np.float32) / 255
                v = np.maximum(al, w)
                Image.fromarray((v * 255 + 0.5).astype(np.uint8)).convert("RGB").save(tmp / f"{f:04d}.png")
            enc(tmp, a_, mask_video(sid, w))
            if a.fps and a.fps != CFG["fps"]:
                enc(tmp, a_, mask_video(sid, w, a.fps), a.fps, window(sid, a.fps)[2])
            shutil.rmtree(tmp)
        print(f"prep {sid}: depth.mp4 and {len(weights)} mask videos, {n} frames")


def enc(d, start, out, fps=None, n=None):
    """A PNG run as an MP4 at the timeline's rate, or resampled to `fps` (nearest frame) and cut to n frames."""
    vf = ["-vf", f"fps={fps}", "-frames:v", str(n)] if fps else []
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(CFG["fps"]), "-start_number", str(start),
                    "-i", str(d / "%04d.png"), *vf, "-c:v", "libx264", "-crf", "8", "-pix_fmt", "yuv444p", str(out)],
                   check=True)


def job_clone(a):
    """Dial v2's cloned-crowd keyframe: a FLUX.2 [dev] edit of the restyled S6.3 last keyframe (the different lead)
    where every dancer but her shares one ordinary face and joined hands blur together; her reference as image 2."""
    D2 = CFG["dial_v2"]
    sid = CFG["dial"]["shot"]
    src = keyframe_path(sid, "last", True)
    r0 = up(src, f"m4_{sid}_last_swap.png", a.dry_run)
    r1 = up(picked_ref(a.dry_run), "m4_follow_ref.png", a.dry_run)
    prompt = fill(D2["clone_prompt"], CFG["shots"][sid]["year"], lead_of(sid))
    seed = SEEDS["m4_frames"][0]
    g = flux_graph(prompt, seed, W, H, refs=[r0, r1], prefix=f"m4/{sid}_last_clone")
    take("clone", g, GEN / "frames" / f"{sid}_last_clone_s{seed}.png",
         {"seed": seed, "prompt": prompt, "shot": sid, "edit_of": str(src.relative_to(ROOT)), "refs": ["keyframe", "follow_ref"],
          "denoise": 1.0}, a.dry_run)


def job_dial2(a):
    """Dial v2 (config dial_v2): settings after 2015 (v1's take is copied), then the chained 2026 take."""
    D2 = CFG["dial_v2"]
    sid = CFG["dial"]["shot"]
    seed = SEEDS[CFG["dial"]["seed_key"]][0]
    out = ROOT / D2["out"]
    out.mkdir(parents=True, exist_ok=True)
    _, _, n = window(sid)
    sd = shot_dir(sid)
    first = up(keyframe_path(sid, "first", False), f"m4_{sid}_first.png", a.dry_run)
    guide = up(sd / "guides" / "depth.mp4", f"m4_{sid}_depth.mp4", a.dry_run)
    lasts = {"same": keyframe_path(sid, "last", False), "swap": keyframe_path(sid, "last", True),
             "clone": GEN / "frames" / f"{sid}_last_clone_s{SEEDS['m4_frames'][0]}.png"}
    files = {}
    for st in D2["settings"]:
        slug = st["name"].replace(" ", "_")
        dst = out / f"{sid}_{slug}_s{seed}.mp4"
        files[st["name"]] = dst
        if st.get("reuse_v1"):
            v1 = OUT / "dial" / f"{sid}_{slug}_s{seed}.mp4"
            if not a.dry_run and not dst.exists():
                shutil.copy2(v1, dst)
            print(f"dial2 {dst.name}: v1's take")
            continue
        if st.get("chained_from"):
            prev = files[st["chained_from"]]
            lastpng = out / f"{sid}_{st['chained_from'].replace(' ', '_')}_lastframe.png"
            if not a.dry_run:
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-sseof", "-0.1", "-i", str(prev), "-update", "1",
                                "-frames:v", "1", str(lastpng)], check=True)
            fi = up(lastpng, f"m4_{sid}_dial2_chain_first.png", a.dry_run)
            prompt = fill(CFG["video"][sid], CFG["shots"][sid]["year"], lead_of(sid)) + " " + D2["chained_prompt"]
            g = ltx_graph(prompt, seed, n, first=fi, first_strength=st["first_frame"], preprocess=True,
                          prefix=f"m4/{sid}_dial2")
            take("dial2", g, dst, {"seed": seed, "prompt": prompt, "shot": sid, "frames": n, "dial_v2": st,
                                   "first": str(lastpng.relative_to(ROOT)), "graph": "i2v, no guide"}, a.dry_run)
            continue
        mask = up(mask_video(sid, st["others_weight"]), f"m4_{sid}_mask_w{st['others_weight']:.2f}.mp4", a.dry_run)
        last = None
        if st["last"]:
            last = up(lasts[st["last"]], f"m4_{sid}_dial2_last_{st['last']}.png", a.dry_run)
        prompt = fill(CFG["video"][sid], CFG["shots"][sid]["year"], lead_of(sid)) + " " + (
            D2["melt_prompt"] if st["name"].startswith("2026") else dial_setting(st["name"])["prompt"])
        g = ltx_graph(prompt, seed, n, first=first, first_strength=st["first_frame"], guide=guide,
                      guide_strength=st["guide_strength"], mask=mask, last=last, last_strength=st["last_strength"],
                      ic_strength=st["ic_strength"], prefix=f"m4/{sid}_dial2")
        take("dial2", g, dst, {"seed": seed, "prompt": prompt, "shot": sid, "frames": n, "dial_v2": st,
                               "guide": "depth"}, a.dry_run)


# ---------------------------------------------------------------- staged artifacts (decisions 37)

VTAG = ""    # a staged version's inputs (--vtag v3: renders/m4/staged/<shot>_v3, keyframes <shot>_<which>_v3...)


def staged_dir(sid):
    return ROOT / CFG["staged"]["out"] / (sid + (f"_{VTAG}" if VTAG else ""))


def staged_key(sid, which, tag=""):
    return GEN / "staged" / f"{sid}_{which}{'_' + VTAG if VTAG else ''}{tag}_s{SEEDS['m4_staged'][0]}.png"


def job_sframes(a):
    """The staged keyframes: the staged Blender frames restyled as route (b)'s (v2 at the staged denoise), the people
    line saying the class is one man's face."""
    STG = CFG["staged"]
    refs = refs_for(a.dry_run)
    seed = SEEDS["m4_staged"][0]
    for sid in (a.shots or list(STG["shots"])):
        y = STG["shots"][sid]["year"]
        a_, b_ = CFG["shots"][sid]["window"]
        pairs = [(f"mid{int(x)}", int(x)) for x in a.frames_list.split(",")] if a.frames_list else \
            [("first", a_), ("last", b_)]
        for which, f in pairs:
            src = staged_dir(sid) / "final" / f"{f:04d}.png"
            r0 = up(src, f"m4_staged_{sid}_final_{f:04d}.png", a.dry_run)
            prompt = fill(CFG["frames"]["prompt"].replace("{people}", STG["clone_people"]), y, lead_of(sid))
            dmap = staged_dir(sid) / "masks" / f"dmap_{f:04d}.png"
            rm = up(dmap, f"m4_staged_{sid}_dmap_{f:04d}.png", a.dry_run) if (dmap.exists() or a.dry_run) else None
            g = flux_graph(prompt, seed, W, H, refs=refs, init=r0, denoise=STG["frames_denoise"], mask=rm,
                           prefix=f"m4/staged_{sid}_{which}")
            take("sframes", g, staged_key(sid, which),
                 {"seed": seed, "prompt": prompt, "shot": sid, "frame": f, "denoise": STG["frames_denoise"],
                  "init": str(src.relative_to(ROOT)), "refs": ["follow_ref", "follow_face"][:len(refs)],
                  "denoise_map": str(dmap.relative_to(ROOT)) if rm else None, "version": "v2"}, a.dry_run)


def job_sheads(a):
    """The fallback: the restyled staged keyframe's clone heads redrawn as one face (masked FLUX.2, the largest clone's
    face as image 1). Needs renders/m4/staged/<shot>/masks/heads_<frame>.png and <key>_donorface.png
    (scripts/m4/stage_masks.py; the face cropped by the agent)."""
    STG = CFG["staged"]
    seed = SEEDS["m4_staged"][0]
    for sid in (a.shots or list(STG["shots"])):
        a_, b_ = CFG["shots"][sid]["window"]
        for which, f in (("first", a_), ("last", b_)):
            key = staged_key(sid, which)
            k1 = staged_key(sid, "first")
            donor = k1.with_name(k1.stem + "_donorphoto.png")     # one face for both keyframes (job_sdonor)
            if not donor.exists() and not a.dry_run:
                donor = k1.with_name(k1.stem + "_donorface.png")
            mask = staged_dir(sid) / "masks" / f"heads_{f:04d}.png"
            r_init = up(key, f"m4_staged_{sid}_{which}_key.png", a.dry_run)
            r_face = up(donor, f"m4_staged_{sid}_{which}_donorface.png", a.dry_run)
            r_mask = up(mask, f"m4_staged_{sid}_heads_{f:04d}.png", a.dry_run)
            prompt = fill(STG["heads"]["prompt"], STG["shots"][sid]["year"], lead_of(sid))
            g = flux_graph(prompt, seed, W, H, refs=[r_face], init=r_init, denoise=STG["heads"]["denoise"],
                           mask=r_mask, prefix=f"m4/staged_{sid}_{which}_heads")
            take("sheads", g, staged_key(sid, which, "_heads"),
                 {"seed": seed, "prompt": prompt, "shot": sid, "frame": f, "denoise": STG["heads"]["denoise"],
                  "init": str(key.relative_to(ROOT)), "mask": str(mask.relative_to(ROOT)),
                  "refs": [str(donor.relative_to(ROOT))]}, a.dry_run)


def job_sdonor(a):
    """The head pass's reference made a photograph: the restyled clone face (stage_masks.py donor) redrawn at
    staged.donor_denoise with itself as reference, so the clones' one face gets real skin and hair."""
    STG = CFG["staged"]
    seed = SEEDS["m4_staged"][0]
    for sid in (a.shots or list(STG["shots"])):
        k1 = staged_key(sid, "first")
        src = k1.with_name(k1.stem + "_donorface.png")
        out = k1.with_name(k1.stem + "_donorphoto.png")
        r = up(src, f"m4_staged_{sid}_donorface{VTAG}.png", a.dry_run)
        from PIL import Image
        w, h = Image.open(src).size if src.exists() else (416, 512)
        w, h = 16 * round(w * 2 / 16), 16 * round(h * 2 / 16)
        g = flux_graph(STG["donor_prompt"], seed, w, h, refs=[r] if STG.get("donor_refs", True) else [], init=r,
                       denoise=STG["donor_denoise"],
                       prefix=f"m4/staged_{sid}_donorphoto")
        take("sdonor", g, out, {"seed": seed, "prompt": STG["donor_prompt"], "shot": sid, "init": str(src.relative_to(ROOT)),
                                "denoise": STG["donor_denoise"]}, a.dry_run)


def job_staged(a):
    """LTX-2.3 route (b) on the staged scene: 'held' and 'melt' per shot (config staged.settings)."""
    STG = CFG["staged"]
    seed = SEEDS["m4_staged"][0]
    keytag = a.keytag
    for sid in (a.shots or list(STG["shots"])):
        _, _, n = window(sid)
        sd = staged_dir(sid)
        first = up(staged_key(sid, "first", keytag), f"m4_staged_{sid}_first{keytag}.png", a.dry_run)
        last = up(staged_key(sid, "last", keytag), f"m4_staged_{sid}_last{keytag}.png", a.dry_run)
        gname = "pose" if a.guide == "pose" else "depth"
        guide = up(sd / "guides" / f"{gname}.mp4", f"m4_staged_{sid}_{gname}.mp4", a.dry_run)
        mids = []
        if a.mids:
            a0 = CFG["shots"][sid]["window"][0]
            for fm in STG["turn"]["mids"]:
                ms = STG["turn"].get("mid_sources", {}).get(str(fm), {"src": "restyle", "strength": STG["turn"]["mid_strength"]})
                src = sd / "final" / f"{fm:04d}.png" if ms["src"] == "blender" else staged_key(sid, f"mid{fm}")
                mids.append((up(src, f"m4_staged_{sid}_mid{fm}_{ms['src']}.png", a.dry_run), fm - a0, ms["strength"]))
        extra = ("_pose" if a.guide == "pose" else "") + ("_mids" if a.mids else "")
        for name in (a.only.split(",") if a.only else list(STG["settings"])):
            st = STG["settings"][name]
            mask = None
            if st["attn_others"] is not None:
                mask = up(sd / "guides" / f"attn_w{st['attn_others']:.2f}.mp4",
                          f"m4_staged_{sid}_attn_w{st['attn_others']:.2f}.mp4", a.dry_run)
            prompt = fill(CFG["video"][sid], STG["shots"][sid]["year"], lead_of(sid)) + " " + STG["video_line"][name]
            if a.otag:
                prompt += " " + STG["class_clothes"]
            g = ltx_graph(prompt, seed, n, first=first, first_strength=st["first_frame"], guide=guide,
                          guide_strength=st["guide_strength"], mask=mask, last=last, last_strength=st["last_strength"],
                          ic_strength=st["ic_strength"], prefix=f"m4/staged_{sid}_{name}", mids=mids)
            take("staged", g, sd / f"b_{name}{keytag}{a.otag}{extra}_s{seed}.mp4",
                 {"seed": seed, "prompt": prompt, "shot": sid, "frames": n, "setting": st, "keyframes": keytag or "restyle",
                  "guide": f"staged {gname}", "mids": [(m[1], m[2]) for m in mids]}, a.dry_run)


def job_graphs(a):
    """Every graph shape with placeholder inputs, for review and validation without the server."""
    API.mkdir(parents=True, exist_ok=True)
    st = dial_setting("2026 melt")
    shapes = {
        "flux_t2i": flux_graph("<prompt>", 41, 1152, 1728),
        "flux_t2i_refs": flux_graph("<prompt>", 41, W, H, refs=["<follow_ref>", "<follow_face>"]),
        "flux_restyle": flux_graph("<prompt>", 41, W, H, refs=["<render>", "<follow_ref>", "<follow_face>"],
                                   init="<render>", denoise=0.8),
        "ltx_ic_guide": ltx_graph("<prompt>", 41, 81, first="<first>", guide="<depth.mp4>", last="<last>"),
        "ltx_ic_guide_mask": ltx_graph("<prompt>", 41, 81, first="<first>", first_strength=st["first_frame"],
                                       guide="<depth.mp4>", guide_strength=st["guide_strength"], mask="<mask.mp4>",
                                       last="<last>", last_strength=st["last_frame"]),
        "ltx_i2v": ltx_graph("<prompt>", 41, 81, first="<still>", preprocess=True),
    }
    for k, g in shapes.items():
        validate(g, k)
        (API / f"{k}.api.json").write_text(json.dumps(g, indent=1))
        print(f"{k}: {len(g)} nodes, valid -> {(API / (k + '.api.json')).relative_to(ROOT)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job", choices=["graphs", "validate", "prep", "ref", "face", "frames", "stills", "b", "c", "dial",
                                    "clone", "dial2", "sframes", "sheads", "staged", "sdonor"])
    ap.add_argument("--shots", default="")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--fps", type=int, default=0, help="prep and b: the 24 fps comparison (guides resampled)")
    ap.add_argument("--first", type=int, default=0, help="b: only the first N of config/seeds.json m4_b")
    ap.add_argument("--only", default="", help="frames: only these keyframes, e.g. S2.2_first; staged: held,melt")
    ap.add_argument("--keytag", default="", help="staged: which keyframes ('' restyled, '_heads' the masked pass)")
    ap.add_argument("--vtag", default="", help="staged jobs: a staged version's inputs (v3)")
    ap.add_argument("--frames-list", default="", help="sframes: restyle these frames as mid keyframes (mid<frame>)")
    ap.add_argument("--guide", default="depth", choices=["depth", "pose"], help="staged: the IC-LoRA's guide")
    ap.add_argument("--mids", action="store_true", help="staged: add the turn test's mid keyframes (staged.turn)")
    ap.add_argument("--otag", default="", help="staged: the takes' name suffix (_v3: the class's clothes in the prompt)")
    a = ap.parse_args()
    global VTAG
    VTAG = a.vtag
    a.shots = [s for s in a.shots.split(",") if s]
    OUT.mkdir(parents=True, exist_ok=True)
    if a.job == "validate":
        for p in sorted(API.glob("*.api.json")):
            validate(json.loads(p.read_text()), p.name)
            print("valid", p.name)
        return
    {"graphs": job_graphs, "prep": job_prep, "ref": job_ref, "face": job_face, "frames": job_frames,
     "stills": job_stills, "b": job_b, "c": job_c, "dial": job_dial, "clone": job_clone, "dial2": job_dial2,
     "sframes": job_sframes, "sheads": job_sheads, "staged": job_staged,
     "sdonor": job_sdonor}[a.job](a)


if __name__ == "__main__":
    main()
