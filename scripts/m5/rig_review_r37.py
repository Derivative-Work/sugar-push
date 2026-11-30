# Lead agent's review of the dance rig's round 37, the grip in the arm solve (production log 99): the class re-solved on
# the grip (scratch/m3_dance/r37/class_final/) against the installed spans (renders/m3/dance/), from the joints alone.
# 1. what moved: pelvis, legs and feet, head, shoulders, elbows, wrists, per span;
# 2. the grip's shape at every joined hand (palms within 14 cm): his palm's tilt from sideways, which way it faces
#    against his own shoulder line, his thumb tip above his palm, her middle and ring fingertips to his middle and ring
#    fingers, her knuckles above her fingertips (her fingers dropped in from above);
# 3. elbow and wrist steps over 3 cm a frame, before and after.
# Keypoints (blender/dance_body.py keypoints): 0-17 COCO-18, 18-23 feet, 24-44 left hand, 45-65 right hand (21 each:
# wrist, thumb 1-4, index 5-8, middle 9-12, ring 13-16, pinky 17-20).
# Usage: .venv/bin/python -I scripts/m5/rig_review_r37.py [new_root] (from the repo root)
import sys, json, numpy as np
sys.path.insert(0, 'blender')
import dance_steps as DS
g = DS.Grid(swing=json.load(open('config/dance.json'))['swing'])
NEW = sys.argv[1] if len(sys.argv) > 1 else 'scratch/m3_dance/r37/class_final'
OLD = 'renders/m3/dance'
SPANS = ['verse1', 'rotation1', 'chorus1', 'chorus1_tail', 'verse2', 'rotation2', 'chorus2', 'verse3']
HAND = {'L': 24, 'R': 45}
LEGS = [8, 9, 10, 11, 12, 13] + list(range(18, 24))
HEAD = [0, 14, 15, 16, 17]


def seg_dist(p, a, b):
    ab = b - a; t = np.clip(((p - a) * ab).sum(-1) / np.maximum((ab * ab).sum(-1), 1e-12), 0, 1)
    return np.linalg.norm(p - (a + t[..., None] * ab), axis=-1)


def finger_dist(p, H, f0):
    """distance from points p (n,3) to a finger's polyline (MCP..tip) in hand H (n,21,3), f0 its MCP index"""
    return np.min([seg_dist(p, H[:, f0 + k], H[:, f0 + k + 1]) for k in range(3)], axis=0)


