"""Flight 10, the plane you drive into while it rolls. Origin in the middle of the ramp's end, on the runway: +Y to the nose, +X to the right.

Its floor, its walls and its net lie exactly where Game/Source/WipeoutBuggy/RacePlaneRules.h has the boxes that cars bump into. Everything else is only for looking at."""
from scenes import *
RAMP, HOLD, FLOOR = 14., 46., 2.; SKY_, LINE_, BELLY = 'fdf6ec', 'e8432f', '3f86c4'
ease = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(max((x - a) / (b - a), 0), 1)); half = lambda y: 10 - 3.2 * ease(0, RAMP, y); fz = lambda y: .03 + (FLOOR - .03) * min(y / RAMP, 1); tall = lambda y: min(3., .25 + y * .22)
BACK = lambda x, y, z: face((x, y, z), (1, 0, 0), (0, 0, 1))                                 # a sign for whoever drives in


def floor():
    b, l = Batch(101), Batch(102); q = lambda x, y, d=0.: (x, y, fz(y) + d); U = V((0, 20, -60))

    def lay(P, col, d=.025): b.add([q(*p, d) for p in P], [list(range(len(P)))] if area(P) > 0 else [list(range(len(P)))[::-1]], col, False, None, 0, U)
    Y = [*np.linspace(0, RAMP, 9), *np.linspace(RAMP, HOLD, 13)[1:]]
    for i, (a, c) in enumerate(zip(Y, Y[1:])):
        for k in range(8):
            t0, t1 = -1 + k / 4, -.75 + k / 4; b.add([q(t0 * half(a), a), q(t1 * half(a), a), q(t1 * half(c), c), q(t0 * half(c), c)], [[0, 1, 2, 3]], ('ff9447' if (i // 2) % 2 else 'f78235') if a < RAMP - .1 else (('b9c7d2' if (i + k) % 2 else 'aabac8')), False, None, .02, U)
        for k in (-1, 1):                                                                    # the sides guide a car in
            P = [(k * half(a), a, fz(a)), (k * half(c), c, fz(c)), (k * (half(c) + .8), c, fz(c) + tall(c)), (k * (half(a) + .8), a, fz(a) + tall(a))]; b.add(P, [[0, 1, 2, 3]], (CREAM if i % 2 else 'e8432f') if a < RAMP - .1 else ('fdf0dc' if i % 2 else 'f1dfca'), False, None, .01, (k * 40, (a + c) / 2, 3)); b.tube([P[3], P[2]], .16, 5, YELLOW)
    for y in (1.6, 5.4, 9.2):                                                                # up you go
        n = 4; w = (half(y) - 1.4) * 2 / n
        for i in range(n):
            m = -half(y) + 1.4 + w * (i + .5)
            for e in (-1, 1): lay([(m, y + 2.3), (m + e * w / 2, y), (m + e * w / 2, y - 1.3), (m, y + 1.)], CREAM)
    for k in range(20): a, c = -10 + k, -9 + k; lay([(a, .02), (c, .02), (c, .85), (a, .85)], YELLOW if k % 2 else NIGHT, .03)
    for i in range(8):                                                                       # eight places, the first one all the way at the front
        x, y = 3.3 if i % 2 else -3.3, 42.5 - 7 * (i // 2); c = (CORAL, TEAL, YELLOW, '3f86c4')[i // 2]
        for p, r, s_, t in ((-1.9, -1.65, -2.8, 2.8), (1.65, 1.9, -2.8, 2.8), (-1.9, 1.9, 2.6, 2.85)): lay([(x + p, y + s_), (x + r, y + s_), (x + r, y + t), (x + p, y + t)], c)
        words(b, lambda u, v, d, x=x, y=y: q(x + u, y + v, .03), '%d%s' % (4 - i // 2, 'AB'[i % 2]), 2.2, 1.5, c, 0, -1.9, 0)
    for e in (-1, 1):
        for y in np.arange(RAMP + 1, HOLD, 2.): l.box((e * 6.62, y, FLOOR + .1), (.12, .9, .1), 'ffd98a', None, .02)
    X = np.linspace(-6.8, 6.8, 11); Z = np.linspace(0, 7, 6); net = lambda x, z: (x, HOLD + z / 7 + .5 * sin(pi * (x + 6.8) / 13.6) * sin(pi * z / 7), FLOOR + z)      # the net
    for x in X: b.tube([net(x, z) for z in Z], .09, 4, 'ff8638')
    for z in np.linspace(0, 7, 8): b.tube([net(x, z) for x in X], .09, 4, 'ff8638')
    b.add([(-7.6, HOLD + 1.5, FLOOR), (7.6, HOLD + 1.5, FLOOR), (7.6, HOLD + 1.5, 10.4), (-7.6, HOLD + 1.5, 10.4)], [[0, 1, 2, 3]], 'f1dfca', False, None, 0, (0, 80, 6)); sign_ = BACK(0, HOLD + 1.4, 5.6); b.slab(oblong(6.4, 4.2, .6, 3), 0, .1, TEAL, sign_); words(b, flat(sign_), 'COCKPIT', 5.2, 1., CREAM, 0, .7, .14); words(b, flat(sign_), 'NOT A SHORTCUT', 5.4, .7, YELLOW, 0, -.8, .14); return dict(paint=b, lamp=l)


def hull():
    b, g, l = Batch(103), Batch(104), Batch(105); n = 28; R_ = lambda y: 9. * (1 if y < 44 else max(0., 1 - ((y - 44) / 20.) ** 2.4) ** .5)

    def ring(y, k=1.): r = max(R_(y), .4) * k; return [(r * cos(a) * .98, y, max(9. + r * sin(a) - (9 - r) * .25, 1.1 if k == 1 else 1.25)) for a in [-pi / 2 + tau * (i + .5) / n for i in range(n)]]
    Y = [14, 20, 26, 32, 38, 44, 48, 51.5, 54.5, 57, 59, 60.8, 62.2, 63.2, 63.75]; Q = [ring(y) for y in Y]; I = [ring(y, .985) for y in Y if y <= 48]

    def paint(p): z = p[2]; d = z - (7.4 + .012 * max(0, p[1] - 40) ** 1.5); return BELLY if d < -1.35 else YELLOW if d < -1. else LINE_ if d < .1 else SKY_
    for i in range(n):                                                                       # outside: smooth bands of colour along the whole plane
        k = (i + 1) % n; m = lambda row, j: V(row[j])
        for p, q in zip(Q, Q[1:]):
            c = V(tuple(sum(v[a] for v in (p[i], p[k], q[k], q[i])) / 4 for a in range(3))); b.add([p[i], p[k], q[k], q[i]], [[0, 1, 2, 3]], paint((c.x, 0, c.z + (9 - R_(c.y)) * .25)), True, None, .01, (0, c.y - 1, 9))
        for j, (p, q) in enumerate(zip(I, I[1:])):                                           # inside: panels between ribs
            c = (p[i][2] + p[k][2]) / 2; col = 'fbeedd' if c > 14.5 else ('ffd9b8' if j % 2 else 'fbe3c8') if c > 8.5 else ('8fc7bd' if j % 2 else '7fb9b0'); b.add([p[i], p[k], q[k], q[i]], [[0, 1, 2, 3]], col, False, None, .01, V(p[i]) * 2 - V((0, 2 * p[i][1] - (p[i][1] + q[i][1]) / 2, 9)))
        e0, e1 = ring(14, 1.035)[i], ring(14, 1.035)[k]; f0, f1 = ring(14, .95)[i], ring(14, .95)[k]; b.add([(e0[0], 13.6, e0[2]), (e1[0], 13.6, e1[2]), (f1[0], 13.6, f1[2]), (f0[0], 13.6, f0[2])], [[0, 1, 2, 3]], YELLOW if i % 2 else NIGHT, False, None, 0, (0, 40, 9)); b.add([(e0[0], 13.6, e0[2]), (e1[0], 13.6, e1[2]), (e1[0], 15, e1[2]), (e0[0], 15, e0[2])], [[0, 1, 2, 3]], YELLOW if i % 2 else NIGHT, False, None, 0, (0, 14.3, 9))
    for y in (20, 26, 32, 38, 44): R = ring(y, .965); b.tube([R[i % n] for i in range(6, n - 5)], .2, 5, ORANGE)
    for e in (-1, 1):
        for y in np.arange(18, 46, 5.): l.box((0, 0, 0), (1.1, 3., .12), 'fff1c9', at(e * 2.6, y, 17.05) @ rot('Y', e * 17), .03)
        for i, y in enumerate(np.arange(18, 45, 4.4)):                                       # overhead lockers. None of them closes
            b.box((e * 7.1, y, 11.4), (1.9, 4.1, 1.7), ('fdf6ec', 'f1dfca')[i % 2], None, .15)
            if i % 2: b.box((e * 5.9, y, 12.55), (1.5, 4., .14), CORAL, None, .04); bag(b, 2.6, 1.2, 1.1, LEATHER[(i + (e > 0)) % 5], at(e * 6.6, y, 10.9) @ rot('Z', 88 * e)); b.box((e * 6.12, y, 11.4), (.06, 3.4, 1.2), NIGHT, None, .02)
            else: b.box((e * 6.1, y, 11.2), (.1, 1., .2), NIGHT, None, .03)
        for i, y in enumerate(np.arange(17.5, 58, 3.05)):                                    # round windows outside, holiday outside the windows inside
            r = R_(y); x = lambda z, r=r: .98 * sqrt(max(r * r - (z - 9 + (9 - r) * .25) ** 2, .01)); z = 10.6 - .02 * max(0, y - 44) ** 1.4; t = (z - 9 + (9 - r) * .25) / r; O = face((e * x(z), y, z), (0, e, 0), (-e * t, 0, sqrt(1 - t * t))); b.slab(oblong(1.7, 2.1, .7, 3), -.12, .1, CREAM, O); g.slab(oblong(1.2, 1.6, .55, 3), -.1, .14, '2f6f92', O)
            if y < 45: W_ = face((e * (x(8.7) - .32), y, 8.6), (0, -e, 0), (0, 0, 1)); b.slab(oblong(1.5, 1.7, .6, 3), 0, .1, CREAM, W_); l.slab(oblong(1.1, 1.3, .5, 3), 0, .13, ('bfe8ff', 'ffe2ee', 'd8f3ff')[i % 3], W_)
        M = face((e * 9.02, 34, 13.1), (0, e, 0), (-e * .47, 0, .88)); words(b, flat(M), 'BRRR AIR', 24, 3.1, BELLY, 0, 0, .1)
        T = [(7, 27), (30.5, 16.5), (31.5, 21.), (7, 42)] if e > 0 else [(-7, 42), (-31.5, 21.), (-30.5, 16.5), (-7, 27)]; b.slab(T, 7., 7.8, SKY_, None, LINE_); b.slab([(e * x, y) for x, y in ((29.5, 17), (31.4, 16.), (32.2, 21.5), (30.8, 21.6))][::e], 7.6, 11., LINE_)
        b.slab([(e * x, y) for x, y in ((9, 26.8), (26, 19.2), (26.4, 20.4), (9, 28.6))][::e], 7.75, 7.9, ORANGE)
        T_ = at(e * 18, 0, 5.2) @ rot('X', -90); b.lathe([(1.5, 22.5), (2.3, 25), (2.65, 29), (2.75, 34), (2.4, 35.2)], 16, [NIGHT, YELLOW, LINE_, YELLOW, SKY_], T_, True, (True, False)); b.lathe([(2.4, 35.2), (2.05, 35.), (1.9, 33.6)], 16, NIGHT, T_, False, (False, True)); b.lathe([(.7, 33.6), (.6, 34.6), (.05, 35.3)], 9, ['ffffff', LINE_], T_); [b.box((0, 0, 0), (.3, 1.6, .1), STEEL, T_ @ rot('Z', 45 * j) @ at(1.2, 0, 34.) @ rot('X', 30), .02) for j in range(8)]; b.box((e * 18, 28, 7.2), (.7, 6, 1.6), SKY_, None, .1)
        T = [(1, 7), (15, .2), (15.6, 3.6), (1, 14)] if e > 0 else [(-1, 14), (-15.6, 3.6), (-15, .2), (-1, 7)]; b.slab(T, 18.3, 18.9, LINE_, None, YELLOW)
        ski = [(e * 8.4, y, z) for y, z in ((15.5, .32), (30, .3), (43, .3), (46, .5), (48.4, 1.5), (49.6, 2.9))]             # it has put its skis on
        for p, q in zip(ski, ski[1:]): b.add([(p[0] + d * 1.05, p[1], p[2] + u) for u in (0, .28) for d in (-1, 1)] + [(q[0] + d * 1.05, q[1], q[2] + u) for u in (0, .28) for d in (-1, 1)], [[0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5], [0, 1, 3, 2], [4, 5, 7, 6]], [TEAL, YELLOW, TEAL, TEAL, TEAL, TEAL], False, None, .01, (p[0], (p[1] + q[1]) / 2, (p[2] + q[2]) / 2 + .14))
        for y in (24, 34): b.lathe([(.85, -.45), (1., -.3), (1., .3), (.85, .45)], 12, NIGHT, at(e * 8.4, y, 1.5) @ rot('Y', 90)); b.lathe([(.45, -.5), (.45, .5)], 9, YELLOW, at(e * 8.4, y, 1.5) @ rot('Y', 90))
        drift(b, e * 12, 32, 7.75, 3.4, 2.2, .7, 10, 4); drift(b, e * 17.5, 28.5, 7.75, 3., 1.8, .6, 10, 4); drift(b, e * 24, 24., 7.75, 2.6, 1.5, .5, 9, 4); drift(b, e * 9, 6.4, 18.85, 3., 1.5, .5, 9, 4)
    # the open back door, folded up under the tail
    b.slab([(-7, 14), (-3.2, -3), (3.2, -3), (7, 14)], 0, .35, SKY_, Matrix(((1, 0, 0, 0), (0, 1, 0, 0), (0, -.176, 1, 17.1), (0, 0, 0, 1))), LINE_)
    b.add([(-7, 14.05, 14.8), (7, 14.05, 14.8), (3.4, 6, 18.4), (-3.4, 6, 18.4)], [[0, 1, 2, 3]], SKY_, False, None, 0, (0, 20, 10))
    U = [(x, y, z) for x, y, z in ((3.2, -3, 17.95), (0, -3, 18.6), (-3.2, -3, 17.95), (7, 14, 15), (0, 14, 18.2), (-7, 14, 15))]; b.add(U, [[0, 1, 4, 3], [1, 2, 5, 4], [0, 2, 1]], SKY_, False, None, 0, (0, 8, 15))
    F = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))                    # the fin with two crossed skis
    b.slab([(15, 17.8), (4.6, 30), (-2.6, 30), (-1.6, 17.8)], -.5, .5, BELLY, F, YELLOW); b.slab([(5.9, 28.5), (4.6, 30), (-2.6, 30), (-2.45, 28.5)], -.56, .56, LINE_, F)
    for e in (-1, 1):
        G = face((e * .53, 2.9, 24), (0, e, 0), (0, 0, 1)); b.slab(disc(3.1, 22), -.02, .06, CREAM, G)
        for t in (-1, 1): S = G @ rot('Z', 32 * t); b.slab([(-.32, -2.4), (.32, -2.4), (.32, 1.9), (.12, 2.6), (-.32, 2.4)], 0, .1 + .04 * (t > 0), LINE_ if t > 0 else TEAL, S)
        b.slab(disc(.62, 12), 0, .2, YELLOW, G)
    drift(b, 0, 1.2, 29.95, .55, 3.6, .6, 9, 4)
    b.box((0, -3.1, 18.8), (10.6, .5, 3.3), CREAM, None, .3); b.box((0, -3.2, 18.8), (10., .5, 2.8), NIGHT, None, .2); S = BACK(0, -3.47, 18.8); words(b, flat(S), 'FLIGHT 10', 8.6, 1.35, YELLOW, 0, .45, .06); words(b, flat(S), 'WAITS FOR NOBODY', 8.2, .6, CREAM, 0, -.85, .06); [l.egg((x, -3.35, z), (.17, .17, .17), 6, 4, 'ffe39a') for x in np.linspace(-4.9, 4.9, 9) for z in (17.05, 20.55)]
    b.box((0, HOLD - 1.1, 11.6), (12.6, .4, 3.), CREAM, None, .2); b.box((0, HOLD - 1.2, 11.6), (12.1, .4, 2.5), NIGHT, None, .1); S = BACK(0, HOLD - 1.42, 11.6); words(b, flat(S), 'THIS ONE GOES SKIING', 11., 1.2, CREAM, 0, .35, .05); words(b, flat(S), 'PLEASE STAY IN YOUR CARS', 9., .6, YELLOW, 0, -.75, .05)
    # a rack on the roof, like on any family car
    for y in (25, 37): b.box((0, y, 18.35), (6.4, .5, .5), NIGHT, None, .08)
    for i, (x, c) in enumerate(((-2.4, CORAL), (-1.3, CORAL), (1.3, YELLOW), (2.4, YELLOW))): b.slab([(x - .42, 20), (x + .42, 20), (x + .42, 41), (x, 42.6), (x - .42, 41)], 18.6, 18.85, c, None, CREAM)
    b.slab(oblong(1.5, 11, .7, 4, 0, 30.5), 18.6, 18.9, TEAL, None, CREAM); words(b, lambda u, v, d: (v * -1, 30.5 + u, 18.92 + d), 'MINE', 6, 1., CREAM, 0, 0, .01)
    b.tube([(-1.9, 41.6, 18.8), (-1.9, 43.6, 19.4), (-1.9, 44.6, 20.6)], .3, 5, CORAL); g.box((0, 0, 0), (5.2, .5, 1.9), '1d3348', at(0, 59.2, 12.1) @ rot('X', 48), .2); [g.box((0, 0, 0), (.5, 2.6, 1.7), '1d3348', at(e * 4., 57.9, 11.9) @ rot('Z', e * 32) @ rot('Y', e * -30), .15) for e in (-1, 1)]
    b.egg((0, 63.9, 7.5), (.9, .7, .9), 10, 6, 'ff5a45'); b.tube([(0, 52, 1.4), (0, 52, 4)], .4, 7, STEEL); b.box((0, 52.6, .45), (1.8, 5.4, .28), TEAL, None, .05); b.lathe([(.9, -.5), (.9, .5)], 12, NIGHT, at(0, 52, 1.5) @ rot('Y', 90)); return dict(paint=b, glass=g, lamp=l)
