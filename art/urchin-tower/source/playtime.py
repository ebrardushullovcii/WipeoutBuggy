"""Playtime: the ground, the chair and the space behind her. Runs inside build.py after auntie.py."""
HIGH, ROOF = 7.2, 11.0                                      # how far she sits up at tiers 3 to 5 and at 6


def tier1():
    """Bigger class: a bunk bed with five levels, a bit crooked."""
    start()
    lean = .085                                             # it leans away from her
    at = lambda x, y, z: V((-3.28 + x - z * lean, 3.2 + y, z))
    wide, deep, gap, first = 2.0, 1.55, 2.32, 1.05
    top = first + 4 * gap + 1.35
    for x in (-wide / 2, wide / 2):
        for y in (-deep / 2, deep / 2):
            rod(at(x, y, .1), at(x, y, top), .11, [wood, orange][x > 0], 8)
            ball(at(x, y, top + .1), .19, yellow, 8, 5)
    for k in range(5):
        z = first + gap * k
        c = at(0, 0, z)
        u, v, n = turned([2, -3, 2.5, -2, 3][k], 0, -5)
        box(c, (wide + .1, deep + .1, .20), [teal, cream, teal, cream, teal][k], .03, (u, v, n))
        box(c + n * .19, (wide - .1, deep - .1, .24), white, .07, (u, v, n), .2)
        box(c + n * .34 + u * .30, (wide - .62, deep + .02, .16), quilt, .06, (u, v, n), .1)
        box(c + n * .37 - u * .72, (.42, deep - .4, .18), cream, .07, (u, v, n), .08)
        for s in (-1, 1): box(c + n * .34 + v * s * (deep / 2 + .04) + u * .1, (wide * .72, .07, .30), [orange, teal][k % 2], .02, (u, v, n))
        urchin(c + n * .32 - u * .28 + v * -.05, 1.30, 'night', 'nap', -14 + 9 * k, (0, -8), n=16, fine=.7)
    for k in range(22):                                     # the ladder
        z = .5 + k * .5
        if z < top - .2: rod(at(wide / 2 + .02, -deep / 2, z), at(wide / 2 + .02, -deep / 2 + .62, z), .045, cream, 6)
    rod(at(wide / 2 + .02, -deep / 2 + .62, .2), at(wide / 2 + .02, -deep / 2 + .62, top - .4), .07, orange, 7)
    done('P1_Bunk', (-3.0, 3.2, .1), 'AO_Lift')


def tier2():
    """Field trip: a rope with loops over both armrests, and six children who mustn't let go."""
    start()
    a, b = V((-4.0, -3.1, 5.25)), V((4.0, -3.1, 5.25))
    low = V((0, -5.15, 1.72))
    pts = [V((x * 4.0, -3.1 - 2.05 * (1 - x * x) ** .8, 5.25 - 3.5 * (1 - x * x))) for x in [i / 12 - 1 for i in range(25)]]
    pipe(pts, .10, rope, 7)
    for p, s in ((a, -1), (b, 1)):
        ring(p + V((0, .15, .12)), Y, .40, .10, rope, 14, 6)
        ball(p + V((0, -.02, -.28)), .19, rope, 7, 5)
    for i in range(6):
        k = 3 + int(round(i * 18 / 5))
        p = pts[k]
        t = (pts[k + 1] - pts[k - 1]).normalized()
        ring(p + V((0, -.02, -.24)), t.cross(V((0, 1, 0))).normalized() if abs(t.y) < .9 else X, .22, .06, rope, 10, 5)
        z = p - V((0, .06, 1.42 + .12 * (i % 2)))
        urchin(z, 1.45, 'school', 'awake', (i - 2.5) * 15, (10, (i - 2.5) * -7), n=16, fine=.7)
        for s in (-1, 1): rod(z + V((s * .20, -.12, .62)), p + V((s * .10, -.05, -.38)), .055, ink, 6)       # tiny arms, holding on tight
    done('P2_Rope', (0, -3.1, 5.25), 'AO_Rock')


def helix(t):
    """The way down the big slide, 0 at the top."""
    a = radians(360 - 420 * t)
    z = .52 + (HIGH - .30 - .52) * (1 - t) ** 1.12
    r = 3.42 + 1.62 * min(1, max(0, (z - 1.2) / 3.4)) ** .8
    if t < .03: r = 5.04
    return V((r * cos(a), r * sin(a), z))


SLIDE = [helix(i / 56) for i in range(57)]
SLIDE += [SLIDE[-1] + V((-.80, -.62, -.06)), SLIDE[-1] + V((-1.45, -1.12, -.07))]


