"""Does every way over the map work with a new, slow car? 60 km/h, 75 with boost, and a weaker engine.

  python source/ways.py [collision.npz]      ends with the number of problems. Parts run side by side"""
import design, json, sys
from concurrent.futures import ProcessPoolExecutor
from math import *
import numpy as np, roam
PATH = sys.argv[1] if len(sys.argv) > 1 else 'work/collision.npz'
NEW, UP = (16.7, 20.8), (21., 26.4)
WHY = ['ran out of time', 'sea', 'STOPPED', 'reached the edge', 'arrived']; Q = np.zeros((0, 4))


def setup():
    global w, A, p, G, lo; w = roam.load(PATH); A = roam.args(w); p = json.load(open('work/map.json')); G, lo = w['G'], w['lo']


def ht(x, y): return float(roam.ground(G, lo, x, y))


def go(path, v, first=-1., limit=90, power=9., trace=False):
    q = np.array(path, float)[:, :2]; a = atan2(q[1, 1] - q[0, 1], q[1, 0] - q[0, 0]); t = np.full((int(limit * 60), 4), np.nan) if trace else Q
    r = roam.drive(*A, q[0, 0], q[0, 1], a, v, limit, t, q[1:].copy(), power, first, w['soft'], w['water']); return (r, t[~np.isnan(t[:, 0])]) if trace else r


def free(x, y, deg, v, limit=6., first=-1., power=13.):
    t = np.full((int(limit * 60), 4), np.nan); r = roam.drive(*A, x, y, radians(deg), v, limit, t, np.zeros((0, 2)), power, first, w['soft'], w['water']); return r, t[~np.isnan(t[:, 0])]


def thin(q, d=7.):
    o = [q[0]]
    for k in q:
        if hypot(k[0] - o[-1][0], k[1] - o[-1][1]) > d: o.append(k)
    return [k[:2] for k in o]


def fair(x, y): return abs(x) < 330 and abs(y) < 280 and bool(roam.clear(*A, np.array([[x, y, 0.]]))[0])


class Notes:
    def __init__(s): s.bad = 0; s.lines = []

    def say(s, ok, text): s.bad += not ok; s.lines.append(('  ok  ' if ok else ' BAD  ') + text)

    def need(s, label, r): s.say(r[0] == 4, '%s: %s%s after %.0f m' % (label, WHY[r[0]], ' by %s at %.0f, %.0f' % (w['names'][int(r[6])] if r[6] >= 0 else 'steep ground', r[4], r[5]) if r[0] == 2 else '', r[1]))


def roads(n):
    for name, q in zip(p['names'], p['roads']):
        q = [k for k in thin(q) if hypot(*k) > 17]
        for d, k in (('in', q), ('out', q[::-1])):
            for v in NEW: n.need('%s %s, %d km/h' % (name, d, round(v * 3.6)), go(k, v, 0.))
    y = p['runway']['y']
    for off in (-12, 0, 12):
        for t, k in (('east', range(-225, 256, 8)), ('west', range(255, -226, -8))):
            for v in (NEW[0], UP[1]): n.need('Runway to the %s, %+d m off the middle, %d km/h' % (t, off, round(v * 3.6)), go([(x, y + off) for x in k], v, 0.))
    n.need('Garage', go([(0, -52), (0, -20), (0, 20), (0, 50)], NEW[0], 0.)); n.need('Garage from the north', go([(0, 52), (0, 20), (0, -20), (0, -50)], NEW[0], 0.))
    x, y, *_ = p['race_in']; n.need('In from the race', go([(x, y), (x - 30, y), (200, 30), (140, 40), (94, 36), (36, 14)], NEW[0], 0.)); x, y, *_ = p['race_out']; n.need('Out to the race', go([(-30, 0), (-90, -20), (-160, -30), (-230, -40), (x + 10, y)], NEW[0], 0.))


def after_landing(n):
    """Everything near the runway again, once Flight 9 lies on it."""
    global w, A, G
    w = roam.load('work/collision-9.npz'); A = roam.args(w); G = w['G']; roads(n); x, y, t, l, s, h, z = p['flight9']; r = dict(x=x, y=y, top=z + h)
    for v in NEW + UP: over(n, 'Flight 9', x, y, z + h, v, 62)


