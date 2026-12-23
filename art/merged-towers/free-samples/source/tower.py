"""Every piece of Free Samples. build() fills PARTS with name: (object, bone).

The tower stands on a pair of linked squares: 8 x 8 m each, middles 18 m apart along X. Big Phony has the square at -X and pretends to be an ice cream.
Brain Freeze has the one at +X, makes him cold, and has something in his fridge. The sign hangs between them, over the way through.
"""
import os

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/kit.py', encoding='utf8').read())
towers = _load('free_towers', HERE + '/towers.py')

MIDDLE = V((-9, 0, 0))                                                  # Big Phony
FRIDGE = V((9, 0, 0))
RIM = 8.75                                                              # the edge of his cone
SIGN = V((.75, 0, 7.05))                                                # the middle of the sign
KNOB = V((4.35, -3.35, 13.0))                                           # what the penguin pulls
BEAK = V((9, -2.76, 12.05))
NECK = V((9, 0, 9.9))
BAG = V((9, .35, 2.62))                                                 # the middle of the bag's bottom, in the fridge


def basis(along, flat):
    """Axes of a hand: Z runs along the fingers, Y out of the back of the hand."""
    w = V(along).normalized()
    f = V(flat)
    f = (f - w * f.dot(w)).normalized()
    return Matrix((f.cross(w), f, w)).transposed()


# ---- the penguin's arms at rest. L is his left, on the outside
SHOULDER = {'L': V((12.35, -.25, 9.80)), 'R': V((5.65, -.25, 9.80))}
ALONG = {'L': V((.10, -.75, .60)), 'R': V((-.10, -.35, .95))}
FLAT = {'L': V((.95, .20, .1)), 'R': V((.10, .95, .35))}
UPPER, LOWER = 3.30, 3.45
HAND = {'L': V((12.75, -4.45, 9.75)), 'R': KNOB - V((-.02, -.10, 1.05))}         # wrists
POLE = {'L': V((17.0, -1.5, 6.0)), 'R': V((-2.0, -3.0, 11.0))}
# ---- Big Phony's arms at rest: wrist, where the elbow points, fingers, palm
PHONY_HANDS = {'L': ((-16.0, -2.7, 18.7), (-1, .1, -.9), (-.12, -.25, 1), (.30, -1, .1)), 'R': ((-3.2, -4.5, 11.8), (1, .5, .1), (-.60, -.30, -.70), (.1, -1, .15))}


def outline(z):
    """How far the cone reaches out at a height."""
    pts = ((.55, 3.35), (.95, 3.55), (5.25, 4.02), (5.75, 4.86), (6.1, 5.0), (RIM, 5.2), (RIM + 9, 5.2))
    if z <= pts[0][0]: return pts[0][1]
    for (a, r), (b, q) in zip(pts, pts[1:]):
        if z <= b: return r + (q - r) * (z - a) / (b - a)


# ---------------------------------------------------------------- the cone he stands in

def cone():
    c, n = MIDDLE, 64
    lat(c, Z, [(.55, 3.1), (.55, 3.35), (.95, 3.55), (5.15, 4.0), (5.32, 4.02), (5.75, 4.86), (6.1, 5.0), (RIM - .12, 5.18), (RIM, 5.12), (RIM, 4.72), (RIM - .6, 4.6)], waffle, n, True, rep=6)
    for z, r, q in ((.72, 3.50, .17), (5.24, 4.05, .13), (6.02, 5.02, .15), (RIM - .1, 5.14, .20)): ring(c + Z * z, Z, r, q, toast, n, 7, rep=6)
    # upright ribs below, a waffle above
    for k in range(24):
        a = tau * (k + .5) / 24
        d, u = polar(a), polar(a + pi / 2)
        lo, hi = c + d * 3.56 + Z * .85, c + d * 4.03 + Z * 5.2
        rows = [[p - u * .17, p - u * .10 + d * .14, p + u * .10 + d * .14, p + u * .17] for p in (lo, lo.lerp(hi, .5), hi)]
        join(rows, toast, 4, False, cap=False, wrap=False)
    for z in (2.05, 3.6): ring(c + Z * z, Z, outline(z) + .02, .11, toast, n, 5, rep=6)
    for way in (-1, 1):
        for k in range(20):
            pts = [c + polar(tau * (k + way * .11 * j) / 20) * (outline(6.05 + 2.55 * j / 9) + .03) + Z * (6.05 + 2.55 * j / 9) for j in range(10)]
            pipe(pts, .085, toast, 4)
    part('FS_Cone', 'root')
    # what he stands on, and his shoes
    lat(c, Z, [(-.35, 3.6), (.02, 4.05), (.16, 4.05), (.22, 3.9)], cardboard, 40, True)
    for k in range(20): d = polar(tau * k / 20); lat(c + d * 3.95 + Z * .02, Z, [(-.3, .42), (.17, .42), (.20, .36)], white, 10)
    rod(c + Z * .2, c + Z * .6, 2.9, rub, 32)
    for s, turn_ in ((-1, -.30), (1, .34)):
        d = V((sin(turn_), -cos(turn_), 0))
        w = Z.cross(d)
        q = c + X * s * 1.55 - Y * 3.0 + Z * .32
        slab(q, w, d, Z, [(-.62, -.8), (.62, -.8), (.74, .3), (.62, 1.05), (.25, 1.4), (-.25, 1.4), (-.62, 1.05), (-.74, .3)], .30, white, .05)
        ball(q + d * .30 + Z * .36, (.68, 1.08, .56), navy, 18, 10, (w, d, Z))
        for k in range(3): pipe([q + d * (.34 + .26 * k) + Z * (.90 - .09 * k) + w * x for x in (-.30, 0, .30)], .06, white, 6)
    part('FS_Feet', 'root')
    # his claim
    o = c + F * 5.60 + Z * 6.78
    t = radians(-3.5)
    u, v = X * cos(t) + Z * sin(t), Z * cos(t) - X * sin(t)
    slab(o, u, v, F, [(-1.75, -1.05), (-.4, -1.12), (1.68, -1.04), (1.76, .1), (1.70, 1.08), (-.2, 1.02), (-1.70, 1.10)], .12, card, 0)
    picture(o + F * .066, u, v, 3.36, 2.06, real)
    for x in (-1.45, 1.42): box(o + u * x + v * .92 + F * .08, (.62, .30, .03), steel, 0, ((u * .8 + v * .6 * (1 if x < 0 else -1)), (v * .8 - u * .6 * (1 if x < 0 else -1)), F))
    part('FS_Claim', 'root')
    # and his number
    q = V((-13.2, -3.6, 0))
    rod(q - Z * .3, q + Z * 1.5, .11, wood, 10); box(q + Z * .06, (1.1, .8, .2), navy, .05)
    d = V((-.18, -1, 0)).normalized()
    o = q + Z * 1.95 + d * .14
    box(o, (1.9, 1.9, .14), navy, .04, (Z.cross(d), Z, d), .2); picture(o + d * .076, Z.cross(d), Z, 1.8, 1.8, plate)
    part('FS_Plate', 'root')


