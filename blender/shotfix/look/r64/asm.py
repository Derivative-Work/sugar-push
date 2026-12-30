"""asm.py: the breakdown's renders laid out as look.py wants them; a frozen shot's one picture stands for all its frames"""
import os, sys
from pathlib import Path
R = Path("/home/antiai-aiclub/Projects/sugar-push"); L, O = R / "renders/m5/look64", R / "renders/m5/look"
def lay(dst, *src):
    """src: (folder, first, last): each frame its own picture, or the folder's only one"""
    dst.mkdir(parents=True, exist_ok=False); n = 0
    for d, a, b in src:
        q = sorted(d.glob("*.png")); assert len(q) in (1, b - a + 1), (d, len(q))
        for f in range(a, b + 1): os.symlink(q[0] if len(q) == 1 else d / f"{f:04d}.png", dst / f"{f:04d}.png"); assert (dst / f"{f:04d}.png").exists(), (dst, f); n += 1
    print("ASM", dst.relative_to(R), n)
T = lambda s, n=None: L / f"traced/{n or s}/codex/{s}"; P = lambda s: next((L / f"plain/{s}").glob(f"codex/{s}"))
for s, a, b in (("S9.1", 4972, 5052), ("S9.2", 5053, 5132), ("S9.3", 5133, 5213), ("S9.4", 5214, 5294), ("S9.6", 5356, 5415), ("S9.8", 5538, 5614), ("S9.9", 5700, 5781)): lay(O / f"render/{s}/codex/{s}", (T(s), a, b))
lay(O / "render/S9.5/codex/S9.5", (T("S9.5", "S9.5_lit"), 5295, 5345), (T("S9.5", "S9.5_dark"), 5346, 5355)); lay(O / "render/S9.7/codex/S9.7", (T("S9.7", "S9.7_dark"), 5416, 5537))
for s, a, b in (("S9.1", 4972, 5052), ("S9.2", 5053, 5132), ("S9.3", 5133, 5213), ("S9.4", 5214, 5294), ("S9.6", 5356, 5415), ("S9.9", 5700, 5781)): lay(L / f"light/{s}", (P(s), a, b))
for k in ("hers", "his"): lay(L / f"skin/S9.8/{k}", (next((L / f"skin/S9.8_{k}").glob(f"{k}/S9.8")), 5538, 5614))
d = L / "page"; d.mkdir(); [os.symlink(L / "page.png", d / f"{f:04d}.png") for f in range(5356, 5416)]