def over(n, name, x, y, top, v, back=52, need=.8):
    up = 0; far = []; hit = {}; tries = 0
    for a in range(0, 360, 30):
        sx, sy = x - back * cos(radians(a)), y - back * sin(radians(a))
        if not fair(sx, sy): continue
        tries += 1; r, t = free(sx, sy, a, v, 7.); d = np.hypot(t[:, 0] - x, t[:, 1] - y); up += bool((t[d < 9][:, 2] > top - 2.4).any()); far.append(r[7] if r[0] != 2 else 0)
        if r[0] == 2: k = w['names'][int(r[6])] if r[6] >= 0 else 'the ground'; hit[k] = hit.get(k, 0) + 1
    n.say(up >= need * tries and 'the ground' not in hit, '%s at %d km/h: over the top from %d of %d sides, middle jump %.0f m%s' % (name, round(v * 3.6), up, tries, np.median(far), ', stopped by %s' % hit if hit else ''))


def jumps(n):
    for v in NEW + UP:
        for i, (x, y, deg, top) in enumerate(p['planes'], 1): over(n, 'plane %d' % i, x, y, top, v)
        for i, (x, y, deg, l, b, h, top) in enumerate(p['cases'], 1): over(n, 'suitcase %d' % i, x, y, top, v, 48)
    for v in NEW + UP:                                      # over all three roofs of the terminal, from both sides
        for d in (1, -1):
            for off in (-28, 0, 28):
                r, t = free(-d * 128, 168 + off, 0 if d > 0 else 180, v, 22.); tops = sum(bool((t[np.abs(t[:, 0] - q[0]) < 12][:, 2] > q[6] - .6).any()) for q in p['piers']); n.say(tops == 3 and max(d * t[:, 0]) > 95, 'terminal %s at %d km/h, %+d m off the middle: %d of 3 roofs, %d hops, %.0f m the longest' % ('eastwards' if d > 0 else 'westwards', round(v * 3.6), off, tops, r[9], r[7]))
    x, y, deg, h, top = p['stairs']; c, s = cos(radians(deg)), sin(radians(deg))
    for v in NEW + UP: r, t = free(x - 66 * c, y - 66 * s, deg, v, 8.); n.say(r[0] != 2 and r[7] > 24, 'boarding stairs at %d km/h: flies %.0f m, %.0f m above the ground at most' % (round(v * 3.6), r[7], max(q[2] - ht(q[0], q[1]) for q in t)))


def engine(n):
    x, y, z = p['engine']; tx, ty, tz = p['catch']; T = p['flight']; v = np.array([(tx - x) / T, (ty - y) / T, (tz - z) / T + 4.905 * T]); hit = None; low = 99
    for s in np.arange(.05, T - .05, .02):
        a = np.array([x, y, z + 1.3]) + v * s - [0, 0, 4.905 * s * s]
        for k in range(8): d = roam.ray(w['T'], w['start'], w['items'], w['m'], lo, a, np.array([cos(k * pi / 4), sin(k * pi / 4), 0.]), 3.); hit = hit or (round(s, 2), w['names'][int(w['id'][d[1]])]) if d[1] >= 0 else hit
        if .4 < s < T - .5: low = min(low, a[2] - ht(a[0], a[1]))
    n.say(hit is None and low > 3, 'engine test: %.0f m in %.1f s, %.0f m high, %s' % (hypot(tx - x, ty - y), T, v[2] ** 2 / 19.62, 'nothing in the way' if hit is None else 'HITS %s' % (hit,)))
    for a in range(90, 271, 30): r = go([(x - 40 * cos(radians(a)), y - 40 * sin(radians(a))), (x, y)], NEW[0], 6., 20); n.say(r[0] == 4, 'onto the engine test\'s pad from %d degrees: %s' % (a, WHY[r[0]]))


