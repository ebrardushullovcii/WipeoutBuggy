"""Every piece of the Slushie Machine. build() fills PARTS with name: (object, bone).

The tower stands on a pair of linked squares: 8 x 8 m each, middles 18 m apart along X. Riptide keeps the square at -X, Brain Freeze the one at +X,
and the cup stands on the machine between them, over the way through.
"""
import os

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/kit.py', encoding='utf8').read())
towers = _load('slushie_towers', HERE + '/towers.py')

LEFT, RIGHT = V((-9, 0, 0)), V((9, 0, 0))
TILT = V((-9, 0, 13.222))                                               # Riptide's axle
MUZZLE = TILT + F * 6.35
CUP, RIM = 8.95, 20.4                                                   # the cup from its foot to its lid
wide = lambda z: 3.45 + (z - CUP) * .14                                 # how wide it is there
LEVER, LEVER_TURN, LEVER_LONG = V((2.9, -3.8, 8.42)), 9, 2.3            # what he has to hold down
KNOB = LEVER + V((0, -cos(radians(LEVER_TURN)), sin(radians(LEVER_TURN)))) * LEVER_LONG
BEAK = V((9, -2.76, 12.05))
TAP = V((0, -4.25, 5.62))
NECK = V((9, 0, 9.9))


def basis(along, flat):
    """Axes of a mitten: Z runs along the fingers, Y out of the back of the hand."""
    w = V(along).normalized()
    f = V(flat)
    f = (f - w * f.dot(w)).normalized()
    return Matrix((f.cross(w), f, w)).transposed()


# ---- his arms at rest. L is his left, on the outside
SHOULDER = {'L': V((12.35, -.25, 9.80)), 'R': V((5.65, -.25, 9.80))}
ALONG = {'L': V((-.95, -.20, .05)), 'R': V((-.45, -.80, -.34))}
FLAT = {'L': V((.1, -1, .15)), 'R': V((-.10, -.20, 1))}
UPPER, LOWER = 3.30, 3.45
HAND = {'L': V((9.05, -5.70, 9.95)), 'R': KNOB - ALONG['R'].normalized() * .85 + V((0, 0, .42))}      # wrists
POLE = {'L': V((14.5, -4, 7.0)), 'R': V((3.0, -1.5, 12.5))}


# ---------------------------------------------------------------- the crazy straw

def straw_points():
    """Out of the cup, one loop above it, one loop above him, and down to his beak."""
    loop = lambda c, r, a, b, n, y0, y1: [(c[0] + r * cos(radians(a + (b - a) * k / n)), y0 + (y1 - y0) * k / n, c[1] + r * sin(radians(a + (b - a) * k / n))) for k in range(n + 1)]
    return ([(0, 0, 21.4), (0, 0, 23.4), (0, 0, 25.1), (.45, 0, 26.05), (1.5, 0, 26.35)] + loop((3.0, 28.3), 2.0, -90, 270, 12, -.1, -1.5) + [(5.0, -1.8, 26.2), (7.0, -2.3, 25.5), (8.5, -2.8, 24.0)]
            + loop((7.1, 21.8), 1.65, 0, -450, 14, -3.2, -4.9) + [(5.75, -4.9, 19.3), (5.35, -4.7, 17.0), (5.4, -4.9, 14.4), (5.75, -5.4, 12.2), (6.6, -5.9, 10.6), (7.8, -6.05, 9.95), (8.7, -5.75, 10.55), (9, -5.05, 11.5), (9, -4.25, 12.0), (9, -3.75, 12.08)])


STRAW = catmull(straw_points(), 6)
_run = [0]
for _a, _b in zip(STRAW, STRAW[1:]): _run.append(_run[-1] + (_b - _a).length)
STRAW_LONG = _run[-1]


def on_straw(s):
    """Point and direction, s metres from the cup."""
    s = max(0, min(STRAW_LONG - 1e-4, s))
    i = max(k for k in range(len(_run)) if _run[k] <= s)
    i = min(i, len(STRAW) - 2)
    return STRAW[i].lerp(STRAW[i + 1], (s - _run[i]) / (_run[i + 1] - _run[i])), (STRAW[min(i + 2, len(STRAW) - 1)] - STRAW[max(i - 1, 0)]).normalized()


def straw():
    n = int(STRAW_LONG / .34)
    pts, rows = [on_straw(STRAW_LONG * k / n)[0] for k in range(n + 1)], []
    for k, p in enumerate(pts):                                         # every ring is turned a bit further, so the stripes wind round it
        w = (pts[min(n, k + 1)] - pts[max(0, k - 1)]).normalized()
        u, v = frame(w)[:2] if k == 0 else (v.cross(w), w.cross(u).normalized())
        u = v.cross(w)
        rows.append([p + .36 * (u * cos(a) + v * sin(a)) for a in [tau * i / 12 + k * .30 for i in range(12)]])
    join(rows, white, 12, colors=lambda i, j: red if i % 6 < 3 else white)
    p, d = on_straw(STRAW_LONG)
    ring(p - d * .02, d, .33, .07, white, 14, 6)
    part('SL_Straw', 'root')
    for k in (1, 2, 3):                                                 # what he drinks. They run along the straw
        FLOW[:] = 1, .5
        ball((0, 0, 0), (.56, .56, .98), SLUSH, 14, 8)
        for z in (-.88, .88): ring((0, 0, z), Z, .37, .07, frost, 14, 5)
        ball((-.33, -.36, .22), (.09, .09, .26), glint, 8, 5)
        part('SL_Gulp_%d' % k, 'gulp_%d' % k)


