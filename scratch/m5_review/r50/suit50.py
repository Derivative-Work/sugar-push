"""suit50.py: the fifth candidate's scene (r45/run45.py) at 1280 x 720 with cloth on the plain suits (the look test, 2026-12-27: in close shots Wan reads the smooth suit as thin stretch cloth, in the clones' cut as
knitwear). Before the first frame every material of an object with "elegantsuit" in its name gets: soft ridged creases and a finer pull of the cloth as a bump in the undeformed mesh's own coordinates (they move with
him), a woven unevenness in its colour, no sheen, less gloss. --suit <crease mm>,<fine mm>,<colour +->,<creases per m> . blender ... --python suit50.py -- --suit 6,1.5,.18,5.5 --what shot --shot S3.2 --frames 1258-1258 --out <dir>"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]
i = sys.argv.index("--suit"); CR, FI, CV, CS = (float(x) for x in sys.argv[i + 1].split(",")); del sys.argv[i:i + 2]
exec(compile((R / "scratch/m5_review/r45/run45.py").read_text().rsplit("M.main()", 1)[0], "run45", "exec"))
M.AN["size"] = [1280, 720]; DONE = []


def cloth(m, dims):
    nt = m.node_tree; N, L = nt.nodes.new, nt.links.new
    P = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]
    tc = N("ShaderNodeTexCoord"); sc = N("ShaderNodeVectorMath"); sc.operation = "MULTIPLY"; sc.inputs[1].default_value = dims; L(tc.outputs["Generated"], sc.inputs[0])        # metres on the undeformed cloth
    def noise(kind, scale, detail, dist, sq=(1, 1, 1)):
        v = N("ShaderNodeVectorMath"); v.operation = "MULTIPLY"; v.inputs[1].default_value = sq; L(sc.outputs[0], v.inputs[0])
        n = N("ShaderNodeTexNoise"); n.noise_type = kind; n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Distortion"].default_value = dist; L(v.outputs[0], n.inputs["Vector"]); return n
    cr = noise("RIDGED_MULTIFRACTAL", CS, 2.0, .8, (1, 1, .5)); fi = noise("FBM", 38, 4.0, .3); we = noise("FBM", 420, 2.0, 0)
    for p in P:
        b1 = N("ShaderNodeBump"); b1.inputs["Distance"].default_value = CR / 1000; b1.inputs["Strength"].default_value = 1.0; L(cr.outputs[0], b1.inputs["Height"])
        b2 = N("ShaderNodeBump"); b2.inputs["Distance"].default_value = FI / 1000; b2.inputs["Strength"].default_value = 1.0; L(fi.outputs[0], b2.inputs["Height"]); L(b1.outputs[0], b2.inputs["Normal"])
        old = p.inputs["Normal"].links
        if old: L(old[0].from_socket, b1.inputs["Normal"])
        L(b2.outputs[0], p.inputs["Normal"])
        for k, v in (("Sheen Weight", 0.0), ("Roughness", .92), ("Specular IOR Level", .22)):
            for l in list(p.inputs[k].links): nt.links.remove(l)
            p.inputs[k].default_value = v
        bc = p.inputs["Base Color"]; mu = N("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs[0].default_value = 1.0
        mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = 1 - CV; mr.inputs[4].default_value = 1 + CV; L(we.outputs[0], mr.inputs[0])
        if bc.links: L(bc.links[0].from_socket, mu.inputs[6])
        else: mu.inputs[6].default_value = bc.default_value
        L(mr.outputs[0], mu.inputs[7]); L(mu.outputs[2], bc)


def suits(*a):
    if DONE: return
    DONE.append(1); seen = {}
    for o in bpy.data.objects:
        if o.type != "MESH" or "elegantsuit" not in o.name.lower() or "female" in o.name.lower() or o.hide_render: continue
        for sl in o.material_slots:
            m = sl.material
            if m is None or not m.use_nodes: continue
            if m.name_full not in seen:
                P = [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"]; bb = [max(c[k] for c in o.bound_box) - min(c[k] for c in o.bound_box) for k in range(3)]
                print("SUIT", o.name, m.name_full, "library" if m.library else "local", "size", [round(x, 2) for x in bb], [(round(p.inputs["Roughness"].default_value, 2), round(p.inputs["Sheen Weight"].default_value, 2), round(p.inputs["Specular IOR Level"].default_value, 2), bool(p.inputs["Normal"].links), bool(p.inputs["Roughness"].links)) for p in P], flush=True)
                cloth(m, bb); seen[m.name_full] = m                                # (in place, in memory only: the slots of linked objects can't be changed)
    print("SUIT", len(seen), "materials", flush=True)


if CR or FI: bpy.app.handlers.render_pre.append(bpy.app.handlers.persistent(suits))
M.main()
