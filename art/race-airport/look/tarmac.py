"""Everything painted onto the race's road: tiles in the check-in hall, tarmac, belts, jumps, the shop's floor, the jet bridge's carpet and the snowy runway.

All of it is a skin without collision. It reads its places from source/route.py, so it follows whenever the route changes."""
from functools import lru_cache
from course import *
YEL, WHITE, SLATE = 'ffcb35', 'f6f1ea', '2a2f3c'; r_ = lambda a: fast(a)[3]; COLD = R.J[2]; RUN = R.J[3]
soft = lambda a, b, x: min(max((x - a) / (b - a), 0), 1) ** 2 * (3 - 2 * min(max((x - a) / (b - a), 0), 1))
free_way = [(p - 21, p + g[4] + 1) for p, g in zip(R.J, R.jumps)]                             # kicks and gaps have their own paint
BELTS = [(b0 - 2., b1 + 2.) for _, b0, b1, *_ in R.belts]; HUMPS = [p for p, _ in R.crests] + [p for p, _ in R.flaps]


def tone(a, w):
    """The colour of the bare road. Lilac tarmac that gets darker and colder on the way to the runway, with snow blown in from the sides."""
    x, y, t, r, _ = fast(a); x, y = x - sin(t) * w, y + cos(t) * w; e = abs(w) - r - .35; n = noise3((x, y, 0), .16) - .5; f = noise3((x, y, 7), .55) - .5
    if a < 77 and e < 0: k = (int((a + 90) // 3) + int((w + 60) // 3)) % 2; c = mix('f4e4da', 'e2ccc9', .5 + n) if k else mix('b4e2cf', '98d3c0', .5 + n)
    else:
        cold = soft(COLD, RUN, a); c = mix(mix('b1a5b4', 'a094a6', .5 + 1.4 * n), mix('8b86a0', '7a7692', .5 + 1.4 * n), cold); c = mix(c, '8a7f90', .35 * soft(1.6, .3, min(abs(w - 1.7), abs(w + 1.7)) + f))
        if 690 < a < 800: c = mix(c, '6d6a7f', .75)
    if e > -.4:                                                                              # beside the kerb: gravel that turns into the ground around it
        c = mix(mix('d3bba9', 'c6ab9f', .5 + 1.5 * f), tint(x, y), soft(1.5, 6.5, e + 3 * n))
        if e > 5 and a < COLD: c = mix(c, 'cbb1a4', .6 * soft(5, 8, e) * soft(1., .4, abs(((a - abs(w)) / 5.) % 2 - 1)))
    if a > COLD + 30: s = soft(COLD + 30, RUN - 60, a); d = (r - abs(w)) + 5.5 * n + 1.6 * f; c = mix(c, mix('eceafa', 'fbf8fc', .5 + f), s * soft(3.1, .3, d) if e < 0 else s * .9)
    return c


def chevrons(c, a, w0, w1, col, up, way=1, wide=4., thick=1.4, tip=2.2):
    """A row of arrowheads across the road, pointing along it."""
    n = max(1, round((w1 - w0) / wide)); k = (w1 - w0) / n
    for i in range(n):
        m = w0 + k * (i + .5)
        for e in (-1, 1): c.lay([(a + way * tip, m), (a, m + e * k / 2), (a - way * thick, m + e * k / 2), (a + way * (tip - thick), m)], col, None, up)


def turn_in(c, i, l, col, wide=5.2, thick=1.3, tip=2.4):
    """An arrowhead on the main road that points along shortcut i, l metres into it, where its floor is still under the road."""
    at = lambda l_, u: (lambda a, right, _: (float(a), -float(right)))(*R.beside(i, l_, u))    # paint is laid in metres to the left
    for e in (-1, 1): c.lay([at(l + tip, 0), at(l, e * wide / 2), at(l - thick, e * wide / 2), at(l + tip - thick, 0)], col, None, .012)


def kerbs(c, a0, a1):
    n = int(ceil((a1 - a0) / 2.6)); k = (a1 - a0) / n
    for i in range(n):
        a, b = a0 + i * k, a0 + i * k + k; m = (a + b) / 2; cold = m > RUN
        for e in (-1, 1):
            if on_cut(m, e * r_(m), -.4): continue
            c.lay([(a, e * (r_(a) - 1.2)), (b, e * (r_(b) - 1.2)), (b, e * (r_(b) + .35)), (a, e * (r_(a) + .35))], (CORAL if cold else ORANGE) if i % 2 else (WHITE if cold else CREAM))


def belt(c, g, name, b0, b1, u0, u1, v):
    """Rubber slats between steel rails. Yellow studs: it carries you. Red studs: it runs against you. The arrows that run along are the game's own."""
    w0, w1 = -u1, -u0; n = int(round((b1 - b0) / 2.)); k = (b1 - b0) / n; trim = YEL if v > 0 else 'e8452f'
    for j in range(n):
        a = b0 + j * k; t = .5 + .5 * sin(j * 2.4); g.band(a + .07, a + k - .07, w0 + .45, w1 - .45, mix('3a3e4e', '4b5064', t), .01, k)
        for lo, hi in ((w0, w0 + .45), (w1 - .45, w1)): c.band(a, a + k, lo, hi, trim if j % 2 else SLATE, .02, k)
    g.band(b0, b1, w0 + .45, w1 - .45, '272b37', 0., k)
    for a, d in ((b0, 1), (b1, -1)):
        m = int(round((w1 - w0) / 1.)); q = (w1 - w0) / m
        for i in range(m): lo, hi = sorted((a - d * 1.3, a + d * .1)); c.band(lo, hi, w0 + i * q, w0 + i * q + q, trim if i % 2 else SLATE, .025, 2)


def tiles(c, a0, a1, size, half, one, two, up=-.02):
    """Polished floor: every other tile in the second colour, cut off at the edges."""
    for i in range(int(round((a1 - a0) / size))):
        a, b = a0 + i * size, a0 + i * size + size; h = min(half(a), half(b))
        for j in range(-int(h // size) - 1, int(h // size) + 1):
            lo, hi = max(j * size, -h), min(j * size + size, h)
            if hi > lo: c.lay([(a, lo), (b, lo), (b, hi), (a, hi)], mix(two if (i + j) % 2 else one, 'cfa9a4', .16 * noise3((a, lo, 1), .21)), None, up)


def flap(c, p, side):
    """The baggage sorter lifts this half of the road: a steel plate with arrows up to its top."""
    w0, w1 = sorted((-side * 1.2, -side * 10.6)); c.band(p - 9.5, p, w0, w1, 'f7923f', .005); c.band(p, p + 9.5, w0, w1, 'c96a35', .005)
    for a in (p - 8., p - 4.6): chevrons(c, a, w0 + .7, w1 - .7, CREAM, .015, 1, 4.2, 1.3, 2.1)
    c.band(p - .45, p + .45, w0, w1, YEL, .02)
    for a in np.arange(p - 9.5, p + 9.4, 1.9): [c.lay([(a, lo), (a + .95, lo), (a + 1.9, hi), (a + .95, hi)], SLATE, None, .015) for lo, hi in ((w0, w0 + .6), (w1 - .6, w1))]
    for m in (w0 + 1.4, w1 - 1.4): [c.lay([(a + q[0], m + q[1]) for q in disc(.22, 6)], '7a4526', None, .02) for a in (p - 9., p + 1.2, p + 8.9)]


def checks(c, a, one, two, rows=3, size=1.):
    w = r_(a) - 1.2; n = int(round(2 * w / size)); k = 2 * w / n
    for i in range(n): [c.lay([(a + j * size, -w + i * k), (a + j * size + size, -w + i * k), (a + j * size + size, -w + i * k + k), (a + j * size, -w + i * k + k)], one if (i + j) % 2 else two, None, .012) for j in range(rows)]


def grid_place(c, a, w, i):
    """Where a car waits for the start: a bay like the ones on the apron."""
    for lo, hi, p, q in ((a - 2.6, a + 2.5, w - 1.75, w - 1.55), (a - 2.6, a + 2.5, w + 1.55, w + 1.75), (a + 2.3, a + 2.5, w - 1.75, w + 1.75)): c.band(lo, hi, p, q, 'e0503f', .012, 9)
    c.write(str(i), a - 3.6, w, 1.4, 1.2, 'e0503f', .012)


def stretch(k, a0, a1):
    """A piece of open road, in lengths of about 250 m, so the game can leave out what's behind you."""
    parts = max(1, round((a1 - a0) / 250)); rows = ceil(a1 - a0); ds = (a1 - a0) / rows; out = []; r = np.random.default_rng(k)
    for part in range(parts):
        i0, i1 = rows * part // parts, rows * (part + 1) // parts; b0, b1 = a0 + i0 * ds, a0 + i1 * ds; far = max(float(R.width(a)) for a in np.arange(b0, b1 + 1, 2.)) + .5
        S = Strip(road_point, b0, b1, -ceil(far), ceil(far), ds); base = Skin(S, 0.); c = Skin(S); g = Skin(S, .03); paint = lru_cache(None)(lambda a, w: tone(a, w)); near = lambda a, w: paint(round(a, 3), round(w, 3)); edge = lambda a: fast(a)[4]
        for a in np.arange(i0, i1): p, q = a0 + a * ds, a0 + (a + 1) * ds; base.lay([(p, -edge(p)), (q, -edge(q)), (q, edge(q)), (p, edge(p))], near)
        inside = lambda a, m=0.: b0 + m <= a < b1 - m; kerbs(c, b0, b1)
        if b0 < 0: tiles(c, -60, 78, 3., lambda a: r_(a) - 1.2, 'f4e4da', '9fdcc6')
        for a in np.arange(ceil(b0 / 6) * 6, b1 - 3.2, 6.):                                  # the middle line
            if a < 80 or any(p - 1 < a + 1.5 < q + 1 for p, q in BELTS + free_way + LETTERS) or any(abs(a + 1.5 - p) < 5 for p in HUMPS): continue
            if a > RUN + 105: a % 18 == 0 and c.band(a, a + 7., -.4, .4, WHITE)
            else:
                c.band(a, a + 3.2, -.2, .2, YEL)
                if a < COLD: [c.band(a, a + 3.2, e * (r_(a) - 2.) - .1, e * (r_(a) - 2.) + .1, YEL) for e in (-1, 1) if not on_cut(a, e * r_(a))]
        for p, _ in R.crests:
            if inside(p, 3): chevrons(c, p - .6, -r_(p) + 1.8, r_(p) - 1.8, YEL, .012, 1, 3.1, 1.1, 1.7)
        for p, side in R.flaps:
            if inside(p): flap(c, p, side)
        for name, p, q, u0, u1, v in R.belts:
            if inside((p + q) / 2): belt(c, g, name, p, q, u0, u1, v)
        for i, p in enumerate((-3, -10, -17, -24)):
            if inside(p): [grid_place(c, p, -u, 2 * i + j + 1) for j, u in enumerate((-3.5, 3.5))]
        for word, a, w, wide, high, col in WORDS:
            if inside(a): c.write(word, a, w, wide, high, col)
        for l in TURN_IN:
            if inside(float(R.beside(1, l)[0])): turn_in(c, 1, l, YEL)
        if inside(0): checks(c, -.5, NIGHT, CREAM, 3)
        if inside(R.CALL): checks(c, R.CALL, 'e0332f', WHITE, 2)
        if inside(R.LAST): checks(c, R.LAST, 'e0332f', WHITE, 2)
        if inside(R.L): checks(c, R.L, NIGHT, WHITE, 4)
        if inside(RUN + 118): [c.band(RUN + 112, RUN + 124, -10.6 + 2.45 * i, -9.4 + 2.45 * i, WHITE) for i in range(9)]      # the runway begins
        for a in np.arange(RUN + 170, R.L - 20, 60.):
            if inside(a, 12): [c.band(a, a + 9, e * 6.2 - .6, e * 6.2 + .6, WHITE) for e in (-1, 1)]
        for _ in range(int((b1 - b0) / 16)):                                                 # rubber, mostly where people brake too late
            a = r.uniform(b0 + 1, b1 - 20); w = r.normal(0, 3.4); l = r.uniform(7, 18); bend = r.normal(0, 1.1)
            if a < 80 or abs(w) > 6.5 or any(p < a + l and a < q for p, q in BELTS + free_way): continue
            for e in (-1.05, 1.05):
                f = lambda s, e=e: w + e + bend * ((s - a) / l) ** 2; c.band(a, a + l, lambda s: f(s) - .16, lambda s: f(s) + .16, '6f6778' if a < COLD else '5c5872', .006, 2.5)
        out.append(('Packed sand • road %02d%s' % (k, 'abcdefgh'[part]), [(base, 'floor'), (c, 'floor'), (g, 'rubber')]))
    return out


WORDS = [('DUTY FREE', 90, 0, 15, 4.4, 'e0503f'), ('NO LIQUIDS', R.J[0] - 34, 0, 15, 4., YEL), ('OVERSIZE', R.J[1] - 32, 0, 15, 4.4, YEL), ('BAGGAGE', R.J[1] - 26, 0, 15, 3.6, YEL), ('THIS WAY', 964, 5.4, 8, 2.4, YEL), ('OR SHORTER', 964, -5.4, 8, 1.9, CREAM), ('WRONG', 1172, 0, 11, 4.2, 'e8452f'), ('WAY', 1178, 0, 8, 4.2, 'e8452f'), ('STAFF', 1311, 0, 11, 4.2, YEL), ('SORRY', R.J[2] - 30, 0, 11, 4.2, YEL),
         ('DOWN', R.J[3] - 32, 0, 11, 4.4, YEL), ('2', RUN + 136, 0, 7, 11, WHITE), ('ALSO 2', RUN + 152, 0, 17, 5.5, WHITE), ('RUN', R.CALL + 9, 0, 12, 6.5, YEL), ('NO PARKING', R.CALL + 60, 0, 17, 4.2, YEL), ('FASTER', R.PLANE + 70, 0, 16, 5., YEL), ('MAYBE NEXT YEAR', R.L - 40, 0, 18, 3.2, WHITE)]

LETTERS = [(a - h / 2 - 1.5, a + h / 2 + 1.5) for _, a, w, _, h, _ in WORDS]
TURN_IN = (4., 11., 18.)                                                                 # the way into the Jet Bridge, whose floor no longer lies on the road
LETTERS += [(float(R.beside(1, TURN_IN[0])[0]) - 4., float(R.beside(1, TURN_IN[-1])[0]) + 4.)]    # no middle line through the arrows


def kick(i):
    """A jump: orange ramp with arrows that get closer together, striped at the lip, with grassy or snowy wings."""
    p = R.J[i]; S = Strip(kick_point(i), p - 20, p, -27, 27, .5, 1.); base = Skin(S, 0.); c = Skin(S); cold = i > 2; one, two = ('4f8fd6', '3f7ac4') if cold else ('ff9447', 'f78235')
    base.band(p - 20, p, -14, 14, lambda a, w: mix(one, two, .5 + .5 * sin(a * 1.2)), 0, 1.)
    for e in (-1, 1):
        lo, hi = sorted((e * 14, e * 27)); base.band(p - 20, p, lo, hi, lambda a, w: tint(*(float(v) for v in kick_point(i)(a, w)[:2])), 0, 1.)
        for k in range(10): lo, hi = sorted((e * 14, e * 15.4)); c.band(p - 20 + 2 * k, p - 18 + 2 * k, lo, hi, CORAL if k % 2 else CREAM, 0, 2.)
    for a in (p - 16.5, p - 11.5, p - 7.2): chevrons(c, a, -12, 12, CREAM, 0, 1, 8., 1.9, 3.2)
    for k in range(14): c.band(p - 1.7, p, -14 + 2 * k, -12 + 2 * k, YEL if k % 2 else SLATE, .005, 2)
    return 'Kick %d • deck' % (i + 1), [(base, 'floor'), (c, 'floor')]


def shop_floor(i):
    """Shortcut 1: polished tiles with a red runner. Shortcut 2: a carpet that was beige once."""
    d = float(R.cutlen(i)); h = lambda l: float(R.shortcut_width(i, l)); S = Strip(cut_point(i), 0, d, -12, 12, d / ceil(d), 1.); base = Skin(S, 0.); c = Skin(S, .03); n = ceil(d); k = d / n

    def tile(l, w):
        x, y = (float(v) for v in S.point(np.array(l), np.array(w))[:2]); q = noise3((x, y, 3), .3) - .5
        if i: return mix(mix('d98a6a', 'cf7d62', .5 + q), 'e6a27c', .5 * (int(l // 1.5) % 2))
        return mix('7fd6c6', '63c2b4', .5 + q) if (int(l // 3) + int((w + 30) // 3)) % 2 else mix('fdf0e0', 'efdccd', .5 + q)
    for m in range(n): a, b = m * k, m * k + k; base.lay([(a, -h(a)), (b, -h(b)), (b, h(b)), (a, h(a))], tile)
    if i == 0: tiles(c, 0, d, d / round(d / 3), lambda l: h(l) - .9, 'fdf0e0', '74d0c0', -.01)
    m = int(round(d / 2.6))
    for q in range(m):
        a, b = d * q / m, d * (q + 1) / m
        for e in (-1, 1): c.lay([(a, e * (h(a) - .9)), (b, e * (h(b) - .9)), (b, e * h(b)), (a, e * h(a))], (ORANGE if q % 2 else CREAM) if i == 0 else (TEAL if q % 2 else CREAM))
    if i == 0: c.band(30, d - 30, -2.1, 2.1, 'e0503f'); [c.band(30, d - 30, e * 2.1 - .16, e * 2.1 + .16, YEL, .005) for e in (-1, 1)]; words_ = [('SOLD OUT', 38), ('STILL SOLD OUT', d / 2 + 6), ('THANK YOU', d - 40)]
    else: [c.band(24, d - 24, e * 4.6 - .3, e * 4.6 + .3, YEL, .005) for e in (-1, 1)]; words_ = [('STAFF ONLY', 44), ('NO RUNNING', d / 2), ('DRIVING IS FINE', d / 2 + 9)]
    for a in np.arange(20, d - 16, 14.):
        if all(not -4 < a - q < 7 for _, q in words_): chevrons(c, a, -2.6, 2.6, CREAM, .008, 1, 5.2, 1.3, 2.4)
    for word, a in words_: c.write(word, a, 0, 9.5 if i else 3.8, 2.4 if i else 1.4, CREAM, .008)
    return ('Duty Free • boardwalk', 'Jet Bridge • boardwalk')[i], [(base, 'floor'), (c, 'floor')]


def everything():
    """[(name, layers)] for the whole road, in place of the plain race's."""
    out = []
    for k, (a0, a1) in enumerate(R.sand): out += stretch(k, float(a0), float(a1))
    return out + [kick(i) for i in range(4)] + [shop_floor(i) for i in range(2)]
