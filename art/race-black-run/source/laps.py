"""Drive Black Run with the game's own driving code (source/car), with normal gravity and with gravity that fades on the last 600 m.
The road is a height map without houses and gates, in two halves because of the bridge. python source/laps.py   (about a minute; adds to drive-results.json)"""
import sys, json; sys.path[:0] = ['source', 'source/car']
from route import *
from scipy.spatial import cKDTree
from multiprocessing import Pool
import car
CELL = .5; SPLIT = 850.; CARS = {0: 'new car', 1: "today's car", 2: 'every upgrade'}
def raster(s0, s1, cut=None):
    """Height map and gravity map of one part of the course. Beside the shoulder it falls away."""
    a = np.arange(s0, s1, .25); x, y, t = line(a); T = cKDTree(np.c_[x, y]); X, Y = np.arange(x.min() - 60, x.max() + 60, CELL), np.arange(y.min() - 60, y.max() + 60, CELL); xx, yy = np.meshgrid(X, Y); p = np.c_[xx.ravel(), yy.ravel()]
    d, i = T.query(p, distance_upper_bound=58); ok = np.isfinite(d); i, d = i[ok], d[ok]; H = np.full(len(p), -30.); G = np.ones(len(p)); S = a[i]; U = (p[ok, 0] - x[i]) * np.sin(t[i]) - (p[ok, 1] - y[i]) * np.cos(t[i]); w = shoulder(S) + 2; z = surface(S, np.clip(U, -w, w)) - np.maximum(d - w, 0) * np.where(S > SKY, 20, .4)
    for k, (q, _, _, _, gap) in enumerate(jumps):
        on = (S >= q - 20) & (S <= q); z[on] = ramp_z(k, S[on], np.clip(U[on], -27, 27)) - np.maximum(abs(U[on]) - 27, 0) * .6; z = np.where((S > q) & (S < q + gap), grade(q + gap) - 9, z)
    H[ok] = z; G[ok] = gravity(S)
    if cut is not None: x0, y0, t0 = line(cuts[cut][0]); l = (p[:, 0] - x0) * cos(t0) + (p[:, 1] - y0) * sin(t0); u = (p[:, 0] - x0) * sin(t0) - (p[:, 1] - y0) * cos(t0); on = (l > 0) & (l < cutlen(cut)) & (abs(u) < shortcut_width(cut, l)); H[on] = np.where((l[on] > 12) & (l[on] < cutlen(cut) - 12), deck(cut, l[on], u[on]), np.maximum(H[on], deck(cut, l[on], u[on])))
    return dict(H=H.reshape(xx.shape), G=G.reshape(xx.shape), x0=X[0], y0=Y[0], a=a, T=T, x=x, y=y, t=t)
