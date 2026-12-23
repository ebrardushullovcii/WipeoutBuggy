"""Does the trick work on this ground? Driving flattens corn, and surfers follow what's flat.

  python source/corn.py [where the car drove.csv ...]

The csv holds round, wave, x, y, in the air, four times a second, from simulated rounds. The README says how to make one. Three questions:
  1  how much corn does a normal player flatten, if it stays flat for two waves
  2  how many surfers walk past a tower because you drove a lane past it, with different rules
  3  from the owner's camera, can you still see surfers, towers and lanes over the corn"""
import design, json, sys
from concurrent.futures import ProcessPoolExecutor
from math import *
import numpy as np
from numba import njit
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
plan = json.load(open('work/map.json')); land = np.load('work/map.npz'); Z, CORN = land['z'].astype(float), land['corn']; X0, X1, Y0, Y1 = plan['extent']; P = plan['corn']['patch']; ny, nx = CORN.shape
CX, CY = np.meshgrid(X0 + (np.arange(nx) + .5) * P, Y0 + (np.arange(ny) + .5) * P); C = np.c_[CX.ravel(), CY.ravel()]; H = map_coordinates(Z, [CY - Y0, CX - X0], order=1)
REACH, WIDE, CLEAR = 36., 3., design.CLEARING          # a tower's range, half the width a car flattens, where the corn ends round the tank


@njit(cache=True)
def field(cost, H, seed, only):
    """Cheapest way down to the seeds. cost is per metre, cells outside only are shut. Repeated sweeps, because the field is small."""
    ny, nx = H.shape; D = np.full((ny, nx), 1e9)
    for j in range(ny):
        for i in range(nx):
            if seed[j, i]: D[j, i] = 0.
    while True:
        change = 0.
        for turn in range(4):
            for jj in range(ny):
                for ii in range(nx):
                    j = jj if turn & 1 else ny - 1 - jj; i = ii if turn & 2 else nx - 1 - ii
                    if not only[j, i]: continue
                    for a in (-1, 0, 1):
                        for b in (-1, 0, 1):
                            v = j + a; u = i + b
                            if (a or b) and 0 <= v < ny and 0 <= u < nx and only[v, u]:
                                d = D[v, u] + sqrt(9. * (a * a + b * b) + (H[v, u] - H[j, i]) ** 2) * .5 * (cost[j, i] + cost[v, u])
                                if d < D[j, i] - 1e-6: change = max(change, D[j, i] - d); D[j, i] = d
        if change < .01: return D


@njit(cache=True)
def walk(x, y, D, F, notice, tx, ty, reach, longer):
    """One surfer, metre by metre, straight down the field D. Within notice metres of a flat way (F is finite) they get on it, if the rest of it isn't more than `longer` times their own. Metres walked and the nearest they came to the tower."""
    ny, nx = D.shape; near = 1e9; far = 0.; on = False
    for step in range(1500):
        r = sqrt(x * x + y * y); near = min(near, sqrt((x - tx) ** 2 + (y - ty) ** 2))
        if r < 67.: break
        j = min(max(int((y + 290) / 3), 1), ny - 2); i = min(max(int((x + 340) / 3), 1), nx - 2); gx = -x / r; gy = -y / r; best = 1e9
        if notice > 0:
            n = int(notice / 3) + 1
            for v in range(max(0, j - n), min(ny, j + n + 1)):
                for u in range(max(0, i - n), min(nx, i + n + 1)):
                    if F[v, u] > 1e8: continue
                    a = (u + .5) * 3 - 340 - x; b = (v + .5) * 3 - 290 - y; q = sqrt(a * a + b * b)
                    if q <= notice and .7 * q + F[v, u] < best and q + F[v, u] < longer * (r - 60.) + 6.: best = .7 * q + F[v, u]; gx = a; gy = b      # .7, so they go on along the lane and not to the spot where they stand
        if best > 1e8:
            low = D[j, i]
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    if D[j + a, i + b] < low: low = D[j + a, i + b]; gx = (i + b + .5) * 3 - 340 - x; gy = (j + a + .5) * 3 - 290 - y
        l = sqrt(gx * gx + gy * gy) + 1e-9; x += gx / l; y += gy / l; far += 1.
    return far, near


ways = lambda flat: field(np.ones(H.shape), H, flat & (np.hypot(CX, CY) < CLEAR + 5), flat | (np.hypot(CX, CY) < CLEAR + 5))      # the way to the clearing without leaving flat ground


def starts(): return [q[0][:2] for q in plan['roads']] * 15 + [(292 * cos(a), 247 * sin(a)) for a in np.linspace(0, tau, 180, endpoint=False)]


def lane(tower, kind):
    """What a player drives to bring people here. spoke: straight in from the edge, past the tower. hook: first a quarter of a circle across everybody's way, then in past the tower."""
    t = np.array(tower); r = hypot(*t); u = t / r; side = np.array([-u[1], u[0]]) * 14; a = atan2(u[1], u[0]); inner = [t + side + u * 8, u * (CLEAR - 6)]
    if kind == 'spoke': return design.curve([u * min(270, 1 / hypot(u[0] / 285, u[1] / 240)), *inner])
    R = min(max(r + 30, 150), 215); arc = np.array([(R * cos(a + k), R * sin(a + k)) for k in np.linspace(-pi / 4, pi / 4, 9)]); return np.vstack([design.curve(arc), design.curve([u * R, *inner])])


