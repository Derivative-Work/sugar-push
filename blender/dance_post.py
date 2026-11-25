"""M3 dance rig, part 3 (the repo's .venv, not Blender): OpenPose-style pose guides from the rigs' joints, the MP4
previews with sound, and the contact sheets. Reads what blender/dance.py wrote to renders/m3/dance/<span>/.

- pose: every person's joints (COCO-18 body, six foot points, 21 per hand; blender/dance_body.py keypoints) through
  the floor-level camera, drawn as controlnet_aux's OpenPose renderer draws them (limbs as ellipses at 0.6 of the
  standard OpenPose/COCO-18 colours, joints as radius-4 dots; hands with the hue-ramp edges and blue dots; feet in
  OpenPose BODY_25's foot colours), black background, the farthest person first. People hidden from the side
  camera (the cleared foreground lane) are left out, as in the depth guide.
  -> renders/m3/dance/<span>/guides/pose/<frame>.png
- mp4: preview panels side by side with a caption bar (span, bar.beat, the dancers' count, the main couple's
  pattern and count), the review audio (config/timing.json review_audio) for the span plus a click on every count 1
  -> renders/m3/dance/previews/m3_dance_<span>_<panels>.mp4
- rec: the Follow's face through the side camera at 1920x1080 per frame, for the overlay kit's REC dot
  -> renders/m3/dance/<span>/rec_track_side.json
- sheet: review/m3_dance.jpg, the main couple at counts 1-6 of one sugar push and one side pass, side and overhead
  views; review/m3_dance_rotation.jpg (the first rotation from above), review/m3_dance_class.jpg (the class line in
  chorus 1), review/m3_dance_guides.jpg (depth and pose guide samples), review/m3_dance_patterns.jpg (the new
  patterns on their counts: tuck turn, whip, extended side pass, a tuck into a side pass).
- conn: review/m3_dance_v2_connection.png, the main couple's partner distance against its rest and the spring force,
  counts marked (part of verse 1 and chorus 1).
- timing: review/m3_dance_v2_timing.png, every step's landing against its count (ms), leads and follows, all spans.
- ballroom: review/m3_dance_ballroom.jpg, the API test in the ballroom (three views).
- signals: review/m3_dance_signals.png, one tuck turn (chorus 1, beat 84) and one underarm pass (verse 1, beat 20)
  of the main couple, measured on the solved joints, with each cue's readable time (blender/dance_audit.py
  readable()): his left wrist against her shoulders and head, the joined hand drawn across (the tuck) or his pelvis
  out of the slot, his frame's rotation, her shoulders' and hips' wind-up, her turning rate; and the underarm pass
  from above (her head's path, his arm at a few counts); round 17 (renders/m3/dance_round17/) against this round.
- versus: renders/m3/dance/previews/m3_dance_v1_v2_chorus1_side.mp4, chorus 1's first sugar pushes from the side
  camera, the first pass (renders/m3/dance_v1_previews/) beside the second.
Usage: .venv/bin/python -I blender/dance_post.py pose|mp4|sheet|rec|conn|timing|versus|signals [--span chorus1]
  [--panels side,overhead]
"""
import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import cv2
import matplotlib.colors
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "renders" / "m3" / "dance"

LIMBS = [[2, 3], [2, 6], [3, 4], [4, 5], [6, 7], [7, 8], [2, 9], [9, 10], [10, 11], [2, 12], [12, 13], [13, 14],
         [2, 1], [1, 15], [15, 17], [1, 16], [16, 18]]
COLORS = [[255, 0, 0], [255, 85, 0], [255, 170, 0], [255, 255, 0], [170, 255, 0], [85, 255, 0], [0, 255, 0],
          [0, 255, 85], [0, 255, 170], [0, 255, 255], [0, 170, 255], [0, 85, 255], [0, 0, 255], [85, 0, 255],
          [170, 0, 255], [255, 0, 255], [255, 0, 170], [255, 0, 85]]
HAND_EDGES = [[0, 1], [1, 2], [2, 3], [3, 4], [0, 5], [5, 6], [6, 7], [7, 8], [0, 9], [9, 10], [10, 11], [11, 12],
              [0, 13], [13, 14], [14, 15], [15, 16], [0, 17], [17, 18], [18, 19], [19, 20]]
# feet (BODY_25: LBigToe, LSmallToe, LHeel from LAnkle; the same on the right), OpenPose's foot colours
FOOT_LIMBS = [(13, 18, (0, 0, 255)), (18, 19, (0, 0, 255)), (13, 20, (0, 0, 255)),
              (10, 21, (0, 255, 255)), (21, 22, (0, 255, 255)), (10, 23, (0, 255, 255))]


def project(P, Mw, lens, sw, size):
    """World points (n x 3) to pixels through a Blender camera (sensor fit: width). Returns (n x 2, depth n)."""
    W, H = size
    Mi = np.linalg.inv(Mw)
    pc = P @ Mi[:3, :3].T + Mi[:3, 3]
    z = -pc[:, 2]
    f = lens / sw * W
    with np.errstate(divide="ignore", invalid="ignore"):
        x = W / 2 + f * pc[:, 0] / z
        y = H / 2 - f * pc[:, 1] / z
    return np.stack([x, y], 1), z


def ellipse_limb(canvas, a, b, color, stickwidth=4):
    X = np.array([a[1], b[1]])
    Y = np.array([a[0], b[0]])
    mX, mY = X.mean(), Y.mean()
    length = math.hypot(X[0] - X[1], Y[0] - Y[1])
    angle = math.degrees(math.atan2(X[0] - X[1], Y[0] - Y[1]))
    poly = cv2.ellipse2Poly((int(mY), int(mX)), (int(length / 2), stickwidth), int(angle), 0, 360, 1)
    cv2.fillConvexPoly(canvas, poly, [int(c * 0.6) for c in color])


