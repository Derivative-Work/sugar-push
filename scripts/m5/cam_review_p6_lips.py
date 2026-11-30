# Lead agent's second check of the sixth camera pass's whispers (production log 102): his lips against her HEAD in the
# picture. The plan's kiss test compares his mouth with her mouth, and cam_review_p6.py compares noses, so neither sees
# his lips lying on her hair, forehead or temple. At every words frame, from the camera and the joints: his mouth
# (nose + 4.5 cm down his face) projected; her head as a disc (centre between her ears, radius 11.5 cm projected at its
# depth); the mouth's place against her ear, and whether it lies over her head anywhere but at her ear, with his mouth
# nearer the camera than her head's middle (in front of it) or beside it.
# Usage: .venv/bin/python -I scripts/m5/cam_review_p6_lips.py
import json, sys, numpy as np
sys.path.insert(0, 'blender')
import dance_steps as DS
g = DS.Grid(swing=json.load(open('config/dance.json'))['swing'])
SH = {'S4.7': ('chorus1_tail', 'kp_lead2', (100.97, 102.9)), 'S4.7b': ('chorus1_tail', 'kp_lead2', (109.9, 112.1)),
      'S6.9': ('chorus2', 'kp_lead1', (196.99, 199.0)), 'S7.2': ('verse3', 'kp_lead1', (204.3, 206.2)),
      'S11.8': ('final', 'kp_lead1', (349.98, 351.9))}
HEAD_R = 0.115
for s, (span, lead, (w0, w1)) in SH.items():
    z = np.load(f'renders/m3/dance/{span}/joints.npz')
    c = np.load(f'renders/m5/cameras/{s}/camera.npz')
    fr = {int(f): i for i, f in enumerate(z['frames'])}
    W, H = int(c['size'][0]), int(c['size'][1]); L2, SW = float(c['lens']), float(c['sensor_width'])
    rows = []
    for k, rf in enumerate(c['rig_frames']):
        b = g.beat_at(rf / 30)
        if not (w0 <= b <= w1) or int(round(rf)) not in fr:
            continue
        i = fr[int(round(rf))]; M = np.linalg.inv(c['matrix_world'][k])
        L, F = z[lead][i], z['kp_follow3'][i]
        mid = (L[14] + L[15]) / 2; down = L[0] - mid; down /= np.linalg.norm(down)
        mouth = L[0] + 0.045 * down
        fmid = (F[16] + F[17]) / 2 + np.array([0, 0, 0.015])
        def pr(p):
            q = M @ np.r_[p, 1]; s_ = L2 / SW * W
            return np.array([W / 2 + q[0] / -q[2] * s_, H / 2 - q[1] / -q[2] * s_]), -q[2]
        (mx, md), (hc, hd) = pr(mouth), pr(fmid)
        er, _ = pr(F[16]); el, _ = pr(F[17])
        Rpx = HEAD_R * L2 / SW * W / hd
        dist_ear = min(np.linalg.norm(mx - er), np.linalg.norm(mx - el)) / Rpx
        dist_head = np.linalg.norm(mx - hc) / Rpx
        d3 = np.linalg.norm(mouth - fmid)
        over = dist_head < 1.0 and dist_ear > 0.45        # over her head, not at either ear
        rows.append((rf, b, dist_head, dist_ear, over, d3, md < hd))
    r = np.array(rows, float)
    if not len(r):
        print(s, 'no frames'); continue
    ov = r[r[:, 4] > 0]
    print(f'{s:6s} {len(r)} words frames: his lips over her head but away from an ear in {len(ov)} '
          f'({"frames " + ", ".join(str(int(x)) for x in ov[:, 0]) if len(ov) else "none"}); 3D mouth to her head middle least {100 * r[:, 5].min():.1f} cm')
    if len(ov):
        print(f'        in those: nearest ear {ov[:, 3].min():.2f}-{ov[:, 3].max():.2f} head radii; in front of her head {int((ov[:, 6] > 0).sum())}')
