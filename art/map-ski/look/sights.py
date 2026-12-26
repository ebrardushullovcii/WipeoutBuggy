"""The big things you steer by: snowman, ski jump, snow cannon, race gate, igloos, rink."""
from kit import *


def ball(b, x, y, z, r, col, n=28, m=16, M=None, low=0, squash=1.):
    b.lathe([(r * sin(pi * j / m), z - r * squash * cos(pi * j / m)) for j in range(low, m + 1)], n, col, (M or Matrix()) @ at(x, y), True, (False, False))
    if callable(col):       # the brush makes every face a little lighter or darker, and on something this big that's a patchwork of squares
        f = n * (m - low); b.c[-f:] = [[np.clip(rgb(col(b.v[q])), 0, 1) for q in p] for p in b.f[-f:]]


def snowman(m):
    """40 m tall, in a bikini, waving with a branch. The layout's three solid drums are inside. The head is a piece of its own, because it falls off in wave 10. He looks to +X."""
    b = Kit(31); c = Kit(32); skin = lambda q: mix(mix(DEEP, SHADE, .6), SNOW, min(1, max(0, q.z / 30 + .28 + .12 * sin(q.x * .5) * sin(q.z * .7))))
    ball(b, 0, 0, 5.5, 14.2, skin, 44, 24, None, 3); ball(b, 0, 0, 20.4, 10.7, skin, 40, 20)
    on = lambda R, z0, a, h: V((sqrt(max(R * R - (h - z0) ** 2, 0)) * cos(a), sqrt(max(R * R - (h - z0) ** 2, 0)) * sin(a), h))
    def patch(R, z0, a0, a1, low, top, col, n=22, k=5, dots=None):          # cloth that lies on a ball
        P = [on(R, z0, a0 + (a1 - a0) * i / n, low(i / n) + (top(i / n) - low(i / n)) * j / k) for j in range(k + 1) for i in range(n + 1)]; F = [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(k) for i in range(n)]; c.add(P, F, col, True)
    pink = 'ff4f8b'
    for f in (-1, 1): patch(10.95, 20.4, f * .10, f * .78, lambda t: 19.4 - .9 * sin(pi * t), lambda t: 19.5 + 5.4 * sin(pi * min(1, t * 1.02)) ** .8, pink) if f > 0 else patch(10.95, 20.4, -.78, -.10, lambda t: 19.4 - .9 * sin(pi * t), lambda t: 19.5 + 5.4 * sin(pi * min(1, t * 1.02)) ** .8, pink)
    c.tube([on(10.95, 20.4, a, 19.5) for a in np.linspace(0, tau, 49)], .34, 6, pink, None, True, False)
    for f in (-1, 1): c.tube([on(10.95, 20.4, f * (.44 - .05 * k), 24.6 + k * .62) for k in range(7)], .28, 6, pink)
    patch(14.4, 5.5, -1.02, 1.02, lambda t: 9.9 - 6.6 * (sin(pi * t)) ** 1.6, lambda t: 11.2, pink, 34, 7); c.tube([on(14.42, 5.5, a, 10.7) for a in np.linspace(0, tau, 65)], .55, 6, pink, None, True, False)
    r = Random(4)                                                         # white dots
    for R, z0, a, h in [(11.05, 20.4, f * (.3 + .13 * i), 20.6 + 1.5 * j + (.7 if i % 2 else 0)) for f in (-1, 1) for i in range(4) for j in range(2)] + [(14.5, 5.5, -.6 + .2 * i, 9.6 - 2. * j - (.9 if i % 2 else 0)) for i in range(7) for j in range(2) if abs(-.6 + .2 * i) < .75 - .2 * j]:
        p = on(R, z0, a, h); n = (p - V((0, 0, z0))).normalized(); c.lathe([(.46, 0), (.4, .06)], 10, [CREAM], Matrix.Translation(p) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4(), False, (False, True))
    p = on(14.2, 5.5, 0, 13.2); ball(c, p.x, p.y, p.z, .75, 'e9b28c', 10, 6)     # belly button
    # Branches for arms: one waves, one holds the sun cream
    def arm(P, r0, r1): c.tube(P, [r0 + (r1 - r0) * i / (len(P) - 1) for i in range(len(P))], 8, ['6e4128', '7d4c30'])
    arm([(0, 9, 23), (0, 15, 26), (1, 19, 32), (0, 20, 38)], 1., .6)
    for e in ((3, 22, 42), (.6, 20.6, 43.5), (-2, 18.6, 42)): arm([(0, 20, 37.6), tuple(V((0, 20, 38)).lerp(V(e), .55)), e], .55, .25)
    arm([(0, -9, 23), (2, -15, 21), (7, -18.5, 22)], 1., .65)
    for e in ((9.2, -20.5, 23.4), (10., -18, 21.2), (8.2, -16.2, 24)): arm([(6.8, -18.4, 22), e], .5, .3)
    Q = at(9.6, -18.6, 20.6) @ rot('X', -8); c.lathe([(1.7, 0), (1.9, .3), (1.9, 5), (1.5, 5.8), (.8, 6.1)], 18, [YELLOW, YELLOW, ORANGE, ORANGE], Q, True); c.lathe([(.95, 6.05), (.95, 7.3), (.7, 7.5)], 14, [CREAM], Q, False); c.letters('SPF\n5000', 1.35, 'd9412f', Q @ at(1.98, 0, 2.9) @ rot('Z', 90) @ rot('X', 90))
    # A scarf where the head sits, so he still looks dressed without it
    c.tube([(7.4 * cos(a), 7.4 * sin(a), 28.6 + .35 * sin(a * 3)) for a in np.linspace(pi, 3 * pi, 43)], 1.25, 9, [TEAL, TEAL, CREAM], None, True, True)
    for k, (y, l) in enumerate(((-2.2, 8.5), (-.2, 6.5))):
        T = [V((7.6 + 2.2 * sin(pi * min(1, t * 1.15)) * .9 + t * 1.6, y - t * .6, 28.4 - l * t)) for t in np.linspace(0, 1, 8)]
        n = len(T); P = [p + V((e * .28, f * 1.05, 0)) for p in T for e, f in ((1, -1), (1, 1), (-1, 1), (-1, -1))]; F = [(4 * i + (j + 1) % 4, 4 * i + j, 4 * i + 4 + j, 4 * i + 4 + (j + 1) % 4) for i in range(n - 1) for j in range(4)]; c.add(P, F + [(4 * n - 1, 4 * n - 4, 4 * n - 3, 4 * n - 2)], [col for col in ([TEAL, TEAL, CREAM] * 3)[:n - 1] for _ in range(4)] + [TEAL])
        for i in range(5): e = T[-1] + V((0, (i - 2) * .46, 0)); c.tube([e, e + V((.05, 0, -.8))], [.2, .12], 5, CREAM)
    for h in (23.6,): p = on(10.7, 20.4, 0, h); ball(c, p.x, p.y, p.z, .62, '2b3040', 10, 6)
    return {'Snowman body': b.save('Snowman body', m['snow']), 'Snowman things': c.save('Snowman things', m['enamel'])}


