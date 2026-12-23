"""Does the trick work on this ground? A slope slides when a car lands on it after enough time in the air.

  python source/avalanche.py        after shapes.py and ground.py. Three questions:
  1  how often does a slope go off by accident, and how long must a jump be so that it goes off on purpose
  2  how many surfers does one avalanche bury, when they walk like in the game: from the four entrances, most of them off the road and round to any side
  3  how much more time do towers have if surfers walk instead of sled"""
import csv, design, gzip, json, struct, sys
from concurrent.futures import ProcessPoolExecutor
from math import *
import numpy as np, roam
from numba import njit
plan = json.load(open('work/map.json')); SL = plan['slopes']; HALF = SL[0]['wide'] / 2; X0, X1, Y0, Y1 = plan['extent']
AXIS = np.array([(cos(radians(q['deg'])), sin(radians(q['deg'])), q['lip'], *q['snow'], q['foot']) for q in SL])       # direction, lip, loaded from, loaded to, stop: metres after the lip
FREE, GATES, R_GATE, AROUND, DETOUR = .75, 16, 80., 180., 1.7                                                                # how the game lets surfers leave the roads: CrowdWalk.cpp and WalkGrid.cpp
TEMPO = {'walk everywhere, 4 m/s': (4., 4.), 'sled at 7 m/s, walk the last 64 m': (7., 4.)}; HILL = 64.


def on(x, y, k, a, b):
    """Is this spot on slope k, between a and b metres after its lip?"""
    c, s, lip, *_ = AXIS[k]; u = lip - (x * c + y * s); return (u >= a) & (u <= b) & (abs(-x * s + y * c) <= HALF)


# ---- 1  Landings
def random_drives(job):
    v, seed, n = job; w = roam.load('work/collision.npz'); A = roam.args(w); G, lo = w['G'], w['lo']; g = np.random.default_rng(seed); out = []; sec = 0.
    while n:
        x, y, a = g.uniform(-280, 280), g.uniform(-235, 235), g.uniform(0, tau)
        if hypot(x / 300, y / 255) > .97 or not roam.clear(*A, np.array([[x, y, 0.]]))[0]: continue
        n -= 1; t = np.full((25 * 60, 4), np.nan); roam.drive(*A, x, y, a, v, 25., t, np.zeros((0, 2)), 13., -1., w['soft'], w['water']); t = t[~np.isnan(t[:, 0])]
        t = t[np.cumprod(np.hypot(t[:, 0] / 305, t[:, 1] / 260) < 1).astype(bool)]; sec += len(t) / 60
        if len(t) < 3: continue
        up = np.r_[False, t[:, 2] - np.array([roam.ground(G, lo, *q) for q in t[:, :2]]) > .12, False]; d = np.diff(up.astype(int)); start = np.nonzero(d == 1)[0]; end = np.nonzero(d == -1)[0]
        for i, j in zip(start, end):
            if j >= len(t): continue
            for k in range(len(SL)):
                if on(t[j, 0], t[j, 1], k, AXIS[k, 3], AXIS[k, 4]):
                    i_ = min(i, len(t) - 1); c, s, lip = AXIS[k, :3]; u = lip - (t[i_, 0] * c + t[i_, 1] * s); out.append(((j - i) / 60, float(abs(u) < 7 and abs(-t[i_, 0] * s + t[i_, 1] * c) < HALF + 2)))
    return out, sec


# ---- 2  Walking, with the grid that ground.py wrote
def grid():
    b = gzip.decompress(open('data/ground-ski.bin.gz', 'rb').read()); _, _, nx, ny, _, x0, y0, _ = struct.unpack('<4s7i', b[:32]); H = np.frombuffer(b, '<i2', nx * ny, 32).reshape(ny, nx) / 100.; shut = np.frombuffer(b, 'u1', nx * ny, 32 + 2 * nx * ny).reshape(ny, nx) > 0; return H, shut


@njit(cache=True)
def down(D, x, y, stop, most):
    """Straight down the field D from x, y until it's under `stop` metres."""
    out = np.zeros((most, 2)); ny, nx = D.shape
    for n in range(most):
        out[n, 0] = x; out[n, 1] = y; j = min(max(int(y + 290), 2), ny - 3); i = min(max(int(x + 340), 2), nx - 3)
        if D[j, i] < stop: return out[:n + 1]
        low = 1e9; bj = j; bi = i
        for a in range(-2, 3):
            for b in range(-2, 3):
                if D[j + a, i + b] < low: low = D[j + a, i + b]; bj = j + a; bi = i + b
        gx = bi + .5 - 340 - x; gy = bj + .5 - 290 - y; l = sqrt(gx * gx + gy * gy) + 1e-9; x += gx / l; y += gy / l
    return out


def fields():
    import grid as walking
    H, shut = grid(); ny, nx = H.shape; yy, xx = np.mgrid[0:ny, 0:nx]; none = np.zeros((4, ny, nx), bool); wet = np.zeros((ny, nx), bool); tank = np.hypot(xx + .5 - 340, yy + .5 - 290) <= 12
    return H, shut, none, wet, tank, walking


def gate_fields():
    H, shut, none, wet, tank, walking = fields(); D = walking.walk(H, shut, wet, tank, none); at = []
    for g in range(GATES): a = (g + .5) / GATES * tau; at.append((R_GATE * cos(a), R_GATE * sin(a)))
    F = []
    for x, y in at: s = np.zeros(H.shape, bool); s[int(y + 290), int(x + 340)] = True; F.append(walking.walk(H, shut, wet, s, none))
    return D, at, F


