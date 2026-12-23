"""Every piece of the Car Wash. build() fills PARTS with name: (object, bone).

The tower stands on a pair of linked squares: 8 x 8 m each, middles 18 m apart along X. Riptide has the square at -X, Gusto the one at +X,
and the car drives between them along Y, in at the front (-Y) and out at the back.
"""
import os

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/kit.py', encoding='utf8').read())

BIG = 1.1
RIPTIDE = Matrix.Translation((-9.75, 0, 0)) @ Matrix.Scale(BIG, 4)      # from the axes of the water cannon to this tower
GUSTO = Matrix.Translation((9.75, 0, 0)) @ Matrix.Scale(BIG, 4)         # from the axes of the giant fan to this tower
DECK = 10.0                                                             # top of the roof the tub stands on
BRUSH = V((4.1, -3.55, 0))                                              # middle of the standing brushes
ROLLER = V((0, .4, 7.6))                                                # middle of the brush over the lane
SHOULDER = {'L': V((-3.6, .3, 15.2)), 'R': V((2.3, .3, 15.3))}
UPPER, LOWER = 4.1, 4.1                                                 # length of the arms in the tub
WRIST = {'L': V((1.25, 0, .95)), 'R': V((-1.95, .05, .35))}             # seen from the middle of the sponge and from the pinching fingers
EYES = {}                                                               # lid -> middle, size, direction it looks


def eyeball(name, low, high, matrix):
    """Middle and size of an eye that is already there, from its own vertices. low and high are in the old tower's axes."""
    import numpy as np
    o = PARTS[name][0]
    bm = bmesh.new()
    bm.from_mesh(o.data)
    back = matrix.inverted() @ o.matrix_world
    for g in islands(bm):
        p = np.array([back @ v.co for v in g])
        if len(g) == 312 and (p.min(0) > np.array(low)).all() and (p.max(0) < np.array(high)).all():
            a = np.c_[2 * p, np.ones(len(p))]
            x = np.linalg.lstsq(a, (p ** 2).sum(1), rcond=None)[0]
            bm.free()
            return V(x[:3]), float((x[3] + (x[:3] ** 2).sum()) ** .5)
    raise ValueError(name)


def moved(first, matrix):
    """Moves what was built since vertex number first."""
    G.vs[first:] = [matrix @ p for p in G.vs[first:]]


# ---------------------------------------------------------------- the two of them

def riptide():
    def drop(n, a, b):                                                  # the water in his mouth: the shower head sits there now
        return 'nozzle' in n and a.y < -5.5 and b.x - a.x < 1.9
    borrow('water-cannon', {'01 • Dock and accumulator': ('RT_Dock', 'root'), '02 • Slew carriage [Z]': ('RT_Carriage', 'riptide_yaw'), '03 • Riptide nozzle [X]': ('RT_Nozzle', 'riptide_head')}, RIPTIDE, drop)
    lighten('RT_Dock', .68)
    space(RIPTIDE)
    c = V((0, 0, 12.02))
    at = lambda y: c + V((0, y, 0))
    # shower head
    first = len(G.vs)
    lat(at(-5.35), F, [(0, 1.18), (.18, 1.36), (.42, 1.40), (.62, 1.62), (.86, 2.18), (1.05, 2.42), (1.30, 2.50), (1.42, 2.42)], chrome, 36, False)
    ring(at(-6.72), F, 2.40, .15, aqua, 40, 8)
    lat(at(-6.62), F, [(0, 2.32), (.10, 2.24), (.22, 1.5), (.27, .4)], white, 36)
    for n, r in ((1, 0), (6, .56), (12, 1.10), (18, 1.68)):
        for i in range(n):
            a = tau * i / n + r
            p = at(-6.80 + .05 * (r / 1.68) ** 2) + V((r * cos(a), 0, r * sin(a)))
            lat(p, F, [(0, .135), (.10, .115), (.17, .06)], aqua, 8)
    for a in range(6): bolt(at(-5.62) + V((1.5 * cos(a * pi / 3), 0, 1.5 * sin(a * pi / 3))), F, .09, gold)
    moved(first, Matrix.Translation(at(-5.35)) @ Matrix.Diagonal((.90, 1, .90, 1)) @ Matrix.Translation(-at(-5.35)))
    part('CW_ShowerHead', 'riptide_head', c)
    # the last drop, always about to fall
    lat(at(-6.70) + V((0, 0, -2.08)), -Z, [(0, .03), (.10, .10), (.26, .19), (.40, .20), (.52, .13), (.57, .02)], aqua, 12)
    part('CW_Drop', 'riptide_drop', at(-6.70) + V((0, 0, -2.0)))
    # water, only while he rinses
    r = random.Random(3)
    for n, q in ((6, .45), (12, 1.0), (18, 1.55)):                      # every hole has its jet, broken up into long drops
        for i in range(n):
            a = tau * i / n + q
            d = V((cos(a) * .13 * q, -1, sin(a) * .13 * q)).normalized()
            p, h = at(-6.9) + V((q * cos(a) * .9, 0, q * sin(a) * .9)), r.uniform(0, .5)
            path = lambda t: p + d * t + V((0, 0, -.034 * t * t))
            while h < 8.5:
                long = r.uniform(1.1, 2.1) if h > 1 else 2.4
                wide = .075 + .011 * h
                join([[path(h + long * k) + wide * w_ * (X * cos(tau * j / 5) + Z * sin(tau * j / 5)) for j in range(5)] for k, w_ in ((0, .25), (.35, .8), (.75, 1.15), (1, .3))], white if r.random() < .35 else aqua, 5)
                h += long + r.uniform(.25, .8)
    part('CW_Water', 'riptide_water', at(-6.75))
    # shower cap, pulled over his fin
    m = V((0, .95, 12.9))
    up = V((0, .34, 1)).normalized()
    u, v, w = frame(up)
    n, rows = 48, []
    for h, rad, frill in ((-.62, 2.38, .16), (-.40, 2.30, .09), (-.24, 2.12, 0), (-.08, 2.30, .03), (.30, 2.62, .05), (.85, 2.72, .045), (1.40, 2.50, .035), (1.78, 2.14, .028), (2.10, 1.62, .018), (2.32, 1.08, .010), (2.43, .55, 0), (2.46, .05, 0)):
        row = []
        for i in range(n):
            a = tau * i / n
            k = rad * (1 + frill * sin(a * 12)) * (1 + .02 * sin(a * 3 + h * 2))
            fin = 1.0 * max(0, 1 - abs(h - 1.75) / 1.2) * max(0, cos(a - pi / 2)) ** 6
            row.append(m + w * (h + fin * .5) + (u * cos(a) * .95 + v * sin(a)) * k)
        rows.append(row)
    join(rows, T['cap'], n, True, False, rep=1.5, colors=lambda i, j: cuff if j < 2 else T['cap'])
    ring(m + w * -.24, w, 2.12, .10, white, 40, 6)
    part('CW_Cap', 'riptide_cap', m + w * -.3, 60)
    for s in 'LR':
        k = 1 if s == 'L' else -1
        c0, size = eyeball('RT_Nozzle', (.8 if k > 0 else -2, -2.1, 12.0), (2 if k > 0 else -.8, -.7, 13.4), RIPTIDE)
        lid('RT_Lid_' + s, 'riptide_lid_' + s, c0, size * 1.07, V((k * .80, -.60, .05)), eyelid, RIPTIDE)
    space()


