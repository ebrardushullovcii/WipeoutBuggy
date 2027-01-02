"""The things people built: four entrances, the race gate, the scarecrow, the popcorn silo, the stranded ship, tower squares, signs, farm things and the UFO.

Where the layout has a solid shape, the piece here goes all the way round it. +X is the way through a gate, or where something looks."""
from kit import *
FACE = rot('Z', 90)                                                          # letters that look along +X
BACK = rot('Z', -90)


def post(b, y, h, r, col, n=10, foot=None):
    """A round post round the layout's one. col: stripes from the bottom up."""
    m = len(col); b.lathe([(r, -1.5 + (h + 1.5) * i / m) for i in range(m + 1)], n, col, at(0, y), True, (False, True)); b.lathe([(r + .45, -.8), (r + .45, .35), (r + .15, .7)], n, foot or INK, at(0, y), False, (False, True))


def rope(b, a, c, sag, n=9): return [V(a).lerp(V(c), i / (n - 1)) - Z * sag * 4 * (i / (n - 1)) * (1 - i / (n - 1)) for i in range(n)]


def pennants(b, a, c, sag, cols, size=.8, n=12):
    p = rope(b, a, c, sag, n + 1); b.tube(p, .045, 3, INK)
    for i in range(n): d = (p[i + 1] - p[i]); q = [p[i] + d * .1, p[i] + d * .9, (p[i] + p[i + 1]) / 2 - Z * size]; b.add(q, [[0, 1, 2], [2, 1, 0]], cols[i % len(cols)], False, None, .02)


