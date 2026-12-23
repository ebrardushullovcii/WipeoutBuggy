"""Contact tests on the real triangles: python test.py wheels|drivers|garage|parts [lawnmower.glb or .blend] [driver, or tank state]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
from mathutils.bvhtree import BVHTree
from itertools import product
what = ARGS[0]; path = os.path.join(ROOT, ARGS[1] if len(ARGS) > 1 else 'lawnmower.glb'); part = ARGS[2] if len(ARGS) > 2 else ''; reset(); S = bpy.context.scene


def mower(path):
    if path.endswith('.glb'): bpy.ops.import_scene.gltf(filepath=path); obs = [o for o in S.objects if o.type == 'MESH']
    else:
        with bpy.data.libraries.load(path) as (x, y): y.objects = [n for n in x.objects if 'LOD' not in n and not n.startswith(('QL', 'PROJ'))]
        obs = [o for o in y.objects if o and o.type == 'MESH']; [S.collection.objects.link(o) for o in obs]
    O = {o.name.split('.')[0]: o for o in obs if 'LOD' not in o.name}
    for o in O.values(): o.parent = None
    return O


O = mower(path); pose(O); fail = 0; assert len(O) == 17, sorted(O)
def raw(o):
    ks = o.data.shape_keys; f = ks.key_blocks['Full'] if ks else None; a = [v.co.copy() for v in o.data.vertices]; return a, [p.vertices[:] for p in o.data.polygons], [q.co.copy() for q in f.data] if f else a
MESH = {n: raw(o) for n, o in O.items()}
def bvh(n, full=0): v, f, w = MESH[n]; M = O[n].matrix_world; return BVHTree.FromPolygons([M @ p for p in (w if full else v)], f)
def spot(n, prs): v, f, _ = MESH[n]; M = O[n].matrix_world; c = sum((M @ v[f[i][0]] for i, _ in prs), V()) / len(prs); return tuple(round(q, 2) for q in c)


if what == 'wheels':
    still = {n: bvh(n) for n in ('Body', 'Cockpit', 'GrassBag')}; still['GrassBag, full'] = bvh('GrassBag', 1); hits = {}; count = 0
    for d in (0, 1):
        for fl in (0, 90): pose(O, drop=d, flap=fl); still.update({'%s drop %d flap %d' % (n, d, fl): bvh(n) for n in ('Deck', 'ChuteFlap')})
    # the space the blades sweep, flip-flop included
    v, f, _ = MESH['Blades']; far = max(sqrt(p.x ** 2 + p.y ** 2) for p in v); lo, hi = min(p.z for p in v), max(p.z for p in v if sqrt(p.x ** 2 + p.y ** 2) > .2); m = Mesh(); m.lathe((0, 0, 0), Z, [(lo, .1), (lo, far), (hi, far), (hi, .1)], bpy.data.materials.new('x'), 48); o = m.build('sweep')
    for d in (0, .5, 1): still['Blades drop %.1f' % d] = BVHTree.FromPolygons([v_.co + BLADE - Z * DROP * d for v_ in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
    travel = (-DN, 0, UP)
    for l, r, st, sp in product(travel, travel, (-1, -.5, 0, .5, 1), (0, 9, 18)):
        pose(O, (l, r, l, r), st * LOCK, sp); count += 1; mine = {n: bvh(n) for n in O if n.startswith(('Wheel', 'Caliper', 'Axle'))}
        for n, t in mine.items():
            for k, q in still.items():
                c = t.overlap(q)
                if c: hits.setdefault((n, k), []).append((l, r, round(st, 1), len(c), spot(n, c)))
            if n.startswith('Wheel'):
                for k in mine:
                    if k.startswith('Axle') or k.startswith('Caliper') and k[-2:] != n[-2:]:
                        c = t.overlap(mine[k])
                        if c: hits.setdefault((n, k), []).append((l, r, round(st, 1), len(c), spot(n, c)))
    print('RESULT', count, 'positions, blades reach %.3f m from their axis' % far); [print('RESULT HIT', k, len(v), v[:2], v[-1]) for k, v in hits.items()]; fail = len(hits)
if what == 'parts':
    # blades against the deck, the flap through its whole swing, the bag against seat, frame and fenders
    hits = {}; pose(O); body, seat = bvh('Body'), bvh('Cockpit')
    for a in range(0, 360, 15):
        pose(O, blades=a); c = bvh('Blades').overlap(bvh('Deck'))
        if c: hits.setdefault('blades and deck', []).append((a, len(c), spot('Blades', c)))
    for a in range(-5, 101, 5):
        pose(O, flap=a); c = bvh('ChuteFlap').overlap(body)
        if c: hits.setdefault('flap and body', []).append((a, len(c)))
    pose(O)
    for k in (0, 1):
        t = bvh('GrassBag', k)
        for n, q in (('Body', body), ('Cockpit', seat)):
            # the sack sits in its tray and leans on the two rear fenders, nothing else may touch it
            w = [O['GrassBag'].matrix_world @ MESH['GrassBag'][2 if k else 0][MESH['GrassBag'][1][p[0]][0]] for p in t.overlap(q)]; c = [p for p in w if p.z > .80 and not (abs(p.x) > .36 and p.z < 1.06)]
            if c: hits.setdefault('bag %s and %s' % ('full' if k else 'empty', n), []).append((len(c), c[0][:]))
    for a in (-14, 14):
        pose(O, nod=a); c = [p for p in bvh('Gnome').overlap(seat)]
        if c: hits.setdefault('gnome and cockpit', []).append((a, len(c), spot('Gnome', c)))
    [print('RESULT HIT', k, v[:4]) for k, v in hits.items()]; fail = len(hits)
if what == 'drivers':
    car = {n: bvh(n) for n in O}; car['GrassBag, full'] = bvh('GrassBag', 1)
    for d in (part.split(',') if part else sorted(n for n in os.listdir(ART + '/drivers') if os.path.exists(ART + '/drivers/%s/%s.blend' % (n, n)))):
        with bpy.data.libraries.load(ART + '/drivers/%s/%s.blend' % (d, d)) as (x, y): y.objects = x.objects; y.actions = [n for n in x.actions if 'Seated' in n or n.endswith('Drive')]
        for o in y.objects: S.collection.objects.link(o)
        rig = next(o for o in y.objects if o.type == 'ARMATURE'); sk = next(o for o in y.objects if o.type == 'MESH' and o.find_armature() == rig); rig.animation_data.use_nla = False; rig.location = C
        F_ = [p.vertices[:] for p in sk.data.polygons]; bone = [sk.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name for v in sk.data.vertices]; bad = {}; frames = nohand = 0; hi = 0
        for act in y.actions:
            rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]
            for f in range(1, int(act.frame_range[1]) + 1):
                S.frame_set(f); e = sk.evaluated_get(bpy.context.evaluated_depsgraph_get()); M = e.matrix_world; P_ = [M @ v.co for v in e.data.vertices]; t = BVHTree.FromPolygons(P_, F_); hands = set(); frames += 1; hi = max(hi, max(p.z for p in P_))
                for n, c in car.items():
                    for i, j in t.overlap(c):
                        b = {bone[v] for v in F_[i]}
                        if n == 'Cockpit' and all(q.startswith(('hand', 'thumb', 'index', 'shape_tip', 'shape_primaries', 'nipper', 'crusher', 'fit_palm')) for q in b): hands |= {q[-1] for q in b}
                        else: bad.setdefault((n, sorted(b)[0]), set()).add(f)
                nohand += hands != {'L', 'R'}
        print('RESULT', d, frames, 'frames, frames without both hands on the wheel:', nohand, '| highest point %.2f |' % hi, 'contacts:', {k: len(v) for k, v in bad.items()} or 'none', flush=True); fail += len(bad) + nohand
        for o in y.objects: bpy.data.objects.remove(o)
if what == 'garage':
    # through the water tank's real garage, doors open, in three damage states
    W_ = lambda o: (W_(o.parent) @ o.matrix_parent_inverse if o.parent else Matrix()) @ o.matrix_basis; tv, tf = [], []
    for n in O: k = len(tv); q = [O[n].matrix_world @ v for v in MESH[n][2]]; tf += [[k + i for i in f] for f in MESH[n][1] if max(q[i].z for i in f) > .13]; tv += q
    size = [(min(p[i] for p in tv), max(p[i] for p in tv)) for i in range(3)]; print('RESULT mower, bag full: x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % sum(size, ()))
    box = lambda x, y, z: ([V((a, b, c)) for a in x for b in y for c in z], [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]); rigs = {'mower': (tv, tf), 'a box around the mower with weapons on every place': box((-1.55, 1.55), (-2.2, 2.6), (.13, 3.35))}
    with bpy.data.libraries.load(ART + '/water-tank/water-tank.blend') as (x, y): y.objects = [n for n in x.objects]
    H = [o for o in y.objects if o and o.type == 'MESH' and o.name.startswith('HT_')]
    for k in (part or '012'):
        v, f = [], []
        for o in H:
            if k not in o.name.split('_')[1]: continue
            M = W_(o); Q = [M @ p.co for p in o.data.vertices]; b = len(v); v += Q
            for p in o.data.polygons:
                c = [Q[i] for i in p.vertices]
                if min(abs(q.y) for q in c) < 24 and min(abs(q.x) for q in c) < 9 and max(q.z for q in c) > .12 and min(q.z for q in c) < 9: f.append([b + i for i in p.vertices])
        B = BVHTree.FromPolygons(v, f); Ys = [i * .5 for i in range(-44, 45)]
        hit = lambda g, dx, yaw, ys: any(B.overlap(BVHTree.FromPolygons([Matrix.Translation((dx, y, 0)) @ Matrix.Rotation(pi + radians(yaw), 4, 'Z') @ p for p in g[0]], g[1])) for y in ys)
        real = hit(rigs['mower'], 0, 0, Ys[::2]); fail += real; print('RESULT state', k, 'real mesh, centred:', 'BLOCKED' if real else 'clear', flush=True); g = rigs['a box around the mower with weapons on every place']
        slack = next((d - .1 for d in np.arange(0, 3, .1) if hit(g, d, 0, Ys) or hit(g, -d, 0, Ys)), 2.9); fail += slack < .3; print('RESULT   box with weapons: %.1f m to spare on each side' % slack, flush=True)
print('RESULT', what, 'PASSED' if not fail else 'FAILED')
