"""The race's own pieces: check-in hall, shop, security, sorter, carousel, jet bridge, course signs and the winter at the end.

Each function draws one piece round its own origin on the ground. +X looks towards whoever drives up to it, +Z is up. Where the plain race
has something solid, the piece is at least as big, so nobody bumps into thin air."""
from course import *
import pieces as air
from pieces import sign, bag, SIDE, face, flat, light, dark
SNOW, SHADE, ICE, RED = 'f8f6fc', 'cfd3f3', '8fc3ee', 'e8432f'


def drift(b, x, y, z, rx, ry, rz, n=12, m=7, M=None, foot=0.):
    """Snow that lies on something: a flat round heap, white on top and blue at its foot."""
    P = [(x + rx * sin(pi / 2 * j / m) * cos(tau * i / n), y + ry * sin(pi / 2 * j / m) * sin(tau * i / n), z + rz * cos(pi / 2 * j / m)) for j in range(1, m + 1) for i in range(n)] + [(x, y, z + rz)]
    if foot: b.add([(x + rx * k * cos(tau * i / n), y + ry * k * sin(tau * i / n), z - h) for k, h in ((1, 0), (1.12, foot)) for i in range(n)], [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)], SHADE, True, M, 0, (x, y, z - 1))
    b.add(P, [[j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n] for j in range(m - 1) for i in range(n)] + [[len(P) - 1, i, (i + 1) % n] for i in range(n)], lambda p, M=M: mix(SHADE, SNOW, min(1, max(0, ((p[2] if M is None else (M.inverted() @ V(p)).z) - z) / rz * 1.5 + .1))), True, M, 0, (x, y, z - 1))


def post(b, y, w, d, z0, z1, cols, x=0., M=None):
    """A square post in coloured bands, a little thicker than the one it covers."""
    n = len(cols)
    for i, c in enumerate(cols): b.box((x, y, z0 + (z1 - z0) * (i + .5) / n), (d + .16, w + .16, (z1 - z0) / n + .02), c, M, .07)


def bulbs(l, a, b_, n, r=.17, col='ffe39a'):
    a, b_ = V(a), V(b_)
    for i in range(n): p = a.lerp(b_, (i + .5) / n); l.egg(p, (r, r, r), 6, 4, col)


def flower_box(b, g, x, y, z, w):
    b.box((x, y, z + .25), (1., w, .5), ORANGE, None, .06)
    for i in range(int(w / .55)): g.egg((x + .12 * (-1) ** i, y - w / 2 + .4 + i * .55, z + .66), (.34, .34, .3), 6, 4, ('ff86a8', '6fbf6a', 'ffcb35')[i % 3])


# ---- Start
def check_in():
    """The start gate. The race begins under it."""
    b, l = Batch(1), Batch(2)
    for y in (-17.5, 17.5): post(b, y, 2.2, 2.2, -2, 11, [DEEP, CREAM, MINT, CREAM, MINT, CREAM]); b.box((0, y, .5), (3.2, 3.2, 1.4), ORANGE, None, .2); b.box((0, y, 9.7), (2.9, 2.9, .5), YELLOW, None, .12)
    b.box((0, 0, 12.4), (1.9, 38.6, 4.2), CREAM, None, .5); b.box((0, 0, 12.4), (2.2, 37.6, 3.3), DEEP, None, .25); b.box((0, 0, 10.35), (2.3, 39., .5), ORANGE, None, .12); b.box((0, 0, 14.55), (2.3, 39., .5), ORANGE, None, .12)
    for e in (1, -1): M = SIDE(e * 1.12, 0, 12.4, e); words(b, flat(M), 'CHECK-IN', 21, 2.7, CREAM, 0, 0, .1); [(b.slab(oblong(6.6, 2.4, .4, 3, u, 0), -.05, .06, NIGHT, M), words(b, flat(M), t, 5.8, 1.5, YELLOW, u, 0, .12)) for u, t in ((-14.6, 'GATE 10'), (14.6, 'BOARDING?'))]
    for e in (1, -1): bulbs(l, (e * 1.2, -19, 14.9), (e * 1.2, 19, 14.9), 24); bulbs(l, (e * 1.2, -19, 10.), (e * 1.2, 19, 10.), 24)
    fan = [(5.4 * cos(t), 4. * sin(t)) for t in np.linspace(0, pi, 15)]; b.slab(fan, -.7, .7, CREAM, SIDE(0, 0, 14.8)); b.slab([(p * .88, .1 + q * .84) for p, q in fan], -.85, .85, CORAL, SIDE(0, 0, 14.8))
    for e in (1, -1):                                                                        # a clock, five to late
        M = SIDE(e * .88, 0, 16.4, e); b.slab(disc(1.25, 20), -.05, .1, CREAM, M)
        for t, r, w in ((120, .95, .12), (75, .62, .16)): c, s = cos(radians(t)), sin(radians(t)); b.add([M @ V((x, y, .16)) for x, y in ((-s * w, c * w), (s * w, -c * w), (c * r, s * r))], [[0, 1, 2]], NIGHT, False, None, 0, M @ V((0, 0, -1)))
    bag(b, 4.4, 1.8, 2.7, LEATHER[1], at(0, -10.5, 14.7) @ rot('Z', 82)); bag(b, 3.4, 1.7, 2.2, LEATHER[2], at(0, -14.6, 14.7) @ rot('Z', 98)); bag(b, 3.8, 1.8, 1.5, LEATHER[0], at(0, 11., 14.7) @ rot('Z', 95)); bag(b, 2.6, 1.6, 1.3, LEATHER[3], at(0, 11.2, 16.2) @ rot('Z', 70)); return dict(paint=b, lamp=l)


