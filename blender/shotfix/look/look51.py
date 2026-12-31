"""look51.py (human interventions 124; options 1 to 3): the fifth candidate's scene (r45/run45.py) at 1280 x 720 with a new floor, new light and cloth on the suits, several versions of the same frame in one Blender.
--look51 <json>: {"<version>": {"suit": [crease mm, fine mm, colour +-, creases per m] or null, "floor": {...} or null, "groups": {"<light group>": factor}, "haze": factor, "ev": stops, "lamps": [{"at": "<rig part>",
"off": [x, y, z], "w": watts, "size": m, "rgb": [...], "to": "<rig part>"}]}}. Each version goes to <out>/<version>/<shot>/<frame>.png; the scene, poses and camera are the installed ones.
blender ... --python look51.py -- --look51 cfg.json [--versions a,b] [--dump] --what shot --shot S2.2 --frames 560-560 --out <dir>"""
import sys, json, math, os, time; import re
from pathlib import Path
R = Path(__file__).resolve().parents[3]
def opt(k, n=1):
    if k not in sys.argv: return None
    i = sys.argv.index(k); v = sys.argv[i + 1:i + 1 + n]; del sys.argv[i:i + 1 + n]; return v[0] if n else True
exec(compile((R / "scratch/m5_review/r54/replay54.py").read_text(), "replay54", "exec"))                      # --replay <dir>, --crowdposes <dir>: another recording of the dance
WEARF = opt("--wearf", 0); NOSKIN = opt("--noskin", 0); DUST = opt("--dust"); KEEPH = (opt("--keephair") or "").split(",") if "--keephair" in sys.argv else []; CFG = json.loads((R / opt("--look51")).read_text()); VS = opt("--versions"); DUMP = opt("--dump", 0); WEAR = opt("--wear"); CYC = opt("--traced"); GRIP4 = opt("--grip4"); ALLR = opt("--allrings", 0); RINGS = opt("--rings"); RPASS = opt("--ringpass"); COAT = opt("--coat"); ZOOM = opt("--zoom"); COILS = opt("--coils"); WAVES = opt("--waves"); VS = VS.split(",") if VS else list(CFG); MAN = opt("--man"); BORDER = opt("--border")
sys.argv += ["--suit", "0,0,0,1"]; exec(compile((R / "scratch/m5_review/r50/suit50.py").read_text().rsplit("if CR or FI:", 1)[0].replace("Path(__file__)", f"Path({str(R / 'scratch/m5_review/r50/suit50.py')!r})"), "suit50", "exec"))
import ballroom as BR  # noqa: E402
after54(M)
_cs = sys.argv[sys.argv.index("--shot") + 1]; _cf = {**json.loads((R / "config/m5_shotfix.json").read_text())["camera"], **json.loads(os.environ.get("CAMTEST", "{}"))}      # a camera moved since the plan (config/m5_shotfix.json "camera"; CAMTEST='{"S7.3": {...}}' for tries)
if _cs in _cf: M.CAMS["shots"][_cs].update(status="paper", stand_in_camera=_cf[_cs])
from mathutils import Vector  # noqa: E402
exec(compile((R / "scratch/m5_review/r50/floor51.py").read_text(), "floor51", "exec"))
FING = ("Index", "Middle", "Ring", "Pinky")
if RINGS:                                                           # --rings <config>: the rings on (config/m5_rings.json is off since decisions 149)
    _rc = json.loads((R / RINGS).read_text()); M.rings_cfg = lambda: _rc; _r9 = M.rings
    def rings9(who, f0):                                            # (the signet's flat face keeps its edge)
        r = _r9(who, f0)
        for o in bpy.data.objects:
            if o.name.startswith("m5_ring_") and o.type == "MESH": o.data.set_sharp_from_angle(angle=math.radians(38))
        return r
    M.rings = rings9
if ALLR:                                                            # --allrings: a ring on every finger of the main couple, to see which finger the cameras see (version key "ringid": each in its own flat colour, all else black)
    _r0 = M.rings
    def rings(who, f0):
        mc = set(M.CAMS["shots"][sid]["main_couple"]); w_ = [q for q in who if q[0] in mc]
        for si, side in enumerate(("Left", "Right")):
            for fi, fin in enumerate(FING):
                C_ = json.loads((R / "config/m5_rings.json").read_text()); C_["enabled"] = True; C_["hers"]["gone_from_frame"] = 10 ** 9; C_["signet"].update(side=side, finger=fin); C_["hers"].update(side=side, finger=fin); M.rings_cfg = lambda C_=C_: C_
                old = {o.name for o in bpy.data.objects}; _r0(w_, f0)
                for o in [o for o in bpy.data.objects if o.name not in old and o.name.startswith("m5_ring_")]: o.name = f"R58|{o.name.split('_ring_')[1].split('.')[0]}|{side}|{fin}"
        return {}
    M.rings = rings
ST = {}; OUT51 = R / sys.argv[sys.argv.index("--out") + 1]


def rig(part):
    n, b = part.split(":")
    if n == "lead3" and any(o.name == "clone_lead1_rig" for o in bpy.data.objects): n = "clone_lead1"      # (the clone floor has no lead3: her partner there)
    o = next(o for o in bpy.data.objects if o.type == "ARMATURE" and n in o.name and o.library is None); return o.matrix_world @ o.pose.bones["mixamorig:" + b].head


