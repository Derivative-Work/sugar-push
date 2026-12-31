"""compare.py <round> : keeptest.sh's pictures, whole project against kept files: the largest and mean difference in 8-bit steps, and whether the shot's own record (shot_*.json) says the same"""
import sys, json, glob, os
import numpy as np, cv2
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", sys.argv[1]); bad = 0
SKIP = ("timing_s", "wall_s", "gpu_wait_s", "render", "made", "out")
for a in sorted(glob.glob(f"{O}/full/*/**/frames/*.png", recursive=True)):
    k = a[len(O) + 6:]; b = f"{O}/trim/{k}"; n = k.split("/")[0]
    if not os.path.exists(b): print(f"{n:12s} NO TRIMMED PICTURE"); bad += 1; continue
    d = np.abs(cv2.imread(a, -1).astype(int) - cv2.imread(b, -1).astype(int)); ja, jb = (json.load(open(sorted(glob.glob(f"{O}/{m}/{n}/**/shot*.json", recursive=True))[0])) for m in ("full", "trim"))
    df = [q for q in sorted(set(ja) | set(jb)) if q not in SKIP and ja.get(q) != jb.get(q)]; bad += d.max() > 8 or bool(df)
    print(f"{n:12s} max {d.max():3d}  mean {d.mean():.4f}  record {'same' if not df else 'DIFFERS: ' + str({q: (str(ja.get(q))[:90], str(jb.get(q))[:90]) for q in df})[:600]}")
print("COMPARE", "ALL THE SAME" if not bad else f"{bad} to look at")
