"""Sugar Push: the ballroom set (M3), grey-box-plus, in the shared frame of config/world.json (decisions 8).

An original dance hall that was ornate once and has fallen out of maintenance (decisions 3; the human's reference
photos were looked at for vocabulary only, never used as an input): a bulb-lit proscenium arch in a gilded plaster
surround at the stage end (+Y); a wraparound mezzanine (-X, +X, -Y) whose front is a gilded frieze with bulb sconces
and a rail on top; plum walls, near-black under the mezzanine; tall street windows with red drapes under the
mezzanine and arched windows above it; the long wooden floor; a raised carpeted surround with small round tables in
red cloths and banquet chairs; a bar in the -X/-Y corner; a stair up to the mezzanine; a chandelier; ceiling fans;
speaker stacks by the stage; cheap string lights strung over the old fittings. Neglect grows with the year (faded
paint, water stains, bulbs out and cold LED replacements, dust, dulled gilt, patched and taped carpet, a worn floor)
and the light goes from warm tungsten (2015) to cold (2026). Layout, looks, states, props, people and cameras are
data in config/ballroom.json; this file draws the shapes. No names, signs or logos anywhere but the generic EXIT
sign, the envelope's "NAL NOTICE" and the door card (overlay texture or a placeholder).

API (for the lead agent, from another script; nothing here touches the dancers' files):
    import ballroom as BR
    info = BR.build(year="2015", state="lit", into_current=False, clock=None, banner=0.0, backroom_door=None,
                    door_open=0.0, people=True, phone_at=None, face_at=None, haze=None)
    -> {"cameras": {name: camera object}, "points": {name: (x, y, z)}, "objects": {name: object},
        "collection": the "bal_ballroom" collection, "year": ..., "state": ...}
    into_current=True builds into the open scene (everything in one collection, names prefixed "bal_"), without a
    factory reset and without touching render settings (call BR.K.render_settings(...) and BR.K.bloom() if wanted).
    BR.apply_state(state, frame=None) switches "lit" / "lights_cut" / "dark_phone" on the built set, and keys it at
    frame if given (the lights failing mid-push, S9.5). BR.set_clock("h:mm"), BR.set_banner(0..1),
    BR.set_backroom_door(0..1), BR.set_door(0..1), BR.set_exit(0..1) move or dim the props (keyable the same way,
    frame=: the clock's hands spinning S11.7, the EXIT sign flickering S6.7). BR.lane_check() lists any set geometry
    inside the dance lanes (none).

CLI (the lighting board; renders under renders/m3/ballroom/, then the contact sheets in review/):
    blender -b --factory-startup --python blender/ballroom.py -- --board --props
        [--years 2015,2025,2026] [--views wide_entrance,...] [--size 960x540] [--samples 32]
        [--out renders/m3/ballroom] [--no-sheet] [--save DIR]
    sheet only: .venv/bin/python -I blender/ballroom_sheet.py renders/m3/ballroom
"""
import argparse
import json
import math
import subprocess
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import ballroom_kit as K  # noqa: E402

ROOT = K.ROOT
CFG = K.CFG
LAY = CFG["layout"]
PROPS = CFG["props"]
HALL = K.WORLD["hall"]
X0, X1 = HALL["interior_x"]
Y0, Y1 = HALL["interior_y"]
CEIL = HALL["ceiling_z"]
PZ = HALL["perimeter"]["z"]
FL = HALL["dance_floor"]
STG = HALL["stage"]
MZ = HALL["mezzanine"]["deck_z"]
T = LAY["wall_thickness"]
FR = LAY["frieze"]

OBJ = {}
POINTS = {}
C = {}            # sub-collections
YEAR = {}         # the year's look (config) for the current build
STATE = {"state": "lit"}


def P(name):
    return tuple(PROPS[name]["pos"])


def av(v):
    """Component-wise absolute value of a vector (sizes of boxes oriented along an axis)."""
    return Vector((abs(v[0]), abs(v[1]), abs(v[2])))


# ---------------------------------------------------------------- bulbs: out or on, LED replacements, by year

def bulb_states(stream, n, kind):
    """For n bulbs of one kind: 'out', 'led' or 'on', from one seeded draw per bulb, so a bulb out in 2015 stays out
    later (monotonic with the year's fractions)."""
    r = K.rng(stream)
    u = r.random((n, 2))
    out_p, led_p = YEAR["out"][kind], YEAR["led"]
    return ["out" if a < out_p else ("led" if b < led_p else "on") for a, b in u]


def bulb_mats(kind, strength=24.0):
    on = K.emit_mat(f"bulb_{kind}_on", YEAR["practical"] if kind != "string" else YEAR["string_color"], strength,
                    "hall", base="#f2e2c8")
    led = K.emit_mat(f"bulb_{kind}_led", YEAR["led_color"], strength * 1.2, "hall", base="#e8ecf0")
    off = K.mat(f"bulb_{kind}_off", "#3a3028", 0.25, spec=0.8)
    return {"on": on, "led": led, "out": off}


def bulb_color(st, kind="sconce"):
    if st == "led":
        return YEAR["led_color"]
    return YEAR["string_color"] if kind == "string" else YEAR["practical"]


# ---------------------------------------------------------------- walls

def wall_run(b, axis, f, s, span, openings, zlo=0.0, zhi=CEIL + 0.3, mi_lo=0, mi_hi=1, z_split=MZ, thick=T):
    """A wall in a merged mesh: along X (axis "x", interior face at y = f) or along Y (axis "y", face at x = f),
    extending outward by s * thick, from span[0] to span[1]. openings: [(a0, a1, z0, ztop, arched)]; an arched one
    has a semicircular head (spring at ztop - (a1 - a0) / 2) with the corners filled. Below z_split the lower-wall
    material (mi_lo), above it the upper (mi_hi)."""
    brk = sorted({span[0], span[1], *[o[0] for o in openings], *[o[1] for o in openings]})
    brk = [v for v in brk if span[0] <= v <= span[1]]
    for p, q in zip(brk, brk[1:]):
        if q - p < 1e-4:
            continue
        holes = sorted((o[2], o[3]) for o in openings if o[0] <= p + 1e-6 and o[1] >= q - 1e-6)
        zs, cur = [], zlo
        for h0, h1 in holes:
            if h0 > cur:
                zs.append((cur, h0))
            cur = max(cur, h1)
        if cur < zhi:
            zs.append((cur, zhi))
        for z0, z1 in zs:
            for a, bb, mi in ((z0, min(z1, z_split), mi_lo), (max(z0, z_split), z1, mi_hi)):
                if bb - a < 1e-4:
                    continue
                cz, h = (a + bb) / 2, bb - a
                if axis == "x":
                    b.box(((p + q) / 2, f + s * thick / 2, cz), (q - p, thick, h), mi)
                else:
                    b.box((f + s * thick / 2, (p + q) / 2, cz), (thick, q - p, h), mi)
    for a0, a1, z0, ztop, arched in openings:
        if not arched:
            continue
        r = (a1 - a0) / 2
        c, zsp = (a0 + a1) / 2, ztop - r
        mi = mi_hi if zsp >= z_split else mi_lo
        if axis == "x":
            org, u, v, n = (0, f, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)
        else:
            org, u, v, n = (f, 0, 0), (0, 1, 0), (0, 0, 1), (s, 0, 0)
        k = 10
        left = [(a0, zsp)] + [(c + r * math.cos(math.pi - t * math.pi / 2 / k), zsp + r * math.sin(math.pi - t * math.pi / 2 / k))
                              for t in range(1, k)] + [(c, ztop), (a0, ztop)]
        right = [(a1, ztop), (c, ztop)] + [(c + r * math.cos(math.pi / 2 - t * math.pi / 2 / k), zsp + r * math.sin(math.pi / 2 - t * math.pi / 2 / k))
                                           for t in range(1, k)] + [(a1, zsp)]
        b.prism(left, org, u, v, n, thick, mi)
        b.prism(right, org, u, v, n, thick, mi)


def arch_path(a=None, zs=None, top=None, z_from=0.0, n_ell=56):
    """The proscenium opening's edge: up the -X side from z_from, an elliptical head, down the +X side. Returns
    [(x, z, nx, nz, s)] with the outward normal and arc length s."""
    a = a or STG["arch_opening_x"][1]
    zs = zs or LAY["arch"]["spring_z"]
    top = top or STG["arch_top_z"]
    bz = top - zs
    pts = []
    for k in range(5):
        z = z_from + (zs - z_from) * k / 5
        pts.append((-a, z, -1.0, 0.0))
    for k in range(n_ell + 1):
        ph = math.pi - math.pi * k / n_ell
        x, z = a * math.cos(ph), zs + bz * math.sin(ph)
        nx, nz = math.cos(ph) / a, math.sin(ph) / bz
        L = math.hypot(nx, nz)
        pts.append((x, z, nx / L, nz / L))
    for k in range(1, 6):
        z = zs - (zs - z_from) * k / 5
        pts.append((a, z, 1.0, 0.0))
    out, s = [], 0.0
    for i, p in enumerate(pts):
        if i:
            s += math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1])
        out.append((*p, s))
    return out


def shell():
    K.into(C["shell"])
    Y = YEAR
    wood = K.floor_mat("floor", Y)
    carpet = K.carpet_mat("carpet", Y)
    fx0, fx1 = FL["x"]
    fy0 = FL["y"][0]
    K.box("dance_floor", (0, (fy0 + Y1) / 2, -0.05), (fx1 - fx0, Y1 - fy0, 0.1), wood)
    b = K.B([carpet, K.mat("step_edge", "trim_dark", 0.5)])
    b.box(((X0 + fx0) / 2, 0, (PZ - 0.1) / 2), (fx0 - X0, Y1 - Y0, PZ + 0.1))
    b.box(((X1 + fx1) / 2, 0, (PZ - 0.1) / 2), (X1 - fx1, Y1 - Y0, PZ + 0.1))
    b.box((0, (Y0 + fy0) / 2, (PZ - 0.1) / 2), (fx1 - fx0, fy0 - Y0, PZ + 0.1))
    # (decisions 244: 4 mm proud of the carpet's side and 6 mm of its top; flush, the two flickered through each other)
    b.box((fx0 - 0.026, (fy0 + Y1) / 2, PZ / 2), (0.06, Y1 - fy0, PZ + 0.012), 1)
    b.box((fx1 + 0.026, (fy0 + Y1) / 2, PZ / 2), (0.06, Y1 - fy0, PZ + 0.012), 1)
    b.box((0, fy0 - 0.026, PZ / 2), (fx1 - fx0 + 0.12, 0.06, PZ + 0.012), 1)
    b.obj("surround")
    OBJ["floor"] = bpy.data.objects[K.PRE + "dance_floor"]
    # walls: near-black under the mezzanine, plum above (faded and stained)
    lower = K.paint_mat("wall_lower", "lower_wall", "lower_faded", Y["fade"] * 0.8, Y["stain"] * 0.7, z_top=MZ, z_span=3.5,
                        seed=1.0)
    upper = K.paint_mat("wall_upper", "plum_wall", "plum_faded", Y["fade"], Y["stain"], z_top=CEIL, z_span=5.5, seed=2.0)
    LW, UW = LAY["lower_windows"], LAY["upper_windows"]
    lz0, lz1 = LW["z"]
    uw, us, usp = UW["width"], UW["sill_z"], UW["spring_z"]
    utop = usp + uw / 2

    def opens(side):
        o = [(c - LW["width"] / 2, c + LW["width"] / 2, lz0, lz1, False) for c in LW.get(side, [])]
        o += [(c - uw / 2, c + uw / 2, us, utop, True) for c in UW.get(side, [])]
        return o
    bw = K.B([lower, upper])
    br = PROPS["backroom_door"]
    e_open = opens("E") + [(br["pos"][1] - 0.5, br["pos"][1] + 0.5, PZ, PZ + br["size"][1], False)]
    wall_run(bw, "y", X1, +1, (Y0 - T, Y1 + T), e_open)
    wall_run(bw, "y", X0, -1, (Y0 - T, Y1 + T), opens("W"))
    d = PROPS["door"]
    s_open = [(c - uw / 2, c + uw / 2, us, utop, True) for c in UW["S"]]
    s_open.append((d["pos"][0] - d["size"][0] / 2, d["pos"][0] + d["size"][0] / 2, PZ, PZ + d["size"][1], False))
    wall_run(bw, "x", Y0, -1, (X0, X1), s_open)
    bw.obj("walls")
    # the stage wall (+Y): plum, with the proscenium opening as a notch from the floor
    path = arch_path()
    poly = [(X0 - T, 0.0)] + [(x, z) for x, z, *_ in path] + [(X1 + T, 0.0), (X1 + T, CEIL + 0.3), (X0 - T, CEIL + 0.3)]
    bs = K.B([upper])
    bs.prism(poly, (0, Y1, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), T, 0)
    bs.obj("stage_wall")
    # ceiling, beams, cornice: cream plaster, stained from the roof
    ceil = K.paint_mat("ceiling", "ceiling", "ceiling_faded", Y["fade"] * 0.7, Y["stain"] * 1.1, z_top=CEIL + 0.5, z_span=1.2,
                       seed=3.0, scale=1.4)
    bc = K.B([ceil])
    bc.box((0, (Y0 + Y1) / 2 + 0.15, CEIL + 0.15), (X1 - X0 + 2 * T, Y1 - Y0 + 0.9, 0.3))
    for y in LAY["ceiling_beams_y"]:
        bc.box((0, y, CEIL - 0.3), (X1 - X0, 0.45, 0.6))
    for x in (-7.0, 7.0):
        bc.box((x, (Y0 + Y1) / 2, CEIL - 0.25), (0.4, Y1 - Y0, 0.5))
    for d in (0.0, 1.0):              # a two-step cornice round the walls: 0.34 deep at the top, 0.14 below it
        dep, z, h = (0.34, CEIL - 0.18, 0.36) if d == 0.0 else (0.14, CEIL - 0.42, 0.12)
        bc.box((0, Y0 + dep / 2, z), (X1 - X0, dep, h))
        bc.box((0, Y1 - dep / 2, z), (X1 - X0, dep, h))
        bc.box((X0 + dep / 2, 0, z), (dep, Y1 - Y0, h))
        bc.box((X1 - dep / 2, 0, z), (dep, Y1 - Y0, h))
    bc.obj("ceiling")


# ---------------------------------------------------------------- mezzanine and frieze

