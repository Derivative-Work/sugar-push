# Lead agent's review of the dance rig's round 29, the crowd by year (production log 78): the class against round 28's
# joints; how many crowd dancers are on the floor by beat and whether each leaves at a shot's cut; the nearest body
# keypoints between people of different couples (crowd against crowd and against the class, every 2nd frame, the 18 body
# keypoints, so a coarse check beside the agent's capsules); the rotation 1 walker's nearest crowd dancer; crowd heads per
# skin and age. Measured from the joints on their own.
# Usage: .venv/bin/python -I scripts/m5/rig_review_r29.py (from the repo root)
import sys, json, collections, numpy as np
sys.path.insert(0, 'blender')
import dance_steps as DS
g = DS.Grid(swing=json.load(open('config/dance.json'))['swing'])
SP = ['verse1', 'rotation1', 'chorus1', 'chorus1_tail', 'verse2', 'rotation2', 'chorus2', 'verse3']
print('== 1. the class against round 28')
for s in SP:
    a, b = np.load(f'renders/m3/dance_round28/{s}/joints.npz'), np.load(f'renders/m3/dance/{s}/joints.npz')
    print(f'  {s:12s} max {max(np.abs(a[k] - b[k]).max() for k in a.files if k.startswith("kp_")) * 1000:.6f} mm')
people = json.load(open('renders/m5/crowd_solved/people.json'))
seq = json.load(open('config/m5_sequence.json'))
cuts = sorted({float(v['b'][0]) for v in seq['shots'].values()} | {float(v['b'][1]) for v in seq['shots'].values()})
print('== 2. crowd on the floor by beat, and leave beats against the cuts')
leaves = collections.Counter(p['leave_beat'] for p in people.values())
for lb, n in sorted(leaves.items()):
    near = min(cuts, key=lambda c: abs(c - lb))
    print(f'  {n:3d} dancers leave at {lb}: nearest cut {near} ({lb - near:+.2f} beats)')
print('  crowd by skin and age:', dict(collections.Counter((p['skin'], p['age']) for p in people.values())))
print('  couples not a man leading a woman:', sum(1 for n, p in people.items() if p['role'] == 'lead' and (p['woman'] or not people[p['partner']]['woman'])))
print('== 3. nearest body keypoints between different couples (m), every 2nd frame')
couple = {}
for n, p in people.items():
    couple[n] = 'crowd_' + p['slot']
for s in SP[:7]:
    C = np.load(f'renders/m5/crowd_solved/{s}/joints.npz'); K = np.load(f'renders/m3/dance/{s}/joints.npz')
    assert (C['frames'] == K['frames']).all()
    names, arrs = [], []
    for k in C.files:
        if k.startswith('kp_'): names.append(k[3:]); arrs.append(C[k][:, :18])
    lab = json.load(open(f'renders/m3/dance/{s}/labels.json')) if False else None
    for k in K.files:
        if k.startswith('kp_'): names.append(k[3:]); arrs.append(K[k][:, :18])
    A = np.stack(arrs, 1)                          # frames x people x 18 x 3
    # class couples: pair each follow with her nearest lead by median pelvis distance in this span
    cls = [i for i, n in enumerate(names) if n not in people]
    for i in cls:
        couple[names[i]] = names[i]
    P = (A[:, :, 8] + A[:, :, 11]) / 2
    for i in cls:
        if names[i].startswith('follow'):
            ds = [(np.nanmedian(np.linalg.norm(P[:, i, :2] - P[:, j, :2], axis=1)), j) for j in cls if names[j].startswith('lead')]
            d, j = min(ds)
            if d < 1.6: couple[names[i]] = couple[names[j]] = 'class_' + names[j]
    best = (9, None)
    for f in range(0, A.shape[0], 2):
        X = A[f]; ok = ~np.isnan(X[:, 0, 0]); idx = np.nonzero(ok)[0]
        Pf = P[f, idx, :2]
        D = np.linalg.norm(Pf[:, None] - Pf[None], axis=-1)
        ii, jj = np.nonzero((D < 1.2) & (np.triu(np.ones_like(D), 1) > 0))
        for a, b in zip(idx[ii], idx[jj]):
            if couple[names[a]] == couple[names[b]]: continue
            d = np.linalg.norm(X[a][:, None] - X[b][None], axis=-1).min()
            if d < best[0]: best = (d, (names[a], names[b], round(float(g.beat_at(C['frames'][f] / 30)), 2)))
    print(f'  {s:12s} nearest {best[0] * 100:.1f} cm {best[1]}')
