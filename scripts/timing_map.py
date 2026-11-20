"""M2: build timing/timing_map.json on the draft's timeline (song time). The stems are on the same timeline
(production log 2), and the repaints and the re-recorded instructor replace audio in place (human interventions 7).

Adapted from All Systems Operational's scripts/timing_map.py (commit 701009f; from Ever Present's, itself from The
Distillation Job). Changes:
- Lyrics: lyrics/as_sung.txt. Lines starting "~ " are the partner's whispers. Lead lines are force-aligned (WhisperX
  wav2vec2, one segment per line) on the lead stem, in windows anchored on the lead transcript
  (timing/whisper_lead.json); config/timing.json overrides the windows the transcript can't anchor. Whispers, and the
  lines named in config line_stems, are aligned on the lead and backing stems summed (timing/check/vox.wav). No
  backing Hey!s or echoes in this song.
- Beats: tracked on the drums stem at 48 kHz hop 128 (2.7 ms), in two segments split at the [Break], where the edit
  removed 5.44 s of the take, then smoothed: the take's tempo drifts (about 92 bpm at the start, 89-90 in the middle,
  89 after the break), so a straight-line grid is up to 0.4 s off; a local fit keeps the drift and drops the
  tracker's jitter and slips (smooth_beats). Bars: per segment, the beat nearest an anchor word is a downbeat (the chorus's "One").
  Each beat also gets its count in the 8-count phrase (1-8), the dancers' count, from the same anchor.
- Events: the [Break] (where the music drops and returns, measured on the stems less the instructor and phone), the
  phone's buzz, the instructor's words (count-in and each "Rotate", from timing/whisper_instructor.json), the drums'
  entry, the first and last vocal and the end of the music.
- Sections: sung sections start at their first word; instrumental ones from config/timing.json. Each section ends
  where the next starts and carries the year on screen (config section_years).
The SRTs are written by scripts/export_srt.py.
Usage: NLTK_DATA=$PWD/.venv/nltk_data .venv/bin/python -I scripts/timing_map.py   (or scripts/m2.sh for all of M2)
"""
import difflib
import hashlib
import json
import re
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf
import whisperx

CFG = json.load(open("config/timing.json"))
MASTER = Path(CFG["master"])
STEMS = CFG["stems"]
LYRICS = Path("lyrics/as_sung.txt")
TRANSCRIPT = Path(CFG.get("transcript", "timing/whisper_lead.json"))
OUT = Path("timing/timing_map.json")
FPS = 30  # Remotion


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def norm(word):
    return re.sub(r"[^a-z']", "", word.lower().replace("’", "'"))


def parse_lyrics():
    sections = []
    for raw in LYRICS.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        m = re.match(r"\[(.+?)\]\s*(?:\((.+)\))?$", line)
        if m:
            sections.append({"name": m.group(1), "note": m.group(2), "lines": []})
            continue
        whisper = line.startswith("~ ")
        sections[-1]["lines"].append({"text": line[2:] if whisper else line, **({"whisper": True} if whisper else {})})
    return sections


def write_vox():
    """The lead and backing stems summed, for the whispers and the backing-heavy lines."""
    out = Path(STEMS["vox"])
    a, sr = sf.read(STEMS["lead"], dtype="float32", always_2d=True)
    b, _ = sf.read(STEMS["backing"], dtype="float32", always_2d=True)
    n = min(len(a), len(b))
    x = (a[:n] + b[:n]).mean(axis=1)
    out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(out), x / max(1.0, float(np.abs(x).max()) / 0.99), sr, subtype="PCM_24")


