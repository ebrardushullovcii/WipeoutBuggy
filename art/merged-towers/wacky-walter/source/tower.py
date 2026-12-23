"""Every piece of Wacky Walter. build() fills PARTS with name: (object, bone).

The tower stands on a pair of linked squares: 8 x 8 m each, middles 18 m apart along X. Gusto blows into his left leg on the square at -X,
Big Phony into the other one at +X, and the road goes through between them along Y.
"""
import os

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/kit.py', encoding='utf8').read())
towers = _load('walter_towers', HERE + '/towers.py')

# ---- Walter at rest: lines through the middle of his tubes. moves.py bends them
HIPS, HEAD_AT = 14.9, 8.7                                               # height of the hips; the head starts this far above them
LINES = {
    'spine': Line([(0, 0, HIPS + k * .5) for k in range(19)]),
    **{'arm_' + n: Line([(s * (1.65 + k * .5), 0, HIPS + 6.5) for k in range(25)]) for n, s in (('L', -1), ('R', 1))},
    'leg_L': Line(bezier((-9, 0, 9.85), (-9, 0, 15.0), (-4.4, 0, 14.0), (-1.1, 0, HIPS + .8))),
    'leg_R': Line(bezier((9, 0, 11.05), (9, 0, 15.6), (4.6, 0, 14.2), (1.1, 0, HIPS + .8))),
    'tie': Line([(0, -2.14 - .05 * k, HIPS + 7.55 - k * .45) for k in range(11)])}
HAIR = 6
CROWN = HIPS + 13.7                                                     # where the hair starts, before the head grows
BIG = Matrix.Translation((0, 0, HIPS + 8.1)) @ Matrix.Scale(1.2, 4) @ Matrix.Translation((0, 0, -HIPS - 8.1))      # you see his face from the other end of the map
for _k in range(HAIR):
    _d = polar(tau * (_k + .5) / HAIR)
    LINES['hair_%d' % _k] = Line([BIG @ (V((0, 0, CROWN)) + _d * (1.72 + .16 * j) + Z * (.36 * j)) for j in range(10)], front=_d)
JOINTS = {'spine': [0, 1.5, 3, 4.5, 6, 7.4, HEAD_AT], **{'arm_' + n: [1.5 * k for k in range(9)] for n in 'LR'},
          **{'leg_' + n: [LINES['leg_' + n].long * k / 7 for k in range(8)] for n in 'LR'},
          'tie': [0, 1.5, 3.0], **{'hair_%d' % k: [0, 1.5, 3.0] for k in range(HAIR)}}
PALM = 2.6                                                             # how much bigger than Big Phony's his gloves are
EYES = {'L': (V((-1.02, -1.28, HIPS + 11.95)), 1.22), 'R': (V((.98, -1.34, HIPS + 12.05)), 1.02)}     # before the head grows
MOUTH_AT = HIPS + 9.75
SPINE = LINES['spine']


def mix(points, x):
    """A smooth line through (x, y) points."""
    for (a, p), (b, q) in zip(points, points[1:]):
        if x <= b:
            t = max(0, (x - a) / (b - a))
            return p + (q - p) * t * t * (3 - 2 * t)
    return points[-1][1]


waist = lambda s: mix([(-.1, 2.35), (1.6, 2.08), (4.2, 2.16), (6.3, 2.22), (8.0, 1.80), (8.05, 1.62), (9.3, 1.98), (11.4, 2.12), (13.7, 1.86)], s)
sleeve_wide = lambda s: mix([(0, 1.18), (2, 1.14), (7, 1.02), (10.6, .94), (11.4, 1.12), (12.1, 1.04)], s)
shoulder = lambda s: sleeve_wide(max(0, s)) * max(.02, 1 - (min(0, s) / 1.05) ** 2) ** .5         # round at the start, because it shows when he lifts his arms


def leg_wide(s, long, foot):
    return mix([(0, foot), (.8, foot * .93), (2.6, 1.42), (long * .55, 1.30), (long, 1.38)], s)


def skin(angle, s, off=0):
    """A point on his jacket or his face. Angle 0 is the front, + is the side of +X, s metres above his hips."""
    return SPINE.on(s, angle, waist(s) + off)


