"""Opens the finished files again and compares them with parts.json: python verify.py blend|glb|lod1|lod2|collision|moves|flatmates|flatmates-glb"""
import json
import os
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
what = sys.argv[-1]
J = json.load(open(D + '/parts.json'))
bad = 0


def check(ok, text):
    global bad
    bad += not ok
    print('OUT', 'ok  ' if ok else 'FAIL', what, text)


T = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
if what in ('blend', 'moves', 'flatmates'): bpy.ops.wm.open_mainfile(filepath=D + ('/flatmates.blend' if what == 'flatmates' else '/hermit-crab-tower.blend'), load_ui=False)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=D + ('/flatmates.glb' if what == 'flatmates-glb' else '/hermit-crab-tower%s.glb' % ('' if what == 'glb' else '-' + what)))
O = {o.name: o for o in bpy.data.objects}


def world(o):
    r = o.rotation_quaternion if o.rotation_mode == 'QUATERNION' else o.rotation_euler.to_quaternion()
    m = Matrix.LocRotScale(o.location, r, o.scale)
    return world(o.parent) @ o.matrix_parent_inverse @ m if o.parent else m


if what.startswith('flatmates'):
    F = json.load(open(D + '/flatmates.json'))
    rig = next(o for o in O.values() if o.type == 'ARMATURE')
    check(sorted(b.name for b in rig.data.bones) == sorted(F['bones']), '%d bones' % len(F['bones']))
    for k, b in F['bodies'].items():
        n = [T(O['Flatmate_%s_LOD%d' % (k, i)]) for i in (0, 1, 2)]
        check(all(abs(p - q) <= .04 * q for p, q in zip(n, b['triangles'])) and n[0] <= 2500, '%s %s triangles, %.2f m high' % (k, n, b['height']))
    for c, i in F['clips'].items():
        a = next((a for a in bpy.data.actions if a.name.startswith(c)), None)
        fps = bpy.context.scene.render.fps
        check(a and abs((a.frame_range[1] - a.frame_range[0]) / fps - i['seconds']) < .02, '%s %.2f s' % (c, i['seconds']))
elif what == 'collision':
    import bmesh
    for n in J['collision']:
        b = bmesh.new()
        b.from_mesh(O[n].data)
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4)
        check(all(len(e.link_faces) == 2 for e in b.edges) and b.calc_volume() > 0, '%s closed, %d triangles' % (n, T(O[n])))
elif what == 'moves':                                           # plays moves.json on the saved parts, the way the game does, and compares with moves.py
    import moves
    M = json.load(open(D + '/moves.json'))
    P = {n: O[n] for n in J['parts']}
    moves.setup(P)
    house = {'legs': 'hut'}
    worst = (0, '')
    base = {n: (o.location.copy(), o.rotation_quaternion.copy(), o.scale.copy()) for n, o in P.items()}
    at = lambda keys, t: next(([a + (b - a) * (t - k[0]) / (q[0] - k[0]) for a, b in zip(k[1:], q[1:])] for k, q in zip(keys, keys[1:]) if k[0] <= t <= q[0]), keys[0][1:] if t <= keys[0][0] else keys[-1][1:])
    for name, m in M['moves'].items():
        for mode in m['modes']:
            h = house.get(mode, mode)
            for t in (m['seconds'] * .37, m['seconds'] * .5, m['seconds'] * .81):
                got = []
                for own in (True, False):
                    for n, o in P.items(): o.rotation_mode = 'QUATERNION'; o.location, o.rotation_quaternion, o.scale = base[n]
                    moves.settle(P, h)
                    if own: moves.apply(P, name, t, mode, h)
                    else:
                        for n, d in {**m['parts'], **m['modes'][mode]}.items():
                            if 'position' in d: P[n].location = at(d['position'], t)
                            if 'rotation_wxyz' in d: P[n].rotation_quaternion = Quaternion(at(d['rotation_wxyz'], t)).normalized()
                            if 'scale' in d:
                                s = at(d['scale'], t)
                                P[n].scale = [a * b for a, b in zip(s, J['places'][h][n]['scale'])] if n == 'HC_KO_Shutter' else s
                    got.append({n: world(o).translation for n, o in P.items()})
                for n in P:
                    e = (got[0][n] - got[1][n]).length
                    if e > worst[0]: worst = (e, '%s %s %s %.2f' % (name, mode, n, t))
    check(worst[0] < .25, 'moves.json gives the same places as moves.py, farthest %.3f m (%s)' % worst)
    check(len(M['moves']) == len(moves.TABLE), '%d moves' % len(M['moves']))
else:
    ext = {'lod1': '_LOD1', 'lod2': '_LOD2'}.get(what, '')
    parts = J['parts']
    miss = [n for n in parts if n + ext not in O]
    check(not miss, '%d parts %s' % (len(parts), miss[:4]))
    off = [n for n, p in parts.items() if n not in J['places']['hut'] and (world(O[n + ext]).translation - V(p['pivot_on_the_tower'])).length > .003]
    check(not off, 'pivots match %s' % off[:5])
    check(all((O[n + ext].parent.name if O[n + ext].parent else None) == (p['parent'] + ext if p['parent'] else None) for n, p in parts.items()), 'parents match')
    k = {'': 0, '_LOD1': 1, '_LOD2': 2}[ext]
    wrong = [m for m, v in J['visible'].items() if abs(sum(T(O[n + ext]) for n in v) - J['triangles'][m][k]) > .04 * J['triangles'][m][k]]     # importing drops triangles that shrank to nothing
    check(not wrong, 'triangles match in all %d mixes %s' % (len(J['visible']), wrong[:4]))
    check(J['triangles']['0,0'][k] <= [45000, 20000, 8000][k] and max(q[k] for q in J['triangles'].values()) <= [70000, 31000, 12000][k], 'base %d, heaviest mix %d triangles' % (J['triangles']['0,0'][k], max(q[k] for q in J['triangles'].values())))
    im = [i for i in bpy.data.images if i.size[0]]
    check(len(im) == 2 and all(i.packed_file for i in im), 'pictures packed: ' + ', '.join('%s %d' % (i.name, i.size[0]) for i in im))
    if what == 'blend': check(all('/' not in i.filepath.lstrip('/') for i in im), 'no folder names in the pictures')
print('OUT', what, 'ALL GOOD' if not bad else '%d PROBLEMS' % bad)
sys.exit(bad > 0)
