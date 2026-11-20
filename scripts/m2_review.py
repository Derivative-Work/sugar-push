"""M2 gate: a review video to check the timing map and the shot cues by ear and eye.

Adapted from All Systems Operational's scripts/m2_review.py (commit 701009f; from Ever Present's and The Distillation
Job's). Changes: the Cut list tab's columns (cue and counts, picture, overlay, undercurrent) for S1.1-S12.4 and the
inserts; the year on screen; the dancers' count (1-8) large, on the beat; the instructor's count-in and "Rotate"s,
the [Break] and the phone; whispers in violet; no lead-in, the end card after the music.
Dark 960x540 frame. Top: shot ID (orange for an insert), year, cut-list cue and counts, then the picture, overlay and
undercurrent texts and the cue note. Middle right: the count. Middle: the shot's marks as they happen. Bottom: the
section and the as-sung line with the current word highlighted. Corner: bar.beat and song time.
Audio: the draft (config/timing.json review_audio) plus a click on every beat, highest on count 1, higher on count 5;
the end card is silent.
Usage: .venv/bin/python -I scripts/m2_review.py  ->  review/m2_timing.mp4 (and timing/check/m2_review.ass, draft_click.wav)
"""
import json
import subprocess
import textwrap
from pathlib import Path

import numpy as np
import soundfile as sf

tm = json.load(open("timing/timing_map.json"))
st = json.load(open("timing/shot_times.json"))
shots, fps = st["shots"], st["fps"]
check = Path("timing/check"); check.mkdir(parents=True, exist_ok=True)  # noqa: E702
OUT = Path("review/m2_timing.mp4"); OUT.parent.mkdir(exist_ok=True)  # noqa: E702

draft, sr = sf.read(json.load(open("config/timing.json"))["review_audio"], always_2d=True)
total = st["video_length_s"]
mix = np.zeros((int(round(total * sr)) + sr, 2))
mix[:len(draft)] = draft
b = tm["beats"]
n = int(0.03 * sr)
env = np.exp(-np.arange(n) / (0.006 * sr))
for t, c in zip(b["beats"], b["count8"]):
    f, g = (1760, 0.22) if c == 1 else (1320, 0.15) if c == 5 else (1100, 0.09)
    i = int(round(t * sr))
    if 0 <= i < len(mix) - n:
        mix[i:i + n] += (g * env * np.sin(2 * np.pi * f * np.arange(n) / sr))[:, None]
mix *= min(1.0, 0.999 / np.abs(mix).max())
sf.write(check / "draft_click.wav", mix, sr, subtype="PCM_24")


