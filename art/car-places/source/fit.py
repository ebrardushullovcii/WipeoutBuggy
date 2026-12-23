"""fit.py <car>: every part in every place on one car, through all its clips, on real triangles: against the body, everything that moves, all ten drivers and each other.
Looks for places for the newest parts around the car's flat spots and measures how much of the view each place costs. Then sets.c tries every set of six. Writes ../work/fit_<car>.json"""
import hashlib, itertools, json, os, pickle, subprocess, sys, time
import numpy as np
from math import radians, cos, sin, pi
from mathutils.bvhtree import BVHTree
from mathutils import Vector
SRC = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SRC); sys.dont_write_bytecode = True
from parts import PARTS, gone
import spots
ROOT = os.path.dirname(SRC); ART = os.path.dirname(ROOT); W = ROOT + '/work/'; A = sys.argv[sys.argv.index('--') + 1:]; car = A[0]; Q = spots.CARS[car]; SIZE = Q['size']; T0 = time.time()
MP = W + 'pairs_%s.pickle' % car; MEM = pickle.load(open(MP, 'rb')) if os.path.exists(MP) else {}


class Node:
    """A shape in pieces of 1500 triangles, each with its own box, so a question ends at the first contact."""
    def __init__(s, v, f, key=''): s.v, s.f, s.lo, s.hi, s.t, s.q = np.asarray(v, np.float32), f, v.min(0), v.max(0), None, None; s.key = hashlib.md5(key.encode() + np.round(np.r_[s.lo, s.hi], 4).tobytes() + str(len(f)).encode()).hexdigest()
    def pieces(s):
        if s.t is None:
            s.t = []; c = s.v[s.f].mean(1); o = np.lexsort((np.floor(c[:, 2] / .4), np.floor(c[:, 1] / .4), np.floor(c[:, 0] / .4))); f = s.f[o]
            for i in range(0, len(f), 1500): u, inv = np.unique(f[i:i + 1500], return_inverse=True); w = s.v[u]; s.t.append((BVHTree.FromPolygons(w.tolist(), inv.reshape(-1, 3).tolist()), w.min(0), w.max(0)))
            g = f[::61]; u, inv = np.unique(g, return_inverse=True); s.q = BVHTree.FromPolygons(s.v[u].tolist(), inv.reshape(-1, 3).tolist())
        return s.t
def near(a, b): return (a[-2] < b[-1]).all() and (b[-2] < a[-1]).all()
def hit(a, b):
    if not ((a.lo < b.hi).all() and (b.lo < a.hi).all()): return False
    k = min(a.key, b.key) + max(a.key, b.key)
    if k not in MEM: p, q = a.pieces(), b.pieces(); MEM[k] = bool(a.q.overlap(b.q)) or any(near(x, y) and x[0].overlap(y[0]) for x in p for y in q)
    return MEM[k]
def load(n): z = np.load(W + 'part_%s.npz' % n); return z['v'].astype(np.float64), z['f']
def turn(v, a): c, s = cos(radians(a)), sin(radians(a)); return v @ np.array(((c, s, 0), (-s, c, 0), (0, 0, 1)))
def merge(L): k = 0; V, F = [], []; [(V.append(v), F.append(f + k), k := k + len(v)) for v, f in L]; return np.concatenate(V), np.concatenate(F)
def only(v, f, keep): m = keep(v)[f].all(1); u, inv = np.unique(f[m], return_inverse=True); return v[u], inv.reshape(-1, 3)


def coarse(v, f, c):
    t = v[f]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); k = np.column_stack((np.round(t.mean(1) / c).astype(int), np.abs(n).argmax(1), np.linalg.norm(n, axis=1) > .003)); _, i = np.unique(k, axis=0, return_index=True); u, inv = np.unique(f[np.sort(i)], return_inverse=True); return v[u], inv.reshape(-1, 3)
SHAPE = {n: load(n) for n in PARTS}
if Q.get('coarse'): SHAPE = {n: coarse(*q, Q['coarse']) for n, q in SHAPE.items()}       # hundreds of places at once would fill the memory
SAW = only(*SHAPE['SawFish'], lambda v: (v[:, 0] > 0) & (v[:, 1] < 0)); SAW = SAW[0] - np.array((1.19, -1.045, .493)), SAW[1]
ANT = only(*SHAPE['Ant_L'], lambda v: v[:, 0] > -.493); TAP = only(*SHAPE['WaveTaps'], lambda v: v[:, 0] > -1.12); TAP_R = only(*SHAPE['WaveTaps'], lambda v: v[:, 0] <= -1.12); TAP_R = TAP_R[0] + (2.24, 0, 0), TAP_R[1]
def shape(n, p, a):
    """The part in this place. Pairs are drawn twice, saw fish once per hub."""
    p = np.array(p, float)
    if n == 'SawFish': return merge([(turn(SAW[0] * SIZE, r) + np.array(h), SAW[1]) for h, r in Q['hubs']])
    if n in ('Ant_L', 'WaveTaps'): (v, f), (w, g) = (ANT, ANT) if n == 'Ant_L' else (TAP, TAP_R); k = SIZE * (Q.get('lamp', 1) if n == 'Ant_L' else 1); return merge([(v * k + p, f), (w * k + p * (-1, 1, 1), g)])
    v, f = SHAPE[n]
    if n == 'TsunamiFlippers' and p[0]: return v * SIZE + np.where(v[:, :1] > 0, p, p * (-1, 1, 1)), f      # x is how far each half moves outwards
    return turn(v * SIZE, a) + p, f
