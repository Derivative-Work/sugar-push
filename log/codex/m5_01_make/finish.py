from shared import *


def cuffs(k):
    r = np.load(tmp/f'rest{k}.npz')
    p = r['p']
    j = r['j']
    pat = np.load(tmp/f'pattern{k}.npy')
    m = np.load(tmp/f'motion{k}.npz')
    sk = m['skin']
    J = m['j']
    U = r['skintri']
    E = np.unique(np.sort(np.stack([U, np.roll(U, -1, 1)], -1).reshape(-1, 2)), axis=0)
    mat = np.memmap(tmp/f'baked{k}', mode='r+', dtype='f').reshape(len(frames), len(p), 3)
    for b in [9, 13]:
        w = j[b]
        axis = unit(w-j[b-1])
        u = (p-w)@axis
        ids = np.flatnonzero((u > -.102) & (pat[:, 0] == 2) & (norm(p-w)[:, 0] < .137))
        t = sm(-.098, -.006, u[ids])
        W = J[:, b]
        A = unit(W-J[:, b-1])
        # Tilt the fitting section with the wrist. This keeps the thumb
        # base out of the sleeve even during the quick release in the lead-in.
        palm = np.array([.027 if b == 9 else -.027, -.045, -.037])
        index = norm(r['skin']-w-palm)[:, 0] < .030
        direction = unit(sk[:, index].mean(1)-W)
        tilt = unit(.62*A+.38*direction)
        near = norm(r['skin']-w)[:, 0] < .081
        e0, e1 = E[np.all(near[E], 1)].T
        # support of sections normal to the arm, at 4mm intervals
        for f in range(len(frames)):
            ax = tilt[f]
            d = mat[f, ids]-W[f]
            x = d@ax
            y = d-x[:, None]*ax
            rad = norm(y).ravel()
            rhat = unit(y)
            if k:
                x -= .011*t
            else:
                x -= .005*t+np.maximum(x-.009, 0)*.65
            a = sk[f, e0]-W[f]
            e = sk[f, e1]-sk[f, e0]
            v = unit(np.cross(ax, [0, 0, 1]))
            wdir = np.cross(v, ax)
            theta = np.arange(48)*2*np.pi/48
            circle = v*np.cos(theta[:, None])+wdir*np.sin(theta[:, None])
            Z = np.arange(-.036, .033, .004)
            frac = (Z[:, None]-(a@ax)[None, :])/((e@ax)[None, :]+1e-12)
            profile = []
            for z, h in zip(Z, frac):
                mask = (h >= 0) & (h <= 1)
                if not mask.any():
                    profile.append(np.full(48, .017))
                    continue
                curve = a[mask]+e[mask]*h[mask, None]
                profile.append(np.max(curve@circle.T, axis=0))
            # include partial open ends of the wrist
            profile = np.maximum(np.array(profile), (.016+.004*sm(-.022, -.003, Z))[:, None])

            def sample(z):
                alpha = np.arctan2(rhat@wdir, rhat@v)*48/(2*np.pi)
                h = np.clip((z-Z[0])/.004, 0, len(Z)-1.01)
                j = np.floor(alpha).astype('i')
                i = h.astype('i')
                def sec(m): return profile[m, j % 48]*(1-alpha+j)+profile[m, (j+1) % 48]*(alpha-j)
                return sec(i)*(1-h+i)+sec(i+1)*(h-i)
            bound = sample(x)+.0018
            q = bound-rad
            # soften approach to contact, retain thickness
            radius = rad+.5*(np.sqrt(q*q+.000006)+q)*t
            mat[f, ids] = W[f]+rhat*radius[:, None]+ax*x[:, None]
    clock('wrists', k)


