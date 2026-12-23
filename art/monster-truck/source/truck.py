"""CANNONBALL, the monster truck. Forward is -Y, metres, origin on the ground between the axles, at normal ride height.
Builds every part once. package.py bakes the paint, places the copies and saves."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

LIFT, DY = .90, .12                      # the buggy's cockpit, moved up and back. Nothing else about it changes
C = V((0, DY, LIFT))
AY, WX, WR, WW = 1.42, 1.36, .93, .42    # axle y, wheel centre x, tyre radius, half width
UP, DN = .30, .35                        # wheel travel from normal ride height
LOCK, REAR_LOCK = 25, 12                 # degrees
SPRING_TOP, SPRING_BOT = V((.58, 0, 1.92)), V((.62, 0, WR + .10))      # y is relative to the axle
LINK_A, LINK_B = V((.38, .62, 1.13)), V((.52, 1.34, WR - .13))
SHAFT_A, SHAFT_B = V((0, .66, 1.24)), V((0, 1.02, WR + .02))
JAW = V((0, -2.02, 1.30)); TEN = V((.13, 1.56, 1.76)); TK = .85; FLAP = V((1.035, 1.385, 2.935))
P = {}; HERO = os.path.join(ART, 'hero-buggy', 'buggy.blend')


def paints():
    def add(k, *a, **q): P[k] = Paint('MT ' + k, *a, **q); return P[k]
    b = add('body', '04b4ae', .30, wear=.55, grain=.55, wear_col='d9f3e4', shade=(1.45, 2.28, '0a62a8', .62))
    b.decal('side_l', projector('l', (1.2, 0, 1.56), Y, Z, 5.2, 1.5, 1.6), .5).decal('side_r', projector('r', (-1.2, 0, 1.56), -Y, Z, 5.2, 1.5, 1.6), .5)
    b.decal('top', projector('top', (0, -.10, 2.25), -X, -Y, 3.1, 5.4, 1.1), .55).decal('nose', projector('n', (0, -2.4, 1.95), X, Z, 3.1, .9, 1.4), .5).decal('nose', projector('n2', (0, 2.4, 1.95), -X, Z, 3.1, .9, 1.0), .5)
    add('cream', 'fff0d2', .36, wear=.4, wear_col='c9a878', grain=.4)
    add('coral', 'ff4f2c', .34, wear=.5, wear_col='ffc6a0', grain=.55)
    add('yellow', 'ffae1c', .33, wear=.55, wear_col='fff0bd', grain=.55)
    add('navy', '1a2c4a', .42, .2, wear=.8, wear_col='8fa6b8', grain=.6)
    add('dark', '141a26', .7, wear=.25, wear_col='3d4a60', grain=.4)
    add('steel', 'b9c3c9', .28, .85, wear=.4, grain=.5)
    add('chrome', 'dfe7ea', .14, .95, wear=.2, grain=.25)
    add('tire', '24272f', .84, wear=.8, wear_col='75685a', grain=.7, bump=.15, bump_scale=22, shade=(0, .5, '6a543f', .0)).decal('sidewall', projector('sw', (WX + .44, -AY, WR), Y, Z, 1.98, 1.98, .13), .55)
    add('iron', '2b2f3a', .46, .55, wear=1.0, wear_col='a9b4bf', grain=1.0, bump=.25, bump_scale=30).decal('weight', projector('w', (TEN.x, 2.06, 2.195), -X, Z, .63, .51, 1.1), .5).decal('weight', projector('w2', (TEN.x, 1.06, 2.195), X, Z, .63, .51, .8), .5)
    add('tailgate', 'ff4f2c', .36, wear=.45, wear_col='ffd9b5').decal('tailgate', projector('t', (0, 2.53, 1.90), -X, Z, 1.34, .469, .3), .4)
    add('skid', 'ff4f2c', .5, wear=.9, wear_col='c9ccd0').decal('skid', projector('k', (0, 0, 1.07), X, -Y, .86, 1.44, .3), .3)
    add('plate', 'fff0d2', .5, wear=.3).decal('plate', projector('p', (0, 2.62, 1.47), -X, Z, .46, .2, .5), .4)
    add('emblem', 'ffb21f', .35, wear=.2).decal('emblem', projector('em', (0, -2.955, 1.235), X, Z, .32, .32, .6), .3)
    add('seat', '232c3e', .85, wear=.35, wear_col='4c5b74', grain=.7, bump=.1, bump_scale=40)
    add('belt', 'ffae1c', .7, wear=.4, grain=.5)
    badge = add('badge', '14233b', .4, wear=0, grain=.2)
    for i, (x, y, z, r, up) in enumerate(((.296, .275, 1.551, X, .125), (-.296, .275, 1.551, X, .125))): badge.decal('emblem', projector('b%d' % i, C + V((x, y, z)), r, Z, up, up, .1), .3)
    badge.decal('emblem', projector('b3', C + V((-.299, -.066, 1.148)), -X, V((0, -.5, .87)), .092, .092, .12), .3)
    dial = add('dial', '14233b', .35, wear=0, grain=.1)
    for i, x in enumerate((-.35, -.164, .047, .19)): dial.decal('gauge%d' % i, projector('g%d' % i, C + V((x, -.30, 1.059)), -X, Z, .138, .138, .1), .3)
    add('lens', '8fe3f2', .12, wear=0, grain=.1, ao=.2)
    add('glass', '123a55', .12, .4, wear=0, grain=.2)
    add('soot', '1c1a1e', .8, wear=0)
    add('heat', 'c9783a', .3, .85, wear=.4, wear_col='7a5fb0', grain=1.4)
    for q in list(P.values()): P[q.name[3:]] = q.finish()
    P['lamp'] = glow('Truck | Lamps', 'ffe9b0', 2.0); P['amber'] = glow('Truck | Amber', 'ff8a08', 1.3); P['red'] = glow('Truck | Tail lamps', 'ff1508', 1.1)
    return P


# ------------------------------------------------------------------ body field
def well(Q, lock, ay, m=.035):
    """Everything a tyre can reach: full travel at every steering angle."""
    x, y, z = Q; x = np.abs(x) - F(WX); y = y - F(ay); d = None
    dz = z - np.clip(z, F(WR - DN), F(WR + UP))
    for a in np.linspace(-lock, lock, 9):
        c, s = cos(radians(a)), sin(radians(a)); u, v = x * F(c) + y * F(s), y * F(c) - x * F(s)
        r = np.sqrt(v * v + dz * dz) - F(WR + m - .06); b = np.abs(u) - F(WW + .015 + m - .06)
        e = np.sqrt(np.maximum(r, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(r, b), 0) - F(.06)
        d = e if d is None else np.minimum(d, e)
    return d


def run(st, k=.12):
    """Rounded box section that changes along Y. Stations: y, half width, z low, z high, corner radius."""
    st = np.array(curve(st, 6)); ys = st[:, 0]

    def f(Q):
        x, y, z = Q; yy = np.broadcast_to(y, y.shape); hw, lo, hi, r = [np.interp(yy, ys, st[:, i]).astype(F) for i in (1, 2, 3, 4)]
        a = np.abs(x) - hw + r; b = np.abs(z - (lo + hi) / 2) - (hi - lo) / 2 + r
        d = np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - r
        return smax(d, np.abs(y - F((ys[0] + ys[-1]) / 2)) - F((ys[-1] - ys[0]) / 2), F(k))
    w = st[:, 1].max(); f.box = (np.array((-w, ys[0], st[:, 2].min())), np.array((w, ys[-1], st[:, 3].max()))); return f


def fender(yc, zc, a, b, x0, x1, cut, k=.16):
    def f(Q):
        x, y, z = Q; u, v = (y - F(yc)) / F(a), (z - F(zc)) / F(b); n = F(2.35)
        e = ((np.abs(u) ** n + np.abs(v) ** n) ** (1 / n) - 1) * F(min(a, b))
        d = smax(e, np.abs(np.abs(x) - F((x0 + x1) / 2)) - F((x1 - x0) / 2), F(k))
        (y0, z0), (y1, z1) = cut; low = (F(z0) + (y - F(y0)) * F((z1 - z0) / (y1 - y0))) - z
        return smax(d, low, F(.05))
    f.box = (np.array((-x1, yc - a, 1.2)), np.array((x1, yc + a, zc + b))); return f


CABIN = ((-.655, -.50, 1.29), (.655, .745, 3)); BED = ((-.70, .84, 1.74), (.70, 2.33, 3))


def inside(b, p, m=.012): return all(b[0][i] - m < p[i] < b[1][i] + m for i in range(3))


def shell():
    def hole(b, r): c = [(b[0][i] + b[1][i]) / 2 for i in range(3)]; return rbox(c, [(b[1][i] - b[0][i]) / 2 for i in range(3)], r)
    def twin(c, r): a, b = ell(c, r), ell((-c[0], *c[1:]), r); f = lambda Q: np.minimum(a(Q), b(Q)); f.box = (np.minimum(a.box[0], b.box[0]), np.maximum(a.box[1], b.box[1])); return f
    def coil(s):
        a = cone(SPRING_BOT + V((0, s * AY, 0)), SPRING_TOP + V((0, s * AY, .12)), .185, .185); g = lambda Q: a((np.abs(Q[0]), Q[1], Q[2])); g.box = (np.array((-1, a.box[0][1], a.box[0][2])), np.array((1, a.box[1][1], a.box[1][2]))); return g
    w0, w1 = (lambda Q: well(Q, LOCK, -AY)), (lambda Q: well(Q, REAR_LOCK, AY))
    def slab(st, k, cuts):
        g = run(st, k)
        def f(Q):
            d = g(Q); x, y, z = Q
            for (y0, z0), (y1, z1) in cuts: d = smax(d, (F(z0) + (y - F(y0)) * F((z1 - z0) / (y1 - y0))) - z, F(.05))
            return d
        f.box = g.box; return f
    prims = [('+', run([(-2.44, .60, 1.66, 1.97, .12), (-2.2, .58, 1.56, 2.06, .12), (-1.5, .57, 1.54, 2.11, .12), (-.95, .60, 1.46, 2.12, .12), (-.42, .74, 1.20, 2.10, .12)], .10), 0),
             ('+', run([(-.62, .80, 1.17, 2.08, .08), (-.35, .84, 1.15, 1.90, .08), (.05, .84, 1.15, 1.87, .08), (.45, .84, 1.15, 1.88, .08), (.92, .80, 1.17, 2.06, .08)], .08), .05),
             # front clip: a wide, flat-topped brick with a blunt nose
             ('+', slab([(-2.59, 1.43, 1.40, 2.27, .15), (-2.35, 1.50, 1.40, 2.315, .15), (-1.5, 1.52, 1.40, 2.365, .14), (-.8, 1.51, 1.40, 2.34, .14), (-.27, 1.47, 1.40, 2.26, .14)], .13, (((-2.7, 1.62), (-2.0, 1.62)), ((-2.7, 1.665), (-.27, 1.40)))), .05),
             ('-', hole(((-.60, -1.02, 2.125), (.60, .2, 3)), .09), .10),
             # pickup bed: slab sides, flat rails
             ('+', slab([(.40, 1.40, 1.40, 2.20, .13), (.8, 1.46, 1.40, 2.27, .11), (1.5, 1.48, 1.40, 2.285, .10), (2.50, 1.45, 1.40, 2.26, .10)], .10, (((.4, 1.42), (2.5, 1.66)),)), .05),
             ('-', w0, .03), ('-', w1, .03), ('-', coil(-1), .03), ('-', coil(1), .03), ('-', hole(CABIN, .06), .02), ('-', hole(BED, .05), .03),
             # grooves: hood shut lines and door cuts
             *[('-', rbox((s_ * .635, -1.80, 2.36), (.009, .92, .075), .004), .008) for s_ in (-1, 1)],
             *[('-', rbox((s_ * .84, y_, 1.60), (.03, .008, .24), .004), .008) for s_ in (-1, 1) for y_ in (-.235, .385)]]
    ob = solid('shell', prims, 15500, P['body'], h=.0155, box=(np.array((-1.6, -2.78, 1.08)), np.array((1.6, 2.62, 2.48))))
    me = ob.data
    for q in ('dark', 'navy'): me.materials.append(P[q])
    n = len(me.polygons); ct = np.empty(n * 3, F); me.polygons.foreach_get('center', ct); ct = ct.reshape(-1, 3); Q = (ct[:, 0], ct[:, 1], ct[:, 2])
    dark = np.minimum(w0(Q), w1(Q)) < .02
    for s in (-1, 1): dark |= coil(s)(Q) < .02
    dark |= np.array([inside(CABIN, p) for p in ct]) | (ct[:, 2] < 1.19)
    me.polygons.foreach_set('material_index', np.where(dark, 1, np.where([inside(BED, p) for p in ct], 2, 0)).astype(np.int32)); return ob


def tree(ob):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons([v.co for v in ob.data.vertices], [p.vertices[:] for p in ob.data.polygons])


def details(T):
    m = Mesh()
    hit = lambda o, d: T.ray_cast(V(o), V(d).normalized())[0]
    nose = lambda x, z, o=0: (lambda h: h + V((0, -o, 0)))(hit((x, -4, z), (0, 1, 0)) or V((x, -2.5, z)))
    top = lambda x, y, o=0: hit((x, y, 4), (0, 0, -1)) + V((0, 0, o))
    # bolted flares around the arches
    for s in (-1, 1):
        for yc, x, a0, a1 in ((-AY, 1.475, -72, 74), (AY, 1.445, -78, 70)):
            q = []
            for i in range(27):
                t = radians(a0 + (a1 - a0) * i / 26); d = V((0, sin(t), cos(t))); h = hit(V((s * x, yc, WR + UP)), d)
                if h and (h - V((s * x, yc, WR + UP))).length < 1.3: q.append(h + d * .028 + V((s * .035, 0, 0)))
            m.tube(q, (.036, .05), P['cream'], 8, axis=X)
            for p in q[2:-1:3]: d = (p - V((p.x, yc, WR + UP))).normalized(); m.bolt(p + V((s * .036, 0, 0)), V((s, 0, 0)), .015, P['steel'])
        # headlamps: small, set back under the brow
        q = nose(s * 1.00, 2.00); a = V((s * .10, -1, -.03)).normalized(); side = a.cross(Z).normalized(); up = side.cross(a); p = q - a * .02
        m.lathe(p, a, [(-.04, .218), (.05, .218), (.068, .205), (.07, .186)], P['navy'], 28)
        m.lathe(p, a, [(.06, .19), (.088, .182), (.092, .168), (.07, .158)], P['chrome'], 28, False)
        m.lathe(p, a, [(.066, .162), (.082, .125), (.086, .10)], P['lamp'], 28)
        m.lathe(p, a, [(.08, .104), (.098, .10), (.098, .086), (.09, .08)], P['steel'], 22, False)
        m.lathe(p, a, [(.085, .086), (.108, .062), (.116, 0)], P['lens'], 18)
        for k in (-.045, 0, .045): m.tube([p + a * .108 + side * w + up * k for w in (-.055, 0, .055)], .006, P['steel'], 5)
        q = nose(s * 1.36, 1.98); n = V((s * .45, -1, 0)).normalized()
        m.lathe(q - n * .05, n, [(0, .078), (.075, .078), (.088, .07), (.088, .06)], P['navy'], 16); m.lathe(q - n * .05, n, [(.07, .062), (.10, .044), (.106, 0)], P['amber'], 12)
    # one heavy brow right across the nose, lower in the middle
    xs = np.linspace(-1.36, 1.36, 23); bz = lambda x: 2.075 + .125 * min(1, abs(x) / 1.0) ** 1.2
    prof = ((-.02, .105), (-.105, .085), (-.165, .035), (-.175, -.01), (-.15, -.035), (-.02, -.02))
    fy = lambda x: nose(x, 2.02).y; m.sheet([[(x, fy(x) + dy, bz(x) + dz) for x in xs] for dy, dz in prof], P['body'], .02); m.tube([(x, fy(x) - .176, bz(x) - .014) for x in xs], .015, P['chrome'], 7)
    for s in (-1, 1): m.sheet([[(s * 1.36, fy(1.36) + dy, bz(1.36) + dz * k) for k in (1, -.2)] for dy, dz in prof], P['body'], .015)
    # clenched grille
    flat = lambda x, z, o=0: V((x, nose(x, 1.93).y - o, z)); HW = .70; hi = lambda x: bz(x) - .055; lo = lambda x: 1.745 - .05 * (abs(x) / HW) ** 2
    xs = np.linspace(-HW, HW, 21); m.sheet([[flat(x, lo(x) + (hi(x) - lo(x)) * k / 4, .008) for x in xs] for k in range(5)], P['soot'], .01)
    ring = [flat(x, hi(x), .012) for x in xs] + [flat(x, lo(x), .012) for x in xs[::-1]]
    m.tube(ring, .034, P['chrome'], 8, closed=True)
    for x in np.linspace(-.595, .595, 9): m.tube([flat(x, lo(x) + .02, .03), flat(x, (lo(x) + hi(x)) / 2, .055), flat(x, hi(x) - .01, .03)], (.045, .03), P['cream'], 8, axis=X, k=.65)
    # throat behind the jaw
    m.sheet([[(x, -2.44, 1.64) for x in (-.36, 0, .36)], [(x, -2.22, 1.40) for x in (-.36, 0, .36)], [(x, -2.02, 1.385) for x in (-.36, 0, .36)]], P['coral'], .02)
    k0 = len(m.v)
    # blower and scoop
    y = -1.80; z = 2.315
    m.box((0, y, z + .02), (.23, .33, .03), P['steel'], .015)
    m.box((0, y + .02, z + .08), (.165, .27, .05), P['navy'], .02)
    for i in range(6): m.box((0, y - .20 + i * .088, z + .08), (.178, .014, .056), P['steel'], .006)
    for s in (-1, 1): m.tube([(s * .10, y - .27, z + .0), (s * .10, y - .32, z + .06), (s * .10, y - .32, z + .12)], .02, P['coral'], 6)
    m.loft([(V((0, y + .24, z + .135)), X * .16, Z * .035), (V((0, y + .10, z + .16)), X * .21, Z * .065), (V((0, y - .12, z + .175)), X * .255, Z * .088), (V((0, y - .30, z + .185)), X * .275, Z * .088), (V((0, y - .325, z + .185)), X * .262, Z * .076)], P['coral'], 20, True, .55)
    for x in (-.155, 0, .155): m.lathe((x, y - .315, z + .185), -Y, [(0, .058), (.022, .058), (.026, .047), (.012, .043)], P['chrome'], 14, False); m.lathe((x, y - .315, z + .185), -Y, [(0, .047), (.013, .045)], P['soot'], 14); m.box((x, y - .335, z + .185), (.05, .006, .012), P['yellow'], .004)
    for i in range(k0, len(m.v)): p = m.v[i]; m.v[i] = V((p.x * .74, y + (p.y - y) * .85, z + (p.z - z) * .82))
    # hood pins and the cannonball
    for s in (-1, 1):
        for yy in (-2.35, -1.25):
            h = top(s * .50, yy); m.lathe(h, Z, [(-.01, .034), (.012, .034), (.014, .014), (.05, .012)], P['steel'], 10); m.tube([h + V((0, -.02, .032)), h + V((0, .045, .034))], .006, P['yellow'], 5)
    h = top(0, -2.42); n = V((0, -.30, 1)).normalized(); m.lathe(h, n, [(-.01, .062), (.02, .055), (.035, .034), (.055, .05), (.07, .055)], P['chrome'], 16); m.ball(h + n * .125, .078, P['iron'], 16, 9); m.tube([h + n * .195, h + n * .225 + V((0, .012, 0)), h + n * .235 + V((0, .035, 0))], .009, P['cream'], 6); m.ball(h + n * .235 + V((0, .04, 0)), .016, P['amber'], 8, 5)
    for s in (-1, 1):
        for i in range(5):                                                       # louvres on the fenders, facing the player
            h = top(s * 1.12, -.98 + i * .115); m.loft([(h + V((-.17, 0, -.004)), Y * .012, Z * .008), (h + V((-.13, 0, .012)), Y * .036, Z * .018), (h + V((.13, 0, .012)), Y * .036, Z * .018), (h + V((.17, 0, -.004)), Y * .012, Z * .008)], P['navy'], 8, True, .8)
        for i in range(5): h = top(s * 1.34, -2.30 + i * .24); m.bolt(h, Z, .014, P['steel'])
        # bed rails and tie-down cleats
        q = [top(s * 1.06, y_) for y_ in (.98, 1.42, 1.86, 2.28)]
        m.tube([q[0] - Z * .02, q[0] + Z * .055, q[1] + Z * .06, q[2] + Z * .06, q[3] + Z * .055, q[3] - Z * .02], .024, P['chrome'], 8)
        for h in q[1:3]: m.tube([h - Z * .01, h + Z * .06], .02, P['chrome'], 7)
        h = hit((s * 3, .17, 1.80), (-s, 0, 0)); m.box(h + V((s * .018, 0, 0)), (.016, .075, .018), P['chrome'], .01)        # door handle
        h = hit((s * 3, 2.36, 2.02), (-s, 0, 0)); m.box(h + V((s * .006, 0, 0)), (.014, .05, .03), P['amber'], .008)
    h = hit((-3, .62, 2.10), (1, 0, 0)); m.lathe(h, -X, [(-.02, .075), (.018, .072), (.03, .055), (.034, 0)], P['chrome'], 16)      # fuel cap
    # chassis: two fat bright rails, cross tubes, shock towers
    for s in (-1, 1):
        q = [(s * .36, -2.36, 1.47), (s * .36, -1.05, 1.47), (s * .37, -.80, 1.36), (s * .38, -.66, 1.17), (s * .38, .66, 1.17), (s * .37, .80, 1.36), (s * .36, 1.05, 1.47), (s * .36, 2.40, 1.47)]
        m.tube(q, .062, P['yellow'], 10)
        for e in (-1, 1):
            t = SPRING_TOP; c = V((s * t.x, e * AY, t.z))
            m.lathe(c + V((0, 0, .02)), Z, [(-.0, .155), (.035, .155), (.05, .12)], P['navy'], 18)
            for g in (-.13, .13): m.tube([(s * .36, e * AY + g * 1.6, 1.47), (s * .43, e * AY + g, t.z + .03)], .032, P['yellow'], 7)
            m.box((s * LINK_A.x, e * LINK_A.y, LINK_A.z + .03), (.05, .05, .07), P['navy'], .015)
        # scuba tank as a side tank, with a step on top
        c = V((s * .945, .05, 1.30)); m.lathe(c, Y, [(-.34, .0), (-.335, .06), (-.30, .115), (-.25, .135), (.23, .135), (.29, .115), (.32, .05)], P['yellow'], 20); m.lathe(c, Y, [(.31, .045), (.35, .045), (.36, .03)], P['chrome'], 12)
        for yy in (-.17, .15): m.lathe(c + V((0, yy, 0)), Y, [(-.025, .13), (-.022, .147), (.022, .147), (.025, .13)], P['navy'], 20, closed=True); m.box(c + V((-s * .13, yy, .0)), (.06, .03, .07), P['navy'], .01)
        m.box(c + V((s * .01, 0, .155)), (.115, .27, .018), P['steel'], .012)
        for k in range(7): m.box(c + V((s * .01, -.21 + .07 * k, .176)), (.09, .012, .006), P['navy'], .004)
        # stacks, swept back like horns
        q = curve([(s * .80, 1.03, 2.215), (s * .845, 1.05, 2.33), (s * .93, 1.15, 2.60), (s * 1.035, 1.36, 2.915)], 5)
        m.tube(q, .076, P['chrome'], 14, cap=False); d = (V(q[-1]) - V(q[-3])).normalized()
        m.lathe(q[-1], d, [(-.10, .070), (-.03, .084), (.012, .102), (.018, .094), (-.05, .066), (-.12, .055)], P['heat'], 18, False); m.lathe(V(q[-1]) - d * .10, d, [(0, .06), (.005, .0)], P['soot'], 14)
        g = q[2:12]; m.tube(g, .104, P['coral'], 14, cap=True)
        for i in (3, 5, 7, 9):
            a_, b_ = V(q[i]), V(q[i + 1]); n = (b_ - a_).normalized()
            for w in (-.5, .5): o = (V((s, -.5, 0)) - n * V((s, -.5, 0)).dot(n)).normalized(); m.box(a_ + o * .100 + n.cross(o) * w * .05, (.012, .016, .030), P['soot'], .004, Matrix((o, n.cross(o), n)).transposed())
        for i in (2, 11): n = (V(q[i + 1]) - V(q[i])).normalized(); m.lathe(q[i], n, [(-.02, .10), (-.016, .116), (.016, .116), (.02, .10)], P['chrome'], 16, closed=True)
        h = top(s * .80, 1.03); m.lathe(h, Z, [(-.03, .125), (.02, .12), (.035, .10)], P['navy'], 16)
        # tail lamps
        q = hit((s * 1.00, 5, 1.96), (0, -1, 0)); n = V((s * .18, 1, 0)).normalized(); m.lathe(q - n * .06, n, [(0, .135), (.075, .135), (.09, .122), (.092, .105)], P['yellow'], 22); m.lathe(q - n * .06, n, [(.08, .108), (.11, .085), (.122, .045), (.122, 0)], P['red'], 20)
        q = hit((s * 1.27, 5, 1.96), (0, -1, 0)); n = V((s * .30, 1, 0)).normalized(); m.lathe(q - n * .05, n, [(0, .085), (.06, .085), (.075, .074)], P['yellow'], 16); m.lathe(q - n * .05, n, [(.06, .072), (.088, .05), (.092, 0)], P['amber'], 14)
        # mud flaps would hide the tyres, so only a tailpipe on each side
        m.tube([(s * .50, 1.95, 1.40), (s * .52, 2.35, 1.38), (s * .56, 2.60, 1.40)], .06, P['steel'], 12); m.lathe((s * .56, 2.58, 1.40), V((s * .1, 1, .06)), [(-.12, .064), (-.05, .092), (.10, .100), (.112, .090), (.09, .078), (-.04, .06)], P['heat'], 18, False); m.lathe((s * .56, 2.58, 1.40), V((s * .1, 1, .06)), [(-.02, .07), (-.015, 0)], P['soot'], 14)
    for yy in (-2.30, -.60, .60, 2.34): m.tube([(-.37, yy, 1.47 if abs(yy) > 1 else 1.18), (.37, yy, 1.47 if abs(yy) > 1 else 1.18)], .045, P['yellow'], 8)
    m.box((0, 0, 1.19), (.27, .52, .07), P['navy'], .03)                                  # gearbox above the belly plate
    m.sheet([[(x, yy, zz) for x in (-.44, -.40, 0, .40, .44)] for yy, zz in ((-.72, 1.133), (-.64, 1.073), (0, 1.066), (.64, 1.073), (.72, 1.133))], P['skid'], .022, P['navy'])
    for s in (-1, 1):
        for yy in (-.58, 0, .58): m.bolt((s * .40, yy, 1.062), -Z, .016, P['steel'])
    # tail: gate, bumper, hitch, plate, pool ladder
    m.box((0, 2.50, 1.89), (.70, .032, .262), P['tailgate'], .025)
    for s in (-1, 1): m.box((s * .56, 2.535, 1.635), (.06, .02, .022), P['steel'], .008)
    m.tube(curve([(-.98, 2.50, 1.30), (-.80, 2.58, 1.235), (-.4, 2.62, 1.22), (.4, 2.62, 1.22), (.80, 2.58, 1.235), (.98, 2.50, 1.30)], 4), .072, P['navy'], 12)
    for s in (-1, 1): m.lathe((s * .97, 2.504, 1.296), V((s, -.45, .35)), [(-.02, .08), (.035, .08), (.05, .06)], P['yellow'], 14); m.tube([(s * .36, 2.30, 1.45), (s * .36, 2.60, 1.24)], .045, P['navy'], 8)
    m.box((0, 2.665, 1.235), (.075, .05, .06), P['steel'], .012); m.lathe((0, 2.71, 1.28), Z, [(0, .022), (.04, .022), (.055, .04), (.085, .046), (.115, .034), (.125, 0)], P['chrome'], 14)
    m.box((0, 2.585, 1.47), (.24, .012, .108), P['plate'], .01); m.box((0, 2.50, 1.47), (.05, .08, .03), P['navy'], .01)
    for x in (-.90, -.60): m.tube(curve([(x, 2.44, 1.36), (x, 2.55, 1.50), (x, 2.68, 1.44), (x, 2.72, 1.24), (x, 2.70, .66)], 5), .021, P['chrome'], 8)
    for zz in (.74, .98): m.box((-.75, 2.70, zz), (.15, .045, .014), P['cream'], .01)
    # marker lamps on the nose of the visor are in cockpit()
    return m.build('details')


def cockpit():
    """The buggy's own seats, wheel, dash and belts, plus its cage bar for bar. Only colours and what sits outside the driver's space are new."""
    with bpy.data.libraries.load(HERO) as (a, b): b.objects = ['Flight deck']
    ob = b.objects[0]; bpy.context.scene.collection.objects.link(ob)
    MAP = {'03': 'navy', '13': 'seat', '12': 'coral', '05': 'navy', '07': 'soot', '14': 'belt', '04': 'steel', '10': 'coral', '20': 'badge', '21': 'dial', '06': 'chrome', '08': 'yellow'}
    me = ob.data; ks = [m_.name[:2] for m_ in me.materials]; idx = [p.material_index for p in me.polygons]; me.materials.clear(); names = sorted(set(MAP.values()))
    for k in names: me.materials.append(P[k])
    me.polygons.foreach_set('material_index', [names.index(MAP[ks[i]]) for i in idx]); me.transform(ob.matrix_world); ob.matrix_world = Matrix.Identity(4)
    # the empty seat is far from any driver, so it can be lighter
    g = ob.vertex_groups.new(name='far'); g.add([v.index for v in me.vertices if v.co.x > .02 and v.co.y > -.25], 1, 'REPLACE'); d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = .74; d.vertex_group = 'far'; d.vertex_group_factor = 1
    bake_mods(ob); ob.vertex_groups.clear(); ob.data.transform(Matrix.Translation(C)); ob.name = 'deck'
    m = Mesh(); n = 10

    def bar(pts, r, mt, fil): 
        pts = [V(p) for p in pts]; q = [pts[0]]
        for a, b_, c in zip(pts, pts[1:], pts[2:]):
            u, w = a - b_, c - b_; f = min(fil, u.length * .48, w.length * .48); s0, e0 = b_ + u.normalized() * f, b_ + w.normalized() * f
            q += [s0 * (1 - t) ** 2 + b_ * 2 * t * (1 - t) + e0 * t * t for t in (0, .33, .67, 1)]
        m.tube([C + p for p in q + [pts[-1]]], r, mt, n)
    N, K = P['cream'], P['coral']
    for j in (-1, 1):
        bar([(j * .592, .532, .557), (j * .611, .508, 1.137), (j * .534, .384, 1.874), (j * .364, .375, 1.949), (0, .375, 1.949)], .054, N, .123)
        bar([(j * .579, -.552, .726), (j * .595, -.533, 1.189), (j * .517, -.21, 1.803), (j * .495, -.114, 1.897), (j * .532, .39, 1.9)], .045, N, .095)
        bar([(j * .555, .411, 1.768), (j * .609, .576, 1.737), (j * .648, 1.243, 1.225)], .044, N, .12)
        for a, b_ in (((j * .6, .468, 1.376), (j * .567, .426, 1.626)),): m.tube([C + V(a), C + V(b_)], .063, K, 12)
        bar([(j * .30, .40, 2.026), (j * .30, .70, 2.026), (j * .30, 1.05, 2.026), (j * .634, 1.0, 1.42)], .021, P['yellow'], .085)       # same rack legs as the buggy
        for A, B, r in (((j * .58, -.533, 1.17), (j * .566, -.472, 1.315), .056), ((j * .529, -.267, 1.697), (j * .52, -.232, 1.77), .052), ((j * .642, 1.09, 1.344), (j * .647, 1.18, 1.275), .056)): m.tube([C + V(A), C + V(B)], r, P['navy'], 12)
        # mirrors, chunkier but where the buggy has them
        bar([(j * .59, -.45, 1.321), (j * .742, -.438, 1.321), (j * .788, -.421, 1.389)], .016, P['steel'], .036)
        m.box(C + V((j * .79, -.44, 1.43)), (.115, .055, .078), K, .035, (0, 0, j * .23)); m.box(C + V((j * .777, -.381, 1.43)), (.088, .006, .052), P['chrome'], .004, (0, 0, j * .23))
        for k in (-1, 1): m.box(C + V((j * .296 + k * .109, .49, 1.26)), (.033, .05, .10), P['belt'], .008, (-.45, 0, 0))
    for a, b_, r, mt in (((-.519, -.202, 1.815), (.519, -.202, 1.815), .044, N), ((-.588, .49, 1.192), (.588, .49, 1.192), .043, P['navy']), ((-.572, -.513, 1.228), (.572, -.513, 1.228), .035, P['navy'])): m.tube([C + V(a), C + V(b_)], r, mt, 10)
    for yy in (.56, .76, .96): m.tube([C + V((-.40, yy, 2.034)), C + V((.40, yy, 2.034))], .02, P['yellow'], 8)
    for j in (-1, 1):
        for yy in (.56, .76, .96): m.ball(C + V((j * .40, yy, 2.034)), .031, P['coral'], 8, 5)
    # short screen
    rows = [[], [], []]
    for i in range(17):
        t = (i - 8) / 8; x = t * .579; y = -.584 + .052 * t * t
        for r_, q in zip(rows, ((x, y, 1.15), (x, y + .045, 1.27), (x, y + .09, 1.343 - .04 * t * t))): r_.append(C + V(q))
    m.sheet(rows, P['glass'], .012); m.tube([p + V((0, 0, .004)) for p in rows[2]], .016, P['chrome'], 7); m.tube(rows[0], .022, P['navy'], 7)
    # cab roof: a cream lid that rests on the cage, with a visor lip and five clearance lamps. Nothing hangs below the buggy's own roof
    rf = lambda x, y: C.z + 2.062 - .055 * (x / .66) ** 4 - .035 * max(0, (-.30 - (y - DY)) / .2) ** 1.6
    def lid(Q):
        x, y, z = Q; yy = y - F(DY); w = F(.665) - F(.05) * np.clip((yy - 0) / F(.45), 0, 1); front = F(-.47) + F(.10) * (x / F(.66)) ** 2
        cz = F(C.z + 2.022) - F(.055) * np.maximum(0, (F(-.26) - yy) / F(.2)) ** F(1.6) - F(.030) * (x / F(.66)) ** 2
        a = np.abs(x) - w + F(.05); b = np.maximum(front - yy, yy - F(.47)) + F(.05); c = np.abs(z - cz) - F(.068) + F(.05)
        return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2 + np.maximum(c, 0) ** 2) + np.minimum(np.maximum(np.maximum(a, b), c), 0) - F(.05)
    lid.box = (np.array((-.70, DY - .52, C.z + 1.80)), np.array((.70, DY + .50, C.z + 2.12)))
    roof = solid('roof', [('+', lid, 0)], 1500, P['cream'], h=.0125)
    for i in range(5):
        t = (i - 2) / 2; p = C + V((t * .47, -.335 + .055 * t * t, 2.084 - .026 * t * t)); n = V((0, -.92, .3)); m.lathe(p, n, [(-.09, .02), (-.05, .042), (.04, .046), (.05, .04)], P['coral'], 12); m.lathe(p, n, [(.045, .041), (.075, .028), (.082, 0)], P['amber'], 10)
    for s in (-1, 1): m.tube([C + V((s * .40, y, 2.084)) for y in (-.12, .40)], .014, P['coral'], 6)
    return join('Cockpit', [ob, roof, m.build('cage')])


def tenton():
    """The cartoon weight. Loose on purpose: it hops on its straps when the truck lands."""
    m = Mesh(); c = TEN; I = P['iron']
    m.loft([(c + V((0, 0, z)), X * a, Y * b) for z, a, b in ((0, .62, .54), (.03, .66, .58), (.12, .66, .58), (.17, .63, .55), (.74, .47, .40), (.80, .43, .36), (.82, .37, .30))], I, 4, True, 1)
    o = m.build('w'); mod = o.modifiers.new('b', 'BEVEL'); mod.width = .035; mod.segments = 2; mod.angle_limit = radians(40); bake_mods(o); o.data.set_sharp_from_angle(angle=radians(38))
    # the four-sided loft is a diamond in the kit's maths, turned to face front
    m = Mesh(); q = [c + V((.135 * cos(t), 0, .91 + .125 * sin(t))) for t in [tau * i / 20 for i in range(20)]]; m.tube(q, .036, P['steel'], 9, closed=True); m.box(c + V((0, 0, .815)), (.10, .055, .04), P['steel'], .015)
    for s in (-1, 1):
        pts = [(s * .54, .0), (s * .475, .19), (s * .345, .70), (s * .315, .78), (s * .29, .832), (s * .15, .835)]
        for y in (-.17, .17): m.tube([c + V((x * (1.0 if z > .1 else 1), y * (1 - z * .28), z)) for x, z in pts], (.034, .010), P['belt'], 6, axis=Y, k=.5)
    o = join('TenTon', [o, m.build('ring')]); o.data.transform(Matrix.Translation(TEN) @ Matrix.Scale(TK, 4) @ Matrix.Translation(-TEN)); return o


def jaw():
    m = Mesh(); N = P['navy']
    q = curve([(-1.13, -2.60, 1.36), (-.98, -2.69, 1.29), (-.60, -2.785, 1.245), (0, -2.825, 1.235), (.60, -2.785, 1.245), (.98, -2.69, 1.29), (1.13, -2.60, 1.36)], 5)
    m.tube(q, (.085, .15), N, 16, axis=Y, k=.62)
    m.tube([V(p) + V((0, -.092, .0)) for p in q[2:-2]], (.012, .05), P['cream'], 6, axis=Y, k=.6)
    for s in (-1, 1):
        d = V((s * .84, .50, .22)); m.lathe((s * 1.13, -2.60, 1.36), d, [(-.05, .150), (.03, .152), (.055, .12), (.06, 0)], P['yellow'], 16)
        m.tube([(s * .34, -2.725, 1.23), (s * .34, -2.40, 1.26), (s * .34, JAW.y, JAW.z)], .055, P['yellow'], 9); m.lathe((s * .27, JAW.y, JAW.z), X, [(0, .075), (.14, .075)], P['steel'], 12)
        # underbite
        for x, h_ in ((.66, 1.0), (.40, .62)):
            c = (s * x, -2.785 + .05 * x, 1.36); m.lathe(c, Z, [(-.03, .095 * h_ ** .5), (.03, .095 * h_ ** .5), (.045, .08 * h_ ** .5)], P['yellow'], 14); m.lathe(c, V((0, .06, 1)), [(.03, .072 * h_ ** .5), (.12 * h_, .070 * h_ ** .5), (.19 * h_, .052 * h_ ** .5), (.225 * h_, 0)], P['chrome'], 14)
        m.tube([V((s * .82, -2.825, 1.13)) + V((.06 * cos(t), 0, .068 * sin(t))) for t in [tau * i / 14 for i in range(14)]], .02, P['coral'], 7, closed=True)
    m.lathe((0, -2.910, 1.235), -Y, [(-.02, .175), (.03, .175), (.046, .162)], P['yellow'], 26); m.lathe((0, -2.910, 1.235), -Y, [(.04, .158), (.048, .15)], P['emblem'], 26)
    m.sheet([[(x, y, z) for x in (-.32, -.16, 0, .16, .32)] for y, z in ((-2.725, 1.13), (-2.5, 1.13), (-2.20, 1.22), (-2.08, 1.27))], P['coral'], .03)
    return m.build('Jaw')


def flap():
    m = Mesh(); c = FLAP; d = V((.33, .55, .77)).normalized(); r = d.cross(X).normalized(); e = r.cross(d)
    if r.y < 0: r = -r
    k = c + d * .035; m.lathe(k, d, [(-.006, .104), (.008, .108), (.018, .09), (.022, 0)], P['yellow'], 18); m.tube([k + r * .10 - e * .04, k + r * .10 + e * .04], .016, P['steel'], 7); m.box(k + r * .155 + d * .01, (.022, .03, .022), P['iron'], .008)
    return m.build('Flap')


def aim(a, b):
    """Rotation that takes local -Z from a to b."""
    return (V(a) - V(b)).to_track_quat('Z', 'Y').to_matrix().to_4x4()


# ------------------------------------------------------------------ running gear, each built at its own origin
def wheel():
    """Left-hand wheel, outside is +X, centred on its hub."""
    m = Mesh(); T_ = P['tire']; w = WW
    m.lathe((0, 0, 0), X, [(-w * .86, .52), (-w * .97, .60), (-w, .70), (-w * .95, .79), (-w * .80, .845), (-w * .4, .862), (0, .866), (w * .4, .862), (w * .80, .845), (w * .95, .79), (w, .70), (w * .97, .60), (w * .86, .52)], T_, 40, False)
    def bar3(a0, sx):
        # a paddle that starts at the middle, sweeps back over the shoulder and hugs the sidewall
        rows = []
        for x, dr, da, hw, hh in ((.012, .0, 0, .056, .066), (.17, -.002, .10, .060, .068), (.33, -.014, .20, .066, .066), (.405, -.058, .235, .066, .060), (.436, -.150, .25, .056, .030), (.432, -.215, .255, .045, .010)):
            a = a0 + da * 1.0; r = WR + dr; o = V((0, sin(a), cos(a))); tn = V((0, cos(a), -sin(a))); k = min(1, max(0, (x - .33) / .10)); up = (o * (1 - k) + X * sx * k).normalized() if x < .436 else X * sx
            cn = V((sx * x, 0, 0)) + o * r - (o * hh if x < .40 else o * .02); rows.append((cn if x < .40 else V((sx * (x - .02), 0, 0)) + o * r, tn * hw * 1.15, up * hh))
        m.loft(rows, T_, 6, True, .62)
    N = 17
    for i in range(N):
        bar3(tau * i / N, 1); bar3(tau * (i + .5) / N, -1)
    R0 = P['navy']
    m.lathe((0, 0, 0), X, [(-w * .86, .53), (-w * .90, .50), (-w * .84, .465), (.02, .44), (.26, .465), (w * .84, .50), (w * .88, .53)], R0, 32, False)
    # life-ring beadlock: coral and cream bands
    n, rad, tr = 32, .515, .062
    for s0, cx, k0 in ((1, w * .90, 1),):
        k = len(m.v)
        for i in range(n):
            t = tau * i / n
            for j in range(8): f = tau * j / 8; m.v.append(V((cx + tr * .85 * sin(f), (rad + tr * cos(f)) * sin(t), (rad + tr * cos(f)) * cos(t))))
        for i in range(n):
            for j in range(8): m.face([k + i * 8 + j, k + i * 8 + (j + 1) % 8, k + (i + 1) % n * 8 + (j + 1) % 8, k + (i + 1) % n * 8 + j][::-1], P['coral'] if (i // 4) % 2 else P['cream'])
    for i in range(16): t = tau * (i + .5) / 16; m.bolt((w * .90 + .055, sin(t) * rad, cos(t) * rad), X, .016, P['steel'])
    m.lathe((0, 0, 0), X, [(.10, .455), (.13, .30), (.15, .10)], P['dark'], 24)
    # starfish spokes
    for i in range(5):
        a = tau * i / 5; o = V((0, sin(a), cos(a))); t = V((0, cos(a), -sin(a)))
        m.loft([(o * .05 + X * .235, t * .125, X * .075), (o * .16 + X * .245, t * .105, X * .072), (o * .28 + X * .255, t * .078, X * .06), (o * .40 + X * .285, t * .062, X * .05), (o * .475 + X * .305, t * .058, X * .045)], P['yellow'], 10, True, .85)
        for q in (.17, .27, .37): m.ball(o * q + X * (.31 + (q - .17) * .08), .017 - (q - .17) * .02, P['cream'], 6, 4)
    m.lathe((0, 0, 0), X, [(.22, .135), (.33, .125), (.345, .11)], P['coral'], 20); m.ball((.35, 0, 0), (.075, .088, .088), P['iron'], 14, 7)
    for i in range(5): a = tau * (i + .5) / 5; m.bolt((.335, sin(a) * .108, cos(a) * .108), X, .014, P['chrome'])
    o = m.build('Wheel'); return o


def caliper():
    """Steers and rides with the wheel but does not spin."""
    m = Mesh()
    m.lathe((0, 0, 0), X, [(-.40, .13), (-.28, .17), (-.05, .17), (.08, .12)], P['navy'], 18); m.lathe((0, 0, 0), X, [(-.23, .345), (-.225, .355), (-.185, .355), (-.18, .345)], P['steel'], 28)
    m.box((-.20, .29, .10), (.075, .085, .15), P['coral'], .03, (-.35, 0, 0)); m.box((-.36, .19, -.05), (.04, .13, .035), P['navy'], .015)
    for s in (-1, 1): m.lathe((-.30, 0, s * .15), Z * s, [(0, .07), (.06, .07), (.075, .05)], P['yellow'], 12)
    return m.build('Caliper')


def axle():
    """Front axle at its own centre. The rear one is the same part turned around."""
    m = Mesh(); N = P['navy']
    m.lathe((0, 0, 0), X, [(-1.03, .085), (-1.0, .10), (-.34, .10), (-.22, .17), (.22, .17), (.34, .10), (1.0, .10), (1.03, .085)], N, 16)
    m.ball((0, -.01, 0), (.225, .235, .225), N, 20, 10); m.lathe((0, -.10, 0), -Y, [(0, .20), (.03, .20), (.045, .185), (.12, .13), (.155, .07), (.16, 0)], P['coral'], 22)
    for i in range(10): t = tau * i / 10; m.bolt((sin(t) * .186, -.135, cos(t) * .186), -Y, .013, P['steel'])
    m.lathe((0, 0, .01), Y, [(.15, .13), (.26, .085), (.36, .07), (.37, .05)], N, 14)
    for s in (-1, 1):
        m.lathe((s * SPRING_BOT.x, 0, .06), Z, [(0, .10), (.03, .155), (.055, .155), (.07, .12)], P['yellow'], 18); m.box((s * .62, 0, .03), (.05, .09, .07), N, .015)
        m.box((s * LINK_B.x, .07, -.10), (.055, .05, .075), N, .015)
        for x in (.42, .80): m.lathe((s * x, 0, 0), X, [(-.02, .10), (-.016, .118), (.016, .118), (.02, .10)], P['steel'], 16, closed=True)
    m.tube([(-.72, .235, -.02), (.72, .235, -.02)], .026, P['yellow'], 8)
    return m.build('Axle')


def coil_length(): return (SPRING_TOP - SPRING_BOT).length


def shock():
    """Three parts that share one line. Local -Z runs from the top eye to the bottom eye."""
    L = coil_length(); m = Mesh(); a, b, n, tr = .05, L - .07, 7.5, 13
    q = [V((.118 * cos(tau * n * i / (n * tr)), .118 * sin(tau * n * i / (n * tr)), -(a + (b - a) * i / (n * tr)))) for i in range(int(n * tr) + 1)]
    m.tube(q, .027, P['coral'], 6, axis=Z); sp = m.build('Spring')
    m = Mesh(); m.lathe((0, 0, 0), -Z, [(-.16, 0), (-.155, .045), (-.14, .06), (.40, .06), (.42, .068), (.55, .068), (.57, .05)], P['yellow'], 16); m.lathe((0, 0, 0), -Z, [(.012, .06), (.015, .14), (.045, .14), (.05, .06)], P['navy'], 18, closed=True); tp = m.build('ShockTop')
    m = Mesh(); m.lathe((0, 0, 0), Z, [(0, .04), (.70, .04), (.705, 0)], P['chrome'], 12); m.lathe((0, 0, 0), Z, [(-.01, .05), (-.005, .14), (.028, .145), (.032, .05)], P['navy'], 18, closed=True); rd = m.build('ShockRod')
    return sp, tp, rd


def bar_part(name, L, r, mt, eye):
    m = Mesh(); m.tube([(0, 0, -.05), (0, 0, -.10), (0, 0, -L + .10), (0, 0, -L + .05)], [r * .7, r, r, r * .7], mt, 10)
    for z in (0, -L): m.lathe((-.045, 0, z), X, [(0, eye), (.09, eye)], P['navy'], 12) if eye else m.ball((0, 0, z), r * 1.35, P['navy'], 10, 6)
    if not eye:
        for z in (-.09, -L + .09): m.lathe((0, 0, z), Z, [(-.02, r), (-.016, r * 1.35), (.016, r * 1.35), (.02, r)], P['coral'], 12, closed=True)
    return m.build(name)


def parts():
    paints(); sh = shell(); d = details(tree(sh)); body = join('Body', [sh, d]); link = (LINK_A - LINK_B).length; sf = (SHAFT_A - SHAFT_B).length
    sp, tp, rd = shock()
    A = dict(Body=body, Cockpit=cockpit(), TenTon=tenton(), Jaw=jaw(), Flap=flap()); R = dict(Wheel=wheel(), Caliper=caliper(), Axle=axle(), Spring=sp, ShockTop=tp, ShockRod=rd, Link=bar_part('Link', link, .042, P['yellow'], .06), Shaft=bar_part('Shaft', sf, .04, P['steel'], 0))
    for o in [*A.values(), *R.values()]: print('RESULT', o.name, tri_count(o))
    return A, R
