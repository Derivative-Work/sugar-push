"""M5 stage 2's camera stills (scripts/m5/camera_plan.py --stills): one workbench still per computed shot at its middle
frame, at 640x352, through the shot's own camera (the job's matrix_world and lens: camera.npz's, the 36 mm sensor),
in the hall built for its year (blender/ballroom.py build(), state "lit", the scale people off, the haze off).

The dancers are mannequins from the rig's joints (the job's COCO-18 points and feet at that frame), not the solved
figures: capsules for the limbs and torso, a head with a nose for its facing, no solve and nothing from the rig's
files, so the stills don't depend on the dance round in progress. Colours by what the checks look for: the Follow's
clothes red; the dark-skinned dancers' skin brown, the others' light; the mixed-role couple's clothes violet; the
instructor's teal; leads charcoal, follows sand; the stranger's stand-in (S5.1) a pale ghost. Hidden dancers (the
shot's hidden.json) are not in the job. The hall's materials show in workbench by their base colours (copied into
each material's viewport colour). -> renders/m5/cameras/<shot>/still.png

Usage: blender -b --factory-startup -t 4 --python blender/m5_camera_stills.py -- --job renders/m5/cameras/stills_job.json
"""
import argparse
import json
import math
import sys
import time
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import ballroom as BR  # noqa: E402

SKIN = {"dark": (0.30, 0.18, 0.11, 1), "light": (0.86, 0.70, 0.58, 1)}
CLOTH = {"follow": (0.80, 0.08, 0.10, 1), "mixed": (0.55, 0.30, 0.85, 1), "dark_mixed": (0.55, 0.30, 0.85, 1),
         "instructor": (0.10, 0.55, 0.55, 1), "lead": (0.16, 0.16, 0.19, 1), "fol": (0.72, 0.64, 0.48, 1),
         "stranger": (0.85, 0.88, 0.95, 1), "crowd": (0.36, 0.42, 0.52, 1)}
SEGS = [("c", 1, 0.06), (1, "p", 0.15), (2, 5, 0.07), (8, 11, 0.10), (2, 3, 0.05), (3, 4, 0.045), (5, 6, 0.05),
        (6, 7, 0.045), (8, 9, 0.08), (9, 10, 0.06), (11, 12, 0.08), (12, 13, 0.06)]
JOINTS = [(2, 0.07), (5, 0.07), (3, 0.05), (6, 0.05), (9, 0.08), (12, 0.08), (8, 0.1), (11, 0.1)]


def mat(name, rgba):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = rgba
    return m


def capsule(bm, a, b, r):
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    if L > 1e-4:
        q = d.normalized().to_track_quat("Z", "Y")
        M = Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=r, radius2=r, depth=L, matrix=M)
    for p in (a, b):
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=r, matrix=Matrix.Translation(p))


def mesh_obj(name, bm, m, coll):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    o.data.materials.append(m)
    coll.objects.link(o)
    return o


def mannequin(name, p, coll):
    kp = [Vector(v) for v in p["kp"]]
    pts = {i: kp[i] for i in range(min(18, len(kp)))}
    pts["c"] = (kp[16] + kp[17]) / 2
    pts["p"] = (kp[8] + kp[11]) / 2
    cat = p["cat"]
    dark = cat in ("dark", "dark_mixed", "crowd_dark")
    cloth_key = cat if cat in ("follow", "mixed", "dark_mixed", "instructor") else \
        "crowd" if cat.startswith("crowd") else ("lead" if p["role"] == "lead" else "fol")
    skin_m = mat(f"m5c_skin_{'dark' if dark else 'light'}", SKIN["dark" if dark else "light"])
    cloth_m = mat(f"m5c_cloth_{cloth_key}", CLOTH[cloth_key])
    bm = bmesh.new()
    for a, b, r in SEGS:
        if a == "c":
            continue
        capsule(bm, pts[a], pts[b], r * 0.9)
    for j, r in JOINTS:
        bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=r * 0.9, matrix=Matrix.Translation(pts[j]))
    mesh_obj(f"m5c_{name}_body", bm, cloth_m, coll)
    bm = bmesh.new()
    c = pts["c"]
    bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=0.105, matrix=Matrix.Translation(c))
    capsule(bm, pts[1], c, 0.05)
    fwd = (pts[0] - c)
    if fwd.length > 1e-4:
        tip = c + fwd.normalized() * 0.15
        capsule(bm, c + fwd.normalized() * 0.08, tip, 0.03)
    for w in (4, 7):
        bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.05, matrix=Matrix.Translation(pts[w]))
    mesh_obj(f"m5c_{name}_skin", bm, skin_m, coll)


