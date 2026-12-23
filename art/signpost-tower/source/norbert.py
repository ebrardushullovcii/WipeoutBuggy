"""Norbert as built: bucket, narwhal, vest, map and the arrows on his tusk. Runs inside build.py."""
mx = lambda p, s: V((p[0] * s, p[1], p[2]))
TAIL, NECK, TUSK = V((0, 0, 2.15)), V((0, 0, 6.85)), V((0, -.05, 8.9))      # where he sways, nods, and where the tusk starts
TIP = 17.5
BIG = V((0, 0, 10.2))                                                       # the big arrow turns here
MAP = V((0, -2.92, 5.0))
EYE = V((.96, -1.50, 8.06))
SHOULDER = V((1.98, -.35, 6.05))

# his outline: height, half width, half depth, middle
SHAPE = [(1.95, 1.05, 1.0, .05), (2.6, 1.36, 1.28, .03), (3.3, 2.0, 1.88, -.04), (4.2, 2.42, 2.32, -.14), (5.1, 2.47, 2.38, -.17), (6.0, 2.26, 2.18, -.10), (6.7, 2.02, 1.96, -.04), (7.3, 1.75, 1.72, 0)]


def ring_at(z):
    """Half width, half depth and middle of his body at a height."""
    j = max(0, min(len(SHAPE) - 2, sum(k[0] <= z for k in SHAPE) - 1))
    g = lambda q: V(SHAPE[max(0, min(len(SHAPE) - 1, q))][1:])
    t = (z - SHAPE[j][0]) / (SHAPE[j + 1][0] - SHAPE[j][0])
    a, b, c, d = g(j - 1), g(j), g(j + 1), g(j + 2)
    return .5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)


def girth(z, a, off=0.):
    """A point on his body at a height and an angle. 0 is his front, positive is his left."""
    r = ring_at(z)
    f = 1 - .045 * exp(-((z - 3.05 - .12 * cos(a)) / .16) ** 2) - .030 * exp(-((z - 5.68 + .1 * cos(a)) / .15) ** 2)
    p = V((r[0] * f * sin(a), r[2] - r[1] * f * cos(a), z))
    out = V((sin(a) / r[0], -cos(a) / r[1], 0)).normalized()
    return p + out * off


def wrap(z0, z1, n, rows, off, tile):
    """All the way round him between two heights, his skin painted from belly to back."""
    b = len(G.vs)
    zs = [z0 + (z1 - z0) * j / rows for j in range(rows + 1)]
    G.vs.extend([girth(z, tau * i / n, off) for z in zs for i in range(n)])
    u = lambda i: 1 - abs(((i / n) % 1) * 2 - 1)
    for j in range(rows):
        for i in range(n):
            q = (i + 1) % n
            face([b + j * n + i, b + j * n + q, b + j * n + n + q, b + j * n + n + i], tile, [(u(i), j / rows), (u(i + 1), j / rows), (u(i + 1), (j + 1) / rows), (u(i), (j + 1) / rows)])


# ---------------------------------------------------------------- the ground and the bucket

def paving():
    lat((0, 0, -.3), Z, [(0, 3.5), (.36, 3.45), (.42, 3.36), (.42, .05)], stone, 28)
    for k in range(14):                                                              # the joints between the slabs
        a = tau * (k + .5) / 14
        beam(polar(a) * 2.2 + Z * .121, polar(a) * 3.36 + Z * .121, (.07, .02), concrete, 0)


def tufts():
    r = random.Random(4)
    for k in range(9):
        a = tau * k / 9 + .3
        p = polar(a) * (3.35 + .12 * r.random()) + Z * .05
        for j in range(4):
            t = r.uniform(0, tau); lat(p + polar(t) * .1, Z + polar(t) * .5, [(0, .07), (.22, .05), (.42 + .15 * r.random(), .005)], grass, 5, False)


paving()
done('NB_Base', O)
tufts()
done('NB_Grass', O, 'NB_Base')

