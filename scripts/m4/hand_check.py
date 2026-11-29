"""M4 hand and facing check (the human's "also add a check for making sure that the used hand is the same"): every
route (b) take against the rig, for the Follow and her lead, per frame.

- The rig (renders/m3/dance_round23/<span>/joints.npz, the shot camera renders/m4/shots/<shot>/camera.npz):
  - joined hands: a lead hand and a follow hand whose hand centres (the mean of each hand's 21 joints) are under
    JOIN_M apart, as (his side, her side), e.g. ("L", "R"); a two-hand hold gives two pairs;
  - facing: each dancer's forward (up x the left-to-right shoulder line) in camera space, as an angle: 0 facing the
    camera, +90 toward the right of the frame, -90 toward the left, 180 the back.
- The take: rtmlib (Apache-2.0) with YOLOX-m (HumanArt) to find people and RTMW-x whole-body (COCO-WholeBody, 133
  points with left and right labels) on the two boxes matched to the rig's projected skeletons (models in
  models/rtmlib/, downloaded as logged in log/drafts/m4_look.md); CPU (onnxruntime).
  - hands: for each of the rig's joined points (projected), which of each dancer's detected wrists sits at it (the
    nearer of left and right, if clearly nearer and within reach); agree if that side is the rig's;
  - facing: front (nose and both eyes seen, the right shoulder left of the left on screen), back (no face seen), or
    a side, its direction from the nose against the shoulders' midpoint; agree if it is the rig's category (within
    BOUNDARY_DEG of a category's edge either neighbour is accepted).
- Disagreements are reported as runs of at least MIN_RUN frames (single frames are noise: estimators swap left and
  right in motion blur and on back views), with the estimator's own confidence. Every flagged run gets a crop, rig
  beside take, on the sheet, for a check by eye.
Writes renders/m4/checks/<take>.csv (per frame) and <take>.json (the summary), renders/m4/checks/summary.txt (one line
per take), renders/m4/checks/flagged.jpg (the flagged runs). A take whose CSV is newer than it is skipped.
Usage: .venv/bin/python -I scripts/m4/hand_check.py [--takes all|<id>,...] [--force] [--sheet]
"""
import argparse
import csv
import json
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import m4_camera as MC  # noqa: E402

CFG = MC.CFG
OUT = ROOT / "renders" / "m4" / "checks"
MODELS = ROOT / "models" / "rtmlib"
DET = MODELS / "yolox_m_8xb8-300e_humanart-c2c7a14a"
POSE = MODELS / "rtmw-dw-x-l_simcc-cocktail14_270e-384x288_20231122"
JOIN_M = 0.12
MIN_RUN = 4
BOUNDARY_DEG = 15
SH_FRONT = 0.35      # the shoulders' screen gap over the torso's length at |cos(facing)| = 0.5 (about 0.7 times it)
SCORE_MIN = 1.5      # RTMW keypoint scores are SimCC confidences (about 1-8 here), not 0-1
HEAD_TOWARD = 50     # the rig's face is toward the camera when the head's angle (ears' midpoint to nose) is within this
NOSE_SEEN = 5.0      # RTMW's nose score where a face is seen (S8.4's turn: 3.2-5.1 with the face hidden by hair and arm,
                     # 6.4-7.8 with it shown); only judged where the rig's face is toward the camera, since RTMW also
                     # reports a confident "nose" on many back views
R = ROOT / "renders" / "m4"