def lid(name, bone, middle, size, gaze, tile, matrix):
    """Half a ball that is folded up behind the eye. Turning it by 96 degrees about its hinge closes the eye."""
    g = V(gaze).normalized()
    hinge = g.cross(Z).normalized()
    open_ = Matrix.Rotation(radians(118), 3, hinge) @ g
    if open_.z < 0:
        hinge = -hinge
        open_ = Matrix.Rotation(radians(118), 3, hinge) @ g
    u, v, w = frame(open_)
    n, k = 24, 7
    ts = [radians(-2 + 91 * j / k) for j in range(k + 1)]
    f = lambda t, q: [middle + (w * sin(t) + (u * cos(tau * i / n) + v * sin(tau * i / n)) * cos(t)) * (size - q) for i in range(n)]
    G.sub = (.42, .55, .58, .75)                                        # a calm bit of the paint, or it shows streaks that meet in the middle
    join([f(ts[2], .06), f(ts[0], .06)] + [f(t, 0) for t in ts], tile, n, cap=False)
    G.sub = None
    # lashes, only seen when the eye is closed
    back = Matrix.Rotation(radians(96), 3, hinge)
    side = Z.cross(g).normalized()
    low = lambda a, e, q=1.0: middle + back @ ((g * cos(radians(a)) + side * sin(radians(a))) * cos(radians(e)) + Z * sin(radians(e))) * size * q
    sag = lambda a: -10 - 17 * cos(radians(a * 1.35))
    pipe([low(a, sag(a), 1.01) for a in range(-54, 55, 12)], [.03, .05, .06, .065, .07, .07, .065, .06, .05, .03], rub, 6)
    for a in (-44, -22, 0, 22, 44): rod(low(a, sag(a)), low(a * 1.25, sag(a) - 15, 1.10), .042, rub, 5, 0, .012)
    pts = f(ts[0], -.01)
    pipe(pts, .035, rub, 5, True)
    part(name, bone, middle)
    EYES[bone] = -hinge


