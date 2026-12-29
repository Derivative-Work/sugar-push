"""M5: a missed P frame, for real (human interventions 145: "glitch artifacts from dropped data (such as a missed P frame)"). The finished cut is encoded by a real codec (MPEG-4 part 2: one full picture at the start, then only
P frames: each block is a piece of the picture before, moved, plus a correction), at a third of the size, so that its 16 px macroblocks are 48 px here. Some P frames are taken out of the stream and the rest is decoded: the decoder
goes on moving and correcting a picture it no longer has. Nothing heals until the next full picture (--clean), where all snaps back. A lost frame itself is a frozen one, as in a player. Some more packets arrive damaged (--hurt).
Only the macroblocks that come out wrong are shown; where the decoder got it right, the cut stays as sharp as it was.
  .venv/bin/python scripts/m5/pdrop.py <in dir> <out dir> --drop 2922,2923,2931 --clean 2974 [--hurt 2944:3] [--q 9] [--size 640] [--thr 5]
  --skin <hers dir>,<his dir>: the two skins' masks: on the hands what is wrong may move skin about, but never open a dark or a red place in it"""
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np


def closed(src, f, skin):
    """a frame as the codec gets it: a gap wholly inside the two hands (between the fingers) filled with the skin round it, or its dark would be smeared about as a hole in a hand"""
    T = cv2.imread(str(src / f"{f:04d}.png"))[:, :, :3]
    if not skin:
        return T
    H, W = T.shape[:2]
    sk = np.zeros((H, W), np.uint8)
    for d in skin:
        sk |= (cv2.resize(cv2.imread(str(d / f"{f:04d}.png"))[:, :, 0], (W, H)) > 120).astype(np.uint8)
    if not sk.any():
        return T
    y = cv2.cvtColor(T, cv2.COLOR_BGR2GRAY).astype(np.float32)
    lit = sk * (y > np.percentile(y[sk > 0], 35))
    ref = cv2.GaussianBlur(y * lit, (0, 0), 60) / (cv2.GaussianBlur(lit.astype(np.float32), (0, 0), 60) + 1e-6)
    body = cv2.morphologyEx(sk, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, L, st, _ = cv2.connectedComponentsWithStats(1 - body, connectivity=4)
    hole = np.zeros((H, W), np.uint8)
    for i in range(1, n):                                                                   # not open to the outside
        if st[i, 4] < 12000:
            hole[L == i] = 1
    inside = cv2.erode(cv2.morphologyEx(sk, cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8)), np.ones((25, 25), np.uint8))
    n, L, st, _ = cv2.connectedComponentsWithStats(((y < .6 * ref) & (inside > 0)).astype(np.uint8), connectivity=4)
    for i in range(1, n):                                                                   # and what is as dark as a gap in the middle of the skin
        if 60 < st[i, 4] < 12000 and max(st[i, 2], st[i, 3]) < 3.5 * min(st[i, 2], st[i, 3]):
            hole[L == i] = 1
    if not hole.any():
        return T
    hole = cv2.dilate(hole, np.ones((13, 13), np.uint8))
    a = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 2)[..., None]
    q = cv2.inpaint(cv2.resize(T, (W // 2, H // 2), interpolation=cv2.INTER_AREA), cv2.resize(hole, (W // 2, H // 2), interpolation=cv2.INTER_NEAREST), 5, cv2.INPAINT_TELEA)
    return np.clip(T * (1 - a) + cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) * a + .5, 0, 255).astype(np.uint8)


def enc(F, src, w, h, q, tmp, skin=()):
    p = tmp / "in.avi"
    e = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "30", "-i", "-", "-c:v", "mpeg4", "-qscale:v", str(q), "-g", "9999", "-bf", "0", "-sc_threshold", "1000000000",
                          "-mbd", "rd", "-flags", "+mv4", "-pix_fmt", "yuv420p", "-f", "m4v", str(p)], stdin=subprocess.PIPE)
    for f in F:
        e.stdin.write(cv2.resize(closed(src, f, skin), (w, h), interpolation=cv2.INTER_AREA).tobytes())
    e.stdin.close()
    e.wait()
    d = p.read_bytes()
    cuts = []
    i = d.find(b"\x00\x00\x01\xb6")
    head = d[:i]
    while i >= 0:
        j = d.find(b"\x00\x00\x01\xb6", i + 4)
        cuts.append(d[i:j] if j >= 0 else d[i:])
        i = j
    assert len(cuts) == len(F), (len(cuts), len(F))
    return head, cuts