# every route (b) take: id, shot, file, the Blender frames that show the rig for the sheet
TAKES = [
    ("S2.2_b_s41", "S2.2", R / "shots/S2.2/b_s41.mp4", "shots/SID"),
    ("S2.2_b_s42", "S2.2", R / "shots/S2.2/b_s42.mp4", "shots/SID"),
    ("S6.3_b_s41", "S6.3", R / "shots/S6.3/b_s41.mp4", "shots/SID"),
    ("S6.3_b_s42", "S6.3", R / "shots/S6.3/b_s42.mp4", "shots/SID"),
    ("S6.3_dial1_2015", "S6.3", R / "dial/S6.3_2015_s41.mp4", "shots/SID"),
    ("S6.3_dial1_2019-2025", "S6.3", R / "dial/S6.3_2019-2025_s41.mp4", "shots/SID"),
    ("S6.3_dial1_2025", "S6.3", R / "dial/S6.3_2025_s41.mp4", "shots/SID"),
    ("S6.3_dial1_2026_melt", "S6.3", R / "dial/S6.3_2026_melt_s41.mp4", "shots/SID"),
    ("S6.3_dial2_2019-2025", "S6.3", R / "dial_v2/S6.3_2019-2025_s41.mp4", "shots/SID"),
    ("S6.3_dial2_2025", "S6.3", R / "dial_v2/S6.3_2025_s41.mp4", "shots/SID"),
    ("S6.3_dial2_2026_melt", "S6.3", R / "dial_v2/S6.3_2026_melt_s41.mp4", "shots/SID"),
    ("S6.3_staged_v2_held", "S6.3", R / "staged/S6.3/b_held_s41.mp4", "staged/S6.3"),
    ("S6.3_staged_v2_melt", "S6.3", R / "staged/S6.3/b_melt_s41.mp4", "staged/S6.3"),
    ("S6.3_staged_v3_held", "S6.3", R / "staged/S6.3_v3/b_held_heads_v3_s41.mp4", "staged/S6.3_v3"),
    ("S6.3_staged_v3_melt", "S6.3", R / "staged/S6.3_v3/b_melt_heads_v3_s41.mp4", "staged/S6.3_v3"),
    ("S8.4_b_s41", "S8.4", R / "shots/S8.4/b_s41.mp4", "shots/SID"),
    ("S8.4_b_s42", "S8.4", R / "shots/S8.4/b_s42.mp4", "shots/SID"),
    ("S8.4_staged_v2_held", "S8.4", R / "staged/S8.4/b_held_s41.mp4", "staged/S8.4"),
    ("S8.4_staged_v2_melt", "S8.4", R / "staged/S8.4/b_melt_s41.mp4", "staged/S8.4"),
    ("S8.4_v3_T1_depth", "S8.4", R / "staged/S8.4/b_held_v3_s41.mp4", "staged/S8.4"),
    ("S8.4_v3_T2_pose", "S8.4", R / "staged/S8.4/b_held_v3_pose_s41.mp4", "staged/S8.4"),
    ("S8.4_v3_T3_mids", "S8.4", R / "staged/S8.4/b_held_v3_mids_s41.mp4", "staged/S8.4"),
    # part B (decisions 46): the packed floor's S1.2 take, from the ballroom's still wide_entrance camera
    ("S1.2c_b_s41", "S1.2c", R / "crowd/take/b_s41.mp4", "crowd/take"),
    ("S1.2c_b_s42", "S1.2c", R / "crowd/take/b_s42.mp4", "crowd/take"),
    ("S1.2c_b_s43", "S1.2c", R / "crowd/take/b_s43.mp4", "crowd/take"),     # part B2 (decisions 47)
    ("S1.2c_b_s44", "S1.2c", R / "crowd/take/b_s44.mp4", "crowd/take"),
    ("S1.2c_b_s45", "S1.2c", R / "crowd/take/b_s45.mp4", "crowd/take"),     # part B3 (decisions 48)
    ("S1.2c_b_s46", "S1.2c", R / "crowd/take/b_s46.mp4", "crowd/take"),
    ("S1.2c_b_s48", "S1.2c", R / "crowd/take_b4/b_s48.mp4", "crowd/take_b4"),   # part B4 (decisions 49)
    ("S1.2c_b_s50", "S1.2c", R / "crowd/take_b4/b_s50.mp4", "crowd/take_b4"),   # part B5 (decisions 50)
    ("S1.2c_b_s50p", "S1.2c", R / "crowd/take_b4/b_s50p.mp4", "crowd/take_b4"),   # part B5b (decisions 51)
    ("S1.2c_b4_blender", "S1.2c", R / "crowd/take_b4/final.mp4", "crowd/take_b4"),
    # its control: the Blender render itself (the rig's own picture), to tell the estimator's errors from the take's
    ("S1.2c_blender", "S1.2c", R / "crowd/take/final.mp4", "crowd/take"),
]
# M5 skin tone under route (b) (decisions 72, scripts/m5/skin_b.py): S2.2 and S6.3 on M5's working cast, every lever's
# take, against its own Blender build (renders/m5/skin/shots/<shot>/, the same rig and camera as M4's shot)
TAKES += [(f"m5skin_{p.parent.name}_{p.stem}", p.parent.name, p, f"../m5/skin/shots/{p.parent.name}")
          for p in sorted([*(ROOT / "renders" / "m5" / "skin" / "shots").glob("*/b_*_s[89][345].mp4"),
                           *(ROOT / "renders" / "m5" / "skin" / "shots").glob("*/b_refs_*_s102.mp4"),
                           *(ROOT / "renders" / "m5" / "skin" / "shots").glob("*/b_screen3_*_s111.mp4"),
                           *(ROOT / "renders" / "m5" / "skin" / "shots").glob("*/b_pp_*_s11[4-7].mp4")])]
