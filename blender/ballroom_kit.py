"""Sugar Push: the ballroom's grey-box kit (M3): primitives, merged meshes, procedural "neglect" shaders, lights with
named groups (so a light state can be switched or keyed), cameras, render settings.

Copied, with changes, from two MIT sources:
- blender/ep/gb.py (this repo, vendored from All Systems Operational at 701009f): rng (same formula, so streams match
  gb.rng), lin, the flat material, box/cyl/plane primitives, Builder, look_rot, camera. Not imported, because gb.py
  reads config/look.json at import and this repo has none.
- ../all-systems-operational/blender/aso_kit.py at commit 701009f: area/point lights, world colour, compositor bloom,
  render settings, linked library people (person, facing).
Changes: everything is named with a "bal_" prefix and linked into one "ballroom" collection, so the set can be built
into a scene that holds other parts (the dancers); boxes are flat-shaded (gb.Builder shaded every face smooth); lights
and emissive materials register in light groups (config/ballroom.json "states").

Seeds: config/seeds.json main (41), through named streams rng(name), the gb.rng formula.
"""
import json
import math
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
SEEDS = json.loads((ROOT / "config" / "seeds.json").read_text())
WORLD = json.loads((ROOT / "config" / "world.json").read_text())
CFG = json.loads((ROOT / "config" / "ballroom.json").read_text())
PAL = CFG["palette"]
FIGS = ROOT / "assets" / "figures" / "figures.blend"
PRE = "bal_"

# per build: material cache, light-group registry, collections
_M = {}
REG = {"lights": [], "emit": [], "hide": [], "world": None}
COLL = {"root": None, "cur": None}


def reset_registry():
    _M.clear()
    REG["lights"].clear()
    REG["emit"].clear()
    REG["hide"].clear()
    REG["world"] = None
    REG.pop("laptop", None)


def rng(name):
    """gb.rng (blender/ep/gb.py): a numpy generator for one named random process, main seed plus a fixed offset."""
    return np.random.default_rng([SEEDS["main"], sum(ord(c) * (i + 1) for i, c in enumerate(name))])


def lin(hexstr):
    """gb.lin: sRGB hex to linear RGBA."""
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    h = PAL.get(hexstr, hexstr).lstrip("#")
    return (ch(int(h[0:2], 16)), ch(int(h[2:4], 16)), ch(int(h[4:6], 16)), 1.0)


def mix_hex(a, b, t):
    a, b = PAL.get(a, a).lstrip("#"), PAL.get(b, b).lstrip("#")
    ca = [int(a[i:i + 2], 16) for i in (0, 2, 4)]
    cb = [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(ca, cb))


# ---------------------------------------------------------------- collections

def collection(name, parent=None):
    c = bpy.data.collections.new(PRE + name)
    (parent or COLL["root"] or bpy.context.scene.collection).children.link(c)
    return c


def into(c):
    COLL["cur"] = c


def link(o, parent=None):
    (COLL["cur"] or COLL["root"] or bpy.context.scene.collection).objects.link(o)
    if parent is not None:
        o.parent = parent
    return o


# ---------------------------------------------------------------- materials

def _new_mat(name):
    m = bpy.data.materials.new(PRE + name)
    m.use_nodes = True
    return m


def mat(name, hexcol, rough=0.8, emit=0.0, metal=0.0, alpha=1.0, group=None, sheen=0.0, spec=0.5):
    """gb.mat: a flat principled material, cached by name. emit > 0 glows in its own colour; group registers the
    emission with a light group."""
    if name in _M:
        return _M[name]
    m = _new_mat(name)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(hexcol)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    if emit:
        b.inputs["Emission Color"].default_value = lin(hexcol)
        b.inputs["Emission Strength"].default_value = emit
        if group:
            REG["emit"].append((b.inputs["Emission Strength"], group, emit))
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "DITHERED"
    _M[name] = m
    return m


def emit_mat(name, hexcol, strength, group, base="#1a1612", rough=0.35):
    """A lamp or screen: dark base, emission in hexcol, registered with a light group."""
    if name in _M:
        return _M[name]
    m = _new_mat(name)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(base)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Emission Color"].default_value = lin(hexcol)
    b.inputs["Emission Strength"].default_value = strength
    REG["emit"].append((b.inputs["Emission Strength"], group, strength))
    _M[name] = m
    return m


