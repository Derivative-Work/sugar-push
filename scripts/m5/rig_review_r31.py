# Lead agent's review of the dance rig's round 31, solve D (production log 82): the spans before 288 against the archives;
# the reel to her ear in SPH 348 (his nose to her right and left ears, nose to nose, his head's speed, her head's turn
# against her shoulders); the final freeze; the clones' unison in D; the Follow's jumps at the montage cuts (her pelvis and
# her worst body joint, in her lane's frame), from the joints on their own.
# Usage: .venv/bin/python -I scripts/m5/rig_review_r31.py (from the repo root)
import sys, json, numpy as np
sys.path.insert(0, 'blender')
import dance_steps as DS
g = DS.Grid(swing=json.load(open('config/dance.json'))['swing'])
print('== 1. before 288 against the archives')
for s, root in [(s, 'renders/m3/dance_round28') for s in ['verse1', 'rotation1', 'chorus1', 'chorus1_tail', 'verse2', 'rotation2', 'chorus2', 'verse3']] + [('clones', 'renders/m3/dance_round30'), ('freeze', 'renders/m3/dance_round30')]:
    a, b = np.load(f'{root}/{s}/joints.npz'), np.load(f'renders/m3/dance/{s}/joints.npz')
    print(f'  {s:12s} max {max(np.abs(a[k] - b[k]).max() for k in a.files if k.startswith("kp_")) * 1000:.6f} mm')
D = np.load('renders/m3/dance/final/joints.npz'); fr = D['frames']; beat = np.array([g.beat_at(f / 30) for f in fr])
F = D['kp_follow3']
pel = lambda X: (X[:, 8] + X[:, 11]) / 2
lead = min((np.linalg.norm(pel(D[k])[:, :2] - pel(F)[:, :2], axis=1).mean(), k) for k in D.files if k.startswith('kp_lead'))[1]
L = D[lead]
print(f'== 2. the reel to her ear (her partner: {lead[3:]})')
for b0 in [348, 349, 349.8, 350.5, 351, 352, 352.5, 353, 353.1, 353.5, 354, 355]:
    i = int(np.argmin(np.abs(beat - b0)))
    r, l = np.linalg.norm(L[i, 0] - F[i, 16]), np.linalg.norm(L[i, 0] - F[i, 17])
    nn = np.linalg.norm(L[i, 0] - F[i, 0])
    print(f'  {beat[i]:7.2f}: his nose to her right ear {100 * r:5.1f} cm, left {100 * l:5.1f}; noses {100 * nn:5.1f} cm; pelvises {np.linalg.norm(pel(L)[i, :2] - pel(F)[i, :2]):.2f} m')
m = (beat >= 348) & (beat <= 358)
nn = np.linalg.norm(L[:, 0] - F[:, 0], axis=1)[m]; print(f'  noses closest over 348-358: {100 * nn.min():.1f} cm')
hv = np.linalg.norm(np.diff(L[:, 0], axis=0), axis=1) * 30; print(f'  his head fastest over 348-358: {hv[m[1:]].max():.2f} m/s')
def unit(v): return v / np.linalg.norm(v, axis=1, keepdims=True)
hd = unit(F[:, 0, :2] - (F[:, 16, :2] + F[:, 17, :2]) / 2)
sh = F[:, 2, :2] - F[:, 5, :2]; sf = unit(np.stack([-sh[:, 1], sh[:, 0]], 1)); sf *= np.sign((sf * hd).sum(1))[:, None]
tw = np.degrees(np.arccos(np.clip((hd * sf).sum(1), -1, 1)))
print(f'  her head on her shoulders over 350-354: max {tw[(beat >= 350) & (beat <= 354)].max():.0f} deg')
print('== 3. the final freeze')
Z = np.load('renders/m3/dance/final_freeze/joints.npz'); ZC = np.load('renders/m5/crowd_solved/final_freeze/joints.npz')
print(f'  class held {max(np.abs(Z[k] - Z[k][:1]).max() for k in Z.files if k.startswith("kp_")) * 1000:.3f} mm, crowd {max(np.nanmax(np.abs(ZC[k] - ZC[k][:1])) for k in ZC.files if k.startswith("kp_")) * 1000:.3f} mm, beats {g.beat_at(Z["frames"][0] / 30):.2f}-{g.beat_at(Z["frames"][-1] / 30):.2f}')
f0 = Z['kp_follow3'][0]; print(f'  the Follow: ankles R {f0[10, 2]:.3f} L {f0[13, 2]:.3f} m')
print('== 4. unison in D: the clone couples in their own frames against the first')
C = np.load('renders/m5/crowd_solved/final/joints.npz')
leads = sorted(k for k in C.files if k.startswith('kp_clone_lead_'))
def local(Lx, Fx):
    o = (Lx[0, 8] + Lx[0, 11]) / 2; v = ((Fx[0, 8] + Fx[0, 11]) / 2 - o)[:2]; v /= np.linalg.norm(v)
    R = np.array([[v[0], v[1], 0], [-v[1], v[0], 0], [0, 0, 1]]); return (Lx - o) @ R.T, (Fx - o) @ R.T
ref = local(C[leads[0]][:, :18], C[leads[0].replace('lead', 'follow')][:, :18]); worst = 0
for lk in leads[1:]:
    a, b = local(C[lk][:, :18], C[lk.replace('lead', 'follow')][:, :18]); worst = max(worst, np.nanmax(np.abs(a - ref[0])), np.nanmax(np.abs(b - ref[1])))
print(f'  {len(leads)} clone couples, largest difference {worst * 1000:.3f} mm')
print('== 5. the Follow at the montage cuts (her lane frame: x, z as is; y less her pelvis y at D)')
M = json.load(open('renders/m3/dance/montage.json'))
cuts = M['cuts']
for c in cuts[:12]:
    b0 = c.get('beat', c.get('b')) if isinstance(c, dict) else c
    a_src = c.get('from', 'D') if isinstance(c, dict) else None; b_src = c.get('to') if isinstance(c, dict) else None
    print('  cut', json.dumps(c)[:160])
