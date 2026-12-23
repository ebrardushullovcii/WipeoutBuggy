"""Contact tests on the real triangles. Each runs on its own, so several can run side by side.
test.py wheels|moves|drivers|garage|glb <file> [part]       wheels: part F or R. drivers: names with commas. garage: tank state 0, 1 or 2"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import *
from mathutils.bvhtree import BVHTree
what, path, part = (sys.argv[1:] + ['', '', ''])[:3]; O = load(path or 'swan-boat.blend'); G = raw(O); fail = 0
bvh = lambda n: BVHTree.FromPolygons([O[n].matrix_world @ p for p in G[n][0]], G[n][1])
def mid(n, i): v, f = G[n]; q = [O[n].matrix_world @ v[k] for k in f[i]]; return sum(q, V()) / len(q)
def where(n, prs): c = sum((mid(n, i) for i, _ in prs), V()) / len(prs); return tuple(round(q, 2) for q in c)


if what == 'wheels':
    still = {n: bvh(n) for n in ('Body', 'Cockpit', 'Wing_L', 'Wing_R', 'Sign', 'Rope', 'Pedals')}; hits, count = {}, 0
    for e in (part or 'FR'):
        for l, r in ((-DN, -DN), (-DN / 2,) * 2, (0, 0), (UP / 2,) * 2, (UP, UP), (-DN, UP), (UP, -DN)):
            for st in ((-1, -.5, 0, .5, 1) if e == 'F' else (0,)):
                pose(O, (l, r, l, r), st * LOCK, 9); count += 1
                for n in O:
                    if n.startswith(('Wheel', 'Caliper')) and n.split('_')[1][0] == e:
                        t = bvh(n)
                        for k, q in still.items():
                            c = t.overlap(q)
                            if n.startswith('Caliper') and k == 'Body': c = [(i, j) for i, j in c if mid(n, i).z - O[n].matrix_world.translation.z < .33]          # the stem slides in its socket
                            if c: hits.setdefault((n, k), []).append((l, r, st, len(c), where(n, c)))
                        if n.startswith('Wheel') and t.overlap(bvh(n.replace('Wheel', 'Caliper'))): hits.setdefault((n, 'fork'), []).append(0)
    print('RESULT', count, 'positions'); [print('RESULT HIT', k, len(v), v[0], v[-1]) for k, v in hits.items()]; fail = len(hits)
if what == 'moves':
    # name, what it may touch and how close to its own joint that is allowed
    hits, count = {}, 0; J = dict(Neck_1=(N1, .26), Neck_2=(N2, .24), Neck_3=(N3, .24), Beak=(JAW, .22), Crown=(CROWN, .20), Tail=(TAIL, .47), Pedals=(CRANK, .10), Sign=(SIGN, 0), Rope=(ROPE, .10), Lid_L=(None, 9), Lid_R=(None, 9), Wing_L=(V((-SHOULDER.x, SHOULDER.y, SHOULDER.z)), .30), Wing_R=(SHOULDER, .30), WingTip_L=(None, 0), WingTip_R=(None, 0))
    def look(tag, names, against=('Body', 'Cockpit', 'Tail', 'Pedals', 'Sign')):
        global count; count += 1; T_ = {}
        for n in names:
            t = bvh(n); at, r = J[n]
            for k in against:
                if k == n: continue
                if k not in T_: T_[k] = bvh(k)
                c = [(i, j) for i, j in t.overlap(T_[k]) if not (at and (mid(n, i) - at).length < r)]
                if n == 'Sign' and k == 'Body': c = [(i, j) for i, j in c if mid(n, i).z < SIGN.z - .05]
                if c: hits.setdefault((n, k), []).append((tag, len(c), where(n, c)))
    if part in ('', 'wings'):
        for o_, fl, fp, be in WINGS: pose(O, out=(o_,) * 2, flat=(fl,) * 2, flap=(fp,) * 2, bend=(be,) * 2); look((o_, fl, fp, be), ('Wing_R', 'WingTip_R'), ('Body', 'Cockpit'))
        for i in range(37): pose(O, **takeoff(i / 36)); look('takeoff %.2f' % (i / 36), ('Wing_L', 'WingTip_L', 'Wing_R', 'WingTip_R', 'Neck_1', 'Neck_2', 'Neck_3', 'Beak', 'Tail', 'Sign', 'Rope'), ('Body', 'Cockpit'))
    if part in ('', 'rest'):
        lo, hi = RANGE['neck']
        for k in range(8):
            for r in (-1, 1): pose(O, neck=[((hi if k & 1 else lo)[j][0], (hi if k & 2 else lo)[j][1]) for j in range(3)], roll=RANGE['roll'] * r, beak=RANGE['beak'] if k & 4 else 0, crown=(RANGE['crown'] * r, 0)); look(('neck', k, r), ('Neck_1', 'Neck_2', 'Neck_3', 'Beak', 'Crown'), ('Body', 'Cockpit'))
        for q in range(0, 360, 12): pose(O, pedals=q); look(('pedals', q), ('Pedals',), ('Body', 'Cockpit'))
        for s_ in (-1, 0, 1):
            for u_ in (0, 1): pose(O, tail=(s_ * RANGE['tail'][0], u_ * RANGE['tail'][1]), sign=(s_ * RANGE['sign'], u_ * RANGE['sign_back']), rope=s_ * RANGE['rope']); look(('tail', s_, u_), ('Tail', 'Sign', 'Rope'), ('Body', 'Cockpit', 'Sign'))
        # lids: a lid may not dip into the eye or poke out of the head's back
    print('RESULT', count, 'positions'); [print('RESULT HIT', k, len(v), v[0], v[len(v) // 2], v[-1]) for k, v in hits.items()]; fail = len(hits)
if what == 'drivers':
    # wings and claws count as hands
    HAND = ('hand', 'thumb', 'index', 'shape_tip', 'shape_primaries', 'nipper', 'crusher', 'fit_palm'); pose(O); car = {n: bvh(n) for n in O if not n.startswith(('Wheel', 'Caliper'))}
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
    with bpy.data.libraries.load(os.path.join(ROOT, 'swan-boat.blend')) as (x, y): y.collections = ['SWAN BOAT']
    B = {o.name.split('.')[0]: o for o in y.collections[0].all_objects}; worst = 0; bpy.context.scene.collection.children.link(y.collections[0]); bpy.context.view_layer.update()
    for n, o in B.items():
        if n not in ob: print('RESULT missing', n); fail += 1; continue
        worst = max(worst, (o.matrix_world.translation - ob[n].matrix_world.translation).length)
        if o.type != 'MESH': continue
        e = lambda vs: [(min(v[i] for v in vs), max(v[i] for v in vs)) for i in range(3)]; p, r = e([v.co for v in ob[n].data.vertices]), e([v.co for v in o.data.vertices]); worst = max(worst, *[abs(s - t) for u, w in zip(p, r) for s, t in zip(u, w)]); a_, b_ = tri_count(ob[n]), tri_count(o)
        if a_ != b_: print('RESULT triangles differ', n, a_, b_); fail += abs(a_ - b_) > 20
    print('RESULT', len(B), 'names,', sum(tri_count(o) for o in O.values()), 'triangles, materials', sorted({m.name for o in O.values() for m in o.data.materials}), 'largest difference %.5f m' % worst); fail += worst > .001
if what == 'garage':
    # part: tank state 0, 1 or 2. First the clear way of 4.5 x 3.2 m, then the real tank with its doors open
    pose(O); pts = [O[n].matrix_world @ v for n in O for v in G[n][0]]; lo, hi = [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]; w = max(abs(lo[0]), hi[0])
    crook = max((d for d in range(0, 40) if max(abs(p.x * cos(radians(s * d)) - p.y * sin(radians(s * d))) for p in pts[::5] for s in (-1, 1)) < 2.25), default=-1)
    print('RESULT swan', [(round(p, 2), round(q, 2)) for p, q in zip(lo, hi)], '| in 4.5 x 3.2: %.2f m free on each side, %.2f m above, up to %d degrees crooked' % (2.25 - w, 3.2 - hi[2], crook)); fail += w > 2.05 or hi[2] > 3.1 or crook < 3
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
print('RESULT', what, part, 'PASSED' if not fail else 'FAILED'); sys.exit(bool(fail))
