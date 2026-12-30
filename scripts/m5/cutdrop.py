"""M5: lost data at a change of partner (the final chorus: human interventions 145, 146; decisions 271). At a cut the stream sends the whole new picture as pieces (H.264 slices, bands along the rows). The pieces that carry the joined
hands don't arrive, so the decoder leaves what it had there: for a few frames the last partner's hands lie in the new partner's place, in bands, until a full picture comes. Two ordinary pairs of hands, a real encoder, a real decoder, and
nothing drawn. Only the blocks that come out wrong are shown; the rest stays as sharp as it was.
  .venv/bin/python scripts/m5/cutdrop.py <config.json> <out dir>
config: {"size": 640, "mbs": 17, "q": 26, "ec": "favor_inter", "pics": {"<song frame>": "<picture>"} , "jobs": [{"at": <first frame after the cut>, "heal": <the full picture>, "share": .6 (of the hands' slices lost at the cut), "stray": .2 (after it), "seed": 1, "also": [further frames that lose the hands' slices]}],
         "hands": [[first, last, [[x, y, r] | [[x, y], ...], ...]], ...]}   (where the hands are, 1280 x 720: circles or outlines)"""
import json
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import pdrop

C, out = json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
w = C.get("size", 640)
h = w * 9 // 16


def hands(f):
    m = np.zeros((720, 1280), np.uint8)
    for a, b, q in C["hands"]:
        if a <= f <= b:
            for o in q:
                if isinstance(o[0], (int, float)):
                    cv2.circle(m, (round(o[0]), round(o[1])), round(o[2]), 255, -1)
                else:
                    cv2.fillPoly(m, [np.int32(o)], 255)
    return m


def main():
    for J in C["jobs"]:
        t = Path(tempfile.mkdtemp())
        F = list(range(J["at"] - J.get("pre", 5), J["heal"]))
        for d in ("src", "skin"):
            (t / d).mkdir()
        for f in F:
            p = Path(C["pics"][str(f)]).resolve()
            assert p.exists(), p
            (t / f"src/{f:04d}.png").symlink_to(p)
            m = hands(f)
            for g in (J["at"] - 1, J["at"]):                                                # the last partner's hands and the next one's
                m |= hands(g)
            cv2.imwrite(str(t / f"skin/{f:04d}.png"), m)
        drop = {J["at"]: J.get("share", 1.), **{g: J.get("share", 1.) for g in J.get("also", [])}}
        sys.argv = [sys.argv[0], "--open"]
        good, bad = pdrop.bands(F, t / "src", w, h, J.get("mbs", C.get("mbs", 17)), t, [t / "skin", t / "skin"], J.get("q", C.get("q", 26)), drop, J.get("stray", .2), np.random.default_rng(J.get("seed", 41)), 2, C.get("ec", "favor_inter"))
        assert len(good) == len(bad) == len(F), (len(good), len(bad), len(F))
        sh = []
        for i, f in enumerate(F):
            if f < J["at"]:
                continue
            T = cv2.imread(str(t / f"src/{f:04d}.png"))[:, :, :3]
            H, W = T.shape[:2]
            s = W // w
            B, G = bad[i].astype(np.float32), good[i].astype(np.float32)
            m = cv2.resize(np.abs(B - G).max(2)[:h // 16 * 16], (w // 16, h // 16), interpolation=cv2.INTER_AREA) > C.get("thr", 5)
            m = np.vstack([m, m[-1:]]) if h % 16 else m
            M = np.kron(m, np.ones((16 * s, 16 * s), bool))[:H, :W]
            # inside a block soft as the small picture is, but the blocks' edges stay edges
            L, N = cv2.resize(B, (w * s, h * s), interpolation=cv2.INTER_LINEAR), np.repeat(np.repeat(B, s, 0), s, 1)
            yy, xx = np.mgrid[:h * s, :w * s]
            e = np.minimum(np.minimum(yy % (16 * s), 16 * s - 1 - yy % (16 * s)), np.minimum(xx % (16 * s), 16 * s - 1 - xx % (16 * s)))[..., None]
            L = np.where(e < s, N, L)[:H, :W]
            T[M] = np.clip(L + .5, 0, 255).astype(np.uint8)[M]
            sh.append(float(M.mean()))
            cv2.imwrite(str(out / f"{f:04d}.png"), T, [cv2.IMWRITE_PNG_COMPRESSION, 1])
        print("CUTDROP", J["at"], "to", J["heal"] - 1, "wrong blocks, share of the picture:", [round(x, 2) for x in sh], flush=True)


if __name__ == "__main__":
    main()
