def hairmat(k):
    ma, g, pr = shader(['Espresso • long', 'Soft black • coils'][k])
    info = g.nodes.new('ShaderNodeHairInfo')
    info.location = (-700, 150)
    ramp = g.nodes.new('ShaderNodeValToRGB')
    ramp.location = (-470, 180)
    r = ramp.color_ramp
    lo, hi = ((.012, .004, .002, 1), (.068, .025, .010, 1)) if not k else (
        (.003, .0017, .0013, 1), (.022, .0125, .0085, 1))
    r.elements[0].color = lo
    r.elements[1].color = hi
    r.interpolation = 'EASE'
    link(g, ramp, 0, info, 'Random')
    # Hold a colour family through each whole lock, while retaining strand variation.
    att = g.nodes.new('ShaderNodeAttribute')
    att.attribute_name = 'shade'
    att.location = (-750, 510)
    tint = g.nodes.new('ShaderNodeMixRGB')
    tint.location = (-180, 470)
    tint.blend_type = 'MULTIPLY'
    tint.inputs[0].default_value = 1
    link(g, tint, 1, ramp)
    link(g, tint, 2, att, 'Fac')
    link(g, pr, 'Base Color', tint)
    pr.inputs['Roughness'].default_value = .238 if not k else .281
    pr.inputs['IOR'].default_value = 1.48
    pr.inputs['Specular IOR Level'].default_value = .52 if not k else .585
    ma.diffuse_color = hi
    out = g.nodes.get('Material Output')
    out.target = 'EEVEE'
    hair = g.nodes.new('ShaderNodeBsdfHairPrincipled')
    hair.location = (10, 710)
    hair.model = 'CHIANG'
    hair.parametrization = 'COLOR'
    link(g, hair, 'Color', tint)
    hair.inputs['Roughness'].default_value = .31 if k else .265
    hair.inputs['Radial Roughness'].default_value = .46 if k else .37
    hair.inputs['Random Roughness'].default_value = .21
    out = g.nodes.new('ShaderNodeOutputMaterial')
    out.location = (420, 710)
    out.target = 'CYCLES'
    mix = g.nodes.new('ShaderNodeMixShader')
    mix.location = (300, 500)
    out.location = (550, 540)
    mix.inputs[0].default_value = .199 if k else .166
    link(g, mix, 1, pr)
    link(g, mix, 2, hair)
    link(g, out, 'Surface', mix)
    return ma


