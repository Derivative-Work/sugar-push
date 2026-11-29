# Lead agent's review of the dance rig's round 32 (production log 87): the class's spans against the archives (verse 3's
# changes by dancer and beat); the crowd's span files against HEAD's manifest; the third dancer (kp_stranger) against the
# Follow and Lead 2 over 120-124; the door scene (the stranger's nose to her ear and noses at S5.6's lean, hand speeds
# against her pelvis, the nearest body points between them); Partner 4's palms against the box. From the joints alone.
# Usage: .venv/bin/python -I scripts/m5/rig_review_r32.py (from the repo root)
import sys, json, hashlib, subprocess, numpy as np
sys.path.insert(0, 'blender')
import dance_steps as DS
g = DS.Grid(swing=json.load(open('config/dance.json'))['swing'])
pel = lambda X: (X[:, 8] + X[:, 11]) / 2
print('== 1. the class against the archives')
arch = {s: 'renders/m3/dance_round28' for s in ['verse1', 'rotation1', 'chorus1', 'chorus1_tail', 'verse2', 'rotation2', 'chorus2', 'verse3']}
arch.update({s: 'renders/m3/dance_round30' for s in ['clones', 'freeze']})
arch.update({s: 'renders/m3/dance_round31' for s in ['bridge', 'final', 'final_freeze']})
for s, root in arch.items():
    a, b = np.load(f'{root}/{s}/joints.npz'), np.load(f'renders/m3/dance/{s}/joints.npz')
    moved = []
    for k in [k for k in a.files if k.startswith('kp_')]:
        d = np.linalg.norm(a[k] - b[k], axis=-1).max(-1); i = np.nonzero(d > 1e-7)[0]
        if len(i): moved.append(f'{k[3:]} {100 * d.max():.1f} cm from {g.beat_at(a["frames"][i[0]] / 30):.1f}')
    print(f'  {s:12s} ' + ('identical' if not moved else '; '.join(moved)))
print('== 2. the crowd against HEAD manifest hashes')
man = {l.split('  ', 1)[1]: l.split('  ', 1)[0] for l in subprocess.run(['git', 'show', 'HEAD:MANIFEST.sha256'], capture_output=True, text=True).stdout.split('\n') if '  ' in l}
for s in ['verse1', 'rotation1', 'chorus1', 'chorus1_tail', 'verse2', 'rotation2', 'chorus2', 'clones', 'freeze', 'bridge', 'final', 'final_freeze']:
    p = f'renders/m5/crowd_solved/{s}/joints.npz'
    print(f'  {s:12s} {"same" if hashlib.sha256(open(p, "rb").read()).hexdigest() == man.get(p) else "CHANGED"}')
V = np.load('renders/m5/crowd_solved/verse2/joints.npz'); K = np.load('renders/m3/dance/verse2/joints.npz')
print('  verse2 crowd keys added:', sorted(set(V.files) - set(np.load('renders/m3/dance_round28/verse2/joints.npz').files) - set(K.files))[:5])
print('== 3. the third dancer over 120-124')
fr = V['frames']; beat = np.array([g.beat_at(f / 30) for f in fr]); m = (beat >= 120) & (beat <= 124) & ~np.isnan(V['kp_stranger'][:, 8, 0])
T, F, L2 = V['kp_stranger'][m, :18], K['kp_follow3'][m, :18], K['kp_lead2'][m, :18]
dd = lambda A, B: np.linalg.norm(A[:, :, None] - B[:, None], axis=-1).min()
print(f'  frames {m.sum()}; nearest body points to the Follow {100 * dd(T, F):.1f} cm, to Lead 2 {100 * dd(T, L2):.1f} cm')
print(f'  her right arm (2,3,4) to him {100 * dd(F[:, [2, 3, 4]], T):.1f} cm; Lead 2 left arm (5,6,7) to him {100 * dd(L2[:, [5, 6, 7]], T):.1f} cm')
off = pel(T)[:, :2] - pel(F)[:, :2]; print(f'  his pelvis off hers: median {np.median(np.linalg.norm(off, axis=1)):.2f} m')
others = [k for k in V.files if k.startswith('kp_') and k != 'kp_stranger']
near = min((np.nanmin(np.linalg.norm(V[k][m, :18][:, :, None] - T[:, None], axis=-1)), k) for k in others if not np.all(np.isnan(V[k][m, 8, 0])))
print(f'  nearest crowd dancer {100 * near[0]:.1f} cm ({near[1][3:]})')
print('== 4. the door scene')
D = np.load('renders/m3/dance/door/joints.npz'); F, S = D['kp_follow3'], D['kp_stranger']
db = json.load(open('renders/m3/dance/door/door.json'))
ok = ~np.isnan(S[:, 0, 0])
ear = np.minimum(np.linalg.norm(S[:, 0] - F[:, 16], axis=1), np.linalg.norm(S[:, 0] - F[:, 17], axis=1))
nn = np.linalg.norm(S[:, 0] - F[:, 0], axis=1)
i = int(np.nanargmin(np.where(ok, ear, np.nan)))
print(f'  stranger nose to her nearer ear at closest {100 * ear[i]:.1f} cm (right {100 * np.linalg.norm(S[i, 0] - F[i, 16]):.1f}, left {100 * np.linalg.norm(S[i, 0] - F[i, 17]):.1f}); noses then {100 * nn[i]:.1f}, least {100 * np.nanmin(np.where(ok, nn, np.nan)):.1f} cm')
print(f'  nearest body points between them {100 * np.nanmin([np.linalg.norm(S[j, :18][:, None] - F[j, :18][None], axis=-1).min() for j in np.nonzero(ok)[0]]):.1f} cm')
for w in (4, 7):
    r = F[:, w] - pel(F); v = np.linalg.norm(r[5:] - r[:-5], axis=1) * 6
    print(f'  her {"right" if w == 4 else "left"} wrist against her pelvis, fastest over 1/6 s: {v.max():.2f} m/s')
print('  moments:', [(mo.get('name') or mo.get('what', ''))[:28] for mo in (db['moments'] if isinstance(db['moments'], list) else list(db['moments'].values()))][:8])
print('== 5. the box')
B = json.load(open('renders/m3/dance/verse3/box.json')); print('  size', B['size_m'], 'table', B['table'] if not isinstance(B['table'], dict) else {k: B['table'][k] for k in list(B['table'])[:3]}, '| checks', json.dumps(B['checks'])[:300])