def draw_person(canvas, pts, ok, hands=True, feet=True):
    """pts: 66 x 2 pixels (18 body, 6 feet, 21 left hand, 21 right hand); ok: visible mask."""
    H, W = canvas.shape[:2]
    inside = ok & (pts[:, 0] > -W) & (pts[:, 0] < 2 * W) & (pts[:, 1] > -H) & (pts[:, 1] < 2 * H)
    for (i, j), col in zip(LIMBS, COLORS):
        i, j = i - 1, j - 1
        if inside[i] and inside[j]:
            ellipse_limb(canvas, pts[i], pts[j], col)
    if feet:
        for i, j, col in FOOT_LIMBS:
            if inside[i] and inside[j]:
                ellipse_limb(canvas, pts[i], pts[j], col, 3)
    for i in range(18):
        if inside[i]:
            cv2.circle(canvas, (int(pts[i, 0]), int(pts[i, 1])), 4, COLORS[i], thickness=-1)
    if feet:
        for i, col in zip(range(18, 24), [(0, 0, 255)] * 3 + [(0, 255, 255)] * 3):
            if inside[i]:
                cv2.circle(canvas, (int(pts[i, 0]), int(pts[i, 1])), 3, col, thickness=-1)
    if hands:
        for h0 in (24, 45):
            hp, hk = pts[h0:h0 + 21], inside[h0:h0 + 21]
            for ie, (a, b) in enumerate(HAND_EDGES):
                if hk[a] and hk[b]:
                    col = matplotlib.colors.hsv_to_rgb([ie / float(len(HAND_EDGES)), 1.0, 1.0]) * 255
                    cv2.line(canvas, (int(hp[a, 0]), int(hp[a, 1])), (int(hp[b, 0]), int(hp[b, 1])),
                             [float(c) for c in col], thickness=2)
            for k in range(21):
                if hk[k]:
                    cv2.circle(canvas, (int(hp[k, 0]), int(hp[k, 1])), 3, (0, 0, 255), thickness=-1)


def cmd_pose(a):
    d = OUT / a.span
    J = np.load(d / "joints.npz")
    C = np.load(d / f"camera_{a.cam}_guide.npz")
    hidden = set(json.loads((d / "cameras_hidden.json").read_text())[a.cam])
    names = [str(n) for n in J["names"]]
    frames = list(J["frames"])
    size = tuple(int(x) for x in C["size"])
    od = d / "guides" / "pose"
    od.mkdir(parents=True, exist_ok=True)
    for i, f in enumerate(frames):
        canvas = np.zeros((size[1], size[0], 3), np.uint8)
        Mw, lens, sw = C["matrix_world"][i], float(C["lens"]), float(C["sensor_width"])
        people = []
        for n in names:
            if n in hidden:
                continue
            P = J[f"kp_{n}"][i].astype(np.float64)
            px, z = project(P, Mw, lens, sw, size)
            ok = z > 0.2
            if not ok[:18].any():
                continue
            people.append((float(np.median(z[ok])), px, ok))
        for _, px, ok in sorted(people, key=lambda x: -x[0]):
            draw_person(canvas, px, ok)
        Image.fromarray(canvas).save(od / f"{f:04d}.png")
    print("pose", a.span, len(frames), "frames ->", od)


# ---------------------------------------------------------------- MP4 previews

def font(sz):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/TTF/DejaVuSans.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def audio_segment(t0, t1, path):
    tm = json.loads((ROOT / "timing" / "timing_map.json").read_text())
    cfg = json.loads((ROOT / "config" / "timing.json").read_text())
    x, sr = sf.read(ROOT / cfg["review_audio"], always_2d=True)
    seg = x[int(round(t0 * sr)):int(round(t1 * sr))].copy()
    n = int(0.03 * sr)
    env = np.exp(-np.arange(n) / (0.006 * sr))
    B = tm["beats"]
    for t, c in zip(B["beats"], B["count8"]):
        if c != 1 or not (t0 <= t < t1):
            continue
        i = int(round((t - t0) * sr))
        if i + n < len(seg):
            seg[i:i + n] += (0.25 * env * np.sin(2 * np.pi * 1760 * np.arange(n) / sr))[:, None]
    seg *= min(1.0, 0.999 / max(np.abs(seg).max(), 1e-9))
    sf.write(path, seg, sr, subtype="PCM_24")


def cmd_mp4(a):
    d = OUT / a.span
    L = json.loads((d / "labels.json").read_text())
    panels = a.panels.split(",")
    frames = L["frames"]
    tmp = d / "mp4_frames"
    tmp.mkdir(exist_ok=True)
    f1, f2 = font(18), font(13)
    for i, f in enumerate(frames):
        ims = [Image.open(d / "preview" / p / f"{f:04d}.png").convert("RGB") for p in panels]
        W, H = ims[0].size
        canvas = Image.new("RGB", (W * len(ims), H + 34), (16, 17, 20))
        for k, im in enumerate(ims):
            canvas.paste(im, (k * W, 34))
        dr = ImageDraw.Draw(canvas)
        lab = L["rows"][i]
        dr.text((10, 7), f"{a.span}  bar {lab['bar']}.{lab['beat']}  count {lab['count8']}", font=f1,
                fill=(255, 255, 255))
        dr.text((330, 9), lab["main"], font=f1, fill=(255, 210, 120))
        for k, p in enumerate(panels):
            dr.text((k * W + 8, 40), p, font=f2, fill=(230, 230, 230))
        dr.text((W * len(ims) - 120, 9), f"{f / 30:7.2f} s  f{f}", font=f2, fill=(180, 180, 180))
        canvas.save(tmp / f"{i:05d}.png")
    wav = d / "audio.wav"
    audio_segment(frames[0] / 30, (frames[-1] + 1) / 30, wav)
    od = OUT / "previews"
    od.mkdir(parents=True, exist_ok=True)
    mp = od / f"m3_dance_{a.span}_{'_'.join(panels)}.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-i", str(tmp / "%05d.png"), "-i", str(wav),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    "-b:a", "160k", "-shortest", str(mp)], check=True)
    for p in tmp.glob("*.png"):
        p.unlink()
    tmp.rmdir()
    print("mp4", mp)


# ---------------------------------------------------------------- contact sheets

def crop_box(img_w, img_h, cx, cy, w, h):
    x0 = int(max(0, min(img_w - w, cx - w / 2)))
    y0 = int(max(0, min(img_h - h, cy - h / 2)))
    return (x0, y0, x0 + w, y0 + h)


def count_frames(span, beat0, labels):
    """Frames of counts 1-6 of the pattern starting at beat0 (the frame nearest each count's beat time)."""
    tm = json.loads((ROOT / "timing" / "timing_map.json").read_text())
    B = tm["beats"]["beats"]
    return [int(round(B[beat0 + k] * 30)) for k in range(6)]