def gusto():
    names = dict(Base='root', Pedestal='root', Yaw='gusto_yaw', Scarf='gusto_yaw', ScarfTail='gusto_scarf', Tilt='gusto_head', Shroud='gusto_head', Cage='gusto_head', Rotor='gusto_rotor', Face='gusto_head', Brows='gusto_brows')
    borrow('giant-fan', {'GF_' + k: ('GF_' + k, b) for k, b in names.items()}, GUSTO)
    lighten('GF_Pedestal', .7)
    space(GUSTO)
    # the moustache, waxed: twice as wide and proud of it
    for s in (-1, 1):
        curl = [V((s * (3.72 - (.80 - .10 * k) * cos(k * .62)), -1.95 - .03 * k, 15.05 + (.80 - .10 * k) * sin(k * .62))) for k in range(0, 8)]
        curl = [V((s * 7.44 - p.x, p.y, p.z)) for p in curl]           # opens outwards, rolls in over the top
        pts = [V((s * -.10, -2.10, 12.92)), V((s * .75, -2.36, 12.55)), V((s * 1.8, -2.34, 12.38)), V((s * 2.9, -2.15, 12.72)), V((s * 3.9, -2.0, 13.5)), V((s * 4.42, -1.95, 14.35))] + curl
        rad = [.20, .60, .66, .54, .40, .30] + [.255, .235, .21, .185, .16, .14, .12, .11]
        q = catmull(pts, 4)
        rr = smooth1(rad, 4)
        pipe(q, rr, hair, 14, up=Y, flat=1, mod=lambda i, t: 1 + .055 * sin(t * tau * 7))
        ball(q[-1], .19, gold, 12, 7)
        if s > 0: ball((0, -2.34, 12.92), .30, gold, 16, 9)
        part('CW_Moustache_%s' % 'RL'[s > 0], 'gusto_moustache_%s' % 'RL'[s > 0], (s * .3, -2.0, 12.8), 60)
    for s in (-1, 1):                                                   # so shiny that it sparkles
        p = V((s * 4.35, -2.75, 14.7))
        for turned, size in ((0, .85), (pi / 4, .42)):
            i = len(G.vs)
            star_ = [(size if k % 2 == 0 else size * .16, turned + k * pi / 4) for k in range(8)]
            G.vs.extend([p + V((a * sin(b), .02 * (turned > 0), a * cos(b))) for a, b in star_] + [p + V((0, -.07, 0)), p + V((0, .09, 0))])
            for k in range(8):
                face([i + (k + 1) % 8, i + k, i + 8], bulb, smooth=False)
                face([i + k, i + (k + 1) % 8, i + 9], bulb, smooth=False)
        part('CW_Sparkle_%s' % 'RL'[s > 0], 'sparkle_%s' % 'RL'[s > 0], p)
    # towel turban
    r = random.Random(5)
    soft([((0, .35, 15.0), (2.45, 1.45, .95)), ((0, .35, 15.75), (1.95, 1.35, .95)), ((.25, .3, 16.5), (1.25, 1.05, .8))], towel, .30, 5, rep=1)
    for z, a, b, th, lean in ((14.62, 2.42, 1.45, .46, .10), (15.12, 2.30, 1.42, .44, -.13), (15.62, 2.02, 1.32, .42, .15), (16.1, 1.62, 1.16, .38, -.16)):
        pts = [V((a * cos(tau * i / 26), .35 + b * sin(tau * i / 26), z + lean * 1.6 * cos(tau * i / 26 + .4))) for i in range(26)]
        pipe(pts, [th * (1 + .08 * sin(i * 1.7)) for i in range(26)], towel, 10, True)
    # the twist on top falls over to one side
    pts = catmull([(.2, .3, 16.4), (.45, .2, 17.2), (1.15, .1, 17.75), (2.0, .1, 17.6), (2.55, .15, 16.9), (2.75, .2, 16.1)], 3)
    pipe(pts, smooth1([.72, .66, .56, .46, .40, .20], 3), towel, 12, mod=lambda i, t: 1 + .10 * sin(t * tau * 3 + i * .5))
    part('CW_Turban', 'gusto_turban', (0, .35, 14.6), 60)
    for s in 'LR':
        k = 1 if s == 'L' else -1
        c0, size = eyeball('GF_Face', (.1 if k > 0 else -2.1, -1.8, 12.7), (2.1 if k > 0 else -.1, -.3, 14.7), GUSTO)
        lid('GF_Lid_' + s, 'gusto_lid_' + s, c0, size * 1.09, V((k * .05, -1, .05)), red, GUSTO)
    space()


# ---------------------------------------------------------------- the wash between them

