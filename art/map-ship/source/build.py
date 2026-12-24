"""Puts the plain gray ship into map-ship.blend, with the same 12 collections and 121 gameplay markers as the coast, plus the ship's own.
python source/build.py   after land.py and parts.py. It needs Blender 5.3 as a Python module (pip install bpy), or: blender -b --factory-startup -P source/build.py"""
import os, sys, json
from math import *
from pathlib import Path
import bpy, numpy as np
from mathutils import Matrix
HERE = Path(__file__).resolve().parent; ROOT = HERE / '..'; WORK = ROOT / 'work'; sys.path[:0] = [str(HERE)]
import parts, lean, design as d
db = bpy.data; bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.name = 'UNSINKABLE 7 • plain gray'; s.unit_settings.system = 'METRIC'
plan = json.loads((WORK / 'map.json').read_text()); X0, X1, Y0, Y1 = plan['extent']; Z, C = (np.load(WORK / 'map.npz')[k] for k in ('z', 'rgb'))
def ht(x, y):
    u, v = min(max(x - X0, 0), X1 - X0 - 1e-6), min(max(y - Y0, 0), Y1 - Y0 - 1e-6); i, j = int(u), int(v); a, b = u - i, v - j
    return float((1 - a) * ((1 - b) * Z[j, i] + b * Z[j + 1, i]) + a * ((1 - b) * Z[j, i + 1] + b * Z[j + 1, i + 1]))
def here(x, y, h=0): return (x, y, ht(x, y) + h)
with db.libraries.load(str((ROOT / '..' / 'map-coast' / 'map-coast.blend').resolve())) as (a, b):
    names = sorted(n for n in a.collections if len(n) > 5 and n[:2].isdigit() and n[2:5] == ' | '); b.collections = [n for n in names if n.startswith('11 ')]
game = b.collections[0]; assert len(names) == 12, names; cols = {}
for n in names: c = game if n == game.name else db.collections.new(n); s.collection.children.link(c); cols[int(n[:2])] = c
original = set(game.objects.keys()); seen = set()
def marker(n, p, theta=pi / 2, **fields):
    """An existing marker, or a new one the coast didn't have."""
    o = game.objects.get(n)
    if o is None: o = db.objects.new(n, None); o.empty_display_size = 3; game.objects.link(o)
    seen.add(n); o.location = p; o.rotation_euler = (0, 0, theta - pi / 2)
    for k, v in fields.items(): o[k] = v
    return o
def trace(n, q, **fields):
    if n not in game.objects: cu = db.curves.new(n, 'CURVE'); cu.dimensions = '3D'; game.objects.link(db.objects.new(n, cu))
    o = marker(n, (0, 0, 0), **fields); o.data.splines.clear(); sp = o.data.splines.new('POLY'); sp.points.add(len(q) - 1); sp.points.foreach_set('co', np.c_[q, np.ones(len(q))].astype('f').ravel()); return o
def material(n):
    m = db.materials.new(n); m.use_nodes = True; nt = m.node_tree; v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Dye'; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .85; nt.links.new(v.outputs[0], b.inputs['Base Color']); return m
gray = material('Ship • plain gray')
def obj(n, me, c, p=(0, 0, 0), turn=0., solid=None):
    o = db.objects.new(n, me); cols[c].objects.link(o); o.location = p; o.rotation_euler.z = turn
    if solid is not None: o['solid'] = int(solid)
    return o
def mesh(n, p, f, colours, c=6, pos=(0, 0, 0), turn=0., solid=0, smooth=False, mt=None):
    """colours: one for all, one per point as names, or one row per point."""
    m = db.meshes.new(n); m.from_pydata([tuple(map(float, q)) for q in p], [], f) if not isinstance(f, np.ndarray) else m.from_pydata(p, [], f.tolist()); m.update(); m.materials.append(mt or gray)
    if isinstance(colours, str): colours = [colours] * len(p)
    if not isinstance(colours, np.ndarray): colours = np.array([list(bytes.fromhex(k)) for k in colours]) / 255
    a = m.color_attributes.new(name='Dye', type='BYTE_COLOR', domain='POINT'); tint = np.ones((len(p), 4), 'f'); tint[:, :3] = colours ** 2.2
    a.data.foreach_set('color', tint.ravel()); m.polygons.foreach_set('use_smooth', np.full(len(m.polygons), smooth)); return obj(n, m, c, pos, turn, solid)