# ---------------------------------------------------------------- Walter

def body():
    sock(SPINE, waist, 0, 8.0, plaid, 56, .2, (1.7, 3.6, 5.5), wide=2, tall=2.6)
    hem(SPINE, waist(0), 0, navy, .10, 56)
    lat((0, 0, HIPS), Z, [(-.75, .25), (-.62, 1.0), (-.30, 1.65), (.1, 2.2)], tealcloth, 32, True)       # the seat of his trousers
    # shirt, lapels and buttons are printed on, like the jacket. He couldn't afford a real one
    top, low = 7.95, 3.0
    v_neck = lambda s: .66 * max(0, (s - low) / (top - low)) ** .85
    sheet(lambda u, v: skin((2 * u - 1) * v_neck(low + (top - low) * v), low + (top - low) * v, .035), 10, 18, shirt)
    for k in (-1, 1):
        edge = lambda v, w: v_neck(low - .25 + (top - low + .25) * v) + w * (.10 + .34 * sin(pi * min(1, v * 1.02) ** 1.3) ** .8)
        f = lambda u, v, k=k: skin(k * edge(v, u if k > 0 else 1 - u), low - .25 + (top - low + .25) * v, .05 + .05 * sin(pi * u))
        sheet(f, 5, 18, navy)
        pts = [f(1 if k > 0 else 0, j / 18) for j in range(19)]
        pipe(pts, .045, gold, 5)
    for s in (2.35, 1.35):
        p = skin(0, s, .04)
        lat(p, F, [(0, .20), (.08, .22), (.15, .19), (.17, .10)], gold, 16)
    # pockets, a pink handkerchief and his name
    for k in (-1, 1):
        sheet(lambda u, v: skin(k * .95 + (u - .5) * .62, 1.25 + .34 * v, .05), 6, 1, navy)
    sheet(lambda u, v: skin(.92 + (u - .5) * .42, 5.35 + .22 * v, .06), 5, 1, navy)
    for a, h in ((.82, .55), (.93, .72), (1.04, .5)):
        sheet(lambda u, v: skin(a + (u - .5) * .16 * (1 - v), 5.5 + h * v, .075), 3, 3, hairpink)
    sheet(lambda u, v: skin(-.98 + (u - .5) * .80, 5.0 + 1.05 * v, .10), 8, 3, name)
    pipe([skin(-.98 + (x - .5) * .80, 5.0 + 1.05 * y, .09) for x, y in [(j / 8, 0) for j in range(9)] + [(1, .5)] + [(1 - j / 8, 1) for j in range(9)] + [(0, .5)]], .05, red, 5, True)
    # collar
    for k in (-1, 1):
        sheet(lambda u, v: skin(k * (.10 + (u if k > 0 else 1 - u) * .95), 8.12 - (.25 + .62 * (1 - (u if k > 0 else 1 - u)) ** 1.2) * (1 - v), .16 - .10 * v), 8, 4, white, back=white)
    hem(SPINE, 1.88, 8.1, white, .15, 48)
    part('WW_Body', 'spine*')


def tie_():
    line = LINES['tie']
    wide_ = lambda s: mix([(0, .24), (.5, .30), (3.6, .62), (3.9, .60), (4.5, .03)], s)
    for side in (1, -1):
        sheet(lambda u, v: line.at(4.5 * v)[0] + X * side * (2 * u - 1) * wide_(4.5 * v) + F * (.09 + .05 * side + .06 * (1 - (2 * u - 1) ** 2) * side), 6, 18, tie, lambda u, v: (u, 1 - v))
    part('WW_Tie', 'tie*')
    ball((0, -2.22, HIPS + 7.66), (.42, .27, .33), tie, 14, 8)
    part('WW_Knot', 'spine*')


