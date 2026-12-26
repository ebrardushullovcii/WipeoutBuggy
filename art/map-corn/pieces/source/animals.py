"""Three animals that only live on the farm: a crow who works for a newspaper, a hen who can't swim and a pig on holiday. They look at the car and get away from it. Origins are on the ground between the feet, the front is -Y."""
from rig import *


def egg(b, prof, col, M, wide=1., n=14): b.lathe(prof, n, col, M @ Matrix.Diagonal((wide, 1, 1, 1)), True)


def crow():
    """1.5 m tall. Card in his hat says PRESS, camera round his neck."""
    m = Model('Crow'); INKY, SHINE = '2b2740', '4a4570'; b = m.part('Body', (0, 0, .62))
    egg(b, [(.02, .42), (.3, .5), (.43, .78), (.36, 1.08), (.2, 1.28)], INKY, at(0, 0, 0) @ rot('X', 0)); b.ball((0, -.2, .84), .3, SHINE, 10, 7, 1.15)
    b.add([(-.2, .22, .72), (.2, .22, .72), (.26, .95, .5), (0, 1.02, .46), (-.26, .95, .5), (0, .3, .84)], [[0, 1, 2, 3, 4], [5, 4, 3], [5, 3, 2], [5, 2, 1], [5, 0, 4], [5, 1, 0]], INKY, False)
    for s in (-1, 1):
        l = m.part('Leg_' + 'LR'[s > 0], (s * .16, 0, .5), 'Body'); l.tube([(s * .16, 0, .52), (s * .17, .03, .26), (s * .17, 0, .04)], .04, 5, ORANGE); [l.tube([(s * .17, 0, .04), (s * .17 + k * .1, -.2, .03)], .035, 4, ORANGE) for k in (-1, 0, 1)]; l.tube([(s * .17, 0, .04), (s * .17, .13, .03)], .035, 4, ORANGE)
        w = m.part('Wing_' + 'LR'[s > 0], (s * .3, 0, 1.12), 'Body'); q = [(0, -.26, .02), (.55, -.34, .05), (1.15, -.2, .02), (1.5, .06, 0), (1.28, .22, 0), (1.3, .42, 0), (1.0, .38, 0), (.95, .6, 0), (.66, .5, 0), (.5, .64, 0), (0, .34, 0)]; k = len(q)
        w.add([(s * (.3 + x), y, 1.12 + z + .03) for x, y, z in q] + [(s * (.3 + x), y, 1.12 + z - .04) for x, y, z in q], [list(range(k))[::s], [k + i for i in range(k)][::-s]] + [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)], INKY, False)
    c = m.part('Camera', (0, -.4, .98), 'Body'); c.box((0, -.52, .88), (.36, .2, .25), '6a6f86', None, .03); c.lathe([(.11, 0), (.13, .16), (.1, .18)], 12, [STEEL, INK], at(0, -.62, .87) @ rot('X', 90)); c.ball((0, -.79, .87), .075, '7fd4ff', 7, 5, .9); c.box((.1, -.52, 1.06), (.14, .14, .11), CREAM, None, .02); c.box((-.11, -.5, 1.03), (.08, .08, .05), RED, None, .01); c.tube([(-.17, -.45, .95), (-.24, -.12, 1.3), (0, .12, 1.36), (.24, -.12, 1.3), (.17, -.45, .95)], .025, 4, RED)
    h = m.part('Head', (0, -.02, 1.24), 'Body'); h.ball((0, -.06, 1.46), .3, INKY, 14, 9, 1.02); h.lathe([(.12, 0), (.1, .22), (.01, .5)], 8, 'f2a534', at(0, -.3, 1.42) @ rot('X', 97) @ Matrix.Diagonal((1, .8, 1, 1)), False)
    for s in (-1, 1): h.ball((s * .14, -.26, 1.55), .115, 'ffffff', 10, 7, 1.1); h.ball((s * .12, -.355, 1.55), .05, INK, 7, 5)
    H = at(.03, -.02, 1.7) @ rot('Y', 9); h.lathe([(.38, 0), (.36, .04), (.2, .05), (.19, .25), (.13, .28), (.01, .24)], 14, '9a7448', H); h.lathe([(.205, .05), (.2, .12)], 14, RED, H, False, (False, False)); h.box((.1, -.2, .17), (.2, .02, .13), CREAM, H @ rot('X', -6)); h.write('PRESS', .065, RED, H @ rot('X', -6) @ at(.1, -.215, .17), 0, wide=.17)
    f = m.part('Flash', (.1, -.62, 1.06), 'Camera'); n = 8; f.add([(.1, -.72, 1.06)] + [(.1 + (.55 if i % 2 else .2) * cos(i * pi / n), -.68, 1.06 + (.55 if i % 2 else .2) * sin(i * pi / n)) for i in range(2 * n)], [[0, i + 1, (i + 1) % (2 * n) + 1] for i in range(2 * n)] + [[0, (i + 1) % (2 * n) + 1, i + 1] for i in range(2 * n)], 'fffbe0', False)
    fold = lambda p, k=1.: turn(0, (1 if p.endswith('R') else -1) * 82 * k, 0) @ turn(0, 0, (1 if p.endswith('R') else -1) * -38 * k) @ Matrix.Scale(1 - .28 * k, 4)
    def sit(p, t):
        w = tau * t; look = ease((sin(w) + .4) * 2) - ease((sin(w + 2.6) + .3) * 2)
        return {'Head': turn(6 * sin(w * 3), 0, 38 * look), 'Body': turn(2 * sin(w * 2), 0, 0), 'Flash': HIDE}.get(p) or (fold(p) if p.startswith('Wing') else None)
    def photo(p, t):
        up = ease(t * 5) * (1 - ease((t - .85) * 7)); f = .28 < t < .4 or .6 < t < .7
        return {'Camera': shift(0, -.04 * up, .56 * up), 'Head': turn(-4 * up, 7 * up, 0), 'Body': turn(8 * up, 0, 0), 'Flash': None if f else HIDE}.get(p) if not p.startswith('Wing') else fold(p) @ turn(0, 0, 0)
    def fly(p, t):
        a = sin(tau * t); s = 1 if p.endswith('R') else -1
        if p.startswith('Wing'): return turn(0, -s * (42 * a - 6), 0)
        return {'Body': shift(0, 0, -.12 * a) @ turn(28, 0, 0), 'Head': turn(-24, 0, 0), 'Leg_L': turn(68, 0, 0), 'Leg_R': turn(60, 0, 0), 'Camera': turn(-30 + 9 * a, 0, 14 * a), 'Flash': HIDE}.get(p)
    m.clip('Crow_Sit', 4., sit); m.clip('Crow_Photo', 1.1, photo); m.clip('Crow_Fly', .5, fly); return m


