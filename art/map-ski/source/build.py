"""Builds map-ski.blend: the ground and every shape in plain grays, with the same twelve collections and the same markers as the other maps.

  blender -b --factory-startup --python-exit-code 1 -P source/build.py        after land.py. Plain Python with the bpy package works too

Everything you jump off is part of the ground. The objects are only posts, roofs, chairs, flags and fences, and few of them are solid."""
import json, sys
from functools import lru_cache
from math import *
from pathlib import Path
JUMP_LONG = 60                                                     # how far the ski jump's run is painted
sys.path.insert(0, str(Path('source').resolve()))
import bpy, numpy as np
from mathutils import Vector as V
import shapes
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene; s.name = 'Off-Piste • plain shapes'; s.unit_settings.system = 'METRIC'; db = bpy.data
plan = json.loads(Path('work/map.json').read_text()); X0, X1, Y0, Y1 = plan['extent']; land = np.load('work/map.npz'); Z = land['z']
LIGHT, MID, DARK, JUMP, MARK, BLUE = 'd9dad8', 'a3a6a8', '6b7076', 'e8b27c', '8fc7c4', '7fa3c7'


def ht(x, y): u, v = x - X0, y - Y0; i, j = min(int(u), X1 - X0 - 1), min(int(v), Y1 - Y0 - 1); a, b = u - i, v - j; return float((1 - a) * ((1 - b) * Z[j, i] + b * Z[j + 1, i]) + a * ((1 - b) * Z[j, i + 1] + b * Z[j + 1, i + 1]))


def here(x, y, h=0.): return (x, y, ht(x, y) + h)


def rgb(c): return np.array([list(bytes.fromhex(k)) for k in ([c] if isinstance(c, str) else c)]) / 255


# ---- Collections, and the coast's markers. Every one of them gets a new place below
with db.libraries.load(str(Path('../map-coast/map-coast.blend').resolve())) as (a, b): names = sorted(n for n in a.collections if n[:2].isdigit() and n[2:5] == ' | '); b.collections = [n for n in names if n.startswith('11 ')]
game = b.collections[0]; cols = {}; assert len(names) == 12, names
for n in names: c = game if n == game.name else db.collections.new(n); s.collection.children.link(c); cols[int(n[:2])] = c
original = set(game.objects.keys()); seen = set()


def marker(n, p, theta=pi / 2, **props):
    if n not in game.objects: o = db.objects.new(n, None); game.objects.link(o); o.empty_display_size = 3
    o = game.objects[n]; seen.add(n); o.location = p; o.rotation_euler = (0, 0, theta - pi / 2)
    for k, v in props.items(): o[k] = v
    return o


def trace(n, q, **props):
    if n not in game.objects: o = db.objects.new(n, db.curves.new(n, 'CURVE')); o.data.dimensions = '3D'; game.objects.link(o)
    o = marker(n, (0, 0, 0), **props); o.data.splines.clear(); sp = o.data.splines.new('POLY'); sp.points.add(len(q) - 1); sp.points.foreach_set('co', np.c_[np.array(q), np.ones(len(q))].astype('f').ravel()); return o


mat = db.materials.new('Ski valley • plain'); mat.use_nodes = True; nt = mat.node_tree; dye = nt.nodes.new('ShaderNodeVertexColor'); dye.layer_name = 'Dye'; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = .9; nt.links.new(dye.outputs[0], bs.inputs['Base Color'])


def make(n, p, f, color, corner=False, smooth=False):
    """color: one hex, one colour per point, or one per face."""
    m = db.meshes.new(n)
    if isinstance(f, np.ndarray): k = f.shape[1]; m.vertices.add(len(p)); m.vertices.foreach_set('co', np.asarray(p, 'f').ravel()); m.loops.add(f.size); m.loops.foreach_set('vertex_index', f.astype('i').ravel()); m.polygons.add(len(f)); m.polygons.foreach_set('loop_start', np.arange(0, f.size, k, dtype='i')); m.update(calc_edges=True)
    else: m.from_pydata(p, [], f); m.update()
    if smooth: m.polygons.foreach_set('use_smooth', np.ones(len(m.polygons), bool))
    m.materials.append(mat); t = m.color_attributes.new(name='Dye', type='BYTE_COLOR', domain='POINT'); c = rgb(color) if isinstance(color, (str, list)) else color
    if corner: c = np.repeat(c, [len(q) for q in f], 0)
    c = np.broadcast_to(c, (len(p), 3)); t.data.foreach_set('color', np.c_[c ** 2.2, np.ones(len(p))].astype('f').ravel()); return m


