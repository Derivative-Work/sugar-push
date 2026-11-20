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
  chorus 1), review/m3_dance_guides.jpg (depth and pose guide samples).
Usage: .venv/bin/python -I blender/dance_post.py pose|mp4|sheet|rec [--span chorus1] [--panels side,overhead]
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
    label_bar(sheet, "M3 dance rig: the main couple on the counts (1-6) of one sugar push and one left side pass "
                     "(Eevee grey-box, 640x360 renders cropped)", 8, fbig)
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
    ap.add_argument("cmd", choices=["pose", "mp4", "sheet", "rec"])
    ap.add_argument("--span", default="chorus1")
    ap.add_argument("--cam", default="side")
    ap.add_argument("--panels", default="side,overhead")
    a = ap.parse_args()
    {"pose": cmd_pose, "mp4": cmd_mp4, "sheet": cmd_sheet, "rec": cmd_rec}[a.cmd](a)


if __name__ == "__main__":
    main()