class Nodes:
    """Small helper for writing node trees: n(type, **inputs) adds a node and sets or links its inputs."""

    def __init__(self, m):
        self.nt = m.node_tree
        self.nt.nodes.clear()

    def n(self, kind, *, op=None, **inp):
        nd = self.nt.nodes.new(kind)
        if op is not None:
            if hasattr(nd, "operation"):
                nd.operation = op
            elif hasattr(nd, "blend_type"):
                nd.blend_type = op
        for k, v in inp.items():
            key = k.replace("_", " ")
            idx = None
            if key.startswith("in") and key[2:].isdigit():
                idx = int(key[2:])
            sock = nd.inputs[idx] if idx is not None else nd.inputs[key]
            if isinstance(v, bpy.types.NodeSocket):
                self.nt.links.new(v, sock)
            else:
                sock.default_value = v
        return nd

    def link(self, a, b):
        self.nt.links.new(a, b)

    def mix(self, a, b, fac, blend="MIX"):
        nd = self.nt.nodes.new("ShaderNodeMix")
        nd.data_type = "RGBA"
        nd.blend_type = blend
        for idx, v in ((6, a), (7, b), (0, fac)):          # A_Color, B_Color, Factor_Float
            if isinstance(v, bpy.types.NodeSocket):
                self.nt.links.new(v, nd.inputs[idx])
            else:
                nd.inputs[idx].default_value = lin(v) if isinstance(v, str) else v
        return nd.outputs[2]                               # Result_Color

    def math(self, op, a, b=0.0, clamp=False):
        nd = self.nt.nodes.new("ShaderNodeMath")
        nd.operation = op
        nd.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if isinstance(v, bpy.types.NodeSocket):
                self.nt.links.new(v, nd.inputs[i])
            else:
                nd.inputs[i].default_value = v
        return nd.outputs[0]

    def maprange(self, v, a, b, c=0.0, d=1.0):
        nd = self.n("ShaderNodeMapRange", Value=v)
        nd.inputs[1].default_value, nd.inputs[2].default_value = a, b
        nd.inputs[3].default_value, nd.inputs[4].default_value = c, d
        return nd.outputs[0]

    def noise(self, vec, scale, detail=3.0, rough=0.55, dist=0.0):
        nd = self.n("ShaderNodeTexNoise", Vector=vec, Scale=scale, Detail=detail, Roughness=rough, Distortion=dist)
        return nd.outputs["Fac"]


def _pos(N, seed=0.0, stretch=(1, 1, 1)):
    geo = N.n("ShaderNodeNewGeometry")
    v = N.n("ShaderNodeVectorMath", op="MULTIPLY", in0=geo.outputs["Position"], in1=stretch)
    v = N.n("ShaderNodeVectorMath", op="ADD", in0=v.outputs[0], in1=(seed * 3.1, seed * 1.7, seed * 0.9))
    return v.outputs[0], geo


def paint_mat(name, base, faded, fade, stain, z_top=10.0, z_span=5.0, rough=0.85, seed=0.0, bump=0.06,
              stain_col="stain", scale=1.0):
    """Painted plaster, neglected: large faded blotches (fade 0..1), water stains (stain 0..1) in long vertical runs
    with darker tide lines, strongest toward z_top and fading over z_span below it; a slight plaster bump. All in
    world space, so walls built from many boxes read as one surface."""
    if name in _M:
        return _M[name]
    m = _new_mat(name)
    N = Nodes(m)
    out = N.n("ShaderNodeOutputMaterial")
    b = N.n("ShaderNodeBsdfPrincipled", Roughness=rough)
    b.inputs["Specular IOR Level"].default_value = 0.25
    p, geo = _pos(N, seed)
    f = N.noise(p, 0.16 * scale, 3.0, 0.55)
    ff = N.math("MULTIPLY", N.maprange(f, 0.42, 0.72), fade)
    col = N.mix(lin(base), lin(faded), ff)
    # stains: noise stretched along Z (runs), thresholded; tide line at the edge
    ps, _ = _pos(N, seed + 4.0, (1.0, 1.0, 0.22))
    s = N.noise(ps, 0.5 * scale, 6.0, 0.62, 0.3)
    thr = 0.72 - 0.24 * stain
    body = N.maprange(s, thr, thr + 0.06)
    lo = N.maprange(s, thr - 0.012, thr + 0.002)
    hi = N.maprange(s, thr + 0.006, thr + 0.02)
    band = N.math("SUBTRACT", lo, hi, clamp=True)
    sep = N.n("ShaderNodeSeparateXYZ", Vector=geo.outputs["Position"])
    hf = N.maprange(sep.outputs["Z"], z_top - z_span, z_top, 0.15, 1.0)
    k = min(1.0, stain * 1.4)
    body = N.math("MULTIPLY", N.math("MULTIPLY", body, hf), 0.72 * k)
    band = N.math("MULTIPLY", N.math("MULTIPLY", band, hf), 0.9 * k)
    col = N.mix(col, N.mix(col, lin(stain_col), 1.0, "MULTIPLY"), body)
    col = N.mix(col, lin(mix_hex(stain_col, "#1a120a", 0.5)), band)
    N.link(col, b.inputs["Base Color"])
    if bump:
        bn = N.noise(p, 9.0, 4.0, 0.6)
        bp = N.n("ShaderNodeBump", Strength=bump, Height=bn)
        N.link(bp.outputs[0], b.inputs["Normal"])
    N.link(b.outputs[0], out.inputs["Surface"])
    _M[name] = m
    return m