def base():
    sc = bpy.context.scene
    ST.update(lights=[(o, g, o.data.energy) for o, g, e in BR.K.REG["lights"]], emit=[(s, g, s.default_value) for s, g, e in BR.K.REG["emit"]], ev=sc.view_settings.exposure, floor=[(o, [s.material for s in o.material_slots]) for o in bpy.data.objects if o.name.endswith("dance_floor")], lamps={}, suit=None)
    ST["haze"] = [(n.inputs["Density"], n.inputs["Density"].default_value) for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type in ("VOLUME_SCATTER", "PRINCIPLED_VOLUME") and not n.inputs["Density"].links]
    if DUMP:
        P = [(o.name, o.data.type, round(o.data.energy, 2), [round(x, 2) for x in o.matrix_world.translation], [round(x, 2) for x in o.data.color]) for o in bpy.data.objects if o.type == "LIGHT" and not o.hide_render and o.data.energy > 0]
        G = {o.name: g for o, g, e in BR.K.REG["lights"]}; A = {}
        for n, t, e, p, c in P:
            A.setdefault(G.get(n, "-"), []).append((n, t, e, p, c))
        for g, l in A.items(): print("LIGHTS", g, len(l), "sum W", round(sum(x[2] for x in l), 1), l[:3], flush=True)
        import re
        H = {}
        for l in A.values():
            for n, ty, e, p_, c in l: H.setdefault(re.sub(r"[_.]?[-0-9_.]+$", "", n), []).append((e, p_))
        for n, l in H.items(): print("PREFIX", n, len(l), "W", round(sum(e for e, _ in l), 1), "z", round(min(q_[2] for _, q_ in l), 1), round(max(q_[2] for _, q_ in l), 1), l[0][1], flush=True)
        for r in ("follow3:Head", "lead3:Head", "follow3:Hips"): print("RIG", r, [round(x, 2) for x in rig(r)], flush=True)
        print("CAM", [[round(x, 3) for x in w] for w in sc.camera.matrix_world], sc.camera.data.lens, "haze", [round(v, 4) for _, v in ST["haze"]], "ev", ST["ev"], sc.view_settings.look, "world", [n.inputs[1].default_value for n in sc.world.node_tree.nodes if n.type == "BACKGROUND"], flush=True)


def stranger(how):
    """the see-through third dancer (S5.1 to S5.7), in passes of the same frame: "none": without him; "solid": he alone opaque, in plain grey clothes with pale skin; "mask": white where the camera sees him, all else black, with the same blur; "signs": the same for what carries writing (the door sign, EXIT, the envelope), without him"""
    sc = bpy.context.scene
    if "stranger" not in ST:
        O = [o for o in bpy.data.objects if o.type == "MESH" and any(s.material and s.material.name.startswith("m5a_featureless") for s in o.material_slots)]; ST["stranger"] = (O, [o.hide_render for o in O], {(o.name, i): (s.link, s.material) for o in O for i, s in enumerate(o.material_slots)})
        def flat(n, rgb, rough, emit=False):
            m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = next(q for q in nt.nodes if q.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
            if emit: e = nt.nodes.new("ShaderNodeEmission"); nt.links.new(e.outputs[0], next(q for q in nt.nodes if q.type == "OUTPUT_MATERIAL").inputs["Surface"]); m.cycles.emission_sampling = "NONE"
            return m
        ST["st_mat"] = {"skin": flat("s57_skin", (.50, .36, .28), .55), "cloth": flat("s57_cloth", (.36, .36, .37), .95), "white": flat("s57_white", (1, 1, 1), 1, True)}
        ST["st_view"] = (sc.view_settings.view_transform, sc.view_settings.look, sc.render.use_compositing, [(n.inputs[1], n.inputs[1].default_value) for n in sc.world.node_tree.nodes if n.type == "BACKGROUND"], sc.cycles.max_bounces, sc.cycles.samples, sc.cycles.use_denoising)
        ST["signs"] = [(o, [(s, s.link, s.material) for s in o.material_slots]) for o in bpy.data.objects if (o.name.startswith(("bal_door_sign", "bal_envelope", "bal_exit_")) or (o in ST.get("coat", []) and any(w_ in o.name.lower() for w_ in ("envelope", "notice", "lettering")))) and o.type in ("MESH", "FONT") and not o.hide_render]
        ST["letter"] = [(o, [(s, s.link, s.material) for s in o.material_slots]) for o in ST.get("coat", []) if o.name.endswith(("/  Letter", "/  Print"))]      # (the envelope in the pocket of Codex's coat)
        print("STRANGER", [(o.name, len(o.data.vertices)) for o in O], flush=True); 
    O, H, MT = ST["stranger"]; vt, lk, cp, bg, mb, sa, dn = ST["st_view"]; mk = how in ("mask", "signs", "letter") or how.startswith("skin:")
    if how.startswith("skin:"):                                                      # "skin:<role>": the same for one dancer's skin
        r_ = how.split(":")[1]; B = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and (o.name == f"cast_{r_}_Human" or o.name.split(".")[0] == "Human" and o.name.count(".") <= 1) and any(m.type == "ARMATURE" and m.object and f"_{r_}_" in m.object.name for m in o.modifiers)]
        if how not in ST: ST[how] = [(s, s.material) for o in B for s in o.material_slots]; print("SKIN", r_, [o.name for o in B], flush=True); B or print("SKIN?", [(o.name, o.hide_render, [m.object.name for m in o.modifiers if m.type == "ARMATURE" and m.object]) for o in bpy.data.objects if o.type == "MESH" and r_ in str([m.object.name for m in o.modifiers if m.type == "ARMATURE" and m.object])][:20], flush=True)
    for k_, l in [(k_, v) for k_, v in ST.items() if str(k_).startswith("skin:")]:
        for s, m_ in l: s.link = "OBJECT"; s.material = ST["st_mat"]["white"] if k_ == how else m_
    for o, l in ST["letter"]:
        for s, _, m_ in l: s.material = ST["st_mat"]["white"] if how == "letter" else m_
    for o, l in ST["signs"]:
        for s, _, m_ in l: s.material = ST["st_mat"]["white"] if how == "signs" else m_
    for o, h in zip(O, H):
        o.hide_render = True if how in ("none", "signs", "letter") or how.startswith("skin:") else h
        for i, s in enumerate(o.material_slots):
            l_, m_ = MT[(o.name, i)]; body = o.name.split(".")[0] == "Human" and o.name.count(".") == 1
            s.material = ST["st_mat"]["white"] if mk else ST["st_mat"]["skin" if body else "cloth"] if how == "solid" else m_
    sc.view_settings.look = "None"; sc.view_settings.view_transform = "Standard" if mk else vt; sc.view_settings.look = "None" if mk else lk; sc.render.use_compositing = False if mk else cp; sc.cycles.max_bounces = 0 if mk else mb; sc.cycles.samples = 24 if mk else sa; sc.cycles.use_denoising = False if mk else dn
    for i, v in bg: i.default_value = 0 if mk else v
    if mk: sc.view_settings.exposure = 0


