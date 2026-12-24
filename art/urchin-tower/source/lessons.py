"""Sharp lessons: her spines, her head and her hands. Runs inside build.py after playtime.py."""


def tier1():
    """Extra pointy: a pencil sharpener as big as a car, clamped to the armrest."""
    start()
    c = V((5.35, .75, 4.35))
    u, v, n = turned(-14, 0, 6)
    # a wedge with grooves: thick on the side where the spine goes in
    prof = [(-1.25, -.62), (1.25, -.98), (1.25, .98), (-1.25, .62)]
    slab(c, u, v, n, prof, 1.55, steel, .09)
    for k in range(5):
        x = -.95 + .47 * k
        w = .62 + .36 * (x + 1.25) / 2.5
        for s in (-1, 1): box(c + u * x + v * s * (w + .02), (.16, .09, 1.35), navy, .02, (u, v, n))
    lat(c + u * 1.22, u, [(0, .60), (.10, .62), (.12, .40)], navy, 14)
    box(c + n * .80 - u * .05 + v * .12, (1.9, .95, .10), tip, .02, turned(-14, 9, 6))           # the blade
    rod(c + n * .84, c + n * .96, .22, gold, 10)
    box(c + n * .97, (.34, .07, .04), navy, 0, (u, v, n))
    spine(c + u * 3.62, -u, 3.3, .37, 'pencil', 0, 8)
    # curls of wood
    for k, (q, r, t0) in enumerate(((c + n * .95 - u * .75 + v * .35, .34, 2.2), (c + n * .9 + u * .55 - v * .4, .26, 1.7))):
        pts = [q + V((r * (1 - i / 26) * cos(t0 * tau * i / 16), r * (1 - i / 26) * sin(t0 * tau * i / 16), .05 + .055 * i)) for i in range(17)]
        sheet([[p - Z * .10, p + Z * .10] for p in pts], [woodtip, orange][k], thick=.02)
    # the clamp on the armrest
    a = V((3.88, .75, 5.38))
    box(a + V((.10, 0, .34)), (.95, .62, .16), orange, .04)
    box(a + V((.62, 0, -.18)), (.18, .62, 1.1), orange, .04)
    box(a + V((.08, 0, -.62)), (.95, .62, .16), orange, .04)
    rod(a + V((-.1, 0, -1.05)), a + V((-.1, 0, -.30)), .09, gold, 8)
    rod(a + V((-.42, 0, -1.02)), a + V((.22, 0, -1.02)), .065, gold, 6)
    done('S1_Sharpener', (3.9, .75, 5.4), 'AO_Rock')


def tweezers(h):
    """Six metres, from her fist up and outwards."""
    d = V((-.42, -.22, .88)).normalized()
    side = d.cross(Y).normalized()
    a = h - d * 1.7
    b = a + d * 6.0
    for s in (-1, 1):
        pts = [a, a.lerp(b, .15) + side * s * .34, a.lerp(b, .45) + side * s * .52, a.lerp(b, .80) + side * s * .40, b + side * s * .14]
        pipe(catmull(pts, 3), [.34] * 4 + [.32] * 5 + [.25, .20, .15, .09], steel, 7, flat=.34, up=side)
    ball(a, .27, gold, 8, 6)
    for k in range(3): box(h + d * (.7 + .3 * k) + side * .47, (.10, .42, .10), navy, .02, (side, d.cross(side), d))
    # a splinter it has just pulled out
    spine(b - side * .62 - V((0, 0, .1)), side + d * .15, 1.25, .11, 'plain', 0, 6)


def magnifier(h):
    d = V((.16, -.10, 1)).normalized()
    a, c = h - d * .75, h + d * 2.75
    rod(a, h + d * 1.25, .17, wood, 9)
    ball(a, .24, gold, 8, 6)
    rod(h + d * 1.2, h + d * 1.5, .12, gold, 8)
    f = V((.10, -1, .05))
    ring(c, f, 1.28, .15, gold, 26, 7)
    u, v, w = frame(f)
    i = len(G.vs)
    G.vs.extend([c + (u * cos(tau * k / 24) + v * sin(tau * k / 24)) * 1.24 for k in range(24)])
    face(list(range(i, i + 24)), GLASS, smooth=False)