def ts(t):
    cs = int(round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def esc(s):
    return s.replace("{", "(").replace("}", ")").replace("\n", " ").replace("\\", "/").replace("*", "")


def wrap(s, width):
    return "\\N".join(textwrap.wrap(esc(s), width))


ev = []
for sid, s in shots.items():
    d = s["cut_list"]
    col = "&H3399FF&" if s.get("insert") else "&HFFFFFF&"
    top = (f"{{\\b1\\fs30\\c{col}}}{sid}{{\\b0\\fs18\\c&HFFFFFF&}}   {esc(s['year'])}   "
           f"{esc(d['cue'])}{(' · ' + esc(d['counts']) + ' counts') if d['counts'] else ''}"
           f"   {{\\c&H999999&}}{s['song_start']:.2f}-{s['song_end']:.2f} s, {s['duration']:.2f} s{{\\c&HFFFFFF&}}"
           f"\\N{{\\fs17}}{wrap('Picture: ' + d['picture'], 92)}")
    if d["overlay"] not in ("—", ""):
        top += f"\\N{{\\fs16\\c&HFFCC66&}}{wrap('Overlay: ' + d['overlay'], 96)}"
    if d["undercurrent"] not in ("—", ""):
        top += f"\\N{{\\fs16\\c&HBB88FF&}}{wrap('Undercurrent: ' + d['undercurrent'], 96)}"
    if s.get("note"):
        top += f"\\N{{\\fs15\\c&H66CCFF&}}{wrap('cue: ' + s['note'], 104)}"
    ev.append(f"Dialogue: 1,{ts(s['song_start'])},{ts(s['song_end'])},Shot,,0,0,0,,{top}")
    for m in s.get("marks", []):
        ev.append(f"Dialogue: 1,{ts(m['song_t'])},{ts(min(m['song_t'] + 1.5, s['song_end']))},Mark,,0,0,0,,"
                  f"{{\\c&H55DDFF&}}▶ {esc(m['what'])}")
for sec in tm["sections"]:
    head = f"{{\\fs18\\c&HAAAAAA&}}{esc(sec['name'])} · {esc(sec['year'])}" + (f" ({esc(sec['note'])})" if sec.get("note") else "")
    ev.append(f"Dialogue: 0,{ts(sec['start'])},{ts(sec['end'])},Section,,0,0,0,,{head}")
    for li, line in enumerate(sec["lines"]):
        ws = line["words"]
        nxt = sec["lines"][li + 1]["start"] if li + 1 < len(sec["lines"]) else sec["end"]
        line_end = min(max(ws[-1]["end"] + 0.4, ws[-1]["end"] + 0.3), max(nxt, ws[-1]["end"] + 0.3))
        base = "&HFF88CC&" if line.get("whisper") else "&HFFFFFF&"
        for i, w in enumerate(ws):
            a = w["start"]
            z = ws[i + 1]["start"] if i + 1 < len(ws) else line_end
            text = " ".join((f"{{\\c&H00FFFF&}}{esc(x['w'])}{{\\c{base}}}" if j == i else esc(x["w"])) for j, x in enumerate(ws))
            pre = "(whisper) " if line.get("whisper") else ""
            ev.append(f"Dialogue: 0,{ts(a)},{ts(z)},Lyric,,0,0,0,,{{\\c{base}}}{pre}{text}")
for k, (t, kb, c) in enumerate(zip(b["beats"], b["beat_in_bar"], b["count8"])):
    e = b["beats"][k + 1] if k + 1 < len(b["beats"]) else t + 0.67
    col = "&H00FFFF&" if c == 1 else "&H66DDFF&" if c == 5 else "&HCCCCCC&"
    ev.append(f"Dialogue: 0,{ts(t)},{ts(e)},Count,,0,0,0,,{{\\c{col}}}{c}")
    ev.append(f"Dialogue: 0,{ts(t)},{ts(e)},Beat,,0,0,0,,{{\\c&H999999&}}bar {b['bar'][k]}.{kb}  song {t:6.2f}  {b['kind'][k][:5]}")
E = tm["events"]
for w in E["count_in"]:
    ev.append(f"Dialogue: 2,{ts(w['start'])},{ts(w['start'] + 0.6)},Event,,0,0,0,,{{\\c&H4444FF&}}instructor: {w['w']}")
for i, r in enumerate(E["rotate"]):
    ev.append(f"Dialogue: 2,{ts(r['start'])},{ts(r['start'] + 1.2)},Event,,0,0,0,,{{\\c&H4444FF&}}instructor: Rotate {i + 1}")
for k in ("break_drop", "phone_on", "phone_off", "music_back", "music_end"):
    ev.append(f"Dialogue: 2,{ts(E[k])},{ts(E[k] + 1.2)},Event,,0,0,0,,{{\\c&H4444FF&}}● {k} {E[k]:.2f} s")
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 960
PlayResY: 540
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Shot,DejaVu Sans,18,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,1,0,7,24,24,18,1
Style: Mark,DejaVu Sans,22,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,1,0,4,24,24,0,1
Style: Count,DejaVu Sans,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,2,0,6,24,40,0,1
Style: Section,DejaVu Sans,18,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,1,0,1,24,24,96,1
Style: Lyric,DejaVu Sans,28,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,1,0,1,24,24,56,1
Style: Beat,DejaVu Sans Mono,16,&H00999999,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,1,0,1,24,24,16,1
Style: Event,DejaVu Sans Mono,18,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,1,0,3,24,24,16,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n"
(check / "m2_review.ass").write_text(ass, encoding="utf-8")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c=0x181a1f:s=960x540:r={fps}:d={total}",
                "-i", str(check / "draft_click.wav"), "-vf", f"ass={check / 'm2_review.ass'}", "-c:v", "libx264",
                "-preset", "veryfast", "-crf", "28", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                "-shortest", str(OUT)], check=True)
print(OUT, f"{total:.2f} s")
