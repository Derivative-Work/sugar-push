# Lead agent's review of the dance rig's round 27 (production log 74): beats 16-167 against round 26's joints, the held
# sugar push at 168 (pelvis to pelvis by count, her landings, the hold's stillness, her hips), the whispers' closed holds at
# 195 and 203, Partner 4's exit (lane 0) and every hand's speed in the new spans, measured from joints.npz on its own.
# Usage: .venv/bin/python -I scripts/m5/rig_review_r27.py (from the repo root)
import sys, json, numpy as np
sys.path.insert(0, 'blender')
import dance_steps as DS
cfg = json.load(open('config/dance.json'))
g = DS.Grid(swing=cfg['swing'])
R26, R27 = 'renders/m3/dance_round26', 'renders/m3/dance'
NOSE, NECK, RW, LW, RH, LH, RA, LA = 0, 1, 4, 7, 8, 11, 10, 13
print('== 1. beats 16-167 against round 26')
for s in ['verse1', 'rotation1', 'chorus1', 'chorus1_tail', 'verse2', 'rotation2']:
    a, b = np.load(f'{R26}/{s}/joints.npz'), np.load(f'{R27}/{s}/joints.npz')
    assert (a['frames'] == b['frames']).all()
    worst, first, who = 0, None, ''
    movers = []
    for k in [k for k in a.files if k.startswith('kp_')]:
        d = np.linalg.norm(a[k] - b[k], axis=-1).max(-1)
        if d.max() > worst:
            worst, who = d.max(), k[3:]
        idx = np.nonzero(d > 1e-7)[0]
        if len(idx):
            f = a['frames'][idx[0]]; first = f if first is None else min(first, f)
            movers.append(f'{k[3:]} {d.max() * 1000:.2f} mm from {g.beat_at(idx[0] / 30 + a["frames"][0] / 30):.1f}'
                          if False else f'{k[3:]} {d.max() * 1000:.2f} mm from beat {g.beat_at(f / 30):.2f}')
    msg = f'first moved beat {g.beat_at(first / 30):.2f}' if first is not None else 'identical to the bit'
    print(f'  {s:12s} max {worst * 1000:.3f} mm ({who}); {msg}')
    for m in movers:
        print(f'      {m}')
z = {s: np.load(f'{R27}/{s}/joints.npz') for s in ['rotation2', 'chorus2', 'verse3']}
fr = np.concatenate([z[s]['frames'] for s in z])
cat = lambda key: np.concatenate([z[s][key] for s in z])
beat = np.array([g.beat_at(f / 30) for f in fr])
pel = lambda K: (K[:, RH] + K[:, LH]) / 2
at = lambda b0: int(np.argmin(np.abs(beat - b0)))
F, P3 = cat('kp_follow3'), cat('kp_lead1')
print('== 2. the held sugar push at 168 (the Follow and Partner 3): pelvis to pelvis, her pelvis height, by pattern count')
ph0 = np.median(pel(F)[(beat >= 160) & (beat < 167), 2])
for c in [1, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6, 6.5, 7, 8, 9, 10, 10.9]:
    i = at(168 + c - 1)
    print(f'  count {c:4}: beat {beat[i]:6.2f}  apart {np.linalg.norm(pel(F)[i, :2] - pel(P3)[i, :2]):.2f} m, '
          f'her pelvis {100 * (pel(F)[i, 2] - ph0):+.1f} cm')
m = (beat >= 167.5) & (beat <= 178)
print(f'  her pelvis lowest {100 * (pel(F)[m, 2].min() - ph0):+.1f} cm at beat {beat[m][np.argmin(pel(F)[m, 2])]:.2f}')
v = np.r_[np.linalg.norm(np.diff(pel(F)[:, :2], axis=0), axis=1) * 30, 0]
for b0, b1 in [(168, 172), (172, 173), (172.25, 173), (173, 174), (174, 176)]:
    mm = (beat >= b0) & (beat < b1)
    d = np.linalg.norm(pel(F)[mm][-1, :2] - pel(F)[mm][0, :2]); dl = np.linalg.norm(pel(P3)[mm][-1, :2] - pel(P3)[mm][0, :2])
    print(f'  {b0}-{b1}: her pelvis travels {100 * d:.1f} cm (speed max {v[mm].max():.2f} m/s), his {100 * dl:.1f} cm')