def ring_buoy(b, M, r=1.1):
    n = 16; P = lambda t, u: V(((r + .28 * cos(u)) * cos(t), .28 * sin(u), (r + .28 * cos(u)) * sin(t)))
    for i in range(n): b.add([P(tau * (i + a) / n, tau * k / 6) for a in (0, 1) for k in range(6)], [[k, (k + 1) % 6, 6 + (k + 1) % 6, 6 + k] for k in range(6)], ORANGE if i // 2 % 2 else CREAM, True, M, .01)


def gate_ship():
    """1 · Stranded Bow. Built from what fell off the ship: two masts, a lifeboat and all of the life rings."""
    b = Piece(1)
    for y in (-11, 11):
        post(b, y, 11.5, 1.45, [CREAM, CREAM, TEAL, CREAM, CREAM, TEAL, CREAM]); b.ball((0, y, 12), .8, GOLD, 10, 6)
        for z in (3.2, 6.3): ring_buoy(b, at(1.6, y, z) @ rot('Z', 90))
    prof = [(-10.4, 0.), (-9.2, 1.05), (-6, 1.5), (0, 1.62), (6, 1.5), (9.2, 1.05), (10.4, 0.)]                    # the lifeboat, lying across both masts
    for (y0, w0), (y1, w1) in zip(prof, prof[1:]):
        rows = [(1., 11.5, CREAM), (.95, 10.4, TEAL), (.62, 9.3, TEAL), (0., 8.75, INK)]
        for (k0, z0, c), (k1, z1, _) in zip(rows, rows[1:]):
            for s in (-1, 1): e0, e1 = .35 * (abs(y0) / 10.4) ** 2, .35 * (abs(y1) / 10.4) ** 2; b.add([(s * k0 * w0, y0, z0 + e0), (s * k0 * w1, y1, z0 + e1), (s * k1 * w1, y1, z1 + e1), (s * k1 * w0, y0, z1 + e0)], [[0, 1, 2, 3]], c, False, None, .02, (0, (y0 + y1) / 2, 11.2))
    b.board(0, 9.95, 13.5, 1.75, CREAM, FACE, .14, None, -1.72); b.write('WELCOME ASHORE', 1.35, INK, at(1.84, 0, 9.95) @ FACE, .06, wide=12.8); b.box((.2, 0, 7.6), (.3, 8.6, 1.25), GOLD, None, .06); [b.box((.2, k * 3.8, 8.5), (.12, .12, 1.2), INK) for k in (-1, 1)]; b.write('MIND THE CORN', .95, RED, at(.37, 0, 7.6) @ FACE, .05, wide=7.8)
    pennants(b, (0, -11, 12.6), (0, 11, 12.6), -1.6, [RED, CREAM, TEAL, GOLD]); return b


def gate_bus():
    """2 · Bus Stop. The last bus left in 1974 and nobody has told the surfers."""
    b = Piece(2)
    for y in (-11, 11): post(b, y, 9.4, 1.45, [GOLD, INK] * 4 + [GOLD])
    b.box((0, 0, 9.6), (3., 27, .5), TEAL, None, .12); b.box((0, 0, 9.98), (3.6, 27.6, .3), CREAM, None, .1)
    b.board(0, 7.75, 16, 2.6, INK, FACE, .5, STEEL, -1.2); b.write('LAST BUS  1974', 1.75, GOLD, at(1.5, 0, 8.15) @ FACE, .06, wide=14.4); b.write('NEXT BUS: ASK THE COW', .72, 'ffd98a', at(1.52, 0, 6.95) @ FACE, 0, wide=13)
    M = at(0, 11, 9.8); b.tube([(0, 11, 9.8), (0, 11, 12.2)], .16, 6, STEEL); b.lathe([(1.55, -.12), (1.55, .12)], 20, TEAL, at(0, 11, 13.4) @ rot('Y', 90), False); b.lathe([(1.25, -.15), (1.25, .15)], 20, CREAM, at(0, 11, 13.4) @ rot('Y', 90), False); b.write('BUS', .95, TEAL, at(.2, 11, 13.4) @ FACE, .06)
    b.tube([(0, -11, 9.8), (0, -11, 12)], .16, 6, STEEL); b.lathe([(1.3, -.2), (1.3, .2)], 16, INK, at(0, -11, 13) @ rot('Y', 90), False); b.lathe([(1.08, -.23), (1.08, .23)], 16, CREAM, at(0, -11, 13) @ rot('Y', 90), False)       # a clock without hands
    for i in range(12): t = i * tau / 12; b.box((.26, -11 + .85 * sin(t), 13 + .85 * cos(t)), (.05, .1, .16), INK)
    b.bulbs([(1.6, y, 9.35) for y in np.linspace(-12, 12, 13)], .2); return b


def gate_fair():
    """3 · County Fair. Two candy sticks, a striped tent roof and more bulbs than power."""
    b = Piece(3)
    for y in (-11, 11):
        n = 12; r = 1.5; turns = 7
        for k in range(turns * 3):
            z0, z1 = -1 + k * .5, -1 + (k + 1) * .5
            for i in range(n): t, u = tau * i / n, tau * (i + 1) / n; b.add([(r * cos(t), y + r * sin(t), z0), (r * cos(u), y + r * sin(u), z0), (r * cos(u), y + r * sin(u), z1), (r * cos(t), y + r * sin(t), z1)], [[0, 1, 2, 3]], RED if (i + k) % 6 < 3 else CREAM, True, None, .01)
        b.lathe([(1.95, 9.3), (1.95, 9.9)], 12, GOLD, at(0, y), False); b.ball((0, y, 10.9), 1.15, TEAL, 12, 7); b.ball((0, y, 12.2), .35, GOLD, 8, 5)
    m = 22
    for i in range(m):                                                       # the roof hangs over in scallops
        y0, y1 = -10 + 20 * i / m, -10 + 20 * (i + 1) / m; c = RED if i % 2 else CREAM; ym = (y0 + y1) / 2; h = lambda y: 12.3 - .018 * y * y
        for s in (-1, 1): b.add([(0, y0, h(y0)), (0, y1, h(y1)), (s * 1.9, y1, 10.1), (s * 1.9, y0, 10.1)], [[0, 1, 2, 3]], c, False, None, .01, (0, ym, 9)); b.add([(s * 1.9, y0, 10.1), (s * 1.9, y1, 10.1), (s * 1.95, y1 - .15, 9.55), (s * 1.95, ym, 9.3), (s * 1.95, y0 + .15, 9.55)], [[0, 1, 2, 3, 4]], c, False, None, .01, (0, ym, 9.8))
    b.board(0, 8.35, 17.4, 2.5, VIOLET, FACE, .4, GOLD, -1.); b.write('COUNTY FAIR', 2.15, 'ffd75e', at(1.24, 0, 8.55) @ FACE, .08, wide=15.8); b.write('NOBODY WINS  EVERYBODY PAYS', .5, CREAM, at(1.23, 0, 7.4) @ FACE, 0, wide=14)
    b.bulbs([(1.4, y, z) for z in (7.05, 9.65) for y in np.linspace(-8.6, 8.6, 12)], .2); return b


def gate_barn():
    """4 · Barn Dance. The front of a barn without the barn."""
    b = Piece(4)
    for y in (-11, 11): post(b, y, 9.6, 1.45, [BARN, 'b5342f', BARN, 'b5342f', BARN], 8, 'e9d9b4')
    line = [(-13.4, 8.3), (-10.2, 11.9), (0, 15.2), (10.2, 11.9), (13.4, 8.3)]
    for (y0, z0), (y1, z1) in zip(line, line[1:]): b.beam((0, y0, z0), (0, y1, z1), (3.4, .55), CREAM, None, .1); b.beam((0, y0, z0 + .5), (0, y1, z1 + .5), (3.9, .3), INK, None, .08)
    m = 18
    for i in range(m):                                                       # boards between the roof and the beam
        y = -11.4 + 22.8 * (i + .5) / m; top = float(np.interp(y, *zip(*line))) - .2; b.box((0, y, (9.3 + top) / 2), (1.3, 22.8 / m - .05, top - 9.3), BARN if i % 2 else 'b5342f', None, .04)
    b.box((0, 0, 9.1), (2.2, 24, .7), CREAM, None, .1); b.write('BARN DANCE', 2.2, CREAM, at(.7, 0, 11.4) @ FACE, .12, wide=15.5); b.write('NO BOOTS  NO BOARDS  NO SENSE', .5, INK, at(1.13, 0, 9.1) @ FACE, 0, wide=17)
    b.write('NO BARN BACK HERE', 1.9, CREAM, at(-.7, 0, 11.3) @ rot('Z', -90), .12, wide=16)                     # for everybody who looks back from the tank
    b.lathe([(1., -.1), (1., .1)], 6, GOLD, at(.7, 0, 13.65) @ rot('Y', 90), False)
    for k in (-1, 1): p = rope(b, (1.5, k * 11, 9), (1.5, 0, 8.6), 1.1, 11); b.tube(p, .05, 3, INK); b.bulbs([q - Z * .22 for q in p[1:-1]], .2)
    return b


def cob(b, y, h, r):
    """A post that is a corn cob, half unwrapped."""
    n = 14; prof = lambda z: r * (1 - .55 * max(0, (z - h * .72) / (h * .28)) ** 2.2); rows = 15
    for k in range(rows):
        z0, z1 = h * k / rows, h * (k + 1) / rows
        for i in range(n): t, u = tau * (i + .06) / n, tau * (i + .94) / n; tm = (t + u) / 2; a, c = prof(z0 + .06), prof(z1 - .06); mid = (prof((z0 + z1) / 2) + .22); q = [(a * cos(t), y + a * sin(t), z0 + .06), (a * cos(u), y + a * sin(u), z0 + .06), (c * cos(u), y + c * sin(u), z1 - .06), (c * cos(t), y + c * sin(t), z1 - .06), (mid * cos(tm), y + mid * sin(tm), (z0 + z1) / 2)]; b.add(q, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], mix(GOLD, b.r.choice(['ff9f1c', 'ffe07a', 'ffb81f']), .5), False, None, .02)
    b.lathe([(r * .97, -1), (r * .97, h * .97)], n, 'b86a14', at(0, y), True, (False, True))
    for j in range(5): t = tau * j / 5 + .3; w = .62; P = lambda a, d, z: ((d) * cos(t + a), y + d * sin(t + a), z); b.add([P(-w, r + .08, -1), P(w, r + .08, -1), P(w * .9, r + .3, h * .3), P(-w * .9, r + .3, h * .3), P(0, r + 1.5, h * (.52 + .06 * (j % 3)))], [[0, 1, 2, 3], [3, 2, 4], [1, 0, 3, 2], [2, 3, 4]], ['4f8f3a', '7fb648', '3c7432', '5d9a40'], False, None, .03)