SKIPPED = "route (c) takes (plain image-to-video: no rig behind them) and dial v2's 2026 chained take (image-to-video " \
          "from the 2025 take's last frame, no guide); dial v2's 2015 is v1's take"

# rig keypoints (blender/dance_body.py keypoints): COCO-18 then 6 foot, 21 left hand, 21 right hand
RK = dict(nose=0, rsh=2, rwr=4, lsh=5, lwr=7, rhip=8, lhip=11, reye=14, leye=15)
LHAND, RHAND = slice(24, 45), slice(45, 66)
# COCO-WholeBody (rtmlib RTMW): 0 nose, 1 left eye, 2 right eye, 3/4 ears, 5 left shoulder, 6 right, 9 left wrist,
# 10 right wrist, 11/12 hips, 91-111 left hand, 112-132 right hand
WB = dict(nose=0, leye=1, reye=2, lsh=5, rsh=6, lwr=9, rwr=10, lhip=11, rhip=12)


# ---------------------------------------------------------------- the rig

def rig(sid):
    """Per window frame: projected points and facing for the Follow and her lead, and the joined pairs."""
    sh = MC.shot_camera(sid)
    fol, lead = sh["fol"], sh["lead"]
    W, H = sh["size"]
    lens = sh["C"]["lens"]
    rows = []
    for k, f in enumerate(sh["frames"]):
        M = sh["mats"][k]
        cam_x, cam_z = M[:3, 0], M[:3, 2]
        row = {"frame": f}
        for who, name in (("her", fol), ("lead", lead)):
            kp = sh["kp"][name][k]
            px, z = MC.project(kp, M, lens, (W, H))
            r = kp[RK["rsh"]] - kp[RK["lsh"]]
            fwd = np.cross([0.0, 0.0, 1.0], r)
            fwd[2] = 0.0
            ang = float(np.degrees(np.arctan2(fwd @ cam_x, fwd @ cam_z)))
            hv = kp[RK["nose"]] - (kp[16] + kp[17]) / 2          # the head: ears' midpoint to the nose
            hv[2] = 0.0
            head = float(np.degrees(np.arctan2(hv @ cam_x, hv @ cam_z)))
            pts = px[[RK["lsh"], RK["rsh"], RK["lhip"], RK["rhip"]]]
            row[who] = {"facing": ang, "head": head, "px": px, "box": box_of(px[:18], W, H),
                        "torso": float(np.linalg.norm(px[RK["lsh"]] - px[RK["lhip"]]) + 1e-6),
                        "hand": {"L": kp[LHAND].mean(0), "R": kp[RHAND].mean(0)},
                        "hand_px": {"L": MC.project(kp[LHAND].mean(0)[None], M, lens, (W, H))[0][0],
                                    "R": MC.project(kp[RHAND].mean(0)[None], M, lens, (W, H))[0][0]},
                        "torso_px": pts.mean(0)}
        joins = []
        for ls in ("L", "R"):
            for fs in ("L", "R"):
                d = float(np.linalg.norm(row["lead"]["hand"][ls] - row["her"]["hand"][fs]))
                if d < JOIN_M:
                    mid = (row["lead"]["hand_px"][ls] + row["her"]["hand_px"][fs]) / 2
                    joins.append((ls, fs, mid, d))
        row["joins"] = joins
        rows.append(row)
    return sh, rows