def disc(n, p, r, h, col, c=7, k=16, taper=1.): v, f, q = parts.drum(0, 0, 0, r, h, k, col, col, taper); return mesh(n, v, f, q, c, p)
def flat(n, p, w, h, col, turn): v, f, q = parts.box_at(0, 0, w, w, 0, 0, h, col); return mesh(n, v, f, q, 6, p, turn)
light, mid, dark, ink = parts.light, parts.mid, parts.dark, parts.ink; amber, teal = 'c79a4c', '5b8f8c'      # the only two colours: single squares and groups
# ---- Ground and solid pieces, exactly the ones that were tested
Y, X = np.mgrid[Y0:Y1 + 1, X0:X1 + 1]; nx = Z.shape[1]; idx = np.arange(Z.size).reshape(Z.shape)[:-1, :-1].ravel()
mesh('Ship • ground', np.stack([X, Y, Z], -1).reshape(-1, 3).astype(float), np.stack([idx, idx + 1, idx + nx + 1, idx + nx], 1), C.reshape(-1, 3), 1, solid=None, smooth=True)
shapes, put = parts.lay(plan); made = {}
for n, x, y, z, t, up in put:
    if n not in made: o = mesh(n, *shapes[n], 6, solid=1); made[n] = o.data
    else: o = obj(n, made[n], 6, solid=1)
    o.location = (x, y, z); o.rotation_euler = Matrix(parts.matrix(t, up).tolist()).to_euler()
for n, v, f, c in parts.fixed(plan):
    o = mesh(n, v, f, c, 12 if n.startswith(('Garage', 'Tank')) else 6, solid=1)
    if n.startswith('LOCK'): lock = o
g = d.DECK + .8; disc('Tank crown', (0, 0, g + 29), 12, 3, dark, 12, 16, .74)
for z in (12, 26): disc('Tank band', (0, 0, g + z), 12, 1.2, light, 12)
x, y, a, b, h, z = plan['pool']; water = db.materials.new('Pool ripples'); water.use_nodes = True; water.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.25, .4, .45, 1)
mesh('Pool water', [(a * .985 * cos(tau * i / 40), b * .985 * sin(tau * i / 40), 0) for i in range(40)], [tuple(range(40))], light, 2, (x, y, z), mt=water)
# ---- The coast's markers, moved to the ship
marker('Tank', (0, 0, g))
for kind, y in zip(('Entry', 'Repair', 'Exit'), (-16, 0, 16)): marker('Garage_' + kind, here(0, y, .09))
trace('GarageLine', [here(0, v, .09) for v in range(-46, 47)]); marker('PlayerStart', here(0, -36, .09))
x, y = plan['gate']; marker('RaceGate', here(x, y, .08), 0, barrier=lock.name, level='race-dam', arrival=1); marker('RaceTransfer', here(x + 14, y, .08), 0, arrival=1); x, y = plan['race_exit']; marker('RaceExit', here(x, y, .08), 0, level='race-ship')
for i, q in enumerate(plan['roads'], 1):
    q = np.array(q); k = q[4] - q[0]; a, b, _ = q[-1]; marker('Spawn_%02d' % i, q[0], atan2(k[1], k[0]), from_wave=plan['from_wave'][i - 1]); marker('Attack_%02d' % i, q[-1], atan2(-b, -a))
    trace('SurferPath_%02d' % i, q, display_name=plan['names'][i - 1], length_m=float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum()))
for j, (r, x, y, t, i) in enumerate(plan['sites'], 1):
    h = ht(x, y); marker('TowerSquare_%02d' % j, (x, y, h + .15), t + pi / 2, group=i, group_name='TowerGroup_%02d' % i if i else '', route=r, dry_from_wave=1, side_m=8.)
    flat('Berth', (x, y, h + .02), 8, .14, teal if i else amber, t); flat('Berth inset', (x, y, h + .15), 6.8, .03, mid, t)
