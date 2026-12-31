"""export71.py <shot> <film> <film frame that is the shot's first frame> [speed map: song:film,song:film,...] : a film cut to the shot's song frames for Codex, in scratch/codex/look55/bridge/given/film/<shot>/:
<song frame>.jpg (1920 x 1080), outlines.json (SAM 3.1's masks as smooth closed outlines), flow.npz (movement between neighbouring frames, both ways, at 480 x 270)"""
import cv2, json, sys, numpy as np
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
R = {"S10.1": (5782, 5904), "S10.2": (5905, 5965), "S10.3": (5966, 6046), "S10.6": (6209, 6269)}
s, film, f0 = sys.argv[1], sys.argv[2], int(sys.argv[3]); a, b = R[s]; M = [tuple(int(v) for v in q.split(":")) for q in sys.argv[4].split(",")] if len(sys.argv) > 4 else [(a, f0), (b, f0 + b - a)]
G = Path("assets/gen/m5/ref71"); O = Path(f"scratch/codex/look55/bridge/given/film/{s}"); O.mkdir(parents=True, exist_ok=True)
def rd(p):
    v = cv2.VideoCapture(str(p)); o = []
    while True:
        ok, x = v.read()
        if not ok: return o
        o.append(x[4:1084])
F = rd(G / f"{film}.mp4"); song = list(range(a, b + 1)); at = {f: int(round(np.interp(f, [m[0] for m in M], [m[1] for m in M]))) for f in song}; assert max(at.values()) < len(F), (at[b], len(F))
for f in song: cv2.imwrite(str(O / f"{f}.jpg"), F[at[f]], [cv2.IMWRITE_JPEG_QUALITY, 94])
P = {"_doc": "outlines[thing][song frame] = list of closed outlines, each a list of [x, y] at 1920 x 1080, about 6 px apart, smoothed. Things as SAM 3.1 found them; hand0, hand1 are followed as two separate hands.", "outlines": {}}
for m in sorted((G / "masks").glob(f"{film}_*.mp4")):
    K = rd(m); n = m.stem[len(film) + 1:]; P["outlines"][n] = {}
    for f in song:
        k = cv2.GaussianBlur(K[at[f]][:, :, 0], (0, 0), 2.5); c, _ = cv2.findContours((k > 127).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); L = []
        for q in c:
            if cv2.contourArea(q) < 350: continue
            q = q[:, 0].astype(np.float32); w = np.pad(q, ((6, 6), (0, 0)), mode="wrap"); q = np.stack([np.convolve(w[:, i], np.ones(13) / 13, "valid") for i in (0, 1)], 1)[::6]; L.append(np.round(q, 1).tolist())
        P["outlines"][n][str(f)] = L
(O / "outlines.json").write_text(json.dumps(P))
g = [cv2.resize(cv2.cvtColor(F[at[f]], cv2.COLOR_BGR2GRAY), (960, 540), interpolation=cv2.INTER_AREA) for f in song]
def fl(q):
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); return cv2.resize(d.calc(q[0], q[1], None), (480, 270), interpolation=cv2.INTER_AREA).astype(np.float32) * 2
with ThreadPoolExecutor(8) as ex: fw = list(ex.map(fl, zip(g, g[1:]))); bw = list(ex.map(fl, zip(g[1:], g)))
np.savez_compressed(O / "flow.npz", first=a, forward=np.stack(fw).astype(np.float16), backward=np.stack(bw).astype(np.float16)); print(s, len(song), {k: sum(bool(v) for v in o.values()) for k, o in P["outlines"].items()})
