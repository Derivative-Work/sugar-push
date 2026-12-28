import bpy as b
import os
import sys
import time
s = b.context.scene
s.render.engine = 'CYCLES'
s.cycles.device = 'CPU'
s.cycles.samples = int(os.environ.get('SAMPLES', 6))
s.cycles.use_adaptive_sampling = False
s.cycles.max_bounces = 4
s.cycles.diffuse_bounces = 2
s.cycles.glossy_bounces = 2
s.cycles.transparent_max_bounces = 10
s.cycles.use_denoising = True
s.render.resolution_percentage = int(os.environ.get('SIZE', 70))
s.render.image_settings.file_format = 'PNG'
s.render.use_motion_blur = bool(int(os.environ.get('MB', 0)))
s.render.use_persistent_data = True
s.render.use_compositing = False
for f in sys.argv[sys.argv.index('--')+1:]:
    s.frame_set(int(f))
    s.render.filepath = os.path.abspath(os.environ.get('PREFIX', 'work/render_')+f+'.png')
    t = time.time()
    b.ops.render.render(write_still=True)
    print('RENDER', f, time.time()-t, flush=True)
if os.environ.get("FASTEXIT"):
    os._exit(0)
