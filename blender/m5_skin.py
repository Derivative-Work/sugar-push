"""M5 skin tone under route (b) (decisions 72), the Blender side.

- --figs: the figure library's skin, per figure: the body mesh's skin texture in assets/figures/figures.blend
  (fig_NN_stand, 0-47) and in M5's new people (assets/figures/figures_m5.blend, 48 up), as "dark" (the MakeHuman
  <age>_darkskinned_<sex> textures) or "light" -> config/m5_figure_skins.json. The skin check reads it for ID renders
  made before their description named the skin a person is seen in (crowd_take.skin_class).
- otherwise: blender/m4_stage.py's build of a shot (the hall, the accepted dance, the shot camera; the joints checked
  against round 23) with the class in M5's working cast (--cast config/m5_cast.json: stage_cast) and nothing staged
  (no clones, hands or floor), into renders/m5/skin/shots/<shot>/: depth (route (b)'s guide), mask (the Follow's
  silhouette, the 2025 setting's attention mask), final (route (a): the Blender frame the keys start from and the skin
  check's reference), skin (the skin check's ID render every 4th frame) and, after it, people_ids (the whole-person ID
  render at the same frames: the skin check's room mask and the levers' per-person masks).
The rig: another agent is running the dance's next round on blender/dance_steps.py, uncommitted. M5_PIN=scratch imports
the committed copy (scratch/dance_steps.py, git show HEAD:) first, as blender/m5_crowd.py does, so the build is round
23 as committed and its footwork comes from round 23's cache.
Usage: blender -b --factory-startup --python blender/m5_skin.py -- --figs
       M5_PIN=scratch blender -b --factory-startup -t 4 --python blender/m5_skin.py -- --shot S2.2 \
           --what depth,mask,final,skin --cast config/m5_cast.json --no-clones --no-hands --no-floor
"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
PIN = os.environ.get("M5_PIN")
if PIN and "--figs" not in sys.argv:
    sys.path.insert(0, str(ROOT / PIN))
    import dance_steps  # noqa: E402,F401  (the committed round, pinned)
    sys.path.remove(str(ROOT / PIN))
    print("M5SKIN pinned", dance_steps.__file__, flush=True)
import bpy  # noqa: E402

OUT_REL = "renders/m5/skin/shots"
SKIN_SLOT = ("body", "ears")


def figs():
    """The body's skin texture of every library figure (its stand pose: the same people in every pose)."""
    out = {}
    for lib in ("assets/figures/figures.blend", "assets/figures/figures_m5.blend"):
        with bpy.data.libraries.load(str(ROOT / lib), link=True) as (src, dst):
            dst.collections = [c for c in src.collections if c.startswith("fig_") and c.endswith("_stand")]
        for c in dst.collections:
            n = int(c.name.split("_")[1])
            tex = None
            for o in c.all_objects:
                if o.type != "MESH":
                    continue
                for m in o.data.materials:
                    if m is None or not m.node_tree or not any(s in m.name.lower() for s in SKIN_SLOT):
                        continue
                    t = [nd.image.name for nd in m.node_tree.nodes if nd.type == "TEX_IMAGE" and nd.image]
                    if t and "diffuse" in t[0]:
                        tex = tex or t[0]
            out[str(n)] = {"skin_tex": tex, "skin": None if tex is None else "dark" if "darkskinned" in tex else "light",
                           "library": lib}
    doc = ("blender/m5_skin.py --figs: each library figure's body skin texture (fig_NN_stand), 'dark' for MakeHuman's "
           "darkskinned textures; read by scripts/m4/crowd_take.py skin_class for ID renders whose description "
           "predates decisions 72 (a person's skin from the meshes that render)")
    p = ROOT / "config" / "m5_figure_skins.json"
    p.write_text(json.dumps({"_doc": doc, "figures": dict(sorted(out.items(), key=lambda kv: int(kv[0])))}, indent=1))
    print("M5SKIN figs", len(out), "->", p.relative_to(ROOT), flush=True)


def build():
    import m4_crowd_take as MCT
    import m4_shots as MS
    import m4_stage as STG
    STG.ST["out"] = OUT_REL           # the shot's folder: renders/m5/skin/shots/<shot>[_<tag>]
    _do_skin = MS.do_skin

    def do_skin(st, frames):
        """The skin ID render, then the whole-person ID render at the same frames (it reassigns every material
        again from the originals, so it can follow)."""
        t = _do_skin(st, frames)
        if MS.NO_RENDER:
            return t
        body = {n: d_.rig for n, d_ in st["info"]["floor"].dancers.items()}
        rep = MCT.render_skin(bpy.context.scene, st["cam"], frames, body, full=True, at=frames[::4],
                              od=st["sd"] / "people_ids")
        print("M5SKIN people", json.dumps(rep), flush=True)
        return t
    MS.do_skin = do_skin
    STG.main()


if __name__ == "__main__":
    if "--figs" in sys.argv:
        figs()
    else:
        build()