def dec(head, vops, w, h, tmp):
    p = tmp / "x.m4v"
    p.write_bytes(head + b"".join(vops))
    o = subprocess.run(["ffmpeg", "-v", "quiet", "-err_detect", "ignore_err", "-flags", "+output_corrupt", "-ec", "favor_inter", "-threads", "1", "-f", "m4v", "-i", str(p), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    return np.frombuffer(o, np.uint8).reshape(-1, h, w, 3)


def main():
    import tempfile
    a = sys.argv
    arg = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
    src, out = Path(a[1]), Path(a[2])
    w = arg("--size", 640)
    h = w * 9 // 16
    drop = {int(x) for x in arg("--drop", "").split(",") if x}
    hurt = {int(x.split(":")[0]): int(x.split(":")[1]) for x in arg("--hurt", "").split(",") if x}
    clean, thr = arg("--clean", 10 ** 9), arg("--thr", 5.)
    rng = np.random.default_rng(arg("--seed", 41))
    skin = [Path(x) for x in arg("--skin", "").split(",") if x]
    out.mkdir(parents=True, exist_ok=False)
    F = sorted(int(p.stem) for p in src.glob("*.png"))
    tmp = Path(tempfile.mkdtemp())
    A = [f for f in F if f < clean]                                                         # (the full picture at "clean" starts a new stream)
    head, V = enc(A, src, w, h, arg("--q", 9), tmp, skin)
    good = dec(head, V, w, h, tmp)
    keep = [i for i, f in enumerate(A) if f not in drop]
    U = []
    for i in keep:
        v = bytearray(V[i])
        for _ in range(hurt.get(A[i], 0)):                                                  # a damaged packet: some bytes in its second half
            k = int(rng.integers(len(v) // 3, len(v) - 8))
            v[k:k + 3] = bytes(int(x) for x in rng.integers(1, 255, 3))
        U.append(bytes(v))
    bad = dec(head, U, w, h, tmp)
    print("PDROP frames", len(A), "decoded clean", len(good), "with loss", len(bad), "of", len(U))
    at = {}
    last = 0
    for n, i in enumerate(keep):
        at[i] = min(n, len(bad) - 1)
    share = []
    for i, f in enumerate(F):
        T = cv2.imread(str(src / f"{f:04d}.png"))[:, :, :3]
        if f >= clean or i >= len(good):
            cv2.imwrite(str(out / f"{f:04d}.png"), T, [cv2.IMWRITE_PNG_COMPRESSION, 1])
            continue
        if drop and f >= min(drop):
            T = closed(src, f, skin)
        last = at.get(i, last)
        B, G = bad[last].astype(np.float32), good[i].astype(np.float32)
        H, W = T.shape[:2]
        s = W // w
        d = np.abs(B - G).max(2)
        m = cv2.resize(d[:h // 16 * 16], (w // 16, h // 16), interpolation=cv2.INTER_AREA) > thr
        m = np.vstack([m, m[-1:]]) if h % 16 else m
        M = np.kron(m, np.ones((16 * s, 16 * s), bool))[:H, :W]
        # never redder than what is there (nothing on or beside the hands may read as a wound)
        Y, C = (cv2.cvtColor(x / 255, cv2.COLOR_BGR2YCrCb) for x in (B, G))
        top = cv2.dilate(cv2.GaussianBlur(C[..., 1], (0, 0), 1.5), np.ones((25, 25), np.uint8))
        Y[..., 1] = np.minimum(Y[..., 1], top)
        B = np.clip(cv2.cvtColor(Y, cv2.COLOR_YCrCb2BGR) * 255, 0, 255)
        L = cv2.resize(B, (w * s, h * s), interpolation=cv2.INTER_LINEAR)
        # inside a macroblock soft as the small picture is, but the squares' edges stay edges
        E = np.kron(np.ones((h, w)), np.ones((s, s)))[..., None]
        N = np.repeat(np.repeat(B, s, 0), s, 1)
        yy, xx = np.mgrid[:h * s, :w * s]
        e = np.minimum(np.minimum(yy % (16 * s), 16 * s - 1 - yy % (16 * s)), np.minimum(xx % (16 * s), 16 * s - 1 - xx % (16 * s)))[..., None]
        L = np.where(e < s, N, L) * E
        O = T.copy()
        O[:h * s, :w * s][M[:h * s, :w * s]] = np.clip(L + .5, 0, 255).astype(np.uint8)[M[:h * s, :w * s]]
        if skin:
            sk = np.zeros((H, W), np.uint8)
            for d_ in skin:
                sk |= (cv2.resize(cv2.imread(str(d_ / f"{f:04d}.png"))[:, :, 0], (W, H)) > 120).astype(np.uint8)
            if sk.any():
                sk = cv2.morphologyEx(sk, cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8))      # (with the gap between a thumb and its hand)
                t_, o_ = (cv2.cvtColor(x.astype(np.float32) / 255, cv2.COLOR_BGR2YCrCb) for x in (T, O))
                inn = cv2.erode(sk, np.ones((9, 9), np.uint8)).astype(np.float32)
                lit = inn * (t_[..., 0] > np.percentile(t_[..., 0][sk > 0], 35))
                b_ = lambda x, r: cv2.GaussianBlur(x, (0, 0), r)
                s_ = [(b_(t_[..., j] * lit, 60) + 1e-6) / (b_(lit, 60) + 1e-6) for j in range(3)]     # the skin's own light and colour round there
                md = [float(np.median(t_[..., j][lit > 0])) for j in range(3)]
                far = b_(lit, 60) < .01
                for j in range(3):
                    s_[j] = np.where(far, md[j], s_[j])
                c_ = 8 * s                                                                  # half a macroblock: where a wrong piece would put a dark or a red place on skin, the block as it was sent is shown
                hh, ww = H // c_ * c_, W // c_ * c_
                cell = lambda x: cv2.resize(x[:hh, :ww].astype(np.float32), (ww // c_, hh // c_), interpolation=cv2.INTER_AREA)
                ex = s_[1] - .5
                y, cr = o_[..., 0], o_[..., 1]
                wrong = ((y < .66 * s_[0]) & (y < .85 * t_[..., 0])) | (cr > .5 + 1.12 * ex)
                hurt_ = (cell(wrong * sk) > .07) & (cell(sk) > .12)
                U_ = np.kron(hurt_, np.ones((c_, c_), bool))
                U_ = np.pad(U_, ((0, H - hh), (0, W - ww)), mode="edge")
                Gu = cv2.resize(G, (w * s, h * s), interpolation=cv2.INTER_LINEAR)[:H, :W]
                Gu = np.clip(Gu + .5, 0, 255).astype(np.uint8)
                if Gu.shape[0] < H:
                    Gu = np.vstack([Gu, T[Gu.shape[0]:]])
                O = np.where((U_ & M)[..., None], Gu, O)
                o_ = cv2.cvtColor(O.astype(np.float32) / 255, cv2.COLOR_BGR2YCrCb)
                near = b_((cv2.distanceTransform(1 - sk, cv2.DIST_L2, 5) < 130).astype(np.float32), 12) * np.where(sk > 0, np.clip((.7 - o_[..., 0] / s_[0]) / .15, 0, 1), 1)      # (and what is dark between a thumb and its hand)
                o_[..., 1] = o_[..., 1] * (1 - near) + np.minimum(o_[..., 1], .5 + ex * np.clip(o_[..., 0] / s_[0], .2, 1.0)) * near      # beside the hands: what is dark isn't red
                P_ = np.clip(cv2.cvtColor(o_, cv2.COLOR_YCrCb2BGR) * 255 + .5, 0, 255).astype(np.uint8)
                O = np.where((M & (near > .01))[..., None], P_, O)
        share.append(M.mean())
        cv2.imwrite(str(out / f"{f:04d}.png"), O, [cv2.IMWRITE_PNG_COMPRESSION, 1])
    print("PDROP wrong blocks, share of the picture: mean", round(float(np.mean(share)), 2), "most", round(float(np.max(share)), 2))


if __name__ == "__main__":
    main()
