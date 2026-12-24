"""Does every way over the map work with a new, slow car, and does each of the five cars get back up out of the valley?

  python source/ways.py [collision.npz]      ends with the number of problems. Parts run side by side"""
import csv, design, json, sys
from concurrent.futures import ProcessPoolExecutor
from math import *
import numpy as np, roam
PATH = sys.argv[1] if len(sys.argv) > 1 else 'work/collision.npz'
NEW, UP = (16.7, 20.8), (21., 26.4)
WHY = ['ran out of time', 'sea', 'STOPPED', 'reached the edge', 'arrived']; Q = np.zeros((0, 4))
CARS = [(r['DisplayName'], float(r['TopSpeed']), float(r['Acceleration'])) for r in csv.DictReader(open(design.HERE.parents[2] / 'data/cars.csv', encoding='utf8'))]


def setup():
    global w, A, p, G, lo; w = roam.load(PATH); A = roam.args(w); p = json.load(open('work/map.json')); G, lo = w['G'], w['lo']


def ht(x, y): return float(roam.ground(G, lo, x, y))


def go(path, v, first=-1., limit=90, power=8.6):
    q = np.array(path, float)[:, :2]; a = atan2(q[1, 1] - q[0, 1], q[1, 0] - q[0, 0]); return roam.drive(*A, q[0, 0], q[0, 1], a, v, limit, Q, q[1:].copy(), power, first, w['soft'], w['water'])


def free(x, y, deg, v, limit=6., first=-1., power=13.):
    t = np.full((int(limit * 60), 4), np.nan); r = roam.drive(*A, x, y, radians(deg), v, limit, t, np.zeros((0, 2)), power, first, w['soft'], w['water']); return r, t[~np.isnan(t[:, 0])]


def thin(q, d=7.):
    o = [q[0]]
    for k in q:
        if hypot(k[0] - o[-1][0], k[1] - o[-1][1]) > d: o.append(k)
    return [k[:2] for k in o]


def fair(x, y): return abs(x) < 330 and abs(y) < 280 and bool(roam.clear(*A, np.array([[x, y, 0.]]))[0])


def polar(deg, r): return r * cos(radians(deg)), r * sin(radians(deg))


class Notes:
    def __init__(s): s.bad = 0; s.lines = []

    def say(s, ok, text): s.bad += not ok; s.lines.append(('  ok  ' if ok else ' BAD  ') + text)

    def need(s, label, r): s.say(r[0] == 4, '%s: %s%s after %.0f m' % (label, WHY[r[0]], ' by %s at %.0f, %.0f' % (w['names'][int(r[6])] if r[6] >= 0 else 'steep ground', r[4], r[5]) if r[0] == 2 else '', r[1]))


def roads(n):
    for name, q in zip(p['names'], p['roads']):
        q = [k for k in thin(q) if hypot(*k) > 17]
        for car, top, power in CARS: n.need('%s, up from the tank, %s, from a standstill' % (name, car.lower()), go(q[::-1], top, 0., power=power))
        for v in NEW: n.need('%s, down to the tank, %d km/h' % (name, round(v * 3.6)), go(q, v, 0.))
    k = thin(p['ring'] + p['ring'][:12], 9)
    for t, q in (('left', k), ('right', k[::-1])):
        for v in NEW: n.need('Once round in the groove of the head, turning %s, %d km/h' % (t, round(v * 3.6)), go(q, v, 0.))
    n.need('Garage', go([(0, -52), (0, -20), (0, 20), (0, 50)], NEW[0], 0.)); n.need('Garage from the north', go([(0, 46), (0, 20), (0, -20), (0, -50)], NEW[0], 0.))
    x, y, t, *_ = p['race_out']; n.need('Round the ski jump and up to the gate of the race', go([(140, 104), (150, 160), (188, 214), (x + 14 * cos(radians(t - 60)), y + 14 * sin(radians(t - 60)))], NEW[0], 0.))


def climb(n, part, parts=3):
    """The question for a valley: from the foot of the tank's hill straight up to the rim, in 72 directions, from a standstill. Every car, without boost."""
    for car, top, power in CARS:
        up = 0; hits = {}; late = []; tries = 0
        for i, a in enumerate(range(0, 360, 5)):
            if i % parts != part: continue
            x, y = polar(a, 62)
            if not fair(x, y): continue
            rim = min(270, .97 / hypot(cos(radians(a)) / 300, sin(radians(a)) / 255)); tries += 1; r, t = free(x, y, a, top, 40., 0., power); d = np.hypot(t[:, 0], t[:, 1]); ok = bool((d > rim - 4).any()); up += ok
            if ok: late.append((d > rim - 4).argmax() / 60)
            else: k = w['names'][int(r[6])] if r[0] == 2 and r[6] >= 0 else 'the ground'; hits[k] = hits.get(k, 0) + 1
        n.say('the ground' not in hits, '%s: straight up to the rim in %d of %d directions, middle time %.0f s%s' % (car, up, tries, np.median(late), ', the others hit ' + ', '.join('%s %d times' % k for k in hits.items()) if hits else ''))