lat((0, 0, 0), Z, [(.12, 1.98), (.18, 2.08), (.62, 2.17), (.70, 2.24), (.78, 2.18), (1.62, 2.36), (1.70, 2.42), (1.78, 2.38), (2.12, 2.44), (2.16, 2.58), (2.30, 2.58), (2.34, 2.50), (2.30, 2.40), (2.06, 2.34), (2.10, 1.7), (2.16, .05)], concrete, 40, True,
    lambda i, j: (steel if j in (2, 3, 6, 7) else green if j in (4, 5) else white if j in (9, 10, 11, 12) else concrete))
for s in (1, -1):                                                                    # the handle lies down at the back
    p = V((s * 2.52, .1, 2.0))
    rod(p - X * s * .1, p + X * s * .16, .20, steel, 12, .03)
pipe([(2.66 * cos(t), .12 + 2.72 * sin(t), 2.0 - 1.25 * sin(t)) for t in [pi * k / 18 for k in range(19)]], .07, steel, 7)
for s in (1, -1):                                                                    # his tail hangs out of the concrete
    a = V((s * .55, -.35, 2.25))
    path = catmull([a, (s * 1.55, -1.10, 2.62), (s * 2.12, -1.50, 2.66), (s * 2.62, -1.86, 2.28), (s * 2.86, -2.02, 1.62), (s * 2.90, -2.02, 1.12)], 4)
    r = smooth1([.52, .62, .78, .92, .74, .10], 4)
    pipe(path, r, slate, 14, flat=.30, up=V((s * .5, -.4, .8)))
p = V((0, -2.52, 1.22))
box(p + Y * .12, (1.7, .3, .9), rub, .02)
box(p + F * .10, (2.15, .12, 1.66), navy, .04, radius=.16)
picture(p + F * .165, X, Z, 2.08, 1.60, plate_paint)
done('NB_Bucket', O, 'NB_Base')

# ---------------------------------------------------------------- his body and the vest

wrap(1.95, 7.3, 40, 26, 0, SIGN['hide_body'])


def vest_edge(z):
    """How far the vest is open at the front, as an angle."""
    return .46 + .16 * exp(-((z - 3.6) / .5) ** 2) + .10 * max(0, z - 6.0)


def vest(lo=3.62, hi=6.62, n=34, rows=9, off=.10, tile=cloth):
    out, inn = [], []
    for j in range(rows + 1):
        z = lo + (hi - lo) * j / rows
        e = vest_edge(z)
        A = [e + (tau - 2 * e) * i / n for i in range(n + 1)]
        out.append([girth(z - .10 * cos(a) * (j == 0), a, off + .012 * sin(a * 9 + j) + (.05 if j in (0, rows) else 0)) for a in A])
        inn.append([girth(z - .10 * cos(a) * (j == 0), a, .015) for a in A])
    grid(out, lambda j, i: white if j == 3 else tile, lambda j, i: (tw(i / n * 4), tw(j / rows * 2)))
    for row, r in ((out[0], .085), (out[-1], .10)): pipe(row, r, white, 6)
    for i in (0, -1): pipe([row[i] for row in out], .085, white, 6)
    return out


V_ = vest()
for s in (1, -1):                                                                    # pockets, with pens he never lends to anybody
    c = [girth(z, s * a, .16) for z in (4.42 - .35, 4.42 + .30) for a in (.72, 1.16)]
    rows_ = [[girth(z, s * a, .20) for a in [.70 + .48 * i / 5 for i in range(6)]] for z in (3.98, 4.2, 4.44, 4.66)]
    if s < 0: rows_ = [r[::-1] for r in rows_]
    grid(rows_, green, lambda j, i: (i / 5, j / 3))
    pipe([girth(4.68, s * a, .19) for a in [.68 + .52 * i / 5 for i in range(6)]], .075, white, 6)
