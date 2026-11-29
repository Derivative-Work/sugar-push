# Lead agent's review of the dance rig's round 28 (production log 77): beats 16-167 against round 27's joints, round 28's
# changes in 168-222 against round 27 (who moved, from when), Partner 4's follow (follow2) at his exit (her head on her
# shoulders, her shoulders and face to him), the tuck turns' closest noses, follow0's pelvis at the side pass at 217, and
# follow0's raised hand at 191 (in the world and against her pelvis). Measured from joints.npz on its own.
# Usage: .venv/bin/python -I scripts/m5/rig_review_r28.py (from the repo root)
import sys, json, numpy as np
sys.path.insert(0, 'blender')
import dance_steps as DS
cfg = json.load(open('config/dance.json'))
g = DS.Grid(swing=cfg['swing'])
R27, R28 = 'renders/m3/dance_round27', 'renders/m3/dance'
print('== 1. beats 16-167 against round 27')
for s in ['verse1', 'rotation1', 'chorus1', 'chorus1_tail', 'verse2', 'rotation2']:
    a, b = np.load(f'{R27}/{s}/joints.npz'), np.load(f'{R28}/{s}/joints.npz')
    worst = max(np.abs(a[k] - b[k]).max() for k in a.files if k.startswith('kp_'))
    print(f'  {s:12s} max {worst * 1000:.6f} mm')
print('== 2. 168-222: who moved against round 27, and from when')
for s in ['chorus2', 'verse3']:
    a, b = np.load(f'{R27}/{s}/joints.npz'), np.load(f'{R28}/{s}/joints.npz')
    for k in [k for k in a.files if k.startswith('kp_')]:
        d = np.linalg.norm(a[k] - b[k], axis=-1).max(-1)
        idx = np.nonzero(d > 1e-4)[0]
        if len(idx):
            print(f'  {s:8s} {k[3:]:10s} max {d.max() * 100:5.1f} cm, from beat {g.beat_at(a["frames"][idx[0]] / 30):.2f}')
def load(root):
    z = {s: np.load(f'{root}/{s}/joints.npz') for s in ['chorus2', 'verse3']}
    fr = np.concatenate([z[s]['frames'] for s in z])
    return np.array([g.beat_at(f / 30) for f in fr]), (lambda k: np.concatenate([z[s][k] for s in z])), list(z['chorus2'].files)
pel = lambda K: (K[:, 8] + K[:, 11]) / 2
ang = lambda u, v: np.degrees(np.arccos(np.clip((u * v).sum(1), -1, 1)))
def unit(v): return v / np.linalg.norm(v, axis=1, keepdims=True)
print('== 3. follow2 at Partner 4 (lead0) leaving: head on shoulders, shoulders to him, face to him (deg)')
for root, tag in [(R27, 'r27'), (R28, 'r28')]:
    beat, cat, _ = load(root)
    F, L = cat('kp_follow2'), cat('kp_lead0')
    hd = unit(F[:, 0, :2] - (F[:, 16, :2] + F[:, 17, :2]) / 2)
    sh = F[:, 2, :2] - F[:, 5, :2]; sf = unit(np.stack([-sh[:, 1], sh[:, 0]], 1)); sf *= np.sign((sf * hd).sum(1))[:, None]
    to = unit(L[:, 0, :2] - F[:, 0, :2])
    m = (beat >= 200) & (beat <= 222)
    hs, st, ht = ang(hd, sf)[m], ang(sf, to)[m], ang(hd, to)[m]
    yaw = np.degrees(np.unwrap(np.arctan2(sf[:, 1], sf[:, 0])))
    rate = np.abs(np.diff(yaw)) * 30
    print(f'  {tag}: head on shoulders max {hs.max():.0f} median {np.median(hs):.0f}; shoulders off him {st.min():.0f}-{st.max():.0f}; '
          f'face off him max {ht.max():.0f}; shoulder turn fastest {rate[m[1:]].max():.0f} deg/s; pelvis travel {100 * np.linalg.norm(pel(F)[m][-1, :2] - pel(F)[m][0, :2]):.0f} cm')
print('== 4. tuck turns 168-222: closest noses per couple (m), round 27 -> 28')
plan = open(f'{R28}/chorus2/plan.txt').read() if False else None
for root, tag in [(R27, 'r27'), (R28, 'r28')]:
    beat, cat, files = load(root)
    leads = [k for k in files if k.startswith('kp_lead')]; fols = [k for k in files if k.startswith('kp_follow')]
    best = []
    for fk in fols:
        F = cat(fk)
        for lk in leads:
            Lk = cat(lk)
            pp = np.linalg.norm(pel(F)[:, :2] - pel(Lk)[:, :2], axis=1)
            if np.median(pp) > 1.6: continue
            nn = np.linalg.norm(F[:, 0] - Lk[:, 0], axis=1)
            i = int(np.argmin(nn)); best.append((float(nn[i]), fk[3:], lk[3:], float(beat[i])))
    best.sort()
    print(f'  {tag}: ' + '; '.join(f'{n:.3f} {f}/{l}@{b:.1f}' for n, f, l, b in best[:6]))
print('== 5. follow0: pelvis at the side pass at 217 (cm against her median 214-216), raised hand at 191')
for root, tag in [(R27, 'r27'), (R28, 'r28')]:
    beat, cat, _ = load(root)
    F = cat('kp_follow0'); z0 = np.median(pel(F)[(beat >= 214) & (beat < 216), 2])
    m = (beat >= 216) & (beat <= 223)
    wr = np.linalg.norm(np.diff(F[:, 4], axis=0), axis=1) * 30; wl = np.linalg.norm(np.diff(F[:, 7], axis=0), axis=1) * 30
    mm = (beat[1:] >= 190) & (beat[1:] <= 193)
    rel = np.linalg.norm(np.diff(F[:, 4] - pel(F), axis=0), axis=1) * 30
    print(f'  {tag}: lowest {100 * (pel(F)[m, 2].min() - z0):+.1f} cm at {beat[m][np.argmin(pel(F)[m, 2])]:.2f}; '
          f'191: right wrist world max {wr[mm].max():.2f} m/s, against pelvis {rel[mm].max():.2f}')
