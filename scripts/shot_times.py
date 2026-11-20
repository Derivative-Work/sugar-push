"""M2: resolve every shot cue (config/shot_cues.json) to song time, video time and frames: timing/shot_times.json.

Adapted from All Systems Operational's scripts/shot_times.py (commit 701009f; from Ever Present's and The Distillation
Job's). Changes: the brief's Cut list tab (docs/cut_list.md, S1.1-S12.4) instead of a shot list, with lettered inserts
checked against it; no lead-in (the song starts the video); bar cues ('bar:<n>[.<beat>]'); snapping that falls back
from the bar's 1 to the nearest beat, and 'beat_before'; the dancers' count (1-8) and the year on screen for each
shot; the end card after the music. Cue syntax: the _doc in config/shot_cues.json.
Usage: .venv/bin/python -I scripts/shot_times.py
"""
import json
import re
from pathlib import Path

CUES, TIMING, OUT = Path("config/shot_cues.json"), Path("timing/timing_map.json"), Path("timing/shot_times.json")
MAX_DOWNBEAT_SNAP = 0.45
MARK_EARLY_S = 0.2  # sung pickups run up to about a fifth of a second ahead of the bar


def line(tm, section, li):
    return next(s for s in tm["sections"] if s["name"] == section)["lines"][int(li)]


def nearest(ts, t):
    return min(range(len(ts)), key=lambda k: abs(ts[k] - t))


def resolve(cue, tm, starts):
    b = tm["beats"]
    if cue.startswith("t:"):
        return float(cue[2:]), cue
    if cue.startswith("bar:"):
        bar, _, beat = cue[4:].partition(".")
        i = next(k for k in range(len(b["beats"])) if b["bar"][k] == int(bar) and b["beat_in_bar"][k] == int(beat or 1))
        return b["beats"][i], f"bar {bar}.{beat or 1}"
    if cue.startswith("event:"):
        parts = cue.split(":")
        v = tm["events"][parts[1]]
        if len(parts) > 2:
            v = v[int(parts[2])]
        if isinstance(v, dict):
            label = f"{parts[1]} {parts[2]}" + (f" '{v['w']}'" if "w" in v else "")
            v = v["start"]
            return v, label
        return v, cue
    if cue.startswith("beats_before:"):
        rest = cue.split(":", 1)[1]
        ref, n = rest.rsplit(":", 1)
        t0 = starts[ref] if ref in starts else resolve(ref, tm, starts)[0]
        i = nearest(b["beats"], t0)
        return b["beats"][i - int(n)], f"{n} beats before {ref}"
    kind, _, ref = cue.partition(":") if cue[:4] in ("end:", "mid:") else ("start", "", cue)
    sec, li, wi = ref.split("|")
    w = line(tm, sec, li)["words"][int(wi)]
    t = {"start": w["start"], "end": w["end"], "mid": (w["start"] + w["end"]) / 2}[kind]
    return t, f"{'' if kind == 'start' else kind + ' of '}{w['w']!r} ({sec} {li}.{wi})"


def snap(tm, t, mode):
    b = tm["beats"]
    if mode == "none":
        return t
    if mode == "beat_before":
        return max(x for x in b["beats"] if x <= t + 0.005)
    if mode == "downbeat":
        d = b["downbeats"][nearest(b["downbeats"], t)]
        if abs(d - t) <= MAX_DOWNBEAT_SNAP:
            return d
    return b["beats"][nearest(b["beats"], t)]


def where(tm, t):
    b = tm["beats"]
    i = nearest(b["beats"], t)
    on = abs(b["beats"][i] - t) < 0.02
    return {"bar_beat": f"{b['bar'][i]}.{b['beat_in_bar'][i]}" + ("" if on else "~"), "count": b["count8"][i]}


def year(tm, t):
    return next(s["year"] for s in tm["sections"] if s["start"] - 1e-6 <= t < s["end"] + 1e-6)


def cut_list():
    rows = {}
    for m in re.finditer(r"^\| (S\d+\.\d+) \|(.*)\|$", Path("docs/cut_list.md").read_text(), re.M):
        c = [x.strip() for x in m.group(2).split("|")]
        rows[m.group(1)] = {"cue": c[0], "counts": c[1], "picture": c[2], "overlay": c[3], "undercurrent": c[4]}
    return rows


