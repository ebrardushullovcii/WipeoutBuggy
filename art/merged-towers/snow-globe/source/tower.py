"""The Snow Globe itself. build() fills PARTS: name -> (object, bone). Everything is modelled in the pose STAND of moves.py."""
import os
import random

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit.py'), encoding='utf8').read())
C, R = moves.CENTRE, moves.R
PENG, GUST = moves.PENGUIN, moves.GUSTO
front = lambda a: V((sin(radians(a)), -cos(radians(a)), 0))                  # a direction, in degrees from the front


# ---------------------------------------------------------------- the two old towers
def fringe(o):
    """The fan's scarf has its tassels stacked in the air next to its two ends. Here they hang on the ends."""
    sets, vs = loose(o.data), o.data.vertices
    middle = lambda s: sum((vs[i].co for i in s), V()) / len(s)
    knots, ends = [s for s in sets if len(s) == 30], []
    for tail in (sorted(s) for s in sets if len(s) == 84):                        # rows of four, the last row is the end
        a, b = (vs[tail[-4]].co + vs[tail[-1]].co) / 2, (vs[tail[-3]].co + vs[tail[-2]].co) / 2
        ends.append((a, b, ((a + b) / 2 - middle(tail[-8:-4])).normalized() * .1, []))
    for s in knots: min(ends, key=lambda e: ((e[0] + e[1]) / 2 - middle(s)).length)[3].append(s)
    for a, b, out, mine in ends:
        for k, s in enumerate(mine):
            step = a.lerp(b, (k + .5) / len(mine)) + out - middle(s)
            for i in s: vs[i].co += step


def old_towers():
    f = 'freezer'
    borrow(f, {'Core_Icebox': 'penguin_fridge', 'Core_Penguin_Yaw': 'penguin_head', 'Cap_Beanie': 'penguin_head', 'Core_Gimbal_Pitch': 'penguin_beak', 'Bill_ChillJet': 'penguin_beak'}, PENG)
    base = PARTS['Core_Penguin_Yaw'][0]
    tilt = moves.world('stand', 1)['penguin_head'] @ Matrix.Translation(-moves.NECK) @ PENG.inverted()       # his head already looks where it looks in STAND
    for n in ('Core_Penguin_Yaw', 'Cap_Beanie', 'Core_Gimbal_Pitch', 'Bill_ChillJet'): PARTS[n][0].data.transform(tilt)
    whole = tilt @ PENG
    for s, side in (('L', 1), ('R', -1)):
        q, t, *_ = moves.eye(side)
        q, t = whole @ q, whole @ t
        cut('Core_Penguin_Yaw', lambda m, n: n in (192, 130, 91) and (m - q).length < .95, 'penguin_lid_' + s)
        cut('Core_Penguin_Yaw', lambda m, n: n in (220, 60, 40) and (m - t).length < .62, 'penguin_eye_' + s)
    names = {'GF_Base': 'root', 'GF_Pedestal': 'root', 'GF_Yaw': 'gusto_yaw', 'GF_Scarf': 'gusto_yaw', 'GF_ScarfTail': 'gusto_scarf', 'GF_Tilt': 'gusto_head', 'GF_Shroud': 'gusto_head', 'GF_Cage': 'gusto_head',
             'GF_Rotor': 'gusto_rotor', 'GF_Face': 'gusto_head', 'GF_Moustache': 'gusto_head', 'GF_Brows': 'gusto_head'}
    borrow('giant-fan', names, GUST)
    fringe(PARTS['GF_ScarfTail'][0])
    inside = GUST.inverted()
    for s, side in (('L', 1), ('R', -1)):
        p = moves.fan_eye(side)[0]
        near = lambda m: (inside @ m - p).length < 1.4 and (inside @ m).x * side > 0
        cut('GF_Face', lambda m, n: near(m) and n in (180, 162, 70), 'gusto_eye_' + s)
        cut('GF_Brows', lambda m, n: near(m) and n == 192, 'gusto_lid_' + s)
        cut('GF_Brows', lambda m, n: near(m) and n == 156, 'gusto_brow_' + s)
        cut('GF_Moustache', lambda m, n: (inside @ m).x * side > .1, 'gusto_moustache_' + s)
    bpy.data.objects.remove(PARTS.pop('GF_Brows')[0])                                                      # nothing is left of it


# ---------------------------------------------------------------- the souvenir stand under the globe
BODY = [(.0, 6.15), (.42, 6.15), (.55, 6.02), (.62, 5.85), (1.0, 5.80), (1.12, 5.95), (1.34, 5.95), (1.46, 5.78), (2.2, 5.52), (3.2, 5.22), (4.1, 5.02), (4.6, 5.0), (4.74, 5.2), (5.02, 5.28), (5.22, 5.2), (5.3, 5.02), (5.3, 4.62), (5.12, 4.4), (4.9, 3.6), (4.82, 0.02)]
RIM = 5.3


def drip(a, r, z, w, seed):
    """Snow that hangs over an edge, with icicles."""
    q = random.Random(seed)
    d, u = front(a), front(a + 90)
    p = d * r + Z * z
    ball(p, (w, .34, .22), snow, 14, 6, (u, d, Z))
    for k in range(3):
        x = (k - 1) * w * .52 + q.uniform(-.1, .1)
        h = q.uniform(.45, 1.05)
        lat(p + u * x + d * .12 - Z * .06, -Z, [(0, .15), (h * .4, .11), (h * .8, .05), (h, .008)], ice, 7, False)