def skirt():
    # Let the bottom panels fall more vertically from the chest and graze the thigh.
    r = np.load(tmp/'rest1.npz')
    p = r['p']
    M = np.load(tmp/'motion1.npz')['M']
    seq = np.memmap(tmp/'baked1', mode='r+', dtype='f').reshape(len(frames), -1, 3)
    base = np.memmap(tmp/'raw1', mode='r', dtype='f').reshape(len(frames), -1, 3)
    t = np.load(tmp/'pattern1.npy')
    sel = (p[:, 2] < 1.17) & (t[:, 0] == 0)
    x, y, z = p[sel].T
    lower = sm(1.08, .852, z)
    forward = sm(-.018, -.11, y)
    for i in range(len(frames)):
        hip, chest = M[i, 0], M[i, 3]
        h = mat(hip, p[sel])
        delta = base[i, sel]-h
        lean = mat(chest, p[sel])-h
        q = seq[i, sel]
        # Dampen strong rotations of the very front around the two thighs
        lift = delta[:, 2]*lower*forward*.45
        q[:, 2] -= lift
        q += np.maximum(lift, 0)[:, None]*-hip[:3, 1]*.85
        q += .22*lower[:, None]*lean
        q -= .009*lower[:, None]*forward[:, None]*hip[:3, 1]
        seq[i, sel] = q
    clock('coat hem')


def suit_fit():
    # Cut in at the fastening and take in the inside seam of the forearm.
    # A narrower front keeps the far hand legible across the body.
    r = np.load(tmp/'rest1.npz')
    p = r['p']
    M = np.load(tmp/'motion1.npz')['M']
    seq = np.memmap(tmp/'baked1', mode='r+', dtype='f').reshape(len(frames), -1, 3)
    t = np.load(tmp/'pattern1.npy')
    sel = (t[:, 0] == 0) & (p[:, 1] < -.04) & (p[:, 2] < 1.23)
    x, y, z = p[sel].T
    jnt = np.load(tmp/'motion1.npz')['j']
    reach = -np.einsum('ni,ni->n', jnt[:, 13]-jnt[:, 3], M[:, 3, :3, 1])
    lift = np.einsum('ni,ni->n', jnt[:, 9]-jnt[:, 3], M[:, 3, :3, 2])
    wrap = sm(.37, .17, reach)*sm(-.23, -.135, lift)
    dart = sm(-.042, -.143, y)*sm(.856, 1.047, z)*sm(1.23, 1.05, z)
    depth = (.010+.003*sm(1.08, .976, z))*dart
    # The buttoned coat follows the twist under a raised arm.
    raised = (.013+.010*sm(1.08, .99, z))*sm(-.042, -.143, y)*sm(.84, .948, z)*sm(1.23, 1.05, z)
    shift = depth+wrap[:, None]*(raised-depth)
    seq[:, sel] += shift[:, :, None]*M[:, 0, None, :3, 1]
    # Reserve a little space for the lining in front of the waistband.
    sel = (t[:, 0] == 1) & (p[:, 1] < -.04) & (p[:, 2] > .84)
    x, y, z = p[sel].T
    facing = sm(-.04, -.12, y)*sm(.84, .976, z)
    seq[:, sel] += (.0078*facing[None, :, None])*M[:, 0, None, :3, 1]
    for sign, j in [(1, 8), (-1, 12)]:
        sel = (t[:, 0] == 2) & (p[:, 0]*sign > 0)
        u, v, c = t[sel, 1:4].T
        w = sm(57, 141, u)*sm(-12, 45, c)
        line = unit(r['j'][j+1]-r['j'][j])
        a = line-unit(r['j'][j]-r['j'][j-1])
        inner = unit(a-line*(a@line))
        seq[:, sel] -= (.0068*w[None, :, None])*(M[:, j, :3, :3]@inner)[:, None, :]
        # Less fullness under a sleeve when reaching. Preserve the outer fan.
        mid = sm(-126, -54, u)*sm(208, 150, u)*sm(19, -24, c)
        full = np.einsum('ni,ni->n', jnt[:, j+1]-jnt[:, 3], M[:, 3, :3, 1])
        opposite = np.einsum('ni,ni->n', jnt[:, 21-j]-jnt[:, 3], M[:, 3, :3, 1])
        pull = sm(-.40, -.56, full)*sm(-.055, .114, opposite-full)
        raw = np.memmap(tmp/'raw1', mode='r', dtype='f').reshape(seq.shape)
        q = seq[:, sel]
        tension = raw[:, sel].copy()
        tension[:, :, 2] += .004
        seq[:, sel] += (tension-q)*(pull[:, None]*mid)[:, :, None]
    clock('fasten and taper')


if __name__ == '__main__':
    skirt()
    suit_fit()
    cuffs(0)
    cuffs(1)

