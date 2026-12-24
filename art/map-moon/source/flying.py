"""The trick, driven with the game's own driving code: how do cars fly, land and steer at 0.4 of normal gravity, and does anybody get off the moon?

  python source/flying.py [part ...]        parts: play gravity steer edge lever burp grin. Reads work/surface.npy and, to compare, the grids of the other maps in data/

play: 30 seconds of somebody who holds the gas, steers and boosts at random. Other maps with normal gravity, the moon with its own."""
import design, gzip, json, struct, sys
from concurrent.futures import ProcessPoolExecutor
from math import *
import numpy as np, car
A, B, IN, UP = design.CLOUD; MOON = dict(gravity=design.GRAVITY, flip_min_air=design.FLIP_AIR, edge_a=A, edge_b=B, edge_in=IN, edge_up=UP); DATA = design.HERE.parents[2] / 'data'; SECONDS, HIGH = design.WHY


def load(m):
    """Height map, corner, cell, and whether there's room at a place."""
    if m == 'Moon': H = np.load('work/surface.npy'); S = design.cKDTree([(0, 0), design.lever, design.jumper, design.race_in[:2]] + [q[:2] for q in design.gates]); return H, design.X0, design.Y0, .5, lambda x, y: hypot(x / 280, y / 235) < 1 and S.query((x, y))[0] > 18
    b = gzip.decompress((DATA / ('ground-%s.bin.gz' % m.lower())).read_bytes()); _, _, nx, ny, _, x0, y0, _ = struct.unpack('<4s7i', b[:32]); H = np.frombuffer(b, '<i2', nx * ny, 32).reshape(ny, nx) / 100; shut = np.frombuffer(b, 'u1', nx * ny, 32 + 2 * nx * ny).reshape(ny, nx) > 0; x0, y0 = x0 / 100 + .5, y0 / 100 + .5
    return H, x0, y0, 1., lambda x, y: 9 < x - x0 < nx - 10 and 9 < y - y0 < ny - 10 and not shut[int(y - y0) - 4:int(y - y0) + 6, int(x - x0) - 4:int(x - x0) + 6].any()


def spots(m, n, g):
    H, x0, y0, c, ok = load(m); car.use(H, x0, y0, c); gy, gx = np.gradient(H, c); out = []
    while len(out) < n:
        x, y = g.uniform(-290, 290), g.uniform(-245, 245)
        if ok(x, y) and hypot(gx[int((y - y0) / c), int((x - x0) / c)], gy[int((y - y0) / c), int((x - x0) / c)]) < .35: out.append((x, y))
    return out


def some(job):
    m, seed, n, k = job; g = np.random.default_rng(seed); return [car.go(x, y, g.uniform(-pi, pi), **dict(k, wander=1 + seed * 5000 + i if k.get('wander') else 0)) for i, (x, y) in enumerate(spots(m, n, g))]


