"""Every piece of the Bug Zapper. build() fills PARTS with name: (object, bone).

The tower stands on a pair of linked squares: 8 x 8 m each, middles 18 m apart along X. Livewire keeps the square at -X, Big Phony the one at +X,
and the lamp stands on a frame between them, over the way through.
"""
import os

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/kit.py', encoding='utf8').read())
towers = _load('zapper_towers', HERE + '/towers.py')
old = lambda who, *p: (towers.LIVEWIRE if who == 'L' else towers.PHONY) @ V(p)        # a place on one of the finished towers

FOOT, CAGE0, CAGE1, EAVE, SHOULDER_, NECK = 6.05, 8.1, 16.5, 16.55, 18.45, 20.55       # heights of the lamp, from its foot to the ring under the lid
WIDE = 3.75                                                                          # the cage
HINGE = V((0, 2.62, 20.75))
LIFT_LOW, LIFT_HIGH = 17.35, 20.95                                                   # where the bag stands, inside and outside
HEART = V((0, 0, 12.35))
SWATTER = old('L', -2.92, -.9, 14.27)                                                # the outer ball of Livewire's arm
BALL = old('L', 2.92, -.9, 14.27)

# ---- Big Phony's arms at rest, like in his own file. L is at -X, next to the lamp
SHOULDER = {'L': old('P', -3.55, -.05, 8.35), 'R': old('P', 3.55, -.05, 8.35)}
ELBOW = {'L': old('P', -5.54, .54, 6.63), 'R': old('P', 6.10, -.25, 7.48)}
WRIST = {'L': old('P', -4.68, -1.35, 4.90), 'R': old('P', 5.75, -1.0, 10.05)}
FINGERS = {'L': V((.9, -.35, -.25)), 'R': V((.22, -.1, 1))}
PALM = {'L': V((.3, .9, 0)), 'R': V((.05, -1, .1))}
TOUCH = V((3.02, -2.60, 11.7))                                                       # where he can't keep his finger off


def basis(along, flat):
    """Axes of a hand: Z runs along the fingers, Y out of the palm."""
    w = V(along).normalized()
    f = V(flat)
    f = (f - w * f.dot(w)).normalized()
    return Matrix((f.cross(w), f, w)).transposed()


# ---------------------------------------------------------------- helpers

def loop(points, k=5):
    """A closed smooth line through points."""
    q = [V((*p, 0)) for p in points]
    n = len(q)
    out = []
    for i in range(n):
        a, b, c, d = q[i - 1], q[i], q[(i + 1) % n], q[(i + 2) % n]
        for j in range(k):
            t = j / k
            out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [(p.x, p.y) for p in out]


def inset(points, r):
    """The same outline, r metres smaller."""
    out = []
    for i, p in enumerate(points):
        a, b, c = V(points[i - 1]), V(p), V(points[(i + 1) % len(points)])
        d = (c - a).normalized()
        out.append((b.x - d.y * r, b.y + d.x * r))
    return out


def plate(points, at, u, v, thick, tile, side=None, bump=0., both=None):
    """A flat cut-out, its front towards u x v. points run anticlockwise seen from the front. The paint lies flat on it."""
    p, u, v = V(at), V(u).normalized(), V(v).normalized()
    w = u.cross(v)
    x0, x1, y0, y1 = min(q[0] for q in points), max(q[0] for q in points), min(q[1] for q in points), max(q[1] for q in points)
    uv = [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y in points]
    n, i = len(points), len(G.vs)
    G.vs.extend([p + u * x + v * y + w * bump for x, y in points] + [p + u * x + v * y + w * (bump - thick) for x, y in points])
    face(list(range(i, i + n)), tile, uv, False)
    if both is not None: face(list(range(i + n, i + 2 * n))[::-1], both, uv[::-1], False)
    for k in range(n):
        q = (k + 1) % n
        face([i + k, i + n + k, i + n + q, i + q], tile if side is None else side, [(uv[k][0], .02), (uv[k][0], .06), (uv[q][0], .06), (uv[q][0], .02)])


def oval(x, y, rx, ry, n=20, turn=0):
    c, s = cos(radians(turn)), sin(radians(turn))
    return [(x + rx * cos(tau * i / n) * c - ry * sin(tau * i / n) * s, y + rx * cos(tau * i / n) * s + ry * sin(tau * i / n) * c) for i in range(n)]


def around(z, r, tile, th=.09, n=48): ring((0, 0, z), Z, r, th, tile, n, 7)


def flip_flop(p, along, up, size, sole, strap):
    along, up = V(along).normalized(), V(up)
    up = (up - along * up.dot(along)).normalized()
    side = up.cross(along)
    shape = [(x * size, y * size) for x, y in loop([(0, .62), (-.24, .42), (-.21, 0), (-.20, -.42), (0, -.62), (.20, -.42), (.21, 0), (.24, .42)], 3)]
    plate(shape, V(p), -side, along, .11 * size, sole, cream, .055 * size, sole)
    at = lambda x, y, z: V(p) - side * x * size + along * y * size + up * z * size
    for s in (-1, 1): pipe(catmull([at(0, .30, .06), at(s * .12, .16, .19), at(s * .21, -.10, .06)], 3), .045 * size, strap, 6)


