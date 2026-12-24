"""Do the biggest cars fit everywhere, and does a belly or a bumper touch the ground?

  python source/fit.py      reads work/collision.npz and work/map.json, ends with the number of problems

Every gate and every way in is swept with one box that's bigger than any car: 3.9 m wide, 6 m long and 4.1 m high, with roof weapons.
Then three cars are set down on their own four wheels in thousands of places, to see how much air is left under them. On open ground up to 0.9% may touch:
the ice cream truck, the longest and lowest, touches in 0.7 to 1.1% of places on the coast, on Redwater and at the dam."""
import design, json, sys
from math import *
import numpy as np, roam
from numba import njit
WIDE, LONG, TALL = 1.95, 3., 4.1
# half the wheelbase, half the track, half the length of the body, half its width, and how high it sits over the wheels' feet: in the middle, and at bumpers
CARS = {'buggy': (1.045, .988, 1.58, .78, .56, .56), 'monster truck': (1.42, 1.36, 2.86, .92, .96, .9), 'ice cream truck': (1.52, 1.12, 2.85, 1.3, .45, .6)}


@njit(cache=True)
def surface(T, start, items, m, lo, G, x, y):
    """Highest thing up to 2.6 m over the ground: the ground itself or a kicker."""
    h = roam.ground(G, lo, x, y); s, t = roam.ray(T, start, items, m, lo, np.array([x, y, h + 2.6]), np.array([0., 0., -1.]), 2.6); return h + 2.6 - s if t >= 0 else h


@njit(cache=True)
def belly(T, start, items, m, lo, G, P, base, track, body, wide, low, ends):
    """Least air under the car for each x, y, heading, in metres. Springs aren't counted, so the real car dips a little deeper."""
    out = np.zeros((len(P), 3))
    for k in range(len(P)):
        x, y, a = P[k]; c, s = cos(a), sin(a); z = np.zeros((2, 2))
        for i in range(2):
            for j in range(2): u = base * (2 * i - 1); v = track * (2 * j - 1); z[i, j] = surface(T, start, items, m, lo, G, x + c * u - s * v, y + s * u + c * v)
        mid = z.mean(); up = (z[1].mean() - z[0].mean()) / (2 * base); side = (z[:, 1].mean() - z[:, 0].mean()) / (2 * track); least = 9.; where = 0.
        for i in range(-8, 9):
            for j in range(-2, 3):
                u = body * i / 8; v = wide * j / 2; h = mid + up * u + side * v + (low if abs(u) <= base else ends); gap = h - surface(T, start, items, m, lo, G, x + c * u - s * v, y + s * u + c * v)
                if gap < least: least = gap; where = u
        out[k, 0] = least; out[k, 1] = where; out[k, 2] = up
    return out


def room(q, label, say):
    """Drives the box along q. Free width to both sides, and free height."""
    q = np.array(q, float)[:, :2]; d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; least = [99., 99., 99.]; spot = q[0]
    for (x, y), (c, s) in zip(q, d):
        z = roam.ground(G, lo, x, y)
        for u in np.linspace(-LONG, LONG, 7):
            for i, k in enumerate((1, -1)):
                for h in (1.2, 2.2, 3.2, TALL):
                    f = roam.ray(T, start, items, m, lo, np.array([x + c * u, y + s * u, z + h]), np.array([-s * k, c * k, 0.]), 30.)[0]
                    if f < least[i]: least[i] = f; spot = (x, y)
        for v in np.linspace(-WIDE, WIDE, 5): least[2] = min(least[2], 1. + roam.ray(T, start, items, m, lo, np.array([x - s * v, y + c * v, z + 1.]), np.array([0., 0., 1.]), 40.)[0])
    ok = min(least[:2]) > WIDE + .4 and least[2] > TALL + .4; text = lambda f: 'open' if f > 29 else '%.1f m' % f
    say(ok, '%-32s free to the left %s, to the right %s, above %s' % (label, text(least[0]), text(least[1]), 'open' if least[2] > 39 else '%.1f m' % least[2]))


if __name__ == '__main__':
    w = roam.load('work/collision.npz'); T, N, ids, start, items, m, lo, G = roam.args(w); p = json.load(open('work/map.json')); bad = 0

    def say(ok, text):
        global bad
        bad += not ok; print(('  ok  ' if ok else ' BAD  ') + text)

    line = lambda x, y, deg, d: [(x + cos(radians(deg)) * k, y + sin(radians(deg)) * k) for k in np.arange(-d, d + .1, 1.)]
    print('A BOX OF %.1f x %.1f x %.1f M' % (2 * WIDE, 2 * LONG, TALL))
    for (x, y, t, z), n in zip(p['halls'], p['names']): room(line(x, y, t, 18), 'through ' + n, say)
    room(line(0, 0, 90, 26), 'garage under the tank', say); x, y, t, z = p['board']; room(line(x, y, t, 14), 'under the departure board', say)
    x, y, t, z = p['race_out']; room(line(x + 14, y, 0, 10), 'in front of the race barrier', say)
    x, y, z = p['engine']; room(line(x, y, 90, 20), 'across the engine test', say)
    for n, q in zip(p['names'], p['roads']): room([k for k in q if hypot(k[0], k[1]) > 24][::4], 'road from ' + n, say)
    y = p['runway']['y']
    for off in (-15, 0, 15): room([(x, y + off) for x in range(-226, 262, 2)], 'runway, %+d m off the middle' % off, say)
    print('AIR UNDER THE CAR')
    g = np.random.default_rng(5); P = np.c_[g.uniform(-320, 320, 150000), g.uniform(-272, 272, 150000), g.uniform(-pi, pi, 150000)]; upright = np.array([n != 'Kicker' for n in w['names']])[ids]; P = P[roam.clear(*roam.args(w), P)]; P = P[(design.cKDTree(np.vstack([T[upright].mean(1)[:, :2], T[upright][:, 0, :2]])).query(P[:, :2])[0] > 8) & (design.cKDTree([q[:2] for q in p['kickers']] + [b['button'][:2] for b in p['belts']]).query(P[:, :2])[0] > 16)]
    near = np.vstack([np.c_[a + 15 * g.uniform(-1, 1, 1500), b + 15 * g.uniform(-1, 1, 1500), g.uniform(-pi, pi, 1500)] for a, b, *_ in p['kickers']]); near = near[roam.clear(*roam.args(w), near)]
    push = np.vstack([np.c_[b['button'][0] + 7 * g.uniform(-1, 1, 1500), b['button'][1] + 7 * g.uniform(-1, 1, 1500), g.uniform(-pi, pi, 1500)] for b in p['belts']])
    for n, c in CARS.items():
        for label, q in (('ground, roofs and ramps', P), ('kickers', near), ('buttons', push)):
            r = belly(T, start, items, m, lo, G, q, *c); k = r[:, 0].argmin(); touch = (r[:, 0] < 0).mean()
            say(touch < (.009 if q is P else .06), '%-15s %-24s touches in %.2f%% of %d places, least air %.2f m at %.0f, %.0f, %.1f m from the middle of the car' % (n, label, 100 * touch, len(q), r[k, 0], *q[k][:2], r[k, 1]))
    print('PROBLEMS', bad); sys.exit(bool(bad))
