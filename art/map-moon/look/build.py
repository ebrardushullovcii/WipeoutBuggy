"""Puts the finished look on top of the plain map: opens map-moon.blend, paints the ground, dresses every shape, adds the edge and the sky, and saves moon-look.blend.

  python source/land.py && blender -b --factory-startup --python-exit-code 1 -P look/build.py        plain Python with the bpy package works too

The layout stays the boss. Ground, solid shapes and markers are taken over untouched, and look/check.py proves it. Solid shapes that get a prettier skin are only renamed to '… Solid', which the game never draws.
After a change of layout: run source/land.py and source/build.py, then this file. Everything here finds its place by itself."""
import json, os, sys
from math import *
from pathlib import Path
sys.path[:0] = [str(Path('look').resolve())]
import bpy, numpy as np
from mathutils import Matrix, Vector as V
from scipy.spatial import cKDTree
bpy.ops.wm.open_mainfile(filepath=str(Path('map-moon.blend').resolve()))
import pieces as P
from paint import circle, ease, edges, paint, rgb
s = bpy.context.scene; db = bpy.data; plan = json.loads(Path('work/map.json').read_text()); land = np.load('work/map.npz'); X0, X1, Y0, Y1 = plan['extent']; Z = land['z']; A, B = plan['oval']; cols = {int(c.name[:2]): c for c in s.collection.children}; g = np.random.default_rng(21)
s.name = 'Moon Beach'


def ht(x, y): u, v = min(max(x - X0, 0), X1 - X0 - 1e-6), min(max(y - Y0, 0), Y1 - Y0 - 1e-6); i, j = int(u), int(v); a, b = u - i, v - j; return float((1 - a) * ((1 - b) * Z[j, i] + b * Z[j + 1, i]) + a * ((1 - b) * Z[j, i + 1] + b * Z[j + 1, i + 1]))
def tilt(x, y, r=1.): return V((ht(x - r, y) - ht(x + r, y), ht(x, y - r) - ht(x, y + r), 2 * r)).normalized()


def put(name, me, c, at, deg=0., size=1., lean=None):
    """Something to look at. It never stops a car."""
    o = db.objects.new(name, me); cols[c].objects.link(o); m = Matrix.Rotation(radians(deg), 3, 'Z')
    if lean: m = lean.to_track_quat('Z', 'Y').to_matrix() @ m
    o.location = at; o.rotation_euler = m.to_euler(); o.scale = (size,) * 3; o['solid'] = 0; return o


def wear(name, me):
    """Every object with this plain shape gets a finished one instead. Only for things that aren't solid."""
    for o in [o for o in s.objects if o.type == 'MESH' and o.data.name == name]: assert not o.get('solid'), name; o.data = me; o.name = me.name


def hide(name):
    """The plain solid shape stays exactly as it is, but nobody sees it: the game never draws a mesh whose name ends in Solid."""
    me = db.meshes[name]; me.name = name + ' Solid'
    for o in s.objects:
        if o.type == 'MESH' and o.data == me: o.name = me.name; o.display_type = 'WIRE'


# ---- The ground. The plain colours decide what the car drives on, so they stay, in a layer called Kind
me = db.objects['Moon • ground'].data; dye = me.color_attributes['Dye']; raw = np.empty(len(dye.data) * 4, 'f'); dye.data.foreach_get('color', raw); kind = me.color_attributes.new('Kind', dye.data_type, dye.domain); kind.data.foreach_set('color', raw)
C = paint(plan, land).reshape(-1, 3); quiet = paint.pores.reshape(-1); dye = me.color_attributes['Dye']; dye.data.foreach_set('color', np.c_[C ** 2.2, quiet].astype('f').ravel()); me.color_attributes.active_color = dye; me.color_attributes.render_color_index = me.color_attributes.find('Dye')

at = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', at)                     # for the sharp edges, which the game's material draws
for name, *q in zip(('Lines', 'Spots'), *(iter(edges(plan, land)),) * 2): me.uv_layers.new(name=name).data.foreach_set('uv', np.stack(q, -1).reshape(-1, 2)[at].astype('f').ravel())
x, y, r = circle(plan['grin']); turn = lambda x, y, deg: [x, y, cos(radians(deg)), sin(radians(deg))]; near = lambda q: [round(float(c), 4) for c in q]
print('For "moon" in Game/Tools/maps/Moon.json:', json.dumps(dict(eyes=[near(q[:3]) for q in plan['bowls'][:2]], ramp=near(plan['ramp'][:2]), grin=near((x, y, r)), teeth=[near(turn(*q)) for q in plan['teeth']])))