SHIFT = json.loads((R / "config/m5_shotfix.json").read_text()).get("frame_shift", {})      # (the frame moved up so that a face is in it: human interventions 148)
def put(name, V):
    sc = bpy.context.scene; sc.camera.data.shift_y = SHIFT.get(sid, 0.0); G = V.get("groups", {})
    for o, g, e in ST["lights"]: o.data.energy = e * G.get(g, G.get("*", 1.0))
    for q, k in V.get("lights", {}).items():                                       # by the start of the lamp's name
        for o, g, e in ST["lights"]:
            if o.name.startswith("bal_" + q): o.data.energy = e * k
    for s, g, e in ST["emit"]: s.default_value = e * V.get("emit", {}).get(g, V.get("emit", {}).get("*", 1.0))
    for i, v in ST["haze"]: i.default_value = v * V.get("haze", 1.0)
    if "haze" in BR.OBJ and BR.OBJ["haze"] is not None: ST.setdefault("haze_hidden", BR.OBJ["haze"].hide_render); BR.OBJ["haze"].hide_render = True if V.get("nohaze") else ST["haze_hidden"]      # (the fog's box itself)
    sc.view_settings.exposure = ST["ev"] + V.get("ev", 0.0)
    for o, ms in ST["floor"]:
        for sl, m in zip(o.material_slots, ms): sl.material = floor51(V["floor"], BR.YEAR) if V.get("floor") else m
    for i, L in enumerate(V.get("lamps", [])):
        k = f"l51_{name}_{i}"
        if k not in ST["lamps"]:
            d = bpy.data.lights.new(k, "AREA"); d.shape = "DISK"; o = bpy.data.objects.new(k, d); sc.collection.objects.link(o); ST["lamps"][k] = (name, o); o.visible_camera = False
        o = ST["lamps"][k][1]; o.data.energy, o.data.size, o.data.color = L["w"], L["size"], L["rgb"]; a = rig(L["at"]) if L.get("at") else Vector((0, 0, 0))
        o.location = a + Vector(L["off"]); o.rotation_euler = ((rig(L["to"]) if L.get("to") else Vector(L["aim"]) if L.get("aim") else a) - o.location).to_track_quat("-Z", "Y").to_euler()
    for k, (n, o) in ST["lamps"].items(): o.hide_render = n != name
    if V.get("suit") and ST["suit"] != V["suit"]:
        assert ST["suit"] is None, "one kind of suit cloth a run"; ST["suit"] = V["suit"]; globals().update(zip(("CR", "FI", "CV", "CS"), V["suit"])); suits()
    if V.get("stranger"): stranger(V["stranger"])
    if V.get("rest"):                                                                        # "rest": which point of the undeformed skin each pixel of the sculpted hands shows (metres + 2; the second pair 8 more in x), as 32-bit floats; all else 0
        c_ = sc.cycles; c_.samples = 1; c_.use_adaptive_sampling = False; c_.use_denoising = False; c_.pixel_filter_type = "BOX"; c_.sample_clamp_direct = c_.sample_clamp_indirect = 0; sc.camera.data.dof.use_dof = False; sc.render.use_motion_blur = False
        for i, o in enumerate(sorted((o for o in bpy.data.objects if o.name.startswith("hands43_") and o.type == "MESH"), key=lambda o: o.name)):
            m = bpy.data.materials.get(f"rest58_{i}")
            if m is None:
                m = bpy.data.materials.new(f"rest58_{i}"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "rest43"; ad = nt.nodes.new("ShaderNodeVectorMath"); ad.operation = "ADD"; ad.inputs[1].default_value = (2 + 8 * i, 2, 2)
                em = nt.nodes.new("ShaderNodeEmission"); ou = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(at.outputs["Vector"], ad.inputs[0]); nt.links.new(ad.outputs[0], em.inputs["Color"]); nt.links.new(em.outputs[0], ou.inputs["Surface"]); m.cycles.emission_sampling = "NONE"
            o.data.materials.clear(); o.data.materials.append(m)
    for o in bpy.data.objects:                                                               # "ringmask": the rings white, all else black
        if o.name.startswith("m5_ring_"):
            q = ST.setdefault("ringmat", {}).setdefault(o.name, o.data.materials[0]); o.data.materials[0] = ST["st_mat"]["white"] if V.get("ringmask") else q
    if V.get("ringid"):
        sc.camera.data.dof.use_dof = False; sc.render.use_motion_blur = False; sc.cycles.samples = 1; sc.cycles.pixel_filter_type = "BOX"
        for o in bpy.data.objects:
            if o.name.startswith("R58|") and "id58" not in o:
                _, who, side, fin = o.name.split("|"); c = (110 if who == "follow3" else 220, 40 + 25 * (("Left", "Right").index(side) * 4 + FING.index(fin)), 200); m = bpy.data.materials.new(o.name); m.use_nodes = True; e = m.node_tree.nodes.new("ShaderNodeEmission")
                e.inputs[0].default_value = (*[x / 255 / 12.92 if x / 255 <= .04045 else ((x / 255 + .055) / 1.055) ** 2.4 for x in c], 1); m.node_tree.links.new(e.outputs[0], next(q for q in m.node_tree.nodes if q.type == "OUTPUT_MATERIAL").inputs["Surface"]); m.cycles.emission_sampling = "NONE"
                o.data.materials.clear(); o.data.materials.append(m); o["id58"] = 1
    bpy.context.view_layer.update()


class Px:
    def __init__(s, o, **k): s.__dict__.update(_o=o, **k)
    def __getattr__(s, n): return getattr(s._o, n)
def wear():
    """option 5: the couple's new clothes and hair in the whole scene: ours (r52/wear52.py, --wear ours:<version>) or Codex's (--wear codex: its collection NEW, the kit's meshes in its REPLACES hidden)"""
    if WEAR.startswith("ours"):
        sys.path.insert(0, str(R / "scratch/m5_review/r52")); import wear52; wear52.dress(bpy.data.objects, str(R / "renders/m5/look55/ours"), WEAR.split(":")[1]); ST["wear"] = wear52.at; return
    f = str(R / (WEAR.split(":")[1] if ":" in WEAR else "scratch/codex/look55/out/couple_codex.blend"))
    with bpy.data.libraries.load(f, link=False) as (a, b): b.collections = ["NEW"]; b.texts = [x for x in a.texts if x == "REPLACES"]
    bpy.context.scene.collection.children.link(bpy.data.collections["NEW"]); rep = [l.strip() for l in bpy.data.texts["REPLACES"].as_string().splitlines() if l.strip()]
    for n in rep:
        for o in bpy.data.objects:
            if o.name == n and any(m.type == "ARMATURE" and m.object and "dance_" in m.object.name and ("follow3" in m.object.name or "lead3" in m.object.name) for m in o.modifiers): o.hide_render = o.hide_viewport = True; print("WEAR hides", n, "library" if o.library else "local", flush=True)
    if any(o.name == "clone_lead1_rig" for o in bpy.data.objects):             # (the clone floor, r63: her partner is a clone in the leads' suit, other names; her own meshes keep theirs under clone_follow3_rig)
        for o in bpy.data.objects:
            if o.library is None and ((o.name in rep and any(m.type == "ARMATURE" and m.object and m.object.name == "clone_follow3_rig" for m in o.modifiers)) or o.name == "clone_lead1_Human.male_elegantsuit01.028"): o.hide_render = o.hide_viewport = True; print("WEAR hides", o.name, "clone floor", flush=True)
        for o in bpy.data.collections["NEW"].all_objects:                      # (Codex's coils are cut to lead3's scalp: this one gets --coils clone_lead1)
            if o and o.name.startswith("Lead | Coils"): o.hide_render = o.hide_viewport = True; print("WEAR hides", o.name, flush=True)
    if WEARF:                                                                  # --wearf: the final chorus (r68/export68.py): the Follow who is shown, whichever rig that is; the suit only on lead3 himself, in variant 3
        own_ = lambda r: [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" and m.object is r for m in o.modifiers)]; new_ = set(bpy.data.collections["NEW"].all_objects); rg_ = [o for o in bpy.data.objects if o.type == "ARMATURE" and o.library is None]
        her_ = max((r for r in rg_ if "follow3" in r.name), key=lambda r: sum(not o.hide_render for o in own_(r))); v3_ = "--variant" in sys.argv and sys.argv[sys.argv.index("--variant") + 1] == "3"
        kinds = [k for k in ("casualsuit", "long01", "shoes06") if any(k in n for n in rep)]; him_ = next((r for r in rg_ if "lead3" in r.name and any(not o.hide_render for o in own_(r))), None) if v3_ else None
        for o in own_(her_) + (own_(him_) if him_ else []):
            if o in new_: continue
            if any(k in o.name for k in kinds if o in own_(her_)) or (him_ and o in own_(him_) and any(k in o.name for k in ("elegantsuit", "afro01") if any(k in n for n in rep))): o.hide_render = o.hide_viewport = True; print("WEAR hides", o.name, "final", flush=True)
        for o in new_:
            if o.name.startswith("Lead |"): o.hide_render = o.hide_viewport = not him_; print("WEAR lead3", o.name, "shown" if him_ else "hidden", flush=True)      # (his own coils too, which the clone floor hides)
    hd_ = M.CAMS["shots"][sid].get("hidden") or []                             # (a dancer the camera plan hides in this shot: the new clothes and hair too)
    for o in [x for x in bpy.data.collections["NEW"].all_objects if x]:
        if (o.name.startswith("Lead |") and "lead3" in hd_) or (o.name.startswith("Follow |") and "follow3" in hd_): o.hide_render = o.hide_viewport = True; print("WEAR hidden in this shot", o.name, flush=True)
    print("WEAR new", [(o.name, o.type, o.hide_render, o.parent.name if o.parent else None) for o in bpy.data.collections["NEW"].all_objects], flush=True); ST["wear"] = None


def coils(role):
    """--coils <role>: a dancer whose hair is a smooth shell in the kit gets short, tight coils on it (geometry nodes on the posed shell: a small spiral at every point, 4 mm high, 0.4 mm thick, as tubes: curves in a mesh's nodes weren't drawn), lighter and glossier than his hair is, or the curls don't show in the dark; the shell under them darker, dull"""
    hs = [o for o in bpy.data.objects if o.type == "MESH" and any(k in o.name for k in ("short0", "afro0")) and not o.hide_render and (role in o.name or any(m.type == "ARMATURE" and m.object and role in m.object.name for m in o.modifiers) or any(role in c.name for c in o.users_collection))]
    print("COILS", role, [(o.name, o.library, len(o.data.vertices), [m.type for m in o.modifiers]) for o in hs], flush=True); assert hs, "no hair for " + role
    mat = None
    if mat is None:
        mat = bpy.data.materials.new("coils61"); mat.use_nodes = True; b = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (.040, .030, .023, 1); b.inputs["Roughness"].default_value = .40; b.inputs["Specular IOR Level"].default_value = .6
    u = 1 / max(1e-6, sum(hs[0].matrix_world.to_scale()) / 3); print("COILS scale", 1 / u, "size", [round(v, 3) for v in hs[0].dimensions], flush=True)
    G = bpy.data.node_groups.new("coils61", "GeometryNodeTree"); G.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); G.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = lambda k, **v: (lambda n: ([setattr(n, a, b) for a, b in v.items()], n)[1])(G.nodes.new(k)); L = G.links.new
    i, o_ = N("NodeGroupInput"), N("NodeGroupOutput"); d = N("GeometryNodeDistributePointsOnFaces", distribute_method="RANDOM"); d.inputs["Density"].default_value = 330000 / u ** 2; d.inputs["Seed"].default_value = 41
    s = N("GeometryNodeCurveSpiral"); s.inputs["Resolution"].default_value = 9; s.inputs["Rotations"].default_value = 1.7; s.inputs["Start Radius"].default_value = .0016 * u; s.inputs["End Radius"].default_value = .0024 * u; s.inputs["Height"].default_value = .0062 * u
    r = N("FunctionNodeRandomValue", data_type="FLOAT_VECTOR"); r.inputs["Min"].default_value = (-.75, -.75, -3.14); r.inputs["Max"].default_value = (.75, .75, 3.14); r.inputs["Seed"].default_value = 7
    rs = N("FunctionNodeRandomValue", data_type="FLOAT"); rs.inputs["Min"].default_value = .7; rs.inputs["Max"].default_value = 1.35; rs.inputs["Seed"].default_value = 11
    p = N("GeometryNodeInstanceOnPoints"); ro = N("GeometryNodeRotateInstances"); ro.inputs["Local Space"].default_value = True; z = N("GeometryNodeRealizeInstances"); cr = N("GeometryNodeCurveToMesh"); pc = N("GeometryNodeCurvePrimitiveCircle"); pc.inputs["Resolution"].default_value = 3; pc.inputs["Radius"].default_value = .00020 * u; L(pc.outputs[0], cr.inputs["Profile Curve"]); sm = N("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = mat; j = N("GeometryNodeJoinGeometry")
    L(i.outputs[0], d.inputs["Mesh"]); L(d.outputs["Points"], p.inputs["Points"]); L(s.outputs["Curve"], p.inputs["Instance"]); L(d.outputs["Rotation"], p.inputs["Rotation"]); L(next(x for x in rs.outputs if x.enabled), p.inputs["Scale"])
    L(p.outputs[0], ro.inputs["Instances"]); L(next(x for x in r.outputs if x.enabled), ro.inputs["Rotation"]); L(ro.outputs[0], z.inputs[0]); L(z.outputs[0], cr.inputs["Curve"]); L(cr.outputs[0], sm.inputs["Geometry"]); L(i.outputs[0], j.inputs[0]); L(sm.outputs[0], j.inputs[0]); L(j.outputs[0], o_.inputs[0])
    for o in hs:
        for k, sl in enumerate(o.material_slots):
            if sl.material:
                m = sl.material.copy(); sl.link = "OBJECT"; sl.material = m
                for n in m.node_tree.nodes:
                    if n.type == "BSDF_PRINCIPLED":
                        for q_ in list(n.inputs["Base Color"].links): m.node_tree.links.remove(q_)
                        n.inputs["Base Color"].default_value = (.010, .008, .007, 1); n.inputs["Roughness"].default_value = .8; n.inputs["Specular IOR Level"].default_value = .15
        m = o.modifiers.new("coils61", "NODES"); m.node_group = G
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for o in hs:
        e = o.evaluated_get(dg); g = e.evaluated_geometry(); print("COILS made", o.name, "mesh", len(g.mesh.vertices) if g.mesh else 0, "curves", len(g.curves.curves) if g.curves else 0, [w for w in (o.modifiers["coils61"].node_warnings if hasattr(o.modifiers["coils61"], "node_warnings") else [])], [m.show_render for m in o.modifiers], flush=True)


def waves(role):
    """--waves <role>: the clone floor (r63): the copies' hair brown instead of black, and the near copy's thick cap (the kit's afro shell) taken in close to the head and covered in loose waves, 2 cm long"""
    hair = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and any(k in o.name for k in ("short0", "afro0", "ponytail0", "bob0", "long0", "braid0"))]
    rig = lambda o: next((m.object.name for m in o.modifiers if m.type == "ARMATURE" and m.object), o.parent.name if o.parent else "")
    hair = [o for o in hair if not any(k_ in rig(o) for k_ in KEEPH)]                        # (--keephair clone_lead0,...: a leading partner's own thin cap, which 24 mm inwards is inside his skull)
    seen = {}
    for o in hair: seen.setdefault((re.sub(r"[.]\d+$", "", o.name), bool(o.library), tuple(s_.material.name for s_ in o.material_slots if s_.material)), []).append(rig(o))
    for k_, v_ in seen.items(): print("WAVES hair", k_, len(v_), v_[:3], flush=True)
    mats = {s_.material for o in hair if "clone" in o.name + rig(o) and "follow3" not in o.name + rig(o) for s_ in o.material_slots if s_.material}
    for m in mats:
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                for q_ in list(n.inputs["Base Color"].links): m.node_tree.links.remove(q_)
                n.inputs["Base Color"].default_value = (.075, .042, .024, 1); n.inputs["Roughness"].default_value = .55; n.inputs["Specular IOR Level"].default_value = .4
    print("WAVES brown", sorted(m.name for m in mats), flush=True)
    hs = [o for o in hair if role in o.name + rig(o) and o.library is None and "follow3" not in o.name + rig(o)]; assert hs, "no hair for " + role      # (role "clone_": all copies alike)
    mat = bpy.data.materials.new("waves63"); mat.use_nodes = True; b = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (.095, .053, .030, 1); b.inputs["Roughness"].default_value = .42; b.inputs["Specular IOR Level"].default_value = .5
    G = bpy.data.node_groups.new("waves63", "GeometryNodeTree"); G.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); G.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = lambda k, **v: (lambda n: ([setattr(n, a, b) for a, b in v.items()], n)[1])(G.nodes.new(k)); L = G.links.new; on = lambda n: next(x for x in n.outputs if x.enabled)
    i, o_ = N("NodeGroupInput"), N("NodeGroupOutput"); d = N("GeometryNodeDistributePointsOnFaces", distribute_method="RANDOM"); d.inputs["Density"].default_value = 260000; d.inputs["Seed"].default_value = 41
    s = N("GeometryNodeCurveSpiral"); s.inputs["Resolution"].default_value = 12; s.inputs["Rotations"].default_value = .9; s.inputs["Start Radius"].default_value = .0026; s.inputs["End Radius"].default_value = .0046; s.inputs["Height"].default_value = .017
    r = N("FunctionNodeRandomValue", data_type="FLOAT_VECTOR"); r.inputs["Min"].default_value = (1.20, -.30, -3.14); r.inputs["Max"].default_value = (1.55, .30, 3.14); r.inputs["Seed"].default_value = 7
    rs = N("FunctionNodeRandomValue", data_type="FLOAT"); rs.inputs["Min"].default_value = .6; rs.inputs["Max"].default_value = 1.15; rs.inputs["Seed"].default_value = 11
    p = N("GeometryNodeInstanceOnPoints"); ro = N("GeometryNodeRotateInstances"); ro.inputs["Local Space"].default_value = True; z = N("GeometryNodeRealizeInstances"); cr = N("GeometryNodeCurveToMesh"); pc = N("GeometryNodeCurvePrimitiveCircle"); pc.inputs["Resolution"].default_value = 3; pc.inputs["Radius"].default_value = .00016; L(pc.outputs[0], cr.inputs["Profile Curve"]); sm = N("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = mat; j = N("GeometryNodeJoinGeometry")
    L(i.outputs[0], d.inputs["Mesh"]); L(d.outputs["Points"], p.inputs["Points"]); L(s.outputs["Curve"], p.inputs["Instance"]); L(d.outputs["Rotation"], p.inputs["Rotation"]); L(on(rs), p.inputs["Scale"])
    L(p.outputs[0], ro.inputs["Instances"]); L(on(r), ro.inputs["Rotation"]); L(ro.outputs[0], z.inputs[0]); L(z.outputs[0], cr.inputs["Curve"]); L(cr.outputs[0], sm.inputs["Geometry"]); L(i.outputs[0], j.inputs[0]); L(sm.outputs[0], j.inputs[0]); L(j.outputs[0], o_.inputs[0])
    tx = bpy.data.textures.new("waves63", "CLOUDS"); tx.noise_scale = .022
    for o in hs:
        m = o.modifiers.new("in63", "DISPLACE"); m.strength = -.024; m.mid_level = 0
        m = o.modifiers.new("sub63", "SUBSURF"); m.levels = m.render_levels = 2
        m = o.modifiers.new("tufts63", "DISPLACE"); m.texture = tx; m.texture_coords = "LOCAL"; m.strength = .011; m.mid_level = .5
        m = o.modifiers.new("waves63", "NODES"); m.node_group = G
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for o in hs: g = o.evaluated_get(dg).evaluated_geometry(); print("WAVES made", o.name, len(g.mesh.vertices) if g.mesh else 0, flush=True)


def man(kind):
    """--man silver|bald: S8.3's lead as another man for his head alone (production log 253): silver: his waves white and fuller, and a full beard grown from the jaw of his own skin mesh (it follows the rig); bald: no hair at all"""
    import numpy as np
    rig = lambda o: next((m.object.name for m in o.modifiers if m.type == "ARMATURE" and m.object), "")
    own = [o for o in bpy.data.objects if o.type == "MESH" and o.library is None and "clone_lead1" in o.name + rig(o) and "follow" not in o.name + rig(o)]
    hair = [o for o in own if "afro0" in o.name]; assert hair, [o.name for o in own]
    if kind == "bald":
        for o in hair: o.hide_render = o.hide_viewport = True
        print("MAN bald", [o.name for o in hair], flush=True); return
    def silver(m, k):
        m = m.copy(); m.use_nodes = True
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                for q_ in list(n.inputs["Base Color"].links): m.node_tree.links.remove(q_)
                n.inputs["Base Color"].default_value = (.62 * k, .60 * k, .56 * k, 1); n.inputs["Roughness"].default_value = .5
        return m
    G = next(m for m in hair[0].modifiers if m.name == "waves63").node_group.copy(); G.name = "waves_silver"
    for n in G.nodes:
        if n.type == "SET_MATERIAL": n.inputs["Material"].default_value = silver(n.inputs["Material"].default_value, 1.0)
    for o in hair:
        for s_ in o.material_slots: s_.link = "OBJECT"; s_.material = silver(s_.material or bpy.data.materials["waves63"], .8)
        o.modifiers["in63"].strength = -.008; o.modifiers["waves63"].node_group = G
    body = max((o for o in own if not o.hide_render and "afro0" not in o.name and any(k in o.name.lower() for k in ("body", "human"))  and not any(k in o.name.lower() for k in ("shoe", "suit", "brow", "lash", "eye", "teeth", "tongue"))), key=lambda o: len(o.data.vertices))
    b = body.copy(); b.data = body.data.copy(); b.name = "clone_lead1_beard"; body.users_collection[0].objects.link(b)
    import bmesh
    hv = np.array([hair[0].matrix_world @ v.co for v in hair[0].data.vertices]); bv = np.array([body.matrix_world @ v.co for v in body.data.vertices]); print("MAN rest", body.name, len(bv), "body z", bv[:, 2].min(), bv[:, 2].max(), "hair", hv.min(0), hv.max(0), flush=True)
    np.savez(OUT51.parent / "man_rest.npz", body=bv, hair=hv)
    top = bv[:, 2].max(); H = [v for v in bv if v[2] > top - .16]; mx = float(np.mean([v[0] for v in H])); fy = float(np.min([v[1] for v in H if v[2] < top - .08]))      # (he looks along -y at rest; fy: the tip of his nose)
    mx = float(np.median([v[0] for v in H])); tip = min((v for v in bv if abs(v[0] - mx) < .01 and top - .185 < v[2] < top - .15), key=lambda v: v[1]); fy, zn = float(tip[1]), float(tip[2]); print("MAN nose z", zn - top, "y", fy, flush=True)
    def keep(v):                                                                            # chin, jaw, upper lip and the sides up to the ears; not the lips
        x, y, z = v[0] - mx, v[1] - fy, v[2] - zn
        lips = abs(x) < .022 and abs(z + .039) < .007 and y < .05
        return (-.115 < z < -.021 and y < .115 and not lips) or (.060 <= y < .095 and -.1 < z < .035)
    bm = bmesh.new(); bm.from_mesh(b.data); bm.verts.ensure_lookup_table(); mw = body.matrix_world
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(mw @ v.co)], context="VERTS"); bm.to_mesh(b.data); bm.free()
    b.data.materials.clear(); b.data.materials.append(silver(bpy.data.materials["waves63"], .8))
    m = b.modifiers.new("sub", "SUBSURF"); m.levels = m.render_levels = 1
    m = b.modifiers.new("out", "DISPLACE"); m.strength = .016; m.mid_level = 0
    m = b.modifiers.new("tufts", "DISPLACE"); m.texture = bpy.data.textures["waves63"]; m.texture_coords = "LOCAL"; m.strength = .012; m.mid_level = .5
    m = b.modifiers.new("curls", "NODES"); m.node_group = G
    b.hide_render = b.hide_viewport = False
    bpy.context.view_layer.update(); g = b.evaluated_get(bpy.context.evaluated_depsgraph_get()).evaluated_geometry(); print("MAN silver", b.name, "beard verts", len(b.data.vertices), "made", len(g.mesh.vertices) if g.mesh else 0, flush=True)


