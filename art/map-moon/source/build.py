"""Builds map-moon.blend: the ground and every shape in plain grays, with the same twelve collections and the same markers as the other maps.

  blender -b --factory-startup --python-exit-code 1 -P source/build.py        after land.py. Plain Python with the bpy package works too"""
import json, sys
from functools import lru_cache
from math import *
from pathlib import Path
sys.path.insert(0, str(Path('source').resolve()))
import bpy, numpy as np
from mathutils import Matrix, Vector as V
import shapes
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene; s.name = 'Moon Beach • plain shapes'; s.unit_settings.system = 'METRIC'; db = bpy.data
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


mat = db.materials.new('Moon • plain'); mat.use_nodes = True; nt = mat.node_tree; dye = nt.nodes.new('ShaderNodeVertexColor'); dye.layer_name = 'Dye'; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = .9; nt.links.new(dye.outputs[0], bs.inputs['Base Color'])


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


# ---- The ground. Every colour here is a tan that the game's export reads as dirt, the ground on which every car drives as it always does
Y, X = np.mgrid[Y0:Y1 + 1, X0:X1 + 1]; nx = Z.shape[1]; k = np.arange(Z.size).reshape(Z.shape)[:-1, :-1].ravel()
plain, path, deep, roof = rgb('cfab84'), rgb('dcb98f'), rgb('b8977a'), rgb('e6a873'); C = np.broadcast_to(plain, (Z.size, 3)).copy(); mix = lambda w, col: C + (col - C) * np.clip(w, 0, 1).ravel()[:, None]
C = mix((9 - land['d_road']) / 3, path); C = mix((23 - land['d_grin']) / 3, deep); C = mix((34 - np.hypot(X, Y)) / 6, path)
for x, y, r, z, d in plan['bowls']: C = mix((r - .5 - np.hypot(X - x, Y - y)) / 1.5, deep)
for x, y, t in plan['teeth']: a = radians(t); u = (X - x) * cos(a) + (Y - y) * sin(a); C = mix(np.minimum(8 - abs(u), 23 - land['d_grin']) / 1.5, rgb('ead9c0'))
near = np.minimum.reduce([np.min([np.hypot(X - q[0], Y - q[1]) for q in b[::2]], 0) for b in plan['brows']]); C = mix((15 - near) / 1.5, roof)
x, y, deg, h, top = plan['ramp']; C = mix(np.minimum(np.minimum(x - X + 26, X - x + 1), 12 - abs(Y - y)) / 1.5, roof)
obj('Moon • ground', make('Moon • ground', np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([k, k + 1, k + nx + 1, k + nx], 1), C, smooth=True), 1)
# ---- Everything else, from shapes.py
S, put = shapes.lay(plan); made = {n: make(n, q.v, q.f, q.c, True) for n, q in S.items()}
for n, x, y, z, t, up, solid in put:
    o = obj(n, made[n], 12 if n.startswith(('Garage', 'Tank')) else 6, (x, y, z), 0., solid); o.rotation_euler = Matrix(shapes.matrix(t, up).tolist()).to_euler()
    if n.startswith('LOCK'): lock = o
# ---- The coast's markers, moved to the moon
marker('Tank', (0, 0, plan['tank']))
for kind, y in zip(('Entry', 'Repair', 'Exit'), (-16, 0, 16)): marker('Garage_' + kind, here(0, y, .09))
trace('GarageLine', [here(0, v, .09) for v in range(-54, 58)]); marker('PlayerStart', here(0, -44, .09))
x, y, t, z = plan['race_in']; a = radians(t); marker('RaceGate', here(x, y, .08), a, barrier=lock.name, level='race-redwater', arrival=1); marker('RaceTransfer', here(x - 26 * cos(a), y - 26 * sin(a), .08), a, arrival=1)
for i, q in enumerate(plan['roads'], 1):
    q = np.array(q); d = q[4] - q[0]; a, b, _ = q[-1]; marker('Spawn_%02d' % i, q[0], atan2(d[1], d[0])); marker('Attack_%02d' % i, q[-1], atan2(-b, -a))
    trace('SurferPath_%02d' % i, q, display_name=plan['names'][i - 1], length_m=float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum())); drum('Wayfinder • landing', q[0], 7, .15, DARK)
