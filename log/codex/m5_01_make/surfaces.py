def footwear(k):
    # Sampled before the wardrobe swap. Do not change the contact or flex.
    previous = replace(names[k][4])
    m = previous.data.copy()
    tag = ['Follow | Blue flats', 'Lead | Two-tone flats'][k]
    o = obj(tag, m)
    m.name = tag
    mat = m.materials[0].copy()
    mat.name = ['Canvas and rubber', 'Ivory and charcoal'][k]
    g = mat.node_tree
    pr = g.nodes.get('Principled BSDF')
    m.materials[0] = mat
    # Mask brand marks with the surrounding material (corner-domain
    # mask on the shoes would have too few samples, do it at shader rate)

    def mask(x, y, w, h, hue, old, i):
        def create(kind, X, Y):
            nd = g.nodes.new('ShaderNode'+kind)
            nd.location = (X, Y)
            return nd
        py = -350-260*i
        tex = create('TexCoord', -1740, py)
        pos = create('VectorMath', -1520, py)
        pos.operation = 'SUBTRACT'
        link(g, pos, 0, tex, 'UV')
        pos.inputs[1].default_value = (x/680, 1-y/680, 0)
        mul = create('VectorMath', -1320, py)
        mul.operation = 'MULTIPLY'
        link(g, mul, 0, pos)
        mul.inputs[1].default_value = (680/w, 680/h, 1)
        length = create('VectorMath', -1120, py)
        length.operation = 'LENGTH'
        link(g, length, 0, mul)
        fade = create('MapRange', -885, py)
        link(g, fade, 0, length, 'Value')
        fade.inputs[1].default_value = .95
        fade.inputs[2].default_value = 1.33
        mix = create('MixRGB', -630+212*i, py+250*i)
        link(g, mix, 0, fade)
        mix.inputs[1].default_value = (*hue, 1)
        if k and i:
            # Wrap perforated vamp leather across the side inserts.
            scale = create('VectorMath', -1350, py-640)
            scale.operation = 'MULTIPLY'
            link(g, scale, 0, mul)
            scale.inputs[1].default_value = (.061, .034, 0)
            add = create('VectorMath', -1125, py-640)
            add.operation = 'ADD'
            link(g, add, 0, scale)
            add.inputs[1].default_value = (251/680, 1-523/680, 0)
            fill = create('TexImage', -891, py-640)
            fill.image = g.nodes.get('diffuseTexture').image
            link(g, fill, 'Vector', add)
            link(g, mix, 1, fill)
        link(g, mix, 2, old)
        return mix
    rgb = g.nodes.get('diffuseIntensity')
    rgb.location = (-920, 370)
    g.nodes.get('diffuseTexture').location = (-1310, 445)
    masks = [(333, 552, 22, 10, (.007, .02, .063)), (342, 285, 52, 16, (.59, .54, .43))]
    if k:
        masks = [(199, 129, 21, 28, (.011, .009, .012)), (198, 422, 64, 78,
                                                          (.565, .545, .556)), (463, 427, 73, 78, (.565, .545, .556))]
    for i, (x, y, w, h, c) in enumerate(masks):
        rgb = mask(x, y, w, h, c, rgb, i)
    link(g, pr, 'Base Color', rgb)
    pr.inputs['Roughness'].default_value = .62
    mat.diffuse_color = (.043, .068, .18, 1) if not k else (.59, .57, .54, 1)
    seq = np.load(tmp/f'motion{k}.npz')['shoes']
    assert len(m.vertices) == seq.shape[1]
    m.vertices.foreach_set('co', seq[0].ravel())
    # A direct, one-hot bake avoids even the sub-micron rounding of
    # Blender's floating-point absolute shape key clock on the feet.
    basis = o.shape_key_add(name="Basis", from_mix=False)
    basis.data.foreach_set("co", np.zeros(seq[0].size, dtype='f'))
    sk = m.shape_keys
    sk.name = tag + " • recorded"
    for f, xyz0 in zip(frames, seq):
        pose = o.shape_key_add(name=str(f), from_mix=False)
        pose.data.foreach_set("co", xyz0.ravel())
        for df in (-1, 0, 1):
            if F0 <= f+df <= F1:
                pose.value = float(df == 0)
                pose.keyframe_insert('value', frame=f+df)
    for curve in sk.animation_data.action.layers[0].strips[0].channelbag(sk.animation_data.action_slot).fcurves:
        for pt in curve.keyframe_points:
            pt.interpolation = 'LINEAR'
    clock(tag, 'baked soles')


for k in (0, 1):
    footwear(k)


def skin():
    for k, ns in enumerate(names):
        # Material-only adjustments on existing actors; no geometry edits.
        o = b.data.objects[ns[1]]
        for idx in [0, 2, 3, 5]:
            mat = o.data.materials[idx]
            g = mat.node_tree
            pr = g.nodes['Principled BSDF']
            pr.inputs['Roughness'].default_value = {0: .519, 2: .441, 3: .36, 5: .55}[idx]
            pr.inputs['Subsurface Weight'].default_value = .11 if idx != 3 else .034
            pr.inputs['Subsurface Scale'].default_value = .0031
            pr.inputs['Specular IOR Level'].default_value = .36
            color = g.nodes['diffuseIntensity']
            color.location = (-830, 310)
            tex = g.nodes['diffuseTexture']
            tex.location = (-1170, 300)
            ao = g.nodes.new('ShaderNodeAmbientOcclusion')
            ao.location = (-450, 412)
            ao.samples = 5
            ao.only_local = True
            ao.inputs['Distance'].default_value = .023
            link(g, ao, 'Color', color)
            mix = g.nodes.new('ShaderNodeMixRGB')
            mix.location = (-180, 430)
            mix.inputs[0].default_value = .37
            link(g, mix, 1, color)
            link(g, mix, 2, ao)
            link(g, pr, 'Base Color', mix)
            uv = g.nodes.new('ShaderNodeTexCoord')
            uv.location = (-1190, -135)
            pore = g.nodes.new('ShaderNodeTexNoise')
            pore.location = (-830, -100)
            pore.inputs['Scale'].default_value = 1190
            pore.inputs['Detail'].default_value = 2.5
            link(g, pore, 'Vector', uv, 'UV')
            bump = g.nodes.new('ShaderNodeBump')
            bump.location = (-420, -115)
            bump.inputs['Strength'].default_value = .26
            bump.inputs['Distance'].default_value = .00032
            link(g, bump, 'Height', pore)
            link(g, pr, 'Normal', bump)
        eye = b.data.objects[['Human.low-poly.154', 'Human.low-poly.163'][k]]
        pr = eye.data.materials[0].node_tree.nodes['Principled BSDF']
        pr.inputs['Roughness'].default_value = .21
        pr.inputs['Coat Weight'].default_value = .34
        pr.inputs['Coat Roughness'].default_value = .115


if os.environ.get('SKIN', '1') == '1':
    skin()
