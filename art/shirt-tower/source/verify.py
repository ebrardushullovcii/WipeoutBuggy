"""Reopens the delivered files and checks them. python verify.py full|lod1|lod2|shirts|moves|touch"""
import bpy, os, sys, json
from mathutils import Matrix, Vector as V, Quaternion
from math import *
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from tiers import *
import moves
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); K = sys.argv[-1]; bad = 0; names = [n for n, _, _ in PARTS]; MIX = [(t, s) for t in range(7) for s in range(7) if legal(t, s)]; TPIC = {(4096, 4096), (2048, 2048)}


def check(c, m):
    global bad; bad += not c; print('ok  ' if c else 'FAIL', K, m, flush=True)


def world(o):
    m = Matrix.LocRotScale(o.location, o.rotation_quaternion if o.rotation_mode == 'QUATERNION' else o.rotation_euler, o.scale); return world(o.parent) @ o.matrix_parent_inverse @ m if o.parent else m


def nodes(path):
    'names and places straight from the GLB'
    f = open(path, 'rb'); f.seek(12); n = int.from_bytes(f.read(4), 'little'); f.read(4); J = json.loads(f.read(n)); N = J['nodes']; par = {c: i for i, q in enumerate(N) for c in q.get('children', [])}

    def gw(i): q = N[i]; r = q.get('rotation', (0, 0, 0, 1)); m = Matrix.LocRotScale(V(q.get('translation', (0, 0, 0))), Quaternion((r[3], *r[:3])), V(q.get('scale', (1, 1, 1)))); return gw(par[i]) @ m if i in par else m
    return J, {q['name']: gw(i) for i, q in enumerate(N)}


def ang(p, q): k = 1 if sum(a * b for a, b in zip(p, q)) > 0 else -1; return degrees(4 * asin(min(1, sqrt(sum((a - k * b) ** 2 for a, b in zip(p, q))) / 2)))


if K in ('full', 'lod1', 'lod2'):
    F = '/shirt-tower' + ('' if K == 'full' else '-' + K)

    def look(tag):
        O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}; check(set(O) == set(names), f'{tag}: {len(O)} parts match the table {set(names) ^ set(O) or ""}'); tr = {m: sum(sum(len(p.vertices) - 2 for p in O[n].data.polygons) for n in visible(*m)) for m in MIX}; m = max(tr, key=tr.get)
        if K == 'full': check(tr[0, 0] <= 50000 and tr[m] <= 75000, f'{tag}: base {tr[0, 0]}, heaviest mix {m} {tr[m]} triangles')
        else: print('    ', tag, 'base', tr[0, 0], 'heaviest', m, tr[m])
        check(all(o.data.uv_layers for o in O.values()), tag + ': every part has UVs'); mt = {s.material.name.split('.')[0] for o in O.values() for s in o.material_slots}; check(mt <= {'M_Topps_Paint', 'M_Topps_Glow', 'M_Topps_Glass', 'M_Topps_Beam'}, f'{tag}: materials {sorted(mt)}')
        im = [i for i in bpy.data.images if i.name.startswith('Topps_') or tag == 'glb' and i.size[0]]; check({tuple(i.size) for i in im} == TPIC, f'{tag}: pictures {sorted(tuple(i.size) for i in im)}'); return O, im
    bpy.ops.wm.open_mainfile(filepath=D + F + '.blend'); O, im = look('blend'); check(all(bool(i.packed_file) == (K == 'full') for i in im), 'pictures ' + ('packed' if K == 'full' else 'shared')); A = {n: world(o) for n, o in O.items()}
    check({n for n, o in O.items() if not o.hide_render} == set(visible(0, 0)), 'opens on the base tower'); low = min((A[n] @ v.co).z for n in visible(0, 0) for v in O[n].data.vertices); check(abs(low) < (.05 if K == 'full' else .12), f'stands on the ground ({low:.3f})')
    if K == 'full':
        check({a.name for a in bpy.data.actions} == set(moves.CLIPS), f'{len(bpy.data.actions)} moves in the file'); check(all(t.mute for o in O.values() if o.animation_data for t in o.animation_data.nla_tracks), 'moves are muted, so he opens in his normal pose'); box = {}
        for n, o in O.items():
            p = [A[n] @ v.co for v in o.data.vertices]; l = [q for q in p if q.z < 3] or [V()]; box[n] = (max(q.z for q in p), max(max(abs(q.x), abs(q.y)) for q in p), max(max(abs(q.x), abs(q.y)) for q in l))
        S = {m: [round(max(box[n][i] for n in visible(*m)), 2) for i in range(3)] for m in MIX}
        for m in [(i, 0) for i in range(7)] + [(0, i) for i in range(1, 7)] + [(6, 2), (2, 6)]: print(f'     SIZE {m} height {S[m][0]}, reaches {S[m][1]} m from the middle, {S[m][2]} m below 3 m')
        check(max(v[0] for v in S.values()) <= 25.6, 'never higher than 25.6 m'); check(max(v[1] for v in S.values()) <= 9.65, f'never wider than {max(v[1] for v in S.values())} m from the middle')
    J, G = nodes(D + F + '.glb'); C = Matrix.Rotation(pi / 2, 4, 'X'); off = [n for n in A if (C @ G[n].translation - A[n].translation).length > .003]; check(not off, f'pivots are the same in the GLB {off[:4] or ""}')
    if K == 'full': check({a['name'] for a in J['animations']} == set(moves.CLIPS), 'the GLB has all moves')
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=D + F + '.glb'); look('glb')
if K == 'shirts':
    import shirts
    bpy.ops.wm.open_mainfile(filepath=D + '/team-shirts.blend'); want = {f'Team_Shirt_{n}_LOD{l}' for n in shirts.ENEMIES for l in range(3)} | {f'Captain_Set_{n}' for n in shirts.CREW} | {'Shirt_Shrunk', 'Shirt_Boss'}

    def look(tag):
        O = {o.name: o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith('Ico')}; check(set(O) == want, f'{tag}: {len(O)} pieces {set(O) ^ want or ""}'); arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']; check(len(arms) == 6, f'{tag}: 6 skeletons {[(a.name, len(a.data.bones)) for a in arms]}'); loose = []
        for n, o in O.items():
            if o.vertex_groups:
                b = {x.name for x in next(m.object for m in o.modifiers if m.type == 'ARMATURE').data.bones}; check({g.name for g in o.vertex_groups} <= b, n + ' only uses bones that exist') if not {g.name for g in o.vertex_groups} <= b else 0
                loose += [n for v in o.data.vertices if abs(sum(g.weight for g in v.groups) - 1) > .01 or len(v.groups) > 4][:1]
        check(not loose, f'{tag}: every point hangs on 1 to 4 bones {loose or ""}')
    look('blend'); check(len(bpy.data.actions) == 10, f'{len(bpy.data.actions)} moves'); J, _ = nodes(D + '/team-shirts.glb'); print('     glb moves', sorted(a['name'] for a in J['animations'])); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=D + '/team-shirts.glb'); look('glb')