for i, k in enumerate(plan['groups'], 1):
    x, y, h = k['x'], k['y'], k['h']; t = radians(k['deg']); own = [(j, q) for j, q in enumerate(plan['sites'], 1) if q[-1] == i]; o = marker('TowerGroup_%02d' % i, (x, y, h + .16), t + pi / 2, display_name=k['name'], squares=','.join('%02d' % j for j, _ in own), routes=','.join(str(q[0]) for _, q in own))
    marker('GroupOutline_%02d' % i, o.location, t + pi / 2); mesh('Foundation', [(a, b, 0) for a, b in k['corners']], [tuple(range(len(k['corners'])))], ink, 6, (x, y, h + .03), t)
for i, (label, x, y, h) in enumerate(plan['loot'], 1): marker('Loot_%02d' % i, (x, y, h), display_name=label); disc('Cache • loot', (x, y, h - .63), 1.21, 1.4, amber, k=6, taper=.1)
for tag, (x, y, q) in zip(('PearlKey', 'GullKey', 'NetLoft', 'SunLoft'), plan['lips']): marker('Launch_' + tag, here(x, y), radians(q))
for i, (x, y, t) in enumerate(plan['resets'], 1): marker('Recovery_%02d' % i, here(x, y, .25), radians(t), dry_from_wave=1)
x, y, r, f = plan['bottle']; tx, ty = plan['catch']; T = plan['flight_seconds']; launch = [(tx - x) / T, (ty - y) / T, (ht(tx, ty) - f) / T + 9.81 * T / 2]
o = disc('Blowhole • spring', (x, y, f + .1), 4, .3, amber); o['trigger_radius_m'] = float(r); o['flight_seconds'] = T; o['velocity_mps'] = launch; disc('Spring • landing', here(tx, ty, .03), 6, .12, amber)
assert original <= seen, original - seen
# ---- New on the ship: the net, the lean and the Ice Cube
q = plan['edge']; trace('NetEdge', q + q[:1], inside_m=3., outside_m=22., throw_m=40., up_m=9.)
for i, (x, y, half) in enumerate(d.gaps(), 1): marker('RailGap_%02d' % i, here(x, y, .1), atan2(y, x), half_m=float(half))
marker('ShipLean', (0, 0, d.DECK), 0, **{k: float(v) for k, v in lean.LEAN.items()}, crowd=lean.CROWD, grip=lean.GRIP, bounce=lean.BOUNCE, hop=lean.HOP)
from scipy.ndimage import uniform_filter
x, y, size, rub = plan['ice']; path = lean.slide(uniform_filter(Z.astype(float), int(size) + 1), X0, Y0, [(x, y)], lean.LEAN['event_degrees'], limit=90., drag=rub, air=.05)[:, 0]; path = path[np.argsort(path[:, 1])]; path = path[np.r_[True, np.diff(path[:, 1]) > .5]]
marker('IceCube', here(x, y), 0, size_m=float(size), rub=float(rub), wave=10); trace('IceTrough', [here(a, b, .1) for a, b in path])
mesh('Ice Cube • study', *parts.ice(size), 10, (x, y, max(ht(x + a, y + b) for a in (-6, 0, 6) for b in (-6, 0, 6))))      # collection 10 isn't exported. In the game the cube moves
light = db.lights.new('Sun', 'SUN'); light.energy = 5.95; light.angle = .06; light.color = (1, .844, .654); obj('Sun', light, 10, (-100, -100, 150)).rotation_euler = (.6567, 0, -1.0447)      # the coast's. The import needs one
(ROOT / 'launch.json').write_text(json.dumps(dict(geyser_launch_mps=[round(float(v), 4) for v in launch], water_level_m=.02), indent=1) + '\n')
print('Markers', len(original), 'from the coast,', len(seen - original), 'new:', sorted(seen - original)); bpy.context.preferences.filepaths.save_version = 0
db.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=str((ROOT / os.getenv('SAVE', 'map-ship.blend')).resolve()), compress=True)
