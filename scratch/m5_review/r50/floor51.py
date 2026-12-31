# floor51.py: an old strip-maple dance floor (human interventions 124): narrow tongue-and-groove strips of random lengths along Y, laid tight and the seams filled, so a joint is a hairline of tone and not a dark gap;
# every strip its own tone and grain; the finish ambered and dark at the walls, worn pale and dull along the slots, scuffed, patched twice with newer boards; the surface a little uneven, strip by strip, so
# lamps break up in it. floor51(P, year): P = {"w": strip m, "len": mean m, "a","b": hex light and dark strip, "tone": spread, "seam": how much darker the hairline, "wear","gloss","uneven","patch"}
_F51 = {}


def floor51(P, Y):
    key = json.dumps(P, sort_keys=True)
    if key in _F51: return _F51[key]
    K = BR.K; m = bpy.data.materials.new("floor51"); m.use_nodes = True; m.node_tree.nodes.clear(); N = K.Nodes(m); L = N.link
    AG = P.get("age", 1.0)
    def ma(op, a, b=None, **k): return N.math(op, a, b, **k) if b is not None else N.math(op, a)
    out = N.n("ShaderNodeOutputMaterial"); b = N.n("ShaderNodeBsdfPrincipled"); geo = N.n("ShaderNodeNewGeometry"); pos = geo.outputs["Position"]; s = N.n("ShaderNodeSeparateXYZ", Vector=pos)
    # the strips: a row across X, boards of random length along Y (cells of a 1D Voronoi, its own stretch in every row)
    xr = ma("DIVIDE", s.outputs["X"], P["w"]); row = ma("FLOOR", xr); fx = ma("SUBTRACT", xr, row)
    wn = N.n("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "1D"; L(row, wn.inputs["W"])
    w = ma("ADD", ma("DIVIDE", s.outputs["Y"], P["len"]), ma("MULTIPLY", wn.outputs["Value"], 731.0))
    v1 = N.n("ShaderNodeTexVoronoi"); v1.voronoi_dimensions = "1D"; v1.feature = "F1"; L(w, v1.inputs["W"]); v1.inputs["Scale"].default_value = 1.0; v1.inputs["Randomness"].default_value = .75
    ve = N.n("ShaderNodeTexVoronoi"); ve.voronoi_dimensions = "1D"; ve.feature = "DISTANCE_TO_EDGE"; L(w, ve.inputs["W"]); ve.inputs["Scale"].default_value = 1.0; ve.inputs["Randomness"].default_value = .75
    idv = N.n("ShaderNodeCombineXYZ", X=v1.outputs["W"], Y=row); wb = N.n("ShaderNodeTexWhiteNoise"); wb.noise_dimensions = "3D"; L(idv.outputs[0], wb.inputs["Vector"]); rb = N.n("ShaderNodeSeparateColor"); L(wb.outputs["Color"], rb.inputs[0])
    r1, r2, r3 = rb.outputs[0], rb.outputs[1], rb.outputs[2]
    # hairlines: metres to the strip's long edge and to its end
    dx = ma("MULTIPLY", ma("SUBTRACT", .5, ma("ABSOLUTE", ma("SUBTRACT", fx, .5))), P["w"]); dy = ma("MULTIPLY", ve.outputs["Distance"], P["len"]); d = ma("MINIMUM", dx, dy)
    old = N.maprange(N.noise(pos, 1.1, 3.0, .6), .52, .74)                                      # (where the filler has gone grey or come out)
    seam = ma("MULTIPLY", N.maprange(d, .0011, .0002), ma("ADD", P["seam"], ma("MULTIPLY", old, P["seam"] * 1.6)), clamp=True)
    # the wood
    base = N.mix(K.lin(P["a"]), K.lin(P["b"]), ma("ADD", ma("MULTIPLY", r1, P["tone"]), .5 * (1 - P["tone"])))
    base = N.mix(base, K.lin("#5a2f16"), ma("MULTIPLY", N.maprange(r2, .86, 1.0), .5)); base = N.mix(base, K.lin("#c79a5e"), ma("MULTIPLY", N.maprange(r3, .88, 1.0), .45))
    gv = N.n("ShaderNodeCombineXYZ", X=ma("MULTIPLY", s.outputs["X"], 95.0), Y=ma("ADD", ma("MULTIPLY", s.outputs["Y"], 2.4), ma("MULTIPLY", r1, 57.0)), Z=ma("MULTIPLY", r2, 31.0))
    grain = N.maprange(N.noise(gv.outputs[0], 1.0, 5.0, .62, 1.2), .32, .72); base = N.mix(base, K.lin("#3d2010"), ma("MULTIPLY", grain, .30))
    fv = N.n("ShaderNodeCombineXYZ", X=ma("MULTIPLY", s.outputs["X"], 520.0), Y=ma("MULTIPLY", s.outputs["Y"], 9.0), Z=0.0); base = N.mix(base, K.lin("#2a150a"), ma("MULTIPLY", N.maprange(N.noise(fv.outputs[0], 1.0, 2.0, .5), .55, .8), .16))
    # sixty years of use: the slots worn, the edges dark with old finish, blotches, scuffs, two repairs
    dv = N.n("ShaderNodeVectorMath", op="MULTIPLY", in0=pos, in1=(1.0, .5, 0.0)); dl = N.n("ShaderNodeVectorMath", op="LENGTH", in0=dv.outputs[0]); mid = N.maprange(dl.outputs["Value"], 8.5, 1.5)
    lane = ma("MULTIPLY", N.maprange(N.noise(N.n("ShaderNodeVectorMath", op="MULTIPLY", in0=pos, in1=(1.0, .22, 1.0)).outputs[0], .75, 3.0, .55), .40, .66), mid)
    wear = ma("MULTIPLY", lane, P["wear"], clamp=True); blot = N.maprange(N.noise(pos, .55, 5.0, .62, .4), .35, .7)
    base = N.mix(base, K.lin("#2c160b"), ma("MULTIPLY", ma("SUBTRACT", 1.0, mid), .45)); base = N.mix(base, K.lin("#3a1e0f"), ma("MULTIPLY", blot, .28 * AG)); base = N.mix(base, K.lin("#b48a5c"), ma("MULTIPLY", wear, .42))
    sw = N.n("ShaderNodeVectorRotate", Vector=pos, Angle=.5); sw.rotation_type = "Z_AXIS"; mk = N.n("ShaderNodeVectorMath", op="MULTIPLY", in0=sw.outputs[0], in1=(26.0, 4.0, 1.0))
    marks = ma("MULTIPLY", N.maprange(N.noise(mk.outputs[0], 1.3, 3.0, .55, 2.6), .69 - .035 * (AG - 1), .74 - .02 * (AG - 1)), ma("MULTIPLY", mid, .5)); base = N.mix(base, K.lin("#150c08"), marks)
    # grey dirt walked into the grain, thickest where the finish has gone; single strips that took the stain or lost the finish; scratches in all directions
    grime = ma("MULTIPLY", N.maprange(N.noise(pos, 1.9, 6.0, .7, .6), .50, .78), ma("ADD", .35, ma("MULTIPLY", wear, .65))); base = N.mix(base, K.lin("#4a4038"), ma("MULTIPLY", ma("MULTIPLY", grime, ma("ADD", .4, ma("MULTIPLY", grain, .6))), .42 * AG, clamp=True))
    bare = ma("MULTIPLY", ma("GREATER_THAN", r2, 1 - .045 * AG), N.maprange(N.noise(pos, 3.0, 3.0, .6), .4, .62)); base = N.mix(base, K.lin("#a08a6c"), ma("MULTIPLY", bare, .20))
    scr = None
    for ang, sd in ((.35, 3.0), (1.25, 11.0), (2.3, 23.0)):
        q_ = N.n("ShaderNodeVectorRotate", Vector=pos, Angle=ang); q_.rotation_type = "Z_AXIS"; e_ = N.n("ShaderNodeVectorMath", op="MULTIPLY", in0=q_.outputs[0], in1=(330.0, 2.2, 1.0)); f_ = N.n("ShaderNodeVectorMath", op="ADD", in0=e_.outputs[0], in1=(sd, sd, sd))
        one = N.maprange(N.noise(f_.outputs[0], 1.0, 1.0, .5), .735, .775); scr = one if scr is None else ma("MAXIMUM", scr, one)
    scr = ma("MULTIPLY", scr, ma("ADD", .25, ma("MULTIPLY", mid, .75))); base = N.mix(base, K.lin("#c4a884"), ma("MULTIPLY", scr, .22 * AG))
    if P.get("patch"):
        for (x0, x1, y0, y1) in P["patch"]:
            q = ma("MULTIPLY", ma("MULTIPLY", ma("GREATER_THAN", row, x0 / P["w"]), ma("LESS_THAN", row, x1 / P["w"])), ma("MULTIPLY", ma("GREATER_THAN", ma("ADD", s.outputs["Y"], ma("MULTIPLY", wn.outputs["Value"], .5)), y0), ma("LESS_THAN", ma("ADD", s.outputs["Y"], ma("MULTIPLY", wn.outputs["Value"], .5)), y1)))
            base = N.mix(base, N.mix(K.lin("#a87442"), K.lin("#8c5a30"), r2), ma("MULTIPLY", q, .55))
    base = N.mix(base, K.lin("#1a0d06"), seam); L(base, b.inputs["Base Color"])
    # the finish: gloss that comes and goes, duller where it is worn, brushed; the surface uneven strip by strip
    ro = ma("ADD", P["gloss"], ma("MULTIPLY", wear, .26)); ro = ma("ADD", ro, ma("MULTIPLY", ma("SUBTRACT", N.noise(pos, 2.6, 5.0, .65), .5), .26)); ro = ma("ADD", ro, ma("MULTIPLY", ma("SUBTRACT", r3, .5), .09)); ro = ma("ADD", ro, ma("MULTIPLY", seam, .3)); ro = ma("ADD", ro, ma("MULTIPLY", marks, .25)); ro = ma("ADD", ro, ma("MULTIPLY", grime, .30 * AG)); ro = ma("ADD", ro, ma("MULTIPLY", bare, .3)); ro = ma("ADD", ro, ma("MULTIPLY", scr, .22), clamp=True); L(ro, b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = .5
    u = P["uneven"]; cup = ma("MULTIPLY", ma("POWER", ma("ABSOLUTE", ma("SUBTRACT", ma("MULTIPLY", fx, 2.0), 1.0)), 2.0), .00012 * u)
    tilt = ma("MULTIPLY", ma("MULTIPLY", ma("SUBTRACT", fx, .5), ma("SUBTRACT", r2, .5)), .00045 * u); tily = ma("MULTIPLY", ma("SUBTRACT", N.noise(N.n("ShaderNodeCombineXYZ", X=ma("MULTIPLY", row, 3.7), Y=ma("MULTIPLY", s.outputs["Y"], 1.6), Z=0.0).outputs[0], 1.0, 2.0, .5), .5), .0045 * u)
    big = ma("MULTIPLY", N.noise(pos, .8, 2.0, .5), .006 * u); fine = ma("MULTIPLY", N.noise(gv.outputs[0], 1.0, 3.0, .6), .00004)
    h = ma("ADD", ma("ADD", ma("ADD", cup, tilt), ma("ADD", tily, big)), ma("SUBTRACT", fine, ma("MULTIPLY", N.maprange(d, .0012, .0003), .00006)))
    bp = N.n("ShaderNodeBump", Strength=1.0, Distance=1.0, Height=h); L(bp.outputs[0], b.inputs["Normal"]); L(b.outputs[0], out.inputs["Surface"]); _F51[key] = m; return m
