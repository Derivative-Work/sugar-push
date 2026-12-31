"""handlight.py: the joined hands' guide with the light of the hands filmed before (renders/m5/ending48/carry_new, decisions 249; human interventions 142 named them the good example): on their skin the old picture, brought up to the guide's brightness; cloth and room stay the guide's.
The hands' outline is cut once (7594: GrabCut inside a loose outline) and carried to every frame by the camera's own move, measured on the guide"""
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
import cv2, numpy as np
R = Path("/home/antiai-aiclub/Projects/sugar-push"); G, C, O = R / "renders/m5/look/render/S12.3h/codex/S12.3h", R / "renders/m5/ending48/carry_new", R / "renders/m5/look/render/S12.3n/codex/S12.3n"; K = 7594
B = np.float32([[366, 365], [395, 310], [440, 235], [492, 118], [566, 126], [564, 235], [632, 306], [686, 248], [795, 255], [905, 285], [932, 318], [908, 392], [800, 392], [790, 455], [735, 505], [742, 535], [712, 575], [655, 574], [366, 530]]); Y = np.float32([.114, .587, .299])
rd = lambda d, f: cv2.imread(str(d / f"{f if f <= 7607 else 2 * 7607 - f}.png"))[:, :, :3]
def cut():
    g = rd(G, K); k = np.zeros(g.shape[:2], np.uint8); cv2.fillPoly(k, [B.astype(np.int32)], 1); i = cv2.erode(k, np.ones((25, 25), np.uint8)); m = np.where(k > 0, cv2.GC_PR_FGD, cv2.GC_BGD).astype(np.uint8); m[i > 0] = cv2.GC_FGD; cv2.fillPoly(m, [np.int32([[770, 335], [900, 380], [850, 387], [800, 378], [782, 366]])], cv2.GC_FGD); h = cv2.cvtColor(g.astype(np.float32) / 255, cv2.COLOR_BGR2HSV)
    m[(k > 0) & (i == 0) & (h[..., 2] < .36)] = cv2.GC_BGD; b, f = np.zeros((1, 65)), np.zeros((1, 65)); cv2.grabCut(g, m, None, b, f, 6, cv2.GC_INIT_WITH_MASK); m = (((m == 1) | (m == 3)) & (h[..., 2] > .3)).astype(np.uint8); n, l, s, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)))
    return (l == 1 + int(np.argmax(s[1:, 4]))).astype(np.float32)
def moves(F):
    """the camera's move from K to every frame: points on the sharp hands and sleeves followed from frame to frame on the guide, one similarity a step"""
    e = lambda f: cv2.cvtColor(rd(G, f), cv2.COLOR_BGR2GRAY); W = {K: np.eye(3)}
    for d in (-1, 1):
        f, M = K, np.eye(3)
        while f + d in F:
            i, j = e(f), e(f + d); L = np.linalg.inv(np.eye(3)) if M is None else M; w = np.zeros(i.shape, np.uint8); q = cv2.perspectiveTransform(np.float32([[[0, 215], [560, 110], [560, 235], [690, 240], [940, 270], [1280, 420], [1280, 700], [780, 470], [700, 580], [360, 570], [0, 560]]]), L.astype(np.float64))[0]
            cv2.fillPoly(w, [np.clip(q, -2000, 4000).astype(np.int32)], 255); p = cv2.goodFeaturesToTrack(i, 700, .004, 6, mask=w); n, o, _ = cv2.calcOpticalFlowPyrLK(i, j, p, None, winSize=(25, 25), maxLevel=3); z, k, _ = cv2.calcOpticalFlowPyrLK(j, i, n, None, winSize=(25, 25), maxLevel=3)
            g = (o[:, 0] > 0) & (k[:, 0] > 0) & (np.linalg.norm((z - p)[:, 0], axis=1) < .3); A, _ = cv2.estimateAffinePartial2D(p[g], n[g], ransacReprojThreshold=.5); M = np.vstack([A, [0, 0, 1]]) @ M; f += d; W[f] = M
    return [W[f][:2].astype(np.float32) for f in F]
def one(q):
    f, W, m = q; cv2.setNumThreads(1); g, c = rd(G, f).astype(np.float32), rd(C, f).astype(np.float32); m = cv2.warpAffine(m, W, (1280, 720), flags=cv2.INTER_LINEAR); m = np.clip((cv2.GaussianBlur(m, (0, 0), 1.6) - .18) / .5, 0, 1)[..., None]
    x, y = W @ np.float32([521, 192, 1]); r = 1 / 1.0 * float(np.hypot(W[0, 0], W[1, 0])); yy, xx = np.mgrid[:720, :1280]          # the shadow on his thumb's joint, nearly gone: dark and reddish, it could be taken for a bruise
    z = np.clip(1.5 - np.hypot((xx - x) / (44 * r), (yy - y) / (40 * r)), 0, 1)[..., None]; l_ = cv2.GaussianBlur(c, (0, 0), 3 * r); v = m[..., 0] > .9; o = c[v & (np.hypot(xx - x, yy - y) < 85 * r) & (np.hypot(xx - x, yy - y) > 42 * r)]; t = np.median(o, 0)
    c = c * (1 - z) + z * np.maximum(c, c * np.clip(t / (l_ + 1), 1, 6) ** .85)
    a, b = (c / 255) ** 2.2, (g / 255) ** 2.2; w = m[..., 0] > .9; a *= .85 * (b[w] @ Y).mean() / max((a[w] @ Y).mean(), 1e-5); a = 255 * np.clip(a / (1 + np.maximum(a - .45, 0)), 0, 1) ** (1 / 2.2)
    h = cv2.cvtColor(g / 255, cv2.COLOR_BGR2HSV); e = ((h[..., 0] < 26) & (h[..., 1] > .58) & (h[..., 2] > .3)).astype(np.float32) * ((yy - W[1, 2]) / r > 485) * ((xx - W[0, 2]) / r < 742) * (cv2.dilate((m[..., 0] > .5).astype(np.uint8), np.ones((int(19 * r) | 1,) * 2, np.uint8)) > 0)          # what is left of the guide's own lit edge round them: dark
    g = g * (1 - .75 * cv2.GaussianBlur(e, (0, 0), 1.2)[..., None])
    cv2.imwrite(str(O / f"{f}.png"), np.clip(g * (1 - m) + a * m + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1]); return float(m.mean())
if __name__ == "__main__":
    O.mkdir(parents=True, exist_ok=False); M, F = cut(), list(range(7418, 7611))
    with ProcessPoolExecutor(8, mp_context=get_context("spawn")) as ex:
        W = moves(F); v = list(ex.map(one, [(f, w, M) for f, w in zip(F, W)]))
    print("HANDLIGHT", len(v), "scale", round(float(W[0][0, 0]), 3), round(float(W[-4][0, 0]), 3), "skin", round(min(v), 4), round(max(v), 4), "largest step", round(max(abs(a - b) for a, b in zip(v, v[1:])), 5))