def tier2():
    """Splinters: tweezers in one hand and a magnifier in the other."""
    arms('S2_', {'L': (V((4.25, -3.75, 6.55)), (.0, -1, .25), (.6, -.2, .8), False), 'R': (V((-4.35, -3.95, 7.15)), (.25, -1, .3), (-.7, -.2, .7), False)}, extra={'L': magnifier, 'R': tweezers})


def crest(name, kind, limp=0., tall=1., cap=False):
    """All spines stand up in one line, like after a visit to the hairdresser. The rest is short stubble."""
    start()
    n = 11
    for row in (-1, 0, 1):
        for i in range(n - abs(row)):
            t = (i + .5 * abs(row)) / (n - 1)
            a = radians(47 + 128 * t)                        # 0 is the face, 90 is up
            d = V((row * .13, -cos(a), sin(a)))
            l = (4.4 + 4.4 * sin(pi * min(1, max(0, t * .95 + .04))) ** .8) * (.88 if row else 1) * tall
            out = V((row * (.10 + .20 * limp), -cos(a) * (.62 if not cap else .25), sin(a) + .55)).normalized()
            if limp: out = V((row * .5 + .55 * (1 if i % 2 else -1), -cos(a) * .7, sin(a) * .5)).normalized()
            spine(on_body(d, -.2), out, l * (.72 if limp else 1), .40 if not row else .34, kind, limp, 7, .02)
    for d in fan(84, FRONT, 53, -.30):
        if abs(d.x) < .36 and d.z > -.1 or abs(d.x) > .74 and d.z < .36 and d.y < .10 or d.z < -.1 and d.y < .45: continue
        spine(on_body(d, -.12), d, .95, .23, kind, limp * .4, 5, 0)
    return done(name, C, 'AO_Body', 60)


def sister(at, k=1., rough=0):
    """The teenager. k 1 is 3.5 m across. Used on the lap, and as the loose one on the road (rough 1 to 3: fewer and fewer triangles)."""
    at = V(at)
    s0 = len(G.vs)
    r = 1.22
    ball(O, r, ink, *((20, 13), (16, 10), (12, 8), (8, 5))[rough])
    f = V((0, -1, .10)).normalized()
    oval(O + V((0, 0, .02)), f, .98, .86, mauve, (.05, .088, .10, .16)[rough], *((26, 5), (22, 4), (14, 3), (8, 1))[rough])
    for d in fan((74, 50, 42, 24)[rough], f, 56, -.72):
        if abs(d.x) > .86 and abs(d.z) < .42: continue
        spine(d * r * .93, d, .62 + .22 * max(0, d.z), .135, 'plain', 0, 4 if rough else 5, 0)
    # a fringe over one eye
    for i in range(5 if rough < 3 else 0):
        a = V((-.62 + .30 * i, -.70, .84))
        spine(a.normalized() * r * .97, V((.55, -.75, -.42)), .62 + .06 * i, .13, 'plain', .35, 5, .3)
    # headphones
    ring(O + V((0, .05, .0)), Y, r + .13, .085, orange, *((24, 6), (20, 5), (14, 4), (9, 3))[rough])
    for s in (-1, 1):
        lat(V((s * (r - .02), .05, 0)), V((s, 0, 0)), [(0, .50), (.10, .54), (.30, .54), (.38, .44)][::1 if rough < 3 else 2], orange, (16, 12, 9, 6)[rough], True, lambda i, j: cream if j == 0 and rough < 3 else orange)
        lat(V((s * (r + .34), .05, 0)), V((s, 0, 0)), [(0, .30), (.06, .26)], teal, (12, 10, 7, 4)[rough])
    for i in range(len(G.vs) - s0): G.vs[s0 + i] = at + V(G.vs[s0 + i]) * k
    return r * k


