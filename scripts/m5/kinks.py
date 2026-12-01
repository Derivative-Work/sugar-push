# Lead agent's review of the dance rig's round 41 part E, the class (production log 120): two things the older checks miss.
# 1. Kinks: elbows and wrists whose step changes by more than 3 cm from one frame to the next (the second difference), where the
#    reference root's is under 2.5. `classsteps` only sees one-frame spikes, so an arm that runs up to 2.5 m/s and stops dead passes it.
#    Shoulders and neck too, over 2 cm (reference under 1.5): a collarbone's aim can flip (round 41's gate, lead1 at 3944 and 4107).
# 2. Finger snaps: a fingertip that moves over 2 cm in one frame IN THE HAND'S OWN FRAME, over 2.5 times the frames either side (a hand
#    pose switched on or off in one frame). Wrist-only jump checks pass it.
# Usage: .venv/bin/python -I scripts/m5/kinks.py <reference root> <new root>   (from the repo root; a root holds <span>/joints.npz)
import sys, os, numpy as np
REF, NEW = sys.argv[1:3]
SP = [s for s in ('verse1', 'rotation1', 'chorus1', 'chorus1_tail', 'verse2', 'rotation2', 'chorus2', 'verse3', 'final')
      if os.path.exists(f'{NEW}/{s}/joints.npz') and os.path.exists(f'{REF}/{s}/joints.npz')]
def d2(x): return 100 * np.linalg.norm(x[2:] - 2 * x[1:-1] + x[:-2], axis=1)
def snaps(H):
    a = H[:, 9] - H[:, 0]; b = H[:, 17] - H[:, 5]; a = a / np.linalg.norm(a, axis=1)[:, None]
    c = np.cross(a, b); c /= np.linalg.norm(c, axis=1)[:, None]; b = np.cross(c, a)
    L = np.stack([((H - H[:, :1]) * v[:, None]).sum(-1) for v in (a, b, c)], -1)
    d = 100 * np.linalg.norm(np.diff(L, axis=0), axis=-1)[:, [4, 8, 12, 16, 20]].max(1)
    return (d > 2.0) & (d > 2.5 * np.maximum(np.maximum(np.r_[0, d[:-1]], np.r_[d[1:], 0]), .2)), d
tot = {}
for s in SP:
    A, B = np.load(f'{REF}/{s}/joints.npz'), np.load(f'{NEW}/{s}/joints.npz'); fr = B['frames']
    for k in [q for q in B.files if q.startswith('kp_') and q in A.files]:
        X, Y = A[k].astype(float), B[k].astype(float)
        for j, nm, lim in ((3, 'R elbow', 3), (6, 'L elbow', 3), (4, 'R wrist', 3), (7, 'L wrist', 3), (2, 'R shoulder', 2), (5, 'L shoulder', 2), (1, 'neck', 2)):
            a, b = d2(X[:, j]), d2(Y[:, j]); m = np.where((b > lim) & (a < lim - .5))[0]; tot[nm] = tot.get(nm, 0) + len(m)
            for i in m: print(f'  {s} {k[3:]} {nm} f{fr[i + 1]}: {b[i]:.1f} cm a frame a frame (reference {a[i]:.1f})')
        for o, nm in ((24, 'left hand'), (45, 'right hand')):
            m, d = snaps(Y[:, o:o + 21]); tot['finger snaps'] = tot.get('finger snaps', 0) + int(m.sum())
            for i in np.where(m)[0]: print(f'  {s} {k[3:]} {nm} f{fr[i + 1]}: fingers snap {d[i]:.1f} cm')
print('spans', SP, 'totals', tot)