def line_windows(keys, lines, transcript_words, duration):
    overrides = {k: v for k, v in CFG["line_window_overrides"].items() if not k.startswith("_")}
    lyric_tokens = [(i, norm(w)) for i, text in enumerate(lines) for w in text.split() if keys[i] not in overrides]
    trans = [w for w in transcript_words if w["start"] >= 0]
    sm = difflib.SequenceMatcher(a=[t for _, t in lyric_tokens], b=[norm(w["w"]) for w in trans], autojunk=False)
    first, last = {}, {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            li, w = lyric_tokens[a + k][0], trans[b + k]
            first.setdefault(li, w["start"])
            last[li] = w["end"]
    for i, key in enumerate(keys):
        if key in overrides:
            first[i], last[i] = overrides[key]
    missing = [keys[i] + " " + lines[i] for i in range(len(lines)) if i not in first]
    if missing:
        raise SystemExit(f"no transcript anchor for lines {missing}")
    windows = []
    for i, key in enumerate(keys):
        if key in overrides:
            windows.append(tuple(overrides[key]))
            continue
        start = last[i - 1] + 0.02 if i > 0 else max(0.0, first[i] - 2.0)
        end = first[i + 1] - 0.02 if i + 1 < len(lines) else min(duration, last[i] + 1.0)
        windows.append((start, end))
    return windows


def aligned_words(model, meta, audio, segments):
    out = whisperx.align(segments, model, meta, audio, "cuda", return_char_alignments=False)["segments"]
    flat = [w for seg in out for w in seg["words"]]
    want = [w for s in segments for w in s["text"].split()]
    if [w["word"] for w in flat] != want:
        raise SystemExit(f"aligned words differ from the lyrics: {[w['word'] for w in flat]} vs {want}")
    for i, w in enumerate(flat):  # a word with no alignable characters: give it the gap after the previous word
        if "start" not in w:
            prev = flat[i - 1]
            w["start"], w["end"], w["score"], w["filled"] = prev["end"], prev["end"] + 0.2, 0.0, True
    return flat


def align(sections, duration):
    lines = [l for s in sections for l in s["lines"]]
    keys = [f"{s['name']}|{j}" for s in sections for j in range(len(s["lines"]))]
    twords = [w for seg in json.load(open(TRANSCRIPT))["segments"] for w in seg["words"]]
    windows = line_windows(keys, [l["text"] for l in lines], twords, duration)
    for k, l in zip(keys, lines):
        l["stem"] = "vox" if l.get("whisper") else CFG.get("line_stems", {}).get(k, "lead")
    model, meta = whisperx.load_align_model(language_code="en", device="cuda")
    for stem in sorted({l["stem"] for l in lines}):
        idx = [i for i, l in enumerate(lines) if l["stem"] == stem]
        audio = whisperx.load_audio(STEMS[stem])
        flat = aligned_words(model, meta, audio, [{"start": windows[i][0], "end": windows[i][1],
                                                   "text": lines[i]["text"]} for i in idx])
        pos = 0
        for i in idx:
            l, win = lines[i], windows[i]
            n = len(l["text"].split())
            l["words"] = [{"w": w["word"], "start": round(w["start"], 3), "end": round(w["end"], 3),
                           "score": round(w.get("score", 0.0), 3), **({"filled": True} if w.get("filled") else {})}
                          for w in flat[pos:pos + n]]
            l["window"] = [round(win[0], 3), round(win[1], 3)]
            pos += n
    return lines


def level_db(path_or_x, frame_s, sr=None):
    if isinstance(path_or_x, (str, Path)):
        x, sr = sf.read(str(path_or_x), always_2d=True)
        x = x.mean(axis=1)
    else:
        x = path_or_x
    hop = int(sr * frame_s)
    n = len(x) // hop
    return 20 * np.log10(np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(axis=1)) + 1e-12)


def refine(lines, frame_s=0.02, below_median_db=10.0, gap_s=0.25):
    """As in Ever Present (from Folks Like Us): move lead word starts in silence to the first onset, and ends before a
    pause to where the voice drops. On the lead stem, lead-stem lines only (the whispers sit far below its median)."""
    db = level_db(STEMS["lead"], frame_s)
    thr = np.median(db[db > -50]) - below_median_db
    loud = db >= thr
    words = [w for line in lines if line["stem"] == "lead" for w in line["words"]]
    f = lambda t: int(round(t / frame_s))  # noqa: E731
    for i, w in enumerate(words):
        a, b = f(w["start"]), f(w["end"])
        if not loud[a:a + 3].all():
            onset = next((k for k in range(a, b) if loud[k:k + 3].all()), None)
            if onset is not None:
                w["start_aligner"], w["start"] = w["start"], round(onset * frame_s, 3)
        nxt = words[i + 1]["start"] if i + 1 < len(words) else len(db) * frame_s
        if nxt - w["end"] >= gap_s or (w["end"] - w["start"] > 1.5 and nxt - w["end"] < 0.05):
            k = f(w["start"] + 0.1)
            while k < f(nxt) and loud[k:k + 5].any():
                k += 1
            w["end_aligner"], w["end"] = w["end"], round(min(k * frame_s, nxt), 3)
    for line in lines:
        line["start"], line["end"] = line["words"][0]["start"], line["words"][-1]["end"]
    return round(float(thr), 1)