def arms():
    for n, k in (('L', -1), ('R', 1)):
        line = LINES['arm_' + n]
        sock(line, shoulder, -1.02, 10.7, plaid, 36, .2, (2.0, 4.2, 6.4, 8.6), wide=1, tall=2.6)
        sock(line, lambda s: sleeve_wide(s) + .05, 10.55, 12.05, shirt, 36, .25)
        hem(line, sleeve_wide(10.6) + .02, 10.6, navy, .08, 36)
        hem(line, sleeve_wide(12.05) + .03, 12.0, white, .09, 36)
        q = line.on(11.3, 0, sleeve_wide(11.3) + .04)
        lat(q, F, [(0, .20), (.09, .22), (.16, .14)], gold, 14)
        part('WW_Arm_' + n, 'arm_%s*' % n)


def gloves(hands):
    """Big Phony's own gloves, blown up. Fingers point away from him, palms to the front."""
    for n, k in (('L', -1), ('R', 1)):
        me, _ = hands['L' if k > 0 else 'R']                            # with the thumb up
        at, _ = LINES['arm_' + n].at(12.0)
        # in the old mesh the fingers run along -Z, the palm looks to -Y
        turn_ = Matrix.Rotation(-k * pi / 2, 4, 'Y')
        me.transform(turn_ @ Matrix.Scale(PALM, 4) @ Matrix.Translation((0, 0, .08)))
        me.name = 'WW_Hand_' + n
        o = bpy.data.objects.new('WW_Hand_' + n, me)
        bpy.context.scene.collection.objects.link(o)
        o.location = at
        PARTS['WW_Hand_' + n] = (o, 'walter_hand_' + n)


def legs():
    for n, foot in (('L', 2.42), ('R', 2.55)):
        line = LINES['leg_' + n]
        wide_ = lambda s: leg_wide(s, line.long, foot)
        stripes = lambda i, s: tealcloth if int((line.long - s) / 1.18) % 2 else creamcloth
        sock(line, wide_, 0, line.long, tealcloth, 44, 1.18 / 6, (2.36, 4.72, 7.08, 9.44), stripes, 1, 2.36)
        hem(line, foot, 0, navy, .13, 44)
        part('WW_Leg_' + n, 'leg_%s*' % n)
    # belts hold the trousers on the fan
    at = V((-9, 0, towers.FAN))
    for i in range(10):
        d = polar(tau * (i + .5) / 10)
        if d.y < -.9: continue
        a, b = at + d * 3.42 + Z * 1.70, at + d * 2.5 + Z * 2.62
        u = Z.cross(d)
        mid = (a + b) / 2 + (d + Z) * .10
        pipe([a - d * .1 - Z * .1, a, mid, b, b + Z * .30 - d * .10], .10, red, 6, flat=2.0, up=u)
        box(mid, (.46, .34, .10), gold, .03, (u, (b - a).normalized(), u.cross((b - a).normalized())))
    part('WW_Belts', 'gusto')


def head():
    G.XF = BIG
    sock(SPINE, waist, 8.06, 13.7, T['skin'], 56, .2, (), wide=1, tall=5.75)
    # the open end, where all the air comes out
    hem(SPINE, waist(13.7), 13.7, hairorange, .13, 56)
    lat((0, 0, HIPS), Z, [(13.72, 1.80), (13.3, 1.70), (12.9, .1)], hairred, 40, False)
    for k in (-1, 1):
        sheet(lambda u, v: skin(k * 1.12 + .26 * (2 * u - 1) * sqrt(max(0, 1 - (2 * v - 1) ** 2)), 10.35 + .46 * (2 * v - 1), .025), 8, 8, blush, lambda u, v: (.5 + (u - .5) * sqrt(max(0, 1 - (2 * v - 1) ** 2)), v))
    ball(skin(0, 10.98, .16), (.42, .40, .36), hairorange, 18, 12)
    for n, k in (('L', -1), ('R', 1)):                                  # googly eyes. Nobody can look away from googly eyes
        c, r = EYES[n]
        ball(c, r, white, 32, 18)
        d = V((k * .20, -1, .04)).normalized()
        ring(c + d * r * .22, d, r * .985, r * .085, navy, 36, 8)
    part('WW_Head', 'walter_head')
    for n in 'LR':
        c, r = EYES[n]
        for size, tile, off, x, z in ((.60, rub, .02, 0, 0), (.17, glint, .045, -.22, .25), (.08, glint, .045, .20, -.20)):
            cap = lambda u, v: c + (lambda px, pz: V((px, -sqrt(max(.01, (r + off) ** 2 - px * px - pz * pz)), pz)))(r * (x + size * v * cos(-tau * u)), r * (z + size * v * sin(-tau * u)))
            sheet(cap, 28 if tile == rub else 14, 4, tile, lambda u, v: (.5 + .45 * v * cos(tau * u), .5 + .45 * v * sin(tau * u)))
        part('WW_Pupil_' + n, 'walter_pupil_' + n, c)
    for n, k, z, lean in (('L', -1, 13.42, .10), ('R', 1, 13.30, -.02)):
        pts = [skin(k * (.12 + .62 * t), z + .30 * sin(pi * t) + lean * t - .1, .42 - .22 * t) for t in [j / 12 for j in range(13)]]
        pipe(pts, [.05 + .17 * sin(pi * (.06 + .88 * j / 12)) ** .6 for j in range(13)], navy, 10)
        part('WW_Brow_' + n, 'walter_brow_' + n, skin(k * .43, z, .3))
    grin()
    G.XF = None


