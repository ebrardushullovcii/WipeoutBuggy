"""Contact tests on the real triangles. Every test is short and can run on its own, so several can wait in the line side by side.
test.py wheels|crane|drivers|garage|glb <truck file> [part]      wheels: part F or R.  drivers: names with commas.  crane: none  garage: tank state 0, 1 or 2"""
import sys, os, pickle; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import *
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; what, path, part = (a + ['', ''])[:3]; reset(); O = truck(path or 'tow-truck.glb'); G = raw(O); fail = 0
bvh = lambda n: BVHTree.FromPolygons([O[n].matrix_world @ p for p in G[n][0]], G[n][1])


def where(n, prs): v, f = G[n]; c = sum((O[n].matrix_world @ v[f[i][0]] for i, _ in prs), V()) / len(prs); return tuple(round(q, 2) for q in c)


if what == 'wheels':
    still = {n: bvh(n) for n in ('Body', 'Cockpit', 'Tag', 'Tongue')}; hits, count = {}, 0; mid = (-DN / 2, UP / 2)
    for e in (part or 'FR'):
        for l, r in ((-DN, -DN), (mid[0],) * 2, (0, 0), (mid[1],) * 2, (UP, UP), (-DN, UP), (UP, -DN)):
            for st in ((-1, -.5, 0, .5, 1) if e == 'F' else (0,)):
                for sp in (0, 9):
                    pose(O, (l, r, l, r), st * LOCK, sp); count += 1; mine = {n: bvh(n) for n in O if n.split('_')[-1] in (e, e + 'L', e + 'R')}
                    for n, t in mine.items():
                        if n.startswith(('Wheel', 'Axle', 'Caliper')):
                            for k, q in still.items():
                                c = t.overlap(q)
                                if c: hits.setdefault((n, k), []).append((l, r, st, len(c), where(n, c)))
                        if n.startswith('Wheel'):
                            for k, q in mine.items():
                                if k.startswith(('Spring', 'Shock', 'Link', 'Axle', 'Shaft')):
                                    c = t.overlap(q)
                                    if c: hits.setdefault((n, k), []).append((l, r, st, len(c), where(n, c)))
    print('RESULT', count, 'positions'); [print('RESULT HIT', k, len(v), v[0], v[-1]) for k, v in hits.items()]; fail = len(hits)
if what == 'crane':
    still = {n: bvh(n) for n in ('Body', 'Cockpit')}; hits = {}; count = 0
    for sw in (-15, 0, 15):
        for bo in (-4, 0, 6):
            for si in (-15, 0, 15):
                for ba in ((-3, 0, 35) if sw == si == 0 else (0, 10, 35)):          # turned or swinging sideways, it never swings forward
                    pose(O, slew=sw, boom=bo, swing=(si, ba), curl=(si * .3, ba * .3)); count += 1
                    for n in ('Boom', 'Winch', 'Hang_1', 'Hang_2', 'Hook', 'Shorts'):
                        for k, q in still.items():
                            c = bvh(n).overlap(q)
                            if c: hits.setdefault((n, k), []).append((sw, bo, si, ba, len(c), where(n, c)))
    for i in range(41):
        pose(O, **hammer(i / 40)); count += 1
        for n in ('Boom', 'Winch', 'Hang_1', 'Hang_2', 'Hook', 'Shorts', 'Ear_L', 'Ear_R'):
            for k, q in still.items():
                c = bvh(n).overlap(q)
                if n.startswith('Ear'): h = V((EAR.x * (1 if n[-1] == 'R' else -1), EAR.y, EAR.z)); c = [(i_, j_) for i_, j_ in c if min((O[n].matrix_world @ G[n][0][v_] - h).length for v_ in G[n][1][i_]) > .09]          # its own hinge doesn't count
                if c: hits.setdefault((n, k, 'hammer throw'), []).append((i / 40, len(c), where(n, c)))
    print('RESULT', count, 'positions'); [print('RESULT HIT', k, len(v), v[0], v[-1]) for k, v in hits.items()]; fail = len(hits)
