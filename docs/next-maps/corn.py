"""Do surfers really take the paths you flatten in the corn? A quick test on the sketch of Crop Circle County.

  python docs/next-maps/corn.py

Surfers walk like in docs/enemies-off-road.md: from their landing place to one of 16 gates around the tank. A tower with 36 m of range stands somewhere in the
corn, and the player drives one lane from the nearest landing place past it. How many of all surfers walk past the tower? Two rules are compared:
  faster   standing corn slows them down, so they take a flat way when it's quicker
  follow   they can't see over the corn, so whoever comes within 10 m of a flat way gets on it and stays, if it ends closer to the tank"""
import sys
import numpy as np
from math import cos, sin, pi, hypot, atan2
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
import layout as L

m = L.Corn(); Z = m.Z[::4, ::4]; X, Y = m.X[::4, ::4], m.Y[::4, ::4]; h, w = Z.shape; n = np.arange(h * w).reshape(h, w)
corn = m.corn(X, Y, 'tracks' in sys.argv); P = np.c_[X.ravel(), Y.ravel()]
at = lambda x, y: n[np.abs(m.gy[::4] - y).argmin(), np.abs(m.gx[::4] - x).argmin()]
gates = [(80 * cos(k * pi / 8), 80 * sin(k * pi / 8)) for k in range(16)]


def grid(speed, lane=None):
    cost = np.where(corn, 1 / speed, 1.)
    if lane is not None: cost[cKDTree(lane).query(P)[0].reshape(h, w) < 4] = 1.
    A, B, D = [], [], []
    for di, dj in ((0, 1), (1, 0), (1, 1), (1, -1)):
        a = (slice(0, h - di), slice(max(0, -dj), w - max(0, dj))); b = (slice(di, h), slice(max(0, dj), w - max(0, -dj)))
        A.append(n[a].ravel()); B.append(n[b].ravel()); D.append((np.hypot(4 * hypot(di, dj), Z[a] - Z[b]) * (cost[a] + cost[b]) / 2).ravel())
    return coo_matrix((np.concatenate(D), (np.concatenate(A), np.concatenate(B))), (h * w, h * w)).tocsr()


def share(G, tower, lane=None):
    """Share of walkers who come within 36 m of the tower. Gates on their own side are likelier, as in the plan."""
    _, back = dijkstra(G, directed=False, indices=[at(*g) for g in gates], return_predecessors=True); near = np.hypot(*(P - tower).T) < 36; got = all_ = 0.
    if lane is not None: gap, spot = cKDTree(lane).query(P); last = np.flatnonzero(np.hypot(*(lane - tower).T) < 36).max(); end = np.hypot(*lane[-1])
    for r in m.roads:
        s = at(*r[0]); a = atan2(r[0, 1], r[0, 0])
        for k, g in enumerate(gates):
            off = abs((k * pi / 8 - a + pi) % (2 * pi) - pi)
            if off > pi / 2 + .01: continue
            q = s; hit = False
            while q >= 0 and not hit:
                if lane is not None and gap[q] < 10 and end < np.hypot(*P[q]): hit = spot[q] <= last; break
                hit = near[q]; q = back[k, q]
            c = cos(off * .8); all_ += c; got += c * hit
    return got / all_


if __name__ == '__main__':
    rng = np.random.default_rng(3); towers = []
    while len(towers) < 10:
        a, d = rng.uniform(0, 2 * pi), rng.uniform(95, 150); t = np.array([d * cos(a), d * sin(a)])
        if m.slope()[tuple(q[0] for q in m.cell([t])[::-1])] < 12: towers.append(t)
    print('corn covers %.0f%% of the map' % (100 * corn[~(L.oval(X, Y, 0, 0, 312, 262) > 0)].mean()))
    lanes = []
    for t in towers:
        s = min((r[0] for r in m.roads), key=lambda p: np.hypot(*(p - t))); u = t / np.hypot(*t); lanes.append(L.curve([s, t + u * 6, u * 60]))
    for speed in (.8, .5):
        G = grid(speed); a = np.mean([share(G, t) for t in towers]); b = np.mean([share(grid(speed, l), t) for t, l in zip(towers, lanes)]); c = np.mean([share(G, t, l) for t, l in zip(towers, lanes)])
        print('corn at %.0f%% of walking speed: %.0f%% of all surfers pass the tower without a lane. With one: faster %.0f%%, follow %.0f%%' % (100 * speed, 100 * a, 100 * b, 100 * c))
