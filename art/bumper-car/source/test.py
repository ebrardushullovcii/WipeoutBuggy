"""Contact tests on the real triangles. Each one is short and runs on its own.
test.py wheels|ring|pole|drivers|garage|glb [raw]     drivers: names with commas after it.  garage: tank state 0, 1 or 2 after it.  raw: work/raw.blend instead of bumper-car.blend"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; raw = 'raw' in a; a = [q for q in a if q != 'raw'] + ['']; what, part = a[:2]; fail = 0
if what == 'glb': reset(); bpy.ops.import_scene.gltf(filepath=ROOT + '/work/export/bumper-car.glb')
else: bpy.ops.wm.open_mainfile(filepath=ROOT + ('/work/raw.blend' if raw else '/bumper-car.blend'))
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH' and 'LOD' not in o.name}; F_ = {n: [p.vertices[:] for p in o.data.polygons] for n, o in O.items()}


def points(n):
    """Where every point is now, with the ring in its shape."""
    o = O[n]; ks = o.data.shape_keys; co = [v.co.copy() for v in o.data.vertices]
    if ks:
        for k in ks.key_blocks[1:]:
            if k.value: co = [c + (q.co - b.co) * k.value for c, q, b in zip(co, k.data, ks.key_blocks[0].data)]
    return [o.matrix_world @ c for c in co]


bvh = lambda n: BVHTree.FromPolygons(points(n), F_[n])


def where(t, prs): c = sum((t.find_nearest(t_)[0] for t_ in prs), V()) / len(prs); return tuple(round(q, 2) for q in c)


def spot(n, prs): p = points(n); return tuple(round(q, 2) for q in sum((p[F_[n][i][0]] for i in prs), V()) / len(prs))


if what == 'wheels':
    still = {n: bvh(n) for n in ('Body', 'Cockpit')}; count = 0; hits = {}
    for k in (None, *SHAPES): pose(O, ring={k: 1} if k else {}); still['Ring ' + (k or 'at rest')] = bvh('Ring')
    for up in (-DN, 0, UP / 2, UP):
        for st in (-1, -.5, 0, .5, 1):
            for sp in (0, 9):
                pose(O, (up,) * 4, st * LOCK, sp); count += 1
                for n in [n for n in O if n.startswith(('Wheel', 'Caliper'))]:
                    t = bvh(n)
                    for k, q in still.items():
                        c = t.overlap(q)
                        if c: hits.setdefault((n, k), []).append((up, st, len(c), spot(n, [i for i, _ in c])))
    print('RESULT', count, 'positions of all four wheels, with the ring in', len(SHAPES) + 1, 'shapes'); [print('RESULT HIT', k, len(v), v[0], v[-1]) for k, v in hits.items()]; fail = len(hits)
if what == 'ring':
    pose(O); rest = points('Ring'); zb = min(p.z for p in rest); print('RESULT at rest: %.3f m above the ground, %.2f x %.2f m' % (zb, 2 * max(p.x for p in rest), 2 * max(p.y for p in rest)))
    for k in SHAPES:
        pose(O, ring={k: 1}); p = points('Ring'); mv = max((q - r).length for q, r in zip(p, rest)); turned_ = 0
        for f in F_['Ring']:
            n0 = (rest[f[1]] - rest[f[0]]).cross(rest[f[2]] - rest[f[0]]); n1 = (p[f[1]] - p[f[0]]).cross(p[f[2]] - p[f[0]]); turned_ += n0.dot(n1) < 0
        print('RESULT %-13s x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f, moves up to %.2f m, faces turned over %d' % (k, min(q.x for q in p), max(q.x for q in p), min(q.y for q in p), max(q.y for q in p), min(q.z for q in p), max(q.z for q in p), mv, turned_)); fail += turned_ > 0 or min(q.z for q in p) < .24
if what == 'pole':
    still = {n: bvh(n) for n in ('Body', 'Cockpit')}; hits = {}; count = 0
    for w in range(0, 360, 30):
        for b in (6, 12):
            for sw in (-40, 40):
                pose(O, pole=(w, b), bell=(w, sw)); count += 1; me = {n: bvh(n) for n in ('Pole', 'PoleTop', 'Canopy', 'Bell')}
                for n, t in me.items():
                    for k, q in [*still.items(), *me.items()]:
                        if n == k or {n, k} in ({'Pole', 'Canopy'}, {'Pole', 'PoleTop'}, {'Canopy', 'Bell'}): continue
                        c = t.overlap(q); P_ = points(n) if c else 0; c = [i for i, _ in c if (P_[F_[n][i][0]] - POLE).length > .24]          # its own socket doesn't count
                        if c: hits.setdefault((n, k), []).append((w, b, sw, len(c), spot(n, c)))
    print('RESULT', count, 'positions'); [print('RESULT HIT', k, len(v), v[0], v[-1]) for k, v in hits.items()]; fail = len(hits)
if what == 'drivers':
    # wings and claws count as hands. The pole is tested bent all the way towards the driver, the ring swollen
    HAND = ('hand', 'thumb', 'index', 'shape_tip', 'shape_primaries', 'nipper', 'crusher', 'fit_palm'); pose(O); still = ('Body', 'Cockpit', 'Ring', 'Pole', 'PoleTop', 'Canopy', 'Bell'); car = {n: bvh(n) for n in still}; pose(O, pole=(205, 12), bell=(205, 35), ring={'Puffed': 1}); car.update({n + ' (bent, swollen)': bvh(n) for n in still[2:]})
    for d in part.split(','):
        with bpy.data.libraries.load(ART + '/drivers/%s/%s.blend' % (d, d)) as (x, y): y.objects = x.objects; y.actions = [n for n in x.actions if 'Seated' in n or n.endswith('Drive')]
        for o in y.objects: bpy.context.scene.collection.objects.link(o)
        rig = next(o for o in y.objects if o.type == 'ARMATURE'); sk = next(o for o in y.objects if o.type == 'MESH' and o.find_armature() == rig); rig.animation_data.use_nla = False; rig.location = C
        f_ = [p.vertices[:] for p in sk.data.polygons]; bone = [sk.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name for v in sk.data.vertices]; bad, frames, nohand = {}, 0, 0
        for act in y.actions:
            rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]
            for f in range(1, int(act.frame_range[1]) + 1):
                bpy.context.scene.frame_set(f); e = sk.evaluated_get(bpy.context.evaluated_depsgraph_get()); w = [e.matrix_world @ v.co for v in e.data.vertices]; t = BVHTree.FromPolygons(w, f_); hands = set(); frames += 1
                for n, c in car.items():
                    for i, j in t.overlap(c):
                        b = {bone[v] for v in f_[i]}
                        if n == 'Cockpit' and all(q.startswith(HAND) for q in b): hands |= {q[-1] for q in b}
                        else: bad.setdefault((n, sorted(b)[0], tuple(round(q, 1) for q in w[f_[i][0]])), set()).add(f)
                nohand += hands != {'L', 'R'}
        print('RESULT', d, frames, 'frames, without both hands on the wheel:', nohand, '| contacts:', {k: len(v) for k, v in bad.items()} or 'none', flush=True); fail += len(bad) + nohand
        for o in y.objects: bpy.data.objects.remove(o)
if what == 'glb':
    # the exported file against the .blend: every part, its shape, its place, and the ring's shapes
    G = dict(O); ob = {o.name: o for o in bpy.context.scene.objects}; R_ = {n: points(n) for n in G}; names = {n: [k.name for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else [] for n, o in G.items()}; tris = {n: tri_count(o) for n, o in G.items()}; have = set(ob); worst = 0
    bpy.ops.wm.open_mainfile(filepath=ROOT + '/bumper-car.blend'); O = {o.name: o for o in bpy.data.objects if o.type == 'MESH' and 'LOD' not in o.name}; F_ = {n: [p.vertices[:] for p in o.data.polygons] for n, o in O.items()}
    for n, o in O.items():
        if n not in have: print('RESULT missing', n); fail += 1; continue
        e = lambda vs: [(min(v[i] for v in vs), max(v[i] for v in vs)) for i in range(3)]; worst = max(worst, *[abs(s - t) for u, w in zip(e(R_[n]), e(points(n))) for s, t in zip(u, w)]); fail += abs(tris[n] - tri_count(o)) > 20
    miss = [o.name for o in bpy.data.objects if o.type == 'EMPTY' and o.name not in have]; keys = names['Ring'][1:] or names['Ring']; print('RESULT', len(O), 'parts, largest difference %.5f m, empties missing %s, ring shapes %s' % (worst, miss, keys)); fail += worst > .001 or len(miss) > 0 or not set(SHAPES) <= set(keys)
if what == 'garage':
    # first the clear way of 4.5 x 3.2 m, then the real tank with its doors open: the bare car, and the car with the widest set of weapons
    pose(O); use = [n for n in O if not n.startswith('Rack_')]; pts = [p for n in use for p in points(n)]; lo, hi = [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]; w = max(abs(lo[0]), hi[0])
    print('RESULT car', [(round(p, 2), round(q, 2)) for p, q in zip(lo, hi)], '| in 4.5 x 3.2: %.2f m free on each side, %.2f m above' % (2.25 - w, 3.2 - hi[2])); fail += w > 2.05 or hi[2] > 3.1
    tv, tf = [], []
    for n in use: k = len(tv); q = points(n); tv += q; tf += [[k + i for i in f] for f in F_[n] if max(q[i].z for i in f) > .13]
    P_ = json.load(open(ROOT + '/places.json'))['parts']; LOAD = {}
    import numpy as np
    for n, q in P_.items():
        z = np.load(ART + '/car-places/work/part_%s.npz' % n); v = z['v'].astype(float) * .62; r = q['places']
        for i, p in enumerate(r): LOAD[n, i] = v @ np.array(RT(radians(p['turn_z']), 3, 'Z')).T + np.array(p['at'])
    wide = max(LOAD, key=lambda k: abs(LOAD[k][:, 0]).max()); high = max(LOAD, key=lambda k: LOAD[k][:, 2].max()); print('RESULT widest weapon', wide, '%.2f m from the middle' % abs(LOAD[wide][:, 0]).max(), '| highest', high, '%.2f m' % LOAD[high][:, 2].max())
    W_ = lambda o: (W_(o.parent) @ o.matrix_parent_inverse if o.parent else Matrix()) @ o.matrix_basis
    with bpy.data.libraries.load(ART + '/water-tank/water-tank.blend') as (x, y): y.objects = x.objects
    v, f = [], []
    for o in y.objects:
        if not (o and o.type == 'MESH' and o.name.startswith('HT_')) or part not in o.name.split('_')[1]: continue
        M = W_(o); Q = [M @ p.co for p in o.data.vertices]; b = len(v); v += Q
        for p in o.data.polygons:
            c = [Q[i] for i in p.vertices]
            if min(abs(q.y) for q in c) < 24 and min(abs(q.x) for q in c) < 9 and max(q.z for q in c) > .12 and min(q.z for q in c) < 9: f.append([b + i for i in p.vertices])
    B = BVHTree.FromPolygons(v, f)
    def hit(dx, turn, tv, tf): return any(B.overlap(BVHTree.FromPolygons([T(V((dx, y, 0))) @ RT(pi + radians(turn), 4, 'Z') @ p for p in tv], tf)) for y in range(-22, 23, 2))
    # with weapons: a box around everything that can ever stand on the car, all at once
    top_ = max(LOAD[k][:, 2].max() for k in LOAD); ex = [max(abs(LOAD[k][:, i]).max() for k in LOAD if k[0] not in ('SawFish', 'TsunamiFlippers', 'WaveTaps')) for i in (0, 1)]; print('RESULT box around all weapons that stand still: %.2f x %.2f x %.2f m' % (2 * ex[0], 2 * ex[1], top_)); bv = [V((sx * ex[0], sy * ex[1], z)) for z in (.3, top_) for sx in (-1, 1) for sy in (-1, 1)]; bf = [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]
    for dx, turn in ((0, 0), (-1, 0), (1, 0), (0, -10), (0, 10)): h = hit(dx, turn, tv, tf); fail += h; print('RESULT real tank, state', part, 'offset %+d m, %+d degrees:' % (dx, turn), 'BLOCKED' if h else 'clear', flush=True)
    for dx, turn in ((0, 0), (-.5, 0), (.5, 0)): h = hit(dx, turn, bv, bf); fail += h; print('RESULT with that box, offset %+.1f m:' % dx, 'BLOCKED' if h else 'clear', flush=True)
print('RESULT', what, part, 'PASSED' if not fail else 'FAILED')