def hen():
    """1.3 m tall. Arm floaties and goggles, because the enemies are surfers and one never knows."""
    m = Model('Hen'); r = Random(2); HUE = 'c9743a'; b = m.part('Body', (0, 0, .5))
    egg(b, [(.02, .28), (.34, .38), (.46, .68), (.34, .98), (.19, 1.16)], HUE, Matrix()); b.ball((0, .3, .8), .33, HUE, 12, 8, .95)
    for k in (-1, 0, 1): b.lathe([(.02, 0), (.13, .22), (.1, .48), (.01, .62)], 7, ['7a3a22', '9a4d2a', '7a3a22'], at(k * .1, .48, .88) @ rot('Y', k * 24) @ rot('X', -34) @ Matrix.Diagonal((1, .45, 1, 1)))
    for s in (-1, 1):
        l = m.part('Leg_' + 'LR'[s > 0], (s * .17, 0, .4), 'Body'); l.tube([(s * .17, 0, .42), (s * .17, 0, .04)], .045, 5, 'f2a534'); [l.tube([(s * .17, 0, .04), (s * .17 + k * .11, -.2, .03)], .04, 4, 'f2a534') for k in (-1, 0, 1)]
        w = m.part('Wing_' + 'LR'[s > 0], (s * .4, -.05, .9), 'Body'); w.lathe([(.03, -.42), (.2, -.2), (.22, .02), (.05, .14)], 9, ['7a3a22', '9a4d2a', '9a4d2a'], at(s * .47, 0, .86) @ Matrix.Diagonal((.5, 1.25, 1, 1))); w.lathe([(.17, -.11), (.27, -.08), (.29, 0), (.27, .08), (.17, .11)], 12, ['ff8a3c', 'ffb03c', 'ffb03c', 'ff8a3c'], at(s * .47, 0, .8) @ Matrix.Diagonal((.75, 1.15, 1, 1)), True)
    h = m.part('Head', (0, -.05, 1.08), 'Body'); h.ball((0, -.08, 1.28), .235, HUE, 13, 9, 1.08); h.lathe([(.1, 0), (.08, .1), (.01, .24)], 8, 'f2a534', at(0, -.27, 1.22) @ rot('X', 98), False)
    for s in (-1, 1): h.ball((s * .055, -.3, 1.07), .06, RED, 7, 5, 1.4)
    for y, z, q in ((-.17, 1.53, .08), (-.05, 1.58, .1), (.07, 1.54, .08)): h.ball((0, y, z), q, RED, 8, 6, 1.2, Matrix.Diagonal((.6, 1, 1, 1)))
    for s in (-1, 1): h.lathe([(.125, 0), (.135, .06), (.105, .07)], 12, '2f8fc0', at(s * .12, -.255, 1.35) @ rot('Z', s * 20) @ rot('X', 90), False, (False, False)); h.lathe([(.11, .045), (.001, .05)], 12, 'ffffff', at(s * .12, -.255, 1.35) @ rot('Z', s * 20) @ rot('X', 90), False, (False, False)); h.ball((s * .125, -.32, 1.35), .042, INK, 7, 5)
    h.lathe([(.24, 1.33), (.25, 1.37)], 14, '2f8fc0', at(0, -.08), False, (False, False))
    def peck(p, t):
        w = tau * t; d = ease(sin(w) * 3 - .6) * (.75 + .25 * abs(sin(w * 5))); return {'Body': turn(46 * d, 0, 0), 'Head': turn(22 * d - 4 * (1 - d) * sin(w * 6), 0, 26 * (1 - d) * sin(w * 2)), 'Leg_L': turn(-46 * d, 0, 0), 'Leg_R': turn(-46 * d, 0, 0)}.get(p)
    def startle(p, t):
        k = sin(pi * min(1, t * 1.15)); s = 1 if p.endswith('R') else -1; return shift(0, 0, .55 * k) if p == 'Body' else turn(0, -s * 105 * k, 0) if p.startswith('Wing') else turn(-16 * k, 0, 16 * sin(t * 40) * k) if p == 'Head' else turn(0, -s * 24 * k, 0)
    def run(p, t):
        a = sin(tau * t); s = 1 if p.endswith('R') else -1
        return shift(0, 0, .07 * abs(a)) @ turn(16, 6 * a, 0) if p == 'Body' else turn(-14, 0, 9 * a) if p == 'Head' else turn(s * 58 * a, 0, 0) if p.startswith('Leg') else turn(0, -s * (80 + 28 * sin(tau * 2 * t)), 0)
    m.clip('Hen_Peck', 4., peck); m.clip('Hen_Startle', .6, startle); m.clip('Hen_Run', .3, run); return m


