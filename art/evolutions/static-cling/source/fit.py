"""Where the two evolutions sit on every car, on real triangles and through all their clips.

python fit.py sweep          the space both parts need, saved in work
python fit.py cars           both parts on all five cars, against the car, its driver and the places of all other parts
python fit.py sets           on the buggy, every set of six weapons that holds at least one of the two
Reads the shapes that more-weapons/source/places.py and last-weapons/source/sweep.py leave in their work folders, so run those first.
"""
import glob
import itertools
import json
import multiprocessing
import pickle
import subprocess

exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'kit.py'), encoding='utf8').read())
from mathutils.bvhtree import BVHTree
EVO = ART + '/evolutions'; SHAPES = EVO + '/static-cling/work/fit.pickle'
lists = {}; exec(open(MORE + '/source/place_list.py', encoding='utf8').read(), lists); older = {}; exec(open(LAST + '/source/place_list.py', encoding='utf8').read(), older)
OTHERS = {**lists['PARTS'], **older['MINE']}; OTHERS.pop('Cat'); OTHERS.pop('Ant_L')
# the places of the old cat, but without the three where so much fur would reach into Nana or the roof surfboard, and the running board a little further out
BUGGY = {'FluffCat': [((0, .30, 2.18), 180, 1, 'Roof, middle'), ((1.16, 1.46, 1.34), 180, 1, 'Left rear fender'), ((0, -2.40, .60), 180, 1, 'Front bumper'), ((0, 2.46, .50), 180, 1, 'Rear bumper'), ((0, -1.02, 1.045), 180, 1, 'Hood, middle'),
                      ((1.74, 0, .42), 90, 1, 'Left running board'), ((-1.22, 1.46, 1.34), 180, 1, 'Right rear fender'),
                      ((-1.74, 0, .42), -90, .8, 'Right running board'), ((1.16, 1.46, 1.34), 180, .65, 'Left rear fender, small')], 'MirrorAnts': [((.493, -1.709, .953), 0, 'Both headlights')]}
# car: file, collection, driver's position and pose, places of the cat (position, turn, size, name), places of the left ant with his size
CARS = {
    'buggy': ('hero-buggy/buggy.blend', 'HERO BUGGY', (0, 0, 0), 'Seated', BUGGY['FluffCat'], ((.493, -1.709, .953), .8)),    # at full size the mirrors take the hood away from the octopus, and 320 sets of six stop fitting
    'motorcycle': ('motorcycle/motorcycle.blend', None, (0, 0, 0), 'Saddle', [((0, 1.02, 1.46), 180, .62, 'Rear fin')], ((.174, -1.045, 1.093), .68)),
    'monster-truck': ('monster-truck/monster-truck.blend', 'MONSTER TRUCK', (0, .12, .90), 'Seated', [((0, .16, 2.99), 180, 1, 'Roof, middle'), ((-1.08, -1.02, 2.345), 180, 1, 'Right front fender'), ((1.08, -1.02, 2.345), 180, 1, 'Left front fender')], ((1.0, -2.72, 2.06), 1.1)),
    'ice-cream-truck': ('ice-cream-truck/ice-cream-truck.blend', 'ICE CREAM TRUCK', (0, .42, .22), 'Seated', [((0, .42, 2.325), 180, 1, 'Roof, middle'), ((0, -1.12, 1.40), 180, 1, 'Hood'), ((-1.03, -1.6, 1.345), 180, 1, 'Right front fender'), ((1.03, -1.6, 1.345), 180, 1, 'Left front fender')], ((.63, -2.30, 1.15), 1)),
    'tow-truck': ('tow-truck/tow-truck.blend', 'TOW TRUCK', (0, -.10, .32), 'Seated', [((0, -.12, 2.425), 180, 1, 'Roof'), ((0, -1.45, 1.62), 180, 1, 'Hood'), ((1.14, 1.5, 1.83), 180, 1, 'Left hip'), ((-1.14, 1.5, 1.83), 180, 1, 'Right hip')], ((.61, -2.56, 1.36), .85)),
}


def meshes(obs, M=I4):
    dg = bpy.context.evaluated_depsgraph_get(); v, f = [], []
    for o in obs:
        if o.type != 'MESH': continue
        e = o.evaluated_get(dg); m = e.to_mesh(); W = M @ e.matrix_world; k = len(v); v += [W @ p.co for p in m.vertices]; f += [[k + i for i in p.vertices] for p in m.polygons]; e.to_mesh_clear()
    return v, f


def thin(v, f):
    # the same spot in many frames counts once: one triangle per 1.5 cm cell and direction
    seen, keep = set(), []
    for q in f:
        a, b_, c = v[q[0]], v[q[1]], v[q[2]]; n = (V(b_) - V(a)).cross(V(c) - V(a)); m = sum((V(v[i]) for i in q), V((0, 0, 0))) / len(q)
        k = (*(round(x / .015) for x in m), max(range(3), key=lambda i: abs(n[i])), n.length > .0015)
        if k not in seen: seen.add(k); keep.append(q)
    u = sorted({i for q in keep for i in q}); w = {i: j for j, i in enumerate(u)}; return [tuple(v[i]) for i in u], [[w[i] for i in q] for q in keep]


