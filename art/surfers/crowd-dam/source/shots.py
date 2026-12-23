"""Pictures on the third map. blender -b -P shots.py -- lineup|desert|driver|chase [percent] [samples] [x y heading]      desert: the desert crowd in the same spot, to compare
Needs the finished corner of the dam, ../../../map-dam/work/corner.blend, which map-dam/source/look.py writes. DAM=path reads it from somewhere else.
Reads the map, the buggy with Nana and both crowds, never changes them. DEV=CPU leaves the graphics card alone."""
import os, sys, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dam_stage import *
a = sys.argv[sys.argv.index('--') + 1:]; NAME = a[0]; PCT = int(a[1]) if len(a) > 1 else 40; SPP = int(a[2]) if len(a) > 2 else 12; DEST = ROOT + ('/renders/' if PCT >= 100 else '/work/')
AT = [float(q) for q in a[3:6]] if len(a) > 5 else dict(driver=(-84, 110, 2), chase=(-100, 110, 2)).get(NAME, (-126, 30, -76))
bpy.ops.wm.open_mainfile(filepath=os.getenv('DAM') or os.path.join(ART, 'map-dam', 'work', 'corner.blend')); S = bpy.context.scene; S.render.fps = 30
for o in S.objects:      # the plain tower squares and the plain tank are stand-ins from the layout
    if o.type == 'MESH' and o.name.startswith(('Berth', 'Foundation', 'Garage', 'Tank ')): o.hide_render = True
with bpy.data.libraries.load(os.path.join(ART, 'water-tank', 'water-tank.blend')) as (x, y): y.objects = [n for n in x.objects if n.startswith('HT_') and '0' in n.split('_')[1] and 'Blink' not in n]
tank = bpy.data.objects.new('tank here', None); S.collection.objects.link(tank); tank.location = (0, 0, 26)
for o in y.objects:
    if o.type == 'MESH' and not o.name.startswith('HT_S0123_UCX'): S.collection.objects.link(o)
    if o.parent is None: o.parent = tank
