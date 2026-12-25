"""The airport's own pieces, each a model with its origin on the ground and its front along +X. Nothing in here knows the map, so
the race can use them, too. Run by look.py, which puts them on the map, and by kit_file.py, which saves them all in airport-kit.blend."""
from tools import *
from tools import dam
face, flat, light, dark = dam.face, dam.flat, dam.light, dam.dark
SIDE = lambda x, y, z, e=1: face((x, y, z), (0, e, 0), (0, 0, 1))                        # a sign that looks along +X, or along -X with e = -1


def sign(b, text, w, h, x, z, back, ink, y=0., rim=CREAM, depth=.35, both=True, size=None, lines=None):
    """A board that looks along X, with letters on both sides."""
    b.box((x, y, z), (depth, w, h), rim, None, .12); b.box((x, y, z), (depth + .12, w - .5, h - .5), back, None, .06); L = lines or [text]; n = len(L); k = (h - .9) / n
    for e in ((1, -1) if both else (1,)):
        for i, t in enumerate(L): words(b, flat(SIDE(x + e * (depth / 2 + .06), y, z + (n - 1) * k / 2 - i * k, e)), t, w - 1.3, k * .8, ink, 0, 0, .05)


def bag(b, l, w, h, col, M=None, strap='6b4632'):
    """A suitcase, lying or standing: length x, width y, height z, with ribs, corners, a handle and a buckle."""
    M = M or Matrix(); b.box((0, 0, h / 2), (l, w, h), col, M, .14 * min(w, h)); b.box((0, 0, h / 2), (l * 1.012, w * 1.02, h * .05), dark(col, .4), M, .01)
    for u in (-.28, .28): b.box((u * l, 0, h / 2), (l * .07, w * 1.035, h * 1.03), strap, M, .02); b.box((u * l, -w * .53, h * .55), (l * .1, w * .06, h * .13), YELLOW, M, .02)
    for i in (-1, 1):
        for j in (-1, 1):
            for k in (0, 1): b.box((i * l * .455, j * w * .44, h * (.075 + .85 * k)), (l * .12, w * .17, h * .18), dark(strap, .1), M, .03)
    b.tube([(-l * .11, -w * .5, h * .8), (-l * .11, -w * .62, h * .84), (l * .11, -w * .62, h * .84), (l * .11, -w * .5, h * .8)], .035 * l, 6, NIGHT, M)


# ---- Baggage hall: a roof that floats on its one pair of posts, with grass on it. The posts are the map's own
def hall(letter):
    b, g, l = Batch(1), Batch(2), Batch(3); Lx, By = 26., 28.; col = {'A': DEEP, 'B': ORANGE, 'C': '3f86c4', 'D': CORAL}[letter]
    put = lambda f, z: [(x * f + 0, y * f, z) for x, y in oblong(Lx, By, 3.2, 4)]; n = len(oblong(Lx, By, 3.2, 4))

    def ring_(rows, cols, B=b, smooth=False):
        P = [p for f, z in rows for p in put(f, z)]; F = [[k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i] for k in range(len(rows) - 1) for i in range(n)]; B.add(P, F, [cols[k] for k in range(len(rows) - 1) for i in range(n)], smooth, None, .02)
    ring_([(.60, 9.5), (.93, 9.5), (1., 9.9), (1., 10.75), (1.025, 10.8), (1.025, 11.25), (.985, 11.4), (.96, 11.4)], ['c9d3d2', 'e4e6dc', CREAM, CREAM, col, col, CREAM]); b.add(put(.60, 9.5), [list(range(n))[::-1]], 'aebcc0', False)
    ring_([(.96, 11.35), (.93, 11.75), (.80, 12.4), (.55, 12.9), (.25, 13.1)], ['6fbf6a', '86cf6e', '9bdb74', 'aee47c'], g, True); g.add(put(.25, 13.1), [list(range(n))], 'aee47c', True)
    for i in range(15): a = i * 2.4; r = 3 + (i * 37 % 9); x, y = r * cos(a), r * sin(a) * 1.1; z = 13.0 - .0085 * (x * x + y * y); g.egg((x, y, z), (.28, .28, .22), 6, 4, (PINK, 'fff6c8', 'ffffff')[i % 3])
    for y in (-11.9, 11.9):                                                                  # ribs that spread from the posts to the roof
        for x in (-1, 1):
            for v in (-1, 1): b.tube([(x * .5, y, 6.2), (x * 3.4, y + v * .5 * (1 if y * v < 0 else 0), 8.6), (x * 8.6, y + (-8.2 if y > 0 else 8.2) * (v > 0), 9.6)], [.5, .42, .34], 8, col)
        b.lathe([(1.44, 5.6), (1.7, 5.9), (1.7, 6.5), (1.44, 6.8)], 12, YELLOW, at(0, y, 0)); b.lathe([(1.42, .0), (1.75, .1), (1.75, .9), (1.42, 1.2)], 12, col, at(0, y, 0))
    for i in range(10): t = -11.2 + i * 2.49; i in (0, 1, 8, 9) and l.egg((13.28, (9.6 + 1.6 * (i % 2)) * (1 if i > 5 else -1), 10.32), (.24, .24, .24), 8, 5, 'ffe39a'); l.egg((-13.28, t, 10.32), (.2, .2, .2), 8, 5, 'ffe39a')
    for u in (-9, -3, 3, 9): l.box((u, -5, 9.44), (.5, 5, .16), 'fff3c4', None, .04); l.box((u, 5, 9.44), (.5, 5, .16), 'fff3c4', None, .04)
    # the sign: an old-fashioned fan with a big letter
    F = lambda e: SIDE(12.3, 0, 11.3, e); fan = [(6.6, 0)] + [(6.6 * cos(t), 6.6 * sin(t)) for t in np.linspace(0, pi, 15)][1:-1] + [(-6.6, 0)]; b.slab(fan, -.3, .3, CREAM, SIDE(12.3, 0, 11.3)); fan2 = [(p * .93, .15 + q * .9) for p, q in fan]; b.slab(fan2, -.42, .42, col, SIDE(12.3, 0, 11.3))
    for e in (1, -1):
        M = F(e)
        for k in range(1, 9):
            t = pi * k / 9; c0, s0 = cos(t), sin(t); w = .16; b.add([M @ V((3.7 * c0 - w * s0, .2 + 3.7 * s0 + w * c0, .46)), M @ V((3.7 * c0 + w * s0, .2 + 3.7 * s0 - w * c0, .46)), M @ V((5.9 * c0 + 2 * w * s0, .2 + 5.7 * s0 - 2 * w * c0, .46)), M @ V((5.9 * c0 - 2 * w * s0, .2 + 5.7 * s0 + 2 * w * c0, .46))], [[0, 1, 2, 3]], light(col, .3), False, None, .02, M @ V((0, 2, -3)))
        b.slab([(3.4 * cos(t), .2 + 3.4 * sin(t)) for t in np.linspace(0, pi, 13)], -.02, .55, CREAM, M); words(b, flat(M), letter, 3.6, 2.6, col, 0, 1.75, .6)
    b.box((13.25, 0, 10.4), (.4, 17.6, 1.7), NIGHT, None, .08); words(b, flat(SIDE(13.46, 0, 10.4)), 'BAGGAGE CLAIM', 16, 1.15, YELLOW, 0, 0, .04)
    bag(b, 4.2, 1.8, 2.6, LEATHER['ABCD'.index(letter)], at(-3, 5, 12.75) @ rot('Z', 28) @ rot('Y', -5)); bag(b, 3.2, 1.5, 2.1, LEATHER['ABCD'.index(letter) + 1], at(-5.5, 1.5, 12.7) @ rot('Z', -40)); bag(b, 2.8, 2., 1.2, YELLOW, at(-3.1, 5., 15.2) @ rot('Z', 50))
    return dict(paint=b, leaf=g, lamp=l)


