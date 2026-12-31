"""M5 stage 3, the Blender animatic's driver (config/m5_animatic.json; decisions 68 stage 3). No generation anywhere.

Commands (repo root, .venv/bin/python -I scripts/m5/animatic.py <cmd> [--slice slice1] ...):
  pin      the accepted rig pinned from its commit (config rig_pin) into scratch/m5_animatic/pinroot, the rest of the
           repo symlinked beside it (blender/m5_animatic.py imports dance and dance_steps from there)
  poses    the crowd's poses per span window (blender/m5_animatic.py --what poses: blender/m5_crowd_poses.py's solve,
           read-only on the rig), the slice's windows, every group, at most --procs Blender processes
  render   the slice's shots, each its own Blender process (blender/m5_animatic.py --what shot), at most --procs at once;
           each waits, before its renders, for any other project's Blender render on the GPU (nvidia-smi) to finish.
           --shots picks shots; the config's "last" shots go at the end of the queue
  tracks   the overlays' per-frame data from the real cameras: S2.2's REC dot on her head, S1.2's slot line, chorus 1's
           arrow (remotion/public/data/animatic/*.json)
  overlays the slice's overlay layer through the M3 kit (remotion/src/animatic, node remotion/animatic_render.mjs):
           a transparent ProRes 4444 at 960x540 over the slice's song frames
  edit     per-shot mp4s (renders/m5/animatic/<shot>/<shot>.mp4), the tape's pause, the slice cut to the draft with the
           overlays (renders/m5/animatic/m5_animatic_<slice>.mp4)
  sheet    the contact sheet (review/m5_animatic_<slice>.jpg): one frame per shot, labelled with shot, beats and year
  check    the checks table per shot (renders/m5/animatic/checks_<slice>.json and .md)
"""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
A = json.loads((ROOT / "config/m5_animatic.json").read_text())
CAM_ROOT = ROOT / A["cameras_snapshot"]["dir"] if A.get("cameras_snapshot") else ROOT     # (as blender/m5_animatic.py)
CAMS = json.loads((CAM_ROOT / "config/m5_cameras.json").read_text())
SHOTS = json.loads((ROOT / "timing/shot_times.json").read_text())
TMAP = json.loads((ROOT / "timing/timing_map.json").read_text())
OUT = ROOT / A["out"]
LOGS = OUT / "logs"
FPS = A["fps"]
BEATS = TMAP["beats"]["beats"]


def beat_at(t):
    """The beat (fractional index into the grid) at song time t."""
    import bisect
    i = bisect.bisect_right(BEATS, t) - 1
    if i < 0:
        return (t - BEATS[0]) / (BEATS[1] - BEATS[0])
    if i >= len(BEATS) - 1:
        return len(BEATS) - 1 + (t - BEATS[-1]) / (BEATS[-1] - BEATS[-2])
    return i + (t - BEATS[i]) / (BEATS[i + 1] - BEATS[i])


def time_of(b):
    i = int(math.floor(b))
    i = max(0, min(len(BEATS) - 2, i))
    return BEATS[i] + (b - i) * (BEATS[i + 1] - BEATS[i])


def slice_shots(name, want=None):
    S = A["slices"][name]
    shots = [s for s in S["shots"] if s not in S.get("last", [])] + list(S.get("inserts", [])) + list(S.get("last", []))
    if want:
        w = want.split(",")
        bad = [s for s in w if s not in shots]
        if bad:
            raise SystemExit(f"not in {name}: {bad}")
        shots = w                      # (the order given: the queue's order)
    return shots


# ---------------------------------------------------------------- nothing is overwritten (CLAUDE.md: nothing is deleted)

_STAMP = time.strftime("%Y%m%d_%H%M%S")


def aside(p, copy=False):
    """Move (or copy) what a step is about to write over to archive/m5_animatic_superseded/runs/<this run's time>/<its path>. A link is
    moved as a link, so the step's write makes a new file and never goes through it onto what it points at; a path inside a linked
    folder that leads out of the repo is refused. Returns where it went, or None if there was nothing."""
    p = Path(p)
    if not p.exists() and not p.is_symlink():
        return None
    q0 = Path(os.path.abspath(p))
    if q0.is_relative_to(ROOT):
        real = q0.parent.resolve()
        if not real.is_relative_to(ROOT.resolve()):
            raise SystemExit(f"{q0} leads out of the repo through a linked folder ({real}): refusing to move it or write there")
        rel = q0.relative_to(ROOT)
    else:
        rel = Path("outside") / q0.relative_to(q0.anchor)
    q = ROOT / "archive/m5_animatic_superseded/runs" / _STAMP / rel
    n = 0
    while q.exists() or q.is_symlink():
        n += 1
        q = q.with_name(f"{rel.name}.{n}")
    q.parent.mkdir(parents=True, exist_ok=True)
    if copy and not p.is_symlink():
        shutil.copytree(p, q, symlinks=True) if p.is_dir() else shutil.copy2(p, q)
    else:
        shutil.move(str(p), str(q))
    return q


# ---------------------------------------------------------------- pin

def cmd_pin(a):
    P = A["rig_pin"]
    d = ROOT / P["dir"]
    if d.exists():
        aside(d)
    d.mkdir(parents=True)
    pinned = set(P["files"])
    pinned_dirs = {Path(f).parts[0] for f in pinned}
    for e in sorted(ROOT.iterdir()):
        if e.name in (".git", "scratch") or e.name in pinned_dirs:
            continue
        (d / e.name).symlink_to(e)
    for top in sorted(pinned_dirs):
        (d / top).mkdir()
        for e in sorted((ROOT / top).iterdir()):
            if f"{top}/{e.name}" in pinned or e.name == "__pycache__":
                continue
            (d / top / e.name).symlink_to(e)
    rep = {}
    for f in sorted(pinned):
        src = subprocess.run(["git", "show", f"{P['commit']}:{f}"], cwd=ROOT, check=True, capture_output=True).stdout
        (d / f).write_bytes(src)
        work = (ROOT / f).read_bytes()
        rep[f] = {"bytes": len(src), "working_copy_differs": work != src}
    (d / "PIN.json").write_text(json.dumps({"commit": P["commit"], "files": rep, "made": time.strftime("%Y-%m-%d %H:%M")}, indent=1))
    print(json.dumps(rep, indent=1))


# ---------------------------------------------------------------- the Blender jobs

def blender_cmd(args, threads=4):
    return ["blender", "-b", "--factory-startup", "-t", str(threads), "--python", str(ROOT / ("blender/m5_shot.py" if "shot" in args else "blender/m5_animatic.py")), "--"] + args


DETACH_TAIL = False


def run_pool(jobs, procs):
    """jobs: [(tag, argv, logpath)]: at most procs at once; returns {tag: returncode}. With DETACH_TAIL (render
    --detach-tail) the driver returns once its queue is empty, leaving its last jobs running, so a next driver chained
    after it fills the slots they free (it counts them as other Blenders)."""
    LOGS.mkdir(parents=True, exist_ok=True)
    running, rc = [], {}
    q = list(jobs)
    while q or (running and not DETACH_TAIL):
        # the cap: this pool's jobs plus any other Blender of this pipeline already running (an earlier driver's), and
        # renders/m5/animatic/logs/procs.txt, if present, lowers or raises it while the pool runs (the machine's RAM)
        cap = procs
        pf = LOGS / "procs.txt"
        if pf.exists():
            try:
                cap = int(pf.read_text().strip())
            except ValueError:
                pass
        mine = {r[1].pid for r in running}
        other = [int(x) for x in subprocess.run(["pgrep", "-f", r"blender/m5_(animatic|shot)\.py --"], capture_output=True,
                                                text=True).stdout.split() if int(x) not in mine]
        while q and len(running) + len(other) < cap:
            tag, argv, log = q.pop(0)
            fh = open(log, "w")
            p = subprocess.Popen(argv, cwd=ROOT, stdout=fh, stderr=subprocess.STDOUT, env=dict(os.environ, OMP_NUM_THREADS="2"))
            running.append((tag, p, fh, time.time()))
            print(f"[{time.strftime('%H:%M:%S')}] start {tag} pid {p.pid} -> {log.relative_to(ROOT)}", flush=True)
        time.sleep(5)
        for r in list(running):
            tag, p, fh, t0 = r
            if p.poll() is not None:
                fh.close()
                rc[tag] = p.returncode
                running.remove(r)
                print(f"[{time.strftime('%H:%M:%S')}] done {tag} rc {p.returncode} in {time.time() - t0:.0f} s", flush=True)
    return rc