def stand():
    colours = [rub, rub, gold, gold, navy, gold, gold, gold, red, red, red, red, gold, ivory, ivory, gold, navy, navy, navy]
    lat(O, Z, BODY, red, 64, False, lambda i, j: (ivory if 8 <= j <= 10 and i % 8 == 0 else colours[j]), rep=4)
    for k in range(40):                                                       # warm lamps all around the rim
        d = front(9 * k + 4.5)
        rod(d * 5.18 + Z * 4.88, d * 5.34 + Z * 4.88, .15, gold, 8)
        ball(d * 5.38 + Z * 4.88, .125, bulb, 8, 5)
    for k in range(32): bolt(front(11.25 * k) * 5.92 + Z * 1.23, front(11.25 * k), .09, navy)
    for k, (a, w) in enumerate(((-62, .95), (-34, .7), (31, .62), (47, .9), (92, .8), (126, 1.0), (158, .8), (196, .95), (228, .7), (262, .9))): drip(a, 5.12, RIM + .02, w, k)
    part('SG_Stand', 'root')

    # WISH YOU WERE HERE
    z, h, r = 2.72, 2.5, 5.62
    for k in range(13):
        a = -35 + 70 * k / 13
        b = a + 70 / 13
        p0, p1 = front(a) * r, front(b) * r
        u = (p1 - p0).normalized()
        d = V((u.y, -u.x, 0))
        for zz, hh, dd in ((z, h, 0), (z + h / 2, .24, .1), (z - h / 2, .24, .1)): slab((p0 + p1) / 2 + Z * zz - d * (.17 - dd), u, Z, d, rect((p1 - p0).length + .02, hh, 0), .36, gold if dd else navy, .04 if dd else 0)
    for s in (-1, 1):
        d = front(35 * s)
        rod(d * (r - .05) + Z * (z - h / 2 - .1), d * (r - .05) + Z * (z + h / 2 + .1), .2, gold, 10, .05)
        for zz in (z - h / 2 - .1, z + h / 2 + .1): ball(d * (r - .05) + Z * zz, .27, gold, 10, 6)
    bent(z, h - .2, r + .035, -34, 0, wish_a, 8)
    bent(z, h - .2, r + .035, 0, 34, wish_b, 8)
    d = front(0)
    drip(-20, 5.62, z + h / 2 + .18, .72, 21)
    drip(24, 5.62, z + h / 2 + .18, .5, 22)
    part('SG_Plaque', 'root')


def music():
    """The wind-up key of a music box."""
    d = V((1, -1, 0)).normalized()
    p = d * 5.2 + Z * 2.7
    rod(p - d * .1, p + d * .42, .62, navy, 20, .06)
    rod(p + d * .3, p + d * .55, .45, gold, 18, .05)
    u = Z.cross(d)
    part('SG_KeyHole', 'root')
    k = V(moves.KEY)
    rod(k - d * .5, k + d * 1.35, .19, steel, 12, .03)
    rod(k + d * 1.0, k + d * 1.42, .32, gold, 14, .05)
    for s in (-1, 1):
        pts = [k + d * 1.5 + (u * cos(a) * s * 1.05 + u * s * 1.0 + d * sin(a) * .92 + d * .35) for a in [tau * q / 22 for q in range(22)]]
        pipe(pts, .235, gold, 9, True, flat=.8)
    ball(k + d * 1.45, .36, gold, 12, 8)
    part('SG_Key', 'key', moves.KEY)
    a = d * 5.86 + Z * 1.76
    slab(a, u, Z, d, rect(1.5, .78, .1), .34, navy, .03)
    picture(a + d * .178, u, Z, 1.4, .7, small, SMALL['key'])
    part('SG_KeySign', 'root')


def tiny(p, r, what):
    """A small souvenir: base, a ball of ice blue, and something in it."""
    p = V(p)
    lat(p, Z, [(0, r * .92), (r * .18, r * .95), (r * .24, r * .82), (r * .42, r * .72), (r * .5, r * .60)], red, 18, True, lambda i, j: gold if j == 1 else red)
    c = p + Z * r * 1.36
    ball(c - Z * r * .62, (r * .66, r * .66, r * .2), snow, 12, 5)
    if what == 'duck':
        ball(c - Z * r * .28, (r * .36, r * .46, r * .30), yellow, 12, 7)
        ball(c + Z * r * .16 - Y * r * .20, r * .27, yellow, 12, 7)
        lat(c + Z * r * .13 - Y * r * .42, F, [(0, r * .13), (r * .2, r * .07), (r * .22, .01)], orange, 8)
        for s in (-1, 1): ball(c + Z * r * .24 - Y * r * .41 + X * s * r * .11, r * .05, rub, 6, 4)
    if what == 'palm':
        pipe(catmull([c - Z * r * .6, c - Z * r * .1 + X * r * .1, c + Z * r * .32 + X * r * .02], 3), r * .08, trunk, 7)
        for k in range(6):
            d = polar(tau * k / 6 + .3)
            pipe(catmull([c + Z * r * .32, c + d * r * .34 + Z * r * .44, c + d * r * .62 + Z * r * .16], 3), smooth1([r * .05, r * .15, r * .01], 3), leaf if k % 2 else leafdark, 5, flat=.4, up=Z)
    if what == 'car':
        ball(c - Z * r * .30, (r * .5, r * .34, r * .16), orange, 12, 6)
        ball(c - Z * r * .10 + X * r * .06, (r * .22, r * .24, r * .16), navy, 10, 5)
        for x in (-1, 1):
            for y in (-1, 1): rod(c + X * x * r * .32 + Y * y * r * .24 - Z * r * .42, c + X * x * r * .32 + Y * y * r * .40 - Z * r * .42, r * .17, rub, 10)
    return c


