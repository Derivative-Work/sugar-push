"""M5: the sung lines, burned in (human interventions 164): the words as sung (lyrics/as_sung.txt through timing/timing_map.json), one picture a line, set by the kit's Lyric.
A line comes on with its first word and stays TAIL after its last one, or until the next line; an ellipsis is typeset and the comma or full stop at a line's end left out. The instructor isn't captioned: he is clear, and his calls are on screen.
  .venv/bin/python scripts/m5/captions.py [--scale 1]   -> config/captions.json (first and last frame of each line) and renders/m5/animatic/captions/x<scale>/<nn>.png (transparent)"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TAIL, LEAD, LAST = 24, 2, 7531                                              # frames; LAST: the last line is gone before "Rotate." comes on, which stands alone


def trim(t):
    return t if t.endswith("L.A.") else t.rstrip(",.")


def lines():
    L = [x for s in json.loads((ROOT / "timing/timing_map.json").read_text())["sections"] for x in s["lines"]]
    out = []
    for i, x in enumerate(L):
        a = round(x["start"] * 30) - LEAD
        nx = round(L[i + 1]["start"] * 30) - LEAD if i + 1 < len(L) else 10**9
        out.append({"from": a, "to": min(round(x["end"] * 30) + TAIL, nx - 1, LAST), "text": trim(x["text"].replace("...", "…").replace("'", "’")), "whisper": bool(x.get("whisper"))})
    return out


if __name__ == "__main__":
    k = int(sys.argv[sys.argv.index("--scale") + 1]) if "--scale" in sys.argv else 1
    C = lines()
    (ROOT / "config/captions.json").write_text(json.dumps({"_doc": "made by scripts/m5/captions.py from timing/timing_map.json: song frames, both ends included", "lines": C}, indent=1, ensure_ascii=False) + "\n")
    D = ROOT / f"renders/m5/animatic/captions/x{k}"
    D.mkdir(parents=True, exist_ok=True)
    (D / "layers.json").write_text(json.dumps({"frames": len(C), "layers": [{"kind": "Lyric", "from": i, "frames": 1, "props": {"text": c["text"], "whisper": c["whisper"]}} for i, c in enumerate(C)]}))
    subprocess.run(["node", "remotion/animatic_render.mjs", str(D / "layers.json"), str(D / "captions.mov"), str(k)], cwd=ROOT, check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(D / "captions.mov"), "-pix_fmt", "rgba", "-start_number", "0", str(D / "%02d.png")], check=True)
    print(len(C), "lines", D)