if K == 'moves':                                   # does anything jump, do the loops close, does everything start and end like Idle
    M = json.load(open(D + '/moves.json')); C = M['clips']
    for c, v in C.items():
        W = []
        for n, e in v['parts'].items():
            a = [ang(x, y) for x, y in zip(e['rot'], e['rot'][1:])]
            if a: i = a.index(max(a)); W.append((round(a[i]), n, round(i / v['fps'], 2)))
            if v['loop'] and n not in ('T3_Drum', 'S6_Rotor', 'S6_TailRotor', 'S4_FX_Fuse'): g = (ang(e['rot'][0], e['rot'][-1]), dist(e['loc'][0], e['loc'][-1])); check(g[0] < 1.5 and g[1] < .03, f'{c} {n} loop open {g}') if g[0] >= 1.5 or g[1] >= .03 else 0
        W = sorted((w for w in W if 'Rotor' not in w[1] and w[1] != 'TT_Coil'), reverse=True); check(W[0][0] < 150, f'{c}: fastest turn per step {W[:3]}')
    first = {}
    for c in ('Fire', 'Goal', 'Sign', 'KnockedOut', 'Revive', 'Idle', 'Wave'):
        for w, i in (('start', 0), ('end', -1)):
            if (c, w) in (('KnockedOut', 'end'), ('Revive', 'start')): continue
            g = max((ang(C[c]['parts'][n]['rot'][i], C['Idle']['parts'][n]['rot'][0]), n) for n in C[c]['parts'] if n in C['Idle']['parts'] and 'Rotor' not in n and n not in ('T3_Drum', 'S4_FX_Fuse')); print(f'     {c} {w} to Idle: {g[0]:.0f} degrees at most ({g[1]})')
    g = max((ang(C['KnockedOut']['parts'][n]['rot'][-1], C['Revive']['parts'][n]['rot'][0]), n) for n in C['Revive']['parts'] if n in C['KnockedOut']['parts']); check(g[0] < 12, f'Revive starts where KnockedOut ends ({g[0]:.0f} degrees, {g[1]})')
if K == 'touch':                                   # do new parts of one path run through new parts of the other
    from stage import model
    from mathutils.bvhtree import BVHTree
    g = model(); P, W = g['P'], g['WM']; T = {n: BVHTree.FromPolygons([W[n] @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]) for n, o in P.items()}; seen = set()
    for m in MIX:
        v = visible(*m)
        for a in v:
            for b in v:
                if a[0] == 'T' and a[1] != 'T' and b[0] == 'S' and (a, b) not in seen:
                    seen.add((a, b)); c = len(T[a].overlap(T[b]))
                    if c: print(f'     TOUCH {a} and {b}: {c} faces, first at {m}')
    print('     pairs checked', len(seen))
print('ALL GOOD' if not bad else f'{bad} PROBLEMS', K); sys.exit(bool(bad))