def table(pool, label, m, n=1600, **k):
    O = [o for q in pool.map(some, [(m, s, n // 8, k) for s in range(8)]) for o in q]; J = np.vstack([o['land'] for o in O]); S = {a: np.array([o[a] for o in O]) for a in car.NAMES}; T = S['time'].sum(); q = lambda i, p: np.percentile(J[:, i], p)
    print('%-30s in the air %2.0f%%, a jump every %3.0f m, %3.0f m the middle one, 1 in 20 over %3.0f m, longest %3.0f m, %.1f s, %4.1f flips a minute | lands more than 60 degrees over %4.1f%%, loses half its speed %3.1f%%, lies on its side %.2f%% of the time, average %2.0f km/h, highest %3.0f m, out of the map %d, hangs too slowly %d'
          % (label, 100 * S['air'].sum() / T, S['dist'].sum() / S['hops'].sum(), q(2, 50), q(2, 95), J[:, 2].max(), q(3, 50), S['flips'].sum() / T * 60, 100 * (J[:, 5] < .5).mean(), 100 * (J[:, 6] < .5).mean(), 100 * S['lying'].sum() / T, 3.6 * S['dist'].sum() / T, S['high'].max(), (S['why'] == 3).sum(), S['hung'].sum()), flush=True)
    return O


def play(pool):
    for m in ('Coast', 'Redwater', 'Dam'): table(pool, m, m, wander=1, seconds=30.)
    for c, n in enumerate(('new car', "today's car", 'every upgrade')): table(pool, 'Moon, ' + n, 'Moon', wander=1, seconds=30., car=c, **MOON)


def gravity(pool):
    for g in (1., .6, .5, .4, .3): table(pool, 'Moon with gravity %.1f' % g, 'Moon', wander=1, seconds=30., **dict(MOON, gravity=g, flip_min_air=1.5 / g))
    for f in (1.5, 3., 5., 99.): table(pool, 'Moon, flips after %g s' % f, 'Moon', wander=1, seconds=30., **dict(MOON, flip_min_air=f))


def hunt(job):
    """Drive to ten places one after the other, 60 to 120 m apart, in the air as well as on the ground."""
    m, seed, k = job; g = np.random.default_rng(seed); out = []
    for i in range(20):
        pool_ = spots(m, 120, g); P = [pool_[0]]
        while len(P) < 11: near = [q for q in pool_ if 60 < hypot(q[0] - P[-1][0], q[1] - P[-1][1]) < 120]; P.append(near[g.integers(len(near))] if near else pool_[g.integers(len(pool_))])
        o = car.go(*P[0], atan2(P[1][1] - P[0][1], P[1][0] - P[0][0]), path=P[1:], seconds=120., **k); out.append((o['reached'], o['time'], o['air'], o['why']))
    return out


def steer(pool):
    for m, k in (('Coast', {}), ('Redwater', {}), ('Dam', {}), ('Moon', MOON)):
        r = np.array([q for l in pool.map(hunt, [(m, s, k) for s in range(8)]) for q in l]); print('%-9s finds %.1f of 10 places in 2 minutes, %4.1f s for each, %2.0f%% of that in the air' % (m, r[:, 0].mean(), r[:, 1].sum() / r[:, 0].sum(), 100 * r[:, 2].sum() / r[:, 1].sum()))
    H, x0, y0, c, _ = load('Moon'); car.use(H, x0, y0, c); x, y, deg, *_ = design.ramp
    for g, f in ((1., 1.5), (design.GRAVITY, design.FLIP_AIR)):
        for s in (0., .5, 1.):
            o = car.go(x + 46, y, pi, 21., seconds=9., gravity=g, flip_min_air=f, trace=True); t = o['trace']; k = int(np.argmax((t[:, 5] > 0) & (t[:, 0] < x + 1))); q = t[k]
            a = car.go(q[0], q[1], q[6], vx=-21 * .87, vy=0, vz=21 * .4, seconds=7., gravity=g, flip_min_air=f, steer=s); l = a['land'][0] if len(a['land']) else [0] * 8; print('  ski jump at gravity %.1f, A held %3.0f%%: lands %3.0f m to the side after %3.0f m, upright %.2f' % (g, 100 * s, abs(l[1] - y), abs(l[0] - x), l[5]))


def outward(job):
    seed, k = job; car.use(*load('Moon')[:4]); g = np.random.default_rng(seed); out = []
    for i in range(400): a = g.uniform(0, 2 * pi); r = g.uniform(.72, .96); x, y = 290 * r * cos(a), 245 * r * sin(a); out.append(car.go(x, y, atan2(y, x) + g.uniform(-1, 1), 26., seconds=25., **dict(MOON, **k)))
    return out


def edge(pool):
    """Both ways to end the moon: a car comes back over the other side, or the cloud throws it back."""
    for way, e in (('over the other side', dict(edge_up=-design.ACROSS)), ('thrown back', {})):
        for label, k in (('gas held', {}), ('boost that never ends', dict(boost_from=0., fill=1.)), ('nose up: boost and reverse held', dict(boost_from=0., fill=1., throttle=-1.)), ('every upgrade and boost', dict(boost_from=0., fill=1., car=2))):
            O = [o for q in pool.map(outward, [(s, dict(k, **e)) for s in range(4)]) for o in q]; L = np.vstack([o['land'] for o in O])
            print('Edge, %-20s %-33s %d of %d leave the map, farthest %.1f m past the cloud, %.1f times each, lands more than 60 degrees over %.1f%%, loses half its speed %.1f%%, lies on its side %.2f%% of the time, highest %.0f m' % (way + ',', label + ':', sum(o['why'] == 3 for o in O), len(O), max(max(0, o['far'] - 1) * B for o in O), np.mean([o['thrown'] for o in O]), 100 * (L[:, 5] < .5).mean(), 100 * (L[:, 6] < .5).mean(), 100 * sum(o['lying'] for o in O) / sum(o['time'] for o in O), max(o['high'] for o in O)), flush=True)
    # what stands or rises where a car comes back?
    H, x0, y0, c, _ = load('Moon'); w = np.load('work/collision.npz'); up = np.array([n != 'Kicker' for n in w['names']])[w['id']]; S = design.cKDTree(np.vstack([w['tri'][up].reshape(-1, 3), w['tri'][up].mean(1)])[:, :2]); q = np.linspace(0, 2 * pi, 720, endpoint=False); f = 1 - design.ACROSS / np.hypot(A * np.cos(q), B * np.sin(q)); P = np.c_[A * f * np.cos(q), B * f * np.sin(q)]; I = np.gradient(H, c); i, j = np.rint((P.T[::-1] - [[y0], [x0]]) / c).astype(int)
    print('  720 places where a car comes back: %.0f m or more to the nearest solid thing, steepest ground %.0f degrees, middle %.0f' % (S.query(P)[0].min(), *(f(np.degrees(np.arctan(np.hypot(I[0][i, j], I[1][i, j])))) for f in (np.max, np.median))))


def lever(pool):
    k = dict(wander=1, seconds=30., why_from=8., why_to=8. + SECONDS, **MOON); table(pool, 'Lever: only without gravity', 'Moon', **k); table(pool, 'Lever: floats %.0f m up' % HIGH, 'Moon', why_height=HIGH, **k); table(pool, 'Lever: floats, hands off', 'Moon', why_height=HIGH, **dict(k, throttle=0.))


def burp(pool):
    H, x0, y0, c, _ = load('Moon'); car.use(H, x0, y0, c); p = json.load(open('work/map.json')); (x, y, z), (tx, ty, tz), T = p['burp'], p['catch'], p['flight']; g = 9.81 * design.GRAVITY; far = []
    for s in (-1., -.5, 0., .5, 1.):
        for gas in (0., 1.):
            for b in (0, 1): o = car.go(x, y, atan2(ty - y, tx - x), vx=(tx - x) / T, vy=(ty - y) / T, vz=(tz - z) / T + g * T / 2, seconds=22., steer=s, throttle=gas, boost_from=2. if b else 99., fill=float(b), **MOON); far.append(o); l = o['land'][0]; print('  burp hole, steer %+.1f, gas %d, boost %d: lands at %.0f, %.0f after %.0f m, upright %.2f, keeps %.0f%% of its speed, %s' % (s, gas, b, l[0], l[1], l[2], l[5], 100 * l[6], 'LEAVES THE MAP' if o['why'] == 3 else 'stays on the map'))


def grin(pool):
    """All the way along the mouth and over the three teeth. The simple car of ways.py can't steer in the air, this one can."""
    H, x0, y0, c, _ = load('Moon'); car.use(H, x0, y0, c); q = np.array(json.load(open('work/map.json'))['grin'])[6:-6:12, :2]
    for way, P in (('to the right', q), ('to the left', q[::-1])):
        for kind, name in enumerate(('new car', "today's car", 'every upgrade')):
            o = car.go(*P[0], atan2(P[1][1] - P[0][1], P[1][0] - P[0][0]), path=P[1:], seconds=60., car=kind, boost_from=0. if kind else 99., fill=float(kind > 0), trace=True, **MOON); off = design.cKDTree(np.array(json.load(open('work/map.json'))['grin'])[:, :2]).query(o['trace'][:, :2])[0]
            print('  along the grin %s, %-13s reaches %d of %d points in %.0f s, %.0f km/h on average, at most %.0f m from the middle' % (way, name + ':', o['reached'], len(P) - 1, o['time'], 3.6 * o['dist'] / o['time'], off.max()))


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as pool:
        for f in sys.argv[1:] or ('play', 'gravity', 'steer', 'edge', 'lever', 'burp', 'grin'): print(f.upper()); globals()[f](pool)