def box_of(px, W, H, pad=0.12):
    ok = np.isfinite(px).all(1)
    p = px[ok]
    x0, y0 = p.min(0)
    x1, y1 = p.max(0)
    w, h = x1 - x0, y1 - y0
    return [max(0, x0 - pad * w - 20), max(0, y0 - pad * h - 30), min(W, x1 + pad * w + 20), min(H, y1 + pad * h + 20)]


def category(ang):
    """60 and 120 degrees are where the shoulders' screen width falls to half (|cos| = 0.5), the estimator side's edges."""
    a = ((ang + 180) % 360) - 180
    if abs(a) < 60:
        return "front"
    if abs(a) > 120:
        return "back"
    return "right" if a > 0 else "left"


def accepted(ang):
    """The categories accepted for a rig angle: its own, and a neighbour within BOUNDARY_DEG of the edge."""
    out = {category(ang)}
    for d in (-BOUNDARY_DEG, BOUNDARY_DEG):
        out.add(category(ang + d))
    return out


# ---------------------------------------------------------------- the take

class Estimator:
    def __init__(self):
        from rtmlib import RTMPose, YOLOX
        det = next(DET.rglob("*.onnx"))
        pose = next(POSE.rglob("*.onnx"))
        self.det = YOLOX(str(det), model_input_size=(640, 640), score_thr=0.4, backend="onnxruntime", device="cpu")
        self.pose = RTMPose(str(pose), model_input_size=(288, 384), backend="onnxruntime", device="cpu")

    def __call__(self, img, rig_boxes):
        """Detected boxes matched to the rig's boxes (IoU; the rig box if none); whole-body points per matched box."""
        dets = self.det(img)
        dets = [list(map(float, b[:4])) for b in (dets if dets is not None else [])]
        boxes, used = [], set()
        for rb in rig_boxes:
            best, bi = 0.25, None
            for i, db in enumerate(dets):
                if i in used:
                    continue
                v = iou(rb, db)
                if v > best:
                    best, bi = v, i
            if bi is not None:
                used.add(bi)
                boxes.append(dets[bi])
            else:
                boxes.append(rb)
        kps, sc = self.pose(img, bboxes=boxes)
        return boxes, kps, sc


def iou(a, b):
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, x1 - x0) * max(0, y1 - y0)
    ua = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / ua if ua > 0 else 0.0


def gen_facing(kp, sc):
    """front / back / left / right from the shoulders' screen order, normalised by the torso's length: the right
    shoulder left of the left by over SH_FRONT torso lengths is front, right of it is back; in between a side, its
    direction from the nose against the shoulders' midpoint. (RTMW reports a face even on a back view, its scores near
    4 against 6-8 facing, so face visibility can't decide front and back; the shoulders' order does.) Confidence: the
    shoulders' RTMW score (SimCC units, about 1-8)."""
    mid_sh = (kp[WB["lsh"]] + kp[WB["rsh"]]) / 2
    mid_hip = (kp[WB["lhip"]] + kp[WB["rhip"]]) / 2
    torso = np.linalg.norm(mid_sh - mid_hip) + 1e-6
    dx = (kp[WB["rsh"], 0] - kp[WB["lsh"], 0]) / torso
    conf = float(min(sc[WB["lsh"]], sc[WB["rsh"]]))
    if dx < -SH_FRONT:
        return "front", conf
    if dx > SH_FRONT:
        return "back", conf
    return ("right" if kp[WB["nose"], 0] > mid_sh[0] else "left"), float(sc[WB["nose"]])


