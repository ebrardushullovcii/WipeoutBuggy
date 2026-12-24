"""Builds map-corn.blend: the ground and every shape in plain grays, with the same twelve collections and the same markers as the other maps.

  blender -b --factory-startup --python-exit-code 1 -P source/build.py        after land.py. Plain Python with the bpy package works too

The corn itself isn't exported as thousands of objects. The game places it from data/corn-cells.bin.gz, because every patch has to go flat and stand up again.
In the Blender file it's one mesh with a point per patch, and one shared piece of corn on each point."""
import json, sys
from functools import lru_cache
from math import *
from pathlib import Path
sys.path.insert(0, str(Path('source').resolve()))
import bpy, numpy as np
from scipy.ndimage import gaussian_filter
from mathutils import Matrix, Vector as V
import shapes
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene; s.name = 'Crop Circle County • plain shapes'; s.unit_settings.system = 'METRIC'; db = bpy.data
plan = json.loads(Path('work/map.json').read_text()); X0, X1, Y0, Y1 = plan['extent']; land = np.load('work/map.npz'); Z = land['z']
LIGHT, MID, DARK, JUMP, MARK, CORN = 'd9dad8', 'a3a6a8', '6b7076', 'e8b27c', '8fc7c4', 'c9b877'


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


mat = db.materials.new('Corn field • plain'); mat.use_nodes = True; nt = mat.node_tree; dye = nt.nodes.new('ShaderNodeVertexColor'); dye.layer_name = 'Dye'; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = .9; nt.links.new(dye.outputs[0], bs.inputs['Base Color'])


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


# ---- The ground. Fields a grayish green and roads a grayish tan, so the game's export sorts them into grass and dirt by itself
P0 = plan['corn']['patch']; Y, X = np.mgrid[Y0:Y1 + 1, X0:X1 + 1]; nx = Z.shape[1]; k = np.arange(Z.size).reshape(Z.shape)[:-1, :-1].ravel()
field, path, roof = rgb('9fae92'), rgb('c8ab88'), rgb('dfb98c'); C = np.broadcast_to(field, (Z.size, 3)).copy(); mix = lambda w, col: C + (col - C) * np.clip(w, 0, 1).ravel()[:, None]
C = mix((12 - land['d_road']) / 3, path); C = mix((8 - land['d_ditch']) / 3, path); C = mix((40 - np.hypot(X, Y)) / 6, path)
for x, y, deg, l, h, top in plan['barns']: a = radians(deg); u = (X - x) * cos(a) + (Y - y) * sin(a); v = (Y - y) * cos(a) - (X - x) * sin(a); C = mix((h / .46 - np.hypot(np.maximum(0, abs(u) - l / 2), v)) / 1.5, roof)
g = plan['greenhouses']; a = radians(g['deg']); u = (X - g['x']) * cos(a) + (Y - g['y']) * sin(a); v = (Y - g['y']) * cos(a) - (X - g['x']) * sin(a); C = mix(np.minimum(g['gap'] * g['n'] / 2 - abs(u), g['long'] / 2 + 3 - abs(v)) / 1.5, roof)
x, y, deg, h, top = plan['ramp']; C = mix(np.minimum(np.minimum(X - x + 26, x + 1 - X), 12 - abs(Y - y)) / 1.5, roof)
under = np.kron(land['corn'], np.ones((P0, P0))); shade_ = np.zeros(Z.shape); shade_[:under.shape[0], :under.shape[1]] = under; shade_ = gaussian_filter(shade_, 1.2); C = C * (1 - .38 * shade_.ravel()[:, None])        # darker where corn stands. This stands in for the shadows of single plants
obj('Corn field • ground', make('Corn field • ground', np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([k, k + 1, k + nx + 1, k + nx], 1), C, smooth=True), 1)
# ---- Everything else, from shapes.py
S, put = shapes.lay(plan); made = {n: make(n, q.v, q.f, q.c, True) for n, q in S.items()}
for n, x, y, z, t, up, solid in put:
    o = obj(n, made[n], 12 if n.startswith(('Garage', 'Tank')) else 7 if n.startswith('Silo') else 6, (x, y, z), 0., solid); o.rotation_euler = Matrix(shapes.matrix(t, up).tolist()).to_euler()
    if n.startswith('LOCK'): lock = o