def gantry():
    # legs: chrome rails for the brush that goes up and down, and painted ones at the exit
    for s in (-1, 1):
        x = 5.28 * s
        rod((x, .4, .1), (x, .4, 9.5), .21, chrome, 16)
        rod((x, 3.5, .1), (x, 3.5, 9.5), .26, cream, 14)
        for z in (2.2, 3.9, 5.6, 7.3): rod((x, 3.5, z), (x, 3.5, z + .85), .275, pink, 14)
        for y in (.4, 3.5):
            box((x, y, .12), (.95, .95, .9), navy, .08)
            for a in range(4): bolt((x + .34 * cos(a * pi / 2 + pi / 4), y + .34 * sin(a * pi / 2 + pi / 4), .57), Z, .08)
            lat((x, y, .57), Z, [(0, .37), (1.25, .37), (1.33, .30)], hazard, 16, rep=1)
        beam((x, .55, 1.6), (x, 3.35, 5.2), (.16, .16), steel)
        beam((x, .55, 8.9), (x, 3.35, 5.4), (.16, .16), steel)
        beam((x, .35, 7.7), (x, -3.2, 9.55), (.30, .30), navy, .05)      # holds the corner with the standing brush
        ring((x, .4, 9.35), Z, .30, .09, gold, 16, 6)
    # roof
    box((0, -.3, DECK - .22), (11.7, 8.7, .44), navy, .08)
    box((0, -.3, DECK - .5), (11.3, 8.3, .14), teal, .03)
    for y in (-4.62, 4.02):
        box((0, y, DECK - .22), (11.9, .12, .30), T['check'], .02)
    for x in (-5.9, 5.9): box((x, -.3, DECK - .22), (.10, 8.5, .30), cream, .02)
    for x in range(-5, 6, 2):
        for y in (-4.70, 4.10): bolt((x, y, DECK - .22), (0, y, 0), .07, gold)
    part('CW_Gantry', 'root')


def sign():
    y = -4.35
    poly = [(-5.55, -1.35), (5.55, -1.35)] + [(5.55 * cos(t) if abs(cos(t)) > .96 else 5.55 * cos(t), 1.05 + .62 * sin(t)) for t in [pi * k / 16 for k in range(17)]]
    at = V((0, y, DECK + 1.42))
    grow = lambda k, up=0: [(x * k, (z * (1 + (k - 1) * 3.4))) for x, z in poly]
    slab(at, X, Z, F, grow(1.035), .44, cream, .06, side=cream)
    slab(at + F * .10, X, Z, F, poly, .40, pink, .04, side=pink)
    slab(at + F * .16, X, Z, F, grow(.93), .40, navy, .03, side=navy)
    letters('CAR WASH', at + F * .47 + Z * .05, 1.72, .34, (cream, red), 8.9)
    # lamps all the way round
    line_, spots = [V((x, z)) for x, z in grow(.983)], []
    total = sum((line_[i] - line_[i - 1]).length for i in range(len(line_)))
    n = 38
    i, left = 0, 0.
    for k in range(n):
        want = total * k / n
        run = 0
        for i in range(len(line_)):
            a, b = line_[i], line_[(i + 1) % len(line_)]
            if run + (b - a).length > want:
                spots.append(a.lerp(b, (want - run) / (b - a).length))
                break
            run += (b - a).length
    for p in spots:
        q = at + X * p.x + Z * p.y + F * .30
        lat(q, F, [(0, .15), (.06, .15)], gold, 10)
    part('CW_Sign', 'root')
    for k, p in enumerate(spots):
        q = at + X * p.x + Z * p.y + F * .36
        ball(q + F * .05, .13, bulb, 8, 4)
    part('CW_Bulbs', 'root')
    # props at the back
    for x in (-4.4, 0, 4.4): beam((x, y + .2, DECK + 2.0), (x, y + 1.7, DECK + .02), (.16, .16), steel)
    # the way out
    box((0, 3.98, DECK + 1.2), (9.6, .30, 2.4), cream, .08)
    picture((0, 4.14, DECK + 1.2), -X, Z, 9.3, 2.15, T['thanks'])
    for x in (-4.0, 4.0): beam((x, 3.9, DECK + 1.6), (x, 2.7, DECK + .02), (.16, .16), steel)
    part('CW_ExitSign', 'root')
    # GO or WAIT, under the roof
    c = V((0, -4.45, 8.72))
    for x in (-.8, .8): rod(c + V((x, 0, .5)), c + V((x, 0, .95)), .07, steel, 8)
    box(c, (3.3, .62, 1.12), navy, .10, radius=.2)
    box(c + F * .30, (3.45, .10, 1.26), yellow, .03)
    box(c + F * .34, (3.2, .10, 1.02), dark, .02)
    letters('GO', c + F * .40 + X * -.78, .56, .04, (T['steel'],) * 2)
    letters('WAIT', c + F * .40 + X * .72, .46, .04, (T['steel'],) * 2, 1.42)
    part('CW_Light', 'root')
    letters('GO', c + F * .42 + X * -.78, .58, .10, (go, go))
    part('CW_LightGo', 'light_go', c + X * -.78 + F * .36)
    letters('WAIT', c + F * .42 + X * .72, .48, .10, (T['wait'],) * 2, 1.46)
    part('CW_LightWait', 'light_wait', c + X * .72 + F * .36)