def shop():
    """Souvenirs of the souvenir."""
    a = -54
    d, u = front(a), front(a + 90)
    c = d * 6.75 + Z * 1.9
    slab(c, u, d, Z, rect(4.1, 1.55, .3), .22, wood, .05, True)
    slab(c - Z * .2 + d * .02, u, d, Z, rect(3.8, 1.3, .2), .18, navy, .04)
    for s in (-1, 1):
        rod(c + u * s * 1.6 + d * .45 - Z * 1.9, c + u * s * 1.6 + d * .45 - Z * .2, .14, wood, 10)
        level_ = c + u * s * 1.6 + d * .45 - Z * 1.86
        rod(level_, level_ + Z * .2, .24, navy, 10, .04)
        rod(c + u * s * 1.6 - d * .9 - Z * .9, c + u * s * 1.6 + d * .4 - Z * .25, .1, steel, 8)
    slab(c + d * .86 - Z * .42, u, Z, d, rect(3.5, 1.02, .12), .12, navy, .03)
    picture(c + d * .925 - Z * .42, u, Z, 3.4, .94, small, SMALL['travel'])
    glass = [(tiny(c + u * x + Z * .11, .66, what), .66) for x, what in ((-1.36, 'palm'), (0, 'duck'), (1.36, 'car'))]
    drip(a - 14, 7.32, 2.05, .4, 31)
    part('SG_Shop', 'root')
    for p, r in glass: ball(p, r * .98, ice, 18, 10)
    part('SG_ShopGlass', 'root', soft='glass')
    for p, r in glass: shine(p, r * 1.0, -38, 50, 17, 8)
    part('SG_ShopShine', 'root', soft='air')