def race_gate():
    """Out to the race Short Cut: two cobs and a pair of hedge shears as wide as a road."""
    b = Piece(7)
    for y in (-12, 12): cob(b, y, 15.6, 1.62)
    b.box((0, 0, 15.7), (3.1, 27.1, 1.5), 'e8873a', None, .15); b.box((0, 0, 16.6), (3.5, 27.6, .35), CREAM, None, .08)
    for s in (-1, 1):
        F = BACK if s < 0 else FACE; b.board(0, 13.6, 17.5, 3.1, TEAL, F, .5, CREAM, -.9); b.write('SHORT CUT', 2.5, 'ffe07a', at(s * 1.17, 0, 13.65) @ F, .1, wide=16.2)
    for k in (-1, 1):                                                        # the shears, open
        a = V((k * .2, 0, 20.4)); f = radians(60); d = V((0, k * cos(f), sin(f))); up = V((0, -k * sin(f), cos(f))); q = [a - up * .5, a + d * 7.4 - up * .35, a + d * 5.6 + up * .75, a + up * .6]; x = X * .16; mid = a + d * 3
        for s in (-1, 1): b.add([p + x * s for p in q], [[0, 1, 2, 3]], 'e8f0f2', False, None, .02, mid)
        for i in range(4): p, r = q[i], q[(i + 1) % 4]; b.add([p - x, r - x, r + x, p + x], [[0, 1, 2, 3]], STEEL, False, None, .02, mid)
        h = a - d * 1.; o = a - d * 2.4; b.beam(a, h, .5, RED); b.tube([o + d * 1.45 * cos(u) + up * .95 * sin(u) for u in np.linspace(0, tau, 13)], .3, 6, RED)
    b.ball((0, 0, 20.4), .55, GOLD, 10, 6); b.bulbs([(s * 1.75, y, 16.6) for s in (-1, 1) for y in np.linspace(-13, 13, 14)], .22); return b


def barrier():
    """The bar that rises when you've won. Its outline is the layout's, to the centimetre, because this one stops the car itself."""
    b = Piece(8); x, y, h = .5, 10.5, 4.5
    b.box((0, 0, h / 2), (2 * x, 2 * y, h), INK, None, .02)
    for s in (-1, 1):
        F = FACE if s > 0 else BACK; k = s * (x + .012)
        for i in range(4): z = .3 + i * 1.08; b.add([(k, -y + .1, z), (k, y - .1, z), (k, y - .1, z + .85), (k, -y + .1, z + .85)], [[0, 1, 2, 3]], CREAM if i % 2 else RED, False, None, .01, (0, 0, z))
        for q in (-1, 1): k2 = k + s * .01; b.add([(k2, q * 4.2, .25), (k2, q * 5.4, .25), (k2, q * 9.9, 4.3), (k2, q * 8.7, 4.3)], [[0, 1, 2, 3]], WOOD, False, None, .02, (0, q * 7, 2))
        k3 = k + s * .02; b.add([(k3, -3.7, .55), (k3, 3.7, .55), (k3, 3.7, 3.95), (k3, -3.7, 3.95)], [[0, 1, 2, 3]], GOLD, False, None, .01, (0, 0, 2)); b.write('CLOSED\nWIN FIRST', 1.3, INK, at(k3 + s * .01, 0, 2.25) @ F, .02, wide=6.8)
    return b


def crow(b, M, s=1.):
    b.ball((0, 0, .42), .36, '2d2a4a', 8, 5, .9, M @ rot('Y', -20)); b.ball((.3, 0, .85), .23, '37335c', 7, 5, 1., M); b.lathe([(.1, 0), (.001, .38)], 4, GOLD, M @ at(.48, 0, .85) @ rot('Y', 95), False); b.box((-.45, 0, .35), (.5, .22, .08), '231f3c', M @ rot('Y', 18))
    for k in (-1, 1): b.ball((.44, k * .13, .93), .07, 'ffffff', 5, 4, 1., M); b.tube([(0, k * .12, .15), (.02, k * .12, -.05)], .035, 3, ORANGE, M)


def scarecrow():
    """32 m of lifeguard. It guards the corn, and has never lost a swimmer."""
    b = Piece(9); b.lathe([(1.45, -2), (1.3, 6), (1.35, 13)], 10, [WOOD, '8a5432'], None, True, (False, False)); body = [(3.3, 12.2), (3.6, 14), (3.4, 18), (3.9, 21), (3., 22.6), (1.3, 23.6)]; r = b.r
    wide = rot('Z', 90)
    b.lathe([(3.5, 11.6), (3.6, 13.6)], 16, '2f6fc0', wide, True, (True, False), 0, .74); b.lathe(body, 18, [CREAM, RED, 'd8402f', 'd8402f', RED], wide, True, (False, True), 0, .68)
    for s in (-1, 1): b.lathe([(1.75, 9.), (1.95, 9.5), (1.85, 12.4)], 12, [CREAM, '2f6fc0'], at(0, s * 1.75), True, (True, False)); [b.lathe([(.5, 5.6 - i % 2 * .5), (1.1, 9.2)], 5, STRAW, at(.9 * cos(i * 1.26), s * 1.75 + .9 * sin(i * 1.26)), False) for i in range(5)]
    b.write('LIFE\nGUARD', 2.1, CREAM, at(2.42, 0, 18.4) @ FACE, .7, wide=4.3); b.box((2.3, 0, 15.1), (.7, 3.2, .8), CREAM, None, .1); b.box((2.3, 0, 15.1), (.72, .8, 2.8), CREAM, None, .1); b.tube([(1.6, -1.2, 23.4), (2.75, 0, 20.9), (1.6, 1.2, 23.4)], .09, 5, INK); b.ball((2.8, 0, 20.8), .35, GOLD, 8, 5)
    for s in (-1, 1):
        b.lathe([(1.75, 0), (1.5, 2.8), (1.72, 4.3)], 10, [RED, 'd8402f'], at(0, s * 2.6, 21.1) @ rot('X', -90 * s), True, (False, True)); b.tube([(0, s * 6.5, 21.1), (0, s * 9.6, 20.9)], .55, 8, WOOD)
        for i in range(9): t = i * tau / 9; d = V((.75 * cos(t), 0, .75 * sin(t))); b.add([V((0, s * 6.7, 21.1)) + d * .6, V((0, s * 6.7, 21.1)) + d * 1.5, V((0, s * 9.4 + s * r.uniform(-.3, .9), 21)) + d * 1.9 - Z * .4], [[0, 1, 2], [2, 1, 0]], mix(STRAW, 'fff0b0', r.random()), False, None, .05)
    ring_buoy(b, at(0, 7.9, 18.8) @ rot('Z', 90), 1.7); b.tube([(0, 7.9, 20.9), (0, 7.9, 20.3)], .1, 4, CREAM)
    sack = 'e3b877'; b.ball((0, 0, 27), 3.1, lambda p: mix('c4904f', 'f0cc90', min(max((p.z - 24) / 5, 0), 1)), 16, 10, 1.05); b.lathe([(1.7, 23.1), (1.5, 24.1), (1.9, 24.7)], 12, [GOLD, sack], None, True, (False, False))
    for s in (-1, 1): M = at(2.55, s * 1.2, 27.6) @ rot('Z', s * 24) @ rot('Y', 90); b.lathe([(.85, 0), (.85, .3), (.6, .42)], 12, [INK, '3c3260'], M, False); [b.ball((dx, dy, .42), .13, CREAM, 5, 3, 1., M) for dx in (-.22, .22) for dy in (-.22, .22)]
    smile = [V((3.12 * cos(a) * cos(e), 3.12 * sin(a) * cos(e), 27 + 3.2 * sin(e))) for a, e in [(k, -.62 + .55 * k * k) for k in np.linspace(-.72, .72, 9)]]; b.tube(smile, .13, 5, INK)
    for p in smile[1:-1]: b.box(tuple(p * 1.0), (.16, .1, .75), INK)
    b.lathe([(.55, 0), (.001, 1.5)], 6, ORANGE, at(3., 0, 26.9) @ rot('Y', 88), False)
    hat = [(5.4, 29.2), (5.2, 29.55), (3., 29.9), (2.7, 31.4), (2., 32.3), (.01, 32.5)]; b.lathe(hat, 18, [mix(STRAW, 'b98d3a', .5), STRAW, RED, 'f0d680', STRAW], rot('Y', 5), True, (True, False))
    for y, t, z in ((-8.2, 20, 21.45), (-5.6, -30, 22.8), (4.6, 10, 22.8), (6.1, 160, 22.8)): crow(b, at(0, y, z) @ rot('Z', t) @ Matrix.Scale(1.5, 4))
    crow(b, at(-.6, 1., 32.6) @ rot('Z', 30) @ Matrix.Scale(1.5, 4)); return b