def sister_face(at, k, rough=0):
    """Half-shut eyes that look at the phone, and a very straight mouth. The lids are a part of their own."""
    at = V(at)
    s0 = len(G.vs)
    for s in (-1, 1):
        e = V((s * .40, -.98, .17))
        ball(e, .33, white, *((14, 9), (9, 6), (6, 4))[rough])
        oval(e, V((-s * .05, -1, -.55)), .19, .19, iris, (.012, .03, .06)[rough], *((14, 3), (9, 2), (6, 1))[rough])
    out = -.04 * (rough > 0)
    rod(V((-.23, -1.185 + out, -.36)), V((.25, -1.18 + out, -.32)), .035 + .02 * rough, mouth, 6 - 1 * rough)
    if rough < 2: ball(V((0, -1.18 - .03 * rough, -.08)), (.12, .12, .10), mauve, 8 - 2 * rough, 6 - 2 * rough)
    for i in range(len(G.vs) - s0): G.vs[s0 + i] = at + V(G.vs[s0 + i]) * k


def sister_lids(at, k, rough=0):
    at = V(at)
    s0 = len(G.vs)
    for s in (-1, 1):
        e = V((s * .40, -.98, .17))
        shell(e, (.365 + .02 * rough,) * 3, lidskin, 8, 89, *((14, 4), (9, 3), (6, 2))[rough], turned(0, 4, s * 5), (.02, 0, 0)[rough])
        pipe([e + V((-.36, -.10, .30 + .05 * s)), e + V((0, -.30, .36)), e + V((.36, -.10, .30 - .05 * s))], .045, ink, 5 - rough)
    for i in range(len(G.vs) - s0): G.vs[s0 + i] = at + V(G.vs[s0 + i]) * k


def phone_arms(at, k, where=V((.42, -1.52, -.62)), level=0):
    """Two thin arms and a phone that glows."""
    at = V(at)
    s0 = len(G.vs)
    c = V(where)
    ax = turned(6, -38)
    box(c, (.50, .07, .86), teal, .03 * (level == 0), ax)
    q = c + ax[1] * .042
    b = len(G.vs)
    u, n = ax[0], ax[2]
    G.vs.extend([q + u * .21 - n * .37, q - u * .21 - n * .37, q - u * .21 + n * .37, q + u * .21 + n * .37])
    face([b, b + 1, b + 2, b + 3], screen, [(0, 0), (1, 0), (1, 1), (0, 1)], False)
    if level < 2: ball(c - ax[1] * .05 + n * .28 - u * .1, .07, orange, 6, 4 - level)
    for s in (-1, 1):
        a, h = V((s * 1.02, -.62, -.42)), c + u * s * .28 - n * .10
        pipe(catmull([a, a.lerp(h, .5) + V((s * .22, -.10, -.26)), h], 3 - level), .085, ink, (6, 5, 3)[level])
        ball(h, .125, tip, 7 - level, 5 - level)
    for i in range(len(G.vs) - s0): G.vs[s0 + i] = at + V(G.vs[s0 + i]) * k


SISTER = V((1.02, -4.55, 5.42))


def tier3():
    """Big Sister: she gets her hair done, and a teenager sits on her lap."""
    crest('S3_Crest', 'pencil')
    hidden(crest('S3_Crest_Limp', 'pencil', 1.))
    start()
    ring(CROWN + V((0, -.30, -.50)), V((0, -.42, 1)), 1.95, .16, orange, 30, 6)              # a hairband
    done('S3_Band', CROWN, 'AO_Body')
    k = 1.06
    start(); sister(SISTER, k); sister_face(SISTER, k)
    for s in (-1, 1):                                        # legs that hang over the knee
        a = SISTER + V((s * .42, -.85, -1.02))
        pipe(catmull([a, a + V((s * .06, -.62, .02)), a + V((s * .08, -.80, -.70))], 3), .13, ink, 6)
        ball(a + V((s * .08, -.98, -.86)), (.20, .36, .17), [cream, cream][0], 8, 5)
        ball(a + V((s * .08, -.98, -.94)), (.22, .38, .09), teal, 8, 4)
    done('S3_Sister', SISTER + V((0, .3, -1.2)), 'AO_Rock')
    start(); sister_lids(SISTER, k); done('S3_SisterLids', SISTER + V((0, -.98, .17)) * 1, 'S3_Sister')
    start(); phone_arms(SISTER, k); done('S3_SisterPhone', SISTER + V((0, -.7, -.45)), 'S3_Sister')


