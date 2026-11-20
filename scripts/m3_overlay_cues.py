"""M3 overlay kit: the cue frames every Remotion overlay reads, from the M2 timing (no hand-typed frame numbers).

Reads timing/shot_times.json (shot frames, marks) and timing/timing_map.json (beat grid, sung words) and writes
  remotion/src/data/overlay_cues.json   counts, year stamp, per-shot years, the S11 beat pips (bundled into Remotion)
  remotion/public/data/slot_demo_S1.2.json, slot_demo_S8.2.json   made-up perspective moves for the slot line, in the
      format the Blender cameras will export (see "slot_format" in overlay_cues.json)
  remotion/public/data/rec_demo_S2.2.json   a made-up path for the tracking REC dot (S2.2)
and prints a table of every cue against the M2 mark it should land on.

Frames are the edit's: a song time t lands on round(t * fps) - start_frame (scripts/shot_times.py rounds the same way).
Usage: .venv/bin/python -I scripts/m3_overlay_cues.py
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHOTS = json.loads((ROOT / "timing/shot_times.json").read_text())
TMAP = json.loads((ROOT / "timing/timing_map.json").read_text())
WORLD = json.loads((ROOT / "config/world.json").read_text())
FPS = SHOTS["fps"]
SH = SHOTS["shots"]
BEATS = TMAP["beats"]["beats"]
COUNT8 = TMAP["beats"]["count8"]
BAR = TMAP["beats"]["bar"]
W, H = 1920, 1080


def frame_in(shot, t):
    """Frame of song time t, from the start of shot; a word sung just before the cut lands on frame 0."""
    return max(0, round(t * FPS) - SH[shot]["start_frame"])


def line_words(section, i):
    sec = next(s for s in TMAP["sections"] if s["name"] == section)
    return sec["lines"][i]["words"]


def word_t(section, line, w):
    return line_words(section, line)[w]["start"]


# ---------- counts: on the sung words (decisions 6: the marks are the words; the overlay shows what is heard) ----------
CHORUSES = {"Chorus 1": ("S4.1", "S4.2", "S4.3"), "Chorus 2": ("S6.3", "S6.4", "S6.5"),
            "Final Chorus": ("S11.1", "S11.2", "S11.3")}
counts = {}
for sec, (a, b, c) in CHORUSES.items():
    counts[a] = [("1", sec, 0, 0), ("2", sec, 0, 1)]
    counts[b] = [("SUGAR on 3", sec, 1, 0), ("PUSH on 4", sec, 1, 3)]
    # 5&6 builds on the three sung syllables: "Five", "and", "six"
    counts[c] = [("5", sec, 2, 0), ("5&", sec, 2, 1), ("5&6", sec, 2, 2)]
# the bridge's foot taps (S10.5): "Foot going one, two..."
counts["S10.5"] = [("1", "Bridge", 4, 2), ("2", "Bridge", 4, 3)]

count_cues = {}
for shot, toks in counts.items():
    out = []
    for text, sec, li, wi in toks:
        w = line_words(sec, li)[wi]
        out.append({"text": text, "at": frame_in(shot, w["start"]), "word": w["w"], "song_t": w["start"]})
    count_cues[shot] = {"frames": SH[shot]["frames"], "tokens": out}


def beats_in(shot):
    s = SH[shot]
    return [(i, t) for i, t in enumerate(BEATS) if s["song_start"] - 1e-6 <= t < s["song_end"] - 1e-6]


# S11 "counts speed up" (brief S11): under the sung count, eight pips light on the dancers' every beat (count8), so the
# count on screen runs at the beat, twice the sung count's rate, as the montage cuts to a new lead on every count.
for shot in CHORUSES["Final Chorus"]:
    count_cues[shot]["pips"] = [{"at": frame_in(shot, t), "count": COUNT8[i]} for i, t in beats_in(shot)]

# ---------- the year stamp ----------
# The roll (S5.1-S5.2): 2019 holds under "50 / 100", then the years tick on sixteenths of the local beat and land on
# 2025 on the sung "name" (the S5.2 mark: 'Cover +$3/mo'; counter rolls to 2025).
roll_from, roll_to = "S5.1", "S5.2"
land_t = SH[roll_to]["marks"][0]["song_t"]
k = max(i for i, t in enumerate(BEATS) if t <= land_t)
beat = BEATS[k + 1] - BEATS[k]
step = beat / 4
ticks = [{"at": frame_in(roll_from, SH[roll_from]["song_start"]), "year": 2019}]
for n, y in enumerate(range(2020, 2026)):
    t = land_t - (2025 - y) * step
    ticks.append({"at": round(t * FPS) - SH[roll_from]["start_frame"], "year": y, "song_t": round(t, 3)})
roll_frames = SH[roll_to]["end_frame"] - SH[roll_from]["start_frame"]

# The stamp's year per shot, for integration. Off where there is no camera: the opening card on black (S1.1), the
# break's darkness (S9.9), the bridge's clean vector world (S10.x) and the end card (S12.4). Proposed, M3 log draft.
OFF = {"S1.1", "S9.9", "S12.4"} | {k for k in SH if k.startswith("S10.")}
per_shot = {}
for sid, s in SH.items():
    if sid in OFF:
        per_shot[sid] = None
    elif sid in (roll_from, roll_to):
        per_shot[sid] = "roll"
    elif s["year"] == "2019-2025":
        per_shot[sid] = 2025 if s["start_frame"] > SH[roll_to]["start_frame"] else 2019
    else:
        per_shot[sid] = int(s["year"])
# S7.1 is the first 2026 shot (cut list: "Counter 2026"); the M2 table already says so.

# ---------- the slot line demos: a pinhole camera over world.json's middle slot ----------
LANE_Y = WORLD["class_line"]["follow_start_lane_y"]
HALF = WORLD["class_line"]["slot_half_length"]
LINE_HALF_W = 0.02  # m: the glowing line is 4 cm wide on the floor (proposed)


def sub(a, b): return [a[i] - b[i] for i in range(3)]
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def norm(a):
    n = math.sqrt(dot(a, a)); return [x / n for x in a]


def project(cam, target, focal_mm, p, sensor_mm=36.0):
    fwd = norm(sub(target, cam)); right = norm(cross(fwd, [0, 0, 1])); up = cross(right, fwd)
    d = sub(p, cam); z = dot(d, fwd)
    k = focal_mm / sensor_mm * W
    return [W / 2 + k * dot(d, right) / z, H / 2 - k * dot(d, up) / z], z


def slot_frame(cam, target, focal):
    a3, b3 = [-HALF, LANE_Y, 0.0], [HALF, LANE_Y, 0.0]
    (a, za), (b, zb) = project(cam, target, focal, a3), project(cam, target, focal, b3)
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    ws = []
    for p3, p in ((a3, a), (b3, b)):
        q, _ = project(cam, target, focal, [p3[0], p3[1] + LINE_HALF_W, 0.0])
        ws.append(round(2 * abs((q[0] - p[0]) * nx + (q[1] - p[1]) * ny), 2))
    return {"a": [round(a[0], 2), round(a[1], 2)], "b": [round(b[0], 2), round(b[1], 2)], "wa": ws[0], "wb": ws[1]}


def ease(u): return u * u * (3 - 2 * u)


def demo_track(shot, path):
    n = SH[shot]["frames"]
    frames = []
    for f in range(n):
        cam, target, focal = path(ease(f / max(1, n - 1)))
        frames.append(slot_frame(cam, target, focal))
    return {"_doc": "MADE-UP camera move for review (scripts/m3_overlay_cues.py), not a Blender export; same format",
            "shot": shot, "fps": FPS, "width": W, "height": H, "line_half_width_m": LINE_HALF_W, "frames": frames}


def s12_path(u):  # S1.2, wide from the entrance end, a slow push in (the line glows on)
    return [-5.5 + 0.8 * u, -9.0 + 1.2 * u, 3.2 - 0.2 * u], [0.0, 0.0, 0.0], 32.0


def s82_path(u):  # S8.2, the floor warps: an orbit and rise round the slot, the line has to follow the perspective
    ang = math.radians(-118 + 56 * u); r = 7.5 - 1.5 * u
    return [r * math.cos(ang), LANE_Y + r * math.sin(ang), 1.4 + 2.6 * u], [0.6 * u, LANE_Y, 0.0], 28.0 + 6 * u


pub = ROOT / "remotion/public/data"
pub.mkdir(parents=True, exist_ok=True)
for shot, path in (("S1.2", s12_path), ("S8.2", s82_path)):
    (pub / f"slot_demo_{shot}.json").write_text(json.dumps(demo_track(shot, path), separators=(",", ":")) + "\n")

# ---------- the tracking REC dot (S2.2): a made-up path near her head, from the mark on ----------
n = SH["S2.2"]["frames"]
rec = [[round(1020 + 210 * math.sin(2 * math.pi * f / n * 0.9 - 0.6), 1), round(330 + 18 * math.sin(2 * math.pi * f / 40), 1)]
       for f in range(n)]
(pub / "rec_demo_S2.2.json").write_text(json.dumps({
    "_doc": "MADE-UP path for review (scripts/m3_overlay_cues.py): the Follow's head in image pixels, one [x, y] per frame "
            "of the shot; the dot sits beside it. To come from the Blender camera (her head bone projected)",
    "shot": "S2.2", "fps": FPS, "width": W, "height": H, "points": rec}, separators=(",", ":")) + "\n")

# ---------- the bridge (S10): she sits on the sung "sat", picks up on "calls" ----------
bridge = {"sit": {"shot": "S10.1", "at": frame_in("S10.1", word_t("Bridge", 0, 1)), "word": "sat"},
          "answer": {"shot": "S10.3", "at": frame_in("S10.3", word_t("Bridge", 2, 3)), "word": "calls"}}

cues = {
    "_doc": "Generated by scripts/m3_overlay_cues.py from timing/shot_times.json and timing/timing_map.json; rerun after "
            "any M2 rerun. Frames are from each shot's start (round(song_t * fps) - start_frame).",
    "fps": FPS,
    "counts": count_cues,
    "bridge": bridge,
    "year": {"roll": {"from": roll_from, "to": roll_to, "frames": roll_frames, "ticks": ticks,
                      "step_frames": round(step * FPS, 2)},
             "per_shot": per_shot},
    "slot_format": {
        "_doc": "Per-shot JSON in remotion/public/data/: one entry per frame of the shot, image pixels at 1920x1080, y "
                "down. a, b: the line's endpoints projected through the shot camera (clip to the near plane first); "
                "wa, wb: the line's width in pixels at each end (its physical width projected), so it tapers with "
                "depth. Optional per frame: \"on\": 0 to hide.",
        "example": "slot_demo_S8.2.json"},
}
(ROOT / "remotion/src/data").mkdir(parents=True, exist_ok=True)
(ROOT / "remotion/src/data/overlay_cues.json").write_text(json.dumps(cues, indent=1) + "\n")

# ---------- report: each cue against the M2 marks ----------
print("counts (frame in shot; M2 mark in brackets):")
for shot, c in count_cues.items():
    marks = [m["frame_in_shot"] for m in SH[shot].get("marks", [])]
    print(f"  {shot:6s} {c['frames']:3d} f  " + "  ".join(f"{t['text']}@{t['at']}" for t in c["tokens"]) + f"   [{marks}]"
          + (f"  pips {[p['at'] for p in c['pips']]}" if "pips" in c else ""))
print(f"year roll {roll_from}-{roll_to}: {roll_frames} f, step {step * FPS:.2f} f: "
      + ", ".join(f"{t['year']}@{t['at']}" for t in ticks) + f"  (S5.1 is {SH[roll_from]['frames']} f; mark at "
      f"{SH[roll_from]['frames'] + SH[roll_to]['marks'][0]['frame_in_shot']})")
off = [k for k, v in per_shot.items() if v is None]
print(f"bridge: sits on 'sat' at S10.1 f{bridge['sit']['at']}, answers on 'calls' at S10.3 f{bridge['answer']['at']}")
print(f"stamp off on {len(off)} shots: {', '.join(off)}")
for shot in ("S1.2", "S8.2"):
    d = json.loads((pub / f"slot_demo_{shot}.json").read_text())
    f0, f1 = d["frames"][0], d["frames"][-1]
    print(f"slot demo {shot}: {len(d['frames'])} f, a {f0['a']} -> {f1['a']}, b {f0['b']} -> {f1['b']}, "
          f"w {f0['wa']}/{f0['wb']} -> {f1['wa']}/{f1['wb']} px")