def cmd_poses(a):
    names = a.windows.split(",") if a.windows else []
    if not names:
        S = A["slices"][a.slice]
        lo, hi = S["frames"]
        names = [k for k, v in A["spans"].items() if not k.startswith("_") and v["frames"][0] <= hi and v["frames"][1] >= lo]
    jobs = []
    for w in names:
        for g in A["spans"][w].get("crowd_groups", list(range(A["crowd_groups"]))):
            out = OUT / "poses" / f"{w}_g{g}.json"
            if out.exists() and not a.force:
                continue
            for old in (out, out.with_suffix(".npz"), LOGS / f"poses_{w}_g{g}.log"):
                aside(old)
            jobs.append((f"poses {w} g{g}", blender_cmd(["--what", "poses", "--window", w, "--groups", str(g)], threads=2),
                         LOGS / f"poses_{w}_g{g}.log"))
    print(f"{len(jobs)} pose jobs")
    rc = run_pool(jobs, a.procs)
    bad = {k: v for k, v in rc.items() if v}
    print("failed:", bad or "none")


def cmd_kit(a):
    """The slice's shots that are the M3 overlay kit's own compositions (config placeholders <shot>.kit: the bridge's vector
    world, the end card): rendered by remotion/kit_render.mjs at the animatic's size, the frames written on the song's frame
    numbers into <shot>/frames/ (the composition's last frame held if it is shorter than the shot), and a shot.json record."""
    from PIL import Image
    for s in slice_shots(a.slice, a.shots):
        K = A["placeholders"].get(s, {}).get("kit")
        if not K:
            continue
        f0, f1 = shot_range(s)
        sd = OUT / s
        (sd / "frames").mkdir(parents=True, exist_ok=True)
        mp4 = sd / "kit.mp4"
        for old in (mp4, sd / "frames", sd / "kit_frames", sd / "shot.json", LOGS / f"kit_{s}.log"):
            aside(old)
        (sd / "frames").mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        r = subprocess.run(["nice", "-n", "10", "node", "remotion/kit_render.mjs", K["composition"], str(mp4), str(A["size"][0] / W1),
                            json.dumps(K.get("props", {}))], cwd=ROOT, capture_output=True, text=True)
        (LOGS / f"kit_{s}.log").write_text(r.stdout + r.stderr)
        if r.returncode:
            print(f"{s}: kit render failed, see {LOGS / f'kit_{s}.log'}")
            continue
        tmp = sd / "kit_frames"
        tmp.mkdir()
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(mp4), str(tmp / "%05d.png")], check=True)
        got = sorted(tmp.glob("*.png"))
        for i, f in enumerate(range(f0, f1 + 1)):
            src = got[min(i, len(got) - 1)]
            Image.open(src).convert("RGB").save(sd / "frames" / f"{f:04d}.png")
        rec = {"shot": s, "status": "kit", "kit": K["composition"], "props": K.get("props", {}), "frames": [f0, f1],
               "year": CAMS["shots"][s]["year"], "composition_frames": len(got), "held_last": max(0, (f1 - f0 + 1) - len(got)),
               "render": {"rendered": f1 - f0 + 1, "copied": 0, "mean_s": round((time.time() - t0) / (f1 - f0 + 1), 3)},
               "crowd": {"dressed": [], "culled": []}, "wall_s": round(time.time() - t0, 1)}
        (sd / "shot.json").write_text(json.dumps(rec, indent=1))
        print(f"{s}: {K['composition']} {len(got)} f -> frames {f0}-{f1} in {time.time() - t0:.0f} s")


def cmd_render(a):
    shots = [s for s in slice_shots(a.slice, a.shots) if not (A["placeholders"].get(s, {}).get("card") or A["placeholders"].get(s, {}).get("kit"))]
    jobs = []
    for s in shots:
        argv = ["--what", "shot", "--shot", s]
        if a.frames:                # (a part: what the range holds is copied aside, the rest stays)
            x0, x1 = (int(v) for v in a.frames.split("-"))
            for f in range(x0, x1 + 1):
                aside(OUT / s / "frames" / f"{f:04d}.png", copy=True)
            aside(OUT / s / f"shot_{a.frames}.json", copy=True)
        elif a.test:
            aside(OUT / s / "shot_test.json", copy=True)
            aside(OUT / s / "frames", copy=True)
        else:
            aside(OUT / s)
        aside(LOGS / f"shot_{s}{'_test' if a.test else ''}.log")
        for k in montage_jobs(s):
            aside(LOGS / f"shot_{s}_k{k}.log")
        if a.frames:
            argv += ["--frames", a.frames]
        if a.samples:
            argv += ["--samples", str(a.samples)]
        if a.test:
            argv += ["--test"]
        jobs.append((f"shot {s}", blender_cmd(argv, threads=a.threads), LOGS / f"shot_{s}{'_test' if a.test else ''}.log"))
        for k, (va, vb) in sorted(montage_jobs(s).items()):
            jobs.append((f"shot {s} k{k}", blender_cmd(["--what", "shot", "--shot", s, "--variant", str(k), "--frames", f"{va}-{vb}"]
                                                         + (["--samples", str(a.samples)] if a.samples else []), threads=a.threads),
                         LOGS / f"shot_{s}_k{k}.log"))
    rc = run_pool(jobs, a.procs)
    print("failed:", {k: v for k, v in rc.items() if v} or "none")



# ---------------------------------------------------------------- tracks (the overlays' data from the real cameras)

W1, H1 = 1920, 1080          # the kit's composition size: tracks are in its pixels
PUB = ROOT / "remotion/public/data/animatic"
SPAN_OF = [(k, v["frames"]) for k, v in A["spans"].items() if not k.startswith("_") and v.get("class")]


def joints_at(name, rf):
    """A class dancer's 66 keypoints at a (fractional) rig frame, from the accepted span's joints.npz."""
    import numpy as np
    for k, (a_, b_) in SPAN_OF:
        if a_ <= rf <= b_ + 1:
            Z = np.load(ROOT / "renders/m3/dance" / k / "joints.npz")
            fr = Z["frames"]
            K = Z[f"kp_{name}"]
            i = int(np.clip(np.searchsorted(fr, rf) - 1, 0, len(fr) - 2))
            u = (rf - fr[i]) / (fr[i + 1] - fr[i])
            return K[i] * (1 - u) + K[i + 1] * u
    raise KeyError(rf)


def project(M, lens, sw, P, size=(W1, H1)):
    import numpy as np
    Mi = np.linalg.inv(np.asarray(M))
    P = np.atleast_2d(P)
    Q = (np.c_[P, np.ones(len(P))] @ Mi.T)[:, :3]
    z = -Q[:, 2]
    s = lens / (sw / 2.0)
    x = Q[:, 0] / z * s
    y = Q[:, 1] / z * s * (size[0] / size[1])
    return np.c_[(x + 1) / 2 * size[0], (1 - y) / 2 * size[1]], z


def cam_npz(sid):
    import numpy as np
    return np.load(CAM_ROOT / CAMS["shots"][sid]["path"])


def pause_info():
    """S4.1's pause: the first song frame the rig's time stops, the rig frame it stops on (camera.npz rig_frames)."""
    import numpy as np
    P = A["tape"]["pause"]
    Z = cam_npz(P["shot"])
    rf = Z["rig_frames"]
    i = int(np.argmax(np.isclose(rf, rf.max())))
    return int(Z["frames"][i]), float(rf[i]), Z["matrix_world"][i], float(Z["lens"]), float(Z["sensor_width"])


def cmd_tracks(a):
    import numpy as np
    PUB.mkdir(parents=True, exist_ok=True)
    rep = {}
    # S2.2: the REC dot on her head (the mean of nose, eyes and ears), every frame of the shot as the kit counts it
    st = SHOTS["shots"]["S2.2"]
    Z = cam_npz("S2.2")
    fr = [int(x) for x in Z["frames"]]
    pts = []
    for f in range(st["start_frame"], st["end_frame"]):
        k = fr.index(min(max(f, fr[0]), fr[-1]))
        head = joints_at("follow3", float(Z["rig_frames"][k]))[[0, 14, 15, 16, 17]].mean(0)
        px, z = project(Z["matrix_world"][k], float(Z["lens"]), float(Z["sensor_width"]), head)
        pts.append([round(float(px[0][0]), 1), round(float(px[0][1]), 1)])
    aside(PUB / "rec_S2.2.json", copy=True)
    (PUB / "rec_S2.2.json").write_text(json.dumps({"_doc": "S2.2's REC dot: the Follow's head (renders/m3/dance/verse1 joints, the mean of nose, eyes and ears) through the shot's camera (renders/m5/cameras/S2.2/camera.npz), 1920x1080 px, one [x, y] per frame of the shot (scripts/m5/animatic.py tracks)", "shot": "S2.2", "width": W1, "height": H1, "points": pts}, separators=(",", ":")))
    rep["rec_S2.2"] = {"frames": len(pts), "first": pts[0], "last": pts[-1],
                       "inside": sum(1 for x, y in pts if 0 <= x <= W1 and 0 <= y <= H1)}
    rep["track_S2.2"] = track_frame("S2.2")
    # S1.2: the slot line, the Follow's lane end to end (config/world.json class_line), through the shot's camera
    WORLD = json.loads((ROOT / "config/world.json").read_text())
    LY = WORLD["class_line"]["follow_start_lane_y"]
    HALF = WORLD["class_line"]["slot_half_length"]
    HW = 0.02
    rep["slot_S1.2"] = slot_track("S1.2", LY, HALF, HW)
    # S8.2: her slot by then (lane 1 after two rotations, the main couple as placed): her pelvis's mean y over the shot
    Zc = np.load(ROOT / "renders/m3/dance/clones/joints.npz")
    st8 = SHOTS["shots"]["S8.2"]
    sel = [i for i, f in enumerate(Zc["frames"]) if st8["start_frame"] <= f < st8["end_frame"]]
    K8 = Zc["kp_follow3"][sel]
    LY8 = float(((K8[:, 8, 1] + K8[:, 11, 1]) / 2).mean())
    her = slot_track("S8.2", LY8, HALF, HW)
    # (her slot by then falls below S8.2's frame: the line is drawn on the class line, as S1.2's and the kit's demo; A-question)
    rep["slot_S8.2"] = dict(slot_track("S8.2", LY, HALF, HW), class_line_y=LY, her_lane_y=round(LY8, 3), her_lane_px=[her["a"], her["b"]])
    # S4.1: the arrow, on the frozen frame: from her (her sternum) through the joined hands toward Lead 2's chest
    arrow_track(rep)
    print(json.dumps(rep, indent=1))


