"""places.py [file.blend] [table]: every weapon part in every place, swept through all its clips, on real triangles against the truck with its wheels,
bumper and weight moving, the ten drivers and each other. Then every possible set of six. The sweeps come from more-weapons/source/places.py."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
import spots, pickle, glob, itertools, json, time
from collections import Counter
from mathutils.bvhtree import BVHTree
T, RT = Matrix.Translation, Matrix.Rotation
a = sys.argv[sys.argv.index('--') + 1:]; path = os.path.join(ROOT, a[0] if a and a[0] != 'table' else 'monster-truck.blend'); t0 = time.time(); reset(); S = bpy.context.scene
with bpy.data.libraries.load(path) as (x, y): y.objects = x.objects
O = {}
for o in y.objects:
    if o and o.type == 'MESH' and not o.name.startswith(('QL', 'PROJ')): S.collection.objects.link(o); o.parent = None; o.rotation_mode = 'XYZ'; O[o.name] = o
pose(O); BASE = {n: ([v.co.copy() for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]) for n, o in O.items()}


def box(v): return [min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)]
class node:
    """A shape and its bounds. Its search trees are only built when something comes close: a thin one with every 15th triangle, and the full one."""
    def __init__(s, v, f): s.v, s.f = v, f; s.lo, s.hi = box(v); s.t = {}
    def __getitem__(s, i): return (s, s.lo, s.hi)[i]
    def __iter__(s): return iter((s, s.lo, s.hi))
    def tree(s, k):
        if k not in s.t: s.t[k] = BVHTree.FromPolygons(s.v, s.f[::k] if len(s.f) > 3000 else s.f)
        return s.t[k]


CAR = {}
def add(g, n): v0, f0 = BASE[n]; M = O[n].matrix_world; v, f = CAR.setdefault(g, ([], [])); k = len(v); v += [M @ p for p in v0]; f += [[k + i for i in q] for q in f0]
for n in ('Body', 'Cockpit'): add(n, n)
for up in (UP, 0, -DN):
    for st in (-1, 0, 1): pose(O, (up,) * 4, st * LOCK, -st * REAR_LOCK, jaw=16 if up else 0, ten=.12 if up else 0, flaps=55 if up else 0); [add('MOVING wheels', n) for n in O if n.startswith('Wheel')]; add('MOVING bumper', 'Jaw'); add('MOVING weight', 'TenTon'); [add('MOVING lids', n) for n in O if n.startswith('Flap')]
pose(O); CAR = {n: node(*q) for n, q in CAR.items()}
mem = ROOT + '/work/drivers.pickle'
if os.path.exists(mem): DR = pickle.load(open(mem, 'rb'))
else:
    DR = {}
    for d in sorted(n for n in os.listdir(ART + '/drivers') if os.path.exists(ART + '/drivers/%s/%s.blend' % (n, n))):
        with bpy.data.libraries.load(ART + '/drivers/%s/%s.blend' % (d, d)) as (x, y): y.objects = x.objects; y.actions = [n for n in x.actions if n.endswith('Drive')]
        for o in y.objects: S.collection.objects.link(o)
        rig = next(o for o in y.objects if o.type == 'ARMATURE'); sk = next(o for o in y.objects if o.type == 'MESH' and o.find_armature() == rig); rig.animation_data.use_nla = False; rig.animation_data.action = y.actions[0]; rig.animation_data.action_slot = y.actions[0].slots[0]; v, f = [], []
        for fr in range(1, 49, 8): S.frame_set(fr); e = sk.evaluated_get(bpy.context.evaluated_depsgraph_get()); k = len(v); v += [tuple(e.matrix_world @ q.co) for q in e.data.vertices]; f += [[k + i for i in q.vertices] for q in e.data.polygons]
        DR[d] = v, f
        for o in y.objects: bpy.data.objects.remove(o)
    pickle.dump(DR, open(mem, 'wb'))
for d, (v, f) in DR.items(): CAR['DRIVER ' + d] = node([V(p) + C for p in v], f)
print('RESULT car and drivers %d s' % (time.time() - t0), flush=True)
NODE = {}
for n, q in spots.PLACES.items():
    g = glob.glob(ART + '/more-weapons/work/sweeps/%s-*.pickle' % n)
    if not g: print('RESULT not made yet:', n); continue
    v, f = pickle.load(open(max(g, key=os.path.getmtime), 'rb')); v = [V(p) for p in v]
    if n == 'WaveTaps': v = [V((p.x + 2.24 - 2 * spots.PLACES[n][0][0][0], p.y, p.z)) if p.x < -1.1 else p for p in v]        # the right tap sits as far out as the left one
    if n == 'SawFish':          # spins about its own axis, so its outline turned once around is exact. Steered and moved with the wheels
        one = [V((p.x - 1.19, p.y + 1.045, p.z - .493)) for p in v[:len(v) // 4]]; xs = np.linspace(-.02, 1.77, 25); rs = [max([math.hypot(p.y, p.z) for p in one if a_ - .01 <= p.x <= b_ + .01] or [.01]) for a_, b_ in zip(xs, xs[1:])]; v, f = [], []
        for e in 'FR':
            ay, wx, wr, lock = (-AY, WX, WR, LOCK) if e == 'F' else (AY, WX, WR, REAR_LOCK)
            for s in (-1, 1):
                for up in (-DN, 0, UP):
                    for st in ((-lock, 0, lock) if lock else (0,)):
                        M = T((s * wx, ay, wr + up)) @ RT(radians(st), 4, 'Z') @ T((s * (spots.HUBS[e] - wx), 0, 0)) @ RT(0 if s > 0 else pi, 4, 'Z'); k = len(v)
                        for x_, r_ in zip([w for a_ in zip(xs, xs[1:]) for w in a_], [r for r in rs for _ in (0, 1)]): v += [M @ V((x_, r_ * cos(tau * j / 14), r_ * sin(tau * j / 14))) for j in range(14)]
                        for i in range(2 * len(rs) - 1): f += [[k + i * 14 + j, k + i * 14 + (j + 1) % 14, k + (i + 1) * 14 + (j + 1) % 14, k + (i + 1) * 14 + j] for j in range(14)]
    if n == 'Ant_L': x0 = spots.PLACES[n][0][0][0]; k_ = spots.LAMP_SCALE; v = [p * k_ if p.x > -.493 else V((-2 * x0 + (p.x + .986) * k_, p.y * k_, p.z * k_)) for p in v]
    for i, (p, rz, _) in enumerate(q): NODE[n, i] = node([T(p) @ RT(radians(rz), 4, 'Z') @ w for w in v], f)


def hit(a, b):
    """0, or how many triangles touch. When the thin shapes already touch there is no need to look closer."""
    if not all(a.lo[i] < b.hi[i] and b.lo[i] < a.hi[i] for i in range(3)): return 0
    return len(a.tree(15).overlap(b.tree(15))) or len(a.tree(1).overlap(b.tree(1)))


import hashlib                       # comparisons are remembered in work/, by shape and place, so a small change only costs a few seconds
SIG = {k: hashlib.md5(repr([(round(q.x, 4), round(q.y, 4), round(q.z, 4)) for q in map(V, (NODE[k].lo, NODE[k].hi))] + [len(spots.PLACES[k[0]]) * 0, k[0], spots.PLACES[k[0]][k[1]][:2]]).encode()).hexdigest() for k in NODE}; CSIG = {n: hashlib.md5(open(path, 'rb').read() + n.encode() + repr((UP, DN, LOCK, REAR_LOCK, tuple(C))).encode()).hexdigest() if not n.startswith('DRIVER') else n + repr(tuple(C)) for n in CAR}
memo_ = ROOT + '/work/compare.pickle'; MEMO = pickle.load(open(memo_, 'rb')) if os.path.exists(memo_) else {}


def hit2(a, b, ka, kb):
    k = ka + kb
    if k not in MEMO: MEMO[k] = hit(a, b)
    return MEMO[k]


K = list(NODE); X_ = {k: set() for k in K}; bad = 0
for p, q in itertools.combinations(K, 2):
    if p[0] != q[0] and hit2(NODE[p], NODE[q], SIG[p], SIG[q]): X_[p].add(q); X_[q].add(p)
for k in K:
    lo, hi = NODE[k].lo, NODE[k].hi; touch = {n: h for n, c in CAR.items() if (h := hit2(NODE[k], c, SIG[k], CSIG[n]))}; b = [n for n in touch if n.startswith(('MOVING', 'DRIVER')) and not (k[0] == 'SawFish' and n == 'MOVING wheels')]; bad += bool(b)
    print('RESULT %-15s %d %-22s x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (k[0], k[1] + 1, spots.PLACES[k[0]][k[1]][2], lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]), 'BAD' if b else '', touch, '|', ' '.join('%s%d' % (p, q + 1) for p, q in sorted(X_[k])))
[x_.t.clear() for x_ in NODE.values()]; pickle.dump(MEMO, open(memo_, 'wb')); print('RESULT compared %d s' % (time.time() - t0), flush=True)
BIT = {k: 1 << i for i, k in enumerate(K)}; BAN = {n: [((n, i), BIT[n, i], sum(BIT[b] for b in X_[n, i])) for i in range(len(spots.PLACES[n])) if (n, i) in BIT] for n in spots.PLACES}


def solve(s, got=(), used=0):
    if len(got) == len(s): return got
    for k, bit, ban in BAN[s[len(got)]]:
        if not used & ban:
            r = solve(s, got + (k,), used | bit)
            if r: return r


names = [n for n in spots.PLACES if (n, 0) in NODE]; sets = 0; FAIL = []
for s in itertools.combinations(names, 6):
    if any(p in s for n in s for p in spots.REPLACES.get(n, ())): continue
    sets += 1
    if not solve(s): FAIL.append(s)
pairs = [p for p in itertools.combinations(names, 2) if not any(q in p for n in p for q in spots.REPLACES.get(n, ())) and not solve(p)]
print('RESULT sets', sets, 'fail', len(FAIL), 'pairs that never fit', pairs, 'most often in failures', Counter(n for s in FAIL for n in s).most_common(8), FAIL[:3], '%d s' % (time.time() - t0)); print('RESULT places', 'FAILED' if FAIL or bad else 'PASSED')
if 'table' in a:
    json.dump({'note': 'Blender axes, monster truck space, metres and degrees about Z. Use the first place that is not blocked by a part already on the car; if that fails, move the others.', 'parts': {n: {'replaces': list(spots.REPLACES.get(n, ())), 'places': [{'name': q[2], 'at': list(q[0]), 'turn_z': q[1], 'blocked_by': sorted('%s %d' % (p, r + 1) for p, r in X_[n, i])} for i, q in enumerate(spots.PLACES[n])]} for n in names}}, open(ROOT + '/places.json', 'w'), indent=1)