def jumps(n):
    for i, s in enumerate(p['slopes']):
        top = [0, 0]
        for car, top_v, power in CARS + [('Buggy with boost', 20.8, 14.), ('Upgraded with boost', 26.4, 14.)]:
            back = min(48, 292 - s['lip']) if 'Ski' not in s['name'] else 62; x, y = polar(s['deg'], s['lip'] + back); r, t = free(x, y, s['deg'] + 180, top_v, 9., 0. if 'boost' not in car else 14., power)
            u = s['lip'] - (t[:, 0] * cos(radians(s['deg'])) + t[:, 1] * sin(radians(s['deg']))); g = np.array([ht(*q) for q in t[:, :2]]); up = (t[:, 2] - g > .25) & (u > -2); k = up.argmax(); m = k + (~up[k:]).argmax(); land = u[m]; air = (m - k) / 60
            n.say(air > 1. and s['snow'][0] <= land <= s['snow'][1], '%s, %s: over the lip at %.0f km/h, %.1f s and %.0f m in the air, lands %s the loaded snow' % (s['name'], car.lower(), t[k, 3] * 3.6, air, land - u[k], 'on' if s['snow'][0] <= land <= s['snow'][1] else 'OUTSIDE, %.0f m after the lip,' % land))
    for v in NEW + UP:
        ok = tries = 0; far = []
        for x, y, z in p['igloos']:
            for a in range(0, 360, 45):
                sx, sy = x - 34 * cos(radians(a)), y - 34 * sin(radians(a))
                if not fair(sx, sy): continue
                tries += 1; r, t = free(sx, sy, a, v, 6.); d = np.hypot(t[:, 0] - x, t[:, 1] - y); ok += bool((t[d < 6][:, 2] > z - 1.2).any()) and r[0] != 2; far.append(r[7])
        n.say(ok >= .9 * tries, 'igloos at %d km/h: over the top %d of %d times, middle jump %.0f m' % (round(v * 3.6), ok, tries, np.median(far)))


def lifts(n):
    """Can a car reach the chairs? Driving across under both lifts everywhere, how near does the roof of the car come to a seat."""
    import shapes
    for v in NEW + UP:
        hit = tries = 0
        for rope in p['ropes']:
            a = degrees(atan2(rope[-1][1] - rope[0][1], rope[-1][0] - rope[0][0])); seats = np.array(shapes.chairs(rope, -3) + shapes.chairs(rope, 3))
            for x, y, z in seats:
                for d in range(0, 360, 30):
                    sx, sy = x - 60 * cos(radians(a + d)), y - 60 * sin(radians(a + d))
                    if not fair(sx, sy): continue
                    tries += 1; _, t = free(sx, sy, a + d, v, 6.); hit += bool((np.hypot(t[:, 0] - x, t[:, 1] - y)[:, None] < 2.8)[(z - .3 - t[:, 2] < 3.)[:, None]].any())
        n.say(True, 'chairs at %d km/h: aimed straight at a chair from anywhere, the car touches it in %d of %d tries' % (round(v * 3.6), hit, tries))


def cannon(n):
    x, y, z = p['cannon']; tx, ty, tz = p['catch']; T = p['flight']; v = np.array([(tx - x) / T, (ty - y) / T, (tz - z) / T + 4.905 * T]); hit = None; low = 99
    for s in np.arange(.05, T - .05, .02):
        a = np.array([x, y, z + 1.3]) + v * s - [0, 0, 4.905 * s * s]
        for k in range(8): d = roam.ray(w['T'], w['start'], w['items'], w['m'], lo, a, np.array([cos(k * pi / 4), sin(k * pi / 4), 0.]), 3.); hit = hit or (round(s, 2), w['names'][int(w['id'][d[1]])]) if d[1] >= 0 else hit
        if .4 < s < T - .5: low = min(low, a[2] - ht(a[0], a[1]))
    n.say(hit is None and low > 3, 'snow cannon: %.0f m in %.1f s, %.0f m high, %s' % (hypot(tx - x, ty - y), T, v[2] ** 2 / 19.62, 'nothing in the way' if hit is None else 'HITS %s' % (hit,)))
    r = 0
    for a in range(0, 360, 30): r += go([(x - 45 * cos(radians(a)), y - 45 * sin(radians(a))), (x, y)], NEW[0], 6., 20)[0] == 4
    n.say(r >= 8, 'into the snow cannon from %d of 12 directions' % r)