def obj(n, me, c, p=(0, 0, 0), ang=0., solid=None):
    o = db.objects.new(n, me); cols[c].objects.link(o); o.location = p; o.rotation_euler.z = ang
    if solid is not None: o['solid'] = int(solid)
    return o


@lru_cache(None)
def block(n, d, col): q = shapes.Shape().box(*[k * v / 2 for v in d for k in (-1, 1)], col); return make(n, q.v, q.f, q.c, True)


@lru_cache(None)
def round_(n, r, h, col, m): q = shapes.Shape().prism(shapes.ring(r, m), 0, h, col); return make(n, q.v, q.f, q.c, True)


def box(n, p, d, col, c=6, t=0., solid=0): return obj(n, block(n, d, col), c, p, t, solid)


def drum(n, p, r, h, col, c=7, m=12, solid=0): return obj(n, round_(n, r, h, col, m), c, p, 0., solid)


# ---- The ground. Snow a grayish green and roads a grayish tan, so the game's export sorts them into grass and dirt by itself. Loaded slopes are blue at their upper edge
Y, X = np.mgrid[Y0:Y1 + 1, X0:X1 + 1]; nx = Z.shape[1]; k = np.arange(Z.size).reshape(Z.shape)[:-1, :-1].ravel()
snow, path, jump, slide, ice, crack = rgb('b3bfa8'), rgb('c8ab88'), rgb('dfb98c'), rgb('ccd8bf'), rgb('9cc7a0'), rgb('86a88a'); C = np.broadcast_to(snow, (Z.size, 3)).copy(); mix = lambda w, col: C + (col - C) * np.clip(w, 0, 1).ravel()[:, None]
gy, gx = np.gradient(Z); crest = np.maximum(0, -(np.gradient(gx, axis=1) + np.gradient(gy, axis=0))); C = mix((crest - .06) * 5, rgb('d6dfcb'))                        # light crests, so you see the waves from far away
C = mix((9 - land['d_ring']) / 3, rgb('a3b198'))
for q in plan['slopes']:
    c, d = cos(radians(q['deg'])), sin(radians(q['deg'])); u = q['lip'] - (X * c + Y * d); v = abs(Y * c - X * d); side = q['wide'] / 2 - v
    C = mix(np.minimum(np.minimum(side, u - 1), q['foot'] - u) / 1.5, slide); C = mix(np.minimum(np.minimum(side, u - q['snow'][0]), q['snow'][0] + 3 - u), crack); C = mix(np.minimum(np.minimum(side + (8 if 'Ski' in q['name'] else 0), 1 - u), u + (JUMP_LONG if 'Ski' in q['name'] else 12)) / 1.5, jump)
C = mix((10 - land['d_road']) / 3, path); C = mix((40 - np.hypot(X, Y)) / 6, path)
for x, y, z in plan['igloos']: C = mix((13 - np.hypot(X - x, Y - y)) / 1.5, jump)
for x, y, z in plan['kickers']: C = mix((11 - np.hypot(X - x, Y - y)) / 1.5, jump)
x, y, a, d = plan['rink']; C = mix((1 - np.hypot((X - x) / a, (Y - y) / d)) * 20, ice)
obj('Ski valley • ground', make('Ski valley • ground', np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([k, k + 1, k + nx + 1, k + nx], 1), C, smooth=True), 1)
# ---- Everything else, from shapes.py
S, put = shapes.lay(plan); made = {n: make(n, q.v, q.f, q.c, True) for n, q in S.items()}
for n, x, y, z, t, solid in put:
    o = obj(n, made[n], 12 if n.startswith(('Garage', 'Tank')) else 7 if n.startswith(('Cannon', 'Chair', 'Cabin')) else 6, (x, y, z), t, solid)
    if n.startswith('LOCK'): lock = o
