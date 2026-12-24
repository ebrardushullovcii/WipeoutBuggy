"""Pictures of the plain map, with the real buggy at driving height, seen from the owner's camera: 8.4 m behind, 4.7 m up, 90 degrees wide.

  blender -b map-corn.blend --python-exit-code 1 -P source/photo.py -- [view ...]        PCT, SPP and OUT are optional

Every picture flattens its own corn: where the car came from, and the lanes in CAR and AIR. Pink figures stand for surfers, 1.75 m tall with a 3.3 m board."""
import json, os, sys
from math import *
from pathlib import Path
sys.path.insert(0, str(Path('source').resolve()))
import bpy, numpy as np
from mathutils import Matrix, Vector as V
import shapes
s = bpy.context.scene; db = bpy.data; plan = json.loads(Path('work/map.json').read_text()); X0, X1, Y0, Y1 = plan['extent']; land = np.load('work/map.npz'); Z = land['z'].astype(float); P = plan['corn']['patch']; H = plan['corn']['height']


def ht(x, y): u, v = min(max(x - X0, 0), X1 - X0 - 1e-3), min(max(y - Y0, 0), Y1 - Y0 - 1e-3); i, j = int(u), int(v); a, b = u - i, v - j; return (1 - a) * ((1 - b) * Z[j, i] + b * Z[j + 1, i]) + a * ((1 - b) * Z[j, i + 1] + b * Z[j + 1, i + 1])


def bend(*q): q = np.array(q, float); t = np.arange(len(q)); f = np.linspace(0, len(q) - 1, 40 * len(q)); c = lambda v: np.interp(f, t, v); k = np.stack([c(q[:, 0]), c(q[:, 1])], 1); w = np.ones(31) / 31; return np.stack([np.convolve(np.pad(k[:, i], 15, 'edge'), w, 'valid') for i in (0, 1)], 1)


def arc(r, a, b): return [(r * cos(radians(t)), r * sin(radians(t))) for t in np.linspace(a, b, 14)]


# ---- One lane that the player drew: a quarter of a circle across everybody's way, then in past the towers in the north-west
HOOK = bend(*arc(178, 205, 128)), bend((-160, 78), (-128, 62), (-88, 60), (-46, 28)); SPUR = bend((-268, 128), (-222, 108), (-172, 94), (-150, 72))
# name: car x, y, heading, look up by, lanes, corn height, where surfers stand
CAR = {'1-start': (-7, -52, 118, 2.4, [], H, []),
       '2-in-the-corn': (-232, 113, -24, 1.2, [HOOK[0], HOOK[1], SPUR], H, [SPUR, HOOK[1]]),
       '3-first-plan-2.6m': (-232, 113, -24, 1.2, [HOOK[0], HOOK[1], SPUR], 2.6, [SPUR, HOOK[1]]),
       '4-barn-roof': (-112, 40, 223, 1.2, [], H, []), '5-greenhouses': (-52, 122, 12, 1.4, [], H, []), '6-ditch': (-196, -52, -14, .4, [], H, []), '7-big-ramp': (-52, 214, 0, 3.4, [], H, []), '8-stranded-bow': (-196, 48, 172, 3.4, [], H, []), '9-silo': (-160, -78, 200, 3.6, [], H, [])}
AIR = {'overview': ((-70, -560, 300), (0, -30, 0), 30, [], H), 'lane-from-above': ((-262, 6, 96), (-112, 84, 4), 24, [*HOOK, SPUR], H), 'plan': ((0, 0, 700), None, 0, [], H)}
want = sys.argv[sys.argv.index('--') + 1:] or [*CAR, *AIR]; cells = np.array([v.co[:] for v in db.objects['Corn cells'].data.vertices]); db.objects['Corn patch • one of them'].hide_render = True; NEAR, FAR = 35., 110.; FULL = int(os.getenv('FULL', '0'))        # FULL=1 shows every plant of every patch with its shadow, to compare