def mezzanine():
    K.into(C["shell"])
    Y = YEAR
    M = LAY["mezzanine"]
    sl = M["slab"]
    soffit = K.paint_mat("soffit", "soffit", "ceiling_faded", Y["fade"], Y["stain"] * 1.2, z_top=MZ, z_span=0.6, seed=5.0,
                         scale=1.6)
    deck = K.mat("mezz_floor", "#3a2a20", 0.7)
    b = K.B([soffit, deck])
    for side in ("W", "E", "S"):
        (x0, x1), (y0, y1) = M[side]["x"], M[side]["y"]
        b.box(((x0 + x1) / 2, (y0 + y1) / 2, MZ - sl / 2 - 0.02), (x1 - x0, y1 - y0, sl - 0.04), 0)
        b.box(((x0 + x1) / 2, (y0 + y1) / 2, MZ - 0.01), (x1 - x0, y1 - y0, 0.02), 1)
    b.obj("mezzanine")
    K.into(C["ornament"])
    gilt = K.gilt_mat("gilt", Y)
    iron = K.mat("rail_iron", "iron", 0.45, metal=0.7)
    sock = K.mat("socket", "#1a1612", 0.4, metal=0.5)
    bm = bulb_mats("sconce")
    runs = [("W", (-7.0, -13.0), (-7.0, M["W"]["y"][1]), (1, 0)),
            ("E", (7.0, -13.0), (7.0, M["E"]["y"][1]), (-1, 0)),
            ("S", (-7.25, -13.0), (7.25, -13.0), (0, 1)),
            ("Wend", (-7.0, M["W"]["y"][1]), (LAY["stair"]["x"][1], M["W"]["y"][1]), (0, 1)),
            ("Eend", (7.0, M["E"]["y"][1]), (X1, M["E"]["y"][1]), (0, 1))]
    nb_total = sum(max(1, round((Vector(b_) - Vector(a)).length / FR["bay"])) for _, a, b_, _ in runs)
    states = bulb_states("ballroom_sconce_bulbs", nb_total, "sconce")
    k = 0
    fb = K.B([gilt, iron, sock, bm["on"], bm["led"], bm["out"]])
    mi_b = {"on": 3, "led": 4, "out": 5}
    z0, z1 = FR["z"]
    pr = FR["proud"]
    OBJ["sconce_lights"] = []
    for name, a, b_, n in runs:
        a, b_, n = Vector((*a, 0)), Vector((*b_, 0)), Vector((*n, 0))
        L = (b_ - a).length
        u = (b_ - a).normalized()
        ang = math.atan2(u.y, u.x)
        mid = (a + b_) / 2

        def at(t, d, z):
            p = a + u * t + n * d
            return (p.x, p.y, z)
        fb.box((*(mid + n * pr / 2).xy, (z0 + z1) / 2), (L, pr, z1 - z0), 0, rot=(0, 0, ang))
        fb.box((*(mid + n * 0.15).xy, z0 - 0.06), (L + 0.1, 0.3, 0.14), 0, rot=(0, 0, ang))
        fb.box((*(mid + n * 0.17).xy, z1 + 0.06), (L + 0.12, 0.34, 0.16), 0, rot=(0, 0, ang))
        fb.box((*(mid + n * (pr + 0.02)).xy, z0 + 0.1), (L, 0.04, 0.06), 0, rot=(0, 0, ang))
        nd = int(L / 0.14)
        for j in range(nd):
            fb.box(at((j + 0.5) * L / nd, pr + 0.03, z0 + 0.2), (0.07, 0.07, 0.07), 0, rot=(0, 0, ang))
        ne = int(L / 0.17)
        for j in range(ne):
            fb.ball(at((j + 0.5) * L / ne, pr + 0.01, z1 - 0.08), 0.035, 0, scale=(1.0, 1.0, 1.3))
        nb = max(1, round(L / FR["bay"]))
        bay = L / nb

        def orn(t, z, r, along=1.0, up=1.0, d=0.0):
            """A small relief boss on the band's face: r its size, along/up its stretch, flattened into the face."""
            sc_ = (abs(u.x) * r * along + abs(n.x) * r * 0.55, abs(u.y) * r * along + abs(n.y) * r * 0.55, r * up)
            fb.ball(at(t, pr + d, z), 1.0, 0, scale=sc_, segs=(8, 6))
        for j in range(nb):
            t = (j + 0.5) * bay
            zc = FR["bulb_z"]
            # a rosette ring round the bulb, C-scrolls either side curling inward, leaf sprays above and below
            for q in range(12):
                aq = 2 * math.pi * q / 12
                orn(t + 0.17 * math.cos(aq), zc + 0.14 * math.sin(aq), 0.034)
            orn(t, zc, 0.09, up=0.85, d=-0.01)
            for sg in (-1, 1):
                for q in range(8):
                    f_ = q / 7
                    aq = math.pi * (0.15 + 1.5 * f_)
                    rr = 0.13 * (1 - 0.55 * f_)
                    orn(t + sg * (0.45 + rr * math.cos(aq)), zc + 0.02 + rr * math.sin(aq), 0.03 * (1 - 0.4 * f_))
                for q in range(4):
                    orn(t + sg * (0.2 + 0.07 * q), zc + 0.24 + 0.03 * q, 0.03, along=1.6, up=0.7)
                    orn(t + sg * (0.2 + 0.07 * q), zc - 0.24 - 0.025 * q, 0.026, along=1.6, up=0.7)
                orn(t + sg * 0.66, zc - 0.05, 0.05, along=0.7, up=1.4)
            fb.box(at(j * bay, pr + 0.02, (z0 + z1) / 2), (0.1, 0.05, z1 - z0 - 0.3), 0, rot=(0, 0, ang))
            for zz in (z0 + 0.32, z1 - 0.2):
                orn(j * bay, zz, 0.05)
            st = states[k]
            k += 1
            fb.cyl(at(t, pr + 0.07, zc), 0.035, 0.1, 2, axis=tuple(n))
            if st != "out" or (j % 4 != 1):          # some dead sockets have lost their bulb entirely
                fb.ball(at(t, pr + 0.15, zc), 0.045, mi_b[st], scale=(1, 1, 1.25))
            if st != "out":
                OBJ["sconce_lights"].append(K.point(f"sconce_{name}_{j}", at(t, pr + 0.4, zc + 0.05),
                                                    Y["energy"]["sconce"], bulb_color(st), radius=0.05, cutoff=5.0,
                                                    volume=0.4))
        # the rail on top of the cornice: posts at bay lines, top and mid rails, thin bars
        for j in range(nb + 1):
            fb.rod(at(j * bay, 0.12, z1 + 0.14), at(j * bay, 0.12, FR["rail_z"]), 0.022, 1)
        fb.rod(at(0, 0.12, FR["rail_z"]), at(L, 0.12, FR["rail_z"]), 0.026, 1)
        fb.rod(at(0, 0.12, (z1 + FR["rail_z"]) / 2 + 0.05), at(L, 0.12, (z1 + FR["rail_z"]) / 2 + 0.05), 0.012, 1)
        nbar = int(L / 0.16)
        for j in range(nbar):
            t = (j + 0.5) * L / nbar
            fb.rod(at(t, 0.12, z1 + 0.14), at(t, 0.12, FR["rail_z"]), 0.007, 1, segs=5)
    fb.obj("frieze")
    OBJ["frieze_bulbs"] = {s: states.count(s) for s in ("on", "led", "out")}


# ---------------------------------------------------------------- proscenium arch and stage

