"""asm.py [pieces]: the final chorus's renders laid out as look.py wants them: render/<piece>/codex/<piece> (the guide), look68/light/<piece> (its own light), look68/ringset/<piece> (the ring layers and their log, under the piece's
name); and, for the ring close-ups, where the hands are (from the ring's fixed place in the picture)"""
import json, os, sys
from pathlib import Path
R = Path("/home/antiai-aiclub/Projects/sugar-push"); L, O = R / "renders/m5/look68", R / "renders/m5/look"
P = {"S11.1k0": (6270, 6310), "S11.1k6": (6311, 6350), "S11.2k5": (6351, 6391), "S11.2k4": (6392, 6430), "S11.3k3": (6431, 6511), "S11.4": (6512, 6592), "S11.5": (6593, 6673), "S11.6": (6674, 6753), "S11.6ak2": (6754, 6794), "S11.6ak6": (6795, 6814), "S11.7": (6815, 6915), "S11.7a": (6916, 7017), "S11.8": (7018, 7078), "S11.8a": (7048, 7067),
     "S11.3ak5": (6360, 6376), "S11.3ak0": (6280, 6296), "S11.3ak4": (6400, 6416), "S11.3ak6": (6325, 6341)}
def link(src, dst, a, b, need=True):
    if dst.exists(): print("ASM have", dst.relative_to(R)); return
    miss = [f for f in range(a, b + 1) if not (src / f"{f:04d}.png").exists()]; assert not (need and miss), (str(src), miss[:4], len(miss)); dst.mkdir(parents=True)
    for f in range(a, b + 1):
        if f not in miss: os.symlink(src / f"{f:04d}.png", dst / f"{f:04d}.png")
    print("ASM", dst.relative_to(R), b - a + 1 - len(miss), "of", b - a + 1)
for p in sys.argv[1:] or P:
    a, b = P[p]; c = p.startswith("S11.3ak"); s = {"5": "S11.2", "4": "S11.2", "0": "S11.1", "6": "S11.1"}[p[-1]] if c else p[:-2] if p[-2] == "k" else p; n = "ring_" + p[-2:] if c else p
    link(L / f"{'ring' if c else 'traced'}/{n}/codex/{s}", O / f"render/{p}/codex/{p}", a, b); link(L / f"{'ringp' if c else 'plain'}/{n}/codex/{s}", L / f"light/{p}", a, b)
    if (L / f"rings/{n}.log").exists():
        for k in ("lit", "mask"): link(L / f"rings/{n}/{k}/{s}", L / f"ringset/{p}/{k}/{p}", a, b, False)
        (L / f"ringset/{p}.log").write_text((L / f"rings/{n}.log").read_text().replace(f"LOOK51 mask {s} ", f"LOOK51 mask {p} ").replace(f"LOOK51 lit {s} ", f"LOOK51 lit {p} "))
    if c: (R / f"renders/m5/look60/pts/{p}.json").write_text(json.dumps({"hands": {f: [[560, 400, 300], [740, 350, 300]] for f in range(a, b + 9)}, "heads": {}}))