def curtain():
    """Rubber strips. They hang still, so some are lifted as if somebody had just come through."""
    b = Batch(4)
    for k in range(-9, 10):
        y = k * 1.02; lift = .9 * exp(-((k - 2) / 2.2) ** 2) + .15 * sin(k * 2.1); zs = np.linspace(9.6, 3.7 + .5 * lift, 6); col = '39404f' if k % 2 else '4a5264'; A = []; B_ = []
        for i, z in enumerate(zs): t = i / 5; x = lift * 2.6 * t * t; A.append((x, y - .47, z)); B_.append((x + .05, y + .47, z))
        for o in (0, 1):
            P = [(p[0] + (.1 if o else -.1), p[1], p[2]) for p in A + B_]; F = [[i, i + 1, 6 + i + 1, 6 + i] for i in range(5)]; b.add(P, F if o else [f[::-1] for f in F], [col] * 4 + [ORANGE if k % 2 else YELLOW], False, None, .02)
    b.box((0, 0, 9.75), (.7, 20, .5), STEEL, None, .08); return dict(paint=b)


# ---- The balloon over every button
def push():
    b, l = Batch(5), Batch(6)
    for i in range(12):
        a0, a1 = tau * i / 12, tau * (i + 1) / 12; prof = [(1.9 * sin(t) * (1 if t < pi * .55 else (1 - .12 * ((t / pi - .55) / .45))), 11.2 - 2.15 * cos(t)) for t in np.linspace(pi, .02, 9)]
        b.add([(r * cos(a), r * sin(a), 22.4 - z) for r, z in prof for a in (a0, a1)], [[2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2] for k in range(8)], 'e93a3a' if i % 2 else 'ff6a55', True, None, .01, (0, 0, 11.2))
    b.lathe([(.28, 8.7), (.4, 8.85), (.18, 9.15)], 8, 'c22b33'); b.tube([(0, 0, 8.7), (.2, .1, 6.4), (-.15, -.1, 4.), (0, 0, .5)], .045, 5, CREAM)
    for e in (1, -1): M = SIDE(e * .06, 0, 7.6, e); b.slab([(2.5, .62), (2.5, -.62), (-2.5, -.62), (-2.5, .62)][::-1], -.05, .12, CREAM, M); words(b, flat(M), 'TURN AROUND', 4.5, .8, 'e0332f', 0, 0, .16)
    l.add([(0, 1.05, 6.6), (0, -1.05, 6.6), (0, 0, 5.2), (.45, 0, 6.35), (-.45, 0, 6.35)], [[0, 3, 2], [3, 1, 2], [4, 0, 2], [1, 4, 2], [3, 0, 4], [1, 3, 4]], YELLOW, False, None, 0, (0, 0, 6.2)); return dict(paint=b, lamp=l)


