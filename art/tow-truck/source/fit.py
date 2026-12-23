"""fit.py [truck file]: every weapon part in every place, swept through all its clips (sweep.py), against the truck, all ten drivers, the moving wheels and crane, and each other. Then sets.py, in plain Python, checks every possible set of six."""
import sys, os, pickle, json, itertools, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import *
from mathutils.bvhtree import BVHTree
import spots
a = sys.argv[sys.argv.index('--') + 1:]; P_ = {}; exec(open(ART + '/more-weapons/source/place_list.py').read(), P_); PARTS = P_['PARTS']; MEM = ROOT + '/work/sweeps/'; t0 = time.time(); reset(); O = truck(a[0] if a else 'tow-truck.glb'); G = raw(O)


def node(v, f, step=1500):
    """A shape in small pieces, each with its own box, so a question about two shapes ends at the first contact."""
    v, f = np.asarray([tuple(p) for p in v] if not isinstance(v, np.ndarray) else v, np.float32), [tuple(q) for q in f] if not isinstance(f, np.ndarray) else f; out = []
    for i in range(0, len(f), step):
        g = f[i:i + step]; ids = sorted({int(j) for q in g for j in q}); new = {j: k for k, j in enumerate(ids)}; w = v[ids]; out.append((BVHTree.FromPolygons(w.tolist(), [[new[int(j)] for j in q] for q in g]), w.min(0), w.max(0)))
    return out, v.min(0), v.max(0)


def near(p, q): return (p[1] < q[2]).all() and (q[1] < p[2]).all()
def hit(p, q): return near(p, q) and any(near(a, b) and a[0].overlap(b[0]) for a in p[0] for b in q[0])


def many(names, poses):
    v, f = [], []
    for k in poses:
        pose(O, **k)
        for n in names: b = len(v); v += [O[n].matrix_world @ p for p in G[n][0]]; f += [[b + i for i in q] for q in G[n][1]]
    pose(O); return node(v, f)


CAR = {n: node([O[n].matrix_world @ p for p in G[n][0]], G[n][1]) for n in ('Body', 'Cockpit')}; wheels = [n for n in O if n.startswith('Wheel')]
MOVE = {'wheels': many(wheels, [dict(lift=(u,) * 4, steer=s * LOCK) for u in (-DN, 0, UP) for s in (-1, 0, 1)]), 'crane': many(['Slew', 'Boom', 'Winch', 'Slack', 'RamTop'], [dict(slew=s, boom=b) for s in (-10, 0, 10) for b in (-2, 0, 4)]), 'hook': many(['Hang_1', 'Hang_2', 'Hook', 'Shorts'], [dict(swing=(s, b), curl=(s * .3, b * .3)) for s in (-8, 0, 8) for b in (-3, 8, 24)]), 'ears': many(['Ear_L', 'Ear_R'], [dict(ears=(e, e)) for e in (0, 35, 70)])}
for q in os.listdir(MEM):
    if q.startswith('driver-') and q.endswith('.npz'): z = np.load(MEM + q); MOVE[q[:-4]] = node(z['v'] + np.array(C, np.float32), z['t'])
print('RESULT loaded %.0f s' % (time.time() - t0), flush=True)
NODE = {}; bad = {}
for n, places in spots.SPOTS.items():
    z = np.load(MEM + n + '.npz'); two = np.load(MEM + n + '_R.npz') if os.path.exists(MEM + n + '_R.npz') else None
    for i, (p, rz, _) in enumerate(places):
        c_, s_ = cos(radians(rz)), sin(radians(rz)); w, g = z['v'] @ np.array(((c_, s_, 0), (-s_, c_, 0), (0, 0, 1)), np.float32) + np.array(p, np.float32), z['t']
        if two is not None: g = np.vstack((g, two['t'] + len(w))); w = np.vstack((w, two['v'] + np.array((-p[0], p[1], p[2]), np.float32)))
        NODE[n, i] = q = node(w, g); m = [k for k, c in MOVE.items() if hit(q, c)]; bad.update({(n, i): m} if m else {})
        print('RESULT %-15s %d' % (n, i + 1), ' '.join('%s %.2f..%.2f' % (c, q[1][j], q[2][j]) for j, c in enumerate('xyz')), '| sits on', [k for k, c in CAR.items() if hit(q, c)] or 'NOTHING', '| BAD' if m else '', m or '', flush=True)
K = list(NODE); X_ = {k: set() for k in K}
for p, q in itertools.combinations(K, 2):
    same = spots.SPOTS[p[0]][p[1]][2] == spots.SPOTS[q[0]][q[1]][2]          # one place never holds two parts
    if p[0] != q[0] and (same or hit(NODE[p], NODE[q])): X_[p].add(q); X_[q].add(p)
for k in K: print('RESULT blocks', k, sorted('%s %d' % (p, i + 1) for p, i in X_[k]))
pickle.dump(dict(bad=sorted(bad), blocks={k: sorted(X_[k]) for k in K}), open(ROOT + '/work/fit.pickle', 'wb')); print('RESULT fit measured %.0f s, places that do not work: %d. Now run sets.py' % (time.time() - t0, len(bad)))
