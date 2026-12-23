"""The base tower: a rocking chair, a round granny full of spines and a very small kindergarten. L is her left, at +X.

Runs inside build.py. Every size here is for the base tower, before a tier lifts her up."""
C = V((0, .15, 6.4))                                        # middle of her body
R = V((3.45, 3.25, 3.25))
FRONT = V((0, -1, .16)).normalized()                        # where she looks
SHOULDER = {'L': V((3.05, -1.05, 6.75)), 'R': V((-3.05, -1.05, 6.75))}
ELBOW = {'L': V((4.75, -1.55, 5.75)), 'R': V((-4.65, -2.35, 5.95))}
HAND = {'L': V((3.95, -2.75, 5.86)), 'R': V((-3.55, -4.05, 7.95))}
EYE = {'L': V((1.12, -2.72, 7.30)), 'R': V((-1.12, -2.72, 7.30))}
MOUTH = V((0, -3.12, 5.62))
CROWN = V((0, .10, 9.45))                                   # where bun, cap and headband sit
FENCE = 3.86


def on_body(d, out=0.):
    """The point of her body in one direction."""
    d = V(d).normalized()
    k = 1 / sqrt((d.x / R.x) ** 2 + (d.y / R.y) ** 2 + (d.z / R.z) ** 2)
    return C + d * (k + out)