def track_frame(shot):
    """Decisions 100 (human interventions 38): the camcorder-style tracking frame round the Follow in S2.2, from the real
    camera's projection of her head and torso (nose, eyes and ears with a head's radius, shoulders, hips), padded, then
    low-passed (a Gaussian over config track.sigma_frames, no jitter) and kept clear of the REC corner and the year stamp.
    1920x1080 px, one box [x0, y0, x1, y1] per frame of the shot -> remotion/public/data/animatic/track_<shot>.json"""
    import numpy as np
    T_ = A["track"]
    st = SHOTS["shots"][shot]
    Z = cam_npz(shot)
    fr = [int(x) for x in Z["frames"]]
    boxes = []
    for f in range(st["start_frame"], st["end_frame"]):
        k = fr.index(min(max(f, fr[0]), fr[-1]))
        K = joints_at("follow3", float(Z["rig_frames"][k]))
        head = K[[0, 14, 15, 16, 17]].mean(0)
        M, lens, sw = Z["matrix_world"][k], float(Z["lens"]), float(Z["sensor_width"])
        pts = np.array([head + [0, 0, T_["head_r"]], head - [0, 0, T_["head_r"]], K[2], K[5], K[8], K[11], K[1]])
        px, z = project(M, lens, sw, pts)
        # a head's radius sideways, in pixels at the head's depth
        hp, _ = project(M, lens, sw, np.array([head]))
        Mi = np.linalg.inv(np.asarray(M))
        right = (np.asarray(M)[:3, 0])
        hs, _ = project(M, lens, sw, np.array([head + right * T_["head_r"]]))
        r_px = abs(hs[0][0] - hp[0][0])
        x0, x1 = min(px[:, 0].min(), hp[0][0] - r_px), max(px[:, 0].max(), hp[0][0] + r_px)
        y0, y1 = px[:, 1].min(), px[:, 1].max()
        pad = T_["pad"] * max(x1 - x0, y1 - y0)
        boxes.append([x0 - pad, y0 - pad, x1 + pad, y1 + pad])
    # clear of the REC corner (top left) and the year stamp (bottom right): the edges kept inside the safe frame and off
    # those two labels' boxes, then low-passed (so the clamps leave no corners: a mean of values inside the bounds stays in)
    B = np.array(boxes)
    sx0, sy0, sx1, sy1 = T_["safe"]
    B[:, [0, 2]] = np.clip(B[:, [0, 2]], sx0, sx1)
    B[:, [1, 3]] = np.clip(B[:, [1, 3]], sy0, sy1)
    rx0, ry0, rx1, ry1 = T_["rec_box"]
    yx0, yy0, yx1, yy1 = T_["year_box"]
    for b_ in B:
        if b_[0] < rx1 and b_[1] < ry1:          # (overlapping REC: the top below it)
            b_[1] = max(b_[1], ry1 + 12)
        if b_[2] > yx0 and b_[3] > yy0:          # (overlapping the year: the bottom above it)
            b_[3] = min(b_[3], yy0 - 12)
    sg = T_["sigma_frames"]
    w = np.exp(-0.5 * (np.arange(-3 * sg, 3 * sg + 1) / sg) ** 2)
    w /= w.sum()
    Bs = np.stack([np.convolve(np.pad(B[:, i], (3 * sg, 3 * sg), mode="edge"), w, mode="valid") for i in range(4)], 1)
    jit = float(np.abs(np.diff(Bs, 2, axis=0)).max()) if len(Bs) > 2 else 0.0
    out = {"_doc": "S2.2's tracking frame round the Follow (decisions 100): her head and torso through the shot's camera, padded, Gaussian low-passed, kept clear of REC and the year stamp; [x0, y0, x1, y1] px at 1920x1080 per frame of the shot (scripts/m5/animatic.py tracks)",
           "shot": shot, "width": W1, "height": H1, "boxes": [[round(float(v), 1) for v in b_] for b_ in Bs]}
    aside(PUB / f"track_{shot}.json", copy=True)
    (PUB / f"track_{shot}.json").write_text(json.dumps(out, separators=(",", ":")))
    return {"frames": len(Bs), "first": out["boxes"][0], "last": out["boxes"][-1], "max_second_diff_px": round(jit, 2)}


def slot_track(shot, LY, HALF, HW):
    import numpy as np
    st = SHOTS["shots"][shot]
    Z = cam_npz(shot)
    fr = [int(x) for x in Z["frames"]]
    frames = []
    for f in range(st["start_frame"], st["end_frame"]):
        k = fr.index(min(max(f, fr[0]), fr[-1]))
        M, lens, sw = Z["matrix_world"][k], float(Z["lens"]), float(Z["sensor_width"])
        P3 = np.array([[-HALF, LY, 0.0], [HALF, LY, 0.0], [-HALF, LY + HW, 0.0], [HALF, LY + HW, 0.0]])
        px, z = project(M, lens, sw, P3)
        a_, b_ = px[0], px[1]
        d = b_ - a_
        n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) or 1.0)
        wa = 2 * abs(float((px[2] - a_) @ n))
        wb = 2 * abs(float((px[3] - b_) @ n))
        frames.append({"a": [round(float(a_[0]), 2), round(float(a_[1]), 2)], "b": [round(float(b_[0]), 2), round(float(b_[1]), 2)],
                       "wa": round(wa, 2), "wb": round(wb, 2), **({} if (z > 0).all() else {"on": 0})})
    aside(PUB / f"slot_{shot}.json", copy=True)
    (PUB / f"slot_{shot}.json").write_text(json.dumps({"_doc": f"{shot}'s slot line from the shot's own camera (renders/m5/cameras/{shot}/camera.npz): the Follow's lane (config/world.json class_line) end to end on the floor, 4 cm wide, 1920x1080 px (scripts/m5/animatic.py tracks; the kit's slot_format)", "shot": shot, "width": W1, "height": H1, "line_half_width_m": HW, "frames": frames}, separators=(",", ":")))
    return {"frames": len(frames), "a": frames[0]["a"], "b": frames[0]["b"], "hidden_frames": sum(1 for x in frames if x.get("on") == 0)}


def arrow_track(rep):
    import numpy as np
    f_p, rf_p, M, lens, sw = pause_info()
    her = joints_at("follow3", rf_p)
    him = joints_at("lead2", rf_p)
    hw_ = [(i, j, float(np.linalg.norm(her[i] - him[j]))) for i in (4, 7) for j in (4, 7)]
    hw_.sort(key=lambda x: x[2])
    joined = [x for x in hw_ if x[2] < 0.2]
    hands = np.mean([(her[i] + him[j]) / 2 for i, j, _ in (joined or hw_[:1])], axis=0)
    her_st = (her[2] + her[5]) / 2 * 0.75 + (her[8] + her[11]) / 2 * 0.25
    his_st = (him[2] + him[5]) / 2 * 0.75 + (him[8] + him[11]) / 2 * 0.25
    p0 = her_st
    p2 = hands + (his_st - hands) * 0.8
    px, z = project(M, lens, sw, np.array([p0, hands, p2]))
    st = SHOTS["shots"]["S4.1"]
    sec = next(s_ for s_ in TMAP["sections"] if s_["name"] == "Chorus 1")
    reel = next(w for w in sec["lines"][0]["words"] if w["w"].lower().startswith(A["tape"]["arrow"]["word"]))
    at = max(0, round(reel["start"] * FPS) - st["start_frame"])
    ctrl = 2 * px[1] - 0.5 * (px[0] + px[2])        # the quadratic's control point, so the curve passes through the hands
    arrow = {"_doc": "chorus 1's arrow (decisions 76): Lead 2's pull drawn from her toward him along the joined hands, on S4.1's frozen frame (camera.npz at the pause's first frame, rig frame from rig_frames; renders/m3/dance/chorus1 joints), 1920x1080 px; at: the frame of the sung 'reel' in S4.1 (scripts/m5/animatic.py tracks)",
             "points": [[round(float(x), 1), round(float(y), 1)] for x, y in (px[0], ctrl, px[2])],
             "through_hands": [round(float(px[1][0]), 1), round(float(px[1][1]), 1)],
             "at": at, "draw": A["tape"]["arrow"]["draw_frames"], "until": st["frames"],
             "pause_song_frame": f_p, "rig_frame": rf_p, "joined": [[f"follow3 {'RL'[i == 7]}", f"lead2 {'RL'[j == 7]}", round(d_, 3)] for i, j, d_ in joined],
             "reel_t": reel["start"]}
    aside(PUB / "arrow_S4.1.json", copy=True)
    (PUB / "arrow_S4.1.json").write_text(json.dumps(arrow, indent=1))
    rep["arrow_S4.1"] = {k: arrow[k] for k in ("points", "through_hands", "at", "pause_song_frame", "rig_frame", "joined")}