def places(n):
    h = [q[:2] for q in p['resets'] if not roam.clear(*A, np.array([[q[0], q[1], 0.]]))[0]]; n.say(not h, 'reset points without room: %s' % (h or 'none'))
    for x, y, a in p['resets']: r, _ = free(x, y, a, NEW[0], 6., 0., 9.); n.say(r[0] != 2, 'reset at %d, %d: drives off' % (x, y)) if r[0] == 2 else None
    for i, (x, y, z) in enumerate(p['kickers'], 1): k = [a for a in range(0, 360, 30) if fair(x - 40 * cos(radians(a)), y - 40 * sin(radians(a)))]; r = [free(x - 40 * cos(radians(a)), y - 40 * sin(radians(a)), a, NEW[0], 4.5)[0] for a in k]; post = sum(q[0] == 2 and q[6] >= 0 for q in r); n.say(not any(q[0] == 2 and q[6] < 0 for q in r) and post < 4, 'kicker %d: thrown up from %d of %d sides, middle jump %.0f m%s' % (i, sum(q[7] > 8 for q in r), len(k), np.median([q[7] for q in r]), ', %d of them then hit a post' % post if post else ''))
    few = 0
    for name, x, y, z in p['loot']:
        ok = []
        for v in (13.,) + NEW + UP:
            done = False
            for a in np.arange(0, 360, 15) if name != 'Long jump' else [57.5 + 180]:
                for back in ((45, 75) if name != 'Long jump' else (24 + 58,)):
                    sx, sy = x - back * cos(radians(a)), y - back * sin(radians(a))
                    if done or not fair(sx, sy): continue
                    r, t = free(sx, sy, a, v, 8.); d = np.hypot(t[:, 0] - x, t[:, 1] - y); done = bool(((d < 2.6) & (t[:, 2] - z + .82 > -2.6) & (t[:, 2] - z + .82 < 1.7)).any())
            if done: ok.append(round(v * 3.6))
        few += bool(ok) and ok[0] <= 75; n.say(bool(ok), 'loot, %s: %s' % (name, ok or 'NOT REACHED'))
    n.say(few >= 9, 'a new car reaches %d of 12 loot spots' % few)


def standstill(n, part, parts=3, count=2400):
    """From rest, anywhere and in any direction, with the weakest engine of the five cars."""
    g = np.random.default_rng(3 + part); slow = []; k = 0
    while k < count // parts:
        x, y, a = g.uniform(-318, 318), g.uniform(-268, 268), g.uniform(0, 360)
        if not fair(x, y): continue
        k += 1; r = free(x, y, a, 15., 9., 0., 8.6)[0]
        if r[1] < 45 and r[0] != 3: slow.append((round(x), round(y), w['names'][int(r[6])] if r[6] >= 0 else 'the ground', sum(free(x, y, a + d, 15., 9., 0., 8.6)[0][1] > 45 for d in range(45, 360, 45))))
    n.say(not [q for q in slow if q[2] == 'the ground' or q[3] < 5 and hypot(q[0] / 300, q[1] / 255) < 1], 'from a standstill at %d places: the ground holds the car at %d %s, %d drive into %s and get away in at least %d of the 7 other directions%s' % (k, sum(q[2] == 'the ground' for q in slow), [q for q in slow if q[2] == 'the ground'] or '', sum(q[2] != 'the ground' for q in slow), ', '.join(sorted({q[2] for q in slow} - {'the ground'})) or 'nothing', min([q[3] for q in slow] or [7]), ''.join(', only %d at %d, %d' % (q[3], *q[:2]) for q in slow if q[3] < 5)))


def hollows(n):
    """Parked at the bottom of every hollow. A flat floor counts once."""
    from scipy import ndimage as nd
    H = nd.gaussian_filter(G[::2, ::2], 1.5); k, m = nd.label(H <= nd.minimum_filter(H, 15) + .02); low = [(lo[0] + i, lo[1] + j) for j, i in nd.minimum_position(H, k, range(1, m + 1))]; low = [q for q in low if fair(*q)]; trapped = []
    for x, y in low:
        out = sum(r[1] > 40 or r[0] == 3 for a in range(0, 360, 45) for r in [free(x, y, a, 15., 9., 0., 8.6)[0]])
        if out < 5: trapped.append((int(x), int(y), out))
    n.say(not trapped, 'parked in each of the %d hollows: %s' % (len(low), 'the weakest car gets out in at least 5 of 8 directions' if not trapped else 'stuck in %s' % trapped))


def run(job): f, *more = job; setup(); n = Notes(); f(n, *more); return f.__name__, n.bad, n.lines


if __name__ == '__main__':
    bad = 0
    with ProcessPoolExecutor(4) as pool:
        for name, b, lines in pool.map(run, [(places,), (jumps,), (roads,), (lifts,), (cannon,), (hollows,)] + [(climb, k) for k in range(3)] + [(standstill, k) for k in range(3)]): bad += b; print(name.upper()); print('\n'.join(lines))
    print('PROBLEMS', bad); sys.exit(bool(bad))
