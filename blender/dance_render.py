"""One share of a span's renders (dance.py `render_parallel`): the previews and the depth guide for a contiguous run of
frames, from the posed scene dance.py saved after the solve, with dance.py's own render settings.
Run by dance.py: blender -b --factory-startup <span>/_render.blend --python blender/dance_render.py -- <job.json>"""
import json
import sys
import time
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dance as D  # noqa: E402


def main():
    job = json.loads(Path(sys.argv[sys.argv.index("--") + 1]).read_text())
    sc = bpy.context.scene
    for t in job["tasks"]:
        D.render_settings(t["size"], t["samples"])
        if t["kind"] == "depth":
            D.depth_setup(job["cfg"])
        sc.camera = bpy.data.objects[t["cam"]]
        for n in job["colls"]:       # as dance.set_hidden: the dancers this camera leaves out
            c = bpy.data.collections[n]
            hide = n in t["hidden"]
            for o in c.objects:
                if o.type == "MESH":
                    o.hide_render = hide
            c.hide_render = hide
        out = Path(t["out"])
        out.mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        fr = job["frames"]
        if fr == list(range(fr[0], fr[-1] + 1)):      # as render_cam: one animation render over the run of frames
            sc.frame_start, sc.frame_end = fr[0], fr[-1]
            sc.render.filepath = str(out) + "/"
            bpy.ops.render.render(animation=True)
        else:
            for f in fr:
                sc.frame_set(f)
                sc.render.filepath = str(out / f"{f:04d}.png")
                bpy.ops.render.render(write_still=True)
        if t["kind"] == "depth":
            D.depth_clear()
        print(f"DANCE_RENDER {t['kind']} {t['cam']}: {len(job['frames'])} frames in {time.time() - t0:.1f} s", flush=True)


main()