def gen_hand(kp, sc, pt, reach):
    """Which detected wrist sits at the rig's joined point: 'L', 'R' or '?' (neither clearly)."""
    d = {}
    for s in ("L", "R"):
        c, cf = hand_centre(kp, sc, s)
        d[s] = (float(np.linalg.norm(c - pt)), cf)
    (s1, (d1, c1)), (s2, (d2, c2)) = sorted(d.items(), key=lambda x: x[1][0])
    if d1 > reach or d1 > 0.75 * d2 or c1 < SCORE_MIN:
        return "?", c1
    return s1, c1


def hand_centre(kp, sc, side):
    """The wrist. (The hand's 21 points were tried: in a clasped hold they slide onto the partner's hand and swapped
    S2.2's hands where the wrists were right; the first check runs, log/drafts/m4_look.md.)"""
    wi = WB["lwr"] if side == "L" else WB["rwr"]
    return kp[wi], float(sc[wi])


def gen_hands_pair(kp, sc, pts, want, torso):
    """A two-hand hold: the two joined points (pts, projected from the rig) and the rig's sides at them (want, e.g.
    ["R", "L"]). The take's two hands are compared by their order along the line from the first point to the second,
    not by distance to the points: the generated couple often stands a little off the rig's projection, and a shared
    offset larger than the points' separation read as a swap (S2.2, the lead's first check run). '?' if the points
    are too close on screen, a wrist is unsure, or the hands sit about level along the line."""
    sep_v = pts[1] - pts[0]
    sep = float(np.linalg.norm(sep_v))
    c = {s: hand_centre(kp, sc, s) for s in ("L", "R")}
    conf = min(c["L"][1], c["R"][1])
    if sep < 0.15 * torso or conf < SCORE_MIN or want[0] == want[1]:
        return ["?", "?"], conf
    u = sep_v / sep
    t = {s: float((c[s][0] - pts[0]) @ u) for s in ("L", "R")}
    if abs(t["L"] - t["R"]) < 0.2 * sep:
        return ["?", "?"], conf
    first = "L" if t["L"] < t["R"] else "R"      # the take's hand nearer the first point along the line
    other = {"L": "R", "R": "L"}
    return [first, other[first]], conf


def check_take(tid, sid, path, est, rigs):
    sh, rows = rigs[sid]
    cap = cv2.VideoCapture(str(path))
    out = []
    for row in rows:
        ok, img = cap.read()
        if not ok:
            break
        boxes, kps, sc = est(img, [row["her"]["box"], row["lead"]["box"]])
        rec = {"frame": row["frame"], "joins": ";".join(f"{a}-{b}" for a, b, _, _ in row["joins"])}
        tor = [kps[i][[WB["lsh"], WB["rsh"], WB["lhip"], WB["rhip"]]].mean(0) for i in range(2)]
        same = np.linalg.norm(tor[0] - tor[1]) < 0.15 * row["her"]["torso"]
        for i, who in enumerate(("her", "lead")):
            g, c = gen_facing(kps[i], sc[i])
            if same:
                g, c = "?", 0.0
            rec[f"{who}_rig_head"] = round(row[who]["head"], 1)
            rec[f"{who}_nose_score"] = round(float(sc[i][WB["nose"]]), 2)
            rec[f"{who}_eye_score"] = round(float((sc[i][WB["leye"]] + sc[i][WB["reye"]]) / 2), 2)
            if abs(row[who]["head"]) < HEAD_TOWARD and not same:
                rec[f"{who}_head_ok"] = int(sc[i][WB["nose"]] >= NOSE_SEEN)
            else:
                rec[f"{who}_head_ok"] = ""
            rec[f"{who}_head_conf"] = round(float(sc[i][WB["nose"]]), 2)
            rec[f"{who}_rig_facing"] = round(row[who]["facing"], 1)
            rec[f"{who}_rig_cat"] = category(row[who]["facing"])
            rec[f"{who}_gen_cat"] = g
            rec[f"{who}_facing_conf"] = round(c, 2)
            rec[f"{who}_facing_ok"] = "" if g == "?" else int(g in accepted(row[who]["facing"]))
            hands, oks, confs = [], [], []
            wants = [(ls if who == "lead" else fs) for ls, fs, _, _ in row["joins"]]
            if len(row["joins"]) == 2:
                gots, hc = gen_hands_pair(kps[i], sc[i], [j[2] for j in row["joins"]], wants, row[who]["torso"])
                pairs = [(w, g, hc) for w, g in zip(wants, gots)]
            else:
                pairs = []
                for (ls, fs, mid, _), want in zip(row["joins"], wants):
                    got, hc = gen_hand(kps[i], sc[i], mid, 0.6 * row[who]["torso"])
                    pairs.append((want, got, hc))
            for want, got, hc in pairs:
                if same:
                    got = "?"
                hands.append(f"{want}>{got}")
                confs.append(round(hc, 2))
                oks.append(None if got == "?" else int(got == want))
            rec[f"{who}_hands"] = ";".join(hands)
            rec[f"{who}_hand_conf"] = ";".join(map(str, confs))
            known = [o for o in oks if o is not None]
            rec[f"{who}_hand_ok"] = "" if not known else int(all(known))
        out.append(rec)
    cap.release()
    return out