def head(m):
    """12 m across, its middle is the origin, the face looks to +X. The game rolls it round the valley and makes it bigger."""
    b = Kit(33); R = 6.; dent = Random(9); ball(b, 0, 0, 0, R, lambda q: mix(SHADE, SNOW, min(1, max(0, .55 + q.z / 9 + .08 * sin(q.x * 1.7 + q.y)))), 32, 18)
    C = ['ff8a2a', 'ff7a26', 'ff9a3d']; b.lathe([(1.12, 0), (1.05, .7), (.86, 1.6), (.62, 2.6), (.34, 3.5), (0, 4.1)], 12, C, at(5.45, 0, -.2) @ rot('Y', 84), True, (True, False))
    on = lambda a, e, r=R: V((r * cos(e) * cos(a), r * cos(e) * sin(a), r * sin(e)))
    for f in (-1, 1):                                                   # sunglasses
        P = [on(f * .40 + .30 * cos(t) * (1.08), .30 + .20 * sin(t) - .035 * cos(t) * f * 0, R + .42) for t in np.linspace(0, tau, 20, endpoint=False)]; mid = on(f * .40, .30, R + .62); b.add(P + [mid], [[i, (i + 1) % 20, 20] for i in range(20)], lambda q: mix('141b2c', '3b5f96', min(1, max(0, (q.z - 1) / 2.4))), True); b.tube(P + [P[0]], .2, 7, 'ff4f8b', None, True, False)
        b.tube([on(f * .70, .33, R + .42), on(f * 1.0, .33, R + .3), on(f * 1.35, .28, R + .1)], .17, 6, 'ff4f8b')
    b.tube([on(-.11, .32, R + .45), on(0, .35, R + .52), on(.11, .32, R + .45)], .19, 7, 'ff4f8b')
    for i in range(7): t = (i - 3) / 3; ball(b, *on(t * .52, -.44 + .17 * t * t, R + .05), .42 + .05 * (i % 2), '2b3040', 10, 6)
    for f in (-1, 1): p = on(f * .78, -.12, R - .12); n = p.normalized(); b.lathe([(.85, 0), (.6, .16), (0, .24)], 14, ['ffb3c4'], Matrix.Translation(p) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4(), True, (False, False))
    for i in range(3): a = i * 2.1; b.tube([(.25 * cos(a), .25 * sin(a), 5.7), (.5 * cos(a), .5 * sin(a), 6.7), (1.2 * cos(a), 1.2 * sin(a), 7.5)], [.2, .15, .06], 6, '6e4128')
    return b.save('Snowman head float', m['enamel'])