def chute(path, half, m_in, m_out, name, piv, parent, wall=.5):
    start()
    rows = []
    for i, p in enumerate(path):
        d = (path[min(len(path) - 1, i + 1)] - path[max(0, i - 1)]).normalized()
        side = d.cross(Z).normalized()
        up = side.cross(d)
        rows.append([p + side * half * x + up * wall * z for x, z in ((-1, 1.), (-.92, .30), (-.55, .02), (0, -.06), (.55, .02), (.92, .30), (1, 1.))])
    sheet(rows, lambda j, i: m_out if i in (0, 5) else m_in, lambda j, i: (i / 6, tw(j / 7)), thick=.07)
    for k in (0, 6): pipe([r[k] for r in rows], .07, m_out, 6)
    return done(name, piv, parent)


def tier3():
    """Hopscotch: a climbing frame with a slide all the way around it."""
    start()
    n, r = 8, 2.62
    corner = [V((r * cos(tau * (i + .5) / n), r * sin(tau * (i + .5) / n), 0)) for i in range(n)]
    c = [teal, orange, yellow, teal, orange, yellow, teal, orange]
    for i, p in enumerate(corner):
        rod(p + Z * .1, p + Z * 6.9, .15, c[i], 9)
        for z in (2.25, 4.55):
            q = corner[(i + 1) % n]
            rod(p + Z * z, q + Z * z, .095, [cream, orange][z > 3], 7)
            ball(p + Z * z, .22, navy, 8, 5)
    slab((0, 0, 4.55), X, Y, Z, [(1.0 * p.x, 1.0 * p.y) for p in corner], .14, plank, .02)
    for i in (1, 4, 6):                                      # nets to climb
        a, b = corner[i], corner[(i + 1) % n]
        for k in range(1, 4): rod(a.lerp(b, k / 4) + Z * .2, a.lerp(b, k / 4) + Z * 4.5, .045, rope, 5)
        for k in range(1, 8): rod(a + Z * .56 * k, b + Z * .56 * k, .045, rope, 5)
    for k in range(9): rod(corner[2] + Z * (.4 + .7 * k), corner[3] + Z * (.4 + .7 * k), .06, cream, 6)
    # the roof she sits on
    slab((0, 0, 7.02), X, Y, Z, rect(8.3, 8.3, 2.3, 6), .36, orange, .06)
    slab((0, 0, 7.21), X, Y, Z, rect(7.9, 7.9, 2.15, 6), .06, teal, .02)
    for k in range(24):                                      # a fringe of flags under the rim
        q = rect(8.34, 8.34, 2.3, 6)
        t = k / 24 * len(q)
        i = int(t)
        a = V((*q[i % len(q)], 0)).lerp(V((*q[(i + 1) % len(q)], 0)), t - i)
        d = a.cross(Z).normalized()
        b = len(G.vs)
        G.vs.extend([a - d * .34 + Z * 6.86, a + d * .34 + Z * 6.86, a + Z * 6.28])
        for f in ([b, b + 1, b + 2], [b + 2, b + 1, b]): face(f, [cream, yellow, teal][k % 3], [(.2, .8), (.8, .8), (.5, .2)], False)
    for p, m, a in ((V((-.9, -1.2, 4.62)), 'awake', 10), (V((1.1, -.9, 4.62)), 'awake', -30), (V((.2, 1.1, 4.62)), 'awake', 160)): urchin(p, 1.35, 'night', m, a, n=17)
    urchin((-2.45, -1.05, 2.35), 1.3, 'night', 'awake', 60, n=17)
    done('P3_Frame', O, 'AO_Root')
    start()                                                  # hopscotch on the ground, up to the gate
    picture_ = [(-1.55, -3.55, .17), (1.55, -3.55, .17), (1.55, 1.3, .17), (-1.55, 1.3, .17)]
    b = len(G.vs)
    G.vs.extend(map(V, picture_))
    face([b, b + 1, b + 2, b + 3], hop, [(0, 0), (1, 0), (1, 1), (0, 1)], False)
    done('P3_Hopscotch', O, 'AO_Root')
    chute(SLIDE, .60, yellow, orange, 'P3_Slide', O, 'AO_Root')
    start()                                                  # legs for the slide
    for i in (6, 13, 20, 27, 34, 41, 47):
        p = SLIDE[i]
        a = min(1, 3.95 / max(abs(p.x), abs(p.y)))
        rod((p.x * a, p.y * a, .1), p - Z * .10, .10, teal, 7)
    done('P3_SlideLegs', O, 'AO_Root')


