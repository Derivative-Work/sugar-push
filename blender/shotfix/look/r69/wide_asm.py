"""wide_asm.py: the ending's wide (S12.2w, 7261-7417) laid out for look.py: every frame from the partner whose beat it is (config/m5_shotfix.json's note), a hard change on the beat; 7418-7421 are the last frames backwards (the length must be 8 k + 1).
Its light: the approved ending's own pictures (renders/m5/ending48/parts)"""
import json, os
from pathlib import Path
R = Path("/home/antiai-aiclub/Projects/sugar-push"); L, O = R / "renders/m5/look69", R / "renders/m5/look"; P = R / "renders/m5/ending48/parts"
B = [(7261, 7281, "own_7261", "S12.2a", "w_own_7261"), (7282, 7301, "18_7278", "S12.2a", "w_f18_7276"), (7302, 7322, "44_7298", "S12.2a", "w_f44_7296"), (7323, 7342, "24_7319", "S12.2a", "w_f24_7317"), (7343, 7363, "32_7343", "S12.3", "w_f32_7343"),
     (7364, 7383, "50_7360", "S12.3", "w_f50_7358"), (7384, 7403, "36_7380", "S12.3", "w_f36_7378"), (7404, 7417, "own_7400", "S12.3", "w_own_7398")]
g, l = O / "render/S12.2w/codex/S12.2w", L / "light/S12.2w"; g.mkdir(parents=True, exist_ok=True); l.mkdir(parents=True, exist_ok=True); n = 0
for f in range(7261, 7422):
    q = f if f <= 7417 else 2 * 7417 - f; a, b, d, s, w = next(x for x in B if x[0] <= q <= x[1])
    for src, dst in ((L / f"wide/{d}/codex/{s}/{q:04d}.png", g), (P / w / s / f"frames/{q:04d}.png", l)):
        assert src.exists(), src
        if not (dst / f"{f:04d}.png").is_symlink(): os.symlink(src, dst / f"{f:04d}.png"); n += 1
h = {k: v for s in ("S12.2a", "S12.3") for k, v in json.loads((R / f"renders/m5/look60/pts/{s}.json").read_text())["hands"].items()}
for f in range(7418, 7430): h[str(f)] = h[str(max(7401, 2 * 7417 - f))]
(R / "renders/m5/look60/pts/S12.2w.json").write_text(json.dumps({"hands": h, "heads": {}})); print("WIDE", n, "links;", len(h), "frames of hands")