# ---- The coast's markers, moved to the ski valley
marker('Tank', (0, 0, plan['tank']))
for kind, y in zip(('Entry', 'Repair', 'Exit'), (-16, 0, 16)): marker('Garage_' + kind, here(0, y, .09))
trace('GarageLine', [here(0, v, .09) for v in range(-54, 58)]); marker('PlayerStart', here(0, -44, .09))
x, y, t, z = plan['race_out']; marker('RaceGate', here(x, y, .08), radians(t), barrier=lock.name, level='race-redwater'); marker('RaceTransfer', here(x + 28 * cos(radians(t)), y + 28 * sin(radians(t)), .08), radians(t))
for i, q in enumerate(plan['roads'], 1):
    q = np.array(q); d = q[4] - q[0]; a, b, _ = q[-1]; marker('Spawn_%02d' % i, q[0], atan2(d[1], d[0])); marker('Attack_%02d' % i, q[-1], atan2(-b, -a))
    trace('SurferPath_%02d' % i, q, display_name=plan['names'][i - 1], length_m=float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum())); drum('Wayfinder • landing', q[0], 7, .15, DARK)
for j, (r, x, y, t, i) in enumerate(plan['sites'], 1): marker('TowerSquare_%02d' % j, here(x, y, .15), t + pi / 2, group=i, group_name='TowerGroup_%02d' % i if i else '', route=r); box('Berth', here(x, y, .086), (8, 8, .14), MARK if i else LIGHT, 6, t)
for i, g in enumerate(plan['groups'], 1):
    x, y, h = g['x'], g['y'], g['h']; t = radians(g['deg']); o = marker('TowerGroup_%02d' % i, (x, y, h + .16), t + pi / 2, display_name=g['name']); own = [j for j, q in enumerate(plan['sites'], 1) if q[-1] == i]; assert o['squares'] == ','.join('%02d' % j for j in own), (i, o['squares'], own)
    o['routes'] = ','.join(str(plan['sites'][j - 1][0]) for j in own); marker('GroupOutline_%02d' % i, o.location, t + pi / 2); obj('Foundation', make('Foundation', [(a, b, 0) for a, b in g['corners']], [tuple(range(len(g['corners'])))], DARK), 6, (x, y, h + .045), t, 0)
for i, (label, x, y, h) in enumerate(plan['loot'], 1): marker('Loot_%02d' % i, (x, y, h), display_name=label); drum('Cache • loot', (x, y, h - .63), 1.1, 1.3, JUMP, 7, 6); drum('Cache • base', (x, y, h - .78), 1.8, .15, DARK)
for tag, q in zip(('PearlKey', 'GullKey', 'NetLoft', 'SunLoft'), [plan['slopes'][k] for k in (2, 0, 1, 3)]): marker('Launch_' + tag, (q['x'], q['y'], q['top']), radians(q['deg'] + 180))
for i, (x, y, t) in enumerate(plan['resets'], 1): marker('Recovery_%02d' % i, here(x, y, .25), radians(t))
x, y, z = plan['cannon']; tx, ty, tz = plan['catch']; T = plan['flight']; o = drum('Snow cannon • spring', here(x, y, .1), 4, .4, JUMP, 7, 16); o['trigger_radius_m'] = 4.; o['flight_seconds'] = T; o['velocity_mps'] = [(tx - x) / T, (ty - y) / T, (tz - z) / T + 9.81 * T / 2]; drum('Spring • landing', here(tx, ty, .03), 6, .12, MARK)
assert original <= seen, original - seen
# ---- New markers: only this map has them
x, y, t = plan['race_in'][:3]; marker('RaceArrival', here(x, y, .08), radians(t))
for i, q in enumerate(plan['slopes'], 1): trace('AvalanchePath_%02d' % i, q['line'], display_name=q['name'], width_m=q['wide'], loaded_from_m=float(q['snow'][0]), loaded_to_m=float(q['snow'][1]), stops_after_m=float(q['foot']))
for i, q in enumerate(plan['ropes'], 1): trace('LiftPath_%02d' % i, [(x, y, z - 4.6) for x, y, z in q], chair_gap_m=15.)
trace('HeadPath_01', plan['ring'], width_m=18.); x, y, a, d = plan['rink']; marker('Rink_01', here(x, y), half_length_m=float(a), half_width_m=float(d)); marker('Snowman', plan['snowman'][:2] + [plan['snowman'][4]])
# ---- Flags at the upper edge of each loaded slope, a low fence at its foot with a gap for the road, and the ropes of the lifts. Nothing of it is solid
road = np.vstack([np.array(q)[:, :2] for q in plan['roads']]); n = 0
for q in plan['slopes']:
    c, d = cos(radians(q['deg'])), sin(radians(q['deg'])); a = radians(q['deg']); at = lambda u, v: ((q['lip'] - u) * c - v * d, (q['lip'] - u) * d + v * c)
    for v in (-1, 1):
        for u in range(int(q['snow'][0]), int(q['snow'][1]) + 1, 16): x, y = at(u, v * q['wide'] / 2); drum('Slope flag', here(x, y, -.3), .12, 4.3, BLUE, 6, 6); box('Slope flag cloth', here(x, y, 3.4), (.1, 1.5, .9), JUMP, 6, a)
    for v in np.arange(-q['wide'] / 2 + 2, q['wide'] / 2, 4.):
        x, y = at(q['foot'], v)
        if np.hypot(*(road - (x, y)).T).min() > 8: box('Fence stake', here(x, y, 1.2), (.3, 3.6, 2.6), DARK, 6, a); n += 1
