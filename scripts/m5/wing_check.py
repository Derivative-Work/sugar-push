# Lead agent's review of the dance rig's round 41 part B (production log 115): the held arm's shape, per person, side and frame.
# A "wing": the elbow at or above 2 cm under its own shoulder while the wrist is not raised (under 12 cm above the shoulder);
# and the elbow folded to an included angle under 25 degrees (a real arm stops near 30 to 40). Counted on joined hands only
# (palms within 14 cm of a partner's palm), old root against new.
# Usage: .venv/bin/python -I scripts/m5/wing_check.py <old joints.npz> <new joints.npz> [...pairs]   (from the repo root)
import sys, numpy as np
def arms(z, k):
    K = z[k]; out = {}
    for s, (sh, el, wr, h) in {'R': (2, 3, 4, 45), 'L': (5, 6, 7, 24)}.items():
        S, E, W = K[:, sh], K[:, el], K[:, wr]
        u = S - E; w = W - E
        ang = np.degrees(np.arccos(np.clip((u * w).sum(-1) / np.maximum(np.linalg.norm(u, axis=-1) * np.linalg.norm(w, axis=-1), 1e-9), -1, 1)))
        lat = K[:, 2] - K[:, 5]; lat[:, 2] = 0; lat /= np.maximum(np.linalg.norm(lat, axis=1, keepdims=True), 1e-9)
        up = np.array([0, 0, 1.0]); fwd = np.cross(up, lat); fwd *= np.where(((K[:, 0] - K[:, 1]) * fwd).sum(-1) < 0, -1, 1)[:, None]
        d = E - S
        out[s] = dict(eup=d[:, 2], wup=(W - S)[:, 2], ang=ang, back=-(d * fwd).sum(-1), palm=K[:, [h, h + 5, h + 9, h + 13, h + 17]].mean(1))
    return out
def held(A, others):
    return np.any([np.linalg.norm(A['palm'] - p, axis=-1) < 0.14 for p in others], axis=0) if others else np.zeros(len(A['palm']), bool)
def run(path):
    z = np.load(path); ks = [k for k in z.files if k.startswith('kp_')]
    ar = {k: arms(z, k) for k in ks}; rows = []
    lead = lambda k: 'lead' in k
    for k in ks:
        ot = [ar[q][s]['palm'] for q in ks if lead(q) != lead(k) for s in 'LR']
        for s in 'LR':
            a = ar[k][s]; h = held(a, ot)
            wing = h & (a['eup'] > -0.02) & (a['wup'] < 0.12)
            fold = h & (a['ang'] < 25)
            rows.append((k[3:], s, int(h.sum()), wing, fold, a))
    return z['frames'], rows
if __name__ == '__main__':
    P = sys.argv[1:]
    for o, n in zip(P[::2], P[1::2]):
        tag = '/'.join(n.split('/')[-3:-1]); r = {}
        for lab, p in (('old', o), ('new', n)):
            fr, rows = run(p)
            W = sum(int(x[3].sum()) for x in rows); F = sum(int(x[4].sum()) for x in rows); H = sum(x[2] for x in rows)
            ev = []
            for name, s, _, wing, fold, a in rows:
                w = wing | fold
                if w.any():
                    i = np.where(wing)[0] if wing.any() else np.where(fold)[0]
                    ev.append((int(wing.sum()), int(fold.sum()), f'{name}:{s} {fr[i[0]]}-{fr[i[-1]]} elbow up to {100 * a["eup"][wing].max() if wing.any() else 0:.0f} cm, {100 * a["back"][wing].max() if wing.any() else 0:.0f} behind, angle {a["ang"][w].min():.0f}'))
            ev.sort(reverse=True)
            print(f'{tag:22s} {lab}: joined arm-frames {H:7d}  wings {W:6d}  folded<25 {F:6d}   ' + '; '.join(e[2] for e in ev[:4]))