def brushes():
    paints = {'L': [cloth_pink, cloth_pink, cloth_white], 'R': [cloth_aqua, cloth_aqua, cloth_white]}
    for s, k in (('L', -1), ('R', 1)):
        p = V((BRUSH.x * k, BRUSH.y, 0))
        brush(p + Z * .42, p + Z * 9.15, .34, 1.52, 17, 17, paints[s], 7 + k, white, 2.0 * k, .16)
        lat(p + Z * .30, Z, [(0, .22), (.06, .36), (.2, .36)], gold, 16)
        part('CW_Brush_' + s, 'brush_' + s, p + Z * 5)
        lat(p + Z * 9.12, Z, [(0, .55), (.12, .72), (.36, .72), (.42, .60)], yellow, 24)       # its motor
        ring(p + Z * 9.32, Z, .72, .06, navy, 24, 6)
        for a in range(8): bolt(p + Z * 9.2 + V((.73 * cos(a * pi / 4), .73 * sin(a * pi / 4), 0)), V((cos(a * pi / 4), sin(a * pi / 4), 0)), .07, navy)
        part('CW_Motor_' + s, 'root')
    a, b = ROLLER - X * 4.28, ROLLER + X * 4.28
    brush(a, b, .42, 1.88, 15, 20, [cloth_yellow, cloth_pink, cloth_white, cloth_aqua], 21, white, 1.5)
    part('CW_Roller', 'roller', ROLLER)
    for s in (-1, 1):                                                   # the carriages on the rails
        c = ROLLER + X * 5.28 * s
        rod(c + Z * -.55, c + Z * .55, .34, yellow, 16, .05)
        lat(c - X * .25 * s, -X * s, [(0, .30), (.35, .42), (.62, .42), (.72, .3)], navy, 18)
        for z in (-.45, .45): ring(c + Z * z, Z, .35, .06, navy, 18, 6)
    part('CW_Carriage', 'roller_lift', ROLLER)
    # felt strips that pat you dry
    r = random.Random(12)
    rod((-5.1, 2.85, 9.36), (5.1, 2.85, 9.36), .12, steel, 10)
    n = 15
    for i in range(n):
        x = -4.62 + 9.24 * i / (n - 1)
        tile = (cloth_pink, cloth_white, cloth_aqua, cloth_yellow)[i % 4]
        long, y = r.uniform(3.6, 4.2), 2.85 + (.13 if i % 2 else -.13)
        rows = [[V((x + dx + .05 * sin(t * 5 + i), y + dy + .10 * sin(t * 6 + i * 2) * t, 9.42 - long * t)) for dx, dy in ((-.33, -.035), (.33, -.035), (.33, .035), (-.33, .035))] for t in (1, .75, .5, .25, 0)]
        join(rows, tile, 4, True)
    part('CW_Curtain', 'curtain', (0, 2.85, 9.36), 30)