def sweep():
    """FluffCat, and each ant by himself."""
    out = {}
    for name, roots in (('static-cling', ('FluffCat',)), ('hall-of-mirrors', ('MirrorAnt_L', 'MirrorAnt_R'))):
        bpy.ops.wm.open_mainfile(filepath=f'{EVO}/{name}/{name}.blend'); s = bpy.context.scene
        for n in roots:
            r = bpy.data.objects[n]; obs = [o for o in r.children_recursive if o.type == 'MESH' and '_LOD' not in o.name and 'Light' not in o.name]; rig = next(o for o in r.children_recursive if o.type == 'ARMATURE'); v, f = [], []
            for c, end in [(t.name, int(t.strips[0].frame_end)) for t in rig.animation_data.nla_tracks]:
                play(c)
                for k in range(1, end + 1, 3 if end > 30 else 2):
                    s.frame_set(k); a, b_ = meshes(obs, r.matrix_world.inverted()); n0 = len(v); v += a; f += [[n0 + i for i in q] for q in b_]
            out[n] = thin(v, f); print('OUT', n, [round(g(p[i] for p in out[n][0]), 2) for i in range(3) for g in (min, max)], len(out[n][1]))
    pickle.dump(out, open(SHAPES, 'wb'))


def node(shape, M): w = [M @ V(p) for p in shape[0]]; return BVHTree.FromPolygons(w, shape[1]), [min(p[i] for p in w) for i in range(3)], [max(p[i] for p in w) for i in range(3)]
def boxes(a, b_): return all(a[1][i] < b_[2][i] and b_[1][i] < a[2][i] for i in range(3))
def hits(a, b_): return len(a[0].overlap(b_[0])) if boxes(a, b_) else 0
def turned(a): return a if isinstance(a, (tuple, list)) else (0, 0, a)


def shape_of(n):
    g = sorted(glob.glob(MORE + '/work/sweeps/%s-*.pickle' % n), key=os.path.getmtime) or glob.glob(LAST + '/work/sweep_%s.pickle' % n)
    return thin(*pickle.load(open(g[-1], 'rb'))) if g else None


def ants(own, at, k): return [node(own[n], T((s * at[0], at[1], at[2]), s=k)) for n, s in (('MirrorAnt_L', 1), ('MirrorAnt_R', -1))]


def car(name):
    file, coll, seat, pose_, cats, (lamp, k) = CARS[name]; own = pickle.load(open(SHAPES, 'rb')); lines = []; bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; D = bpy.data
    with D.libraries.load(ART + '/' + file) as (a, b_):
        if coll: b_.collections = [coll]
        else: b_.objects = a.objects
    if coll: s.collection.children.link(b_.collections[0]); obs = list(b_.collections[0].all_objects)
    else: obs = [o for o in b_.objects if o]; [s.collection.objects.link(o) for o in obs]
    bpy.context.view_layer.update(); body = {o.name: node(meshes([o]), I4) for o in obs if o.type == 'MESH' and not o.hide_render and 'LOD' not in o.name and len(o.data.polygons)}
    with D.libraries.load(ART + '/drivers/nana-nitro/nana-nitro.blend') as (a, b_): b_.objects = a.objects
    with D.libraries.load(ART + ('/motorcycle/riding-actions.blend' if name == 'motorcycle' else '/drivers/nana-nitro/nana-nitro.blend')) as (a, c): c.actions = [n for n in a.actions if pose_ in n and (name != 'motorcycle' or 'Nana' in n)]
    nana = [o for o in b_.objects if o]; [s.collection.objects.link(o) for o in nana]; r = next(o for o in nana if o.type == 'ARMATURE'); r.animation_data.use_nla = False; r.animation_data.action = c.actions[0]; r.animation_data.action_slot = c.actions[0].slots[0]; s.frame_set(1)
    body['DRIVER'] = node(meshes(nana), Matrix.Translation(seat)); mine = {('FluffCat', i): [node(own['FluffCat'], T(p, (0, 0, a), z))] for i, (p, a, z, n) in enumerate(cats)}; mine['MirrorAnts', 0] = ants(own, lamp, k)
    rest = {}; path = {'buggy': MORE + '/places.json'}.get(name, f'{ART}/{name}/places.json')
    if os.path.exists(path):
        places = json.load(open(path))['parts']
        if name == 'buggy': places.update(json.load(open(LAST + '/places.json'))['parts'])
        for n, p in places.items():
            shape = None if n in ('Cat', 'Ant_L') else shape_of(n)
            if shape:
                for i, q in enumerate(p['places']): rest[n, i] = node(shape, T(q['at'], turned(q['turn_z'])))
    result = {}
    for (n, i), nodes in mine.items():
        touch = {b_: c for b_, x in body.items() if (c := sum(hits(m, x) for m in nodes))}; block = sorted('%s %d' % (o, j + 1) for (o, j), x in rest.items() if any(hits(m, x) for m in nodes))
        block += sorted('%s %d' % (o, j + 1) for (o, j), x in mine.items() if o != n and any(hits(a, b_) for a in nodes for b_ in x)); lo, hi = [min(m[1][q] for m in nodes) for q in range(3)], [max(m[2][q] for m in nodes) for q in range(3)]
        place_ = cats[i][3] if n == 'FluffCat' else 'Both headlights'; at, turn_, size = (cats[i][0], cats[i][1], cats[i][2]) if n == 'FluffCat' else (lamp, 0, k)
        lines.append(f"OUT {name:16}{n:11}{i + 1} {place_:22} x {lo[0]:.2f}..{hi[0]:.2f} y {lo[1]:.2f}..{hi[1]:.2f} z {lo[2]:.2f}..{hi[2]:.2f} touches {touch} | blocked by {block}")
        result.setdefault(n, []).append({'name': place_, 'at': list(at), 'turn_z': turn_, 'size': size, 'blocked_by': block})
    return name, result, lines


