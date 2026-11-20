"""M2: the lyrics as sung, as SRTs from timing/timing_map.json, for checking sync by ear (and the start of M8's captions).

Adapted from All Systems Operational's scripts/export_srt.py (commit 701009f; from Ever Present's). Changes: no backing
Hey!s or echoes; the partner's whispers are marked "(whisper)"; song time is video time (no lead-in).
- lyrics/as_sung_lines.srt: one cue per line; a line shows from its first word to the next line's start, capped TAIL_S
  after its last word, at least MIN_S, never overlapping the next.
- lyrics/as_sung_words.srt: one cue per word.
Usage: .venv/bin/python -I scripts/export_srt.py
"""
import json

TAIL_S, MIN_S = 1.0, 1.0
tm = json.load(open("timing/timing_map.json"))


def ts(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write(path, items):
    with open(path, "w", encoding="utf-8") as f:
        for n, (a, b, text) in enumerate(items, 1):
            f.write(f"{n}\n{ts(a)} --> {ts(b)}\n{text}\n\n")
    print(path, len(items), "cues")


lines = [l for s in tm["sections"] for l in s["lines"]]
cues = []
for i, l in enumerate(lines):
    text = ("(whisper) " if l.get("whisper") else "") + l["text"]
    nxt = lines[i + 1]["start"] if i + 1 < len(lines) else 1e9
    end = min(max(l["start"] + MIN_S, l["end"] + TAIL_S if l["end"] + TAIL_S < nxt else nxt), nxt)
    cues.append((l["start"], end, text))
write("lyrics/as_sung_lines.srt", cues)
words = [(w["start"], max(w["end"], w["start"] + 0.15), w["w"]) for l in lines for w in l["words"]]
write("lyrics/as_sung_words.srt", sorted(words))
