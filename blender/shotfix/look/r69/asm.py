"""asm.py [pieces]: the final chorus's renders laid out as look.py wants them: render/<piece>/codex/<piece> (the guide), look69/light/<piece> (its own light), look69/ringset/<piece> (the ring layers and their log, under the piece's
name); and, for the ring close-ups, where the hands are (from the ring's fixed place in the picture)"""
import json, os, sys
from pathlib import Path
R = Path("/home/antiai-aiclub/Projects/sugar-push"); L, O = R / "renders/m5/look69", R / "renders/m5/look"
P = {"S12.1": (7079, 7159), "S12.2": (7160, 7260)}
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