def silo(legs):
    """A popcorn bucket as big as a house. Drive in below and it pops. legs: where the layout's three legs stand."""
    b = Piece(10); n = 32; r = b.r; R = lambda z: 8.9 + (z - 9.4) * .085
    for i in range(n):
        t, u = tau * i / n, tau * (i + 1) / n; c = RED if i // 2 % 2 else CREAM
        for z0, z1 in ((9.4, 15), (15, 22.4)): a, e = R(z0), R(z1); b.add([(a * cos(t), a * sin(t), z0), (a * cos(u), a * sin(u), z0), (e * cos(u), e * sin(u), z1), (e * cos(t), e * sin(t), z1)], [[0, 1, 2, 3]], c, True, None, .02)
        a = R(22.4); b.add([(a * cos(t), a * sin(t), 22.4), (a * cos(u), a * sin(u), 22.4), ((a + .35) * cos((t + u) / 2), (a + .35) * sin((t + u) / 2), 23.2)], [[0, 1, 2], [2, 1, 0]], c, False, None, .02)
    b.lathe([(4.4, 9.9), (8.95, 9.35)], n, [INK], None, False, (False, False)); b.lathe([(9.15, 9.1), (9.3, 9.7)], n, GOLD, None, False, (False, False)); b.lathe([(4.3, 14.), (4.4, 9.9)], 16, '5b2430', None, True, (False, False)); b.add([(4.3 * cos(tau * i / 16), 4.3 * sin(tau * i / 16), 13.9) for i in range(16)], [list(range(16))[::-1]], 'ffb347')
    for i in range(74):                                                      # popcorn
        t = i * 2.4; d = 9.4 * sqrt((i + .5) / 74); s = r.uniform(1.25, 1.75); z = 22.6 + 5.2 * (1 - (d / 9.6) ** 2) + r.uniform(-.3, .3); b.ball((d * cos(t), d * sin(t), z), s, mix(r.choice(['fff6dc', 'ffeab0', 'fff9ea']), 'ffc75a', .45 * (r.random() < .3)), 6, 4, r.uniform(.75, 1.))
    for i in range(7): t = (.0, .5, -.45, 3., 3.5, 2.7, .25)[i]; d = 10.6 + r.uniform(0, 1.2); b.ball((d * cos(t), d * sin(t), 21.5 - i % 3 * 3.2), .8, 'fff1c8', 6, 4)
    for x, y in legs: b.lathe([(1.2, -1), (1.2, .5), (.85, .7), (.8, 9.6)], 10, [INK, INK, STEEL], at(x, y), False, (False, False)); b.lathe([(.86, 3), (.86, 4.2)], 10, RED, at(x, y), False, (False, False)); b.lathe([(.86, 5.4), (.86, 6.6)], 10, RED, at(x, y), False, (False, False))
    for s in (0, 180):
        M = rot('Z', s) @ at(0, -9.75, 16.6); b.board(0, .6, 13.5, 4.4, INK, M, .4, GOLD); b.write('POPCORN', 2.7, 'ffd75e', M @ at(0, -.22, 1.35), .1, wide=12.2); b.write('OFFICIAL SUPPLIER\nTO THE MOON', .95, CREAM, M @ at(0, -.22, -.75), 0, wide=11)
        for x in np.linspace(-6.2, 6.2, 9):
            for z in (-1.62, 2.82): b.ball((x, -.3, z), .2, 'ffe9a8', 6, 4, 1., M)
    return b


def kettle():
    """Marks where the silo throws you: a hot pan full of corn."""
    b = Piece(11); b.lathe([(6., .02), (5.7, .16), (4.9, .16), (4.6, .07)], 28, [INK, STEEL, INK], None, False, (False, False)); b.lathe([(4.6, .07), (.01, .07)], 28, 'ff8a2c', None, False, (False, False))
    for i in range(60): t = i * 2.4; d = 4.4 * sqrt((i + .5) / 60); s = .2; b.add([(d * cos(t) + s * cos(tau * k / 5), d * sin(t) + s * sin(tau * k / 5), .1) for k in range(5)], [list(range(5))], [GOLD, 'ffe07a', 'fff3cf'][i % 3])
    for i in range(8): t = i * tau / 8; M = rot('Z', degrees(t)) @ at(8.4, 0, .06); b.add([M @ V(p) for p in ((1.1, -1., 0), (1.1, 1., 0), (-1., 0, 0))], [[0, 1, 2]], ORANGE)
    return b