def tier4():
    """Recess: a school bell as big as a car, on a pole that has given up."""
    start()
    pole = catmull([(3.55, 3.45, .1), (3.75, 3.75, 4.0), (4.6, 4.0, 8.4), (5.9, 3.9, 12.4), (6.6, 3.2, 14.6), (6.35, 2.2, 15.55), (5.75, 1.35, 15.35)], 4)
    pipe(pole, [.36 - .15 * i / (len(pole) - 1) for i in range(len(pole))], teal, 10, colors=lambda i, j: [teal, teal, orange][j % 3 if j % 6 == 2 else 0])
    lat((3.55, 3.45, .1), Z, [(0, .62), (.22, .60), (.35, .42)], orange, 12)
    ball(pole[-1], .30, orange, 9, 6)
    done('P4_Pole', (3.55, 3.45, .1), 'AO_Lift')
    start()
    a = V(pole[-1])
    ring(a - Z * .28, X, .26, .08, steel, 12, 6)
    bigger(a, 1.22)
    lat(a - Z * 3.35, Z, [(0, 1.72), (.10, 1.76), (.28, 1.62), (.55, 1.40), (1.1, 1.18), (1.8, 1.02), (2.35, .78), (2.65, .42), (2.78, .20)], gold, 26, False, lambda i, j: orange if j in (3,) else gold)
    lat(a - Z * 3.33, Z, [(0, 1.66), (.6, 1.32), (1.8, .94), (2.5, .5), (2.6, .02)][::1], navy, 20, False)
    done('P4_Bell', a, 'P4_Pole')
    start()
    bigger(a, 1.22)
    rod(a - Z * .9, a - Z * 3.35, .07, steel, 7)
    ball(a - Z * 3.45, .42, navy, 10, 7)
    pipe([a - Z * 3.8, a - Z * 4.6 + V((.1, 0, 0)), a - Z * 5.4, a - Z * 5.9 + V((-.1, 0, 0))], .055, rope, 6)
    ball(a - Z * 6.0 + V((-.1, 0, 0)), .20, orange, 7, 5)
    done('P4_Clapper', a, 'P4_Bell')
    bigger(None, 1)


def tier5():
    """Sleepover: the frame becomes a tent made of a quilt."""
    start()
    # the wall, a quilt in folds. It hangs from the roof and is open in front
    rows, n = [], 56
    a0, a1 = radians(-90 + 34), radians(270 - 34)
    for j in range(5):
        z = 6.86 - 6.2 * j / 4
        r = []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            fold = .09 * sin(i * 1.55) * (.25 + .75 * j / 4)
            q = 2.90 + fold + .16 * (j / 4) ** 2
            r.append(V((q * cos(a), q * sin(a), z + (.22 * abs(sin(i * .39)) if j == 4 else 0))))
        rows.append(r)
    sheet(rows[::-1], quilt, lambda j, i: (tw(i / 9.33 + .001), j / 4), thick=.05)
    for s in (-1, 1):                                        # both ends are tied back
        a = a0 if s > 0 else a1
        p = V((2.98 * cos(a), 2.98 * sin(a), 2.5))
        ring(p, Z, .30, .10, orange, 12, 6)
    # a roof over the side where the slide is far below
    b0, b1, m = radians(28), radians(262), 26
    rows = []
    for j in range(5):
        t = j / 4
        r = []
        for i in range(m + 1):
            a = b0 + (b1 - b0) * i / m
            k = 1 / max(abs(cos(a)), abs(sin(a)))
            inner = min(4.12 * k, 4.75)
            tie = abs(cos(pi * i / 6.5))                     # tied up at every pole, sagging between them
            q = inner + (2.35 - .35 * (1 - tie)) * t
            r.append(V((q * cos(a), q * sin(a), 7.0 - (.55 + .95 * (1 - tie)) * t - .30 * sin(pi * t) * (1 - tie))))
        rows.append(r)
    sheet(rows, quilt, lambda j, i: (tw(i / 5.2 + .001), .05 + .9 * j / 4), thick=.06)
    pipe(rows[-1], .075, orange, 6)
    for i in (0, 6, 13, 20, 26):                             # lanterns on the edge
        e = rows[-1][i]
        lamp(e, .55 + .3 * (i % 2))
    for x in (-1.35, 0, 1.35): lamp(V((x, -4.02, 6.8)), .5 + .35 * (x == 0))
    done('P5_Tent', O, 'AO_Root')