def runs(rows, key):
    """Disagreement runs of at least MIN_RUN frames (one unknown frame bridges a run)."""
    out, cur, gap = [], [], 0
    for r in rows:
        v = r[key]
        if v == 0:
            cur.append(r["frame"])
            gap = 0
        elif v == "" and cur and gap == 0:
            gap = 1
        else:
            if len(cur) >= MIN_RUN:
                out.append((cur[0], cur[-1]))
            cur, gap = [], 0
    if len(cur) >= MIN_RUN:
        out.append((cur[0], cur[-1]))
    return out


def summarise(tid, rows):
    s = {"take": tid, "frames": len(rows)}
    for who in ("her", "lead"):
        for chk in ("hand", "facing", "head"):
            k = f"{who}_{chk}_ok"
            vals = [r[k] for r in rows if r[k] != ""]
            s[f"{who}_{chk}_agree"] = round(float(np.mean(vals)), 3) if vals else None
            s[f"{who}_{chk}_known"] = len(vals)
            rr = runs(rows, k)
            s[f"{who}_{chk}_runs"] = rr
            confs = []
            for a, b in rr:
                for r in rows:
                    if a <= r["frame"] <= b:
                        c = r[f"{who}_{chk}_conf"] if chk in ("facing", "head") else r[f"{who}_hand_conf"]
                        confs += [float(x) for x in str(c).split(";") if x not in ("", "None")]
            s[f"{who}_{chk}_run_conf"] = round(float(np.mean(confs)), 2) if confs else None
    s["verdict"] = "agrees" if not any(s[f"{w}_{c}_runs"] for w in ("her", "lead") for c in ("hand", "facing", "head")) \
        else "disagrees"
    return s


def line(s):
    def part(chk):
        bits = []
        for who in ("her", "lead"):
            rr = s[f"{who}_{chk}_runs"]
            a = s[f"{who}_{chk}_agree"]
            bits.append(f"{who} {'-' if a is None else f'{a:.0%}'}" + (f" runs {rr} (conf {s[f'{who}_{chk}_run_conf']})" if rr else ""))
        return ", ".join(bits)
    return f"{s['take']:26s} {s['verdict']:9s} hands: {part('hand')} | facing: {part('facing')} | face seen: {part('head')}"