# ---- Control tower with the suitcase nobody asks about
def tower_top():
    b, l, g = Batch(7), Batch(8), Batch(9); n = 12
    b.lathe([(4.1, 27.2), (4.9, 27.8), (7.6, 29.6), (7.9, 30.), (7.9, 30.7), (7.5, 30.9)], n, [CREAM, DEEP, CREAM, ORANGE, CREAM], None, False, (False, True)); b.lathe([(6.9, 30.8), (7.9, 34.6)], n, NIGHT, None, False, (False, False))
    for i in range(n):                                                                       # slanted windows between cream posts
        a0, a1 = tau * i / n, tau * (i + 1) / n; q = lambda r, z, t: V((r * ((1 - t) * cos(a0) + t * cos(a1)), r * ((1 - t) * sin(a0) + t * sin(a1)), z)); r = lambda z: 6.93 + (z - 30.8) * 1. / 3.8 + .03; P = [q(r(z), z, t) for t, z in ((.07, 31.1), (.93, 31.1), (.93, 34.3), (.07, 34.3))]; g.add(P, [[0, 1, 2, 3]], GLASS[i % 4], False, None, .02, (0, 0, 32)); P = [q(r(z) + .03, z, t) for t, z in ((.35, 31.1), (.5, 31.1), (.7, 34.3), (.55, 34.3))]; g.add(P, [[0, 1, 2, 3]], 'cfe9ec', False, None, 0, (0, 0, 32))
        b.tube([(7.0 * cos(a0), 7.0 * sin(a0), 30.8), (8. * cos(a0), 8. * sin(a0), 34.6)], .16, 5, CREAM)
    b.lathe([(8.4, 34.5), (9., 34.8), (9., 35.5), (8.2, 35.9), (2.5, 36.7)], n, [CREAM, ORANGE, CREAM, DEEP], None, False); b.torus(8.35, .1, 24, 5, STEEL, at(0, 0, 31.9))
    for i in range(n): a = tau * (i + .5) / n; l.egg((8.82 * cos(a), 8.82 * sin(a), 35.15), (.2, .2, .2), 7, 4, 'ffe39a')
    bag(b, 15, 6.4, 10, 'd98a3d', at(0, 0, 36.1) @ rot('Z', -35) @ rot('X', 5) @ rot('Y', 7))
    M = at(0, 0, 36.1) @ rot('Z', -35) @ rot('X', 5) @ rot('Y', 7)
    for e in (1, -1):
        F = M @ face((0, e * 3.22, 6.2), (-e, 0, 0), (0, 0, 1)); b.slab(oblong(6.2, 3.4, .5, 3, 0, 0), 0, .06, CREAM, F); words(b, flat(F), 'NOT MINE', 5.2, 1.5, 'e0332f', 0, 0, .1); F = M @ face((-5.9, e * 3.22, 3.2), (-e, 0, 0), (0, 0, 1)) @ rot('Z', 14); b.slab(disc(1.15, 14), 0, .08, TEAL, F); words(b, flat(F), 'DAM', 1.6, .8, CREAM, 0, 0, .12); F = M @ face((5.8, e * 3.22, 7.2), (-e, 0, 0), (0, 0, 1)) @ rot('Z', -12); b.slab(disc(1.2, 5), 0, .08, YELLOW, F)
    b.tube([(6.4, -3.6, 35.8), (6.4, -3.6, 41)], .1, 5, STEEL); l.egg((6.4, -3.6, 41.2), (.32, .32, .32), 8, 5, 'ff5a45'); return dict(paint=b, lamp=l, glass=g)


def tower_foot():
    """What clings to the shaft: a door, round windows, a ladder of lamps and the name. All of it above or within the shaft's own ring."""
    b, g = Batch(10), Batch(11)
    b.lathe([(4.02, 0), (4.5, .05), (4.5, .5), (4.06, .9)], 16, STEEL, None, False, (False, False))
    for k, a in enumerate((20, 140, 260)):
        for j in range(4): M = rot('Z', a + 40 * j) @ face((4.0, 0, 6 + 5.2 * j), (0, 1, 0), (0, 0, 1)); b.slab(disc(.85, 14), -.1, .16, CREAM, M); g.slab(disc(.62, 12), -.1, .2, GLASS[(j + k) % 4], M)
    M = rot('Z', -90) @ face((3.98, 0, 1.6), (0, 1, 0), (0, 0, 1)); b.slab(oblong(2.4, 3.6, 1.1, 5), -.2, .14, CREAM, M); b.slab(oblong(1.9, 3.1, .9, 5), -.2, .2, ORANGE, M); return dict(paint=b, glass=g)


# ---- Departure board. The two posts are the map's own
ROWS = [('9', 'HOLIDAY', 'DELAYED 9 YEARS', CORAL), ('3', 'HOME', 'LOST', CORAL), ('7', 'SKI VALLEY', 'TOO WARM', YELLOW), ('12', 'THE MOON', 'NO AIR', YELLOW), ('1', 'WATER TANK', 'NOW BOARDING', '8ff0b0')]


def board():
    b, l = Batch(12), Batch(13); b.box((0, 0, 11.5), (2.3, 30, 9), DEEP, None, .7); b.box((0, 0, 11.35), (2.5, 28.8, 7.9), CREAM, None, .3); b.box((0, 0, 7.1), (2.7, 30.6, .5), ORANGE, None, .15); b.box((0, 0, 16.), (2.7, 30.6, .5), ORANGE, None, .15)
    for y in (-13, 13): b.lathe([(1.2, 6.3), (1.6, 6.5), (1.6, 7.1)], 12, ORANGE, at(0, y, 0)); b.lathe([(1.16, 0), (1.6, .1), (1.6, .8), (1.16, 1.1)], 12, DEEP, at(0, y, 0))
    # Keep the clock in the gap between the headings. From the garage the roof sign is just above this board.
    for e in (1, -1):
        M = SIDE(e * 1.27, 0, 0, e); S = SIDE(e * 1.36, 0, 14.35, e)
        b.slab(disc(.84, 18), -.02, .06, ORANGE, S)
        b.slab(disc(.71, 18), .06, .1, CREAM, S)
        for t, r, w in ((62, .53, .08), (200, .36, .1)):
            c, s = cos(radians(t)), sin(radians(t))
            b.add([S @ V((x, y, .14)) for x, y in ((-s * w, c * w), (s * w, -c * w), (c * r, s * r))], [[0, 1, 2]], NIGHT, False, None, 0, S @ V((0, 0, -1)))
        b.slab(oblong(27.6, 1.5, .3, 3, 0, 14.35), -.05, .05, NIGHT, M); words(b, flat(M), 'DEPARTURES', 11, 1.02, CREAM, -7.6, 14.35, .1); words(b, flat(M), 'IN THEORY', 5.6, .62, YELLOW, 10.4, 14.3, .1)
        for i, (n, to, how, col) in enumerate(ROWS):
            z = 12.95 - 1.12 * i
            for u0, u1 in ((-13.8, -11.4), (-11.2, .2), (.4, 13.8)): b.add([M @ V(p) for p in ((u0, z - .5, .05), (u1, z - .5, .05), (u1, z + .5, .05), (u0, z + .5, .05))], [[0, 1, 2, 3]], '2b303d', False, None, .05, M @ V((0, z, -2))); b.add([M @ V(p) for p in ((u0, z - .02, .07), (u1, z - .02, .07), (u1, z + .02, .07), (u0, z + .02, .07))], [[0, 1, 2, 3]], '151922', False, None, 0, M @ V((0, z, -2)))
            left = lambda t, u, w, c: words(b, flat(M), t, w, .62, c, u, z, .1); left(n, -12.6, 1.8, YELLOW); left(to, -5.5, 8.8, CREAM); left(how, 7.1, 11.6, col)
        for y in range(-14, 15, 2): l.egg((e * 1.36, y, 15.98), (.17, .17, .17), 7, 4, 'ffe39a')
    return dict(paint=b, lamp=l)