# ---- the ground: a soft play mat, a fence, and everything a kindergarten needs
def ground():
    pivot('AO_Root')
    start()
    slab((0, 0, .06), X, Y, Z, rect(7.9, 7.9, .7, 4), .12, teal, .03)
    slab((0, 0, .125), X, Y, Z, rect(7.3, 7.3, .6, 4), .05, grass, .015)
    for i, (x, y, s, a) in enumerate(((-2.95, -2.75, .8, 12), (-3.35, -.3, .7, -18), (3.3, 2.9, .75, 25), (-2.9, 3.05, .8, 40))):       # building blocks nobody has put away
        b = len(G.vs)
        u, v, n = turned(a)
        p = V((x, y, .15 + s / 2))
        box(p, (s, s, s), [orange, teal, yellow, red][i], .05, (u, v, n))
        for q, (d, w) in enumerate(((-v, u), (u, v), (-u, -v), (v, -u))):
            c = p + d * (s / 2 + .006)
            j = len(G.vs)
            G.vs.extend([c - w * s * .42 - n * s * .42, c + w * s * .42 - n * s * .42, c + w * s * .42 + n * s * .42, c - w * s * .42 + n * s * .42])
            k = (i + q) % 4
            u0, v0 = (k % 2) * .5, .5 - (k // 2) * .5
            face([j, j + 1, j + 2, j + 3], abc, [(u0, v0), (u0 + .5, v0), (u0 + .5, v0 + .5), (u0, v0 + .5)], False)
    done('AO_Ground', O, 'AO_Root')

    start()                                                  # a low picket fence with a gate that nobody closes
    def fence(a, b, n):
        a, b = V(a), V(b)
        d = (b - a).normalized()
        side = d.cross(Z)
        for z in (.34, .72): beam(a + Z * z, b + Z * z, (.07, .09), cream, 0)
        for i in range(n):
            p = a.lerp(b, (i + .5) / n) + side * .07
            h = .98 + .10 * sin(i * 2.7)
            w = .13
            slab(p + Z * .12, d, Z, side, [(-w, 0), (w, 0), (w, h - .16), (0, h), (-w, h - .16)], .07, [cream, cream, teal, cream, orange][i % 5], 0)
    f = FENCE
    fence((-f, -f, 0), (-1.75, -f, 0), 6)
    fence((1.75, -f, 0), (f, -f, 0), 6)
    fence((-f, 1.0, 0), (-f, -f, 0), 12)
    fence((f, -f, 0), (f, -2.7, 0), 3)
    for x, y in ((-f, -f), (-1.75, -f), (1.75, -f), (f, -f), (-f, 1.0), (f, -2.7)):
        rod((x, y, .1), (x, y, 1.28), .11, orange, 8)
        ball((x, y, 1.36), .17, cream, 8, 5)
    u, v, n = turned(-58)                                    # the open gate
    g = V((-1.72, -f, 0))
    for i in range(4): slab(g + u * (.22 + .3 * i) + Z * .16, u, Z, -v, [(-.12, 0), (.12, 0), (.12, .8), (0, .94), (-.12, .8)], .07, [teal, cream][i % 2], 0)
    for z in (.4, .76): beam(g + Z * z, g + u * 1.3 + Z * z, (.06, .07), cream, 0)
    done('AO_Fence', O, 'AO_Root')

    start()                                                  # the sign and the number plate
    for x in (2.35, 3.45): rod((x, -3.62, .1), (x, -3.62, 2.2), .075, wood, 8)
    board((2.9, -3.74, 2.35), 1.95, 1.85, .12, days, orange, -6, 5)
    done('AO_Days', (2.9, -3.62, .1), 'AO_Root')
    for x in (-3.3, -2.2): rod((x, -3.62, .1), (x, -3.62, 1.9), .075, wood, 8)
    board((-2.75, -3.74, 2.1), 1.9, 1.7, .12, plate, orange, 6, 5)
    done('AO_Plate', (-2.75, -3.62, .1), 'AO_Root')

    # six coat hooks with six tiny hats
    u, v, n = turned(-62)
    c = V((-3.28, .55, 0))
    for s in (-1.2, 1.2): beam(c + u * s, c + u * s + Z * 1.85, (.14, .14), wood, 0)
    box(c + Z * 1.62, (2.9, .12, .42), teal, .04, (u, v, n))
    for i in range(6):
        p = c + u * (-1.2 + .48 * i) - v * .1 + Z * 1.56
        rod(p + v * .06, p - v * .16 + Z * .05, .03, gold, 6)
        q = p - v * .17 + Z * .04
        t = [yellow, orange, cream, teal, red, yellow][i]
        lat(q, Z - v * .3, [(-.06, .23), (-.03, .24), (0, .15), (.10, .14), (.17, .08)], t, 9)
    done('AO_Hooks', O, 'AO_Root')

    start()                                                  # a slide for very short legs
    x = 3.28
    for y in (1.75, 2.35):
        for s in (-.36, .36): rod((x + s, y, .1), (x + s, y, 2.3), .05, orange, 6)
    box((x, 2.05, 1.62), (.8, .72, .08), wood, .02)
    for k in range(4): rod((x - .36, 2.42, .42 + .36 * k), (x + .36, 2.42, .42 + .36 * k), .04, cream, 6)
    path = [(x, 1.72, 1.66), (x, 1.35, 1.52), (x, .7, 1.02), (x, 0., .56), (x, -.5, .36), (x, -.95, .34)]
    path = catmull(path, 2)
    prof = [(-.36, .20), (-.33, .03), (0, 0), (.33, .03), (.36, .20)]
    sheet([[p + V((a, 0, b)) for a, b in prof] for p in path], lambda j, i: teal if i in (1, 2) else cream, thick=.05)
    done('AO_Slide', O, 'AO_Root')


# ---- the chair
def rocker(y, r=9.6, y0=.2): return r - sqrt(r * r - (y - y0) ** 2)


def chair():
    pivot('AO_Lift', O, 'AO_Root')
    pivot('AO_Rock', (0, .2, .12), 'AO_Lift')
    start()
    for s in (-1, 1):
        x = s * 2.45
        ys = [-3.55 + 7.3 * i / 12 for i in range(13)]
        pts = [V((x, y, .30 + rocker(y))) for y in ys]
        pipe(pts, [.13] + [.185] * 11 + [.13], wood, 8, flat=1.25, up=Z)
        ball(pts[0], .22, orange, 8, 5)
        ball(pts[-1], .22, orange, 8, 5)
        for y0, y1 in ((-2.1, -2.25), (2.0, 2.45)):
            a, b = V((x, y1, .34 + rocker(y1))), V((s * 2.5, y0, 2.75))
            lat(a, b - a, [((b - a).length * h, r) for h, r in ((0, .13), (.18, .20), (.30, .13), (.5, .21), (.7, .13), (.84, .20), (1, .15))], teal, 10, True, lambda i, j: orange if j in (1, 4) else teal)
        # armrest with a scroll, on two turned posts
        arm_ = [V((s * 3.62, 2.65, 5.35)), V((s * 3.78, 1.2, 5.40)), V((s * 3.90, -.8, 5.42)), V((s * 3.95, -2.6, 5.40)), V((s * 3.95, -3.25, 5.20)), V((s * 3.95, -3.35, 4.92))]
        pipe(catmull(arm_, 3), .23, wood, 8, flat=.62, up=X)
        for y in (-2.0, 1.0):
            a, b = V((s * 2.75, y, 2.9)), V((s * 3.86, y - .1, 5.28))
            lat(a, b - a, [((b - a).length * h, r) for h, r in ((0, .11), (.2, .17), (.35, .11), (.55, .18), (.75, .11), (1, .13))], teal, 8, True, lambda i, j: orange if j in (1, 3) else teal)
        # back post
        a = [V((s * 2.45, 2.55, 2.8)), V((s * 2.6, 3.25, 5.4)), V((s * 2.65, 3.85, 8.2)), V((s * 2.55, 4.35, 10.2))]
        pipe(catmull(a, 2), .19, teal, 8)
        ball(a[-1] + Z * .2, .32, orange, 9, 6)
    slab((0, 0, 2.86), X, Y, Z, rect(5.5, 5.3, .5, 3), .24, wood, .05)
    for y in (-2.2, 2.4): rod((-2.4, y, 1.3), (2.4, y, 1.3), .10, orange, 8)
    slab((0, -.1, 3.12), X, Y, Z, rect(5.3, 5.1, .8, 4), .42, quilt, .14, True)
    for i in range(5):
        x = (i - 2) * .92
        beam((x, 2.95, 4.2), (x * 1.02, 4.1, 9.0), (.42, .10), [cream, teal, cream, teal, cream][i], 0)
    top = [V((-2.62, 4.1, 9.0)), V((-1.4, 4.28, 9.62)), V((0, 4.36, 9.9)), V((1.4, 4.28, 9.62)), V((2.62, 4.1, 9.0))]
    pipe(catmull(top, 3), .30, wood, 8, flat=.45, up=Y)
    done('AO_Chair', (0, .2, .12), 'AO_Rock')


# ---- herself
def spines(name, kind='plain', limp=0., only=None, grow=1., where=None):
    """All her spines. They keep away from her face, her arms and the seat."""
    start()
    k = 0
    for d in fan(132, FRONT, 52, -.36):
        if where and not where(d): continue
        if d.angle(V((0, -.12, 1))) < radians(26 if d.y < .05 else 13): continue          # room for the bun
        side = abs(d.x) > .74 and d.z < .36 and d.y < .10                              # room for the arms
        if side or d.z < -.16 and d.y < .45: continue
        near = d.angle(FRONT)
        l = 1.75 + 2.05 * min(1, max(0, near - radians(53)) / radians(34))             # short around the face, like a fringe
        if d.z < .15: l = min(l, 3.0 + d.z * 3)
        l *= .92 + .16 * ((k * .618) % 1)
        if d.z > .86: l += .35
        out = (d + V((0, 0, .10))).normalized()
        spine(on_body(d, -.16), out, l * grow, .30 + .055 * (l > 2.6), kind, limp, 9 if l > 2.6 else 7, .10)
        k += 1
    return done(name, C, 'AO_Body', 60)


def body():
    start()
    ball(C, tuple(R), ink, 30, 20)
    # her face, one clean oval
    oval(C + V((0, 0, .32)), FRONT, 2.52, 2.18, mauve, .06, 40, 9)
    for s in (-1, 1): oval(on_body((s * .56, -.92, -.08)), V((s * .5, -1, 0)), .44, .30, blush, .03, 18, 3)
    nose = on_body((0, -1, .02))
    ball(nose + V((0, -.08, .05)), (.34, .36, .29), mauve, 14, 9)
    done('AO_Body', (0, .15, 3.2), 'AO_Rock')

    # apron: a bib and a skirt with a frill
    start()
    def drape(w0, w1, z0, z1, off, nx, ny, wave=0., m=apron):
        rows = []
        for j in range(ny + 1):
            t = j / ny
            z, w = z1 + (z0 - z1) * t, w1 + (w0 - w1) * t
            r = []
            for i in range(nx + 1):
                x = (i / nx - .5) * w
                q = 1 - (x / R.x) ** 2 - ((z - C.z) / R.z) ** 2
                y = C.y - R.y * sqrt(max(.03, q))
                r.append(V((x, y - off - wave * t * (.5 + .5 * cos(i * 2.2)), z)))
            rows.append(r)
        sheet(rows[::-1], m, thick=.06)
    drape(3.0, 1.9, 4.35, 5.05, .10, 8, 3)
    for s in (-1, 1): sheet([[on_body(V((s * (.30 + .52 * t) + w * .10, -1 + .12 * t, -.42 + .16 * t)), .09) for w in (-.5, .5)] for t in (0, .5, 1)][::s], cream)
    drape(4.9, 3.9, 3.35, 4.42, .20, 14, 4)
    band = [on_body(V((x, -1, -.60)), .22) for x in (-.72, -.5, -.25, 0, .25, .5, .72)]
    pipe(band, .13, orange, 6)
    box(on_body((.42, -1, -.70), .34), (1.1, .10, .62), orange, .03, turned(-20, -24))       # a pocket with a hanky
    slab(on_body((.42, -1, -.70), .34) + V((0, 0, .36)), *turned(-20, -24), [(-.3, -.1), (.35, -.1), (.2, .3), (-.05, .12), (-.2, .34)], .05, white)
    done('AO_Apron', C, 'AO_Body')

    # knees, striped stockings and slippers with a bobble
    start()
    for s in (-1, 1):
        a, b, c = V((s * 1.15, -2.0, 3.75)), V((s * 1.42, -3.62, 3.62)), V((s * 1.42, -3.55, 1.62))
        pts = catmull([a, a.lerp(b, .6), b + V((0, -.05, -.12)), b.lerp(c, .5) + V((0, -.1, 0)), c], 3)
        pipe(pts, .43, sock, 10, colors=lambda i, j: [cream, teal, cream, orange][j % 4])
        toe = V((s * 1.5, -4.05, 1.32))
        ball(toe, (.60, .98, .44), knit, 12, 8, turned(s * 8))
        ring(toe + V((s * -.05, .42, .26)), V((0, .35, 1)), .44, .13, hair, 12, 6)
        ball(toe + V((s * .05, -.62, .36)), .27, cream, 8, 6)
    done('AO_Legs', (0, -1.9, 3.7), 'AO_Rock')

    # eyes. The lids are heavy, she has been up since five
    for n, s in (('L', 1), ('R', -1)):
        e = EYE[n]
        start()
        ball(e, .86, white, 20, 12)
        d = V((-s * .10, -1, -.10)).normalized()
        oval(e, d, .50, .50, iris, .022, 22, 4)
        done('AO_Eye_' + n, e, 'AO_Body')
        start()
        ax = turned(0, 4, s * 13)
        shell(e, (.94, .94, .94), lidskin, 27, 89, 20, 6, ax, .05)
        ring(e + ax[2] * .43 - ax[1] * .03, ax[2], .845, .045, ink, 20, 5)
        done('AO_Lid_' + n, e, 'AO_Body')
        start()                                              # the lower lid only shows when she sleeps or laughs
        shell(e, (.92, .92, .92), lidskin, -89, -42, 18, 4, turned(0, -8, s * -6), .04)
        done('AO_LidLow_' + n, e, 'AO_Body')
        start()
        b = [on_body(V((s * x, -1, z)), .14) for x, z in ((.13, 1.02), (.34, .93), (.58, .73), (.74, .47))]
        pipe(catmull(b, 2), [.05, .10, .13, .15, .14, .11, .05], hair, 7)
        done('AO_Brow_' + n, b[1], 'AO_Body')
    # half-moon glasses on the tip of her nose, on a chain
    start()
    y = -3.92
    for s in (-1, 1):
        c = V((s * .86, y, 6.80))
        arc = [c + V((.66 * cos(a), s * 0, .66 * sin(a))) for a in [pi + pi * k / 10 for k in range(11)]]
        pipe(arc + [c + V((.66, 0, .05)), c + V((-.66, 0, .05))], .055, gold, 6, True)
        i = len(G.vs)
        G.vs.extend(arc)
        face(list(range(i, i + 11)), GLASS, smooth=False)
        hinge = c + V((s * .66, 0, .02))
        side = on_body(V((s * .92, -.62, .20)), .10)
        pipe([hinge, hinge.lerp(side, .55) + V((s * .18, 0, .08)), side], .05, gold, 6)
        low = on_body(V((s * .78, -.62, -.42)), .16)
        chain = curve(side, side + V((s * .35, -.5, -.9)), low + V((s * .5, -.3, .5)), low, 9)
        for q in chain[1:]: ball(q, .075, gold, 6, 4)
    pipe([V((-.22, y, 6.82)), V((0, y - .06, 6.98)), V((.22, y, 6.82))], .055, gold, 6)
    done('AO_Glasses', (0, y, 6.9), 'AO_Body')

    # two mouths. A small worried one, and the one for OH NO
    start()
    m = [on_body(V((x, -1, z)), .055) for x, z in ((-.15, -.212), (-.08, -.190), (0, -.206), (.08, -.222), (.15, -.196))]
    pipe(catmull(m, 2), [.03, .055, .07, .075, .08, .075, .07, .055, .03], mouth, 6)
    done('AO_Mouth', m[2], 'AO_Body')
    start()
    p = on_body((0, -1, -.27))
    oval(p, V((0, -1, -.15)), .40, .50, mouth, .05, 18, 3)
    ring(on_body((0, -1, -.27), .04), V((0, -1, -.15)), .43, .075, blush, 18, 6)
    ball(p + V((0, .03, -.24)), (.22, .10, .14), red, 10, 6)
    hidden(done('AO_Mouth_Oh', p, 'AO_Body'))

    # a bun with two knitting needles in it
    start()
    c = CROWN + V((0, -.25, .55))
    lat(CROWN + V((0, -.25, -.28)), V((0, -.18, 1)), [(0, 1.55), (.22, 1.42), (.42, 1.0)], hair, 18)
    ball(c + V((0, 0, .15)), (1.18, 1.12, 1.0), hair, 16, 10)
    for a in range(3): ring(c + V((0, 0, .15)), V((sin(a * 2.1), cos(a * 2.1), .8)), 1.02, .20, hair, 18, 5)
    for s in (-1, 1):
        a, b = c + V((-s * 2.0, -.25, -.55)), c + V((s * 2.35, -.35, 1.75))
        rod(a, b, .085, [teal, orange][s > 0], 8, r2=.095)
        lat(a, a - b, [(0, .085), (.4, .02)], [teal, orange][s > 0], 8)
        ball(b, .27, [teal, orange][s > 0], 9, 6)
    done('AO_Bun', CROWN, 'AO_Body')


def hand(p, d, up, s, point=False, size=1.):
    """A chunky hand at p. d is where the fingers go, up is the back of the hand, s which side the thumb is on."""
    d, up = V(d).normalized(), V(up).normalized()
    side = d.cross(up).normalized() * s
    k = size
    ball(p + d * .22 * k, (.42 * k, .36 * k, .26 * k), ink, 12, 8, (side, d, up))
    for i in range(3):
        q = p + d * .42 * k + side * (i - 1) * .27 * k
        if point and i == 1:
            pipe([q, q + d * .42 * k + up * .04, q + d * .95 * k + up * .02], [.15 * k, .14 * k, .12 * k], ink, 8)
            ball(q + d * .98 * k, .15 * k, tip, 8, 5)
        else:
            pipe([q, q + d * .30 * k, q + d * .42 * k - up * .24 * k, q + d * .20 * k - up * .42 * k], .145 * k, ink, 7)
            ball(q + d * .20 * k - up * .44 * k, .15 * k, tip, 7, 5)
    t = p + side * .34 * k + d * .1 * k
    pipe([t, t + side * .24 * k + d * .22 * k - up * .10 * k, t + side * .16 * k + d * .52 * k - up * .22 * k], .14 * k, ink, 7)
    ball(t + side * .15 * k + d * .55 * k - up * .23 * k, .145 * k, tip, 7, 5)


ARMS = {}


def arms(pre, hands, elbows=ELBOW, sides='LR', sleeve=knit, parent='AO_Body', extra=None):
    """Upper arm and forearm with hand, on their own joints. hands: side -> (hand point, finger direction, back of the hand, points)"""
    for n in sides:
        s = 1 if n == 'L' else -1
        a, b, (h, d, up, pt) = SHOULDER[n], elbows[n], hands[n]
        h = V(h)
        start()
        ball(a, .62, sleeve, 12, 8)
        pipe([a, a.lerp(b, .5) + V((0, 0, .06)), b], [.56, .54, .50], sleeve, 12)
        ball(b, .50, sleeve, 12, 8)
        done(pre + 'UpArm_' + n, a, parent)
        start()
        w = (h - b).normalized()
        pipe([b, b.lerp(h, .45), h - w * .42], [.49, .46, .42], sleeve, 12)
        ring(h - w * .42, w, .37, .13, cream, 14, 6)
        rod(h - w * .5, h, .25, ink, 10)
        hand(h, d, up, -s, pt)
        if extra and n in extra: extra[n](h)
        done(pre + 'Arm_' + n, b, pre + 'UpArm_' + n)
        ARMS[pre + n] = (V(a), V(b), h)


ground()
chair()
body()
# two corners behind her are parts of their own, for tiers that need the room
LEFT_NOOK = lambda d: d.x < -.30 and d.y > .20 and d.z < .86
RIGHT_NOOK = lambda d: d.x > .30 and d.y > .20 and d.z < .86
for pre_, kind_ in (('AO_', 'plain'), ('S1_', 'pencil')):
    spines(pre_ + 'Spines', kind_, where=lambda d: not LEFT_NOOK(d) and not RIGHT_NOOK(d))
    spines(pre_ + 'Spines_BackR', kind_, where=LEFT_NOOK)
    spines(pre_ + 'Spines_BackL', kind_, where=RIGHT_NOOK)
    hidden(spines(pre_ + 'Spines_Limp', kind_, limp=1.))
arms('AO_', {'L': (HAND['L'], (.0, -1, -.35), (0, -.2, 1), False), 'R': (HAND['R'], (.18, -.15, 1), (-.3, .9, .2), True)})
start()                                                     # the child she kisses goodbye. Only in the move
urchin((0, 0, 0), 1.25, 'night', 'awake', n=22)
hidden(done('AO_Child', O, 'AO_Rock'))