def soil(name, rough, bump):
    """Smooth paint with small bumps. The noise takes its size from a node of its own, because the import into the game reads a size set in the noise itself as 'make it blotchy', which turns yellow into mud."""
    m = P.material(name, rough); nt = m.node_tree; new, link = nt.nodes.new, nt.links.new; at = new('ShaderNodeTexCoord'); size = new('ShaderNodeValue'); size.outputs[0].default_value = 5.; t = new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 0; t.inputs['Detail'].default_value = 3.3
    k = new('ShaderNodeBump'); k.inputs['Strength'].default_value = .32; k.inputs['Distance'].default_value = bump; link(at.outputs['Object'], t.inputs[0]); link(size.outputs[0], t.inputs['Scale']); link(t.outputs[0], k.inputs['Height']); link(k.outputs[0], nt.nodes['Principled BSDF'].inputs['Normal']); return m


me.materials.clear(); me.materials.append(soil('Moon cheese ground', .62, .03))
# ---- The kickers are wheels of cheese in red wax. Same shape, new paint
me = db.meshes['Kicker']; q = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', q); q = q.reshape(-1, 3); col = np.empty((len(q), 3))
for f in me.polygons:
    v = np.array(f.vertices); m = q[v].mean(0); r = hypot(m[0], m[1]); k = int((degrees(atan2(m[1], m[0])) % 360) // 30); col[v] = P.rgb(P.PALE if len(v) > 4 else 'ffc531' if r < 5.6 else 'fff3cc' if r < 6.6 else ('e0413a', 'c62f2c')[k % 2] if r < 12 else 'a82522')
a = me.color_attributes['Dye']; a.data.foreach_set('color', np.c_[col, np.ones(len(col))].astype('f').ravel()); me.materials.clear(); me.materials.append(P.paint_())

# ---- Finished shapes over the plain ones
wear('Pedal boat rocket', P.swan()); hide('Rocket leg'); hide('Race post'); hide('Arch • gate'); hide('Lever post'); hide('Ski jumper')
wear('Lever handle', P.lever()); lx, ly, lz = plan['lever']; put('Lever arm', P.lever_arm(), 6, V((lx, ly, lz)) + Matrix.Rotation(radians(-60), 3, 'Z') @ V(P.HUB), -60); wear('Ski jumper score', P.jumper())
x, y, t, z = plan['race_in']; put('Black Run arrival', P.race_arch(), 6, (x, y, z), t); lock = db.meshes['LOCK • rising barrier']; lock.materials.clear(); lock.materials.append(P.paint_()); n = len(lock.vertices); lock.color_attributes['Dye'].data.foreach_set('color', np.tile([*P.rgb(P.RED), 1], n).astype('f'))
link = {(round(q[1], 1), round(q[2], 1)) for q in plan['sites'] if q[4]}; crackers = [P.cracker(0), P.cracker(1)]
for o in [o for o in s.objects if o.type == 'MESH' and o.data.name.startswith('Berth')]: o.data = crackers[(round(o.location.x, 1), round(o.location.y, 1)) in link]; o.name = o.data.name
for o in [o for o in s.objects if o.type == 'MESH' and o.data.name.startswith('Foundation')]: i = min(range(len(plan['groups'])), key=lambda k: hypot(plan['groups'][k]['x'] - o.location.x, plan['groups'][k]['y'] - o.location.y)); o.data = P.plate(plan['groups'][i]['corners'], 'Foundation • board %02d' % (i + 1)); o.name = o.data.name
wear('Wayfinder • landing', P.pad()); x, y, z = plan['burp']; put('Burp hole', P.burp(), 7, (x, y, z + .06), 0)

# ---- Small things, away from everything you drive for. All low or on thin poles, none of them solid
taken = [(q[1], q[2], 9) for q in plan['sites']] + [(q[0], q[1], 15) for q in plan['kickers']] + [(*q, 12) for r in plan['roads'] for q in np.array(r)[::12, :2]] + [(q[1], q[2], 6) for q in plan['loot']] + [(*plan['burp'][:2], 16), (*plan['lever'][:2], 9), (*plan['jumper'][:2], 9), (*plan['race_in'][:2], 20), (0, 0, 34)] + [(q[0], q[1], 9) for q in plan['resets']] + [(*q, 19) for b in plan['brows'] for q in np.array(b)[::6, :2]] + [(q[0], q[1], q[2] + 3) for q in plan['bowls'][:2]] + [(*q, 30) for q in np.array(plan['grin'])[::8, :2]] + [(plan['ramp'][0] + 13, plan['ramp'][1], 24), (plan['ramp'][0] - 60, plan['ramp'][1], 14), (*plan['catch'][:2], 20)]
def free(x, y, r=0.): return hypot(x / (A - 6), y / (B - 6)) < 1 and all(hypot(x - a, y - b) > c + r for a, b, c in taken)
def near(x, y, r=0., reach=40):
    """The free spot closest to where something should stand."""
    spots = [(x + d * cos(a), y + d * sin(a)) for d in np.arange(0, reach, 1.5) for a in np.arange(0, tau, .5)]
    for u, v in spots:
        if free(u, v, r) and tilt(u, v).z > .93: taken.append((u, v, r + 1)); return u, v
    raise ValueError('no room near %d, %d' % (x, y))
def face(u, v, x=0., y=0.): return degrees(atan2(y - v, x - u)) + 90          # turned towards a place
def stand(me, x, y, r=2., to=(0, 0), deg=None, name=None): u, v = near(x, y, r); return put(name or me.name, me, 6, (u, v, ht(u, v)), face(u, v, *to) if deg is None else deg)


lx, ly, _ = plan['lever']; bx, by, _ = plan['burp']; rx, ry, *_ = plan['ramp']; e1, e2 = plan['bowls'][:2]; road = lambda k, m: np.array(plan['roads'][k])[int(m * 2)][:2]
signs = [('no sea', ['SEA OF TRANQUILITY', 'NO SWIMMING.', 'NO SEA.'], (5.6, 2.9), (-34, -60), (0, -44)), ('small step', ['ONE SMALL STEP.', 'MIND IT.'], (5.2, 2.2), (e1[0] + 26, e1[1] - 52), (0, -10)), ('eye', ['PLEASE DO NOT', 'POKE THE EYE'], (5.0, 2.2), (e2[0] - 52, e2[1] + 12), (0, 60)), ('nose', ['YOU ARE ON HIS NOSE.', 'IT TICKLES.'], (5.8, 2.2), (34, -46), (0, -46)), ('burp', ['OFFICIAL SUPPLIER', 'TO THE MOON', '(STAND BACK)'], (5.4, 2.9), (bx + 20, by - 14), (bx - 40, by - 40)), ('brush', ['BRUSH TWICE', 'A DAY'], (4.6, 2.2), (6, -108), (0, -40))]
for n, lines, size, at, to in signs: stand(P.sign(n, lines, size), *at, 3.2, to)
gauge = [(d, rx - d, ry + 14.5, ht(rx - d, ry + 14.5)) for d in range(40, 161, 20)]; put('Distances', P.distances(gauge), 6, (0, 0, 0))
fl, mt, ch, bt, ms = P.flag(), P.meter(), P.chair(), P.beach(), P.mouse()
stand(fl, -36, -34, 2.5, (40, -90)); stand(fl, 24, 210, 2.5); stand(mt, 26, -40, 1.2, (0, -44)); stand(ms, plan['bowls'][3][0] + 30, plan['bowls'][3][1] + 12, 2.); stand(ms, plan['bowls'][8][0] + 4, plan['bowls'][8][1] - 26, 2.)
for x, y in ((-30, -58), (40, 60), (-230, 10), (200, -40), (-130, -140), (60, 210), (-20, -200), (230, 60), (-200, 80)): stand(bt, x, y, 3.2, deg=float(g.uniform(0, 360)))
for x, y in ((-24, -66), (150, 10), (-206, 20), (40, 200), (120, -120)): stand(ch, x, y, 1.6, (500, 900))
kinds = [P.crumbs(0), P.crumbs(1), P.popcorn(0), P.popcorn(1)]; n = 0                                       # their names make the game leave out their shadows and draw them only nearby
while n < 170:
    x, y = g.uniform(-A, A), g.uniform(-B, B); k = kinds[2 + n % 2] if hypot(x - bx, y - by) < 90 or n % 5 == 0 else kinds[n % 2]
    if free(x, y, 1.): put(k.name, k, 5, (x, y, ht(x, y) - .04), float(g.uniform(0, 360)), float(g.uniform(.8, 1.5)), tilt(x, y)); n += 1

# ---- The edge: a cloud of dust, and behind it huge things that tell you where you are
for n in ('Dust cloud', 'Rest of the moon'): o = db.objects[n]; db.meshes.remove(o.data)
puffs = [P.puff(k) for k in range(3)]; a, b = plan['cloud'][:2]; m = 84
for i in range(m): t = tau * (i + g.uniform(-.2, .2)) / m; r = 9 + 4 * (i * 7 % 5) / 4; x, y = (a + r) * cos(t), (b + r) * sin(t); put('Dust puff', puffs[i % 3], 9, (x, y, ht(x, y) + 2.2 + 1.5 * (i % 2)), degrees(atan2(y / b ** 2, x / a ** 2)) + 90, .82 + .1 * (i * 3 % 5))
def far(me, deg, out, sink=0., size=1., turn=None):
    t = radians(deg); k = 1 / hypot(cos(t) / a, sin(t) / b) + out; x, y = k * cos(t), k * sin(t); inside = X0 < x < X1 and Y0 < y < Y1; e = max(abs(x) / X1, abs(y) / Y1); z = ht(x, y) if inside else ht(x / e, y / e) - 26 * (e - 1) ** .8 * 10; return put(me.name, me, 9, (x, y, z - sink), face(x, y) if turn is None else turn, size)
hills = [P.peak(k) for k in range(3)]
far(P.fishbowl(), 97, 44, 0, 1.2); far(P.bucket(), 191, 42, 0, 1.25); far(P.grater(), 12, 44, 0, 1.2); far(P.knife(), 268, 40, 4, 1.1).rotation_euler = (radians(9), radians(-14), radians(10)); far(P.moon_buggy(), 226, 27, .6, 1.25)
for i, (deg, out, k, size) in enumerate(((36, 60, 2, 1.), (58, 74, 1, 1.15), (76, 66, 0, .8), (121, 70, 1, 1.), (143, 58, 0, 1.05), (166, 76, 2, .85), (212, 70, 1, 1.1), (244, 66, 2, .95), (292, 72, 0, 1.1), (314, 60, 1, 1.), (336, 70, 2, 1.05), (354, 78, 0, .75))): far(hills[k], deg, out, 0, 1.45 * size, 37. * i)
def rim(t): f = min(X1 / max(abs(cos(t)), 1e-9), Y1 / max(abs(sin(t)), 1e-9)); return min(max(f * cos(t), X0), X1), min(max(f * sin(t), Y0), Y1)
put('Rest of the moon', P.rest(rim, ht, plan['extent']), 9, (0, 0, 0))

# ---- The sky. Earth stands over his forehead, where you look first
def sky(me, deg, up, away, size, roll=0., front=None):
    d = V((cos(radians(deg)) * cos(radians(up)), sin(radians(deg)) * cos(radians(up)), sin(radians(up)))); o = put(me.name, me, 9, d * away + V((0, 0, plan['tank'])), 0, size); o.rotation_euler = ((-d).to_track_quat('-Y', 'Z') @ Matrix.Rotation(radians(roll), 3, 'Y').to_quaternion()).to_euler(); return o
sky(P.stars(), 90, 0, 0, 1.).rotation_euler = (0, 0, 0); sky(P.earth(), 66, 17, 1500, 3.1, 14); sky(P.milk(), *P.SPILL[0], 1450, 2.6, 118)
# ---- Light
w = s.world.node_tree.nodes; sun = db.objects['Sun']; sun.data.energy = 4.6; sun.data.color = (1, .95, .86)
for n in w:
    if n.type == 'BACKGROUND' and n.inputs[1].default_value < 1: n.inputs[0].default_value = (.42, .40, .80, 1); n.inputs[1].default_value = .62
bpy.context.view_layer.update(); used = {}
for o in s.objects:
    if o.type == 'MESH' and not o.hide_render: used.setdefault(o.data, []).append(o)
tri = 0
for m, os_ in used.items(): m.calc_loop_triangles(); tri += len(m.loop_triangles) * len(os_)
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=str(Path('moon-look.blend').resolve()), compress=True)
print('MOON', len(used), 'shapes in', sum(map(len, used.values())), 'places,', tri, 'triangles, the ground is', 2 * (X1 - X0) * (Y1 - Y0))