def ice_cream():
    """What runs over the edge. Down here it's low enough to lick."""
    c, R = MIDDLE, random.Random(8)
    flavour = lambda k: berry if k % 2 else vanilla
    # the collar he sits in
    n, m = 84, 12
    rows = []
    for i in range(n):
        a = tau * i / n
        d = polar(a)
        q = 1 + .07 * sin(9 * a) + .04 * sin(5 * a + 1)
        rows.append([c + d * (4.72 + .78 * q * cos(tau * j / m)) + Z * (RIM + .18 + .06 * sin(4 * a) + .55 * q * sin(tau * j / m)) for j in range(m)])
    join(rows, berry, m, True, False, True, lambda i, j: flavour(j * 14 // n))
    count = 28
    for k in range(count):
        a = tau * (k + R.uniform(-.15, .15)) / count
        d, u = polar(a), polar(a + pi / 2)
        front = sin(a) < -.80                                            # his claim hangs here
        long = 1.7 + R.uniform(-.2, .4) if k % 2 else 0
        to_ground = not front and k % 4 == 0
        if front: long = R.uniform(.62, .85)
        if to_ground: low = R.uniform(.55, .95)
        elif long: low = RIM - long
        else: low = R.uniform(2.6, 4.4)
        if front:                                                       # short and fat, they hang over the edge of his claim
            w = R.uniform(.42, .50)
            ball(c + d * (outline(RIM) + .10) + Z * (RIM - .22 - long * .42), (w, .34, .30 + long * .62), flavour(k), 14, 9, (u, d, Z))
            continue
        w = .80 if to_ground else .62 if low < 5 else R.uniform(.42, .56)
        at = lambda z, out: c + d * (outline(z) + out) + Z * z
        zs = [RIM + .25, RIM - .05] + [RIM - .15 - (RIM - .15 - low) * q for q in (.12, .3, .5, .7, .88, 1)]
        pts = [at(zs[0], -.25)] + [at(z, .16 if z > 5.6 else .22) for z in zs[1:]]
        for q in range(1, len(pts)):                                     # it doesn't follow the step of the cone, it hangs over it
            if pts[q].z < 5.9: pts[q] = c + d * (outline(6.0) + .20 - .62 * min(1, (5.9 - pts[q].z) / 2.2) - .10 * max(0, 3.7 - pts[q].z) / 3) + Z * pts[q].z
        rs = [w * .9, w, w * .97, w * .90, w * .86, w * .88, w * 1.02, w * .92]
        pts, rs = catmull(pts, 3), smooth1(rs, 3)
        e = pts[-1]
        pts += [e - Z * w * .45, e - Z * w * .78]
        rs += [w * .62, w * .10]
        pipe(pts, rs, flavour(k // 2 if not front else k), 10, up=d, flat=.72)
        if low < RIM - 1: ball(pts[len(pts) * 2 // 3] + d * w * .70 - u * w * .30, (.07, .05, .26), glint, 6, 4, (u, d, Z))
    # a puddle that wanted to get away
    for k in range(20):
        a = tau * k / 20 + R.uniform(-.1, .1)
        s = R.uniform(.55, .95)
        ball(c + polar(a) * R.uniform(3.7, 4.25) + Z * .12, (s * 1.15, s, .30), flavour(k // 2), 12, 6)
    # hundreds and thousands
    for k in range(44):
        a = R.uniform(0, tau)
        t = R.uniform(-.1, 1.7)                                         # how far up the bulge
        d, u = polar(a), polar(a + pi / 2)
        q = 1 + .07 * sin(9 * a) + .04 * sin(5 * a + 1)
        p = c + d * (4.72 + .80 * q * cos(t)) + Z * (RIM + .18 + .06 * sin(4 * a) + .57 * q * sin(t))
        w = (u * R.uniform(-1, 1) + (Z * cos(t) - d * sin(t)) * R.uniform(-1, 1)).normalized()
        rod(p - w * .16, p + w * .16, .065, R.choice((red, lemon, cobalt, mint, white)), 6, .02)
    part('FS_Drips', 'root')
    # somebody left in a hurry
    a = radians(-28)
    d, u = polar(a), polar(a + pi / 2)
    q = c + d * 4.60 + Z * 2.35
    ax = ((u * .9 + Z * .42).normalized(), (Z * .9 - u * .42).normalized(), d)
    slab(q, ax[0], ax[1], ax[2], [(.30 * cos(t) * (1 + .14 * sin(t)), .62 * sin(t)) for t in [tau * k / 16 for k in range(16)]], .15, teal, .03, True)
    for s in (-1, 1): pipe([q + ax[1] * .28 + d * .09, q + ax[1] * .10 + ax[0] * s * .20 + d * .24, q - ax[1] * .12 + ax[0] * s * .27 + d * .08], .045, lemon, 6)
    part('FS_Flipflop', 'root')


# ---------------------------------------------------------------- his wig

WIG = V((-9, 0, 19.35))


def wig():
    c, turns, n = WIG, 3.3, 108
    pts, rs = [], []
    for k in range(n + 1):
        t = k / n
        a = tau * turns * t + 1.5
        r = 4.05 * (1 - t) ** .92
        pts.append(c + V((r * cos(a), r * sin(a), 1.95 + 6.9 * t ** 1.04)))
        rs.append((1.24 * (1 - t) ** .60 + .20) * min(1, .10 + k / 9) ** .6)
    m = 24
    rows = []
    for i, p in enumerate(pts):                                         # the star nozzle leaves grooves, and they wind along
        w = (pts[min(n, i + 1)] - pts[max(0, i - 1)]).normalized()
        side = (Z - w * w.z).normalized()
        out = w.cross(side)
        rows.append([p + rs[i] * (1 + .055 * cos(6 * tau * j / m)) * (out * cos(tau * j / m) + side * .95 * sin(tau * j / m)) for j in range(m)])
    join(rows, berry, m, colors=lambda i, j: berry if i < 12 else vanilla)
    k = 60                                                              # the first turn is a whole ring
    join([[c + polar(tau * i / k) * (4.0 + 1.22 * (1 + .055 * cos(6 * tau * j / m)) * cos(tau * j / m)) + Z * (.78 + 1.16 * sin(tau * j / m)) for j in range(m)] for i in range(k)], berry, m, True, False, True, lambda i, j: vanilla if i < 12 else berry)
    lat(c, Z, [(-.10, 3.6), (.0, 4.1), (1.2, 4.2), (3.4, 3.1), (6.2, 1.5), (8.0, .3)], vanilla, 28, True)
    R = random.Random(5)
    for k in range(100):                                                # sprinkles, stuck on with glue
        i = int(R.uniform(.02, .86) * n)
        p = pts[i]
        d = (V((p.x - c.x, p.y - c.y, 0)).normalized() + Z * R.uniform(-.2, 1.1)).normalized()
        w = d.cross(V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1)))).normalized()
        q = p + d * rs[i] * .99
        rod(q - w * .24, q + w * .24, .095, R.choice((red, lemon, cobalt, mint, choco)), 6, .03)
    # chocolate on top
    tip = c + Z * 7.25
    part('FS_Wig', 'phony_wig', WIG)
    # a wafer, and a flag for those who still have doubts
    a, b = c + V((2.4, .5, 4.6)), c + V((4.6, .7, 10.3))
    w = (b - a).normalized()
    u = w.cross(Y).normalized()
    v = w.cross(u)
    for r, q, tile in ((.62, .0, waffle), (.665, .0, toast)):
        if tile == waffle: rod(a, b, r, tile, 20, .05)
        else:
            for way in (-1, 1):
                for k in range(4): pipe([a + (b - a) * (j / 12) + r * .97 * (u * cos(tau * k / 4 + way * j * .55) + v * sin(tau * k / 4 + way * j * .55)) for j in range(13)], .075, tile, 4)
    rod(b - w * .3, b + w * .02, .50, choco, 18); ring(b - w * .06, w, .56, .10, toast, 20, 6)
    part('FS_Wafer', 'phony_wig', WIG)
    ball(tip + V((0, -.05, 2.05)), (1.12, 1.12, 1.04), red, 24, 14)
    ball(tip + V((-.42, -.80, 2.55)), (.24, .12, .30), glint, 10, 6)
    pipe(catmull([tip + Z * 2.95, tip + V((.10, 0, 3.6)), tip + V((.45, 0, 4.2)), tip + V((1.05, 0, 4.55))], 4), [.09] * 10 + [.10, .12, .16], choco, 8)
    part('FS_Cherry', 'phony_cherry', tip + Z * 1.1)


# ---------------------------------------------------------------- the sign between them

def sign():
    x0, x1 = -3.62, 5.12
    a, b = V((-4.25, 0, SIGN.z)), V((6.35, 0, SIGN.z))
    rod(a, b, .17, steel, 14)
    for x, r in ((-3.88, .40), (5.34, .40)): rod(V((x - .12, 0, SIGN.z)), V((x + .12, 0, SIGN.z)), r, gold, 20, .04)
    # the rail above it, with lights
    z = 8.86
    beam((-4.0, 0, z), (5.75, 0, z), (.42, .34), navy, .05)
    for k in range(17): x = -3.45 + k * .54; rod((x, 0, z + .16), (x, 0, z + .30), .13, gold, 8); ball((x, 0, z + .43), .20, amber, 10, 6)
    for x in (-3.9, 5.36): beam((x, 0, SIGN.z), (x, 0, z), (.30, .30), navy, .04)
    # the fridge holds the right end, two boards and a lot of tape the left one
    box((6.35, 0, 7.9), (.9, 1.3, 2.5), navy, .08); [bolt((6.0 + .22 * s, -.68, 7.9 + .9 * t), F, .10, gold) for s in (-1, 1) for t in (-1, 1)]
    for y in (-.5, .5): box((-4.05, y, 8.0), (.9, .30, 2.1), wood, .03)
    for q in (7.35, 8.5): box((-3.95, 0, q), (.8, 1.42, .42), steel, .03)
    # his bell pull
    p = V((4.75, -.55, z))
    post = catmull([p + V((.35, .35, 0)), p + V((.12, .1, 1.4)), p + V((0, 0, 5.2)), p + V((-.05, -.6, 6.9)), p + V((-.2, -1.8, 7.6)), V((KNOB.x, KNOB.y, 16.35))], 4)
    pipe(post, .17, orange, 12)
    for k in (3, 8): ring(post[k], (post[k + 1] - post[k]), .19, .07, gold, 14, 6)
    top = V((KNOB.x, KNOB.y, 16.22))
    rod(top - X * .16, top + X * .16, .42, navy, 20, .04); rod(top - X * .20, top + X * .20, .16, gold, 12)
    rod(p + V((.35, .35, -.3)), p + V((.35, .35, .12)), .36, gold, 16, .05)
    part('FS_Rail', 'root')
    for k in range(8): ring(KNOB + Z * (.55 + .36 * k), X if k % 2 else Y, .13, .05, steel, 10, 5)
    rod(KNOB + Z * .10, KNOB + Z * .62, .10, gold, 10); ball(KNOB, .42, red, 18, 10); ball(KNOB + V((-.16, -.28, .20)), (.07, .05, .10), glint, 7, 4)
    part('FS_Pull', 'pull', KNOB)
    # what they read before
    w, h, mid = x1 - x0, 2.62, V(((x0 + x1) / 2, 0, SIGN.z))
    box(mid, (w, .34, h), navy, .07, (X, Y, Z))
    for f in (-1, 1):
        box(mid + Y * f * .18, (w - .34, h - .34, .06), white, .02, (X, Z, Y * f), .16)
        letters('FREE SAMPLES', 1.12, .20, (red, navy), flat_word(mid + Y * f * .20 + Z * .36, f), w - 1.0)
        letters('*SOMEWHAT FREE', .42, .10, (navy, navy), flat_word(mid + Y * f * .20 - Z * .72 + X * f * .2, f), 5.4)
        letters('*', .62, .18, (red, navy), flat_word(mid + Y * f * .20 + Z * .86 - X * f * (w / 2 - .30), f))
        rod(V((x0 + .05, f * .46, 8.58)), V((x1 - .05, f * .46, 8.58)), .24, red, 16, .04); [rod(V((x, f * .46, 8.58)), V((x + .14, f * .46, 8.58)), .31, gold, 16, .03) for x in (x0 - .09, x1 - .05)]
    part('FS_Sign', 'root')
    # and after: a blind that comes down over it, on both sides
    top = V((mid.x, 0, 8.52))
    for f in (-1, 1):
        box(V((mid.x, f * .50, (top.z + 5.72) / 2)), (w - .10, .06, top.z - 5.72), red, .01, (X, Y, Z))
        box(V((mid.x, f * .50, 5.74)), (w - .02, .16, .16), gold, .03)
        letters('YOU LICK IT,', 1.0, .12, (white, navy), flat_word((mid.x, f * .53, 7.72), f), w - 1.3)
        letters('YOU BUY IT!', 1.0, .12, (lemon, navy), flat_word((mid.x, f * .53, 6.48), f), w - 1.7)
    part('FS_Blind', 'blind', top)
    o = V((.75, -.66, 8.62))
    for s in (-1, 1): pipe([V((o.x + s * 1.6, -.02, 9.06)), V((o.x + s * 1.6, -.58, 8.98)), o + X * s * 1.6], .06, steel, 6)
    for s in (-1, 1): rod(o + X * s * 1.6 - Y * .30, o + X * s * 1.6 - Y * .30 - Z * .6, .07, steel, 8); rod(o + X * s * 1.6, o + X * s * 1.6 - Y * .34, .07, steel, 8)
    c = o - Y * .32 - Z * 1.72
    box(c, (3.9, .20, 3.0), navy, .06); picture(c + F * .115, X, Z, 3.7, 2.8, sold)
    part('FS_SoldOut', 'sold', o)


# ---------------------------------------------------------------- how the cold gets there

def cold_pipe():
    pts = catmull([(9.0, 2.2, 7.0), (8.6, 3.35, 7.5), (7.0, 3.9, 9.6), (4.4, 3.95, 12.1), (1.0, 3.8, 13.3), (-2.2, 3.7, 13.6), (-4.6, 3.75, 14.1), (-6.4, 3.75, 15.2), (-7.6, 3.2, 16.2), (-8.0, 2.4, 16.5)], 6)
    pipe(pts, .56, steel, 16)
    for k in range(4, len(pts) - 5, 7):
        w = (pts[k + 1] - pts[k]).normalized()
        rod(pts[k] - w * .20, pts[k] + w * .20, .72, navy, 18, .05); rod(pts[k] - w * .07, pts[k] + w * .07, .77, orange, 18)
    R = random.Random(12)
    for k in range(6, len(pts) - 8):                                    # frost sits on top of it, ice hangs below
        if k % 7 in (3, 4, 5): continue
        s = R.uniform(.34, .52)
        ball(pts[k] + Z * .44 + Y * R.uniform(-.15, .15), (s * 1.3, s, s * .62), snow, 9, 5)
        if k % 2: crystal(pts[k] - Z * .50, -Z, R.uniform(.5, 1.25), R.uniform(.11, .17), None, 5)
    part('FS_Pipe', 'root')
    q = pts[-3]
    d = V((.15, 1, .1)).normalized()
    rod(V((-7.9, 3.55, 16.4)), V((-7.9, 4.55, 16.4)), 1.02, rub, 20, .1)
    part('FS_Gasket', 'phony_body', MIDDLE + Z * 8.9)
    # and the board that says so
    c = pts[25] + V((0, -.85, .15))
    box(c, (2.1, .16, 2.1), navy, .05); picture(c + F * .09, X, Z, 1.96, 1.96, cold)
    beam(c + V((0, .1, 0)), pts[25], (.3, .3), navy)
    part('FS_Cold', 'root')


# ---------------------------------------------------------------- the penguin works here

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
    part('BF_Tongue', 'beak_bottom', BEAK)
    # a paper hat, folded once
    h = V((9, -.15, 14.62))
    rows, n = [], 30
    for t, k in ((0, 1.0), (.55, 1.03), (.56, .97), (1, .93)):
        rows.append([h + V((1.72 * k * cos(a) * abs(cos(a)) ** -.25 if abs(cos(a)) > 1e-3 else 0, 2.35 * k * (abs(sin(a)) ** .9 * (1 if sin(a) > 0 else -1)), t * 1.05 + (.34 * abs(sin(a)) ** 3 if t > .5 else 0) + .1 * abs(sin(a)) ** 2 * (1 - t) * -1.5)) for a in [tau * i / n for i in range(n)]])
    join(rows, hat, n, True, False)
    ridge = [h + V((0, 2.18 * (1 - 2 * k / 8), 1.0 + .34 * abs(1 - 2 * k / 8) ** 3 + .32 * (1 - (1 - 2 * k / 8) ** 2) ** .5)) for k in range(9)]
    for s in (-1, 1):
        edge = [h + V((s * 1.60 * (max(0, 1 - (1 - 2 * k / 8) ** 2)) ** .62, 2.18 * (1 - 2 * k / 8), 1.05 + .34 * abs(1 - 2 * k / 8) ** 3)) for k in range(9)]
        rows_ = [edge, ridge] if s > 0 else [ridge, edge]
        join(rows_, white, 9, False, False, wrap=False)
    p = h + V((0, -2.42, .62))
    rod(p + Y * .2, p, .50, navy, 24, .04); rod(p, p + F * .05, .42, white, 24); letters('02', .46, .10, (navy, navy), flat_word(p + F * .04, -1), .62)
    part('BF_Hat', 'penguin_cap', h)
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
                for t, tile in ((.40, pink), (.52, white)): lat(p + w * (q - p).length * t, w, [(-.13, .60), (-.10, .74), (.10, .74), (.13, .60)], tile, 18, False)
            part('BF_%s_%s' % (name, s), 'penguin_' + bone + s, p)
        b = basis(ALONG[s], FLAT[s])
        mesh.G.XF = Matrix.Translation(h) @ b.to_4x4()
        for i in range(10): t = tau * i / 10; ball((.60 * cos(t), .52 * sin(t), .04), .30, fleece, 9, 6)
        t = 1 if s == 'R' else -1                                       # the thumb is on the inside
        soft([((0, 0, .72), (.80, .46, .80)), ((0, -.14, 1.28), (.70, .42, .56)), ((0, -.36, 1.62), (.54, .32, .34)), ((-t * .46, -.12, .55), (-t * .92, -.52, 1.08), .30, .25)], mitten, .13, 5)
        part('BF_Mitten_' + s, 'penguin_mitten_' + s)
        mesh.G.XF = None
    # the scoop in his left hand
    b = basis(ALONG['L'], FLAT['L'])
    g = HAND['L'] + b @ V((0, -.52, 1.05))
    d = V((.10, -.28, 1)).normalized()
    rod(g - d * 1.25, g + d * 1.0, .26, red, 16, .08); ball(g - d * 1.25, .30, navy, 12, 8); rod(g + d * .9, g + d * 1.75, .13, steel, 12); ring(g + d * .95, d, .22, .08, gold, 16, 6)
    q = g + d * 2.55
    lat(q, d, [(-.98, .12), (-.92, .42), (-.70, .72), (-.35, .94), (0, 1.0), (.06, .97), (0, .92), (-.3, .86)], steel, 26, False)
    ball(q + d * .28, (1.0, 1.0, .98), berry, 24, 13)
    for k in range(11): a = tau * k / 11; ball(q + V((cos(a), sin(a), .02 * (k % 3))) * .95, (.27, .27, .20), berry, 9, 6)
    R = random.Random(2)
    for k in range(12): u = (polar(R.uniform(0, tau)) + d * R.uniform(.4, 1.8)).normalized(); w = u.cross(polar(k * 1.7)).normalized(); p = q + d * .28 + u * 1.0; rod(p - w * .13, p + w * .13, .055, R.choice((lemon, cobalt, mint, white)), 6)
    part('BF_Scoop', 'penguin_mitten_L')


# ---------------------------------------------------------------- the fridge: where the bag comes out

def fridge():
    c = FRIDGE
    x, y0, y1, z0, z1 = 2.02, -2.12, 1.46, 2.10, 7.28
    # inside: ice on the walls, and blue light
    for p, u, v, w, h, tile in (((9, y1, (z0 + z1) / 2), X, Z, 2 * x, z1 - z0, frost), ((9 - x, (y0 + y1) / 2, (z0 + z1) / 2), Y, Z, y1 - y0, z1 - z0, ice), ((9 + x, (y0 + y1) / 2, (z0 + z1) / 2), -Y, Z, y1 - y0, z1 - z0, ice),
                                ((9, (y0 + y1) / 2, z0), X, Y, 2 * x, y1 - y0, snow), ((9, (y0 + y1) / 2, z1), X, -Y, 2 * x, y1 - y0, frost)): picture(p, u, v, w, h, tile)
    box((9, y1 - .06, 6.4), (2.9, .10, .7), bluelamp, .04)
    R = random.Random(31)
    for k in range(26):
        s = R.uniform(.25, .5)
        side = k % 3
        p = V((9 + (x - .05) * (-1 if side == 0 else 1), R.uniform(y0 + .3, y1), R.choice((z0 + .1, R.uniform(z0, z1 - .4))))) if side < 2 else V((9 + R.uniform(-x, x), y1 - .05, R.uniform(z0, z1 - .5)))
        ball(p, (s, s, s * .8), snow, 9, 5)
    icicles((9 - x + .1, -1.7, z1 + .03), (9 + x - .1, -1.7, z1 + .03), 12, 41, .75, .11)
    icicles((9 - x + .1, .6, z1 + .03), (9 + x - .1, .6, z1 + .03), 9, 42, .95, .12)
    for s in (-1, 1): box((9 + s * 1.62, -.35, z0 + .16), (.16, 3.3, .22), steel, .03)      # rails
    part('BF_Inside', 'root')
    # the inside of the door, with the lost property
    y = -2.30
    box((9, y, 4.72), (3.90, .10, 5.0), frost, .03)
    for z in (3.25, 5.15):
        box((9, y + .36, z), (3.3, .70, .12), steel, .03); box((9, y + .70, z + .22), (3.3, .06, .16), steel, .02)
        for k in (-1, 0, 1):
            p = V((9 + k * 1.02, y + .36, z + .06))
            lat(p, Z, [(0, .27), (.06, .33), (.80, .33), (.92, .26), (.95, .26)], ice if (k + (z > 4)) % 2 else frost, 14); rod(p + Z * .93, p + Z * 1.10, .30, (red, lemon, cobalt)[k + 1], 14, .03)
            pipe([p + V((0, .33, .22)), p + V((.03, .40, .42)), p + V((0, .37, .64)), p + V((-.02, .34, .78))], [.13, .15, .13, .06], tongue, 8)
    part('BF_DoorInside', 'fridge_door', PARTS['BF_Door'][0].location)
    # the drawer it slides out on, and the plate that kicks
    m = V((9, -.30, z0 + .36))
    box(m, (3.30, 3.30, .14), steel, .03)
    for s in (-1, 1): box(m + V((s * 1.58, 0, .16)), (.14, 3.30, .30), navy, .03)
    box(m + V((0, -1.66, .08)), (3.42, .16, .42), red, .05)
    spring(m + V((-.8, .9, .05)), m + V((-.8, .9, .20)), .26, .05, 2, gold, 6, 10); spring(m + V((.8, .9, .05)), m + V((.8, .9, .20)), .26, .05, 2, gold, 6, 10)
    part('FS_Tray', 'bag_tray', m)
    f = V((9, -1.80, z0 + .46))
    box(f + V((0, 1.48, .02)), (2.86, 2.92, .09), orange, .03)
    for k in range(3): box(f + V((0, .7 + .8 * k, .08)), (2.5, .18, .06), navy, .02)
    part('FS_Kicker', 'bag_kick', f)
    # snow falls out when the door opens: a heap on the sill
    for k in range(9): s = R.uniform(.22, .40); ball((9 + (k - 4) * .46, -2.22, z0 - .02), (s * 1.3, s * .7, s * .55), snow, 9, 5)
    icicles((7.2, -2.55, 1.78), (10.8, -2.55, 1.78), 11, 44, .62, .09)
    part('FS_Sill', 'root')


# ---------------------------------------------------------------- the price list

def board():
    q = V((-16.7, -2.9, 0))
    d = V((.28, -1, 0)).normalized()
    u = Z.cross(d)
    for s in (-1, 1):
        rod(q + u * s * 2.03 - Z * .5, q + u * s * 2.03 + Z * 5.35, .16, pink, 12, .03); ball(q + u * s * 2.03 + Z * 5.45, .24, gold, 12, 7)
        lat(q + u * s * 2.03, Z, [(-.3, .40), (.10, .40), (.2, .3), (.3, .18)], steel, 14)
    c = q + Z * 3.35
    box(c, (3.8, 3.8, .26), rub, .06, (u, Z, d), .25)
    picture(c + d * .14, u, Z, 3.6, 3.6, prices); picture(c - d * .14, -u, Z, 3.6, 3.6, lost)
    for k in range(8): slab(c + u * (k - 3.5) * .5 + Z * 2.16 + d * .12, u, Z, d, [(-.25, .2), (-.25, -.12), (-.13, -.25), (.13, -.25), (.25, -.12), (.25, .2)], .62, berry if k % 2 else white, .02)
    part('FS_Prices', 'root')


# ---------------------------------------------------------------- frozen: comes and goes

def frost_():
    R = random.Random(17)
    # out of his wig, all the way up, and a fringe of icicles over his brows
    for k in range(38):
        t = (k + R.uniform(0, 1)) / 38
        a = tau * k * .381966
        r = 5.0 * (1 - t) ** .95 + .5
        d = (polar(a) + Z * R.uniform(.15, .85)).normalized()
        crystal(WIG + polar(a) * r * .86 + Z * (.7 + 7.6 * t), d, R.uniform(2.4, 4.0) * (1.05 - .45 * t), R.uniform(.42, .68) * (1.05 - .3 * t))
    for k in range(34):
        a = tau * (k + R.uniform(-.2, .2)) / 34
        crystal(WIG + polar(a) * 4.85 + Z * .05, -Z + polar(a) * .06, R.uniform(.7, 2.1) if abs(a / tau - .75) > .11 else R.uniform(.35, .8), R.uniform(.16, .27), None, 5)
    part('FX_IceTop', 'ice_top', WIG)
    # out of the collar and the puddle, and a skin of clear ice where they lick
    c = MIDDLE
    for k in range(26):
        a = tau * k / 26 + R.uniform(-.08, .08)
        if abs(sin(a) + 1) < .12: continue
        crystal(c + polar(a) * 5.1 + Z * (RIM + .1), polar(a) + Z * R.uniform(-.25, .7), R.uniform(1.5, 2.6), R.uniform(.34, .52))
    for k in range(22):
        a = tau * k / 22 + R.uniform(-.08, .08)
        crystal(c + polar(a) * 3.9 + Z * .1, polar(a) * R.uniform(.35, .7) + Z, R.uniform(.7, 1.35), R.uniform(.22, .34))
    part('FX_IceLow', 'ice_low', c)
    n = 44
    top = [3.1 + 1.0 * abs(sin(2.5 * tau * i / n + .4)) + R.uniform(-.25, .5) for i in range(n)]
    rows = []
    for q in (0, .12, .5, .85, 1):
        rows.append([c + polar(tau * i / n) * ((4.86 if i % 2 else 4.66) - (.55 if q == 0 else 0) - (.36 if q == 1 else 0)) + Z * (.04 + top[i] * q) for i in range(n)])
    join(rows, CLEAR, n, False, cap=False)
    part('FX_IceSkin', 'ice_low', c)


# ---------------------------------------------------------------- loose pieces the game puts somewhere else

def loose():
    R = random.Random(23)
    # a sample for everybody who is too far away to lick the big one
    lat(O, Z, [(-.25, .46), (.0, .50), (.62, .60), (.66, .80), (.98, .86), (1.02, .80)], waffle, 24, True, rep=3)
    for z, r in ((.05, .53), (.68, .80), (.97, .84)): ring(Z * z, Z, r, .05, toast, 24, 5, rep=3)
    for k in range(12): a = tau * (k + .5) / 12; pipe([polar(a) * .51 + Z * .05, polar(a) * .60 + Z * .62], .04, toast, 4)
    n, m = 40, 12
    pts, rs = [], []
    for k in range(n + 1):
        t = k / n
        a, r = tau * 2.6 * t, .56 * (1 - t) ** .9
        pts.append(V((r * cos(a), r * sin(a), 1.10 + 1.30 * t ** 1.05)))
        rs.append((.36 * (1 - t) ** .6 + .05) * min(1, .2 + k / 5) ** .6)
    pipe(pts, rs, berry, m, colors=lambda i, j: berry if i % 12 < 6 else vanilla)
    ball(Z * 1.12, (.72, .72, .3), vanilla, 18, 7)
    ball((.02, 0, 2.52), .19, red, 12, 8)
    for k in range(20):
        i = int(R.uniform(.03, .8) * n); p = pts[i]; d = (V((p.x, p.y, 0)).normalized() + Z * R.uniform(0, .9)).normalized(); w = d.cross(polar(k)).normalized(); q = p + d * rs[i]
        rod(q - w * .07, q + w * .07, .028, R.choice((red, lemon, cobalt, mint)), 5)
    f = V((.34, .05, 1.95))
    rod(f, f + V((.16, 0, 1.12)), .028, wood, 6); picture(f + V((.45, -.03, .92)), V((1, 0, -.12)), Z, .74, .52, sample); picture(f + V((.45, .0, .92)), V((-1, 0, .12)), Z, .74, .52, sample)
    part('SampleCone', None)
    for k in range(16): a = tau * k / 16 + R.uniform(-.1, .1); crystal(polar(a) * .52 + Z * R.uniform(.9, 1.3), polar(a) + Z * R.uniform(-.1, 1.2), R.uniform(.35, .62), R.uniform(.09, .14))
    for k in range(9): a = tau * k / 9; crystal(polar(a) * .5 - Z * .05, polar(a) * .6 + Z, R.uniform(.3, .55), .11)
    part('SampleIce', None)
    # frost for the big handbag, laid on the finished bag
    bag_frost(R)
    # and a block of ice for the purse that's in it
    rows = []
    for z, k in ((0, .94), (.12, 1), (1.36, .97), (1.50, .88)): rows.append([V((x * k, y * k, z)) for x, y in rect(1.75, 1.25, .16, 2)])
    join(rows, CLEAR, 12, False)
    for k in range(15): a = tau * k / 15; s = R.uniform(.12, .22); ball((.80 * cos(a) * 1.02, .56 * sin(a) * 1.05, 1.46), (s * 1.3, s * 1.1, s * .7), snow, 8, 5)
    for k in range(12): a = tau * k / 12 + .2; crystal((.88 * cos(a), .64 * sin(a), .02), polar(a) * .8 + Z * .8, R.uniform(.26, .5), .10)
    icicles((-.8, -.66, 1.44), (.8, -.66, 1.44), 7, 3, .42, .06)
    part('PurseIce', None)


def bag_frost(R):
    from mathutils.bvhtree import BVHTree
    with bpy.data.libraries.load(ART + '/road-items/nanas-handbag.blend') as (there, here): here.objects = ['HandbagBig_Mesh']
    o = here.objects[0]
    tree = BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
    spots = []
    for _ in range(700):                                                # snow lies where it can lie
        x, y = R.uniform(-1.45, 1.35), R.uniform(-.95, .95)
        p, n_, _, _ = tree.ray_cast(V((x, y, 6)), -Z)
        if p and n_.z > .62 and p.z > 1.3 and all((p - q).length > (.30 if p.z < 2.4 else .46) for q in spots): spots.append(p)
    for p in spots: s = R.uniform(.15, .24) if p.z < 2.4 else R.uniform(.10, .15); ball(p - Z * .02, (s * 1.2, s, s * .50), snow, 9, 5)
    for f in (-1, 1):
        for k in range(9):
            x = (k - 4) * .29
            p, n_, _, _ = tree.ray_cast(V((x, f * 3, 1.98)), V((0, -f, 0)))
            if p: crystal(p + V((0, f * .02, .05)), -Z, R.uniform(.25, .58), .065, None, 5)
        for k in range(7):                                              # frost flowers on the sides
            p, n_, _, _ = tree.ray_cast(V((R.uniform(-1.2, 1.2), f * 3, R.uniform(.25, 1.0))), V((0, -f, 0)))
            if p:
                u, v, w = frame(n_)
                for j in range(3): t = radians(60 * j + 11 * k); e = u * cos(t) + v * sin(t); beam(p + w * .02 - e * .15, p + w * .02 + e * .15, (.045, .03), snow, 0)
    bpy.data.objects.remove(o)
    part('BagFrost', None)


GROUND = ('SampleCone', 'SampleIce', 'BagFrost', 'PurseIce')
TRIM = {'BF_Feet': .70, 'BF_Fridge': .70, 'BP_Body': .85}               # small round parts have triangles to spare


def build():
    PARTS.clear()
    materials()
    start()
    towers.borrow(ART, HOME + '/work', PARTS, PHONY_HANDS)
    for name, keep in TRIM.items():
        o = PARTS[name][0]
        bpy.context.view_layer.objects.active = o
        o.modifiers.new('lighter', 'DECIMATE').ratio = keep
        bpy.ops.object.modifier_apply(modifier='lighter')
    for piece in (cone, ice_cream, wig, sign, cold_pipe, penguin, fridge, board, frost_, loose): piece()