def tier4():
    """Growing pains: a height chart as tall as she is, with marks far above it."""
    start()
    c = V((5.1, 2.9, 0))
    u, v, n = turned(-9)
    beam((3.6, 3.5, .1), (4.9, 3.05, 4.9), (.42, .30), wood, .03)
    beam((3.62, 2.4, .1), (4.7, 3.0, 4.3), (.30, .22), wood, .03)
    lo, hi, w = 4.4, 14.9, 2.5
    box(c + Z * (lo + hi) / 2, (w + .3, .26, hi - lo + .3), teal, .05, (u, v, n))
    for k in range(2):
        a, b_ = lo + (hi - lo) * k / 2, lo + (hi - lo) * (k + 1) / 2
        q = c - v * .15
        b = len(G.vs)
        G.vs.extend([q - u * w / 2 + Z * a, q + u * w / 2 + Z * a, q + u * w / 2 + Z * b_, q - u * w / 2 + Z * b_])
        face([b, b + 1, b + 2, b + 3], chart, [(0, 0), (1, 0), (1, 1), (0, 1)], False)
    for k, z in enumerate((5.6, 6.9, 8.4, 10.2, 12.3)):        # how fast they grow up
        box(c + Z * z - v * .18 + u * (.62), (1.15, .06, .13), [orange, red][k % 2], .01, turned(-9, 0, 4 - 3 * k))
        ball(c + Z * (z + .34) - v * .22 + u * .95, .14, ink, 7, 5)
    # it was not enough, so somebody added a plank, and another one
    box(c + Z * 15.5 - v * .05 - u * .3, (.95, .16, 2.2), plank, .03, turned(-9, 0, -3))
    box(c + Z * 16.9 - v * .16 - u * .1, (.75, .14, 1.6), cream, .03, turned(-9, 0, 5))
    for k, z in enumerate((15.4, 16.2, 16.9, 17.5)): box(c + Z * z - v * .26 - u * .15, (.95, .05, .13), [red, orange][k % 2], .01, turned(-9, 0, 5 - 4 * k))
    pipe([c + Z * 17.6 - u * .1 - v * .2, c + Z * 18.1 - u * .06 - v * .25], .07, wood, 6)
    b = len(G.vs)
    G.vs.extend([c + Z * 18.1 - v * .25, c + Z * 17.6 - v * .25, c + Z * 17.85 - v * .3 + u * .95])
    for f in ([b, b + 1, b + 2], [b + 2, b + 1, b]): face(f, orange, [(.2, .8), (.2, .2), (.8, .5)], False)
    done('S4_Chart', (3.8, 3.2, .1), 'AO_Lift')


def tier5():
    """Steel toecaps: iron spines, and a rack of flattened shoes as trophies."""
    crest('S5_Crest', 'iron')
    hidden(crest('S5_Crest_Limp', 'iron', 1.))
    start()
    c = V((-5.35, .65, 0))
    u, v, n = turned(16)
    beam((-3.6, 1.7, .1), (-4.9, .95, 4.9), (.38, .30), wood, .03)
    lo, hi = 4.5, 12.6
    for s in (-1, 1): beam(c + u * s * 1.25 + Z * lo, c + u * s * 1.25 + Z * hi, (.22, .26), wood, .03)
    box(c + Z * (lo + hi) / 2 + v * .12, (2.4, .10, hi - lo - .2), navy, .02, (u, v, n))
    for k in range(4):
        z = lo + .55 + 2.0 * k
        box(c + Z * z, (2.7, .42, .14), orange, .03, (u, v, n))
        q = c + Z * (z + .98) - v * .10
        lean = turned(16 + [0, 5, -4, 0][k], -6, [-8, 9, -12, 7][k])
        shoe(q, lean, k)
        box(c + Z * (z + .02) - v * .24, (.8, .05, .20), gold, .01, (u, v, n))
    ball(c + u * -1.25 + Z * (hi + .1), .22, gold, 8, 5)
    ball(c + u * 1.25 + Z * (hi + .1), .22, gold, 8, 5)
    done('S5_Shoes', (-3.8, 1.6, .1), 'AO_Lift')