def coat():
    """--coat <blend>: the coats of the stand by the door as Codex tailored them (human interventions 142): its collection NEW, what it REPLACES hidden"""
    old = set(bpy.data.objects); tx = set(bpy.data.texts)
    with bpy.data.libraries.load(str(R / COAT), link=False) as (a, b): b.collections = ["NEW"]; b.texts = [x for x in a.texts if x.startswith("REPLACES")]
    n = [o for o in bpy.data.objects if o not in old]; c = next(c for c in bpy.data.collections if c.name.startswith("NEW") and any(o in n for o in c.all_objects)); bpy.context.scene.collection.children.link(c)
    rep = [l.strip() for t in bpy.data.texts if t not in tx for l in t.as_string().splitlines() if l.strip()]
    for o in old:
        if o.name in rep and o.library is None: o.hide_render = o.hide_viewport = True
    if DUST is not None:                                            # --dust <0..1>: Codex's one dial, the group "Dust | all coats"
        g_ = [g for g in bpy.data.node_groups if g.name.startswith("Dust")]; v_ = [n_ for g in g_ for n_ in g.nodes if n_.type == "VALUE" and "Dust" in (n_.label or n_.name)]; assert v_, [g.name for g in g_]
        for n_ in v_: n_.outputs[0].default_value = float(DUST)
        print("DUST", DUST, len(v_), flush=True)
    ST["coat"] = [o for o in n if o.type in ("MESH", "FONT", "CURVES", "CURVE")]; print("COAT new", [(o.name, o.type) for o in ST["coat"]], "hidden", rep, flush=True)