def hall_roof():
    """Three waves of roof over the check-in hall, with grass on top. Origin in its middle, on the road. It runs along X, 47 x 47 m."""
    b, g, l = Batch(3), Batch(4), Batch(5); n = 8; D = 47.4 / 3
    for k in range(3):
        x0 = -23.7 + D * k; z = lambda t: 11.7 + 3.4 * sin(pi * t); up = lambda t: z(t) + .9
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n; X0_, X1_ = x0 + D * t0, x0 + D * t1
            for j, (y0, y1) in enumerate(((-24, -14.4), (-14.4, -4.8), (-4.8, 4.8), (4.8, 14.4), (14.4, 24))): b.add([(X0_, y0, z(t0)), (X1_, y0, z(t1)), (X1_, y1, z(t1)), (X0_, y1, z(t0))], [[3, 2, 1, 0]], ('fbeedd', 'bfe8d6')[j % 2], True, None, .02, (x0 + D / 2, 0, 60))
            g.add([(X0_, -23.4, up(t0)), (X1_, -23.4, up(t1)), (X1_, 23.4, up(t1)), (X0_, 23.4, up(t0))], [[0, 1, 2, 3]], '8fd068' if i % 2 else 'a6de72', True, None, .03, (x0 + D / 2, 0, 0))
            for e in (-1, 1): b.add([(X0_, e * 24, z(t0) - .5), (X1_, e * 24, z(t1) - .5), (X1_, e * 24, up(t1) + .15), (X0_, e * 24, up(t0) + .15)], [[0, 1, 2, 3]], ORANGE if i % 2 else CREAM, False, None, 0, (x0 + D / 2, 0, 12)); b.add([(X0_, e * 24, up(t0) + .15), (X1_, e * 24, up(t1) + .15), (X1_, e * 23.4, up(t1)), (X0_, e * 23.4, up(t0))], [[0, 1, 2, 3]], CREAM, False, None, 0, (x0 + D / 2, 0, 0))
        for y in (-12, 0, 12):                                                               # paper lamps
            b.tube([(x0 + D / 2, y, 15), (x0 + D / 2, y, 12.6)], .05, 4, STEEL); l.egg((x0 + D / 2, y, 11.8), (1.15, 1.15, .9), 12, 8, ('fff0c4', 'ffd9b0', 'fff0c4')[(k + int(y > 0)) % 3])
    for x in (-23.7, 23.7): b.box((x, 0, 12.), (.9, 48.4, 1.3), ORANGE, None, .15)
    for k in range(4): b.box((-23.7 + D * k, 0, 11.75), (.7, 47.4, .7), DEEP, None, .1)
    r = np.random.default_rng(2)
    for _ in range(46): k = int(r.integers(3)); t = r.uniform(.1, .9); g.egg((-23.7 + D * (k + t), r.uniform(-22, 22), 12.75 + 3.4 * sin(pi * t)), (.45, .45, .34), 6, 4, (PINK, 'fff6c8', 'ffffff', 'ff86a8')[int(r.integers(4))])
    return dict(paint=b, leaf=g, lamp=l)


def hall_post(): b = Batch(6); post(b, 0, 1.6, 1.6, -2, 12, [DEEP, CREAM, CREAM, MINT, CREAM, MINT, CREAM]); b.box((0, 0, .3), (2.4, 2.4, 1.2), ORANGE, None, .15); [b.tube([(0, 0, 8.6), (2.6 * cos(t), 2.6 * sin(t), 11.9)], [.34, .2], 6, ORANGE) for t in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)]; return dict(paint=b)


def desk(i):
    """One check-in desk with its scale, its screen and what the last passenger left behind."""
    b, l = Batch(7 + i), Batch(17 + i); c = (DEEP, ORANGE, '3f86c4', CORAL)[i % 4]; b.box((0, 0, .85), (1.7, 3.4, 1.7), CREAM, None, .12); b.box((.1, 0, 1.75), (1.9, 3.6, .2), c, None, .06); b.box((.86, 0, .8), (.12, 2.9, .9), c, None, .03)
    b.box((.3, 2.45, .28), (2.6, 1.4, .56), STEEL, None, .08); b.box((-2.6, 2.45, .55), (3.2, 1.3, .5), '3a3e4e', None, .06); [bag(b, 1.5, .8, 1.1, LEATHER[(i + 1) % 5], at(.3, 2.45, .56) @ rot('Z', 80)), bag(b, 1.3, .9, .7, LEATHER[(i + 3) % 5], at(-2.4, 2.45, .8) @ rot('Z', 14))][i % 2:]
    b.tube([(-.6, -1.2, 1.8), (-.6, -1.2, 4.2)], .08, 5, STEEL); b.box((-.6, 0, 4.6), (.3, 4.4, 1.5), NIGHT, None, .1); words(b, flat(SIDE(-.44, 0, 4.6)), ('NEXT', 'NOT YOU', 'BACK IN 9 YEARS', 'CLOSED', 'BAGS ONLY', 'NO BAGS', 'ASK DESK 8', 'ASK DESK 7')[i], 3.7, .85, YELLOW, 0, 0, .04); l.egg((-.6, 0, 5.55), (.24, .24, .24), 7, 4, '8ff0b0' if i % 3 == 0 else 'ff6a55'); return dict(paint=b, lamp=l)