def stranger(pos, coll):
    m = mat("m5c_cloth_stranger", CLOTH["stranger"])
    bm = bmesh.new()
    c = Vector(pos)
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.105, matrix=Matrix.Translation(c))
    capsule(bm, c - Vector((0, 0, 0.25)), c - Vector((0, 0, 0.75)), 0.15)
    capsule(bm, c - Vector((0, 0, 0.8)), Vector((c.x, c.y, 0.05)), 0.09)
    mesh_obj("m5c_stranger", bm, m, coll)


def extra_objects(items, coll):
    """Stand-ins for props and staged people in a job ("extra"): boxes, capsules and spheres with a colour."""
    for k, e in enumerate(items):
        m = mat(f"m5c_extra_{e.get('rgba')}", tuple(e["rgba"]))
        bm = bmesh.new()
        if e["kind"] == "box":
            bmesh.ops.create_cube(bm, size=1.0)
        elif e["kind"] == "sphere":
            bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=e["r"])
        else:
            capsule(bm, e["a"], e["b"], e["r"])
        o = mesh_obj(f"m5c_extra_{k}", bm, m, coll)
        if e["kind"] == "box":
            o.scale = tuple(e["size"])
            o.location = tuple(e["loc"])
            o.rotation_euler = tuple(e.get("rot", (0.0, 0.0, 0.0)))
        elif e["kind"] == "sphere":
            o.location = tuple(e["loc"])


def workbench(size):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_shadows, sh.show_cavity = True, True
    sh.shadow_intensity = 0.4
    sc.display.render_aa = "8"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.film_transparent = False
    if sc.world is not None:
        sc.world.color = (0.03, 0.03, 0.035)
    # the hall's materials in their own colours: each material's base (or emission, for lamps and screens)
    for m in bpy.data.materials:
        if m.name.startswith("m5c_") or m.node_tree is None:
            continue
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b is None:
            continue
        col = list(b.inputs["Base Color"].default_value)
        es = b.inputs["Emission Strength"].default_value
        if es > 0.5:
            col = list(b.inputs["Emission Color"].default_value)
        m.diffuse_color = (col[0], col[1], col[2], 1.0)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", required=True)
    ap.add_argument("--shots", default="")
    a = ap.parse_args(argv)
    job = json.loads(Path(a.job).read_text())
    want = set(a.shots.split(",")) if a.shots else None
    shots = [s for s in job["shots"] if want is None or s["shot"] in want]
    by_year = {}
    for s in shots:
        by_year.setdefault((s["year"], s.get("door_open", 0.0), s.get("backroom_door")), []).append(s)
    rep = {}
    for (year, door, back), ss in sorted(by_year.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or -1)):
        t0 = time.time()
        BR.build(year=year, state="lit", into_current=False, people=False, door_open=door, backroom_door=back)
        haze = BR.OBJ.get("haze")
        if haze is not None:
            haze.hide_render = True
        workbench(tuple(job["size"]))
        sc = bpy.context.scene
        cd = bpy.data.cameras.new("m5c_cam")
        cd.sensor_width, cd.sensor_fit = 36.0, "AUTO"
        cd.clip_start, cd.clip_end = 0.05, 400.0
        cam = bpy.data.objects.new("m5c_cam", cd)
        sc.collection.objects.link(cam)
        sc.camera = cam
        print(f"M5STILLS {year} built in {time.time() - t0:.0f} s", flush=True)
        for s in ss:
            coll = bpy.data.collections.new("m5c_people_" + s["shot"])
            sc.collection.children.link(coll)
            for n, p in s["people"].items():
                mannequin(n, p, coll)
            if s.get("stranger"):
                stranger(s["stranger"], coll)
            extra_objects(s.get("extra", []), coll)
            cd.lens = float(s["lens"])
            cam.matrix_world = Matrix([list(r) for r in s["matrix"]])
            out = ROOT / s["out"]
            out.parent.mkdir(parents=True, exist_ok=True)
            sc.render.filepath = str(out)
            t = time.time()
            bpy.ops.render.render(write_still=True)
            rep[s["shot"]] = round(time.time() - t, 2)
            for o in list(coll.objects):
                me = o.data
                bpy.data.objects.remove(o, do_unlink=True)
                bpy.data.meshes.remove(me)
            bpy.data.collections.remove(coll)
            print(f"M5STILLS {s['shot']} {rep[s['shot']]} s", flush=True)
    (Path(a.job).parent / "stills_report.json").write_text(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