def floor_mat(name, Y):
    """The long wooden floor: planks along Y (1.6 m x 9 cm, staggered), each plank its own tone, grain, dark gaps;
    scuffs and wear strongest in the middle of the floor (the slots), more each year; gloss falls with the year."""
    if name in _M:
        return _M[name]
    m = _new_mat(name)
    N = Nodes(m)
    out = N.n("ShaderNodeOutputMaterial")
    b = N.n("ShaderNodeBsdfPrincipled")
    geo = N.n("ShaderNodeNewGeometry")
    sep = N.n("ShaderNodeSeparateXYZ", Vector=geo.outputs["Position"])
    swap = N.n("ShaderNodeCombineXYZ", X=sep.outputs["Y"], Y=sep.outputs["X"], Z=sep.outputs["Z"])
    br = N.n("ShaderNodeTexBrick", Vector=swap.outputs[0], Color1=lin("wood_a"), Color2=lin("wood_b"),
             Mortar=lin("wood_gap"), Scale=1.0, Mortar_Size=0.0035, Mortar_Smooth=0.2, Bias=0.0,
             Brick_Width=1.6, Row_Height=0.09)
    br.offset, br.squash_frequency = 0.37, 1
    grain_v = N.n("ShaderNodeVectorMath", op="MULTIPLY", in0=geo.outputs["Position"], in1=(70.0, 2.0, 1.0))
    grain = N.noise(grain_v.outputs[0], 1.0, 4.0, 0.6, 1.5)
    col = N.mix(br.outputs["Color"], lin("#2a1810"), N.math("MULTIPLY", N.maprange(grain, 0.35, 0.75), 0.35))
    # wear: lighter, rougher in the middle (distance from the floor's centre), patchy
    dxy = N.n("ShaderNodeVectorMath", op="MULTIPLY", in0=geo.outputs["Position"], in1=(1.0, 0.55, 0.0))
    dl = N.n("ShaderNodeVectorMath", op="LENGTH", in0=dxy.outputs[0])
    centre = N.maprange(dl.outputs["Value"], 8.0, 1.0)
    sc = N.noise(geo.outputs["Position"], 1.6, 5.0, 0.6)
    scuff = N.math("MULTIPLY", N.math("MULTIPLY", N.maprange(sc, 0.42, 0.68), centre), Y["floor_scuff"])
    marks_v = N.n("ShaderNodeVectorMath", op="MULTIPLY", in0=geo.outputs["Position"], in1=(14.0, 3.0, 1.0))
    marks = N.maprange(N.noise(marks_v.outputs[0], 2.0, 2.0, 0.5, 2.0), 0.66, 0.72)
    marks = N.math("MULTIPLY", N.math("MULTIPLY", marks, centre), 0.5 * Y["floor_scuff"])
    col = N.mix(col, lin("wood_scuff"), N.math("MULTIPLY", scuff, 0.55))
    col = N.mix(col, lin("#1a1210"), marks)
    N.link(col, b.inputs["Base Color"])
    rough = N.math("ADD", Y["floor_rough"], N.math("MULTIPLY", scuff, 0.45))
    rough = N.math("ADD", rough, N.math("MULTIPLY", br.outputs["Fac"], 0.4), clamp=True)
    N.link(rough, b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.5
    bp = N.n("ShaderNodeBump", Strength=0.25, Distance=0.002, Height=br.outputs["Fac"])
    N.link(bp.outputs[0], b.inputs["Normal"])
    N.link(b.outputs[0], out.inputs["Surface"])
    _M[name] = m
    return m


def carpet_mat(name, Y):
    """The surround's carpet: a small diamond pattern (two plums and a dot), worn lighter in patches."""
    if name in _M:
        return _M[name]
    m = _new_mat(name)
    N = Nodes(m)
    out = N.n("ShaderNodeOutputMaterial")
    b = N.n("ShaderNodeBsdfPrincipled", Roughness=0.97)
    b.inputs["Specular IOR Level"].default_value = 0.05
    b.inputs["Sheen Weight"].default_value = 0.04          # more read as white at grazing angles
    geo = N.n("ShaderNodeNewGeometry")
    rot = N.n("ShaderNodeVectorRotate", Vector=geo.outputs["Position"], Angle=math.pi / 4)
    rot.rotation_type = "Z_AXIS"
    ck = N.n("ShaderNodeTexChecker", Vector=rot.outputs[0], Color1=lin("carpet_a"), Color2=lin("carpet_b"), Scale=4.0)
    vo = N.n("ShaderNodeTexVoronoi", Vector=rot.outputs[0], Scale=5.65, Randomness=0.0)
    dot = N.maprange(vo.outputs["Distance"], 0.12, 0.06)
    col = N.mix(ck.outputs["Color"], lin("carpet_dot"), N.math("MULTIPLY", dot, 0.8))
    w = N.noise(geo.outputs["Position"], 0.7, 4.0, 0.6)
    wear = N.math("MULTIPLY", N.maprange(w, 0.5, 0.75), Y["carpet_wear"] * 0.6)
    col = N.mix(col, lin("#8a7a78"), wear)
    N.link(col, b.inputs["Base Color"])
    N.link(b.outputs[0], out.inputs["Surface"])
    _M[name] = m
    return m


def gilt_mat(name, Y, dust_top=True):
    """Gilded plaster, dulled: gold metal going brown and matte with the year (gilt_dull), grime in a noise mask,
    a fine relief bump, and dust on the upward faces (dust)."""
    if name in _M:
        return _M[name]
    m = _new_mat(name)
    N = Nodes(m)
    out = N.n("ShaderNodeOutputMaterial")
    b = N.n("ShaderNodeBsdfPrincipled")
    d = Y["gilt_dull"]
    p, geo = _pos(N, 2.0)
    base = lin(mix_hex("gilt", "gilt_dull", d))
    g = N.noise(p, 2.5, 5.0, 0.6)
    grime = N.math("MULTIPLY", N.maprange(g, 0.4, 0.7), 0.35 + 0.5 * d)
    col = N.mix(base, lin("grime"), grime)
    ao = N.n("ShaderNodeAmbientOcclusion", Distance=0.25)
    aof = N.math("ADD", N.math("MULTIPLY", ao.outputs["AO"], 0.7), 0.3)
    col = N.mix(col, aof, 1.0, "MULTIPLY")
    metal = N.math("SUBTRACT", 0.62 - 0.35 * d, N.math("MULTIPLY", grime, 0.4))     # gold paint on plaster, not metal
    rough = N.math("ADD", 0.4 + 0.3 * d, N.math("MULTIPLY", grime, 0.3))
    if dust_top and Y["dust"] > 0:
        nz = N.n("ShaderNodeSeparateXYZ", Vector=geo.outputs["Normal"])
        up = N.maprange(nz.outputs["Z"], 0.5, 0.95)
        dn = N.maprange(N.noise(p, 30.0, 2.0), 0.3, 0.6)
        dm = N.math("MULTIPLY", N.math("MULTIPLY", up, dn), 0.9 * Y["dust"])
        col = N.mix(col, lin("dust"), dm)
        metal = N.math("MULTIPLY", metal, N.math("SUBTRACT", 1.0, dm))
        rough = N.math("ADD", rough, dm)
    N.link(col, b.inputs["Base Color"])
    N.link(metal, b.inputs["Metallic"])
    N.link(rough, b.inputs["Roughness"])
    h = N.math("ADD", N.noise(p, 14.0, 6.0, 0.65), N.math("MULTIPLY", N.n("ShaderNodeTexVoronoi", Vector=p, Scale=9.0).outputs["Distance"], 0.6))
    bp = N.n("ShaderNodeBump", Strength=0.55, Distance=0.02, Height=h)
    N.link(bp.outputs[0], b.inputs["Normal"])
    N.link(b.outputs[0], out.inputs["Surface"])
    _M[name] = m
    return m


def fabric_mat(name, base, faded, fade, dust=0.0, sheen=0.5, rough=0.9, seed=0.0, dust_hex="dust", dust_up=(0.25, 0.85)):
    """Velvet or wool: sheen, faded in blotches toward faded (fade), dust on upward faces (dust: coat shoulders,
    drape tops, tablecloths)."""
    if name in _M:
        return _M[name]
    m = _new_mat(name)
    N = Nodes(m)
    out = N.n("ShaderNodeOutputMaterial")
    b = N.n("ShaderNodeBsdfPrincipled", Roughness=rough)
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Sheen Roughness"].default_value = 0.4
    b.inputs["Specular IOR Level"].default_value = 0.2
    p, geo = _pos(N, seed)
    f = N.math("MULTIPLY", N.maprange(N.noise(p, 0.6, 3.0), 0.45, 0.75), fade)
    col = N.mix(lin(base), lin(faded), f)
    if dust > 0:
        nz = N.n("ShaderNodeSeparateXYZ", Vector=geo.outputs["Normal"])
        up = N.maprange(nz.outputs["Z"], *dust_up)
        dn = N.maprange(N.noise(p, 40.0, 3.0, 0.7), 0.25 - 0.2 * max(0.0, dust - 1.0), 0.6 - 0.25 * max(0.0, dust - 1.0))
        dm = N.math("MULTIPLY", N.math("MULTIPLY", up, dn), min(1.0, dust))
        col = N.mix(col, lin(dust_hex), dm)
    N.link(col, b.inputs["Base Color"])
    N.link(b.outputs[0], out.inputs["Surface"])
    _M[name] = m
    return m


def glass_mat(name, fog=0.0, sill=1.0, tint="#0c1014", alpha=0.07, seed=0.0, glow=None, glow_k=0.35):
    """Window glass: mostly clear (alpha), reflective; fog (0..1) condenses toward the bottom of the pane in a noisy
    mask (S2.6, "a fogged hall window"); glow (hex) makes the fog scatter the street's light a little (registered with
    the "street" light group). The object should not cast shadows (light passes)."""
    if name in _M:
        return _M[name]
    m = _new_mat(name)
    N = Nodes(m)
    out = N.n("ShaderNodeOutputMaterial")
    b = N.n("ShaderNodeBsdfPrincipled", Roughness=0.03)
    b.inputs["Specular IOR Level"].default_value = 0.6
    p, geo = _pos(N, seed)
    if fog:
        sep = N.n("ShaderNodeSeparateXYZ", Vector=geo.outputs["Position"])
        h = N.maprange(sep.outputs["Z"], sill + 0.85, sill + 0.1, 0.0, 1.0)
        h = N.math("POWER", h, 0.7)
        nn = N.maprange(N.noise(p, 3.5, 3.0, 0.55), 0.3, 0.55)
        fm = N.math("MULTIPLY", N.math("MULTIPLY", h, nn), fog)
        a = N.math("ADD", alpha, N.math("MULTIPLY", fm, 0.55))
        N.link(a, b.inputs["Alpha"])
        N.link(N.mix(lin(tint), lin("#b8bcc0"), fm), b.inputs["Base Color"])
        N.link(N.math("ADD", 0.03, N.math("MULTIPLY", fm, 0.5)), b.inputs["Roughness"])
        if glow:
            gk = N.math("MULTIPLY", fm, glow_k)
            b.inputs["Emission Color"].default_value = lin(glow)
            N.link(gk, b.inputs["Emission Strength"])
            REG["emit"].append((gk.node.inputs[1], "street", glow_k))
    else:
        b.inputs["Alpha"].default_value = alpha
        b.inputs["Base Color"].default_value = lin(tint)
    m.surface_render_method = "DITHERED"
    N.link(b.outputs[0], out.inputs["Surface"])
    _M[name] = m
    return m


def brick_mat(name, base="brick", mortar="brick_mortar", scale=1.0, rough=0.9):
    """Brick facade (across the street, the alley wall), world space, on walls facing X."""
    if name in _M:
        return _M[name]
    m = _new_mat(name)
    N = Nodes(m)
    out = N.n("ShaderNodeOutputMaterial")
    b = N.n("ShaderNodeBsdfPrincipled", Roughness=rough)
    geo = N.n("ShaderNodeNewGeometry")
    sep = N.n("ShaderNodeSeparateXYZ", Vector=geo.outputs["Position"])
    v = N.n("ShaderNodeCombineXYZ", X=sep.outputs["Y"], Y=sep.outputs["Z"], Z=sep.outputs["X"])
    br = N.n("ShaderNodeTexBrick", Vector=v.outputs[0], Color1=lin(base), Color2=lin(mix_hex(base, "#2a1a14", 0.35)),
             Mortar=lin(mortar), Scale=scale, Mortar_Size=0.012, Brick_Width=0.23, Row_Height=0.075)
    N.link(br.outputs["Color"], b.inputs["Base Color"])
    N.link(b.outputs[0], out.inputs["Surface"])
    _M[name] = m
    return m


def gradient_emit(name, stops, strength, group, axis="Z"):
    """gb.gradient_mat, extended: an emissive gradient over the object's generated coordinate (a lit window's
    interior, the night sky), registered with a light group."""
    if name in _M:
        return _M[name]
    m = _new_mat(name)
    N = Nodes(m)
    out = N.n("ShaderNodeOutputMaterial")
    em = N.n("ShaderNodeEmission", Strength=strength)
    tc = N.n("ShaderNodeTexCoord")
    sep = N.n("ShaderNodeSeparateXYZ", Vector=tc.outputs["Generated"])
    ramp = N.n("ShaderNodeValToRGB", Fac=sep.outputs[axis])
    els = ramp.color_ramp.elements
    for i, (pp, c) in enumerate(stops):
        e = els[i] if i < 2 else els.new(pp)
        e.position, e.color = pp, lin(c)
    N.link(ramp.outputs["Color"], em.inputs["Color"])
    N.link(em.outputs[0], out.inputs["Surface"])
    if group:
        REG["emit"].append((em.inputs["Strength"], group, strength))
    _M[name] = m
    return m


def image_mat(name, path, strength=0.4, rough=0.7):
    """aso_kit.image_mat ("lit" mode): a printed card that still reads in a dim room (diffuse plus a little glow)."""
    m = _new_mat(name)
    N = Nodes(m)
    out = N.n("ShaderNodeOutputMaterial")
    img = N.n("ShaderNodeTexImage")
    img.image = bpy.data.images.load(str(path), check_existing=True)
    img.interpolation = "Cubic"
    b = N.n("ShaderNodeBsdfPrincipled", Roughness=rough)
    N.link(img.outputs["Color"], b.inputs["Base Color"])
    N.link(img.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = strength
    N.link(img.outputs["Alpha"], b.inputs["Alpha"])
    m.surface_render_method = "DITHERED"
    N.link(b.outputs[0], out.inputs["Surface"])
    return m


# ---------------------------------------------------------------- objects

def mesh_obj(name, me, loc=(0, 0, 0), rot_z=0.0, parent=None):
    o = link(bpy.data.objects.new(PRE + name, me), parent)
    o.location, o.rotation_euler.z = loc, rot_z
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = link(bpy.data.objects.new(PRE + name, None), parent)
    o.location = loc
    return o


class B:
    """gb.Builder, with flat boxes, oriented cylinders, balls, rods, prisms (extruded 2D outlines) and strips; one
    bmesh, faces tagged with a material index; obj() makes one object."""

    # Primitives are added vertex by vertex from cached unit shapes: bmesh.ops.create_uvsphere and create_cone slow
    # down as the bmesh grows (75 ms a sphere on the frieze's mesh), the cached path does not.
    _UNIT = {}

    def __init__(self, mats):
        self.bm = bmesh.new()
        self.mats = list(mats)

    def _add(self, verts, faces, M, mi, smooth):
        new = self.bm.verts.new
        vs = [new(M @ Vector(v)) for v in verts]
        fnew = self.bm.faces.new
        for f in faces:
            fc = fnew([vs[i] for i in f])
            fc.material_index = mi
            fc.smooth = smooth

    _BOX_V = [(-.5, -.5, -.5), (.5, -.5, -.5), (.5, .5, -.5), (-.5, .5, -.5),
              (-.5, -.5, .5), (.5, -.5, .5), (.5, .5, .5), (-.5, .5, .5)]
    _BOX_F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]

    def box(self, c, size, mi=0, rot=(0, 0, 0)):
        R = Matrix.Rotation(rot[2], 3, "Z") @ Matrix.Rotation(rot[1], 3, "Y") @ Matrix.Rotation(rot[0], 3, "X")
        M = Matrix.Translation(c) @ Matrix.LocRotScale(None, R, size)
        self._add(self._BOX_V, self._BOX_F, M, mi, False)

    @classmethod
    def _sphere(cls, u, v):
        key = ("s", u, v)
        if key not in cls._UNIT:
            vs = [(0.0, 0.0, 1.0)]
            for i in range(1, v):
                th = math.pi * i / v
                for j in range(u):
                    ph = 2 * math.pi * j / u
                    vs.append((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
            vs.append((0.0, 0.0, -1.0))
            fs = [(0, 1 + j, 1 + (j + 1) % u) for j in range(u)]
            for i in range(v - 2):
                for j in range(u):
                    a, b_ = 1 + i * u + j, 1 + i * u + (j + 1) % u
                    fs.append((a, a + u, b_ + u, b_))
            last, base = len(vs) - 1, 1 + (v - 2) * u
            fs += [(last, base + (j + 1) % u, base + j) for j in range(u)]
            cls._UNIT[key] = (vs, fs)
        return cls._UNIT[key]

    def cyl(self, c, r, h, mi=0, axis=(0, 0, 1), r2=None, segs=16, scale=(1, 1, 1), caps=True, smooth=True):
        r2 = r if r2 is None else r2
        ang = [2 * math.pi * k / segs for k in range(segs)]
        vs = [(r * math.cos(a), r * math.sin(a), -h / 2) for a in ang] + [(r2 * math.cos(a), r2 * math.sin(a), h / 2) for a in ang]
        fs = [(k, (k + 1) % segs, segs + (k + 1) % segs, segs + k) for k in range(segs)]
        if caps:
            fs += [tuple(range(segs - 1, -1, -1)), tuple(range(segs, 2 * segs))]
        rot = Vector((0, 0, 1)).rotation_difference(Vector(axis).normalized()).to_matrix().to_4x4()
        M = Matrix.Translation(c) @ rot @ Matrix.Diagonal((*scale, 1.0))
        self._add(vs, fs, M, mi, smooth)

    def ball(self, c, r, mi=0, scale=(1, 1, 1), segs=(12, 8)):
        vs, fs = self._sphere(*segs)
        self._add(vs, fs, Matrix.LocRotScale(c, None, [r * s for s in scale]), mi, True)

    def rod(self, a, b, r, mi=0, segs=8):
        a, b = Vector(a), Vector(b)
        if (b - a).length < 1e-6:
            return
        self.cyl((a + b) / 2, r, (b - a).length, mi, axis=b - a, segs=segs)

    def prism(self, pts, origin, u, v, n, depth, mi=0):
        """A 2D outline pts [(a, b)] in the plane origin + a*u + b*v, extruded depth along n."""
        o, u, v, n = Vector(origin), Vector(u), Vector(v), Vector(n)
        f0 = [self.bm.verts.new(o + u * a + v * b) for a, b in pts]
        f1 = [self.bm.verts.new(o + u * a + v * b + n * depth) for a, b in pts]
        faces = [self.bm.faces.new(list(reversed(f0))), self.bm.faces.new(f1)]
        k = len(pts)
        for i in range(k):
            faces.append(self.bm.faces.new((f0[i], f0[(i + 1) % k], f1[(i + 1) % k], f1[i])))
        for f in faces:
            f.material_index = mi
            f.smooth = False
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        return faces

    def quad(self, pts, mi=0, smooth=False):
        f = self.bm.faces.new([self.bm.verts.new(p) for p in pts])
        f.material_index, f.smooth = mi, smooth
        return f

    def grid(self, rows, mi=0, smooth=True):
        """A surface from rows of points (each row the same length): drapes, the coat."""
        vs = [[self.bm.verts.new(p) for p in row] for row in rows]
        for i in range(len(vs) - 1):
            for j in range(len(vs[i]) - 1):
                f = self.bm.faces.new((vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]))
                f.material_index, f.smooth = mi, smooth
        return vs

    def to_mesh(self, name):
        me = bpy.data.meshes.new(PRE + name)
        self.bm.normal_update()
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        return me

    def obj(self, name, loc=(0, 0, 0), rot_z=0.0, parent=None):
        return mesh_obj(name, self.to_mesh(name), loc, rot_z, parent)


def box(name, center, size, m, rot_z=0.0, parent=None):
    b = B([m])
    b.box((0, 0, 0), size)
    return b.obj(name, center, rot_z, parent)


def plane(name, center, size, m, facing="-Y", parent=None):
    """gb.plane: a rectangle (width, height) facing an axis direction, UV 0..1 upright for a viewer in front."""
    w, h = size[0] / 2, size[1] / 2
    v = {"-Y": [(-w, 0, -h), (w, 0, -h), (w, 0, h), (-w, 0, h)],
         "+Y": [(w, 0, -h), (-w, 0, -h), (-w, 0, h), (w, 0, h)],
         "+X": [(0, -w, -h), (0, w, -h), (0, w, h), (0, -w, h)],
         "-X": [(0, w, -h), (0, -w, -h), (0, -w, h), (0, w, h)],
         "+Z": [(-w, -h, 0), (w, -h, 0), (w, h, 0), (-w, h, 0)],
         "-Z": [(-w, h, 0), (w, h, 0), (w, -h, 0), (-w, -h, 0)]}[facing]
    me = bpy.data.meshes.new(PRE + name)
    me.from_pydata(v, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = c
    me.materials.append(m)
    return mesh_obj(name, me, center, 0.0, parent)


FACING_ROT = {"-Y": (math.pi / 2, 0, 0), "+Y": (math.pi / 2, 0, math.pi), "+X": (math.pi / 2, 0, math.pi / 2),
              "-X": (math.pi / 2, 0, -math.pi / 2)}


def text(name, body, loc, size, m, facing="-Y", align="CENTER", extrude=0.0, parent=None, font=None):
    """A text object (Blender's built-in font unless font is given), standing upright, readable from the side it
    faces."""
    cu = bpy.data.curves.new(PRE + name, "FONT")
    cu.body = body
    cu.size = size
    cu.align_x, cu.align_y = align, "CENTER"
    cu.extrude = extrude
    if font:
        cu.font = font
    cu.materials.append(m)
    o = link(bpy.data.objects.new(PRE + name, cu), parent)
    o.location = loc
    o.rotation_euler = FACING_ROT[facing]
    return o


def no_probe(o):
    for k in ("hide_probe_volume", "hide_probe_sphere", "hide_probe_plane"):
        setattr(o, k, True)
    o.visible_shadow = False
    return o


# ---------------------------------------------------------------- lights (aso_kit.point/area/sun, plus groups)

def _light(name, kind, loc, energy, color, group, shadow, cutoff, volume=1.0):
    ld = bpy.data.lights.new(PRE + name, kind)
    ld.energy, ld.color = energy, lin(color)[:3]
    ld.use_shadow = shadow
    ld.volume_factor = volume
    if cutoff:
        ld.use_custom_distance, ld.cutoff_distance = True, cutoff
    o = link(bpy.data.objects.new(PRE + name, ld))
    o.location = loc
    REG["lights"].append((o, group, energy))
    return o


def point(name, loc, energy, color, group="hall", radius=0.05, shadow=False, cutoff=0.0, volume=1.0):
    o = _light(name, "POINT", loc, energy, color, group, shadow, cutoff, volume)
    o.data.shadow_soft_size = radius
    return o


def area(name, loc, target, energy, size, color, group="hall", size_y=None, shadow=True, cutoff=0.0, spec=1.0,
         volume=1.0):
    o = _light(name, "AREA", loc, energy, color, group, shadow, cutoff, volume)
    o.data.shape = "RECTANGLE" if size_y else "SQUARE"
    o.data.size = size
    if size_y:
        o.data.size_y = size_y
    o.data.specular_factor = spec
    o.rotation_euler = look_rot(loc, target)
    return o


def spot(name, loc, target, energy, color, angle_deg, group="hall", blend=0.4, radius=0.1, shadow=True, cutoff=0.0,
         volume=1.0):
    o = _light(name, "SPOT", loc, energy, color, group, shadow, cutoff, volume)
    o.data.spot_size = math.radians(angle_deg)
    o.data.spot_blend = blend
    o.data.shadow_soft_size = radius
    o.rotation_euler = look_rot(loc, target)
    return o


def world(hexcol, strength):
    """aso_kit.world: the world colour (the hall's faint ambient), registered for state switching."""
    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new(PRE + "world")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = lin(hexcol)
    bg.inputs["Strength"].default_value = strength
    REG["world"] = (bg.inputs["Strength"], strength)
    return w


def bloom(threshold=2.0, size=0.35, strength=0.25):
    """aso_kit.bloom: compositor glare (Blender 5 node-group compositor) so bulbs and lit signs glow."""
    sc = bpy.context.scene
    nt = bpy.data.node_groups.new(PRE + "comp", "CompositorNodeTree")
    sc.compositing_node_group = nt
    rl = nt.nodes.new("CompositorNodeRLayers")
    g = nt.nodes.new("CompositorNodeGlare")
    g.inputs["Type"].default_value = "Bloom"
    g.inputs["Threshold"].default_value = threshold
    g.inputs["Size"].default_value = size
    g.inputs["Strength"].default_value = strength
    nt.links.new(rl.outputs["Image"], g.inputs["Image"])
    nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    out = nt.nodes.new("NodeGroupOutput")
    nt.links.new(g.outputs["Image"], out.inputs[0])


def render_settings(size=(960, 540), samples=32, exposure=0.0, haze=True):
    """aso_kit.render_settings, with this set's colour management (config/ballroom.json look) and 30 fps."""
    sc = bpy.context.scene
    L = CFG["look"]
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    sc.render.fps = WORLD["fps"]
    ee = sc.eevee
    ee.taa_render_samples = samples
    ee.use_shadows = True
    ee.shadow_pool_size = "1024"
    ee.use_raytracing = True
    ee.fast_gi_method = "GLOBAL_ILLUMINATION"
    ee.use_volumetric_shadows = False
    ee.volumetric_tile_size = "8"
    ee.volumetric_samples = 32
    ee.volumetric_end = 60.0
    sc.view_settings.view_transform = L["view_transform"]
    sc.view_settings.look = L["look"]
    sc.view_settings.exposure = L["exposure"] + exposure
    sc.render.image_settings.file_format = "PNG"
    sc.render.film_transparent = False


# ---------------------------------------------------------------- cameras (gb.look_rot, gb.camera)

def look_rot(loc, target):
    return (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def camera(name, loc, target=None, lens=35.0, rot_deg=None):
    cd = bpy.data.cameras.new("cam_" + name)
    cd.lens = lens
    cd.clip_start, cd.clip_end = 0.05, 400.0
    o = link(bpy.data.objects.new("cam_" + name, cd))
    o.location = loc
    if rot_deg is not None:
        o.rotation_euler = [math.radians(a) for a in rot_deg]
    else:
        o.rotation_euler = look_rot(loc, target)
    return o


# ---------------------------------------------------------------- people (aso_kit.load_people, person, facing)

def load_people(names):
    """Link the named fig_ collections from the figure library (linked, not appended: textures resolve beside it)."""
    have = {c.name: c for c in bpy.data.collections if c.library and c.name.startswith("fig_")}
    want = [n for n in names if n not in have]
    if want:
        with bpy.data.libraries.load(str(FIGS), link=True) as (src, dst):
            dst.collections = [c for c in src.collections if c in want]
        for c in dst.collections:
            have[c.name] = c
    return have


def person(name, coll, loc, rot_z=0.0):
    """aso_kit.person: a collection instance of a library person; the library faces -Y, so rot_z = 0 faces +Y."""
    e = bpy.data.objects.new(PRE + name, None)
    e.instance_type, e.instance_collection = "COLLECTION", coll
    e.location, e.rotation_euler = loc, (0, 0, rot_z + math.pi)
    link(e)
    return e


def facing(src, dst):
    """aso_kit.facing: rot_z for person() so a figure at src faces dst."""
    d = Vector(dst[:2]) - Vector(src[:2])
    return math.atan2(d.y, d.x) - math.pi / 2