def render(**k):
    sc = bpy.context.scene; p = Path(sc.render.filepath)
    if not ST:
        base()
        if COAT: coat()
        if WEAR: wear()
        if COILS: [coils(r_) for r_ in COILS.split(",")]
        if WAVES: waves(WAVES)
        if MAN: man(MAN)
        for im_ in bpy.data.images:                                  # (the trainers without their makers' marks: scripts/m5/shoes.py; the brief: labels, not logos)
            n_ = next((n for n in ("shoes05_diffuse", "shoes06_diffuse") if n in im_.name or n in im_.filepath), None); f_ = R / f"renders/m5/look61/shoes/{n_}.png"
            if n_ and f_.exists():
                if im_.packed_file: im_.unpack(method="REMOVE")
                im_.filepath = str(f_); im_.reload(); print("SHOES", im_.name, flush=True)
        if GRIP4:                                                   # --grip4 <out.json>: the hands close on 4 of every sugar push (r53/grip4.py; human interventions 134)
            a_, b_ = (int(v) for v in sys.argv[sys.argv.index("--frames") + 1].split("-")); sys.path.insert(0, str(R / "blender")); import m5_grip4; m5_grip4.stretch(a_, b_, GRIP4)
        if CYC:                                                     # path traced: samples a pixel, the noise taken out by OptiX
            sc.render.engine = "CYCLES"; c = sc.cycles; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
            for d in pr.devices: d.use = d.type == "OPTIX"
            c.device = "GPU"; c.samples = int(CYC); c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = "OPTIX"; c.max_bounces = 8; c.diffuse_bounces = 4; c.glossy_bounces = 4; c.transmission_bounces = 6; c.volume_bounces = 0; c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False; c.use_light_tree = True; sc.render.use_persistent_data = True; sc.cycles_curves.shape = "RIBBONS"
            for o in bpy.data.objects:                                   # (the preview engine never shows a lamp itself; path traced, a camera above the 12 m ceiling_bounce at 4.6 m looked through its glow: a veil with a sharp corner on the floor)
                if o.type == "LIGHT": o.visible_camera = False
                if o.type == "LIGHT" and "ceiling_bounce" in o.name: o.visible_glossy = False
            print("CYCLES", CYC, [d.name for d in pr.devices if d.use], flush=True)
    if ST.get("wear"): ST["wear"](sc.frame_current_final)
    if ST.get("tick"): ST["tick"](int(re.sub(r"\D", "", p.stem))); bpy.context.view_layer.update()      # (a shot whose scene stands still, moved by the picture's own number)
    if BORDER:                                                                              # --border x0,y0,x1,y1 (in 1280 x 720): only this box of the picture, the rest black, the size as ever
        x0_, y0_, x1_, y1_ = (float(v) for v in BORDER.split(",")); rd = sc.render; rd.use_border, rd.use_crop_to_border = True, False; rd.border_min_x, rd.border_max_x, rd.border_min_y, rd.border_max_y = x0_ / 1280, x1_ / 1280, 1 - y1_ / 720, 1 - y0_ / 720
    if ZOOM:                                                                                # --zoom x0,y0,scale: a piece of the picture (1280/scale wide, from x0, y0 in 1280 x 720), as 1280 x 720, everything sharp
        x0_, y0_, s_ = (float(v) for v in ZOOM.split(",")); rd = sc.render; rd.resolution_x, rd.resolution_y, rd.resolution_percentage = int(1280 * s_), int(720 * s_), 100; rd.use_border = rd.use_crop_to_border = True
        rd.border_min_x, rd.border_max_x = x0_ / 1280, x0_ / 1280 + 1 / s_; rd.border_max_y, rd.border_min_y = 1 - y0_ / 720, 1 - y0_ / 720 - 1 / s_; sc.camera.data.dof.aperture_fstop = 14; rd.use_motion_blur = False
    if RPASS:                                                                               # --ringpass <scale>: only the piece of the picture round the main couple's rings (and any other within 4 m), at <scale> x 1920; nothing where none is in view
        from bpy_extras.object_utils import world_to_camera_view as wcv
        bpy.context.view_layer.update(); dg_ = bpy.context.evaluated_depsgraph_get(); mc = set(M.CAMS["shots"][sid]["main_couple"]) | {"follow3"}; X_ = []
        for o in bpy.data.objects:
            if not o.name.startswith("m5_ring_") or o.hide_render: continue
            e = o.evaluated_get(dg_); me = e.to_mesh(); P_ = [wcv(sc, sc.camera, e.matrix_world @ v_.co) for v_ in list(me.vertices)[::4]]; e.to_mesh_clear(); d_ = min(q.z for q in P_)
            if d_ <= .1 or not (o.name.split("_ring_")[1].split(".")[0] in mc or d_ < 4): continue
            b_ = [min(q.x for q in P_), max(q.x for q in P_), min(q.y for q in P_), max(q.y for q in P_)]
            if b_[1] > 0 and b_[0] < 1 and b_[3] > 0 and b_[2] < 1: X_.append((o.name, b_))
        if not X_: sc.render.filepath = str(p); p.parent.mkdir(parents=True, exist_ok=True); p.touch(); return {"FINISHED"}
        rd = sc.render; rd.resolution_x, rd.resolution_y, rd.resolution_percentage = 1920, 1080, int(100 * float(RPASS)); rd.use_border = True; rd.use_crop_to_border = False; mx, my = 45 / 1920, 45 / 1080
        rd.border_min_x, rd.border_max_x = max(0, min(b[0] for _, b in X_) - mx), min(1, max(b[1] for _, b in X_) + mx); rd.border_min_y, rd.border_max_y = max(0, min(b[2] for _, b in X_) - my), min(1, max(b[3] for _, b in X_) + my)
        print("RINGPASS", sc.frame_current_final, [(n, [round(v, 4) for v in b]) for n, b in X_], flush=True)
    for v in VS:
        o = OUT51 / v / sid / f"{p.stem}.{'exr' if CFG[v].get('rest') else 'png'}"
        if o.exists(): continue
        put(v, CFG[v]); sc.render.filepath = str(o)
        if CFG[v].get("rest"):
            im_ = sc.render.image_settings; im_.file_format = "OPEN_EXR"; im_.color_depth = "32"; im_.color_mode = "RGB"
            if not ZOOM: sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 100
        t0 = time.time(); bpy.ops.render.render(write_still=True); print("LOOK51", v, sid, p.stem, round(time.time() - t0, 1), "s", sc.render.engine, flush=True)
    if CFG[VS[0]].get("rest"): p.parent.mkdir(parents=True, exist_ok=True); p.touch()
    if not p.exists(): p.parent.mkdir(parents=True, exist_ok=True); os.link(OUT51 / VS[0] / sid / f"{p.stem}.png", p)      # (the animatic looks for its own file)
    sc.render.filepath = str(p); return {"FINISHED"}
M.bpy = Px(bpy, ops=Px(bpy.ops, render=Px(bpy.ops.render, render=render)))
if NOSKIN: print("NOSKIN", bool(M.AN.get("end_skin", {}).get("shots", {}).pop(sys.argv[sys.argv.index("--shot") + 1], None)), flush=True)      # (human interventions 146: no hands grown together before the ending; ordinary ones under the lost data)
M.main()
