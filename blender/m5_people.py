"""M5 casting, part 2 (decisions 69): new library people for the class's recast dancers, built with MakeHuman's MPFB by
the library's own builder (blender/ep/make_figures.py build_person), each on the recast body's own measures.

For each new person in config/m5_cast.json `new_people`:
- the spec: the body figure's own stored spec (assets/figures/figures.blend, the collection's "person" property: its
  gender, height, weight, muscle and proportions macros, its clothes asset, shoes and tint) with the race, age, skin,
  hair and eyebrows the casting gives;
- the fit: race and age change a MakeHuman body's proportions, so the height, proportions, weight and muscle macros
  and MakeHuman's own measurement targets are fitted (fit(): a secant on the height, damped Gauss-Newton on every
  measure, a short polish on the worst) until the rig's bones match the body figure's: height, thigh, shin, upper arm, forearm, the three spine
  bones, neck, shoulders and hips (scripts/m4/figure_sizes.py's measures, crowd_layout's SIZE_KEYS) within the
  tolerance, the worst of every bone in the rig reported too;
  the targets (DETAILS: forearm and upper arm length, thigh and shin height, neck height, nape to waist, waist to hip,
  shoulder distance; the hips' width, the hands' and feet's size, the fingers' length) as the macros alone leave the
  African race's longer forearms and other splits 3-8% off;
- the build: make_figures.build_person's steps (skin, eyes, brows, lashes, the body's clothes and shoes and their tint,
  hair) on the fitted macros and targets (build_person here, the targets loaded before the rig is fitted), kept as
  one collection fig_<nn>_stand (the rig at rest and the person's meshes, the "person" property the spec), numbered from
  48 up with the library's rule (odd numbers women), saved to a separate library, assets/figures/figures_m5.blend, so
  figures.blend and every M4 build stay as they are.
Writes renders/m5/cast/people/fit.json (each fit's steps and the bones' ratios) and sizes.json (the new people's
measures, as figure_sizes.json).
Needs the MPFB extension (installed in the user's Blender, as make_figures.py does): run without --factory-startup.
Usage (from the repo root): blender -b --python blender/m5_people.py -- [--probe] [--only 48,49]
"""
import argparse
import copy
import json
import math
import re
import sys
import time
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE / "ep"))
import make_figures as MF  # noqa: E402  (enables MPFB; A, the assets pack, is relative to the repo root)

HS = MF.HumanService
CAST = json.loads((ROOT / "config" / "m5_cast.json").read_text())
OUT = ROOT / "renders" / "m5" / "cast" / "people"
REG = 0.15
FINGER = re.compile(r"Hand(Thumb|Index|Middle|Ring|Pinky)")
KEYS = ["height", "LeftUpLeg", "LeftLeg", "LeftArm", "LeftForeArm", "Spine", "Spine1", "Spine2", "Neck", "shoulders",
        "hips"]


def lib_specs_and_rigs(figs):
    """The body figures' stored specs and their rigs' bone lengths (rest), from the library."""
    want = {f"fig_{p:02d}_stand" for p in figs}
    with bpy.data.libraries.load(str(ROOT / "assets" / "figures" / "figures.blend"), link=True) as (src, dst):
        dst.collections = [c for c in src.collections if c in want]
    out = {}
    for c in dst.collections:
        p = int(c.name.split("_")[1])
        rig = next(o for o in c.objects if o.type == "ARMATURE")
        out[p] = {"spec": json.loads(c["person"]), "sizes": measure(rig), "bones": {b.name: b.length for b in rig.data.bones}}
    return out


def measure(rig):
    B = rig.data.bones
    g = lambda key: next(b for b in B if b.name.lower().endswith(key.lower()))
    d = {"height": g("Head").tail_local.z + 0.02}
    for k in ("LeftUpLeg", "LeftLeg", "LeftArm", "LeftForeArm", "Spine", "Spine1", "Spine2", "Neck"):
        d[k] = g(k).length
    d["shoulders"] = (g("LeftArm").head_local - g("RightArm").head_local).length
    d["hips"] = (g("LeftUpLeg").head_local - g("RightUpLeg").head_local).length
    return d


def wipe(objs):
    for o in objs:
        if o.name in bpy.data.objects:
            bpy.data.objects.remove(o)
    bpy.ops.outliner.orphans_purge(do_recursive=True)