if what == 'drivers':
    # wings and claws count as hands
    HAND = ('hand', 'thumb', 'index', 'shape_tip', 'shape_primaries', 'nipper', 'crusher', 'fit_palm'); car = {n: bvh(n) for n in O}
    for d in part.split(','):
        with bpy.data.libraries.load(ART + '/drivers/%s/%s.blend' % (d, d)) as (x, y): y.objects = x.objects; y.actions = [n for n in x.actions if 'Seated' in n or n.endswith('Drive')]
        for o in y.objects: bpy.context.scene.collection.objects.link(o)
        rig = next(o for o in y.objects if o.type == 'ARMATURE'); sk = next(o for o in y.objects if o.type == 'MESH' and o.find_armature() == rig); rig.animation_data.use_nla = False; rig.location = C
        F_ = [p.vertices[:] for p in sk.data.polygons]; bone = [sk.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name for v in sk.data.vertices]; bad, frames, nohand = {}, 0, 0
        for act in y.actions:
            rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]
            for f in range(1, int(act.frame_range[1]) + 1):
                bpy.context.scene.frame_set(f); e = sk.evaluated_get(bpy.context.evaluated_depsgraph_get()); t = BVHTree.FromPolygons([e.matrix_world @ v.co for v in e.data.vertices], F_); hands = set(); frames += 1
                for n, c in car.items():
                    for i, j in t.overlap(c):
                        b = {bone[v] for v in F_[i]}
                        if n == 'Cockpit' and all(q.startswith(HAND) for q in b): hands |= {q[-1] for q in b}
                        else: bad.setdefault((n, sorted(b)[0], where(n, [(j, 0)])), set()).add(f)
                nohand += hands != {'L', 'R'}
        print('RESULT', d, frames, 'frames, without both hands on the wheel:', nohand, '| contacts:', {k: len(v) for k, v in bad.items()} or 'none', flush=True); fail += len(bad) + nohand
        for o in y.objects: bpy.data.objects.remove(o)
if what == 'glb':
    # the exported file against the .blend: every part, its shape, its place, and the empties the game reads
    ob = {o.name: o for o in bpy.context.scene.objects}
    with bpy.data.libraries.load(os.path.join(ROOT, 'tow-truck.blend')) as (x, y): y.objects = x.objects
    B = {o.name.split('.')[0]: o for o in y.objects}; worst = 0
    for o in y.objects: bpy.context.scene.collection.objects.link(o) if o.name not in bpy.context.scene.objects else None
    bpy.context.view_layer.update()
    for n, o in B.items():
        if n not in ob: print('RESULT missing', n); fail += 1; continue
        if o.type != 'MESH': continue
        e = lambda k, vs: [(min(v[i] for v in vs), max(v[i] for v in vs)) for i in range(3)]; p, r = e(0, G[n][0]), e(1, [v.co for v in o.data.vertices]); worst = max(worst, *[abs(s - t) for u, w in zip(p, r) for s, t in zip(u, w)]); a_, b_ = tri_count(O[n]), tri_count(o)
        if a_ != b_: print('RESULT triangles differ', n, a_, b_); fail += abs(a_ - b_) > 20
    print('RESULT', len(B), 'names,', sum(tri_count(o) for o in O.values()), 'triangles, materials', sorted({m.name for o in O.values() for m in o.data.materials}), 'largest difference %.5f m' % worst); fail += worst > .001
if what == 'garage':
    # part: tank state 0, 1 or 2. First the clear way of 4.5 x 3.2 m, then the real tank with its doors open
    pts = [O[n].matrix_world @ v for n in O for v in G[n][0]]; lo, hi = [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]; w = max(abs(lo[0]), hi[0])
    crook = max((d for d in range(0, 40) if max(abs(p.x * cos(radians(s * d)) - p.y * sin(radians(s * d))) for p in pts for s in (-1, 1)) < 2.25), default=-1)
    print('RESULT truck', [(round(p, 2), round(q, 2)) for p, q in zip(lo, hi)], '| in 4.5 x 3.2: %.2f m free on each side, %.2f m above, up to %d degrees crooked' % (2.25 - w, 3.2 - hi[2], crook)); fail += w > 2.05 or hi[2] > 3.1 or crook < 3
    W_ = lambda o: (W_(o.parent) @ o.matrix_parent_inverse if o.parent else Matrix()) @ o.matrix_basis; tv, tf = [], []
    for n in O: k = len(tv); P3 = [O[n].matrix_world @ v for v in G[n][0]]; tv += P3; tf += [[k + i for i in f] for f in G[n][1] if max(P3[i].z for i in f) > .13]
    with bpy.data.libraries.load(ART + '/water-tank/water-tank.blend') as (x, y): y.objects = x.objects
    v, f = [], []
    for o in y.objects:
        if not (o and o.type == 'MESH' and o.name.startswith('HT_')) or part not in o.name.split('_')[1]: continue
        M = W_(o); Q = [M @ p.co for p in o.data.vertices]; b = len(v); v += Q
        for p in o.data.polygons:
            c = [Q[i] for i in p.vertices]
            if min(abs(q.y) for q in c) < 24 and min(abs(q.x) for q in c) < 9 and max(q.z for q in c) > .12 and min(q.z for q in c) < 9: f.append([b + i for i in p.vertices])
    B = BVHTree.FromPolygons(v, f)
    def hit(dx, turn): return any(B.overlap(BVHTree.FromPolygons([T(V((dx, y, 0))) @ RT(pi + radians(turn), 4, 'Z') @ p for p in tv], tf)) for y in range(-22, 23, 2))
    for dx, turn in ((0, 0), (-1, 0), (1, 0), (0, -10), (0, 10)):
        h = hit(dx, turn); fail += h; print('RESULT real tank, state', part, 'offset %+d m, %+d degrees:' % (dx, turn), 'BLOCKED' if h else 'clear', flush=True)
print('RESULT', what, part, 'PASSED' if not fail else 'FAILED')