def tub():
    """A bath on the roof. Nobody has ever seen who is in it."""
    c = V((0, .1, DECK))
    n = 44

    def oval_(a, b, z, lip=0.):
        return [c + V((a * (abs(cos(q)) ** .8) * (1 if cos(q) > 0 else -1), b * (abs(sin(q)) ** .86) * (1 if sin(q) > 0 else -1), z + lip * abs(cos(q)) ** 2)) for q in [tau * i / n for i in range(n)]]
    outer = [oval_(a, b, z, l) for a, b, z, l in ((2.5, 1.2, .72, 0), (3.5, 1.75, .85, 0), (4.0, 2.15, 1.4, .05), (4.25, 2.42, 2.3, .12), (4.45, 2.62, 3.3, .25), (4.6, 2.75, 3.85, .35))]
    join(outer, porcelain, n, True, True, colors=lambda i, j: aqua if j < 2 else porcelain)
    join([oval_(4.45, 2.6, 3.9, .35), oval_(4.2, 2.35, 3.0, .3)], porcelain, n, True, False)
    pipe(oval_(4.62, 2.78, 3.95, .35), .20, gold, 10, True)
    for sx in (-1, 1):                                                  # lion feet
        for sy in (-1, 1):
            p = c + V((sx * 3.1, sy * 1.55, 0))
            pipe([p + V((-sx * .25, -sy * .2, 1.25)), p + V((sx * .22, sy * .1, .85)), p + V((sx * .12, sy * .08, .35)), p + V((sx * .28, sy * .16, .20))], [.34, .30, .20, .30], gold, 10)
            for t in (-.16, 0, .16): ball(p + V((sx * .42 - t * sy * .4, sy * .28 + t * sx, .15)), (.15, .15, .14), gold, 8, 5)
    # Riptide fills it
    q = catmull([(-7.3, 2.2, 7.6), (-6.6, 2.6, 9.4), (-6.0, 2.9, 11.4), (-5.3, 2.4, 13.6), (-4.7, 1.6, 14.75), (-4.0, 1.1, 14.75), (-3.7, 1.0, 14.1)], 5)
    pipe(q, .30, teal, 12)
    for i in (3, 9, 15, 20): lat(q[i], q[i + 1] - q[i], [(-.12, .36), (.12, .36)], gold, 14)
    part('CW_Tub', 'root', angle=40)
    r = random.Random(4)
    blobs = []
    for i in range(30):
        a, k = tau * i * .618, (i / 30) ** .5
        blobs.append(((4.0 * k * cos(a), .1 + 2.15 * k * sin(a), 14.25 + 1.75 * (1 - k * k) + r.uniform(-.15, .25)), r.uniform(.75, 1.15) * (1.12 - .35 * k)))
    # it runs over: down the front onto the sign, and at both ends
    for x, y, down, size in ((-3.7, -2.9, 1.5, 1.0), (-2.3, -3.0, .5, .8), (-.7, -3.05, 1.0, .9), (1.0, -3.0, .4, .8), (2.6, -3.0, 1.35, 1.0), (3.9, -2.8, .6, .8),
                             (-4.95, .3, 1.9, .95), (5.0, -.2, 1.5, .95), (-3.1, 3.05, 1.3, .9), (-1.2, 3.15, .4, .8), (.5, 3.15, 1.6, 1.0), (3.0, 3.05, .8, .85)):
        blobs += [((x * .97, y * .94, 14.35), .72 * size), ((x, y, 14.35 - .5 * down), .60 * size), ((x + .06, y * 1.02, 14.35 - .8 * down), .56 * size), ((x + .05, y * 1.04, 14.35 - 1.08 * down), .66 * size)]
        blobs += [((x + .45 * size, y, 14.4), .5 * size), ((x - .42 * size, y, 14.2), .46 * size)]
    for i in range(26):                                                 # lumps
        a, k = i * 2.4, ((i + .5) / 26) ** .5
        blobs.append(((4.2 * k * cos(a), .1 + 2.3 * k * sin(a), 14.95 + 1.9 * (1 - k * k) + r.uniform(0, .35)), r.uniform(.42, .74)))
    soft(blobs, foam, .22, 1, colors=lambda p, n_: shade if n_.z < -.35 else foam)
    thinner(6000)
    part('CW_Foam', 'foam', (0, 0, 14.1), 80)
    # periscope: whoever it is, they can see you
    p = V((.55, -.15, 0))
    rod(p + Z * 15.2, p + Z * 18.35, .27, brass, 16)
    for z in (16.6, 17.5): ring(p + Z * z, Z, .28, .06, gold, 16, 6)
    pipe([p + Z * 18.2, p + Z * 18.62, p + V((0, -.12, 18.95)), p + V((0, -.5, 19.08)), p + V((0, -.95, 19.08))], [.27, .30, .33, .36, .42], brass, 16)
    ring(p + V((0, -.97, 19.08)), F, .42, .08, gold, 20, 6)
    lat(p + V((0, -.93, 19.08)), F, [(0, .40), (.07, .33), (.11, .16), (.12, .02)], lens, 20)
    shell(p + V((0, -.62, 19.08)), (.56, .56, .56), pink, 20, 88, 18, 5)        # with a cap of its own
    part('CW_Periscope', 'periscope', p + Z * 15.2)


# ---------------------------------------------------------------- the arms

def elbow(s, h, pole):
    d = h - s
    L = min(d.length, (UPPER + LOWER) * .999)
    w = d.normalized()
    a = (UPPER ** 2 - LOWER ** 2 + L * L) / (2 * L)
    q = V(pole) - s
    q = (q - w * q.dot(w)).normalized()
    return s + w * a + q * max(0, UPPER ** 2 - a * a) ** .5


# where the hands are while nothing is posed
REST_HAND = {'L': V((-8.4, -1.6, 17.2)), 'R': V((5.35, -2.4, 16.4))}
POLE = {'L': V((-5.5, .5, 24)), 'R': V((2.5, 2.6, 24))}
REST_WRIST = {s: REST_HAND[s] + WRIST[s] for s in 'LR'}
ELBOW = {s: elbow(SHOULDER[s], REST_WRIST[s], POLE[s]) for s in 'LR'}


