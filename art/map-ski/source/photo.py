"""Pictures of the plain map, with the real buggy at driving height, seen from the owner's camera: 8.4 m behind, 4.7 m up, 90 degrees wide.

  blender -b map-ski.blend --python-exit-code 1 -P source/photo.py -- [view ...]        PCT, SPP and OUT are optional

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


def polar(deg, r): return r * cos(radians(deg)), r * sin(radians(deg))


ROAD = [np.array(q)[::2, :2] for q in plan['roads']]
# name: car x, y, heading, look up by, which roads have surfers on them
CAR = {'1-start': (-7, -52, 118, 3.4, []), '2-above-the-west-slope': (*polar(162.5, 258), -17.5, 0., [0]), '3-over-the-lip': (*polar(166, 229), -17.5, -3.5, [0]), '4-ski-jump': (*polar(57.5, 276), 237.5, -6., []),
       '5-igloos': (143, -39, 10, 0., []), '6-rink': (-148, -44, 24, .6, []), '7-up-the-valley': (-16, 44, 97, 4.6, []), '8-red-run': (150, 43, 24, 4.4, [1]), '9-under-the-lift': (-34, 88, 124, 5., [])}
AIR = {'overview': ((-60, -600, 330), (0, -20, 0), 30, []), 'avalanche': ((-118, -62, 74), (-152, 50, 14), 22, [0]), 'plan': ((0, 0, 700), None, 0, [])}
want = sys.argv[sys.argv.index('--') + 1:] or [*CAR, *AIR]


def add(name, q):
    """A shape from shapes.py as a mesh."""
    m = db.meshes.new(name); m.from_pydata(q.v, [], q.f); m.materials.append(db.materials['Ski valley • plain']); t = m.color_attributes.new(name='Dye', type='BYTE_COLOR', domain='POINT'); c = np.repeat([list(bytes.fromhex(k)) for k in q.c], [len(f) for f in q.f], 0) / 255; t.data.foreach_set('color', np.c_[c ** 2.2, np.ones(len(c))].astype('f').ravel()); return m


def surfer(): return add('Surfer stand-in', shapes.Shape().prism(shapes.ring(.3, 8), 0, 1.35, 'e0567a').prism(shapes.ring(.2, 8), 1.35, 1.75, 'f0b48a').prism([(-.5, -.28), (-.42, -.28), (-.42, .28), (-.5, .28)], .3, 3.3, 'fff2e0'))


def avalanche(q, u):
    """A stand-in for the sliding snow: a rolling front 6 m high, u metres after the lip, and the snow behind it."""
    c, d = cos(radians(q['deg'])), sin(radians(q['deg'])); s_ = shapes.Shape(); prof = [(7, -.6), (6.2, 2.6), (3.6, 5.2), (.6, 6.), (-3, 4.6), (-9, 2.4), (-20, 1.5), (-34, .9), (-46, -.5)]; W = np.linspace(-q['wide'] / 2, q['wide'] / 2, 15)

    def at(p, v): a, h = p; e = 1 - .55 * abs(v / (q['wide'] / 2)) ** 3; r = q['lip'] - u - a - 2.5 * sin(v * .45) - 1.5 * sin(v * 1.3); x, y = r * c - v * d, r * d + v * c; return (x, y, ht(x, y) + (h * e if h > 0 else h) + (.5 * sin(v * .8 + a) if h > 1 else 0))
    for p, k in zip(prof, prof[1:]):
        for v, w in zip(W, W[1:]): s_.face([at(p, v), at(p, w), at(k, w), at(k, v)], 'f4f6f7' if p[0] > -5 else 'e6ebee')
    o = db.objects.new('Photo snow', add('Photo snow', s_)); s.collection.objects.link(o)


# The snow in the file is greenish, because the game's export sorts the ground by colour. In the pictures it's gray
dye = next(o for o in db.objects if o.name.endswith('ground')).data.color_attributes['Dye']; far = db.objects['Far land'].data.color_attributes['Dye']
for t in (dye, far): c = np.empty(4 * len(t.data), 'f'); t.data.foreach_get('color', c); c = c.reshape(-1, 4); green = np.clip((c[:, 1] - c[:, 0]) * 30, 0, 1)[:, None]; c[:, :3] += green * (c[:, 1:2] * np.array([1.08, 1.1, 1.13]) - c[:, :3]); t.data.foreach_set('color', c.ravel())
one_surfer = surfer(); g = np.random.default_rng(12)


def crowd(lines, loose, car=None):
    for o in [o for o in db.objects if o.name.startswith('Photo surfer')]: db.objects.remove(o)
    at = [(*(q[k] + g.uniform(-1.6, 1.6, 2)), atan2(*(q[min(k + 3, len(q) - 1)] - q[k])[::-1])) for q in lines for k in range(4, len(q) - 12, 3)] + loose
    if car: x, y, q = car; at = [k for k in at if (k[0] - x) * cos(q) + (k[1] - y) * sin(q) > 13]        # nobody between the camera and the car
    for x, y, t in at: o = db.objects.new('Photo surfer', one_surfer); s.collection.objects.link(o); o.location = (x, y, ht(x, y)); o.rotation_euler.z = t


with db.libraries.load(str(Path('../hero-buggy/buggy.blend').resolve())) as (a, b): b.collections = ['HERO BUGGY']
car = db.objects.new('Photo car', None); s.collection.objects.link(car); car.instance_type = 'COLLECTION'; car.instance_collection = db.collections['HERO BUGGY']; cam = db.objects.new('Photo camera', db.cameras.new('Photo camera')); s.collection.objects.link(cam); cam.data.clip_end = 5000; s.camera = cam
s.cycles.samples = int(os.getenv('SPP', '16')); s.render.resolution_percentage = int(os.getenv('PCT', '100')); s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 88
for n in want:
    s.render.resolution_x, s.render.resolution_y = (1700, 1450) if n == 'plan' else (1600, 900); cam.data.type = 'ORTHO' if n == 'plan' else 'PERSP'
    for o in [o for o in db.objects if o.name.startswith('Photo snow')]: db.objects.remove(o)
    if n in CAR:
        x, y, deg, up, lines = CAR[n]; q = radians(deg); c_, s_ = cos(q), sin(q); h = [ht(x + c_ * t - s_ * w, y + s_ * t + c_ * w) for t in (1.05, -1.05) for w in (-1, 1)]; car.hide_render = False; car.location = (x, y, sum(h) / 4)
        car.rotation_euler = (Matrix.Rotation(q + pi / 2, 3, 'Z') @ Matrix.Rotation(-atan((h[0] + h[1] - h[2] - h[3]) / 4.2), 3, 'X') @ Matrix.Rotation(-atan((h[1] + h[3] - h[0] - h[2]) / 4), 3, 'Y')).to_euler()
        ex, ey = x - 8.4 * c_, y - 8.4 * s_; cam.location = (ex, ey, max(ht(x, y) + 4.7, ht(ex, ey) + 1.6)); look = V((x + 11 * c_, y + 11 * s_, ht(x, y) + up)); cam.data.lens = 18; crowd([ROAD[k] for k in lines], [], (x, y, q))
    else:
        eye, look, lens, lines = AIR[n]; car.hide_render = True; cam.location = eye; crowd([ROAD[k] for k in lines], [])
        if n == 'avalanche': w = plan['slopes'][0]; avalanche(w, 62); r = radians(w['deg']); p = w['lip'] - 48; car.hide_render = False; car.location = (p * cos(r), p * sin(r), ht(p * cos(r), p * sin(r)) + 2.); car.rotation_euler = (0, 0, r - pi / 2)
        if look: cam.data.lens = lens; look = V(look)
        else: cam.data.ortho_scale = 680
    cam.rotation_euler = (look - cam.location).to_track_quat('-Z', 'Y').to_euler() if look else (0, 0, 0)
    s.render.filepath = str(Path(os.getenv('OUT', 'work/photo'), n + '.jpg').resolve()); bpy.ops.render.render(write_still=True); print('picture', n, flush=True)
