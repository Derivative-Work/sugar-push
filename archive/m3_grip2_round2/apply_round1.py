"""The hold's stills: the animatic's own scene of a shot (build_shot.py's .blend), lead2's and follow3's arms posed as plans/<name>.json has
them (nothing else in the scene changes), on the shot's camera at 1280 x 704, focus on the hands, no motion blur; a 4x render of the hands;
and plain lit views. name "now": the rig as it is.
  blender -b <blend> -t 4 --python scratch/m3_dance/grip2/apply.py -- --shot S4.2 --names now,A --out renders/m5/grip2 [--what shot,crop,plain] [--samples 24] [--plain-frames 1548]"""
import bpy, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Matrix, Vector
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; av = sys.argv[sys.argv.index("--") + 1:]
opt = lambda k, d="": av[av.index(k) + 1] if k in av else d
sid, names, out = opt("--shot"), opt("--names").split(","), ROOT / opt("--out", "renders/m5/grip2"); what = opt("--what", "shot,crop,plain").split(","); samples = int(opt("--samples", "24")); EXTRA = opt("--extra"); frames = [int(x) for x in opt("--frames").split(",")] if opt("--frames") else None
INFO = json.loads((HERE / "blend" / f"{sid}.json").read_text()); rows = {r[0]: r for r in INFO["rows"]}; sc = bpy.context.scene; cam = bpy.data.objects[INFO["camera"]]; out.mkdir(parents=True, exist_ok=True)
CAMS = json.loads((HERE / "cams.json").read_text()); sc.render.use_motion_blur = False; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1280, 704, 100; sc.eevee.taa_render_samples = samples
rigs = {n: bpy.data.objects[INFO["rigs"][n]] for n in ("lead2", "follow3")}; P = "mixamorig:"; HS = [f"{s}{b}" for s in ("Left", "Right") for b in ("Arm", "ForeArm", "Hand")] + [f"{s}Hand{f}{k}" for s in ("Left", "Right") for f in ("Thumb", "Index", "Middle", "Ring", "Pinky") for k in (1, 2, 3)]
ORIG = {n: r.animation_data.action for n, r in rigs.items()}
fl_ = lambda t: (int(math.floor(t)), t - math.floor(t))


def setf(t): sc.frame_set(fl_(t)[0], subframe=fl_(t)[1]); bpy.context.view_layer.update()


def pose(name, key):
    """the plan's arms keyed at its time on a copy of each rig's action -> the worst bone off the plan (mm)"""
    row = PLANS[name]["frames"][key]; t = row["t"]; worst = 0.0
    for n, r in rigs.items():
        r.animation_data.action = ORIG[n].copy()
        try: r.animation_data.action_slot = r.animation_data.action.slots[0]
        except Exception: pass
    setf(t); B = {}
    for pr in row["pairs"].values():
        for n, q in pr["persons"].items():
            r = rigs[n]; pb = r.pose.bones; Wi = r.matrix_world.inverted()
            for b, m in q["world"].items(): pb[P + b].matrix = Wi @ Matrix(m); bpy.context.view_layer.update()
            for b, m in q["basis"].items(): pb[P + b].rotation_quaternion = Matrix(m).to_quaternion()
            B.setdefault(n, {}).update({b: pb[P + b].rotation_quaternion.copy() for b in list(q["world"]) + list(q["basis"])})
    for n, bs in B.items():
        for b, qn in bs.items(): rigs[n].pose.bones[P + b].rotation_quaternion = qn; rigs[n].pose.bones[P + b].keyframe_insert("rotation_quaternion", frame=t)
    setf(t)
    for pr in row["pairs"].values():
        for n, q in pr["persons"].items():
            for b, m in q["world"].items(): worst = max(worst, float((rigs[n].matrix_world @ rigs[n].pose.bones[P + b].matrix - Matrix(m)).translation.length))
    return 1000 * worst


def unpose():
    for n, r in rigs.items(): r.animation_data.action = ORIG[n]


def centre():
    pts = [rigs["lead2"].matrix_world @ rigs["lead2"].pose.bones[P + b].head for b in ("LeftHand", "LeftHandMiddle1", "LeftHandMiddle3")] + [rigs["follow3"].matrix_world @ rigs["follow3"].pose.bones[P + b].head for b in ("RightHand", "RightHandMiddle1", "RightHandMiddle3")]
    return sum(pts, Vector()) / len(pts)


def render(path, border=None, pct=100):
    sc.render.filepath = str(path); sc.render.use_border = border is not None; sc.render.use_crop_to_border = border is not None; sc.render.resolution_percentage = pct
    if border: sc.render.border_min_x, sc.render.border_min_y, sc.render.border_max_x, sc.render.border_max_y = border
    bpy.ops.render.render(write_still=True); sc.render.use_border = False; sc.render.resolution_percentage = 100


def proj(M, C):
    q = M.inverted() @ C; s = INFO["lens"] / (INFO["sw"] / 2); return 0.5 + 0.5 * s * q.x / -q.z, 0.5 + 0.5 * s * (1280 / 704) * q.y / -q.z