# ---- Tails, so a plane is a plane from far away
def tail(l, h, livery, back=0.):
    """In the plane's metres, from the height its middle stands at. A tail like this has no collision, cars go through."""
    name, col, second, base = livery; b, d = Batch(14), Batch(15); k = l / 44; z0 = .8 * h; H = 2.5 * h; prof = [(-.26 * l, z0 - .9), (-.335 * l, z0 + .62 * (H - z0)), (-.385 * l, H), (-.485 * l, H), (-.455 * l, z0 - 1.6)]; M = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); w = .36 * k
    b.slab(prof[::-1], -w, w, col, M, light(col, .3)); mid = lambda t: (-.30 * l - .085 * l * t, z0 + (H - z0) * t)
    for e in (1, -1):
        F = face((0, e * (w + .015), 0), (-e, 0, 0), (0, 0, 1)); q = lambda x, z: (-e * x, z, .02); R = lambda f0, f1, c0: b.add([F @ V(q(x, z)) for x, z in ((lambda a, c: ((prof[0][0] + (prof[2][0] - prof[0][0]) * a, z0 - .9 + (H - z0 + .9) * a), (prof[0][0] + (prof[2][0] - prof[0][0]) * c, z0 - .9 + (H - z0 + .9) * c), (prof[4][0] + (prof[3][0] - prof[4][0]) * c, z0 - .9 + (H - z0 + .9) * c), (prof[4][0] + (prof[3][0] - prof[4][0]) * a, z0 - .9 + (H - z0 + .9) * a)))(f0, f1))], [[0, 1, 2, 3]], c0, False, None, 0, (0, 0, H / 2))
        R(.80, .87, second); R(.90, .96, second); G = face((-.383 * l, e * (w + .03), z0 + .47 * (H - z0)), (-e, 0, 0), (0, 0, 1)); s = 1.9 * k * h / 4.6 * (4.6 * k / h) ** .3
        b.slab(disc(s, 20), -.02, .05, base, G)                                              # the badge: a sock with wings, because that is what gets lost
        b.slab([(p * s, q_ * s) for p, q_ in ((-.22, .62), (-.22, -.12), (-.55, -.34), (-.5, -.6), (-.1, -.58), (.22, -.3), (.22, .62))], 0, .09, second, G); b.slab([(p * s, q_ * s) for p, q_ in ((-.24, .62), (-.24, .38), (.24, .38), (.24, .62))], 0, .12, CREAM if base != CREAM else CORAL, G)
        for m in (1, -1): b.slab([(p * s * m, q_ * s) for p, q_ in ((.28, .1), (.82, .42), (.72, .12), (.8, -.02), (.28, -.1))][::m], 0, .08, col, G)
    for e in (-1, 1): b.slab([(p, q) for p, q in ((-.375 * l, 0), (-.44 * l, e * .16 * l), (-.49 * l, e * .16 * l), (-.49 * l, 0))][::-e], H - .5 * k, H, second, None, light(second, .3))      # a T at the top
    b.egg((-.44 * l, 0, H), (.09 * l, .6 * k, .5 * k), 10, 6, col); d.egg((-.485 * l, 0, H + .5 * k), (.28, .28, .28), 7, 4, 'ff5a45'); return dict(paint=b, lamp=d)


# ---- Engine test
def engine_stand():
    b, l = Batch(16), Batch(17); sign(b, '', 15, 4.4, 0, 16.4, ORANGE, CREAM, lines=['ENGINE TEST', 'HOLD ON TO YOUR HAT, HAIR AND CAR'])
    for y in (-5.8, 5.8): b.tube([(0, y, 0), (0, y, 14.2)], .28, 8, DEEP); b.lathe([(.9, 0), (.9, .4), (.35, .8)], 10, STEEL, at(0, y, 0)); l.egg((0, y, 19.), (.42, .42, .42), 9, 6, 'ff9a3a')
    return dict(paint=b, lamp=l)


# ---- Small and middling things
def windsock():
    b = Batch(18); b.lathe([(.8, 0), (.8, .35), (.2, .7)], 10, STEEL); b.tube([(0, 0, .5), (0, 0, 11)], .16, 7, CREAM); b.torus(.95, .09, 14, 5, STEEL, at(.95, 0, 10.4) @ rot('Y', 90)); P = [(1. + 1.25 * i, .25 * sin(i * 1.1), 10.4 - .055 * i * i) for i in range(6)]; b.tube(P, [.92, .86, .78, .7, .6, .5], 12, [CORAL, CREAM], None, True, False)
    b.tube([(p[0], p[1], p[2]) for p in P][::-1], [.45, .55, .65, .73, .81, .87], 12, 'b8453c', None, True, False); b.egg((0, 0, 11.1), (.25, .25, .25), 7, 4, YELLOW); return dict(paint=b)


def cone():
    b = Batch(19); b.box((0, 0, .06), (.95, .95, .12), 'e0672a', None, .03); b.lathe([(.36, .1), (.27, .45), (.23, .6), (.15, .9), (.12, 1.02), (.06, 1.2)], 9, [ORANGE, CREAM, ORANGE, CREAM, ORANGE]); return dict(paint=b)


