"""The Shorts (config/shorts.json; human interventions 166): each one's frame rendered by Remotion (remotion/src/animatic/Short.tsx) with the film's own in-picture layers, the film's picture laid under it, the film's own sound.
  .venv/bin/python scripts/shorts.py layers <id>...   -> renders/shorts/work/<id>.json and <id>_frame.mov
  .venv/bin/python scripts/shorts.py film <id>...     -> renders/shorts/sugar-push_short_<id>.mp4, .srt and a strip of stills <id>_strip.png
The picture is what scripts/m5/look_edit.py would show (its picture() and tape()), so a Short follows the film when a shot changes: run it again."""
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "m5"))
import look_edit as E  # noqa: E402

X, ROOT = E.X, E.ROOT
C = json.loads((ROOT / "config/shorts.json").read_text())
OUT, WORK = ROOT / "renders/shorts", ROOT / "renders/shorts/work"
MUSIC = ROOT / "audio/postfilter/sugar-push-master-2026-12-31-deslopped.wav"
BAND = ("Stat", "LowerThird", "Caption", "SourceNote")                      # set again in the band, at the Short's size
PW, PH = 1080, 608


def layers(s):
    a, b = s["frames"]
    P = {"frames": b - a + 1, "title": s["title"], "foot": C["foot"], "layout": C["layout"], "layers": [], "lines": [], "cards": [], "counts": []}
    for k, S in X.A["slices"].items():
        if not isinstance(S, dict) or S["frames"][0] > b or S["frames"][1] < a:
            continue
        for l_ in X.cue_layers(k)["layers"]:
            f0 = l_["from"] + S["frames"][0]
            if f0 > b or f0 + l_["frames"] - 1 < a:
                continue
            p = l_.get("props", {})
            if l_["kind"] in BAND:
                at = max(p.get("at", 0), 0)
                if not s.get("cards"):
                    P["cards"].append({"kind": l_["kind"], "from": f0 + at - a, "to": min(f0 + l_["frames"] - 1, b) - a, **{q: p[q] for q in ("text", "note", "source") if p.get(q)}})
            elif l_["kind"] == "Counts" and s.get("band_counts"):
                P["counts"].append({"from": f0 - a, "frames": l_["frames"], "tokens": p["tokens"]})
            else:
                P["layers"].append({**l_, "from": f0 - a})
    P["cards"] += [{**c, "kind": "Caption", "from": c["from"] - a, "to": c["to"] - a} for c in s.get("cards", [])]
    P["cards"] = sorted((c for c in P["cards"] if c["to"] - max(c["from"], 0) >= 60), key=lambda c: c["from"])      # (not the tail of one that began before the Short)
    for c, d in zip(P["cards"], [*P["cards"][1:], {"from": b - a + 1}]):
        c["to"] = max(c["to"], min(c["to"] + s.get("hold", 0), d["from"] - 6))                                           # (the band is free: longer to read)
    for c in json.loads((ROOT / "config/captions.json").read_text())["lines"]:
        if min(c["to"], b) - max(c["from"], a) >= 12:                                          # (not the last frames of a line sung before)
            P["lines"].append({**c, "from": max(c["from"], a) - a, "to": min(c["to"], b) - a})
    return P


def cmd_layers(s):
    WORK.mkdir(parents=True, exist_ok=True)
    j = WORK / f"{s['id']}.json"
    j.write_text(json.dumps(layers(s), ensure_ascii=False, indent=1))
    import os
    subprocess.run(["nice", "node", "remotion/animatic_render.mjs", str(j), str(WORK / f"{s['id']}_frame.mov"), "1"], cwd=ROOT, check=True, env={**os.environ, "ANIM_COMP": "Short"})


def ts(f):
    ms = round(f / 30 * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def cmd_film(s):
    a, b = s["frames"]
    n = b - a + 1
    o = OUT / f"sugar-push_short_{s['id']}.mp4"
    P = json.loads((WORK / f"{s['id']}.json").read_text())
    (OUT / f"sugar-push_short_{s['id']}.srt").write_text("".join(f"{i}\n{ts(c['from'])} --> {ts(c['to'] + 1)}\n{'(whisper) ' if c['whisper'] else ''}{c['text']}\n\n" for i, c in enumerate(P["lines"], 1)))
    ov = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", str(WORK / f"{s['id']}_frame.mov"), "-f", "rawvideo", "-pix_fmt", "bgra", "-"], stdout=subprocess.PIPE, bufsize=10**8)
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-", "-ss", f"{a / 30:.4f}", "-t", f"{n / 30:.4f}", "-i", str(MUSIC), "-map", "0:v", "-map", "1:a",
                            "-af", f"afade=t=in:d={C['in_f'] / 30:.3f},afade=t=out:st={(n - C['out_f']) / 30:.3f}:d={C['out_f'] / 30:.3f}", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-vf", "scale=out_color_matrix=bt709", "-pix_fmt", "yuv420p",
                            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-map_metadata", "-1", "-movflags", "+faststart", str(o)], stdin=subprocess.PIPE)
    y0, keep, k, soft = C["layout"]["pic_y"], [], 0, None
    noise = np.random.default_rng(41).uniform(-.9, .9, (1920, 1080, 1)).astype(np.float32)          # (no bands in the dark)
    for sl, S in X.A["slices"].items():
        if not isinstance(S, dict) or S["frames"][0] > b or S["frames"][1] < a:
            continue
        order = [(q, *X.shot_range(q)) for q in S["shots"]]
        over = {f: i for q, *_ in order for f, i in X.over_inserts(q).items()}
        for f in range(max(a, S["frames"][0]), min(b, S["frames"][1]) + 1):
            q = next((i for i, (u, v) in E.LOOK_INS.items() if u <= f <= v and (E.FIN / i / f"{f:04d}.png").exists()), None) or over.get(f) or next(q for q, u, v in order if u <= f <= v)
            im = cv2.resize(E.tape(E.picture(q, f)[0], q, f, S), (PW, PH), interpolation=cv2.INTER_AREA).astype(np.float32)
            z = np.frombuffer(ov.stdout.read(1080 * 1920 * 4), np.uint8).reshape(1920, 1080, 4).astype(np.float32)
            al = z[:, :, 3:] / 255
            back = cv2.GaussianBlur(cv2.resize(im, (192, 108), interpolation=cv2.INTER_AREA)[:, 66:126], (0, 0), 6)               # (behind everything: the same picture, out of focus and dim)
            soft = back if soft is None else soft * .85 + back * .15
            out = cv2.resize(soft, (1080, 1920), interpolation=cv2.INTER_CUBIC) * .42 + noise
            out[y0:y0 + PH] = im
            out = out * (1 - al) + z[:, :, :3] * al
            out = np.clip(out + .5, 0, 255).astype(np.uint8)
            enc.stdin.write(out.tobytes())
            if k in {round(j * (n - 1) / 7) for j in range(8)}:
                keep.append(cv2.resize(out, (360, 640), interpolation=cv2.INTER_AREA))
            k += 1
    enc.stdin.close()
    assert enc.wait() == 0 and k == n, (k, n)
    cv2.imwrite(str(OUT / f"{s['id']}_strip.png"), np.hstack(keep))
    print("SHORT", o.name, f"{n / 30:.1f} s", round(o.stat().st_size / 2**20, 1), "MiB")


if __name__ == "__main__":
    for s in C["shorts"]:
        if s["id"] in sys.argv[2:]:
            {"layers": cmd_layers, "film": cmd_film}[sys.argv[1]](s)