RACK = {k: ((r := np.load(W + 'rack_%s%s.npz' % (Q.get('racks', ''), k)))['v'].astype(float), r['f']) for q in Q.get('rack', {}).values() for k in q}
z = np.load(W + 'car_%s.npz' % car); CAR = {}
for k in z.files:
    if k.endswith('|v'): n = k[:-2]; CAR[n] = Node(z[k], z[n + '|f'], n)
body = [c for n, c in CAR.items() if n.startswith('body')]; moving = {n: c for n, c in CAR.items() if not n.startswith('body')}
EYE = [(Vector(Q['eye']), az, el) for az in np.linspace(-24, 24, 13) for el in np.linspace(-13, 5, 8)]; CAM = [(Vector(Q['cam']), az, el) for az in np.linspace(-13, 13, 14) for el in np.linspace(-10, -1.5, 8)]
def ray(az, el): a, e = radians(az), radians(el); return Vector((sin(a) * cos(e), -cos(a) * cos(e), sin(e)))
def view(node, rays): t = node.pieces(); return sum(any(x[0].ray_cast(o, ray(a, e), 40)[0] for x in t) for o, a, e in rays) / len(rays)


def judge(n, p, a):
    """The place, what it bumps into, and how many of its triangles are inside the car more than a hand above its foot."""
    v, f = shape(n, p, a); q = Node(v, f, n); ride = Q.get('rides', {}).get(n, 'wheel' if n == 'SawFish' else '-').split(); bad = [m for m, c in moving.items() if not any(r in m for r in ride) and hit(q, c)]; return q, bad
def inside(n, p, a):
    v, f = shape(n, p, a); g = f[(v[f][:, :, 2] > p[2] + .09 * SIZE).all(1)]; u, inv = np.unique(g, return_inverse=True); q = Node(v[u], inv.reshape(-1, 3), n + ' upper'); return any(hit(q, c) for c in body)
R_ = Q.get('reach', .36)
def search(n, p, a):
    """The nearest clean place around a flat spot, up to 36 cm away."""
    d = sorted(((dx, dy, dz) for dx in np.arange(-R_, R_ + .01, .06) for dy in np.arange(-R_, R_ + .01, .06) for dz in (0, .06)), key=lambda q: q[0] ** 2 + q[1] ** 2 + 3 * q[2] ** 2 + (.02 if q[0] and not p[0] else 0))
    for q in d:
        t = tuple(round(float(x + y), 3) for x, y in zip(p, q))
        if not judge(n, t, a)[1] and not inside(n, t, a): return t


L = json.load(open(ART + '/' + Q['list']))['parts'] if Q['list'] else {}; PL = {n: [(tuple(s['at']), s['turn_z'], s['name']) for s in L[n]['places']] for n in PARTS if n in L}; NEED = {(n, s['name']): s['needs'] for n in L for s in L[n]['places'] if s.get('needs')}
if car == 'hero-buggy': PL.update({n: [(tuple(s['at']), s['turn_z'], s['name']) for s in q['places']] for n, q in json.load(open(ART + '/last-weapons/places.json'))['parts'].items()})
for n, q in Q.get('add', {}).items(): PL[n] = PL.get(n, []) + list(q)
old = {n: len(q) for n, q in PL.items()}
if 'new' not in A and os.path.exists(W + 'found_%s.json' % car): FOUND = json.load(open(W + 'found_%s.json' % car))
else: FOUND = {}
for n in Q['look']:
    if n in old and n not in Q.get('more', ()): continue
    got = []
    for name, (p, a) in Q['flat'].items():
        if name not in Q.get('only', {}).get(n, (name,)): continue        # too big for a single crate
        k = '%s|%s|%s' % (n, p, a)
        if k not in FOUND: a_ = (a + spots.FOR.get(n, 0)) % 360; a_ = a_ - 360 if a_ > 180 else a_; z_ = .16 if n == 'Snowman' else .12 if n in ('SauceDancer', 'HotSauce') else 0; t = search(n, (p[0], p[1], p[2] + z_), a_); FOUND[k] = t and [t, a_]
        if FOUND[k] and name not in [q[2] for q in PL.get(n, [])]: got.append((tuple(FOUND[k][0]), FOUND[k][1], name))
    PL[n] = PL.get(n, []) + got
