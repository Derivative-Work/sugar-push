"""Extra full-length wardrobe inspection. Camera overrides stay in memory."""
import bpy
import os
from mathutils import Vector
from pathlib import Path

folder = Path(__file__).resolve().parent.parent/'angles'
folder.mkdir(exist_ok=True)
s = bpy.context.scene
cam = s.camera
s.frame_set(int(os.environ.get('SIDE', 560)))
cam.animation_data_clear()
cam.data.animation_data_clear()
cam.data.dof.use_dof = False
cam.data.lens = 57
s.render.resolution_x, s.render.resolution_y = 940, 1050
s.render.resolution_percentage = 100
s.render.use_motion_blur = False
s.render.image_settings.file_format = 'PNG'
s.cycles.samples = 48
s.cycles.device = 'CPU'
s.cycles.use_adaptive_sampling = False
for key, default, eye, target in [
        ('SIDE', 560, [-.04, -3.22, .993], [-.1, 0, .86]),
        ('REVERSE', 590, [-2.39, 2.24, 1.26], [-.11, 0, .85])]:
    f = int(os.environ.get(key, default))
    cam.location = Vector(eye)
    cam.rotation_euler = (Vector(target)-cam.location).to_track_quat('-Z', 'Y').to_euler()
    s.frame_set(f)
    s.render.filepath = str(folder/f'{key.lower()}_{f}.png')
    bpy.ops.render.render(write_still=True)
if os.environ.get("FASTEXIT"):
    os._exit(0)