PL_SC = None


def plain_scene():
    global PL_SC
    if PL_SC: return PL_SC
    s = bpy.data.scenes.new("plain"); s.render.engine = sc.render.engine; s.render.resolution_x, s.render.resolution_y = 960, 720; s.eevee.taa_render_samples = 32; s.render.image_settings.file_format = "PNG"
    for n in ("lead2", "follow3"):
        c = bpy.data.collections[INFO["colls"][n]]; s.collection.children.link(c)
    w = bpy.data.worlds.new("plain"); w.use_nodes = True; bg = w.node_tree.nodes.get("Background"); bg.inputs[0].default_value = (0.42, 0.43, 0.45, 1); bg.inputs[1].default_value = 0.55; s.world = w; s.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in s.view_settings.bl_rna.properties["view_transform"].enum_items] else "Standard"
    for e, size, loc in ((34, 1.2, (0.8, -0.9, 1.4)), (14, 1.5, (-1.0, 0.8, 0.9)), (10, 0.8, (-0.2, -1.2, -0.3))):
        l = bpy.data.lights.new("pl", "AREA"); l.energy, l.size = e, size; o = bpy.data.objects.new("pl", l); s.collection.objects.link(o); o["off"] = loc
    cd = bpy.data.cameras.new("plc"); cd.lens, cd.sensor_width, cd.clip_start = 70, 36, 0.02; co = bpy.data.objects.new("plc", cd); s.collection.objects.link(co); s.camera = co; PL_SC = s; return s


def plain(name, key, t, stem):
    s = plain_scene(); s.frame_set(fl_(t)[0], subframe=fl_(t)[1]); L, F = rigs["lead2"], rigs["follow3"]; C = centre(); ln = (F.matrix_world @ F.pose.bones[P + "RightHand"].head) - (L.matrix_world @ L.pose.bones[P + "LeftHand"].head); ln.z = 0; ln.normalize()
    mid = ((L.matrix_world @ L.pose.bones[P + "Hips"].head) + (F.matrix_world @ F.pose.bones[P + "Hips"].head)) / 2 - C; mid.z = 0; mid = mid - ln * mid.dot(ln); mid.normalize()      # (toward the couple's middle: her palm's and his palm's side)
    for o in s.objects:
        if o.type == "LIGHT": f = Vector(o["off"]); o.location = C + ln * f.x + (-mid) * -f.y * 0 + mid * (-f.y) * -1.0 * 0 + Vector((0, 0, f.z)) + mid * f.y; o.rotation_euler = (C - o.location).to_track_quat("-Z", "Y").to_euler()
    views = {"side": (-mid * 0.62 + Vector((0, 0, 0.10)), 70), "above": (-mid * 0.16 + Vector((0, 0, 0.62)), 70), "palm": (mid * 0.42 + Vector((0, 0, 0.16)) + ln * 0.05, 45)}
    for v, (d, lens) in views.items():
        co = s.camera; co.data.lens = lens; co.data.clip_start = 0.12 if v == "palm" else 0.02; co.location = C + d; co.rotation_euler = (C - co.location).to_track_quat("-Z", "Y").to_euler(); s.render.filepath = str(out / f"{stem}_{v}.png"); bpy.ops.render.render(write_still=True, scene=s.name)


PLANS = {n: json.loads((HERE / "plans" / f"{n}.json").read_text()) for n in names if n != "now"}; log = {}
for name in names:
    for key in [k for k in CAMS if k.startswith(sid)]:
        fr = int(key.split()[1]); pk = f"{sid}:{fr}"; t = CAMS[key]["t"]
        if frames and fr not in frames: continue
        if name == "now":
            if fr not in (1516, 1548, 1195, 1207): continue
            unpose(); setf(t); w = 0.0
        else:
            if pk not in PLANS[name]["frames"]: continue
            w = pose(name, pk)
        C = centre(); M = Matrix([list(r) for r in rows[fr][2]]); cam.matrix_world = M; cam.data.dof.focus_distance = float(-(M.inverted() @ C).z); bpy.context.view_layer.update(); stem = f"{name}_{sid}_{fr}"; log[stem] = {"bones_off_plan_mm": round(w, 3), "focus_m": round(cam.data.dof.focus_distance, 3)}
        x, y = proj(M, C); log[stem]["hands_at"] = [round(x, 3), round(y, 3)]
        if "shot" in what: render(out / f"{stem}_cam.png")
        if "crop" in what: bx, by = min(max(x, 0.125), 0.875), min(max(y, 0.125), 0.875); render(out / f"{stem}_crop.png", (bx - 0.125, by - 0.125, bx + 0.125, by + 0.125), 400)
        if "plain" in what: plain(name, key, t, stem)
        print("GRIP2", stem, json.dumps(log[stem]), flush=True)
(out / f"log_{sid}_{'_'.join(names)}.json").write_text(json.dumps(log, indent=1))