def bags(i):
    """A little pile somebody will surely come back for."""
    b = Batch(20 + i); c = LEATHER; r = lambda x, y, z, t, *a: at(x, y, z) @ rot('Z', t)
    if i == 0: bag(b, 1.9, .8, 1.25, c[0], r(0, 0, 0, 12)); bag(b, 1.5, .65, 1., c[1], r(.2, 1.1, 0, -20)); bag(b, 1.3, .9, .45, c[2], r(0, .05, 1.27, 30))
    elif i == 1: bag(b, 2.1, 1.4, .6, c[3], r(0, 0, 0, 0)); bag(b, 1.8, 1.2, .55, c[4], r(.1, 0, .62, 14)); bag(b, 1.3, .95, .5, c[2], r(-.1, .1, 1.19, -22)); b.egg((-.1, .1, 1.95), (.34, .34, .3), 10, 6, YELLOW); b.egg((.22, .05, 2.2), (.2, .2, .19), 9, 6, YELLOW); b.egg((.42, .02, 2.18), (.13, .1, .05), 7, 4, ORANGE)
    elif i == 2:                                                                             # one that came open: socks
        bag(b, 1.9, 1.3, .5, c[1]); b.box((0, 0, .62), (1.9, .16, 1.25), light(c[1], .1), at(0, .68, .42) @ rot('X', -24), .06)
        for k in range(9): a = k * 2.4; b.egg((.62 * cos(a), .4 * sin(a), .56 + .07 * (k % 3)), (.26, .16, .12), 7, 4, (PINK, CREAM, YELLOW, CORAL, MINT)[k % 5], None)
        for k, (x, y) in enumerate(((1.6, .3), (1.9, -.6), (-1.5, -.8))): b.egg((x, y, .1), (.3, .15, .1), 7, 4, (CORAL, YELLOW, MINT)[k])
    else: bag(b, 1.3, .6, 1.7, c[2], r(0, 0, 0, 5)); bag(b, 1.1, .55, .8, c[0], r(1.3, .2, 0, 40)); b.tube([(-.3, .2, 1.7), (-.3, .2, 2.4), (.3, .2, 2.4), (.3, .2, 1.7)], .04, 5, NIGHT)
    return dict(paint=b)


def trolley():
    b = Batch(30)
    for y in (-.5, .5): b.tube([(-.95, y, .35), (1.05, y, .3)], .05, 6, STEEL); b.tube([(-.95, y, .35), (-1.05, y, 1.25)], .05, 6, STEEL)
    b.tube([(-1.05, -.55, 1.25), (-1.05, .55, 1.25)], .07, 6, CORAL); b.box((0, 0, .36), (1.9, .95, .06), 'c3ced2', None, .01); [b.lathe([(.15, -.05), (.15, .05)], 9, NIGHT, at(x, y, .15) @ rot('X', 90)) for x, y in ((-.8, -.45), (-.8, .45), (.85, 0))]; bag(b, 1.3, .8, .55, LEATHER[3], at(.05, 0, .4)); bag(b, 1., .7, .4, LEATHER[0], at(0, 0, .97) @ rot('Z', 14)); return dict(paint=b)


def tug():
    """The little train that brings the bags, or somebody's bags."""
    b, l = Batch(31), Batch(32); wheel = lambda x, y, r=.42: (b.lathe([(r * .9, -.17), (r, -.1), (r, .1), (r * .9, .17)], 11, NIGHT, at(x, y, r) @ rot('X', 90)), b.lathe([(r * .5, -.2), (r * .5, .2)], 8, YELLOW, at(x, y, r) @ rot('X', 90)))
    b.box((0, 0, .85), (3., 1.7, .8), YELLOW, None, .18); b.box((.95, 0, 1.4), (1.05, 1.5, .5), YELLOW, None, .14); b.box((-.5, 0, 1.45), (.75, 1.3, .22), NIGHT, None, .05); b.box((-.95, 0, 1.85), (.16, 1.3, .9), NIGHT, None, .05); b.tube([(.42, 0, 1.55), (.12, 0, 2.02)], .04, 5, NIGHT); b.torus(.26, .04, 10, 5, NIGHT, at(.1, 0, 2.04) @ rot('Y', -52)); b.box((1.55, 0, .7), (.14, 1.75, .3), NIGHT, None, .04)
    for x in (-.95, .95): [wheel(x, y) for y in (-.85, .85)]
    for y in (-.5, .5): l.egg((1.5, y, 1.4), (.12, .16, .16), 8, 5, 'fff0b8')
    l.egg((-1.2, .55, 2.45), (.16, .16, .16), 7, 4, 'ff8a2a'); b.tube([(-1.2, .55, 1.2), (-1.2, .55, 2.35)], .04, 5, STEEL)
    for i in range(3):
        x = -4. - 3.7 * i; b.tube([(x + 2.4, 0, .6), (x + 1.4, 0, .6)], .06, 5, STEEL); b.box((x, 0, .72), (2.9, 1.7, .18), DEEP, None, .05); [wheel(x + u, y, .32) for u in (-1., 1.) for y in (-.75, .75)]; [b.tube([(x + u, y, .75), (x + u, y, 2.35)], .05, 5, CREAM) for u in (-1.35, 1.35) for y in (-.78, .78)]; b.box((x, 0, 2.42), (3.1, 1.9, .16), ORANGE if i % 2 else CREAM, None, .06)
        bag(b, 1.5, .9, .8, LEATHER[i], at(x + .5, .1, .82) @ rot('Z', 8 * i)); bag(b, 1., .8, 1.1, LEATHER[(i + 2) % 5], at(x - .75, -.1, .82) @ rot('Z', 80)); (bag(b, 1.1, .7, .5, LEATHER[(i + 3) % 5], at(x + .4, 0, 1.63)) if i != 1 else None)
    return dict(paint=b, lamp=l)