def cannon(m):
    """A snow gun as big as a house, straight up. You drive in between its three legs. The way through is 9 m wide."""
    b = Kit(34); g = Kit(35)
    for k in range(18):
        a0, a1 = tau * k / 18, tau * (k + 1) / 18; col = NAVY if k % 2 else YELLOW
        P = [(r * cos(a), r * sin(a), z) for a in (a0, a1) for r, z in ((9.6, 9.5), (9.6, 11.9), (5.4, 11.9), (5.4, 9.5))]; b.add(P, [[0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], [col, 'dfe5ee', IRON, IRON])
    b.lathe([(6.5, 11.8), (6.9, 12.4), (7.2, 15), (7.8, 19), (8.4, 21.6), (8.7, 22.2), (8.7, 22.9), (8.2, 23.1), (7.6, 22.6), (6.9, 19), (6.2, 13), (5.5, 11.8)], 36, [YELLOW, YELLOW, 'ffc648', YELLOW, NAVY, NAVY, NAVY, IRON, IRON, IRON, IRON], None, True, (False, False))
    for z, r in ((13.2, 7.05), (20.4, 8.22)): b.lathe([(r, z), (r + .28, z + .1), (r + .28, z + .6), (r, z + .7)], 36, [BLUE], None, False, (False, False))
    for k in range(24): a = tau * k / 24; b.lathe([(.26, 0), (.26, .5), (.16, .72)], 8, ['c9d2dd', 'c9d2dd'], at(8.35 * cos(a), 8.35 * sin(a), 22.9) @ rot('Z', degrees(a)) @ rot('Y', -14), False)
    for k in range(8): b.pillow(0, 0, 0, 2.3, 1.2, .5, rot('Z', 45 * k + 14) @ at(9., 0, 11.85), 6, 5, .1, k)
    b.icicles((0, 0, 0), (0, .01, 0), 1, .01)
    for k in range(30): a = tau * k / 30; b.icicles((9.45 * cos(a), 9.45 * sin(a), 9.5), (9.45 * cos(a + .15), 9.45 * sin(a + .15), 9.5), 1, 1.5, None, k)
    for f, deg in ((1, 0), (1, 180)):                                    # its sign on two sides, bent round the barrel
        T = rot('Z', deg); b.box((8.15, 0, 16.6), (.5, 11.4, 4.4), CREAM, T @ at(0, 0), .1); b.box((8.4, 0, 16.6), (.2, 10.9, 3.9), 'd9412f', T, .05); Q = T @ at(8.56, 0, 0) @ rot('Z', 90) @ rot('X', 90); b.letters('MAKES SNOW', 1.75, CREAM, Q @ at(0, 17.35, 0), fit=10); b.letters('ALSO DOES CARS', 1.1, YELLOW, Q @ at(0, 15.6, 0), fit=9.6)
        for y in (-4.6, 4.6): b.box((7.7, y, 14.2), (.9, .4, 1.), IRON, T, .06)
    g.lathe([(.5, 0), (.55, .5), (.3, .9), (0, 1.)], 12, ['ff5a3c'], at(-6., -6., 12.), True)
    return {'Snow gun': b.save('Snow gun', m['enamel']), 'Snow gun lamp': g.save('Snow gun lamp', m['lamp'])}


def cannon_leg(m):
    """Over the layout's leg, .7 m in radius. +X looks away from the middle."""
    b = Kit(36); b.lathe([(.74, -3), (.74, 1.7)], 12, [NAVY], None, False)
    for k in range(3): b.lathe([(.77, .15 + k * .55), (.77, .42 + k * .55)], 12, [YELLOW], None, False)
    b.lathe([(.72, 1.7), (.72, 6.), (.9, 6.1), (.9, 6.6), (.72, 6.7), (.72, 9.6)], 12, ['e8eef6', 'e8eef6', IRON, IRON, IRON, 'e8eef6'], None, False); b.tube([(-.2, 0, 7.4), (-3., 0, 9.9)], .2, 7, IRON); b.heap(1.7, .5, 12, at(0, 0, -.1), 2); return b.save('Snow gun leg', m['enamel'])


def pad(m):
    """Lies flat under the cannon: where to stand."""
    b = Kit(37)
    for r0, r1, z, col in ((0, 1.1, .16, ORANGE), (1.1, 2.4, .16, CREAM), (2.4, 3.6, .16, ORANGE), (3.6, 4.4, .16, NAVY)):
        n = 28; P = [(r * cos(tau * i / n), r * sin(tau * i / n), z) for r in (r0, r1) for i in range(n)]; b.add(P, [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)] if r0 else [list(range(n, 2 * n))], col, False)
    b.lathe([(4.4, .16), (4.75, -.3)], 28, [IRON], None, False, (False, False)); return b.save('Snow gun pad', m['enamel'])


