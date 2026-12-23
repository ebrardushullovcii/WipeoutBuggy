"""test.py wheels|drivers|garage|parts [file.blend or file.glb]: contact tests on the real triangles. Default file: ../dragster.glb. drivers needs sweep.py for its short form: drivers all plays every frame."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
from mathutils.bvhtree import BVHTree
a = [q for q in sys.argv[1:] if q != '--']; what = a[0]; path = os.path.join(ROOT, a[1] if len(a) > 1 else 'dragster.glb'); part = a[2] if len(a) > 2 else ''


def load(path):
    S = bpy.context.scene
    if path.endswith('.glb'): bpy.ops.import_scene.gltf(filepath=path); obs = list(S.objects)
    else:
        with bpy.data.libraries.load(path) as (x, y): y.objects = x.objects
        obs = [o for o in y.objects if o]; [S.collection.objects.link(o) for o in obs]
    O = {o.name: o for o in obs if (o.type == 'MESH' or o.name == 'Nose') and 'LOD' not in o.name}
    for o in O.values(): o.parent = None; o.rotation_mode = 'QUATERNION'
    return O


def shape(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()) if o.data.shape_keys else o; me = e.data; return [o.matrix_world @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]


def tree(o): return BVHTree.FromPolygons(*shape(o))


if __name__ == '__main__':
    reset(); O = load(path); fail = 0; pose(O); M = [n for n in O if n != 'Nose']; car = [n for n in M if not n.startswith('Rack')]
    # on purpose inside one another: a hub on its axle, a spring on its rod, a leg on its frame
    MATE = lambda p, q: p[-1] == q[-1] and p.split('_')[-1] == q.split('_')[-1] or {p.split('_')[0], q.split('_')[0]} in ({'Caliper', 'Axle'}, {'Spring', 'Axle'}, {'ShockRod', 'Axle'}, {'Link', 'Axle'}, {'Shaft', 'Axle'}, {'Shaft', 'Engine'}, {'Wheel', 'Axle'})
    if what == 'wheels':
        hits = {}; n = 0; still = {k: tree(O[k]) for k in M if k in ('Body', 'Cockpit', 'Engine', 'Blower', 'SunHat', 'Umbrella') or k.startswith('Rack')}
        for l, r in ((-DN, -DN), (0, 0), (UP, UP), (-DN, UP), (UP, -DN)):
            for st in (-1, -.5, 0, .5, 1):
                for sp in (0, 7):
                    pose(O, (l, r, l, r), st * LOCK, sp); n += 1; mv = {k: tree(O[k]) for k in M if k.startswith(('Wheel', 'Caliper', 'Axle'))}; rest = {k: tree(O[k]) for k in M if k.startswith(('Spring', 'Link'))} if sp == 0 else {}
                    for p, t in mv.items():
                        for q, u in {**still, **mv, **rest}.items():
                            if q <= p and q in mv or MATE(p, q) and not (p.startswith('Wheel') and q.startswith(('Spring', 'Link'))): continue
                            if t.overlap(u): hits.setdefault((p, q), []).append((l, r, st))
        print('RESULT', n, 'positions'); [print('RESULT HIT', k, len(v), v[:3]) for k, v in hits.items()]; fail = len(hits)
        low = {}
        for nose in (0, 4, 8):
            pose(O, (-DN,) * 2 + (0, 0), nose=nose); low[nose] = min(((min(v.z for v in shape(O[k])[0]), k) for k in car if not k.startswith(('Wheel', 'Caliper', 'Axle'))))
        print('RESULT lowest point with the nose up', {k: (round(v[0], 3), v[1]) for k, v in low.items()})
    if what == 'parts':
        # the moving parts against everything they could touch
        hits = {}; pose(O); base = {k: tree(O[k]) for k in M if k in ('Body', 'Cockpit') or k.startswith(('Wheel', 'Rack', 'Spring'))}
        for i in range(16):
            sh = [1.5 * sin(i * q) for q in (2.1, 3.3, 5.7)]; pose(O, shake=sh, blower=(0, 28)[i % 2], hat=0); e = tree(O['Engine'])
            for k in ('Engine', 'Blower', 'SunHat'):
                t = tree(O[k])
                for q, u in base.items():
                    c = t.overlap(u); v, f = shape(O[k]) if c else (0, 0); c = [j for j, _ in c if not (k == 'Engine' and max(v[p].z for p in f[j]) < .50)]       # the engine sits on the rails, down there it may touch
                    if c: hits.setdefault((k, q), []).append((i, len(c), tuple(round(x, 2) for x in v[f[c[0]][0]])))
        for t_, ins in [(i / 10, 0) for i in range(11)] + [(1, i / 5) for i in range(1, 6)]:
            pose(O, umbrella=t_, inside=ins, blower=6); t = tree(O['Umbrella']); others = {**base, **{k: tree(O[k]) for k in ('Engine', 'Blower', 'SunHat')}}
            for q, u in others.items():
                c = t.overlap(u)
                if c: v, f = shape(O['Umbrella']); p = sum((v[f[i][0]] for i, _ in c), V()) / len(c); hits.setdefault(('Umbrella', q), []).append((t_, ins, len(c), tuple(round(x, 2) for x in p)))
        [print('RESULT HIT', k, len(v), v[:4]) for k, v in hits.items()]; fail = len([k for k in hits if k != ('Umbrella', 'Body')])
    if what == 'drivers':
        pose(O); S = bpy.context.scene; T_ = {n: tree(O[n]) for n in car}; hand = ('hand', 'thumb', 'index', 'shape_tip', 'shape_primaries', 'nipper', 'crusher', 'fit_palm')
        for d in (part.split(',') if part and part != 'all' else sorted(n for n in os.listdir(ART + '/drivers') if os.path.exists(ART + '/drivers/%s/%s.blend' % (n, n)))):
            with bpy.data.libraries.load(ART + '/drivers/%s/%s.blend' % (d, d)) as (x, y): y.objects = x.objects; y.actions = [n for n in x.actions if 'Seated' in n or n.endswith('Drive')]
            for o in y.objects: S.collection.objects.link(o)
            rig = next(o for o in y.objects if o.type == 'ARMATURE'); sk = next(o for o in y.objects if o.type == 'MESH' and o.find_armature() == rig); rig.animation_data.use_nla = False; rig.location = C
            F_ = [p.vertices[:] for p in sk.data.polygons]; bone = [sk.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name for v in sk.data.vertices]; bad = {}; frames = nohand = 0; hi = 0
            for act in y.actions:
                rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]
                for f in range(1, int(act.frame_range[1]) + 1, 1 if part == 'all' else 4):
                    S.frame_set(f); e = sk.evaluated_get(bpy.context.evaluated_depsgraph_get()); W_ = e.matrix_world; P_ = [W_ @ v.co for v in e.data.vertices]; t = BVHTree.FromPolygons(P_, F_); hands = set(); frames += 1; hi = max(hi, max(p.z for p in P_))
                    for n, c in T_.items():
                        for i, j in t.overlap(c):
                            b = {bone[v] for v in F_[i]}
                            if n == 'Cockpit' and all(q.startswith(hand) for q in b): hands |= {q[-1] for q in b}
                            else: bad.setdefault((n, sorted(b)[0]), []).append((f, tuple(round(q, 2) for q in P_[F_[i][0]])))
                    nohand += hands != {'L', 'R'}
            print('RESULT', d, frames, 'frames, without both hands on the wheel:', nohand, '| highest point %.2f |' % hi, 'contacts:', {k: (len({q[0] for q in v}), v[0][1]) for k, v in bad.items()} or 'none', flush=True); fail += len(bad) + (nohand > 0)
            for o in y.objects: bpy.data.objects.remove(o)
    if what == 'garage':
        # drives the real car through the real tank: doors open, arms parked, in three damage states
        W_ = lambda o: (W_(o.parent) @ o.matrix_parent_inverse if o.parent else Matrix()) @ o.matrix_basis; tv, tf = [], []; pose(O); q = {n: shape(O[n]) for n in M}
        for n in car: k = len(tv); tv += q[n][0]; tf += [[k + i for i in f] for f in q[n][1] if max(q[n][0][i].z for i in f) > .13]
        pts = [p for n in M for p in q[n][0]]; print('RESULT car', ' '.join('%s %.2f..%.2f' % (c, min(p[i] for p in tv), max(p[i] for p in tv)) for i, c in enumerate('xyz')), '| with racks', ' '.join('%s %.2f..%.2f' % (c, min(p[i] for p in pts), max(p[i] for p in pts)) for i, c in enumerate('xyz')))
        def box(b): return [V((x, y, z)) for x in b[0] for y in b[1] for z in b[2]], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        full = box(((-2.15, 2.15), (-3.3, 3.4), (.13, 3.45))); rigs = {'car': (tv, tf), 'box around the car with every weapon on': full}
        with bpy.data.libraries.load(ART + '/water-tank/water-tank.blend') as (x, y): y.objects = x.objects
        H = [o for o in y.objects if o and o.type == 'MESH' and o.name.startswith('HT_')]
        for k in (part or '012'):
            v, f = [], []
            for o in H:
                if k not in o.name.split('_')[1]: continue
                Mw = W_(o); Q = [Mw @ p.co for p in o.data.vertices]; b = len(v); v += Q
                for p in o.data.polygons:
                    c = [Q[i] for i in p.vertices]
                    if min(abs(q.y) for q in c) < 24 and min(abs(q.x) for q in c) < 9 and max(q.z for q in c) > .12 and min(q.z for q in c) < 9: f.append([b + i for i in p.vertices])
            B = BVHTree.FromPolygons(v, f); hit = lambda g, dx, yaw, ys: any(B.overlap(BVHTree.FromPolygons([T(V((dx, y, 0))) @ RT(pi + radians(yaw), 4, 'Z') @ p for p in g[0]], g[1])) for y in ys); Ys = [i * .5 for i in range(-44, 45)]
            real = hit((tv, tf), 0, 0, Ys[::6]); fail += real; print('RESULT state', k, 'real mesh, centred:', 'BLOCKED' if real else 'clear', flush=True)
            for n, g in list(rigs.items())[1:]:
                slack = next((d - .1 for d in np.arange(0, 3, .1) if hit(g, d, 0, Ys) or hit(g, -d, 0, Ys)), 2.9); yaw = next((q - 2 for q in range(0, 27, 2) if hit(g, 0, q, Ys) or hit(g, 0, -q, Ys)), 26); fail += slack < .3; print('RESULT   %s: %.1f m to spare on each side, up to %d degrees crooked' % (n, slack, yaw), flush=True)
    print('RESULT', what, 'PASSED' if not fail else 'FAILED')