# ---- The coast's markers, moved to the corn field
marker('Tank', (0, 0, plan['tank']))
for kind, y in zip(('Entry', 'Repair', 'Exit'), (-16, 0, 16)): marker('Garage_' + kind, here(0, y, .09))
trace('GarageLine', [here(0, v, .09) for v in range(-54, 58)]); marker('PlayerStart', here(0, -44, .09))
x, y, t, z = plan['race_out']; marker('RaceGate', here(x, y, .08), 0, barrier=lock.name, level='race-redwater'); marker('RaceTransfer', here(x + 34, y, .08), 0)
for i, q in enumerate(plan['roads'], 1):
    q = np.array(q); d = q[4] - q[0]; a, b, _ = q[-1]; marker('Spawn_%02d' % i, q[0], atan2(d[1], d[0])); marker('Attack_%02d' % i, q[-1], atan2(-b, -a))
    trace('SurferPath_%02d' % i, q, display_name=plan['names'][i - 1], length_m=float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum())); drum('Wayfinder • landing', q[0], 7, .15, DARK)
for j, (r, x, y, t, i) in enumerate(plan['sites'], 1): marker('TowerSquare_%02d' % j, here(x, y, .15), t + pi / 2, group=i, group_name='TowerGroup_%02d' % i if i else '', route=r); box('Berth', here(x, y, .086), (8, 8, .14), MARK if i else LIGHT, 6, t)
for i, g in enumerate(plan['groups'], 1):
    x, y, h = g['x'], g['y'], g['h']; t = radians(g['deg']); o = marker('TowerGroup_%02d' % i, (x, y, h + .16), t + pi / 2, display_name=g['name']); own = [j for j, q in enumerate(plan['sites'], 1) if q[-1] == i]; assert o['squares'] == ','.join('%02d' % j for j in own), (i, o['squares'], own)
    o['routes'] = ','.join(str(plan['sites'][j - 1][0]) for j in own); marker('GroupOutline_%02d' % i, o.location, t + pi / 2); obj('Foundation', make('Foundation', [(a, b, 0) for a, b in g['corners']], [tuple(range(len(g['corners'])))], DARK), 6, (x, y, h + .045), t, 0)
