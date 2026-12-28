"""Drape the lower hems over the actual animated shoe and sock outlines."""
from shared import *


def dress_ankles(k):
    r = np.load(tmp/f'rest{k}.npz')
    m = np.load(tmp/f'motion{k}.npz')
    p = r['p']
    K = m['j']
    shoe = m['shoes']
    skin = m['skin']
    X = np.memmap(tmp/f'baked{k}', mode='r+', dtype='f').reshape(len(frames), -1, 3)
    T = np.concatenate([r['shoetri'], len(r['shoes'])+r['skintri']])
    E = np.unique(np.sort(np.stack([T, np.roll(T, -1, 1)], -1).reshape(-1, 2)), axis=0)
    ref = np.concatenate([r['shoes'], r['skin']])
    for sign, b in [(1, 16), (-1, 19)]:
        pick = (ref[:, 2] < .31) & (sign*ref[:, 0] > 0)
        a, c = E[pick[E].all(1)].T
        use = (p[:, 0]*sign > 0) & (p[:, 2] < .286)
        knee = K[:, b-1]
        ankle = K[:, b]
        z = unit(knee-ankle)
        y = unit(np.cross(z, m['M'][:, b-1, :3, 0]))
        x = np.cross(y, z)
        axes = np.stack([x, y, z], axis=2)
        src = X[:, use].copy()
        q = (src-ankle[:, None])@axes
        hull = (np.concatenate([shoe, skin], 1)-ankle[:, None])@axes
        # Use a sloping section over the instep. A low edge there must
        # move both up and out over the shoe tongue when the foot flexes.
        def ramp(y): return 1.28*((y+.016)-np.sqrt((y+.016)**2+.00014))
        def height(u): return u[..., 2]+ramp(u[..., 1])
        theta = np.arange(56)*2*np.pi/56
        n = np.array([np.cos(theta), np.sin(theta)])
        levels = np.arange(-.34, .249, .005)
        def profile(u):
            d = u[c]-u[a]
            u = u[a]
            z0 = height(u)
            z1 = height(u+d)
            t = (levels[:, None]-z0)/(z1-z0+1.e-12)
            values = []
            for w in t:
                mask = (w >= 0) & (w <= 1)
                if mask.any():
                    sec = u[mask, :2]+w[mask, None]*d[mask, :2]
                    values.append((sec@n).max(0))
                else:
                    values.append(np.zeros(n.shape[1]))
            return np.array(values)
        supports = np.array([profile(v) for v in hull])
        # Smooth section transitions, including the open end of the sock.
        def neighbour(x, step, axis):
            return np.take(x, np.clip(np.arange(x.shape[axis])+step, 0, x.shape[axis]-1), axis)
        def blur(x, axis):
            return .5*x+.25*(neighbour(x, 1, axis)+neighbour(x, -1, axis))
        for _ in range(9):
            supports = np.maximum(supports, neighbour(supports, -1, 1)-.0035)
            supports = np.maximum(supports, neighbour(supports, 1, 1)-.004)
        supports = blur(supports, 1)
        radii = supports.copy()
        for angle in range(1, 9):
            c = np.cos(angle*2*np.pi/len(theta))
            for side in (angle, -angle):
                radii = np.minimum(radii, np.roll(supports, side, 2)/c)
        supports = blur(radii, 1)
        # Keep a little of the fold relief through the compression.
        u = np.arctan2(q[..., 1], q[..., 0])*len(theta)/(2*np.pi)
        v = np.clip((height(q)-levels[0])/.005, 0, len(levels)-1.01)
        a = np.floor(u).astype('i')
        b0 = v.astype('i')
        row = np.arange(len(frames))[:, None]
        def sample(ix):
            return (supports[row, ix, a]*(1-u+a)+supports[row, ix, (a+1) % len(theta)]*(u-a))
        radius = sample(b0)*(1-v+b0)+sample(b0+1)*(v-b0)
        d = norm(q[..., :2])[..., 0]
        # Extra ease at the heel when rolling sharply onto a toe.
        roll = sm(.80, .53, (z*m['M'][:, b, :3, 2]).sum(1))
        gap = radius+.0043-d+.0045*roll[:, None]*sm(-.01, .015, q[..., 1])
        change = .5*(np.sqrt(gap*gap+.000024)+gap)*sm(.286, .225, p[use, 2])
        # Relax the contact over adjacent quads and over several frames,
        # allowing nearby cloth to move with the shoe.
        edge = r['edges']
        i, j = np.searchsorted(np.flatnonzero(use), edge[use[edge].all(1)]).T
        a, b0 = np.r_[i, j], np.r_[j, i]
        inv = 1/np.maximum(1, np.bincount(a, minlength=change.shape[1]))
        def relax(x):
            return np.stack([np.bincount(a, weights=v[b0], minlength=len(inv)) for v in x])*inv
        change = np.maximum(change, blur(blur(change, 0), 0))
        for _ in range(4):
            change = np.maximum(change, relax(change))
        for _ in range(5):
            change = .26*change+.74*relax(change)
        change = .13*change+.87*blur(blur(blur(change, 0), 0), 0)
        q0 = ramp(q[..., 1])
        q[..., :2] += unit(q[..., :2])*change[..., None]
        q[..., 2] += q0-ramp(q[..., 1])
        print(k, sign, 'ankle ease, mm', np.percentile(change*1000,[50,95,99,100]))
        X[:, use] = q@axes.transpose(0, 2, 1)+ankle[:, None]
    clock('trouser breaks', k)


for k in (0, 1):
    dress_ankles(k)
