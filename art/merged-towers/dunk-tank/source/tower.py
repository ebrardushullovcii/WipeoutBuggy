"""Every piece of the Dunk Tank. build() fills PARTS with name: (object, bone).

The tower stands on a pair of linked squares: 8 x 8 m each, middles 18 m apart along X. Riptide keeps the square at -X. On the one at +X stands
the glass tank, and Big Phony sits above it. The scoreboard between them hangs over the way through.
"""
import os

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/kit.py', encoding='utf8').read())
towers = _load('dunk_towers', HERE + '/towers.py')
tools = _load('slushie_towers', os.path.dirname(HOME) + '/slushie-machine/source/towers.py')      # cuts an old build script into pieces

LEFT, RIGHT = V((-9, 0, 0)), V((9, 0, 0))
TILT = V((-9, 0, 13.222))                                               # Riptide's axle
MUZZLE = TILT + F * 6.35
FLOOR, RIM, WIDE = 2.0, 8.6, 4.5                                        # the glass: from, to, half as wide as it is
FULL = 6.95                                                             # the water when nobody has been in yet
SEAT = towers.SEAT
RING = V((9, 0, SEAT + 1.1 * 2.25))                                     # the middle of his swimming ring
RING_R, RING_T = 4.36, 1.04
HINGE = V((9, 5.75, RING.z - RING_T - .18))
DROP = RING.z - RING_T - (RIM + .16)                                    # how far he falls before the ring is stuck
AIM = V((-.35, -1.25, 8.75))                                            # the foot of the target, where it tips
EYE = AIM + V((0, -.62, 2.75))                                          # the bull's eye
MAST = 5.25, 4.75
SKY = V((9, 5.1, 23.6))                                                 # the middle of the big arch
KNEE = {s: towers.PHONY @ V((k * 1.32, -2.62, 1.0)) for s, k in (('L', -1), ('R', 1))}
FILL = V((6.6, -2.3, FULL))                                             # where Riptide pours it back in
BAG = V((8.1, -1.5, 2.45))                                              # where the handbag waits, on the bottom of the tank