def lamp(p, drop, k=1.):
    p = V(p)
    rod(p, p - Z * drop, .03, rope, 5)
    q = p - Z * (drop + .42 * k)
    lat(q - Z * .42 * k, Z, [(0, .20 * k), (.08 * k, .22 * k)], navy, 8)
    lat(q - Z * .36 * k, Z, [(0, .22 * k), (.18 * k, .40 * k), (.42 * k, .43 * k), (.64 * k, .30 * k), (.72 * k, .20 * k)], lantern, 10)
    lat(q + Z * .34 * k, Z, [(0, .24 * k), (.10 * k, .16 * k)], navy, 8)


def tier6():
    """School's Out: a whole school stands on the frame, and she sits on the roof."""
    start()
    z0, z1, w, d = 3.7, 10.55, 4.15, 3.75                      # floor, ceiling, half width, half depth
    mid = 7.05
    # the legs of the frame, inside the square
    for x in (-3.3, -1.35, 1.35, 3.3):
        for y in (-3.2, 3.2):
            rod((x, y, .1), (x, y, z0), .17, [teal, orange][(x > 0) ^ (y > 0)], 9)
        rod((x, -3.2, 2.2), (x, 3.2, 2.2), .09, cream, 6)
    for y in (3.2,):
        for a, b in ((-3.3, -1.35), (1.35, 3.3)):
            for k in range(1, 4): rod((a + (b - a) * k / 4, y, .2), (a + (b - a) * k / 4, y, z0), .045, rope, 5)
            for k in range(1, 6): rod((a, y, .6 * k), (b, y, .6 * k), .045, rope, 5)
    box((0, 0, z0 + .02), (2 * w + .5, 2 * d + .5, .34), orange, .05)
    # walls: back, sides, and a front that somebody left open
    box((0, d - .12, (z0 + z1) / 2), (2 * w, .24, z1 - z0), brick, 0)
    for s in (-1, 1): box((s * (w - .12), 0, (z0 + z1) / 2), (.24, 2 * d, z1 - z0), brick, 0)
    for s in (-1, 1):
        box((s * (w - .42), -d + .12, (z0 + z1) / 2), (.84, .28, z1 - z0), brick, 0)
        for k in range(8):
            for y in (-1, 1): box((s * (w + .02), y * (d + .02), z0 + .55 + k * .86), (.44 + .16 * (k % 2), .44 + .16 * ((k + 1) % 2), .42), cream, .02)
    box((0, 0, mid), (2 * w - .3, 2 * d - .3, .26), plank, 0)
    box((0, -d + .05, mid), (2 * w - 1.5, .30, .34), cream, .03)
    box((0, 0, z1 + .20), (2 * w + .9, 2 * d + .9, .46), teal, .07)
    box((0, 0, z1 + .44), (2 * w + .5, 2 * d + .5, .05), plank, 0)
    for s in (-1, 1):                                        # a low railing on the roof, so nobody falls into the soup
        for y in (-3.6, -1.2, 1.2, 3.6): rod((s * (w + .1), y, z1 + .45), (s * (w + .1), y, z1 + 1.1), .06, cream, 6)
        rod((s * (w + .1), -3.6, z1 + 1.1), (s * (w + .1), 3.6, z1 + 1.1), .07, orange, 6)
    # two classrooms
    for z, y in ((z0 + .19, d - .27), (mid + .13, d - .27)):
        box((-.3, y, z + 1.45), (3.9, .08, 1.5), wood, .03)
        box((-.3, y - .05, z + 1.45), (3.6, .06, 1.24), slate, .01)
        lamp((2.6, .6, z + 3.0), .20, 1.1)
        lamp((-2.9, -1.2, z + 3.0), .20, 1.1)
    letters('1 + 1 = OUCH', .52, .03, (cream, cream), lambda x, z, o: V((-.3 + x, d - .37 - o, mid + 1.62 + z)), 3.1)
    letters('NAP TIME', .60, .03, (cream, cream), lambda x, z, o: V((-.3 + x, d - .37 - o, z0 + 1.72 + z)), 2.6)
    kid = 0
    for z in (z0 + .19, mid + .13):
        for x in (-2.3, -.2, 1.9):
            for y in (-1.9, .2):
                box((x, y, z + .62), (1.25, .62, .09), wood, .02)
                for a in (-1, 1): beam((x + a * .5, y, z), (x + a * .5, y, z + .6), (.08, .5), orange, 0)
                if (kid * 7) % 12 < 8: urchin((x + .1 * (kid % 3 - 1), y - .02, z + .66), 1.25, ['night', 'school'][kid % 2], ['awake', 'nap', 'awake'][kid % 3], -20 + 17 * (kid % 4), n=8, fine=.6)
                kid += 1
    # windows on the other sides, each with somebody in it
    def window_(c, out, n):
        out = V(out)
        u = Z.cross(out)
        box(c, (1.42, .16, 1.72), cream, .04, (u, out, Z))
        q = c + out * .085
        b = len(G.vs)
        G.vs.extend([q - u * .56 - Z * .70, q + u * .56 - Z * .70, q + u * .56 + Z * .70, q - u * .56 + Z * .70])
        face([b, b + 1, b + 2, b + 3], window, [(0, 0), (1, 0), (1, 1), (0, 1)], False)
        box(c + out * .22 - Z * .86, (1.6, .40, .12), orange, .02, (u, out, Z))
        a = degrees(atan2(out.x, -out.y))
        urchin(c + out * .22 - Z * .78 + u * .1 * (n % 3 - 1), 1.35, ['school', 'night'][n % 2], 'awake', a, n=8, fine=.6)
    n = 0
    for z in (z0 + 1.75, mid + 1.75):
        for y in (-2.1, 0, 2.1):
            for s in (-1, 1):
                window_(V((s * w, y, z)), (s, 0, 0), n)
                n += 1
        for x in (-2.7, -.9, .9, 2.7):
            window_(V((x, d, z)), (0, 1, 0), n)
            n += 1
    done('P6_School', O, 'AO_Root')
    start()                                                  # the name, over the open front
    board((0, -d - .58, z1 - .28), 5.4, 1.36, .20, T['class'], orange, 0, -5)
    for x in (-2.1, 2.1): beam((x, -d - .1, z1 + .3), (x, -d - .5, z1 + .3), (.14, .12), wood, 0)
    done('P6_Sign', (0, -d - .5, z1), 'AO_Root')
    # out of the front door and down
    path = catmull([V((0, -.6, z0 + .05)), V((0, -1.4, z0 - .35)), V((0, -2.5, 1.9)), V((0, -3.3, .72)), V((0, -3.95, .42)), V((0, -4.6, .40))], 3)
    chute(path, .95, yellow, orange, 'P6_Slide', O, 'AO_Root', .42)
    start()
    for i, (t, x, c) in enumerate(((4, -.35, 'school'), (8, .3, 'night'), (11, -.2, 'school'))):
        urchin(path[t] + V((x, 0, .02)), 1.4, c, 'awake', 10 * (i - 1), (-22, 8 * (i - 1)), n=17)
    done('P6_Children', O, 'AO_Root')
    # the clock tower on the corner
    start()
    x, y, h = 5.35, 3.15, 1.28
    lat((x, y, 6.6), Z, [(0, .3), (1.6, 1.62)], orange, 4, True, phase=pi / 4)
    box((x, y, 14.0), (2 * h, 2 * h, 11.7), brick, 0)
    for z in (8.3, 14.3, 19.6): box((x, y, z), (2 * h + .4, 2 * h + .4, .36), cream, .05)
    for a in range(4):
        out = V((sin(tau * a / 4), -cos(tau * a / 4), 0))
        u = Z.cross(out)
        c = V((x, y, 18.0)) + out * (h + .02)
        rod(c, c + out * .16, 1.16, gold, 20)
        q = c + out * .17
        b = len(G.vs)
        G.vs.extend([q + (u * cos(tau * k / 24) + Z * sin(tau * k / 24)) * 1.12 for k in range(24)])
        face(list(range(b, b + 24)), clock, [(.5 + .5 * cos(tau * k / 24), .5 + .5 * sin(tau * k / 24)) for k in range(24)], False)
        if a != 3: window_(V((x, y, 11.6)) + out * h, out, a)
    for sx in (-1, 1):
        for sy in (-1, 1): beam((x + sx * (h - .12), y + sy * (h - .12), 19.7), (x + sx * (h - .12), y + sy * (h - .12), 21.7), (.26, .26), cream, 0)
    lat((x, y, 21.65), Z, [(0, 2.25), (.16, 2.25), (.5, 1.7), (1.5, .85), (2.55, .10)], roof, 4, True, lambda i, j: orange if j == 0 else roof, phase=pi / 4)
    ball((x, y, 24.3), .26, gold, 8, 6)
    done('P6_Tower', (x, y, 11), 'AO_Root')
    start()
    a = V((x, y, 21.5))
    lat(a - Z * 1.45, Z, [(0, .82), (.12, .82), (.4, .62), (1.0, .46), (1.25, .15)], gold, 16, False)
    lat(a - Z * 1.44, Z, [(0, .78), (.5, .52), (1.15, .02)], navy, 12, False)
    ball(a - Z * 1.5, .22, navy, 8, 5)
    done('P6_Bell', a, 'P6_Tower')


tier1()
tier2()
tier3()
tier4()
tier5()
tier6()
