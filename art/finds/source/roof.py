"""Where the Golden Duck's throne stands on each car. A thin pole has to miss every weapon in every place, and the cushion has to sit above all of them.
Reads the sweeps (every part through all its clips) that more-weapons/source/places.py keeps in its work folder. Needs only NumPy. python roof.py"""
import glob, json, os, pickle, sys
import numpy as np
A = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); G = .04; POLE, SEAT, GAP = .12, .80, .12      # cell size, room around the pole, around the cushion, and above the highest part
CARS = {'buggy': (['more-weapons', 'last-weapons'], (-.75, .75), (-.55, 1.35), 1.95), 'monster-truck': (['monster-truck'], (-1.3, 1.3), (-.6, 2.5), 2.2), 'ice-cream-truck': (['ice-cream-truck'], (-1.4, 1.4), (-1.5, 2.6), 2.2)}
SW = {}
def sweep(n):
    if n not in SW:
        g = [f for d in ('more-weapons', 'super-weapons', 'last-weapons') for f in glob.glob(A + '/%s/work/sweeps/%s-*.pickle' % (d, n))]
        if not g: SW[n] = None; return None
        v, f = pickle.load(open(max(g, key=os.path.getmtime), 'rb')); v = np.array([tuple(p) for p in v], np.float32); t = np.array([(q[0], q[i], q[i + 1]) for q in f for i in range(1, len(q) - 1)]); p = v[t]; e = np.linalg.norm(p - p[:, [1, 2, 0]], axis=2).max(1); out = [v]
        for lo, hi, k in ((G, 2 * G, 2), (2 * G, 5 * G, 5), (5 * G, 12 * G, 12), (12 * G, 99, 30)):      # points closer together than one cell, so no thin plate is missed
            q = p[(e > lo) & (e <= hi)]
            if len(q): out += [(q[:, 0] * (k - i - j) + q[:, 1] * i + q[:, 2] * j) / k for i in range(k + 1) for j in range(k + 1 - i)]
        P = np.concatenate(out); SW[n] = P[np.unique(np.round(P / (G / 2)).astype(np.int32), axis=0, return_index=True)[1]]
    return SW[n]
def grid(car):
    files, X, Y, roof = CARS[car]; nx, ny = int((X[1] - X[0] + 2) / G), int((Y[1] - Y[0] + 2) / G); out = {}; miss = set()
    for f in files:
        for n, q in json.load(open(A + '/%s/places.json' % f))['parts'].items():
            P = sweep(n)
            if P is None: miss.add(n); continue
            for i, w in enumerate(q['places']):
                a = np.radians(w.get('turn_z', 0)); c, s = np.cos(a), np.sin(a); x = P[:, 0] * c - P[:, 1] * s + w['at'][0]; y = P[:, 0] * s + P[:, 1] * c + w['at'][1]; z = P[:, 2] + w['at'][2]; gx, gy = ((x - X[0] + 1) / G).astype(int), ((y - Y[0] + 1) / G).astype(int); ok = (gx >= 0) & (gx < nx) & (gy >= 0) & (gy < ny) & (z > roof - .1); top = np.zeros((nx, ny), np.float32); np.maximum.at(top, (gx[ok], gy[ok]), z[ok]); out['%s %d' % (n, i + 1)] = top
    return out, miss
def disk(r): k = int(np.ceil(r / G)); return [(i, j) for i in range(-k, k + 1) for j in range(-k, k + 1) if (i * i + j * j) ** .5 * G <= r + G / 2]
def spread(t, r): o = t.copy(); [np.maximum(o, np.roll(np.roll(t, i, 0), j, 1), out=o) for i, j in disk(r)]; return o
if __name__ == '__main__':
    for car in sys.argv[1:] or CARS:
        T, miss = grid(car); files, X, Y, roof = CARS[car]; names = list(T); near = {n: spread(t, POLE) > 0 for n, t in T.items()}; cnt = sum(near.values()); high = spread(np.max(list(T.values()), 0), SEAT); k = int(1 / G); C = cnt[k:-k, k:-k]; H = high[k:-k, k:-k]; print('==', car, len(names), 'places, not tested:', sorted(miss)); order = np.argsort(C.ravel() + H.ravel() * .01)[:4000]; seen = []
        for o in order:
            i, j = np.unravel_index(o, C.shape); x, y = X[0] + i * G, Y[0] + j * G
            if all((x - a) ** 2 + (y - b) ** 2 > .3 ** 2 for a, b in seen): seen.append((x, y)); print('  x %.2f y %.2f blocked by %d, highest part near %.2f' % (x, y, C[i, j], H[i, j]), [n for n in names if near[n][i + k, j + k]][:12])
            if len(seen) > 7: break