# ---------------------------------------------------------------- overlays (the kit, in song time)

def cue_layers(name):
    """The slice's overlay layers in song frames: the cut list's overlay column through the M3 kit's cues."""
    S = A["slices"][name]
    lo, hi = S["frames"]
    CUE = json.loads((ROOT / "remotion/src/data/overlay_cues.json").read_text())
    NJ = json.loads((ROOT / "config/notes.json").read_text())
    NOTES = NJ["notes"]                                                                      # what each number counts, and whose it is (decisions 276)
    sh = SHOTS["shots"]

    def mark(s, i=0):
        return sh[s]["marks"][i]["frame_in_shot"]

    def L(kind, s, props=None, frm=None, frames=None):
        return {"kind": kind, "from": sh[s]["start_frame"] if frm is None else frm, "frames": frames or sh[s]["frames"],
                "props": props or {}, "shot": s}
    layers = []
    want = set(S["shots"])
    if "S1.1" in want:
        layers.append(L("OpeningCard", "S1.1"))
    # the year stamp: on every shot from S1.2 (decisions 9), the per-shot years; consecutive shots of one year merged
    run = None
    for s in S["shots"]:
        y = None if s in A["year_rolls"] else CUE["year"]["per_shot"].get(s)
        if isinstance(y, int):
            if run and run["props"]["year"] == y and run["from"] + run["frames"] == sh[s]["start_frame"]:
                run["frames"] += sh[s]["frames"]
            else:
                run = {"kind": "YearStamp", "from": sh[s]["start_frame"], "frames": sh[s]["frames"], "props": {"year": y}, "shot": s}
                layers.append(run)
    # (S1.2's and S8.2's slot line is in the scene now, decisions 101: no Remotion slot line)
    if "S1.4" in want:
        layers.append(L("Rec", "S1.4"))
    if "S2.2" in want:
        # decisions 100: REC stays in the corner (the camcorder's own display); a tracking frame follows her from the mark
        layers.append(L("Rec", "S2.2"))
        layers.append(L("TrackFrame", "S2.2", {"src": "data/animatic/track_S2.2.json", "at": mark("S2.2")}))
    if "S2.4" in want:
        layers.append(L("Stat", "S2.4", {"text": "71 / 100", "at": mark("S2.4"), **NOTES["S2.4"]}))
    if "S3.1" in want:
        layers.append(L("Rotate", "S3.1", {"at": mark("S3.1"), "hold": 54}))
    for s in ("S4.1", "S4.2", "S4.3"):
        if s in want:
            c = CUE["counts"][s]
            layers.append(L("Counts", s, {"tokens": c["tokens"]}))
    if "S4.1" in want:
        f_p, _, _, _, _ = pause_info()
        st = sh["S4.1"]
        layers.append({"kind": "PauseGlyph", "from": f_p, "frames": st["end_frame"] - f_p, "props": {}, "shot": "S4.1"})
        layers.append(L("TapeArrow", "S4.1", {"src": "data/animatic/arrow_S4.1.json"}))
    if "S4.6" in want:
        layers.append(L("Banner", "S4.6", {"at": mark("S4.6"), "top": 22}))
    # slice 2 (the kit's Root: the year roll S5.1-S5.2, Stat S5.1, Modal S5.6, ROTATE S6.1, counts S6.3-S6.5, LowerThird
    # S7.1 and S7.3, Stat S7.3; S5.2's door sign is the hall's own card in the picture, not the pinned overlay)
    for s, R_ in A["year_rolls"].items():                                                    # the counter's two rolls: 2019 stands alone, with 2019's number (decisions 280)
        if s in want:
            layers.append({"kind": "YearStamp", "from": sh[s]["start_frame"], "frames": R_["frames"], "props": {"ticks": R_["ticks"]}, "shot": s})
    if "S4.7c" in want:
        layers.append(L("Stat", "S4.7c", {"text": "50 / 100", "at": 4, **NOTES["S4.7c"]}))
    if "S5.6" in want:
        layers.append(L("Modal", "S5.6", {"at": mark("S5.6", 0)}))
    if "S6.1" in want:
        layers.append(L("Rotate", "S6.1", {"at": mark("S6.1"), "hold": 54}))
    for s in ("S6.3", "S6.4", "S6.5"):
        if s in want:
            layers.append(L("Counts", s, {"tokens": CUE["counts"][s]["tokens"]}))
    if "S7.1" in want:
        layers.append(L("LowerThird", "S7.1", {"text": "Partner 3: sponsored", "at": mark("S7.1"), **NOTES["S7.1"]}, frames=111))
    if "S7.3" in want:
        layers.append(L("LowerThird", "S7.3", {"text": "Partner 4: efficiency", "at": mark("S7.3")}))
        layers.append(L("Stat", "S7.3", {"text": "7 in 10", "at": mark("S7.3"), **NOTES["S7.3"]}))
    # slice 4 (the kit's Root: the counts with their beat pips S11.1-S11.3, the final "Rotate." on the freeze S12.3; the
    # bridge's caption and taps and the end card are in their own kit compositions, the shots' pictures)
    for s in ("S11.1", "S11.2", "S11.3"):
        if s in want:
            c = CUE["counts"][s]
            layers.append(L("Counts", s, dict({"tokens": c["tokens"]}, **({"pips": c["pips"]} if c.get("pips") else {}))))
    if "S12.3" in want:
        layers.append(L("Rotate", "S12.3", {"variant": "final", "at": mark("S12.3"), "place": "lowerLeft"}))
    if "S10.3" in want:                                                                    # under the caption drawn into the bridge's picture (132-874, 126-246), there from the cut on
        layers.append(L("SourceNote", "S10.3", {"x": 130, "y": 270, "at": -10, **NOTES["S10.3"]}))
    # slice 3 (the kit's Root: SlotLine S8.2, LowerThird S8.3, Caption S9.1 and S9.3, StatusPage S9.6)

    if "S8.3" in want:
        layers.append(L("LowerThird", "S8.3", {"text": "Partner 5: the one writing this song", "at": mark("S8.3"), **NOTES["S8.3"]}))
    if "S9.1" in want:
        layers.append(L("Caption", "S9.1", {"text": "Mar 2026: social media addiction verdict", "at": mark("S9.1"), **NOTES["S9.1"]}))
    if "S9.3" in want:
        layers.append(L("Caption", "S9.3", {"text": "Nov 3: data center measures", "at": mark("S9.3"), **NOTES["S9.3"]}))
    for n in NJ["lyrics"]:                                                                   # what a lyric refers to (decisions 277)
        if n["shot"] in want:
            f0, f1 = n["frames"]
            layers.append(L(n["kind"], n["shot"], {k: v for k, v in n.items() if k not in ("shot", "frames", "kind")}, frm=f0, frames=f1 - f0 + 1))
    # (S9.6's status page is on the DJ laptop's screen in the picture, decisions 97 A11: no full-frame overlay)
    for l_ in layers:
        l_["from"] -= lo
    return {"frames": hi - lo + 1, "layers": layers}


def cmd_overlays(a):
    od = OUT / ("overlays_full" if a.full else "overlays")                                   # full: 1920 x 1080, for look_edit.py
    od.mkdir(parents=True, exist_ok=True)
    props = cue_layers(a.slice)
    lj = od / f"{a.slice}.json"
    out = od / f"{a.slice}_overlay.mov"
    for old in (lj, out, LOGS / f"overlays_{a.slice}.log"):
        aside(old)
    lj.write_text(json.dumps(props, indent=1))
    scale = 1.0 if a.full else A["size"][0] / W1
    t0 = time.time()
    r = subprocess.run(["nice", "-n", "10", "node", "remotion/animatic_render.mjs", str(lj), str(out), str(scale)], cwd=ROOT,
                       capture_output=True, text=True)
    (LOGS / f"overlays_{a.slice}.log").write_text(r.stdout + r.stderr)
    print(r.stdout[-2000:], r.stderr[-2000:])
    print(f"overlays {out.relative_to(ROOT)} in {time.time() - t0:.0f} s, rc {r.returncode}")


# ---------------------------------------------------------------- edit