def pig():
    """2 m long. He booked a beach. This is what he got."""
    m = Model('Pig'); PINK, DARKP = 'f2a0a4', 'd9767e'; b = m.part('Body', (0, 0, .75)); M = at(0, 0, .8)
    b.lathe([(.05, -.95), (.42, -.82), (.58, -.4), (.6, .15), (.5, .62), (.3, .85), (.03, .92)], 16, PINK, M @ rot('X', 90) @ Matrix.Diagonal((1, .96, 1, 1)), True)
    b.lathe([(.595, -.55), (.62, -.5), (.63, -.1), (.6, -.05)], 16, ['3fb8b0', 'f6efe0', '3fb8b0'], M @ rot('X', 90) @ Matrix.Diagonal((1.01, .97, 1, 1)), True, (False, False))
    b.tube([(0, .9, .95), (.1, 1.05, 1.02), (.02, 1.1, 1.14), (-.08, 1.06, 1.05), (.02, 1.16, 1.0)], .04, 5, DARKP)
    h = m.part('Head', (0, -.72, .92), 'Body'); h.ball((0, -.92, 1.0), .42, PINK, 14, 10, .98); h.lathe([(.22, 0), (.22, .14), (.19, .17), (.01, .16)], 12, [DARKP, DARKP, DARKP], at(0, -1.26, .93) @ rot('X', 90) @ Matrix.Diagonal((1.1, .85, 1, 1)))
    for s in (-1, 1):
        h.ball((s * .085, -1.435, .93), .045, '8a3a48', 6, 4); h.add([(s * .14, -.9, 1.33), (s * .42, -.86, 1.24), (s * .42, -1.05, 1.5), (s * .3, -1.1, 1.36)], [[0, 1, 2], [2, 1, 0], [0, 2, 3], [3, 2, 0], [1, 3, 2], [2, 3, 1]], DARKP, False)
        h.box((s * .19, -1.27, 1.14), (.32, .06, .2), INK, rot('Z', 0), .05); h.box((s * .15, -1.305, 1.18), (.1, .02, .05), '8fd8ff', None, .01)
        for y, k in ((-.5, 'F'), (.55, 'B')): l = m.part(f'Leg_{k}{"LR"[s > 0]}', (s * .32, y, .55), 'Body'); l.lathe([(.15, .14), (.17, .4), (.19, .66)], 9, PINK, at(s * .33, y), True); l.lathe([(.16, 0), (.15, .15)], 9, '6a3a48', at(s * .33, y), False)
    h.box((0, -1.28, 1.17), (.12, .05, .05), INK)
    t = m.part('Towel', (0, 0, 0)); n = 9
    for i in range(n): y0, y1 = -1.75 + 3.5 * i / n, -1.75 + 3.5 * (i + 1) / n; q = lambda y: .05 + .03 * sin(y * 5); t.add([(-.95, y0, q(y0)), (.95, y0, q(y0)), (.95, y1, q(y1)), (-.95, y1, q(y1))], [[0, 1, 2, 3], [3, 2, 1, 0]], (GOLD, 'e8655a', CREAM)[i % 3], False)
    d = m.part('Drink', (1.35, -.5, 0)); d.lathe([(.12, 0), (.16, .42), (.15, .43)], 10, 'ffb03c', at(1.35, -.5)); d.tube([(1.35, -.5, .3), (1.42, -.55, .78)], .025, 4, RED); d.lathe([(.2, .62), (.01, .74)], 8, 'ff6fae', at(1.28, -.5), False)
    back = shift(0, 0, -.12) @ turn(0, 180, 0)
    def sun(p, t):
        w = tau * t
        if p == 'Body': return back @ turn(0, 3 * sin(w), 0) @ Matrix.Scale(1 + .015 * sin(w * 2), 4)
        if p == 'Head': return turn(10, 0, 8 * sin(w))
        if p.startswith('Leg'): i = ('FL', 'FR', 'BL', 'BR').index(p[-2:]); return turn((-28 if i < 2 else 26) + 5 * sin(w * 2 + i * 1.7), (1 if p[-1] == 'R' else -1) * 10, 0) @ (turn(16 * sin(w * 4), 0, 0) if i == 3 else Matrix())
    def up(p, t):
        a = ease(t * 1.4); k = sin(pi * a)
        if p == 'Body': return shift(0, 0, -.12 * (1 - a) + .85 * k) @ turn(0, 180 * (1 - a), 0)
        if p == 'Drink': return turn(0, 78 * ease(t * 2 - .3), 0) @ Matrix.Scale(max(.001, 1 - ease(t * 3 - 1.9)), 4)
        if p == 'Towel': return Matrix.Scale(max(.001, 1 - ease(t * 3 - 1.9)), 4)
        return (sun(p, 0) or Matrix()).lerp(Matrix(), a)
    def run(p, t):
        w = tau * t
        if p == 'Body': return shift(0, 0, .1 + .12 * sin(w)) @ turn(7 * cos(w), 0, 0)
        if p == 'Head': return turn(-7 * cos(w), 0, 5 * sin(w))
        if p in ('Towel', 'Drink'): return HIDE
        return turn(48 * sin(w + (0 if p[-2] == 'F' else 2.4) + (.5 if p[-1] == 'R' else 0)), 0, 0)
    m.clip('Pig_Sun', 4., sun); m.clip('Pig_Up', .8, up); m.clip('Pig_Run', .4, run); return m
