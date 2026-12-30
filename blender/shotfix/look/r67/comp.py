"""comp.py <vector frames S10.6> <out> [frames]: his finished hand laid on the drawn bridge: its outline from our own render, moved to where the take has it and tightened by what differs from the take's plain backdrop; the signet is our own render's
(the generator, given a hand with it, drew a black stone and then a thin band: it is given a bare hand)"""
import sys, cv2, numpy as np
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
R = Path("/home/antiai-aiclub/Projects/sugar-push"); O = R / "renders/m5/look"; L = R / "renders/m5/look67"; V, D = Path(sys.argv[1]), Path(sys.argv[2]); A0 = 6209
rs = lambda x: cv2.resize(x, (1920, 1080), interpolation=cv2.INTER_CUBIC); G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s); ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def flow(f):
    """how far the take's hand lies from our render's, round the ring"""
    t = cv2.imread(str(O / f"steady/S10.6b_s139/{f}.png")); t = t[:1080] if t.shape[1] == 1920 else rs(t); g = rs(cv2.imread(str(O / f"layout/S10.6b/{f}.png"))[:, :, :3]); q = cv2.imread(str(L / f"ring2/rgba/{f - A0:04d}.png"), -1)[..., 3]
    if (q > 128).sum() < 30: return f, None
    y, x = [int(v.mean()) for v in np.nonzero(q > 128)]; e = []; a, b = int(np.clip(x - 90, 0, 1740)), int(np.clip(y - 90, 0, 900))
    for im in (g, t):
        z = np.log(cv2.cvtColor(im[b:b + 180, a:a + 180], cv2.COLOR_BGR2GRAY).astype(np.float32) + 4); z = G(z, 1.2) - G(z, 18); e.append(np.clip(z / (np.abs(z).mean() * 5 + 1e-3) * 127 + 128, 0, 255).astype(np.uint8))
    v = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(e[0], e[1], None); k = cv2.dilate(q[b:b + 180, a:a + 180], np.ones((41, 41), np.uint8)) > 0
    return f, (float(np.median(v[..., 0][k])), float(np.median(v[..., 1][k])))


def one(j):
    f, (dx, dy) = j; cv2.setNumThreads(1); mv = lambda x: cv2.warpAffine(x, np.float32([[1, 0, dx], [0, 1, dy]]), (1920, 1080), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    t = cv2.imread(str(O / f"clean/S10.6b_hand/{f}.png"))[:, :, :3].astype(np.float32); v = cv2.imread(str(V / f"{f}.png"))[:, :, :3].astype(np.float32)
    a = np.clip(mv(rs(cv2.imread(str(L / f"hand/rgba/{f - A0:04d}.png"), -1)[..., 3]).astype(np.float32) / 255), 0, 1); m = (a > .5).astype(np.uint8); E = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    out = 1 - cv2.dilate(m, E(16)).astype(np.float32); B = G(t * out[..., None], 40) / (G(out, 40)[..., None] + 1e-3)                       # the plain backdrop, as the take has it here
    r, r2 = (cv2.imread(str(L / f"{n}/rgba/{f - A0:04d}.png"), -1).astype(np.float32) for n in ("ring", "ring2")); r[..., :3] = .62 * r[..., :3] + .40 * r2[..., :3] + 26 * ss(r[..., :3].max(2, keepdims=True), 90, 200); r[..., :3] *= r[..., 3:] / 255; r = G(r, .7)      # (the hall's few lamps in the gold, and a warm room round them)
    r = np.clip(mv(r), 0, 255); ra = r[..., 3:] / 255
    if ra.max() > .01:
        sh = G(np.roll(ra[..., 0], (4, 2), (0, 1)), 4)[..., None]; t = t * (1 - .45 * sh); t = t * (1 - ra) + r[..., :3] * ra
    d = np.abs(G(t, 1) - B).max(2); k = np.maximum(G(cv2.erode(m, E(5)).astype(np.float32), 1.5), G(cv2.dilate(m, E(6)).astype(np.float32), 1.5) * ss(d, 7, 20)); k = np.clip(G(k, .8), 0, 1)[..., None]
    cv2.imwrite(str(D / f"{f}.png"), np.clip(v * (1 - k) + t * k + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1]); return f


if __name__ == "__main__":
    F = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else list(range(A0, A0 + 61)); D.mkdir(parents=True, exist_ok=len(sys.argv) > 3)
    with ProcessPoolExecutor(10) as ex:
        Q = dict(ex.map(flow, range(A0, A0 + 61))); X = np.array([f for f in Q if Q[f]]); Y = np.array([Q[f] for f in X]); Y = np.array([np.median(Y[max(0, i - 4):i + 5], 0) for i in range(len(Y))]); Y = np.stack([np.convolve(np.pad(Y[:, i], 3, mode="edge"), np.ones(7) / 7, "valid") for i in (0, 1)], 1)
        print("COMP offset", np.abs(Y).max(0).round(1), "ring seen in", len(X)); list(ex.map(one, [(f, (float(np.interp(f, X, Y[:, 0])), float(np.interp(f, X, Y[:, 1])))) for f in F]))
