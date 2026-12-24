"""Builds map-airport.blend: the ground and every shape in plain grays, with the same twelve collections and the same markers as the other maps.

  blender -b --factory-startup --python-exit-code 1 -P source/build.py        after land.py. Plain Python with the bpy package works too

The belts are flat strips to look at. What moves is up to the game, from the BeltPath markers or data/map_zones.csv."""
import json, sys
from functools import lru_cache
from math import *
from pathlib import Path
sys.path.insert(0, str(Path('source').resolve()))
import bpy, numpy as np
from mathutils import Matrix, Vector as V
import design, shapes
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene; s.name = 'Lost Luggage International • plain shapes'; s.unit_settings.system = 'METRIC'; db = bpy.data
plan = json.loads(Path('work/map.json').read_text()); X0, X1, Y0, Y1 = plan['extent']; land = np.load('work/map.npz'); Z = land['z']
LIGHT, MID, DARK, JUMP, MARK = 'd9dad8', 'a3a6a8', '6b7076', 'e8b27c', '8fc7c4'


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


mat = db.materials.new('Airport • plain'); mat.use_nodes = True; nt = mat.node_tree; dye = nt.nodes.new('ShaderNodeVertexColor'); dye.layer_name = 'Dye'; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = .9; nt.links.new(dye.outputs[0], bs.inputs['Base Color'])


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


# ---- The ground. Fields a grayish green and hard ground a grayish tan, so the game's export sorts them into grass and dirt by itself
Y, X = np.mgrid[Y0:Y1 + 1, X0:X1 + 1]; nx = Z.shape[1]; k = np.arange(Z.size).reshape(Z.shape)[:-1, :-1].ravel()
field, path, roof, hard = rgb('9fae92'), rgb('c8ab88'), rgb('dfb98c'), rgb('b59a7c'); C = np.broadcast_to(field, (Z.size, 3)).copy(); mix = lambda w, col: C + (col - C) * np.clip(w, 0, 1).ravel()[:, None]; W = plan['runway']
C = mix(np.minimum(W['half'] + 1 - abs(Y - W['y']), 272 - abs(X)) / 1.5, hard); C = mix((12 - land['d_road']) / 3, path); C = mix((40 - np.hypot(X, Y)) / 6, path)
for x in W['humps']: C = mix(np.minimum(W['half'] - abs(Y - W['y']), 9 - abs(X - x)) / 1.5, roof)
for x, y, deg, l, w, h, top in plan['piers'] + plan['cases']: C = mix((design.roof(*design.local(X, Y, x, y, deg), l, w, h) - 2.4) / .8, roof)
for x, y, deg, top in plan['planes']: q = design.plane(*design.local(X, Y, x, y, deg), *design.PLANE); C = mix((q - .5) / .5, rgb('e6d3b8'))
x, y, deg, h, top = plan['stairs']; u, v = design.local(X, Y, x, y, deg); C = mix(np.minimum(np.minimum(u + 26, 1 - u), 12 - abs(v)) / 1.5, roof)
obj('Airport • ground', make('Airport • ground', np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([k, k + 1, k + nx + 1, k + nx], 1), C, smooth=True), 1)
# ---- Everything else, from shapes.py
S, put = shapes.lay(plan); made = {n: make(n, q.v, q.f, q.c, True) for n, q in S.items()}
for n, x, y, z, t, up, solid in put:
    o = obj(n, made[n], 12 if n.startswith(('Garage', 'Tank')) else 7 if n.startswith(('Button', 'Test', 'Engine', 'Curtain')) else 6, (x, y, z), 0., solid); o.rotation_euler = Matrix(shapes.matrix(t, up).tolist()).to_euler()
    if n.startswith('LOCK'): lock = o