def stage():
    Y = YEAR
    K.into(C["shell"])
    sx = STG["arch_opening_x"][1] + 1.2
    sy0, sy1 = STG["y"]
    dz = STG["deck_z"]
    blk = K.mat("stage_black", "stage_black", 0.85)
    deck_m = K.mat("stage_deck", "#1e1a18", 0.6)
    walls = K.paint_mat("stage_walls", "#1a1416", "#2e2628", 0.3, Y["stain"] * 0.5, z_top=9.0, seed=7.0)
    b = K.B([deck_m, blk, walls])
    b.box((0, (sy0 - 0.05 + sy1) / 2, (dz - 0.1) / 2), (2 * sx, sy1 - sy0 + 0.05, dz + 0.1), 0)
    b.box((0, sy0 - 0.06, (dz - 0.004) / 2), (2 * (sx - 1.2), 0.04, dz - 0.004), 1)
    for s in (-1, 1):
        # (decisions 244: from inside the stage wall's thickness; from its face, y 16.0, they flickered through the plum wall)
        b.box((s * (sx + 0.15), (Y1 + 0.1 + sy1 + 0.3) / 2, 5.0), (0.3, sy1 + 0.2 - Y1, 10.0), 2)
    b.box((0, sy1 + 0.15, 5.0), (2 * sx + 0.6, 0.3, 10.0), 2)
    b.box((0, (Y1 + 0.1 + sy1 + 0.3) / 2, 9.15), (2 * sx + 0.6, sy1 + 0.2 - Y1, 0.3), 2)      # (it stood 0.3 m out into the hall)
    b.obj("stage")
    velvet_blk = K.fabric_mat("velvet_black", "#141012", "#2a2224", Y["fade"] * 0.4, Y["dust"] * 0.3, sheen=0.6)
    db = K.B([velvet_blk])
    drape(db, axis="x", fixed=sy1 - 0.35, a0=-sx + 0.1, a1=sx - 0.1, z0=dz, z1=8.8, pleats=34, depth=0.12, normal=-1)
    for s in (-1, 1):
        for yy in (17.0, 19.6):
            drape(db, axis="x", fixed=yy, a0=s * 5.3 - 0.6, a1=s * 5.3 + 0.6, z0=dz, z1=8.6, pleats=6, depth=0.1, normal=-1)
    drape(db, axis="x", fixed=sy0 + 0.6, a0=-5.6, a1=5.6, z0=6.1, z1=7.6, pleats=28, depth=0.1, normal=-1)
    db.obj("stage_drapes")
    scr = K.paint_mat("screen", "screen", "#a8a294", 0.3, Y["stain"] * 0.6, z_top=6.2, z_span=3.0, seed=8.0, bump=0.0)
    K.box("screen", (0, sy1 - 0.75, 3.9), (7.2, 0.03, 4.4), scr)
    K.box("screen_frame", (0, sy1 - 0.73, 3.9), (7.4, 0.02, 4.6), blk)
    # stage dressing: stacked chairs, a covered upright piano, cable
    piano = K.fabric_mat("piano_cover", "#2a2426", "#4a4044", 0.5, Y["dust"] * 0.8, sheen=0.3)
    K.box("piano", (3.2, 19.8, dz + 0.65), (1.5, 0.65, 1.3), piano)
    # stage steps at the centre of the apron
    carpet = K.carpet_mat("carpet", Y)
    bs = K.B([carpet, K.mat("step_edge", "trim_dark", 0.5)])
    sp = PROPS["stage_steps"]["pos"]
    for k in range(1, 4):
        d0 = sy0 - 0.05 - (4 - k) * 0.3
        bs.box((sp[0], (d0 + sy0 - 0.05) / 2, 0.25 * k / 2), (2.0, sy0 - 0.05 - d0, 0.25 * k), 0)
        bs.box((sp[0], d0 + 0.016, 0.25 * k - 0.006), (2.02, 0.04, 0.02), 1)
    bs.obj("stage_steps")
    # the work light on the stage, dim
    K.area("stage_work", (0, 19.0, 8.6), (0, 19.0, 0), 160 * Y["energy"]["stage"], 3.0, YEAR["practical"], shadow=True)
    # the arch surround: a moulded gilt profile swept along the opening, bulbs on its face
    K.into(C["ornament"])
    gilt = K.gilt_mat("gilt", Y)
    bm = bulb_mats("arch", 30.0)
    sock = K.mat("socket", "#1a1612", 0.4, metal=0.5)
    path = arch_path()
    band = LAY["arch"]["band"]
    yf = Y1 - LAY["arch"]["proud"]
    prof = [(-0.004, Y1 + 0.02), (-0.004, yf + 0.02), (0.06, yf - 0.03), (0.14, yf), (0.36, yf), (0.44, yf - 0.07),
            (0.52, yf - 0.07), (0.58, yf - 0.02), (band - 0.08, yf - 0.05), (band, yf + 0.02), (band, Y1 + 0.02)]
    ga = K.B([gilt, sock, bm["on"], bm["led"], bm["out"]])
    rows = [[(x + nx * d, y_, z + nz * d) for d, y_ in prof] for x, z, nx, nz, s in path]
    ga.grid(rows, 0, smooth=True)
    for x, z, nx, nz, s in (path[0], path[-1]):
        ga.box((x + nx * band / 2, (yf - 0.07 + Y1) / 2, 0.1), (band + 0.04, Y1 - yf + 0.1, 0.2), 0)
    # bulbs every bulb_step along the inner band (from the deck up and over)
    L = path[-1][4]
    step = LAY["arch"]["bulb_step"]
    svals = []
    s = 0.0
    while s <= L:
        svals.append(s)
        s += step

    def at_s(sv):
        for i in range(1, len(path)):
            if path[i][4] >= sv:
                a, b_ = path[i - 1], path[i]
                t = (sv - a[4]) / max(1e-9, b_[4] - a[4])
                return [a[j] + (b_[j] - a[j]) * t for j in range(4)]
        return list(path[-1][:4])
    pts = [at_s(sv) for sv in svals]
    pts = [p for p in pts if p[1] > dz + 0.12]
    states = bulb_states("ballroom_arch_bulbs", len(pts), "arch")
    mi = {"on": 2, "led": 3, "out": 4}
    lit = []
    for (x, z, nx, nz), st in zip(pts, states):
        px, pz = x + nx * 0.25, z + nz * 0.25
        ga.cyl((px, yf - 0.02, pz), 0.03, 0.06, 1, axis=(0, -1, 0))
        if st != "out" or len(lit) % 3:
            ga.ball((px, yf - 0.08, pz), 0.05, mi[st], segs=(10, 7))
        lit.append((px, pz, st))
    # the cartouche at the crown
    top = STG["arch_top_z"]
    ga.ball((0, yf - 0.06, top + band * 0.55), 1.0, 0, scale=(0.5, 0.12, 0.42))
    ga.ball((0, yf - 0.14, top + band * 0.55), 1.0, 0, scale=(0.3, 0.08, 0.26))
    for sgn in (-1, 1):
        ga.ball((sgn * 0.62, yf - 0.05, top + band * 0.5), 1.0, 0, scale=(0.22, 0.1, 0.16))
        ga.ball((sgn * 0.95, yf - 0.03, top + band * 0.4), 1.0, 0, scale=(0.16, 0.08, 0.1))
    ga.ball((0, yf - 0.05, top + band * 0.55 + 0.45), 1.0, 0, scale=(0.18, 0.08, 0.14))
    ga.obj("arch")
    OBJ["arch_bulbs"] = {s: states.count(s) for s in ("on", "led", "out")}
    # their light: clusters along the arch, each a soft point in front, scaled by the cluster's lit share
    nclu = 11
    for c in range(nclu):
        grp = lit[c * len(lit) // nclu:(c + 1) * len(lit) // nclu]
        if not grp:
            continue
        on = [g for g in grp if g[2] != "out"]
        if not on:
            continue
        cx = sum(g[0] for g in grp) / len(grp)
        cz = sum(g[1] for g in grp) / len(grp)
        led = sum(1 for g in on if g[2] == "led") / len(on)
        col = K.mix_hex(YEAR["practical"], YEAR["led_color"], led)
        K.point(f"arch_light_{c}", (cx, yf - 0.6, cz), Y["energy"]["arch"] / nclu * len(on) / len(grp), col,
                radius=0.5, cutoff=22.0, volume=0.6)
        K.point(f"arch_face_{c}", (cx * 1.02, yf - 0.22, cz + 0.05), Y["energy"]["arch"] / nclu * 0.7 * len(on) / len(grp), col,
                radius=0.15, cutoff=3.0, volume=0.0)
        if c % 3 == 1:
            K.point(f"arch_back_{c}", (cx * 0.85, Y1 + 0.6, cz - 0.3), Y["energy"]["arch"] / nclu * 0.5, col, radius=0.4,
                    cutoff=8.0, volume=0.3)
    # speaker stacks either side of the stage front
    K.into(C["props"])
    spk, gr = K.mat("speaker", "speaker", 0.6), K.mat("grille", "grille", 0.95)
    for i, p in enumerate(PROPS["speakers"]["pos"]):
        sb = K.B([spk, gr])
        sb.box((0, 0, 0.36), (0.78, 0.66, 0.72), 0)
        sb.box((0, -0.335, 0.36), (0.68, 0.02, 0.6), 1)
        sb.box((0, 0.02, 0.72 + 0.47), (0.58, 0.5, 0.94), 0)
        sb.box((0, -0.235, 0.72 + 0.47), (0.5, 0.02, 0.84), 1)
        sb.obj(f"speaker{i}", tuple(p), rot_z=(0.12 if p[0] > 0 else -0.12))


def drape(b, axis, fixed, a0, a1, z0, z1, pleats, depth, normal=1, mi=0, tie=None, z_tie=1.25, rows=14):
    """A pleated drape in a merged mesh: hangs from z1 to z0 across a0..a1 along axis ("x": a runs along X at
    y = fixed; "y": along Y at x = fixed). normal (+-1) is the side toward the room. tie (optional): gathered toward
    a point a = tie at z_tie (tied back), flaring below."""
    pts_rows = []
    ncol = 2 * pleats + 1
    for r in range(rows + 1):
        z = z0 + (z1 - z0) * r / rows
        if tie is not None:
            w_top = a1 - a0
            if z >= z_tie:
                t = (z - z_tie) / (z1 - z_tie)
                w = 0.32 * w_top + 0.68 * w_top * t ** 1.3
                c = tie + ((a0 + a1) / 2 - tie) * t ** 1.3
            else:
                t = (z_tie - z) / (z_tie - z0)
                w = 0.32 * w_top + 0.25 * w_top * t
                c = tie
            lo, hi = c - w / 2, c + w / 2
        else:
            lo, hi = a0, a1
        row = []
        for j in range(ncol):
            a = lo + (hi - lo) * j / (ncol - 1)
            d = 0.04 + (depth if j % 2 else 0.0) * (0.6 if tie is not None and abs(z - z_tie) < 0.2 else 1.0)
            if axis == "x":
                row.append((a, fixed + normal * d, z))
            else:
                row.append((fixed + normal * d, a, z))
        pts_rows.append(row)
    b.grid(pts_rows, mi, smooth=True)


# ---------------------------------------------------------------- windows (street, alley, upper arched)

def windows():
    Y = YEAR
    K.into(C["shell"])
    LW, UW = LAY["lower_windows"], LAY["upper_windows"]
    w = LW["width"]
    z0, z1 = LW["z"]
    frame = K.mat("window_frame", "#2a2022", 0.6)
    glass_st = K.glass_mat("glass_street", fog=0.0)
    glass_fog = K.glass_mat("glass_fogged", fog=0.6, sill=z0, seed=2.0, glow=Y["street"])
    glass_dark = K.glass_mat("glass_alley", alpha=0.25, tint="#08090c")
    velvet = K.fabric_mat("velvet", "velvet", "velvet_faded", Y["fade"], Y["dust"] * 0.5, sheen=0.7, seed=3.0)
    rad = K.mat("radiator", "#8a8274", 0.6, metal=0.3)
    brass = K.mat("brass", "brass", 0.4, metal=0.8)
    fb = K.B([frame, rad, brass])
    db = K.B([velvet])
    hw = PROPS["hall_window"]["pos"]
    for side, xs, sgn in (("E", X1, -1), ("W", X0, 1)):
        for i, c in enumerate(LW[side]):
            xg = xs - sgn * T / 2
            fogged = side == "E" and abs(c - hw[1]) < 0.01
            g = K.plane(f"glass_{side}{i}", (xg, c, (z0 + z1) / 2), (w, z1 - z0),
                        glass_fog if fogged else glass_st if side == "E" else glass_dark, facing="-X" if side == "E" else "+X")
            g.visible_shadow = False
            if fogged:
                OBJ["hall_window_glass"] = g
            xf = xs + sgn * 0.03
            for zz in (z0, z1):
                fb.box((xf, c, zz), (0.08, w + 0.1, 0.09))
            for yy in (c - w / 2, c + w / 2):
                fb.box((xf, yy, (z0 + z1) / 2), (0.08, 0.09, z1 - z0))
            fb.box((xs - sgn * T / 2 + sgn * 0.02, c, z0 + (z1 - z0) * 0.55), (0.07, w, 0.06))
            fb.box((xs - sgn * T / 2 + sgn * 0.02, c, (z0 + z1) / 2), (0.05, 0.05, z1 - z0))
            fb.box((xs + sgn * 0.08, c, z0 - 0.03), (0.18, w + 0.2, 0.05))
            # radiator under the sill
            for k in range(14):
                fb.box((xs + sgn * 0.1, c - 0.45 + k * 0.069, PZ + 0.42), (0.1, 0.05, 0.56), 1)
            fb.box((xs + sgn * 0.1, c, PZ + 0.12), (0.06, 0.9, 0.04), 1)
            # rod and drapes: tied back on the street side, drawn on the alley side
            fb.rod((xs + sgn * 0.16, c - w / 2 - 0.5, z1 + 0.25), (xs + sgn * 0.16, c + w / 2 + 0.5, z1 + 0.25), 0.018, 2)
            if side == "E":
                drape(db, "y", xs + sgn * 0.04, c - w / 2 - 0.55, c - w / 2 + 0.25, PZ + 0.02, z1 + 0.22, 7, 0.07, normal=sgn,
                      tie=c - w / 2 - 0.3)
                drape(db, "y", xs + sgn * 0.04, c + w / 2 - 0.25, c + w / 2 + 0.55, PZ + 0.02, z1 + 0.22, 7, 0.07, normal=sgn,
                      tie=c + w / 2 + 0.3)
            else:
                drape(db, "y", xs + sgn * 0.04, c - w / 2 - 0.5, c + 0.05, PZ + 0.02, z1 + 0.22, 9, 0.07, normal=sgn)
                drape(db, "y", xs + sgn * 0.04, c - 0.05, c + w / 2 + 0.5, PZ + 0.02, z1 + 0.22, 9, 0.07, normal=sgn)
    # upper arched windows: glass, a frame of short bars round the head, blinds at odd heights
    uw, us, usp = UW["width"], UW["sill_z"], UW["spring_z"]
    r = uw / 2
    rb = K.rng("ballroom_blinds")
    blind = K.fabric_mat("blind", "#2a2226", "#4a4044", Y["fade"], 0.0, sheen=0.1)
    ub = K.B([frame, blind])
    glass_up = K.glass_mat("glass_upper", alpha=0.12, tint="#0a0c12")
    gu = K.B([glass_up])
    for side in ("E", "W", "S"):
        for c in UW[side]:
            if side == "S":
                org, u, v, n, f = Vector((0, Y0, 0)), Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0)), Y0
                inward = Vector((0, 1, 0))
            else:
                f = X1 if side == "E" else X0
                org, u, v = Vector((f, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
                inward = Vector((-1 if side == "E" else 1, 0, 0))
                n = -inward
            rg = r + 0.01                                   # (let 1 cm into the wall)
            outline = [(c - rg, us - 0.01), (c + rg, us - 0.01)] + [(c + rg * math.cos(t * math.pi / 12), usp + rg * math.sin(t * math.pi / 12))
                                                                    for t in range(13)] + [(c - rg, us - 0.01)]
            outline = outline[:-1]
            gu.prism(outline[1:] if False else outline, org + n * (T / 2), u, v, n, 0.01, 0)

            def W(a, z, d=0.03):
                p = org + u * a + v * z + inward * d
                return tuple(p)
            ub.box(W(c, us - 0.04), tuple(av(u) * (uw + 0.1) + av(inward) * 0.1 + v * 0.08))
            for a in (c - r, c + r):
                ub.box(W(a, (us + usp) / 2), tuple(av(u) * 0.08 + av(inward) * 0.08 + v * (usp - us)))
            ub.box(W(c, (us + usp + r) / 2), tuple(av(u) * 0.05 + av(inward) * 0.05 + v * (usp + r - us)))
            ub.box(W(c, usp), tuple(av(u) * uw + av(inward) * 0.05 + v * 0.05))
            for t in range(8):
                t0, t1 = t * math.pi / 8, (t + 1) * math.pi / 8
                p0 = Vector(W(c + r * math.cos(t0), usp + r * math.sin(t0)))
                p1 = Vector(W(c + r * math.cos(t1), usp + r * math.sin(t1)))
                ub.rod(p0, p1, 0.045, 0, segs=6)
            drop = 0.15 + 0.75 * rb.random()
            zb = usp - (usp - us) * drop
            ub.box(W(c, (zb + usp) / 2, 0.085), tuple(av(u) * (uw - 0.04) + av(inward) * 0.02 + v * (usp - zb)), 1)
            ub.box(W(c, zb, 0.09), tuple(av(u) * (uw - 0.02) + av(inward) * 0.03 + v * 0.03), 0)
    g = gu.obj("glass_upper")
    g.visible_shadow = False
    ub.obj("upper_window_frames")
    fb.obj("window_frames")
    db.obj("drapes")
    # mezzanine back-wall drapes between the upper windows (red, faded), the reference's vocabulary
    mb = K.B([velvet])
    for side, f, sgn in (("E", X1, -1), ("W", X0, 1)):
        ws = UW[side] + ([0.0] if side == "W" else [])
        ys = sorted(ws)
        for a, b_ in zip(ys, ys[1:]):
            if side == "W" and b_ > LAY["mezzanine"]["W"]["y"][1]:
                continue
            if side == "E" and b_ > LAY["mezzanine"]["E"]["y"][1]:
                continue
            drape(mb, "y", f + sgn * 0.02, a + uw / 2 + 0.25, b_ - uw / 2 - 0.25, MZ + 0.02, us - 0.15, 8, 0.08, normal=sgn)
    mb.obj("mezz_drapes")


# ---------------------------------------------------------------- stair, bar, tables and chairs

def stair():
    K.into(C["shell"])
    S = LAY["stair"]
    x0, x1 = S["x"]
    yb, yt, n = S["y_bottom"], S["y_top"], S["risers"]
    rise = (MZ - PZ) / n
    run = (yb - yt) / (n - 1)
    tread = K.mat("stair_tread", "#3a2418", 0.55)
    side = K.paint_mat("stair_side", "lower_wall", "lower_faded", YEAR["fade"], YEAR["stain"] * 0.5, z_top=MZ, seed=9.0)
    bal = K.mat("baluster", "baluster", 0.55)
    rail = K.mat("handrail", "handrail", 0.45)
    carpet = K.carpet_mat("carpet", YEAR)
    b = K.B([tread, side, bal, rail, carpet])
    for k in range(n - 1):
        ya, yb_ = yb - (k + 1) * run, yb - k * run
        top = PZ + (k + 1) * rise
        b.box(((x0 + x1) / 2, (ya + yb_) / 2, (PZ + top) / 2 - 0.02), (x1 - x0, yb_ - ya, top - PZ - 0.04), 1)
        b.box(((x0 + x1) / 2, (ya + yb_) / 2 - 0.01, top - 0.02), (x1 - x0, yb_ - ya + 0.03, 0.04), 0)
        b.box(((x0 + x1) / 2 - 0.15, (ya + yb_) / 2, top + 0.003), (x1 - x0 - 0.5, yb_ - ya, 0.006), 4)
    L = math.hypot(yb - yt, MZ - PZ)
    ang = math.atan2(MZ - PZ, yb - yt)
    b.box((x1 + 0.025, (yb + yt) / 2, (PZ + MZ) / 2 + 0.05), (0.05, L + 0.2, 0.32), 2, rot=(-ang, 0, 0))
    hr0 = Vector((x1 - 0.03, yb + 0.05, PZ + rise + 0.9))
    hr1 = Vector((x1 - 0.03, yt, MZ + 0.9))
    b.rod(hr0, hr1, 0.03, 3)
    b.box((x1 - 0.03, yb + 0.08, PZ + 0.6), (0.13, 0.13, 1.2), 3)
    for k in range(n - 1):
        for f in (0.25, 0.75):
            yy = yb - (k + f) * run
            top = PZ + (k + 1) * rise
            t = (yb + 0.05 - yy) / (yb + 0.05 - yt)
            zr = hr0.z + (hr1.z - hr0.z) * t
            b.rod((x1 - 0.03, yy, top), (x1 - 0.03, yy, zr - 0.02), 0.016, 2, segs=6)
    b.rod((x0 + 0.04, yb, PZ + rise + 0.88), (x0 + 0.04, yt, MZ + 0.88), 0.022, 3)
    b.obj("stair")


def banquet_chair_mesh(velvet, frame, plastic=False):
    """A stacking banquet chair (padded seat, oval padded back on two uprights, four legs), facing +Y local."""
    if plastic:
        b = K.B([velvet])
        b.box((0, 0, 0.44), (0.44, 0.42, 0.04), 0)
        b.box((0, -0.2, 0.72), (0.42, 0.03, 0.4), 0, rot=(0.12, 0, 0))
        for sx in (-1, 1):
            for sy in (-1, 1):
                b.rod((sx * 0.19, sy * 0.18, 0.43), (sx * 0.21, sy * 0.21, 0.0), 0.012, 0, segs=6)
        return b.to_mesh("chair_plastic")
    b = K.B([velvet, frame])
    b.box((0, 0.01, 0.46), (0.43, 0.42, 0.07), 0)
    b.ball((0, -0.205, 0.78), 1.0, 0, scale=(0.2, 0.035, 0.22))
    for sx in (-1, 1):
        b.rod((sx * 0.19, -0.2, 0.44), (sx * 0.17, -0.215, 0.98), 0.011, 1, segs=6)
        b.rod((sx * 0.19, 0.19, 0.43), (sx * 0.2, 0.22, 0.0), 0.011, 1, segs=6)
        b.rod((sx * 0.19, -0.2, 0.43), (sx * 0.2, -0.24, 0.0), 0.011, 1, segs=6)
    b.rod((-0.17, -0.215, 0.98), (0.17, -0.215, 0.98), 0.011, 1, segs=6)
    return b.to_mesh("chair_banquet")


def table_layout():
    """Every perimeter table: (key, (x, y), [chair angles]); chairs at radius 0.78 at the table's diagonals, minus
    the ones that would stand in a window bay or on the dance floor."""
    T_ = LAY["tables"]
    out = []
    for side in ("W", "E"):
        x = T_["x_side"] * (1 if side == "E" else -1)
        for i, y in enumerate(T_[side]):
            out.append(((side, i), (x, y), [math.radians(a) for a in (45, 135, 225, 315)]))
    for i, x in enumerate(T_["S"]):
        out.append((("S", i), (x, T_["y_south"]), [math.radians(a) for a in (45, 135, 225, 315)]))
    return out


SEATS = {}


def tables():
    K.into(C["dressing"])
    Y = YEAR
    cloth = K.fabric_mat("tablecloth", "cloth", "velvet_faded", Y["fade"] * 0.8, Y["dust"] * 0.6, sheen=0.4, seed=4.0)
    wood = K.mat("table_wood", "#2a1c14", 0.5)
    iron = K.mat("table_iron", "iron", 0.5, metal=0.6)
    cv = K.fabric_mat("chair_velvet", "chair_velvet", "velvet_faded", Y["fade"], Y["dust"] * 0.4, sheen=0.6, seed=6.0)
    cf = K.mat("chair_frame", "chair_frame", 0.4, metal=0.6)
    chair_me = banquet_chair_mesh(cv, cf)
    r = K.rng("ballroom_tables")
    lay = table_layout()
    order = list(r.permutation(len(lay)))
    bare = set(order[:Y["bare_tables"]])
    tb_c = K.B([cloth, wood, iron])
    tb_b = K.B([wood, iron])
    jit = r.random((len(lay), 4, 2))
    for ti, (key, (x, y), angs) in enumerate(lay):
        tgt = tb_b if ti in bare else tb_c
        top_z = PZ + 0.76
        if ti in bare:
            tgt.cyl((x, y, top_z - 0.02), 0.45, 0.04, 0, segs=24)
        else:
            tgt.cyl((x, y, top_z - 0.02), 0.47, 0.045, 0, segs=24)
            tgt.cyl((x, y, top_z - 0.2), 0.475, 0.34, 0, r2=0.47, segs=24, caps=False)
        mi_iron = 1 if ti in bare else 2
        tgt.cyl((x, y, PZ + 0.38), 0.035, 0.74, mi_iron, segs=8)
        tgt.cyl((x, y, PZ + 0.02), 0.26, 0.03, mi_iron, segs=16)
        for ci, a in enumerate(angs):
            jx, jy = (jit[ti, ci] - 0.5) * 0.12
            cx, cy = x + 0.8 * math.cos(a) + jx, y + 0.8 * math.sin(a) + jy
            rz = math.atan2(y - cy, x - cx) - math.pi / 2 + (jit[ti, ci, 0] - 0.5) * 0.4
            o = K.mesh_obj(f"chair_{key[0]}{key[1]}_{ci}", chair_me, (cx, cy, PZ), rz)
            SEATS[(key[0], key[1], ci)] = ((cx, cy, PZ), rz, (x, y))
    tb_c.obj("tables_clothed")
    tb_b.obj("tables_bare")
    # stacked chair piles (later years) and the mezzanine's clutter
    piles = [(-8.2, 7.6), (8.9, 10.9), (2.9, -15.5)]
    for p in piles[:Y["stacked_chair_piles"]]:
        for k in range(9):
            K.mesh_obj(f"pile_{p[0]:.0f}_{k}", chair_me, (p[0], p[1], PZ + k * 0.075), 0.3 + 0.01 * k)
    rm = K.rng("ballroom_mezz_clutter")
    box_m = K.mat("cardboard", "#7a6448", 0.85)
    mb = K.B([box_m, wood, cloth])
    for side, xr, yr in (("W", (-9.6, -7.6), (-15.5, 8.4)), ("E", (7.6, 9.6), (-15.5, 11.4)), ("S", (-6.5, 6.5), (-15.6, -13.6))):
        n = 10 if side != "S" else 6
        for k in range(n):
            u = rm.random(5)
            if side == "S":
                x, y = xr[0] + (xr[1] - xr[0]) * u[0], -15.4 + 0.6 * u[1]
            else:
                x = (X1 if side == "E" else X0) + (-1 if side == "E" else 1) * (0.5 + 0.8 * u[0])
                y = yr[0] + (yr[1] - yr[0]) * u[1]
            if u[2] < 0.55:
                hh = 0.3 + 0.3 * u[3]
                mb.box((x, y, MZ + hh / 2), (0.45 + 0.3 * u[4], 0.4 + 0.2 * u[3], hh), 0, rot=(0, 0, u[4] * 3))
                if u[3] > 0.5:
                    mb.box((x, y, MZ + hh + 0.15), (0.4, 0.35, 0.3), 0, rot=(0, 0, u[4] * 2))
            elif u[2] < 0.8:
                for kk in range(int(4 + 6 * u[3])):
                    K.mesh_obj(f"mz_pile_{side}{k}_{kk}", chair_me, (x, y, MZ + kk * 0.075), u[4] * 6)
            else:
                mb.cyl((x, y, MZ + 0.74), 0.45, 0.04, 1, segs=20)
                mb.cyl((x, y, MZ + 0.37), 0.035, 0.72, 1, segs=8)
    mb.obj("mezz_clutter")
    OBJ["chair_mesh"] = chair_me


def bar():
    K.into(C["dressing"])
    Y = YEAR
    bw = K.mat("bar_wood", "bar_wood", 0.55)
    top = K.mat("bar_top", "bar_top", 0.3)
    brass = K.mat("brass", "brass", 0.4, metal=0.8)
    mirror = K.mat("bar_mirror", "#3a3a3c", 0.25, metal=0.9)
    shelf = K.mat("bar_shelf", "#2a1a12", 0.6)
    b = K.B([bw, top, brass, mirror, shelf])
    x0, x1, yc = -9.7, -5.0, -13.95
    h = 1.08
    b.box(((x0 + x1) / 2, yc, PZ + h / 2), (x1 - x0, 0.58, h), 0)
    b.box(((x0 + x1) / 2, yc + 0.03, PZ + h + 0.025), (x1 - x0 + 0.1, 0.72, 0.05), 1)
    b.box((x1 - 0.3, (yc - 15.85) / 2 - 0.1, PZ + h / 2), (0.58, -15.85 - yc + 0.2, h), 0)
    b.box((x1 - 0.3, (yc - 15.85) / 2 - 0.1, PZ + h + 0.025), (0.7, -15.85 - yc + 0.3, 0.05), 1)
    for k in range(9):
        xx = x0 + 0.25 + k * (x1 - x0 - 0.5) / 8
        b.box((xx, yc + 0.3, PZ + h / 2), (0.05, 0.02, h - 0.16), 0)
    b.rod((x0 + 0.1, yc + 0.45, PZ + 0.22), (x1 - 0.1, yc + 0.45, PZ + 0.22), 0.025, 2)
    b.box(((x0 + x1) / 2 - 0.3, Y0 + 0.03, PZ + 1.9), (x1 - x0 - 1.6, 0.03, 1.2), 3)
    for z in (1.35, 1.85, 2.35):
        b.box(((x0 - 5.6) / 2, Y0 + 0.18, PZ + z), (x1 - x0 - 0.6, 0.3, 0.035), 4)
    b.obj("bar")
    # bottles: plain glass, no labels
    r = K.rng("ballroom_bottles")
    gl = [K.mat(f"bottle_{c}", c, 0.15, alpha=0.75) for c in ("#2a4a2a", "#5a3a14", "#c8ccc8", "#3a2a1a")]
    bb = K.B(gl)
    for z in (1.35, 1.85, 2.35):
        xx = x0 + 0.3
        while xx < -6.0:
            u = r.random(3)
            if u[0] > 0.18 + 0.25 * Y["stain"]:
                hgt = 0.24 + 0.08 * u[1]
                bb.cyl((xx, Y0 + 0.2, PZ + z + 0.0175 + hgt / 2), 0.034, hgt, int(u[2] * 4) % 4, segs=10)
                bb.cyl((xx, Y0 + 0.2, PZ + z + 0.0175 + hgt + 0.04), 0.012, 0.08, int(u[2] * 4) % 4, segs=8)
            xx += 0.09 + 0.05 * u[1]
    bb.obj("bottles")
    # a drinks cooler with a cold glow, two pendant lamps, four stools
    K.box("cooler", (-9.2, Y0 + 0.45, PZ + 0.45), (0.8, 0.6, 0.9), K.mat("cooler", "#2a2a2c", 0.4, metal=0.4))
    K.plane("cooler_glow", (-9.2, Y0 + 0.76, PZ + 0.5), (0.65, 0.65), K.emit_mat("cooler_glow", "#c8e0ff", 1.2, "hall"),
            facing="+Y")
    pm = K.emit_mat("bar_pendant", YEAR["practical"], 6.0, "hall", base="#d8c8a8")
    shade = K.mat("pendant_shade", "#1e3a2a", 0.5, metal=0.3)
    for i, x in enumerate((-8.6, -6.4)):
        pb = K.B([shade, pm])
        pb.rod((x, yc, MZ - 0.3), (x, yc, 2.65), 0.006, 0)
        pb.cyl((x, yc, 2.55), 0.22, 0.2, 0, r2=0.06, segs=16, caps=False)
        pb.ball((x, yc, 2.47), 0.05, 1)
        pb.obj(f"bar_pendant{i}")
        K.point(f"bar_pendant_light{i}", (x, yc, 2.4), 18.0 * Y["energy"]["wall_sconce"] / 9.0, YEAR["practical"],
                radius=0.08, shadow=True, cutoff=6.0)
    stool = K.B([K.mat("stool_seat", "#5a1a20", 0.6), K.mat("stool_metal", "metal", 0.4, metal=0.7)])
    stool.cyl((0, 0, 0.74), 0.18, 0.07, 0, segs=16)
    for a in range(4):
        aa = a * math.pi / 2 + math.pi / 4
        stool.rod((0.1 * math.cos(aa), 0.1 * math.sin(aa), 0.72), (0.2 * math.cos(aa), 0.2 * math.sin(aa), 0.0), 0.012, 1)
    stool.cyl((0, 0, 0.28), 0.17, 0.02, 1, segs=16, caps=False)
    sme = stool.to_mesh("bar_stool")
    for i, x in enumerate((-9.0, -8.0, -7.0, -6.0)):
        K.mesh_obj(f"bar_stool{i}", sme, (x, yc + 0.72, PZ), 0.2 * i)


# ---------------------------------------------------------------- fixtures: chandelier, fans, sconces, strings, wash

def fixtures():
    Y = YEAR
    K.into(C["fixtures"])
    gilt = K.gilt_mat("gilt", Y)
    brass = K.mat("brass", "brass", 0.4, metal=0.8)
    cream = K.mat("candle", "#e8dcc4", 0.6)
    bm = bulb_mats("chandelier", 26.0)
    crystal = K.mat("crystal", "#e8eef0", 0.05, alpha=0.6, spec=1.0)
    cx, cy, cz = LAY["chandelier"]
    b = K.B([brass, cream, bm["on"], bm["led"], bm["out"], crystal, gilt])
    b.rod((cx, cy, CEIL), (cx, cy, cz + 0.9), 0.02, 0)
    b.cyl((cx, cy, CEIL - 0.04), 0.35, 0.08, 6, segs=24)
    b.cyl((cx, cy, cz + 0.55), 0.09, 0.9, 0, segs=12)
    b.ball((cx, cy, cz - 0.05), 0.14, 0)
    rings = [(0.55, cz + 0.6, 8), (1.05, cz, 16)]
    nb = sum(r_[2] for r_ in rings)
    states = bulb_states("ballroom_chandelier_bulbs", nb, "chandelier")
    mi = {"on": 2, "led": 3, "out": 4}
    k = 0
    for rr, z, n in rings:
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            b.rod((cx + rr * math.cos(a0), cy + rr * math.sin(a0), z), (cx + rr * math.cos(a1), cy + rr * math.sin(a1), z),
                  0.022, 0, segs=6)
        for j in range(0, n, 2):
            a = 2 * math.pi * j / n
            b.rod((cx, cy, z + 0.25), (cx + rr * math.cos(a), cy + rr * math.sin(a), z), 0.012, 0, segs=6)
        for j in range(n):
            a = 2 * math.pi * (j + 0.5) / n
            px, py = cx + rr * math.cos(a), cy + rr * math.sin(a)
            b.cyl((px, py, z + 0.08), 0.045, 0.03, 0, segs=10)
            b.cyl((px, py, z + 0.16), 0.016, 0.14, 1, segs=8)
            b.ball((px, py, z + 0.26), 0.025, mi[states[k]], scale=(1, 1, 1.6))
            b.ball((px, py, z - 0.12), 0.02, 5, scale=(1, 1, 2.2))
            k += 1
    b.obj("chandelier")
    lit = sum(1 for s in states if s != "out") / nb
    led = sum(1 for s in states if s == "led") / max(1, sum(1 for s in states if s != "out"))
    K.point("chandelier_light", (cx, cy, cz + 0.2), Y["energy"]["chandelier"] * lit, K.mix_hex(Y["practical"], Y["led_color"], led),
            radius=0.9, shadow=True, volume=0.5)
    OBJ["chandelier_bulbs"] = {s: states.count(s) for s in ("on", "led", "out")}
    # ceiling fans
    bronze = K.mat("fan_bronze", "#2e261e", 0.45, metal=0.6)
    blade = K.fabric_mat("fan_blade", "#3a2a1c", "#3a2a1c", 0.0, Y["dust"], sheen=0.0, rough=0.6)
    for i, (fx, fy) in enumerate(LAY["fans"]):
        fb_ = K.B([bronze, blade])
        fb_.rod((0, 0, CEIL), (0, 0, CEIL - 1.45), 0.018, 0)
        fb_.cyl((0, 0, CEIL - 0.04), 0.09, 0.08, 0, segs=12)
        fb_.cyl((0, 0, CEIL - 1.55), 0.17, 0.22, 0, r2=0.12, segs=16)
        for j in range(5):
            a = 2 * math.pi * j / 5 + 0.4 * i
            fb_.box((0.45 * math.cos(a), 0.45 * math.sin(a), CEIL - 1.62), (0.62, 0.14, 0.012), 1, rot=(0.08, 0, a))
        fb_.obj(f"fan{i}", (fx, fy, 0))
    # wall sconces between the lower windows: two candle arms each
    LW = LAY["lower_windows"]
    spots = []
    for side, xs, sgn in (("E", X1, -1), ("W", X0, 1)):
        cs = LW[side]
        for a, b_ in zip(cs, cs[1:]):
            spots.append((xs, (a + b_) / 2, (sgn, 0)))
        spots.append((xs, cs[0] - 1.9, (sgn, 0)))
    for x in (-3.0, 2.2, 7.6):
        spots.append((x, Y0, (0, 1)))
    spots.append((X1, 12.9, (-1, 0)))                 # the camcorder's corner
    for x in (-7.6, 7.6):                             # the stage wall either side of the arch
        spots.append((x, Y1, (0, -1)))
    states = bulb_states("ballroom_wall_sconces", len(spots), "wall_sconce")
    bm2 = bulb_mats("wallsconce", 18.0)
    sb = K.B([gilt, cream, bm2["on"], bm2["led"], bm2["out"]])
    for (x, y, (ox, oy)), st in zip(spots, states):
        out = Vector((ox, oy, 0))
        side = Vector((abs(oy), abs(ox), 0))
        base = Vector((x, y, 2.45)) + out * 0.03
        sb.ball(tuple(base), 1.0, 0, scale=tuple(av(out) * 0.03 + av(side) * 0.09 + Vector((0, 0, 0.16))))
        for s2 in (-1, 1):
            tip = base + out * 0.2 + side * s2 * 0.16 + Vector((0, 0, 0.08))
            sb.rod(base + out * 0.03, tip, 0.012, 0, segs=6)
            sb.cyl(tuple(tip + Vector((0, 0, 0.07))), 0.018, 0.14, 1, segs=8)
            sb.ball(tuple(tip + Vector((0, 0, 0.17))), 0.022, {"on": 2, "led": 3, "out": 4}[st], scale=(1, 1, 1.7))
        if st != "out":
            K.point(f"wall_sconce_{x:.0f}_{y:.1f}", tuple(base + out * 0.35 + Vector((0, 0, 0.25))),
                    Y["energy"]["wall_sconce"], bulb_color(st), radius=0.06, cutoff=6.0, volume=0.3)
    sb.obj("wall_sconces")
    string_lights()
    # the wash: lamp cans on the -Y mezzanine rail and on a pipe near the stage, house fill from the ceiling
    can = K.B([K.mat("can", "#141414", 0.5, metal=0.4)])
    cans = [((-3.5, -12.75, 5.5), (-1.0, -2.0, 0.0)), ((0.0, -12.75, 5.5), (0.0, 0.5, 0.0)), ((3.5, -12.75, 5.5), (1.0, -2.0, 0.0)),
            ((-4.5, 11.6, 7.6), (-2.0, 7.0, 0.0)), ((-1.5, 11.6, 7.6), (0.0, 9.8, 0.0)), ((1.5, 11.6, 7.6), (1.0, 4.0, 0.0)),
            ((4.5, 11.6, 7.6), (2.5, 6.0, 0.0))]
    can.rod((-6.0, 11.6, 7.85), (6.0, 11.6, 7.85), 0.03)
    can.rod((-6.0, 11.6, 7.85), (-6.0, 11.6, CEIL), 0.015)
    can.rod((6.0, 11.6, 7.85), (6.0, 11.6, CEIL), 0.015)
    for i, (p, t) in enumerate(cans):
        d = (Vector(t) - Vector(p)).normalized()
        can.cyl(tuple(Vector(p) + d * 0.1), 0.11, 0.32, 0, axis=tuple(d), segs=14)
        K.spot(f"wash{i}", tuple(Vector(p) + d * 0.3), t, 700.0 * Y["energy"]["wash"], Y["wash"], 34 if i < 3 else 30,
               blend=0.6, radius=0.12, shadow=True, volume=0.8)
    can.obj("lamp_cans")
    for i, (x, y) in enumerate(((-3.6, -7.0), (3.6, -7.0), (-3.6, 3.0), (3.6, 3.0))):
        K.area(f"house{i}", (x, y, CEIL - 0.7), (x, y, 0), 260.0 * Y["energy"]["house"], 3.4, Y["fill"], shadow=True,
               spec=0.0, volume=0.2)
    # bounce: the lit floor and the bulbs light the cream ceiling a little (no visible source, no shadow)
    K.area("ceiling_bounce", (0, 0, 4.6), (0, 0, CEIL), 160.0 * Y["energy"]["house"], 12.0, Y["fill"], shadow=False, spec=0.0,
           volume=0.0, size_y=24.0)
    for i, (x, y) in enumerate(((-8.5, -5.0), (8.5, -5.0), (-8.5, 4.0), (8.5, 4.0), (0.0, -14.5))):
        K.area(f"under_mezz{i}", (x, y, MZ - 0.45), (x, y, 0), 34.0 * Y["energy"]["house"], 2.0, Y["fill"], shadow=True,
               spec=0.0, volume=0.1)
    # a bare-bulb fitting under the -Y mezzanine over the door and the coat rack (on the hall's mains)
    dx = PROPS["door"]["pos"][0]
    fx_ = K.B([K.mat("fitting", "#d8d0c0", 0.5), bulb_mats("door", 20.0)["on"]])
    fx_.cyl((dx - 0.8, Y0 + 1.1, MZ - 0.35), 0.1, 0.05, 0, segs=14)
    fx_.ball((dx - 0.8, Y0 + 1.1, MZ - 0.43), 0.05, 1, scale=(1, 1, 1.2))
    fx_.obj("door_fitting")
    K.point("door_light", (dx - 0.8, Y0 + 1.1, MZ - 0.5), 70.0 * Y["energy"]["wall_sconce"] / 9.0, Y["practical"], radius=0.05,
            shadow=True, cutoff=9.0)


def catenary(a, b, sag, n):
    a, b = Vector(a), Vector(b)
    pts = []
    for k in range(n + 1):
        t = k / n
        p = a.lerp(b, t)
        p.z -= sag * 4 * t * (1 - t)
        pts.append(p)
    return pts


def string_lights():
    """Cheap festoon strands over the old fittings: across the hall between the side rails, and swagged along every
    rail; bulbs every ~0.45 m, some out by year, LED replacements in later years; in 2026 one swag on the +X rail
    has slipped its tie and hangs low over the tables."""
    Y = YEAR
    bm = bulb_mats("string", 20.0)
    wire = K.mat("wire", "#141414", 0.6)
    strands = []
    rz = FR["rail_z"] + 0.02
    for y in LAY["string_cross_y"]:
        strands.append(("x", catenary((-6.88, y, rz), (6.88, y, rz), 1.05, 30)))
    M = LAY["mezzanine"]
    runs = [((-6.88, -12.9), (-6.88, M["W"]["y"][1] - 0.1)), ((6.88, -12.9), (6.88, M["E"]["y"][1] - 0.1)),
            ((-6.9, -12.88), (6.9, -12.88))]
    for ri, (a, b_) in enumerate(runs):
        a, b_ = Vector((*a, rz)), Vector((*b_, rz))
        L = (b_ - a).length
        ns = max(1, round(L / 3.2))
        for k in range(ns):
            p0, p1 = a.lerp(b_, k / ns), a.lerp(b_, (k + 1) / ns)
            sag = 0.42
            if Y["fallen_strand"] and ri == 1 and k == 4:
                sag = 2.3
            strands.append(("f", catenary(p0, p1, sag, max(6, int((p1 - p0).length / 0.45)))))
    nb = sum(len(s) - 2 for _, s in strands)
    states = bulb_states("ballroom_string_bulbs", nb, "string")
    b = K.B([wire, bm["on"], bm["led"], bm["out"]])
    mi = {"on": 1, "led": 2, "out": 3}
    k = 0
    for si, (kind, pts) in enumerate(strands):
        for p, q in zip(pts, pts[1:]):
            b.rod(p, q, 0.005, 0, segs=4)
        sts = []
        for p in pts[1:-1]:
            st = states[k]
            k += 1
            b.rod(p, p - Vector((0, 0, 0.05)), 0.008, 0, segs=5)
            b.ball(tuple(p - Vector((0, 0, 0.085))), 0.03, mi[st], scale=(1, 1, 1.3))
            sts.append((p, st))
        # light: thirds of a cross strand, or one per swag, scaled by its lit share
        parts = 3 if kind == "x" else 1
        for j in range(parts):
            seg = sts[j * len(sts) // parts:(j + 1) * len(sts) // parts]
            on = [s for s in seg if s[1] != "out"]
            if not on:
                continue
            c = sum((s[0] for s in seg), Vector()) / len(seg)
            led = sum(1 for s in on if s[1] == "led") / len(on)
            K.point(f"string_{si}_{j}", tuple(c - Vector((0, 0, 0.25))), Y["energy"]["string"] * (2.2 if kind == "x" else 1.0) * len(on) / len(seg),
                    K.mix_hex(Y["string_color"], Y["led_color"], led), radius=0.6, cutoff=9.0, volume=0.4)
    b.obj("string_lights")
    OBJ["string_bulbs"] = {s: states.count(s) for s in ("on", "led", "out")}


# ---------------------------------------------------------------- neglect: patches, tape, bucket

def neglect():
    K.into(C["dressing"])
    Y = YEAR
    r = K.rng("ballroom_carpet_patches")
    pm = [K.mat("patch_a", "#4a3a3e", 0.97), K.mat("patch_b", "#3a3434", 0.97), K.carpet_mat("carpet_b", dict(Y, carpet_wear=0.9))]
    b = K.B(pm)
    areas = [((-9.8, -7.2), (-15.8, 15.0)), ((7.2, 9.8), (-15.8, 12.0)), ((-6.8, 6.8), (-15.8, -12.2))]
    draws = r.random((14, 6))
    for k in range(Y["carpet_patches"]):
        u = draws[k]
        (x0, x1), (y0, y1) = areas[int(u[0] * 3)]
        w, h = 0.5 + 1.0 * u[3], 0.4 + 0.9 * u[4]
        x = x0 + w / 2 + (x1 - x0 - w) * u[1]
        y = y0 + h / 2 + (y1 - y0 - h) * u[2]
        b.box((x, y, PZ + 0.003), (w, h, 0.006), int(u[5] * 3) % 3, rot=(0, 0, (u[5] - 0.5) * 0.1))
    b.obj("carpet_patches")
    rt = K.rng("ballroom_tape")
    tm = [K.mat("tape_gaffer", "tape_gaffer", 0.5), K.mat("tape_silver", "tape_silver", 0.35, metal=0.5)]
    tb = K.B(tm)
    draws = rt.random((14, 6))
    for k in range(Y["tape_strips"]):
        u = draws[k]
        if u[0] < 0.6:
            (x0, x1), (y0, y1) = areas[int(u[1] * 3)]
            z = PZ + 0.007
        else:
            (x0, x1), (y0, y1) = ((-6.8, 6.8), (-11.8, 12.8)) if u[1] < 0.5 else ((-6.9, -6.4), (-11.8, 12.8))
            z = 0.002
        x = x0 + (x1 - x0) * u[2]
        y = y0 + (y1 - y0) * u[3]
        L = 0.4 + 1.2 * u[4]
        tb.box((x, y, z), (L, 0.05, 0.002) if u[5] < 0.5 else (0.05, L, 0.002), int(u[5] * 7) % 2,
               rot=(0, 0, (u[4] - 0.5) * 0.15))
    if Y["tape_strips"]:
        tb.obj("tape")
    else:
        tb.bm.free()
    if Y["bucket"]:
        bk = K.B([K.mat("bucket", "bucket", 0.5), K.mat("wet", "#141012", 0.08)])
        bk.cyl((-9.15, -6.1, PZ + 0.15), 0.15, 0.3, 0, r2=0.17, segs=18, caps=False)
        bk.cyl((-9.15, -6.1, PZ + 0.005), 0.15, 0.01, 0, segs=18)
        bk.cyl((-9.15, -6.1, PZ + 0.002), 0.45, 0.004, 1, segs=24)
        bk.obj("bucket")


# ---------------------------------------------------------------- the props the shot list needs

def door_and_coat(door_open=0.0):
    K.into(C["props"])
    Y = YEAR
    d = PROPS["door"]
    dx, dy, _ = d["pos"]
    w, h = d["size"]
    dm = K.paint_mat("door_paint", "door", "#4a3a36", Y["fade"], Y["stain"] * 0.3, z_top=PZ + h, z_span=2.5, seed=11.0)
    trim = K.mat("door_trim", "#24181a", 0.5)
    brass = K.mat("brass", "brass", 0.4, metal=0.8)
    # (props.door.hinge: "west" as built at M3, or "east" (decisions 103's A20: the door scene's handle on her right as she
    # faces the door, door.json): the hinge on the east jamb, the door's geometry mirrored about it, the card kept readable)
    east = str(d.get("hinge", "west")).startswith("east")
    hinge = K.empty("door_hinge", (dx + w / 2 if east else dx - w / 2, Y0 - 0.05, PZ))
    b = K.B([dm, brass, trim])
    b.box((w / 2, 0, h / 2), (w - 0.02, 0.05, h - 0.01), 0)
    for zc, hh in ((0.62, 0.7), (1.62, 0.95)):
        b.box((w / 2, 0.03, zc), (w - 0.36, 0.015, hh), 0)
    b.box((w / 2, 0.03, 0.15), (w - 0.06, 0.008, 0.26), 1)
    b.cyl((w - 0.12, 0.035, 1.02), 0.035, 0.015, 1, axis=(0, 1, 0))
    # (human interventions 144: the lever stood 1 cm off the panel and no finger fits behind that; a real one stands 5 cm off, on its neck)
    b.rod((w - 0.12, 0.04, 1.02), (w - 0.12, 0.095, 1.02), 0.011, 1)
    b.ball((w - 0.12, 0.095, 1.02), 0.0125, 1)
    b.rod((w - 0.12, 0.095, 1.02), (w - 0.245, 0.093, 1.02), 0.0105, 1)
    b.ball((w - 0.245, 0.093, 1.02), 0.0105, 1)
    b.cyl((w - 0.12, 0.045, 0.93), 0.012, 0.01, 1, axis=(0, 1, 0))
    OBJ["door"] = b.obj("door", parent=hinge)
    POINTS["door_handle"] = ((dx + w / 2 - w + 0.2) if east else (dx - w / 2 + w - 0.2), Y0 + 0.01, PZ + 1.02)
    # the door card (S5.2): the overlay kit's texture if it exists, else a placeholder card
    sign = PROPS["door_sign"]
    sw, sh = sign["size"]
    tex = ROOT / "assets" / "gen" / "tex" / "door_sign.png"
    if tex.exists():
        cm = K.image_mat("door_sign_tex", tex)
        card = K.plane("door_sign", (w / 2 + 0.2, 0.042, sign["pos"][2] - PZ), (sw, sh), cm, facing="+Y", parent=hinge)
        OBJ["door_sign_source"] = str(tex.relative_to(ROOT))
    else:
        card = K.plane("door_sign", (w / 2 + 0.2, 0.042, sign["pos"][2] - PZ), (sw, sh),
                       K.mat("door_card", "paper", 0.8, emit=0.08), facing="+Y", parent=hinge)
        ink = K.mat("ink", "#1a1618", 0.6)
        K.text("door_sign_t1", "COVER", (w / 2 + 0.2, 0.044, sign["pos"][2] - PZ + 0.09), 0.075, ink, facing="+Y", parent=hinge)
        K.text("door_sign_t2", "+$3/mo", (w / 2 + 0.2, 0.044, sign["pos"][2] - PZ - 0.04), 0.07, ink, facing="+Y", parent=hinge)
        OBJ["door_sign_source"] = "placeholder"
    OBJ["door_sign_tape"] = K.box("door_sign_tape", (w / 2 + 0.2, 0.044, sign["pos"][2] - PZ + sh / 2), (0.12, 0.002, 0.04),
                                  K.mat("tape_clear", "#c8c4b8", 0.3, alpha=0.6), parent=hinge)
    OBJ["door_sign"] = card
    OBJ["door_hinge"] = hinge
    OBJ["door_hinge_sign"] = 1.0 if east else -1.0
    if east:
        hinge.scale.x = -1.0
        for o in hinge.children:               # (the card, its text and tape: mirrored back so they read)
            if "door_sign" in o.name:
                o.scale.x *= -1.0
    set_door(door_open)
    # architrave, the lobby behind (dim), EXIT sign (battery: stays lit when the hall's lights cut)
    ab = K.B([trim])
    for xx in (dx - w / 2 - 0.07, dx + w / 2 + 0.07):
        ab.box((xx, Y0 + 0.03, PZ + (h + 0.14) / 2), (0.14, 0.06, h + 0.14))
    ab.box((dx, Y0 + 0.03, PZ + h + 0.08), (w + 0.42, 0.07, 0.16))
    ab.obj("door_frame")
    lob = K.paint_mat("lobby", "#4a4038", "#6a5e52", Y["fade"], Y["stain"], z_top=3.2, seed=12.0)
    lb = K.B([lob])
    for c_, s_ in (((dx, Y0 - 3.4, 1.6), (3.4, 0.2, 3.4)), ((dx - 1.7, Y0 - 1.8, 1.6), (0.2, 3.2, 3.4)),
                   ((dx + 1.7, Y0 - 1.8, 1.6), (0.2, 3.2, 3.4)), ((dx, Y0 - 1.8, 3.3), (3.4, 3.2, 0.2)),
                   ((dx, Y0 - 1.8, PZ - 0.05), (3.4, 3.2, 0.1))):
        lb.box(c_, s_)
    lb.obj("lobby")
    K.point("lobby_bulb", (dx, Y0 - 1.8, 2.9), 25.0, YEAR["practical"], radius=0.05, shadow=True, cutoff=5.0)
    ex = PROPS["exit_sign"]["pos"]
    K.box("exit_box", (ex[0], ex[1] - 0.01, ex[2]), (0.42, 0.1, 0.22), K.mat("exit_housing", "#d8d4cc", 0.5))
    K.box("exit_face", (ex[0], ex[1] + 0.045, ex[2]), (0.38, 0.005, 0.18), K.mat("exit_face", "#141212", 0.4))
    em = K.emit_mat("exit_red", "#ff2a1e", 9.0, "exit", base="#601010")
    K.text("exit_text", "EXIT", (ex[0], ex[1] + 0.05, ex[2] - 0.005), 0.12, em, facing="+Y")
    OBJ["exit_material"] = em
    K.point("exit_glow", (ex[0], ex[1] + 0.25, ex[2] - 0.05), 0.9, "#ff3020", group="exit", radius=0.1, cutoff=4.0)
    # the coat rack and her coat (the coat stays all film; dust gathers on its shoulders)
    cr = P("coat_rack")
    wood = K.mat("rack_wood", "#2a1a10", 0.5)
    rb = K.B([wood, brass])
    for a in range(4):
        aa = a * math.pi / 2 + math.pi / 4
        rb.rod((0, 0, 0.12), (0.32 * math.cos(aa), 0.32 * math.sin(aa), 0.02), 0.02, 0)
    rb.rod((0, 0, 0.0), (0, 0, 1.82), 0.025, 0)
    rb.ball((0, 0, 1.84), 0.045, 0)
    hooks = []
    for a in range(4):
        aa = a * math.pi / 2 + math.pi / 2 + {1: 0.35, 3: -0.35}.get(a, 0.0)      # (decisions 244: the side hooks turned 20 degrees to the wall)
        tip = (0.2 * math.cos(aa), 0.2 * math.sin(aa), 1.66)
        rb.rod((0, 0, 1.56), tip, 0.012, 1)
        rb.ball(tip, 0.018, 1)
        hooks.append(tip)
    rb.obj("coat_rack", tuple(cr))
    coat = PROPS["coat"]["pos"]
    cm = K.fabric_mat("coat_wool", "coat", "#5a8a80", Y["fade"] * 0.4, Y["dust"] * 1.6, sheen=0.25, rough=0.95, seed=13.0,
                      dust_up=(0.0, 0.55))
    OBJ["coat"] = coat_mesh("coat", cm, (coat[0], coat[1] - 0.1, coat[2]), (0, 1, 0))
    ca, sa = math.cos(0.35), math.sin(0.35)
    others = [("coat_black", "#18161a", (-ca, -sa, 0)), ("coat_grey", "#5a5650", (ca, -sa, 0))]
    for i, (nm, col, f) in enumerate(others[:YEAR["coat_others"]]):
        m = K.fabric_mat(nm, col, col, 0.0, 0.0, sheen=0.2)
        coat_mesh(nm, m, (cr[0] + f[0] * 0.105, cr[1] + f[1] * 0.105, coat[2] - 0.02), f, length=0.92 + 0.1 * i, slack=True)
    # the envelope, its top out of the pocket (the hall's left as you face the coat): "...NAL NOTICE"; the flap hides
    # its lower part, so it stands just behind the flap and just in front of the coat's surface
    fl = POINTS["coat_pocket"]
    paper = K.mat("envelope", "paper", 0.75, emit=0.05)
    red = K.mat("notice_red", "notice_red", 0.6)
    ev = (fl[0] - 0.005, fl[1] - 0.004, fl[2] + 0.048)
    env = K.box("envelope", ev, (0.19, 0.003, 0.1), paper)
    env.rotation_euler = (0, math.radians(-7), 0)
    t = K.text("envelope_text", "NAL NOTICE", (ev[0] - 0.004, ev[1] + 0.0022, ev[2] + 0.028), 0.0165, red, facing="+Y")
    t.rotation_euler = (math.pi / 2, math.radians(7), math.pi)     # faces +Y, tilted with the envelope
    OBJ["envelope"] = env
    POINTS["envelope"] = ev
    # the doorman's podium (the doorman is the dance part's)
    pod = P("doorman_podium")
    pb = K.B([K.mat("podium", "#2a1c16", 0.55), K.mat("cashbox", "#5a6a5a", 0.4, metal=0.5)])
    pb.box((0, 0, 0.55), (0.5, 0.4, 1.1), 0)
    pb.box((0, 0.03, 1.13), (0.56, 0.46, 0.05), 0, rot=(-0.15, 0, 0))
    pb.box((0.05, 0.0, 1.22), (0.26, 0.18, 0.09), 1)
    pb.obj("doorman_podium", pod, rot_z=0.25)


def coat_mesh(name, m, hook, front, length=1.0, slack=False):
    """A coat hanging from a hook: a lofted body (neck, sloping shoulders, straight body, a little flare at the
    hem), sleeves hanging, a collar, pocket flaps and buttons. front: the direction its front faces.
    (decisions 244) Three coats on one stand hang clear of each other and of the wall: the back of every coat stays off the pole
    (its back half 5.5 cm deep, the front as it was), and the others (slack) hang as a coat does from its loop, not from
    shoulders: narrow, in folds that deepen to the hem, the sleeves fallen forward on the front."""
    f = Vector(front).normalized()
    s = Vector((f.y, -f.x, 0))
    hook = Vector(hook)
    c = hook + f * 0.1
    if slack:
        prof = [(0.0, 0.062, 0.055), (-0.04, 0.085, 0.07), (-0.1, 0.108, 0.08), (-0.2, 0.118, 0.085), (-0.35, 0.12, 0.085), (-0.55, 0.118, 0.085),
                (-0.75, 0.12, 0.088), (-length, 0.124, 0.092)]
        n = 72
    else:
        prof = [(0.0, 0.07, 0.06), (-0.04, 0.17, 0.085), (-0.1, 0.215, 0.1), (-0.3, 0.21, 0.105), (-0.55, 0.205, 0.105),
                (-0.8, 0.23, 0.115), (-length, 0.26, 0.13)]
        n = 20
    rows = []
    ph = 1.7 if name.endswith("grey") else 0.4
    for dz, hw, hd in prof:
        row = []
        for j in range(n + 1):
            a = 2 * math.pi * j / n
            ca, sa = math.cos(a), math.sin(a)
            fold = 1.0
            if slack:
                deep = min(1.0, max(0.0, -dz - 0.08) / 0.5)
                fold = 1.0 - deep * (0.07 + 0.07 * math.cos(7 * a + ph) + 0.03 * math.cos(11 * a + 2 * ph))
            x = hw * math.copysign(abs(ca) ** 0.7, ca) * fold
            y = hd * math.copysign(abs(sa) ** 0.7, sa) * fold
            if y < 0:
                y *= (0.055 / max(hd, 0.055)) if not slack else 0.8
            p = c + s * x + f * y + Vector((0, 0, dz - 0.04))
            row.append(tuple(p))
        rows.append(row)
    lining = K.mat("coat_lining", "coat_lining", 0.9)
    b = K.B([m, lining, K.mat("button", "#1a1410", 0.4)])
    b.grid(rows, 0, smooth=True)
    b.quad([rows[-1][j] for j in range(n, -1, -1)][:-1], 1)
    for sg in (-1, 1):
        if slack:                      # (the sleeves fallen forward on the front, inside its width)
            sh = c + s * sg * 0.07 + f * 0.03 + Vector((0, 0, -0.13))
            cuff = c + s * sg * 0.072 + f * 0.068 + Vector((0, 0, -0.66 - 0.03 * sg))
            rs = 0.042
        else:
            sh = c + s * sg * 0.2 + Vector((0, 0, -0.14))
            cuff = c + s * sg * 0.225 + f * 0.04 + Vector((0, 0, -0.72))
            rs = 0.062
        b.rod(sh, cuff, rs, 0, segs=12)
        b.ball(tuple(sh), rs + 0.002, 0)
        b.cyl(tuple(cuff + Vector((0, 0, -0.01))), rs - 0.004, 0.02, 1, segs=12)
    b.cyl(tuple(c + Vector((0, 0, -0.02))), 0.075 if slack else 0.09, 0.09, 0, r2=0.085 if slack else 0.11, segs=16, caps=False)
    if not slack:
        for sg in (-1, 1):
            fl = c + s * sg * 0.12 + f * 0.106 + Vector((0, 0, -0.68))
            b.box(tuple(fl), tuple(av(s) * 0.17 + av(f) * 0.008 + Vector((0, 0, 0.065))), 0)
            if sg == 1 and name == "coat":
                POINTS["coat_pocket"] = tuple(fl)
        for dz in (-0.22, -0.36, -0.5):
            for sg in (-1, 1):
                b.cyl(tuple(c + s * sg * 0.05 + f * 0.108 + Vector((0, 0, dz))), 0.012, 0.008, 2, axis=tuple(f), segs=10)
    return b.obj(name)


def camcorder_and_backroom(backroom=0.0):
    K.into(C["props"])
    Y = YEAR
    cp = PROPS["camcorder"]
    x, y, z = cp["pos"]
    aim = Vector(cp["aim"])
    head = Vector((x, y, cp["head_z"]))
    d = aim - head
    yaw = math.atan2(d.y, d.x)
    pitch = math.atan2(-d.z, d.xy.length)
    metal = K.mat("tripod", "#2a2a2c", 0.4, metal=0.7)
    body = K.mat("camcorder", "camcorder", 0.45)
    glass = K.mat("lens_glass", "#0a0c14", 0.05, metal=0.3, spec=1.0)
    tb = K.B([metal])
    top = Vector((x, y, cp["head_z"] - 0.1))
    for k in range(3):
        a = yaw + math.pi + (k - 1) * 2 * math.pi / 3
        foot = Vector((x + 0.45 * math.cos(a), y + 0.45 * math.sin(a), PZ))
        tb.rod(top, foot, 0.014, 0)
        tb.rod(top.lerp(foot, 0.55), Vector((x, y, top.z - 0.55)), 0.006, 0, segs=5)
    tb.rod(Vector((x, y, top.z - 0.6)), top + Vector((0, 0, 0.05)), 0.016, 0)
    tb.cyl(tuple(top + Vector((0, 0, 0.05))), 0.04, 0.05, 0, segs=12)
    tb.obj("tripod")
    mount = K.empty("camcorder_mount", tuple(head))
    mount.rotation_euler = (0, pitch, yaw)
    cb = K.B([body, glass, metal])
    cb.box((0, 0, 0), (0.25, 0.1, 0.11), 0)
    cb.cyl((0.155, 0, 0.0), 0.042, 0.07, 0, axis=(1, 0, 0), segs=18)
    cb.cyl((0.2, 0, 0.0), 0.05, 0.03, 0, axis=(1, 0, 0), r2=0.056, segs=18)
    cb.cyl((0.192, 0, 0.0), 0.036, 0.004, 1, axis=(1, 0, 0), segs=18)
    cb.cyl((-0.15, 0.02, 0.05), 0.02, 0.08, 0, axis=(1, 0, 0), segs=10)
    cb.cyl((-0.195, 0.02, 0.05), 0.024, 0.02, 1, axis=(1, 0, 0), segs=10)
    cb.rod((-0.08, 0, 0.055), (-0.08, 0, 0.095), 0.01, 2)
    cb.rod((0.06, 0, 0.055), (0.06, 0, 0.095), 0.01, 2)
    cb.rod((-0.08, 0, 0.095), (0.06, 0, 0.095), 0.012, 0)
    cb.box((0.0, 0.085, 0.01), (0.09, 0.008, 0.065), 0)
    cb.obj("camcorder", parent=mount)
    lcd = K.plane("camcorder_lcd", (0.0, 0.09, 0.01), (0.08, 0.055),
                  K.emit_mat("lcd", "#8aa0b0", 0.6, "tally", base="#101418"), facing="+Y", parent=mount)
    tally = K.B([K.emit_mat("tally_red", "#ff1a10", 40.0, "tally", base="#500808")])
    tally.ball((0.11, -0.035, 0.05), 0.008)
    OBJ["tally"] = tally.obj("tally", parent=mount)
    K.point("tally_glow", tuple(head + Vector((0, 0, 0.06))), 0.02, "#ff2010", group="tally", radius=0.01, cutoff=0.8)
    OBJ["camcorder"] = mount
    POINTS["camcorder_lens"] = tuple(head + Vector((math.cos(yaw), math.sin(yaw), 0)) * 0.2)
    POINTS["tally"] = tuple(head + Vector((0, 0, 0.05)))
    # the back room behind the +X wall: shelves of labelled tapes under a cold tube; a door that can stand ajar
    bd = PROPS["backroom_door"]
    by = bd["pos"][1]
    rx0, rx1, ry0, ry1 = X1 + T, 13.7, 12.6, Y1 + T
    paint = K.paint_mat("backroom_paint", "#5a6058", "#7a7e72", 0.5, max(0.4, Y["stain"]), z_top=3.2, z_span=3.0, seed=14.0)
    rb = K.B([paint, K.mat("backroom_floor", "#3a3836", 0.8)])
    rb.box(((rx0 + rx1) / 2, (ry0 + ry1) / 2, PZ - 0.05), (rx1 - rx0, ry1 - ry0, 0.1), 1)
    rb.box(((rx0 + rx1) / 2, (ry0 + ry1) / 2, 3.35), (rx1 - rx0, ry1 - ry0, 0.2), 0)
    rb.box((rx1 + 0.1, (ry0 + ry1) / 2, 1.7), (0.2, ry1 - ry0, 3.4), 0)
    rb.box(((rx0 + rx1) / 2, ry0 - 0.1, 1.7), (rx1 - rx0 + 0.2, 0.2, 3.4), 0)
    rb.box(((rx0 + rx1) / 2, ry1 + 0.1, 1.7), (rx1 - rx0 + 0.2, 0.2, 3.4), 0)
    rb.obj("backroom")
    dm = K.paint_mat("door_paint", "door", "#4a3a36", Y["fade"], Y["stain"] * 0.3, seed=11.0)
    hinge = K.empty("backroom_hinge", (X1 + 0.05, by + 0.5, PZ))
    db = K.B([dm, K.mat("brass", "brass", 0.4, metal=0.8)])
    db.box((0, -0.5, 1.1), (0.045, 0.98, 2.18), 0)
    db.cyl((-0.035, -0.88, 1.02), 0.03, 0.03, 1, axis=(1, 0, 0), segs=12)
    db.obj("backroom_door", parent=hinge)
    OBJ["backroom_hinge"] = hinge
    fr = K.B([K.mat("door_trim", "#24181a", 0.5)])
    for yy in (by - 0.56, by + 0.56):
        fr.box((X1 - 0.03, yy, PZ + 1.13), (0.06, 0.12, 2.26))
    fr.box((X1 - 0.03, by, PZ + 2.28), (0.06, 1.24, 0.12))
    fr.obj("backroom_frame")
    set_backroom_door(backroom)
    # a caged bulb over the back-room door (lights the camcorder's corner)
    cg = K.B([K.mat("cage", "#1a1a1a", 0.5, metal=0.6), bulb_mats("cage", 16.0)["on"]])
    cg.box((X1 - 0.03, by, PZ + 2.6), (0.04, 0.14, 0.14), 0)
    cg.cyl((X1 - 0.13, by, PZ + 2.6), 0.07, 0.16, 0, axis=(1, 0, 0), segs=10, caps=False)
    cg.ball((X1 - 0.13, by, PZ + 2.6), 0.045, 1)
    cg.obj("backroom_cage_lamp")
    K.point("backroom_cage_light", (X1 - 0.3, by, PZ + 2.55), 22.0, Y["practical"], radius=0.05, shadow=True, cutoff=8.0)
    # shelving: three units along the back wall and two along the side wall, tapes on edge, labels on the spines
    rt = K.rng("ballroom_tapes")
    shelf_m = K.mat("shelf", "shelf", 0.5, metal=0.6)
    tape_m = K.mat("tape_case", "tape", 0.5)
    lab = [K.mat("label_a", "label", 0.8), K.mat("label_b", "#f0e8b0", 0.8), K.mat("label_c", "#d8e0e8", 0.8),
           K.mat("label_dot", "#c03030", 0.7)]
    sb = K.B([shelf_m, tape_m] + lab + [K.mat("scribble", "#202028", 0.7)])

    def tape_unit(front_c, along, face, length=1.0, depth=0.42):
        A, F, fc = Vector(along), Vector(face), Vector(front_c)

        def at(a, d, z):
            return tuple(fc + A * a - F * d + Vector((0, 0, z)))

        def size(a, d, z):
            return tuple(av(A) * a + av(F) * d + Vector((0, 0, z)))
        for a in (-length / 2, length / 2):
            for d in (0.0, depth):
                sb.box(at(a, d, 1.0), size(0.03, 0.03, 2.0), 0)
        for zz in (0.15, 0.55, 0.95, 1.35, 1.75):
            sb.box(at(0, depth / 2, zz), size(length + 0.02, depth + 0.02, 0.02), 0)
            a = -length / 2 + 0.03
            while a < length / 2 - 0.04:
                u = rt.random(4)
                if u[0] < 0.08:
                    a += 0.03
                    continue
                th = 0.026
                sb.box(at(a + th / 2, 0.11, zz + 0.0625), size(th - 0.002, 0.19, 0.105), 1)
                sb.box(at(a + th / 2, 0.012, zz + 0.065), size(th - 0.008, 0.003, 0.07), 2 + int(u[1] * 3))
                if u[2] < 0.15:
                    sb.box(at(a + th / 2, 0.009, zz + 0.09), size(0.012, 0.003, 0.012), 5)
                if u[3] < 0.7:
                    sb.box(at(a + th / 2, 0.0095, zz + 0.075), size(0.004, 0.002, 0.04), 6)
                a += th + 0.001
    for ym in (13.3, 14.35, 15.4):
        tape_unit((rx1 - 0.44, ym, PZ), (0, 1, 0), (-1, 0, 0))
    for xm in (10.95, 12.0):
        tape_unit((xm, ry1 - 0.44, PZ), (1, 0, 0), (0, -1, 0))
    sb.obj("tape_shelves")
    tube = K.B([K.emit_mat("tube", "#e6f0ff", 12.0, "hall", base="#d0d8e0"), K.mat("tube_fix", "#c8c8c4", 0.5)])
    tube.box((12.2, (ry0 + ry1) / 2, 3.2), (0.16, 1.4, 0.06), 1)
    tube.cyl((12.2, (ry0 + ry1) / 2, 3.15), 0.025, 1.3, 0, axis=(0, 1, 0), segs=10)
    tube.obj("backroom_tube")
    K.area("backroom_light", (12.2, (ry0 + ry1) / 2, 3.08), (12.2, (ry0 + ry1) / 2, 0), 70.0, 1.3, "#e6f0ff", size_y=0.15,
           shadow=True, cutoff=6.0)


def dj_booth():
    K.into(C["props"])
    Y = YEAR
    x, y, z = P("dj_booth")
    blk = K.fabric_mat("dj_skirt", "#121012", "#221e20", 0.2, Y["dust"] * 0.4, sheen=0.4)
    top = K.mat("dj_top", "#1a1614", 0.5)
    alu = K.mat("laptop", "laptop", 0.35, metal=0.8)
    plastic = K.mat("controller", "#1e1e22", 0.5)
    knob = K.mat("knob", "#8a8a8e", 0.4, metal=0.6)
    b = K.B([blk, top, alu, plastic, knob])
    th = 0.92
    b.box((x, y, z + th - 0.02), (1.7, 0.72, 0.04), 1)
    b.box((x, y - 0.35, z + th / 2), (1.72, 0.03, th - 0.04), 0)
    for s in (-1, 1):
        b.box((x + s * 0.85, y, z + th / 2), (0.03, 0.72, th - 0.04), 0)
    tz = z + th
    # controller with two platters and a row of knobs and faders
    b.box((x - 0.12, y + 0.05, tz + 0.03), (0.6, 0.32, 0.05), 3)
    for s in (-1, 1):
        b.cyl((x - 0.12 + s * 0.19, y + 0.05, tz + 0.06), 0.085, 0.012, 4, segs=24)
    for k in range(6):
        b.cyl((x - 0.2 + k * 0.032, y - 0.05, tz + 0.065), 0.009, 0.02, 4, segs=8)
    for k in range(3):
        b.box((x - 0.15 + k * 0.05, y + 0.12, tz + 0.058), (0.012, 0.05, 0.01), 4)
    # laptop on a stand, screen toward the DJ (+Y)
    lx, ly = x + 0.42, y + 0.02
    b.box((lx, ly, tz + 0.09), (0.2, 0.18, 0.16), 4, rot=(-0.3, 0, 0))
    b.box((lx, ly - 0.02, tz + 0.18), (0.34, 0.24, 0.014), 2, rot=(-0.3, 0, 0))
    b.box((lx, ly - 0.15, tz + 0.33), (0.34, 0.012, 0.23), 2, rot=(0.22, 0, 0))
    # headphones, cables
    b.cyl((x - 0.62, y + 0.15, tz + 0.03), 0.07, 0.035, 3, axis=(0, 0, 1), segs=14)
    b.cyl((x - 0.5, y + 0.2, tz + 0.03), 0.065, 0.035, 3, segs=14)
    b.rod((x - 0.62, y + 0.15, tz + 0.05), (x - 0.5, y + 0.2, tz + 0.05), 0.012, 3)
    for k in range(3):
        b.rod((x + 0.3 - 0.2 * k, y + 0.3, tz), (x + 0.2 - 0.25 * k, y + 0.38, z + 0.02), 0.006, 3, segs=5)
    b.obj("dj_booth")
    # the laptop screen: one material, colour switched between the music app (lit) and the green status page (cut)
    m = K._new_mat("laptop_screen")
    N = K.Nodes(m)
    out = N.n("ShaderNodeOutputMaterial")
    em = N.n("ShaderNodeEmission", Strength=1.6)
    tc = N.n("ShaderNodeTexCoord")
    sep = N.n("ShaderNodeSeparateXYZ", Vector=tc.outputs["Generated"])
    bars = N.maprange(N.n("ShaderNodeTexWave", Vector=tc.outputs["Generated"], Scale=6.0).outputs["Fac"], 0.4, 0.6)
    app = N.mix(K.lin("#1a2230"), K.lin("#6a8ab0"), N.math("MULTIPLY", bars, N.maprange(sep.outputs["Z"], 0.35, 0.3)))
    green = N.mix(K.lin("#3fbf6a"), K.lin("#e8f4ec"), N.maprange(sep.outputs["Z"], 0.62, 0.6))
    sel = N.mix(app, green, 0.0)
    N.link(sel, em.inputs["Color"])
    N.link(em.outputs[0], out.inputs["Surface"])
    K.REG["laptop"] = (sel.node.inputs[0], em.inputs["Strength"], 1.6, 2.6)
    scr = K.plane("laptop_screen", (lx, ly - 0.143, tz + 0.33), (0.31, 0.2), m, facing="+Y")
    scr.rotation_euler.x = 0.22
    OBJ["laptop_screen"] = scr
    K.area("laptop_light_lit", (lx, ly - 0.1, tz + 0.34), (lx - 0.3, ly + 0.8, tz + 0.65), 3.0, 0.3, "#8aa6d0", size_y=0.2,
           group="laptop_lit", shadow=False, cutoff=3.0)
    K.area("laptop_light_cut", (lx, ly - 0.1, tz + 0.34), (lx - 0.3, ly + 0.8, tz + 0.65), 7.0, 0.3, "#4adf7a", size_y=0.2,
           group="laptop_cut", shadow=False, cutoff=3.5)
    # the small monitor (the camcorder's feed: placeholder picture of a figure), at the table's -X end, turned to the DJ
    mx, my = P("dj_monitor")[:2]
    tgt = Vector((x, P("dj")[1], z + 1.62))
    mon = K.empty("dj_monitor_mount", (mx, my, tz))
    d = tgt - Vector((mx, my, tz + 0.25))
    mon.rotation_euler.z = math.atan2(d.y, d.x) - math.pi / 2
    mb = K.B([plastic, K.mat("monitor_bezel", "#141416", 0.4)])
    mb.box((0, 0, 0.005), (0.18, 0.14, 0.01), 0)
    mb.rod((0, 0, 0.0), (0, -0.01, 0.12), 0.015, 0)
    mb.box((0, -0.01, 0.24), (0.36, 0.035, 0.26), 1)
    mb.obj("dj_monitor", parent=mon)
    feed = K.gradient_emit("monitor_feed", [(0.0, "#1a2420"), (1.0, "#3a4a46")], 1.3, "hall")
    K.plane("dj_monitor_screen", (0, 0.009, 0.245), (0.32, 0.22), feed, facing="+Y", parent=mon)
    fig = K.B([K.emit_mat("monitor_figure", "#a8bab4", 1.6, "hall")])
    fig.ball((0.02, 0.011, 0.3), 0.012)
    fig.box((0.02, 0.011, 0.255), (0.022, 0.001, 0.07))
    fig.box((0.0, 0.011, 0.235), (0.012, 0.001, 0.05), rot=(0, 0.4, 0))
    fig.obj("dj_monitor_figure", parent=mon)
    OBJ["dj_monitor"] = mon
    # the gooseneck lamp
    gl = K.B([K.mat("lamp_black", "#141414", 0.4, metal=0.5), K.emit_mat("dj_lamp", YEAR["practical"], 8.0, "hall")])
    gl.cyl((x - 0.78, y + 0.25, tz + 0.01), 0.05, 0.02, 0, segs=12)
    gl.rod((x - 0.78, y + 0.25, tz), (x - 0.72, y + 0.15, tz + 0.32), 0.008, 0)
    gl.rod((x - 0.72, y + 0.15, tz + 0.32), (x - 0.6, y + 0.05, tz + 0.35), 0.008, 0)
    gl.cyl((x - 0.58, y + 0.04, tz + 0.33), 0.035, 0.06, 0, axis=(0.3, -0.2, -1), segs=10)
    gl.ball((x - 0.575, y + 0.035, tz + 0.305), 0.015, 1)
    gl.obj("dj_lamp")
    K.spot("dj_lamp_light", (x - 0.57, y + 0.03, tz + 0.3), (x - 0.25, y - 0.05, tz), 6.0, YEAR["practical"], 70,
           radius=0.02, shadow=True, cutoff=3.0)
    POINTS["dj_laptop_screen"] = tuple(scr.location)
    POINTS["dj_monitor_screen"] = (mx, my, tz + 0.245)


def wall_clock(hhmm):
    K.into(C["props"])
    cx, cy, cz = P("wall_clock")
    R = PROPS["wall_clock"]["radius"]
    face = K.paint_mat("clock_face", "clock_face", "#d8c8a0", YEAR["fade"] * 0.5, YEAR["stain"] * 0.35, z_top=cz + R,
                       z_span=2 * R, seed=15.0, bump=0.0, scale=3.0)
    rim = K.mat("clock_rim", "clock_rim", 0.4, metal=0.4)
    ink = K.mat("clock_ink", "#141010", 0.5)
    b = K.B([face, rim, ink])
    xf = cx - 0.01                                      # the face's front plane; the wall is at X0
    b.cyl(((X0 + xf) / 2, cy, cz), R + 0.07, xf - X0 - 0.01, 1, axis=(1, 0, 0), segs=48)
    b.cyl((xf - 0.005, cy, cz), R, 0.01, 0, axis=(1, 0, 0), segs=48)
    b.cyl((xf + 0.02, cy, cz), R + 0.07, 0.05, 1, axis=(1, 0, 0), r2=R + 0.015, segs=48, caps=False)
    for k in range(60):
        a = k * math.pi / 30
        big = k % 5 == 0
        rr = R - (0.07 if big else 0.04)
        b.box((xf + 0.002, cy + rr * math.sin(a), cz + rr * math.cos(a)), (0.004, 0.012 if big else 0.005, 0.07 if big else 0.025), 2,
              rot=(-a, 0, 0))
    b.obj("wall_clock")
    for num, k in (("XII", 0), ("III", 3), ("VI", 6), ("IX", 9)):
        a = k * math.pi / 6
        rr = R - 0.17
        K.text(f"clock_{num}", num, (xf + 0.003, cy + rr * math.sin(a), cz + rr * math.cos(a)), 0.1, ink, facing="+X")
    hands = {}
    for nm, L, w, dx in (("hour", 0.27, 0.036, 0.008), ("minute", 0.42, 0.022, 0.016)):
        hb = K.B([ink])
        hb.box((0, 0, L / 2 - 0.04), (0.006, w, L + 0.08))
        hb.box((0, 0, L - 0.06), (0.006, w * 1.8, 0.05), rot=(0.785, 0, 0))
        hands[nm] = hb.obj(f"clock_{nm}", (xf + dx, cy, cz))
    cap = K.B([ink])
    cap.cyl((xf + 0.022, cy, cz), 0.025, 0.012, 0, axis=(1, 0, 0), segs=16)
    cap.obj("clock_cap")
    OBJ["clock_hour"], OBJ["clock_minute"] = hands["hour"], hands["minute"]
    set_clock(hhmm)


def folding_chair():
    K.into(C["props"])
    x, y, z = P("folding_chair")
    rz = math.radians(PROPS["folding_chair"]["rot_z_deg"])
    metal = K.mat("folding_chair", "folding_chair", 0.45, metal=0.6)
    seat = K.mat("folding_seat", "#5a5c60", 0.55, metal=0.3)
    b = K.B([metal, seat])
    b.box((0, 0.02, 0.455), (0.42, 0.4, 0.025), 1, rot=(0.05, 0, 0))
    b.box((0, -0.215, 0.83), (0.4, 0.02, 0.2), 1, rot=(-0.12, 0, 0))
    for s in (-1, 1):
        b.rod((s * 0.205, -0.22, 0.95), (s * 0.215, 0.24, 0.0), 0.011, 0)
        b.rod((s * 0.195, 0.16, 0.45), (s * 0.205, -0.3, 0.0), 0.011, 0)
        b.rod((s * 0.2, 0.2, 0.45), (s * 0.2, -0.2, 0.45), 0.009, 0)
    b.rod((-0.215, 0.2, 0.08), (0.215, 0.2, 0.08), 0.008, 0)
    b.rod((-0.205, -0.27, 0.06), (0.205, -0.27, 0.06), 0.008, 0)
    OBJ["folding_chair"] = b.obj("folding_chair", (x, y, z), rz)
    POINTS["folding_chair_seat"] = (x, y, z + 0.46)


def banner_rig(unroll=0.0, show_rig=True):
    K.into(C["props"])
    bp = PROPS["banner"]
    x, y, z = bp["pos"]
    w = bp["width"]
    metal = K.mat("banner_roller", "#3a3a3c", 0.5, metal=0.4)
    cable = K.mat("wire", "#141414", 0.6)
    b = K.B([metal, cable])
    b.cyl((x, y, z), 0.06, w + 0.1, 0, axis=(1, 0, 0), segs=16)
    for s in (-1, 1):
        b.cyl((x + s * (w / 2 + 0.07), y, z), 0.075, 0.04, 0, axis=(1, 0, 0), segs=16)
        b.rod((x + s * (w / 2 - 0.2), y, z + 0.06), (x + s * (w / 2 - 0.2), y, CEIL - 0.6), 0.004, 1, segs=4)
    b.obj("banner_roller")
    cloth = K.mat("banner_cloth", "banner", 0.85, emit=0.05)
    # the cloth: a unit-height plane hanging from the roller, scaled by the unroll
    pl = K.plane("banner", (x, y - 0.065, 0), (w - 0.1, 1.0), cloth, facing="-Y")
    me = pl.data
    for v in me.vertices:
        v.co.z -= 0.5
    pl.location.z = z - 0.02
    wb = K.B([metal])
    wb.cyl((0, 0, 0), 0.02, w - 0.06, 0, axis=(1, 0, 0), segs=10)
    OBJ["banner_weight"] = wb.obj("banner_weight", (x, y - 0.065, z - 0.05))
    OBJ["banner"] = pl
    OBJ["banner_rig"] = show_rig
    for o in (bpy.data.objects[K.PRE + "banner_roller"], OBJ["banner_weight"]):
        o.hide_render = o.hide_viewport = not show_rig
    set_banner(unroll)


def phone(phone_at=None, face_at=None):
    """Her phone's glow for the break (S9.9): a slab with a lit screen and a soft area light toward the face point.
    Hidden in every state but dark_phone."""
    K.into(C["props"])
    pp = Vector(phone_at or PROPS["phone"]["pos"])
    fp = Vector(face_at or PROPS["phone"]["face"])
    mount = K.empty("phone_mount", tuple(pp))
    mount.rotation_euler = K.look_rot(pp, fp)
    mount.rotation_euler.rotate_axis("X", math.pi)
    b = K.B([K.mat("phone_body", "#101012", 0.3, metal=0.5), K.emit_mat("phone_screen", "#dfe8ff", 3.0, "phone", base="#0a0a0c")])
    b.box((0, 0, 0), (0.075, 0.155, 0.008), 0)
    b.box((0, 0, 0.0045), (0.068, 0.145, 0.001), 1)
    o = b.obj("phone", parent=mount)
    lo = K.area("phone_light", tuple(pp + (fp - pp).normalized() * 0.02), tuple(fp), 0.5, 0.07, "#dfe8ff", group="phone",
                size_y=0.15, shadow=False, cutoff=4.0, volume=0.0)
    K.REG["hide"].append((o, "phone"))
    OBJ["phone"] = mount
    POINTS["phone"], POINTS["face"] = tuple(pp), tuple(fp)
    return lo


# ---------------------------------------------------------------- exterior: the street, the facade, the apartment

def exterior():
    K.into(C["exterior"])
    Y = YEAR
    sz = LAY["street_z"]
    fx = LAY["facade_x"]
    ap = LAY["apartment"]
    # the sky seen through the glass: an emissive cylinder kept out of the light probes
    sky = K.gradient_emit("sky", [(0.0, "sky_horizon"), (0.3, "sky_top"), (1.0, "sky_top")], 1.0, None)
    sd = K.B([sky])
    sd.cyl((0, 0, 30), 90.0, 90.0, 0, segs=48, caps=False, smooth=True)
    K.no_probe(sd.obj("sky_dome"))
    gnd = K.B([K.mat("street", "street", 0.45), K.mat("sidewalk", "sidewalk", 0.8), K.mat("kerb", "#5a5a58", 0.7),
               K.emit_mat("road_line", "#c8b060", 0.0, None, base="#a89858")])
    gnd.box((25.0, 0, sz - 0.1), (40.0, 120.0, 0.2), 0)
    gnd.box((X1 + T + 1.6, 0, sz + 0.07), (3.2, 120.0, 0.14), 1)
    gnd.box((fx - 1.6, 0, sz + 0.07), (3.2, 120.0, 0.14), 1)
    for k in range(-12, 13):
        gnd.box(((X1 + T + fx) / 2, k * 4.0, sz + 0.003), (0.12, 2.0, 0.006), 3)
    gnd.box((-25.0, 0, sz - 0.1), (30.0, 120.0, 0.2), 0)
    gnd.obj("street")
    # the facade across the street: brick, stone sills and lintels, string courses, a cornice; one real opening (the
    # apartment window), the rest are glass planes, lit or dark by year
    brick = K.brick_mat("brick")
    stone = K.mat("stone", "#8a8478", 0.8)
    fb = K.B([brick, stone])
    a0, a1 = ap["y"] - ap["width"] / 2, ap["y"] + ap["width"] / 2
    wall_run(fb, "y", fx, +1, (-40.0, 40.0), [(a0, a1, ap["z"][0], ap["z"][1], False)], zlo=sz, zhi=12.6, mi_lo=0, mi_hi=0,
             z_split=-99.0, thick=0.6)
    fb.box((fx - 0.2, 0, 12.75), (0.5, 80.0, 0.3), 1)
    for zz in (-1.3, 2.95, 6.55, 10.15):
        fb.box((fx - 0.06, 0, zz), (0.12, 80.0, 0.14), 1)
    rf = K.rng("ballroom_facade")
    cols = [-22.5 + 3.0 * k for k in range(16)]
    floors = [ap["z"][0], ap["z"][0] + 3.6, ap["z"][0] + 7.2]
    wh = ap["z"][1] - ap["z"][0]
    dark = K.glass_mat("facade_dark", alpha=1.0, tint="#0a0c10")
    warm = K.gradient_emit("facade_warm", [(0.0, "#5a3010"), (0.7, "#c88a4a"), (1.0, "#e8b878")], 1.4, "street")
    cool = K.gradient_emit("facade_cool", [(0.0, "#101a30"), (0.8, "#5070b0"), (1.0, "#7890c8")], 1.2, "street")
    shop = K.gradient_emit("facade_shop", [(0.0, "#2a2a2a"), (1.0, "#6a6458")], 0.6, "street")
    pb = K.B([dark, warm, cool, shop])
    draws = rf.random((len(cols), len(floors), 2))
    for i, yy in enumerate(cols):
        for j, z0 in enumerate(floors):
            if j == 0 and abs(yy - ap["y"]) < 0.01:
                continue
            u = draws[i, j]
            mi = 0
            if u[0] < Y["facade_lit"]:
                mi = 2 if u[1] < Y["facade_cool"] else 1
            pb.box((fx - 0.005, yy, z0 + wh / 2), (0.01, 1.3, wh), mi)
            fb.box((fx - 0.08, yy, z0 - 0.06), (0.16, 1.5, 0.1), 1)
            fb.box((fx - 0.05, yy, z0 + wh + 0.1), (0.1, 1.5, 0.2), 1)
        if i % 3 == 1:
            pb.box((fx - 0.005, yy, sz + 1.6), (0.01, 2.4, 2.4), 3)
    pb.obj("facade_windows")
    fb.box((fx - 0.08, ap["y"], ap["z"][0] - 0.06), (0.16, 1.5, 0.1), 1)
    fb.box((fx - 0.05, ap["y"], ap["z"][1] + 0.1), (0.1, 1.5, 0.2), 1)
    fb.obj("facade")
    # the apartment: a real room behind the one opening; dark (2015), a faint blue glow (2025), lit blue with one
    # still seated figure (2026). Its light is the "apartment" group: it never goes dark once lit (brief).
    rx0, rx1 = fx + 0.6, fx + 4.2
    ry0, ry1 = ap["y"] - 2.2, ap["y"] + 2.2
    rz0 = ap["z"][0] - 0.7
    wall = K.mat("apartment_wall", "apartment_wall" if Y["apartment"] != "dark" else "#2a2a2e", 0.85)
    rb = K.B([wall, K.mat("apartment_floor", "#3a3430", 0.7)])
    rb.box(((rx0 + rx1) / 2, (ry0 + ry1) / 2, rz0 - 0.05), (rx1 - rx0, ry1 - ry0, 0.1), 1)
    rb.box(((rx0 + rx1) / 2, (ry0 + ry1) / 2, rz0 + 2.9), (rx1 - rx0, ry1 - ry0, 0.1), 0)
    rb.box((rx1 + 0.05, (ry0 + ry1) / 2, rz0 + 1.45), (0.1, ry1 - ry0, 3.0), 0)
    rb.box(((rx0 + rx1) / 2, ry0 - 0.05, rz0 + 1.45), (rx1 - rx0, 0.1, 3.0), 0)
    rb.box(((rx0 + rx1) / 2, ry1 + 0.05, rz0 + 1.45), (rx1 - rx0, 0.1, 3.0), 0)
    rb.obj("apartment_room")
    g = K.plane("apartment_glass", (fx + 0.3, ap["y"], (ap["z"][0] + ap["z"][1]) / 2), (ap["width"], wh),
                K.glass_mat("apartment_glass", alpha=0.16, tint="#0a0c10"), facing="-X")
    g.visible_shadow = False
    fr = K.B([stone])
    fr.box((fx + 0.28, ap["y"], ap["z"][0] + wh * 0.55), (0.05, ap["width"], 0.05))
    fr.box((fx + 0.28, ap["y"], (ap["z"][0] + ap["z"][1]) / 2), (0.05, 0.05, wh))
    fr.obj("apartment_frame")
    mode = Y["apartment"]
    POINTS["apartment_window"] = (fx, ap["y"], (ap["z"][0] + ap["z"][1]) / 2)
    if mode != "dark":
        lvl = 1.0 if mode == "lit" else 0.28
        K.area("apartment_glow", (rx1 - 0.15, ap["y"] + 0.4, rz0 + 1.3), (rx0, ap["y"] + 0.2, rz0 + 1.2), 60.0 * lvl, 1.8,
               "#3a64ff", group="apartment", size_y=1.4, shadow=True)
        if mode == "lit":           # 2026: the screen he faces is in view behind him; 2025 only its glow on the walls
            K.plane("apartment_screen", (rx1 - 0.06, ap["y"] + 0.4, rz0 + 1.2), (1.0, 0.6),
                    K.emit_mat("apartment_screen", "#5a80ff", 3.0 * lvl, "apartment"), facing="-X")
    if mode == "lit":
        OBJ["apartment_figure_spot"] = (fx + 1.3, ap["y"] - 0.15, rz0)
    # the street lamps: sodium in 2015, white LED later; with shadows, so their light comes in through the windows
    pole = K.mat("pole", "#2a2c2e", 0.5, metal=0.6)
    head = K.emit_mat("lamp_head", Y["street"], 14.0, "street", base="#3a3a3a")
    lb = K.B([pole, head])
    for (lx, ly, arm) in ((fx - 2.6, -13.0, -1), (fx - 2.6, 5.0, -1), (fx - 2.6, 23.0, -1), (X1 + T + 2.4, -8.0, 1),
                          (X1 + T + 2.4, 10.0, 1)):
        top = sz + 7.2
        lb.rod((lx, ly, sz), (lx, ly, top), 0.08, 0)
        lb.rod((lx, ly, top), (lx + arm * 1.4, ly, top + 0.3), 0.05, 0)
        lb.box((lx + arm * 1.6, ly, top + 0.25), (0.6, 0.28, 0.14), 0)
        lb.box((lx + arm * 1.6, ly, top + 0.17), (0.5, 0.22, 0.02), 1)
        K.spot(f"street_lamp_{lx:.0f}_{ly:.0f}", (lx + arm * 1.6, ly, top + 0.1), (lx + arm * 3.0, ly, sz), 800.0, Y["street"], 130,
               group="street", blend=0.7, radius=0.2, shadow=True, volume=0.0)
    lb.obj("street_lamps")
    # a soft fill on the facade from the street (shop windows, lamps further along): the bricks read at night
    K.area("facade_fill", (fx - 9.0, 0.0, sz + 3.0), (fx, 0.0, sz + 6.0), 900.0, 40.0, Y["street"], group="street", size_y=10.0,
           shadow=False, spec=0.2, volume=0.0)
    # the street's glow into the hall through each +X window (soft, shadowed): the only light when the hall's go
    for i, c in enumerate(LAY["lower_windows"]["E"]):
        K.area(f"street_spill_{i}", (X1 + 1.2, c, 2.6), (X1 - 4.0, c - 0.6, 0.6), 110.0, 1.2, Y["street"], group="street_spill",
               size_y=2.2, shadow=True, volume=0.6)
    # the alley behind the -X wall, the lobby side: a dark brick wall, one weak lamp
    ab = K.B([K.brick_mat("brick_alley", "#3a2a24", "#2a2624")])
    ab.box((X0 - 4.5, 0, 3.0), (0.4, 50.0, 16.0))
    ab.obj("alley_wall")
    K.point("alley_lamp", (X0 - 3.5, -4.0, 4.5), 60.0, Y["street"], group="street", radius=0.1, shadow=True, volume=0.0)


# ---------------------------------------------------------------- people for scale

def people():
    K.into(C["people"])
    lst = [p for p in CFG["people"]["list"] if str(YEAR["_year"]) in p["years"]]
    names = [f"fig_{p['who']:02d}_{p['pose']}" for p in lst]
    figure = OBJ.get("apartment_figure_spot")
    apt = f"fig_{CFG['people'].get('apartment_who', 17):02d}_seated_phone"   # M5: swapped off the Follow's fig 17
    if figure:
        names.append(apt)
    if not K.FIGS.exists():
        return
    lib = K.load_people(names)
    for p, nm in zip(lst, names):
        if nm not in lib:
            continue
        if "table" in p:
            side, idx = p["table"]
            loc, rz, tc = SEATS[(side, idx, p["seat"])]
            o = K.person(p["name"], lib[nm], (loc[0], loc[1], PZ), K.facing(loc, tc))
        else:
            o = K.person(p["name"], lib[nm], tuple(p["pos"]), K.facing(p["pos"], p["face"]))
        OBJ["person_" + p["name"]] = o
    if figure and apt in lib:
        K.into(C["exterior"])
        rz = 0.35                     # in profile to the street (facing +Y), turned a little toward the window
        o = K.person("apartment_figure", lib[apt], figure, rz)
        OBJ["apartment_figure"] = o
        ch = K.B([K.mat("apt_chair", "#18161a", 0.6)])
        ch.box((0, -0.05, 0.45), (0.45, 0.42, 0.05))
        ch.box((0, -0.26, 0.8), (0.45, 0.04, 0.7))
        for sx in (-0.2, 0.2):
            for sy in (-0.24, 0.14):
                ch.box((sx, sy, 0.22), (0.03, 0.03, 0.44))
        ch.obj("apartment_chair", figure, rot_z=rz)


# ---------------------------------------------------------------- state and prop setters

def _key(target, path, frame):
    if frame is not None:
        target.keyframe_insert(path, frame=frame)


def apply_state(state, frame=None):
    """Set every light group for a state ("lit", "lights_cut", "dark_phone"); keyed at frame if given."""
    S = CFG["states"][state]
    STATE["state"] = state
    for o, g, e in K.REG["lights"]:
        o.data.energy = e * S.get(g, 1.0)
        _key(o.data, "energy", frame)
    for sock, g, s in K.REG["emit"]:
        sock.default_value = s * (S.get(g, 1.0) if g else 1.0)
        _key(sock, "default_value", frame)
    if "laptop" in K.REG:
        fac, stren, s_lit, s_cut = K.REG["laptop"]
        fac.default_value = 1.0 if S["laptop_cut"] > 0 else 0.0
        stren.default_value = s_lit * S["laptop_lit"] + s_cut * S["laptop_cut"]
        _key(fac, "default_value", frame)
        _key(stren, "default_value", frame)
    for o, g in K.REG["hide"]:
        o.hide_render = S.get(g, 0.0) == 0.0
        o.hide_viewport = o.hide_render
        _key(o, "hide_render", frame)
    if K.REG["world"]:
        sock, s = K.REG["world"]
        sock.default_value = s * S["world"]
        _key(sock, "default_value", frame)
    if "haze" in OBJ and OBJ["haze"] is not None:
        pass


def set_clock(hhmm, frame=None):
    h, m = (int(v) for v in hhmm.split(":"))
    a_min = m / 60 * 2 * math.pi
    a_hr = ((h % 12) + m / 60) / 12 * 2 * math.pi
    OBJ["clock_minute"].rotation_euler.x = -a_min
    OBJ["clock_hour"].rotation_euler.x = -a_hr
    _key(OBJ["clock_minute"], "rotation_euler", frame)
    _key(OBJ["clock_hour"], "rotation_euler", frame)
    OBJ["clock_time"] = hhmm


def set_banner(u, frame=None):
    u = max(0.0, min(1.0, u))
    drop = PROPS["banner"]["drop"] * u
    pl, wt = OBJ["banner"], OBJ["banner_weight"]
    pl.scale.z = max(drop, 1e-3)
    pl.hide_render = u <= 0.001
    wt.location.z = PROPS["banner"]["pos"][2] - 0.05 - drop
    _key(pl, "scale", frame)
    _key(pl, "hide_render", frame)
    _key(wt, "location", frame)


def set_exit(u, frame=None):
    """The EXIT sign's level 0..1 on top of the state (S6.7, "the exit sign, flickering": key a few frames of 0.2-1)."""
    m = CFG["states"][STATE["state"]].get("exit", 1.0) * u
    for o, g, e in K.REG["lights"]:
        if g == "exit":
            o.data.energy = e * m
            _key(o.data, "energy", frame)
    for sock, g, s in K.REG["emit"]:
        if g == "exit":
            sock.default_value = s * m
            _key(sock, "default_value", frame)


def set_backroom_door(u, frame=None):
    OBJ["backroom_hinge"].rotation_euler.z = u * math.pi / 2
    _key(OBJ["backroom_hinge"], "rotation_euler", frame)


def set_door(u, frame=None):
    OBJ["door_hinge"].rotation_euler.z = OBJ.get("door_hinge_sign", -1.0) * u * math.radians(100)
    _key(OBJ["door_hinge"], "rotation_euler", frame)


def set_door_sign(on, frame=None):
    """The "Cover +$3/mo" card and its tape (lead agent's fix after review): the price rise is Verse 2's (F3, S5.2), so
    the card is up from 2019, not in 2015. Keyable, so the animatic can put it up on S5.2."""
    for o in (OBJ["door_sign"], OBJ["door_sign_tape"]):
        o.hide_render = o.hide_viewport = not on
        if frame is not None:
            o.keyframe_insert("hide_render", frame=frame)
            o.keyframe_insert("hide_viewport", frame=frame)


def haze_volume(density):
    """A faint haze in the hall's air (dust, more by year), so the bulbs and the wash read as light in a room."""
    if not density:
        return None
    K.into(C["shell"])
    m = K._new_mat("haze")
    N = K.Nodes(m)
    out = N.n("ShaderNodeOutputMaterial")
    v = N.n("ShaderNodeVolumePrincipled", Density=density)
    v.inputs["Color"].default_value = K.lin("#d8d0c8")
    N.link(v.outputs[0], out.inputs["Volume"])
    o = K.box("haze", (0, (Y0 + STG["y"][1]) / 2, CEIL / 2), (X1 - X0, STG["y"][1] - Y0, CEIL), m)
    o.visible_shadow = False
    K.no_probe(o)
    return o


# ---------------------------------------------------------------- build

def build(year="2015", state="lit", into_current=False, clock=None, banner=0.0, backroom_door=None, door_open=0.0,
          people_on=True, phone_at=None, face_at=None, haze=None, door_sign=None, **kw):
    """Build the hall for a year and a light state. Returns named cameras, key points and object handles."""
    year = str(year)
    people_on = kw.get("people", people_on)
    if not into_current:
        bpy.ops.wm.read_factory_settings(use_empty=True)
    K.reset_registry()
    OBJ.clear()
    POINTS.clear()
    SEATS.clear()
    YEAR.clear()
    YEAR.update(CFG["years"][year])
    YEAR["_year"] = year
    root = bpy.data.collections.new(K.PRE + "ballroom")
    bpy.context.scene.collection.children.link(root)
    K.COLL["root"], K.COLL["cur"] = root, None
    C.clear()
    for nm in ("shell", "ornament", "fixtures", "dressing", "props", "people", "exterior", "cameras"):
        C[nm] = K.collection(nm, root)
    t0 = time.time()
    shell()
    mezzanine()
    stage()
    windows()
    stair()
    tables()
    bar()
    fixtures()
    neglect()
    door_and_coat(door_open)
    set_door_sign(year != "2015" if door_sign is None else door_sign)
    camcorder_and_backroom(YEAR["backroom_door"] if backroom_door is None else backroom_door)
    dj_booth()
    wall_clock(clock or YEAR["clock"])
    folding_chair()
    banner_rig(banner, show_rig=YEAR.get("banner_rig", False) or banner > 0)
    phone(phone_at, face_at)
    exterior()
    if people_on:
        people()
    OBJ["haze"] = haze_volume(YEAR["haze"] if haze is None else haze)
    w = YEAR["world"]
    K.world(w["color"], w["strength"])
    K.into(C["cameras"])
    cams = {}
    for name, c in CFG["cameras"].items():
        if name.startswith("_"):
            continue
        cams[name] = K.camera(name, c["loc"], c.get("target"), c["lens"], c.get("rot_deg"))
    apply_state(state)
    K.into(None)
    # key points for the lead and the dance part
    for name, p in PROPS.items():
        if name.startswith("_") or name in POINTS:
            continue
        POINTS[name] = tuple(p["pos"]) if not isinstance(p["pos"][0], list) else [tuple(v) for v in p["pos"]]
    POINTS["dj_face"] = (P("dj")[0], P("dj")[1], PROPS["dj"]["face_z"])
    POINTS["instructor"] = (K.WORLD["class_line"]["instructor"]["x"], K.WORLD["class_line"]["instructor"]["y"], 0.0)
    bpy.context.view_layer.update()
    OBJ["_build_s"] = time.time() - t0
    return {"cameras": cams, "points": dict(POINTS), "objects": dict(OBJ), "collection": root, "year": year, "state": state}


# ---------------------------------------------------------------- the board (CLI)

def lane_check():
    """Set geometry inside any dance lane's space (x within the slot +- 1.2 m, y within 1.0 m of a lane, z 0.01 to
    2.6 m), by vertex: should be none, since the dancers are the other part's."""
    import numpy as np
    cl = K.WORLD["class_line"]
    half = cl["slot_half_length"] + 1.2
    lanes = np.array(cl["lane_y"])
    bad = {}
    dg = bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:
        if not o.name.startswith(K.PRE) or o.type != "MESH" or o.hide_render or o.name in (K.PRE + "haze", K.PRE + "sky_dome"):
            continue
        me = o.evaluated_get(dg).data
        n = len(me.vertices)
        if not n:
            continue
        co = np.empty(n * 3)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        M = np.array(o.matrix_world)
        w = co @ M[:3, :3].T + M[:3, 3]
        near = np.min(np.abs(w[:, 1:2] - lanes[None, :]), axis=1) < 1.0
        inside = (np.abs(w[:, 0]) < half) & (w[:, 2] > 0.01) & (w[:, 2] < 2.6) & near
        if inside.any():
            bad[o.name] = int(inside.sum())
    return bad


def render_to(cam, path):
    sc = bpy.context.scene
    sc.camera = cam
    sc.render.filepath = str(path)
    t = time.time()
    bpy.ops.render.render(write_still=True)
    return time.time() - t


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--board", action="store_true")
    ap.add_argument("--props", action="store_true")
    ap.add_argument("--years", default=",".join(CFG["board"]["years"]))
    ap.add_argument("--views", default="")
    ap.add_argument("--no-dark", action="store_true")
    ap.add_argument("--size", default="x".join(str(v) for v in CFG["look"]["size"]))
    ap.add_argument("--samples", type=int, default=CFG["look"]["samples"])
    ap.add_argument("--out", default="renders/m3/ballroom")
    ap.add_argument("--no-sheet", action="store_true")
    ap.add_argument("--save", default="")
    a = ap.parse_args(argv)
    out = ROOT / a.out
    (out / "board").mkdir(parents=True, exist_ok=True)
    (out / "props").mkdir(parents=True, exist_ok=True)
    size = tuple(int(v) for v in a.size.split("x"))
    views = [v for v in (a.views.split(",") if a.views else CFG["board"]["views"]) if v]
    years = [y for y in a.years.split(",") if y]
    log = {"size": size, "samples": a.samples, "renders": [], "builds": [], "bulbs": {}, "lane_check": {}}
    tstart = time.time()
    for year in years:
        tb = time.time()
        info = build(year, "lit")
        K.render_settings(size, a.samples, YEAR["exposure"])
        K.bloom(**CFG["look"]["bloom"])
        log["builds"].append({"year": year, "s": round(time.time() - tb, 1), "objects": len(bpy.data.objects),
                              "lights": sum(1 for o in bpy.data.objects if o.type == "LIGHT")})
        log["bulbs"][year] = {k: OBJ.get(k) for k in ("frieze_bulbs", "arch_bulbs", "chandelier_bulbs", "string_bulbs")}
        log["lane_check"][year] = lane_check()
        print(f"BALLROOM build {year}: {time.time() - tb:.1f} s, {len(bpy.data.objects)} objects, "
              f"lane check {log['lane_check'][year]}", flush=True)
        if a.save:
            Path(a.save).mkdir(parents=True, exist_ok=True)
            bpy.ops.wm.save_as_mainfile(filepath=str(Path(a.save).resolve() / f"ballroom_{year}.blend"))
        if a.board:
            for v in views:
                p = out / "board" / f"{v}_{year}_lit.png"
                s = render_to(info["cameras"][v], p)
                log["renders"].append({"file": str(p.relative_to(ROOT)), "s": round(s, 1)})
                print(f"BALLROOM render {p.name}: {s:.1f} s", flush=True)
            if not a.no_dark:
                base_expo = bpy.context.scene.view_settings.exposure
                for v, y_, st in CFG["board"]["dark"]:
                    if y_ != year or (a.views and v not in views):
                        continue
                    apply_state(st)
                    bpy.context.scene.view_settings.exposure = base_expo + CFG["states"][st].get("board_exposure", 0.0)
                    probe = None
                    if st == "dark_phone":
                        # board only: a matte grey head-sized ball at the face point, so the phone's glow has a face
                        # to land on (the Follow is the dance part's)
                        K.into(C["props"])
                        pb = K.B([K.mat("face_probe", "#b8b0a8", 0.7)])
                        pb.ball(POINTS["face"], 0.1, 0, scale=(0.85, 0.95, 1.15), segs=(24, 16))
                        probe = pb.obj("face_probe")
                        K.into(None)
                    p = out / "board" / f"{v}_{year}_{st}.png"
                    s = render_to(info["cameras"][v], p)
                    log["renders"].append({"file": str(p.relative_to(ROOT)), "s": round(s, 1),
                                           "exposure_offset": CFG["states"][st].get("board_exposure", 0.0)})
                    print(f"BALLROOM render {p.name}: {s:.1f} s", flush=True)
                    if probe is not None:
                        bpy.data.objects.remove(probe)
                bpy.context.scene.view_settings.exposure = base_expo
                apply_state("lit")
        if a.props:
            for v, y_, *opt in CFG["board"]["props"]:
                if y_ != year:
                    continue
                opt = opt[0] if opt else {}
                setters = {"banner": set_banner, "door": set_door, "backroom_door": set_backroom_door}
                for key, val in opt.items():
                    setters[key](val)
                p = out / "props" / f"{v}_{year}.png"
                s = render_to(info["cameras"][v], p)
                log["renders"].append({"file": str(p.relative_to(ROOT)), "s": round(s, 1), "set": opt})
                print(f"BALLROOM render {p.name}: {s:.1f} s", flush=True)
                set_banner(0.0)
                set_door(0.0)
                set_backroom_door(YEAR["backroom_door"])
    log["total_s"] = round(time.time() - tstart, 1)
    (out / "times.json").write_text(json.dumps(log, indent=1, default=str))
    print(f"BALLROOM total {log['total_s']} s", flush=True)
    if not a.no_sheet:
        py = ROOT / ".venv" / "bin" / "python"
        subprocess.run([str(py), "-I", str(HERE / "ballroom_sheet.py"), str(out)], check=False)


if __name__ == "__main__":
    main()
