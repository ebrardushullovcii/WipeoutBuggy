"""Where the aerial stands on each car: python places.py find <car> [size ...]  lists the best spots, clear of all 41 weapon parts in all their places, the car and ten drivers.
python places.py check  tests the chosen ones in SPOTS again and writes ../places.json. Needs the cubes from space.py."""
import json, os, random, sys
import numpy as np
from math import cos, sin, radians, atan2, degrees, asin
SRC = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(SRC); ART = os.path.dirname(ROOT) + '/'; W = ROOT + '/work/space/'; sys.dont_write_bytecode = True
sys.path.insert(0, ART + 'car-places/source'); from parts import PARTS, gone; import spots
CELL = .04; LOW = np.array((-3, -1., 0.)); SHAPE = (150, 145, 140)
CARS = ('hero-buggy', 'monster-truck', 'ice-cream-truck', 'tow-truck', 'motorcycle', 'shopping-cart')
LIST = {c: ART + (spots.CARS[c]['list'] or 'motorcycle/places.json') for c in CARS}
# ------------------------------------------------------------------ the room the aerial needs
HEIGHT, HOOKS, BACK = 1.6, (.50, .70, .90, 1.10, 1.30, 1.50), .22          # BACK: how far the tip already leans back at rest


def curve(s, bx=0, by=0):
    """A point on the aerial, s from 0 at the foot to 1 at the tip, and how far wind and curves push the tip."""
    y = BACK + by; return np.array((bx * s * s, y * s * s, HEIGHT * s - .55 * (bx * bx + y * y) / HEIGHT * s ** 3))
def needs(turn, size=1, first=0):
    """Points in everything that swings: the pole, and six charms at level 3, for a car that brakes, drives fast and turns."""
    P = []; a = radians(turn); c, s = cos(a), sin(a)
    u, v = [q.ravel() for q in np.meshgrid(np.arange(-.33, .331, .03), np.arange(-.12, .301, .03))]          # deeper behind, where the notepad flips open
    flat = np.stack((u * c - v * s, u * s + v * c, 0 * u), 1)
    for bx, by in ((0, 0), (0, .20), (0, .42), (0, -.20), (.12, .1), (-.12, .1)):
        for q in np.arange(0, 1.001, .018):
            p = curve(q, bx, by); P.append(p + [[x, y, 0] for x in (-.025, .025) for y in (-.025, .025)])
            if HOOKS[first] - .43 <= HEIGHT * q <= HOOKS[-1]: P.append(flat + p)
    return np.unique(np.floor(np.concatenate(P) * size / CELL).astype(int), axis=0)


# ------------------------------------------------------------------ the cars with all parts
def rot(a): c, s = cos(radians(a)), sin(radians(a)); return np.array(((c, s, 0), (-s, c, 0), (0, 0, 1)))
def grid(p): i = np.floor((p - LOW) / CELL).astype(int); return np.unique(i[((i >= 0) & (i < SHAPE)).all(1)], axis=0)
def cubes(n): z = np.load(W + n + '.npz'); return {k: (z[k] + .5) * .02 for k in z.files}
def stands(n, q, each, Q, S):
    k = Q['size']; p = np.array(q['at'])
    if n == 'SawFish': return np.concatenate([S['a'] * k @ rot(h['turn_z']) + h['at'] for h in each])
    if n in ('Ant_L', 'WaveTaps'): k *= Q.get('lamp', 1) if n == 'Ant_L' else 1; return np.concatenate([S['a'] * k + p, S['b'] * k + p * (-1, 1, 1)])
    if n == 'TsunamiFlippers' and q['at'][0]: return S['a'] * k + np.where(S['a'][:, :1] > 0, p, p * (-1, 1, 1))
    return S['a'] * k @ rot(q['turn_z']) + p