def shades(p, right, out, size, tile):
    right, out = V(right).normalized(), V(out).normalized()
    up = out.cross(right)
    for s in (-1, 1):
        c = V(p) + right * s * .34 * size
        rod(c - out * .03 * size, c + out * .05 * size, .30 * size, tile, 16); rod(c + out * .04 * size, c + out * .07 * size, .23 * size, dark, 16)
        beam(c + right * s * .28 * size, c + right * s * .28 * size - out * .75 * size, (.07 * size, .09 * size), tile, .01)
    beam(V(p) - right * .1 * size + up * .06 * size, V(p) + right * .1 * size + up * .06 * size, (.08 * size, .08 * size), tile, .01)


# ---------------------------------------------------------------- the frame over the way through

def stand():
    for sx in (-1, 1):
        for sy in (-1, 1):
            a, b = V((sx * 5.16, sy * 3.05, 0)), V((sx * 4.95, sy * 2.75, 5.5))
            lat(a - Z * .5, Z, [(0, .48), (.62, .48), (.70, .40), (.95, .36)], navy, 18)
            pts = [a.lerp(b, t / 8) for t in range(9)]
            for k in range(8): rod(pts[k], pts[k + 1], .29, purple if k % 2 else amberish, 16)
            ring(b - Z * .12, Z, .36, .08, steel, 18, 6)
    box((0, 0, 5.74), (10.7, 6.5, .50), navy, .08, radius=.6)
    box((0, 0, 5.98), (10.5, 6.3, .10), gold, .03, radius=.6)
    for f in (-1, 1):
        for k in range(5):                                              # a warning that nobody reads
            x0, x1 = -5.0 + 2 * k, -3.0 + 2 * k
            i = len(G.vs)
            y = f * 3.265
            G.vs.extend([V((x, y, z)) for x, z in (((x0, 5.55), (x1, 5.55), (x1, 5.93), (x0, 5.93)) if f < 0 else ((x1, 5.55), (x0, 5.55), (x0, 5.93), (x1, 5.93)))])
            face([i, i + 1, i + 2, i + 3], hazard, [(0, .3), (1, .3), (1, .5), (0, .5)], False)
    for sx in (-1, 1):
        for sy in (-1, 1): beam((sx * 4.95, sy * 2.75, 4.35), (sx * 4.0, sy * 2.75, 5.5), (.2, .2), steel)
    part('BZ_Stand', 'root')
    # how many so far
    for s in (-1, 1): rod((s * 1.2 - 3.35, 3.1, 5.9), (s * 1.2 - 3.35, 3.1, 6.6), .09, steel, 8)
    c = V((-3.55, -3.42, 7.1))
    for s in (-1, 1): rod((c.x + s * .8, c.y + .12, 5.95), (c.x + s * .8, c.y + .12, 6.6), .09, steel, 8)
    box(c, (2.4, .22, 1.9), navy, .05, radius=.14)
    picture(c + F * .115, X, Z, 2.26, 1.76, lots)
    part('BZ_Counter', 'root')


# ---------------------------------------------------------------- the lamp

TUBES = [radians(a) for a in (-39, -13, 13, 39, 141, 167, 193, 219)]                  # none in front of the heart