def track(src, sr, span, hop, start_bpm):
    a, b = int(span[0] * sr), int(span[1] * sr)
    _, frames = librosa.beat.beat_track(y=src[a:b], sr=sr, hop_length=hop, start_bpm=start_bpm, tightness=400)
    return librosa.frames_to_time(frames, sr=sr, hop_length=hop) + span[0]


def beats(lines_by_key, duration):
    c = CFG["beats"]
    y, sr = librosa.load(STEMS["drums"], sr=None, mono=True)
    raw = [track(y, sr, s, c["hop"], c["start_bpm"]) for s in c["segments"]]
    times, src, seg_of = [], [], []
    segs, stats, outliers = [], [], []
    for n, t in enumerate(raw):
        sm, bad = smooth_beats(t, c["smooth_halfwidth"], c["outlier_ms"])
        segs.append(sm)
        k = np.arange(len(t))
        p = np.polyfit(k, t, 1)
        good = ~bad
        ibi = np.diff(sm)
        stats.append({"span": c["segments"][n], "tracked": [round(float(t[0]), 3), round(float(t[-1]), 3)],
                      "n": len(t), "ibi_s": round(float(p[0]), 5), "bpm": round(60 / float(p[0]), 3),
                      "linear_resid_sd_ms": round(float((t - np.polyval(p, k)).std() * 1000), 1),
                      "smooth_resid_sd_ms": round(float((t - sm)[good].std() * 1000), 1),
                      "smooth_resid_max_ms": round(float(np.abs(t - sm)[good].max() * 1000), 1),
                      "local_bpm_range": [round(60 / float(ibi.max()), 2), round(60 / float(ibi.min()), 2)],
                      "outliers": [round(float(x), 3) for x in t[bad]]})
        outliers += [round(float(x), 3) for x in t[bad]]
    # edge intervals: the smoothed grid's local interval at each end of each segment
    ibis = [float(np.mean(np.diff(sm[-5:]))) for sm in segs]
    ibis_start = [float(np.mean(np.diff(sm[:5]))) for sm in segs]
    t0 = segs[0][0]
    pre = [t0 - ibis_start[0] * m for m in range(int(t0 // ibis_start[0]), 0, -1)]
    times += pre; src += ["extrapolated"] * len(pre); seg_of += [0] * len(pre)  # noqa: E702
    gaps = []
    for n, t in enumerate(segs):
        times += list(t); src += ["tracked"] * len(t); seg_of += [n] * len(t)  # noqa: E702
        if n + 1 < len(segs):
            nxt = segs[n + 1][0]
            steps = (nxt - t[-1]) / ibis[n]
            if abs(steps - round(steps)) < 0.25:   # continuous: fill evenly
                m = int(round(steps))
                fill = [t[-1] + (nxt - t[-1]) * j / m for j in range(1, m)]
                gaps.append({"after_segment": n, "kind": "interpolated", "beats": m - 1,
                             "steps": round(float(steps), 3), "ibi_s": round((nxt - t[-1]) / m, 5)})
                kind = "interpolated"
            else:                                  # phase jump: extend, stop short of the next segment
                fill = [t[-1] + ibis[n] * j for j in range(1, int(steps)) if t[-1] + ibis[n] * j < nxt - 0.5 * ibis_start[n + 1]]
                gaps.append({"after_segment": n, "kind": "phase jump", "beats": len(fill), "steps": round(float(steps), 3),
                             "jump_s": round(float(nxt - (t[-1] + ibis[n] * round(steps))), 3)})
                kind = "extrapolated"
            times += fill; src += [kind] * len(fill); seg_of += [n] * len(fill)  # noqa: E702
    last = segs[-1][-1]
    post = [last + ibis[-1] * j for j in range(1, int((duration - last) // ibis[-1]) + 1)]
    times += post; src += ["extrapolated"] * len(post); seg_of += [len(segs) - 1] * len(post)  # noqa: E702
    times = np.array(times)
    anchors = {}
    for n in range(len(segs)):
        sec, li, wi = c["downbeat_anchors"][str(n)].split("|")
        ta = lines_by_key[(sec, int(li))]["words"][int(wi)]["start"]
        idx = [i for i in range(len(times)) if seg_of[i] == n]
        anchors[n] = min(idx, key=lambda i: abs(times[i] - ta))
    beat_in_bar, count8 = [0] * len(times), [0] * len(times)
    for i in range(len(times)):
        a = anchors[seg_of[i]]
        beat_in_bar[i] = (i - a) % 4 + 1
        count8[i] = (i - a) % 8 + 1
    bars, bar = [], 0
    for i in range(len(times)):
        if beat_in_bar[i] == 1 or i == 0:
            bar += 1
        bars.append(bar)
    r = lambda ts: [round(float(t), 3) for t in ts]  # noqa: E731
    return {"source": STEMS["drums"], "hop": c["hop"],
            "smoothing": f"local linear fit over +-{c['smooth_halfwidth']} tracked beats, two passes dropping beats more "
                         f"than {c['outlier_ms']} ms off the first fit (the take's tempo drifts from about 92 to 89 bpm, "
                         f"production log 5); outliers get the fit's time",
            "segments": stats, "gaps": gaps,
            "anchors": {str(n): {"beat_index": a, "t": round(float(times[a]), 3), "word": c["downbeat_anchors"][str(n)]}
                        for n, a in anchors.items()},
            "beats": r(times), "beat_in_bar": beat_in_bar, "count8": count8, "bar": bars, "kind": src, "segment": seg_of,
            "downbeats": r(times[[i for i in range(len(times)) if beat_in_bar[i] == 1]]),
            "phrase_starts": r(times[[i for i in range(len(times)) if count8[i] == 1]]),
            "reliable_span": c["reliable_span"],
            "remotion": {"fps": FPS, "frames_per_beat_mean": {f"segment {n}": round(s["ibi_s"] * FPS, 3)
                                                               for n, s in enumerate(stats)},
                         "_note": "the tempo drifts: place counts on the beat times, never on a fixed frame step"}}


def smooth_beats(t, w, outlier_ms):
    """Tracked beats -> a jitter-free grid that follows the take's tempo drift: at each beat, a straight line fitted to
    the tracked beats within +-w, evaluated there. A second pass leaves out beats more than outlier_ms off the first
    (the tracker slips where the drums thin out) and gives them the fit's time."""
    n = np.arange(len(t))
    bad = np.zeros(len(t), bool)
    for _ in range(2):
        sm = np.empty(len(t))
        for i in n:
            m = (n >= i - w) & (n <= i + w) & ~bad
            sm[i] = np.polyval(np.polyfit(n[m], t[m], 1), i)
        bad = np.abs(t - sm) * 1000 > outlier_ms
    return sm, bad


def music_mix():
    """Every stem but the instructor and the phone: the song as Suno made it, on the draft's timeline."""
    skip = {Path(STEMS["phone"]).name, Path(STEMS["instructor"]).name}
    mix, sr = None, None
    for p in sorted(Path(STEMS["lead"]).parent.glob("*.aif")):
        if p.name in skip:
            continue
        x, sr = sf.read(str(p), dtype="float32", always_2d=True)
        x = x.mean(axis=1)
        mix = x if mix is None else mix[: len(x)] + x[: len(mix)]
    return mix, sr


def events(duration):
    e = CFG["events"]
    mix, sr = music_mix()
    db10 = level_db(mix, 0.01, sr)
    out = {}
    k0, k1 = int(e["break_drop"]["search_from"] / 0.01), int(e["break_drop"]["search_to"] / 0.01)
    for k in range(k0, k1):
        ref = np.median(db10[k - 30:k])
        if db10[k] < ref - 3 and all(db10[k + j] < ref - 3 for j in range(1, 10)):
            out["break_drop"] = round(k * 0.01, 3)
            break
    a, b = int(e["music_back"]["search_from"] * sr), int(e["music_back"]["search_to"] * sr)
    z = np.where(np.abs(mix[a:b]) > 10 ** (-60 / 20))[0]
    out["music_back"] = round((a + z[0]) / sr, 3)
    ph = level_db(STEMS["phone"], 0.01)
    on = np.where(ph > -50)[0]
    out["phone_on"], out["phone_off"] = round(on[0] * 0.01, 2), round((on[-1] + 1) * 0.01, 2)
    dr = level_db(MASTER, 0.01)
    out["music_end"] = round((np.where(dr > -60)[0][-1] + 1) * 0.01, 2)
    dd = level_db(STEMS["drums"], 0.005)
    out["drums_in"] = round(int(np.argmax(dd > -40)) * 0.005, 3)
    iw = [w for s in json.load(open("timing/whisper_instructor.json"))["segments"] for w in s["words"]]
    nums = {"five", "six", "seven", "eight"}
    out["count_in"] = [{"w": norm(w["w"]), "start": round(w["start"], 3), "end": round(w["end"], 3)}
                       for w in iw if norm(w["w"]) in nums]
    out["rotate"] = [{"start": round(w["start"], 3), "end": round(w["end"], 3)} for w in iw if norm(w["w"]) == "rotate"]
    out["thank_partner"] = round(next(w["start"] for w in iw if norm(w["w"]) == "thank"), 3)
    return out


def main():
    info = sf.info(MASTER)
    duration = round(info.frames / info.samplerate, 3)
    write_vox()
    sections = parse_lyrics()
    lines = align(sections, duration)
    thr = refine(lines)
    by_key = {(s["name"], j): l for s in sections for j, l in enumerate(s["lines"])}
    for s in sections:
        s["start"] = s["lines"][0]["start"]
    b = beats(by_key, duration)
    ev = events(duration)
    ev.update({"first_vocal": sections[0]["lines"][0]["start"], "last_vocal": sections[-1]["lines"][-1]["end"],
               "duration": duration})
    for inst in CFG["instrumental_sections"]:
        cue = inst["start"]
        t = float(cue[2:]) if cue.startswith("t:") else ev[cue.split(":", 1)[1]]
        sections.append({"name": inst["name"], "note": inst["note"], "lines": [], "start": t, "instrumental": True})
    sections.sort(key=lambda s: s["start"])
    years = CFG["section_years"]
    for i, s in enumerate(sections):
        s["end"] = sections[i + 1]["start"] if i + 1 < len(sections) else duration
        s["year"] = years[s["name"]]
    tm = {
        "generated_by": "scripts/timing_map.py",
        "time": "song time: seconds on the draft's timeline (video time = song time + the lead-in in config/shot_cues.json)",
        "fps": FPS,
        "audio": {"master": str(MASTER), "sha256": sha256(MASTER), "duration_s": duration,
                  "review_audio": CFG["review_audio"]},
        "alignment": {"method": "whisperx.align (wav2vec2 en), one segment per lyric line; lead lines on the lead stem, "
                                "whispers and line_stems on the lead+backing sum",
                      "lyrics": str(LYRICS), "anchors": str(TRANSCRIPT),
                      "refined": f"lead-stem level threshold {thr} dB; originals kept as start_aligner/end_aligner"},
        "beats": b,
        "sections": sections,
        "events": ev,
    }
    OUT.parent.mkdir(exist_ok=True)
    json.dump(tm, open(OUT, "w"), indent=1, ensure_ascii=False)
    for s in b["segments"]:
        print(f"segment {s['span']}: mean {s['bpm']} bpm, local {s['local_bpm_range']} bpm; tracked {s['tracked']};"
              f" jitter around the smoothed grid sd {s['smooth_resid_sd_ms']} ms, max {s['smooth_resid_max_ms']} ms"
              f" (vs a straight line sd {s['linear_resid_sd_ms']} ms); outliers {s['outliers']}")
    print("gaps:", b["gaps"], "| anchors:", b["anchors"])
    print(f"{len(b['beats'])} beats, {len(b['downbeats'])} downbeats; mean frames per beat:", b["remotion"]["frames_per_beat_mean"])
    print("events:", {k: v for k, v in ev.items() if k not in ("count_in", "rotate")})
    print("count-in:", [(w["w"], w["start"]) for w in ev["count_in"]], "rotate:", [r["start"] for r in ev["rotate"]])
    bt = np.array(b["beats"])

    def where(t):
        i = int(np.argmin(np.abs(bt - t)))
        return f"{b['bar'][i]}.{b['beat_in_bar'][i]} c{b['count8'][i]} {1000 * (t - bt[i]):+5.0f}ms"
    for s in sections:
        print(f"{s['name']:14s} {s['start']:7.2f}-{s['end']:7.2f}  {s['year']:9s} {len(s['lines'])} lines  starts at {where(s['start'])}")
        for l in s["lines"]:
            print(f"    {l['start']:7.2f} {where(l['start'])}  [{l['stem']}] {l['text']}")
    words = [w for l in lines for w in l["words"]]
    print(f"{len(words)} words; low score (<0.3): {[(w['w'], w['start'], w['score']) for w in words if w['score'] < 0.3]}")


if __name__ == "__main__":
    main()
