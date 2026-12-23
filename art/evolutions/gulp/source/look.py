"""Small check pictures straight from the build script: python look.py <file> <root> <clip> <frame:azimuth:height[:size[:x:y:z]]> ... -> work/look.png"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__)); FILE_, ROOT_, CLIP, JOBS = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
exec(open(HERE + '/kit.py', encoding='utf8').read())
T0 = time.time(); S = begin(); collection('look')
exec(open(HERE + '/%s.py' % FILE_, encoding='utf8').read())
for p in PIECES: p()
print('OUT built %.0f s' % (time.time() - T0))
for o in bpy.data.objects:
    if o.type == 'MESH': print('OUT', o.name, tris(o), [round(x, 2) for x in o.dimensions])
r = bpy.data.objects[ROOT_]; show([r]); play(CLIP); look_setup(int(os.getenv('PX', '520')), int(os.getenv('SPP', '10')))
for h in filter(None, os.getenv('HIDE', '').split(',')): bpy.data.objects[h].hide_render = True
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = 60; files = []
S.render.use_persistent_data = True
for k, j in enumerate(JOBS):
    q = [float(a) for a in j.split(':')]; S.frame_set(int(q[0])); a, e = radians(q[1]), radians(q[2]); size = q[3] if len(q) > 3 else 2.4; at_ = V(q[4:7]) if len(q) > 6 else V((0, 0, 0))
    v = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); cam.location = at_ + v * size * 1.75; cam.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
    S.render.filepath = ROOT + '/work/look_%d.png' % k; bpy.ops.render.render(write_still=True); files.append(S.render.filepath)
from PIL import Image
px = S.render.resolution_x; n = int(os.getenv('COLS', '3')); sheet = Image.new('RGB', (px * min(n, len(files)), px * ((len(files) + n - 1) // n)))
for k, f in enumerate(files): sheet.paste(Image.open(f).convert('RGB'), (k % n * px, k // n * px))
sheet.save(ROOT + '/work/look.png'); print('OUT done %.0f s' % (time.time() - T0))
