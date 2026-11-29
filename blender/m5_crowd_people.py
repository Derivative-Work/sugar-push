"""M5 crowd recast (decisions 86, proposal 175): new MPFB people for the crowd, by blender/m5_people.py's method.

For each new person in config/m5_crowd_cast.json `new_people`: the body figure's own stored spec (figures.blend, the
collection's "person" property: gender, height, weight, muscle, proportions macros) with the race, age, skin, hair,
eyebrows and the outfit (clothes, shoes, tint) the casting gives; fitted to the body figure's rig with m5_people.fit
(the height by a secant, damped Gauss-Newton on every measure, a short polish; weight and muscle held near the body's)
and built with m5_people.build_person (make_figures' skin, eyes, brows, lashes, clothes, shoes, tints, hair). Each is
one collection fig_<nn>_stand (the rig at rest and its meshes, the spec as "person"), as the library's.

Parts: `--only 54,55 --part a` saves renders/m5/crowd_cast/people/part_a.blend (and fit_a.json, sizes_a.json), so builds can
run side by side; `--merge` appends every part's collections into assets/figures/figures_m5_crowd.blend (figures.blend and
figures_m5.blend untouched) and writes renders/m5/crowd_cast/people/{fit,sizes}.json.
Needs the MPFB extension: run without --factory-startup (the merge can run with it).
Usage: blender -b -t 3 --python blender/m5_crowd_people.py -- --only 54,55 --part a
       blender -b --factory-startup --python blender/m5_crowd_people.py -- --merge
"""
import argparse
import copy
import json
import sys
import time
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
CC = json.loads((ROOT / "config" / "m5_crowd_cast.json").read_text())
OUT = ROOT / "renders" / "m5" / "crowd_cast" / "people"


def build(a):
    import m5_people as MP          # (enables MPFB)
    NP = CC["new_people"]
    todo = {k: v for k, v in NP.items() if not k.startswith("_") and (not a.only or k in a.only.split(","))}
    MP.MF.clear()
    T = MP.lib_specs_and_rigs(sorted({v["body"] for v in todo.values()}))
    OUT.mkdir(parents=True, exist_ok=True)
    tol = CC["rules"].get("new_people_tol", 0.02)
    fits, sizes, built = {}, {}, []
    for key, v in todo.items():
        t0 = time.time()
        nn = int(key)
        if (nn % 2 == 1) != (v["body"] % 2 == 1):
            raise SystemExit(f"{key}: the body {v['body']} is the other sex")
        if v["age"] < CC["rules"]["min_age_macro"]:
            raise SystemExit(f"{key}: age {v['age']} under the casting's floor")
        spec = copy.deepcopy(T[v["body"]]["spec"])
        spec.update(female=nn % 2 == 1, race=v["race"], age=v["age"], skin=v["skin"], hair=v["hair"],
                    hair_val=v["hair_val"], eyebrows=v["eyebrows"], clothes=v["clothes"], shoes=v["shoes"], tint=v["tint"])
        spec["macro"]["age"] = v["age"]
        spec["macro"]["race"] = v["race_mix"]
        macro, details, info = MP.fit(spec, T[v["body"]], tol)
        spec["macro"] = macro
        spec["targets"] = details
        spec["m5_crowd"] = {"body": v["body"], "band": v["band"], "years": v["years"], "fit_dev": info["dev"],
                            "worst": info["worst"]}
        fits[key] = info
        sizes[key] = dict(info["sizes"], sex="F" if nn % 2 else "M")
        print(f"M5CROWDPEOPLE fit {key} on fig {v['body']}: dev {info['dev']} ({info['worst']}), all bones worst "
              f"{info['worst_bone_all']} {info['worst_bone_all_ratio']}; {len(info['steps'])} trials, {time.time() - t0:.0f} s",
              flush=True)
        before = set(bpy.data.objects)
        bm, rig = MP.build_person(spec)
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
        print(f"M5CROWDPEOPLE built {name}: {spec['skin']}, {spec['clothes']}, hair {spec['hair']}, {len(mine)} objects, "
              f"{time.time() - t0:.0f} s", flush=True)
    part = a.part or "all"
    (OUT / f"fit_{part}.json").write_text(json.dumps(fits, indent=1))
    (OUT / f"sizes_{part}.json").write_text(json.dumps(sizes, indent=1))
    for lib in list(bpy.data.libraries):
        bpy.data.libraries.remove(lib)
    for c in list(bpy.data.collections):
        if c not in built:
            bpy.data.collections.remove(c)
    dst = OUT / f"part_{part}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True, relative_remap=False)   # (absolute: the merge rebases)
    print("M5CROWDPEOPLE saved", dst.relative_to(ROOT), len(built), "people", flush=True)


def merge():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    parts = sorted(OUT.glob("part_*.blend"), key=lambda p: -p.stat().st_mtime)   # (the newest build of a person wins)
    built = []
    for p in parts:
        with bpy.data.libraries.load(str(p), link=False) as (src, dst):
            dst.collections = [c for c in src.collections if c.startswith("fig_") and c not in built]
        for c in dst.collections:
            bpy.context.scene.collection.children.link(c)
            c.use_fake_user = True
            bpy.context.view_layer.layer_collection.children[c.name].exclude = True
            built.append(c.name)
    fits, sizes = {}, {}
    for p in sorted(OUT.glob("fit_*.json"), key=lambda p: p.stat().st_mtime):          # (oldest first: the newest wins)
        if p.name != "fit.json":
            fits.update(json.loads(p.read_text()))
    for p in sorted(OUT.glob("sizes_*.json"), key=lambda p: p.stat().st_mtime):
        if p.name != "sizes.json":
            sizes.update(json.loads(p.read_text()))
    (OUT / "fit.json").write_text(json.dumps(dict(sorted(fits.items())), indent=1))
    (OUT / "sizes.json").write_text(json.dumps(dict(sorted(sizes.items())), indent=1))
    dst = ROOT / CC["library"]
    bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_mainfile(compress=True)
    bak = dst.with_suffix(".blend1")             # (Blender's backup of the first save, the same people)
    if bak.exists():
        bak.unlink()
    print("M5CROWDPEOPLE merged", sorted(built), "->", dst.relative_to(ROOT), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--part", default="")
    ap.add_argument("--merge", action="store_true")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if a.merge:
        merge()
    else:
        build(a)


if __name__ == "__main__":
    main()