def montage_source(f):
    """Solve D's montage (renders/m3/dance/montage.json cuts): the variant k a song frame shows (each cut: from its beat to
    its b_end the picture is its 'to'), or None for D's own picture."""
    mp = ROOT / "renders/m3/dance/montage.json"
    if not mp.exists():
        return None
    M = json.loads(mp.read_text())
    # (the frame's start, as scripts/m5/camera_plan.py's montage_slot reads it: its camera.npz cuts where this says, so the
    # picture and the camera change on the same frame. Read at the frame's middle, as it was until slice 4, the picture
    # changed a frame before the camera in S11.1, S11.2 and S11.3)
    b = beat_at(f / FPS)
    for c in M.get("cuts", []):
        if "b_end" in c and c["b"] <= b < c["b_end"]:
            return None if c["to"] == "D" else int(c["to"][1:])
    return None


def montage_jobs(s):
    """The variant renders a shot needs: {k: (first frame, last frame)} over the frames its picture is variant k."""
    f0, f1 = shot_range(s)
    need = {}
    if not (CAMS["shots"][s].get("camera") or {}).get("montage"):
        return need                  # (as the camera plan: the variants are the montage shots' own; every other shot is solve D)
    for f in range(f0, f1 + 1):
        k = montage_source(f)
        if k is not None:
            a_, b_ = need.get(k, (f, f))
            need[k] = (min(a_, f), max(b_, f))
    return need


def over_inserts(s):
    """The edit inserts laid over a main shot (config/m5_cameras.json edit_inserts, over: true): {song frame: insert's shot}."""
    out = {}
    for i, v in CAMS.get("edit_inserts", {}).items():
        if isinstance(v, dict) and v.get("over") and v.get("from") == s:
            a_, b_ = shot_range(i)
            for f in range(a_, b_ + 1):
                if f in out:
                    raise SystemExit(f"two inserts over frame {f}: {out[f]}, {i}")
                out[f] = i
    return out


def shot_range(s):
    C = CAMS["shots"][s]
    if C["status"] == "paper":
        st = SHOTS["shots"][s]
        return st["start_frame"], st["end_frame"] - 1
    return tuple(C["frames"])


def beats_of(s):
    C = CAMS["shots"][s]
    return C.get("beats") or C.get("b")


def vhs(img, k, rng, V, i=0, base=None):
    """A consumer tape's pause on a frozen frame (config tape.vhs): bands of tracking noise drifting slowly down the frame
    (base: their starting rows and speeds, drawn once per shot), a gentle line wobble, chroma bleed, the bottom lines
    rolled (head switching), fine noise; k: 0-1 strength (the resume's settle fades it); i: the frame's index."""
    import numpy as np
    from PIL import Image
    a_ = np.asarray(img).astype(np.float32)
    H, W = a_.shape[:2]
    out = a_.copy()
    # a gentle wobble: a smooth horizontal offset down the frame, its phase moving with the frame
    yy = np.arange(H)
    j = (V["jitter_px"] * k * (np.sin(yy / 23.0 + i * 0.9) * 0.6 + np.sin(yy / 7.0 + i * 2.3) * 0.4)).round().astype(int)
    for y in np.nonzero(j)[0]:
        out[y] = np.roll(out[y], j[y], axis=0)
    c = max(1, int(round(V["chroma_px"] * k)))
    out[:, :, 0] = np.roll(out[:, :, 0], c, axis=1)
    out[:, :, 2] = np.roll(out[:, :, 2], -c, axis=1)
    if base is None:
        base = [(rng.random() * H, rng.uniform(1.5, 4.0), int(rng.integers(V["band_h"][0], V["band_h"][1]))) for _ in range(V["bands"])]
    for y_start, speed, h in base:
        y0 = int((y_start + speed * i) % H)
        y1 = min(H, y0 + h)
        n = rng.random((y1 - y0, W, 1)) * 255
        out[y0:y1] = out[y0:y1] * (1 - 0.6 * k) + n * 0.6 * k
        out[y0:y1] = np.roll(out[y0:y1], int(rng.integers(-18, 18)), axis=1)
    r = int(V["bottom_roll_px"] * k)
    if r:
        out[H - r:] = np.roll(out[H - r:], int(rng.integers(20, 60)), axis=1) * 0.7 + rng.random((r, W, 1)) * 255 * 0.3
    out = out + rng.normal(0, 255 * V["noise"] * 0.35 * k, out.shape)
    out = out * (1 - 0.06 * k) + 255 * 0.04 * k
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def label_text(s):
    C = CAMS["shots"][s]
    b = beats_of(s)
    ph = A["placeholders"].get(s, {}).get("label")
    pv = A.get("provisional", {}).get(s)
    if pv:
        ph = f"{ph}  |  {pv}" if ph else pv
    t = f"{s}  beats {b[0]:g}-{b[1]:g}  {C['year']}"
    if A["placeholders"].get(s, {}).get("kit"):
        t += "  the M3 kit's composition"
    if s in A.get("camera_override", {}):
        t += "  stand-in camera (decisions 93 C29)"
    return t, ph


def plan_of(s):
    """The shot's camera entry, with a camera_override's hidden, cleared and checks in place of the config's."""
    C = CAMS["shots"][s]
    OV = A.get("camera_override", {}).get(s)
    if not OV:
        return C
    ch = json.loads((ROOT / OV["from"]).read_text())[s]
    return dict(C, hidden=list(ch["chosen"].get("class_hidden", [])), crowd_cleared_for_crew=list(ch["chosen"].get("cleared", [])),
                checks=ch.get("checks", C.get("checks")))


