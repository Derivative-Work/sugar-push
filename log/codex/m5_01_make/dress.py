def fabric(k, src, kind):
    name = ['Indigo • brushed cotton', 'Five pocket denim',
            'Midnight • worsted', 'Poplin & silk', 'Horn', 'Cotton • buttons'][kind]
    ma, g, pr = shader(name)

    def node(name, x, y):
        nd = g.nodes.new('ShaderNode'+name)
        nd.location = x, y
        return nd

    def multiply(a, b, x, y):
        nd = node('MixRGB', x, y)
        nd.blend_type = 'MULTIPLY'
        nd.inputs[0].default_value = 1
        link(g, nd, 1, a)
        if type(b) == tuple:
            nd.inputs[2].default_value = (*b, 1)
        else:
            link(g, nd, 2, b)
        return nd

    def tex(i, x, y):
        nd = node('TexImage', x, y)
        nd.image = src.node_tree.nodes[i].image
        return nd
    ma.diffuse_color = [(.054, .097, .198, 1), (.083, .136, .22, 1), (.024, .028, .036, 1),
                        (.82, .84, .85, 1), (.021, .018, .016, 1), (.15, .16, .17, 1)][kind]
    pr.inputs['Roughness'].default_value = [.63, .7, .58, .56, .33, .32][kind]
    pr.inputs['Specular IOR Level'].default_value = [.28, .32, .27, .28, .48, .48][kind]
    if kind >= 4:
        pr.inputs['Base Color'].default_value = ma.diffuse_color
        return ma
    pr.inputs['Sheen Weight'].default_value = [.14, .17, .23, .09][kind]
    pr.inputs['Sheen Tint'].default_value = [
        (.14, .17, .235, 1), (.125, .145, .21, 1), (.108, .112, .135, 1), (.45, .49, .55, 1)][kind]
    pr.inputs['Sheen Roughness'].default_value = .46
    rgb = tex('diffuseTexture', -1540, 620)
    if k == 0:
        ao = tex('aomapTexture', -1540, 315)
        rgb = multiply(rgb, ao, -1180, 560)
        rgb.inputs[0].default_value = .81
        rgb = multiply(rgb, [(.52, .80, 1.38), (.61, .96, 1.5)][kind], -930, 580)
        normal = tex('normalmapTexture', -1540, -100)
        nm = node('NormalMap', -1170, -80)
        nm.inputs[0].default_value = .78
        link(g, nm, 'Color', normal)
    elif kind == 2:
        rgb = multiply(rgb, (.88, 1.06, 1.36), -1130, 640)
    elif kind == 3:
        rgb = multiply(rgb, (1., 1., 1.), -1130, 640)
    uv = node('TexCoord', -1160, -440)
    noise = node('TexNoise', -894, -342)
    link(g, noise, 'Vector', uv, 'UV')
    noise.inputs['Scale'].default_value = 458 if k else 532
    noise.inputs['Detail'].default_value = 2.8
    bump = node('Bump', -376, -270)
    bump.inputs['Strength'].default_value = .25
    bump.inputs['Distance'].default_value = .00058
    link(g, bump, 'Height', noise)
    if not k:
        link(g, bump, 'Normal', nm)
    link(g, pr, 'Normal', bump)
    ramp = node('ValToRGB', -656, -26)
    link(g, ramp, 0, noise)
    ramp.color_ramp.elements[0].color = (.51, .53, .54, 1)
    ramp.color_ramp.elements[1].color = (1.47, 1.47, 1.45, 1)
    rgb = multiply(rgb, ramp, -591, 564)
    if kind == 3:
        rgb.inputs[0].default_value = .24
    oc = node('AmbientOcclusion', -355, 535)
    oc.samples = 5
    oc.inputs['Distance'].default_value = .077
    link(g, oc, 'Color', rgb)
    link(g, pr, 'Base Color', oc)
    return ma


def dress(k):
    src = replace(names[k][2]).data.materials[0]
    r = np.load(tmp/f'rest{k}.npz')
    seq = np.memmap(tmp/f'baked{k}', mode='r', dtype='f').reshape(len(frames), -1, 3)
    lp, uv, ids = r['lp'], r['uv'], r['ids']
    o = mesh(['Follow | Cotton & denim', 'Lead | Worsted two-piece'][k], seq[0])
    m = o.data
    m.loops.add(len(lp))
    m.loops.foreach_set('vertex_index', lp)
    m.polygons.add(len(ids))
    m.polygons.foreach_set('loop_start', np.arange(0, len(lp), 4, dtype='i'))
    m.polygons.foreach_set('use_smooth', np.ones(len(ids), bool))
    m.update(calc_edges=True)
    uvs = m.uv_layers.new(name='UVMap')
    uvs.data.foreach_set('uv', uv.ravel())
    ix = (ids == 1).astype('i')
    if k:
        x, y, z = r['p'][lp.reshape(-1, 4)].mean(1).T
        u, v = uv.reshape(-1, 4, 2).mean(1).T
        ix = ((ids == 3) | ((u > .32) & (u < .39) & (abs(x) > .34))).astype('i')
        ix[(u < .325) & (v > .89)] = 2
        # Knot and blade down the poplin front, cut out on the original atlas
        h = (1-v)*768
        left = np.interp(h, [59, 70, 80, 107, 144], [308, 294, 291, 282, 276])
        right = np.interp(h, [59, 70, 80, 107, 144], [311, 316, 317, 305, 278])
        ix[(h > 59) & (h < 144) & (u*768 >= left-1.5) & (u*768 <= right+1.5)] = 3
    for j in ([0, 1] if not k else [2, 3, 4]):
        m.materials.append(fabric(k, src, j))
    if k:
        silk, g, pr = shader("Silk • four-in-hand")
        pr.inputs['Base Color'].default_value = (.018, .019, .043, 1)
        pr.inputs['Roughness'].default_value = .37
        m.materials.append(silk)
    m.polygons.foreach_set('material_index', ix)
    m.update()
    animate(o, seq)
    return o


exec((base/'details.py').read_text())
for who in (0, 1):
    trim(who, dress(who))