def butter():
    """Where the silo drops you: a pat of butter on a plate, seen as a target from the air."""
    b = Piece(12); b.lathe([(6.4, .0), (6.2, .1), (5.2, .12), (5., .06), (.01, .06)], 32, [TEAL, CREAM, TEAL, CREAM], None, False, (False, False)); w = 2.1; b.add([(-w, -w, .1), (w, -w, .1), (w, w, .1), (-w, w, .1)], [[0, 1, 2, 3]], GOLD); b.add([(-w + .3, -w + .3, .12), (.6, -w + .3, .12), (.6, 0, .12), (-w + .3, 0, .12)], [[0, 1, 2, 3]], 'ffe98f'); return b


def mat(kind):
    """Where the surfers land: a doormat 12 m across."""
    b = Piece(13 + kind); c = [TEAL, INK, VIOLET, BARN][kind]; b.lathe([(6., -.3), (5.9, .13), (5.2, .15), (5.1, .15), (4.5, .15), (3., .15), (1.5, .15), (.01, .15)], 28, [c, c, CREAM, c] + [mix(c, STRAW, .82)] * 3, None, False, (False, False)); b.write(['MIND\nTHE CORN', 'WIPE\nYOUR FEET', 'TICKETS\nPLEASE', 'SHALL WE\nDANCE'][kind], 2., c, at(0, 0, .24) @ rot('Z', 90) @ rot('X', -90), 0, wide=7.2); return b


def pallet(linked):
    """A tower square: boards in a painted frame. Turquoise frames can merge."""
    b = Piece(20 + linked); f = TEAL if linked else RED; w = 4.; hue = ['d2a060', 'c18c4e', 'dbb072']
    for i in range(9): x = -3.44 + i * .86; b.box((x, 0, 0), (.8, 7., .12), hue[i % 3], None, .03)
    for s in (-1, 1): b.box((s * 3.78, 0, .02), (.44, 8., .14), f, None, .04); b.box((0, s * 3.78, .02), (7.2, .44, .14), CREAM if not linked else f, None, .04)
    for x in (-1, 1):
        for y in (-1, 1): b.lathe([(.16, .08), (.12, .12)], 6, GOLD, at(x * 3.78, y * 3.78), False)
    return b


def yard(corners):
    """The ground between squares that can merge: trodden straw with a stitched edge."""
    b = Piece(23); n = len(corners); P = [V((*c, 0)) for c in corners]; mid = sum(P, V()) / n; b.add(P, [list(range(n))], 'c9a04e', False, None, 0)
    for i in range(n):
        a, c = P[i] * .97, P[(i + 1) % n] * .97; m = max(2, int((c - a).length / 1.6)); side = (mid - (a + c) / 2).normalized() * .22
        for k in range(m): p, q = a.lerp(c, (k + .2) / m), a.lerp(c, (k + .8) / m); b.add([p + Z * .015, q + Z * .015, q + side + Z * .015, p + side + Z * .015], [[0, 1, 2, 3]], TEAL, False, None, .02, (*((p + q) / 2)[:2], -1))
    return b


# ---- The ship. UNSINKABLE 7 has parked in the field
HULL = [(24, 0), (18.5, 7.5), (10, 15.6), (-2, 20.8), (-14, 23.6), (-34, 24.2), (-58, 24.2)]


def hull_point(i, z, side):
    """The layout's bow leans out 12% from its foot to its top. This hull lies just outside of it."""
    x, y = HULL[i]; k = 1 + .12 * (z + 6) / 40; return V((x * k + (.5 if i == 0 else .25), side * y * k * 1.02, z)) if x > -15 else V((x, side * y * k * 1.02, z))


def ship(front):
    """front: the bow that stands on the playground. Otherwise the rest of the ship behind it, only to look at."""
    b = Piece(50 + front); rows = [(-6, 2.2, 'a5322f'), (2.2, 3.1, CREAM), (3.1, 12, '1d9a9c'), (12, 12.9, GOLD), (12.9, 34, 'fdf3dd'), (34, 35.2, '1d9a9c')]; ids = range(0, 4) if front else range(4, 6)
    for side in (-1, 1):
        for i in ids:
            for z0, z1, c in rows:
                m = 3 if z1 - z0 > 12 else 1
                for k in range(m): a, e = z0 + (z1 - z0) * k / m, z0 + (z1 - z0) * (k + 1) / m; f = [hull_point(i, a, side), hull_point(i + 1, a, side), hull_point(i + 1, e, side), hull_point(i, e, side)]; b.add(f, [[0, 1, 2, 3]], c, False, None, .012, (-6 if front else -36, 0, (a + e) / 2))
    top = [hull_point(i, 34.2, 1) for i in (range(0, 5) if front else range(4, 7))]; deck = top + [V((p.x, -p.y, p.z)) for p in top[::-1] if abs(p.y) > .1]; b.add(deck, [list(range(len(deck)))], PALE, False, None, 0, (deck[0].x, 0, 0))

    def on(i, f, z, side, out=.05):
        """A frame on the hull: between two points of its outline, looking out."""
        a, c = hull_point(i, z, side), hull_point(i + 1, z, side); p = a.lerp(c, f); up = (hull_point(i, z + 1, side).lerp(hull_point(i + 1, z + 1, side), f) - p).normalized(); along = (c - a).normalized() * -side; n = along.cross(up).normalized(); n = n if n.y * side > 0 or abs(n.y) < 1e-6 else -n; along = up.cross(n).normalized() * 1; M = Matrix((( *along,), (*(-n),), (*up,))).transposed().to_4x4(); return Matrix.Translation(p + n * out) @ M
    for side in (-1, 1):                                                     # portholes in two rows, some with the light still on
        for i in ids:
            l = (hull_point(i + 1, 20, side) - hull_point(i, 20, side)).length; m = max(1, int(l / 4.2))
            for z in (16.4, 20.9):
                for k in range(m): M = on(i, (k + .5) / m, z, side) @ rot('X', 90); lit = b.r.random() < .55; b.lathe([(1.15, 0), (1.05, .22), (.8, .22)], 12, [GOLD, 'e0932b'], M, False, (False, False)); b.add([(.8 * cos(tau * q / 10), .8 * sin(tau * q / 10), .1) for q in range(10)], [list(range(10))], 'ffdf8a' if lit else '2f5f78', False, M, .02)
    if front:
        for side in (-1, 1):
            b.write('UNSINKABLE', 3.6, INK, on(2, .47, 28.3, side, .2), .16, wide=12.2); b.write('7', 9.5, RED, on(3, .5, 28.2, side, .2), .16); M = on(1, .5, 9.5, side, .5); b.tube([(0, 0, 2.6), (0, 0, -2.2)], .28, 6, INK, M); b.tube([(-1.8, 0, -.9), (-1.3, 0, -2), (0, 0, -2.5), (1.3, 0, -2), (1.8, 0, -.9)], .26, 6, INK, M); b.tube([(-1., 0, 1.7), (1., 0, 1.7)], .2, 5, INK, M)
        # The farmer has already been here
        M = Matrix.Translation(hull_point(0, 25.5, 1) + X * .75) @ rot('Y', 7) @ FACE; b.box((0, 0, 0), (5.2, .25, 6.8), 'ffe14d', M, .06); b.write('PARKING\nTICKET', 1.2, RED, M @ at(0, -.16, 1.7), .05, wide=4.6); [b.box((0, -.16, z), (w, .06, .28), INK, M, .01) for z, w in ((-.2, 4), (-.95, 3.4), (-1.7, 3.8), (-2.45, 2.2))]
        rail = [hull_point(i, 35.2, 1) for i in range(4, -1, -1)] + [hull_point(i, 35.2, -1) for i in range(1, 5)]
        for h in (.7, 1.5): b.tube([p + Z * h for p in rail], .09, 4, 'ffffff')
        for p, q in zip(rail, rail[1:]): [b.tube([p.lerp(q, k / 3), p.lerp(q, k / 3) + Z * 1.5], .09, 4, 'ffffff') for k in range(3)]
        b.tube([(6, 0, 34), (6, 0, 50)], [.5, .25], 8, [CREAM]); b.tube([(6, -4, 45), (6, 4, 45)], .18, 5, WOOD); pennants(b, (6, 0, 49.5), (26, 0, 37), 1.5, [RED, GOLD, TEAL, CREAM], 1.3, 14)
    else:
        for (x0, x1, y, z0, z1), c in zip([(-52, -20, 17, 34, 39.5), (-48, -23, 14, 39.5, 44.5), (-40, -26, 11, 44.5, 49)], ['fdf3dd', 'fff8e8', 'fdf3dd']):
            b.box(((x0 + x1) / 2, 0, (z0 + z1) / 2), (x1 - x0, 2 * y, z1 - z0), c, None, .3); b.box(((x0 + x1) / 2, 0, z1), (x1 - x0 + 1.4, 2 * y + 1.4, .5), '1d9a9c', None, .1); zz = (z0 + z1) / 2
            for side in (-1, 1):
                for k in range(int((x1 - x0) / 3.2)): b.box((x0 + 2 + 3.2 * k, side * (y + .06), zz), (1.9, .2, 2.1), 'ffdf8a' if b.r.random() < .7 else '2f5f78', None, .05)
            for k in range(int(2 * y / 3.2)): b.box((x1 + .06, -y + 2 + 3.2 * k, zz), (.2, 1.9, 2.1), 'ffdf8a' if b.r.random() < .75 else '2f5f78', None, .05)
        for x in (-46, -34): b.lathe([(3.4, 44), (3.2, 53), (3.2, 53.1), (3.2, 56), (3.3, 58)], 16, [RED, RED, CREAM, INK], rot('Y', 0) @ at(x, 0), True, (False, True), 0, .75)
    return b