for j, (r, x, y, t, i) in enumerate(plan['sites'], 1): marker('TowerSquare_%02d' % j, here(x, y, .15), t + pi / 2, group=i, group_name='TowerGroup_%02d' % i if i else '', route=r); box('Berth', here(x, y, .086), (8, 8, .14), MARK if i else LIGHT, 6, t)
for i, g in enumerate(plan['groups'], 1):
    x, y, h = g['x'], g['y'], g['h']; t = radians(g['deg']); o = marker('TowerGroup_%02d' % i, (x, y, h + .16), t + pi / 2, display_name=g['name']); own = [j for j, q in enumerate(plan['sites'], 1) if q[-1] == i]; assert o['squares'] == ','.join('%02d' % j for j in own), (i, o['squares'], own)
    o['routes'] = ','.join(str(plan['sites'][j - 1][0]) for j in own); marker('GroupOutline_%02d' % i, o.location, t + pi / 2); obj('Foundation', make('Foundation', [(a, b, 0) for a, b in g['corners']], [tuple(range(len(g['corners'])))], DARK), 6, (x, y, h + .045), t, 0)
for i, (label, x, y, h) in enumerate(plan['loot'], 1): marker('Loot_%02d' % i, (x, y, h), display_name=label); drum('Cache • loot', (x, y, h - .63), 1.1, 1.3, JUMP, 7, 6); drum('Cache • base', (x, y, h - .78), 1.8, .15, DARK)
R = plan['ramp']; mid = [q[len(q) // 2] for q in plan['brows']]; tooth = plan['teeth'][1]
for tag, (x, y, q) in zip(('PearlKey', 'GullKey', 'NetLoft', 'SunLoft'), [(R[0] + 1, R[1], R[2]), (*mid[0][:2], 90), (*mid[1][:2], 90), tooth]): marker('Launch_' + tag, here(x, y), radians(q))
for i, (x, y, t) in enumerate(plan['resets'], 1): marker('Recovery_%02d' % i, here(x, y, .25), radians(t))
x, y, z = plan['burp']; tx, ty, tz = plan['catch']; T = plan['flight']; g = 9.81 * plan['gravity']; o = drum('Burp hole • spring', here(x, y, .1), 4, .4, JUMP, 7, 16); o['trigger_radius_m'] = 4.; o['flight_seconds'] = T; o['velocity_mps'] = [(tx - x) / T, (ty - y) / T, (tz - z) / T + g * T / 2]; o['air_gravity'] = plan['gravity']
assert original <= seen, original - seen
# ---- New markers: only this map has them
x, y, t = plan['race_in'][:3]; marker('RaceArrival', here(x, y, .08), radians(t))
A, B, IN, UP = plan['cloud']; marker('MoonCloud', (0, 0, plan['tank']), half_width_m=float(A), half_length_m=float(B), throw_in_mps=IN, throw_up_mps=UP); marker('MoonAir', (0, 0, plan['tank']), air_gravity=plan['gravity'], flip_min_air_s=plan['flip_air'])
x, y, z = plan['lever']; marker('MoonLever', (x, y, z), seconds=plan['why'][0], float_m=plan['why'][1]); x, y, z = plan['jumper']; marker('SkiJumper', (x, y, z)); x, y, r, z = plan['sea']; marker('SeaColumn', (x, y, z), radius_m=float(r))
# ---- The rest of the ball, only to look at. Beyond it there's nothing but sky
n = 96; rings = []; col = []
def rim(t): f = min(X1 / max(abs(cos(t)), 1e-9), Y1 / max(abs(sin(t)), 1e-9)); return min(max(f * cos(t), X0), X1), min(max(f * sin(t), Y0), Y1)
angles = sorted({*[tau * i / n for i in range(n)], *[atan2(b, a) % tau for a in (X0, X1) for b in (Y0, Y1)]}); n = len(angles)
for k_, (far, down) in enumerate([(1, .3), (1.12, 45), (1.22, 110), (1.28, 200), (1.26, 330), (1.1, 480), (.7, 620), (.01, 690)]):
    for t in angles: x, y = rim(t); base = ht(x, y); rings.append((x * far, y * far, base - down if k_ < 2 else -down)); col.append(rgb('b9966f')[0])
f = [(j * n + i, j * n + n + i, j * n + n + (i + 1) % n, j * n + (i + 1) % n) for j in range(7) for i in range(n)]; obj('Rest of the moon', make('Rest of the moon', np.array(rings), np.array(f), np.array(col), smooth=True), 9)
# The dust cloud, a ring of plain lumps where cars are thrown back. Only to look at, too
puff = shapes.Shape(); g = np.random.default_rng(4); m = 118
for i in range(m):
    t = tau * i / m; r = 7 + 3.5 * g.random(); a, b = (A + r + 2) * cos(t), (B + r + 2) * sin(t); c = ht(a, b) + 1.5; P = [(a, b, c + r)]; F = []
    for j, e in enumerate((.95, .3, -.5)): P += [(a + r * cos(e) * cos(tau * k / 9 + j * .35), b + r * cos(e) * sin(tau * k / 9 + j * .35), c + r * sin(e)) for k in range(9)]
    F += [(0, 1 + k, 1 + (k + 1) % 9) for k in range(9)] + [(1 + 9 * j + k, 10 + 9 * j + k, 10 + 9 * j + (k + 1) % 9, 1 + 9 * j + (k + 1) % 9) for j in range(2) for k in range(9)]; n0 = len(puff.v); puff.v += P; puff.f += [tuple(n0 + q for q in f_) for f_ in F]; puff.c += [('e9e2d6', 'dcd3c4')[i % 2]] * len(P)
obj('Dust cloud', make('Dust cloud', puff.v, puff.f, puff.c), 9)
v = db.objects['Burp hole • spring']['velocity_mps']; Path('launch.json').write_text(json.dumps(dict(geyser_launch_mps=[round(float(k), 4) for k in v], water_level_m=-50), indent=1) + '\n')
# The places that the game's code for the moon reads. The edge is the oval in a box, given by two corners
(x, y, _), rows = plan['lever'], []; rows += [f'Moon,Edge,Edge of the moon,{-A},{-B},{A},{B},,,,', f'Moon,Lever,Lever,{x},{y},,,,,,'] + [f'Moon,LooseChest,{n},{a},{b},,,,,,' for n, a, b in plan['chests']]
rows += [f'Moon,MouseHole,Mouse hole {i + 1},{a},{b},,,,,,' for i, (a, b) in enumerate([(180.9, 26.3), (-134.4, 29.7), (-61.7, -197.3), (42.1, 115.7), (-5.3, 177.1), (-217.8, 39), (-24.4, -106.8)])]      # level ground, away from roads, towers and loot. See animals/README.md
Path('data/map_zones.csv').write_text('Map,Kind,Name,X,Y,ToX,ToY,Width,Road,FromM,ToM\n' + '\n'.join(rows) + '\n')
# ---- Light and a camera, so the file opens on something
light = db.lights.new('Sun', 'SUN'); light.energy = 3.6; light.angle = .06; light.color = (1, .97, .92); obj('Sun', light, 10, (-100, -100, 150)).rotation_euler = (.85, -.35, -.7)
s.world = db.worlds.new('Black sky'); s.world.use_nodes = True; w = s.world.node_tree; glow = w.nodes['Background']; glow.inputs[0].default_value = (.32, .36, .5, 1); glow.inputs[1].default_value = .5
night = w.nodes.new('ShaderNodeBackground'); night.inputs[0].default_value = (.012, .016, .045, 1); eye = w.nodes.new('ShaderNodeLightPath'); mixed = w.nodes.new('ShaderNodeMixShader')      # the camera sees night, the shapes get soft light
for a, b in ((eye.outputs['Is Camera Ray'], mixed.inputs[0]), (glow.outputs[0], mixed.inputs[1]), (night.outputs[0], mixed.inputs[2]), (mixed.outputs[0], w.nodes['World Output'].inputs[0])): w.links.new(a, b)
cam = db.cameras.new('overview'); cam.lens = 30; cam.clip_end = 5000; o = obj('overview', cam, 10, (-60, -620, 330)); o.rotation_euler = (V((0, -10, 0)) - o.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = o
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 16; s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.render.resolution_x, s.render.resolution_y = 1600, 900; s.view_settings.view_transform = 'Standard'
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(Path('map-moon.blend').resolve()), compress=True)
print('Markers:', len(original), 'from the coast,', len(seen - original), 'new')