# her landings: an ankle's height minimum, and still (foot down) after; report the moments each ankle comes to rest
def landings(K, j, b0, b1):
    h = K[:, j, 2]; sp = np.r_[np.linalg.norm(np.diff(K[:, j], axis=0), axis=1) * 30, 0]
    out = []
    for i in range(1, len(beat) - 1):
        if b0 <= beat[i] <= b1 and sp[i - 1] > 0.25 and sp[i] <= 0.25:
            out.append(round(float(beat[i]), 2))
    return out
print(f'  her right ankle comes to rest at {landings(F, RA, 167.5, 177.5)}')
print(f'  her left ankle comes to rest at  {landings(F, LA, 167.5, 177.5)}')
print('== 3. the whispers (Partner 3 and the Follow): his nose to her nose and her neck, in the closed holds')
for w0, w1, words in [(196.65, 199.16, 'Cancel anytime 196.99-198.89'), (204.65, 207.16, 'one listening in 204.78-206.96')]:
    mm = (beat >= w0) & (beat <= w1)
    nn = np.linalg.norm(F[mm, NOSE] - P3[mm, NOSE], axis=1); nk = np.linalg.norm(P3[mm, NOSE] - F[mm, NECK], axis=1)
    pp = np.linalg.norm(pel(F)[mm, :2] - pel(P3)[mm, :2], axis=1)
    print(f'  {w0}-{w1} ({words}): noses {nn.min():.2f}-{nn.max():.2f} m, his nose to her neck {nk.min():.2f}-{nk.max():.2f} m, '
          f'pelvises {pp.min():.2f}-{pp.max():.2f} m')
for b0 in [202.5, 203, 203.5, 204, 204.5]:
    i = at(b0); print(f'  whip 203, beat {b0}: her pelvis {100 * (pel(F)[i, 2] - ph0):+.1f} cm')
print('== 4. Partner 4 (lead0) leaves; his follow (follow0)')
L0, F0 = cat('kp_lead0'), cat('kp_follow0')
v0 = np.r_[np.linalg.norm(np.diff(pel(L0)[:, :2], axis=0), axis=1) * 30, 0]
for b0, b1 in [(199, 200), (200, 205), (205, 207), (207, 215), (215, 222.5)]:
    mm = (beat >= b0) & (beat < b1)
    print(f'  {b0}-{b1}: his speed median {np.median(v0[mm]):.2f}, max {v0[mm].max():.2f} m/s; at {b1}: ({pel(L0)[mm][-1, 0]:.2f}, {pel(L0)[mm][-1, 1]:.2f})')
others = [k for k in z['chorus2'].files if k.startswith('kp_') and k not in ('kp_lead0', 'kp_follow0')]
mm = (beat >= 199) & (beat <= 222.5)
near = min((np.linalg.norm(pel(cat(k))[mm, :2] - pel(L0)[mm, :2], axis=1).min(), k[3:]) for k in others)
print(f'  nearest other dancer to him while he leaves: {near[0]:.2f} m ({near[1]})')
# her facing: the normal to her shoulders against the line to him
sh = F0[:, 2, :2] - F0[:, 5, :2]  # RShoulder - LShoulder
fwd = np.stack([-sh[:, 1], sh[:, 0]], 1); fwd /= np.linalg.norm(fwd, axis=1, keepdims=True)
to = pel(L0)[:, :2] - pel(F0)[:, :2]; to /= np.linalg.norm(to, axis=1, keepdims=True)
ang = np.degrees(np.arccos(np.clip(np.abs((fwd * to).sum(1)), -1, 1)))
for b0 in [200, 203, 206, 210, 214, 218, 222]:
    print(f'  beat {b0}: her shoulders square to him within {ang[at(b0)]:.0f} deg, he is {np.linalg.norm(pel(L0)[at(b0), :2] - pel(F0)[at(b0), :2]):.1f} m away')
print('== 5. hands in the new spans (168-222): fastest wrist per dancer (m/s), over 1.3 flagged')
mm = beat >= 168
for k in [k for k in z['chorus2'].files if k.startswith('kp_')]:
    K = cat(k); s = [np.linalg.norm(np.diff(K[:, j], axis=0), axis=1) * 30 for j in (RW, LW)]
    sp = np.maximum(s[0], s[1])[mm[1:]]; bb = beat[1:][mm[1:]]
    flag = ' <-- over 1.3' if sp.max() > 1.3 else ''
    print(f'  {k[3:]:11s} {sp.max():.2f} at beat {bb[np.argmax(sp)]:.2f}{flag}')