for k, (a, m) in enumerate(((.80, red), (.92, blue), (1.04, yellow))): q = girth(4.62, a, .26); rod(q, q + Z * .42 + X * .02, .055, m, 6, .02)
rows_ = [[girth(z, a, .16) for a in [pi - .56 + 1.12 * i / 10 for i in range(11)]] for z in [4.78 + 1.55 * j / 5 for j in range(6)]]
grid(rows_, guide, lambda j, i: (i / 10, j / 5))                                     # on his back
q = girth(5.72, .86, .20); d = V((sin(.86), -cos(.86), .18)).normalized()            # ask me
rod(q - d * .1, q + d * .06, .47, navy, 24, .02)
right = Z.cross(d).normalized()
disc(q + d * .07, right, d.cross(right), .46, askme)
done('NB_Body', TAIL, 'NB_Bucket')

# ---------------------------------------------------------------- his head

H0 = V((0, 0, 7.4))
soft([((0, .02, 7.35), (2.10, 2.0, 1.05)), ((0, .05, 8.0), (1.86, 1.80, 1.12)), ((0, 0, 8.55), (1.12, 1.12, .72)), ((0, -1.42, 7.28), (1.50, .95, .60)), ((0, -1.74, 7.12), (.95, .62, .42)), ((.95, -1.25, 7.26), (.72, .66, .50)), ((-.95, -1.25, 7.26), (.72, .66, .50))],
     SIGN['hide_head'], .155, 5, center=(0, .1, 7.6))


def front(x, z, off=0.):
    """A point on what was built so far, seen from the front."""
    t = BVHTree.FromPolygons(G.vs, G.fs)
    c, n = t.ray_cast(V((x, -9, z)), Y)[:2]
    return c + n * off if c else V((x, -1.5, z))


# a small, sure smile. It is higher on one side
SMILE = [front(x, z, .012) for x, z in [(-1.02 + 2.04 * i / 16, 7.16 - .20 * (1 - ((i - 8) / 8) ** 2) + .07 * (i / 16) ** 2) for i in range(17)]]
CHEEKS = [[front(s * (1.02 + .02 * k), 7.16 + (.07 if s > 0 else 0) + dz, .012) for k, dz in ((-1.5, .115), (.6, .06), (1.3, 0), (.6, -.06), (-1.5, -.115))] for s in (1, -1)]
for s in (1, -1):                                                                    # tired, but friendly
    e = mx(EYE, s)
    pipe(catmull([front(e.x + x, e.z + z, -.01) for x, z in ((-.34, -.54), (-.12, -.64), (.12, -.65), (.36, -.56))], 3), smooth1([.015, .06, .06, .015], 3), slate, 6)
lat((0, 1.25, 8.72), (0, .75, .7), [(-.05, .30), (.05, .28), (.07, .19), (-.02, .16)], slatedark, 14)       # blowhole
done('NB_Head', NECK, 'NB_Body')

pipe(SMILE, smooth1([.035, .05, .055, .05, .035], 4), mouth, 8)
for c in CHEEKS: pipe(catmull(c, 3), smooth1([.012, .036, .044, .036, .012], 3), mouth, 8)
done('NB_Mouth', (0, -2.2, 7.0), 'NB_Head')
c = V((0, -2.34, 7.02))                                                              # and for talking
ball(c, (.62, .10, .34), mouth, 20, 8)
ball(c + V((.02, -.05, -.14)), (.38, .08, .16), tongue, 14, 6)
pipe([c + V((.62 * cos(t), .0 - .02, .34 * sin(t))) for t in [tau * k / 22 for k in range(22)]], .055, belly, 6, True)
done('NB_Mouth_Talk', (0, -2.2, 7.0), 'NB_Head')