# ---- The coast's markers, moved to the airport
marker('Tank', (0, 0, plan['tank']))
for kind, y in zip(('Entry', 'Repair', 'Exit'), (-16, 0, 16)): marker('Garage_' + kind, here(0, y, .09))
trace('GarageLine', [here(0, v, .09) for v in range(-54, 58)]); marker('PlayerStart', here(0, -44, .09))
x, y, t, z = plan['race_out']; marker('RaceGate', here(x, y, .08), radians(180), barrier=lock.name, level='race-redwater'); marker('RaceTransfer', here(x - 34, y, .08), radians(180))
for i, q in enumerate(plan['roads'], 1):
    q = np.array(q); d = q[4] - q[0]; a, b, _ = q[-1]; marker('Spawn_%02d' % i, q[0], atan2(d[1], d[0])); marker('Attack_%02d' % i, q[-1], atan2(-b, -a))
    trace('SurferPath_%02d' % i, q, display_name=plan['names'][i - 1], length_m=float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum())); drum('Wayfinder • landing', q[0], 7, .15, DARK)
for j, (r, x, y, t, i) in enumerate(plan['sites'], 1): marker('TowerSquare_%02d' % j, here(x, y, .15), t + pi / 2, group=i, group_name='TowerGroup_%02d' % i if i else '', route=r); box('Berth', here(x, y, .086), (8, 8, .14), MARK if i else LIGHT, 6, t)
for i, g in enumerate(plan['groups'], 1):
    x, y, h = g['x'], g['y'], g['h']; t = radians(g['deg']); o = marker('TowerGroup_%02d' % i, (x, y, h + .16), t + pi / 2, display_name=g['name']); own = [j for j, q in enumerate(plan['sites'], 1) if q[-1] == i]; assert o['squares'] == ','.join('%02d' % j for j in own), (i, o['squares'], own)
    o['routes'] = ','.join(str(plan['sites'][j - 1][0]) for j in own); marker('GroupOutline_%02d' % i, o.location, t + pi / 2); obj('Foundation', make('Foundation', [(a, b, 0) for a, b in g['corners']], [tuple(range(len(g['corners'])))], DARK), 6, (x, y, h + .045), t, 0)