def sheet(results, rigs):
    """The flagged runs: per run, its middle frame, the Blender render (the rig's hands marked) beside the take."""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    tiles = []
    for tid, sid, path, rsrc, s, rows in results:
        sh, rr = rigs[sid]
        a0 = sh["frames"][0]
        for who in ("her", "lead"):
            for chk in ("hand", "facing", "head"):
                for a, b in s[f"{who}_{chk}_runs"]:
                    fm = (a + b) // 2
                    row = rr[fm - a0]
                    bx = [min(row["her"]["box"][0], row["lead"]["box"][0]), min(row["her"]["box"][1], row["lead"]["box"][1]),
                          max(row["her"]["box"][2], row["lead"]["box"][2]), max(row["her"]["box"][3], row["lead"]["box"][3])]
                    bx = [int(v) for v in bx]
                    rimg = Image.open(R / rsrc / "final" / f"{fm:04d}.png").convert("RGB")
                    d = ImageDraw.Draw(rimg)
                    for w2 in ("her", "lead"):
                        for side, col in (("L", (80, 220, 80)), ("R", (230, 60, 60))):
                            x, y = row[w2]["hand_px"][side]
                            d.ellipse([x - 7, y - 7, x + 7, y + 7], outline=col, width=3)
                    cap = cv2.VideoCapture(str(path))
                    cap.set(cv2.CAP_PROP_POS_FRAMES, fm - a0)
                    ok, img = cap.read()
                    cap.release()
                    timg = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)) if ok else Image.new("RGB", rimg.size)
                    rc = [r_ for r_ in rows if r_["frame"] == fm][0]
                    lab = (f"{tid} {who} {chk} {a}-{b} (mid {fm}): rig {rc[f'{who}_rig_cat']} "
                           f"{rc[f'{who}_rig_facing']}, take {rc[f'{who}_gen_cat']}; hands {rc[f'{who}_hands']}")
                    pair = Image.new("RGB", (640, 300), (20, 20, 20))
                    for j, im in enumerate((rimg, timg)):
                        c = im.crop(bx)
                        c.thumbnail((320, 280))
                        pair.paste(c, (j * 320, 20))
                    ImageDraw.Draw(pair).text((4, 2), lab[:105], fill=(255, 230, 120), font=f)
                    tiles.append(pair)
    if not tiles:
        return None
    cols = 3
    im = Image.new("RGB", (640 * cols, 300 * ((len(tiles) + cols - 1) // cols)), (10, 10, 10))
    for i, t in enumerate(tiles):
        im.paste(t, ((i % cols) * 640, (i // cols) * 300))
    out = OUT / "flagged.jpg"
    im.save(out, quality=85)
    return out


def run(takes="all", force=False, make_sheet=True, quiet=False):
    OUT.mkdir(parents=True, exist_ok=True)
    sel = [t for t in TAKES if takes == "all" or t[0] in takes.split(",")]
    sel = [(a, b, c, d.replace("SID", b)) for a, b, c, d in sel if c.exists()]
    rigs = {sid: rig(sid) for sid in sorted({t[1] for t in sel})}
    est = None
    results = []
    for tid, sid, path, rsrc in sel:
        csvp, js = OUT / f"{tid}.csv", OUT / f"{tid}.json"
        if not force and csvp.exists() and csvp.stat().st_mtime > path.stat().st_mtime:
            rows = list(csv.DictReader(open(csvp)))
            for r in rows:
                r["frame"] = int(r["frame"])
                for k in list(r):
                    if k.endswith("_ok") and r[k] != "":
                        r[k] = int(r[k])
            s = json.loads(js.read_text())
        else:
            est = est or Estimator()
            rows = check_take(tid, sid, path, est, rigs)
            with open(csvp, "w", newline="") as fh:
                wr = csv.DictWriter(fh, fieldnames=list(rows[0]))
                wr.writeheader()
                wr.writerows(rows)
            s = summarise(tid, rows)
            js.write_text(json.dumps(s, indent=1))
        results.append((tid, sid, path, rsrc, s, rows))
        if not quiet:
            print(line(s), flush=True)
    (OUT / "summary.txt").write_text("\n".join(line(r[4]) for r in results) + f"\n(skipped: {SKIPPED})\n")
    if make_sheet:
        p = sheet(results, rigs)
        if p and not quiet:
            print("flagged runs ->", p.relative_to(ROOT))
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--takes", default="all")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--no-sheet", action="store_true")
    a = ap.parse_args()
    run(a.takes, a.force, not a.no_sheet)


if __name__ == "__main__":
    main()
