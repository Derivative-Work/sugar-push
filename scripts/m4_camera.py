"""M4 look test: the three shots' cameras, their framing check and their pose guides, from the accepted dance rig's
joints (config/m4_look.json "dance_source"/<span>/joints.npz). Numpy only (the repo's .venv), no Blender, no GPU: the
camera path is computed here once and blender/m4_shots.py keys exactly these matrices, so the framing check, the pose
guide, the depth guide and the final look all see the same camera.

Per shot (config/m4_look.json "shots"):
- camera: on the floor's -Y side of the couple's lane (looking +Y, toward the stage's arch), `dist` metres from the
  tracked point, swung `azimuth_deg` from the slot's perpendicular toward the side that shows the favoured dancer's
  face (favour "follow": the camera behind the lead's shoulder; "lead": behind hers), at `height`, aimed at `aim_z`
  over the tracked point (the couple's centre or the Follow's pelvis, a centred moving average over `smooth_s`).
  The side is fixed for the shot from the dancers' mean positions over the window.
- hidden: anyone between the camera and the couple (config "hidden_rule"), left out of every guide and render.
- framing: per frame, where the couple's heads, hands and feet land in the 1280x704 frame (framing.json), and a sheet.
- pose guide (--pose): OpenPose-style frames (blender/dance_post.py's renderer) for every visible person.

Writes renders/m4/shots/<shot>/camera.npz (frames, matrix_world, lens, sensor_width, size: the rig's camera npz
format), hidden.json, framing.json, guides/pose/<frame>.png; renders/m4/review/framing.jpg.
Usage: .venv/bin/python -I scripts/m4_camera.py [--shots S2.2,S6.3,S8.4] [--pose] [--sheet]
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "blender"))
CFG = json.loads((ROOT / "config" / "m4_look.json").read_text())
SENSOR = 36.0                 # Blender's default sensor width (fit: width for a landscape frame), as the rig's cameras
HEAD = [0, 14, 15, 16, 17]    # nose, eyes, ears (blender/dance_body.py keypoints: COCO-18 order)
FEET = [10, 13, 18, 19, 20, 21, 22, 23]
HANDS = [4, 7]


def smooth(v, fps, sec):
    """Centred moving average over sec seconds, edges held (blender/dance.py smooth_track)."""
    v = np.asarray(v, float)
    k = max(1, int(round(sec * fps)))
    pad = np.concatenate([np.repeat(v[:1], k, 0), v, np.repeat(v[-1:], k, 0)])
    ker = np.ones(2 * k + 1) / (2 * k + 1)
    return np.stack([np.convolve(pad[:, j], ker, "valid") for j in range(v.shape[1])], 1)


def look_at(loc, target):
    """A Blender camera's world matrix at loc looking at target (local -Z forward, +Y up)."""
    f = np.asarray(target, float) - loc
    f /= np.linalg.norm(f)
    r = np.cross(f, [0.0, 0.0, 1.0])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = r, u, -f, loc
    return M


def project(P, M, lens, size):
    """World points (n x 3) to pixels (n x 2) and depth along the view (n), as blender/dance_post.py project()."""
    W, H = size
    Mi = np.linalg.inv(M)
    pc = P @ Mi[:3, :3].T + Mi[:3, 3]
    z = -pc[:, 2]
    f = lens / SENSOR * W
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.stack([W / 2 + f * pc[:, 0] / z, H / 2 - f * pc[:, 1] / z], 1), z


def load_joints(span):
    J = np.load(ROOT / CFG["dance_source"] / span / "joints.npz")
    names = [str(n) for n in J["names"]]
    return J, names, list(int(f) for f in J["frames"])


def pelvis(kp):
    """Mid-hips (COCO-18: 8 right hip, 11 left hip) per frame: (n, 3)."""
    return (kp[:, 8] + kp[:, 11]) / 2


def take_camera(sid):
    """The packed floor's take (config crowd.take, decisions 46): the ballroom's still camera preset over the chorus 1
    frames that play on the clip (scripts/m4/crowd_layout.py take_window), the main couple from joints.npz, nobody
    hidden (the crowd's layout keeps the camera's own clear space)."""
    T = CFG["crowd"]["take"]
    B = json.loads((ROOT / "config" / "ballroom.json").read_text())["cameras"][T["camera"]]
    beats = json.loads((ROOT / "timing" / "timing_map.json").read_text())["beats"]["beats"]
    a = int(round(beats[T["clip_beat"] + T["beats_into_span"]] * CFG["fps"]))
    b = a + T["n"] - 1
    span = CFG["crowd"]["span"]
    J, names, frames = load_joints(span)
    i0, i1 = frames.index(a), frames.index(b) + 1
    kp = {n: J[f"kp_{n}"][i0:i1].astype(np.float64) for n in names}
    fol, lead = T["couple"]
    M = look_at(np.array(B["loc"], float), B["target"])
    mats = np.repeat(M[None], b - a + 1, 0)
    S = {"span": span, "window": [a, b], "couple": [fol, lead], "year": "2015",
         "camera": {"lens": B["lens"], "preset": T["camera"]}}
    return dict(sid=sid, S=S, C=S["camera"], names=names, kp=kp, frames=list(range(a, b + 1)), mats=mats,
                size=tuple(CFG["size"]), hidden=[], side=1, fol=fol, lead=lead)


