"""A short film of everything the ice pop does: python film.py [px] [samples] -> work/ice-pop.mp4. Needs ffmpeg."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SIZE, SPP_ = (int(a) for a in (sys.argv[1:] + ['720', '10'][len(sys.argv) - 1:])[:2])
text = open(HERE + '/studio.py', encoding='utf8').read()
sys.argv = ['studio.py']; os.environ['SPP'] = str(SPP_); __file__ = HERE + '/studio.py'
exec(text[:text.index('for name in WANT or VIEWS:')])
# (surfer clip, frame) or a frame of the burst
STEPS = [('Surfer_IcePop_Freeze', f) for f in range(1, 16)] + [('Surfer_IcePop', f) for f in range(2, 26)] + [('Surfer_IcePop_Bump', f) for f in range(2, 26)] + [('burst', f) for f in range(1, 47)]
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 30; figures_reset()
az, view = 14, 4.6; target = V((0, 0, 1.85)); v = P(az, 6); q = (-v).to_track_quat('-Z', 'Y').to_matrix(); studio(az, -.004, view)
for a, e, p, c, w in ((-42, 40, 38, (1, .95, .87), 1.), (58, 16, 13, (.8, .9, 1), 1.4), (172, 46, 34, (1, 1, 1), .9)): soft(target, view * 1.3, az + a, e, p, c, w)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 85; cam.data.clip_end = 2000
cam.location = target + v * view * 85 / 36 * 1.03; cam.rotation_euler = q.to_euler(); s.render.resolution_x = s.render.resolution_y = SIZE; s.render.resolution_percentage = 100
s.render.use_persistent_data = True; s.cycles.max_bounces = 3; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 95
os.makedirs(HOME + '/work/film', exist_ok=True)
for i, (clip_, f) in enumerate(STEPS):
    if clip_ == 'burst': meshes = [bits('Tropical', 'IcePopBits_Burst', f)] + (frozen('kip', 'Tropical', 'Surfer_IcePop', f)[:1] if f < 5 else [])
    else: meshes = frozen('kip', 'Tropical', clip_, f)
    obs = []
    for me in meshes: o = bpy.data.objects.new('now', me); s.collection.objects.link(o); obs.append(o)
    s.render.filepath = '%s/work/film/%03d.jpg' % (HOME, i); bpy.ops.render.render(write_still=True)
    for o in obs: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', HOME + '/work/film/%03d.jpg', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', HOME + '/work/ice-pop.mp4'], check=True)
print('OUT film', len(STEPS), 'frames')
