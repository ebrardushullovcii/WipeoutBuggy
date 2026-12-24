"""Checks the finished file: marker names against race-coast, where the markers stand, and the colours. With a folder from the game's race export also that
every exported part comes back the same size. That writes work/collision-game.npz: exactly what the game itself makes solid.

  python source/verify.py [work/race_ShortCut]

The folder comes from the game's own export:  blender -b race-corn.blend --python-exit-code 1 -P ../../Game/Tools/export_race.py -- race_ShortCut work"""
import json, os, re, sys
import bpy, numpy as np
sys.path[:0] = ['source']
from route import *
bad = []


def need(ok, what):
    if not ok: bad.append(what)


def marks(path): bpy.ops.wm.open_mainfile(filepath=os.path.abspath(path)); return {o.name: o for c in bpy.context.scene.collection.children if c.name[:2] == '10' for o in c.objects}


def plain(n):
    for c in ['Needle Pier', 'Flume Nine', *cut_names[::-1]]: n = n.replace(c, '<cut>')
    return re.sub(r'-?\d+', '#', n)


coast = {plain(n): sorted(o.keys()) for n, o in marks('../race-coast/race-coast.blend').items()}; own = marks('race-corn.blend'); here = {plain(n): sorted(o.keys()) for n, o in own.items()}
print('kinds of markers: coast', len(coast), 'here', len(here), '| only on the coast:', sorted(set(coast) - set(here)), '| only here:', sorted(set(here) - set(coast)))
for k in set(coast) & set(here): need(set(coast[k]) <= set(here[k]), '%s lacks %s' % (k, set(coast[k]) - set(here[k])))
n = 0
for name, o in own.items():
    if not re.match('(CP|Line|Reset|Item|Grid)', name): continue
    p = o.matrix_world.translation; a = o['station_m']; x, y, t = (float(v) for v in line(a)); u = (p.x - x) * sin(t) - (p.y - y) * cos(t); h = float(surface(a, u)); n += 1; need(hypot(x - p.x, y - p.y) < 6 and -.1 < p.z - h < 1.15, '%s stands off the line or %.1f m above it' % (name, p.z - h)); f = o.matrix_world.to_3x3().col[1]; need(f.x * cos(t) + f.y * sin(t) > .99, name + ' points the wrong way')
    for lip, *_, gap in jumps: need(not (lip - KICK < a < lip + gap + 2), name + ' stands in a jump')
for o in own.values():
    for key in ('target', 'trigger_target'): need(key not in o or o[key] in bpy.data.objects, '%s points to missing %s' % (o.name, o.get(key)))
need(len([k for k in own if k.startswith('Item')]) % 4 == 0, 'item rows need 4'); cp = [own['CP %02d' % i]['station_m'] for i in range(sum(k.startswith('CP') for k in own))]; need(cp == sorted(cp), 'checkpoints out of order'); rs = sorted(o['station_m'] for k, o in own.items() if k.startswith('Reset'))
print(n, 'road markers checked |', len(cp), 'checkpoints, at most', round(max(np.diff(cp))), 'm apart |', len(rs), 'resets, at most', round(max(np.diff(rs))), 'm apart')
for c in bpy.context.scene.collection.children:
    if c.name[:2] == '11': continue
    for o in c.objects:
        if o.type == 'MESH': need('Dye' in o.data.color_attributes, o.data.name + ' has no colours'); need(o.matrix_world.determinant() > 0, o.name + ' is mirrored')
need(any(m.name.startswith('Marine enamel') for m in bpy.data.materials), 'Marine enamel is missing'); need(not any(i.source == 'FILE' for i in bpy.data.images), 'holds image files'); need(not bpy.data.libraries, 'links other files'); need(os.path.getsize('race-corn.blend') < 1e8, 'file over 100 MB')
if len(sys.argv) > 1:
    def geometry(me): co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, 'i'); me.loop_triangles.foreach_get('vertices', t); return co.reshape(-1, 3), t.reshape(-1, 3)
    lay = json.load(open(sys.argv[1] + '/layout.json')); size = {}; geo = {}; g = []
    for name, i in lay['meshes'].items():
        if name in bpy.data.meshes: co, t = geometry(bpy.data.meshes[name]); size[i['file']] = (co[np.unique(t)].min(0), co[np.unique(t)].max(0), len(t))
    for name, i in lay['meshes'].items():
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath='%s/%s.glb' % (sys.argv[1], i['file'])); new = [o for o in bpy.data.objects if o not in before]; co, t = geometry(next(o for o in new if o.type == 'MESH').data); geo[i['file']] = co[t]
        if i['file'] in size: a, b, k = size[i['file']]; need(np.abs(co.min(0) - a).max() < .02 and np.abs(co.max(0) - b).max() < .02, name + ' came back with another size'); need(abs(len(t) - k) <= .01 * k + 2, '%s came back with %d triangles instead of %d' % (name, len(t), k))
        if i['file'].startswith('Headlands'): g.append(co)
        for o in new: bpy.data.objects.remove(o)
    T = []; I = []; N = []
    for p in lay['places']:
        if p['role'] not in ('solid', 'track_solid', 'drop'): continue
        M = np.array(p['matrix']); t = geo[p['mesh']]; T.append((t @ M[:3, :3].T + M[:3, 3]).astype('f4')); I.append(np.full(len(t), len(N), 'i4')); N.append(p['mesh'])
    g = np.concatenate(g); q = np.load('work/land.npz'); need(np.abs(np.array([g[:, 2].min() - q['z'].min(), g[:, 2].max() - q['z'].max()])).max() < .02, 'ground heights changed'); np.savez('work/collision-game.npz', tri=np.vstack(T), id=np.concatenate(I), names=np.array(N), gx=q['x'][0], gy=q['y'][:, 0], H=q['z'], water=-50.)
    r = lay['route']; need(len(r['cuts']) == 4 and len(r['jumps']) == 4 and len(r['bridges']) == 3, 'route lost something'); print(len(geo), 'parts came back,', len(N), 'of them placed as solid, roles', sorted({p['role'] for p in lay['places']}), '| finish at %.0f m, shortcuts %s, jumps %s, hay %s' % (r['length'], [round(c['start']) for c in r['cuts']], [round(j['lip']) for j in r['jumps']], [round(v) for v in r['bridges']]))
print('\n'.join(['PROBLEM ' + b for b in bad]) or 'all good'); sys.exit(bool(bad))