def cmd_edit(a):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    shots = slice_shots(a.slice, a.shots)
    order = [s for s in A["slices"][a.slice]["shots"] if s in shots]
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 13)
    fontb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 18)
    V = A["tape"]["vhs"]
    seed = json.loads((ROOT / "config/seeds.json").read_text())["m5_animatic"]
    made = {}
    for s in ([] if a.mux_only else order):
        f0, f1 = shot_range(s)
        fd = OUT / s / "frames"
        MONTAGE_SHOTS[s] = bool(montage_jobs(s))
        blk = A["s1_1"]["black_until"] if s == "S1.1" else -1
        card = A["placeholders"].get(s, {}).get("card")
        if card:
            blk = f1 + 1                      # (a card: no picture yet, the label on dark grey)
        over = over_inserts(s)
        outside = [f for f in over if not f0 <= f <= f1]
        if outside:
            raise SystemExit(f"{s}: an insert's frames outside the shot: {outside[0]}-{outside[-1]} of {f0}-{f1}")
        gaps = [i for i in sorted(set(over.values())) if not all((OUT / i / "frames" / f"{f:04d}.png").exists() for f, j in over.items() if j == i)]
        if gaps:
            print(f"{s}: insert not rendered, its main shot's picture kept: {gaps}", flush=True)
        over = {f: i for f, i in over.items() if i not in gaps}
        lab_i = {i: label_text(i) for i in set(over.values())}
        have = [f for f in range(f0, f1 + 1) if (fd / f"{f:04d}.png").exists() or f < blk or f in over]
        if len(have) != f1 - f0 + 1:
            print(f"{s}: {len(have)} of {f1 - f0 + 1} frames; skipped")
            continue
        ed = (Path(a.preview) if a.preview else OUT) / s / "frames_edit"
        aside(ed)
        ed.mkdir(parents=True, exist_ok=True)
        lab_ph = label_text(s)
        rng = np.random.default_rng(seed + A["slices"][a.slice]["shots"].index(s))
        base = [(rng.random() * A["size"][1], rng.uniform(1.5, 4.0), int(rng.integers(V["band_h"][0], V["band_h"][1])))
                for _ in range(V["bands"])]
        sj = json.loads((OUT / s / "shot.json").read_text()) if (OUT / s / "shot.json").exists() else {}
        frozen = {fr: fz for fr, _, fz in sj.get("time_map", [])}
        for i, f in enumerate(range(f0, f1 + 1)):
            if f < blk:
                im = Image.new("RGB", tuple(A["size"]), (20, 20, 22) if card else (0, 0, 0))  # S1.1's black; a card's grey
            else:
                k_, f_ = (montage_source(f), f) if MONTAGE_SHOTS.get(s) else (None, f)
                if MONTAGE_SHOTS.get(s) and f == f0 and f < f1 and montage_source(f) != montage_source(f + 1):
                    # (a one-frame remnant of the last slot at the shot's first frame, a hair before the cut beat: at S11.3
                    # the k4 couple again, at S11.6a D's own picture with its lead hidden: the shot opens on its first slot)
                    k_, f_ = montage_source(f + 1), f + 1
                src_ = (OUT / s / f"variant_k{k_}" / "frames") if k_ is not None else fd
                if f in over:                       # (decisions 120: the insert's beat, cut in and back out on its frames)
                    src_, f_ = OUT / over[f] / "frames", f
                im = Image.open(src_ / f"{f_:04d}.png").convert("RGB")
            if s == A["tape"]["pause"]["shot"] and frozen.get(f):
                im = vhs(im, 1.0, rng, V, i, base)
            elif s == A["tape"]["slowed"]["shot"] and i < V["settle_frames"]:
                im = vhs(im, 1.0 - i / V["settle_frames"], rng, V, i, base)
            if A["edit"]["burn_in"]:
                d = ImageDraw.Draw(im)
                lab, ph = lab_i[over[f]] if f in over else lab_ph
                tw = d.textlength(lab, font=font)
                x = (im.width - tw) / 2
                d.rectangle([x - 6, 4, x + tw + 6, 22], fill=(0, 0, 0))
                d.text((x, 6), lab, font=font, fill=(150, 150, 150))
                if ph:
                    tw = d.textlength(ph, font=fontb)
                    x = (im.width - tw) / 2
                    y = im.height / 2 - 14 if card else 28
                    d.rectangle([x - 10, y, x + tw + 10, y + 28], fill=(0, 0, 0))
                    d.text((x, y + 3), ph, font=fontb, fill=(230, 200, 60))
            im.save(ed / f"{i:04d}.png", compress_level=1)
        mp4 = (Path(a.preview) if a.preview else OUT) / s / f"{s}.mp4"
        aside(mp4)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", str(ed / "%04d.png"),
                        "-c:v", "libx264", "-crf", str(A["edit"]["crf"]), "-pix_fmt", "yuv420p", "-r", str(FPS), str(mp4)], check=True)
        made[s] = f1 - f0 + 1
        print(f"{s}: {mp4.resolve().relative_to(ROOT)} ({f1 - f0 + 1} f)", flush=True)
    if a.shots or a.preview:
        return
    # the slice: the shots in order, the overlay layer over them, the draft under them
    S = A["slices"][a.slice]
    lo, hi = S["frames"]
    missing = [s for s in S["shots"] if not (OUT / s / f"{s}.mp4").exists()]
    cover = []
    nxt = lo
    for s in S["shots"]:
        f0, f1 = shot_range(s)
        if f0 != nxt:
            raise SystemExit(f"gap before {s}: {nxt} -> {f0}")
        nxt = f1 + 1
        cover.append((s, f0, f1))
    if nxt != hi + 1:
        raise SystemExit(f"the slice ends at {nxt - 1}, config {hi}")
    lst = OUT / f"{a.slice}_concat.txt"
    lines = []
    tmp = OUT / "_missing"
    tmp.mkdir(exist_ok=True)
    for s, f0, f1 in cover:
        p = OUT / s / f"{s}.mp4"
        if not p.exists():
            # a marked gap: grey with the shot's label, so the cut keeps its length
            q = tmp / f"{s}.mp4"
            aside(q)
            txt = f"{s} not rendered yet".replace(":", "")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                            f"color=c=0x202020:s={A['size'][0]}x{A['size'][1]}:r={FPS}:d={(f1 - f0 + 1) / FPS}",
                            "-vf", f"drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf:text='{txt}':fontcolor=0xe6c83c:fontsize=22:x=(w-tw)/2:y=(h-th)/2",
                            "-frames:v", str(f1 - f0 + 1), "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(q)], check=True)
            p = q
        lines.append(f"file '{p}'")
    aside(lst)
    lst.write_text("\n".join(lines) + "\n")
    pic = OUT / f"{a.slice}_picture.mp4"
    aside(pic)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(pic)], check=True)
    ov = OUT / "overlays" / f"{a.slice}_overlay.mov"
    out = ROOT / S["out"]
    aside(out)
    dur = (hi - lo + 1) / FPS
    audio = ROOT / A["edit"]["audio"]
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-i", str(pic)]
    if ov.exists():
        cmd += ["-i", str(ov)]
    cmd += ["-ss", f"{lo / FPS:.6f}", "-t", f"{dur:.6f}", "-i", str(audio)]
    if ov.exists():
        cmd += ["-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]", "-map", "[v]", "-map", "2:a"]
    else:
        cmd += ["-map", "0:v", "-map", "1:a"]
    cmd += ["-map_chapters", "-1", "-map_metadata", "-1"]        # (the draft's Logic tempo chapter stays out)
    cmd += ["-c:v", "libx264", "-crf", str(A["edit"]["crf"]), "-c:a", "aac", "-b:a", "256k", "-r", str(FPS),
            "-frames:v", str(hi - lo + 1), str(out)]
    subprocess.run(cmd, check=True)
    print(f"{out.relative_to(ROOT)}: {hi - lo + 1} f, {dur:.3f} s; overlays {'in' if ov.exists() else 'MISSING'}; "
          f"not rendered: {missing or 'none'}")


# ---------------------------------------------------------------- sheet

