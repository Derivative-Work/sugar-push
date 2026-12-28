from shared import *
# A fan of overlapping layers from a slightly offset part. Each lock has
# a section set against the skull, an arc over the shoulder and a free tail.
R = np.random.default_rng(785)
g, l, sig = np.meshgrid(np.arange(42), np.arange(9), [-1, 1])
N = g.size
def rand(*args): return R.random((N, *args))


u = (g.flatten()+.07+.86*rand())/42
l = (l.flatten()+rand())/9
sig = sig.flatten()
def pt(x, y, z): return np.array(np.broadcast_arrays(x*sig, y, z)).T*.001
def interp(x, *points): return np.interp(x, np.linspace(0, 1, len(points)), points)


def spline(cp, samples):
    q = np.array(cp)
    a = np.r_[q[:1]*2-q[1:2], q, q[-1:]*2-q[-2:-1]]
    j = samples.astype('i').clip(0, len(q)-2)
    r = (samples-j)[:, None, None]
    A, B, C, D = [a[j+i] for i in range(4)]
    return (B+.5*r*((C-A)+r*((2*A-5*B+4*C-D)+r*(-A+3*B-3*C+D)))).transpose(1, 0, 2)


def comb():
    yf = interp(u, -138, -104, -73, -48, -22, 4, 27)
    rooty = yf+4*(rand()-.5)
    xp = (6-11*u+1.7*np.sin(u*14))*sig+1+34*(1-l)**1.55
    # crown profile
    crown = np.interp(rooty, [-144, -134, -126, -116, -94, -65, -47, -23, 0, 10, 20, 25, 32],
                      [1560, 1580, 1590, 1600, 1610, 1615, 1616, 1610, 1600, 1590, 1580, 1570, 1542])
    fr = sm(.32, 0, u)
    a = pt(xp, rooty, crown-.0075*xp*xp-2)
    b = pt(xp*.56+24-15*u**3, yf+3-4*l+6*u+4*fr, crown+3+9*l-7*(1-l)**2+fr*4)
    c = pt(interp(u, 54, 68, 74, 70, 59, 34, 3)+l*(6-6*u**4), interp(u, -119, -92, -57, -25, 6,
           27, 50)-fr*7*l+7*l*u, interp(u, 1563, 1576, 1577, 1577, 1572, 1564, 1554)+14*l+fr*4)
    d = pt(interp(u, 73, 84, 87, 81, 65, 40, 3)+l*(9-9*u**4), interp(u, -
           98, -79, -41, -9, 23, 48, 63)-fr*l*10+14*l*u, 1519+9*l+3*fr+5*u)
    e = pt(interp(u, 85, 94, 94, 87, 69, 43, 3)+l*(12-10*u**3),
           interp(u, -68, -47, -14, 15, 40, 66, 80)-fr*l*10+25*l*u, 1465+6*l)
    shape = np.stack([a, b, c, d, e])
    shape += R.normal(size=shape.shape)*.00138
    return shape


# Free section response from horizontal acceleration at the nape. Vary the
# natural frequencies by layer. Integrate damped pendulum modes with a soft stop at
# the back. Preserve guide arc length when distributing the tip response.
m = np.load(tmp/'motion0.npz')
M = m['M']
j = m['j']
A = M[:, 3]
H = M[:, 5]


def dynamics():
    pivot = mat(H, [0, .036, 1.48])
    acc = np.gradient(np.gradient(pivot, axis=0), axis=0)*900
    b = np.zeros((N, 2))
    v = b*0
    swing = []
    w = (2*np.pi*(.74+.36*(1-l)+.16*rand()))[:, None]
    drag = w*(.48+.28*rand()[:, None])
    for i in range(len(M)):
        for _ in range(12):
            v += (-acc[i, :2]*1.04-b*w*w-drag*v)/360
            b += v/360
            # soft limit on forward swing
            back = A[i, :2, 1]
            q = (b@back)[:, None]+.034+l[:, None]*.04
            v -= np.minimum(q, 0)*back*1000/360
        swing.append((b@A[i, :2, :2]).copy())
    return np.stack(swing)


