"""sheet.py <out.png> <shot_arm[_seed]> ...: a row per experiment, his head every 8 frames (brighter for looking)"""
import sys, os, cv2, numpy as np
sys.path.insert(0, "scripts/m5"); os.environ["M5_LOOK"] = "config/m5_look.json"
import look as L
q = L.C["shots"]["S8.3"]["melt"]; r = []; F = list(range(4691, 4769, 7))
for n in sys.argv[2:]:
    s, arm, seed = (n.split(":") + ["139"])[:3]
    if s == "final": V = {f: cv2.imread(f"renders/m5/look/{arm}/{f}.png") for f in F}
    else:
        c = cv2.VideoCapture(f"assets/gen/m5/look/{s}_4689-4769_{arm}_s{seed}.mp4"); A = []
        while True:
            ok, im = c.read()
            if not ok: break
            A.append(im)
        assert len(A) == 81, (n, len(A)); V = {f: cv2.resize(A[f - 4689], (1920, 1088), interpolation=cv2.INTER_CUBIC)[4:1084] for f in F}
    row = []
    for f in F:
        x, y = L.melt_head("S8.3", q, f); a = cv2.getRectSubPix(V[f], (430, 460), (x + 45, y + 20)); row.append(cv2.resize(a, (172, 184), interpolation=cv2.INTER_AREA))
    a = np.clip((np.hstack(row) / 255.) ** .65 * 255, 0, 255).astype(np.uint8); cv2.putText(a, n, (4, 14), 0, .45, (255, 255, 255), 1); r.append(a)
cv2.imwrite(sys.argv[1], np.vstack(r))