# ---------------------------------------------------------------- the cup

def cup():
    n = 72
    zs = [CUP, CUP + .12, 10.05, 10.12, 12.02, 12.1, 14.0, 16.0, 17.9, 18.0, 19.2, RIM]
    rows = [[V(((wide(z) - (.12 if k == 0 else 0)) * cos(tau * (i + .5) / n), (wide(z) - (.12 if k == 0 else 0)) * sin(tau * (i + .5) / n), z)) for i in range(n)] for k, z in enumerate(zs)]
    stripes = lambda i: red if (i // 3) % 2 else white
    join(rows, cup_, n, colors=lambda i, j: stripes(i) if j in (0, 1, 9, 10) else navy if j in (2, 4, 8) else flavor_ if j == 3 else cup_, rep=4)
    # the ribbon has its words four times, all the way round
    k0 = len(G.vs)
    m = 64
    for z in (10.10, 12.04): G.vs.extend([V(((wide(z) + .05) * cos(tau * i / m - pi / 4 - pi / 2), (wide(z) + .05) * sin(tau * i / m - pi / 4 - pi / 2), z)) for i in range(m)])
    for i in range(m):
        a, b = (i % 16) / 16, (i % 16 + 1) / 16
        face([k0 + i, k0 + (i + 1) % m, k0 + m + (i + 1) % m, k0 + m + i], flavor_, [(a, 0), (b, 0), (b, 1), (a, 1)])
    for z in (10.05, 12.08): ring((0, 0, z), Z, wide(z) + .02, .10, white, 72, 6)
    part('SL_Cup', 'root')
    middle = 15.0
    for turn in (-pi / 2, pi / 2):
        def around(x, z, out, turn=turn):
            r, a = wide(middle + z) - .12 + out, turn + x / wide(middle)
            return r * cos(a), r * sin(a), middle + z
        letters('SLUSHIE', 3.5, .55, (red, navy), around, 8.5)
    part('SL_Letters', 'root')
    # slush that came over the edge
    R, FLOW[:] = random.Random(8), (1.2, 1)
    count = 25
    for k in range(count):
        a = tau * (k + R.uniform(-.22, .22)) / count
        long = R.uniform(.7, 1.5) if k % 3 else R.uniform(1.9, 3.1)
        if abs(sin(a)) > .5: long = min(long, 2.5)                      # keeps off the word
        w = R.uniform(.52, .70) * (1 if long < 2 else .92)
        d = polar(a)
        at = lambda z, out: d * (wide(z) + out) + Z * z
        pts = [at(RIM - .16, -.12), at(RIM - .3, .06), at(RIM - .2 - long * .35, .06), at(RIM - .2 - long * .7, .03), at(RIM - .2 - long * .92, .10), at(RIM - .2 - long - w * .30, .10), at(RIM - .2 - long - w * .58, .08)]
        pipe(catmull(pts, 3), smooth1([w * 1.25, w * 1.2, w * .85, w * .72, w * .88, w * .70, w * .16], 3), SLUSH, 8, up=d, flat=.55)
        for q, s in ((.62, .16), (.84, .11)): ball(at(RIM - .2 - long * q, .42 * w + .06) + Z.cross(d) * w * .28, (.06, .06, s), glint, 5, 3, (Z.cross(d), d, Z))
    part('SL_Drips', 'root')


def lid():
    top = lambda t: (RIM + .25 + 4.75 * sin(t), 5.12 * cos(t))
    lat((0, 0, 0), Z, [(RIM - .12, 5.10), (RIM - .16, 5.42), (RIM + .10, 5.50), (RIM + .34, 5.40), (RIM + .36, 5.02), (RIM + .10, 4.9)], white, 72, False)
    ring((0, 0, RIM + .06), Z, 5.50, .09, red, 72, 6)
    z, r = top(radians(79))
    ring((0, 0, z), Z, r, .14, white, 28, 8)
    # two streaks of light, painted on the plastic
    for a0, w, lo, hi in ((-128, 9, 14, 58), (-113, 3.2, 20, 50), (48, 6, 16, 44)):
        rows = [[V((r * 1.006 * cos(a), r * 1.006 * sin(a), z)) for a in [radians(a0 + w * (k / 4 - .5) / max(.3, cos(t)) * .8 * min(1, 2.2 * sin(pi * (j + .25) / 10.5) ** .5)) for k in range(5)]] for j, t in [(j, radians(lo + (hi - lo) * j / 10)) for j in range(11)] for z, r in [top(t)]]
        join(rows, glint, 5, cap=False, wrap=False)
    part('SL_Lid', 'root')
    ts = [radians(79 * k / 9) for k in range(10)]
    join([[V((r * cos(tau * i / 40), r * sin(tau * i / 40), z)) for i in range(40)] for z, r in [top(t) for t in ts]], GLASS, 40, cap=False)
    part('SL_Dome', 'root')
    # the peak, turned like soft ice. It sinks when the machine runs
    turns, n = 3.0, 90
    pts, rs = [], []
    for k in range(n + 1):
        t = k / n
        a = tau * turns * t
        r = 3.75 * (1 - t) ** 1.05 + .16
        pts.append(V((r * cos(a), r * sin(a), RIM + .25 + 3.95 * t ** .9)))
        rs.append((.98 * (1 - t) ** .72 + .24) * min(1, .08 + k / 9) ** .6)
    FLOW[:] = 1, 16
    pipe(pts, rs, SLUSH, 14)
    FLOW[:] = 1, 1
    spun([(RIM + .2, 3.7), (RIM + 1.9, 2.1), (RIM + 3.9, .5)], 28, 3, 2.5, .3)
    ball((0, 0, RIM - .1), (4.95, 4.95, .9), SLUSH, 40, 6)
    R = random.Random(3)
    for k in range(26):                                                 # crushed ice
        t = R.uniform(.02, .72)
        i = int(t * n)
        d = (V((pts[i].x, pts[i].y, 0)).normalized() + Z * R.uniform(.1, 1.0)).normalized()
        cube(pts[i] + d * rs[i] * .93, R.uniform(.16, .32), R)
    part('SL_Peak', 'peak', (0, 0, RIM - .3))


def cube(p, r, R):
    q = Matrix.Rotation(R.uniform(0, 3), 3, V((R.random() + .1, R.random(), R.random())).normalized())
    box(p, (r * 2, r * 1.8, r * 1.7), R.choice((frost, snow, ice)), r * .28, (q @ X, q @ Y, q @ Z))


# ---------------------------------------------------------------- the machine under it

def machine():
    x0, x1, y = -5.45, 5.45, 3.05
    lo, hi = 5.72, 8.42
    zc, h = (lo + hi) / 2, hi - lo
    for a, b, tile in ((x0, -1.1, teal), (1.1, x1, mint)): box(((a + b) / 2, 0, zc), (b - a, 2 * y, h), tile, .12, radius=.5)
    box((0, 0, zc), (2.5, 2 * y + .22, h - .1), red, .10, radius=.3)
    for z, t, s in ((lo + .12, .34, .16), (hi - .05, .36, .20)): box((0, 0, z), (x1 - x0 + 2 * s, 2 * y + 2 * s, t), navy, .09, radius=.62)
    box((0, 0, hi - .02), (x1 - x0 + .56, 2 * y + .56, .12), gold, .04, radius=.7)
    level = lambda z, r, h_, tile, n=48: lat((0, 0, 0), Z, [(z - h_ / 2, r - .06), (z - h_ / 2 + .06, r), (z + h_ / 2 - .06, r), (z + h_ / 2, r - .06)], tile, n)
    level(8.60, 3.02, .36, navy); level(8.80, 3.62, .20, steel, 56); level(8.92, 3.55, .10, gold, 56)
    for s, words, tiles_ in ((-1, 'WATER', (white, navy)), (1, 'COLD', (white, navy))):
        for f in (-1, 1):
            c = V((s * 3.4, f * (y + .03), 7.02))
            box(c, (3.75, .16, 1.62), navy, .05)
            box(c + Y * f * .05, (3.55, .16, 1.42), cobalt if s < 0 else ice, .04)
            letters(words, .98, .24, tiles_, flat_word(c + Y * f * .11, f), 3.0)
    for f in (-1, 1):
        box((0, f * (y + .16), 7.42), (2.1, .30, .98), navy, .08, radius=.3)
        box((0, f * (y + .22), 7.42), (1.86, .30, .74), bluelamp, .06, radius=.24)
        letters('BLUE', .46, .14, (glint, navy), flat_word((0, f * (y + .36), 7.42), f), 1.42)
    # the tap
    q = V((0, -y - .12, 6.45))
    rod(q, q + F * .30, .62, steel, 24, .06); rod(q + F * .28, q + F * .42, .50, gold, 24, .04)
    pipe(catmull([q + F * .3, q + F * .85, TAP + Z * .62, TAP + Z * .12], 4), .33, steel, 16)
    ring(TAP + Z * .10, Z, .36, .10, gold, 20, 8)
    rod(TAP + Z * .16, TAP + Z * .02, .30, dark, 16)
    FLOW[:] = 1, 1
    ball(TAP - Z * .02, (.27, .27, .22), SLUSH, 12, 7); ball(TAP - Z * .26 + X * .05, (.12, .12, .17), SLUSH, 10, 6)
    # from the tap to the lever
    a = V((0, LEVER.y + .1, LEVER.z - .05))
    rod(a, LEVER + X * .46, .13, steel, 12)
    for x in (.05, 1.0, LEVER.x - .52, LEVER.x + .50): rod(V((x - .11, a.y, a.z)), V((x + .11, a.y, a.z)), .27, navy, 14, .04); beam((x, a.y, a.z - .1), (x, -y - .1, a.z - .45), (.18, .26), navy)
    # corners, rivets, braces
    for x in (x0 - .02, x1 + .02):
        for z in (6.2, 6.9, 7.6):
            for f in (-1, 1): bolt((x * .93, f * (y + .02), z), (0, f, 0), .11, steel)
    for s in (-1, 1):
        for f in (-1, 1): beam((s * 6.35, f * 2.35, 4.15), (s * 4.75, f * 2.35, lo + .05), (.34, .36), red)
    part('SL_Machine', 'root')
    # water comes in on the left, cold on the right
    for z, r, tile in ((0, .78, steel), (.16, .98, navy), (.36, .84, gold)): rod((x0 + .12 - z - .2, 0, 7.0), (x0 + .12 - z, 0, 7.0), r, tile, 28, .05)
    rod((-7.0, 0, 7.0), (x0 - .3, 0, 7.0), .62, orange, 24, .04)
    for k in range(10): d = Y * cos(tau * k / 10) + Z * sin(tau * k / 10); bolt(V((x0 - .24, 0, 7.0)) + d * .88, -X, .09, steel)
    box((6.1, 0, 7.0), (1.5, 2.9, 2.0), frost, .10, radius=.3)
    for x in (5.72, 6.1, 6.48): box((x, 0, 7.0), (.16, 3.1, 2.2), snow, .05, radius=.36)
    R = random.Random(21)
    for k in range(34):                                                 # snow on the cold half
        f = -1 if k % 2 else 1
        x = R.uniform(1.9, 5.5); s = R.uniform(.28, .62)
        ball((x, f * R.uniform(2.75, 3.12), hi + .10), (s * 1.3, s * .72, s * .55), snow, 9, 5)
    for k in range(9): s = R.uniform(.35, .6); ball((R.uniform(5.3, 6.5), R.uniform(-1.4, 1.4), 8.12), (s * 1.2, s, s * .6), snow, 9, 5)
    icicles((1.6, -y - .24, hi - .16), (5.5, -y - .24, hi - .16), 13, 4, .62, .10); icicles((1.6, y + .24, hi - .16), (5.5, y + .24, hi - .16), 12, 5, .62, .10)
    icicles((2.2, -2.9, lo), (5.5, -2.9, lo), 11, 6, .46, .10); icicles((5.6, -1.62, 6.1), (6.7, -1.62, 6.1), 5, 7, .8, .11)
    part('SL_Pipes', 'root')
    # how cold it is
    g = V((-4.05, -2.95, 9.72))
    rod((g.x, g.y + .1, 8.3), g + Y * .1, .16, navy, 12)
    rod(g + Y * .28, g + F * .10, .96, navy, 32, .06); ring(g + F * .10, F, .92, .10, gold, 32, 7)
    sticker(g + F * .115, F, 1.74, 1.74, gauge, True)
    part('SL_Gauge', 'root')
    slab(g + F * .17, X, Z, F, [(-.085, -.16), (.085, -.16), (.02, .60), (-.02, .60)], .05, red, .01); ball(g + F * .17, .13, navy, 12, 7)
    part('SL_Needle', 'needle', g + F * .17)
    c = V((1.0, -4.28, 9.50))
    rod((c.x, c.y + .35, 8.3), (c.x, c.y + .14, 9.3), .09, steel, 8)
    box(c, (1.86, .14, 1.86), navy, .04, radius=.16); picture(c + F * .08, X, Z, 1.78, 1.78, letgo)
    part('SL_LetGo', 'root')


def lever():
    d = (KNOB - LEVER).normalized()
    rod(LEVER - X * .30, LEVER + X * .30, .36, gold, 20, .05)
    rod(LEVER, KNOB, .13, steel, 12); rod(LEVER + d * .25, LEVER + d * .75, .19, navy, 12, .03)
    ball(KNOB, .60, red, 20, 11); ball(KNOB + V((-.22, -.30, .26)), (.09, .06, .12), glint, 8, 5)
    part('SL_Lever', 'lever', LEVER)


def boards():
    """What there is to drink, at the entrance. And what happened when nobody pours any more."""
    q = V((-15.3, -2.3, 0))
    d = V((.30, -1, 0)).normalized()
    u = Z.cross(d)
    for s in (-1, 1):
        rod(q + u * s * 2.03 - Z * .5, q + u * s * 2.03 + Z * 5.35, .16, navy, 12, .03); ball(q + u * s * 2.03 + Z * 5.45, .24, gold, 12, 7)
        lat(q + u * s * 2.03, Z, [(-.3, .40), (.10, .40), (.2, .3), (.3, .18)], steel, 14)
    c = q + Z * 3.35
    box(c, (3.8, 3.8, .26), rub, .06, (u, Z, d), .25)
    picture(c + d * .14, u, Z, 3.6, 3.6, menu); picture(c - d * .14, -u, Z, 3.6, 3.6, back)
    for k in range(9): ball(c + u * (k - 4) * .43 + Z * 2.02 + d * .05, .13, amber, 8, 5)
    slab(c + Z * 2.02, u, Z, d, rect(3.8, .22, .1), .20, red, .03)
    part('SL_Menu', 'root')
    o = V((0, -6.05, 20.1))
    for s in (-1, 1): rod(o + X * s * 1.6, o + X * s * 1.6 - Z * 1.6, .07, steel, 8); ring(o + X * s * 1.6, X, .20, .06, gold, 14, 6)
    c = o - Z * 3.75
    box(c, (4.9, .22, 4.9), navy, .06, radius=.25); picture(c + F * .125, X, Z, 4.7, 4.7, order)
    part('SL_Order', 'order', o)


# ---------------------------------------------------------------- Riptide has slush in his tank now

def riptide():
    r = 1.93
    lat(LEFT, Z, [(.9, 1.60), (1.1, 1.80), (1.5, 1.98), (2.0, 2.02), (2.12, 1.95)], teal, 40, False)
    lat(LEFT, Z, [(6.5, 1.95), (6.62, 2.02), (7.1, 1.95), (7.55, 1.62), (7.82, 1.2)], teal, 40, False)
    for z in (2.18, 6.46): ring(LEFT + Z * z, Z, 1.98, .10, gold, 40, 7)
    for a, w in ((-141, 13), (-124, 4), (-43, 9), (40, 11), (140, 8)):      # light on the glass
        rows = [[LEFT + V(((r + .02) * cos(t), (r + .02) * sin(t), z)) for t in [radians(a + w * (k / 2 - .5) * (1 if 0 < j < 5 else .5)) for k in range(3)]] for j, z in enumerate((2.6, 2.75, 3.6, 4.6, 5.8, 5.95))]
        join(rows, glint, 3, cap=False, wrap=False)
    part('SL_TankEnds', 'root')
    FLOW[:] = 1, 1
    spun([(1.9, r), (4.3, r), (6.7, r)], 44, 4, 3.0, .12, at=(-9, 0))
    part('SL_Tank', 'tank', LEFT)
    p = TILT + F * 5.95
    ball(p, (.98, .42, .98), SLUSH, 22, 9)
    for x, z, s in ((-.42, .35, .40), (.35, .45, .34), (.48, -.25, .42), (-.30, -.45, .44), (.02, .05, .46)): ball(p + V((x, -.30, z)), (s, s * .7, s), SLUSH, 12, 7)
    pipe(catmull([p + V((-.35, -.25, -.72)), p + V((-.38, -.52, -1.02)), p + V((-.38, -.56, -1.45)), p + V((-.38, -.50, -1.95))], 3), smooth1([.30, .27, .20, .07], 3), SLUSH, 9)
    pipe(catmull([p + V((.22, -.25, -.82)), p + V((.24, -.50, -1.08)), p + V((.24, -.52, -1.40))], 3), smooth1([.24, .22, .06], 3), SLUSH, 9)
    part('SL_Mouthful', 'riptide_tilt', TILT)


# ---------------------------------------------------------------- Brain Freeze has a beak that opens, and arms

def half_beak(up, long, broad, high, tile):
    """One half: round outside, flat inside, a bit hooked at the tip."""
    rows, n = [], 10
    for k in range(11):
        t = k / 10
        w = broad * (1 - t ** 2.6) ** .62 + .03
        h = high * (1 - t ** 2.2) ** .75 + .03
        sag = -up * .20 * t * t if up > 0 else .06 * t
        c = BEAK + V((0, .35 - (long + .35) * t, sag * 1.0))
        rows.append([c + V((w * cos(pi * i / n), 0, up * h * sin(pi * i / n))) for i in range(n + 1)] + [c + V((-w * (1 - 2 * i / 4), 0, up * .07)) for i in range(1, 4)])
    if up < 0: rows = [r[::-1] for r in rows]
    join(rows, tile, n + 4)


def penguin():
    rod(BEAK + Y * .5, BEAK + F * .12, .84, navy, 26, .05); ball(BEAK + F * .02, (.78, .30, .62), dark, 20, 8)
    part('BF_Mouth', 'penguin_head', NECK)
    half_beak(1, 2.15, 1.05, .80, beak)
    for s in (-1, 1): ball(BEAK + V((s * .42, -.78, .70)), (.10, .17, .06), rub, 8, 5)
    part('BF_BeakTop', 'beak_top', BEAK)
    half_beak(-1, 1.85, .96, .52, beak)
    part('BF_BeakBottom', 'beak_bottom', BEAK)
    soft([(BEAK + V((0, -.45, .02)), (.52, .9, .13)), (BEAK + V((0, -1.25, .0)), (.46, .5, .13))], tongue, .09, 3)
    part('BF_Tongue', 'tongue', BEAK + V((0, 0, .02)))
    # ice that shoots out of his head
    R = random.Random(17)
    c = V((9, -.1, 13.4))
    for k in range(20):
        a = tau * k / 20 + R.uniform(-.1, .1)
        d = (polar(a) + Z * R.uniform(.55, 1.5)).normalized()
        crystal(c + polar(a) * 2.05 + Z * .75, d, R.uniform(2.1, 3.4), R.uniform(.34, .52))
    for s in (-1, 1):
        for x, z in ((.9, 14.9), (1.6, 14.75)): crystal((9 + s * x, -2.15, z), V((s * .35, -1, .55)), R.uniform(.9, 1.4), .24)
    part('BF_BrainIce', 'brain_ice', (9, 0, 13.6))
    for s in 'LR':
        k = 1 if s == 'L' else -1
        a, h = SHOULDER[s], HAND[s]
        e = ik(a, h, UPPER, LOWER, POLE[s])
        rod(V((9 + k * 2.5, a.y, a.z)), V((9 + k * 2.98, a.y, a.z)), 1.06, navy, 26, .06); rod(V((9 + k * 2.94, a.y, a.z)), V((9 + k * 3.14, a.y, a.z)), .98, orange, 26, .05)
        part('BF_Joint_' + s, 'root')
        for name, p, q, r0, r1, bone in (('UpArm', a, e, .86, .70, 'arm_'), ('Forearm', e, h, .70, .58, 'forearm_')):
            w = (q - p).normalized()
            pipe([p + w * t * (q - p).length for t in (0, .12, .3, .5, .7, .88, 1)], [r0 + (r1 - r0) * t for t in (0, .12, .3, .5, .7, .88, 1)], navy, 16, up=F, flat=.86)
            ball(p, r0 * (1.0 if name == 'Forearm' else 1.03), navy, 18, 11)
            if name == 'Forearm':
                for t, tile in ((.40, orange), (.52, red)): lat(p + w * (q - p).length * t, w, [(-.13, .60), (-.10, .74), (.10, .74), (.13, .60)], tile, 18, False)
            part('BF_%s_%s' % (name, s), 'penguin_' + bone + s, p)
        b = basis(ALONG[s], FLAT[s])
        mesh.G.XF = Matrix.Translation(h) @ b.to_4x4()
        for i in range(10): t = tau * i / 10; ball((.60 * cos(t), .52 * sin(t), .04), .30, fleece, 9, 6)
        t = 1 if s == 'R' else -1                                       # the thumb is on the inside
        base = len(G.vs)
        soft([((0, 0, .72), (.80, .46, .80)), ((0, -.14, 1.28), (.70, .42, .56)), ((0, -.36, 1.62), (.54, .32, .34)), ((-t * .46, -.12, .55), (-t * .92, -.52, 1.08), .30, .25)], mitten, .13, 5)
        part('BF_Mitten_' + s, 'penguin_mitten_' + s)
        mesh.G.XF = None


# ---------------------------------------------------------------- effects, frozen in their best moment

def lumpy(pts, rs, seed, n=16, flow=(3, 6), rough=.13):
    r = random.Random(seed)
    a, b, c = (r.uniform(0, 6) for _ in range(3))
    FLOW[:] = flow
    pipe(pts, rs, SLUSH, n, mod=lambda i, u: 1 + rough * (sin(3 * tau * u + i * .55 + a) + .8 * sin(5 * tau * u - i * .8 + b) + .6 * sin(2 * tau * u + i * .27 + c)) / 1.5)


def effects():
    R = random.Random(9)
    far = 10.6
    path = lambda t: MUZZLE + V((0, -far * t, -13.4 * t ** 2.15 + .55 * sin(pi * t)))
    n = 30
    lumpy([path(k / n) for k in range(n + 1)], [.92 + .25 * sin(k * .9) * (k / n) + 1.55 * (k / n) ** 1.3 for k in range(n + 1)], 4, 16, (3, 7))
    FLOW[:] = 1, 1
    for k in range(46):                                                 # it is slush, so it comes in lumps
        t = R.uniform(.06, .92)
        a, thick = R.uniform(0, tau), .92 + 1.55 * t ** 1.3
        s = R.uniform(.34, .60) * (.7 + .8 * t)
        ball(path(t) + (X * cos(a) + Z * sin(a) * .9) * thick * .86, (s, s * 1.5, s), SLUSH, 9, 6)
    for k in range(30):                                                 # bits that don't want to stay together
        t = R.uniform(.12, .95)
        d = (X * R.uniform(-1, 1) + Z * R.uniform(-.7, 1)).normalized()
        p = path(t) + d * (1.35 + 2.0 * t) * R.uniform(.95, 1.35)
        if k % 3: ball(p, R.uniform(.12, .42), SLUSH, 8, 5)
        else: cube(p, R.uniform(.16, .30), R)
    c = path(.97)
    c.z = 0
    for k in range(34):                                                 # where it lands: a heap
        a, far_ = R.uniform(0, tau), 4.4 * sqrt((k + .5) / 34)
        s = R.uniform(.75, 1.25) * (1.25 - .10 * far_)
        ball(c + polar(a) * far_ + Z * (1.35 - .28 * far_), (s * 1.35, s * 1.35, s), SLUSH, 11, 7)
    for k in range(13):                                                 # and what jumps up from it, every blob for itself
        a, s, h = tau * k / 13 + R.uniform(-.2, .2), R.uniform(.75, 1.1), R.uniform(.9, 3.9)
        d = polar(a)
        end = c + d * (3.5 + .55 * h) * s + Z * (1.1 + h)
        pipe(catmull([c + d * 2.0 * s + Z * .4, c + d * 3.1 * s + Z * (.8 + h * .35), end - d * .25 - Z * .30, end, end + (d + Z) * .38], 3), smooth1([.95, .62, .34, .50, .10], 3), SLUSH, 9)
        for q in range(R.choice((1, 2, 2))): ball(end + d * R.uniform(.5, 1.5) + Z * R.uniform(.5, 1.7), R.uniform(.14, .34), SLUSH, 8, 5)
        if k % 3 == 0: cube(end + Z * .9 - d * .3, .22, R)
    part('SL_Blast', 'blast', MUZZLE)
    long = TAP.z
    lumpy([TAP + Z * (.1 - (long + .1) * k / 14) for k in range(15)], [.30 + .42 * min(1, k / 5) + .55 * (k / 14) ** 3 for k in range(15)], 6, 14, (2, 3), .10)
    FLOW[:] = 2, 1
    spun([(.02, 2.75), (.30, 2.62), (.62, 2.1), (.95, 1.5), (1.35, .9)], 26, 4, 2.5, .15)
    for k, v in enumerate(G.vs[-26 * 5:]):
        a = tau * (k % 26) / 26
        q = 1 + .10 * sin(3 * a + 1) + .07 * sin(7 * a)
        G.vs[len(G.vs) - 26 * 5 + k] = V((v.x * q, v.y * q + TAP.y, v.z))
    for k in range(12): a = R.uniform(0, tau); ball(TAP + polar(a) * R.uniform(1.0, 2.6) + Z * (R.uniform(.9, 2.6) - TAP.z), R.uniform(.10, .26), SLUSH, 7, 5)
    part('SL_Gush', 'gush', TAP)


# ---------------------------------------------------------------- slush for the ground. The game lays it where the shot lands

DEEP, HALF, LONG = .78, 5.0, 8.0                                        # up to a surfer's waist. Half as wide as it is, and one tile


def swell(x, y):
    """Heaps that fit together at both ends of a tile."""
    w = tau * y / LONG
    return .07 * sin(w + .9 * x) + .05 * sin(2 * w - 1.7 * x + 1) + .045 * sin(3 * w + 2.3 * x + 2) + .03 * sin(4 * w - 3.1 * x)


def edge_of(y, side):
    w = tau * y / LONG
    return HALF + .34 * sin(w + side) + .20 * sin(2 * w + 2.4 * side) + .10 * sin(5 * w + side)


def across(y, side_scale=1., high=1.):
    """One cut through the slush, from edge to edge, fat and rounded at the sides."""
    row = []
    for k in range(19):
        s = k / 9 - 1
        w = edge_of(y, 1 if s > 0 else -1) * side_scale
        if abs(s) > .999: x, z = w * .985 * (1 if s > 0 else -1), -.35
        else:
            q = max(0, (abs(s) - .55) / .45)
            x = (abs(s) + .10 * q * (1 - q)) * w * 1.02 * (1 if s >= 0 else -1)
            z = (DEEP + swell(x, y) + .16 * exp(-((abs(s) - .72) / .12) ** 2)) * (1 - q ** 3.4) ** .55 + .03
        row.append((x, z * high if z > 0 else z))
    return row


def ground():
    R = random.Random(31)
    m = 16
    side = lambda p: p.x / 4 - .25 * (p.z - DEEP) * max(-1, min(1, p.x / 3.5))      # the picture goes on down the sides, instead of being pulled long
    down = lambda p: 1 + max(0, DEEP - p.z) * .19

    def bits(count, spot, high=.95):
        for _ in range(count):
            p, z = spot()
            s = R.uniform(.09, .22)
            if R.random() < .55: cube(V((p[0], p[1], z + s * .25)), s, R)
            else: ball((p[0], p[1], z), (s * 1.5, s * 1.3, s * .8), SLUSH, 8, 5)

    def surface(x, y):
        s = min(.98, abs(x) / edge_of(y, 1 if x > 0 else -1))
        row = across(y)
        return max((z for (a, z), (b, _) in zip(row, row[1:]) if a <= x <= b), default=DEEP)
    rows = [[V((x, LONG * (k / m - .5), z)) for x, z in across(LONG * (k / m - .5))] for k in range(m + 1)]
    FLOW[:] = 1, 1
    base = len(G.vs)
    n = len(rows[0])
    G.vs.extend(sum(rows, []))
    for j in range(m):
        for i in range(n - 1):
            q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
            face([base + a * n + b for a, b in q], SLUSH, [(side(rows[a][b]), (a / m - .5) * 2) for a, b in q])

    def spot():
        x, y = R.uniform(-4.6, 4.6), R.uniform(-3.7, 3.7)
        return (x, y), surface(x, y)
    bits(34, spot)
    part('SlushRoad', None)
    # a round end. The flat side fits onto the tile
    rows = []
    for k in range(13):
        t = k / 12
        f = sqrt(max(0, 1 - t ** 2.2)) * .985 + .015
        rows.append([V((x, 5.2 * t * (1 - .06 * abs(x) / HALF * (1 - t)), z if z < 0 else z * (1 - t ** 3.2) ** .55)) for x, z in across(LONG / 2 + t * 2, f)])
    base = len(G.vs)
    G.vs.extend(sum(rows, []))
    for j in range(12):
        for i in range(n - 1):
            q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
            face([base + a * n + b for a, b in q], SLUSH, [(side(rows[a][b]), rows[a][b].y / 4) for a, b in q])
    part('SlushEnd', None)
    # a puddle for anywhere
    spin, rings = 40, ((0, 1), (.25, 1), (.5, 1), (.68, 1.02), (.82, 1.10), (.92, .90), (.975, .55), (1.0, .2), (.995, -.45))
    out = lambda a: 5.4 * (1 + .07 * sin(3 * a + 1) + .05 * sin(5 * a) + .03 * sin(9 * a + 2))
    base = len(G.vs)
    for q, h in rings:
        for i in range(spin):
            a = tau * i / spin
            x, y = q * out(a) * cos(a), q * out(a) * sin(a)
            G.vs.append(V((x, y, h * DEEP + (swell(x, y) * (1 - q ** 4) if h > 0 else 0))))
    for j in range(len(rings) - 1):
        for i in range(spin):
            q = [base + j * spin + i, base + (j + 1) * spin + i, base + (j + 1) * spin + (i + 1) % spin, base + j * spin + (i + 1) % spin]
            if j == 0: q = [q[0], q[1], q[2]] if i == 0 else [base, q[1], q[2]]
            face(q, SLUSH, [(G.vs[v].x / 4 * down(G.vs[v]), G.vs[v].y / 4 * down(G.vs[v])) for v in q])

    def spot():
        a, r = R.uniform(0, tau), 4.4 * sqrt(R.random())
        return (r * cos(a), r * sin(a)), DEEP + swell(r * cos(a), r * sin(a))
    bits(26, spot)
    part('SlushPuddle', None)
    # and a heap for around one surfer
    spin = 30
    prof = ((.30, .62), (.34, .84), (.45, .94), (.60, .91), (.74, .76), (.84, .55), (.93, .30), (1.06, .10), (1.12, -.06))
    base = len(G.vs)
    for q, h in prof:
        for i in range(spin):
            a = tau * i / spin
            k = 1 + (.09 * sin(3 * a + .5) + .06 * sin(5 * a) + .035 * sin(9 * a + 3 * q)) * min(1, q * 1.3)
            G.vs.append(V((q * k * cos(a), q * k * sin(a), h * (1 + .07 * sin(4 * a + 1) + .05 * sin(7 * a + 9 * q)) if h > 0 else h)))
    for j in range(len(prof) - 1):
        for i in range(spin):
            q = [base + j * spin + i, base + (j + 1) * spin + i, base + (j + 1) * spin + (i + 1) % spin, base + j * spin + (i + 1) % spin]
            face(q, SLUSH, [(G.vs[v].x / 2.4 + .3, G.vs[v].y / 2.4 + .2 * G.vs[v].z) for v in q])
    for k in range(5): a = 1.1 + k * 1.3; cube(V((.66 * cos(a), .66 * sin(a), .88)), R.uniform(.07, .12), R)
    part('SlushCollar', None)


cup_, flavor_ = T['cup'], T['flavor']                                   # these names are functions here
GROUND = ('SlushRoad', 'SlushEnd', 'SlushPuddle', 'SlushCollar')


TRIM = {'RT_Dock': .62, 'BF_Fridge': .70, 'RT_Bottle': .75, 'RT_Feet': .75}     # two towers in one: their small round parts have triangles to spare


def build():
    PARTS.clear()
    materials()
    start()
    towers.borrow(ART, HOME + '/work', PARTS)
    for name, keep in TRIM.items():
        o = PARTS[name][0]
        bpy.context.view_layer.objects.active = o
        o.modifiers.new('lighter', 'DECIMATE').ratio = keep
        bpy.ops.object.modifier_apply(modifier='lighter')
    for piece in (straw, cup, lid, machine, lever, boards, riptide, penguin, effects, ground): piece()