def arms():
    for s in 'LR':
        a, e, h = SHOULDER[s], ELBOW[s], REST_WRIST[s]
        n = 9
        pipe([a.lerp(e, k / n) for k in range(n + 1)], [.44 - .05 * k / n + (.035 if k % 2 else 0) * (k > 5) for k in range(n + 1)], glove, 16)
        ball(e, .41, glove, 16, 9)
        d = (e - a).normalized()
        ring(a + d * 1.75, d, .46, .15, cuff, 24, 8)                      # the end of the glove, just above the foam
        lat(a + d * 1.6, d, [(-.3, .40), (0, .56), (.16, .52)], cuff, 24, False)
        part('CW_Arm_' + s, 'arm_' + s, a, 60)
        pipe([e.lerp(h, k / n) for k in range(n + 1)], [.40 - .03 * k / n + (.03 if k % 2 else 0) * (k < 4) for k in range(n + 1)], glove, 16)
        ball(h, .37, glove, 14, 8)
        part('CW_Forearm_' + s, 'forearm_' + s, e, 60)
    # left: a sponge as big as a surfer
    h = REST_HAND['L']
    space(Matrix.Translation(h))
    f = lambda *p: [V(q) for q in p]
    shapes = [((.2, 0, .82), (.80, .76, .36)), (V((.6, 0, .86)), WRIST['L'], .40, .34)]
    for y, k in ((-.60, .92), (-.20, 1.06), (.20, 1.04), (.60, .90)):
        a, b, c, d = f((-.25, y, .80), (-.90 * k, y * 1.05, .76), (-1.24 * k, y * 1.05, .44), (-1.26 * k, y * 1.05, -.02))
        shapes += [(a, b, .235, .225), (b, c, .225, .215), (c, d, .215, .20)]
    a, b, c = f((.55, -.55, .80), (.42, -1.02, .46), (.12, -1.05, -.02))
    shapes += [(a, b, .26, .235), (b, c, .235, .20)]
    soft(shapes, glove, .085, 4)
    thinner(2600)
    part('CW_Hand_L', 'hand_L', (0, 0, 0), 70)
    k = 5
    rows = []
    poly = rect(2.35, 1.75, .38, 4)
    for z, e in ((-.22, -.10), (-.16, 0), (.10, .03), (.42, .02), (.56, -.10)):
        rows.append([V((x * (1 + e * .5) + .02 * sin(9 * y), y * (1 + e * .5) + .02 * sin(8 * x), z)) for x, y in poly])
    join(rows, sponge, len(poly), True)
    join([[V((x * .99, y * .99, z)) for x, y in poly] for z in (-.42, -.22)], scour, len(poly), False)
    part('CW_Sponge', 'hand_L', (0, 0, 0), 50)
    # right: two fingers for the moustache, the others keep well out of it
    space(Matrix.Translation(REST_HAND['R']))
    shapes = [((-1.28, .05, .62), (.62, .40, .62), (0, -20, 0)), (V((-1.5, .05, .5)), WRIST['R'], .40, .34)]
    for pts, w in ((((-.90, -.10, 1.02), (-.36, -.16, .86), (-.02, -.20, .16)), .20), (((-1.05, -.20, .30), (-.52, -.34, -.10), (-.03, -.16, -.10)), .215),
                   (((-1.02, .10, 1.12), (-.52, .12, 1.52), (.05, .06, 1.62)), .20), (((-1.24, .24, 1.18), (-.92, .30, 1.78), (-.42, .26, 2.12)), .19), (((-1.52, .34, 1.08), (-1.50, .44, 1.72), (-1.28, .44, 2.28)), .175)):
        a, b, c = f(*pts)
        shapes += [(a, b, w * 1.12, w * 1.03), (b, c, w * 1.03, w * .92)]
    soft(shapes, glove, .085, 4)
    thinner(2600)
    part('CW_Hand_R', 'hand_R', (0, 0, 0), 70)
    space()


# ---------------------------------------------------------------- everything around it