for q in plan['ropes']:
    for (x, y, z), (u, v, w) in zip(q, q[1:]):
        L = sqrt((u - x) ** 2 + (v - y) ** 2 + (w - z) ** 2)
        for side in (-3, 3): d = hypot(u - x, v - y); o = obj('Lift rope link', block('Lift rope link', (1., .16, .16), DARK), 6, ((x + u) / 2 - side * (v - y) / d, (y + v) / 2 + side * (u - x) / d, (z + w) / 2), 0., 0); o.rotation_euler = (0, -asin((w - z) / L), atan2(v - y, u - x)); o.scale.x = L
# ---- Land goes on past the edge, only to look at
gx, gy = [np.r_[np.linspace(a - 1500, a, 12), np.linspace(a, b, 161)[1:-1], np.linspace(b, b + 1500, 12)] for a, b in ((X0, X1), (Y0, Y1))]; w = len(gx); pts = []; col = []
for y in gy:
    for x in gx: e = max(X0 - x, x - X1, Y0 - y, y - Y1, 0); base = ht(min(max(x, X0), X1), min(max(y, Y0), Y1)); pts.append((x, y, base - .3 + 260 * max(0, min(1, (e - 260) / 1000)) ** .8 * (.7 + .3 * sin(x * .009 + 1) * sin(y * .008)))); col.append(rgb('b3bfa8')[0] if e < 400 else rgb('c3ccba')[0])
f = np.array([(j * w + i, j * w + i + 1, j * w + w + i + 1, j * w + w + i) for j in range(len(gy) - 1) for i in range(w - 1) if not (X0 - 1e-6 <= gx[i] and gx[i + 1] <= X1 + 1e-6 and Y0 - 1e-6 <= gy[j] and gy[j + 1] <= Y1 + 1e-6)]); obj('Far land', make('Far land', np.array(pts), f, np.array(col), smooth=True), 9)
v = db.objects['Snow cannon • spring']['velocity_mps']; Path('launch.json').write_text(json.dumps(dict(geyser_launch_mps=[round(float(k), 4) for k in v], water_level_m=-50), indent=1) + '\n')
Path('game').mkdir(exist_ok=True); Path('game/Ski.json').write_text(json.dumps(dict(note='The ski valley. Only what differs from map_settings.json. Goes to Game/Tools/maps. Import with Import-Art.ps1 -Map Ski. There are no plants yet: every tree that gets added later needs a line under plants.', art='map-ski/map-ski.blend', tank_from='Coast', sea=False, gulls=0, water_level_m=-50, geyser_launch_mps=[round(float(k), 2) for k in v], cannon=dict(target=[tx, ty, round(tz, 1)], seconds=T, muzzle=[0, 0, 20]), plants={}), indent=2) + '\n')
# ---- Light and a camera, so the file opens on something
light = db.lights.new('Evening', 'SUN'); light.energy = 3.6; light.angle = .06; light.color = (1, .97, .93); obj('Sun', light, 10, (-100, -100, 150)).rotation_euler = (.85, -.35, -.7)
s.world = db.worlds.new('Plain sky'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.72, .78, .86, 1); s.world.node_tree.nodes['Background'].inputs[1].default_value = .75
cam = db.cameras.new('overview'); cam.lens = 30; cam.clip_end = 5000; o = obj('overview', cam, 10, (-60, -600, 330)); o.rotation_euler = (V((0, -10, 0)) - o.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = o
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 16; s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.render.resolution_x, s.render.resolution_y = 1600, 900; s.view_settings.view_transform = 'Standard'
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(Path('map-ski.blend').resolve()), compress=True)
print('Markers:', len(original), 'from the coast,', len(seen - original), 'new. Pieces of fence:', n)