# MakeHuman's measurement targets (MPFB data/targets: the modelling panel's measures, both sides at once), the hips'
# width and the hands' size and finger length (left and right together), a weight w in [-1, 1]: "-incr" at w, or "-decr" at -w
DETAILS = {"lowerarm": ["measure-lowerarm-length"], "upperarm": ["measure-upperarm-length"],
           "upperleg": ["measure-upperleg-height"], "lowerleg": ["measure-lowerleg-height"],
           "neck": ["measure-neck-height"], "napetowaist": ["measure-napetowaist-dist"],
           "waisttohip": ["measure-waisttohip-dist"], "shoulders": ["measure-shoulder-dist"],
           "hips": ["hip-scale-horiz"], "hand": ["l-hand-scale", "r-hand-scale"],
           "fingers": ["l-hand-fingers-length", "r-hand-fingers-length"], "foot": ["l-foot-scale", "r-foot-scale"]}


def human(macro, details=None):
    """create_human on the macros, then the detail targets (before the rig, which is fitted to the shaped mesh)."""
    bm = HS.create_human(macro_detail_dict=macro, scale=0.1)
    for k, w in (details or {}).items():
        if abs(w) < 1e-4:
            continue
        for t in DETAILS[k]:
            nm = f"{t}-{'incr' if w > 0 else 'decr'}"
            MF.TargetService.load_target(bm, MF.TargetService.target_full_path(nm), weight=abs(w), name=nm)
    return bm


def build_person(spec):
    """make_figures.build_person with the fit's detail targets: the same skin, eyes, brows, lashes, clothes, shoes,
    hair and tints, on a basemesh shaped by human()."""
    bm = human(spec["macro"], spec.get("targets"))
    rig = HS.add_builtin_rig(bm, "mixamo")
    A = MF.A
    skin = A / "skins" / spec["skin"] / f"{spec['skin']}.mhmat"
    if skin.exists():
        HS.set_character_skin(str(skin), bm, skin_type="MAKESKIN")
    else:
        raise SystemExit(f"no skin {skin}")
    add = lambda rel, kind: HS.add_mhclo_asset(str(A / rel), bm, asset_type=kind, subdiv_levels=0)
    add("eyes/low-poly/low-poly.mhclo", "Eyes")
    add(f"eyebrows/{spec['eyebrows']}/{spec['eyebrows']}.mhclo", "Eyebrows")
    add("eyelashes/eyelashes01/eyelashes01.mhclo", "Eyelashes")
    add(f"clothes/{spec['clothes']}/{spec['clothes']}.mhclo", "Clothes")
    add(f"clothes/{spec['shoes']}/{spec['shoes']}.mhclo", "Clothes")
    if spec["hair"]:
        add(f"hair/{spec['hair']}/{spec['hair']}.mhclo", "Hair")
    for o in [o for o in bpy.data.objects if o.parent in (bm, rig)]:
        if o.type == "MESH" and o.name.endswith(spec["clothes"]):
            MF.use_clean_texture(o)
            MF.tint(o, *spec["tint"])
        if spec["hair"] and o.type == "MESH" and o.name.endswith(spec["hair"]):
            MF.tint(o, 0.0, 1.0 if spec["hair_val"] < 0.9 else 0.25, spec["hair_val"])
    return bm, rig


def trial(macro, details=None):
    """A bare human and its rig on these macros and detail targets: its measures and its bones' lengths; removed
    after."""
    before = set(bpy.data.objects)
    bm = human(macro, details)
    rig = HS.add_builtin_rig(bm, "mixamo")
    bpy.context.view_layer.update()
    m, bones = measure(rig), {b.name: b.length for b in rig.data.bones}
    wipe([o for o in bpy.data.objects if o not in before])
    return m, bones


def dev(m, t, bones=None, tb=None):
    """The worst deviation over the measures (KEYS) and, given both rigs' bones, every bone over 5 cm and every finger
    bone over 2 cm (the small end bones left out)."""
    r = {k: m[k] / t[k] for k in KEYS}
    if bones is not None and tb is not None:
        for k, v in tb.items():
            if k in bones and not k.lower().endswith("_end") and (v > 0.05 or (FINGER.search(k) and v > 0.02)):
                r[k] = bones[k] / v
    return max(abs(v - 1) for v in r.values()), r