def grip(L, F, side_l, side_f):
    """shape measures for his hand side_l joined with her hand side_f, frames where the palms are within 14 cm"""
    h, f = L[:, HAND[side_l]:HAND[side_l] + 21], F[:, HAND[side_f]:HAND[side_f] + 21]
    pc = lambda H: H[:, [0, 5, 9, 13, 17]].mean(1)
    held = np.linalg.norm(pc(h) - pc(f), axis=1) < 0.14
    if held.sum() == 0:
        return None
    h, f, Ls = h[held], f[held], L[held]
    n = np.cross(h[:, 5] - h[:, 0], h[:, 17] - h[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True)
    s = np.sign(((h[:, 12] - h[:, 9]) * n).sum(1)); n *= s[:, None]          # toward the curled fingers: the palm side
    tilt = np.degrees(np.arcsin(np.clip(n[:, 2], -1, 1)))                     # 0 sideways, +90 palm up, -90 palm down
    lat = Ls[:, 2] - Ls[:, 5]; lat[:, 2] = 0; lat /= np.linalg.norm(lat, axis=1, keepdims=True)  # his L to R shoulder
    nh = n.copy(); nh[:, 2] = 0; nh /= np.maximum(np.linalg.norm(nh, axis=1, keepdims=True), 1e-9)
    inward = (nh * lat).sum(1) * (1 if side_l == 'L' else -1)                 # +1 the palm faces his own midline
    thumb_up = h[:, 4, 2] - pc(h)[:, 2]
    tips = np.minimum(np.minimum(finger_dist(f[:, 12], h, 9), finger_dist(f[:, 12], h, 13)),
                      np.minimum(finger_dist(f[:, 16], h, 9), finger_dist(f[:, 16], h, 13)))
    tips2 = np.maximum(np.minimum(finger_dist(f[:, 12], h, 9), finger_dist(f[:, 12], h, 13)),
                       np.minimum(finger_dist(f[:, 16], h, 9), finger_dist(f[:, 16], h, 13)))
    above = f[:, 9, 2] - f[:, 12, 2]                                           # her middle knuckle over its tip
    thumb_her = np.min([np.linalg.norm(h[:, 4] - f[:, k], axis=1) for k in range(21)], axis=0)
    return dict(n=int(held.sum()), tilt=tilt, inward=inward, thumb_up=thumb_up, tips=tips, tips2=tips2, above=above,
                thumb_her=thumb_her)


def pct(x, q):
    return float(np.percentile(x, q))


print('== 1. what moved (max over people and frames, cm)')
print(f'  {"span":13s} legs   head   shldr  elbow  wrist  fingers')
for s in SPANS:
    a, b = np.load(f'{OLD}/{s}/joints.npz'), np.load(f'{NEW}/{s}/joints.npz')
    assert (a['frames'] == b['frames']).all()
    ks = [k for k in a.files if k.startswith('kp_')]
    m = lambda idx: 100 * max(np.linalg.norm(a[k][:, idx] - b[k][:, idx], axis=-1).max() for k in ks)
    print(f'  {s:13s} {m(LEGS):5.2f}  {m(HEAD):5.2f}  {m([2, 5]):5.2f}  {m([3, 6]):5.2f}  {m([4, 7]):5.2f}  {m(list(range(24, 66))):5.2f}')

print('== 2. the grip at joined hands, his left with her right and his right with her left (palms within 14 cm)')
print('  tilt: his palm from sideways (+ up); inward: his palm toward his own midline (1 = square); thumb: his thumb tip '
      'over his palm centre; tips: her middle and ring fingertips to his middle and ring fingers (the nearer, the farther);'
      ' above: her middle knuckle over its tip; th-her: his thumb tip to her nearest hand point')
tot = {'old': [], 'new': []}
for s in SPANS:
    for tag, root in (('old', OLD), ('new', NEW)):
        z = np.load(f'{root}/{s}/joints.npz')
        leads = sorted(k for k in z.files if k.startswith('kp_lead'))
        rows = []
        follows = sorted(k for k in z.files if k.startswith('kp_follow'))
        for lk, fk in [(lk, fk) for lk in leads for fk in follows]:     # rotations change partners: every pair
            for sl, sf in (('L', 'R'), ('R', 'L')):
                r = grip(z[lk], z[fk], sl, sf)
                if r:
                    rows.append(r)
        cat = {k: np.concatenate([r[k] for r in rows]) for k in rows[0] if k != 'n'}
        tot[tag].append(cat)
        print(f'  {s:13s} {tag}: n {len(cat["tilt"]):5d}  tilt {pct(cat["tilt"], 50):5.0f}° ({pct(cat["tilt"], 5):4.0f}..'
              f'{pct(cat["tilt"], 95):3.0f})  inward {pct(cat["inward"], 50):5.2f}  thumb {100 * pct(cat["thumb_up"], 50):4.1f} cm  '
              f'tips {100 * pct(cat["tips"], 50):4.1f}/{100 * pct(cat["tips2"], 50):4.1f} cm (both <2.4: '
              f'{100 * (cat["tips2"] < 0.024).mean():3.0f}%)  above {100 * pct(cat["above"], 50):4.1f} cm  '
              f'th-her {100 * pct(cat["thumb_her"], 50):4.1f} cm (<1 cm {100 * (cat["thumb_her"] < 0.01).mean():3.0f}%)')
for tag in ('old', 'new'):
    cat = {k: np.concatenate([c[k] for c in tot[tag]]) for k in tot[tag][0]}
    print(f'  ALL {tag}: n {len(cat["tilt"])}  tilt median {pct(cat["tilt"], 50):.0f}°  palm up >60°: '
          f'{100 * (cat["tilt"] > 60).mean():.0f}%  palm down <-30°: {100 * (cat["tilt"] < -30).mean():.0f}%  thumb over palm: '
          f'{100 * (cat["thumb_up"] > 0).mean():.0f}%  tips both <2.4 cm: {100 * (cat["tips2"] < 0.024).mean():.0f}%  '
          f'knuckle over tip: {100 * (cat["above"] > 0).mean():.0f}%')

print('== 3. elbow and wrist steps over 3 cm a frame (all people), before -> after')
for s in SPANS:
    a, b = np.load(f'{OLD}/{s}/joints.npz'), np.load(f'{NEW}/{s}/joints.npz')
    ks = [k for k in a.files if k.startswith('kp_')]
    def steps(z, idx):
        return sum(int((np.linalg.norm(np.diff(z[k][:, idx], axis=0), axis=-1) > 0.03).sum()) for k in ks)
    def worst(z, idx):
        return 100 * max(np.linalg.norm(np.diff(z[k][:, idx], axis=0), axis=-1).max() for k in ks)
    print(f'  {s:13s} elbows {steps(a, [3, 6]):3d} -> {steps(b, [3, 6]):3d} (worst {worst(a, [3, 6]):4.1f} -> {worst(b, [3, 6]):4.1f} cm)'
          f'   wrists {steps(a, [4, 7]):3d} -> {steps(b, [4, 7]):3d} (worst {worst(a, [4, 7]):4.1f} -> {worst(b, [4, 7]):4.1f} cm)')