dg = bpy.context.evaluated_depsgraph_get()
GROUND = S.objects['Dam • ground']
def on(x, y, up=0): h = GROUND.ray_cast(V((x, y, 90)), V((0, 0, -1))); return V((x, y, h[1].z + up))
x0, y0, q0 = AT[0], AT[1], radians(AT[2]); F = V((cos(q0), sin(q0), 0)); L = V((-F.y, F.x, 0)); at = lambda f, l, up=0: on(*(V((x0, y0, 0)) + F * f + L * l).xy, up)      # metres ahead and to the left
H = {(i, j): at(i * 1.5, j * 1.5) for i in range(-2, 40) for j in range(-12, 13)}      # heights first, before anything stands on the ground
def ground(f, l): i, j = f / 1.5, l / 1.5; a_, b_ = floor(i), floor(j); u, v = i - a_, j - b_; g = lambda m, n: H.get((m, n), at(m * 1.5, n * 1.5) if (m, n) not in H else None).z; w = V((x0, y0, 0)) + F * f + L * l; w.z = (g(a_, b_) * (1 - u) + g(a_ + 1, b_) * u) * (1 - v) + (g(a_, b_ + 1) * (1 - u) + g(a_ + 1, b_ + 1) * u) * v; return w
def final(path, eye, tgt, lens, size):
    c = aim(eye, tgt, lens); c.data.clip_end = 2400; gpu(S, SPP)
    if os.getenv('DEV') == 'CPU': S.cycles.device = 'CPU'
    shoot(path, tuple(q * PCT // 100 for q in size))
arm, O = load('surfer-desert.blend', os.path.join(os.path.dirname(ROOT), 'crowd-desert')) if NAME == 'desert' else load(); CACHE = {}
def frozen(k, lod, clip, f):
    if (k, lod, clip, f) not in CACHE: CACHE[k, lod, clip, f] = skinned(arm, O[k, lod], clip, f)
    return CACHE[k, lod, clip, f]
face = q0 - pi / 2      # they come towards the car
if NAME in ('lineup', 'desert'):
    S.view_settings.exposure -= .3      # everybody stands in full sun here
    for i, (k, f, turn) in enumerate(zip(('june', 'finn', 'coco', 'kip', 'bo', 'luna'), (12, 1, 30, 1, 44, 20), (.1, .06, .02, -.02, -.06, -.1))): put(frozen(k, 0, 'Idle', f), ground(15.5 + .4 - .25 * abs(i - 2.5), -((i - 2.5) * 1.78 - .15)), face + turn)
    b = at(15.5, 0).z; e = V((x0, y0, b + 1.75)); t = V((x0, y0, b + 1.12)) + F * 15.5; final(DEST + NAME + '.png', e, t, 49.5, (1600, 720))
else:
    with bpy.data.libraries.load(os.path.join(ART, 'hero-buggy', 'buggy.blend')) as (x, y): y.collections = ['HERO BUGGY']
    with bpy.data.libraries.load(os.path.join(ART, 'drivers', 'nana-nitro', 'nana-nitro.blend')) as (x, y): y.objects = x.objects; y.actions = [n for n in x.actions if 'Seated' in n]
    w = [ground(f, l) for f, l in ((1.05, 1), (1.05, -1), (-1.05, 1), (-1.05, -1))]; car = bpy.data.objects.new('car', None); S.collection.objects.link(car); car.instance_type = 'COLLECTION'; car.instance_collection = bpy.data.collections['HERO BUGGY']; h = [q.z for q in w]; car.location = (x0, y0, sum(h) / 4)
    car.rotation_euler = (Matrix.Rotation(q0 + pi / 2, 3, 'Z') @ Matrix.Rotation(-atan((h[0] + h[1] - h[2] - h[3]) / 4.2), 3, 'X') @ Matrix.Rotation(-atan((h[1] + h[3] - h[0] - h[2]) / 4), 3, 'Y')).to_euler(); bpy.context.view_layer.update()
    n_ = [o for o in y.objects]; [S.collection.objects.link(o) for o in n_]; rig = next(o for o in n_ if o.type == 'ARMATURE'); rig.animation_data_create(); rig.animation_data.use_nla = False; rig.animation_data.action = y.actions[0]; rig.animation_data.action_slot = y.actions[0].slots[0]; S.frame_set(1); nana = freeze(next(o for o in n_ if o.type == 'MESH')); [setattr(o, 'hide_render', True) for o in n_]
    v = [q.co for q in nana.vertices]; top = max(q.z for q in v); head = [q for q in v if q.z > top - .42]; eye = V((0, sum(q.y for q in head) / len(head), top - .16)); seat = bpy.data.objects.new('nana', nana); S.collection.objects.link(seat); seat.matrix_world = car.matrix_world; seat.hide_render = NAME == 'driver'
    cam = car.matrix_world @ (eye if NAME == 'driver' else V((.5, 7.4, 3.7))); r = random.Random(11); spots = []
    for i in range(100):      # a loose stream, like on the coast
        for _ in range(80):
            l, f = r.gauss(0, 3.1), 5.5 + r.uniform(0, 42)
            if abs(l) < 7.5 and all((l - m) ** 2 + ((f - n) * .8) ** 2 > 1.25 ** 2 for m, n, *_ in spots): break
        spots.append((l, f, r.uniform(0, 18), r.uniform(-.12, .12)))
    spots.sort(key=lambda s: s[1]); who = []
    for i, (l, f, ph, tw) in enumerate(spots):      # never the looks of the 4 nearest, then the rarest left
        near = sorted(range(i), key=lambda j: (spots[j][0] - l) ** 2 + (spots[j][1] - f) ** 2)[:4]; left = [k for k in LOOKS if k not in {who[j] for j in near}]; r.shuffle(left); who.append(min(left, key=who.count)); w = ground(f, l); d = (w - cam).length; put(frozen(who[-1], 0 if d < 12 else 1 if d < 30 else 2 if d < 60 else 3, 'Run', 1 + int(ph) % 18), w, face + tw)
    final(DEST + NAME + '.png', cam, ground(16, 0) + V((0, 0, 1.0 if NAME == 'driver' else -.3)), 21 if NAME == 'driver' else 27, (1600, 900)); print('LOOKS', {k: who.count(k) for k in LOOKS})