def seats():
    b = Batch(33); b.tube([(-2.6, 0, .55), (2.6, 0, .55)], .07, 6, STEEL); [b.tube([(x, 0, .55), (x, y, .02)], .05, 5, STEEL) for x in (-2., 2.) for y in (-.45, .45)]
    for i in range(5): x = -2.2 + 1.1 * i; c = (ORANGE, ORANGE, DEEP, ORANGE, ORANGE)[i]; b.box((x, -.05, .72), (.98, .85, .16), c, None, .06); b.box((0, 0, .45), (.98, .14, .85), c, at(x, .4, .78) @ rot('X', -10), .05)
    b.egg((-2.2, -.05, .98), (.3, .3, .24), 8, 5, 'c9b28f'); b.box((1.1, -.1, .98), (.5, .3, .36), LEATHER[4], None, .06); return dict(paint=b)


def lamp():
    b, l = Batch(34), Batch(35); b.lathe([(.5, 0), (.5, .3), (.22, .6), (.16, 7.8)], 9, [STEEL, STEEL, DEEP]); b.tube([(0, 0, 7.6), (.3, 0, 8.5), (1.3, 0, 8.9), (2., 0, 8.7)], .13, 7, DEEP); b.lathe([(.2, 8.9), (.75, 8.55), (.8, 8.4)], 12, ORANGE, at(2., 0, 0), True, (True, False)); l.lathe([(.7, 8.42), (.45, 8.18), (.05, 8.1)][::-1], 10, 'ffe9b0', at(2., 0, 0)); return dict(paint=b, lamp=l)


def runway_lamp(): b, l = Batch(36), Batch(37); b.lathe([(.32, 0), (.3, .12), (.16, .3)], 8, STEEL); l.lathe([(.17, .28), (.2, .42), (.1, .58)], 8, 'ffd76a'); return dict(paint=b, lamp=l)


def poster(lines, back, ink, w=7., h=3.2, legs=2.1):
    b = Batch(38); sign(b, '', w, h, 0, legs + h / 2, back, ink, lines=lines, depth=.22); [b.tube([(0, y, 0), (0, y, legs + .4)], .13, 7, STEEL) for y in (-w * .33, w * .33)]; return dict(paint=b)


def way_sign(cells):
    """Signs like those beside a taxiway: black on yellow, or yellow on black."""
    b = Batch(39); w = [1.1 + .82 * len(t) for t, _ in cells]; y = -sum(w) / 2
    for (t, dark_), k in zip(cells, w):
        centre = y + k / 2
        b.box((0, centre, 1.05), (.5, k, 1.5), NIGHT if dark_ else YELLOW, None, .08)
        # Turn the letters over with their own panel. SIDE already reverses their reading direction.
        for e in (1, -1): words(b, flat(SIDE(e * .26, centre, 1.05, e)), t, k - .4, .95, YELLOW if dark_ else NIGHT, 0, 0, .04)
        y += k
    for v in (-sum(w) * .35, sum(w) * .35): b.tube([(0, v, 0), (0, v, .4)], .1, 6, STEEL)
    return dict(paint=b)


def kiosk():
    b, g, l = Batch(40), Batch(41), Batch(42); b.box((0, 0, 1.7), (5, 7, 3.4), CREAM, None, .2); b.box((0, 0, .35), (5.2, 7.2, .7), DEEP, None, .1); b.box((0, 0, 3.7), (6.4, 8.4, .5), ORANGE, None, .2); g.box((0, 0, 4.05), (5.6, 7.6, .4), '86cf6e', None, .18)
    for i in range(8): b.box((0, 0, 0), (1.5, 1., .12), ORANGE if i % 2 else CREAM, at(3.2, -3.5 + i, 3.2) @ rot('Y', 24), .02)
    b.box((2.52, 0, 1.95), (.1, 5.6, 1.7), '2c5468', None, .02); b.box((2.8, 0, 1.1), (.7, 6, .16), 'c99f6d', None, .04)
    for i in range(6): b.lathe([(.16, 1.2), (.18, 1.6), (.07, 1.85), (.07, 1.95)], 8, ('7fd0e0', PINK)[i % 2], at(2.72, -2.3 + i * .9, 0))
    sign(b, '', 7.4, 2.6, .4, 5.8, TEAL, CREAM, lines=['DUTY FREE WATER', 'SOLD OUT']); return dict(paint=b, leaf=g, lamp=l)


def scanner():
    """Dress for the race gate: the posts and the beam are the map's own. Security, of course."""
    b, l = Batch(43), Batch(44); sign(b, '', 25, 4.6, 0, 18.9, NIGHT, YELLOW, lines=['SECURITY', 'NO WATER, NO TANKS, NO HARD FEELINGS'], depth=1.4)
    for y in (-12, 12):
        for z in (3.2, 6.4, 9.6, 12.8): l.torus(1.62, .14, 16, 5, '7dffb0' if y > 0 else 'ff6a55', at(0, y, z))
        b.lathe([(1.55, 0), (2.1, .1), (2.1, 1.1), (1.55, 1.6)], 14, YELLOW, at(0, y, 0)); b.lathe([(1.55, 14.2), (1.95, 14.6), (1.95, 15.1)], 14, YELLOW, at(0, y, 0))
    return dict(paint=b, lamp=l)


def arrivals():
    b, l = Batch(45), Batch(46); sign(b, '', 24, 4.2, 0, 15., DEEP, CREAM, lines=['WELCOME', 'YOUR BAGS ARE SOMEWHERE ELSE'], depth=.8)
    for y in (-13.5, 13.5): b.tube([(0, y, 0), (0, y, 13.2), (0, y * .85, 14.8)], .5, 10, ORANGE); b.lathe([(1.2, 0), (1.2, .5), (.55, 1.)], 10, STEEL, at(0, y, 0))
    for i in range(11): l.egg((.55, -11 + 2.2 * i, 17.25), (.2, .2, .2), 7, 4, 'ffe39a')
    return dict(paint=b, lamp=l)


