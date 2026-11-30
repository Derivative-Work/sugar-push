# Lead agent's check of the sixth camera pass's whispers (production log 101): from each shot's camera.npz and the rig's
# joints on their own, at every rendered frame inside the words: his nose to her nose and to her ear, projected, in her
# head radii (half the distance between her ears, projected at its own depth); whether his and her faces point toward
# each other in the picture (a kiss reading); and whether his eyes are in frame.
# Usage: .venv/bin/python -I scripts/m5/cam_review_p6.py
import json, numpy as np
SH = {'S4.7': ('chorus1_tail', 'kp_lead2'), 'S4.7b': ('chorus1_tail', 'kp_lead2'), 'S6.9': ('chorus2', 'kp_lead1'),
      'S7.2': ('verse3', 'kp_lead1'), 'S11.8': ('final', 'kp_lead1')}
WORDS = {'S4.7': (100.97, 102.9), 'S4.7b': (109.9, 112.1), 'S6.9': (196.99, 199.0), 'S7.2': (204.3, 206.2), 'S11.8': (349.98, 351.9)}
import sys
sys.path.insert(0, 'blender')
import dance_steps as DS
g = DS.Grid(swing=json.load(open('config/dance.json'))['swing'])
for s, (span, lead) in SH.items():
    z = np.load(f'renders/m3/dance/{span}/joints.npz')
    c = np.load(f'renders/m5/cameras/{s}/camera.npz')
    frames = {int(f): i for i, f in enumerate(z['frames'])}
    H, W, n = int(c['size'][1]), int(c['size'][0]), 0
    out = []
    for k, rf in enumerate(c['rig_frames']):
        b = g.beat_at(rf / 30)
        if not (WORDS[s][0] <= b <= WORDS[s][1]) or int(round(rf)) not in frames:
            continue
        i = frames[int(round(rf))]
        M = np.linalg.inv(c['matrix_world'][k])
        L, F = z[lead][i], z['kp_follow3'][i]
        def pr(p):
            q = M @ np.r_[p, 1]
            return np.array([W / 2 + q[0] / -q[2] * float(c['lens']) / float(c['sensor_width']) * W,
                             H / 2 - q[1] / -q[2] * float(c['lens']) / float(c['sensor_width']) * W]), -q[2]
        (ln, dl), (fn, df) = pr(L[0]), pr(F[0])
        fre, _ = pr(F[16]); fle, _ = pr(F[17])
        R = np.linalg.norm(fre - fle) / 2                                   # her head half-width in px
        reye, _ = pr(L[14]); leye, _ = pr(L[15])
        inframe = lambda p: 0 <= p[0] <= W and 0 <= p[1] <= H
        # 'facing each other' in the picture: each nose points to the other's side from its own ears
        lhead = pr(L[16])[0] / 2 + pr(L[17])[0] / 2; fhead = (fre + fle) / 2
        toward = ((ln - lhead) @ (fhead - lhead) > 0) and ((fn - fhead) @ (lhead - fhead) > 0)
        nn = np.linalg.norm(ln - fn)
        out.append((nn / R, np.linalg.norm(ln - fre) / R, toward, inframe(reye) or inframe(leye), np.linalg.norm(L[0] - F[0])))
    o = np.array([(a, b, t, e, d) for a, b, t, e, d in out], float)
    if not len(o):
        print(s, 'no frames'); continue
    kissish = ((o[:, 0] < 1.2) & (o[:, 2] > 0)).sum()
    print(f'{s:6s} words frames {len(o):3d}: nose to nose {o[:, 0].min():.2f}-{o[:, 0].max():.2f} R (3D {100 * o[:, 4].min():.0f} cm least); '
          f'nose to her right ear {o[:, 1].min():.2f}-{o[:, 1].max():.2f} R; faces toward each other in picture {int(o[:, 2].sum())}; '
          f'(close and facing: {int(kissish)}); his eyes in frame {int(o[:, 3].sum())}')