def shoe(q, ax, kind):
    """One flattened shoe, seen from above, with a hole in it."""
    u, v, n = ax
    v2 = -v                                                  # towards the viewer
    sole = [(-.30, -.78), (-.10, -.90), (.14, -.86), (.30, -.62), (.28, -.20), (.36, .18), (.42, .52), (.28, .82), (.02, .92), (-.26, .80), (-.38, .46), (-.30, .05), (-.24, -.30), (-.36, -.56)]
    main, trim = [(steel, navy), (orange, cream), (teal, yellow), (wood, orange)][kind]
    slab(q, u, n, v, sole, .16, rub, .02)
    slab(q + v2 * .13, u, n, v, [(x * .92, z * .94) for x, z in sole], .14, main, .04)
    slab(q + v2 * .21, u, n, v, [(x * .72, z * .42 - .42) for x, z in sole], .06, rub, .01)
    if kind == 0: ball(q + v2 * .16 + n * .60 + u * .02, (.38, .13, .34), steel, 12, 7, (u, v, n))           # the famous steel toecap
    for k in range(3): box(q + v2 * .235 + n * (.10 + .20 * k) + u * .02, (.50 - .03 * k, .05, .07), trim, .01, (u, v, n))
    lat(q + v2 * .20 + n * [.62, .55, .50, .60][kind] + u * .06, v2, [(0, .13), (.05, .12)], [red, ink, ink, ink][kind], 8)


