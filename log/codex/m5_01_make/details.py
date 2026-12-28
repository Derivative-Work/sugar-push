from mathutils.bvhtree import BVHTree as BV
# Attach the small tailoring pieces to triangles of the actual moving fabric
# in barycentric coordinates. No constraints or handlers at playback.


class Surface:
    def __init__(self, k):
        self.k = k
        r = np.load(tmp/f'rest{k}.npz')
        self.p = r['p']
        self.n = r['n']
        self.seq = np.memmap(tmp/f'baked{k}', dtype='f', mode='r').reshape(len(frames), -1, 3)
        L = r['lp'].reshape(-1, 4)
        U = r['uv'].reshape(-1, 4, 2)
        self.tri = np.r_[L[:, [0, 1, 2]], L[:, [2, 3, 0]]]
        self.uv = np.r_[U[:, [0, 1, 2]], U[:, [2, 3, 0]]]
        self.tree = BV.FromPolygons(self.p.tolist(), self.tri.tolist(), all_triangles=True)
        self.r = r
        self.parts = []
        self.faces = []
        self.mids = []
        self.tex = []
        self.count = 0

    def project(self, org, dirs):
        loc = []
        ids = []
        for pt, d in zip(org, dirs):
            co, no, ix, dist = self.tree.ray_cast(pt, d)
            if ix == None:
                raise ValueError(('miss', pt, d))
            loc.append(co)
            ids.append(ix)
        tri = self.tri[ids]
        ref = self.p[tri].astype('d')
        A, B, C = ref.transpose(1, 0, 2)
        V = (B-A)
        W = (C-A)
        Z = np.cross(V, W)
        def fraction(x): return (x*Z).sum(1)/(Z*Z).sum(1)
        b = fraction(np.cross(np.array(loc)-A, W))
        c = fraction(np.cross(V, np.array(loc)-A))
        wei = np.stack([1-b-c, b, c], 1)
        loc = np.einsum('nij,ni->nj', self.uv[ids], wei)
        pos = self.seq[:, tri]
        P = np.einsum('tnij,ni->tnj', pos, wei)
        N = unit(np.cross(pos[:, :, 1]-pos[:, :, 0], pos[:, :, 2]-pos[:, :, 0]))
        return P, N, loc

    def append(self, P, F, material, tex=None):
        a = np.array(F)
        self.faces.append(a+self.count)
        self.mids.extend([material]*len(a))
        self.count += P.shape[1]
        self.parts.append(P)
        self.tex.append(tex if tex is not None else np.zeros((P.shape[1], 2)))

    def finish(self, name, mats):
        seq = np.concatenate(self.parts, axis=1).astype('f')
        m = b.data.meshes.new(name)
        m.from_pydata(seq[0].tolist(), [], np.concatenate(self.faces).tolist())
        o = obj(name, m)
        for ma in mats:
            m.materials.append(ma)
        m.polygons.foreach_set('material_index', np.array(self.mids, 'i'))
        m.polygons.foreach_set('use_smooth', np.ones(len(m.polygons), bool))
        uv = np.concatenate(self.tex)[np.concatenate(self.faces)].astype('f')
        m.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
        m.update()
        animate(o, seq)
        sub = o.modifiers.new('Soften needlework', 'SUBSURF')
        sub.levels = 1
        sub.render_levels = 1

    def turn(self, org, axis, radius, depth, mat, thread=False):
        p, n, _ = self.project([org], [axis])
        n = n[:, 0]
        p = p[:, 0]
        # Build tangents from a triangle edge for smooth twisting
        idx = self.tree.ray_cast(org, axis)[2]
        q = self.seq[:, self.tri[idx]]
        e = unit(q[:, 1]-q[:, 0])
        v = np.cross(n, e)
        a = np.arange(16)*np.pi/8
        rays = np.cos(a)[:, None]*e[:, None]+np.sin(a)[:, None]*v[:, None]
        path = [(.08, -.12), (.78, -.09), (.98, .07), (1, .76), (.91, 1),
                (.75, 1.04), (.66, .76), (.52, .68), (.04, .67)]
        if not thread:
            path = [(.06, -.15), (.95, -.09), (1, .4), (.78, .87), (.04, 1)]
        F = [[i, j, j+16, i+16] for i in range(16*(len(path)-1)) for j in [i//16*16+(i+1) % 16]]
        self.append(np.concatenate([p[:, None]+r*radius*rays+z*depth*n[:, None] for r, z in path], 1), F, mat)
        if thread:
            for a in [-1, 1]:
                centre = p+.68*depth*n+radius*.2*a*e
                T = np.linspace(-1, 1, 6)
                arch = centre[:, None]+.46*radius*T[:, None]*v[:, None]+.35*depth*(1-2*T*T)[:, None]*n[:, None]
                rays = radius*.103*np.stack([e, n, -e, -n], 1)
                Q = (arch[:, :, None]+rays[:, None]).reshape(len(p), -1, 3)
                F = [[i, j, j+4, i+4] for i in range(20) for j in [i//4*4+(i+1) % 4]]
                self.append(Q, F, mat+1)

    def band(self, O, D, n, m, d, mat=0):
        P, N, tex = self.project(O, D)
        # rounded double-layer flap
        nrm = N.reshape(len(P), n, m, 3)
        for axis in [1, 2]:
            A = np.roll(nrm, 1, axis=axis)
            B = np.roll(nrm, -1, axis=axis)
            if axis == 1:
                A[:, 0] = nrm[:, 0]
                B[:, -1] = nrm[:, -1]
            else:
                A[:, :, 0] = nrm[:, :, 0]
                B[:, :, -1] = nrm[:, :, -1]
            nrm = unit(.5*nrm+.25*(A+B))
        N = nrm.reshape(N.shape)
        if self.k:
            # Stiffer interlining than the body. Bridge the old pocket lip.
            sheet = P.reshape(len(P), n, m, 3).copy()
            for _ in range(5):
                sheet[:, 1:-1] = .28*(sheet[:, :-2]+sheet[:, 2:])+.44*sheet[:, 1:-1]
            P = sheet.reshape(P.shape)
        F = [[i, i+1, i+m+1, i+m] for i in range(m*(n-1)) if i % m < m-1]
        if (np.cross(P[0, 1]-P[0, 0], P[0, m]-P[0, 0])@N[0, 0]) < 0:
            F = [f[::-1] for f in F]
        E = set()
        for f in F:
            for a, b in zip(f, f[1:]+f[:1]):
                if (b, a) in E:
                    E.remove((b, a))
                else:
                    E.add((a, b))
        nm = n*m
        F = F+[[i+nm for i in f[::-1]] for f in F]+[[b, a, a+nm, b+nm] for a, b in sorted(E)]
        if self.k:
            tex = np.stack(np.meshgrid(np.linspace(.096, .182, m),
                           np.linspace(.695, .666, n)), -1).reshape(-1, 2)
        else:
            tex = np.stack(np.meshgrid(np.linspace(.533, .542, m),
                           np.linspace(.78, .736, n)), -1).reshape(-1, 2)
        self.append(np.concatenate([P+N*d, P+N*(d-.0024)], 1), F, mat, np.concatenate([tex, tex]))


def trim(k, dress):
    a = Surface(k)
    if k:
        for sign in [1, -1]:
            m, n = 30, 11
            u, v = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, n))
            u = u.ravel()
            v = v.ravel()
            theta = .435+.948*u+.024*v
            z = 1.010-.057*v-.009*u+.008*sm(.9, 1, abs(u*2-1))*sm(.67, 1, v)
            dirs = np.array([-sign*np.sin(theta), np.cos(theta), np.zeros_like(z)]).T
            org = np.array([z*0, z*0-.023, z]).T-dirs*.258
            a.band(org, dirs, n, m, (.0028+.0055*v+.0011*np.sin(5.6*u)*v)[:, None])
        a.finish('Lead | Hip pockets', [dress.data.materials[0]])
    else:
        for z, x in [(.98, -.004), (1.062, -.003), (1.135, -.001), (1.218, -.0005), (1.299, .009)]:
            a.turn([x, -.225, z], [0, 1, 0], .0059, .0032, 1, True)
        for sign, ix in [(1, 9), (-1, 13)]:
            sh, el, wr = a.r['j'][ix-2:ix+1]
            line = unit(wr-el)
            out = unit(np.cross(el-sh, line))*(-sign)
            perp = unit(np.cross(line, out))*sign
            axis = unit(.18*out-.98*perp)
            a.turn(wr-line*.015+axis*.072, -axis, .0056, .0031, 1, True)
            # topstitched strap over the dark leather belt, curved over belt edge
            for mid in [1.15, 2.53]:
                m, n = 7, 15
                u, v = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, n))
                u = u.ravel()
                v = v.ravel()
                theta = mid+.086*(u-.5)+.025*v
                h = np.interp(mid, [1.15, 2.53], [.933, .922])
                z = h-.064*v
                dirs = np.array([-sign*np.sin(theta), np.cos(theta), z*0]).T
                org = np.array([z*0, z*0-.022, z]).T-dirs*.245
                a.band(org, dirs, n, m, (.0018+.0028*np.sin(v*3.1415))[:, None])
            for ang, z in ([(1.63, .791), (1.24, .799)] if sign == 1 else [(1.70, .801), (1.28, .805)]):
                d = np.array([-sign*np.sin(ang), np.cos(ang), 0])
                a.turn(np.array([0, -.022, z])-.232*d, d, .0049, .0026, 3)
        ma, g, pr = shader('Smoked shell')
        pr.inputs['Base Color'].default_value = (.163, .169, .18, 1)
        pr.inputs['Roughness'].default_value = .285
        brass, g, pr = shader('Aged brass')
        pr.inputs['Base Color'].default_value = (.26, .145, .046, 1)
        pr.inputs['Roughness'].default_value = .4
        pr.inputs['Metallic'].default_value = .66
        thread, g, pr = shader('Navy thread')
        pr.inputs['Base Color'].default_value = (.019, .028, .057, 1)
        pr.inputs['Roughness'].default_value = .79
        a.finish('Follow | Buttons, loops & rivets', [dress.data.materials[1], ma, thread, brass])
