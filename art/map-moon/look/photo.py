"""Pictures of the finished moon, most of them from the owner's camera: 8.4 m behind the car, 4.7 m up, 90 degrees wide.

  blender -b moon-look.blend --python-exit-code 1 -P look/photo.py -- [view ...]        PCT, SPP and OUT are optional"""
import json, os, sys
from math import *
from pathlib import Path
import bpy, numpy as np
from mathutils import Matrix, Vector as V
if 'Moon • ground' not in bpy.data.objects: bpy.ops.wm.open_mainfile(filepath=str(Path('moon-look.blend').resolve()))
s = bpy.context.scene; db = bpy.data; plan = json.loads(Path('work/map.json').read_text()); X0, X1, Y0, Y1 = plan['extent']; Z = np.load('work/map.npz')['z'].astype(float)


def ht(x, y): u, v = min(max(x - X0, 0), X1 - X0 - 1e-3), min(max(y - Y0, 0), Y1 - Y0 - 1e-3); i, j = int(u), int(v); a, b = u - i, v - j; return (1 - a) * ((1 - b) * Z[j, i] + b * Z[j + 1, i]) + a * ((1 - b) * Z[j, i + 1] + b * Z[j + 1, i + 1])


R = plan['ramp']; F = np.array(plan['roads'][3])
# name: car x, y, heading, look up by, metres above the ground, nose up by
CAR = {'look-01-start': (0, -58, 90, 5.4), 'look-02-left-eye': (-163, 116, -16, -1.4), 'look-03-in-the-eye': (-124, 88, 30, 6.), 'look-04-grin': (-101, -128, -30, 2.6), 'look-05-ski-jump': (152, -206, 180, 4.4), 'look-06-in-the-air': (R[0] - 44, R[1], 180, -2., 13.4, 6.), 'look-07-eyebrow': (70, 126, 62, 5.4),
       'look-08-burp-hole': (-222, -112, 38, 4.4), 'look-09-lever': (118, -44, 27, 9.), 'look-10-edge': (-240, -30, 188, 6.), 'look-11-swan': (F[60, 0], F[60, 1], 78, 7.), 'look-12-towers': (22, -52, 58, 2.4), 'look-13-black-run': (-140, 150, 142, 5.)}
AIR = {'look-20-face': ((-60, -560, 470), (0, -40, 0), 30), 'look-21-overview': ((-330, -430, 170), (30, 30, 10), 24), 'look-22-above': ((0, 0, 900), None, 0), 'overview': ((-40, -250, 60), (60, 200, 95), 26)}
want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [*CAR, *AIR]
with db.libraries.load(str(Path('../hero-buggy/buggy.blend').resolve())) as (a, b): b.collections = ['HERO BUGGY']
with db.libraries.load(str(Path('../water-tank/water-tank.blend').resolve())) as (a, b): b.objects = [n for n in a.objects if n.startswith('HT_') and '0' in n.split('_')[1] and 'Blink' not in n and 'UCX' not in n]
root = db.objects.new('Tank here', None); s.collection.objects.link(root); root.location = (0, 0, plan['tank'])
for o in b.objects:
    if o.type == 'MESH': s.collection.objects.link(o)
for o in b.objects:
    if o.parent is None: o.parent = root
for o in s.objects:
    if o.type == 'MESH' and (o.data.name.endswith(' Solid') or o.data.name.startswith(('Garage', 'Tank base', 'Cache')) or o.name.startswith(('Cache', 'Burp hole • spring'))): o.hide_render = True
arm = db.objects['Lever arm']; arm.rotation_euler = (arm.rotation_euler.to_matrix() @ Matrix.Rotation(radians(-71), 3, 'Y')).to_euler()              # as it stands during a round: on LOW
car = db.objects.new('Photo car', None); s.collection.objects.link(car); car.instance_type = 'COLLECTION'; car.instance_collection = db.collections['HERO BUGGY']; cam = db.objects.new('Photo camera', db.cameras.new('Photo camera')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 6000; cam.data.clip_start = .3
s.cycles.samples = int(os.getenv('SPP', '24')); s.render.resolution_percentage = int(os.getenv('PCT', '100')); s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 88; s.cycles.max_bounces = 3; s.view_settings.view_transform = 'Standard'
for n in want:
    s.render.resolution_x, s.render.resolution_y = (1600, 1360) if n == 'look-22-above' else (1600, 900); cam.data.type = 'ORTHO' if n == 'look-22-above' else 'PERSP'
    if n in CAR:
        x, y, deg, up, *fly = CAR[n]; lift, nose = fly or (0., 0.); q = radians(deg); c, k = cos(q), sin(q); h = [ht(x + c * t - k * w, y + k * t + c * w) for t in (1.05, -1.05) for w in (-1, 1)]; car.hide_render = False; car.location = (x, y, sum(h) / 4 + lift); lean = (radians(nose), 0.) if lift else (atan((h[0] + h[1] - h[2] - h[3]) / 4.2), -atan((h[1] + h[3] - h[0] - h[2]) / 4))
        car.rotation_euler = (Matrix.Rotation(q + pi / 2, 3, 'Z') @ Matrix.Rotation(-lean[0], 3, 'X') @ Matrix.Rotation(lean[1], 3, 'Y')).to_euler(); ex, ey = x - 8.4 * c, y - 8.4 * k; cam.location = (ex, ey, max(ht(x, y) + lift + 4.7, ht(ex, ey) + 1.6)); look = V((x + 11 * c, y + 11 * k, ht(x, y) + lift + up)); cam.data.lens = 18
    else:
        eye, look, lens = AIR[n]; car.hide_render = True; cam.location = eye
        if look: cam.data.lens = lens; look = V(look)
        else: cam.data.ortho_scale = 800
    cam.rotation_euler = (look - cam.location).to_track_quat('-Z', 'Y').to_euler() if look else (0, 0, 0)
    s.render.filepath = str(Path(os.getenv('OUT', 'work/photo'), n + '.jpg').resolve()); bpy.ops.render.render(write_still=True); print('picture', n, flush=True)