def ground():
    # arrows for the car
    for y in (-4.05, 3.85):                                             # the map has a brass ring in the middle, so the lane leaves it free
        slab((0, y, -.12), X, Y, Z, rect(4.7, 3.1, .25, 2), .52, navy, .03)
        picture((0, y, .146), X, Y, 4.4, 2.9, lane, (0, .34, 1, 1))
    # shampoo
    p = V((-12.65, -4.75, 0))
    lat(p, Z, [(-.3, .92), (.06, .98), (.16, 1.0), (.5, 1.0), (.55, 1.0)], aqua, 28)
    n, i = 28, len(G.vs)                                                 # the label, twice around the bottle
    G.vs.extend([p + V((1.0 * sin(tau * k / n), -1.0 * cos(tau * k / n), z)) for z in (.54, 2.62) for k in range(n)])
    for k in range(n):
        a = k / n
        u0, u1 = (a * 2 + .30) % 1, (a * 2 + .30) % 1 + 2 / n
        face([i + k, i + (k + 1) % n, i + n + (k + 1) % n, i + n + k], shampoo, [(u0, 0), (u1, 0), (u1, 1), (u0, 1)])
    lat(p, Z, [(2.60, 1.0), (2.85, .94), (3.05, .70), (3.16, .42), (3.28, .40)], aqua, 28)
    lat(p + Z * 3.24, Z, [(0, .48), (.05, .52), (.40, .52), (.46, .44)], yellow, 22)
    rod(p + Z * 3.6, p + Z * 4.2, .13, white, 12)
    pipe([p + V((.32, .2, 4.28)), p + V((0, 0, 4.30)), p + V((-.45, -.28, 4.30)), p + V((-.82, -.51, 4.22)), p + V((-.95, -.59, 4.0))], [.24, .27, .19, .15, .12], yellow, 12)
    ball(p + V((-.97, -.60, 3.86)), (.12, .12, .19), soap, 10, 7)
    # what it costs
    p = V((13.2, -4.95, 0))
    for x in (-1.2, 1.2): rod(p + V((x, .12, -.6)), p + V((x, .12, 1.4)), .11, chrome, 10)
    box(p + V((0, 0, 2.75)), (3.35, .24, 3.35), yellow, .05, (X, Y, Z))
    picture(p + V((0, -.125, 2.75)), X, Z, 3.15, 3.15, menu)
    for x in (-1.2, 1.2): ball(p + V((x, .0, 4.5)), .14, gold, 10, 6)
    # the tin
    first = len(G.vs)
    c = V((0, 0, 1.18))
    lat(c + Y * .42, F, [(0, 1.10), (.05, 1.16), (.46, 1.16)], wood, 36)
    lat(c + Y * .02, F, [(-.04, 1.22), (.0, 1.26), (.36, 1.26), (.42, 1.20)], gold, 36)
    sticker(c + F * .425, F, 2.30, 2.30, T['wax'], True)
    moved(first, Matrix.Translation((7.15, -4.85, 0)) @ Matrix.Rotation(radians(-14), 4, 'Z') @ Matrix.Rotation(radians(-20), 4, 'X'))
    # careful
    p = V((-6.75, -5.15, 0))
    for s in (-1, 1):
        d = V((-.25, -s, .28)).normalized()
        u = Z.cross(d).normalized()
        v = d.cross(u)
        m = p + V((0, -s * .38, .98))
        slab(m, u, v, d, [(-.72, -1.02), (.72, -1.02), (.56, 1.02), (-.56, 1.02)], .10, yellow, .03)
        i = len(G.vs)
        G.vs.extend([m + d * .055 + u * x + v * z for x, z in ((-.66, -.94), (.66, -.94), (.51, .94), (-.51, .94))])
        face([i, i + 1, i + 2, i + 3], wet, [(0, 0), (1, 0), (1, 1), (0, 1)], False)
    part('CW_Things', 'root', angle=40)
    # a badge on the sign that nobody can miss
    c = V((5.75, -5.0, DECK + 3.05))
    n = 18
    t = Matrix.Rotation(radians(12), 3, 'Y')
    slab(c, t @ X, t @ Z, F, [((1.25 if k % 2 == 0 else 1.04) * cos(pi * k / n), (1.25 if k % 2 == 0 else 1.04) * sin(pi * k / n)) for k in range(2 * n)], .22, red, .03)
    sticker(c + F * .115, F, 1.98, 1.98, T['free'], True, t @ Z)
    part('CW_FreeWax', 'free_wax', c + Y * .1)
    # foam where the brushes touch the ground, and more of it round the feet
    r = random.Random(8)
    blobs = []
    for s in (-1, 1):
        for i in range(13):
            a, k = i * 2.4, (i / 13) ** .5
            blobs.append(((s * 4.25 + 1.55 * k * cos(a) * .82, -3.7 + 1.7 * k * sin(a), .02), (r.uniform(.45, .8) * (1.15 - .45 * k),) * 2 + (r.uniform(.28, .52) * (1.2 - .5 * k),)))
    for x, y, k in ((-11.6, -4.3, .62), (-13.55, -4.1, .55), (-12.0, -5.55, .42), (-10.4, -4.5, .5), (5.4, 3.0, .6), (-5.4, 3.2, .7), (8.2, -4.7, .42), (-5.6, .6, .55), (5.65, .7, .5)):
        blobs += [((x, y, .02), (k, k, k * .62)), ((x + .5 * k, y + .6 * k, .0), (k * .7, k * .7, k * .5)), ((x - .7 * k, y + .3 * k, .0), (k * .6, k * .6, k * .42))]
    soft(blobs, foam, .18, 1, colors=lambda p, n_: shade if n_.z < .12 else foam)
    thinner(2600)
    part('CW_FoamGround', 'root', angle=80)
    # and on him, where the sponge has been
    space(RIPTIDE)
    soft([((0, -1.55, 13.92), (.75, .7, .42)), ((-.72, -1.7, 13.66), .42), ((.66, -1.35, 13.75), .46), ((-.1, -2.35, 13.62), (.55, .5, .34)), ((-1.02, -.85, 13.75), .40), ((.25, -.8, 14.2), .46), ((-.55, -2.75, 13.4), .28)], foam, .13, 1)
    part('CW_FoamHead', 'riptide_head', angle=80)
    space()
    bubbles('CW_Bubbles_1', 'bubbles_1', (0, 0, 15.6), [(-3.2, -1.2, 16.3, .42), (-1.5, -.6, 17.3, .62), (1.9, -1.2, 16.6, .36), (3.6, -.4, 17.0, .5)])
    bubbles('CW_Bubbles_2', 'bubbles_2', (0, 0, 15.6), [(-4.6, -1.0, 16.0, .34), (-.4, -1.4, 16.8, .44), (3.0, .3, 17.5, .66), (1.2, .6, 16.2, .30)])
    bubbles('CW_Bubbles_3', 'bubbles_3', (0, -3.6, 1.0), [(-5.0, -4.6, 1.5, .34), (-3.3, -4.9, 2.2, .46), (4.9, -4.8, 1.8, .42), (3.4, -4.7, 1.3, .26), (-12.0, -5.2, 2.2, .3)])


def build():
    materials()
    riptide()
    gusto()
    gantry()
    sign()
    brushes()
    tub()
    arms()
    ground()