# ---- Farm things. Those called Drum fly away when a car hits them
def fence():
    b = Piece(60)
    for x in (-1.9, 1.9): b.box((x, 0, .62), (.24, .24, 1.35), CREAM, None, .04)
    for z in (.5, 1.): b.box((0, -.02, z), (4.1, .12, .26), 'fff8e4', rot('Y', 1.5 if z < .9 else -1), .03)
    return b


def bales(kind):
    b = Piece(61 + kind)
    if kind == 0: b.bale((0, 0, 0), (2., 1.2, 1.05))
    else:                                                                    # a round one with a face that doesn't want this
        M = at(0, 0, 1.15) @ rot('X', 90); b.lathe([(1.15, -.8), (1.2, -.6), (1.2, .6), (1.15, .8)], 16, ['c99a3e', STRAW, 'c99a3e'], M, True, (False, False))
        for s in (-1, 1): b.lathe([(1.15, 0), (.85, .03), (.55, .05), (.01, .06)] if s > 0 else [(.01, -.06), (.55, -.05), (.85, -.03), (1.15, 0)], 16, ['dcb555', 'f0d680', 'dcb555'], M @ at(0, 0, s * .8), False, (False, False))
        for k in (-1, 1): b.ball((k * .38, -.86, 1.42), .23, CREAM, 8, 5); b.ball((k * .34, -1.04, 1.4), .11, INK, 6, 4); b.beam((k * .62, -.95, 1.72 - .1 * (k > 0)), (k * .16, -.95, 1.8 - .1 * (k < 0)), .09, '7a4a22')
        b.tube([(-.32, -.9, .78), (-.12, -.94, .9), (.12, -.94, .9), (.32, -.9, .78)], .06, 5, '7a4a22')
    return b


def sign(text, col, ink, w=3.6, h=1.8, small=None):
    """A board on two short legs, readable from both sides."""
    b = Piece(70)
    for x in (-w * .32, w * .32): b.box((x, 0, .7), (.2, .2, 1.6), WOOD, None, .03)
    b.box((0, 0, 1.35 + h / 2), (w, .18, h), col, None, .05)
    for t in (0, 180): b.write(text, (.62 if not small else .56) * h / (1 + text.count('\n')) * 1.05, ink, rot('Z', t) @ at(0, -.11, 1.35 + h * (.5 if not small else .62)), 0, wide=w * .9); small and b.write(small, .2 * h, ink, rot('Z', t) @ at(0, -.11, 1.35 + h * .2), 0, wide=w * .88)
    return b


def milkcan():
    b = Piece(75); b.lathe([(.4, 0), (.44, .1), (.44, .75), (.24, 1.), (.24, 1.15), (.32, 1.2), (.3, 1.3)], 12, [STEEL, 'c5d2d6', STEEL, 'c5d2d6', TEAL, TEAL], None, True); return b


def mailbox():
    b = Piece(76); b.box((0, 0, .6), (.16, .16, 1.3), WOOD, rot('Y', 6), .03); b.lathe([(.32, -.5), (.32, .5)], 10, TEAL, at(.1, 0, 1.42) @ rot('X', 90), False); b.box((.1, 0, 1.25), (.64, 1., .3), TEAL, None, .03); b.box((.45, .2, 1.65), (.05, .08, .5), RED); b.box((.45, .3, 1.85), (.05, .3, .2), RED); return b