def grin():
    """The happiest mouth on the coast."""
    W_ = .82
    up = lambda t: 9.95 + .52 * t * t
    low = lambda t: 8.72 + (up(1) - 8.72) * abs(t) ** 2.6
    at = lambda t, s, off: skin(W_ * t, s, off)
    sheet(lambda u, v: at((2 * u - 1) * .985, low((2 * u - 1) * .985) + (up((2 * u - 1) * .985) - low((2 * u - 1) * .985)) * v, .03), 24, 6, mouth)
    for i in range(8):                                                  # one gold tooth, he has had it from Big Phony
        t0, t1 = (-.80 + .2 * i + .008), (-.80 + .2 * (i + 1) - .008)
        long = min(.52, .60 * (up((t0 + t1) / 2) - low((t0 + t1) / 2)))
        sheet(lambda u, v: at(t0 + (t1 - t0) * (u * (1 - .16 * (1 - v)) + .08 * (1 - v)), up(t0 + (t1 - t0) * u) - long * (1 - v), .06 + .10 * sin(pi * min(1, .12 + v * .8)) * sin(pi * (.12 + .76 * u)) ** .5), 5, 4, gold if i == 5 else tooth)
    sheet(lambda u, v: at(.40 * (2 * u - 1) * sqrt(max(0, 1 - (1 - v) ** 2 * .4)), low(.40 * (2 * u - 1)) + .10 + .46 * v * sqrt(max(0, 1 - (2 * u - 1) ** 2)), .05 + .16 * sin(pi * v) * sin(pi * u)), 12, 6, tongue)
    lip = lambda f: [at(2 * j / 28 - 1, f(2 * j / 28 - 1), .06) for j in range(29)]
    pipe(lip(up), [.09 + .06 * (1 - abs(2 * j / 28 - 1) ** 3) for j in range(29)], red, 10)
    pipe(lip(low), [.09 + .10 * (1 - abs(2 * j / 28 - 1) ** 3) for j in range(29)], red, 10)
    for k in (-1, 1): ball(at(k, up(1), .06), .13, red, 10, 6)
    part('WW_Mouth', 'walter_mouth', skin(0, MOUTH_AT - HIPS, 0))