def lamp():
    lat((0, 0, 0), Z, [(FOOT - .02, 4.0), (FOOT + .1, 4.25), (FOOT + .45, 4.35), (FOOT + 1.5, 4.25), (FOOT + 1.75, 4.05), (CAGE0 - .1, 3.98), (CAGE0, 3.85), (CAGE0, 3.2), (CAGE0 - .1, 0.05)], purple, 56, True)
    around(FOOT + .40, 4.36, gold, .11, 56); around(FOOT + 1.62, 4.20, gold, .10, 56); around(CAGE0, 3.86, navy, .14, 56)
    for k in range(18):
        a = tau * (k + .5) / 18
        if abs(a - 1.5 * pi) > .62: bolt(polar(a) * 4.30 + Z * (FOOT + 1.0), polar(a), .13, steel)
    part('BZ_Foot', 'lamp', (0, 0, FOOT))
    # wires, with a gap that a curious finger fits through
    n = 26
    for k in range(n):
        d = polar(tau * (k + .5) / n)
        pipe([d * (WIDE + b) + Z * z for z, b in ((CAGE0, 0), (9.2, .12), (12.3, .2), (15.4, .12), (CAGE1, 0))], .075, navy, 6)
    for z, b in ((9.2, .13), (12.3, .21), (15.4, .13)): around(z, WIDE + b, navy, .085, 52)
    around(CAGE1 - .05, 3.8, navy, .15, 52)
    part('BZ_Cage', 'lamp', (0, 0, FOOT))
    # tubes: dark glass, and the light as a sleeve around it that can go out
    for a in TUBES:
        p = polar(a) * 2.65
        for z in (CAGE0 + .05, 15.85): rod(p + Z * z, p + Z * (z + .5), .42, steel, 14, .05)
        rod(p + Z * (CAGE0 + .5), p + Z * 15.9, .25, plum, 10)
    lat((0, 0, 0), Z, [(CAGE0 - .05, 2.2), (CAGE0 + .35, 1.7), (CAGE0 + .8, .55), (9.7, .42), (10.0, .55), (10.12, .2)], gold, 28)
    part('BZ_Tubes', 'lamp', (0, 0, FOOT))
    for half in (0, 1):
        for k in range(half, 8, 2):
            p = polar(TUBES[k]) * 2.65
            rod(p + Z * (CAGE0 + .56), p + Z * 15.84, .335, violet if half else sky, 14)
        part('BZ_Light_' + 'AB'[half], 'light_' + 'ab'[half], HEART)
    # what is so pretty about it
    pts = []
    for i in range(40):
        t = tau * i / 40
        pts.append((.108 * 16 * sin(t) ** 3, .108 * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t))))
    pts = pts[::-1]
    def heart(size, tile):
        join([[HEART + V((x * k * size, y * size, z * k * size)) for x, z in pts] for y, k in ((-.62, .66), (-.52, .83), (-.28, .96), (0, 1), (.28, .96), (.52, .83), (.62, .66))], tile, 40)
    heart(1, rose)
    for s in (-1, 1): ball(HEART + V((s * .72, s * .62, .62)), (.27, .07, .20), glint, 10, 6)
    part('BZ_Heart', 'heart', HEART)
    heart(.90, plum)                                                    # what is left of it when the light is out
    rod(HEART - Z * 2.4, HEART - Z * 1.7, .10, gold, 8)
    part('BZ_Stem', 'lamp', (0, 0, FOOT))
    # the light itself
    lat((0, 0, 0), Z, [(CAGE0 + .1, 3.3), (10, 3.45), (14.5, 3.45), (CAGE1 - .1, 3.3)], HALO, 40, False)
    part('BZ_Halo', 'halo', HEART)


def roof():
    top = lambda z: 4.95 if z < SHOULDER_ else 4.95 + (2.62 - 4.95) * ((z - SHOULDER_) / (NECK - SHOULDER_)) ** .82
    lat((0, 0, 0), Z, [(EAVE + .1, 3.4), (EAVE - .04, 4.7), (EAVE, 5.0), (EAVE + .12, 5.05)], plum, 64, False)
    lat((0, 0, 0), Z, [(EAVE + .12, 4.95), (SHOULDER_, 4.95)], purple, 64, False)
    lat((0, 0, 0), Z, [(SHOULDER_ + (NECK - SHOULDER_) * t, top(SHOULDER_ + (NECK - SHOULDER_) * t)) for t in (0, .12, .3, .5, .7, .86, 1)], plum, 64, False)
    for z, r, m, th in ((EAVE + .10, 5.03, gold, .13), (SHOULDER_, 4.98, gold, .13)): around(z, r, m, th, 64)
    for k in range(12):
        d = polar(tau * (k + .5) / 12)
        pipe([d * (top(z) + .04) + Z * z for z in [SHOULDER_ + (NECK - SHOULDER_) * t for t in (.02, .15, .35, .6, .8, .98)]], .10, gold, 6)
    # the ring that the bag comes through. The tube goes down inside, so nobody looks into an empty roof
    lat((0, 0, 0), Z, [(NECK - .1, 2.60), (NECK + .02, 2.78), (NECK + .20, 2.78), (NECK + .26, 2.66), (NECK + .20, 2.40), (17.1, 2.40), (17.05, .1)], gold, 48, False)
    part('BZ_Roof', 'lamp', (0, 0, FOOT))
    for k in range(36):
        a = tau * (k + .5) / 36
        ball(polar(a) * 5.06 + Z * (EAVE - .20), .17, amber if k % 2 else glint, 9, 6)
    part('BZ_Bulbs', 'lamp', (0, 0, FOOT))
    mid = (EAVE + SHOULDER_) / 2 + .06
    for turn in (-pi / 2, pi / 2):
        def on(x, z, out, turn=turn):
            r, a = 4.93 + out, turn + x / 4.95
            return r * cos(a), r * sin(a), mid + z
        letters('PRETTY LIGHT', 1.22, .34, (rose, cream), on, 8.3)
    part('BZ_Letters', 'lamp', (0, 0, FOOT))
    # the lid: his moon, with a ring to hang it up
    z = NECK + .20
    lat((0, 0, 0), Z, [(z, 2.45), (z + .06, 2.86), (z + .28, 2.90), (z + .36, 2.78), (z + .95, 2.42), (z + 1.42, 1.72), (z + 1.70, .90), (z + 1.78, .30)], purple, 48)
    around(z + .32, 2.84, gold, .10)
    for k in range(6): ball(polar(tau * (k + .5) / 6) * 2.18 + Z * (z + 1.13), (.30, .30, .12), pink, 12, 5)
    rod((0, 0, z + 1.7), (0, 0, z + 2.05), .34, gold, 18, .06); ring((0, 0, z + 2.55), Y, .58, .15, gold, 26, 9)
    lat((0, 0, 0), Z, [(z - .02, 2.2), (z - .03, .05)], lilac, 40, False)                                  # light on the inside
    beam((0, 2.3, z + .2), (0, 2.95, z + .15), (1.3, .16), steel)
    part('BZ_Lid', 'lid', HINGE)
    # what throws the bag
    b = LIFT_HIGH
    lat((0, 0, 0), Z, [(b - .34, 1.9), (b - .28, 2.12), (b - .06, 2.12), (b, 2.0)], teal, 40); around(b - .17, 2.13, amber, .09, 40)
    part('BZ_Lift', 'lift', (0, 0, LIFT_HIGH))
    spring(V((0, 0, 17.1)), V((0, 0, LIFT_HIGH - .3)), 1.35, .15, 6, steel, 6, 12)
    part('BZ_Spring', 'spring', (0, 0, 17.1))