def vane():
    """A weathervane. The rooster points where the enemies come from. Or somewhere else."""
    b = Piece(77); b.lathe([(.5, 0), (.3, .3), (.07, .4), (.06, 2.)], 8, [CREAM, INK, INK], None, False); b.beam((-1., 0, 1.5), (1.1, 0, 1.5), .07, GOLD); b.add([(1.1, -.02, 1.25), (1.55, 0, 1.5), (1.1, .02, 1.75)], [[0, 1, 2], [2, 1, 0]], GOLD)
    q = [(-.55, 2.15), (-.8, 2.9), (-.45, 2.6), (-.1, 2.35), (.2, 2.5), (.3, 2.95), (.5, 3.05), (.62, 2.88), (.45, 2.75), (.45, 2.3), (.15, 2.)]; n = len(q)
    b.add([(x, -.05, z) for x, z in q] + [(x, .05, z) for x, z in q], [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], RED); b.box((.42, 0, 3.12), (.26, .08, .2), GOLD); return b


def cow(b, M, side=1):
    """Black and white, bored."""
    spot = lambda p: '2f2a40' if sin(p.x * 3.1 + 1.) * cos(p.y * 2.7 + p.z * 3.3) > .28 else 'fff6e6'
    b.lathe([(.35, -1.25), (.72, -1.), (.82, -.2), (.8, .6), (.6, 1.05), (.3, 1.2)], 12, spot, M @ at(0, 0, 1.35) @ rot('Y', 90), True); b.ball((1.55, 0, 1.95), .42, 'fff6e6', 9, 6, 1., M); b.ball((1.92, 0, 1.78), .3, 'f4a3a0', 8, 5, .85, M)
    for k in (-1, 1): b.ball((1.75, k * .22, 2.12), .12, 'ffffff', 6, 4, 1., M); b.ball((1.85, k * .23, 2.1), .06, INK, 5, 3, 1., M); b.lathe([(.08, 0), (.01, .3)], 5, CREAM, M @ at(1.42, k * .22, 2.3) @ rot('X', -k * 25), False); b.ball((1.4, k * .5, 2.1), .17, '2f2a40', 6, 4, .5, M)
    for x in (-.8, .75):
        for k in (-1, 1): b.tube([(x, k * .42, 1.), (x + .12 * side, k * .46, .5), (x + .06, k * .44, 0)], [.18, .13, .15], 6, ['fff6e6', INK], M)
    b.ball((-.55, 0, .68), .3, 'f4a3a0', 7, 5, .8, M); b.tube([(-1.25, 0, 1.6), (-1.6, 0, 1.4), (-1.65, .1, .8)], .05, 4, 'fff6e6', M)


def ufo():
    """The critics. They come every night to look at the circles. The cow has been stuck halfway since Tuesday."""
    b, glow = Piece(80), Piece(81); n = 28; R = 13.; r = b.r
    b.lathe([(4., -2.6), (8.5, -2.), (R, -.2), (R + .5, .35), (R, .9), (8.2, 2.3), (5.6, 3.)], n, ['7a86b8', '98a6cc', '5d5f98', GOLD, 'b7c4de', '98a6cc'], None, True, (False, True))
    for i in range(14): t = i * tau / 14; glow.ball((11.6 * cos(t), 11.6 * sin(t), 1.55), .62, ['ffe07a', 'ff8ac2', '8affc9'][i % 3], 8, 5, .7)
    glow.lathe([(.01, -2.55), (4., -2.55)][::-1], n, 'b8ffd0', None, False, (False, False)); b.lathe([(5.9, 2.9), (6.1, 3.5), (5.7, 3.6)], n, GOLD, None, False, (False, False))
    for i, (y, card, hue) in enumerate(((-3.2, '9', '8fd86a'), (0, '9', '6fcf8f'), (3.2, '2', 'a7dc5a'))):       # three judges, one of them difficult
        M = at(1.2 - .4 * abs(y) / 3.2, y, 3.2); b.lathe([(1.15, 0), (.8, 1.7), (.45, 2.1)], 10, [VIOLET, INK, VIOLET][i], M, True); b.ball((0, 0, 3.3), 1.3, hue, 12, 8, .9, M)
        for k in (-1, 1): b.ball((.95, k * .5, 3.45), .5, INK, 8, 6, 1.2, M); b.ball((1.35, k * .45 + .1, 3.7), .13, 'ffffff', 5, 3, 1., M); b.tube([(0, k * .4, 4.3), (.1, k * .7, 5.1)], .07, 4, hue, M); b.ball((.1, k * .7, 5.2), .2, GOLD, 6, 4, 1., M)
        b.tube([(.9, .75, 2.92), (1.15, 0, 2.72 + .12 * (i == 2)), (.9, -.75, 2.92)] if i < 2 else [(.95, .6, 2.65), (1.2, 0, 2.85), (.95, -.6, 2.65)], .07, 4, INK, M); q = M @ at(1.2, .9, 6.); b.tube([(0, 0, -4), (0, 0, -.6)], .1, 4, WOOD, q); b.box((0, 0, 0), (.16, 2., 2.4), CREAM, q, .05); b.write(card, 1.9, RED, q @ at(.1, 0, 0) @ FACE, .05)
    for i in range(8):                                                       # the beam: rings instead of light you can see through, because those cost nothing
        z = -5 - i * 3.3; a = 4.1 + .34 * i; glow.lathe([(a + .16, z - .12), (a + .16, z + .12), (a - .16, z + .12), (a - .16, z - .12)], 24, 'a4ffc0' if i % 2 else 'd6ffe0', None, False, (False, False))
    cow(b, at(0, 0, -19) @ rot('Y', -24) @ rot('X', 14) @ Matrix.Scale(1.7, 4), -1); return b, glow