def pipes():
    """Cold from him, wind from him."""
    a, b = V((-8.7, .9, 2.3)), V((-5.3, .9, 2.3))
    rod(a, b, .55, orange, 18)
    for x in (-8.2, -6.0): rod(V((x - .16, .9, 2.3)), V((x + .16, .9, 2.3)), .72, navy, 18, .05)
    for x in (-7.5, -7.1, -6.7): rod(V((x - .06, .9, 2.3)), V((x + .06, .9, 2.3)), .62, ivory, 18, .02)
    for x, h in ((-7.75, .8), (-7.3, 1.15), (-6.9, .6), (-6.45, .9)): lat(V((x, .75, 1.85)), -Z, [(0, .15), (h * .5, .09), (h, .01)], ice, 7, False)
    ball(V((-7.1, .9, 2.85)), (.75, .42, .2), snow, 12, 6)
    p = catmull([(5.0, 1.0, 2.5), (6.1, 1.0, 2.75), (7.3, 1.0, 2.7), (8.9, 1.0, 2.2)], 6)
    n = len(p)
    pipe(p, .62, red, 18, colors=lambda i, j: red if (j // 2) % 2 else ivory, mod=lambda i, a: 1 + .05 * cos(pi * i))
    for q in (V((5.55, 1.0, 2.62)), V((8.35, 1.0, 2.40))): ring(q, X, .68, .13, navy, 20, 6)
    part('SG_Pipes', 'root')


def do_not_shake():
    p = V((8.1, -6.9, 0))
    d = V((.10, -1, .06)).normalized()
    u = Z.cross(d).normalized()
    v = d.cross(u)
    rod(p - Z * 1.0, p + Z * 2.5, .15, wood, 10)
    ball(p + Z * .05, (.75, .62, .34), snow, 14, 6)
    c = p + Z * 3.45 - Y * .18
    slab(c, u, v, d, rect(2.75, 2.75, .28), .2, navy, .05, True)
    picture(c + d * .104, u, v, 2.6, 2.6, shake)
    ball(c + v * 1.42, (1.15, .26, .19), snow, 14, 6, (u, d, v))
    ball(c + v * 1.40 + u * .7, (.5, .3, .24), snow, 10, 6, (u, d, v))
    part('SG_Shake', 'root')


# ---------------------------------------------------------------- the globe
def shine(c, r, az, el, wide, thick, n=9):
    """A curved white reflection on a ball, like in a cartoon."""
    c, base = V(c), len(G.vs)
    for k in range(n + 1):
        t = k / n
        a, w = radians(az), radians(thick) * sin(pi * min(.97, max(.03, t))) ** .55
        e = radians(el + wide * (t - .5) * 2)
        for s in (-1, 1):
            aa = a + s * w / max(.3, cos(e))
            G.vs.append(c + V((sin(aa) * cos(e), -cos(aa) * cos(e), sin(e))) * r)
    for k in range(n): face([base + 2 * k, base + 2 * k + 1, base + 2 * k + 3, base + 2 * k + 2], wind)


def ballpoint(deg, r=R):
    """distance from the axis and height for an angle from the top"""
    return r * sin(radians(deg)), r * cos(radians(deg))


def globe():
    H = moves.HOLE
    space(Matrix.Translation(C))
    n = 26
    lat(O, Z, [(ballpoint(137 - (137 - H) * k / n)[1], ballpoint(137 - (137 - H) * k / n)[0]) for k in range(n + 1)], ice, 64, False)
    part('SG_Glass', 'globe', soft='glass')
    space(Matrix.Translation(C))
    shine(O, R + .03, -44, 16, 31, 5.2, 14)
    shine(O, R + .03, -57, 22, 15, 1.6, 8)
    shine(O, R + .03, 52, -12, 13, 2.6, 8)
    part('SG_Shine', 'globe_shine', soft='air')
    space(Matrix.Translation(C))
    r, z = ballpoint(H)
    ring(Z * z, Z, r, .17, gold, 48, 8)                                       # the edge of the opening
    # collar and floor
    collar = [(-5.86, 3.5), (-6.12, 3.7), (-6.12, 4.24), (-5.98, 4.42), (-5.80, 4.44), (-5.72, 4.62), (-4.92, 4.98), (-4.80, 5.10), (-4.60, 5.12), (-4.50, 5.0), (-4.55, 4.86)]
    lat(O, Z, collar, gold, 64, False, lambda i, j: navy if j < 2 else ivory if j == 5 else gold)
    lat(O, -Z, [(5.86, 3.6), (6.0, 3.0), (6.02, .02)], navy, 48, False)
    i = len(G.vs)
    G.vs.extend([V((2.7 * cos(tau * k / 40), 2.7 * sin(tau * k / 40), -6.05)) for k in range(40)])
    face(list(range(i, i + 40))[::-1], bottom, [(.5 + .5 * cos(tau * k / 40), .5 + .5 * sin(tau * k / 40)) for k in range(40)][::-1], False)
    for a in (0, 120, 240): bent(-5.32, .62, 4.86 + .03, a - 25, a + 25, side, 8, lean=-.27)
    part('SG_Collar', 'globe')

    # a beach in winter
    space(Matrix.Translation(C))
    q = random.Random(4)
    e, f_ = 4.86, moves.FLOOR
    rows, m = [], 40
    for j in range(9):
        t = j / 8
        row = []
        for k in range(m):
            a = tau * k / m
            hill = .55 * exp(-((t * e * cos(a)) ** 2 + (t * e * sin(a) - 1.6) ** 2) / 5) + .12 * sin(3 * a + 1) * t * (1 - t) * 4
            shore = max(0, -sin(a)) * max(0, t - .45)                         # the sea is in front
            row.append(V((t * e * cos(a) if t else .01 * cos(a), t * e * sin(a) if t else .01 * sin(a), f_ + hill - .55 * shore)))
        rows.append(row)
    join(rows, snow, m, True, False, colors=lambda i, j: (water if j == 7 else sand if j == 6 else snow) if 22 <= i <= 37 and j >= 6 - (24 <= i <= 35) else snow)
    for k in range(9):
        a = radians(q.uniform(-20, 200))
        ball(V((cos(a) * 4.0, sin(a) * 4.0, f_ + .05)), (q.uniform(.5, .95), q.uniform(.4, .8), q.uniform(.2, .45)), snow, 12, 6)
    part('SG_Ground', 'globe')
    tank()
    beach()


def tank():
    """What every tourist came to see: the giant water tank, as a souvenir."""
    base = V((0, 1.6, moves.FLOOR + .35))
    space(Matrix.Translation(C + base) @ Matrix.Scale(1.0, 4))
    for k in range(8):
        d = polar(tau * (k + .5) / 8)
        rod(d * 1.42, d * 1.36 + Z * 1.05, .15, wood, 8)
    rod(Z * 0, Z * 1.05, 1.15, teal, 24)
    lat(O, Z, [(1.0, 1.62), (1.08, 1.7), (1.22, 1.7), (1.3, 1.6)], orange, 32)
    lat(O, Z, [(1.3, 1.4), (3.0, 1.4)], drum, 32, False)
    for k in range(10):
        d = polar(tau * (k + .5) / 10)
        rod(d * 1.42 + Z * 1.3, d * 1.42 + Z * 3.0, .055, orange, 6)
    ring(Z * 3.12, Z, 1.4, .27, red, 32, 9, lambda i, j: ivory if i % 8 < 2 else red)
    ball(Z * 3.25, (1.38, 1.38, .36), snow, 20, 7)
    for s in (-1, 1):
        c = V((s * .56, -1.36, 2.28))
        d = V((s * .18, -1, .02)).normalized()
        rod(c - d * .2, c + d * .1, .53, gold, 22, .04)
        sticker(c + d * .108, d, .96, .96, eye, True)
        pipe(catmull([c + V((-.42, -.05, .60 + .10 * s * 0)), c + V((0, -.13, .76)), c + V((.42, -.05, .60))], 4), smooth1([.03, .12, .03], 4), red, 8)
        rod(V((s * 1.75, .2, .1)), V((s * 1.75, .2, 3.0)), .15, orange, 10)
        rod(V((s * 1.75, .2, 3.0)), V((s * 1.25, .2, 3.3)), .15, orange, 10)
    box(V((0, -1.25, .5)), (.95, .5, .95), red, .06, radius=.12)
    box(V((0, -1.47, .42)), (.62, .14, .72), rub, .02, radius=.1)
    duck = V((.35, .1, 3.62))
    ball(duck + Z * .1, (.36, .44, .30), yellow, 12, 7)
    ball(duck + V((0, -.2, .52)), .27, yellow, 12, 7)
    lat(duck + V((0, -.42, .49)), F, [(0, .12), (.18, .07), (.2, .01)], orange, 8)
    for s in (-1, 1): ball(duck + V((s * .11, -.42, .60)), .045, rub, 6, 4)
    part('SG_Tank', 'globe')


def beach():
    f_ = moves.FLOOR
    # a palm tree that didn't expect this
    space(Matrix.Translation(C + V((-3.05, 1.0, f_))))
    top = V((-.25, -.2, 3.7))
    pipe(catmull([(0, 0, -.2), (.35, 0, 1.2), (.3, -.1, 2.5), top], 5), smooth1([.27, .21, .18, .15], 5), trunk, 10)
    for k in range(7):
        a = tau * k / 7 + .4
        d, l = polar(a), 1.55 if k % 2 else 1.85
        if (C + V((-3.05, 1, f_)) + top + d * l - C).length > R - .4: l *= .62
        pts = catmull([top, top + d * l * .5 + Z * .42, top + d * l * .92 - Z * .12, top + d * l - Z * .72], 4)
        pipe(pts, smooth1([.08, .34, .28, .02], 4), leaf if k % 2 else leafdark, 7, flat=.30, up=Z)
        ball(top + d * l * .52 + Z * .50, (.42, .24, .12), snow, 10, 5, (d, Z.cross(d), Z))
    for k in range(3): ball(top + polar(k * 2.1) * .22 - Z * .18, .17, wood, 9, 6)
    ball(top + Z * .22, (.34, .34, .18), snow, 10, 6)
    # parasol and snowman with sunglasses
    space(Matrix.Translation(C + V((3.1, .6, f_))))
    tilt = turn_(8, 14, 0)
    rod(O - Z * .2, tilt @ V((0, 0, 3.0)), .07, wood, 8)
    lat(tilt @ V((0, 0, 3.15)), tilt @ V((0, 0, -1)), [(0, .03), (.1, .42), (.34, .98), (.62, 1.34)], red, 24, False, lambda i, j: red if (i // 3) % 2 else ivory)
    lat(tilt @ V((0, 0, 3.06)), tilt @ V((0, 0, -1)), [(.62, 1.30), (.34, .94), (.1, .4), (0, .02)], ivory, 24, False)
    ball(tilt @ V((0, 0, 3.17)), (.72, .72, .16), snow, 14, 5, tuple((tilt @ a).normalized() for a in (X, Y, Z)))
    part('SG_Beach', 'globe')
    space(Matrix.Translation(C + V((2.55, -1.6, f_ - .05))) @ Matrix.Rotation(radians(16), 4, 'Z'))
    for z, r in ((.52, .66), (1.36, .49), (2.02, .37)): ball(Z * z, r, snow, 18, 10)
    ring(Z * 1.68, Z, .36, .12, red, 18, 7)
    box(V((.22, -.44, 1.42)), (.2, .1, .6), red, .03)
    lat(V((0, -.33, 1.98)), F, [(0, .085), (.42, .012)], orange, 8)
    for s in (-1, 1):
        box(V((s * .155, -.35, 2.13)), (.25, .06, .19), rub, .02, radius=.06)
        rod(V((s * .45, 0, 1.45)), V((s * 1.05, -.25, 1.85 if s > 0 else 1.1)), .05, wood, 6)
    box(V((0, -.36, 2.17)), (.42, .05, .05), rub, .01)
    lat(Z * 2.30, Z, [(0, .62), (.05, .64), (.09, .36), (.34, .30), (.38, .05)], yellow, 18, True, lambda i, j: red if j == 2 else yellow)
    for z in (1.2, 1.45): ball(V((0, -.49, z)), .055, rub, 7, 5)
    part('SG_Snowman', 'globe')


def turn_(x, y, z): return moves.turn(x, y, z).to_3x3()


def residents():
    """Three who have been in there for a while. They are frozen in up to the belly, so they stay where they are when it gets shaken."""
    with bpy.data.libraries.load(ART + '/surfers/crowd/surfer-crowd.blend') as (there, here):
        here.objects = ['surfer-crowd', 'surfer-kip_LOD1', 'surfer-luna_LOD1', 'surfer-june_LOD1']
        here.actions = ['Cheer', 'Idle']
    rig, *people = here.objects
    s = bpy.context.scene
    for o in here.objects:
        s.collection.objects.link(o)
        o.hide_viewport = False
    acts = {a.name.split('.')[0]: a for a in here.actions}
    for t in rig.animation_data.nla_tracks: t.mute = True
    f_ = moves.FLOOR
    spots = [(people[0], 'Cheer', 9, (-1.55, -2.55, f_ - .52), 12), (people[1], 'Cheer', 22, (.72, -3.1, f_ - .78), -8), (people[2], 'Idle', 1, (-3.35, -1.35, f_ - .52), 24)]
    for k, (o, clip, frame, at, turn_z) in enumerate(spots):
        rig.animation_data.action = acts[clip]
        rig.animation_data.action_slot = acts[clip].slots[0]
        s.frame_set(frame)
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        board = o.vertex_groups['board'].index
        gone = {v.index for v in o.data.vertices if any(g.group == board and g.weight > .5 for g in v.groups)}
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index in gone], context='VERTS')
        bm.to_mesh(me)
        bm.free()
        me.uv_layers[0].name = 'UVMap'
        me.materials.clear()
        me.materials.append(SOFT['frozen'])
        me.polygons.foreach_set('material_index', [0] * len(me.polygons))
        me.transform(Matrix.Translation(C + V(at)) @ Matrix.Rotation(radians(turn_z), 4, 'Z') @ Matrix.Scale(moves.SIZE, 4))
        q = bpy.data.objects.new('SG_Resident_%d' % (k + 1), me)
        s.collection.objects.link(q)
        PARTS[q.name] = (q, 'globe')
        top = max((v.co for v in me.vertices), key=lambda v: v.z) - C
        space(Matrix.Translation(C))
        ball(V((top.x, top.y + .02, top.z - .02)), (.36, .34, .17), snow, 12, 6)                  # snow on their hair
        ball(V((at[0], at[1], f_ + .06)), (.88, .74, .38), snow, 14, 6)
        part('SG_Heap_%d' % (k + 1), 'globe')
    for o in here.objects: bpy.data.objects.remove(o)


def hat():
    """The lid is a bobble hat, like the penguin's own."""
    H = moves.HOLE
    space(Matrix.Translation(C))
    r, z = ballpoint(H)
    lat(Z * (z - .34), Z, [(0, r + .18), (-.06, r + .40), (.12, r + .56), (.62, r + .50), (.86, r + .34), (.84, r + .1)], ivory, 48, False, rep=6, colors=lambda i, j: red if j in (1, 2, 3) else ivory)
    k = 9
    prof = [(z + .44 + (R + 1.05 - z - .1) * sin(pi / 2 * t / k), (r + .36) * cos(pi / 2 * t / k * .96)) for t in range(k + 1)]
    lat(O, Z, prof, knit, 48, True, rep=4)
    for a in range(12):
        d = polar(tau * a / 12)
        pipe([d * (w + .02) + Z * h for h, w in prof[:-1]], .10, ivory, 6)
    lat(Z * (z - .30), Z, [(0, r + .3), (.05, .05)], navy, 48, False)        # its inside, seen from below
    p = moves.POM
    ball(p, 1.0, snow, 20, 12)
    q = random.Random(2)
    for a in range(22):
        t, h = a * 2.4, 1 - 2 * (a + .5) / 22
        ball(p + V((cos(t) * (1 - h * h) ** .5, sin(t) * (1 - h * h) ** .5, h)) * .78, q.uniform(.34, .44), snow, 9, 6)
    part('SG_Hat', 'globe_hat')


def tag_():
    space(Matrix.Translation(C))
    t = V(moves.TAG)
    d = V((t.x, t.y, 0)).normalized()
    u = Z.cross(d)
    a = t + d * .45
    pipe([t - d * .4 + Z * .1, t + d * .1 + Z * .16, a - Z * .1, a + d * .12 - Z * .55], .06, rope, 7)
    v = V((0, 0, 1))
    k = .84
    c = a + d * .14 - Z * 1.62
    slab(c, u, v, d, [(x * k, y * k) for x, y in ((-1.25, -1.25), (1.25, -1.25), (1.25, .85), (.6, 1.42), (-.6, 1.42), (-1.25, .85))], .14, yellow, .04)
    picture(c + d * .078 - v * .2 * k, u, v, 2.3 * k, 2.02 * k, tag)
    picture(c - d * .078 - v * .2 * k, -u, v, 2.3 * k, 2.02 * k, tag)
    rod(c + v * 1.12 * k - d * .09, c + v * 1.12 * k + d * .09, .15, navy, 14)
    part('SG_Tag', 'globe_tag')


def flakes(name, bone, count, near, far, big, seed, storm=False):
    """Flakes in a ball. Three times the same third, so the idle can loop after a third of a turn."""
    q = random.Random(seed)
    space(Matrix.Translation(C))
    for _ in range(count):
        while True:
            p = V((q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(-1, 1))) * far
            if near < p.length < far and (storm or p.z > moves.FLOOR + .5): break
        r = q.uniform(.6, 1.3) * big
        ax = V((q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(-1, 1))).normalized()
        u, v, w = frame(ax)
        for k in range(3):
            m = Matrix.Rotation(tau * k / 3, 3, 'Z')
            i = len(G.vs)
            G.vs.extend([m @ (p + (u * cos(tau * j / 6) + v * sin(tau * j / 6)) * r * .85) for j in range(6)] + [m @ (p + w * r * .55), m @ (p - w * r * .55)])
            for j in range(6):
                face([i + j, i + (j + 1) % 6, i + 6], snow, [(.3, .3), (.6, .3), (.5, .6)], True)
                face([i + (j + 1) % 6, i + j, i + 7], snow, [(.3, .3), (.6, .3), (.5, .6)], True)
    part(name, bone)


def swirls():
    """The snowstorm: bands of wind inside the globe."""
    space(Matrix.Translation(C))
    q = random.Random(9)
    for k in range(9):
        r, tilt, a0, long = q.uniform(3.2, 6.1), turn_(q.uniform(-38, 38), q.uniform(-38, 38), 0), q.uniform(0, tau), q.uniform(1.5, 3.0)
        h = q.uniform(-.35, .4) * R
        r = min(r, (R * R * .84 - h * h) ** .5)
        pts = [tilt @ V((r * cos(a0 + long * j / 16), r * sin(a0 + long * j / 16), h + .5 * sin(j / 16 * pi))) for j in range(17)]
        pipe(pts, [.02 + .26 * sin(pi * j / 16) ** .8 for j in range(17)], wind, 7, flat=.35)
    part('SG_Storm', 'snow_storm', soft='air')
    flakes('SG_StormFlakes', 'snow_storm', 46, 1.0, 6.2, .21, 5, True)


# ---------------------------------------------------------------- his arms
def limb(which):
    """A rubber arm with weights along its ten joints, in the pose of STAND."""
    w = moves.world('stand', 1)
    P = [w['arm_%s_%d' % (which, k)][0] for k in range(moves.JOINTS)]
    T = [w['arm_%s_%d' % (which, k)][1] for k in range(moves.JOINTS)]
    pts = catmull(P, 5)
    n, m = len(pts), 16
    rows, last = [], None
    for i, p in enumerate(pts):
        d = (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        if last is None: u = frame(d)[0]
        else: u = (last - d * last.dot(d)).normalized()
        last = u
        v = d.cross(u)
        r = .84 - .20 * (i / (n - 1)) ** .8
        rows.append([p + (u * cos(tau * j / m) + v * sin(tau * j / m)) * r for j in range(m)])
    weights = []
    for i in range(n): weights += [i / (n - 1) * (moves.JOINTS - 1)] * m
    space(None)
    stripes = {n - 12: orange, n - 11: orange, n - 8: red, n - 7: red}
    join(rows, blue, m, True, True, False, lambda i, j: stripes.get(j, blue))
    name = 'SG_Arm_' + which
    o = part(name, None)
    groups = [o.vertex_groups.new(name='arm_%s_%d' % (which, k)) for k in range(moves.JOINTS)]
    for i, x in enumerate(weights):
        k = min(moves.JOINTS - 2, int(x))
        f_ = x - k
        f_ = f_ * f_ * (3 - 2 * f_)
        if f_ < 1: groups[k].add([i], 1 - f_, 'REPLACE')
        if f_ > 0: groups[k + 1].add([i], f_, 'REPLACE')
    # shoulder, on the head like his flippers of the third tier
    s = 1 if which == 'near' else -1
    space(moves.world('stand', 1)['penguin_head'] @ Matrix.Translation(-moves.NECK))
    c, d = Z * 8.95, X * s
    rod(c + d * 2.45, c + d * 2.95, 1.0, blue, 24, .06)
    ball(c + d * 3.0, .86, blue, 16, 9)
    part('SG_Shoulder_' + which, 'penguin_head')
    mitten(which, w['hand_' + which])


def mitten(which, at):
    """A red mitten with a fleece cuff. The palm looks to its own -Y, the fingers point along its Z."""
    space(at)
    t = -1 if which == 'near' else 1                         # the side of the thumb
    for k in range(9):
        a = tau * k / 9
        ball(V((.62 * cos(a), .58 * sin(a), .02)), .36, snow, 9, 6)
    rod(V((0, 0, .1)), V((0, 0, .5)), .64, berry, 18)
    soft([((0, .02, 1.15), (.92, .40, .95)), ((0, -.02, 1.95), (.95, .38, .95)), ((0, -.12, 2.55), (.72, .32, .62)), ((0, 0, .55), .56), ((t * .55, -.10, .95), (t * 1.38, -.22, 1.75), .42, .33), ((t * 1.40, -.24, 1.85), (.34, .32, .40))], red, .13, 5)
    part('SG_Mitten_' + which, 'hand_' + which)


# ---------------------------------------------------------------- winter for Gusto
def winter():
    space(GUST)
    c = moves.FAN
    ring3 = lambda a: X * cos(a) + Z * sin(a)
    for a, w in ((62, .75), (118, .8), (42, .5), (140, .55)):                    # snow on his ring
        d = ring3(radians(a))
        ball(c + d * 3.86 + F * .55, (w, .75, .2), snow, 14, 6, (F.cross(d), F, d))
    q = random.Random(6)
    for k in range(9):                                                            # and icicles under it
        a = radians(-90 + (k - 4) * 9.5)
        d = ring3(a)
        h = q.uniform(.5, 1.25) * (1 if k % 2 else .7)
        lat(c + d * 3.66 + F * 1.42, -Z, [(0, .17), (h * .4, .12), (h * .8, .05), (h, .008)], ice, 7, False)
    # earmuffs, the same as the penguin's
    pts = [c + V((4.55 * cos(a), .55, 0)) + Z * (5.35 * sin(a) ** .9) for a in [pi * k / 28 for k in range(1, 28)]]
    pipe([c + V((4.2, .5, .3))] + pts + [c + V((-4.2, .5, .3))], .2, orange, 10)
    for s in (-1, 1):
        d, p = X * s, c + V((s * 3.86, .1, 0))
        for off, r, h, m in ((0, 1.35, .3, navy), (.22, 1.28, .22, orange), (.40, 1.18, .2, ivory), (.60, 1.10, .26, red), (.78, .88, .12, navy)): rod(p + d * (off - h / 2), p + d * (off + h / 2), r, m, 26, .05)
        for k in range(8): bolt(p + d * .84 + (Y * cos(tau * k / 8) + Z * sin(tau * k / 8)) * .72, d, .07, gold)
        sticker(p + d * .85, d, 1.1, 1.1, frost, True)
    part('SG_GustoWinter', 'gusto_head')
    for side, s in ((1, 'L'), (-1, 'R')):                                         # frozen moustache
        space(GUST)
        for x, z, h in ((.75, -.50, .62), (1.25, -.56, .85), (1.72, -.44, .55), (2.6, .1, .4)):
            lat(moves.MOUSTACHE + V((side * x, -.18, z + .06)), -Z, [(0, .11), (h * .45, .075), (h, .006)], ice, 6, False)
        part('SG_MoustacheIce_' + s, 'gusto_moustache_' + s)


# ---------------------------------------------------------------- the wind that carries them
def windy():
    space(None)
    way, q = moves.WAY, random.Random(3)
    for k in range(moves.PIECES):
        s = moves.piece(k)
        half = .5 / moves.PIECES * 1.35
        wide = 2.0 - .4 * s if k else 2.6
        for b in range(3):                                                    # broad bands, thin like paper
            a0 = tau * b / 3 + k * 1.3
            rows, n = [], 18
            for j in range(n + 1):
                t = j / n
                p, w = way.at((s + (t - .5) * 2 * half) * way.length)
                u = w.cross(Z).normalized() if abs(w.z) < .96 else X
                v = u.cross(w)
                a = a0 + t * 3.0
                d = u * cos(a) + v * sin(a)
                along = (w + d.cross(w) * .9).normalized()
                e = along.cross(d).normalized()
                h = .02 + (.78 - .18 * b) * sin(pi * t) ** .8
                c = p + d * wide * (.86 + .14 * sin(b * 2 + t * 3))
                rows.append([c + e * h * cos(tau * i / 8) + d * .16 * h * sin(tau * i / 8) for i in range(8)])
            join(rows, wind, 8)
        for _ in range(5):                                                    # and the snow that comes with it
            p, w = way.at((s + q.uniform(-.5, .5) * 2 * half) * way.length)
            d = V((q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(-1, 1))).normalized()
            ball(p + d * q.uniform(.4, wide), q.uniform(.12, .30), snow, 7, 4)
        part('SG_Wind_%d' % (k + 1), 'wind_%d' % (k + 1), soft='air')


# ---------------------------------------------------------------- one small globe for every surfer who didn't fit
def travel_size():
    """Stands at the origin, around a surfer. Not part of the tower."""
    space(None)
    lat(O, Z, [(0, 1.10), (.10, 1.16), (.16, 1.16), (.2, 1.06), (.34, .98), (.38, 1.02), (.44, 1.0), (.46, .9)], red, 32, False, lambda i, j: gold if j in (1, 2, 5) else navy if j == 0 else red)
    lat(O, Z, [(.44, 1.0), (.46, .02)], snow, 32, False)
    bent(.27, .19, 1.075, -34, 34, small, 6, SMALL['price'], lean=.07)
    for k in range(5):
        a = tau * k / 5 + .4
        ball(V((cos(a) * .72, sin(a) * .72, .45)), (.28, .24, .13), snow, 9, 5)
    q, c = random.Random(8), Z * 1.62
    for _ in range(34):
        d = V((q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(-.7, 1))).normalized() * q.uniform(1.0, 1.28)
        ball(c + d, q.uniform(.03, .055), snow, 5, 3)
    base = part('SurferGlobe', 'none')
    lat(c, Z, [(1.42 * cos(radians(146 - 145 * k / 14)), 1.42 * sin(radians(146 - 145 * k / 14))) for k in range(15)], ice, 32, False)
    a = part('SurferGlobe_Glass', 'none', soft='glass')
    shine(c, 1.44, -40, 63, 10, 7)
    shine(c, 1.44, -72, 58, 7, 2.5)
    b = part('SurferGlobe_Shine', 'none', soft='air')
    for n in ('SurferGlobe', 'SurferGlobe_Glass', 'SurferGlobe_Shine'): PARTS.pop(n)
    bpy.ops.object.select_all(action='DESELECT')
    for o in (a, b): o.select_set(True)
    bpy.context.view_layer.objects.active = a
    bpy.ops.object.join()
    return base, a


def build():
    PARTS.clear()
    SOFT.clear()
    mesh.MATS.clear()
    materials()
    start()
    old_towers()
    stand()
    music()
    shop()
    pipes()
    do_not_shake()
    globe()
    residents()
    hat()
    tag_()
    flakes('SG_Flakes_a', 'snow_a', 26, 1.5, 6.3, .15, 1)
    flakes('SG_Flakes_b', 'snow_b', 24, 1.5, 6.3, .13, 2)
    swirls()
    for s in ('near', 'far'): limb(s)
    winter()
    windy()
    space(None)
    return PARTS


LOOSE = ('SG_Wind', 'SG_Storm')                              # only seen during the attack
CLEAR = ('SG_Glass', 'SG_Shine', 'SG_ShopGlass', 'SG_ShopShine')
