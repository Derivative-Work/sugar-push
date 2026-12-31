"""Question 115 (decisions 86): which 29 of the 53 couples that left at 124 leave at 120 instead (the cut S4.7c -> S5.1, the
year's jump to 2019), spread so the floor reads thinner without a hole: the 24 that stay to 124 chosen by farthest-point
sampling over the slot centres, starting from the class's seven lanes and the 2025 four (on the floor through S5.1 anyway).
Deterministic (no draw). Prints the list and the spacing before and after."""
import json
import numpy as np
L = json.load(open("renders/m4/crowd/take_f/layout.json"))
CR = json.load(open("config/crowd_rig.json"))
W = json.load(open("config/world.json"))
keep = set(CR["keep_2025"])
fixed = [np.array([0.0, y]) for y in W["class_line"]["lane_y"]]
cand = {}
for s in L["couples"]:
    p = np.array([s["cx"], s["cy"]])
    if s["id"] in keep:
        fixed.append(p)
    else:
        cand[s["id"]] = p
sel = []
pts = list(fixed)
ids = sorted(cand)
while len(sel) < 24:
    best = max((i for i in ids if i not in sel), key=lambda i: min(np.linalg.norm(cand[i] - q) for q in pts))
    sel.append(best)
    pts.append(cand[best])
leave120 = sorted(i for i in ids if i not in sel)
def nn(P):
    P = np.array(P)
    D = np.linalg.norm(P[:, None] - P[None], axis=-1) + np.eye(len(P)) * 99
    return D.min(1)
allp = fixed + [cand[i] for i in ids]
stay = fixed + [cand[i] for i in sel]
a, b = nn(allp), nn(stay)
# the largest empty circle inside the floor's used area (a hole), before and after, on a 0.25 m grid
xs = np.array([p[0] for p in allp]); ys = np.array([p[1] for p in allp])
gx, gy = np.meshgrid(np.arange(xs.min(), xs.max() + 0.01, 0.25), np.arange(ys.min(), ys.max() + 0.01, 0.25))
G = np.stack([gx.ravel(), gy.ravel()], 1)
def hole(P):
    P = np.array(P)
    return float(np.linalg.norm(G[:, None] - P[None], axis=-1).min(1).max())
print(json.dumps({"leave_120": leave120, "n": len(leave120), "stay_to_124": sorted(sel),
                  "nearest_neighbour_m": {"all_64": [round(float(np.median(a)), 2), round(float(a.max()), 2)],
                                          "35_at_S5.1": [round(float(np.median(b)), 2), round(float(b.max()), 2)]},
                  "largest_gap_radius_m": {"all_64": round(hole(allp), 2), "35_at_S5.1": round(hole(stay), 2)}}, indent=1))