LOOK = {1: V((.36, -1, -.02)).normalized(), -1: V((.20, -1, .16)).normalized()}      # nearly the same direction
for s, n in ((1, 'L'), (-1, 'R')):
    e = mx(EYE, s)
    d = LOOK[s]
    r = .56
    ball(e, r, white2, 22, 12, frame(d))
    cap = lambda big, radii: [((big * big - q * q) ** .5, q) for q in radii]
    lat(e, d, [(.40, .392)] + cap(.570, (.385, .36, .30, .235)), teal, 30, False)       # one smooth curve, just above the white
    lat(e, d, [(.50, .250)] + cap(.578, (.245, .22, .13, .01)), rub, 26, False)
    side = Z.cross(d).normalized()
    ball(e + d * .560 - side * .10 + Z * .035, (.062, .035, .062), white2, 10, 6)
    done('NB_Eye_' + n, e, 'NB_Head')
    a0 = 13
    shell(e, (.632, .632, .632), slate, a0, 89, 28, 7, (X, Y, Z), .05)
    g = radians(a0)
    pipe([e + V((.625 * cos(g) * cos(a), .625 * cos(g) * sin(a), .625 * sin(g))) for a in [tau * i / 28 for i in range(28)]], .05, slatedark, 8, True)
    done('NB_Lid_' + n, e, 'NB_Head')
    b = e + V((s * .02, -.30, .78))
    pipe(catmull([b + V((s * -.52, -.02, -.02)), b + V((s * -.12, -.08, .10)), b + V((s * .28, .04, .04)), b + V((s * .60, .28, -.20))], 3), smooth1([.09, .15, .13, .04], 3), navy, 8)
    done('NB_Brow_' + n, b, 'NB_Head')

# ---------------------------------------------------------------- the tusk

tusk_r = lambda z: .40 - .30 * max(0, (z - 9) / (TIP - 9)) ** 1.05 if z < TIP - .25 else .10 * (TIP - z) / .25 + .012
zs = [8.35 + (TIP - 8.35) * j / 74 for j in range(75)]
n_ = 12
rows_ = [[V((0, -.05 * max(0, 1 - (z - 8.35) / 1.5), z)) + polar(tau * i / n_ + z * 2.1) * tusk_r(z) * (1 + .11 * cos(tau * i / n_ * 1.0 + 0)) for i in range(n_)] for z in zs]
join(rows_, tusk, n_, rep=1)
ring((0, -.05, 8.93), Z, .43, .10, slate, 20, 6)
done('NB_Tusk', TUSK, 'NB_Head')

# ---------------------------------------------------------------- the arrows

arrow(BIG, 0, .95, .52, 4.75, 6.1, 1.12, .22, green, 'water', white, 0, 1.50, .10)
for s in (1, -1):
    for x in (-.62, 5.12): bolt(BIG + V((x, s * .14, 0)), Y * s, .10, steel)
clamp(BIG.z + .74, .40); clamp(BIG.z - .74, .42)
done('NB_Big', BIG, 'NB_Tusk')

# height, direction, start of the words, their end, tip, how tall, colour, words, lean
ARROWS = [(11.62, 171, 4.75, 5.60, .90, cream, 'tank', 1.5), (12.42, 14, 4.30, 5.10, .84, navy, 'toilet', 2), (13.27, 214, 3.85, 4.60, .78, orange, 'parking', -2), (14.05, -33, 3.40, 4.10, .72, cream, 'shortcut', 3),
          (14.78, 152, 2.95, 3.60, .67, navy, 'beach', 2), (15.45, 40, 2.52, 3.10, .60, orange, 'still', -3), (16.05, 196, 2.10, 2.62, .54, cream, 'mum', 4), (16.60, -18, 1.60, 2.10, .50, navy, 'here', 7)]
EDGE = {cream: navy, navy: cream, orange: cream}
for k, (z, turn, end, tip, h, m, w, lean) in enumerate(ARROWS, 1):
    arrow((0, 0, z), 0, .72 - .035 * k, .46 - .025 * k, end, tip, h, .15, m, w, EDGE[m], lean)
    r = tusk_r(z)
    for s in (1, -1): bolt(V((-.30, s * .08, z)), Y * s, .07, steel)
    clamp(z, r + .015)
    o = done('NB_Arrow_%d' % k, (0, 0, z), 'NB_Tusk')
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Quaternion(Z, radians(turn))

# ---------------------------------------------------------------- fins, umbrella, map

