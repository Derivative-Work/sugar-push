# Lead agent's review of the dance rig's round 40 (production log 111): do the joined hands touch? At every frame the hands are
# joined (palms within 14 cm), the gap between the surfaces of her fingers and his hand: the least distance between a segment of
# her fingers and one of his, less 1.7 cm (two finger radii). Negative: pressed in. Per span, and for the main couple's hands in
# each of the planned shots that are close on hands: the share of joined frames over 5 mm and over 10 mm apart.
# Usage: .venv/bin/python -I scripts/m5/grip_gap.py [root ...]
import sys, json, numpy as np
ROOTS = sys.argv[1:] or ['renders/m3/dance', 'scratch/m3_dance/r39/class_final', 'scratch/m3_dance/r40/class_final']
SP = ['verse1', 'rotation1', 'chorus1', 'chorus1_tail', 'verse2', 'rotation2', 'chorus2', 'verse3']
plan = json.load(open('config/m5_cameras.json'))['shots']
items = list(plan.items()) if isinstance(plan, dict) else [(s['id'], s) for s in plan]
SEG = [(b + k, b + k + 1) for b in (1, 5, 9, 13, 17) for k in range(3)] + [(0, 5), (0, 17), (5, 9), (9, 13), (13, 17)]


def segd(A0, A1, B0, B1):
    d1, d2, r = A1 - A0, B1 - B0, A0 - B0
    a, e, f, c, b = (d1 * d1).sum(-1), (d2 * d2).sum(-1), (d2 * r).sum(-1), (d1 * r).sum(-1), (d1 * d2).sum(-1)
    den = a * e - b * b
    s = np.where(den > 1e-12, np.clip((b * f - c * e) / np.where(den > 1e-12, den, 1), 0, 1), 0)
    t = np.clip((b * s + f) / np.maximum(e, 1e-12), 0, 1)
    s = np.clip((b * t - c) / np.maximum(a, 1e-12), 0, 1)
    return np.linalg.norm(A0 + d1 * s[..., None] - B0 - d2 * t[..., None], axis=-1)


def gaps(L, F, hl, hf):
    h, f = L[:, hl:hl + 21], F[:, hf:hf + 21]
    pc = lambda H: H[:, [0, 5, 9, 13, 17]].mean(1)
    held = np.linalg.norm(pc(h) - pc(f), axis=1) < 0.14
    g = np.full(len(h), np.nan)
    P = np.stack([h[:, a] for a, b in SEG], 1); Q = np.stack([h[:, b] for a, b in SEG], 1)
    U = np.stack([f[:, a] for a, b in SEG[:15]], 1); V = np.stack([f[:, b] for a, b in SEG[:15]], 1)
    i = np.where(held)[0]
    if len(i):
        d = segd(U[i][:, :, None], V[i][:, :, None], P[i][:, None], Q[i][:, None])
        g[i] = d.min(axis=(1, 2)) - 0.017
    return g


for root in ROOTS:
    print(root)
    allg = []
    for s in SP:
        z = np.load(f'{root}/{s}/joints.npz'); fr = z['frames']
        gs = []
        for lk in [k for k in z.files if k.startswith('kp_lead')]:
            for fk in [k for k in z.files if k.startswith('kp_follow')]:
                for hl, hf in ((24, 45), (45, 24)):
                    g = gaps(z[lk].astype(float), z[fk].astype(float), hl, hf)
                    ok = ~np.isnan(g)
                    if ok.any():
                        gs.append(g[ok])
        G = np.concatenate(gs); allg.append(G)
        print(f'  {s:13s} joined {len(G):5d}  median {1000 * np.median(G):5.1f} mm  over 5 mm {100 * (G > .005).mean():4.1f}%  over 10 mm {100 * (G > .01).mean():4.1f}%')
    G = np.concatenate(allg)
    print(f'  ALL           joined {len(G):5d}  median {1000 * np.median(G):5.1f} mm  over 5 mm {100 * (G > .005).mean():4.1f}%  over 10 mm {100 * (G > .01).mean():4.1f}%')
    for k, v in items:
        if v.get('framing') not in ('insert', 'close', 'medium') or not v.get('frames') or not v.get('main_couple'):
            continue
        a0, a1 = v['frames']
        for s in SP:
            z = np.load(f'{root}/{s}/joints.npz'); fr = z['frames']
            m = (fr >= a0) & (fr <= a1)
            if m.sum() < 5 or a0 < fr[0] - 5 or a1 > fr[-1] + 5:
                continue
            fo, le = v['main_couple']
            if f'kp_{fo}' not in z.files or f'kp_{le}' not in z.files:
                continue
            g = np.concatenate([gaps(z[f'kp_{le}'][m].astype(float), z[f'kp_{fo}'][m].astype(float), a, b) for a, b in ((24, 45), (45, 24))])
            g = g[~np.isnan(g)]
            if len(g):
                print(f'    {k:6s} {v.get("framing"):7s} joined {len(g):4d}  median {1000 * np.median(g):5.1f}  p95 {1000 * np.percentile(g, 95):5.1f} mm  over 5 mm {100 * (g > .005).mean():4.1f}%')
            break