def places(n):
    h = [q[:2] for q in p['resets'] if not roam.clear(*A, np.array([[q[0], q[1], 0.]]))[0]]; n.say(not h, 'reset points without room: %s' % (h or 'none'))
    for x, y, a in p['resets']: r, _ = free(x, y, a, NEW[0], 6., 0., 9.); n.say(r[0] != 2, 'reset at %d, %d: drives off' % (x, y)) if r[0] == 2 else None
    for i, (x, y, z, *_) in enumerate(p['kickers'], 1): k = [a for a in range(0, 360, 30) if fair(x - 40 * cos(radians(a)), y - 40 * sin(radians(a)))]; r = [free(x - 40 * cos(radians(a)), y - 40 * sin(radians(a)), a, NEW[0], 4.5)[0] for a in k]; n.say(sum(q[0] == 2 for q in r) <= 1, 'kicker %d: thrown up from %d of %d sides, middle jump %.0f m' % (i, sum(q[7] > 8 for q in r), len(k), np.median([q[7] for q in r])))
    for b in p['belts']:                                    # a button works at every speed and from every side
        x, y, z = b['button']; ok = []; tries = 0
        for v in (NEW[0], UP[1]):
            for a in range(0, 360, 30):
                sx, sy = x - 30 * cos(radians(a)), y - 30 * sin(radians(a))
                if fair(sx, sy): tries += 1; r, t = free(sx, sy, a, v, 3.); d = np.hypot(t[:, 0] - x, t[:, 1] - y); ok.append(bool(((d < p['press'] + 1) & (t[:, 2] - z < 2.5)).any()) and r[0] != 2)
        n.say(sum(ok) >= .9 * tries, 'button of %s: you press it in %d of %d tries, from all sides, at 60 and 95 km/h' % (b['name'], sum(ok), tries))
    few = 0
    for name, x, y, z in p['loot']:
        ok = []
        for v in (13.,) + NEW + UP:
            done = False
            for a in np.arange(0, 360, 15) if name != 'Boarding' else (p['stairs'][2],):
                for back in ((45, 75) if name != 'Boarding' else (92,)):
                    sx, sy = x - back * cos(radians(a)), y - back * sin(radians(a))
                    if done or not fair(sx, sy): continue
                    r, t = free(sx, sy, a, v, 8.); d = np.hypot(t[:, 0] - x, t[:, 1] - y); done = bool(((d < 2.6) & (t[:, 2] - z + .82 > -2.6) & (t[:, 2] - z + .82 < 1.7)).any())
            if done: ok.append(round(v * 3.6))
        few += bool(ok) and ok[0] <= 75; n.say(bool(ok), 'loot, %s: %s' % (name, ok or 'NOT REACHED'))
    n.say(few >= 9, 'a new car reaches %d of 12 loot spots' % few)


def standstill(n, part, parts=3, count=2400):
    """From rest, anywhere and in any direction, with the weakest engine."""
    g = np.random.default_rng(3 + part); slow = []; k = 0
    while k < count // parts:
        x, y, a = g.uniform(-318, 318), g.uniform(-268, 268), g.uniform(0, 360)
        if not fair(x, y): continue
        k += 1; r = free(x, y, a, NEW[0], 9., 0., 9.)[0]
        if r[1] < 45 and r[0] != 3: slow.append((round(x), round(y), w['names'][int(r[6])] if r[6] >= 0 else 'the ground', sum(q[1] > 45 or q[0] == 3 for d in range(45, 360, 45) for q in [free(x, y, a + d, NEW[0], 9., 0., 9.)[0]])))
    bad = [q for q in slow if q[2] == 'the ground' or q[3] < 5]; n.say(not bad, 'from a standstill at %d places: the ground holds the car at %d, %d drive into %s and get away in at least %d of the 7 other directions' % (k, sum(q[2] == 'the ground' for q in slow), len(slow), ', '.join(sorted({q[2] for q in slow})) or 'nothing', min([q[3] for q in slow] or [7])) + (' %s' % bad if bad else ''))


def hollows(n):
    """Parked at the bottom of every hollow. A flat floor counts once."""
    from scipy import ndimage as nd
    H = nd.gaussian_filter(G[::2, ::2], 1.5); k, m = nd.label(H <= nd.minimum_filter(H, 15) + .02); low = [(lo[0] + i, lo[1] + j) for j, i in nd.minimum_position(H, k, range(1, m + 1))]; low = [q for q in low if fair(*q)]; trapped = []
    for x, y in low:
        out = sum(r[1] > 40 or r[0] == 3 for a in range(0, 360, 45) for r in [free(x, y, a, NEW[0], 9., 0., 9.)[0]])
        if out < 5: trapped.append((int(x), int(y), out))
    n.say(not trapped, 'parked in each of the %d hollows: %s' % (len(low), 'a new car gets out in at least 5 of 8 directions' if not trapped else 'stuck in %s' % trapped))


def run(job): f, *more = job; setup(); n = Notes(); f(n, *more); return f.__name__, n.bad, n.lines


if __name__ == '__main__':
    bad = 0
    with ProcessPoolExecutor(4) as pool:
        for name, b, lines in pool.map(run, [(places,), (jumps,), (roads,), (after_landing,), (engine,), (hollows,)] + [(standstill, k) for k in range(3)]): bad += b; print(name.upper()); print('\n'.join(lines))
    print('PROBLEMS', bad); sys.exit(bool(bad))