def strands(k, pos, rad):
    name = ['Follow | Loose lengths', 'Lead | Coils'][k]
    c = b.data.hair_curves.new(name)
    o = obj(name, c)
    c.add_curves([pos.shape[1]]*len(pos))
    c.position_data.foreach_set('vector', np.ascontiguousarray(pos, 'f').ravel())
    attr(c, 'radius', rad, 'FLOAT')
    c.set_types(type='CATMULL_ROM')
    size = 18 if k else 15
    R = np.random.default_rng(2531)
    col = R.random(len(pos)//size)
    shade = np.repeat(.31+2.06*col**2, size)
    attr(c, 'shade', shade, 'FLOAT', 'CURVE')
    c.materials.append(hairmat(k))
    replace(names[k][3])
    clock(name, pos.shape)
    return o


def coils():
    # trace scalp from head centre. Vary temple and nape line, taper behind ears
    R = np.random.default_rng(214)
    rest = np.load(tmp/'rest1.npz')
    skin = rest['skin']
    tr = rest['skintri']
    tr = tr[skin[tr, 2].min(1) > 1.50]
    tree = mathutils.bvhtree.BVHTree.FromPolygons(skin.tolist(), tr.tolist(), all_triangles=True)
    roots = []
    nr = []
    fall = []
    for d in unit(R.normal(size=(3690, 3))):
        if d[2] < -.78:
            continue
        C = np.array([0, -.049, 1.638])
        pos, no, i, dist = tree.ray_cast(C, d, .15)
        if pos is None:
            continue
        x, y, z = np.array(pos)*1000
        hairline = np.interp(y, [-160, -147, -136, -114, -107, -93, -76, -69, -56, -35, -22, -16, -8, 6, 22, 50], [
                             1673, 1678, 1682, 1673, 1658, 1649, 1608, 1618, 1635, 1640, 1632, 1611, 1576, 1563, 1556, 1551])
        hairline += 1.8*np.sin(.25*x+.18*y)+1.2*np.sin(x*.61)+R.normal()*2
        if z < hairline-4 or (y < 0 and z < 1640 and abs(x) < 57) or (y > -65 and y < -22 and z < 1636 and abs(x) > 75):
            continue
        roots.append(pos[:])
        nr.append(no[:])
        fall.append(z-hairline)
    p = np.array(roots)
    n = unit(.45*np.array(nr)+.55*unit((p-C)*[1.25, 1, 1]))
    # fill and taper zones
    edge = np.array(fall)[:, None]
    top = sm(1.619, 1.725, p[:, 2:3])
    density = sm(-6, 21, edge)
    scale = (.36+.64*density)*(.51+.49*top)
    N = len(p)
    B = 18
    T = 23
    def rnd(d=1, child=False): return R.random((N, B if child else 1, d))
    def tile(a): return a[:, None, :]
    sc = tile(scale)
    x = unit(np.cross(n, [0, 1, .22]))
    y = unit(np.cross(n, x))
    u = tile(x)
    v = tile(y)
    n = tile(n)
    # group flow, randomized tilt and wind
    D = np.array([.24, .48, -.52])+.48*(rnd(3)-.5)
    D = D-n*(D*n).sum(-1, keepdims=True)
    axis = unit(n+D+.55*(rnd(3)-.5))
    axis = unit(axis+.12*(rnd(3, True)-.5))
    a = unit(np.cross(axis, v))
    b = unit(np.cross(axis, a))
    ph = rnd()*6.283+.37*rnd(child=True)
    height = (.018+.023*rnd())*sc*(.885+.19*rnd(child=True))
    radius = (.0053+.0078*rnd())*sc*(.93+.18*rnd(child=True))
    rate = (.91+.86*rnd())*6.283*(.972+.055*rnd(child=True))
    roots = tile(p)-.0016*n+(.0091*(rnd(child=True)-.5))*u+(.0091*(rnd(child=True)-.5))*v
    t = np.linspace(0, 1, T)[None, None, :, None]
    def w(x): return x[:, :, None, :]
    theta = w(ph)+w(rate)*t+.29*np.sin(t*10+w(ph))
    radial = w(a)*np.sin(theta)+w(b)*np.cos(theta)
    pts = w(roots)+t*w(axis*height)+w(radius)*sm(0, .24, t)*radial
    pts += w(n)*np.sin(t*3)*.003*w(sc)
    # Gather small locks in the outside third and leave a few flyaways.
    centre = pts.mean(1, keepdims=True)
    pts += (centre-pts)*sm(.19, .81, t)*w(rnd(child=True) < .87)*.677
    pts += R.normal(size=pts.shape)*.000185
    rad = (.00015+.000071*rnd(child=True))*np.sqrt(sc)
    rad = w(rad)*(1-.92*sm(.6, 1, t))
    obj1 = strands(1, pts.reshape(-1, T, 3), rad)
    rigid(obj1, np.load(tmp/'motion1.npz')['M'][:, 5])


coils()


def lengths():
    R = np.random.default_rng(1291)
    guide = np.load(tmp/'long.npy')
    _, N, T, _ = guide.shape
    B = 15
    # Correlated root spread, then increasingly independent wisps. One
    # lower-density cohort breaks the contour over the ears and at the ends.
    def rnd(d=1): return R.random((N, B, 1, d))
    t = np.linspace(0, 1, T)[None, None, :, None]
    fly = (rnd() < .062)
    wind = rnd(3)*6.283
    fuzz = (.00085+.00145*rnd()+fly*.0090)*np.sin(wind+t*(7+10*rnd()))
    offset = (rnd(3)-.5)*(.0055-.002*t)+fuzz*(.62+1.2*t)
    offset += np.sin(wind*2+36*t)*(.00045+fly*.0008)
    offset += R.normal(size=offset.shape)*.000095
    offset[..., 2:3] += sm(.64, 1, t)*(.024*(rnd()-.5)+fly*rnd()*.027)
    offset[..., 1:2] *= 1.23
    offset = offset.astype('f')
    rad = (.000094+.000063*rnd())*(1-.95*sm(.61, 1, t))*(1-.34*fly)
    ix = np.arange(N*T, dtype='i').reshape(N, 1, T)
    ctr = mesh('Follow | Baked guides', guide[0].reshape(-1, 3))
    ctr.data.update()
    ctr.hide_render = True
    ctr.hide_select = True
    ctr.display_type = 'WIRE'
    animate(ctr, guide.reshape(len(frames), -1, 3))
    o = strands(0, (guide[0, :, None]+offset).reshape(-1, T, 3), rad)
    attr(o.data, 'lock', np.broadcast_to(ix, (N, B, T)), 'INT')
    attr(o.data, 'fiber', offset)
    g = b.data.node_groups.new('Carry fibers with baked guides', 'GeometryNodeTree')
    g.interface.new_socket(name='Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    g.interface.new_socket(name='Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')

    def node(name, x, y):
        nd = g.nodes.new(name)
        nd.location = (x, y)
        return nd
    src = node('NodeGroupInput', -390, 470)
    end = node('NodeGroupOutput', 500, 450)
    info = node('GeometryNodeObjectInfo', -650, 195)
    info.inputs['Object'].default_value = ctr
    pos = node('GeometryNodeInputPosition', -630, -50)
    ind = node('GeometryNodeInputNamedAttribute', -640, -190)
    ind.data_type = 'INT'
    ind.inputs['Name'].default_value = 'lock'
    samp = node('GeometryNodeSampleIndex', -360, 140)
    samp.data_type = 'FLOAT_VECTOR'
    samp.domain = 'POINT'
    link(g, samp, 'Geometry', info, 'Geometry')
    link(g, samp, 'Value', pos)
    link(g, samp, 'Index', ind, 'Attribute')
    dx = node('GeometryNodeInputNamedAttribute', -340, -100)
    dx.data_type = 'FLOAT_VECTOR'
    dx.inputs['Name'].default_value = 'fiber'
    plus = node('ShaderNodeVectorMath', -90, 110)
    plus.operation = 'ADD'
    link(g, plus, 0, samp, 'Value')
    link(g, plus, 1, dx, 'Attribute')
    setp = node('GeometryNodeSetPosition', 180, 445)
    link(g, setp, 'Geometry', src)
    link(g, setp, 'Position', plus)
    # Exact length for each child polyline. The combed section is pinned.
    # Distribute residual error down the loose part only. No simulation or
    # frame state is required to evaluate this node graph.
    count = N*B
    serial = np.arange(count*T).reshape(count,T)
    ref = (guide[0,:,None]+offset).reshape(count,T,3)
    anchor = 26
    attr(o.data, 'previous', np.maximum(serial-1,serial[:,:1]), 'INT')
    attr(o.data, 'at_nape', np.minimum(serial,serial[:,anchor:anchor+1]), 'INT')
    attr(o.data, 'free', (serial%T > anchor).astype('f'), 'FLOAT')
    attr(o.data, 'strand', serial//T, 'INT')
    attr(o.data, 'rest_arc', norm(np.diff(ref,axis=1)).sum(1), 'FLOAT', 'CURVE')

    def named(name, kind, x, y):
        nd=node('GeometryNodeInputNamedAttribute',x,y)
        nd.data_type=kind
        nd.inputs['Name'].default_value=name
        return nd
    def step(key,y):
        nd=node('GeometryNodeFieldAtIndex',470,y)
        nd.domain='POINT'
        nd.data_type='FLOAT_VECTOR'
        link(g,nd,'Value',pos)
        link(g,nd,'Index',named(key,'INT',260,y))
        diff=node('ShaderNodeVectorMath',670,y)
        diff.operation='SUBTRACT'
        link(g,diff,0,pos)
        link(g,diff,1,nd)
        return diff
    def accum(nd,socket,y):
        tot=node('GeometryNodeAccumulateField',1330,y)
        tot.data_type='FLOAT'
        tot.domain='POINT'
        link(g,tot,'Value',nd,socket)
        link(g,tot,'Group ID',sid)
        return tot
    sid=named('strand','INT',1080,-140)
    delta=step('previous',-30)
    arm=step('at_nape',-345)
    dist=node('ShaderNodeVectorMath',875,60)
    dist.operation='LENGTH'
    link(g,dist,0,delta)
    free=node('ShaderNodeMath',1100,88)
    free.operation='MULTIPLY'
    link(g,free,0,dist,'Value')
    link(g,free,1,named('free','FLOAT',870,-145))
    total=accum(dist,'Value',320)
    lower=accum(free,0,65)
    gap=node('ShaderNodeMath',1550,295)
    gap.operation='SUBTRACT'
    link(g,gap,0,named('rest_arc','FLOAT',1330,505))
    link(g,gap,1,total,'Total')
    scale=node('ShaderNodeMath',1750,110)
    scale.operation='DIVIDE'
    link(g,scale,0,gap)
    link(g,scale,1,lower,'Total')
    move=node('ShaderNodeVectorMath',1940,-115)
    move.operation='SCALE'
    link(g,move,0,arm)
    link(g,move,'Scale',scale)
    fix=node('GeometryNodeSetPosition',2160,490)
    link(g,fix,0,setp)
    link(g,fix,'Offset',move)
    end.location=(2380,490)
    link(g,end,0,fix)
    o.modifiers.new('Follow baked guides', 'NODES').node_group = g


lengths()