class Car:
    def __init__(s, car):
        s.Q = Q = spots.CARS[car]; s.L = L = json.load(open(LIST[car]))['parts']; s.K = [(n, i) for n in PARTS for i in range(len(L[n]['places']))]; s.body, s.mov = np.zeros(SHAPE, bool), np.zeros(SHAPE, bool); s.bits = np.zeros((*SHAPE, (len(s.K) + 63) // 64), np.uint64); m = 0
        for n, c in cubes('car-' + car).items(): (s.body if n.startswith('body') else s.mov)[tuple(grid(c).T)] = True
        for n in PARTS:
            S = cubes(n)
            if n == 'BabySeat': S['a'] = np.concatenate((S['a'], cubes('TowerBabies')['a']))
            for q in L[n]['places']: s.bits[(*grid(stands(n, q, L[n].get('each'), Q, S)).T, m // 64)] |= np.uint64(1) << np.uint64(m % 64); m += 1
        D = json.load(open(ART + 'finds/duck-places.json'))['cars'].get('buggy' if car == 'hero-buggy' else car); s.duck = np.zeros(SHAPE, bool)
        if D:           # the Golden Duck, when it rides along
            d = cubes('duck'); s.duck[tuple(grid(np.concatenate((d['throne'] + D['throne'], d['duck'] + D['duck'], np.array(D['foot']) + [(x, y, z) for x in (-.05, 0, .05) for y in (-.05, 0, .05) for z in np.arange(0, D['pole_m'], .03)]))).T)] = True
        racks = cubes('racks') if car == 'motorcycle' else {}
        for n, c in racks.items():
            for m, (p, i) in enumerate(s.K):
                if n in L[p]['places'][i].get('needs', ()): s.bits[(*grid(c).T, m // 64)] |= np.uint64(1) << np.uint64(m % 64)
    def sets(s, count):
        """Random sets of six, placed the way the game does it: the first place that nothing blocks, and if that fails, the others move."""
        g = random.Random(4); at = {k: i for i, k in enumerate(s.K)}; out = np.zeros((count, len(s.K)), bool); ban = {(n, i): set(q['blocked_by']) for n in PARTS for i, q in enumerate(s.L[n]['places'])}
        def solve(T, got=()):
            if len(got) == len(T): return got
            for i in range(len(s.L[T[len(got)]]['places'])):
                if not any('%s %d' % (T[j], got[j] + 1) in ban[T[len(got)], i] for j in range(len(got))):
                    r = solve(T, got + (i,))
                    if r is not None: return r
        for c in range(count):
            T = []
            while len(T) < 6:
                n = g.choice(list(PARTS))
                if n not in T and not any(n in gone(m) or m in gone(n) for m in T): T.append(n)
            for n, i in zip(T, solve(T)): out[c, at[n, i]] = True
        return out
    def test(s, feet, E):
        """For each foot: cubes of the car and of moving things in the way, and which places of weapons."""
        up = E[:, 2] >= 2; B, M, X = [], [], []
        for i in range(0, len(feet), 60):
            J = np.clip(feet[i:i + 60, None] + E[None] + (0, 0, 1), 0, np.array(SHAPE) - 1); a = (J[..., 0], J[..., 1], J[..., 2]); B.append((s.body[a] & up).sum(1)); M.append(s.mov[a].sum(1)); X.append(np.bitwise_or.reduce(s.bits[a], 1))
        X = np.concatenate(X); return np.concatenate(B), np.concatenate(M), np.unpackbits(X.view(np.uint8), axis=1, bitorder='little')[:, :len(s.K)].astype(bool)


def find(car, sizes):
    C = Car(car); R = C.sets(3000); I = np.argwhere(C.body); I = I[~C.body[I[:, 0], I[:, 1], np.minimum(I[:, 2] + 1, SHAPE[2] - 1)]]; P = LOW + (I + .5) * CELL; cam = C.Q['cam']; I = I[(P[:, 1] > .2) & (P[:, 2] > .4)]
    for size in sizes:
        size = size * C.Q['size']; out = []
        for turn in (0, 45, 90, 135):
            b, m, X = C.test(I, needs(turn, size)); hurt = (R @ X.T.astype(np.float32) > 0).mean(0) if len(I) else []
            for i in range(len(I)):
                p = LOW + (I[i] + .5) * CELL; side = abs(degrees(atan2(p[0] - cam[0], cam[1] - p[1]))); top = degrees(asin((p[2] + 1.6 * size - cam[2]) / max(2, cam[1] - p[1]))) if cam[1] - p[1] > 2 else 9
                out.append((b[i] * .01 + m[i] * .05 + hurt[i] * 2 + max(0, 12 - side) * .02 + max(0, top + 4) * .02, turn, p.round(2).tolist(), int(b[i]), int(m[i]), round(float(hurt[i]), 3), int(X[i].sum()), round(side), round(top)))
        out.sort(key=lambda q: q[0]); got = []
        for o in out:
            if all(np.linalg.norm(np.subtract(o[2], q[2])) > .25 for q in got): got.append(o)
            if len(got) == 9: break
        print(car, 'size %.2f' % size, ' score, turn, foot, car, moving, share of sets in the way, places in the way, degrees off the middle, top above the horizon'); [print('  %.2f' % o[0], *o[1:]) for o in got]; sys.stdout.flush()


def stem(a, b):
    n = max(2, int(np.linalg.norm(np.subtract(b, a)) / .03)); return np.unique(np.concatenate([np.floor((np.asarray(a) + (np.subtract(b, a)) * t + [(x, y, 0) for x in (-.03, .03) for y in (-.03, .03)] - LOW) / CELL).astype(int) for t in np.linspace(0, 1, n)]), axis=0)


def tall(car, size, box, lean=.30, step=.08, most=.004):
    """The same with a longer foot: a bare rod that leans up to where there is room. box: x0 x1 y0 y1 z0 z1 of its upper end."""
    C = Car(car); R = C.sets(3000).astype(np.float32); size *= C.Q['size']; g = np.stack(np.meshgrid(*[np.arange(box[2 * k], box[2 * k + 1] + .01, step) for k in range(3)], indexing='ij'), -1).reshape(-1, 3); I = np.floor((g - LOW) / CELL).astype(int); out = []; top = C.body & ~np.roll(C.body, -1, 2); foot = np.argwhere(top); cam = C.Q['cam']; full = np.unpackbits
    for turn in (0,):
        E = needs(turn, size); b, m, X = C.test(I, E); hurt = (R @ X.T.astype(np.float32) > 0).mean(0); duck = np.array([C.duck[tuple(np.clip(q + E + (0, 0, 1), 0, np.array(SHAPE) - 1).T)].any() for q in I])
        for i in np.flatnonzero((hurt <= most) & (b < 3) & (m == 0) & ~duck):
            p = LOW + (I[i] + .5) * CELL; f = LOW + (foot + .5) * CELL; d = f - p; k = np.flatnonzero((np.hypot(d[:, 0], d[:, 1]) < lean * -d[:, 2]) & (d[:, 2] < -.02) & (d[:, 2] > -1.6)); k = k[np.argsort(-d[k, 2])][:60]; best = None
            for j in k:
                q = stem(f[j] + (0, 0, .08), p); q = q[(q < SHAPE).all(1)]; t = tuple(q.T)
                if C.body[t].any() or C.mov[t].any() or C.duck[t].any(): continue
                w = full(np.bitwise_or.reduce(C.bits[t], 0).view(np.uint8), bitorder='little')[:len(C.K)].astype(np.float32); h = float((R @ np.maximum(w, X[i]) > 0).mean())
                if h <= most: best = f[j], h, int(np.maximum(w, X[i]).sum()); break
            if best: side = abs(degrees(atan2(p[0] - cam[0], cam[1] - p[1]))); up = degrees(asin((p[2] + 1.6 * size - cam[2]) / (cam[1] - p[1]))); out.append((max(0, 14 - side) * .02 + max(0, up + 6) * .02 + (p[2] - best[0][2]) * .05 + best[1] * 5 + min(5, best[2]) * .03, turn, best[0].round(2).tolist(), p.round(2).tolist(), best[2], round(best[1], 4), round(side), round(up)))
    out.sort(key=lambda q: q[0]); print(car, size, len(out), 'score, turn, foot, upper end, places in the way, share of sets in the way, degrees off the middle, top above the horizon'); [print('  %.2f' % o[0], *o[1:]) for o in out[:14]]


# foot: where the rod stands on the car. top: its upper end, where the aerial begins. size: how big aerial and charms are drawn
SPOTS = {
    'hero-buggy': dict(foot=(.42, .42, 1.98), top=(.98, .54, 2.74), size=.65, where='Left edge of the roof, behind the seats'),
    'monster-truck': dict(foot=(-1.54, .86, 2.10), top=(-1.62, .94, 2.34), size=.8, where='Right bed rail, front'),
    'ice-cream-truck': dict(foot=(1.22, 2.42, 1.38), top=(1.42, 2.82, 2.02), size=.75, where='Rear left corner'),
    'tow-truck': dict(foot=(-1.62, .70, 1.34), top=(-1.98, .74, 2.02), size=.8, where='Right side, behind the door'),
    'motorcycle': dict(foot=(-.30, 1.30, 1.02), top=(-.78, 1.62, 1.86), size=.62, where='Right side of the tail'),
    'shopping-cart': dict(foot=(.62, 1.82, .98), top=(1.42, 2.42, 2.42), size=.75, where='Rear left corner'),
}
def check(cars):
    """Every chosen spot against everything again. Writes ../places.json when all six have been through."""
    for car in cars:
        C = Car(car); Q = SPOTS[car]; f, p, size = np.array(Q['foot']), np.array(Q['top']), Q['size']; E = needs(0, size); I = np.floor((p - LOW) / CELL).astype(int)[None]; b, m, X = C.test(I, E); q = stem(f + (0, 0, .08), p); t = tuple(q.T)
        w = np.unpackbits(np.bitwise_or.reduce(C.bits[t], 0).view(np.uint8), bitorder='little')[:len(C.K)].astype(bool) | X[0]; R = C.sets(20000); G = grid(np.argwhere(C.body) * CELL + LOW + .02); near = np.linalg.norm(np.argwhere(C.body) * CELL + LOW + .02 - f, axis=1).min(); duck = C.duck[tuple(np.clip(I + E + (0, 0, 1), 0, np.array(SHAPE) - 1).T)].any() or C.duck[t].any()
        r = dict(places_in_the_way=['%s: %s' % (C.K[i][0], C.L[C.K[i][0]]['places'][C.K[i][1]]['name']) for i in np.flatnonzero(w)], places=len(C.K), sets_in_the_way=int((R @ w.astype(int) > 0).sum()), sets=20000, car=int(b[0] + C.body[t].sum()), moving_and_drivers=int(m[0] + C.mov[t].sum()), duck=bool(duck), foot_to_car=round(float(near), 3)); json.dump(r, open(W + 'check-%s.json' % car, 'w')); print(car, r, flush=True)
    if all(os.path.exists(W + 'check-%s.json' % c) for c in CARS):
        out = {}
        for car, Q in SPOTS.items():
            d = np.subtract(Q['top'], Q['foot']); n = float(np.linalg.norm(d)); out[car] = dict(where=Q['where'], foot=Q['foot'], rod_m=round(n, 3), rod_turn=[round(degrees(atan2(-d[1], float(np.hypot(d[0], d[2])))), 2), round(degrees(atan2(d[0], d[2])), 2), 0], aerial=Q['top'], size=Q['size'])
        json.dump({'note': 'Car space, Blender axes, metres, degrees (Euler XYZ), +X is the left side. Stand Aerial_Rod on foot, turn it by rod_turn and stretch it in Z to rod_m. The aerial stands on its upper end at aerial, not turned, and is drawn size times as big, charms included.', 'cars': out}, open(ROOT + '/places.json', 'w'), indent=1); print('written')


if __name__ == '__main__' and sys.argv[1] == 'find': find(sys.argv[2], [float(q) for q in sys.argv[3:]] or [1, .8])
elif __name__ == '__main__' and sys.argv[1] == 'tall': tall(sys.argv[2], float(sys.argv[3]), [float(q) for q in sys.argv[4:10]], *[float(q) for q in sys.argv[10:12]])
elif __name__ == '__main__' and sys.argv[1] == 'check': check(sys.argv[2:] or CARS)
