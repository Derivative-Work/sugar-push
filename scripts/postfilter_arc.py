"""M2b: the post-filter arc (decisions 5) on the draft, and listening material to judge whether it's audible.

music-deslop's --strength is linear: output = input + strength x (full - input) (~/Code/music-deslop/postfilter/
infer.py, step 6). So one full-strength run (production log 6) and a strength curve s(t) give every section at its
own strength, crossfaded: out = draft + s(t) x (full - draft). Strengths and ramps: config/postfilter_arc.json; section
times: timing/timing_map.json.
Writes the arc mix (24-bit WAV), timing/postfilter_arc.json (the curve's breakpoints; per section, the change's
level against the music; per band, where the change lives), and MP3s in review/m2b/: the arc mix; A/B pairs (the same bars at strength 1 then 0, a
second of silence between); and the arc's transitions as heard.
Usage: .venv/bin/python -I scripts/postfilter_arc.py
"""
import json
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

cfg = json.load(open("config/postfilter_arc.json"))
tm = json.load(open("timing/timing_map.json"))
REV = Path("review/m2b"); REV.mkdir(parents=True, exist_ok=True)  # noqa: E702
x, sr = sf.read(cfg["input"], dtype="float64", always_2d=True)
f, sr2 = sf.read(cfg["full"], dtype="float64", always_2d=True)
assert sr == sr2 == 48000 and len(x) == len(f), (sr, sr2, len(x), len(f))
d = f - x
beats, downs = np.array(tm["beats"]["beats"]), np.array(tm["beats"]["downbeats"])

# the curve: a step per section, ramped over the beat(s) before the downbeat nearest each section's start
secs = tm["sections"]
points = [(0.0, cfg["strength"][secs[0]["name"]])]
breaks = []
for prev, s in zip(secs, secs[1:]):
    a, b = cfg["strength"][prev["name"]], cfg["strength"][s["name"]]
    if a == b:
        continue
    db = float(downs[np.argmin(np.abs(downs - s["start"]))])
    i = int(np.argmin(np.abs(beats - db)))
    t0 = float(beats[max(0, i - cfg["ramp_beats"])])
    points += [(t0, a), (db, b)]
    breaks.append({"into": s["name"], "from": a, "to": b, "ramp_s": [round(t0, 3), round(db, 3)]})
points.append((len(x) / sr, cfg["strength"][secs[-1]["name"]]))
pt, pv = zip(*points)
t = np.arange(len(x)) / sr
s_t = np.interp(t, pt, pv)
y = x + s_t[:, None] * d
peak = np.abs(y).max()
if peak > 0.999:
    raise SystemExit(f"the arc mix would clip (peak {peak:.4f}); not written")
sf.write(cfg["out"], y, sr, subtype="PCM_24")


def db(v):
    return 10 * np.log10(np.mean(v ** 2) + 1e-20)


levels = []
for s in secs:
    a, b = int(s["start"] * sr), int(s["end"] * sr)
    if db(x[a:b]) < -50:
        continue
    levels.append({"section": s["name"], "strength": cfg["strength"][s["name"]],
                   "change_at_full_db_rel": round(db(d[a:b]) - db(x[a:b]), 1),
                   "change_as_mixed_db_rel": round(db((s_t[a:b, None] * d[a:b])) - db(x[a:b]), 1)})
# where the change lives: its level against the music's in octave-ish bands, over the whole song at full strength
X, Dd = np.fft.rfft(x.mean(axis=1)), np.fft.rfft(d.mean(axis=1))
fq = np.fft.rfftfreq(len(x), 1 / sr)
bands = []
for lo, hi in [(20, 250), (250, 1000), (1000, 4000), (4000, 8000), (8000, 12000), (12000, 16000), (16000, 20000)]:
    m = (fq >= lo) & (fq < hi)
    bands.append({"band_hz": [lo, hi], "change_db_rel": round(10 * np.log10(np.sum(np.abs(Dd[m]) ** 2) / np.sum(np.abs(X[m]) ** 2)), 1),
                  "music_db_rel_total": round(10 * np.log10(np.sum(np.abs(X[m]) ** 2) / np.sum(np.abs(X) ** 2)), 1)})
json.dump({"generated_by": "scripts/postfilter_arc.py", "curve": [[round(a, 3), b] for a, b in points],
           "transitions": breaks, "levels": levels, "bands_full_strength": bands, "peak_dbfs": round(20 * np.log10(peak), 2)},
          open("timing/postfilter_arc.json", "w"), indent=1)


def mp3(sig, name):
    tmp = REV / f".{name}.wav"
    sf.write(str(tmp), sig, sr, subtype="PCM_24")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp), "-c:a", "libmp3lame", "-b:a", "320k", str(REV / f"{name}.mp3")],
                   check=True)
    tmp.unlink()


def fade(sig, ms=30):
    n = int(sr * ms / 1000)
    sig = sig.copy()
    sig[:n] *= np.linspace(0, 1, n)[:, None]
    sig[-n:] *= np.linspace(1, 0, n)[:, None]
    return sig


def bars(first_bar, n):
    bb = np.array(tm["beats"]["bar"])
    a = float(beats[np.where(bb == first_bar)[0][0]])
    b = float(beats[np.where(bb == first_bar + n)[0][0]])
    return int(a * sr), int(b * sr)


gap = np.zeros((sr, 2))
mp3(y, "sugar-push-draft-arc")
ab = {"ab_chorus1_full_then_raw": (19, 4), "ab_verse3_full_then_raw": (51, 4), "ab_breakdown_full_then_raw": (63, 4)}
for name, (bar, n) in ab.items():
    a, b = bars(bar, n)
    mp3(np.concatenate([fade(f[a:b]), gap, fade(x[a:b])]), name)
for name, (bar, n) in {"arc_verse3_into_verse4": (54, 5), "arc_breakdown_break_bridge_final": (69, 12)}.items():
    a, b = bars(bar, n)
    mp3(fade(y[a:b]), name)
for tr in breaks:
    print(f"into {tr['into']:13s} {tr['from']:.2f} -> {tr['to']:.2f}  ramp {tr['ramp_s'][0]:7.2f}-{tr['ramp_s'][1]:7.2f} s")
for lv in levels:
    print(f"{lv['section']:13s} strength {lv['strength']:.2f}  change at full {lv['change_at_full_db_rel']:6.1f} dB,"
          f" as mixed {lv['change_as_mixed_db_rel']:6.1f} dB (relative to the draft)")
for bd in bands:
    print(f"band {bd['band_hz'][0]:5d}-{bd['band_hz'][1]:5d} Hz: change {bd['change_db_rel']:6.1f} dB against the music there"
          f" (the music there is {bd['music_db_rel_total']:6.1f} dB of the total)")
print(f"arc mix -> {cfg['out']} (peak {20 * np.log10(peak):.2f} dBFS); MP3s in {REV}")