def target(m):
    b = Kit(38)
    for k, col in enumerate(['d9412f', CREAM, 'd9412f', CREAM, 'd9412f']):
        n = 32; r0, r1 = 1.2 * k, 1.2 * (k + 1); P = [(r * cos(tau * i / n), r * sin(tau * i / n), .1) for r in (r0, r1) for i in range(n)]; b.add(P, [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)] if k else [list(range(n, 2 * n))], col)
    return b.save('Landing target', m['enamel'])


def gate(m):
    """The start house of the next race, on top of the ski jump. Its two posts (1.5 m in radius) and the beam over them are the layout's. +X leads out."""
    b = Kit(39); g = Kit(40)
    for y in (-12, 12):
        T = at(0, y)
        for k in range(8): b.lathe([(1.54, -4 + (k and 4 + k * 1.9 - 1.9)), (1.54, -.02 + k * 1.9)], 14, ['20242f' if k % 2 else CREAM], T, False)
        b.lathe([(1.7, 0), (1.7, .7)], 14, [ORANGE], T, False); b.lathe([(1.75, 13.6), (1.95, 13.8), (1.95, 14.9)], 14, [ORANGE], T, False); b.heap(2.6, .8, 13, at(0, y, -.15), int(y))
        g.lathe([(.55, 17.1), (.75, 17.6), (.55, 18.3), (0, 18.6)], 12, [WARM], T, True); b.lathe([(.8, 16.4), (.8, 17.1)], 12, [IRON], T, False)
    b.box((0, 0, 15.7), (3.1, 27.1, 1.5), '20242f', None, .12); b.pillow(0, 0, 16.4, 3.1, 27, .7, None, 7, 22, .08, 2)
    for f, words in ((-1, [('BLACK RUN', 2.9, CREAM), ('THE LAST 600 M ARE IN THE AIR', .95, YELLOW)]), (1, [('NO SHORTCUT', 2.4, CREAM), ('THIS IS THE LONG WAY', .95, YELLOW)])): b.board(19, 5.6, words, at(f * .9, 0, 20.3) @ rot('Z', 90 * f) @ rot('X', 90), '20242f', CREAM, ORANGE, .3, f > 0, 3)
    for y in (-7.5, 7.5): b.box((0, y, 18.4), (.7, .7, 4.6), IRON, None, .08)
    for i in range(14): g.lathe([(.17, 0), (.24, .16), (.12, .36)], 7, [WARM], at(-1.62, -10.4 + i * 1.6, 14.55), True)
    return {'Race start • gate': b.save('Race start • gate', m['enamel']), 'Race start • lamps': g.save('Race start • lamps', m['lamp'])}