def hair():
    """Strips of cloth that dance in the wind from below."""
    R = random.Random(8)
    paint = (hairorange, hairred, hairpink)
    G.XF = BIG
    for k in range(HAIR):
        line = LINES['hair_%d' % k]
        for j in range(3):
            a = tau * (k + .5) / HAIR + (j - 1) * tau / HAIR / 3
            d, side = polar(a), polar(a + pi / 2)
            long, w = R.uniform(2.6, 3.6), R.uniform(.30, .38)
            sway, lean = R.uniform(0, 6), R.uniform(.38, .72)

            def at(u, v):
                q = V((0, 0, CROWN - .12)) + d * (1.76 + lean * long * v ** 1.5 + .10 * sin(6 * v + sway)) + Z * long * v * (1 - .12 * v)
                return q + side * (2 * u - 1) * w * (1 - .15 * v) * (1 if v < .93 else .55) + side * .16 * sin(5 * v + sway) * v
            sheet(at, 2, 12, paint[(k * 3 + j) % 3], back=paint[(k * 3 + j) % 3])
        inner = V((0, 0, CROWN - .5)) + polar(tau * (k + .5) / HAIR) * .75                  # one more on the inside, or you look into an empty head
        d = polar(tau * (k + .5) / HAIR)
        side = d.cross(Z)
        for q, c in ((0, paint[(k + 1) % 3]), (.55, paint[k % 3])):
            sheet(lambda u, v: inner - d * q + side * ((2 * u - 1) * .40 + q) + d * .5 * v * v + Z * (2.5 - q) * v + side * .14 * sin(5 * v + k), 2, 10, c, back=c)
        part('WW_Hair_%d' % k, 'hair_%d*' % k)
    G.XF = None


# ---------------------------------------------------------------- the car dealer

def bunting(a, b, sag, count, seed=0):
    """Little flags on a line, as at every car dealer."""
    a, b = V(a), V(b)
    line = [a.lerp(b, t / 24) - Z * sag * 4 * (t / 24) * (1 - t / 24) for t in range(25)]
    pipe(line, .035, white, 5)
    walk = Line(line)
    for k in range(count):
        s = walk.long * (k + .5) / count
        p, q = walk.at(s - .30)[0], walk.at(s + .30)[0]
        i = len(G.vs)
        G.vs.extend([p, q, (p + q) / 2 - Z * .82 + Y * .05 * (-1) ** k] * 2)          # each side has its own points
        c = (red, gold, tealcloth, white, hairpink)[(k + seed) % 5]
        face([i, i + 1, i + 2], c, [(.1, .9), (.9, .9), (.5, .1)], False)
        face([i + 5, i + 4, i + 3], c, [(.5, .1), (.9, .9), (.1, .9)], False)


def board(duck):
    """EVERYTHING MUST GO. Into the sea."""
    c, y = -16.9, -1.6
    for k in (-1, 1):
        rod((c + k * 1.75, y + .22, 0), (c + k * 1.75, y + .22, 8.3), .15, navy, 10)
        lat((c + k * 1.75, y + .22, 0), Z, [(0, .50), (.12, .52), (.22, .30), (.3, .18)], navy, 16)
        ball((c + k * 1.75, y + .22, 8.4), .24, gold, 12, 8)
    box((c, y, 3.45), (4.7, .30, 4.7), gold, .06, radius=.18)
    picture((c, y - .16, 3.45), X, Z, 4.45, 4.45, must)
    picture((c, y + .16, 3.45), -X, Z, 4.45, 4.45, made)
    t = radians(-5)
    u, w = X * cos(t) + Z * sin(t), Z * cos(t) - X * sin(t)
    q = V((c + .35, y - .24, 1.72))
    box(q, (3.5, 1.16, .07), cardboard, 0, (u, w, F))
    picture(q + F * .045, u, w, 3.4, 1.06, sea)
    for k in (-1, 1): bolt(q + u * k * 1.55 + w * .4 + F * .05, F, .08, red)
    # his name on top
    box((c, y, 7.05), (5.6, .36, 2.1), navy, .08, radius=.3)
    box((c, y - .05, 7.05), (5.3, .36, 1.8), red, .06, radius=.25)
    letters('WACKY', .72, .20, (gold, navy), lambda x, z, out: V((c + x, y - .22 - out, 7.48 + z)), 3.1)
    letters("WALTER'S", .74, .20, (white, navy), lambda x, z, out: V((c + x, y - .22 - out, 6.62 + z)), 4.5)
    edge = [(x, z) for x, z in rect(5.45, 1.95, .28, 3)]
    run = Line([V((c + x, y - .20, 7.05 + z)) for x, z in edge + edge[:1]])
    for k in range(26): ball(run.at(run.long * k / 26)[0], .085, amber, 8, 5)
    part('WW_Board', 'root')
    o = bpy.data.objects.new('WW_Duck', duck)                           # he moved, because somebody stands on his place now
    bpy.context.scene.collection.objects.link(o)
    o.location = (c + .2, y + .05, 8.0)
    o.rotation_euler.z = .12
    PARTS['WW_Duck'] = (o, 'duck')


