"""wide_setup.py: the ending's partners slipping into one another (as S8.3, decisions 269; S11.3, 271): a config of its own (look69w.json). S12.2w: the guide changes hard on the beat; S12.2x: the guides of two partners cross-fade over nine frames round it.
Both: one still in the middle of every partner's beat, a first stage of 576 x 320, then the second stage alone from 0.725"""
import json, os
from pathlib import Path
import cv2, numpy as np
R = Path("/home/antiai-aiclub/Projects/sugar-push"); O, L = R / "renders/m5/look", R / "renders/m5/look69"; C = json.loads((R / "config/m5_look.json").read_text()); S = C["shots"]; d = C["arms"]["d"]; X = O.relative_to(R)
S["S12.2x"] = {**S["S12.2w"], "frames_from": f"{X}/layout/S12.2x"}; S["S12.2o"] = {**S["S12.2w"], "frames_from": f"{X}/layout/S12.2o"}
C["arms"].update({"hl": {**d, "half": "lh", "sig2": "0.725, 0.421875, 0.0"}, "lo": {**d, "size": [576, 320]}, "hs": {**d, "half": "lh"}}); (R / "scratch/m5_review/r69/look69w.json").write_text(json.dumps(C, indent=1, ensure_ascii=False) + "\n")
B = [(7261, 7281, "own_7261", "S12.2a"), (7282, 7301, "18_7278", "S12.2a"), (7302, 7322, "44_7298", "S12.2a"), (7323, 7342, "24_7319", "S12.2a"), (7343, 7363, "32_7343", "S12.3"), (7364, 7383, "50_7360", "S12.3"), (7384, 7403, "36_7380", "S12.3"), (7404, 7417, "own_7400", "S12.3")]
def pic(i, f):
    a, b, n, s = B[i]; q = sorted((L / f"wide/{n}/codex/{s}").glob("*.png")); f = min(max(f, int(q[0].stem)), int(q[-1].stem)); return cv2.imread(str(L / f"wide/{n}/codex/{s}/{f:04d}.png"))[:, :, :3].astype(np.float32)
g = O / "render/S12.2x/codex/S12.2x"; g.mkdir(parents=True, exist_ok=True)
for f in range(7261, 7422):
    q = f if f <= 7417 else 2 * 7417 - f; i = next(k for k, x in enumerate(B) if x[0] <= q <= x[1]); im = pic(i, q)
    for j, e in ((i + 1, B[i][1] + .5), (i - 1, B[i][0] - .5)):                              # (how far into the next, or still from the last)
        if 0 <= j < len(B) and abs(q - e) < 4.5: w = .5 - abs(q - e) / 9; im = im * (1 - w) + pic(j, q) * w
    if not (g / f"{f:04d}.png").exists(): cv2.imwrite(str(g / f"{f:04d}.png"), np.clip(im + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
h = O / "render/S12.2o/codex/S12.2o"                                                      # S12.2o: the first partner's guide all the way, only the stills say otherwise
if (L / "wide/own_7372").exists():
    h.mkdir(parents=True, exist_ok=True); P = {int(p.stem): p for d in ("own_7261", "own_7286", "own_7315", "own_7343", "own_7372", "own_7400") for p in (L / f"wide/{d}/codex").glob("*/*.png")}
    for f in range(7261, 7422):
        if not (h / f"{f:04d}.png").is_symlink(): os.symlink(P[f if f <= 7417 else 2 * 7417 - f], h / f"{f:04d}.png")
print("WIDE setup", h.exists())
# S12.2v: the partners' stills just after the beat (frames of the same VACE windows), so that the change lands on it; S12.2q: these on the first partner's guide
C = json.loads((R / "scratch/m5_review/r69/look69w.json").read_text()); S = C["shots"]; N = {7261: 7261, 7285: 7285, 7309: 7309, 7325: 7325, 7349: 7349, 7365: 7366, 7389: 7389, 7405: 7405}
S["S12.2v"] = {**S["S12.2w"], "stills": ["first"] + [str(f) for f in N if f != 7261], "arms": {str(f): "sc" for f in N}, "frames_from": f"{X}/layout/S12.2v"}; S["S12.2q"] = {**S["S12.2v"], "frames_from": f"{X}/layout/S12.2q"}
(R / "scratch/m5_review/r69/look69w.json").write_text(json.dumps(C, indent=1, ensure_ascii=False) + "\n")
def ln(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.is_symlink(): os.symlink(src, dst)
for k in ("light", "dark", "raw", "layout"):
    if (O / k / "S12.2w").exists(): ln("S12.2w", O / k / "S12.2v")
    if (O / k / "S12.2o").exists(): ln("S12.2o", O / k / "S12.2q")
for f, q in N.items(): ln(O / f"out/S12.2wt_sc_s139/{q}.png", O / f"out/S12.2vt_sc_s139/{f}.png")
ln("S12.2v_set", O / "out/S12.2q_set"); print("WIDE stills on the beat")
# S12.2r: the best places of both: on the beat where the change came late, in the middle where it was right; two stills for the red-striped partner
C = json.loads((R / "scratch/m5_review/r69/look69w.json").read_text()); S = C["shots"]; M = {7261: "v", 7285: "v", 7309: "v", 7325: "v", 7349: "v", 7365: "v", 7373: "w", 7389: "v", 7413: "w"}
S["S12.2r"] = {**S["S12.2q"], "stills": ["first"] + [str(f) for f in M if f != 7261], "arms": {str(f): "sc" for f in M}, "frames_from": f"{X}/layout/S12.2r"}
(R / "scratch/m5_review/r69/look69w.json").write_text(json.dumps(C, indent=1, ensure_ascii=False) + "\n")
for k in ("light", "dark", "raw", "layout"):
    if (O / k / "S12.2o").exists(): ln("S12.2o", O / k / "S12.2r")
for f, w in M.items(): ln(f"../S12.2{w}_set/{f}.png", O / f"out/S12.2r_set/{f}.png")
print("WIDE both", all((O / f"out/S12.2r_set/{f}.png").exists() for f in M))
C = json.loads((R / "scratch/m5_review/r69/look69w.json").read_text()); C["shots"]["S12.2r"]["boards"] = "scratch/m5_review/r69/boards_S12.2w.json"          # (the window across the street stays blue: bluewin.py)
(R / "scratch/m5_review/r69/look69w.json").write_text(json.dumps(C, indent=1, ensure_ascii=False) + "\n")