def job(j):
    part, s0, s1, cut, fading, who, n, more = j; R = raster(s0 - 40, min(s1 + 70, L + 90), cut); car.use(R['H'], R['x0'], R['y0'], CELL); car.fade(R['G'] if fading else None); g = np.random.default_rng(3); times = []; air = []; land = []; stuck = off = 0; where = []; lipspeed = []
    for k in range(n):
        u = g.uniform(-6, 6); v = s0; a = np.arange(s0 + 14, s1 + 50, 9.)
        if cut is not None: c0, c1 = cuts[cut]; a = a[(a < c0 - 8) | (a > c1 + 12)]
        lane = u * .7 + g.uniform(0, 3) * np.sin(a / 50 + g.uniform(0, 6)); x, y, t = line(a); path = np.c_[x + np.sin(t) * lane, y - np.cos(t) * lane]
        if cut is not None: l = np.arange(6, cutlen(cut), 9.); x, y, _ = short(cut, l); m = int((a < c0).sum()); path = np.r_[path[:m], np.c_[x, y], path[m:]]
        x, y, t = line(float(s0)); r = car.go(float(x + np.sin(t) * u), float(y - np.cos(t) * u), float(t), speed=4. if s0 < 1 else 22., car=who, seconds=95, path=path, trace=True, edge_a=1e6, edge_b=1e6, **more)
        tr = r['trace']; d, i = R['T'].query(tr[:, :2]); S = R['a'][i]; U = (tr[:, 0] - R['x'][i]) * np.sin(R['t'][i]) - (tr[:, 1] - R['y'][i]) * np.cos(R['t'][i]); end = np.flatnonzero(S >= s1); wide = shoulder(S) + 2
        if cut is not None: wide = np.where((S > cuts[cut][0]) & (S < cuts[cut][1]), 99, wide)
        out = np.flatnonzero(d > wide); m = end[0] if len(end) else len(S)
        if len(out) and out[0] < m: off += 1; where.append(int(S[out[0]])); continue
        if not len(end): stuck += 1; where.append(int(S[-1])); continue
        lipspeed += [] if part != 'loop to finish' else [float(np.hypot(*(tr[q, :2] - tr[q - 1, :2])) * 30 * 3.6) for q in [int(np.argmax(S >= jumps[2][0] - 1))]]; times.append(m / 30); air.append(tr[:m, 5].mean()); q = r['land']; land.append(q[R['a'][R['T'].query(q[:, :2])[1]] < s1] if len(q) else q)
    Q = np.vstack(land + [np.zeros((0, 8))]); Q = Q if len(Q) else np.zeros((1, 8)); return dict(test=part, gravity='fading' if fading else 'normal', car=CARS[who], boost='some' if more else 'none', finished=len(times), of=n, drove_off=off, stuck=stuck, at=where, **(dict(slowest_at_jump_3_kmh=round(min(lipspeed))) if lipspeed else {}), seconds=round(float(np.median(times or [0])), 1), air_percent=round(100 * float(np.mean(air or [0]))), flights=round(sum(map(len, land)) / max(len(times), 1), 1), flight_m=round(float(np.median(Q[:, 2]))), longest_m=round(float(Q[:, 2].max())), bad_landings_percent=round(100 * float((Q[:, 5] < .5).mean())) if any(map(len, land)) else 0)
def gaps(k):
    """The slowest speed at the lip that still clears a gap, without boost: 34 m before it at a certain speed, in the slowest car."""
    p, _, _, _, gap = jumps[k]; R = raster(p - 80, p + 140); car.use(R['H'], R['x0'], R['y0'], CELL); car.fade(None); x, y, t = line(p - 34.); best = None
    for v in np.arange(24, 9, -.5):
        r = car.go(float(x), float(y), float(t), speed=v, car=0, seconds=5, throttle=.25, trace=True, edge_a=1e6, edge_b=1e6); tr = r['trace']; S = R['a'][R['T'].query(tr[:, :2])[1]]; i = int(np.argmax(S >= p - 1))
        if S.max() < p + gap + 15 or not i: break
        best = float(np.hypot(*(tr[i, :2] - tr[i - 1, :2])) * 30)
    return dict(test='slowest speed that clears jump %d' % (k + 1), gap_m=gap, kmh_at_the_lip=round(best * 3.6))
if __name__ == '__main__':
    B = dict(spend=.35, gain=.1); jobs = []
    for who in (0, 1, 2):
        for more in ({}, B): jobs += [('start to loop', 0., SPLIT, None, False, who, 16, more)] + [('loop to finish', SPLIT, L - 1, None, f, who, 16, more) for f in (False, True)] + [('the last 600 m', UP - 30, L - 1, None, f, who, 16, more) for f in (False, True)]
        jobs += [(cut_names[i], cuts[i][0] - 70, cuts[i][1] + 60, i, False, who, 16, B) for i in (0, 1)]
    with Pool(4) as p: out = p.map(job, jobs, 1) + p.map(gaps, range(3))
    for o in out: print(*['%s=%s' % k for k in o.items()])
    try: old = json.load(open('drive-results.json', encoding='utf8'))
    except FileNotFoundError: old = {}
    json.dump({**old, 'the game\'s driving code': out}, open('drive-results.json', 'w', encoding='utf8'), indent=1, ensure_ascii=False)