for n, rows in Q.get('special', {}).items():
    PL[n] = []
    for name, tries in rows:
        ok = [(sum(map(bool, (judge(n, p, a)[1], n != 'SawFish' and inside(n, p, a)))), i) for i, (p, a) in enumerate(tries)]; b = min(ok); PL[n].append((*tries[b[1]], name)); print('RESULT special', n, name, tries[b[1]], 'clean' if not b[0] else 'touches')
json.dump(FOUND, open(W + 'found_%s.json' % car, 'w')); print('RESULT looked for places %.0f s' % (time.time() - T0), flush=True); NODE, INFO, DROP = {}, {}, []
for n in PARTS:
    row = []
    for i, (p, a, w) in enumerate(PL.get(n, [])):
        q, bad = judge(n, p, a); e = dict(at=p, turn=a, name=w, bad=bad, cam=round(view(q, CAM), 2), eye=round(view(q, EYE), 2), old=i < old.get(n, 0)); mine = n in spots.NEWEST or not e['old']
        # a single place has to do, even if a big driver brushes against it. Otherwise nobody gets touched, and nothing new hides the road
        only_one = len(PL[n]) == 1
        if bad and not only_one or mine and (e['eye'] > .45 or e['cam'] > .25): DROP.append('%s: %s%s' % (n, w, ' (%s)' % ', '.join(x.split(' ', 1)[1] for x in bad) if bad else ' (view)')); continue
        row.append((q, e, mine))
    if row and row[0][2]: row.sort(key=lambda r: round(2 * r[1]['cam'] + r[1]['eye'], 1))
    PL[n] = [(r[1]['at'], r[1]['turn'], r[1]['name']) for r in row]
    for i, (q, e, _) in enumerate(row):
        rk = Q.get('rack', {}).get(e['name'], ()); e['racks'] = list(NEED.get((n, e['name']), ['Rack_' + k for k in rk])); NODE[n, i], INFO[n, i] = q, e
print('RESULT left out', DROP)
pickle.dump(MEM, open(MP, 'wb'))
for n in PARTS:
    print('RESULT %-15s' % n, ' | '.join('%s%s cam %d%% eye %d%%%s' % ('' if INFO[n, i]['old'] else '+', INFO[n, i]['name'], 100 * INFO[n, i]['cam'], 100 * INFO[n, i]['eye'], ' BAD ' + ','.join(x.split(' ', 1)[1] for x in INFO[n, i]['bad']) if INFO[n, i]['bad'] else '') for i in range(len(PL.get(n, [])))) or 'NO PLACE')
print('RESULT judged %.0f s' % (time.time() - T0), flush=True); K = list(NODE); X = {k: set() for k in K}; RN = {k: Node(*q, 'rack ' + k) for k, q in RACK.items()}
def clash(a, b):
    ra, rb = [[r[5:] for r in INFO[k]['racks']] for k in (a, b)]; return hit(NODE[a], NODE[b]) or any(hit(NODE[a], RN[r]) for r in rb if r not in ra) or any(hit(NODE[b], RN[r]) for r in ra if r not in rb)
for a, b in itertools.combinations(K, 2):
    if a[0] != b[0] and b[0] not in gone(a[0]) and a[0] not in gone(b[0]) and clash(a, b): X[a].add(b); X[b].add(a)
pickle.dump(MEM, open(MP, 'wb')); print('RESULT compared %d places %.0f s' % (len(K), time.time() - T0), flush=True)
names = [n for n in PARTS if any(k[0] == n for k in K)]; order = [k for n in names for k in K if k[0] == n]; at = {k: i for i, k in enumerate(order)}; inp = ['%d %d' % (len(names), len(order))]
for n in names: m = [at[k] for k in order if k[0] == n]; inp.append('%d %d' % (m[0], len(m)))
inp += [' '.join(str(int(b in gone(a))) for b in names) for a in names] + ['%d %s' % (len(X[k]), ' '.join(str(at[b]) for b in X[k])) for k in order]
r = subprocess.run([W + 'sets'], input='\n'.join(inp), capture_output=True, text=True).stdout.splitlines(); F = [tuple(names[int(i)] for i in l.split()[1:]) for l in r if l.startswith('F ')]; IN = sorted(((int(l.split()[2]), names[int(l.split()[1])]) for l in r if l.startswith('IN')), reverse=True)
json.dump(dict(car=car, places={n: [dict(INFO[n, i], blocked=sorted('%s|%d' % b for b in X.get((n, i), ()))) for i in range(len(PL.get(n, [])))] for n in PARTS}, fails=F[:200]), open(W + 'fit_%s.json' % car, 'w'))
print('RESULT', car, [l for l in r if l.startswith('SETS')], 'parts', len(names), 'missing', [n for n in PARTS if n not in names], '| most in failures', IN[:10] if F else '-', '|', F[:4], '%.0f s' % (time.time() - T0))
