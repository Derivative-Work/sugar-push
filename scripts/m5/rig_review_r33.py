# Lead agent's review of the dance rig's round 33, the whispers' lean (production log 91): every follow against the
# archives (her joints must be unchanged), which leads moved and when, and in each whisper his nose to her right ear,
# nose to nose, and his head's fastest speed, from the joints on their own.
# Usage: .venv/bin/python -I scripts/m5/rig_review_r33.py (from the repo root)
import sys, json, numpy as np
sys.path.insert(0, 'blender')
import dance_steps as DS
g = DS.Grid(swing=json.load(open('config/dance.json'))['swing'])
arch = {'chorus1_tail': 'renders/m3/dance_round28', 'chorus2': 'renders/m3/dance_round28', 'verse3': 'renders/m3/dance_round32',
        'final': 'renders/m3/dance_round31', 'door': 'renders/m3/dance_round32'}
print('== 1. follows and leads against the archives')
for s, root in arch.items():
    a, b = np.load(f'{root}/{s}/joints.npz'), np.load(f'renders/m3/dance/{s}/joints.npz')
    fol = max(np.abs(a[k] - b[k]).max() for k in a.files if k.startswith('kp_follow'))
    fol_body = max(np.abs(a[k][:, 1:] - b[k][:, 1:]).max() if s != 'final' else np.abs(a[k][:, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]] - b[k][:, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]]).max() for k in a.files if k.startswith('kp_follow'))
    moved = []
    for k in [k for k in a.files if k.startswith('kp_lead') or k.startswith('kp_stranger')]:
        d = np.linalg.norm(a[k] - b[k], axis=-1).max(-1); i = np.nonzero(d > 1e-7)[0]
        if len(i): moved.append(f'{k[3:]} {100 * d.max():.0f} cm {g.beat_at(a["frames"][i[0]] / 30):.1f}-{g.beat_at(a["frames"][i[-1]] / 30):.1f}')
    print(f'  {s:12s} follows max {fol * 1000:.3f} mm (body joints below the head {fol_body * 1000:.3f} mm); leads: {"; ".join(moved) or "none"}')
print('== 2. the whispers')
for s, lead, w0, w1, name in [('chorus1_tail', 'kp_lead2', 100.97, 102.9, 'S4.7'), ('chorus1_tail', 'kp_lead2', 109.9, 112.1, 'S4.7b'),
                              ('chorus2', 'kp_lead1', 196.99, 198.89, 'S6.9'), ('verse3', 'kp_lead1', 204.78, 206.96, 'S7.2'),
                              ('final', 'kp_lead1', 351.5, 353.1, 'S11.8')]:
    z = np.load(f'renders/m3/dance/{s}/joints.npz'); fr = z['frames']; beat = np.array([g.beat_at(f / 30) for f in fr])
    L, F = z[lead], z['kp_follow3']
    m = (beat >= w0) & (beat <= w1)
    re = np.linalg.norm(L[m, 0] - F[m, 16], axis=1); nn = np.linalg.norm(L[:, 0] - F[:, 0], axis=1)
    mm = (beat >= w0 - 2) & (beat <= w1 + 2)
    hv = np.r_[np.linalg.norm(np.diff(L[:, 0], axis=0), axis=1) * 30, 0]
    print(f'  {name:6s}: nose to her right ear {100 * re.min():.1f}-{100 * re.max():.1f} cm; noses least {100 * nn[mm].min():.1f} cm; head fastest {hv[mm].max():.2f} m/s')