FINS = {}


def fin(s, elbow, tip, flat, prefix='NB_'):
    """A fat stub and a paddle. flat: where its flat side looks."""
    n = 'L' if s > 0 else 'R'
    S_, E, H = mx(SHOULDER, s), V(elbow), V(tip)
    u, w = (E - S_).normalized(), (H - E).normalized()
    soft([(S_ - u * .55, S_.lerp(E, .7), .72, .60), (S_.lerp(E, .5), E + w * .1, .62, .52)], slate, .17, 3)
    done(prefix + 'Arm_' + n, S_, 'NB_Body')
    f = V(flat)
    f = (f - w * f.dot(w)).normalized()
    side = w.cross(f)
    L = (H - E).length
    path = catmull([E - w * .30, E + w * L * .25, E + w * L * .55 - f * .02 * L, E + w * L * .82 + f * .03 * L, H + f * .10 * L], 4)
    pipe(path, smooth1([.44, .62, .80, .56, .07], 4), slate, 16, flat=.34, up=f, colors=lambda i, j: slate)
    done(prefix + 'Fin_' + n, E, prefix + 'Arm_' + n)
    FINS[prefix + n] = (S_, E, H, f)


fin(-1, (-3.02, -.75, 6.15), (-5.05, -1.25, 7.15), (.12, -1, .1))                    # it's left. Or this way
fin(1, (2.98, -.85, 5.35), (3.30, -1.90, 3.45), (.9, -.5, .1))

# a small umbrella, for showing groups the way. It's clamped under his fin
U0, U1 = V((2.35, -2.75, 3.30)), V((2.92, .75, 6.05))
d = (U1 - U0).normalized()
lat(U0, d, [(0, .03), (.30, .05), (.34, .13), (1.1, .27), (2.2, .34), (2.75, .24), (2.85, .10)], brolly, 14, colors=lambda i, j: orange if i // 2 % 2 else cream)
ring(U0 + d * 1.45, d, .33, .05, navy, 14, 5)
rod(U0 + d * 2.8, U0 + d * 4.0, .06, wood, 8)
h_ = U0 + d * 4.0
up_ = (Z - d * d.z).normalized()
pipe([h_ + up_ * .28 - up_ * .28 * cos(t) + d * .28 * sin(t) for t in [pi * k / 8 for k in range(9)]], .075, wood, 7)
done('NB_Umbrella', V((2.70, -.7, 5.0)), 'NB_Arm_L')

# the map hangs on his belly
w_, h_ = 1.72, 1.52
rows_ = []
for j in range(2):
    rows_.append([MAP + V((w_ * (i / 4 - .5), .10 * (i % 2) - .02, h_ * (j - .5))) for i in range(5)])
grid(rows_, SIGN['chart'], lambda j, i: (i / 4, j), False)
grid([[p + Y * .035 for p in r[::-1]] for r in rows_], paper, lambda j, i: (i / 4, j), False)
for j in range(2): pipe(rows_[j], .035, white, 4)
for i in (0, -1): pipe([r[i] for r in rows_], .035, white, 4)
HOOKS = [V((s * .74, -2.90, MAP.z + h_ / 2)) for s in (1, -1)]
for q in HOOKS: ball(q, .09, steel, 7, 4)
done('NB_Map', MAP, 'NB_Body')
for s, n, q in ((1, 'L', HOOKS[0]), (-1, 'R', HOOKS[1])):
    a = girth(6.62, s * .50, .16)
    rod(a, q, .045, orange, 6)
    aimed(done('NB_Cord_' + n, a, 'NB_Body'), q - a)

# he's never lost. The game shows this when he is knocked out
p = V((1.8, -3.72, 0))
rod(p, p + Z * 2.7, .09, wood, 8); box(p + Z * 2.35 + F * .12, (2.1, .12, 1.5), navy, .03, radius=.12)
picture(p + Z * 2.35 + F * .185, X, Z, 2.04, 1.44, resting)
done('NB_KO_Sign', p, 'NB_Base')