def tier6():
    """Please Sit Down: the headmistress."""
    # a throne of school desks. It lifts her by 6.6 m
    start()
    def desk(p, z=0., x=0., y=0., k=1., top=wood, legs=teal):
        u, v, n = turned(z, x, y)
        p = V(p)
        box(p + n * 1.10 * k, (2.5 * k, 1.5 * k, .20 * k), top, .04, (u, v, n))
        box(p + n * .86 * k, (2.2 * k, 1.25 * k, .30 * k), plank, .03, (u, v, n))
        for sx in (-1, 1):
            for sy in (-1, 1): beam(p + (u * sx * 1.05 + v * sy * .58) * k + n * .75 * k, p + (u * sx * 1.12 + v * sy * .62) * k, (.13 * k, .13 * k), legs, 0)
            rod(p + (u * sx * 1.10 - v * .6) * k + n * .22 * k, p + (u * sx * 1.10 + v * .6) * k + n * .22 * k, .05 * k, legs, 5)
    cs = [teal, orange, navy, teal, orange]
    base = .15
    r_ = random.Random(4)
    for lev in range(5):
        z = base + 1.27 * lev
        half = 2.62 - .06 * lev
        k = 0
        for x in (-half + .0, 0, half - .0):
            for y in (-2.85, 2.55):
                if y < 0 and lev >= 2 and x == 0: continue       # the beanbag stands here
                desk((x, y + .25 * (lev % 2), z), 4 * r_.uniform(-1, 1) + (0 if lev % 2 else 180), 0, 0, 1.03, [wood, plank, cream][(lev + k) % 3], cs[(lev + k) % 5])
                k += 1
        for x in (-half, half): desk((x, -.10, z), 90 + 5 * r_.uniform(-1, 1), 0, 0, 1.03, [plank, wood][lev % 2], cs[(lev + 2) % 5])
    box((0, 0, 6.62), (7.6, 7.4, .30), wood, .05)
    for x, y, a, s in ((-3.9, -2.6, 24, 1), (3.95, -.4, -30, -1), (3.7, 3.4, 60, 1)):              # and a few that stick out
        desk((x, y, 4.0), a, 14 * s, 18 * s, .8, orange, navy)
    done('S6_Desks', O, 'AO_Root')
    start()                                                  # the seat itself, with armrests in the old place
    for y in (-1.7, 1.75): desk((0, y, 1.55), 0, 0, 0, 1.18, wood, teal)
    desk((0, 0, .12), 0, 0, 0, 1.25, plank, orange)
    slab((0, -.1, 3.05), X, Y, Z, rect(5.4, 5.2, .8, 4), .46, quilt, .14, True)
    for s in (-1, 1):
        for y in (-1.8, 1.1):
            beam((s * 3.5, y, .1), (s * 3.95, y, 5.15), (.24, .24), teal, .02)
        box((s * 3.95, -.9, 5.28), (1.0, 4.9, .26), wood, .05)
        box((s * 3.95, -.9, 5.05), (.8, 4.5, .24), plank, .03)
    for s in (-1, 1): beam((s * 2.5, 3.1, .1), (s * 2.7, 4.2, 11.4), (.32, .26), teal, .03)
    ax = turned(0, -6)
    box((0, 4.0, 8.4), (5.9, .22, 5.2), wood, .06, ax)          # a blackboard as a back
    box((0, 4.13, 8.4), (5.5, .10, 4.8), slate, .02, ax)
    for s in (-1, 1): ball((s * 2.72, 4.28, 11.65), .36, gold, 9, 6)
    letters('I MUST NOT', .75, .04, (cream, cream), lambda x, z, o: V((-x, 4.10 + (z + 1.25) * .10 + .10 + o, 9.45 + z)), 4.4)
    letters('SIT DOWN', .75, .04, (cream, cream), lambda x, z, o: V((-x, 4.10 + (z - .1) * .10 + .10 + o, 8.3 + z)), 3.8)
    done('S6_Seat', O, 'AO_Rock')

    start()                                                  # the gown: open in front, holes for the spines
    n, rows = 40, []
    for j in range(9):
        t = j / 8
        r = []
        for i in range(n + 1):
            a = radians(-90 + 39 + (282) * i / n)
            el = radians(60 - 95 * min(1, t * 1.25))
            d = V((cos(a) * cos(el), sin(a) * cos(el), sin(el)))
            p = on_body(d, .16)
            if t > .8:
                q = (t - .8) / .2
                p = p + V((cos(a) * .7 * q, sin(a) * .55 * q, -1.6 * q))
            fold = .10 * sin(i * 1.9) * t
            r.append(p + V((cos(a), sin(a), 0)) * fold)
        rows.append(r)
    sheet(rows[::-1], gown, lambda j, i: (tw(i / 10 + .001), j / 8), thick=.08)
    for s in (0, n): pipe([r[s] for r in rows], .17, orange, 6)
    pipe(rows[0][1:-1], .20, orange, 7)
    # a very proper bow
    k = on_body((0, -1, -.47), .62)
    for s in (-1, 1): slab(k + V((s * .52, .06, 0)), *turned(s * 14, 0, 0), [(-s * .42, -.12), (s * .45, -.40), (s * .50, .40), (-s * .42, .12)][::s], .20, orange, .05)
    for s in (-1, 1): slab(k + V((s * .24, .04, -.52)), *turned(s * 8, 0, s * -14), [(-.17, -.46), (0, -.34), (.17, -.46), (.11, .40), (-.11, .40)], .10, orange, .02)
    ball(k + V((0, -.06, 0)), (.21, .17, .21), gold, 9, 6)
    done('S6_Gown', C, 'AO_Body')
    crest('S6_Crest', 'iron', 0, .84, True)
    hidden(crest('S6_Crest_Limp', 'iron', 1.))

    start()                                                  # a cap that sits on top of all that hair
    z = 16.75
    lat((0, .35, z - 1.05), Z, [(0, 1.75), (.12, 1.80), (1.05, 1.62)], gown, 20, False)
    box((0, .35, z + .08), (5.2, 5.2, .20), gown, .04, turned(45))
    ring((0, .35, z - .98), Z, 1.79, .13, orange, 22, 6)
    ball((0, .35, z + .24), .20, orange, 8, 5)
    e = V((3.0, -.35, z + .16))
    pipe([V((0, .35, z + .26)), V((1.5, .0, z + .30)), e, e + V((.35, -.1, -.5)), e + V((.38, -.1, -1.3))], .07, orange, 6)
    lat(e + V((.38, -.1, -2.5)), Z, [(0, .28), (.7, .24), (1.0, .15), (1.25, .10)], orange, 9)
    done('S6_Cap', (0, .35, z - 1.0), 'AO_Body')

    def cane(h):
        d = V((-.16, -.30, 1)).normalized()
        a, b = h - d * 1.6, h + d * 4.6
        rod(a, b, .12, wood, 8, r2=.10)
        pipe(catmull([a, a - d * .45, a - d * .7 + V((.35, 0, -.02)), a - d * .45 + V((.75, 0, 0)), a + V((.8, 0, .1))], 3), .12, wood, 8)
        ball(b, .16, tip, 8, 5)
    arms('S6_', {'L': (V((3.95, -2.85, 6.0)), (.0, -1, -.35), (0, -.2, 1), False), 'R': (V((-4.35, -3.75, 7.15)), (.25, -1, .3), (-.7, -.2, .7), False)}, extra={'R': cane}, sleeve=gown)

    start()                                                  # so soft. So comfortable. Nothing to worry about
    beanbag_shape(V((0, -2.75, 2.95)), 1.62)
    board((0, -4.02, 2.15), 3.4, .78, .12, white, orange, 0, 6)
    letters('PLEASE SIT DOWN', .34, .05, (red, red), lambda x, z, o: V((x, -4.115 - o + z * .10, 2.15 + z)), 2.95)
    done('S6_Beanbag', (0, -2.75, 2.7), 'AO_Root')