def past(i):
    """Share of all surfers who come within reach of tower square i, without a lane and with one, for each rule. Only those who start on the tower's half of the map could come by."""
    t = plan['sites'][i][1:3]; none = np.full(H.shape, 1e9); every = np.ones(H.shape, bool); seed = np.hypot(CX, CY) < CLEAR; S = starts(); out = {}

    def go(D, F, notice, longer=1.6): r = [walk(*s, D, F, notice, *t, REACH, longer) for s in S]; return np.mean([q[1] < REACH for q in r]), np.mean([q[0] for q in r]), max(q[0] for q in r)
    direct = field(np.ones(H.shape), H, seed, every); out['no lane'] = go(direct, none, 0.)
    for k in (2., 4.): out['no lane, corn costs %g times' % k] = go(field(np.where(CORN, k, 1.), H, seed, every), none, 0.)
    for kind in ('spoke', 'hook'):
        flat = (cKDTree(lane(t, kind)).query(C)[0] < WIDE).reshape(H.shape); F = ways(flat)
        for n, l in ((10, 1.6), (10, 2.5), (20, 2.5)): out['%s, follow from %d m, up to %g times as far' % (kind, n, l)] = go(direct, F, float(n), l)
        for k in (2., 4.): out['%s, corn costs %g times' % (kind, k)] = go(field(np.where(CORN & ~flat, k, 1.), H, seed, every), none, 0.)
    return out


def tracks(files):
    """Corn patches flat at the end of each wave: driven over in this wave or the one before, wheels on the ground."""
    share = []; last = None; near = np.hypot(CX, CY) < 150
    for f in files:
        q = np.loadtxt(f, delimiter=','); q = q[q[:, 4] == 0]
        for r in np.unique(q[:, 0]):
            m = q[q[:, 0] == r]
            for w in range(2, int(m[:, 1].max()) + 1):
                k = m[(m[:, 1] >= w - 1) & (m[:, 1] <= w), 2:4]; k = np.vstack([k + (np.roll(k, -1, 0) - k) * a for a in (0, .25, .5, .75)]) if len(k) > 1 else k                            # four spots per step
                flat = (cKDTree(k).query(C)[0] < WIDE).reshape(H.shape) & CORN; share.append((w, flat.sum() / CORN.sum(), (flat & near).sum() / (CORN & near).sum())); last = flat
    return np.array(share), last


def seen(height, mode, count=900):
    """The owner's camera sits 8.4 m behind the car and 4.7 m up. Share of surfers, and of lanes beside the car, that stick out of the corn or show through a gap, by distance."""
    g = np.random.default_rng(8); out = []; hh = lambda x, y: map_coordinates(Z, [np.atleast_1d(y) - Y0, np.atleast_1d(x) - X0], order=1, mode='nearest')
    tall = lambda x, y: CORN[np.clip(((y - Y0) / P).astype(int), 0, ny - 1), np.clip(((x - X0) / P).astype(int), 0, nx - 1)] * height
    for lo, hi in ((8, 20), (20, 40), (40, 70), (70, 110)):
        ok = 0
        for _ in range(count):
            a, r = g.uniform(0, tau), g.uniform(60, 220); x, y = r * cos(a), r * sin(a); q = g.uniform(0, tau); d = g.uniform(lo, hi); b = q + g.uniform(-.65, .65); ex, ey = x - 8.4 * cos(q), y - 8.4 * sin(q); ez = max(hh(x, y)[0] + 4.7, hh(ex, ey)[0] + 1.6); tx, ty = x + d * cos(b), y + d * sin(b)
            top = {'head': 1.75, 'board': 3.3, 'ground': .1}[mode]; tz = hh(tx, ty)[0] + top; n = int(d * 2); s = np.linspace(0, 1, n + 2)[1:-1]; px, py = ex + (tx - ex) * s, ey + (ty - ey) * s; line = ez + (tz - ez) * s; g_ = hh(px, py); stand = tall(px, py) * (np.hypot(px - x, py - y) > 4) * (np.hypot(px - tx, py - ty) > (3. if mode == 'ground' else .6)); ok += (line > g_ + stand).all()
        out.append(ok / count)
    return out


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as pool:
        far = [i for i, q in enumerate(plan['sites']) if hypot(q[1], q[2]) > 75]; jobs = pool.map(past, far); eyes = {(h, m): pool.submit(seen, h, m) for h in (2.6, 2., 1.5, 1.1) for m in ('head', 'board', 'ground')}
        if sys.argv[1:]:
            s, last = tracks(sys.argv[1:]); print('1  FLAT CORN AT THE END OF A WAVE, %d waves' % len(s))
            for w in (2, 5, 8, 11, 15): k = s[s[:, 0] == w]; print('   wave %2d: %.0f%% of all corn, %.0f%% within 150 m of the tank' % (w, 100 * k[:, 1].mean(), 100 * k[:, 2].mean())) if len(k) else None
            np.save('work/flat.npy', last)
        print('2  SURFERS WHO COME WITHIN %d M OF A TOWER, over %d squares and %d surfers from all sides' % (REACH, len(far), len(starts()))); all_ = list(jobs)
        for k in all_[0]: q = np.array([o[k] for o in all_]); print('   %-48s %3.0f%%, at worst %.0f%%, and they walk %.0f m, at most %.0f' % (k, 100 * q[:, 0].mean(), 100 * q[:, 0].min(), q[:, 1].mean(), q[:, 2].max()))
        print('3  WHAT THE CAMERA SEES in corn of this height, at 8 to 20, 20 to 40, 40 to 70 and 70 to 110 m')
        for (h, m), f in eyes.items(): print('   %.1f m, %-26s %s' % (h, {'head': 'a surfer\'s head', 'board': 'the tip of a board, 3.3 m', 'ground': 'a flat lane'}[m], '  '.join('%3.0f%%' % (100 * v) for v in f.result())))