def crowd(D, at, F, wave_rows, open_, seed, wave):
    """Everybody of one wave: when they start, and their way metre by metre."""
    g = np.random.default_rng(seed); look = lambda M, p: M[int(np.clip(p[1] + 290, 0, 579)), int(np.clip(p[0] + 340, 0, 679))]; roads = [np.array(r)[::2, :2] for r in plan['roads']]; people = []
    for n, size, first, over in wave_rows:
        shift = g.integers(open_); groups = max(1, round(n / size))
        for q in range(groups):
            road = roads[(q + shift) % open_]; start = first + (q / (groups - 1) * over if groups > 1 else 0); free = g.random() < FREE * (.25 + .1 * wave if wave < 5 else 1.); leave = len(road) * g.uniform(.03, .5)
            if free:
                p = road[int(leave)]; mine = degrees(atan2(p[1], p[0])); c = []
                for k, z in enumerate(at): turn = abs((degrees(atan2(z[1], z[0])) - mine + 180) % 360 - 180); there, rest = look(F[k], p), look(D, z); c.append(0. if not isfinite(there + rest) or turn > AROUND or there + rest > look(D, p) * DETOUR + 40 else 1 - .6 * turn / 180)
                k = g.choice(GATES, p=np.array(c) / sum(c)); a = down(F[k], *p, 6., 900); path = np.vstack([road[:int(leave)], a, down(D, *a[-1], 13., 900)])
            else: path = road
            for i in range(int(size)):                           # a group walks side by side
                d = np.gradient(path, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; people.append((start + g.uniform(0, 2), path + np.c_[-d[:, 1], d[:, 0]] * g.uniform(-5, 5)))
    return people


def bury(job):
    """At every second of a wave: how many surfers stand on each slope between where a car lands and where the snow stops."""
    wave, open_, rows, seeds, tempo = job; D, at, F = gate_fields(); fast, slow = TEMPO[tempo]; out = []
    for seed in seeds:
        P = crowd(D, at, F, rows, open_, seed, wave); T = np.arange(0, 180.); C = np.zeros((len(SL), len(T))); ever = 0; last = []; alive = np.zeros(len(T))
        for t0, q in P:
            r = np.hypot(q[:, 0], q[:, 1]); step = np.linalg.norm(np.diff(q, axis=0, prepend=q[:1]), axis=1); t = t0 + np.cumsum(step / np.where(r > HILL, fast, slow)); last.append(t[-1] - t0); any_ = False; alive += (T >= t0) & (T <= t[-1]); i = np.searchsorted(t, T).clip(0, len(t) - 1); live = (T >= t0) & (T <= t[-1])
            for k in range(len(SL)): m = on(q[:, 0], q[:, 1], k, 20., AXIS[k, 5]); any_ |= bool(m.any()); C[k] += m[i] & live
            ever += any_
        busy = alive > .25 * alive.max(); out.append((ever / len(P), C.max(), C.max(0)[busy].mean(), len(P), alive.max(), np.median(last), np.sort(C.max(1))[::-1][1]))
    return wave, tempo, np.mean(out, 0)


if __name__ == '__main__':
    root = design.HERE.parents[2] / 'data'; W = [r for r in csv.DictReader(open(root / 'waves.csv', encoding='utf8')) if r['Mode'] == 'Normal' and r['Enemy'] in ('Surfer', 'SmallSurfer')]; S = {int(r['Wave']): int(r['RoadsOpen']) for r in csv.DictReader(open(root / 'wave_scaling.csv', encoding='utf8')) if r['Mode'] == 'Normal'}
    rows = {w: [(int(r['Count']), int(r['GroupSize']), float(r['StartSecond']), float(r['OverSeconds'])) for r in W if int(r['Wave']) == w] for w in S}
    with ProcessPoolExecutor(4) as pool:
        drives = {v: [pool.submit(random_drives, (v, s, 400)) for s in range(2)] for v in (16.7, 20.8, 26.4)}; walks = [pool.submit(bury, (w, S[w], rows[w], range(3), t)) for t in TEMPO for w in (1, 2, 4, 6, 8, 12, 14)]
        print('1  LANDINGS ON LOADED SNOW, by a car that drives around at random and never steers')
        for v, f in drives.items():
            L = [q for k in f for q in k.result()[0]]; sec = sum(k.result()[1] for k in f); a = np.array(L)
            print('   %d km/h, %.0f minutes: ' % (round(v * 3.6), sec / 60) + ', '.join('%.1f a minute after %.1f s in the air (%.0f%% of them over the lip)' % ((a[:, 0] >= s).sum() / sec * 60, s, 100 * a[a[:, 0] >= s, 1].mean() if (a[:, 0] >= s).any() else 0) for s in (1., 1.3, 1.6, 2.)))
        print('2  SURFERS UNDER ONE AVALANCHE, 20 m after the lip down to where it stops')
        for f in walks: w, t, (ever, most, mean, n, alive, sec, second) = f.result(); print('   wave %2d, %d roads, %-34s %3.0f of %3.0f surfers at the best moment (%.0f on the second-best slope), %4.1f on the fullest slope on average, %2.0f%% ever cross one, %3.0f s from start to tank' % (w, S[w], t + ':', most, n, second, mean, 100 * ever, sec))
