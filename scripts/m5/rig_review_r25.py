# Lead agent's review of the dance rig's round 25 (production log 67): the accepted spans' joints against round 24's,
# the walk off, the whispers' closed holds, rotation 2 and the tuck turn at 156, measured from joints.npz on its own.
# Usage: .venv/bin/python -I scripts/m5/rig_review_r25.py (from the repo root)
import sys, json, numpy as np
sys.path.insert(0, 'blender')
import dance_steps as DS
cfg = json.load(open('config/dance.json'))
g = DS.Grid(swing=cfg['swing'])
R24, R25 = 'renders/m3/dance_round24', 'renders/m3/dance'
NECK, RH, LH, RW, LW = 1, 8, 11, 4, 7
print('== 1. accepted spans vs round 24')
for s in ['verse1', 'rotation1', 'chorus1']:
    a, b = np.load(f'{R24}/{s}/joints.npz'), np.load(f'{R25}/{s}/joints.npz')
    assert (a['frames'] == b['frames']).all()
    worst, first = 0, None
    for k in [k for k in a.files if k.startswith('kp_')]:
        d = np.linalg.norm(a[k] - b[k], axis=-1).max(-1)
        worst = max(worst, d.max())
        idx = np.nonzero(d > 1e-6)[0]
        if len(idx):
            f = a['frames'][idx[0]]; first = f if first is None else min(first, f)
    msg = f'first moved frame {first} = beat {g.beat_at(first / 30):.2f}' if first is not None else 'identical'
    print(f'  {s:10s} max diff {worst * 100:.2f} cm; {msg}')
z = {s: np.load(f'{R25}/{s}/joints.npz') for s in ['chorus1_tail', 'verse2', 'rotation2']}
def cat(key):
    fr = np.concatenate([z[s]['frames'] for s in z]); kp = np.concatenate([z[s][key] for s in z])
    return fr, kp
fr, F = cat('kp_follow3'); _, L2 = cat('kp_lead2'); _, L1 = cat('kp_lead1')
beat = np.array([g.beat_at(f / 30) for f in fr])
pel = lambda K: (K[:, RH] + K[:, LH]) / 2
print('== 2. walk off and back (Follow vs Lead 2), beats 124-146')
m = (beat >= 124) & (beat <= 146)
dist = np.linalg.norm(pel(F)[m, :2] - pel(L2)[m, :2], axis=1)
v = np.linalg.norm(np.diff(pel(F)[:, :2], axis=0), axis=1) * 30
for b0 in [124, 126, 126.5, 127, 130, 134, 135, 138, 142, 143, 146]:
    i = np.argmin(np.abs(beat - b0)); print(f'  beat {b0:6.1f}: Follow-Lead2 pelvis {np.linalg.norm(pel(F)[i, :2] - pel(L2)[i, :2]):.2f} m, her speed {v[min(i, len(v) - 1)]:.2f} m/s')
i = np.argmax(np.where(m, np.linalg.norm(pel(F)[:, :2] - pel(L2)[:, :2], axis=1), 0)); print(f'  farthest {dist.max():.2f} m at beat {beat[i]:.2f}')
mv = m[:-1] & (v > 0.3); print(f'  her walking speed median {np.median(v[mv]):.2f} m/s, max {v[mv].max():.2f}')
# her hands vs his while she is away
hd = np.minimum(np.linalg.norm(F[:, RW] - L2[:, LW], axis=1), np.linalg.norm(F[:, LW] - L2[:, RW], axis=1))
print('== 3. whispers in closed hold (Follow vs Lead 2): neck-to-neck distance and nose-to-nose')
for w0, w1 in [(100.65, 103.16), (108.66, 111.17)]:
    mm = (beat >= w0) & (beat <= w1)
    nn = np.linalg.norm(F[mm, 0] - L2[mm, 0], axis=1); nk = np.linalg.norm(F[mm, NECK] - L2[mm, NECK], axis=1)
    print(f'  {w0}-{w1}: nose-nose {nn.min():.2f}-{nn.max():.2f} m, neck-neck {nk.min():.2f}-{nk.max():.2f} m')
print('== 4. rotation 2: Follow partner distance at 149-157')
for b0 in [149, 150, 151, 152, 153, 154, 155, 156]:
    i = np.argmin(np.abs(beat - b0))
    print(f'  beat {b0}: to Lead 2 {np.linalg.norm(pel(F)[i, :2] - pel(L2)[i, :2]):.2f} m, to lead1 (Partner 3) {np.linalg.norm(pel(F)[i, :2] - pel(L1)[i, :2]):.2f} m')
print('== 5. tuck turn at 156 (Follow): half round / done / max rot (count within pattern)')
y = np.degrees(np.unwrap(np.arctan2(*(F[:, RH, :2] - F[:, LH, :2])[:, ::-1].T)))
cnt = beat - 156 + 1
mm = (cnt >= 2.5) & (cnt <= 7.5); yy = y[mm]; c = cnt[mm]
pre = (c >= 3.0) & (c <= 3.9)
y0 = yy[pre].min() if (yy[-1] - yy[0]) > 0 else yy[pre].max()
rot = np.abs(yy - y0)
print(f'  half {c[np.argmax(rot >= 180)]:.2f}, done {c[np.argmax(rot >= 0.98 * 360)]:.2f}, max {rot.max():.0f} deg')
w = (cnt >= 4) & (cnt <= 6.25)
print(f'  ankles closest {np.linalg.norm(F[w, 10, :2] - F[w, 13, :2], axis=1).min() * 100:.1f} cm')
