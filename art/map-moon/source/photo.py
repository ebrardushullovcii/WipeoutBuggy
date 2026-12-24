"""Pictures of the plain map, with the real buggy at driving height, seen from the owner's camera: 8.4 m behind, 4.7 m up, 90 degrees wide.

  blender -b map-moon.blend --python-exit-code 1 -P source/photo.py -- [view ...]        PCT, SPP and OUT are optional

Pink figures stand for surfers, 1.75 m tall with a 3.3 m board."""
import json, os, sys
from math import *
from pathlib import Path
sys.path.insert(0, str(Path('source').resolve()))
import bpy, numpy as np
from mathutils import Matrix, Vector as V
import shapes
s = bpy.context.scene; db = bpy.data; plan = json.loads(Path('work/map.json').read_text()); X0, X1, Y0, Y1 = plan['extent']; land = np.load('work/map.npz'); Z = land['z'].astype(float)


def ht(x, y): u, v = min(max(x - X0, 0), X1 - X0 - 1e-3), min(max(y - Y0, 0), Y1 - Y0 - 1e-3); i, j = int(u), int(v); a, b = u - i, v - j; return (1 - a) * ((1 - b) * Z[j, i] + b * Z[j + 1, i]) + a * ((1 - b) * Z[j, i + 1] + b * Z[j + 1, i + 1])


R = plan['ramp']; roads = [np.array(q)[:, :2] for q in plan['roads']]
# name: car x, y, heading, look up by, ways where surfers walk, metres above the ground (a car in the air), nose up by
CAR = {'1-start': (-7, -52, 118, 2.4, [roads[0], roads[3]]), '2-left-eye': (-163, 116, -16, -3.4, [np.array([(-62, 102), (-108, 100), (-150, 88)])]), '3-in-the-eye': (-124, 88, 30, 4.6, []),
       '4-grin-and-teeth': (-101, -128, -30, 1.6, [np.array(plan['grin'])[150:250, :2]]), '5-ski-jump': (152, -206, 180, 3.2, []), '6-in-the-air': (R[0] - 44, -206, 180, -5., [], 13.4, 6.),
       '7-eyebrow': (76, 134, 62, 3.4, []), '8-burp-hole': (-222, -112, 38, 3.4, []), '9-lever': (118, -44, 27, 6., []), '10-edge-of-the-moon': (-250, -30, 190, 2.4, [])}
AIR = {'overview': ((-90, -560, 330), (0, -24, 0), 30), 'plan': ((0, 0, 700), None, 0)}
want = sys.argv[sys.argv.index('--') + 1:] or [*CAR, *AIR]


def surfer():
    q = shapes.Shape().prism(shapes.ring(.3, 8), 0, 1.35, 'e0567a').prism(shapes.ring(.2, 8), 1.35, 1.75, 'f0b48a').prism([(-.5, -.28), (-.42, -.28), (-.42, .28), (-.5, .28)], .3, 3.3, 'fff2e0'); m = db.meshes.new('Surfer stand-in'); m.from_pydata(q.v, [], q.f); m.materials.append(db.materials['Moon • plain'])
    t = m.color_attributes.new(name='Dye', type='BYTE_COLOR', domain='POINT'); c = np.repeat([list(bytes.fromhex(k)) for k in q.c], [len(f) for f in q.f], 0) / 255; t.data.foreach_set('color', np.c_[c ** 2.2, np.ones(len(c))].astype('f').ravel()); return m


one_surfer = surfer(); g = np.random.default_rng(12)


def crowd(lines, loose, car=None):
    for o in [o for o in db.objects if o.name.startswith('Photo surfer')]: db.objects.remove(o)
    at = [(*(q[k] + g.uniform(-1.6, 1.6, 2)), atan2(*(q[min(k + 3, len(q) - 1)] - q[k])[::-1])) for q in lines for k in range(4, len(q) - 4, 6)] + loose
    if car: x, y, q = car; at = [k for k in at if (k[0] - x) * cos(q) + (k[1] - y) * sin(q) > 13]        # nobody between the camera and the car
    for x, y, t in at: o = db.objects.new('Photo surfer', one_surfer); s.collection.objects.link(o); o.location = (x, y, ht(x, y)); o.rotation_euler.z = t


with db.libraries.load(str(Path('../hero-buggy/buggy.blend').resolve())) as (a, b): b.collections = ['HERO BUGGY']
car = db.objects.new('Photo car', None); s.collection.objects.link(car); car.instance_type = 'COLLECTION'; car.instance_collection = db.collections['HERO BUGGY']; cam = db.objects.new('Photo camera', db.cameras.new('Photo camera')); s.collection.objects.link(cam); cam.data.clip_end = 5000; s.camera = cam
s.cycles.samples = int(os.getenv('SPP', '16')); s.render.resolution_percentage = int(os.getenv('PCT', '100')); s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 88
for n in want:
    s.render.resolution_x, s.render.resolution_y = (1700, 1450) if n == 'plan' else (1600, 900); cam.data.type = 'ORTHO' if n == 'plan' else 'PERSP'
    if n in CAR:
        x, y, deg, up, lines, *fly = CAR[n]; lift, nose = fly or (0., 0.); q = radians(deg); c_, s_ = cos(q), sin(q); h = [ht(x + c_ * t - s_ * w, y + s_ * t + c_ * w) for t in (1.05, -1.05) for w in (-1, 1)]; car.hide_render = False; car.location = (x, y, sum(h) / 4 + lift)
        tilt = (radians(nose), 0.) if lift else (atan((h[0] + h[1] - h[2] - h[3]) / 4.2), -atan((h[1] + h[3] - h[0] - h[2]) / 4))
        car.rotation_euler = (Matrix.Rotation(q + pi / 2, 3, 'Z') @ Matrix.Rotation(-tilt[0], 3, 'X') @ Matrix.Rotation(tilt[1], 3, 'Y')).to_euler()
        ex, ey = x - 8.4 * c_, y - 8.4 * s_; cam.location = (ex, ey, max(ht(x, y) + lift + 4.7, ht(ex, ey) + 1.6)); look = V((x + 11 * c_, y + 11 * s_, ht(x, y) + lift + up)); cam.data.lens = 18
        crowd(lines, [(x + r * cos(q + t), y + r * sin(q + t), q + pi) for r, t in zip(g.uniform(12, 60, 14), g.uniform(-.6, .6, 14))] if lines else [], (x, y, q))
    else:
        eye, look, lens = AIR[n]; car.hide_render = True; cam.location = eye; crowd([], [])
        if look: cam.data.lens = lens; look = V(look)
        else: cam.data.ortho_scale = 680
    cam.rotation_euler = (look - cam.location).to_track_quat('-Z', 'Y').to_euler() if look else (0, 0, 0)
    s.render.filepath = str(Path(os.getenv('OUT', 'work/photo'), n + '.jpg').resolve()); bpy.ops.render.render(write_still=True); print('picture', n, flush=True)