def fit(spec, target, tol, max_trials=160):
    """The macros and targets that fit the body (the race and age macros, the casting's, stay):
    1. the height macro by a secant on the measured height;
    2. damped Gauss-Newton on every measure's log ratio (the dev() measures) over the height, proportions, weight and
       muscle macros and the DETAILS targets together, weight and muscle held near the body figure's (REG), the
       Jacobian by forward differences, a step kept only when the worst deviation falls;
    3. a short coordinate polish on the worst deviation itself (height, proportions and the targets)."""
    import numpy as np
    steps = []
    base = copy.deepcopy(spec["macro"])
    P = ["height", "proportions", "weight", "muscle"]
    DK = list(DETAILS)
    lo = np.array([0.0] * len(P) + [-1.0] * len(DK))
    hi = np.array([1.0] * len(P) + [1.0] * len(DK))
    cache = {}

    def run(x):
        x = np.clip(np.asarray(x, float), lo, hi)
        key = tuple(round(float(v), 4) for v in x)
        if key in cache:
            return cache[key]
        mac = copy.deepcopy(base)
        for k, v in zip(P, key[:len(P)]):
            mac[k] = v
        m, bones = trial(mac, dict(zip(DK, key[len(P):])))
        d, r = dev(m, target["sizes"], bones, target["bones"])
        steps.append({"x": key, "dev": round(d, 4)})
        cache[key] = (d, m, bones, r, key)
        return cache[key]
    x = np.array([base[k] for k in P] + [0.0] * len(DK))
    c0 = run(x)
    dev_macros_only = c0[0]
    h_prev, hr_prev = x[0], c0[3]["height"]
    x[0] += (1 - hr_prev) * 1.2
    for _ in range(4):
        c = run(x)
        if abs(c[3]["height"] - 1) < 0.002:
            break
        slope = (c[3]["height"] - hr_prev) / (x[0] - h_prev) if x[0] != h_prev else 0.8
        h_prev, hr_prev = x[0], c[3]["height"]
        x[0] += (1 - c[3]["height"]) / (slope if abs(slope) > 1e-3 else 0.8)
    best = min(cache.values(), key=lambda c: c[0])
    x = np.array(best[4])
    names = sorted(best[3])
    w0, m0 = base["weight"], base["muscle"]
    # the body's build kept: weight and muscle held near the body figure's (0.1 off costs as much as a bone 1.5% off),
    # so the widths come from the hips and shoulder targets rather than a thinner person
    res = lambda c: np.array([math.log(c[3][k]) for k in names] + [REG * (c[4][2] - w0), REG * (c[4][3] - m0)])
    lam = 1e-3
    for it in range(6):
        r0 = res(best)
        J = np.zeros((len(r0), len(x)))
        for j in range(len(x)):
            h = 0.04 if j < len(P) else 0.12
            y = x.copy()
            y[j] = y[j] + h if y[j] + h <= hi[j] else y[j] - h
            J[:, j] = (res(run(y)) - r0) / (y[j] - x[j])
        improved = False
        for _ in range(4):
            A = J.T @ J + lam * np.eye(len(x))
            delta = np.linalg.solve(A, -J.T @ r0)
            c = run(x + delta)
            if c[0] < best[0] - 1e-5:
                best, x, improved = c, np.array(c[4]), True
                lam = max(lam / 3, 1e-6)
                break
            lam *= 10
        if not improved or best[0] <= tol / 2:
            break
    step = 0.04                                   # the polish, on the worst deviation itself
    while step >= 0.01 and len(steps) < max_trials + 260 and best[0] > tol / 2:
        improved = False
        for i in [0, 1] + list(range(len(P), len(x))):          # not weight or muscle: the build stays
            for sgn in (1, -1):
                y = x.copy()
                y[i] += sgn * step * (1 if i < len(P) else 2.5)
                c = run(y)
                if c[0] < best[0] - 1e-5:
                    best, x, improved = c, np.array(c[4]), True
        if not improved:
            step /= 2
    d, m, bones, r, key = best
    out = copy.deepcopy(spec["macro"])
    for k, v in zip(P, key[:len(P)]):
        out[k] = v
    details = {k: v for k, v in zip(DK, key[len(P):]) if abs(v) > 1e-4}
    allr = {k: bones[k] / target["bones"][k] for k in target["bones"] if k in bones and target["bones"][k] > 0.01}
    worst_all = max(allr, key=lambda k: abs(allr[k] - 1))
    big = {k: v for k, v in allr.items() if target["bones"][k] > 0.05}       # bones over 5 cm
    worst_big = max(big, key=lambda k: abs(big[k] - 1))
    rk = {k: v for k, v in r.items() if k in KEYS}
    return out, details, {"steps": steps, "dev": round(d, 4), "worst": max(r, key=lambda k: abs(r[k] - 1)),
                          "dev_measures": round(max(abs(v - 1) for v in rk.values()), 4),
                          "ratios": {k: round(v, 4) for k, v in rk.items()}, "worst_bone_all": worst_all,
                          "worst_bone_all_ratio": round(allr[worst_all], 4), "worst_bone_over_5cm": worst_big,
                          "worst_bone_over_5cm_ratio": round(big[worst_big], 4),
                          "macro_from": {k: round(spec["macro"][k], 4) for k in P},
                          "macro_to": dict(zip(P, key[:len(P)])), "targets": details,
                          "dev_macros_only": round(dev_macros_only, 4), "sizes": {k: round(v, 4) for k, v in m.items()}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe", action="store_true", help="fit only, build and save nothing")
    ap.add_argument("--only", default="")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    NP = CAST["new_people"]
    todo = {k: v for k, v in NP.items() if not k.startswith("_") and (not a.only or k in a.only.split(","))}
    MF.clear()
    T = lib_specs_and_rigs(sorted({v["body"] for v in todo.values()}))
    OUT.mkdir(parents=True, exist_ok=True)
    fits, sizes, built = {}, {}, []
    tol = CAST["rules"].get("new_people_tol", 0.02)
    for key, v in todo.items():
        t0 = time.time()
        nn = int(key)
        spec = copy.deepcopy(T[v["body"]]["spec"])
        spec.update(female=nn % 2 == 1, race=v["race"], age=v["age"], skin=v["skin"], hair=v["hair"],
                    hair_val=v["hair_val"], eyebrows=v.get("eyebrows", spec["eyebrows"]))
        spec["macro"]["age"] = v["age"]
        spec["macro"]["race"] = v["race_mix"]
        if spec["female"] != (v["body"] % 2 == 1):
            raise SystemExit(f"{key}: the body {v['body']} is the other sex")
        macro, details, info = fit(spec, T[v["body"]], tol)
        spec["macro"] = macro
        spec["targets"] = details
        spec["m5"] = {"body": v["body"], "dancer": v["dancer"], "fit_dev": info["dev"], "worst": info["worst"]}
        fits[key] = info
        sizes[key] = dict(info["sizes"], sex="F" if nn % 2 else "M")
        print(f"M5PEOPLE fit {key} on fig {v['body']}: dev {info['dev']} ({info['worst']}), bones over 5 cm worst "
              f"{info['worst_bone_over_5cm']} {info['worst_bone_over_5cm_ratio']}, all bones worst "
              f"{info['worst_bone_all']} {info['worst_bone_all_ratio']}; {info['macro_from']} -> {info['macro_to']}, "
              f"targets {info['targets']} (macros alone {info['dev_macros_only']}); "
              f"{len(info['steps'])} trials, {time.time() - t0:.0f} s", flush=True)
        if a.probe:
            continue
        before = set(bpy.data.objects)
        bm, rig = build_person(spec)
        mine = [o for o in bpy.data.objects if o not in before]
        name = f"fig_{nn:02d}_stand"
        coll = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(coll)
        for o in mine:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            coll.objects.link(o)
        rig.name = f"{name}_rig"
        coll["person"] = json.dumps(spec)
        coll.use_fake_user = True
        bpy.context.view_layer.layer_collection.children[name].exclude = True
        built.append(coll)
        print(f"M5PEOPLE built {name}: {spec['skin']}, {spec['clothes']}, hair {spec['hair']}, {len(mine)} objects",
              flush=True)
    (OUT / ("fit_probe.json" if a.probe else "fit.json")).write_text(json.dumps(fits, indent=1))
    if a.probe:
        return
    (OUT / "sizes.json").write_text(json.dumps(sizes, indent=1))
    # the body figures' linked library is dropped before saving (this file holds only the new people)
    for lib in list(bpy.data.libraries):
        bpy.data.libraries.remove(lib)
    for c in list(bpy.data.collections):
        if c not in built:
            bpy.data.collections.remove(c)
    dst = ROOT / CAST["library_m5"]
    bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_mainfile(compress=True)
    print("M5PEOPLE saved", dst.relative_to(ROOT), len(built), "people", flush=True)


if __name__ == "__main__":
    main()