def cars():
    # Blender does not like to be shared, so every car gets a process of its own
    jobs = {c: subprocess.Popen([sys.executable, __file__, 'car', c], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) for c in CARS}
    got = [json.loads(next(l for l in j.communicate()[0].splitlines() if l.startswith('CAR '))[4:]) for j in jobs.values()]
    for name, result, lines in got: print('\n'.join(lines))
    for home, n, weapon in (('static-cling', 'FluffCat', 'Lightning link'), ('hall-of-mirrors', 'MirrorAnts', 'Laser headlights')):
        note = 'Blender axes, space of each car, metres and degrees about Z. Use the first place that is not blocked by a part already on the car.' + (' The place is that of the left ant, the right one is mirrored.' if n == 'MirrorAnts' else '')
        json.dump({'note': note, 'weapon': weapon, 'cars': {c: r[n] for c, r, _ in got}}, open(f'{EVO}/{home}/places.json', 'w'), indent=1); open(f'{EVO}/{home}/places.json', 'a').write('\n')


def pairs(_=None):
    own = pickle.load(open(SHAPES, 'rb')); N = {('FluffCat', i): [node(own['FluffCat'], T(p, (0, 0, a), z))] for i, (p, a, z, n) in enumerate(BUGGY['FluffCat'])}; N['MirrorAnts', 0] = ants(own, *CARS['buggy'][5]); missing = []
    for n, P in OTHERS.items():
        shape = shape_of(n)
        if not shape: missing.append(n); continue
        for i, q in enumerate(P['spots']):
            N[n, i] = [node(shape, T(q[0], turned(q[1])))]
    print('OUT shapes', len(N), 'missing', missing, flush=True); X_ = {k: set() for k in N}
    for a, b_ in itertools.combinations(N, 2):
        if a[0] != b_[0] and any(boxes(x, y) and (x[0].overlap(y[0])) for x in N[a] for y in N[b_]): X_[a].add(b_); X_[b_].add(a)
    return list(N), X_


def solve(s, ban, i=0, used=0):
    if i == len(s): return True
    return any(not used & b_ and solve(s, ban, i + 1, used | bit) for bit, b_ in ban[s[i]])


def count(job):
    first, names, ban, replaces = job; n = fail = 0; bad = []
    for s in itertools.combinations(names, 4):
        t = first + s
        if any(p in t for q in t for p in replaces.get(q, ())): continue
        n += 1
        if not solve(t, ban): fail += 1; bad.append(t)
    return n, fail, bad[:3]


def sets():
    keys, X_ = pairs(); bit = {k: 1 << i for i, k in enumerate(keys)}; names = sorted({k[0] for k in keys}); ban = {n: [(bit[k], sum(bit[x] for x in X_[k])) for k in keys if k[0] == n] for n in names}
    replaces = {n: P.get('replaces', ()) for n, P in OTHERS.items()}; jobs = []; rest = [n for n in names if n not in ('FluffCat', 'MirrorAnts')]
    # one of ours and a second part are fixed per job, the other four run through the rest
    for i, n in enumerate(rest): jobs += [(('FluffCat', n), rest[i + 1:], ban, replaces), (('MirrorAnts', n), rest[i + 1:], ban, replaces)]
    jobs.append((('FluffCat', 'MirrorAnts'), rest, ban, replaces))
    with multiprocessing.get_context('fork').Pool(4) as pool: got = pool.map(count, jobs, 1)
    print('OUT sets of six', sum(g[0] for g in got), 'that do not fit', sum(g[1] for g in got), [b_ for g in got for b_ in g[2]][:6])


if __name__ == '__main__': {'sweep': sweep, 'cars': cars, 'sets': sets, 'car': lambda: print('CAR ' + json.dumps(car(sys.argv[2])))}[sys.argv[1]]()