# ---- Beyond the fence: a skyline that is only there to be seen
def main_hall():
    """The old main building, 190 m of slanted glass under a wavy roof, with the airport's name on top."""
    b, g, l = Batch(50), Batch(51), Batch(52); W = 190.; n = 19
    for i in range(n):
        y0, y1 = -W / 2 + W * i / n, -W / 2 + W * (i + 1) / n
        for j in range(3):
            z0, z1 = 3 + 6. * j, 8.6 + 6. * j; x = lambda z: 11 + z * .22; warm = (i * 5 + j * 3) % 7 == 0; g.add([(x(z0), y0 + .5, z0), (x(z0), y1 - .5, z0), (x(z1), y1 - .5, z1), (x(z1), y0 + .5, z1)], [[0, 1, 2, 3]], 'ffd98a' if warm else GLASS[(i + 2 * j) % 4], False, None, .03, (0, 0, 10)); g.add([(x(z0) + .06, y0 + 3, z0), (x(z0) + .06, y0 + 5, z0), (x(z1) + .06, y0 + 7.4, z1), (x(z1) + .06, y0 + 5.4, z1)], [[0, 1, 2, 3]], 'cfe9ec', False, None, 0, (0, 0, 10))
        for k in range(6): a, c = k / 6, (k + 1) / 6; z = lambda t: 22 + 4.4 * abs(sin(pi * (i + t))); y = lambda t: y0 + (y1 - y0) * t; b.add([(19, y(a), z(a)), (19, y(c), z(c)), (-16, y(c), z(c) + 1), (-16, y(a), z(a) + 1)], [[0, 1, 2, 3]], '7fcf72', True, None, .02, (0, 0, 0)); b.add([(19.05, y(a), z(a) - 1.4), (19.05, y(c), z(c) - 1.4), (19.05, y(c), z(c)), (19.05, y(a), z(a))], [[0, 1, 2, 3]], ORANGE if i % 2 else CREAM, False, None, .0, (0, 0, 20)); b.add([(19, y(a), z(a) - 1.4), (19, y(c), z(c) - 1.4), (14, y(c), z(c) - 3), (14, y(a), z(a) - 3)], [[0, 1, 2, 3]], 'b9c9c4', False, None, 0, (15, 0, 40))
        b.tube([(13, y0, 0), (16.5, y0, 23)], .55, 6, CREAM)
    b.add([(11.2, -W / 2, 1), (11.2, W / 2, 1), (15.9, W / 2, 24), (15.9, -W / 2, 24)], [[0, 1, 2, 3]], 'e9f2ea', False, None, 0, (0, 0, 12)); b.box((2, 0, 1.2), (24, W + 6, 5), DEEP, None, .5)
    for t, w, y, c in (('LOST LUGGAGE', 96, -36, CORAL), ('INTERNATIONAL', 76, 56, ORANGE)):
        words(b, flat(SIDE(12, y, 36.)), t, w, 11, c, 0, 0, 1.4, True, edge=CREAM); [b.tube([(11, y + w * f, 22), (11, y + w * f, 32.5)], .4, 6, STEEL) for f in (-.42, -.2, 0, .2, .42)]
    return dict(paint=b, glass=g, lamp=l)


def hangar(col, word):
    b = Batch(53); R = 20.; n = 14; P = lambda x: [(x, R * 1.25 * cos(t), R * .95 * sin(t)) for t in np.linspace(0, pi, n + 1)]; A, B_ = P(16), P(-24); b.add(A + B_, [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)], [col if i % 2 else light(col, .3) for i in range(n)], False, None, .02, (-4, 0, 2)); b.slab([(p[1], p[2]) for p in A], -.4, .1, CREAM, SIDE(16, 0, 0)); b.slab(oblong(36, 13, .5, 2, 0, 6.5), 0, .3, dark(col, .45), SIDE(16, 0, 0))
    for y in range(-15, 16, 6): b.box((16.35, y, 6.5), (.2, .5, 13), light(col, .15), None, .05)
    words(b, flat(SIDE(16.1, 0, 15.6)), word, 20, 2.8, col, 0, 0, .3); return dict(paint=b)


def radar():
    b, l = Batch(54), Batch(55); b.tube([(0, 0, 0), (0, 0, 24)], [2.6, 1.6], 8, CREAM); b.lathe([(3., 24), (3.4, 25), (2., 27)], 10, ORANGE); D = at(0, 0, 32) @ rot('Z', 20) @ rot('Y', 62); b.lathe([(0.1, 0), (4, .7), (7.5, 2.6), (9.4, 5.)], 18, CREAM, D, True, (False, False)); b.lathe([(9.3, 4.98), (7.4, 2.8), (3.9, 1.), (.1, .35)][::-1], 18, 'c9d8d8', D @ rot('X', 0), True, (False, False)); b.tube([(0, 0, .3), (0, 0, 6.5)], .3, 6, CORAL, D); l.egg((0, 0, 0), (.9, .9, .9), 8, 5, 'ff5a45', D @ at(0, 0, 6.8)); return dict(paint=b, lamp=l)


def tanks():
    b = Batch(56)
    for i, (y, c) in enumerate(((-19, CORAL), (0, CREAM), (19, DEEP))): b.lathe([(8.2, 0), (8.2, 3.5), (8.2, 7), (8.2, 10.5), (6, 12.4), (.5, 13)], 20, [c, light(c, .4) if c != CREAM else ORANGE, c, light(c, .2), light(c, .4)], at(0, y, 0)); words(b, lambda u, v, d, y=y: ((8.2 + d) * cos(u / 8.2), y + (8.2 + d) * sin(u / 8.2), 6.8 + v), ('FUEL', 'TEA', 'SOUP')[i], 8, 3.2, NIGHT if c == CREAM else CREAM, 0, 0, .25)
    return dict(paint=b)


