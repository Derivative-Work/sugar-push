# Lead agent's review of the dance rig's round 30, the clones and the freeze (production log 79): the class's spans against
# round 28; the crowd's 16-223 files against the hashes HEAD's manifest has for them; the clones' unison (every clone couple
# against the first, and the main couple's partner distance against theirs); the freeze (every joint held, both his heels
# and her tapped toe, her pelvis against her standing foot); the Follow across the cut at 223.
# Usage: .venv/bin/python -I scripts/m5/rig_review_r30.py (from the repo root)
import sys, json, hashlib, subprocess, numpy as np
sys.path.insert(0, 'blender')
import dance_steps as DS
g = DS.Grid(swing=json.load(open('config/dance.json'))['swing'])
print('== 1. the class against round 28')
for s in ['verse1', 'rotation1', 'chorus1', 'chorus1_tail', 'verse2', 'rotation2', 'chorus2', 'verse3']:
    a, b = np.load(f'renders/m3/dance_round28/{s}/joints.npz'), np.load(f'renders/m3/dance/{s}/joints.npz')
    print(f'  {s:12s} max {max(np.abs(a[k] - b[k]).max() for k in a.files if k.startswith("kp_")) * 1000:.6f} mm')
print('== 2. the crowd 16-223 against HEAD manifest hashes')
man = {l.split('  ', 1)[1]: l.split('  ', 1)[0] for l in subprocess.run(['git', 'show', 'HEAD:MANIFEST.sha256'], capture_output=True, text=True).stdout.split('\n') if '  ' in l}
for s in ['verse1', 'rotation1', 'chorus1', 'chorus1_tail', 'verse2', 'rotation2', 'chorus2']:
    p = f'renders/m5/crowd_solved/{s}/joints.npz'
    print(f'  {s:12s} {"same" if hashlib.sha256(open(p, "rb").read()).hexdigest() == man.get(p) else "CHANGED"}')
old = {}  # verse2 changes: who, where
P = json.load(open('renders/m5/crowd_solved/people.json'))
print('  people:', len(P), 'clones:', sum(1 for p in P.values() if p.get('clone')), '| leave beats:', sorted({p.get('leave_beat') for p in P.values() if not p.get('clone')}))
V = np.load('renders/m5/crowd_solved/verse2/joints.npz'); fr = V['frames']; beat = np.array([g.beat_at(f / 30) for f in fr])
for b0 in [119.9, 120.1, 123.9, 124.1]:
    i = int(np.argmin(np.abs(beat - b0)))
    n = sum(1 for k in V.files if k.startswith('kp_') and not np.isnan(V[k][i, 8, 0]))
    print(f'  crowd dancers on the floor at {beat[i]:.2f}: {n}')
print('== 3. the clones in unison')
C = np.load('renders/m5/crowd_solved/clones/joints.npz'); K = np.load('renders/m3/dance/clones/joints.npz')
fr = C['frames']; beat = np.array([g.beat_at(f / 30) for f in fr])
leads = sorted(k for k in C.files if k.startswith('kp_clone_lead_'))
def local(L, F):
    # the couple's motion in its own frame: origin the lead's pelvis at the first frame, x along lead->follow then
    o = (L[0, 8] + L[0, 11]) / 2; v = ((F[0, 8] + F[0, 11]) / 2 - o)[:2]; v /= np.linalg.norm(v)
    R = np.array([[v[0], v[1], 0], [-v[1], v[0], 0], [0, 0, 1]])
    return (L - o) @ R.T, (F - o) @ R.T
ref = None; worst = 0
for lk in leads:
    fk = lk.replace('clone_lead_', 'clone_follow_')
    L, F = local(C[lk][:, :18], C[fk][:, :18])
    if ref is None: ref = (L, F); continue
    worst = max(worst, np.abs(L - ref[0]).max(), np.abs(F - ref[1]).max())
print(f'  {len(leads)} clone couples; largest difference from the first in its own frame: {worst * 1000:.3f} mm')
pel = lambda X: (X[:, 8] + X[:, 11]) / 2
lab = json.load(open('renders/m3/dance/clones/clones.json'))
Fm = K['kp_follow3']
# the main couple's lead: the class lead nearest her at the first frame
cl = min((np.linalg.norm(pel(K[k])[0, :2] - pel(Fm)[0, :2]), k) for k in K.files if k.startswith('kp_lead'))[1]
dm = np.linalg.norm(pel(Fm)[:, :2] - pel(K[cl])[:, :2], axis=1)
dc = np.linalg.norm(pel(C[leads[0].replace('lead', 'follow')])[:, :2] - pel(C[leads[0]])[:, :2], axis=1)
print(f'  the main couple ({cl[3:]}/follow3) partner distance against a clone couple: within {100 * np.abs(dm - dc).max():.1f} cm')
for b0 in [223, 225, 229, 241, 243, 248, 256, 264]:
    i = int(np.argmin(np.abs(beat - b0))); print(f'    beat {b0}: main {dm[i]:.2f} m, clone {dc[i]:.2f} m')
print('== 4. the freeze')
Z = np.load('renders/m3/dance/freeze/joints.npz'); ZC = np.load('renders/m5/crowd_solved/freeze/joints.npz')
mv = max(np.abs(Z[k] - Z[k][:1]).max() for k in Z.files if k.startswith('kp_'))
mvc = max(np.abs(ZC[k] - ZC[k][:1]).max() for k in ZC.files if k.startswith('kp_'))
print(f'  held: class joints move {mv * 1000:.3f} mm, crowd {mvc * 1000:.3f} mm over {len(Z["frames"])} frames (beats {g.beat_at(Z["frames"][0] / 30):.2f}-{g.beat_at(Z["frames"][-1] / 30):.2f})')
F0 = Z['kp_follow3'][0]; L0 = Z[cl][0]
print(f'  the Follow: ankles R {F0[10, 2]:.3f} L {F0[13, 2]:.3f} m high; pelvis ahead of the lower ankle by '
      f'{100 * np.linalg.norm(pel(Z["kp_follow3"])[0, :2] - F0[[10, 13][int(np.argmin(F0[[10, 13], 2]))], :2]):.0f} cm; hands to his {100 * min(np.linalg.norm(F0[4] - L0[7]), np.linalg.norm(F0[4] - L0[4])):.0f} cm')
print(f'  her lead: ankles R {L0[10, 2]:.3f} L {L0[13, 2]:.3f}; pelvis to the ankles\' midpoint {100 * np.linalg.norm(pel(Z[cl])[0, :2] - (L0[10, :2] + L0[13, :2]) / 2):.0f} cm')
print('== 5. the Follow across the cut at 223')
a = np.load('renders/m3/dance/verse3/joints.npz')['kp_follow3'][-1]; b = K['kp_follow3'][0]
print(f'  pelvis {1000 * np.linalg.norm(pel(a[None])[0] - pel(b[None])[0]):.1f} mm, largest joint {100 * np.linalg.norm(a[:18] - b[:18], axis=1).max():.1f} cm')