def barrier(m):
    """The layout's barrier, 1 x 21 x 4.5 m, to the millimetre. It moves and is solid, so it only gets paint."""
    b = Kit(41); n = 14; Y = np.linspace(-10.5, 10.5, n + 1)
    for i in range(n):
        y0, y1 = Y[i], Y[i + 1]; c = ORANGE if i % 2 else CREAM
        for x, f in ((-.5, -1), (.5, 1)): q = [(x, y0, 0), (x, y1, 0), (x, y1, 4.5), (x, y0, 4.5)]; b.add(q, [(0, 1, 2, 3) if f > 0 else (3, 2, 1, 0)], c, False, None, 0)
        b.add([(-.5, y0, 4.5), (.5, y0, 4.5), (.5, y1, 4.5), (-.5, y1, 4.5)], [(0, 1, 2, 3)], c, False, None, 0); b.add([(-.5, y0, 0), (.5, y0, 0), (.5, y1, 0), (-.5, y1, 0)], [(3, 2, 1, 0)], IRON, False, None, 0)
    for y, f in ((-10.5, -1), (10.5, 1)): b.add([(-.5, y, 0), (.5, y, 0), (.5, y, 4.5), (-.5, y, 4.5)], [(0, 1, 2, 3) if f < 0 else (3, 2, 1, 0)], IRON, False, None, 0)
    return b.save('LOCK • rising barrier', m['enamel'])


def igloos(m, plan, ht):
    """Hotel Igloo: ice blocks laid over the ten domes, 5 cm thick. They follow the ground, so the drive over them stays the same. Doors and lit windows are flush."""
    b = Kit(42); g = Kit(43); R, H = 13.5, 4.3; r = Random(3); up = .05
    at_ = lambda x, y, q, a, h=up: (x + q * cos(a), y + q * sin(a), ht(x + q * cos(a), y + q * sin(a)) + h)
    for k, (x, y, z) in enumerate(plan['igloos']):
        face = atan2(-y - 0, -x); rings = [12.7, 11., 9.2, 7.4, 5.6, 3.8, 2.]
        for j, (q1, q0) in enumerate(zip(rings, rings[1:])):
            n = max(8, round(tau * q1 / 2.6)); off = .5 * (j % 2)
            for i in range(n):
                a0, a1 = tau * (i + off + .035) / n, tau * (i + off + .965) / n; e0, e1 = q0 + .07, q1 - .07; mid = (a0 + a1) / 2; d = (mid - face + pi) % tau - pi; u = d * (q0 + q1) / 2
                lit = j == 1 and i % 3 == 0 and abs(d) > .5; door = j < 2 and abs(u) < 1.5; tint = mix('cfe4f8', 'f3f8fe', r.random()); tint = mix(tint, 'a9ccf0', .35 * (r.random() < .25))
                P = [at_(x, y, q, a) for q in (e0, (e0 + e1) / 2, e1) for a in (a0, (a0 + a1) / 2, a1)]; F = [(0, 3, 4, 1), (1, 4, 5, 2), (3, 6, 7, 4), (4, 7, 8, 5)]; (g if lit else b).add(P, F, WARM if lit else 'ffd9a0' if door else tint, True, None, 0)
        P = [at_(x, y, 1.9, tau * i / 12) for i in range(12)] + [at_(x, y, 0, 0)]; b.add(P, [(i, (i + 1) % 12, 12) for i in range(12)], 'ffffff', True, None, 0)
        # the way in: a dark arch painted on the foot of the dome, with a doormat
        for (q0, q1, w, col, h) in ((9.7, 12.65, 1.75, RED, .07), (9.95, 12.65, 1.35, '20324d', .09)):
            t = [at_(x + cos(face) * q - sin(face) * v, y + sin(face) * q + cos(face) * v, 0, 0, h) for q, v in [(q1, -w), (q1, w)] + [(q0 + w * (1 - sin(pi * i / 8)), w * cos(pi * i / 8)) for i in range(9)]]; b.add(t, [tuple(range(len(t)))], col, False, None, 0)
    return {'Hotel Igloo • ice blocks': b.save('Hotel Igloo • frozen blocks', m['glaze']), 'Hotel Igloo • windows': g.save('Hotel Igloo • windows', m['lamp'])}