CAR = [(.015, .20), (.03, .36), (.06, .52), (.22, .60), (.33, .86), (.38, .92), (.68, .92), (.73, .86), (.80, .60), (.95, .54), (.985, .42), (.985, .20), (.90, .19), (.875, .09), (.82, .03), (.755, .03), (.70, .09), (.675, .18),
       (.345, .18), (.32, .09), (.265, .03), (.20, .03), (.145, .09), (.12, .19)]


def lot():
    """A real car. Totally."""
    c, W_, H_ = V((17.4, -2.4, 0)), 6.0, 3.0
    t = radians(12)
    u, n = X * cos(t) + Y * sin(t), -Y * cos(t) + X * sin(t)
    pts = [((x - .5) * W_, y * H_) for x, y in reversed(CAR)][::-1]
    pts = pts if sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(pts, pts[1:] + pts[:1])) > 0 else pts[::-1]
    slab(c, u, Z, n, pts, .14, ply)
    i = len(G.vs)
    G.vs.extend([c + u * x + Z * z + n * .075 for x, z in pts])
    wide_face(range(i, i + len(pts)), car, [(x / W_ + .5, z / H_) for x, z in pts])
    for k in (-1, 1):                                                   # two planks and a sandbag hold it up
        a, b = c + u * k * 1.5 - n * .08 + Z * 2.0, c + u * k * 1.6 - n * 1.6 + Z * .05
        beam(a, b, (.26, .12), ply, 0)
        ball(b + Z * .16, (.5, .34, .2), cardboard, 10, 6)
    q = c + u * 1.95 + n * .16 + Z * 2.62
    star_ = [((.95 if j % 2 else .74) * cos(tau * j / 28), (.95 if j % 2 else .74) * sin(tau * j / 28)) for j in range(28)]
    slab(q, u, Z, n, star_, .08, red)
    picture(q + n * .05, u, Z, 1.22, 1.22, price)
    # the sign under his belly
    for x in (-1.2, 1.2): rod((9 + x, -2.90, 2.35), (9 + x * .9, -2.7, 3.15), .03, rub, 5)
    t = radians(3)
    u, w = X * cos(t) + Z * sin(t), Z * cos(t) - X * sin(t)
    q = V((9, -2.95, 1.75))
    box(q, (3.5, 1.56, .08), cardboard, 0, (u, w, F))
    picture(q + F * .05, u, w, 3.4, 1.46, real)
    bunting((-5.35, -.7, 9.05), (5.35, -.55, 9.25), 1.15, 13)
    bunting((-12.75, -.7, 9.05), (-15.25, -1.4, 8.3), .35, 3, 2)
    part('WW_Lot', 'root')


KEY = V((15.35, -1.15, 11.0))                                           # where he holds the ring of the key


def key():
    """The key of the plywood car. It is as big as the car."""
    ring(KEY - Z * .34, F, .36, .06, white, 24, 6)
    p = KEY - Z * .78
    ring(p - Z * .42, F, .42, .13, gold, 24, 8)
    box(p - Z * 1.55, (.24, .20, 1.45), gold, .04)
    for z, w in ((1.95, .34), (1.62, .24), (2.16, .30)): box(p - Z * z + X * (.10 + w / 2), (w, .18, .17), gold, .03)
    t = p + V((-.52, -.12, -.78))
    pipe([KEY - Z * .66, KEY + V((-.35, -.1, -.85)), t + Z * .42], .03, white, 5)
    box(t, (.72, .92, .07), red, 0, (X, Z, F), .12)
    picture(t + F * .04, X, Z, .56, .56, price)
    part('WW_Key', 'key', KEY)


def build():
    PARTS.clear()
    materials()
    start()
    hands, duck = towers.borrow(ART, PARTS)
    for piece in (body, tie_, arms, legs, head, hair, lot, key): piece()
    gloves(hands)
    board(duck)