def solve():
    scalp = comb()
    dyn = dynamics()
    print('tip swing (m)', dyn.min((0, 1)), dyn.max((0, 1)))
    phase = rand()*6.28
    wisp = (rand() < .082)
    wispy = (sm(.062, 0, u)*sm(.56, .91, l)+.45*sm(.14, 0, u)*wisp)
    wave = 5*np.sin(31*u+l*4)+7*np.sin(70*u+3*l)
    arc = rand()-.5
    thickness = l*34+8*u+9+wave*.8
    loose = (7+rand()*7)+wisp*18
    xmid = interp(u, 115, 100, 72, 41, 0)+l*10*(1-u)+11*(rand()-.5)
    ymid = interp(u, 82, 92, 101, 102, 100)+thickness
    h = interp(u, 1025, 980, 961, 945, 937)+rand()*83-48+wisp*116-22*l+28*np.sin(u*20+2*l)+10*wave*.21
    tipx = arc*43+7+wave*1.7
    tipy = (rand()-.5)*45+28*wisp+wave*2
    sin = np.sin
    cos = np.cos
    start = np.linspace(0, 4, 19, endpoint=False)
    over = np.linspace(4, 7, 10, endpoint=False)
    arc0 = None
    seq = []
    for i in range(len(frames)):
        top = (scalp@H[i, :3, :3].T+H[i, :3, 3]-A[i, :3, 3])@A[i, :3, :3]
        lower = pt(xmid, ymid, 1318)
        turn = pt(interp(u, 120, 104, 77, 45, 0)+l*10*(1-u), interp(u, 55, 77, 88, 92, 96)+thickness, 1364)
        knot = pt(interp(u, 114, 103, 78, 49, 2)+l*11*(1-u), interp(u, -8, 42, 72, 83, 90)+thickness*.71, 1414)
        delta = top[-1]-scalp[-1]
        knot += .48*delta
        turn += .19*delta
        drift = .0035*np.sin(u*36+4*l)+.0018*np.cos(u*83+4*l)
        top[-1, :, 1] += drift-.028*wispy+.007-.004*u
        top[-2, :, 1] += .67*drift-.015*wispy
        top[-3, :, 1] += .51*drift
        top[-1, :, 2] += .012*np.sin(13*u+2*l)
        knot[:, 1] += .166*dyn[i, :, 1]+.001*wave-.043*wispy
        knot[:, 2] += .008*np.sin(13*u+2*l)
        turn[:, 1] += .104*dyn[i, :, 1]+.00051*wave-.015*wispy
        knot[:, 0] += .26*dyn[i, :, 0]
        turn[:, 0] += .25*dyn[i, :, 0]
        controls = list(top)+[knot, turn, lower]
        # ease the arc into the moving fall
        turn[:, :2] += .09*dyn[i]
        lower[:, :2] += .20*dyn[i]
        end = []
        for t in np.linspace(.05, 1, 20):
            x = xmid+t*tipx+loose*(sin(phase+5*t)-sin(phase))*t
            y = ymid+t*tipy+loose*(cos(phase+5*t)-cos(phase))*t
            free = pt(x, y, 1318+(h-1318)*t)
            free[:, :2] += (.20+t**1.3)*(.82*dyn[i]+.18*dyn[max(i-2, 0)])
            free[:, 1] += t**1.25*(.42*dyn[i, :, 1]+.21*dyn[max(i-3, 0), :, 1])+.001 * \
                sm(.9, 1, l)*t*(22+17*np.sin(17*u))
            # lengthwise clearance around the shoulder blades, waist and blouse
            boundary = interp(t, 92, 92, 83, 74, 72, 88, 116)+l*32-14*sm(.06, .14, abs(free[:, 0]))
            q = free[:, 1]-.001*boundary
            free[:, 1] += .5*(np.sqrt(q*q+.00009)-q)
            end.append(free)
        cp = controls+end
        q = spline(cp, np.r_[start, over, np.arange(7, len(cp))])
        # smooth the curvature transition over the shoulder without shifting roots
        weight = .225*sm(9, 21, np.arange(q.shape[1]))*sm(45, 28, np.arange(q.shape[1]))
        for _ in range(18):
            q[:, 1:-1] += (q[:, 2:]+q[:, :-2]-2*q[:, 1:-1])*weight[None, 1:-1, None]
        # uncombed strands that lift away at the temple
        loose_front = ((g.flatten() == 0) & (l > .75))
        lock = sm(8, 19, np.arange(q.shape[1]))*sm(29, 22, np.arange(q.shape[1]))
        drift = (.010+.25*l[loose_front]**6*.043-.13*dyn[i, loose_front, 1])
        q[loose_front, :, 1] -= (drift*np.where(sig[loose_front] < 0, 1, .28))[:, None]*lock
        q[loose_front, :, 0] += sig[loose_front, None]*.004*lock
        # remove changes in the arc over her shoulders by taking up slack at
        # the ends. Preserve lengths of the swinging spans.
        if arc0 is None:
            arc0 = norm(np.diff(q, axis=1))
        k = len(start)+len(over)
        slack = (norm(np.diff(q[:, :k+1], axis=1))-arc0[:, :k]).sum(1)
        dl = unit(np.diff(q[:, k:], axis=1))*arc0[:, k:]
        dl *= 1-slack[:, None, :]/arc0[:, k:].sum(1, keepdims=True)
        q[:, k+1:] = q[:, k:k+1]+np.cumsum(dl, axis=1)
        seq.append(q@A[i, :3, :3].T+A[i, :3, 3])
    seq = np.array(seq, dtype='f')
    arc = norm(np.diff(seq, axis=2)).sum(2)
    print('length & range', arc.min(), arc.max(), np.percentile(np.ptp(arc, 0), [50, 98, 100]))
    np.save(tmp/'long.npy', seq)
    print('max step', norm(np.diff(seq, axis=0)).max())
    clock('motion')


solve()