def things():
    """What stayed behind: in the drawer under the lamp and on the wires."""
    y, z0 = -4.35, FOOT + .12
    w, dp, h = 4.3, 1.75, 1.35
    c = V((0, y - .15, z0 + h / 2))
    for s in (-1, 1): box(c + X * s * (w / 2 - .07), (.14, dp, h), teal, .03)
    box(c + F * (dp / 2 - .07), (w, .14, h), teal, .03); box(c + Y * (dp / 2 - .07), (w, .14, h), teal, .03); box(c - Z * (h / 2 - .06), (w, dp, .12), teal, .03)
    picture(c + F * (dp / 2 + .012), X, Z, w - .2, h - .12, lost)
    box(c + F * dp * .5 + Z * (h / 2 + .02), (w + .16, .2, .14), gold, .04)
    R = random.Random(12)
    top = c.z + h / 2
    fly = [(red, white), (teal, amberish), (pink, navy), (orange, white), (navy, red), (foam, pink), (gold, purple), (white, red)]
    ball(c + Z * .15, (1.95, .72, .55), scorch, 18, 7)
    for k in range(13):
        a = V((R.uniform(-1, 1), R.uniform(-.5, .3), R.uniform(-.2, .9))).normalized()
        flip_flop((-1.8 + 3.6 * (k + .5) / 13, c.y + R.uniform(-.42, .42), top + R.uniform(.02, .34)), a, V((R.uniform(-.6, .6), R.uniform(-1, .1), 1)), R.uniform(.92, 1.15), *fly[k % 8])
    shades((-1.05, c.y - .45, top + .62), X + Z * .25, F + Z * .3, 1.0, red); shades((1.25, c.y - .3, top + .60), X - Z * .3, F + Z * .4, .95, amberish)
    p = V((.25, c.y - .1, top + .75))
    ball(p, .52, white, 18, 9, colors=lambda i, j: (red, white, teal, white, gold, white)[(i // 3) % 6])      # the beach ball had no chance
    pipe(catmull([(1.75, c.y + .2, top - .2), (1.85, c.y + .15, top + 1.1), (1.75, c.y + .1, top + 1.5)], 4), .10, orange, 8); pipe([(1.75, c.y + .1, top + 1.5), (1.70, c.y + .1, top + 1.75)], .13, dark, 8)
    part('BZ_Lost', 'lamp', (0, 0, FOOT))
    # a board that flew into the wires, well done on one side
    d = polar(radians(-136))
    u = Z.cross(d)
    lean = (Z * .94 + u * .34).normalized()
    side = d.cross(lean) * -1
    shape = [(x * .78, y * 2.55) for x, y in loop([(0, 1), (-.62, .62), (-1, 0), (-.72, -.75), (0, -1), (.72, -.75), (1, 0), (.62, .62)], 4)]
    at = d * (WIDE + .42) + Z * 13.2
    side = lean.cross(d)
    plate(shape, at, side, lean, .16, white, orange, .08, scorch)
    for x, m in ((-.30, red), (.30, teal)): plate([(x - .09, -1.75), (x + .09, -1.75), (x + .09, 1.85), (x - .09, 1.85)], at, side, lean, .02, m, None, .10)
    burnt = [(x * .80, y * 2.58) for x, y in ((0, -1), (.40, -.90), (.70, -.72), (.88, -.42), (.55, -.30), (.36, -.52), (.12, -.26), (-.20, -.46), (-.45, -.22), (-.68, -.44), (-.90, -.36), (-.72, -.72), (-.40, -.90))]
    plate(burnt, at, side, lean, .24, scorch, None, .11, scorch)
    part('BZ_Board', 'lamp', (0, 0, FOOT))
    for a, z, m in ((-58, 9.4, (red, white)), (-122, 9.8, (foam, pink)), (62, 11, (orange, white)), (118, 14, (pink, navy))):
        d = polar(radians(a))
        flip_flop(d * (WIDE + .30) + Z * z, Z + Z.cross(d) * .5, d, 1.15, *m)
    d = polar(radians(-44)); shades(d * (WIDE + .45) + Z * 14.6, Z.cross(d) + Z * .25, d, 1.25, orange)
    part('BZ_Stuck', 'lamp', (0, 0, FOOT))


# ---------------------------------------------------------------- the current

def wire():
    a = old('L', .9, 1.3, 5.1)
    return catmull([a, a + V((1.0, .6, -.3)), V((-5.6, 3.1, 5.6)), V((-5.15, 3.9, 9.0)), V((-5.7, 4.1, 13.0)), V((-5.6, 3.6, 16.2)), V((-5.2, 2.6, 17.5)), V((-4.55, 1.9, 17.55))], 7)


WIRE = wire()
_run = [0]
for _a, _b in zip(WIRE, WIRE[1:]): _run.append(_run[-1] + (_b - _a).length)
WIRE_LONG = _run[-1]


def on_wire(s):
    s = max(0, min(WIRE_LONG - 1e-4, s))
    i = min(max(k for k in range(len(_run)) if _run[k] <= s), len(WIRE) - 2)
    return WIRE[i].lerp(WIRE[i + 1], (s - _run[i]) / (_run[i + 1] - _run[i])), (WIRE[min(i + 2, len(WIRE) - 1)] - WIRE[max(i - 1, 0)]).normalized()


def cable():
    pipe(WIRE, .24, rub, 10)
    d = (WIRE[-1] - WIRE[-3]).normalized()
    rod(WIRE[-1] - d * .9, WIRE[-1] + d * .5, .46, gold, 18, .06); rod(WIRE[0] - (WIRE[1] - WIRE[0]).normalized() * .4, WIRE[1], .5, gold, 18, .05)
    for k in range(1, 6): p, w = on_wire(WIRE_LONG * k / 6); lat(p - w * .14, w, [(0, .28), (.05, .36), (.23, .36), (.28, .28)], purple, 12)
    part('BZ_Cable', 'root')
    for k in (1, 2, 3):
        ball(O, (.42, .42, .75), lilac, 12, 7)
        for a in (0, 1, 2): ring(Z * (.5 - .5 * a), Z, .44 if a == 1 else .33, .06, glint, 12, 5)
        part('BZ_Pulse_%d' % k, 'pulse_%d' % k)


LID_OPEN = 66                                                                       # how far Livewire's lids are turned back at rest


def livewire():
    """He runs the place: cap, badge and the biggest fly swatter on the beach."""
    o = V((0, .85, 12.75))
    up = V((0, sin(radians(1)), cos(radians(1))))                     # pushed back a little
    front = -up.cross(X)
    q = lambda x, y, z: old('L', *(o + X * x + front * y + up * z))
    g = towers.GROW
    ax = (X, front, up)
    rows = []
    for z, r, sh in ((0, 1.86, 0), (.35, 1.93, 0), (.95, 1.90, .05), (1.5, 1.70, .12), (1.85, 1.30, .14), (2.05, .72, .10), (2.10, .05, .06)):
        rows.append([q(r * cos(tau * i / 28), r * sin(tau * i / 28) + sh, z) for i in range(28)])
    join(rows, teal, 28, cap=False, colors=lambda i, j: white if 4 <= i <= 9 and j < 5 else teal)
    ball(q(0, .06, 2.12), .20, gold, 10, 6)
    # the peak, flipped up over his brows
    rows = []
    for k in range(5):
        s = k / 4
        rows.append([q((1.72 + .10 * s) * sin(a), (1.72 + 1.45 * s * cos(a) ** .7) * cos(a) if abs(a) < 1.45 else 1.7 * cos(a), .20 + .34 * s * cos(a) + .06 * s) for a in [radians(-68 + 136 * i / 14) for i in range(15)]])
    base = [[p + up * -.13 * g for p in r] for r in rows]
    loop_ = [a + b[::-1] for a, b in zip(rows, base)]
    join(loop_, navy, 30, cap=True)
    c = q(0, 1.99, 1.28)
    n_ = (front * .97 + up * .10).normalized()
    rod(c - n_ * .06, c + n_ * .06, .88, gold, 30, .03)
    sticker(c + n_ * .07, n_, 1.68, 1.68, badge, True)
    part('LW_Cap', 'livewire_cap', old('L', 0, 1.4, 12.5))
    # lids, for a blink now and then
    for s, e, r in (('L', V((-1.06, -1.86, 11.77)), .745), ('R', V((.92, -1.80, 11.97)), .975)):
        r *= g * 1.045
        t = radians(LID_OPEN)
        shell(old('L', *e), (r, r, r), gold, 4, 89, 22, 7, (X, V((0, cos(t), -sin(t))), V((0, sin(t), cos(t)))), .04)
        part('LW_Lid_' + s, 'livewire_lid_' + s, old('L', *e))
    # the swatter
    d = V((-.34, -.10, .94)).normalized()
    side = V((1, -.12, .35)); side = (side - d * side.dot(d)).normalized()
    out = side.cross(d)
    p = lambda x, y, z=0: SWATTER + side * x + d * y + out * z
    rod(p(0, -1.1), p(0, 2.0), .27, purple, 14, .06)
    for k in range(5): ring(p(0, -.8 + .42 * k), d, .28, .06, gold, 14, 5)
    rod(p(0, 1.9), p(0, 2.9), .17, steel, 12)
    ring(SWATTER, d, .50, .13, copper_, 18, 7)
    shape = loop([(0, 2.7), (.9, 3.0), (1.55, 4.1), (1.6, 5.3), (1.05, 6.3), (0, 6.65), (-1.05, 6.3), (-1.6, 5.3), (-1.55, 4.1), (-.9, 3.0)], 4)
    pipe([p(x, y) for x, y in shape], .20, teal, 8, closed=True)
    ins = lambda x, y: sum((yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi for (xi, yi), (xj, yj) in zip(shape, shape[1:] + shape[:1])) % 2
    grid = [i / 60 for i in range(-120, 121)]
    for k in range(-3, 4):
        x = k * .42
        ys = [y for y in [2.6 + i / 40 for i in range(170)] if ins(x, y)]
        if ys: rod(p(x, ys[0]), p(x, ys[-1]), .055, sky, 5)
    for k in range(9):
        y = 3.05 + k * .42
        xs = [x for x in grid if ins(x, y)]
        if xs: rod(p(xs[0], y, .03), p(xs[-1], y, .03), .055, sky, 5)
    slab(p(.35, 5.0, .10), side, d, out, starpoly(.55, .25, 6), .06, scorch)                                  # somebody was here
    part('LW_Swatter', 'swatter', SWATTER)


# ---------------------------------------------------------------- Big Phony is a moth now

FORE = [(0, -.5), (2.4, -.1), (4.6, 1.1), (6.3, 3.3), (7.2, 5.9), (7.6, 8.4), (7.1, 9.7), (5.9, 9.5), (4.4, 7.9), (2.6, 5.2), (0, 2.0)]
HIND = [(0, -1.6), (1.7, -3.0), (2.9, -4.9), (4.2, -5.4), (5.6, -4.5), (6.3, -2.9), (6.9, -1.0), (6.4, .8), (4.6, 1.6), (2.4, 1.2), (0, .8)]
WING = {'L': V((-.75, 4.05, 8.3)), 'R': V((.75, 4.05, 8.3))}
SWEEP = 14                                                                          # how far the wings point back


def wings():
    g = towers.GROW
    for s, k in (('L', -1), ('R', 1)):
        at = old('P', *WING[s])
        a = radians(SWEEP)
        u = V((k * cos(a), sin(a), 0))
        flip = lambda pts: [(x * g, y * g) for x, y in (pts if k > 0 else pts)]
        toward_ = u.cross(Z)                                                # front of the right wing. The left one is its mirror
        if k < 0: toward_ = -toward_

        def cut(points, bump, thick, tile, side=None, both=None):
            pts = flip(points)
            if k > 0: plate(pts, at, u, Z, thick, tile, side, bump, both)
            else: plate([(-x, y) for x, y in pts][::-1], at, -u, Z, thick, tile, side, bump, both)
        for bump, shape, main, patch in ((-.16, loop(HIND, 4), wing, velvet), (.10, loop(FORE, 4), velvet, wing)):
            cut(shape, bump, .18, cream, ply, ply)
            cut(inset(shape, .34), bump + .05, .05, main)
        # painted on with a big brush
        e = .10 + .10
        cut(oval(4.75, 6.25, 1.62, 1.95, 26, -32), e, .05, cream); cut(oval(4.80, 6.30, 1.32, 1.60, 26, -32), e + .04, .04, pink); cut(oval(4.86, 6.36, .95, 1.12, 24, -32), e + .08, .04, navy)
        cut(oval(4.60, 6.72, .34, .38, 14), e + .12, .04, white)
        for x, y, r in ((6.55, 8.6, .36), (6.62, 7.4, .28), (6.30, 5.0, .30), (5.75, 3.8, .36), (4.85, 2.7, .30)): cut(oval(x, y, r, r * 1.1, 14), e, .05, amberish)
        cut([(1.0, .7), (3.0, 1.5), (4.3, 2.75), (4.0, 3.1), (2.6, 2.1), (1.0, 1.5)], e, .05, cream)
        e = -.16 + .10
        cut(oval(5.05, -1.75, 1.10, 1.30, 24, 14), e, .05, cream); cut(oval(5.08, -1.75, .86, 1.04, 24, 14), e + .04, .04, teal); cut(oval(5.12, -1.75, .52, .64, 20, 14), e + .08, .04, navy); cut(oval(4.98, -1.48, .2, .2, 12), e + .12, .04, white)
        for x, y, r in ((5.95, .1, .30), (4.05, -4.45, .34), (5.05, -3.9, .28)): cut(oval(x, y, r, r, 14), e, .05, cream)
        # and nobody was meant to look at the back
        bk = lambda x, y, z=-.42: at + u * x * g + Z * y * g + toward_ * z
        for p, q, w in (((.2, .5), (6.2, 8.4), .34), ((.2, -.3), (5.4, -3.2), .30), ((2.7, 3.2), (5.6, 2.8), .24)): beam(bk(*p), bk(*q), (w, .16), wood, .03)
        for x, y in ((1.6, 2.3), (3.1, 4.3), (5.3, 7.2), (2.0, -1.2), (4.3, -2.6)): bolt(bk(x, y, -.50), -toward_, .12, steel)
        rod(bk(0, -1.3, -.12), bk(0, 1.9, -.12), .20, steel, 12, .03)
        part('BP_Wing_' + s, 'wing_' + s, at)
    for s in (-1, 1): beam(old('P', s * .75, 3.2, 9.6), old('P', s * .75, 4.2, 9.6), (.3, .3), wood, .03); beam(old('P', s * .75, 3.2, 7.3), old('P', s * .75, 4.2, 7.3), (.3, .3), wood, .03)
    pipe(catmull([old('P', *q) for q in ((-3.75, -1.2, 9.6), (-3.55, .9, 9.3), (-2.4, 2.8, 8.9), (-.8, 3.6, 8.5), (.8, 3.6, 8.5), (2.4, 2.8, 8.9), (3.55, .9, 9.3), (3.75, -1.2, 9.6))], 5), .09, cream, 7)
    part('BP_Straps', 'phony')


def feelers():
    """TV aerials. Wood doesn't conduct. These do."""
    for s, k in (('L', -1), ('R', 1)):
        foot = V((k * 1.75, -2.6, 11.95))
        ball(old('P', *foot), (.62, .62, .34), red, 18, 8); ring(old('P', *(foot + Z * .02)), Z, .60, .09, cream, 18, 6)
        line = catmull([foot, foot + V((k * .35, -.25, 1.3)), foot + V((k * 1.0, -.55, 2.8)), foot + V((k * 2.0, -.9, 4.1)), foot + V((k * 3.2, -1.2, 4.8))], 5)
        pipe([old('P', *p) for p in line], [.17] * 6 + [.13] * (len(line) - 6), steel, 8)
        for j in range(6, len(line) - 1, 2):
            w = (line[j + 1] - line[j - 1]).normalized()
            across = w.cross(F).normalized()
            h = 1.15 * (1 - .72 * ((j - 6) / (len(line) - 8)) ** 1.3)
            rod(old('P', *(line[j] - across * h)), old('P', *(line[j] + across * h)), .075, steel, 6)
            for t in (-1, 1): ball(old('P', *(line[j] + across * h * t)), .13, gold, 8, 5)
        ball(old('P', *line[-1]), .26, gold, 12, 7)
        part('BP_Feeler_' + s, 'feeler_' + s, old('P', *foot))
    # the duck is in on it
    for k in (-1, 1):
        at = old('P', .05 + k * .55, .15, 12.35)
        u = V((k * .92, .38, 0))
        for pts, tile in ((loop([(0, 0), (.5, -.1), (1.2, .4), (1.55, 1.2), (1.1, 1.45), (.4, .9)], 3), foam), (loop([(0, .05), (.4, -.75), (.95, -.8), (1.15, -.3), (.8, .1)], 3), pink)):
            if k > 0: plate(pts, at, u, Z, .10, tile, cream, .05, ply)
            else: plate([(-x, y) for x, y in pts][::-1], at, -u, Z, .10, tile, cream, .05, ply)
    part('BP_DuckWings', 'duck', old('P', .1, -.35, 10.95))
    g = old('P', -.05, -2.90, 2.98)
    for x in (-1.45, 1.45): pipe([g + V((x, 0, .35)), g + V((x, 0, -.25))], .05, cream, 6)
    box(g - Z * 1.18, (3.8, .08, 2.05), card, 0); picture(g - Z * 1.18 + F * .045, X, Z, 3.8, 2.05, moth)
    part('BP_MothSign', 'moth_sign', g)


# ---------------------------------------------------------------- boards

def boards():
    q = V((-14.9, -2.3, 0))
    d = V((.28, -1, 0)).normalized()
    u = Z.cross(d)
    for s in (-1, 1):
        rod(q + u * s * 2.03 - Z * .5, q + u * s * 2.03 + Z * 5.35, .16, navy, 12, .03); ball(q + u * s * 2.03 + Z * 5.45, .24, amber, 12, 7)
        lat(q + u * s * 2.03, Z, [(-.3, .40), (.10, .40), (.2, .3), (.3, .18)], steel, 14)
    c = q + Z * 3.35
    box(c, (3.8, 3.8, .26), rub, .06, (u, Z, d), .25)
    picture(c + d * .14, u, Z, 3.6, 3.6, chart); picture(c - d * .14, -u, Z, 3.6, 3.6, thanks)
    part('BZ_Chart', 'root')
    o = V((0, -5.25, 16.3))
    for s in (-1, 1): rod(o + X * s * 1.6, o + X * s * 1.6 - Z * 1.3, .07, steel, 8); ring(o + X * s * 1.6, X, .20, .06, gold, 14, 6)
    c = o - Z * 3.35
    box(c, (4.6, .22, 4.6), navy, .06, radius=.25); picture(c + F * .125, X, Z, 4.4, 4.4, out_)
    part('BZ_Out', 'out', o)


# ---------------------------------------------------------------- bzzt

def jag(a, b, seed, wild=.16, n=9):
    """The zigzag of a flash from a to b."""
    a, b, R = V(a), V(b), random.Random(seed)
    u, v, w = frame(b - a)
    L = (b - a).length
    return [a] + [a.lerp(b, (k + R.uniform(-.25, .25)) / n) + (u * R.uniform(-1, 1) + v * R.uniform(-1, 1)) * L * wild * (.5 + .5 * sin(pi * k / n)) for k in range(1, n)] + [b]


def flash(a, b, seed, thick=.17, wild=.12, n=9, twigs=3):
    pts = jag(a, b, seed, wild, n)
    R = random.Random(seed + 99)
    r = [thick * (1.15 - .6 * k / n) for k in range(n + 1)]
    pipe(pts, r, glint, 5)
    pipe([p + V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1))) * thick * 2.6 for p in jag(a, b, seed, wild, n)], [q * .75 for q in r], lilac if seed % 3 else sky, 5)
    for _ in range(twigs):
        k = R.randrange(2, n - 1)
        d = ((V(b) - V(a)).normalized() + V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.7, .7))) * .9).normalized()
        pipe(jag(pts[k], pts[k] + d * (V(b) - V(a)).length * R.uniform(.14, .26), seed + 7 * k, .2, 4), [thick * .6, thick * .5, thick * .4, thick * .3, .02], lilac if k % 2 else glint, 5)


