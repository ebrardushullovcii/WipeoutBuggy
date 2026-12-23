"""Opens the finished files again and compares them with parts.json.   python verify.py blend|glb|lod1|lod2|collision|extras|moves"""
import bpy, sys, os, json
from math import hypot
from mathutils import Matrix, Quaternion, Vector as V
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); what = sys.argv[-1]; J = json.load(open(D + '/parts.json')); P = J['parts']; bad = 0
def check(ok, t):
    global bad; bad += not ok; print('OUT', 'ok  ' if ok else 'FAIL', what, t)
if what in ('blend', 'moves'): bpy.ops.wm.open_mainfile(filepath=D + '/speaker-tower.blend'); ext = ''
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); ext = {'lod1': '_LOD1', 'lod2': '_LOD2'}.get(what, '')
    for f in ({'glb': ['speaker-tower'], 'extras': ['speaker-cassette', 'speaker-sweatband', 'speaker-sweat']}.get(what) or ['speaker-tower-' + what]): bpy.ops.import_scene.gltf(filepath=D + '/' + f + '.glb')
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}; T = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
def world(o):
    r = o.rotation_quaternion if o.rotation_mode == 'QUATERNION' else o.rotation_euler.to_quaternion(); m = Matrix.LocRotScale(o.location, r, o.scale); return world(o.parent) @ o.matrix_parent_inverse @ m if o.parent else m
if what == 'collision':
    import bmesh
    check(set(J['collision']) <= set(O), 'all %d shapes are there' % len(J['collision']))
    for n in J['collision']: b = bmesh.new(); b.from_mesh(O[n].data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4); check(not sum(len(e.link_faces) != 2 for e in b.edges), n + ': closed, %d triangles' % T(O[n])); b.free()
elif what == 'extras':
    for n, x in J['extras'].items():
        for i, t in enumerate(('', '_LOD1', '_LOD2')): o = O.get(n + t); check(o and abs(T(o) - x['triangles'][i]) <= max(2, .03 * x['triangles'][i]) and (world(o).translation.length < 1e-3 or x['parent']), n + t + (': %d triangles, %.2f x %.2f x %.2f m' % (T(o), *o.dimensions) if o else ' missing'))
elif what == 'moves':                                       # every move in every mix: how high, how far from the middle, and does the last key match the first in a loop
    M = json.load(open(D + '/moves.json')); L = {n: Matrix.LocRotScale(V(p['position']), Quaternion(p['rotation_wxyz']), V((1, 1, 1)) * (.001 if p.get('starts_hidden') else 1)) for n, p in P.items()}; BOX = {n: [v.co.copy() for v in list(O[n].data.vertices)[::9]] for n in P}; top = {}; far = {}
    def at(k, t):
        if t <= k[0][0]: return k[0][1:]
        for a, b in zip(k, k[1:]):
            if a[0] <= t <= b[0]: q = (t - a[0]) / (b[0] - a[0] or 1); return [x + (y - x) * q for x, y in zip(a[1:], b[1:])]
        return k[-1][1:]
    for name, m in M['moves'].items():
        unknown = [n for n in m['parts'] if n not in P]; check(not unknown, name + ': only parts that exist ' + str(unknown[:3]))
        if m.get('loop'): jump = [n for n, c in m['parts'].items() for k in c.values() if max(abs(x - y) for x, y in zip(k[0][1:], k[-1][1:])) > .02 and not ('Reel' in n or 'Pencil' in n)]; check(not jump, name + ': the end fits the start ' + str(jump[:4]))
        for mix, vis in J['visible'].items():
            a, b = map(int, mix.split(',')); up = J['raised']['metres'] if a >= J['raised']['from_big_talk'] else 0
            if (a, b) not in ((0, 0), (3, 0), (5, 0), (6, 2), (0, 3), (0, 4), (2, 6)) or (name == 'keynote') != (a == 6 and name == 'keynote') or (name == 'on_air' and b < 6): continue
            for t in [m['seconds'] * i / 10 for i in range(11)]:
                W = {}
                def w(n):
                    if n in W: return W[n]
                    c = m['parts'].get(n, {}); l, q, s = V(P[n]['position']), Quaternion(P[n]['rotation_wxyz']), V((1, 1, 1)) * (.001 if P[n].get('starts_hidden') else 1)
                    if 'position' in c: l = V(at(c['position'], t))
                    if 'rotation_wxyz' in c: q = Quaternion(at(c['rotation_wxyz'], t)).normalized()
                    if 'scale' in c: s = V(at(c['scale'], t))
                    if n in J['raised']['parts']: l = l + V((0, 0, up))
                    x = Matrix.LocRotScale(l, q, s); W[n] = w(P[n]['parent']) @ x if P[n]['parent'] else x; return W[n]
                for n in vis:
                    if P[n].get('starts_hidden') and w(n).to_scale().x < .01: continue
                    for c in BOX[n]:
                        p = w(n) @ c; h = hypot(p.x, p.y)
                        if p.z > top.get(mix, (0,))[0]: top[mix] = (p.z, n, name)
                        if h > far.get(mix, (0,))[0]: far[mix] = (h, n, name)
    for mix in top: print('OUT      mix %s: %.1f m high (%s in %s), %.1f m from the middle (%s in %s)' % (mix, *top[mix], *far[mix]))
    check(max(q[0] for q in top.values()) < 26.5, 'never higher than 26.5 m'); check(max(q[0] for q in far.values()) < 11, 'never further than 11 m from the middle, hands included')
else:
    miss = [n for n in P if n + ext not in O]; check(not miss, '%d parts %s' % (len(P), miss[:4]))
    off = [n for n, p in P.items() if (world(O[n + ext]).translation - V(p['pivot_on_the_tower'])).length > .003]; check(not off, 'pivots match ' + str(off[:5]))
    check(all((O[n + ext].parent.name if O[n + ext].parent else None) == (p['parent'] + ext if p['parent'] else None) for n, p in P.items()), 'parents match'); k = {'': 0, '_LOD1': 1, '_LOD2': 2}[ext]; mx = 0
    shown = lambda v: [n for n in v if not P[n].get('starts_hidden') and (n not in J['sheets'] or n == J['sheets'][0])]
    for m, v in J['visible'].items():
        t = sum(T(O[n + ext]) for n in shown(v)); mx = max(mx, t)
        if abs(t - J['triangles'][m][k]) > .02 * t: check(False, 'triangles of ' + m)          # importing drops triangles that shrank to nothing
    b = sum(T(O[n + ext]) for n in shown(J['visible']['0,0'])); check(b <= [50500, 22000, 9500][k] and mx <= [90000, 40000, 16000][k], 'base %d, heaviest mix %d triangles' % (b, mx))
    im = [i for i in bpy.data.images if i.size[0]]; check(len(im) == 2 and all(i.packed_file for i in im), 'textures packed: ' + ', '.join('%s %d' % (i.name, i.size[0]) for i in im)); check(all(max(abs(c - 1) for c in o.scale) < 1e-4 for o in O.values()), 'every scale is 1')
print('OUT', what, 'ALL GOOD' if not bad else '%d PROBLEMS' % bad); sys.exit(bad > 0)