for i, (label, x, y, h) in enumerate(plan['loot'], 1): marker('Loot_%02d' % i, (x, y, h), display_name=label); drum('Cache • loot', (x, y, h - .63), 1.1, 1.3, JUMP, 7, 6); drum('Cache • base', (x, y, h - .78), 1.8, .15, DARK)
R, B, G = plan['ramp'], plan['barns'], plan['greenhouses']
for tag, (x, y, q) in zip(('PearlKey', 'GullKey', 'NetLoft', 'SunLoft'), [(R[0] - 1, R[1], R[2]), (B[0][0], B[0][1], B[0][2] + 90), (B[2][0], B[2][1], B[2][2] + 90), (G['x'] - 1.5 * G['gap'] * cos(radians(G['deg'])), G['y'] - 1.5 * G['gap'] * sin(radians(G['deg'])), G['deg'])]): marker('Launch_' + tag, here(x, y), radians(q))
for i, (x, y, t) in enumerate(plan['resets'], 1): marker('Recovery_%02d' % i, here(x, y, .25), radians(t))
x, y, z = plan['silo']; tx, ty, tz = plan['catch']; T = plan['flight']; o = drum('Popcorn silo • spring', here(x, y, .1), 4, .4, JUMP, 7, 16); o['trigger_radius_m'] = 4.; o['flight_seconds'] = T; o['velocity_mps'] = [(tx - x) / T, (ty - y) / T, (tz - z) / T + 9.81 * T / 2]; drum('Spring • landing', here(tx, ty, .03), 6, .12, MARK)
assert original <= seen, original - seen
# ---- New markers: only this map has them
x, y, t = plan['race_in'][:3]; marker('RaceArrival', here(x, y, .08), radians(t))
for i, q in enumerate(plan['harvest'], 1): trace('HarvestPath_%02d' % i, q, width_m=24.)
for i, (x, y, r) in enumerate(plan['circles'], 1): marker('CornCircle_%02d' % i, here(x, y), radius_m=float(r))
# ---- Corn. Eighteen stalks per patch of 3 x 3 m, in three rows
P, H = plan['corn']['patch'], plan['corn']['height']; g = np.random.default_rng(4); up, down = shapes.Shape(), shapes.Shape(); shade = ['d2c48a', 'c4b57a', 'b4a56a', 'a4965c']
for i in range(18):
    a, b = (i % 6 - 2.5) * .5 + g.uniform(-.08, .08), (i // 6 - 1) * 1. + g.uniform(-.1, .1); t = g.uniform(0, tau); h = H * g.uniform(.86, 1.); rings = [(.1, -.4), (.34, h * .5), (.13, h * .86), (.0, h)]; at = lambda r, z, k: (a + r * cos(t + tau * k / 4), b + r * sin(t + tau * k / 4), z)
    for (r, z), (q, w) in zip(rings, rings[1:]):
        for k in range(4): up.face([at(r, z, k), at(r, z, k + 1), at(q, w, k + 1), at(q, w, k)] if q else [at(r, z, k), at(r, z, k + 1), (a, b, h)], shade[(k + (r == .34)) % 4])
    down.face([(a - .5, b - .25, .1 + .008 * i), (a + 1.2, b - .35, .2), (a + 1.3, b + .15, .2), (a - .5, b + .25, .1 + .008 * i)], ('efe6bf', 'e6dbae', 'dccf9c')[i % 3])
# Farther away it gets simpler: six fat spikes, then a single block with a ragged top
mid, far = shapes.Shape(), shapes.Shape()
for i in range(6):
    a, b = (i % 3 - 1) * 1., (i // 3 - .5) * 1.5; t = pi / 4 + g.uniform(-.2, .2); h = H * g.uniform(.86, .98); at = lambda r, z, k: (a + 1.1 * r * cos(t + tau * k / 4), b + 1.5 * r * sin(t + tau * k / 4), z)
    for k in range(4): mid.face([at(.42, -.3, k), at(.42, -.3, k + 1), at(.5, h * .6, k + 1), at(.5, h * .6, k)], shade[(k + 2) % 4]).face([at(.5, h * .6, k), at(.5, h * .6, k + 1), (a, b, h)], shade[k])
q = [(-1.5, -1.5), (1.5, -1.5), (1.5, 1.5), (-1.5, 1.5)]
for k in range(4): far.face([(*q[k], -.4), (*q[(k + 1) % 4], -.4), (*q[(k + 1) % 4], H * .74), (*q[k], H * .74)], shade[2 + k % 2]).face([(*q[k], H * .74), (*q[(k + 1) % 4], H * .74), (0, 0, H * .92)], shade[k % 3])
patch = make('Corn patch', up.v, up.f, up.c, True); middle = make('Corn patch • middle', mid.v, mid.f, mid.c, True); block = make('Corn patch • far', far.v, far.f, far.c, True); flat = make('Corn patch • flat', down.v, down.f, down.c, True); cells = land['corn']; j, i = np.nonzero(cells); x, y = X0 + (i + .5) * P, Y0 + (j + .5) * P
field = db.meshes.new('Corn cells'); field.vertices.add(len(x)); field.vertices.foreach_set('co', np.c_[x, y, [ht(a, b) for a, b in zip(x, y)]].astype('f').ravel()); field.update(); o = obj('Corn cells', field, 8); o.instance_type = 'VERTS'; o.show_instancer_for_render = False; o.show_instancer_for_viewport = False; one = obj('Corn patch • one of them', patch, 8); one.parent = o
# The game imports corn as a plant of its own: one mesh with its two simpler shapes, and one that lies flat. How far a point sways in the wind goes into the colour's alpha
Path('plants').mkdir(exist_ok=True); copies = []
for n, me in (('Corn_LOD0', patch), ('Corn_LOD1', middle), ('Corn_LOD2', block), ('CornFlat_LOD0', flat)):
    me.use_fake_user = True; c = me.copy(); c.name = n; copies.append(c); z = np.empty(len(c.vertices) * 3, 'f'); c.vertices.foreach_get('co', z); k = np.empty(len(c.vertices) * 4, 'f'); c.color_attributes['Dye'].data.foreach_get('color', k); k[3::4] = 0 if n.startswith('CornFlat') else np.clip(z[2::3] / H, 0, 1); c.color_attributes['Dye'].data.foreach_set('color', k)
db.libraries.write(str(Path('plants/corn.blend').resolve()), set(copies), fake_user=True, compress=True)
for c in copies: db.meshes.remove(c)
print('Triangles in a patch:', {m.name: sum(len(f.vertices) - 2 for f in m.polygons) for m in (patch, middle, block, flat)})
# ---- Land goes on past the edge, only to look at
gx, gy = [np.r_[np.linspace(a - 1500, a, 12), np.linspace(a, b, 40)[1:-1], np.linspace(b, b + 1500, 12)] for a, b in ((X0, X1), (Y0, Y1))]; w = len(gx); pts = []; col = []
for y in gy:
    for x in gx: e = max(X0 - x, x - X1, Y0 - y, y - Y1, 0); t = min(1, e / 260); base = ht(min(max(x, X0), X1), min(max(y, Y0), Y1)); pts.append((x, y, (base - .3) * (1 - t) + (12 + 9 * sin(x * .006 + 1) * sin(y * .005)) * t if e else -20)); col.append(rgb('a9b39c')[0] if e < 400 else rgb('b4b9ab')[0])
f = np.array([(j * w + i, j * w + i + 1, j * w + w + i + 1, j * w + w + i) for j in range(len(gy) - 1) for i in range(w - 1) if not (X0 - 1e-6 <= gx[i] and gx[i + 1] <= X1 + 1e-6 and Y0 - 1e-6 <= gy[j] and gy[j + 1] <= Y1 + 1e-6)]); obj('Far land', make('Far land', np.array(pts), f, np.array(col), smooth=True), 9)
v = db.objects['Popcorn silo • spring']['velocity_mps']; Path('launch.json').write_text(json.dumps(dict(geyser_launch_mps=[round(float(k), 4) for k in v], water_level_m=-50), indent=1) + '\n')
Path('game/Corn.json').write_text(json.dumps(dict(note='The corn field. Only what differs from map_settings.json. Goes to Game/Tools/maps. Import with Import-Art.ps1 -Map Corn.', art='map-corn/map-corn.blend', plants_from='map-corn/plants', tank_from='Coast', sea=False, gulls=0, water_level_m=-50, geyser_launch_mps=[round(float(k), 2) for k in v], plants=dict(Corn=dict(seen_m=0, shadow=False), CornFlat=dict(seen_m=200, shadow=False))), indent=2) + '\n')
# ---- Light and a camera, so the file opens on something
light = db.lights.new('Evening', 'SUN'); light.energy = 3.6; light.angle = .06; light.color = (1, .95, .88); obj('Sun', light, 10, (-100, -100, 150)).rotation_euler = (.85, -.35, -.7)
s.world = db.worlds.new('Plain sky'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.72, .78, .86, 1); s.world.node_tree.nodes['Background'].inputs[1].default_value = .75
cam = db.cameras.new('overview'); cam.lens = 30; cam.clip_end = 5000; o = obj('overview', cam, 10, (-60, -620, 330)); o.rotation_euler = (V((0, -10, 0)) - o.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = o
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 16; s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.render.resolution_x, s.render.resolution_y = 1600, 900; s.view_settings.view_transform = 'Standard'
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(Path('map-corn.blend').resolve()), compress=True)
print('Markers:', len(original), 'from the coast,', len(seen - original), 'new. Corn patches:', int(cells.sum()))