# ---- Duty Free
def shop_roof(L_):
    """The shop's roof, L_ long and 24 m wide, 11.5 m up. Origin in the middle of the floor."""
    b, g, l = Batch(30), Batch(31), Batch(32); b.box((0, 0, 11.5), (L_, 24, 1.1), CREAM, None, .3); b.box((0, 0, 10.9), (L_ - 1.4, 22.6, .2), 'ffe9d6', None, .02); g.box((0, 0, 12.15), (L_ - 1.6, 22.4, .5), '96d56c', None, .2); n = int(L_ / 3)
    for e in (-1, 1):
        for i in range(n): x = -L_ / 2 + L_ * (i + .5) / n; b.add([(x - L_ / n / 2, e * 11.9, 11.9), (x + L_ / n / 2, e * 11.9, 11.9), (x + L_ / n / 2, e * 14.6, 10.1), (x - L_ / n / 2, e * 14.6, 10.1)], [[0, 1, 2, 3]], TEAL if i % 2 else CREAM, False, None, .01, (0, 0, 0)); b.add([(x - L_ / n / 2, e * 14.6, 10.1), (x + L_ / n / 2, e * 14.6, 10.1), (x + L_ / n / 2, e * 14.6, 9.4), (x, e * 14.6, 9.1), (x - L_ / n / 2, e * 14.6, 9.4)], [[0, 1, 2, 3, 4]], TEAL if i % 2 else CREAM, False, None, .01, (0, 0, 10)); b.add([(x - L_ / n / 2, e * 11.9, 11.8), (x + L_ / n / 2, e * 11.9, 11.8), (x + L_ / n / 2, e * 14.6, 10.), (x - L_ / n / 2, e * 14.6, 10.)], [[0, 1, 2, 3]], 'c9d8d2', False, None, .01, (0, 0, 60))
    for i in range(int(L_ // 9)):                                                            # lamps made from bottles nobody may take along
        x = -L_ / 2 + 6 + i * 9.; b.tube([(x, 0, 11), (x, 0, 9.4)], .06, 4, STEEL); l.lathe([(.05, 8.1), (.62, 8.3), (.62, 8.9), (.2, 9.3), (.2, 9.6)], 10, ('9fe8f2', 'ffd9b0', 'ffb9cc')[i % 3], at(x, 0, 0)); [l.box((x + 4.5, y, 10.76), (3.2, .5, .1), 'fff3c4', None, .02) for y in (-6, 6)]
    r = np.random.default_rng(3); [g.egg((r.uniform(-L_ / 2 + 3, L_ / 2 - 3), r.uniform(-10, 10), 12.45), (.5, .5, .36), 6, 4, (PINK, 'fff6c8', 'ffffff')[int(r.integers(3))]) for _ in range(60)]
    return dict(paint=b, leaf=g, lamp=l)


def shop_sign(lines, col):
    b, l = Batch(33), Batch(34); b.box((0, 0, 14.4), (1.1, 23, 5.6), CREAM, None, .5); b.box((0, 0, 14.4), (1.35, 22, 4.7), col, None, .3); M = SIDE(.7, 0, 14.4); words(b, flat(M), lines[0], 19, 2.5, CREAM, 0, .75, .1); words(b, flat(M), lines[1], 18, 1., YELLOW, 0, -1.45, .1)
    for z in (17.35, 11.45): bulbs(l, (.6, -11, z), (.6, 11, z), 16)
    return dict(paint=b, lamp=l)


def shop_post(): b = Batch(35); post(b, 0, 1.3, 1.3, -1, 14.9, [TEAL, CREAM, 'ffe0cc', CREAM, 'ffe0cc', CREAM, CREAM]); b.box((0, 0, .4), (1.9, 1.9, .9), ORANGE, None, .1); b.box((0, 0, 9.4), (1.9, 1.9, .5), ORANGE, None, .1); return dict(paint=b)


def bottle(b, h, col, M, cap=ORANGE, label=None):
    r = h * .19; b.lathe([(r * .8, 0), (r, .04 * h), (r, .3 * h), (r * .93, .34 * h), (r, .38 * h), (r, .62 * h), (r * .42, .82 * h), (r * .4, .88 * h)], 12, col, M); b.lathe([(r * .5, .87 * h), (r * .5, .99 * h)], 10, cap, M, False)
    if label: b.lathe([(r * 1.03, .4 * h), (r * 1.03, .6 * h)], 12, label, M, True, (False, False))


def plinth(): b = Batch(98); b.box((-.1, 0, -2.45), (2.1, 6.2, 5.), 'e8d3c6', None, .08); b.box((-.05, 0, -.1), (2.3, 6.4, .3), ORANGE, None, .06); return dict(paint=b)


def shelf(i):
    """Shelves beside the shop's floor, open towards +X: water, perfume the size of a car, chocolate by the metre, sunglasses."""
    b = Batch(36 + i); b.box((-.7, 0, 1.9), (.25, 5.4, 4.2), CREAM, None, .06); [b.box((-.1, 0, z), (1.5, 5.4, .16), ('fff2da', 'e7b48a')[i % 2], None, .03) for z in (.25, 1.6, 2.95)]; [b.box((-.1, y, 1.9), (1.6, .18, 4.3), DEEP, None, .04) for y in (-2.75, 2.75)]; b.box((-.05, 0, 4.35), (1.8, 5.8, .9), (TEAL, CORAL, ORANGE, '3f6fae')[i], None, .1)
    words(b, flat(SIDE(.86, 0, 4.35)), ('WATER. SOLD OUT', 'SMELLS LIKE PLANE', 'CHOCOLATE BY THE METRE', 'SUN NOT INCLUDED')[i], 5.2, .55, CREAM, 0, 0, .04)
    if i == 0:
        bottle(b, 1.05, 'a8e6ef', at(0, 1.6, .33)); b.box((.3, -.8, 2.05), (.06, 2.2, .6), YELLOW, rot('X', 4), .02); words(b, flat(SIDE(.34, -.8, 2.05)), 'BACK SOON', 1.9, .34, NIGHT, 0, 0, .02)
    elif i == 1:
        for j, z in enumerate((.33, 1.68, 3.03)):
            for k in range(4): y = -1.95 + 1.3 * k; c = ('ff9ab8', 'ffd27a', 'a9dcff', 'c9a3e8')[(j + k) % 4]; b.box((0, y, z + .42), (.6, .75, .84), c, None, .12); b.lathe([(.16, 0), (.16, .16), (.26, .2), (.26, .42)], 8, [NIGHT, YELLOW, YELLOW], at(0, y, z + .84), False)
    elif i == 2:
        for j, z in enumerate((.33, 1.68, 3.03)):
            for k in range(5): b.lathe([(.34, -1.), (.34, 1.)], 3, ('8a4b2a', 'f2a531', 'e0503f', '6d3a86', '2f9c90')[(j + k) % 5], at(.1, -2.05 + k * 1.02, z + .22 + .3 * (k % 2)) @ rot('Y', 90) @ rot('Z', 90), False)
    else:
        for j, z in enumerate((.9, 2.2, 3.5)):
            for k in range(4): y = -1.9 + 1.27 * k; [b.lathe([(.27, 0), (.27, .1)], 10, (NIGHT, TEAL, CORAL)[(j + k) % 3], at(.25, y + e * .3, z) @ rot('Y', 90), False) for e in (-1, 1)]; b.box((.3, y, z + .08), (.08, .3, .08), YELLOW, None, .01)
    return dict(paint=b)


def giant_perfume():
    b, g = Batch(41), Batch(42); g.box((0, 0, 3.), (3., 5.2, 5.6), 'ffa8bf', None, .7); b.box((0, 0, 1.9), (2.6, 4.6, 3.2), 'ff7fa0', None, .5); b.lathe([(1., 5.7), (1., 6.3), (1.6, 6.5), (1.6, 8.2), (1.2, 8.5)], 14, [YELLOW, YELLOW, NIGHT, NIGHT], None, False); b.box((1.56, 0, 3.4), (.1, 3.9, 2.2), CREAM, None, .04); M = SIDE(1.62, 0, 3.4); words(b, flat(M), 'EAU', 2.8, .8, CORAL, 0, .5, .04); words(b, flat(M), 'NOT WATER', 3.2, .5, NIGHT, 0, -.55, .04); return dict(paint=b, glass=g)


# ---- Security, and what it has taken away from people
def security():
    b, l = Batch(43), Batch(44)
    for y in (-19.5, 19.5):
        b.lathe([(1.3, -2), (1.3, 13.2)], 14, [CREAM], at(0, y, 0), False); b.lathe([(1.35, -.2), (2., 0), (2., 1.), (1.35, 1.5)], 14, YELLOW, at(0, y, 0)); b.lathe([(1.35, 12.6), (1.9, 13), (1.9, 13.6)], 14, YELLOW, at(0, y, 0))
        for k in range(5): l.torus(1.42, .16, 16, 5, '7dffb0' if y > 0 else 'ff6a55', at(0, y, 2.8 + 2.1 * k))
    b.box((0, 0, 13.4), (1.2, 40, 1.1), STEEL, None, .2); sign(b, '', 27, 5.2, 0, 16.4, NIGHT, YELLOW, lines=['SECURITY', 'NO WATER, NO TANKS, NO HARD FEELINGS'], depth=1.2)
    for e in (-1, 1): b.tube([(0, e * 17, 13.6), (0, e * 17, 15.2)], .1, 5, STEEL); l.lathe([(.75, 0), (.75, .8), (.4, 1.2)], 10, 'ff5a45', at(0, e * 17, 15.2))
    return dict(paint=b, lamp=l)


def confiscated(seed):
    """Bottles that didn't make it through security, floating about. Origin at the water."""
    b = Batch(45 + seed); g = Batch(48 + seed); r = np.random.default_rng(seed)
    for k in range(9):
        h = r.uniform(3., 5.5); c = ('8fe3f0', 'a6f0dc', 'b9d8ff', 'ffd0dc')[k % 4]; bottle(g if k % 2 else b, h, c, at(k * 4.4 - 18 + r.uniform(-1, 1), r.uniform(-4, 4), -.3) @ rot('Z', r.uniform(0, 360)) @ rot('X', (12, 78, 96, 20, 85)[k % 5] + r.uniform(-8, 8)) @ at(0, 0, -.1), (ORANGE, CORAL, YELLOW)[k % 3], (CREAM, YELLOW, CORAL)[k % 3])
    b.torus(1.5, .5, 18, 8, [CORAL, CREAM] * 4, at(5, 5.5, .15) @ rot('X', 8)); b.egg((-9, -5.5, .55), (.95, .75, .65), 10, 6, YELLOW); b.egg((-8.4, -5.5, 1.45), (.5, .5, .48), 9, 6, YELLOW); b.egg((-7.9, -5.5, 1.4), (.28, .22, .1), 7, 4, ORANGE); return dict(paint=b, glass=g)


# ---- What hangs over the road and can be dropped
def crane():
    b, l = Batch(51), Batch(52)
    for y in (-21.4, 21.4): post(b, y, 1.6, 2.4, -4, 13, [NIGHT, YELLOW, NIGHT, YELLOW, NIGHT, YELLOW, NIGHT, YELLOW]); b.box((0, y, .2), (3.6, 2.8, 1.2), STEEL, None, .15); [b.tube([(e * 1.1, y, 7), (0, y * .72, 12.2)], .22, 6, STEEL) for e in (-1, 1)]; l.egg((0, y, 13.7), (.5, .5, .5), 8, 5, 'ff9a3a')
    n = 11
    for i in range(n): b.box((0, -22.25 + 44.5 * (i + .5) / n, 12.6), (1.5, 44.5 / n + .02, 1.3), YELLOW if i % 2 else NIGHT, None, .05)
    for y in (-5, 5): b.box((0, y, 11.8), (1.7, 1.6, .7), CORAL, None, .1); b.tube([(0, y, 12.2), (0, y, 10.6)], .16, 6, STEEL); b.torus(.42, .12, 10, 5, STEEL, at(0, y, 10.75) @ rot('X', 90))
    sign(b, '', 15, 2.6, 0, 14.7, CORAL, CREAM, lines=['OVERHEAD LOCKER'], depth=.5); return dict(paint=b, lamp=l)


def cargo():
    """The container that falls. In the plain one's place: 14.4 m across the road, its front to -Y, its foot at 0. The game takes the width it crushes from this model."""
    b = Batch(53); T = rot('Z', -90); n = 12; b.box((0, 0, 1.6), (3.2, 14.2, 3.1), 'e35a3d', T, .06)
    for i in range(n):
        for e in (-1, 1): b.box((e * 1.62, -6.4 + 12.8 * (i + .5) / n, 1.6), (.16, .5, 2.6), 'f06f4e', T, .04)
    for y in (-6.8, 6.8): b.box((0, y, 1.6), (3.5, .7, 3.3), NIGHT, T, .08); [b.box((x, y, z), (.5, .8, .5), YELLOW, T, .05) for x in (-1.6, 1.6) for z in (.2, 3.)]
    for e in (1, -1): b.box((e * 1.72, 0, 1.65), (.1, 8.4, 2.1), CREAM, T, .03); M = T @ SIDE(e * 1.79, 0, 1.65, e); words(b, flat(M), 'HEAVY', 7.4, 1.5, 'e35a3d', 0, 0, .04)
    b.box((0, 0, 3.25), (3.3, 14.3, .16), 'c94a30', T, .04); [b.tube([T @ V((0, y, 3.2)), T @ V((0, y * .9, 4.2))], .07, 5, STEEL) for y in (-5, 5)]; return dict(paint=b)


# ---- Baggage sorter
def sorter(i):
    """A gate of the baggage sorter: a belt with suitcases crosses over the road, and a claw takes whatever it likes."""
    b, l = Batch(54 + i), Batch(58 + i); c = (TEAL, CORAL, '3f6fae')[i]
    for y in (-19, 19): post(b, y, 2.2, 2.2, -2, 10, [NIGHT, c, CREAM, c, CREAM]); b.box((0, y, .3), (3.2, 3.2, 1.2), YELLOW, None, .15); [b.tube([(e * 1., y, 6.6), (e * 1., y * .82, 9.9)], .25, 6, YELLOW) for e in (-1, 1)]
    b.box((0, 0, 11.4), (1.8, 40.6, 3.6), CREAM, None, .3); b.box((0, 0, 11.4), (2.1, 39.4, 2.8), c, None, .15)
    for e in (1, -1): words(b, flat(SIDE(e * 1.06, 0, 11.4, e)), ('LEFT BAGS', 'RIGHT BAGS', 'LOST BAGS')[i] if e > 0 else ('BYE', 'BYE AGAIN', 'FOUND YOU')[i], 21, 2.1, CREAM, 0, 0, .1)
    for u in (-15.5, 15.5):                                                                  # which half goes up next
        k = 1 if (i == 1) != (u > 0) else 0; l.lathe([(.85, 0), (.85, .3)], 14, '8ff0b0' if k else 'ff6a55', at(1.05, u, 11.4) @ rot('Y', 90)); b.torus(.95, .14, 14, 5, NIGHT, at(1.1, u, 11.4) @ rot('Y', 90))
    b.box((0, 0, 13.55), (3.4, 42, .5), STEEL, None, .1); b.box((0, 0, 13.85), (2.8, 41.6, .2), '3a3e4e', None, .03); [b.box((0, -20.4 + 1.6 * k, 13.97), (2.8, .16, .06), '5b6075', None, .01) for k in range(26)]; [b.box((x, 0, 14.05), (.2, 42, .5), YELLOW, None, .05) for x in (-1.6, 1.6)]
    for k in range(6): bag(b, 2.6 - .3 * (k % 3), 1.4, 1.7 + .4 * (k % 2), LEATHER[(k + i) % 5], at(0, -16 + 6.3 * k, 13.95) @ rot('Z', 84 + 9 * (k % 3)))
    for k in range(-15, 16): y = k * 1.12; lift = .5 + .5 * sin(k * 1.7 + i); b.box((.05 * (-1) ** k, y, 9. + .25 * lift), (.12, 1.02, 1.6 - .4 * lift), '39404f' if k % 2 else '4a5264', rot('Y', 0), .02); b.box((.05 * (-1) ** k, y, 8.28 + .42 * lift), (.14, 1.02, .3), ORANGE if k % 2 else YELLOW, None, .02)
    s_ = 1 if i % 2 else -1; b.tube([(-.4, s_ * 9, 15.5), (-.4, s_ * 9, 18), (.8, s_ * 9, 19.4), (2.4, s_ * 9, 18.8), (2.8, s_ * 9, 17.6)], .34, 8, YELLOW); [b.tube([(2.8, s_ * 9, 17.6), (2.8 + .8 * cos(t), s_ * 9 + .8 * sin(t), 16.9), (2.8 + .5 * cos(t), s_ * 9 + .5 * sin(t), 16.2)], .14, 5, STEEL) for t in (0, 2.1, 4.2)]; bag(b, 1.9, .9, 1.4, LEATHER[(i + 2) % 5], at(2.8, s_ * 9, 14.9) @ rot('Z', 30)); return dict(paint=b, lamp=l)


def giant_bag(i):
    """Oversize baggage, 13 to 18 m long."""
    b = Batch(62 + i); l, w, h = ((17, 6.5, 11), (13, 7, 8.5), (18, 9, 6.5), (11, 5.5, 14))[i]; c = LEATHER[i]; bag(b, l, w, h, c); T, lab, ink = (('TO: SOMEWHERE', CREAM, 'e0503f'), ('STILL LOST', YELLOW, NIGHT), ('THIS SIDE DOWN', CREAM, '3f6fae'), ('FRAGILE. OOPS', YELLOW, 'e0503f'))[i]
    for e in (1, -1): F = face((0, e * w * .53, h * .5), (-e, 0, 0), (0, 0, 1)) @ rot('Z', (4, -5, 3, 6)[i]); b.slab(oblong(l * .46, h * .3, .5, 3), 0, .12, lab, F); words(b, flat(F), T, l * .41, h * .17, ink, 0, 0, .16)
    F = face((l * .5, 0, h * .5), (0, 1, 0), (0, 0, 1)); b.slab(disc(h * .16, 14), 0, .14, TEAL if i != 1 else CORAL, F); words(b, flat(F), ('DAM', 'COAST', 'MOON', 'SHIP')[i], h * .24, h * .1, CREAM, 0, 0, .2); return dict(paint=b)


# ---- Carousel
def carousel():
    b, l = Batch(66), Batch(67); n = 28
    b.lathe([(17.3, -.45), (17.3, .05)], n, [YELLOW, NIGHT] * 14, None, False, (False, False))
    for i in range(n):
        a0, a1 = tau * i / n, tau * (i + 1) / n; q = lambda r, z, a: (r * cos(a), r * sin(a), z); b.add([q(17.25, .0, a0), q(17.25, .0, a1), q(11.1, 1.45, a1), q(11.1, 1.45, a0)], [[0, 1, 2, 3]], ('3a3e4e', '4d5267')[i % 2], False, None, .02, (0, 0, -30)); b.add([q(11.1, 1.45, a0), q(11.1, 1.45, a1), q(6, 1.48, a1), q(6, 1.48, a0)], [[0, 1, 2, 3]], ('565c74', '4a5066')[i % 2], False, None, .02, (0, 0, -30))
    b.torus(11.1, .16, n, 5, 'c3ced2', at(0, 0, 1.45)); b.lathe([(6.05, 1.4), (4.9, 2.9), (3.4, 4.4), (2.55, 5.6), (1.3, 7.2), (.7, 8.)], 20, [ORANGE, CREAM, ORANGE, CREAM, ORANGE]); b.tube([(0, 0, 7), (0, 0, 14)], .5, 8, STEEL)
    for k in range(3):
        T = rot('Z', 120 * k + 20); b.box((3.1, 0, 11.6), (.5, 10.6, 4.6), CREAM, T, .3); b.box((3.25, 0, 11.6), (.5, 9.9, 3.9), (TEAL, CORAL, '3f6fae')[k], T, .15); M = T @ SIDE(3.52, 0, 11.6); words(b, flat(M), 'BELT 10', 7.6, 1.5, CREAM, 0, .75, .08); words(b, flat(M), ('NOT THESE BAGS', 'WAITING SINCE MAY', 'TAKE ANY')[k], 8.6, .8, YELLOW, 0, -.95, .08); bulbs(l, T @ V((3.3, -5, 14.15)), T @ V((3.3, 5, 14.15)), 8, .2)
    return dict(paint=b, lamp=l)


def carousel_bags():
    """Eleven lonely suitcases and one passenger who fell asleep. A piece of its own, so the game can let it go round."""
    b = Batch(68)
    for k in range(11):
        a = k * tau / 11; T = rot('Z', degrees(a)) @ at(9., 0, 1.5) @ rot('Z', 90 + 12 * sin(k * 2.3)); bag(b, 3.5 - .5 * (k % 3), 1.5, 2.3 + .5 * (k % 2), LEATHER[k % 5], T)
        if k % 4 == 1: bag(b, 2.4, 1.3, .9, LEATHER[(k + 2) % 5], T @ at(0, 0, 2.8 if k % 2 else 2.3) @ rot('Z', 12))
    T = rot('Z', 360 / 11 * 2.5) @ at(9., 0, 1.5); b.torus(1.2, .42, 16, 8, [CORAL, CREAM] * 4, T @ at(0, 0, .42)); b.egg((0, 0, 1.0), (.95, .7, .62), 10, 6, YELLOW, T); b.egg((.72, 0, 1.72), (.48, .48, .46), 9, 6, YELLOW, T); b.egg((1.18, 0, 1.66), (.28, .22, .09), 7, 4, ORANGE, T); return dict(paint=b)


# ---- Jet bridge. Runs along shortcut 2 in the plain one's places, so its points come from the route
def jet_bridge():
    b, g, l = Batch(69), Batch(70), Batch(71); d = float(R.cutlen(1)); t0 = float(R.line(R.cuts[1][0])[2]); r0, r1 = 52., d - 52.
    P = lambda a, u, z: V((*(float(v) for v in R.short(1, a, u)[:2]), z)); floor_ = lambda a: float(R.deck(1, a, 0)); half = lambda a: float(R.shortcut_width(1, a)); e_ = lambda a: float(R.ease(r0, r0 + 22, a) * R.ease(r1, r1 - 22, a))

    def shell(a): w, k, base, edge = half(a), e_(a), floor_(a), float(R.deck(1, a, half(a))); return [(w - .08, edge - .03), (w + .20 + .15 * k, edge + .5 + .3 * k), (w + .42 + .35 * k, edge + .1 + 1.3 * k), (w + .52 + .5 * k, edge + .15 + 2.95 * k), (w + 1.25 + .5 * k, edge + .1 + 2.95 * k), (w + 1.7, edge - .4), (w - .6, base - 1.4)]
    n = 48; A = np.linspace(r0, r1, n + 1)
    for i, (a0, a1) in enumerate(zip(A, A[1:])):
        p, q = shell(a0), shell(a1); c = (CREAM, YELLOW, 'f6ddc9' if i % 2 else 'ecd0bd', ORANGE, 'd9e4df' if i % 2 else 'b9cbc8', '8fa3a8')
        for k in (-1, 1):
            for j in range(6): F = [P(a0, k * p[j][0], p[j][1]), P(a1, k * q[j][0], q[j][1]), P(a1, k * q[j + 1][0], q[j + 1][1]), P(a0, k * p[j + 1][0], p[j + 1][1])]; b.add(F, [[0, 1, 2, 3]], c[j], False, None, .01, P(a0, k * 7.6, floor_(a0) + .9) if j > 2 else P(a0, k * 30, floor_(a0)))
    ribs = list(np.arange(70, d - 60, 17.5)); arch = lambda a, t, r=8.2: P(a, r * cos(t), floor_(a) + 1.8 + (r - .8) * sin(t))
    for a in ribs: Q = [arch(a, pi * k / 14) for k in range(15)]; b.tube(Q, .46, 8, ORANGE); [b.tube([arch(a + e, t, 8.35) for t in np.linspace(.12, pi - .12, 12)], .13, 5, CREAM) for e in (-.75, .75)]
    A = np.linspace(ribs[0], ribs[-1], int((ribs[-1] - ribs[0]) / 1.75) + 1)                 # the roof is folded like an accordion and leaves the sides open to look out
    for i, (a0, a1) in enumerate(zip(A, A[1:])):
        am = (a0 + a1) / 2; T = np.linspace(radians(52), radians(128), 7)
        for j, (u, v) in enumerate(zip(T, T[1:])):
            for x, y, r_0, r_1 in ((a0, am, 8.75, 8.25), (am, a1, 8.25, 8.75)):
                F = [arch(x, u, r_0), arch(y, u, r_1), arch(y, v, r_1), arch(x, v, r_0)]; O = [arch(x, u, r_0 + .22), arch(y, u, r_1 + .22), arch(y, v, r_1 + .22), arch(x, v, r_0 + .22)]; m = P(am, 0, floor_(am) + 1.8); far = P(am, 0, floor_(am) + 40); c = ORANGE if j in (0, 5) else ('fbeedd' if r_0 > r_1 else 'e8d5c6'); b.add(F, [[0, 1, 2, 3]], c, False, None, .01, far); b.add(O, [[0, 1, 2, 3]], ORANGE if j in (0, 5) else ('9fdcc9' if r_0 > r_1 else '7fc9b6'), False, None, .01, m)
        if i % 5 == 2: l.add([arch(a0, radians(86), 8.05), arch(a1, radians(86), 8.05), arch(a1, radians(94), 8.05), arch(a0, radians(94), 8.05)], [[0, 1, 2, 3]], 'fff3c4', False, None, 0, P(am, 0, floor_(am) + 40))
    for k in (-1, 1):                                                                        # a rail you can look over
        for a0, a1 in zip(ribs, ribs[1:]): b.tube([arch(a0, pi / 2 - k * radians(66)), arch(a1, pi / 2 - k * radians(66))], .14, 5, YELLOW)
    M = lambda a: Matrix.Translation(P(a, 0, floor_(a))) @ rot('Z', degrees(t0) + 180)
    for a, words_, e in ((ribs[0] - 1.2, ('JET BRIDGE', 'PLANE NOT INCLUDED'), 1), (ribs[-1] + 1.2, ('GOODBYE', 'MIND THE GAP. THERE IS ONE'), -1)):
        T = M(a) @ (rot('Z', 180) if e < 0 else Matrix()); O = [(9.4 * cos(t), 1.8 + 8.4 * sin(t)) for t in np.linspace(0, pi, 19)]; I = [(7.9 * cos(t), 1.8 + 7.0 * sin(t)) for t in np.linspace(pi, 0, 19)]; b.slab(O + I, -.6, .6, CREAM, T @ SIDE(0, 0, 0)); b.box((0, 0, 11.4), (1.3, 15.5, 3.4), CREAM, T, .4); b.box((.1, 0, 11.4), (1.3, 14.7, 2.7), TEAL, T, .2); F = T @ SIDE(.78, 0, 11.4); words(b, flat(F), words_[0], 12.5, 1.5, CREAM, 0, .45, .08); words(b, flat(F), words_[1], 12, .62, YELLOW, 0, -.85, .08)
        for t in np.linspace(.15, pi - .15, 13): l.egg(T @ V((.72, 8.65 * cos(t), 1.8 + 7.7 * sin(t))), (.2, .2, .2), 6, 4, 'ffe39a')
    for a in ribs[1:-1:2]:                                                                   # it stands on legs with wheels, as if it could leave
        for k in (-1, 1): q = P(a, k * 9.4, 0); z = ht(q.x, q.y); b.tube([(q.x, q.y, z), (q.x, q.y, floor_(a) + .4)], .5, 8, STEEL); b.lathe([(.9, -.35), (.9, .35)], 12, NIGHT, Matrix.Translation((q.x, q.y, z + .7)) @ rot('Z', degrees(t0)) @ rot('X', 90))
    return dict(paint=b, glass=g, lamp=l)


# ---- Along the road
def bollard(): b, l = Batch(72), Batch(73); b.lathe([(.26, -.5), (.26, .08), (.15, .16), (.15, .5), (.15, .8), (.15, 1.1), (.2, 1.14)], 8, [STEEL, STEEL, CREAM, ORANGE, CREAM, STEEL], None, False); l.egg((0, 0, 1.27), (.17, .17, .17), 7, 4, 'ffd98a'); return dict(paint=b, lamp=l)


def snow_pole():
    b = Batch(74); [b.lathe([(.11, z), (.11, z + .55)], 7, CORAL if k % 2 else 'ffffff', None, False) for k, z in enumerate((-.5, .05, .6, 1.15, 1.7))]; drift(b, 0, 0, 2.2, .24, .24, .26, 8, 3); drift(b, 0, 0, -.08, .5, .5, .28, 9, 3); return dict(paint=b)


def snow_lamp(): b, l = Batch(75), Batch(76); b.lathe([(.36, -.4), (.36, .2), (.2, .5)], 9, YELLOW); l.lathe([(.22, .48), (.27, .7), (.16, .95)], 9, 'ffd15a'); drift(b, 0, .1, -.1, .75, .7, .3, 9, 3); return dict(paint=b, lamp=l)


def sail(cold):
    """A flag at a jump. The cloth points to +X."""
    b = Batch(77 + cold); [b.lathe([(.11, -.4 + 1.1 * k), (.11, .7 + 1.1 * k)], 7, CREAM if k % 2 else (RED if cold else TEAL), None, False) for k in range(6)]; P = []; n = 7; one, two = (RED, 'ffffff') if cold else (ORANGE, YELLOW)
    for i in range(n): t = i / (n - 1); w = .17 * sin(t * 6.) * t; P += [(.08 + 2.7 * t, w, 6.1 - .15 * t), (.08 + 2.7 * t, w, 4.75 + .1 * t), (.08 + 2.7 * t, w, 3.4 + .45 * t)]
    for d in (.015, -.015): b.add([(x, y + d, z) for x, y, z in P], [f if d > 0 else f[::-1] for i in range(n - 1) for f in ([3 * i, 3 * i + 1, 3 * i + 4, 3 * i + 3], [3 * i + 1, 3 * i + 2, 3 * i + 5, 3 * i + 4])], [c for i in range(n - 1) for c in ((one, two) if i % 2 else (two, one))], False, None, .01, (1.4, -90 * d, 4.7))
    b.egg((0, 0, 6.35), (.22, .22, .22), 7, 4, YELLOW); return dict(paint=b)


def course_sign(lines, w, h, back, up, cold):
    b, l = Batch(79), Batch(80); sign(b, '', w, h, 0, up, back, CREAM if back != YELLOW else NIGHT, lines=[t for t in lines if t], depth=.4, both=False)
    for y in (-w * .36, w * .36): b.tube([(-.3, y, -2), (-.3, y, up)], .2, 8, STEEL)
    if cold: drift(b, 0, 0, up + h / 2 - .02, .42, w / 2 - .1, .5, 14, 4); [drift(b, -.3, y, -.1, .95, .95, .5, 9, 4) for y in (-w * .36, w * .36)]
    else: bulbs(l, (.05, -w / 2 + .3, up + h / 2 + .16), (.05, w / 2 - .3, up + h / 2 + .16), max(4, int(w)), .13)
    return dict(paint=b, lamp=l)


def tower():
    """The control tower. The shaft covers the plain one, the top is the airport's own."""
    P = air.tower_top(); b = P['paint']; b.lathe([(4.32, -3), (4.28, 1), (4.22, 6), (4.18, 10), (4.14, 14.5), (4.1, 18.5), (4.08, 23), (4.1, 27.3)], 16, [STEEL, CREAM, DEEP, CREAM, DEEP, CREAM, DEEP], None, False, (False, False)); return P


def with_posts(f):
    """The airport's halls and its departure board stand on the map's own solid posts. Here nobody gets close, so they bring painted ones."""
    def g():
        P = f(); y, r, top = (11.9, 1.4, 9.6) if f is not air.board else (13, 1.15, 7.2)
        for e in (-1, 1): P['paint'].lathe([(r, -2.5), (r, 3), (r, 6), (r, top)], 12, [CREAM, CREAM, STEEL] if f is not air.board else [DEEP, CREAM, CREAM], at(0, e * y, 0), False, (False, False))
        return P
    return g


# ---- Winter
def snowman(job):
    """A snowman with a job at the airport. 0 waves you in, 1 waits for a holiday, 2 has a delay."""
    b = Batch(81 + job); body = lambda r, z: b.lathe([(r * sin(pi * j / 9), z - .92 * r * cos(pi * j / 9)) for j in range(1, 10)], 16, lambda p, z=z, r=r: mix(SHADE, SNOW, min(1, max(0, (p[2] - z) / r * .7 + .65))), None, True, (True, True)); body(1.35, .95); body(1.02, 2.75); body(.76, 4.2)
    b.lathe([(.17, 0), (.1, .55), (.0, .95)], 7, ORANGE, at(.72, 0, 4.2) @ rot('Y', 88)); [b.egg((.66, e * .27, 4.42), (.1, .1, .12), 6, 4, NIGHT) for e in (-1, 1)]; [b.egg((.7 - .03 * abs(k), k * .13, 3.93 + .03 * k * k), (.06, .06, .06), 5, 3, NIGHT) for k in range(-2, 3)]; [b.egg((1. * cos(.1), 0, 2.45 + .42 * k), (.1, .1, .1), 6, 4, NIGHT) for k in range(3)]
    b.torus(.72, .2, 16, 6, [(CORAL, YELLOW, '3f86c4')[job], CREAM] * 4, at(0, 0, 3.58)); b.box((.62, .42, 3.05), (.16, .34, 1.), (CORAL, YELLOW, '3f86c4')[job], rot('X', 8), .05)
    if job == 0:                                                                             # headphones and two orange bats
        b.torus(.8, .1, 14, 5, NIGHT, at(0, 0, 4.3) @ rot('Y', 90)); [b.lathe([(.32, -.12), (.32, .12)], 10, YELLOW, at(0, e * .82, 4.3) @ rot('X', 90)) for e in (-1, 1)]; b.lathe([(1.08, 2.15), (1.12, 2.5), (1.04, 3.15)], 16, YELLOW, None, True, (False, False))
        for e, P in ((1, [(0, .9, 3.), (.2, 1.9, 3.7), (.2, 2.1, 4.9)]), (-1, [(0, -.9, 3.), (.3, -2., 3.4), (.3, -2.9, 4.1)])): b.tube(P, .1, 6, '7a4a30'); q = V(P[2]); d_ = (q - V(P[1])).normalized(); b.tube([q - d_ * .2, q + d_ * .25], .1, 6, NIGHT); b.tube([q + d_ * .25, q + d_ * 1.6], [.2, .24], 8, ORANGE)
    else:
        [b.tube([(0, e * .9, 3.), (.5, e * 1.7, 2.6), (.7, e * 1.9, 1.7)], .1, 6, '7a4a30') for e in (-1, 1)]; bag(b, 1.5, .7, 1.1, LEATHER[job], at(.8, 2., .0) @ rot('Z', 90))
        if job == 1: b.lathe([(1.15, 4.75), (1.1, 4.85), (.55, 4.9), (.5, 5.35), (.2, 5.45)], 14, ['ffd98a', 'ffd98a', CORAL, 'ffd98a']); [b.lathe([(.24, 0), (.24, .08)], 9, NIGHT, at(.72, e * .28, 4.42) @ rot('Y', 90), False) for e in (-1, 1)]
        else: b.lathe([(.7, 4.75), (.74, 4.95), (.5, 5.4), (.1, 5.7)], 12, ['3f86c4', CREAM, '3f86c4']); b.egg((0, 0, 5.8), (.22, .22, .22), 7, 4, CREAM)
    drift(b, 0, 0, -.2, 2., 2., .55, 12, 4, foot=1.2); return dict(paint=b)


def plough():
    """The runway's snow plough. It's the baggage tug, it only got a shovel."""
    P = air.tug(); b = P['paint']; q = [(2.3 + .55 * (t * 2 - 1) ** 2, t) for t in np.linspace(0, 1, 6)]
    for i in range(6):
        y0, y1 = -2.4 + .8 * i, -1.6 + .8 * i
        for (x0, t0), (x1, t1) in zip(q, q[1:]): F = [(x0, y0, 1.7 * t0), (x0, y1, 1.7 * t0), (x1, y1, 1.7 * t1), (x1, y0, 1.7 * t1)]; b.add([(x + .06, y, z) for x, y, z in F], [[0, 1, 2, 3]], ORANGE if i % 2 else CREAM, False, None, .02, (x0 - 3, (y0 + y1) / 2, .8)); b.add(F, [[0, 1, 2, 3]], NIGHT, False, None, .02, (x0 + 3, (y0 + y1) / 2, .8))
    b.box((1.8, 0, .8), (.8, .5, .3), NIGHT, None, .05); drift(b, 3.8, 0, -.1, 1.6, 2.4, 1.1, 12, 5); return P


def snow_gun():
    """Somebody left it on in May. That's why the runway looks like this."""
    b, l = Batch(85), Batch(86)
    for a in (90, 210, 330): b.tube([(0, 0, 5.4), (4.4 * cos(radians(a)), 4.4 * sin(radians(a)), 0)], .42, 8, STEEL); drift(b, 4.4 * cos(radians(a)), 4.4 * sin(radians(a)), -.2, 1.5, 1.5, .8, 10, 4)
    T = at(0, 0, 7.6) @ rot('Y', 62); b.lathe([(2., -4.4), (2.9, -3.9), (3.3, -2), (3.3, 1), (3.9, 4.6), (4.2, 5.2), (3.8, 5.2), (3., 3.)], 20, [NIGHT, YELLOW, YELLOW, YELLOW, NIGHT, NIGHT, NIGHT], T, True, (True, True)); [b.lathe([(3.36, z), (3.6, z + .1), (3.6, z + .6), (3.36, z + .7)], 20, TEAL, T, False, (False, False)) for z in (-1.8, .4)]
    for k in range(14): a = tau * k / 14; b.lathe([(.28, 0), (.28, .5), (.14, .8)], 7, CREAM, T @ at(4. * cos(a), 4. * sin(a), 5.1), False)
    b.box((0, 0, 0), (.5, .5, 5.8), STEEL, T @ at(0, 0, 3.2) @ rot('X', 90), .05); sign(b, '', 9.4, 3.6, 4.2, 2.6, CORAL, CREAM, lines=['MAKES SNOW', 'LEFT ON SINCE MAY'], depth=.3, both=False); l.egg((-1.6, 0, 11.2), (.5, .5, .5), 8, 5, 'ff5a45')
    r = np.random.default_rng(5)
    for k in range(26): t = r.uniform(.8, 7.); s_ = t * .9; p = T @ V((r.normal(0, s_ * .5), r.normal(0, s_ * .5), 5.5 + t * 3.2)); q = .28 + .10 * t; b.egg(p, (q, q, q * .9), 7, 5, SNOW)
    return dict(paint=b, lamp=l)


def ski_rack():
    b = Batch(87); [b.tube([(0, y, 0), (0, y, 2.2)], .12, 6, 'a8663a') for y in (-3, 3)]; b.tube([(0, -3.3, 2.), (0, 3.3, 2.)], .12, 6, 'a8663a')
    for k in range(8): y = -2.7 + .75 * k; c = (CORAL, TEAL, YELLOW, '3f86c4')[k // 2 % 4]; T = at(.25, y, 0) @ rot('Y', -7); b.box((0, 0, 1.8), (.09, .34, 3.6), c, T, .03); b.box((0, 0, 2.5), (.11, .35, .4), CREAM, T, .01); b.tube([(0, 0, 3.55), (.12, 0, 3.8), (.36, 0, 3.98)], .12, 5, c, T)
    sign(b, '', 6.6, 1.5, 0, 3.9, TEAL, CREAM, lines=['CABIN BAGGAGE'], depth=.2); drift(b, 0, 0, -.2, 2.4, 4.4, .6, 14, 4, foot=1.4); return dict(paint=b)


def snow_heap(i):
    b = Batch(88 + i)
    for x, y, rx, ry, rz in (((0, 0, 4.4, 3.2, 1.6), (3., 1.2, 3., 2.4, 1.1), (-2.6, -1.4, 3., 2.6, 1.2)), ((0, 0, 3., 6.4, 1.5), (.6, 4.6, 2.4, 3.4, 1.1)), ((0, 0, 2.6, 2.6, 1.3), (1.6, .9, 2., 1.8, .8)))[i]: drift(b, x, y, -.25, rx, ry, rz, 14, 5, foot=1.6)
    return dict(paint=b)


def snowed_jet(livery):
    """A parked plane that has been waiting for the weather."""
    P = air.jet(livery); b = P['paint']; drift(b, 0, 0, 8.3, 17, 2.3, 1.15, 26, 6)
    for e in (-1, 1): b.slab([(4.3, e * 3.), (-5.6, e * 20.6), (-9.6, e * 20.6), (-4.4, e * 3.)][::-e], 4.66, 5.05, SNOW, None, SHADE); b.slab([(-17.3, e * .4), (-21.6, e * 7.2), (-23.1, e * 7.2), (-21.7, e * .4)][::-e], 6.95, 7.3, SNOW, None, SHADE); drift(b, .5, e * 5.6, 4.95, 3., 2.6, .6, 12, 4); drift(b, -4.6, e * 15.5, 4.95, 2.2, 3.4, .5, 12, 4)
    drift(b, -21.6, 0, 16.95, 2.1, .5, .5, 9, 3); [drift(b, x, y, -.15, 2.2, 2.2, .8, 10, 4) for x, y in ((13, 0), (-3, 3), (-3, -3))]; return P


def lift_pylon():
    """A chairlift that comes down from the mountains to the end of the runway."""
    b = Batch(91); b.tube([(0, 0, -1), (0, 0, 15)], [.8, .5], 10, STEEL); b.box((0, 0, 15.2), (1., 9., .7), CORAL, None, .12); [b.box((0, e * 4.2, 14.9), (3.6, .5, .5), NIGHT, None, .08) for e in (-1, 1)]; [b.lathe([(.4, -.2), (.4, .2)], 9, YELLOW, at(x, e * 4.2, 15.2) @ rot('X', 90), False) for e in (-1, 1) for x in (-1.3, 0, 1.3)]; drift(b, 0, 0, 15.5, .6, 4.2, .4, 12, 4); drift(b, 0, 0, -.2, 2.4, 2.4, .8, 12, 4); return dict(paint=b)


def chair(k):
    b = Batch(92 + k); c = (CORAL, TEAL, YELLOW)[k]; b.tube([(0, 0, 0), (0, .5, -.6), (0, .5, -3.4), (0, 0, -4.)], .1, 6, NIGHT); b.box((.1, 0, -5.1), (.2, 3.2, 1.4), c, rot('Y', -8), .1); b.box((.6, 0, -5.7), (1.1, 3.2, .2), c, None, .08); [b.tube([(-.05, y, -4.3), (1.1, y, -4.6), (1.2, y, -5.7)], .08, 5, NIGHT) for y in (-1.6, 1.6)]
    if k == 0: b.egg((.6, .5, -5.05), (.5, .5, .5), 10, 6, SNOW); b.egg((.6, .5, -4.35), (.35, .35, .34), 9, 6, SNOW); b.lathe([(.08, 0), (0, .4)], 6, ORANGE, at(.92, .5, -4.35) @ rot('Y', 90))
    drift(b, .6, -.8 if k == 0 else 0, -5.62, .5, .7 if k == 0 else 1.4, .25, 8, 3); return dict(paint=b)