def cmd_sheet(a):
    from PIL import Image, ImageDraw, ImageFont
    S = A["slices"][a.slice]
    shots = S["shots"] + list(S.get("inserts", []))
    tw, th = 480, 270
    cols = 4
    rows_ = math.ceil(len(shots) / cols)
    pad = 34
    sheet = Image.new("RGB", (cols * tw, rows_ * (th + pad)), (16, 16, 16))
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 15)
    for i, s in enumerate(shots):
        f0, f1 = shot_range(s)
        fm = (f0 + f1) // 2
        if s in A.get("sheet_frames", {}):
            fm = A["sheet_frames"][s]                     # (S1.1: the door open, not the black; S9.9: the phone lit)
        p = OUT / s / "frames_edit" / f"{fm - f0:04d}.png"
        if not p.exists():
            p = OUT / s / "frames" / f"{fm:04d}.png"
        x, y = (i % cols) * tw, (i // cols) * (th + pad)
        if p.exists():
            sheet.paste(Image.open(p).convert("RGB").resize((tw, th)), (x, y + pad))
        d = ImageDraw.Draw(sheet)
        b = beats_of(s)
        PHs = A["placeholders"].get(s, {})
        ph = " PLACEHOLDER" if PHs.get("label") else (" KIT" if PHs.get("kit") else "")
        d.text((x + 6, y + 8), f"{s}  beats {b[0]:g}-{b[1]:g}  {CAMS['shots'][s]['year']}  f{fm}{ph}", font=font, fill=(235, 235, 235))
    out = ROOT / S["sheet"]
    aside(out)
    sheet.save(out, quality=88)
    print(out.relative_to(ROOT), sheet.size)


# ---------------------------------------------------------------- checks

BANNED = {8, 23, 43}
WCHK = {}
MONTAGE_SHOTS = {}
HALL_BANNED = {2}          # fig 2: only the silhouette in the window across the street, never in the hall (decisions 91 K12)
HINTED = ["camcorder", "camera", "clock", "9:00", "coat", "ring", "note", "window", "red light", "envelope", "notice",
          "dust", "phone", "clicker", "monitor", "tapes", "sign"]


def word_frames():
    out = []
    for sec in TMAP["sections"]:
        for li, line in enumerate(sec["lines"]):
            for w in line["words"]:
                out.append((sec["name"], li, w["w"], w["start"]))
    return out


def tape_rig_beat(b):
    SEQ = json.loads((ROOT / "config/m5_sequence.json").read_text())
    for s in SEQ.get("tape", {}).get("segments", []):
        if s["b0"] - 1e-6 <= b < s["b1"] - 1e-6:
            return s["rig"] + (b - s["b0"]) * s["speed"]
    return b


def SPANS_OF(sj):
    return A["spans"].get(sj.get("window"), {})


def cmd_check(a):
    S = A["slices"][a.slice]
    CC = json.loads((ROOT / "config/m5_crowd_cast.json").read_text())["dancers"]
    M5CAST = json.loads((ROOT / "config/m5_cast.json").read_text())["dancers"]
    lay = json.loads((OUT / "overlays" / f"{a.slice}.json").read_text()) if (OUT / "overlays" / f"{a.slice}.json").exists() else cue_layers(a.slice)
    global WCHK
    wp = OUT / f"windowcheck_{a.slice}.json"
    WCHK = json.loads(wp.read_text()) if wp.exists() else {}
    rows, res = [], {}
    for s in S["shots"] + list(S.get("inserts", [])):
        C = plan_of(s)
        f0, f1 = shot_range(s)
        sj_p = OUT / s / "shot.json"
        r = {"shot": s, "frames": f"{f0}-{f1}", "status": C["status"]}
        if A["placeholders"].get(s, {}).get("card"):
            r["state"] = "a card: " + A["placeholders"][s]["label"]
            rows.append(r)
            continue
        if A["placeholders"].get(s, {}).get("kit"):
            kj = OUT / s / "shot.json"
            r["state"] = (f"the M3 kit's {A['placeholders'][s]['kit']['composition']} (its vector world; no hall, no dancers)"
                          + ("" if kj.exists() else ": NOT RENDERED"))
            rows.append(r)
            continue
        if not sj_p.exists():
            r["state"] = "not rendered"
            rows.append(r)
            continue
        sj = json.loads(sj_p.read_text())
        blk = A["s1_1"]["black_until"] if s == "S1.1" else -1
        nfr = sum(1 for f in range(f0, f1 + 1) if (OUT / s / "frames" / f"{f:04d}.png").exists() or f < blk)
        r["frames_ok"] = nfr == f1 - f0 + 1
        # 1. the camera plan: the matrix at three frames, the lens; hidden and cleared people absent
        cc = sj.get("camera_check", {})
        devs = {k: v["max_abs_dev"] for k, v in cc.items()}
        frozen = [k for k, v in cc.items() if v.get("frozen")]
        lens_ok = all(abs(v["lens"] - v["plan_lens"]) < 1e-3 for v in cc.values())
        dev_ok = all(v < 1e-4 for k, v in devs.items() if k not in frozen)
        hidden = set(C.get("hidden") or [])
        cleared = set(C.get("crowd_cleared_for_crew") or [])
        dressed = set(sj["crowd"]["dressed"])
        class_hidden = set(sj.get("class_hidden", []))
        class_names = set(sj.get("class_people", {}))
        rx = sj.get("camera_reindexed")
        if rx:
            r["camera"] = ("ok" if lens_ok else "FAIL") + f" (the plan's path re-indexed by the new tape's rig time, rig {rx['from_rig']} -> {rx['to_rig']}: {max(devs.values()):.4f} m off the plan's frame-for-frame matrix"
        else:
            r["camera"] = ("ok" if dev_ok and lens_ok else "FAIL") + f" ({len(cc)} frames, max dev {max(devs.values()) if devs else 'n/a'}"
        r["camera"] += f", frozen {frozen})" if frozen else ")"
        # (A19, decisions 106: the camera file the shot was rendered on against the plan's file now, and the rig pin)
        cf = sj.get("camera_file")
        if cf:
            import hashlib
            now = hashlib.sha256((ROOT / cf["path"]).read_bytes()).hexdigest()[:16] if (ROOT / cf["path"]).exists() else None
            r["camera_file"] = "ok (the plan's file as rendered)" if now == cf["sha256_16"] else f"STALE (rendered on {cf['sha256_16']}, the plan's is {now})"
        else:
            r["camera_file"] = "n/a (a stand-in camera)" if (C["status"] == "paper" or s in A.get("camera_override", {})) else "n/a (rendered before the record)"
        r["rig_pin"] = sj.get("rig_pin", "before the record")
        # (the standing check, decisions 135: the built rig's shoulders, elbows and wrists against joints.npz, over 0.5 cm fails)
        rv = sj.get("rig_vs_joints_cm")
        if rv is None:
            r["rig_vs_joints"] = "not recorded (rendered before the check)"
        elif not rv["compared"]:
            r["rig_vs_joints"] = "n/a (nobody compared)"
        else:
            r["rig_vs_joints"] = (f"ok (max {rv['max_cm']:.2f} cm, {rv['compared']} joint readings)" if (rv["max_cm"] or 0) <= 0.5
                                  else f"FAIL {list(rv['over_0.5'].items())[:3]}")
            # (the folded thumb, config/m5_thumb_tuck.json: what the check left out must be those thumb joints in those frames, nothing else)
            sk = rv.get("thumb_tuck_skipped")
            if sk is not None:
                tp = ROOT / "config/m5_thumb_tuck.json"
                TC = json.loads(tp.read_text()) if tp.exists() else {"windows": []}
                solve = "final" if SPANS_OF(sj).get("clone_rig") else "class"
                may = {}
                for w in (TC["windows"] if TC.get("enabled") else []):
                    if w["solve"] == solve:
                        for nm_ in ("RightHandThumb2", "RightHandThumb3", "RightHandThumb3 tip"):
                            may.setdefault(f"{w['lead']} {nm_}", set()).update(range(w["frames"][0] + 1, w["frames"][3]))
                bad = {k: [f for f in v if f not in may.get(k, ())][:3] for k, v in sk.items() if any(f not in may.get(k, ()) for f in v)}
                r["rig_vs_joints"] += (f"; folded thumb left out: {sum(len(v) for v in sk.values())} readings, all in config windows" if sk and not bad
                                       else f"; FAIL left out beyond the config: {bad}" if bad else "; nothing left out")
        miss_h = sorted((hidden & class_names) - class_hidden)
        leak = sorted(dressed & (hidden | cleared))
        CLn = sj.get("clones")
        if isinstance(CLn, dict):
            # the clone floor: a hidden name is a slot's instance left out (or a solved dancer hidden)
            miss_h = sorted(hidden - set(CLn["hidden_slots"]) - class_hidden)
        r["hidden_absent"] = "ok" if not miss_h and not leak else f"FAIL {miss_h + leak}"
        r["hidden_n"] = f"{len(hidden & class_names)} class + {len(hidden - class_names)} crowd hidden, {len(cleared)} cleared"
        # 2. the Follow
        fp = sj.get("class_people", {}).get("follow3", {})
        if not sj.get("class_people"):
            r["follow"] = "n/a (no floor in the shot)"
        elif False:
            pass
        if sj.get("class_people"):
            r["follow"] = "ok fig 17" if fp.get("fig") == 17 and fp.get("donor") is None and "follow3" not in class_hidden else \
            ("hidden by plan" if "follow3" in class_hidden else f"FAIL {fp}")
            sc_ = sj.get("scene") or {}
            if sc_.get("kind") in ("door", "s13"):
                r["follow"] = ("ok fig 17, the scene's Follow (the class's copy out)" if sc_.get("vs_rig_export_m", {}).get("follow3") == 0.0
                               else f"FAIL the scene's Follow off the rig's export: {sc_.get('vs_rig_export_m')}")
        # 3. banned figures
        figs = set()
        for n, p in sj.get("class_people", {}).items():
            if n in class_hidden:
                continue
            figs.add(p["donor"] if p["donor"] is not None else p["fig"])
        figs |= {CC[n]["fig"] if n in CC else A["leavers"]["rackside"]["fig"] for n in dressed}
        figs |= {p["fig"] for p in sj.get("perimeter", [])}
        figs |= {int(k) for k in sj.get("figures_in_scene", {})}
        fis = sj.get("figures_in_scene", {})
        if fis.get("2") and all(n.startswith("fig_02_seated_phone") for n in fis["2"]) and A.get("year_hall", {}).get(sj["year"], sj["year"]) in ("2025", "2026"):
            figs.discard(2)          # (fig 2 is the silhouette in the window across the street, ballroom.py's apartment: allowed)
            r["fig2"] = "the window across the street only"
        bad = sorted((figs & BANNED) | (figs & HALL_BANNED))
        r["banned"] = "ok" if not bad else f"FAIL {bad}"
        r["figs_n"] = len(figs)
        # 4. a dark-skinned dancer in view where the plan says
        plan = (C.get("checks") or {}).get("2_dark", {})
        dk = sj.get("dark_in_frame", {})
        seen = {k: len(v) for k, v in dk.items()}
        need = plan.get("pass") is True and not plan.get("exempt")
        if sj.get("clones") is not None:
            r["dark"] = "exempt: the clone floor (" + ("no floor in frame" if not isinstance(sj["clones"], dict) else
                                                       f"{sj['clones']['instances']} instances") + ")"
        elif C["status"] == "paper":
            r["dark"] = "paper: " + (C.get("dark_rule") or "")
        else:
            okd = all(n > 0 for n in seen.values()) if seen else False
            r["dark"] = ("ok" if okd else ("FAIL" if need else "n/a")) + f" {seen}"
        # 6. the tape
        if s in ("S4.1", "S4.2", "S4.3"):
            errs = []
            for fr, t, fz in sj["time_map"]:
                b_screen = beat_at(fr / FPS)
                b_rig = beat_at(t / FPS)
                errs.append(abs(b_rig - tape_rig_beat(b_screen)) if not fz else 0.0)
            r["tape"] = f"max {max(errs):.3f} beats off the plan's tape"
        # the window across the street (decisions 97): seen where, in what state; lit wherever seen from S7.4 on
        WC = WCHK.get(s)
        lit_from = A.get("window_rule", {}).get("lit_from_frame", 10 ** 9)
        if WC:
            bad = [int(f_) for f_, v in WC["per_frame"].items() if v["seen"] and int(f_) >= lit_from and v["state"] != "lit"]
            r["window"] = (f"seen at {WC['frames_seen']} of {WC['frames_checked']} frames ({WC['max_points_seen']}/9 points), "
                           f"{'/'.join(WC['states'])}" if WC["frames_seen"] else f"not seen ({'/'.join(WC['states'])})")
            r["window"] = ("FAIL " if bad else "") + r["window"]
        else:
            wa = sj.get("window_across", {})
            r["window"] = ("seen " if any(v["seen"] for v in wa.values()) else "not seen ") + \
                "/".join(sorted({v["state"] for v in wa.values()})) if wa else "n/a"
        r["s_per_frame"] = sj["render"]["mean_s"]
        r["rendered"] = sj["render"]["rendered"]
        r["copied"] = sj["render"]["copied"]
        r["culled"] = len(sj["crowd"]["culled"])
        r["dressed"] = len(dressed)
        r["perimeter"] = len(sj.get("perimeter", []))
        r["gpu_wait_s"] = sj.get("gpu_wait_s")
        r["wall_s"] = sj.get("wall_s")
        rows.append(r)
    res["shots"] = rows
    # 5. the overlays against the beat grid and the sung words
    W_ = word_frames()
    cue = []
    lo = S["frames"][0]
    sh = SHOTS["shots"]
    for l_ in lay["layers"]:
        k = l_["kind"]
        start = l_["from"] + lo
        P = l_.get("props", {})
        if k == "Counts":
            for t_ in P["tokens"]:
                f_ = start + t_["at"]
                wf = round(t_["song_t"] * FPS)
                cue.append({"overlay": f"{t_['text']} ({l_['shot']})", "song_frame": f_, "on": f"'{t_['word']}' at {t_['song_t']:.3f} s (f{wf})",
                            "beat": round(beat_at(f_ / FPS), 2), "off_frames": f_ - wf})
        elif k in ("Stat", "Rotate", "Banner", "TrackFrame", "Modal", "LowerThird") or (k == "Rec" and P.get("trackFrom") is not None):
            at = P.get("at", P.get("trackFrom"))
            f_ = start + at
            m = sh[l_["shot"]]["marks"][0]
            wf = round(m["song_t"] * FPS)
            cue.append({"overlay": f"{k} {P.get('text', '')} ({l_['shot']})".replace("  ", " "), "song_frame": f_,
                        "on": f"mark '{m['what'][:48]}' at {m['song_t']:.3f} s (f{wf})", "beat": round(beat_at(f_ / FPS), 2),
                        "off_frames": f_ - wf})
        elif k == "TapeArrow":
            ar = json.loads((PUB / "arrow_S4.1.json").read_text())
            f_ = start + ar["at"]
            wf = round(ar["reel_t"] * FPS)
            cue.append({"overlay": "arrow (S4.1)", "song_frame": f_, "on": f"'reel' at {ar['reel_t']:.3f} s (f{wf})",
                        "beat": round(beat_at(f_ / FPS), 2), "off_frames": f_ - wf})
        elif k == "PauseGlyph":
            cue.append({"overlay": "pause glyph (S4.1)", "song_frame": start, "on": "the pause's first frozen frame (beat 73.8)",
                        "beat": round(beat_at(start / FPS), 2), "off_frames": round(start - time_of(73.8) * FPS, 2)})
        else:
            cue.append({"overlay": f"{k} {P.get('year', '')} ({l_['shot']})", "song_frame": start, "on": f"{l_['shot']}'s cut",
                        "beat": round(beat_at(start / FPS), 2), "off_frames": start - sh[l_["shot"]]["start_frame"]})
    res["cues"] = cue
    # the count cards true through the tape: the rig's beat shown when each count's word is sung
    cards = []
    tm = {}
    for s in S["shots"]:
        q = OUT / s / "shot.json"
        if q.exists():
            for fr, t, _ in json.loads(q.read_text()).get("time_map", []):       # (a kit shot has none)
                tm[fr] = (t, s)
    for l_ in lay["layers"]:
        if l_["kind"] != "Counts":
            continue
        for t_ in l_["props"]["tokens"]:
            wf = round(t_["song_t"] * FPS)
            if wf in tm:
                rb = beat_at(tm[wf][0] / FPS)
                cf = l_["from"] + lo + t_["at"]
                rc = beat_at(tm[cf][0] / FPS) if cf in tm else None
                cards.append({"card": t_["text"], "word": t_["word"], "song_frame": f"{wf} ({tm[wf][1]})",
                              "rig_beat_shown": round(rb, 2), "danced_count": round((rb - 72) % 8 + 1, 2),
                              "card_frame": cf, "count_at_card": round((rc - 72) % 8 + 1, 2) if rc is not None else None,
                              "count_next_frame": round((beat_at(tm[cf + 1][0] / FPS) - 72) % 8 + 1, 2) if cf + 1 in tm else None})
    res["cards_through_tape"] = cards
    # 7. nothing captioned that is only hinted
    texts = []
    for l_ in lay["layers"]:
        P = l_.get("props", {})
        for key in ("text", "year"):
            if key in P:
                texts.append(str(P[key]))
        for t_ in P.get("tokens", []):
            texts.append(t_["text"])
        if l_["kind"] == "OpeningCard":
            texts += ["Every glitch here is intended", "the repo link"]
        if l_["kind"] == "Banner" and "text" not in P:
            texts.append("1 new dance request")
        if l_["kind"] == "Rotate" and "text" not in P:
            texts.append("ROTATE")
        if l_["kind"] == "Rec":
            texts.append("REC")
    hits = sorted({h for t_ in texts for h in HINTED if h in t_.lower()})
    # the crowd's colours the same in every shot (the tint cycle advanced over the culled, hidden and cleared)
    tint_of, clash = {}, []
    for s in S["shots"]:
        q = OUT / s / "shot.json"
        if not q.exists():
            continue
        for n, t_ in json.loads(q.read_text()).get("crowd_tints", {}).items():
            k = json.dumps(t_)
            if n in tint_of and tint_of[n][0] != k:
                clash.append([n, tint_of[n][1], s])
            tint_of.setdefault(n, (k, s))
    res["crowd_tints"] = {"dancers": len(tint_of), "clashes": clash}
    # the perimeter the same people on the same spots in every shot of a year
    per = {}
    for s in S["shots"]:
        q = OUT / s / "shot.json"
        if q.exists():
            sj = json.loads(q.read_text())
            per.setdefault(sj["year"], {}).setdefault(json.dumps(sj.get("perimeter", [])), []).append(s)
    res["perimeter_sets"] = {y: [{"people": len(json.loads(k)), "shots": v} for k, v in d.items()] for y, d in per.items()}
    res["captions"] = {"texts": sorted(set(texts)), "hinted_words_found": hits,
                       "burn_in": "working labels only: shot, beats, year; PLACEHOLDER lines describe the picture column"}
    aside(OUT / f"checks_{a.slice}.json")
    aside(OUT / f"checks_{a.slice}.md")
    (OUT / f"checks_{a.slice}.json").write_text(json.dumps(res, indent=1))
    # the tables, as markdown
    md = ["| Shot | Frames | Camera vs plan | Camera file, rig pin | Hidden and cleared absent | Follow | Banned figs | Dark-skinned in view | Tape | Window across the street | s/frame |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in rows:
        if r.get("state"):
            md.append(f"| {r['shot']} | {r['frames']} | {r['state']} | | | | | | | | |")
            continue
        md.append(f"| {r['shot']} | {r['frames']}{'' if r['frames_ok'] else ' MISSING'} ({r['rendered']} rendered, {r['copied']} copied) | {r['camera']} | "
                  f"{r.get('camera_file', '')}, {r.get('rig_pin', '')}; the built rig: {r.get('rig_vs_joints', '')} | "
                  f"{r['hidden_absent']} ({r['hidden_n']}) | {r['follow']} | {r['banned']} ({r['figs_n']} figures) | {r['dark']} | "
                  f"{r.get('tape', '')} | {r.get('window', '')} | {r['s_per_frame']} |")
    md += ["", "| Overlay | Song frame | Beat | On | Off (frames) |", "| --- | --- | --- | --- | --- |"]
    for c in cue:
        md.append(f"| {c['overlay']} | {c['song_frame']} | {c['beat']} | {c['on']} | {c['off_frames']} |")
    md += ["", "| Card | Word | Song frame | Rig beat shown | Danced count at the word | Card on at | Count then | Next frame |",
           "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for c in cards:
        md.append(f"| {c['card']} | {c['word']} | {c['song_frame']} | {c['rig_beat_shown']} | {c['danced_count']} | {c['card_frame']} | "
                  f"{c['count_at_card']} | {c['count_next_frame']} |")
    (OUT / f"checks_{a.slice}.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print(json.dumps({k: res[k] for k in ("crowd_tints", "perimeter_sets", "captions")}, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd")
    ap.add_argument("--slice", default="slice1")
    ap.add_argument("--shots", default="")
    ap.add_argument("--windows", default="")
    ap.add_argument("--procs", type=int, default=3)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--frames", default="")
    ap.add_argument("--samples", type=int, default=0)
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--preview", default="", help="edit: the shots' frames and mp4s here (scratch) instead of renders/m5/animatic; no slice is cut")
    ap.add_argument("--full", action="store_true", help="overlays: at 1920 x 1080 in overlays_full, for look_edit.py")
    ap.add_argument("--mux-only", action="store_true", help="edit: the slice from the per-shot mp4s already made")
    ap.add_argument("--detach-tail", action="store_true", help="render/poses: return once the queue is empty (see run_pool)")
    a = ap.parse_args()
    global DETACH_TAIL
    DETACH_TAIL = a.detach_tail
    fn = globals().get(f"cmd_{a.cmd}")
    if fn is None:
        raise SystemExit(f"unknown command {a.cmd}")
    fn(a)


if __name__ == "__main__":
    main()