# ---- Beyond the field
def house(kind):
    """0: a white farmhouse. 1: a red barn. 2: a small one with a porch. Windows glow: the second batch."""
    b, glow = Piece(90 + kind), Piece(95 + kind); w, l, h = [(9, 13, 6.4), (13, 20, 7.2), (8, 8, 4.4)][kind]; wall, trim, roof = [('fff3dc', TEAL, '6b4a78'), (BARN, CREAM, '5a4a66'), ('f2c98c', RED, '7a4a4a')][kind]
    b.box((0, 0, h / 2 - .8), (w, l, h + 1.6), wall, None, .15); line = [(-w / 2 - .8, h - .4), (-w * .3, h + w * .32), (0, h + w * .5), (w * .3, h + w * .32), (w / 2 + .8, h - .4)] if kind == 1 else [(-w / 2 - .8, h - .5), (0, h + w * .5), (w / 2 + .8, h - .5)]
    for (x0, z0), (x1, z1) in zip(line, line[1:]): b.add([(x0, -l / 2 - .9, z0), (x1, -l / 2 - .9, z1), (x1, l / 2 + .9, z1), (x0, l / 2 + .9, z0)] + [(x0, -l / 2 - .9, z0 + .4), (x1, -l / 2 - .9, z1 + .4), (x1, l / 2 + .9, z1 + .4), (x0, l / 2 + .9, z0 + .4)], [[4, 5, 6, 7], [3, 2, 1, 0], [0, 1, 5, 4], [2, 3, 7, 6]], [roof, mix(roof, INK, .5), trim, trim], False, None, .02)
    for s in (-1, 1): b.add([(x, s * l / 2, z) for x, z in [(-w / 2, h)] + [(x * (w / 2) / (w / 2 + .8) if abs(x) > w / 2 else x, z) for x, z in line[1:-1]] + [(w / 2, h)]], [list(range(len(line)))], wall, False, None, 0, (0, 0, h))

    def window(M, a=1.2, c=1.7): glow.box((0, -.05, 0), (a, .12, c), 'ffd073', M, .01); b.box((0, -.12, 0), (.12, .1, c), trim, M, .01); b.box((0, -.12, 0), (a, .1, .12), trim, M, .01); [b.box((k * (a / 2 + .1), -.1, 0), (.2, .16, c + .4), trim, M, .02) for k in (-1, 1)]; [b.box((0, -.1, k * (c / 2 + .1)), (a, .16, .2), trim, M, .02) for k in (-1, 1)]
    for s in (-1, 1):
        F = rot('Z', 90 * s)
        for k in range([3, 4, 2][kind]): window(at(s * w / 2, -l / 2 + l * (k + .5) / [3, 4, 2][kind], [2.2, 4.6, 2.2][kind]) @ F); kind == 0 and window(at(s * w / 2, -l / 2 + l * (k + .5) / 3, 4.9) @ F)
        E_ = rot('Z', 0 if s < 0 else 180); M = at(0, s * l / 2, 0) @ E_
        if kind == 1: glow.box((0, -.05, 2.2), (5.2, .12, 4.8), 'ffb84d', M, .01); [b.box((k * 4.3, -.2, 2.3), (3.2, .2, 5.2), RED, M, .05) or b.beam((k * 2.8, -.36, -.2), (k * 5.8, -.36, 4.8), .24, CREAM, M) for k in (-1, 1)]; window(M @ at(0, 0, 9.4), 1.6, 1.6)
        else: b.box((0, -.08, 1.1), (1.5, .2, 2.7), trim, M, .05); [window(M @ at(k * w * .3, 0, 2.2)) for k in (-1, 1)]; window(M @ at(0, 0, h + .6))
    if kind == 0: b.box((2.2, 2, h + 4), (1.3, 1.3, 3.6), 'a8524a', None, .08)
    return b, glow


def windpump():
    """Water for the cows, or wind for the farm. 16 m tall."""
    b = Piece(97); legs = [(k * 2.2, j * 2.2) for k in (-1, 1) for j in (-1, 1)]
    for x, y in legs: b.beam((x, y, -1), (x * .15, y * .15, 13.5), .22, STEEL)
    for z in (3, 6.5, 10):
        k = 1 - .85 * (z + 1) / 14.5; q = [(x * k, y * k, z) for x, y in ((-2.2, -2.2), (2.2, -2.2), (2.2, 2.2), (-2.2, 2.2))]; [b.beam(q[i], q[(i + 1) % 4], .12, STEEL) for i in range(4)]
    for i in range(12): M = at(0, -.8, 14) @ rot('Y', i * 30); b.add([(-.14, 0, .5), (.14, .1, .5), (.55, .25, 3.2), (-.45, 0, 3.2)], [[0, 1, 2, 3], [3, 2, 1, 0]], RED if i % 3 == 0 else CREAM, False, M, .03)
    b.lathe([(.5, -.3), (.5, .3)], 10, INK, at(0, -.8, 14) @ rot('X', 90), False); b.beam((0, -.8, 14), (0, 3.6, 14), .16, STEEL); b.add([(0, 2.4, 13.4), (0, 4.8, 12.9), (0, 4.8, 15.1), (0, 2.4, 14.6)], [[0, 1, 2, 3], [3, 2, 1, 0]], TEAL); return b


def cloud(k):
    b = Piece(110 + k); r = Random(k * 7 + 1); n = 5 + k % 3
    for i in range(n): x = (i - (n - 1) / 2) * 24; s = 27 * (1 - .75 * abs(i - (n - 1) / 2) / n * 2 * .8) * r.uniform(.8, 1.1); b.lathe([(s * cos(q), max(0, sin(q)) * s * .72) for q in np.linspace(0, 1.5, 6)], 14, lambda p: mix('c65f8f', 'ffd2a0', min(max(p.z / 19, 0), 1)), at(x, r.uniform(-7, 7), 0), True, (True, True), 0, .5)
    return b


def tractor():
    b = Piece(120); g, d = '3f9a4c', '2b6b3a'; b.box((.6, 0, 1.45), (2.6, 1.1, 1.), g, None, .15); b.box((-1., 0, 1.2), (1.4, 1.5, .5), d, None, .08); b.box((-1.4, 0, 1.8), (.25, 1.1, .8), INK, None, .08); b.box((1.95, 0, 1.45), (.12, .9, .8), CREAM, None, .03); b.tube([(1., .3, 1.9), (1., .3, 3.)], .09, 6, INK)
    for x, y, R, w in ((-1.1, 1.05, 1.15, .55), (-1.1, -1.05, 1.15, .55), (1.4, .85, .62, .35), (1.4, -.85, .62, .35)): M = at(x, y, R) @ rot('X', 90); b.lathe([(R, -w / 2), (R * 1.02, 0), (R, w / 2)], 14, INK, M, False); b.lathe([(R * .55, -w / 2 - .04), (R * .55, w / 2 + .04)], 10, GOLD, M, False)
    for s in (-1, 1): b.box((-1.1, s * 1.05, 2.42), (1.7, .7, .14), g, None, .05); b.ball((2.02, s * .33, 1.6), .15, 'fff1b0', 6, 4)
    b.tube([(-.6, 0, 1.9), (-.35, 0, 2.35)], .05, 4, INK); b.tube([(-.35 + .3 * sin(.4) * cos(t), .3 * sin(t), 2.35 + .12 * cos(t)) for t in np.linspace(0, tau, 11)], .04, 4, INK); return b
