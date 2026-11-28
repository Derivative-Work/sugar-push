"""M4 look test, the review outputs (CPU: ffmpeg and PIL; config/m4_look.json):
- per shot, routes (a), (b) and (c) side by side (640x352 each), captioned, with the shot's own time in the draft
  (audio/track/sugar-push-draft.wav from the shot's first frame; the stand-ins' dance starts on a beat as the shot
  does) -> renders/m4/review/<shot>_routes.mp4;
- the dial: its four settings in a row (480x264 each), with the dial shot's audio -> renders/m4/review/dial.mp4;
- a contact sheet: the Follow's reference takes; per shot, three frames of each route; the dial at its middle frame
  -> review/m4_look.jpg (in git, as the M3 sheets).
- the M4 gate's reel (--gate, part G): the takes the human chooses on in year order, each with its draft audio and
  captions -> renders/m4/review/m4_gate.mp4, review/m4_gate.jpg.
A missing take shows as a grey panel named "missing". Usage: .venv/bin/python -I scripts/m4_review.py [--b-seed 41]
[--c-still 41] [--dry-run] [--gate] (--dry-run prints the ffmpeg commands and writes nothing)
"""
import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "config" / "m4_look.json").read_text())
SEEDS = json.loads((ROOT / "config" / "seeds.json").read_text())
OUT = ROOT / CFG["out"]
AUDIO = ROOT / "audio" / "track" / "sugar-push-draft.wav"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FPS = CFG["fps"]


def esc(t):
    return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace(",", "\\,")


def panel_inputs(src, n, start=None):
    """ffmpeg input args for a panel: a PNG sequence (dir), an MP4, or a grey 'missing' panel."""
    if src is None or not Path(src).exists():
        return ["-f", "lavfi", "-t", f"{n / FPS:.3f}", "-i", f"color=c=0x404040:s=1280x704:r={FPS}"], False
    if Path(src).is_dir():
        return ["-framerate", str(FPS), "-start_number", str(start), "-i", str(Path(src) / "%04d.png")], True
    return ["-i", str(src)], True


def side_by_side(panels, n, song_t0, out, w, h, dry):
    """panels: [(label, src, start)]; n frames; the draft from song_t0."""
    args, filt = [], []
    for i, (label, src, start) in enumerate(panels):
        a, ok = panel_inputs(src, n, start)
        args += a
        lab = label if ok else label + " (missing)"
        filt.append(f"[{i}:v]fps={FPS},scale={w}:{h},trim=end_frame={n},setpts=PTS-STARTPTS,"
                    f"drawtext=fontfile={FONT}:text='{esc(lab)}':x=10:y=8:fontsize={max(14, h // 22)}:"
                    f"fontcolor=white:box=1:boxcolor=black@0.55[p{i}]")
    k = len(panels)
    filt.append("".join(f"[p{i}]" for i in range(k)) + f"hstack=inputs={k}[v]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *args, "-ss", f"{song_t0:.3f}", "-t", f"{n / FPS:.3f}",
           "-i", str(AUDIO), "-filter_complex", ";".join(filt), "-map", "[v]", "-map", f"{k}:a",
           "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
           str(out)]
    if dry:
        print(" ".join(cmd))
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(cmd, check=True)
    print("->", out)


def dance_note(sid):
    """The stand-ins say so on every panel and sheet row (the lead's answer to question 1)."""
    si = CFG["shots"][sid]["stand_in"]
    if not si:
        return ""
    what = "sugar push (S4.1)" if si.get("shot") else "tuck turn"
    return f"  [dance: chorus 1's {what}, a stand-in]"


def routes(sid, b_seed, c_still, dry):
    S = CFG["shots"][sid]
    a, b = S["window"]
    n = S["song_frames"][1] - S["song_frames"][0]          # the shot's own length; the padding is trimmed
    sd = OUT / "shots" / sid
    panels = [(f"{sid} {S['year']}  (a) Blender final look{dance_note(sid)}", sd / "final", a),
              (f"(b) depth guide + IC-LoRA, seed {b_seed}", sd / f"b_s{b_seed}.mp4", None),
              (f"(c) image to video, still {c_still}", sd / f"c_still{c_still}_s{SEEDS['m4_c'][0]}.mp4", None)]
    side_by_side(panels, n, S["song"][0], OUT / "review" / f"{sid}_routes.mp4", 640, 352, dry)


