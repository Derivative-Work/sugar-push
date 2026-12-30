"""panes.py: where the two window panes are in the picture, frame by frame, from ins64.json's cameras (S9.1: the hall's window at y 2.1, seen from outside; S9.3: the window built for it)"""
import json, numpy as np
from pathlib import Path
R = Path("/home/antiai-aiclub/Projects/sugar-push/scratch/m5_review/r64"); J = json.loads((R / "ins64.json").read_text())
def proj(S, f, pts):
    a, b = S["frames"]; l = np.array(S["cam"][0]) + np.array(S["move"]) * (f - a) / (b - a); z = l - np.array(S["cam"][1]); z /= np.linalg.norm(z); x = np.cross([0, 0, 1], z); x /= np.linalg.norm(x); y = np.cross(z, x); k = S["lens"] / 18
    o = []
    for p in pts: q = np.array(p) - l; u, v, w = q @ x, q @ y, -(q @ z); o.append([round((u / w * k + 1) * 960, 2), round((1 - v / w * k * 16 / 9) * 540, 2)])
    return o
D = {"S9.1": ("street_S9.1", [(10.15, 1.45, 3.55), (10.15, 2.75, 3.55), (10.15, 2.75, .95), (10.15, 1.45, .95)]), "S9.3": ("horizon_S9.3", [(.65, -19.35, 3.55), (-.65, -19.35, 3.55), (-.65, -19.35, .95), (.65, -19.35, .95)])}
for s, (n, P) in D.items(): S = J[n]; a, b = S["frames"]; o = {str(f): proj(S, f, P) for f in range(a, b + 1)}; (R / f"pane_{s}.json").write_text(json.dumps(o)); print(s, o[str(a)], o[str(b)])