def corn(lanes, height, eye, spots=()):
    """Stands the corn up, except on the lanes and round the spots. Like in the game, only plants near the camera are plants: see NEAR and FAR."""
    cut = np.zeros(len(cells), bool); d = np.hypot(cells[:, 0] - eye[0], cells[:, 1] - eye[1]) if FULL < 1 else np.zeros(len(cells))
    for q in lanes:
        for p in q[::3]: cut |= np.hypot(*(cells[:, :2] - p).T) < 3.4
    for x, y, r in spots: cut |= np.hypot(cells[:, 0] - x, cells[:, 1] - y) < r
    for o in [o for o in db.objects if o.name.startswith('Photo corn')]: db.objects.remove(o)
    for n, k, mesh, tall in (('near', ~cut & (d < NEAR), 'Corn patch', height / H), ('middle', ~cut & (d >= NEAR) & (d < FAR), 'Corn patch • middle', height / H), ('far', ~cut & (d >= FAR), 'Corn patch • far', height / H), ('flat', cut, 'Corn patch • flat', 1.)):
        if not k.any(): continue
        n = 'Photo corn ' + n; m = db.meshes.new(n); m.vertices.add(int(k.sum())); m.vertices.foreach_set('co', cells[k].astype('f').ravel()); o = db.objects.new(n, m); s.collection.objects.link(o); o.instance_type = 'VERTS'; o.show_instancer_for_render = False; c = db.objects.new(n + ' patch', db.meshes[mesh]); s.collection.objects.link(c); c.parent = o; c.scale.z = tall; c.visible_shadow = FULL > 0


def surfer():
    q = shapes.Shape().prism(shapes.ring(.3, 8), 0, 1.35, 'e0567a').prism(shapes.ring(.2, 8), 1.35, 1.75, 'f0b48a').prism([(-.5, -.28), (-.42, -.28), (-.42, .28), (-.5, .28)], .3, 3.3, 'fff2e0'); m = db.meshes.new('Surfer stand-in'); m.from_pydata(q.v, [], q.f); m.materials.append(db.materials['Corn field • plain'])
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
        x, y, deg, up, lanes, height, lines = CAR[n]; q = radians(deg); c_, s_ = cos(q), sin(q); h = [ht(x + c_ * t - s_ * w, y + s_ * t + c_ * w) for t in (1.05, -1.05) for w in (-1, 1)]; car.hide_render = False; car.location = (x, y, sum(h) / 4)
        car.rotation_euler = (Matrix.Rotation(q + pi / 2, 3, 'Z') @ Matrix.Rotation(-atan((h[0] + h[1] - h[2] - h[3]) / 4.2), 3, 'X') @ Matrix.Rotation(-atan((h[1] + h[3] - h[0] - h[2]) / 4), 3, 'Y')).to_euler()
        ex, ey = x - 8.4 * c_, y - 8.4 * s_; cam.location = (ex, ey, max(ht(x, y) + 4.7, ht(ex, ey) + 1.6)); look = V((x + 11 * c_, y + 11 * s_, ht(x, y) + up)); cam.data.lens = 18
        corn([*lanes, bend(*[(x - t * c_, y - t * s_) for t in np.linspace(-2, 40, 8)])], height, (ex, ey)); crowd(lines, [(x + r * cos(q + t), y + r * sin(q + t), q + pi) for r, t in zip(g.uniform(12, 60, 14), g.uniform(-.6, .6, 14))] if lines else [], (x, y, q))
    else:
        eye, look, lens, lanes, height = AIR[n]; car.hide_render = True; cam.location = eye; corn(lanes, height, eye); crowd(lanes, [])
        if look: cam.data.lens = lens; look = V(look)
        else: cam.data.ortho_scale = 680
    cam.rotation_euler = (look - cam.location).to_track_quat('-Z', 'Y').to_euler() if look else (0, 0, 0)
    s.render.filepath = str(Path(os.getenv('OUT', 'work/photo'), n + '.jpg').resolve()); bpy.ops.render.render(write_still=True); print('picture', n, flush=True)