def shot_camera(sid):
    if sid == CFG.get("crowd", {}).get("take", {}).get("id"):
        return take_camera(sid)
    S = CFG["shots"][sid]
    C = S["camera"]
    J, names, frames = load_joints(S["span"])
    a, b = S["window"]
    if a not in frames or b not in frames:
        raise SystemExit(f"{sid}: window {a}-{b} is outside {S['span']}'s frames {frames[0]}-{frames[-1]}")
    i0, i1 = frames.index(a), frames.index(b) + 1
    kp = {n: J[f"kp_{n}"][i0:i1].astype(np.float64) for n in names}
    fol, lead = S["couple"]
    pf, pl = pelvis(kp[fol]), pelvis(kp[lead])
    tgt = (pf + pl) / 2 if C["track"] == "couple" else pf
    fps = CFG["fps"]
    tgt = smooth(tgt[:, :2], fps, C["smooth_s"])
    # the side along the slot (X) that shows the favoured dancer's face: the camera sits behind the other one
    s_lead = np.sign(np.mean(pl[:, 0] - pf[:, 0])) or 1.0
    s = s_lead if C["favour"] == "follow" else -s_lead
    az = np.radians(C["azimuth_deg"])
    off = np.array([s * np.sin(az), -np.cos(az)]) * C["dist"]
    size = tuple(CFG["size"])
    mats = []
    for t in tgt:
        loc = np.array([t[0] + off[0], t[1] + off[1], C["height"]])
        mats.append(look_at(loc, [t[0], t[1], C["aim_z"]]))
    mats = np.array(mats)
    # hidden: anyone with a body joint inside the frame (10% margin) nearer the camera than the couple by over 0.6 m,
    # or within 1.2 m of the lens, at any frame (an arm across the lens counts, not only the pelvis)
    hidden = []
    W, H = size
    for n in names:
        if n in (fol, lead):
            continue
        for k in range(len(mats)):
            px, z = project(kp[n][k, :18], mats[k], C["lens"], size)
            _, zc = project(np.vstack([pf[k], pl[k]]), mats[k], C["lens"], size)
            inside = (z > 0.05) & (px[:, 0] > -0.1 * W) & (px[:, 0] < 1.1 * W) & (px[:, 1] > -0.1 * H) & \
                (px[:, 1] < 1.1 * H)
            close = np.linalg.norm(kp[n][k, :18] - mats[k][:3, 3], axis=1) < 1.2
            if (inside & (z < zc.min() - 0.6)).any() or close.any():
                hidden.append(n)
                break
    return dict(sid=sid, S=S, C=C, names=names, kp=kp, frames=list(range(a, b + 1)), mats=mats, size=size,
                hidden=hidden, side=int(s), fol=fol, lead=lead)


def framing(sh):
    """Where the couple lands in the frame, per frame: heads, hands, feet; the nearest visible person's distance."""
    W, H = sh["size"]
    lens = sh["C"]["lens"]
    rows = {}
    for who in (sh["fol"], sh["lead"]):
        kp = sh["kp"][who]
        hx, hy, fy, xs, hand_in = [], [], [], [], []
        for k, M in enumerate(sh["mats"]):
            px, z = project(kp[k, :24], M, lens, (W, H))
            hx.append(px[HEAD, 0].mean())
            hy.append(px[HEAD, 1].min())
            fy.append(px[FEET, 1].max())
            xs.append((px[:18, 0].min(), px[:18, 0].max()))
            hand_in.append(all(0 <= px[j, 0] < W and 0 <= px[j, 1] < H for j in HANDS))
        xs = np.array(xs)
        rows[who] = {"head_top_px": [round(float(np.min(hy)), 1), round(float(np.max(hy)), 1)],
                     "head_x_px": [round(float(np.min(hx)), 1), round(float(np.max(hx)), 1)],
                     "body_x_px": [round(float(xs[:, 0].min()), 1), round(float(xs[:, 1].max()), 1)],
                     "feet_lowest_px": [round(float(np.min(fy)), 1), round(float(np.max(fy)), 1)],
                     "head_in_frame": round(float(np.mean([(0 <= y) and (0 <= x < W) for x, y in zip(hx, hy)])), 3),
                     "feet_in_frame": round(float(np.mean(np.array(fy) < H)), 3),
                     "hands_in_frame": round(float(np.mean(hand_in)), 3)}
    near = []
    for n in sh["names"]:
        if n in sh["hidden"]:
            continue
        dmin = 1e9
        for k, M in enumerate(sh["mats"]):
            px, z = project(sh["kp"][n][k, :18], M, lens, (W, H))
            ok = (z > 0.05) & (px[:, 0] >= 0) & (px[:, 0] < W) & (px[:, 1] >= 0) & (px[:, 1] < H)
            if ok.any():
                dmin = min(dmin, float(z[ok].min()))
        if dmin < 1e9:
            near.append((dmin, n))
    near.sort()
    cam = sh["mats"][:, :3, 3]
    return {"shot": sh["sid"], "year": sh["S"]["year"], "frames": [sh["frames"][0], sh["frames"][-1]],
            "n_frames": len(sh["frames"]), "camera_side_along_slot": sh["side"], "lens_mm": lens,
            "camera_travel_m": round(float(np.linalg.norm(cam[-1] - cam[0])), 3),
            "camera_path_m": round(float(np.sum(np.linalg.norm(np.diff(cam, axis=0), axis=1))), 3),
            "hidden": sh["hidden"], "nearest_in_view_m": [(round(d, 2), n) for d, n in near[:3]], "couple": rows}