def splash(p, r, seed):
    """Where it hits the ground."""
    R = random.Random(seed)
    slab(V(p) + Z * .08, X, Y, Z, starpoly(r, r * .42, 7), .10, glint); slab(V(p) + Z * .04, X, Y, Z, starpoly(r * 1.4, r * .62, 9), .06, violet)
    for _ in range(4): a = R.uniform(0, tau); pipe(jag(V(p) + Z * .2, V(p) + polar(a) * r * 1.5 + Z * R.uniform(.5, 1.6), seed + 3, .2, 3), [.08, .07, .05, .02], lilac, 5)


def zap():
    # two sets of flashes, so the clips can jump from one to the other
    for half, spots in enumerate((((-150, 12.6), (-118, 9.5), (-92, 13.8), (-64, 10.2), (-34, 13.0), (62, 11.0), (96, 13.0), (128, 10.6)), ((-138, 9.8), (-106, 12.6), (-78, 9.4), (-50, 13.6), (-24, 14.2), (48, 13), (82, 10), (112, 12.4)))):
        for k, (a, far) in enumerate(spots):
            d = polar(radians(a))
            start_ = d * (WIDE + .2) + Z * (10.0 + 1.5 * ((k * 2 + half) % 4))
            hit = d * far
            flash(start_, hit + Z * .15, 11 + 20 * half + k, .20, .11, 10, 3)
            splash(hit, .85, 50 + k + 10 * half)
        flash(BALL, V((-WIDE * .92, -.8, 14.4 + half)), 300 + half, .16, .16, 5, 1)
        for k in range(3):
            a = radians((-130, -90, -52)[k] + 20 * half)
            flash(polar(a) * 5.0 + Z * 18.2, polar(a) * 9.5 + Z * (24.5 - k), 400 + k + 5 * half, .14, .13, 7, 2)
        part('BZ_Zap_' + 'AB'[half], 'zap_' + 'ab'[half], HEART)
    ball(HEART, (4.5, 4.5, 5.3), HALO, 36, 20)
    part('BZ_Burst', 'burst', HEART)
    # a small one all the time, between his hand and the lamp
    for half in (0, 1):
        flash(BALL, V((-WIDE * .95, -.6, 14.6 + .5 * half)), 210 + half, .085, .2, 5, 0)
        part('BZ_Spark_' + 'AB'[half], 'spark_' + 'ab'[half], BALL)
    # smoke from a finger and two aerials
    R = random.Random(5)
    for k in (1, 2, 3):
        for _ in range(5): ball(V((R.uniform(-.3, .3), R.uniform(-.2, .2), R.uniform(-.3, .4))), R.uniform(.26, .44), fleece, 10, 6)
        part('BZ_Smoke_%d' % k, 'smoke_%d' % k)


amberish, copper_, out_ = T['hazard'], T['orange'], T['out']                         # hazard and out are signs, these names say what is meant here
amberish = T['gold']
TRIM = {'LW_Body': .8, 'LW_Neck': .7, 'LW_Head': .8, 'BP_Lifebuoy': .7}              # two towers in one: their small round parts have triangles to spare


def build():
    PARTS.clear()
    towers.borrow(ART, PARTS)
    materials()
    start()
    for name, keep in TRIM.items():
        o = PARTS[name][0]
        bpy.context.view_layer.objects.active = o
        o.modifiers.new('lighter', 'DECIMATE').ratio = keep
        bpy.ops.object.modifier_apply(modifier='lighter')
    for piece in (stand, lamp, roof, things, cable, livewire, wings, feelers, boards, zap): piece()
