"""M3 dance rig: integration test of the API in the ballroom. Builds the hall with blender/ballroom.py's build()
(year 2015, its own extras off; nothing in the ballroom's files is changed), adds the dancers with
dance.add_dancers(span=("19.1", "19.3")) into the open scene, and renders frame 1456 (chorus 1, count 2) through
three of the ballroom's cameras.
Usage: blender -b --factory-startup --python blender/dance_ballroom_test.py -- renders/m3/dance/ballroom_test
"""
import sys
import time
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ballroom as BR  # noqa: E402
import dance  # noqa: E402

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(parents=True, exist_ok=True)
t0 = time.time()
info = BR.build(year="2015", state="lit", into_current=False, people=False)
t1 = time.time()
d = dance.add_dancers(span=("19.1", "19.3"), lanes=None, into_current=True, checks=False, contacts=False)
t2 = time.time()
print("DANCEBR built", round(t1 - t0, 1), "s; dancers", round(t2 - t1, 1), "s; frames", d["frames"], "people",
      len(d["people"]))
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 960, 540
for name in ("wide_entrance", "slot_mid", "overhead"):
    cam = info["cameras"].get(name)
    if cam is None:
        continue
    sc.camera = cam
    sc.frame_set(1456)
    sc.render.filepath = str(out / f"ballroom_{name}_1456.png")
    bpy.ops.render.render(write_still=True)
print("DANCEBR done", round(time.time() - t0, 1))