for i, (label, x, y, h) in enumerate(plan['loot'], 1): marker('Loot_%02d' % i, (x, y, h), display_name=label); drum('Cache • loot', (x, y, h - .63), 1.1, 1.3, JUMP, 7, 6); drum('Cache • base', (x, y, h - .78), 1.8, .15, DARK)
R, B, G = plan['stairs'], plan['piers'], plan['cases']
for tag, (x, y, q) in zip(('PearlKey', 'GullKey', 'NetLoft', 'SunLoft'), [(R[0], R[1] - 1, R[2]), (B[0][0], B[0][1], 0), (B[2][0], B[2][1], 180), (G[1][0], G[1][1], G[1][2])]): marker('Launch_' + tag, here(x, y), radians(q))
for i, (x, y, t) in enumerate(plan['resets'], 1): marker('Recovery_%02d' % i, here(x, y, .25), radians(t))
x, y, z = plan['engine']; tx, ty, tz = plan['catch']; T = plan['flight']; o = drum('Engine test • spring', here(x, y, .1), 4, .4, JUMP, 7, 16); o['trigger_radius_m'] = 4.; o['flight_seconds'] = T; o['velocity_mps'] = [(tx - x) / T, (ty - y) / T, (tz - z) / T + 9.81 * T / 2]; drum('Spring • landing', here(tx, ty, .03), 6, .12, MARK)
assert original <= seen, original - seen
# ---- New markers: only this map has them
x, y, t = plan['race_in'][:3]; marker('RaceArrival', here(x, y, .08), radians(t))
# ---- The belts: a strip that lies 6 cm over the ground, with arrows the way it runs. Only to look at, the ground under it is solid
for i, b in enumerate(plan['belts'], 1):
    q = np.array(b['line']); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :2], axis=0), axis=1))]; n = int(s_[-1]); at = np.linspace(0, s_[-1], n + 1); m = np.stack([np.interp(at, s_, q[:, 0]), np.interp(at, s_, q[:, 1])], 1); d = np.gradient(m, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; off = np.linspace(-plan['wide'] / 2, plan['wide'] / 2, 15); p = []; f = []; c = []
    for j in range(n):
        for k in range(14):
            v = [(j + e, off[k + g]) for e, g in ((0, 0), (0, 1), (1, 1), (1, 0))]; w = [(m[e] + np.array([-d[e][1], d[e][0]]) * g) for e, g in v]; f.append(tuple(range(len(p), len(p) + 4))[::-1]); p += [here(*r, .06) for r in w]; mid = abs(off[k] + .5); c.append(LIGHT if mid > 6 else JUMP if (j + int(mid)) % 9 < 2 and mid < 5 else DARK)
    obj('Belt %d • float' % i, make('Belt %d • float' % i, p, f, c, True), 7, solid=0)
    trace('BeltPath_%02d' % i, q[::4], display_name=b['name'], width_m=plan['wide'], speed_mps=plan['speed'], road=b['road']); marker('BeltButton_%02d' % i, here(*b['button'][:2], .2), radius_m=plan['press'], belt=i)
# ---- Flight 9 waits outside the playground, at the east end of the runway. The path is where it lands and stops
# 'Flight 9 Solid' is the same skin without the tail. The import hides it, and it's what stops and lifts the car once the plane stands. Both wait in the same place with their origin in the plane's middle, on the runway's height
F = plan['flight9']
for n, tail, solid in (('Flight 9 • float', True, 0), ('Flight 9 Solid', False, 1)): sk = shapes.sunk(*F[3:6], tail=tail); obj(n, make(n, sk.v, sk.f, sk.c, True), 6, (430, F[1], ht(X1, F[1]) + 2.), radians(F[2]), solid)
trace('Flight9Path', [(x, F[1], (max(ht(x, F[1]), F[6]) if x < 262 else F[6] + 4 + (x - 262) * .12) + .1) for x in np.arange(430, F[0] - 1, -4)], width_m=F[4], bounces=4); marker('Flight9Stop', (F[0], F[1], F[6]), radians(180), length_m=F[3], span_m=F[4], height_m=F[5], queue_radius_m=plan['queue'])
for i, h in enumerate(plan['halls'], 1): marker('BaggageHall_%02d' % i, h[:2] + [h[3]], radians(h[2]))
marker('DepartureBoard', (plan['board'][0], plan['board'][1], plan['board'][3]), radians(plan['board'][2]))
# ---- Land goes on past the edge, only to look at
gx, gy = [np.r_[np.linspace(a - 1500, a, 12), np.linspace(a, b, 40)[1:-1], np.linspace(b, b + 1500, 12)] for a, b in ((X0, X1), (Y0, Y1))]; w = len(gx); pts = []; col = []
for y in gy:
    for x in gx: e = max(X0 - x, x - X1, Y0 - y, y - Y1, 0); t = min(1, e / 260); base = ht(min(max(x, X0), X1), min(max(y, Y0), Y1)); pts.append((x, y, (base - .3) * (1 - t) + (12 + 9 * sin(x * .006 + 1) * sin(y * .005)) * t if e else -20)); col.append(rgb('a9b39c')[0] if e < 400 else rgb('b4b9ab')[0])
f = np.array([(j * w + i, j * w + i + 1, j * w + w + i + 1, j * w + w + i) for j in range(len(gy) - 1) for i in range(w - 1) if not (X0 - 1e-6 <= gx[i] and gx[i + 1] <= X1 + 1e-6 and Y0 - 1e-6 <= gy[j] and gy[j + 1] <= Y1 + 1e-6)]); obj('Far land', make('Far land', np.array(pts), f, np.array(col), smooth=True), 9)
v = db.objects['Engine test • spring']['velocity_mps']; Path('launch.json').write_text(json.dumps(dict(geyser_launch_mps=[round(float(k), 4) for k in v], water_level_m=-50), indent=1) + '\n')
# ---- Light and a camera, so the file opens on something
light = db.lights.new('Morning', 'SUN'); light.energy = 3.6; light.angle = .06; light.color = (1, .94, .9); obj('Sun', light, 10, (-100, -100, 150)).rotation_euler = (.85, -.35, -.7)
s.world = db.worlds.new('Plain sky'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.8, .78, .84, 1); s.world.node_tree.nodes['Background'].inputs[1].default_value = .75
cam = db.cameras.new('overview'); cam.lens = 30; cam.clip_end = 5000; o = obj('overview', cam, 10, (-60, -620, 330)); o.rotation_euler = (V((0, -10, 0)) - o.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = o
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 16; s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.render.resolution_x, s.render.resolution_y = 1600, 900; s.view_settings.view_transform = 'Standard'
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(Path('map-airport.blend').resolve()), compress=True)
print('Markers:', len(original), 'from the coast,', len(seen - original), 'new')