def beanbag_shape(c, r, n=24, k=13, sag=1.):
    """A big soft drop with a seam and a dent to sit in."""
    rows = []
    for j in range(k + 1):
        t = j / k
        h = 1 - (1 - t) ** 1.0
        z = -.42 + 1.32 * h
        w = (sin(pi * min(1, .20 + .80 * t)) ** .62) * (1.12 - .34 * t)
        if j == k: w = .10
        row = []
        for i in range(n):
            a = tau * i / n
            q = w * (1 + .035 * sin(a * 6 + t * 3) * (1 - t))
            dent = .20 * sag * max(0, -sin(a)) * max(0, t - .45) * 1.6
            row.append(V(c) + V((cos(a) * q, sin(a) * q + dent * .8, z - dent)) * r)
        rows.append(row)
    b, m = len(G.vs), n // 6
    G.vs.extend(sum(rows, []))
    for j in range(k):                                                     # six pieces of cloth, a seam between each two
        for i in range(n):
            u0, u1, q = (i % m) / m, (i % m + 1) / m, (i + 1) % n
            face([b + j * n + i, b + j * n + q, b + j * n + n + q, b + j * n + n + i], bean, [(u0, j / k), (u1, j / k), (u1, (j + 1) / k), (u0, (j + 1) / k)])
    face([b + i for i in range(n)][::-1], cream)
    face([b + k * n + i for i in range(n)], cream)
    for m in range(6):
        i = int(m * n / 6)
        pipe([rows[j][i] for j in range(0, k + 1)], .028 * r, orange, 5)
    ball(V(c) + V((0, 0, .93)) * r, .13 * r, orange, 8, 6)


tier1()
tier2()
tier3()
tier4()
tier5()
tier6()
