"""Checks the finished file: marker names against race-coast, where the markers stand, colours, and that every part the game's export
wrote comes back the same size. python source/verify.py   after solids.py"""
import bpy, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path[:0] = [str(HERE)]
from route import *
bad = []; OUT = ROOT / 'work/race_AbandonShip'; CUTS = ['Needle Pier', 'Flume Nine', *cut_names]


def need(ok, what):
    if not ok: bad.append(what)


def marks(path): bpy.ops.wm.open_mainfile(filepath=str(path)); return {o.name: o for c in bpy.context.scene.collection.children if c.name[:2] == '10' for o in c.objects}


def kinds(marks):
    k = {}
    for n, o in marks.items():
        for c in CUTS: n = n.replace(c, '<cut>')
        k.setdefault(re.sub(r'-?\d+', '#', n), sorted(o.keys()))
    return k


coast = kinds(marks((ROOT / '../race-coast/race-coast.blend').resolve())); own = marks(ROOT / 'race-ship.blend'); here = kinds(own)
print('kinds of markers: coast', len(coast), 'here', len(here), '| only on the coast:', sorted(set(coast) - set(here)), '| only here:', sorted(set(here) - set(coast)))
for k in set(coast) & set(here): need(set(coast[k]) <= set(here[k]), '%s lacks %s' % (k, set(coast[k]) - set(here[k])))
n = 0
for name, o in own.items():
    if 'station_m' not in o or not re.match('(CP|Line|Reset|Item|Grid)', name): continue
    a = float(o['station_m']); x, y, t = (float(v) for v in line(a)); p = o.matrix_world.translation; u = (p.x - x) * sin(t) - (p.y - y) * cos(t); h = p.z - float(surface(a, u)); f = o.matrix_world.to_3x3().col[1]; n += 1
    need(hypot(p.x - x, p.y - y) < 6 and -.1 < h < 1.15, '%s stands %.1f m off the line, %.1f m above it' % (name, u, h)); need(f.x * cos(t) + f.y * sin(t) > .99, name + ' points the wrong way')
    for lip, *_, gap in jumps: need(not lip - 20 < a < lip + gap + 2, name + ' stands in a jump')
for o in own.values():
    for key in ('target', 'trigger_target'): need(key not in o or o[key] in bpy.data.objects, '%s points to missing %s' % (o.name, o.get(key)))
need(len([k for k in own if k.startswith('Item')]) % 4 == 0, 'item rows need 4')
cp = [own['CP %02d' % i]['station_m'] for i in range(sum(k.startswith('CP') for k in own))]; need(cp == sorted(cp), 'checkpoints out of order'); rs = sorted(o['station_m'] for k, o in own.items() if k.startswith('Reset'))
print(n, 'road markers checked |', len(cp), 'checkpoints, at most', round(max(np.diff(cp))), 'm apart |', len(rs), 'resets, at most', round(max(np.diff(rs))), 'm apart')

for c in bpy.context.scene.collection.children:
    for o in c.objects:
        if o.type == 'MESH': need('Dye' in o.data.color_attributes, o.data.name + ' has no colours'); need(o.matrix_world.determinant() > 0, o.name + ' is mirrored')
need(any(m.name.startswith('Marine enamel') for m in bpy.data.materials), 'Marine enamel is missing'); need(not any(i.source == 'FILE' for i in bpy.data.images), 'holds image files'); need(not bpy.data.libraries, 'links other files')
fonts = [f.name for f in bpy.data.fonts if f.packed_file]; need(not fonts, 'holds font files %s' % fonts)

points = lambda me: (lambda c: (me.vertices.foreach_get('co', c), c.reshape(-1, 3))[1])(np.empty(len(me.vertices) * 3, 'f'))
info = json.loads((OUT / 'layout.json').read_text())['meshes']; same = 0; other = []
for name, i in info.items():
    me = bpy.data.meshes.get(name)
    if me is None: other.append((i['role'], i['file'])); continue           # land cut into tiles and Track_solid, which the export makes itself
    co = points(me); use = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', use); co = co[np.unique(use)]; k = sum(len(p.vertices) - 2 for p in me.polygons); old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(OUT / (i['file'] + '.glb'))); new = [o for o in bpy.data.objects if o not in old]; back = next(o for o in new if o.type == 'MESH').data; q = points(back); back.calc_loop_triangles(); same += 1
    need(np.abs(np.r_[q.min(0) - co.min(0), q.max(0) - co.max(0)]).max() < .02, name + ' came back with another size'); need(abs(len(back.loop_triangles) - k) <= .01 * k + 2, '%s came back with %d triangles instead of %d' % (name, len(back.loop_triangles), k))
    for o in new: bpy.data.objects.remove(o)
print(same, 'of', len(info), 'exported parts compared with the file, the export cut or made the rest:', {r: sum(r == q for q, _ in other) for r, _ in other})
print('\n'.join('PROBLEM ' + b for b in bad) or 'all good'); sys.exit(bool(bad))