def rink(m, plan, ht):
    """A clear sheet over the flat rink, 3 cm up, with hockey lines in it."""
    b = Kit(44); x, y, a, d = plan['rink']; n = 64; z = max(ht(x + a * .9 * cos(t), y + d * .9 * sin(t)) for t in np.linspace(0, tau, 24)) + .03; P = [(x, y, z)]; f = [.0, .35, .7, .985]; r = Random(1)
    for k in f[1:]: P += [(x + a * k * cos(tau * i / n), y + d * k * sin(tau * i / n), z) for i in range(n)]
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n) for j in range(2) for i in range(n)]; b.add(P, F, lambda q: mix('8fcdea', 'cdeefb', .5 + .5 * sin(q.x * .11 + q.y * .19)), True, None, 0)
    def line(x0, x1, col, w=0):                                          # across the rink
        for u0, u1 in ((x0, x1),): h = [d * .975 * sqrt(max(0, 1 - (u / a) ** 2)) for u in (u0, u1)]; b.add([(x + u0, y - h[0], z + .02), (x + u1, y - h[1], z + .02), (x + u1, y + h[1], z + .02), (x + u0, y + h[0], z + .02)], [(0, 1, 2, 3)], col, False, None, 0)
    line(-.3, .3, 'e23a3a'); line(-11.6, -10.9, '2f6fd6'); line(10.9, 11.6, '2f6fd6')
    def loop(cx, cy, r0, r1, col): k = 36; q = [(x + cx + rr * cos(tau * i / k), y + cy + rr * sin(tau * i / k), z + .025) for rr in (r0, r1) for i in range(k)]; b.add(q, [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)], col, False, None, 0)
    loop(0, 0, 4.4, 4.75, '2f6fd6')
    for u in (-21, 21): loop(u, 0, 4.2, 4.5, 'e23a3a')
    for k in range(26):                                                   # scratches of skates
        t, q = r.uniform(0, tau), r.uniform(.1, .8); cx, cy, R0, a0 = x + a * q * cos(t), y + d * q * sin(t), r.uniform(4, 14), r.uniform(0, tau); p = [(cx + R0 * (cos(a0 + e * .09) - cos(a0)), cy + R0 * (sin(a0 + e * .09) - sin(a0))) for e in range(7)]; p = [k_ for k_ in p if hypot((k_[0] - x) / a, (k_[1] - y) / d) < .95]
        for (px, py), (qx, qy) in zip(p, p[1:]): l = hypot(qx - px, qy - py); nx, ny = -(qy - py) / l * .06, (qx - px) / l * .06; b.add([(px - nx, py - ny, z + .015), (qx - nx, qy - ny, z + .015), (qx + nx, qy + ny, z + .015), (px + nx, py + ny, z + .015)], [(0, 1, 2, 3)], 'eefaff', False, None, 0)
    return b.save('Rink • glaze', m['glaze'])
