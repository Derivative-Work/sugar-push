# Lead agent's review of the dance rig's round 40 (production log 111): is what still fails on the grip's class seen by any
# planned camera? For every new one-frame hand step (over 3 cm, over 2.5 times its neighbours', not in the installed spans), and
# for the arm-in-arm frames of verse 3's pass at 210, the hand's place and size in the picture of every planned shot that shows
# the frame: in the frame or not, the hand's length in pixels at 1920 wide, the step in pixels. No occlusion test: a hand
# counted as in the frame may be behind somebody.
# Usage: .venv/bin/python -I scripts/m5/rig_residue_seen.py [new_root]   (from the repo root)
import sys, json, numpy as np
NEW = sys.argv[1] if len(sys.argv) > 1 else 'scratch/m3_dance/r40/class_final'
SP = ['verse1', 'rotation1', 'chorus1', 'chorus1_tail', 'verse2', 'rotation2', 'chorus2', 'verse3']
plan = json.load(open('config/m5_cameras.json'))['shots']
items = list(plan.items()) if isinstance(plan, dict) else [(s['id'], s) for s in plan]


def jumps(z, k):
    d = np.linalg.norm(np.diff(z[k][:, 24:66], axis=0), axis=-1)
    pad = np.zeros((1, d.shape[1]))
    nb = np.maximum(np.r_[pad, d[:-1]], np.r_[d[1:], pad])
    return (d > 0.03) & (d > 2.5 * np.maximum(nb, 0.004)), d


def views(f):
    for k, v in items:
        if not v.get('path'):
            continue
        try:
            c = np.load(v['path'])
        except OSError:
            continue
        if 'rig_frames' not in c.files:
            continue
        rf = np.asarray(c['rig_frames'], float)
        j = int(np.argmin(np.abs(rf - f)))
        if abs(rf[j] - f) > 1.01:
            continue
        yield k, v, c, j


def proj(c, j, p):
    M = np.linalg.inv(c['matrix_world'][j]); q = M @ np.r_[p, 1]
    W, H = int(c['size'][0]), int(c['size'][1])
    s = float(np.ravel(c['lens'])[min(j, np.size(c['lens']) - 1)]) / float(c['sensor_width']) * W
    if q[2] >= -0.05:
        return None
    return np.array([W / 2 + q[0] / -q[2] * s, H / 2 - q[1] / -q[2] * s]) * 1920 / W, -q[2], s * 1920 / W


def report(tag, f, p, size_m, step_m):
    n = 0
    for k, v, c, j in views(f):
        r = proj(c, j, p)
        if r is None:
            continue
        xy, d, s = r
        W, H = 1920, 1920 * int(c['size'][1]) / int(c['size'][0])
        inside = -20 <= xy[0] <= W + 20 and -20 <= xy[1] <= H + 20
        if not inside:
            continue
        n += 1
        print(f'  {tag}: {k} ({v.get("framing")}) at ({xy[0]:.0f}, {xy[1]:.0f}), {d:.1f} m off, hand {size_m * s / d:.0f} px, step {step_m * s / d:.0f} px')
    if not n:
        print(f'  {tag}: in no planned shot\'s frame')


print('== new one-frame hand steps')
for s in SP:
    a, b = np.load(f'renders/m3/dance/{s}/joints.npz'), np.load(f'{NEW}/{s}/joints.npz')
    for k in [k for k in a.files if k.startswith('kp_')]:
        ja, _ = jumps(a, k); jb, d = jumps(b, k)
        new = jb & ~ja
        for i in np.where(new.any(1))[0]:
            j = int(np.argmax(np.where(new[i], d[i], 0)))
            f = int(b['frames'][i])
            report(f'{s} {k[3:]} f{f} ({int(new[i].sum())} points, {100 * d[i][j]:.1f} cm)', f, b[k][i + 1, 24 + j], 0.19, d[i][j])
print('== her arm in his, verse 3 at 210 (lead 2)')
z = np.load(f'{NEW}/verse3/joints.npz')
fs = {int(f): i for i, f in enumerate(z['frames'])}
fol = sorted(k for k in z.files if k.startswith('kp_follow'))
for f in (4253, 4254, 4255):
    i = fs[f]
    L = z['kp_lead2'][i]
    k = min(fol, key=lambda q: np.linalg.norm(z[q][i, 1, :2] - L[1, :2]))
    report(f'{k[3:]} with lead 2 f{f}', f, z[k][i, 3], 0.19, 0.0)