def jet(livery):
    """A whole plane, for the apron outside the fence and for the sky."""
    name, col, second, base = livery; b, g = Batch(57), Batch(58); M = rot('Y', 90); b.lathe([(.3, -23), (1.5, -20), (2.9, -13), (3.4, -6), (3.4, 9), (3.1, 14), (2.2, 17.6), (.9, 19.6), (.1, 20)], 16, base, at(0, 0, 5.4) @ M)
    for e in (-1, 1):
        b.slab([(p, q) for p, q in ((5, 0), (-6, e * 21), (-10, e * 21), (-5, 0))][::-e], 4.1, 4.7, mix(base, STEEL, .3), None, second); b.lathe([(1.1, -3), (1.5, -1.5), (1.5, 2), (1.2, 2.6)], 12, col, at(1.2, e * 9, 3.2) @ M); b.lathe([(1.15, 2.62), (.2, 2.3)], 12, NIGHT, at(1.2, e * 9, 3.2) @ M); b.slab([(p, q) for p, q in ((-17, 0), (-21.5, e * 7.5), (-23.5, e * 7.5), (-22, 0))][::-e], 6.6, 7., second)
        for i in range(12): x = 11.5 - 2.1 * i; g.box((x, e * 3.38, 6.3), (1., .12, 1.1), '2c6f8e', rot('X', -16 * e), .03)
        b.box((-2, e * 3.42, 5.), (27, .12, .55), col, None, .02); words(b, flat(face((3, e * 3.32, 7.55), (-e, 0, 0), (0, -e * .34, 1))), name, 11, 1.1, col, 0, 0, .1); g.box((16.4, e * 1.6, 7.), (1.9, .3, 1.), NIGHT, rot('Z', -24 * e) @ rot('X', -20 * e), .1)
    b.slab([(-14, 8.2), (-19.5, 17), (-23.5, 17), (-22, 7)][::-1], -.3, .3, col, Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))), second); [b.lathe([(.7, -.3), (.7, .3)], 10, NIGHT, at(x, y, .7) @ rot('X', 90)) for x, y in ((13, 0), (-3, 3), (-3, -3))]; [b.tube([(x, y, .7), (x, y, 3.4)], .22, 6, STEEL) for x, y in ((13, 0), (-3, 3), (-3, -3))]; return dict(paint=b, glass=g)


def cloud(i):
    b = Batch(60 + i); r = np.random.default_rng(i)
    for j in range(6): b.egg((j * 13 - 33 + r.uniform(-4, 4), r.uniform(-8, 8), r.uniform(0, 5)), (r.uniform(14, 22), r.uniform(10, 15), r.uniform(7, 12) * (1 - .12 * abs(j - 2.5))), 14, 8, 'fff4ee' if j % 2 else 'ffe0e4')
    return dict(cloud=b)


def fence(n=6):
    b = Batch(70); l = 5.
    for i in range(n + 1): b.tube([(0, i * l - n * l / 2, 0), (0, i * l - n * l / 2, 2.3)], .09, 6, CREAM)
    for z in (.35, 1.25, 2.2): b.tube([(0, -n * l / 2, z), (0, n * l / 2, z)], .05, 5, CREAM if z > 2 else MINT)
    for i in range(n): b.tube([(0, i * l - n * l / 2, .35), (0, (i + 1) * l - n * l / 2, 2.2)], .035, 4, MINT)
    return dict(paint=b)


POSTERS = [(['NO WATER', 'BEYOND THIS POINT'], CORAL, CREAM), (['LOST: ONE AIRPORT', 'IF FOUND, STAY THERE'], TEAL, CREAM), (['PLEASE DO NOT', 'FEED THE LUGGAGE'], YELLOW, NIGHT), (['GATE 9', 'STILL 9 YEARS'], ORANGE, CREAM), (['SURFBOARDS ARE', 'HAND LUGGAGE'], CREAM, CORAL), (['IF YOU CAN READ THIS', 'YOU ARE NOT ON A PLANE'], NIGHT, YELLOW), (['QUIET PLEASE', 'PLANES ASLEEP'], '3f6fae', CREAM), (['HAVE YOU PACKED', 'THIS CAR YOURSELF?'], CREAM, TEAL)]
WAYS = [[('A', 1), ('HOME', 0)], [('B', 1), ('BEACH', 0)], [('C', 1), ('NOWHERE', 0)], [('D', 1), ('LUNCH', 0)], [('1', 1), ('ALSO 1', 0)], [('?', 1), ('TANK', 0)]]


def everything():
    """Every piece by name. The models are only drawn when somebody asks for them."""
    P = {'Hall roof %s' % k: (lambda k=k: hall(k)) for k in 'ABCD'}; P.update({'Curtain': curtain, 'Button balloon': push, 'Tower top': tower_top, 'Tower foot': tower_foot, 'Departure board': board, 'Engine test sign': engine_stand, 'Windsock': windsock, 'Cone': cone, 'Trolley': trolley, 'Baggage train': tug, 'Seat row': seats, 'Lamp': lamp, 'Runway lamp': runway_lamp, 'Water kiosk': kiosk, 'Security sign': scanner, 'Arrivals sign': arrivals, 'Main hall': main_hall, 'Radar': radar, 'Fuel tanks': tanks, 'Airfield fence': fence})
    P.update({'Bags %d' % i: (lambda i=i: bags(i)) for i in range(4)}); P.update({'Poster %d' % i: (lambda p=p: poster(*p)) for i, p in enumerate(POSTERS)}); P.update({'Way sign %d' % i: (lambda p=p: way_sign(p)) for i, p in enumerate(WAYS)})
    from skins import LIVERY
    P.update({'Hangar %d' % i: (lambda a=a: hangar(*a)) for i, a in enumerate(((DEEP, 'NAPS'), (ORANGE, 'SPARE WINGS'), (CORAL, 'LOST PLANES')))}); P.update({'Whole plane %d' % i: (lambda q=q: jet(q)) for i, q in enumerate(LIVERY[:4])}); P.update({'Cumulus %d' % i: (lambda i=i: cloud(i)) for i in range(4)}); return P