def save(sh, out):
    out.mkdir(parents=True, exist_ok=True)
    np.savez(out / "camera.npz", frames=np.array(sh["frames"]), matrix_world=sh["mats"], lens=sh["C"]["lens"],
             sensor_width=SENSOR, size=np.array(sh["size"]))
    (out / "hidden.json").write_text(json.dumps({"hidden": sh["hidden"], "rule": CFG["hidden_rule"]}, indent=1))


def pose_frame(sh, k, people=None):
    import dance_post as DP
    W, H = sh["size"]
    canvas = np.zeros((H, W, 3), np.uint8)
    drawn = []
    for n in (people or sh["names"]):
        if n in sh["hidden"]:
            continue
        px, z = project(sh["kp"][n][k], sh["mats"][k], sh["C"]["lens"], (W, H))
        ok = z > 0.2
        if ok[:18].any():
            drawn.append((float(np.median(z[ok])), px, ok))
    for _, px, ok in sorted(drawn, key=lambda x: -x[0]):
        DP.draw_person(canvas, px, ok)
    return canvas


def write_pose(sh, out):
    from PIL import Image
    od = out / "guides" / "pose"
    od.mkdir(parents=True, exist_ok=True)
    for k, f in enumerate(sh["frames"]):
        Image.fromarray(pose_frame(sh, k)).save(od / f"{f:04d}.png")
    return od


def sheet(shots, path):
    """Framing check: per shot, five frames of the pose guide with the couple's heads marked, captioned."""
    from PIL import Image, ImageDraw
    tw, th = 384, 211
    cols = 5
    im = Image.new("RGB", (tw * cols, (th + 22) * len(shots)), (18, 18, 18))
    d = ImageDraw.Draw(im)
    for r, sh in enumerate(shots):
        n = len(sh["frames"])
        y0 = r * (th + 22)
        d.text((6, y0 + 4), f"{sh['sid']} ({sh['S']['year']}) {sh['C']['framing']}, {sh['C']['lens']} mm, "
                            f"{sh['C']['dist']} m, az {sh['C']['azimuth_deg']}; hidden: {', '.join(sh['hidden']) or 'none'}",
               fill=(230, 230, 230))
        for c in range(cols):
            k = min(n - 1, round(c * (n - 1) / (cols - 1)))
            fr = Image.fromarray(pose_frame(sh, k)).resize((tw, th))
            dd = ImageDraw.Draw(fr)
            dd.rectangle([0, 0, tw - 1, th - 1], outline=(90, 90, 90))
            dd.text((4, th - 14), f"frame {sh['frames'][k]}", fill=(200, 200, 200))
            im.paste(fr, (c * tw, y0 + 22))
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, quality=90)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", default=",".join(CFG["shots"]))
    ap.add_argument("--pose", action="store_true", help="write the pose guide frames")
    ap.add_argument("--sheet", action="store_true", help="write renders/m4/review/framing.jpg")
    a = ap.parse_args()
    shots = []
    report = {}
    for sid in a.shots.split(","):
        sh = shot_camera(sid)
        out = ROOT / CFG["out"] / "shots" / sid
        save(sh, out)
        fr = framing(sh)
        (out / "framing.json").write_text(json.dumps(fr, indent=1))
        report[sid] = fr
        if a.pose:
            write_pose(sh, out)
        shots.append(sh)
        print(json.dumps(fr))
    if a.sheet:
        sheet(shots, ROOT / CFG["out"] / "review" / "framing.jpg")


if __name__ == "__main__":
    main()