def main():
    tm = json.load(open(TIMING))
    cfg = json.load(open(CUES))
    fps = cfg["fps"]
    rows = cut_list()
    ids = [s["id"] for s in cfg["shots"]]
    base = [i for i in ids if i in rows]
    if base != list(rows):
        raise SystemExit("shot IDs differ from the Cut list tab (docs/cut_list.md)")
    for k, s in enumerate(cfg["shots"]):
        if s["id"] not in rows:
            m = re.fullmatch(r"(S\d+\.\d+)([a-z])", s["id"])
            prev = ids[k - 1]
            if not (m and "insert" in s and prev.rstrip("abcdefgh") == m.group(1)):
                raise SystemExit(f"{s['id']}: an insert needs the ID of the shot before it plus a letter, and an 'insert' block")
    starts, res = {}, []
    for s in cfg["shots"]:
        raw, label = resolve(s["cue"], tm, starts)
        t = snap(tm, raw, s.get("snap", "downbeat"))
        starts[s["id"]] = t
        res.append({**s, "t": t, "raw": raw, "label": label})
    if [r["t"] for r in res] != sorted(r["t"] for r in res):
        bad = [(a["id"], b["id"]) for a, b in zip(res, res[1:]) if b["t"] < a["t"]]
        raise SystemExit(f"shot cues are out of order: {bad}")
    end_music = tm["events"]["music_end"]
    end_card = cfg["post_roll"]["end_card_s"]
    vf = lambda t: round(t * fps)  # noqa: E731
    out, short, long_ = {}, [], []
    for i, r in enumerate(res):
        end = res[i + 1]["t"] if i + 1 < len(res) else end_music + end_card
        src = rows.get(r["id"]) or {"cue": "(insert)", "counts": "", **r["insert"]}
        d = {"song_start": round(r["t"], 3), "song_end": round(end, 3), "duration": round(end - r["t"], 3),
             "start_frame": vf(r["t"]), "end_frame": vf(end), "frames": vf(end) - vf(r["t"]),
             **where(tm, r["t"]), "year": year(tm, min(r["t"], end_music - 0.01)),
             "cue": r["label"], "snapped_ms": round((r["t"] - r["raw"]) * 1000), "cut_list": src}
        if "insert" in r:
            d["insert"] = True
        if r.get("note"):
            d["note"] = r["note"]
        if r.get("marks"):
            d["marks"] = []
            for m in r["marks"]:
                t, label = (r["t"], "the cut") if m["cue"] == "cut" else resolve(m["cue"], tm, starts)
                early = r["t"] - t
                if 0 < early <= MARK_EARLY_S:  # a word sung just ahead of the cut it opens: the mark lands on the cut
                    t, label = r["t"], f"{label}, clamped {round(early * 1000)} ms to the cut"
                if not r["t"] - 0.01 <= t <= end + 0.01:
                    raise SystemExit(f"{r['id']}: mark {m['what']!r} at {t:.2f} is outside the shot ({r['t']:.2f}-{end:.2f})")
                d["marks"].append({"what": m["what"], "song_t": round(t, 3), "frame_in_shot": round((t - r["t"]) * fps),
                                   "cue": label, **where(tm, t)})
        out[r["id"]] = d
        if r["id"] != ids[-1]:
            if end - r["t"] < cfg["min_shot_s"]:
                short.append(f"{r['id']} {end - r['t']:.2f} s")
            if end - r["t"] > cfg["max_shot_s"]:
                long_.append(f"{r['id']} {end - r['t']:.2f} s")
    total = end_music + end_card
    json.dump({"generated_by": "scripts/shot_times.py", "fps": fps, "lead_in_s": 0.0, "music_end_song": end_music,
               "video_length_s": round(total, 3), "video_frames": round(total * fps),
               "master_sha256": tm["audio"]["sha256"], "shots": out,
               "short_shots": short, "long_shots": long_},
              open(OUT, "w"), indent=1, ensure_ascii=False)
    for k, s in out.items():
        print(f"{k:7s} {s['song_start']:7.2f}-{s['song_end']:7.2f} ({s['duration']:5.2f} s) {s['bar_beat']:6s} c{s['count']}"
              f" snap {s['snapped_ms']:+4d}ms {s['year']:9s} {'INSERT ' if s.get('insert') else ''}{s['cue']}")
    print(f"{len(out)} shots ({sum(1 for s in out.values() if s.get('insert'))} inserts); music ends {end_music:.2f} s;"
          f" video {total:.2f} s; mean shot {sum(s['duration'] for s in list(out.values())[:-1]) / (len(out) - 1):.2f} s")
    print(f"under {cfg['min_shot_s']} s:", short or "none")
    print(f"over {cfg['max_shot_s']} s:", long_ or "none")


if __name__ == "__main__":
    main()