def smooth(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


def scallops(centre, r, z, long, count, tiles_, thick=.06, a0=0, a1=tau):
    """A striped edge of cloth: round tabs that hang down all the way round."""
    n = 6
    c = V(centre)
    for k in range(count):
        t0, t1 = a0 + (a1 - a0) * k / count, a0 + (a1 - a0) * (k + 1) / count
        rows = []
        for out in (0, thick):
            top, low = [], []
            for i in range(n + 1):
                a, x = t0 + (t1 - t0) * i / n, 2 * i / n - 1
                d = polar(a)
                top.append(c + d * (r + out) + Z * z)
                low.append(c + d * (r + out + .10) + Z * (z - long * (.52 + .48 * sqrt(max(0, 1 - x * x)))))
            rows += [top, low] if out else [low, top]
        order = [rows[1], rows[0], rows[3], rows[2]]
        base = len(G.vs)
        for row in order: G.vs.extend(row)
        for j in range(3):
            for i in range(n):
                q = [base + j * (n + 1) + i, base + j * (n + 1) + i + 1, base + (j + 1) * (n + 1) + i + 1, base + (j + 1) * (n + 1) + i]
                face(q, tiles_[k % len(tiles_)], [(i / n, .9 - .3 * j), ((i + 1) / n, .9 - .3 * j), ((i + 1) / n, .6 - .3 * j), (i / n, .6 - .3 * j)])


def turned(centre, rows, tile, n, colors=None, cap=True):
    """Rings around an upright axis: (height, radius)."""
    c = V(centre)
    join([[c + polar(tau * i / n) * r + Z * z for i in range(n)] for z, r in rows], tile, n, True, cap, colors=colors)


# ---------------------------------------------------------------- the tank

def tank():
    c, n = RIGHT, 64
    turned(c, [(-.5, 5.2), (.28, 5.2), (.36, 5.1)], navy, n)
    turned(c, [(.36, 4.98), (1.74, 4.86)], white, n, lambda i, j: red if (i // 4) % 2 else white, False)
    for z, r, t, tile in ((.42, 5.02, .11, gold), (1.80, 4.92, .13, gold)): ring(c + Z * z, Z, r, t, tile, n, 7)
    turned(c, [(1.72, 4.9), (1.98, 4.9), (FLOOR + .02, 4.82), (FLOOR + .02, WIDE - .08)], navy, n, cap=False)
    base = len(G.vs)                                                    # a proper pool floor
    G.vs.extend([c + polar(tau * i / 40) * (WIDE - .02) + Z * (FLOOR + .03) for i in range(40)])
    face(list(range(base, base + 40)), pool, None, False)
    for k in range(8):                                                  # lamps round the foot
        a = -pi / 2 + (k - 3.5) * .30
        if abs(k - 3.5) < 1.4: continue
        d = polar(a)
        rod(c + d * 4.88 + Z * 1.08, c + d * 5.08 + Z * 1.08, .27, gold, 16, .04); ball(c + d * 5.08 + Z * 1.08, (.19, .19, .19), amber, 12, 7)
    for k in range(6):                                                  # straps
        d = polar(pi / 6 * (2 * k + 1) - pi / 2)
        u = Z.cross(d)
        box(c + d * (WIDE + .05) + Z * (FLOOR + RIM) / 2, (.40, .14, RIM - FLOOR), orange, .03, (u, d, Z))
        for z in (FLOOR + .5, 4.2, 6.2, RIM - 1.0): bolt(c + d * (WIDE + .12) + Z * z, d, .10, navy)
    for z in (FLOOR + .16, 5.2): ring(c + Z * z, Z, WIDE + .06, .10 if z > 3 else .16, navy, n, 7)
    ring(c + Z * RIM, Z, WIDE + .05, .22, red, n, 9, lambda i, j: white if (i // 4) % 2 else red)
    scallops(c, WIDE + .16, RIM - .06, .95, 24, (red, white))
    part('DT_Tank', 'root')
    turned(c, [(FLOOR + .05, WIDE), (RIM - .1, WIDE)], GLASS, 48, cap=False)
    part('DT_Glass', 'root')
    for a, w, lo, hi in ((-131, 7, 2.7, 6.6), (-139, 2.4, 3.1, 6.2), (-67, 5, 2.8, 6.6), (-72.5, 2, 3.2, 6.2), (28, 8, 2.8, 7), (150, 8, 2.8, 7)):       # light on the glass
        rows = [[c + polar(radians(a + w * (k / 2 - .5) * m)) * (WIDE + .02) + Z * (lo + (hi - lo) * t) for k in range(3)] for t, m in ((0, .3), (.05, .8), (.3, 1), (.7, 1), (.95, .8), (1, .3))]
        join(rows, glint, 3, cap=False, wrap=False)
    part('DT_Shine', 'root')


def water():
    """The water of the tank, with its own size: 1 is full."""
    c, n, r = RIGHT, 48, WIDE - .07
    lo, hi = FLOOR + .06, FULL
    base = len(G.vs)
    zs = [lo + (hi - lo) * k / 6 for k in range(7)]
    for z in zs: G.vs.extend([c + polar(tau * i / n) * r + Z * z for i in range(n)])
    for j in range(6):
        for i in range(n):
            q = (i + 1) % n
            face([base + j * n + i, base + j * n + q, base + (j + 1) * n + q, base + (j + 1) * n + i], POOL, [((i + a) / n * 3, .05 + .42 * (j + b) / 6) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])
    rings = [(r, 0), (r * .86, .02), (r * .6, .10), (r * .3, -.05), (.01, .06)]
    b2 = len(G.vs)
    for q, h in rings: G.vs.extend([c + polar(tau * i / n) * q + Z * (hi + h + (.07 * sin(5 * tau * i / n + q * 2) if 0 < q < r else 0)) for i in range(n)])
    for j in range(len(rings) - 1):
        for i in range(n):
            q = (i + 1) % n
            f = lambda k: ((G.vs[k].x - 9) / 6, .40 + .06 * (G.vs[k].y / r))
            ids = [b2 + j * n + i, b2 + j * n + q, b2 + (j + 1) * n + q, b2 + (j + 1) * n + i]
            face(ids, POOL, [f(k) for k in ids])
    part('DT_Water', 'water', (9, 0, FLOOR))
    # the edge of foam rides on top
    R = random.Random(3)
    for k in range(34):
        a = tau * k / 34 + R.uniform(-.05, .05)
        wet_ball(c + polar(a) * (r - .22) + Z * (hi + .02), (R.uniform(.26, .44), R.uniform(.26, .44), R.uniform(.10, .18)), .9, 8, 4)
    part('DT_Foam', 'surface', (9, 0, hi))


def sunk():
    """What is on the bottom: his money, and every ball that missed."""
    R = random.Random(12)
    for k in range(58):
        a, r = R.uniform(0, tau), 3.9 * sqrt(R.random())
        if k < 26: a, r = R.uniform(-.9, .9), R.uniform(1.0, 3.6)
        p = RIGHT + polar(a) * r + Z * (FLOOR + .10 + .16 * max(0, 1.6 - abs(r - 2.3)) * (k < 26) * R.random() * 3)
        d = (Z + X * R.uniform(-.5, .5) + Y * R.uniform(-.5, .5)).normalized()
        rod(p - d * .05, p + d * .05, .40, coin, 14, .02); sticker(p + d * .056, d, .74, .74, coin, True)
    for a, r in ((2.0, 3.6), (2.6, 3.1), (3.4, 3.7), (-2.2, 3.7), (-1.05, 3.75), (4.6, 2.9)):
        baseball_(RIGHT + polar(a) * r + Z * (FLOOR + .42), .40, R)
    part('DT_Sunk', 'root')
    # a small duck that has seen it all
    p = RIGHT + V((-3.1, -1.9, FULL))
    soft([(p + V((0, .10, .22)), (.52, .66, .40)), (p + V((0, -.32, .78)), (.38, .38, .36)), (p + V((0, .66, .46)), (.22, .26, .20))], yellow, .09, 3)
    ball(p + V((0, -.72, .72)), (.17, .20, .08), beak_, 10, 6)
    for s in (-1, 1): ball(p + V((s * .17, -.62, .90)), .075, rub, 8, 5)
    part('DT_Duckling', 'duckling', p)


def baseball_(p, r, R=None):
    q = Matrix.Rotation(R.uniform(0, 6), 3, V((R.random(), R.random(), .3)).normalized()) if R else Matrix.Identity(3)
    ball(p, r, baseball, 14, 9, (q @ X, q @ Y, q @ Z))


# ---------------------------------------------------------------- the frame: masts, seat and the big arch

def sign():
    mx, my = MAST
    for s in (-1, 1):
        p = V((9 + s * mx, my, 0))
        zs = 34
        rows = [[p + Z * (-.4 + (SKY.z + .4) * k / zs) + .34 * polar(tau * i / 12 + k * .32) for i in range(12)] for k in range(zs + 1)]
        join(rows, white, 12, colors=lambda i, j: red if i % 6 < 3 else white)
        turned(p, [(-.3, .8), (.22, .8), (.34, .66), (.5, .46)], navy, 20); ring(p + Z * .52, Z, .44, .10, gold, 20, 7)
        for z in (HINGE.z, 5.2): rod(p + Z * (z - .32), p + Z * (z + .32), .46, navy, 18, .05); ring(p + Z * z, Z, .47, .07, gold, 18, 6)
        beam(p + Z * HINGE.z, V((9 + s * mx, HINGE.y, HINGE.z)), (.40, .34), navy)
        beam(p + Z * 5.2, RIGHT + V((s * 3.7, 2.8, 5.2)), (.34, .30), navy)
    rod(HINGE - X * (mx + .3), HINGE + X * (mx + .3), .20, steel, 14, .03)
    for s in (-1, 1): ball(HINGE + X * s * (mx + .34), .30, gold, 12, 7)
    part('DT_Masts', 'root')
    # half a ring of boards in the sky
    lo, hi, a0, a1, n = 5.15, 7.75, radians(-9), radians(189), 48
    ray = lambda a, r, y: V((SKY.x + r * cos(a), SKY.y + y, SKY.z + r * sin(a)))
    for r0, r1, y0, y1, tile, bend in ((lo, hi, 0, .42, navy, 0), (lo + .16, hi - .16, -.10, .52, None, 0)):
        rows = []
        for k in range(n + 1):
            a = a0 + (a1 - a0) * k / n
            rows.append([ray(a, r0, y0), ray(a, r1, y0), ray(a, r1, y1), ray(a, r0, y1)])
        join(rows, tile or cream, 4, False, colors=(lambda i, j: navy) if tile else (lambda i, j: ((red if j < 4 or j > n - 5 else plain) if i == 0 else navy) if i in (0, 2) else gold))
    for r in (lo, hi): pipe([ray(a0 + (a1 - a0) * k / n, r, .2) for k in range(n + 1)], .15, gold, 8)
    for k in range(27):                                                 # lights
        a = a0 + (a1 - a0) * (k + .5) / 27
        ball(ray(a, hi, -.06), .17, amber, 9, 6)
        if k % 2: ball(ray(a, lo, -.06), .13, amber, 8, 5)
    for a in (a0, a1): ball(ray(a, (lo + hi) / 2, .2), (1.36, .36, .36), gold, 16, 8)
    top = ray(pi / 2, hi + .85, .15)
    slab(top, X, Z, F, starpoly(1.25, .56), .42, yellow, .08, side=gold); ball(top + F * .22, .26, lamp, 12, 7)
    part('DT_Arch', 'root')
    mid = 6.42

    def around(x, z, out):
        a = pi / 2 - x / mid
        return ray(a, mid + z, -.12 - out)
    letters('DUNK TANK', 1.72, .50, (red, navy), around, 15.6)
    back = lambda x, z, out: ray(pi / 2 + x / mid, mid + z, .52 + out)
    letters('NO DIVING', 1.60, .36, (red, navy), back, 14.6)
    part('DT_Letters', 'root')


plain = T['cream']


def seat():
    """The plank under him. It swings on the bar behind the tank."""
    long, half, z = 7.3, 2.75, HINGE.z
    n = 14
    for k in range(n):
        y0, y1 = HINGE.y - .1 - long * k / n, HINGE.y - .1 - long * (k + 1) / n
        w = half * (1 if k < n - 2 else (.95 if k == n - 2 else .84))
        box((9, (y0 + y1) / 2, z), (2 * w, y0 - y1 - .02, .30), red if k % 2 else white, .05)
    for s in (-1, 1):
        beam((9 + s * 1.7, HINGE.y, z - .28), (9 + s * 1.7, HINGE.y - long * .82, z - .28), (.36, .28), navy)
        rod(HINGE + X * s * 1.7 - X * .4, HINGE + X * s * 1.7 + X * .4, .36, gold, 18, .05)
    part('DT_Seat', 'seat', HINGE)


# ---------------------------------------------------------------- what he wears

def swimming_ring():
    n, k = 64, 14
    rows = []
    for i in range(n):
        a = tau * i / n
        w = 1 + .018 * sin(a * 9)
        rows.append([RING + polar(a) * (RING_R + RING_T * w * cos(tau * j / k)) + Z * (RING_T * w * sin(tau * j / k)) for j in range(k)])
    join(rows, yellow, k, True, False, True)
    d = V((.90, -.44, 0)).normalized()                                  # the head looks past his arm
    c = RING + d * (RING_R + .25)
    look = V((.30, -1, 0)).normalized()
    soft([(c + Z * .2, (1.0, 1.0, .95)), (c + Z * .5 + d * .25, c + Z * 1.75 + d * .42, .74, .62), (c + Z * 2.25 + d * .45, (.98, 1.0, .92))], yellow, .17, 5)
    h = c + Z * 2.25 + d * .45
    u = Z.cross(look)
    for s, w in ((1, .12), (-1, -.16)): slab(h + look * 1.16 + Z * w, u, look, Z, [(-.58, -.35), (.58, -.35), (.60, .12), (.34, .55), (-.34, .55), (-.60, .12)], .20, beak_, .07, True)
    for s in (-1, 1):
        q = h + look * .80 + u * s * .46 + Z * .30
        ball(q, (.24, .24, .30), white, 14, 8); ball(q + look * .16 + Z * -.03, (.14, .12, .19), rub, 12, 7)
        pipe([q + look * .14 + Z * .27 - u * .26, q + look * .20 + Z * .22, q + look * .14 + Z * .27 + u * .26], [.05, .10, .05], navy, 7)       # not impressed
    t = RING - d * (RING_R + .55)
    soft([(t + Z * .3, (.7, .7, .6)), (t + Z * .5, t - d * .55 + Z * 1.35, .50, .18)], yellow, .15, 4)
    rod(RING + V((-2.6, -3.55, 1.02)), RING + V((-2.62, -3.6, 1.32)), .16, white, 12, .03)                   # the valve
    for a in (-2.45, -.55, .9, 2.3):                                    # light on the rubber
        pts = [RING + polar(a + .28 * (q / 6 - .5)) * (RING_R + RING_T * cos(.95) * 1.01) + Z * RING_T * sin(.95) * 1.02 for q in range(7)]
        pipe(pts, [.02, .07, .09, .09, .09, .07, .02], glint, 6, flat=.4)
    tilt = .50                                                          # he borrowed this one too

    def on_ring(x, z, out):
        a, b = -pi / 2 + x / (RING_R + .85), tilt + z / RING_T
        q = RING_T * 1.0 + out - .06
        return RING + polar(a) * (RING_R + q * cos(b)) + Z * q * sin(b)
    letters('PROPERTY OF NANA', .62, .10, (red, navy), on_ring, 6.6)
    part('DT_Ring', 'ring', RING)


def trunks():
    """Swimming trunks and two short legs, in the measures of his old tower."""
    mesh.G.XF = towers.PHONY
    n = 32
    rows = [(3.24, 3.14), (3.0, 3.22), (2.5, 3.12), (2.0, 2.98), (1.55, 2.72), (1.28, 2.1), (1.16, 1.2)]
    base = len(G.vs)
    for z, r in rows: G.vs.extend([polar(tau * i / n) * r + Z * z for i in range(n)])
    for j in range(len(rows) - 1):
        for i in range(n):
            q = (i + 1) % n
            t = lambda a, b: ((a % 8) / 8 if a % 8 or a == i else 1, 1 - (b / 6))
            face([base + (j + 1) * n + i, base + (j + 1) * n + q, base + j * n + q, base + j * n + i], trunks_, [t(i, j + 1), t(i + 1, j + 1), t(i + 1, j), t(i, j)])
    face([base + (len(rows) - 1) * n + i for i in range(n)][::-1], trunks_)
    ring(Z * 3.2, Z, 3.18, .10, white, 40, 7)
    for s in (-1, 1):
        a, b = V((s * 1.25, -.9, 1.72)), V((s * 1.32, -2.35, 1.20))
        lat(a, b - a, [(0, .78), (1.0, .86), (1.42, .92), (1.44, .70)], trunks_, 18, False, rep=1); ring(a + (b - a).normalized() * 1.40, b - a, .88, .07, white, 20, 6)
        pipe([a + (b - a) * .7, b, V((s * 1.32, -2.62, 1.0))], [.42, .42, .42], orange, 16)
    part('DT_Trunks', 'phony', (0, 0, 2.25))
    for s, name in ((-1, 'L'), (1, 'R')):
        k = V((s * 1.32, -2.62, 1.0))
        f = k + V((s * .06, -.12, -1.55))
        ball(k, .46, navy, 16, 9); rod(k - Z * .15, f, .36, orange, 16, .02)
        for z in (.62, .80): rod(k.lerp(f, z - .05), k.lerp(f, z + .05), .385, white, 16)
        rod(f + Z * .12, f - Z * .10, .44, shoe, 16, .04)
        slab(f - Z * .16 + F * .26, X, F, Z, [(-.42, -.62), (.42, -.62), (.52, .05), (.44, .72), (.20, .98), (-.20, .98), (-.44, .72), (-.52, .05)], .24, rub, .03, True, white)
        soft([(f + V((0, -.10, .02)), (.46, .56, .26)), (f + V((0, -.68, -.02)), (.46, .48, .24))], shoe, .12, 3)
        part('DT_Shin_' + name, 'phony_shin_' + name, k)
    mesh.G.XF = None


# ---------------------------------------------------------------- the target and the scoreboard

def scoreboard():
    x0, x1, y = -4.95, 4.42, 1.9
    lo, hi = 5.70, 8.46
    zc, h, xc = (lo + hi) / 2, hi - lo, (x0 + x1) / 2
    box((xc, 0, zc), (x1 - x0, 2 * y, h), teal, .12, radius=.4)
    for z, t, s in ((lo + .10, .32, .14), (hi - .06, .34, .16)): box((xc, 0, z), (x1 - x0 + .1, 2 * y + 2 * s, t), navy, .08, radius=.5)
    box((xc, 0, hi + .10), (x1 - x0 - .2, 2 * y + .1, .10), wood, .03, radius=.4)
    f = -y - .04
    box((xc, f, 6.92), (x1 - x0 - .7, .16, 2.02), navy, .05); box((xc, f - .06, 6.92), (x1 - x0 - .96, .14, 1.78), rub, .04)
    for k in range(17): x = x0 + .52 + (x1 - x0 - 1.04) * k / 16; [ball((x, f - .12, z), .085, amber, 8, 5) for z in (7.90, 5.99)]
    letters('HIM', .92, .16, (cream, navy), flat_word((-3.42, f - .12, 6.95)), 1.75)
    letters('YOU', .92, .16, (cream, navy), flat_word((.28, f - .12, 6.95)), 1.75)
    box((-.92, f - .13, 6.95), (.08, .06, 1.35), gold, .01)
    box((xc, f - .02, 8.42), (4.9, .34, .72), red, .06, radius=.2); letters('DUNKED TODAY', .40, .12, (white, navy), flat_word((xc, f - .18, 8.42)), 4.3)
    letters('TOWELS SOLD OUT', .92, .16, (cream, navy), flat_word((xc, y + .03, 7.0), 1), 7.6)
    for s in (-1, 1): beam((-6.2, s * 1.5, 4.35), (-4.4, s * 1.5, lo + .05), (.32, .34), red)
    box((-5.75, 0, 7.0), (1.7, 1.5, 1.5), navy, .08, radius=.3)
    for x in (-3.0, .2, 2.9):
        for s in (-1, 1): bolt((x, s * (y + .12), lo + .12), (0, s, 0), .10, steel)
    part('DT_Board', 'root')
    for name, x, w, front, back in (('Him', -1.72, 1.12, him0, him1), ('You', 2.62, 2.42, you, you)):
        c = V((x, f - .16, 6.95))
        box(c, (w, .10, 1.42), gold, .03); picture(c + F * .056, X, Z, w - .12, 1.32, front); picture(c + Y * .056, -X, Z, w - .12, 1.32, back)
        part('DT_' + name, 'score_' + name.lower(), c)


def target():
    b = V((AIM.x, AIM.y, 8.55))
    rod(b - X * .85, b + X * .85, .30, navy, 18, .04)
    for s in (-1, 1): slab(b + X * s * .98 + Z * .12, Y, Z, X, [(-.42, -.22), (.42, -.22), (.42, .20), (.22, .42), (-.22, .42), (-.42, .20)], .22, gold, .04)
    # a red rope from here to the bolt under his seat, so everybody can see what it does
    m = V((9 - MAST[0], MAST[1], 0))
    pipe(catmull([b + Y * .5, b + V((1.6, 1.9, .1)), V((2.2, 2.4, 8.95)), m + V((-.42, -.3, 9.4)), m + V((-.44, -.2, 11.0)), m + V((-.30, .25, HINGE.z - .3)), HINGE + V((-3.6, 0, -.05)), HINGE + V((-2.2, -.2, -.35))], 5), .10, red, 8)
    for q in (V((2.2, 2.4, 8.95)), m + V((-.44, -.2, 11.0))): ring(q, V((.3, .3, 1)), .19, .06, gold, 14, 6)
    part('DT_Trigger', 'root')
    d = F
    beam(AIM, EYE + Y * .35, (.40, .40), red, .06); ball(AIM, .42, gold, 16, 9)
    rod(EYE + Y * .55, EYE + Y * .1, .55, navy, 20, .05)
    rod(EYE + Y * .20, EYE - Y * .02, 2.06, navy, 48, .06); ring(EYE, d, 2.02, .15, gold, 48, 8)
    sticker(EYE + d * .06, d, 3.98, 3.98, T['target'], True)
    for k in range(16): a = tau * k / 16; ball(EYE + X * 2.02 * cos(a) + Z * 2.02 * sin(a) + d * .16, .12, amber, 8, 5)
    part('DT_Target', 'target', AIM)
    baseball_(EYE + F * .5, .42, random.Random(5))
    part('DT_Ball', 'ball', EYE + F * .5)
    p = V((2.75, -1.1, 8.5))                                            # the bell that says it worked
    pipe(catmull([p + X * .95, p + X * .95 + Z * 1.7, p + Z * 2.15, p - X * .95 + Z * 1.7, p - X * .95], 5), .11, navy, 9)
    part('DT_Gallows', 'root')
    q = p + Z * 2.05
    lat(q, -Z, [(.05, .10), (.14, .40), (.42, .56), (.85, .66), (1.12, .86), (1.22, .90), (1.20, .74), (.6, .4)], gold, 28, False); ball(q - Z * 1.14, .20, navy, 12, 7); ball(q - Z * .04, .15, red, 10, 6)
    part('DT_Bell', 'bell', q)


# ---------------------------------------------------------------- Riptide runs the stall

def stall():
    scallops(LEFT, 3.62, 8.42, 1.05, 22, (red, white))
    ring(LEFT + Z * 8.42, Z, 3.66, .10, gold, 48, 7)
    part('DT_Valance', 'root')
    c = V((-9, -5.35, 0))                                               # three balls, one dollar
    box(c + Z * .62, (3.3, 1.5, 1.24), wood, .06)
    for x in (-1.12, 0, 1.12): box(c + V((x, -.77, .62)), (.98, .08, 1.0), cream, .03)
    letters('3 = $1', .50, .10, (red, navy), flat_word(c + V((0, -.81, .62))), None)
    box(c + Z * 1.28, (3.6, 1.8, .16), navy, .05)
    R = random.Random(2)
    r = .40
    for level, (nx, ny) in enumerate(((4, 2), (3, 1), (2, 1))):
        for i in range(nx):
            for j in range(ny): baseball_(c + V(((i - (nx - 1) / 2) * r * 2, (j - (ny - 1) / 2) * r * 2, 1.36 + r + level * r * 1.45)), r, R)
    part('DT_Balls', 'root')
    q = V((-15.2, -2.3, 0))
    d = V((.30, -1, 0)).normalized()
    u = Z.cross(d)
    for s in (-1, 1):
        rod(q + u * s * 2.03 - Z * .5, q + u * s * 2.03 + Z * 5.35, .16, navy, 12, .03); ball(q + u * s * 2.03 + Z * 5.45, .24, gold, 12, 7)
        lat(q + u * s * 2.03, Z, [(-.3, .40), (.10, .40), (.2, .3), (.3, .18)], steel, 14)
    c = q + Z * 3.35
    box(c, (3.8, 3.8, .26), rub, .06, (u, Z, d), .25)
    picture(c + d * .14, u, Z, 3.6, 3.6, prices); picture(c - d * .14, -u, Z, 3.6, 3.6, towels)
    for k in range(9): ball(c + u * (k - 4) * .43 + Z * 2.02 + d * .05, .13, amber, 8, 5)
    slab(c + Z * 2.02, u, Z, d, rect(3.8, .22, .1), .20, red, .03)
    part('DT_Prices', 'root')
    # a straw hat and a moustache: step right up!
    h = TILT + V((0, -.15, 1.92))
    t = V((.10, -.06, 1)).normalized()
    a, b, w = frame(t)
    lat(h, t, [(.0, 1.0), (.02, 1.95), (.08, 2.02), (.17, 2.02), (.22, 1.95), (.24, 1.22), (1.12, 1.16), (1.22, 1.06), (1.26, .02)], straw, 40, False, rep=2)
    lat(h, t, [(.25, 1.25), (.30, 1.27), (.62, 1.25), (.66, 1.20)], red, 40, False)
    lat(h, t, [(.40, 1.275), (.42, 1.29), (.51, 1.285), (.53, 1.26)], white, 40, False)
    part('DT_Hat', 'riptide_hat', h)
    m = TILT + V((0, -6.05, 1.62))
    for s in (-1, 1):
        pts = [m, m + V((s * .55, -.22, .02)), m + V((s * 1.2, -.26, -.20)), m + V((s * 1.85, -.20, -.12)), m + V((s * 2.25, -.12, .32)), m + V((s * 2.10, -.10, .72)), m + V((s * 1.80, -.10, .66))]
        pipe(catmull(pts, 4), smooth1([.30, .40, .34, .22, .14, .10, .05], 4), rub, 12)
    ball(m + F * .16, (.24, .24, .20), rub, 12, 7)
    part('DT_Moustache', 'moustache', m)


# ---------------------------------------------------------------- effects, frozen in their best moment

def splash():
    """What comes over the edge when he lands: a crown round him, and a wave that falls on everybody in front."""
    R = random.Random(14)
    c = RIGHT + Z * (RIM + .1)
    n, m = 112, 14
    wob = lambda a: .5 * sin(5 * a + .6) + .35 * sin(11 * a + 2) + .25 * sin(17 * a)
    front = lambda a: smooth((cos(a + pi / 2) - .12) / .62)              # 1 to the front, 0 to the back

    def reach(a):                                                       # five big tongues, no two of them alike
        w = a + pi / 2
        return 7.4 + 4.6 * abs(cos(2.6 * w + .35 * sin(3 * w) + .2)) ** 1.5 * (.75 + .25 * sin(5 * w + 1)) + .35 * wob(a)

    def crown(a, t):
        high = (5.6 + 1.0 * wob(a) + 1.5 * max(0, sin(a * 9.5)) ** 2)
        return 4.75 + 1.0 * t + 2.3 * t ** 3, high * (1 - (1 - t) ** 1.7) - .5 * t ** 6

    def wave(a, t):
        far = reach(a)                       # over the edge, up a bit, and down on the road
        r = 4.75 + far * t ** 1.0
        top = 2.45 + .5 * wob(a)
        z = top * sin(min(1, t / .42) * pi / 2) if t < .42 else top - (RIM + top - .1) * ((t - .42) / .58) ** 1.9
        return r, z
    rows = []
    for j in range(2 * m + 1):
        inner = j > m
        t = (2 * m - j if inner else j) / m
        row = []
        for i in range(n):
            a = tau * i / n
            w = front(a)
            (r0, z0), (r1, z1) = crown(a, t), wave(a, t)
            r, z = r0 + (r1 - r0) * w, z0 + (z1 - z0) * w
            ripple = (.22 * sin(21 * a + 4 * t) + .13 * sin(37 * a + 5 * t)) * min(1, t * 1.6)
            fat = (.34 * (1 - t) + .10) * (1 if inner else 0)
            row.append(c + polar(a) * (r + ripple - fat * (1 - w * .3) + (0 if not inner else -.12)) + Z * (z + ripple * .4 - (fat * w * 1.0 if inner else 0)))
        rows.append(row)
    base = len(G.vs)
    G.vs.extend(sum(rows, []))
    tv = lambda j: .20 + .74 * ((2 * m - j if j > m else j) / m) ** 2.4
    for j in range(2 * m):
        for i in range(n):
            q = (i + 1) % n
            face([base + j * n + i, base + j * n + q, base + (j + 1) * n + q, base + (j + 1) * n + i], SPLASH, [((i + a) / n * 5, tv(j + b)) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])
    for k in range(30):                                                 # fingers on the crown
        a = tau * k / 30 + R.uniform(-.07, .07)
        if front(a) > .55: continue
        r, z = crown(a, .93)
        z *= 1 - .4 * front(a)
        d, h = polar(a), R.uniform(.9, 2.6)
        p = c + d * (r - .15) + Z * (z - .4)
        q = p + d * h * .62 + Z * h
        wet_pipe(catmull([p, p + d * h * .22 + Z * h * .55, q, q + d * .25 + Z * .12], 3), smooth1([.52, .28, .30, .06], 3), .72, .97, 8)
        for _ in range(3): wet_ball(q + d * R.uniform(.3, 1.6) + Z * R.uniform(.2, 1.9) + Z.cross(d) * R.uniform(-.6, .6), R.uniform(.13, .36), R.uniform(.5, .9), 8, 5)
    for k in range(84):                                                 # where it lands: foam that rolls on
        a = -pi / 2 + R.uniform(-1.16, 1.16)
        s = R.uniform(.45, 1.15)
        wet_ball(RIGHT + polar(a) * (4.75 + reach(a) + R.uniform(-1.5, 1.0) * (1.4 - s * .5)) + Z * s * .32, (s * 1.35, s * 1.35, s * .85), R.uniform(.66, .90), 9, 6)
    for k in range(24):
        a = -pi / 2 + (k / 23 - .5) * 2.36 + R.uniform(-.05, .05)
        d, h, r = polar(a), R.uniform(.9, 3.9), 4.75 + reach(a) + R.uniform(-.2, .5)
        u = Z.cross(d) * R.uniform(-.5, .5)
        p = RIGHT + d * r + Z * .3
        q = p + (d * .62 + u) * h + Z * h
        wet_pipe(catmull([p, p + (d * .2 + u * .4) * h + Z * h * .6, q, q + d * .3 + Z * .05], 3), smooth1([.95, .50, .40, .08], 3), .42, .97, 8)
        for _ in range(3): wet_ball(q + d * R.uniform(.2, 1.8) + Z * R.uniform(-.2, 1.5) + Z.cross(d) * R.uniform(-.8, .8), R.uniform(.12, .40), R.uniform(.5, .9), 7, 5)
    for k in range(34):                                                 # drops over everything
        a = R.uniform(0, tau)
        r, z = (crown if front(a) < .5 else wave)(a, R.uniform(.35, .9))
        wet_ball(c + polar(a) * (r + R.uniform(.4, 1.8)) + Z * (z + R.uniform(.6, 2.2)), R.uniform(.12, .38), R.uniform(.45, .9), 8, 5)
    part('DT_Splash', 'splash', c)


def fill():
    """Riptide pours it back in. The shape belongs to frame 126 of the attack: moves.py turns it with his muzzle."""
    p, d = MUZZLE + Y * .25, F
    far, up = FAR
    n = 26
    at = lambda t: p + d * far * t + Z * (4 * 1.55 * t * (1 - t) + up * t)
    R = random.Random(6)
    wet_pipe([at(k / n) for k in range(n + 1)], [.80 + .10 * sin(k * 1.3) + .30 * (k / n) ** 2 for k in range(n + 1)], .28, .80, 14, up=Z, around=2)
    for k in range(26):
        t = R.uniform(.12, .98)
        a = R.uniform(0, tau)
        wet_ball(at(t) + (X * cos(a) + Z * sin(a)) * (.75 + .5 * t), R.uniform(.14, .36), R.uniform(.55, .9), 8, 5)
    e = at(1)
    for k in range(9): a = tau * k / 9; q = e + polar(a) * 1.15; wet_pipe(catmull([e + polar(a) * .5 - Z * .3, q + Z * .3, q + polar(a) * .5 + Z * R.uniform(.7, 1.5)], 3), smooth1([.5, .34, .07], 3), .55, .97, 8)
    part('DT_Fill', 'fill', MUZZLE)


def bag_splash():
    """A small crown where the handbag jumps out."""
    R = random.Random(8)
    c = V((6.6, -2.4, FULL))
    for k in range(13):
        a = tau * k / 13
        h = R.uniform(1.9, 4.0)
        d = polar(a)
        p = c + d * 1.25 - Z * .3
        q = p + d * h * .45 + Z * h
        wet_pipe(catmull([p, p + d * .1 + Z * h * .6, q, q + d * .2 + Z * .1], 3), smooth1([.70, .46, .32, .07], 3), .5, .97, 8)
        for _ in range(2): wet_ball(q + d * R.uniform(.2, 1.0) + Z * R.uniform(.1, 1.4), R.uniform(.12, .30), .7, 8, 5)
    for k in range(9): a = tau * k / 9; wet_ball(c + polar(a) * .9, (.55, .55, .35), .88, 9, 5)
    part('DT_BagSplash', 'bag_splash', c)


# ---------------------------------------------------------------- for the ground and the crowd. The game puts them where it needs them

def ground():
    n = 96                                                              # a wave that runs away from the tower. 10 m wide from its middle, made to grow
    prof = ((7.6, -.05, .30), (8.3, .22, .38), (9.0, .72, .48), (9.55, 1.32, .62), (9.95, 1.72, .78), (10.35, 1.80, .92), (10.62, 1.52, .97), (10.55, 1.12, .86), (10.32, .78, .62), (10.40, .38, .5), (10.72, .02, .85), (10.95, -.15, .95))
    base = len(G.vs)
    for r, z, v in prof:
        for i in range(n):
            a = tau * i / n
            k = 1 + .10 * sin(7 * a) + .08 * sin(13 * a + 1) + .05 * sin(29 * a)
            G.vs.append(polar(a) * (r + .12 * sin(11 * a + r)) + Z * (z * k if z > 0 else z))
    for j in range(len(prof) - 1):
        for i in range(n):
            q = (i + 1) % n
            face([base + j * n + i, base + (j + 1) * n + i, base + (j + 1) * n + q, base + j * n + q], SPLASH, [(i / n * 12, prof[j][2]), (i / n * 12, prof[j + 1][2]), ((i + 1) / n * 12, prof[j + 1][2]), ((i + 1) / n * 12, prof[j][2])])
    R = random.Random(4)
    for k in range(60): a = tau * k / 60 + R.uniform(-.04, .04); wet_ball(polar(a) * R.uniform(9.9, 10.9) + Z * R.uniform(1.2, 2.5), R.uniform(.12, .34), R.uniform(.7, .95), 7, 4)
    part('DunkWave', None)
    spin, rings = 40, ((0, .10, .22), (.35, .10, .26), (.62, .11, .30), (.80, .13, .34), (.90, .15, .62), (.97, .10, .92), (1.0, .02, .97), (1.0, -.10, .97))
    base = len(G.vs)
    out = lambda a: 3.0 * (1 + .12 * sin(3 * a + 1) + .08 * sin(5 * a) + .04 * sin(9 * a + 2))
    for q, z, v in rings: G.vs.extend([polar(tau * i / spin) * q * out(tau * i / spin) + Z * z for i in range(spin)])
    for j in range(len(rings) - 1):
        for i in range(spin):
            k = (i + 1) % spin
            ids = [base + j * spin + i, base + (j + 1) * spin + i, base + (j + 1) * spin + k, base + j * spin + k]
            uv = [((G.vs[q].x + .35 * G.vs[q].y) / 9, rings[(q - base) // spin][2]) for q in ids]                     # streaks that all run the same way
            if j == 0: ids, uv = [base] + ids[1:3], uv[:3]
            face(ids, SPLASH, uv)
    part('DunkPuddle', None)
    baseball_(O, .30)
    part('DunkBall', None)


trunks_ = T['trunks']                                                    # this name is a function here
FAR = 9.4, -6.0                                                         # Riptide's jet: how far, and how much lower it ends
GROUND = ('DunkWave', 'DunkPuddle', 'DunkBall')
EFFECTS = ('DT_Splash', 'DT_Fill', 'DT_BagSplash')
TRIM = {'RT_Dock': .62, 'RT_Bottle': .75, 'RT_Feet': .75, 'BP_Body': .85, 'DT_Splash': .62}     # two towers in one: their small round parts have triangles to spare, and so does the water


def build():
    PARTS.clear()
    materials()
    start()
    towers.phony(ART, PARTS)
    start()
    towers.riptide(tools, ART, HOME + '/work', PARTS)
    for piece in (tank, water, sunk, sign, seat, swimming_ring, trunks, scoreboard, target, stall, splash, fill, bag_splash, ground): piece()
    for name, keep in TRIM.items():
        o = PARTS[name][0]
        bpy.context.view_layer.objects.active = o
        o.modifiers.new('lighter', 'DECIMATE').ratio = keep
        bpy.ops.object.modifier_apply(modifier='lighter')