def dial(dry):
    sid = CFG["dial"]["shot"]
    S = CFG["shots"][sid]
    n = S["song_frames"][1] - S["song_frames"][0]
    seed = SEEDS[CFG["dial"]["seed_key"]][0]
    panels = [(f"{st['name']}: guide {st['guide_strength']}, others {st['others_weight']}",
               OUT / "dial" / f"{sid}_{st['name'].replace(' ', '_')}_s{seed}.mp4", None)
              for st in CFG["dial"]["settings"]]
    side_by_side(panels, n, S["song"][0], OUT / "review" / "dial.mp4", 480, 264, dry)


def grab(src, k, start=None):
    """Frame k (0-based) of a take as a PIL image, or None."""
    from PIL import Image
    if src is None or not Path(src).exists():
        return None
    if Path(src).is_dir():
        p = Path(src) / f"{start + k:04d}.png"
        return Image.open(p).convert("RGB") if p.exists() else None
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(src), "-vf", f"select=eq(n\\,{k})", "-vframes", "1",
                        "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    if r.returncode or not r.stdout:
        return None
    import io
    return Image.open(io.BytesIO(r.stdout)).convert("RGB")


def sheet(b_seed, c_still, dry):
    from PIL import Image, ImageDraw, ImageFont
    tw, th = 320, 176
    f = ImageFont.truetype(FONT, 13)
    rows = []
    refs = sorted((ROOT / CFG["gen_out"] / "ref").glob("follow_ref_s*.png"))
    rows.append(("The Follow's reference takes (FLUX.2 [dev])", [(p.name, Image.open(p).convert("RGB")) for p in refs]))
    for sid, S in CFG["shots"].items():
        a, b = S["window"]
        n = S["song_frames"][1] - S["song_frames"][0]
        sd = OUT / "shots" / sid
        ks = [0, n // 2, n - 1]
        for lab, src, st in ((f"{sid} (a){dance_note(sid)}", sd / "final", a), (f"{sid} (b) s{b_seed}", sd / f"b_s{b_seed}.mp4", None),
                             (f"{sid} (c) still {c_still}", sd / f"c_still{c_still}_s{SEEDS['m4_c'][0]}.mp4", None)):
            rows.append((lab, [(f"frame {a + k}", grab(src, k, st)) for k in ks]))
    sid = CFG["dial"]["shot"]
    S = CFG["shots"][sid]
    mid = (S["song_frames"][1] - S["song_frames"][0]) // 2
    seed = SEEDS[CFG["dial"]["seed_key"]][0]
    rows.append(("Dial on " + sid + ", middle frame, the 2025 hall at every setting" + dance_note(sid), [
        (st["name"], grab(OUT / "dial" / f"{sid}_{st['name'].replace(' ', '_')}_s{seed}.mp4", mid))
        for st in CFG["dial"]["settings"]]))
    if dry:
        print("sheet rows:", [(r[0], sum(1 for _, im in r[1] if im is not None)) for r in rows])
        return
    cols = max(len(r[1]) for r in rows)
    im = Image.new("RGB", (tw * cols, (th + 20) * len(rows)), (20, 20, 20))
    d = ImageDraw.Draw(im)
    for r, (lab, cells) in enumerate(rows):
        y = r * (th + 20)
        d.text((6, y + 3), lab, fill=(235, 235, 235), font=f)
        for c, (cl, ci) in enumerate(cells):
            if ci is None:
                ci = Image.new("RGB", (tw, th), (64, 64, 64))
                cl += " (missing)"
            ci = ci.copy()
            ci.thumbnail((tw, th))
            im.paste(ci, (c * tw, y + 20))
            d.text((c * tw + 4, y + 20 + th - 16), cl, fill=(255, 255, 255), font=f)
    out = ROOT / "review" / "m4_look.jpg"
    im.save(out, quality=88)
    print("->", out.relative_to(ROOT))


def dial2(dry):
    """Dial v2 (config dial_v2): its settings in a row (384x212 each) with the dial shot's audio
    -> renders/m4/review/dial_v2.mp4; each setting at frames 10, 40 and 80 -> renders/m4/review/dial_v2_frames.jpg."""
    from PIL import Image, ImageDraw, ImageFont
    D2 = CFG["dial_v2"]
    sid = CFG["dial"]["shot"]
    S = CFG["shots"][sid]
    n = S["song_frames"][1] - S["song_frames"][0]
    seed = SEEDS[CFG["dial"]["seed_key"]][0]
    def lab(st):
        if st.get("chained_from"):
            return f"{st['name']}: i2v from {st['chained_from']}'s last frame (fallback)"
        if st.get("reuse_v1"):
            return f"{st['name']}: v1's take"
        return f"{st['name']}: guide {st['guide_strength']}, off her {st['others_weight']}, IC {st['ic_strength']}"
    panels = [(lab(st), ROOT / D2["out"] / f"{sid}_{st['name'].replace(' ', '_')}_s{seed}.mp4", None)
              for st in D2["settings"]]
    side_by_side(panels, n, S["song"][0], OUT / "review" / "dial_v2.mp4", 384, 212, dry)
    if dry:
        return
    f = ImageFont.truetype(FONT, 15)
    tw, th = 480, 264
    ks = [10, 40, 80]
    im = Image.new("RGB", (tw * len(ks) + 260, th * len(panels)), (20, 20, 20))
    d = ImageDraw.Draw(im)
    for r, (label, src, _) in enumerate(panels):
        d.multiline_text((8, r * th + 8), label.replace(": ", ":\n").replace(", ", ",\n"), fill=(235, 235, 235), font=f)
        for c, k in enumerate(ks):
            fr = grab(src, k)
            if fr is None:
                fr = Image.new("RGB", (tw, th), (64, 64, 64))
            im.paste(fr.resize((tw, th)), (260 + c * tw, r * th))
            d.text((260 + c * tw + 6, r * th + th - 20), f"frame {S['window'][0] + k}", fill=(255, 255, 255), font=f)
    im.save(OUT / "review" / "dial_v2_frames.jpg", quality=88)
    print("->", OUT / "review" / "dial_v2_frames.jpg")


def staged(dry):
    """The staged artifacts (decisions 37): S8.4 route (a) staged | model-only (b) | staged held | staged melt, with the
    draft audio -> renders/m4/review/S8.4_staged.mp4; dial v2's row plus the staged 2026 melt ->
    renders/m4/review/dial_v2_staged.mp4; a contact sheet with the clones' faces and the Follow's joined hands cropped
    -> renders/m4/review/staged_sheet.jpg (and review/m4_staged.jpg, in git)."""
    import sys as _s
    _s.path.insert(0, str(ROOT / "scripts" / "m4"))
    import stage_masks as SM
    from PIL import Image, ImageDraw, ImageFont
    STG = CFG["staged"]
    sd = ROOT / STG["out"]
    seed = SEEDS["m4_staged"][0]
    S = CFG["shots"]["S8.4"]
    n = S["song_frames"][1] - S["song_frames"][0]
    a0 = S["window"][0]
    p84 = [("S8.4 (a) staged, Blender", sd / "S8.4" / "final", a0),
           ("(b) model only, seed 41", OUT / "shots" / "S8.4" / "b_s41.mp4", None),
           ("(b) staged, held", sd / "S8.4" / f"b_held_s{seed}.mp4", None),
           ("(b) staged, melt", sd / "S8.4" / f"b_melt_s{seed}.mp4", None)]
    side_by_side(p84, n, S["song"][0], OUT / "review" / "S8.4_staged.mp4", 480, 264, dry)
    D2 = CFG["dial_v2"]
    sid = CFG["dial"]["shot"]
    S6 = CFG["shots"][sid]
    n6 = S6["song_frames"][1] - S6["song_frames"][0]
    ds = SEEDS[CFG["dial"]["seed_key"]][0]
    row = [(st["name"], ROOT / D2["out"] / f"{sid}_{st['name'].replace(' ', '_')}_s{ds}.mp4", None)
           for st in D2["settings"]]
    row.append(("2026 staged melt", sd / sid / f"b_melt_s{seed}.mp4", None))
    side_by_side(row, n6, S6["song"][0], OUT / "review" / "dial_v2_staged.mp4", 320, 176, dry)
    if dry:
        return
    f = ImageFont.truetype(FONT, 14)
    tw, th = 400, 220
    rows = []
    for shot in ("S8.4", "S6.3"):
        Sx = CFG["shots"][shot]
        nx = Sx["song_frames"][1] - Sx["song_frames"][0]
        ks = [0, nx // 2, nx - 1]
        srcs = [(f"{shot} (a) staged", sd / shot / "final", Sx["window"][0]),
                (f"{shot} (b) staged held", sd / shot / f"b_held_s{seed}.mp4", None),
                (f"{shot} (b) staged melt", sd / shot / f"b_melt_s{seed}.mp4", None)]
        if shot == "S8.4":
            srcs.insert(1, ("S8.4 (b) model only", OUT / "shots" / "S8.4" / "b_s41.mp4", None))
        for lab, src, st in srcs:
            rows.append((lab, [(f"frame {Sx['window'][0] + k}", grab(src, k, st)) for k in ks]))
        # crops: the clones' faces (the three biggest) and her joined hands, at the middle frame, from held and melt
        sh = SM.MC.shot_camera(shot)
        k = nx // 2
        crops = []
        for lab, src, st in srcs[-2:] + [srcs[0]]:
            im = grab(src, k, st)
            if im is None:
                continue
            for cx, cy, rx, ry, nm in SM.heads(sh, k)[:3]:
                crops.append((f"{lab.split(' ', 1)[1]}: {nm}", im.crop((int(cx - rx * 1.2), int(cy - ry * 1.2),
                                                                        int(cx + rx * 1.2), int(cy + ry * 1.2)))))
            hs = SM.joined_hands(sh, k)
            if hs:
                x, y, r = min(hs, key=lambda h: abs(h[0] - 640))
                crops.append((f"{lab.split(' ', 1)[1]}: hands", im.crop((int(x - 2.2 * r), int(y - 1.6 * r),
                                                                         int(x + 2.2 * r), int(y + 1.6 * r)))))
        rows.append((f"{shot} crops at frame {Sx['window'][0] + k}: the clones' faces and her joined hands", crops))
    cols = max(len(r[1]) for r in rows)
    cw = tw if cols <= 4 else 240
    chh = th if cols <= 4 else 200
    im = Image.new("RGB", (cw * cols, (chh + 20) * len(rows)), (20, 20, 20))
    d = ImageDraw.Draw(im)
    for r, (lab, cells) in enumerate(rows):
        y = r * (chh + 20)
        d.text((6, y + 3), lab, fill=(235, 235, 235), font=f)
        for c, (cl, ci) in enumerate(cells):
            if ci is None:
                ci = Image.new("RGB", (cw, chh), (64, 64, 64))
                cl += " (missing)"
            ci = ci.copy()
            ci.thumbnail((cw, chh))
            im.paste(ci, (c * cw, y + 20))
            d.text((c * cw + 4, y + 20 + chh - 16), cl, fill=(255, 255, 255), font=f)
    im.save(OUT / "review" / "staged_sheet.jpg", quality=88)
    im.save(ROOT / "review" / "m4_staged.jpg", quality=85)
    print("->", OUT / "review" / "staged_sheet.jpg", "and review/m4_staged.jpg")


def staged3(dry):
    """The staged artifacts' second pass (decisions 38): v2 beside v3 and the turn tests.
    -> renders/m4/review/S8.4_staged_v3.mp4 (model only | staged held v2 | v3: the fixed prompt with depth | with the
    pose guide | with depth and the mid-turn keyframes), S6.3_staged_v3.mp4 (held v2 | held v3 | melt v2 | melt v3),
    dial_v2_staged_v3.mp4 (dial v2, the staged melt v2 and v3), and staged_v3_crops.jpg / review/m4_staged_v3.jpg
    (the hands and the clones' faces, v2 against v3)."""
    import sys as _s
    _s.path.insert(0, str(ROOT / "scripts" / "m4"))
    import os as _os
    from PIL import Image, ImageDraw, ImageFont
    sd = ROOT / CFG["staged"]["out"]
    S = CFG["shots"]["S8.4"]
    n = S["song_frames"][1] - S["song_frames"][0]
    p84 = [("(b) model only, s41", OUT / "shots" / "S8.4" / "b_s41.mp4", None),
           ("staged held v2", sd / "S8.4" / "b_held_s41.mp4", None),
           ("v3: fixed prompt, depth", sd / "S8.4" / "b_held_v3_s41.mp4", None),
           ("v3: fixed prompt, pose guide", sd / "S8.4" / "b_held_v3_pose_s41.mp4", None),
           ("v3: depth + mid-turn keys", sd / "S8.4" / "b_held_v3_mids_s41.mp4", None)]
    side_by_side(p84, n, S["song"][0], OUT / "review" / "S8.4_staged_v3.mp4", 384, 212, dry)
    S6 = CFG["shots"]["S6.3"]
    n6 = S6["song_frames"][1] - S6["song_frames"][0]
    p63 = [("S6.3 staged held v2", sd / "S6.3" / "b_held_s41.mp4", None),
           ("held v3 (hands, heads, clothes)", sd / "S6.3_v3" / "b_held_heads_v3_s41.mp4", None),
           ("staged melt v2", sd / "S6.3" / "b_melt_s41.mp4", None),
           ("melt v3", sd / "S6.3_v3" / "b_melt_heads_v3_s41.mp4", None)]
    side_by_side(p63, n6, S6["song"][0], OUT / "review" / "S6.3_staged_v3.mp4", 480, 264, dry)
    D2 = CFG["dial_v2"]
    ds = SEEDS[CFG["dial"]["seed_key"]][0]
    row = [(st["name"], ROOT / D2["out"] / f"S6.3_{st['name'].replace(' ', '_')}_s{ds}.mp4", None) for st in D2["settings"]]
    row += [("staged melt v2", sd / "S6.3" / "b_melt_s41.mp4", None),
            ("staged melt v3", sd / "S6.3_v3" / "b_melt_heads_v3_s41.mp4", None)]
    side_by_side(row, n6, S6["song"][0], OUT / "review" / "dial_v2_staged_v3.mp4", 274, 150, dry)
    if dry:
        return
    _os.environ["STAGE_TAG"] = ""
    import stage_masks as SM
    sh = SM.MC.shot_camera("S6.3")
    f = ImageFont.truetype(FONT, 14)
    rows = []
    for k in (40, 79):
        srcs = [("held v2", sd / "S6.3" / "b_held_s41.mp4"), ("held v3", sd / "S6.3_v3" / "b_held_heads_v3_s41.mp4"),
                ("melt v2", sd / "S6.3" / "b_melt_s41.mp4"), ("melt v3", sd / "S6.3_v3" / "b_melt_heads_v3_s41.mp4")]
        ims = [(lab, grab(src, k)) for lab, src in srcs]
        hs = SM.joined_hands(sh, k)
        x, y, r = min(hs, key=lambda h: abs(h[0] - 700))
        hb = (int(x - 2.4 * r), int(y - 1.8 * r), int(x + 2.4 * r), int(y + 1.8 * r))
        rows.append((f"frame {S6['window'][0] + k}: her joined hands", [(lab, im.crop(hb)) for lab, im in ims if im]))
        heads = SM.heads(sh, k)[:3]
        cells = []
        for lab, im in ims:
            if im is None:
                continue
            for cx, cy, rx, ry, nm in heads:
                box = (max(0, int(cx - rx * 1.2)), max(0, int(cy - ry * 1.2)), int(cx + rx * 1.2), int(cy + ry * 1.2))
                cells.append((f"{lab}: {nm}", im.crop(box)))
        rows.append((f"frame {S6['window'][0] + k}: the clones' faces (the three biggest), v2 against v3", cells))
    cols = max(len(r[1]) for r in rows)
    cw, chh = 200, 200
    im = Image.new("RGB", (cw * cols, (chh + 20) * len(rows)), (20, 20, 20))
    d = ImageDraw.Draw(im)
    for r, (lab, cells) in enumerate(rows):
        y0 = r * (chh + 20)
        d.text((6, y0 + 3), lab, fill=(235, 235, 235), font=f)
        for c, (cl, ci) in enumerate(cells):
            ci = ci.copy()
            ci.thumbnail((cw, chh))
            im.paste(ci, (c * cw, y0 + 20))
            d.text((c * cw + 4, y0 + 20 + chh - 16), cl, fill=(255, 255, 255), font=f)
    im.save(OUT / "review" / "staged_v3_crops.jpg", quality=90)
    im.save(ROOT / "review" / "m4_staged_v3.jpg", quality=85)
    print("->", OUT / "review" / "staged_v3_crops.jpg", "and review/m4_staged_v3.jpg")


def gate_checks(seg_or_step):
    """The check lines for a gate segment (or a dial step): the hand check's verdict per take (renders/m4/checks/<take>.json)
    and the skin check's (renders/m4/checks/skin/summary.json, with config gate.skin_eye's verdict by eye)."""
    G = CFG["gate"]
    if "checks" in seg_or_step:
        return list(seg_or_step["checks"])
    hands = seg_or_step["hand"] if isinstance(seg_or_step["hand"], list) else [seg_or_step["hand"]]
    skins = seg_or_step["skin"] if isinstance(seg_or_step["skin"], list) else [seg_or_step["skin"]]
    hv = [json.loads((OUT / "checks" / f"{h}.json").read_text())["verdict"] for h in hands]
    if all(v == "agrees" for v in hv):
        hand = "hand check: passes"
    else:
        hand = seg_or_step.get("hand_fail") or "hand check: fails"
    SM = json.loads((OUT / "checks" / "skin" / "summary.json").read_text())
    nf = sum(len(SM[k]["flagged"]) for k in skins)
    nm = sum(SM[k]["faces_measured"] for k in skins)
    eye = [G["skin_eye"][k] for k in skins]
    fails = [w for e in eye if e["verdict"] == "fails" for w in e.get("who", [])]
    if fails:
        skin = "fails the skin check: " + ", ".join(fails)
    elif nf:
        skin = f"skin check: passes by eye ({nf} of {nm} faces flagged: {eye[0]['why']}; no skin tone changed)"
    else:
        skin = f"skin check: passes (none flagged of {nm} faces)"
    return [hand, skin]


def gate_segment(lines, checks, panels, n, t0, out, floor_note, dry):
    """One reel segment at 1280x704: one panel full frame, or two side by side at 640x352 in the middle band; the
    captions (shot and year, route and settings) at the top, the checks and the floor at the bottom; the draft audio
    from t0 for n frames."""
    args, filt = [], []
    k = len(panels)
    for i, (src, start, label) in enumerate(panels):
        a, ok = panel_inputs(ROOT / src if not Path(src).is_absolute() else src, n, start)
        args += a
        if k == 1:
            filt.append(f"[{i}:v]fps={FPS},scale=1280:704,trim=end_frame={n},setpts=PTS-STARTPTS[p{i}]")
        else:
            filt.append(f"[{i}:v]fps={FPS},scale=640:352,trim=end_frame={n},setpts=PTS-STARTPTS,"
                        f"drawtext=fontfile={FONT}:expansion=none:text='{esc(label)}':x=8:y=6:fontsize=16:"
                        f"fontcolor=white:box=1:boxcolor=black@0.55[p{i}]")
    if k == 1:
        filt.append("[p0]copy[base]")
    else:
        filt.append(f"color=c=black:s=1280x704:r={FPS}:d={n / FPS:.3f}[bg];[p0][p1]hstack=inputs=2[row];"
                    "[bg][row]overlay=0:176:shortest=1[base]")
    dt = []
    y = 10
    for j, t in enumerate(lines):
        fs = 24 if j == 0 else 18
        dt.append(f"drawtext=fontfile={FONT}:expansion=none:text='{esc(t)}':x=14:y={y}:fontsize={fs}:fontcolor=white:"
                  f"box=1:boxcolor=black@0.6:boxborderw=5")
        y += fs + 14
    bottom = list(checks) + ([CFG["gate"]["floor_note"]] if floor_note else [])
    y = 704 - 14 - len(bottom) * 32
    for t in bottom:
        col = "0xff8080" if t.startswith("fails") or "fails" in t.split(":")[0] or t.startswith("hand check: fails") else "white"
        dt.append(f"drawtext=fontfile={FONT}:expansion=none:text='{esc(t)}':x=14:y={y}:fontsize=18:fontcolor={col}:"
                  f"box=1:boxcolor=black@0.6:boxborderw=5")
        y += 32
    filt.append("[base]" + ",".join(dt) + "[v]")
    # exactly n frames and n / FPS of audio (sample-exact), so the parts join without drift
    filt.append(f"[{k}:a]atrim=duration={n / FPS:.6f},asetpts=PTS-STARTPTS[a]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *args, "-ss", f"{t0:.3f}", "-i", str(AUDIO),
           "-filter_complex", ";".join(filt), "-map", "[v]", "-map", "[a]", "-frames:v", str(n), "-c:v", "libx264",
           "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
           str(out)]
    if dry:
        print(" ".join(cmd))
        return
    subprocess.run(cmd, check=True)


def grab_at(src, k):
    """Frame k of a video by seeking to its time (the concatenated reel: select's frame count misreads it)."""
    import io
    from PIL import Image
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{(k + 0.5) / FPS:.4f}", "-i", str(src), "-frames:v", "1",
                        "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    return Image.open(io.BytesIO(r.stdout)).convert("RGB") if r.returncode == 0 and r.stdout else None


def gate(dry):
    """Part G (decisions 66): the M4 gate's reel, one video in year order (config gate.segments): a title card, then
    S1.2's stand-in, S2.2's routes (a) | (b), S6.3 route (b), dial v2's four steps one after another, S6.3 staged v3
    held | melt and S8.4 T3, each with its shot's draft audio and its captions (the route and settings, the hand and
    skin checks, the 7-couple floor note) -> renders/m4/review/m4_gate.mp4; three frames of each segment (one per dial
    step) -> review/m4_gate.jpg."""
    from PIL import Image, ImageDraw, ImageFont
    G = CFG["gate"]
    tmp = OUT / "review" / "gate_parts"
    tmp.mkdir(parents=True, exist_ok=True)
    parts, marks = [], []          # marks: (label, first frame in the reel, n) for the sheet
    tn = int(round(G["title_s"] * FPS))
    title = tmp / "00_title.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=c=black:s=1280x704:r={FPS}:d={G['title_s']}",
           "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex",
           f"[0:v]drawtext=fontfile={FONT}:expansion=none:text='{esc(G['title'])}':x=(w-tw)/2:y=(h-th)/2:fontsize=44:"
           f"fontcolor=white[v];[1:a]atrim=duration={tn / FPS:.6f}[a]", "-map", "[v]", "-map", "[a]", "-frames:v", str(tn),
           "-c:v", "libx264", "-crf", "18",
           "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", str(title)]
    if dry:
        print(" ".join(cmd))
    else:
        subprocess.run(cmd, check=True)
    parts.append(title)
    pos = tn
    take_f_win = json.loads((ROOT / "renders" / "m4" / "crowd" / "take_f" / "layout.json").read_text())["window"]
    for i, sg in enumerate(G["segments"], 1):
        if sg["id"] == "S1.2":
            n, t0 = len(take_f_win["chorus"]), take_f_win["s0"] / FPS
        else:
            S = CFG["shots"][sg["shot"]]
            n, t0 = S["song_frames"][1] - S["song_frames"][0], S["song"][0]
        start = (lambda src: CFG["shots"][sg["shot"]]["window"][0] if (ROOT / src).is_dir() else None)
        if sg["kind"] == "sequence":
            for j, stp in enumerate(sg["steps"], 1):
                out = tmp / f"{i:02d}_{sg['id']}_{j}.mp4"
                gate_segment(stp["lines"], gate_checks(stp), [(stp["src"], None, "")], n, t0, out, True, dry)
                parts.append(out)
                marks.append((stp["lines"][0], pos, n))
                pos += n
            continue
        out = tmp / f"{i:02d}_{sg['id']}.mp4"
        panels = [(src, start(src), lab) for src, lab in sg["panels"]]
        gate_segment(sg["lines"], gate_checks(sg), panels, n, t0, out, sg.get("floor_note", True), dry)
        parts.append(out)
        marks.append((sg["lines"][0], pos, n))
        pos += n
    lst = tmp / "list.txt"
    reel = OUT / "review" / "m4_gate.mp4"
    if dry:
        print("concat", [p.name for p in parts], "->", reel)
        return
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                    "-movflags", "+faststart", str(reel)], check=True)
    print("->", reel.relative_to(ROOT), f"{pos} frames, {pos / FPS:.2f} s")
    # the contact sheet: three frames of each segment (first, middle, last; one per dial step, its middle)
    f = ImageFont.truetype(FONT, 15)
    tw, th = 480, 264
    rows, dial = [], []
    for lab, p0, n in marks:
        if "dial v2" in lab:
            dial.append((lab.split(": ", 1)[1], p0 + n // 2))
            continue
        rows.append((lab, [(f"reel frame {p0 + k}", p0 + k) for k in (0, n // 2, n - 1)]))
    if dial:
        di = next(i for i, (lab, _) in enumerate(rows) if lab.startswith("S6.3, 2025: route (b)")) + 1
        rows.insert(di, ("S6.3, dial v2: each step at its middle frame", dial))
    cols = max(len(r[1]) for r in rows)
    im = Image.new("RGB", (tw * cols, (th + 22) * len(rows)), (20, 20, 20))
    d = ImageDraw.Draw(im)
    for r, (lab, cells) in enumerate(rows):
        y = r * (th + 22)
        d.text((6, y + 3), lab, fill=(235, 235, 235), font=f)
        for c, (cl, k) in enumerate(cells):
            fr = grab_at(reel, k)
            if fr is None:
                continue
            im.paste(fr.resize((tw, th), Image.LANCZOS), (c * tw, y + 22))
            d.text((c * tw + tw - 150, y + 24), cl, fill=(255, 225, 120), font=f)
    out = ROOT / "review" / "m4_gate.jpg"
    im.save(out, quality=86)
    print("->", out.relative_to(ROOT), f"{out.stat().st_size / 1e6:.2f} MB")


def refs_sheet(path):
    """The Follow's reference takes side by side at 384x576, each with its seed, for the pick
    -> renders/m4/review/follow_refs.jpg."""
    from PIL import Image, ImageDraw, ImageFont
    refs = sorted((ROOT / CFG["gen_out"] / "ref").glob("follow_ref_s*.png"))
    f = ImageFont.truetype(FONT, 18)
    tw, th = 384, 576
    im = Image.new("RGB", (tw * max(1, len(refs)), th + 28), (20, 20, 20))
    d = ImageDraw.Draw(im)
    for i, p in enumerate(refs):
        r = Image.open(p).convert("RGB").resize((tw, th))
        im.paste(r, (i * tw, 28))
        d.text((i * tw + 8, 4), p.stem.replace("follow_ref_", "seed "), fill=(235, 235, 235), font=f)
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, quality=90)
    print("->", path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--b-seed", type=int, default=SEEDS["m4_b"][0])
    ap.add_argument("--c-still", type=int, default=SEEDS["m4_stills"][0])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--refs", action="store_true", help="only the reference takes' sheet")
    ap.add_argument("--dial2", action="store_true", help="only dial v2's row and frames")
    ap.add_argument("--staged", action="store_true", help="only the staged artifacts' review (decisions 37)")
    ap.add_argument("--staged3", action="store_true", help="only the staged second pass's review (decisions 38)")
    ap.add_argument("--gate", action="store_true", help="only the M4 gate's reel and its sheet (part G, decisions 66)")
    ap.add_argument("--no-check", action="store_true", help="skip the hand and facing check (scripts/m4/hand_check.py)")
    a = ap.parse_args()
    if not a.no_check and not a.dry_run and not a.refs:
        # the standing check (the human's "the used hand is the same"): every route (b) take against the rig's hands
        # and facing, before any review; takes already checked (CSV newer than the take) are read back, not rerun
        import sys as _s
        _s.path.insert(0, str(ROOT / "scripts" / "m4"))
        import hand_check
        hand_check.run(quiet=False)
    if a.gate:
        gate(a.dry_run)
        return
    if a.staged3:
        staged3(a.dry_run)
        return
    if a.staged:
        staged(a.dry_run)
        return
    if a.dial2:
        dial2(a.dry_run)
        return
    if a.refs:
        refs_sheet(OUT / "review" / "follow_refs.jpg")
        return
    for sid in CFG["shots"]:
        routes(sid, a.b_seed, a.c_still, a.dry_run)
    dial(a.dry_run)
    sheet(a.b_seed, a.c_still, a.dry_run)


if __name__ == "__main__":
    main()