def label_bar(sheet, text, y, f):
    ImageDraw.Draw(sheet).text((10, y), text, font=f, fill=(255, 255, 255))


def cmd_sheet(a):
    fbig, fsm = font(22), font(16)
    # main sheet: SP (chorus 1, beat 72) and the side pass (beat 66, the first rotation span's pre-chorus)
    rows = [("chorus1", 72, "side", "Sugar push, chorus 1 bar 19 (Follow and Lead 2): side"),
            ("chorus1", 72, "overhead", "Sugar push: overhead"),
            ("rotation1", 66, "side", "Left side pass, bar 17.3 (Follow and Lead 2): side"),
            ("rotation1", 66, "overhead", "Left side pass: overhead")]
    cw, ch = 400, 300
    head = 34
    sheet = Image.new("RGB", (cw * 6, (ch + head) * len(rows) + 40), (16, 17, 20))
    label_bar(sheet, "M3 dance rig, second pass: the main couple on the counts (1-6) of one sugar push (the stretch on "
                     "1, the compression on 4) and one left side pass (Eevee grey-box, 640x360 renders cropped)", 8, fbig)
    words = {72: ["1", "2", "3 sugar", "4 push", "5 anchor", "6"], 66: ["1", "2", "3", "4", "5 anchor", "6"]}
    for r, (span, b0, cam, title) in enumerate(rows):
        d = OUT / span
        L = json.loads((d / "labels.json").read_text())
        fr = count_frames(span, b0, L)
        y0 = 40 + r * (ch + head)
        label_bar(sheet, title, y0 + 6, fsm)
        track = {row["frame"]: row for row in L["rows"]}
        for k, f in enumerate(fr):
            im = Image.open(d / "stills" / cam / f"{f:04d}.png").convert("RGB")
            W, H = im.size
            px = track[f]["px_" + cam] if ("px_" + cam) in track[f] else (W / 2, H / 2)
            box = crop_box(W, H, px[0], px[1] - (20 if cam == "side" else 0), cw, ch)
            cell = im.crop(box)
            sheet.paste(cell, (k * cw, y0 + head))
            ImageDraw.Draw(sheet).text((k * cw + 8, y0 + head + 6), f"count {words[b0][k]}  ({f / 30:.2f} s)",
                                       font=fsm, fill=(255, 230, 120))
    p = ROOT / "review" / "m3_dance.jpg"
    sheet.save(p, quality=86)
    print("sheet", p, p.stat().st_size)
    # the rotation, from above: every 2 beats from the release
    d = OUT / "rotation1"
    L = json.loads((d / "labels.json").read_text())
    tm = json.loads((ROOT / "timing" / "timing_map.json").read_text())
    B = tm["beats"]["beats"]
    beats = [54, 55, 56, 57, 58, 60, 62, 64, 66, 68, 70, 71]
    fr = [int(round(B[b] * 30)) for b in beats]
    fr = [f for f in fr if (d / "preview" / "wide" / f"{f:04d}.png").exists()]
    ims = [Image.open(d / "preview" / "wide" / f"{f:04d}.png").convert("RGB") for f in fr]
    if ims:
        W, H = ims[0].size
        cols = 4
        rows_n = (len(ims) + cols - 1) // cols
        sh = Image.new("RGB", (W * cols, H * rows_n + 40), (16, 17, 20))
        label_bar(sh, "First rotation (bars 14.3-19.1), wide from the -Y/+X corner: the instructor's hand up on "
                      "'Rotate'; every follow walks one lane toward -Y on the beat, the -Y end follow walks round", 8, fsm)
        lab = {row["frame"]: row for row in L["rows"]}
        for i, (f, im) in enumerate(zip(fr, ims)):
            sh.paste(im, ((i % cols) * W, 40 + (i // cols) * H))
            r = lab.get(f, {})
            ImageDraw.Draw(sh).text(((i % cols) * W + 8, 40 + (i // cols) * H + 6),
                                    f"{f / 30:.2f} s  bar {r.get('bar')}.{r.get('beat')}", font=fsm,
                                    fill=(255, 230, 120))
        sh = sh.resize((sh.width * 3 // 4, sh.height * 3 // 4))
        p = ROOT / "review" / "m3_dance_rotation.jpg"
        sh.save(p, quality=85)
        print("sheet", p, p.stat().st_size)
    # the class line in chorus 1: wide and from above, on each count 1 and 4
    d = OUT / "chorus1"
    L = json.loads((d / "labels.json").read_text())
    beats = [72, 75, 78, 81, 84, 87, 90, 93]
    fr = [int(round(B[b] * 30)) for b in beats]
    cells = []
    for f in fr:
        for cam in ("wide", "line"):
            p = d / "preview" / cam / f"{f:04d}.png"
            if p.exists():
                cells.append((f, cam, Image.open(p).convert("RGB")))
    if cells:
        W, H = cells[0][2].size
        cols = 4
        rows_n = (len(cells) + cols - 1) // cols
        sh = Image.new("RGB", (W * cols, H * rows_n + 40), (16, 17, 20))
        label_bar(sh, "Chorus 1 (bars 19-24): the class line, wide from the -Y/+X corner and from above; couples "
                      "phase-offset, different patterns; the -Y end follow joins her lead at bar 21", 8, fsm)
        lab = {row["frame"]: row for row in L["rows"]}
        for i, (f, cam, im) in enumerate(cells):
            sh.paste(im, ((i % cols) * W, 40 + (i // cols) * H))
            r = lab.get(f, {})
            ImageDraw.Draw(sh).text(((i % cols) * W + 8, 40 + (i // cols) * H + 6),
                                    f"{cam}  {f / 30:.2f} s  bar {r.get('bar')}.{r.get('beat')}", font=fsm,
                                    fill=(255, 230, 120))
        sh = sh.resize((sh.width * 3 // 4, sh.height * 3 // 4))
        p = ROOT / "review" / "m3_dance_class.jpg"
        sh.save(p, quality=85)
        print("sheet", p, p.stat().st_size)
    # guides: depth and pose for a few frames of each span
    cells = []
    for span, beats in (("rotation1", [56, 62, 68]), ("chorus1", [72, 74, 76])):
        d = OUT / span
        for b in beats:
            f = int(round(B[b] * 30))
            row = []
            for kind in ("depth", "pose"):
                p = d / "guides" / kind / f"{f:04d}.png"
                if p.exists():
                    row.append(Image.open(p).convert("RGB"))
            if len(row) == 2:
                cells.append((span, f, row))
    if cells:
        W, H = 640, 352
        sh = Image.new("RGB", (W * 2 * 3, H * 2 + 40), (16, 17, 20))
        label_bar(sh, "Guides from the floor-level camera (1280x704, shown at half size): depth (mist, near bright) "
                      "and OpenPose-style joints (COCO-18 colours, hands and feet)", 8, fsm)
        for i, (span, f, row) in enumerate(cells):
            x = (i % 3) * 2 * W
            y = 40 + (i // 3) * H
            for k, im in enumerate(row):
                sh.paste(im.resize((W, H)), (x + k * W, y))
            ImageDraw.Draw(sh).text((x + 8, y + 6), f"{span} {f / 30:.2f} s", font=fsm, fill=(255, 230, 120))
        sh = sh.resize((sh.width * 2 // 3, sh.height * 2 // 3))
        p = ROOT / "review" / "m3_dance_guides.jpg"
        sh.save(p, quality=85)
        print("sheet", p, p.stat().st_size)


def _cell(d, f, cam, L, cw, ch):
    track = {row["frame"]: row for row in L["rows"]}
    p = d / "stills" / cam / f"{f:04d}.png"
    if not p.exists():
        p = d / "preview" / cam / f"{f:04d}.png"
    im = Image.open(p).convert("RGB")
    W, H = im.size
    px = track.get(f, {}).get("px_" + cam) or (W / 2, H / 2)
    if px[0] is None:
        px = (W / 2, H / 2)
    return im.crop(crop_box(W, H, px[0], px[1] - (20 if cam == "side" else 0), cw, ch))


def cmd_patterns(a):
    """review/m3_dance_patterns.jpg: the new patterns, the main couple on each count, side over overhead."""
    tm = json.loads((ROOT / "timing" / "timing_map.json").read_text())
    B = tm["beats"]["beats"]
    sw = json.loads((ROOT / "config" / "dance.json").read_text())["swing"]
    fbig, fsm = font(22), font(15)

    def fr(b):
        return int(round(np.interp(b, np.arange(len(B)), B) * 30))
    rows = [("rotation1", "Tuck turn ('sugar tuck', 6 counts), bar 16.1, the Follow and Lead 2: the tuck on 3, her turn "
                          "on 4 under his left hand, the anchor on 5&6",
             [(60, "1"), (61, "2"), (62, "3 tuck"), (63, "4 turn"), (63 + sw, "&"), (64, "5 anchor"), (65, "6")]),
            ("verse1", "Whip (8 counts), bar 11.1, the Follow and Lead 1: in on 1, 2; closed position, turning, 3&4 "
                       "(S2.5: his lips near her ear); out 5, 6; anchor 7&8",
             [(40, "1"), (41, "2"), (42, "3"), (43, "4"), (44, "5"), (45, "6"), (46, "7 anchor"), (47, "8")]),
            ("verse1", "Extended side pass (8 counts), bar 9.1, the Follow and Lead 1: she passes his left side on "
                       "3&4, two more steps 5, 6 (S2.4: travels the slot), a longer anchor 7&8",
             [(32, "1"), (33, "2"), (34, "3"), (35, "4"), (36, "5"), (37, "6"), (38, "7 anchor"), (39, "8")]),
            ("rotation1", "A combination: the tuck turn's anchor flows into a left side pass (bars 17.2-18.4), "
                          "the Follow and Lead 2",
             [(64, "tuck 5"), (65, "tuck 6"), (66, "pass 1"), (67, "pass 2"), (68, "pass 3"), (69, "pass 4"),
              (70, "pass 5"), (71, "pass 6")])]
    cw, ch = 320, 270
    head = 30
    ncol = max(len(r[2]) for r in rows)
    sheet = Image.new("RGB", (cw * ncol, (2 * ch + head) * len(rows) + 44), (16, 17, 20))
    label_bar(sheet, "M3 dance, second pass: the new patterns on their counts (side camera above, overhead below; "
                     "Eevee grey-box stills cropped)", 10, fbig)
    for r, (span, title, cells) in enumerate(rows):
        d = OUT / span
        L = json.loads((d / "labels.json").read_text())
        y0 = 44 + r * (2 * ch + head)
        label_bar(sheet, title, y0 + 6, fsm)
        for k, (b, word) in enumerate(cells):
            f = fr(b)
            for j, cam in enumerate(("side", "overhead")):
                try:
                    sheet.paste(_cell(d, f, cam, L, cw, ch), (k * cw, y0 + head + j * ch))
                except FileNotFoundError:
                    pass
            ImageDraw.Draw(sheet).text((k * cw + 6, y0 + head + 4), f"{word}  ({f / 30:.2f} s)", font=fsm,
                                       fill=(255, 230, 120))
    p = ROOT / "review" / "m3_dance_patterns.jpg"
    sheet = sheet.resize((sheet.width * 7 // 10, sheet.height * 7 // 10))
    sheet.save(p, quality=84)
    print("sheet", p, p.stat().st_size)


def cmd_conn(a):
    """review/m3_dance_v2_connection.png: the main couple's partner distance (pelvis to pelvis) against the
    pairing's rest distance N, and the spring force on her along the line to her lead (+ pulls her in), with each
    pattern's count 1 and 4 marked: part of verse 1 and chorus 1."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    Z = np.load(OUT / "chorus1" / "connection.npz")
    t, d, N, force, wc = Z["t"], Z["d"], Z["N"], Z["force"], Z["wc"]
    beats, c8 = Z["beats"], Z["count8"]
    pats = list(zip(Z["pat_b0"], Z["pat_name"], Z["pat_n"]))
    names = {"SP": "sugar push", "LSP": "left side pass", "UAP": "underarm pass", "TUCK": "tuck turn",
             "WHIP": "whip", "XSP": "extended sugar push", "XLSP": "extended side pass", "SPIN": "free spin"}
    comp_at = {"SP": 4, "XSP": 4, "TUCK": 3.5, "SPIN": 3.5, "WHIP": 3.5, "LSP": 3, "UAP": 3, "XLSP": 3}
    rows = [(18, 40, "Verse 1 (bars 5.3-10.4), the Follow and Lead 1"), (70, 96, "Chorus 1 (bars 18.3-24.4), the "
                                                                              "Follow and Lead 2")]
    fig, axes = plt.subplots(4, 1, figsize=(15, 11.5), gridspec_kw={"height_ratios": [2.2, 1, 2.2, 1]})
    for r, (b0, b1, title) in enumerate(rows):
        ax, axf = axes[2 * r], axes[2 * r + 1]
        ta, tb = beats[b0], beats[b1]
        m = (t >= ta) & (t <= tb) & (wc > 0.05)
        tt = t[m]
        ax.plot(tt, d[m], color="#1f5fa8", lw=2, label="partner distance (pelvis to pelvis)")
        ax.plot(tt, N[m], color="0.35", lw=1, ls="--", label="rest distance N (arms relaxed)")
        ax.fill_between(tt, N[m], d[m], where=d[m] > N[m], color="#d9822b", alpha=0.25, label="stretch")
        ax.fill_between(tt, N[m], d[m], where=d[m] < N[m], color="#2b9d8f", alpha=0.25, label="compression")
        axf.plot(tt, force[m], color="#7a3e9d", lw=1.4)
        axf.axhline(0, color="0.5", lw=0.6)
        for b in range(b0, b1 + 1):
            for a_ in (ax, axf):
                a_.axvline(beats[b], color="0.88", lw=0.7, zorder=0)
            ax.text(beats[b], 1.36, str(int(c8[b])), ha="center", fontsize=8, color="0.45")
        for pb0, nm, n in pats:
            if b0 <= pb0 < b1:
                t1 = beats[pb0]
                tc = np.interp(pb0 + comp_at[str(nm)] - 1, np.arange(len(beats)), beats)
                ax.axvline(t1, color="#d9822b", lw=1.6)
                ax.axvline(tc, color="#2b9d8f", lw=1.6)
                ax.text(t1 + 0.04, 0.27, f"{names[str(nm)]}\n1", fontsize=9, color="#9a5414", va="bottom")
                ax.text(tc + 0.04, 0.27, "3" if comp_at[str(nm)] == 3 else ("4" if comp_at[str(nm)] == 4 else "3&"),
                        fontsize=9, color="#1d6f65", va="bottom")
        ax.set_ylim(0.25, 1.4)
        ax.set_xlim(ta, tb)
        axf.set_xlim(ta, tb)
        ax.set_ylabel("m")
        axf.set_ylabel("m/s²")
        ax.set_title(title + ": the counts above; orange lines = each pattern's 1 (the stretch), teal = its "
                     "compression point (4 in a sugar push)", fontsize=10, loc="left")
        axf.set_title("the spring's force on her along the line to him, per unit of her mass (+ pulls her in)",
                      fontsize=9, loc="left")
        if r == 0:
            ax.legend(loc="upper right", fontsize=8, ncol=4)
    axes[-1].set_xlabel("song time (s)")
    fig.tight_layout()
    p = ROOT / "review" / "m3_dance_v2_connection.png"
    fig.savefig(p, dpi=80)
    print("conn", p, p.stat().st_size)


def cmd_timing(a):
    """review/m3_dance_v2_timing.png: every step on a count in the three spans, its landing minus the count's time
    on the grid (ms): leads and follows, and each dancer's median."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rows = []
    for span in ("verse1", "rotation1", "chorus1"):
        f = OUT / span / "steps.json"
        if f.exists():
            rows += [dict(r, span=span) for r in json.loads(f.read_text())["rows"]]
    seen = set()
    uniq = []
    for r in rows:
        k = (r["dancer"], round(r["t"], 3))
        if k not in seen:
            seen.add(k)
            uniq.append(r)
    rows = [r for r in uniq if not r["and"]]
    fig, ax = plt.subplots(1, 2, figsize=(15, 5.2), gridspec_kw={"width_ratios": [1.5, 1]})
    bins = np.arange(-110, 160, 6)
    for role, col in (("lead", "#1f5fa8"), ("follow", "#c2412d")):
        v = np.array([r["ms"] for r in rows if r["role"] == role])
        med = float(np.median(v))
        ax[0].hist(v, bins=bins, alpha=0.55, color=col, label=f"{role}s: {len(v)} steps, median {med:+.0f} ms, "
                   f"IQR {np.percentile(v, 25):+.0f} to {np.percentile(v, 75):+.0f} ms")
        ax[0].axvline(med, color=col, lw=2)
    ax[0].axvline(0, color="k", lw=1)
    ax[0].axvspan(-1000 / 60, 1000 / 60, color="0.85", zorder=0, label="half a frame either side of the count")
    ax[0].set_xlim(-110, 150)
    ax[0].set_xlabel("landing minus the count on the grid (ms; + late)")
    ax[0].set_title("Every step on a whole count (verse 1, the rotation, chorus 1; taps and the '&'s left out)",
                    fontsize=10, loc="left")
    ax[0].legend(fontsize=8.5, loc="upper right")
    per = {}
    for r in rows:
        per.setdefault((r["role"], r["dancer"], r["label"]), []).append(r["ms"])
    items = sorted(per.items(), key=lambda kv: (kv[0][0] != "lead", np.median(kv[1])))
    for i, ((role, dn, lab), v) in enumerate(items):
        col = "#1f5fa8" if role == "lead" else "#c2412d"
        ax[1].scatter(v, np.full(len(v), i) + np.random.default_rng(i).uniform(-0.25, 0.25, len(v)), s=5,
                      color=col, alpha=0.35)
        ax[1].plot([np.median(v)] * 2, [i - 0.4, i + 0.4], color=col, lw=2.5)
    ax[1].set_yticks(range(len(items)))
    ax[1].set_yticklabels([lab if lab not in ("lead0",) and not lab.startswith(("lead", "follow")) else dn
                           for (role, dn, lab), v in items], fontsize=8)
    ax[1].axvline(0, color="k", lw=1)
    ax[1].set_xlim(-110, 150)
    ax[1].set_xlabel("ms")
    ax[1].set_title("Each dancer's steps and median (leads blue, follows red)", fontsize=10, loc="left")
    fig.tight_layout()
    p = ROOT / "review" / "m3_dance_v2_timing.png"
    fig.savefig(p, dpi=80)
    print("timing", p, p.stat().st_size)


def cmd_versus(a):
    """Chorus 1's first two sugar pushes (bars 19.1-21.4) from the side camera: the first pass (its MP4's left
    panel) beside the second (this span's side preview), with the span's audio."""
    tm = json.loads((ROOT / "timing" / "timing_map.json").read_text())
    B = tm["beats"]["beats"]
    f0, f1 = int(round(B[72] * 30)), int(round(B[84] * 30))
    v1 = ROOT / "renders" / "m3" / "dance_v1_previews" / "m3_dance_chorus1_side_overhead.mp4"
    d = OUT / "chorus1"
    L = json.loads((d / "labels.json").read_text())
    start = L["frames"][0]
    tmp = d / "versus_frames"
    tmp.mkdir(exist_ok=True)
    # v1: the side panel is the left 640x360 below the 34 px caption bar
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{(f0 - start) / 30:.4f}", "-i", str(v1), "-frames:v",
                    str(f1 - f0), "-vf", "crop=640:360:0:34", str(tmp / "v1_%05d.png")], check=True)
    fb = font(18)
    lab = {row["frame"]: row for row in L["rows"]}
    for i, f in enumerate(range(f0, f1)):
        a1 = Image.open(tmp / f"v1_{i + 1:05d}.png").convert("RGB")
        a2 = Image.open(d / "preview" / "side" / f"{f:04d}.png").convert("RGB")
        c = Image.new("RGB", (1280, 394), (16, 17, 20))
        c.paste(a1, (0, 34))
        c.paste(a2, (640, 34))
        dr = ImageDraw.Draw(c)
        r = lab.get(f, {})
        dr.text((10, 7), "first pass (v1)", font=fb, fill=(200, 200, 200))
        dr.text((650, 7), "second pass (v2): the connection drives it", font=fb, fill=(255, 210, 120))
        dr.text((330, 9), f"chorus 1, bar {r.get('bar')}.{r.get('beat')}, count {r.get('count8')}", font=font(13),
                fill=(180, 180, 180))
        c.save(tmp / f"{i:05d}.png")
    wav = tmp / "audio.wav"
    audio_segment(f0 / 30, f1 / 30, wav)
    od = OUT / "previews"
    od.mkdir(parents=True, exist_ok=True)
    mp = od / "m3_dance_v1_v2_chorus1_side.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-i", str(tmp / "%05d.png"), "-i", str(wav),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    "-b:a", "160k", "-shortest", str(mp)], check=True)
    for p in tmp.glob("*"):
        p.unlink()
    tmp.rmdir()
    print("versus", mp)


def _signal_series(npz, grid, b0, follow, kind, n):
    """From a span's joints.npz, against the count (1 = b0): his left wrist and her shoulder and head heights, the
    joined hand's sideways travel (or his pelvis out of the slot), his shoulder line's rotation, her shoulders' and
    hips' rotation (from count 1.5) and her shoulders' turning rate; and the readable cues and her responses from
    blender/dance_audit.py (the same code as checks.json's signals.readable)."""
    import dance_audit as AU
    z = np.load(npz)
    t = z["frames"] / 30.0
    cnt = np.array([grid.beat_at(x) for x in t]) - b0 + 1
    K = {str(nm): z[f"kp_{nm}"] for nm in z["names"]}
    F = K[follow]
    i3 = int(np.argmin(np.abs(cnt - 3.0)))
    pel = AU._pel
    lead = min((nm for nm in K if nm.startswith("lead")), key=lambda nm: np.linalg.norm(pel(K[nm])[i3] - pel(F)[i3]))
    L = K[lead]
    i1 = int(np.argmin(np.abs(cnt - 1.0)))
    ib = int(np.argmin(np.abs(cnt - (0.75 if kind == "TUCK" else 1.25))))
    u = pel(F)[i1] - pel(L)[i1]
    u = u / np.linalg.norm(u)
    lat = np.array([-u[1], u[0]])
    ker = np.exp(-0.5 * (np.arange(-3, 4) / 1.0) ** 2)
    ker /= ker.sum()
    sm = lambda y: np.convolve(np.pad(y, 3, mode="edge"), ker, "valid")
    ysL, ysF = AU._line_yaw(L, 2, 5), AU._line_yaw(F, 2, 5)
    yhF = AU._line_yaw(F, 8, 11)
    if kind == "TUCK":
        hand = (L[:, 7] + F[:, 4]) / 2
        side = (hand[:, :2] - (pel(F) + pel(L)) / 2) @ lat
        side = np.abs(side - side[ib])
    else:
        q = AU._pel_smooth(L)
        side = np.abs((q - q[i1]) @ lat)
    sgn = -1.0
    rows = AU._readable_instance(kind, b0, n, lead, follow, L, F, cnt, None, tuple(u))
    m = (cnt >= 0.5) & (cnt <= 6.6)
    return {"c": cnt[m], "wrist": L[m, 7, 2], "her_sh": ((F[:, 2, 2] + F[:, 5, 2]) / 2)[m],
            "her_head": (F[:, 0, 2] + 0.12)[m], "side": side[m], "lead_rot": np.abs(sm(ysL - ysL[ib]))[m],
            "wind_sh": (-sgn * sm(ysF - ysF[ib]))[m], "wind_hip": (-sgn * sm(yhF - yhF[ib]))[m],
            "rate": np.gradient(sm(ysF), 1 / 30.0)[m], "lead": lead, "rows": rows}


def _underarm_geometry(axs, grid, vers, span="verse1", b0=20, fol="follow3"):
    """Overhead, in his frame on count 1 (x along the slot toward where she started, y to his left): her head's path
    over counts 1.5 to 4.5, and his left arm (shoulder, elbow, wrist) with the joined hand at a few counts; one panel
    per round."""
    import dance_audit as AU
    cols = {2.5: "#1baf7a", 2.75: "#eda100", 3.0: "#e87ba4", 3.25: "#6250d6", 3.5: "#2a78d6"}
    for A, (lab, base, col, ls) in zip(axs, vers):
        f = base / span / "joints.npz"
        if not f.exists():
            continue
        z = np.load(f)
        t = z["frames"] / 30.0
        cnt = np.array([grid.beat_at(x) for x in t]) - b0 + 1
        K = {str(nm): z[f"kp_{nm}"] for nm in z["names"]}
        F = K[fol]
        i3 = int(np.argmin(np.abs(cnt - 3.0)))
        L = K[min((nm for nm in K if nm.startswith("lead")),
                  key=lambda nm: np.linalg.norm(AU._pel(K[nm])[i3] - AU._pel(F)[i3]))]
        i1 = int(np.argmin(np.abs(cnt - 1.0)))
        o = AU._pel(L)[i1]
        u = AU._pel(F)[i1] - o
        u = u / np.linalg.norm(u)
        v = np.array([-u[1], u[0]])
        P2 = lambda p: np.stack([(p[..., :2] - o) @ u, (p[..., :2] - o) @ v], -1)
        m = (cnt >= 1.5) & (cnt <= 4.5)
        hp = P2(F[m, 0])
        A.plot(hp[:, 0], hp[:, 1], color="#52514e", lw=2, label="her head's path, 1.5 to 4.5")
        for cc, cl in cols.items():
            i = int(np.argmin(np.abs(cnt - cc)))
            arm = P2(np.stack([L[i, 5], L[i, 6], L[i, 7]]))
            A.plot(arm[:, 0], arm[:, 1], "-o", color=cl, lw=2.2, ms=4, label=f"his left arm on {cc:g}")
            h = P2(F[i, 0])
            A.plot([h[0]], [h[1]], "o", ms=9, mfc="none", mec=cl, mew=2)
        pl = P2(AU._pel(L)[m])
        A.plot(pl[:, 0], pl[:, 1], color="#8a8984", lw=1, ls=":", label="his pelvis")
        A.set_aspect("equal")
        A.set_xlim(-0.9, 1.3)
        A.set_ylim(-0.75, 0.55)
        A.set_facecolor("#fcfcfb")
        for sd in ("top", "right"):
            A.spines[sd].set_visible(False)
        A.set_title(f"Underarm pass from above, {lab} (verse 1, beat 20): his arm and her head (circles)",
                    loc="left", fontsize=10)
        A.set_xlabel("along the slot (m; she comes from +)")
        A.set_ylabel("across (m; + his left)")
        A.legend(fontsize=7, frameon=False, loc="lower left")


def cmd_signals(a):
    """review/m3_dance_signals.png (see the module docstring)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import textwrap
    sys.path.insert(0, str(ROOT / "blender"))
    import dance_steps as DS
    grid = DS.Grid(swing=DS.default_cfg()["swing"])
    cases = [("chorus1", 84, "TUCK", 6, "follow3", "Tuck turn (chorus 1, beat 84)", 3.0),
             ("verse1", 20, "UAP", 6, "follow3", "Underarm pass (verse 1, beat 20)", 2.0)]
    vers = [("before (round 17)", ROOT / "renders" / "m3" / "dance_round17", "#eb6834", (0, (4, 2))),
            ("after (round 18)", OUT, "#2a78d6", "-")]
    rows = [("wrist", "his left wrist height (m)"), ("side", None), ("lead_rot", "his frame turned (°)"),
            ("wind_sh", "her shoulders, wound against\nthe turn (°, + against)"),
            ("wind_hip", "her hips (°, + against the turn)"), ("rate", "her turning rate,\nshoulders (°/s)")]
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": "#8a8984", "axes.labelcolor": "#52514e",
                         "xtick.color": "#52514e", "ytick.color": "#52514e", "axes.titlecolor": "#0b0b0b"})
    fig = plt.figure(figsize=(21, 15.5), facecolor="#fcfcfb")
    gs = fig.add_gridspec(len(rows), 3, width_ratios=[1, 1, 0.85])
    ax = np.empty((len(rows), 2), dtype=object)
    for i in range(len(rows)):
        for j in range(2):
            ax[i, j] = fig.add_subplot(gs[i, j], sharex=ax[0, j] if i else None)
    geo = [fig.add_subplot(gs[0:3, 2]), fig.add_subplot(gs[3:6, 2])]
    for j, (span, b0, kind, n, fol, title, deadline) in enumerate(cases):
        notes = []
        for lab, base, col, ls in vers:
            f = base / span / "joints.npz"
            if not f.exists():
                continue
            S = _signal_series(f, grid, b0, fol, kind, n)
            R = {r["item"]: r for r in S["rows"]}
            cue = lambda it: (R.get(it) or {}).get("cue_count")
            turn = (R.get("raise") or {}).get("response_count")
            marks = {"wrist": [(cue("raise"), "o"), ((R.get("raise") or {}).get("over_her_head"), "D"),
                               ((R.get("raise") or {}).get("hand_down_count"), "v")],
                     "side": [(cue("tuck: the hand drawn across") if kind == "TUCK" else
                               cue("his step out of the slot"), "o")],
                     "lead_rot": [(cue("tuck: his frame") if kind == "TUCK" else cue("his frame"), "o")],
                     "wind_sh": [((R.get("tuck → wind-up") or {}).get("response_count"), "o")],
                     "wind_hip": [(turn, "s")], "rate": [(turn, "s")]}
            for i, (k, ylab) in enumerate(rows):
                A = ax[i, j]
                A.plot(S["c"], S[k], color=col, lw=2, ls=ls, label=lab)
                if k == "wrist" and ls == "-":
                    A.plot(S["c"], S["her_sh"], color="#8a8984", lw=1, ls=":", label="her shoulders")
                    A.plot(S["c"], S["her_head"], color="#52514e", lw=1, ls=":", label="over her head")
                for cc, mk in marks.get(k, []):
                    if cc is not None:
                        A.plot([cc], [np.interp(cc, S["c"], S[k])], mk, ms=7, color=col, mec="#fcfcfb", mew=1.5)
            sh = (R.get("raise") or {})
            if kind == "TUCK":
                tk_ = cue('tuck: the hand drawn across') or 'never'
                notes.append(f"{lab}: tuck readable (hand 15 cm across) {tk_}, "
                             f"his frame 10° {cue('tuck: his frame') or 'never'}, her wind-up 15° "
                             f"{(R.get('tuck → wind-up') or {}).get('response_count') or 'never'}; at 3: hand "
                             f"{sh.get('hand_side_at_3_m', 0) * 100:.0f} cm across "
                             f"(max {sh.get('hand_side_max_by_3_m', 0) * 100:.0f}), "
                             f"his frame {sh.get('his_frame_at_3_deg')}°, her shoulders/hips "
                             f"{sh.get('her_wind_at_3_deg')}°, hand "
                             f"{sh.get('hand_z_minus_her_shoulder_at_3_m', 0) * 100:+.0f} cm "
                             f"from her shoulders; raise readable {cue('raise')}, over her head "
                             f"{sh.get('over_her_head') and round(sh['over_her_head'], 2)}; her turn {turn}; hand down "
                             f"{sh.get('hand_down_count')} at {(sh.get('hand_down_share') or 0) * 100:.0f}% of "
                             f"her turn")
            else:
                notes.append(f"{lab}: raise readable {cue('raise')}, over her head "
                             f"{sh.get('over_her_head') and round(sh['over_her_head'], 2)}; his step out of the slot "
                             f"{cue('his step out of the slot')}, his frame 10° {cue('his frame')}; her turn {turn}; "
                             f"hand down {sh.get('hand_down_count')} at {(sh.get('hand_down_share') or 0) * 100:.0f}%")
        ax[0, j].set_title(title + f" — the main couple ({S['lead']} leads)", loc="left", fontsize=11)
        for i, (k, ylab) in enumerate(rows):
            A = ax[i, j]
            A.set_facecolor("#fcfcfb")
            for cc in range(1, 7):
                A.axvline(cc, color="#cfcec9", lw=0.8, zorder=0)
                A.axvline(cc + 0.5, color="#e6e5e0", lw=0.6, ls=":", zorder=0)
            A.axvline(deadline, color="#0b0b0b", lw=1.2, ls="--", zorder=0)
            A.set_xlim(0.5, 6.6)
            if k == "side":
                ylab = "the joined hand drawn\nacross (m)" if kind == "TUCK" else "his pelvis out of\nthe slot (m)"
            A.set_ylabel(ylab)
            for sd in ("top", "right"):
                A.spines[sd].set_visible(False)
            if k in ("wind_sh", "wind_hip"):
                A.set_ylim(-60, 55)
                A.axhline(0, color="#cfcec9", lw=0.8)
            if k == "rate":
                for v in (500, -500):
                    A.axhline(v, color="#8a8984", lw=0.8, ls="--")
        ax[-1, j].set_xticks(np.arange(1, 7))
        ax[-1, j].set_xticks(np.arange(1.5, 7, 1.0), minor=True)
        ax[-1, j].set_xticklabels([str(i) for i in range(1, 7)])
        ax[-1, j].set_xticklabels(["&"] * 6, minor=True, color="#8a8984")
        ax[-1, j].set_xlabel(f"count  (dashed: count {deadline:.0f}, by which her cue must be readable)")
        fig.text(0.01 + 0.36 * j, 0.006, "\n".join(textwrap.fill(n_, 108, subsequent_indent="    ") for n_ in notes),
                 va="bottom", ha="left", fontsize=7.8, color="#0b0b0b", linespacing=1.3)
    ax[0, 0].legend(loc="upper left", fontsize=8, frameon=False)
    fig.suptitle("Her cues, measured on the solved joints when big enough to read  (● readable cue, ◆ over her "
                 "head, ▼ the hand starts down, ■ her turn starts)", x=0.01, ha="left", fontsize=12,
                 color="#0b0b0b")
    _underarm_geometry(geo, grid, vers)
    fig.tight_layout(rect=(0, 0.075, 1, 0.975))
    dst = ROOT / "review" / "m3_dance_signals.png"
    fig.savefig(dst, dpi=105, facecolor="#fcfcfb")
    print("signals ->", dst)


def cmd_ballroom(a):
    """review/m3_dance_ballroom.jpg: the API test inside the ballroom (blender/dance_ballroom_test.py), its three
    views side by side."""
    d = OUT / "ballroom_test"
    names = ["wide_entrance", "slot_mid", "overhead"]
    ims = [Image.open(d / f"ballroom_{n}_1456.png").convert("RGB").resize((640, 360)) for n in names
           if (d / f"ballroom_{n}_1456.png").exists()]
    sh = Image.new("RGB", (640 * len(ims), 382), (16, 17, 20))
    for i, im in enumerate(ims):
        sh.paste(im, (640 * i, 22))
    label_bar(sh, "API test: dance.add_dancers(span=('19.1', '19.3')) inside ballroom.build(year='2015'), frame 1456 "
                  "(chorus 1, count 2): wide_entrance, slot_mid, overhead", 3, font(14))
    p = ROOT / "review" / "m3_dance_ballroom.jpg"
    sh.save(p, quality=86)
    print("ballroom", p, p.stat().st_size)


def cmd_rec(a):
    """The Follow's face (nose and eyes) through a camera at 1920x1080, one [x, y] per frame, in the overlay kit's
    track format (remotion/src/components/Camcorder.tsx: {points: [[x, y], ...]})."""
    d = OUT / a.span
    J = np.load(d / "joints.npz")
    C = np.load(d / f"camera_{a.cam}_preview.npz")
    names = [str(n) for n in J["names"]]
    labels = [str(n) for n in J["labels"]]
    who = names[labels.index("Follow")]
    pts = []
    for i, f in enumerate(J["frames"]):
        P = J[f"kp_{who}"][i][[0, 14, 15]].astype(np.float64).mean(0, keepdims=True)
        px, z = project(P, C["matrix_world"][i], float(C["lens"]), float(C["sensor_width"]), (1920, 1080))
        pts.append([round(float(px[0, 0]), 1), round(float(px[0, 1]), 1)])
    out = d / f"rec_track_{a.cam}.json"
    out.write_text(json.dumps({"points": pts, "frames": [int(f) for f in J["frames"]], "size": [1920, 1080],
                               "what": f"the Follow's face through cam_{a.cam}, song frames at 30 fps"}))
    print("rec", out, len(pts))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["pose", "mp4", "sheet", "rec", "patterns", "conn", "timing", "versus",
                                    "ballroom", "signals"])
    ap.add_argument("--span", default="chorus1")
    ap.add_argument("--cam", default="side")
    ap.add_argument("--panels", default="side,overhead")
    a = ap.parse_args()
    {"pose": cmd_pose, "mp4": cmd_mp4, "sheet": cmd_sheet, "rec": cmd_rec, "patterns": cmd_patterns,
     "conn": cmd_conn, "timing": cmd_timing, "versus": cmd_versus, "ballroom": cmd_ballroom,
     "signals": cmd_signals}[a.cmd](a)


if __name__ == "__main__":
    main()
