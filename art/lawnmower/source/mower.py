"""BUZZ CUT, the lawnmower. Forward is -Y, metres, origin on the ground between the axles, at normal ride height.
Builds every part once. package.py bakes the paint, places the copies and saves."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

C = V((.30, 0, 0))                                      # the buggy's driver sits 30 cm left of the middle, here the seat is in the middle. That is the only change
FX, FY, FR, FW = .62, -.95, .30, .115                   # front wheels: centre x and y, radius, half width
RX, RY, RR, RW = .72, .85, .48, .17                     # rear wheels
UP, DN, LOCK = .08, .12, 38                             # wheel travel from normal ride height, and steering in degrees
DECK, DROP = V((0, -.14, .30)), .12                     # blade deck, and how far it drops in the trick
BLADE = V((0, -.14, .135)); HINGE = V((-.948, -.12, .305)); GNOME = V((-.265, -.60, 1.085)); BAG = V((0, 1.02, .74))
P = {}; HERO = os.path.join(ART, 'hero-buggy', 'buggy.blend')


def paints():
    def add(k, *a, **q): P[k] = Paint('MW ' + k, *a, **q); return P[k]
    b = add('body', '62a035', .34, wear=.7, grain=.75, wear_col='f0e6b8', shade=(.40, .95, '2c6a38', .55))
    b.decal('hood', projector('hood', (0, -.90, 1.12), -X, -Y, 1.0, 1.2, .56), .45)
    for s in (-1, 1): b.decal('side', projector('side%d' % s, (s * .36, -.945, .885), Y * s, Z, .335, .105, .5), .30)
    for s in (-1, 1): b.decal('mown', projector('mown%d' % s, (s * .70, .85, 1.0), -X, -Y, .52, 1.3, .9), .12)
    b.decal('emblem', projector('tail', (-.68, 1.43, .86), -X, Z, .23, .23, .5), .35)
    add('green', '3f8f3c', .8, wear=.25, wear_col='9cc97a', grain=.8, bump=.2, bump_scale=60)                       # bag cloth
    add('cloth', 'f7e6c0', .85, wear=.25, wear_col='c9a878', grain=.6, bump=.2, bump_scale=60)
    add('cream', 'fff0d2', .36, wear=.5, wear_col='c9a878', grain=.4)
    add('coral', 'ff5434', .36, wear=.5, wear_col='ffc6a0', grain=.55)
    add('yellow', 'ffae1c', .36, wear=.95, wear_col='8d8f92', grain=.8).decal('deck', projector('dk', (.700, -.425, .33), -X, -Y, .215, .072, .3), .5)
    add('navy', '1a2c4a', .42, .2, wear=.7, wear_col='8fa6b8', grain=.6)
    add('dark', '171d29', .7, wear=.25, wear_col='3d4a60', grain=.4)
    add('steel', 'b9c3c9', .28, .85, wear=.4, grain=.5)
    add('chrome', 'dfe7ea', .14, .95, wear=.2, grain=.25)
    t = add('tire', '262930', .84, wear=.8, wear_col='7b7060', grain=.7, bump=.15, bump_scale=24)
    t.decal('tire_f', projector('tf', (FX + FW, FY, FR), Y, Z, .60, .60, .06), .55).decal('tire_r', projector('tr', (RX + RW, RY, RR), Y, Z, .97, .97, .08), .55)
    add('leather', '9a5328', .6, wear=.7, wear_col='d9a06a', grain=1.0)
    add('rope', 'd9ae6c', .85, wear=.3, grain=.8, bump=.3, bump_scale=70)
    add('wood', 'd8954a', .7, wear=.6, wear_col='f3cf95', grain=1.6, bump=.2, bump_scale=18).decal('sign', projector('sg', (.0, 1.60, 1.085), -X, Z, .60, .375, .5), .35)
    add('grass1', '6cc02b', .62, wear=0, grain=1.2, ao=.5); add('grass2', '9ad93c', .6, wear=0, grain=1.0, ao=.5); add('grass3', '3e8f2a', .65, wear=0, grain=1.2, ao=.5)
    add('petal', 'fffdf2', .5, wear=0, grain=.2, ao=.4)
    add('plate', 'fff0d2', .5, wear=.3).decal('plate', projector('p', (0, 1.52, .665), -X, Z, .34, .147, .4), .4)
    add('seat', 'ff5a3c', .62, wear=.6, wear_col='ffb394', grain=.7, bump=.1, bump_scale=40)
    add('belt', 'ffc23a', .7, wear=.4, grain=.5)
    add('tape', 'c3ccd2', .45, .2, wear=.5, grain=.8, bump=.2, bump_scale=30)
    add('foam', 'ffe9a8', .95, wear=0, grain=.8, bump=.4, bump_scale=50)
    badge = add('badge', '14233b', .4, wear=0, grain=.2); badge.decal('emblem', projector('b1', C + V((-.296, .275, 1.551)), X, Z, .125, .125, .1), .3); badge.decal('emblem', projector('b3', C + V((-.299, -.066, 1.148)), -X, V((0, -.5, .87)), .092, .092, .12), .3)
    dial = add('dial', '14233b', .35, wear=0, grain=.1)
    for i, x in enumerate((-.285, .165, .315)): dial.decal('gauge%d' % i, projector('g%d' % i, (x, -.372, 1.035), -X, Z, .124, .124, .1), .3)
    add('eye', 'fff8e6', .16, wear=0, grain=.1, ao=.4); add('iris', '6b3f1c', .2, wear=0, grain=.3, ao=.2); add('pupil', '0b0d14', .12, wear=0, grain=0, ao=0)
    add('skin', 'f3a878', .5, wear=.2, wear_col='ffd2b0', grain=.6); add('beard', 'fffaf0', .75, wear=.2, grain=.4); add('coat', '2f6fb5', .45, wear=.6, wear_col='cfe2f2', grain=.6); add('hat', 'e2352a', .4, wear=.6, wear_col='ffc0a8', grain=.6)
    add('soot', '1c1a1e', .85, wear=0); add('flop', 'ff5f8f', .7, wear=.4, wear_col='ffd0de', grain=.5); add('strap', 'ffe27a', .5, wear=.2)
    for q in list(P.values()): P[q.name[3:]] = q.finish()
    P['amber'] = glow('Mower | Lamps', 'ffbf3a', 1.6); P['red'] = glow('Mower | Tail lamps', 'ff1508', 1.1)
    return P


# ------------------------------------------------------------------ body field
def well(Q, wx, wy, wr, ww, lock, m=.03):
    """Everything a tyre can reach: full travel at every steering angle."""
    x, y, z = Q; x = np.abs(x) - F(wx); y = y - F(wy); d = None; dz = z - np.clip(z, F(wr - DN), F(wr + UP))
    for a in np.linspace(-lock, lock, 9) if lock else (0,):
        c, s = cos(radians(a)), sin(radians(a)); u, v = x * F(c) + y * F(s), y * F(c) - x * F(s)
        r = np.sqrt(v * v + dz * dz) - F(wr + m - .04); b = np.abs(u) - F(ww + m - .04); e = np.sqrt(np.maximum(r, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(r, b), 0) - F(.04); d = e if d is None else np.minimum(d, e)
    return d


def run(st, k=.08):
    """Rounded box section that changes along Y. Stations: y, half width, z low, z high, corner radius."""
    st = np.array(curve(st, 6)); ys = st[:, 0]

    def f(Q):
        x, y, z = Q; yy = np.broadcast_to(y, y.shape); hw, lo, hi, r = [np.interp(yy, ys, st[:, i]).astype(F) for i in (1, 2, 3, 4)]
        a = np.abs(x) - hw + r; b = np.abs(z - (lo + hi) / 2) - (hi - lo) / 2 + r; d = np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - r
        return smax(d, np.abs(y - F((ys[0] + ys[-1]) / 2)) - F((ys[-1] - ys[0]) / 2), F(k))
    w = st[:, 1].max(); f.box = (np.array((-w, ys[0], st[:, 2].min())), np.array((w, ys[-1], st[:, 3].max()))); return f


def fender(yc, zc, a, b, x0, x1, low, k=.10):
    def f(Q):
        x, y, z = Q; u, v = (y - F(yc)) / F(a), (z - F(zc)) / F(b); n = F(2.3); e = ((np.abs(u) ** n + np.abs(v) ** n) ** (1 / n) - 1) * F(min(a, b))
        d = smax(e, np.abs(np.abs(x) - F((x0 + x1) / 2)) - F((x1 - x0) / 2), F(k)); (y0, z0), (y1, z1) = low; return smax(d, F(z0) + (y - F(y0)) * F((z1 - z0) / (y1 - y0)) - z, F(.04))
    f.box = (np.array((-x1, yc - a, .3)), np.array((x1, yc + a, zc + b))); return f


def shell():
    w0, w1 = (lambda Q: well(Q, FX, FY, FR, FW, LOCK)), (lambda Q: well(Q, RX, RY, RR, RW, 0))
    slot = lambda Q: np.maximum(np.maximum(np.abs(np.abs(Q[0]) - F(.50)) - F(.17), np.abs(Q[1] - F(RY)) - F(.11)), np.abs(Q[2] - F(RR)) - F(.20)); slot.box = (np.array((-.7, RY - .12, .25)), np.array((.7, RY + .12, .72)))
    prims = [('+', run([(-1.37, .285, .50, .93, .13), (-1.27, .325, .46, 1.015, .16), (-1.0, .350, .46, 1.065, .17), (-.70, .365, .46, 1.085, .16), (-.54, .375, .46, 1.10, .13)], .07), 0),
             ('+', run([(-.60, .385, .46, 1.10, .11), (-.52, .420, .46, 1.130, .10), (-.385, .425, .46, 1.140, .07)], .04), .03),
             ('+', fender(FY, FR + .06, .44, .42, .30, .775, ((-1.4, .42), (-.4, .50)), .09), .07),
             ('+', rbox((0, -.04, .43), (.47, .44, .075), .04), .04),
             ('+', run([(.24, .43, .36, .64, .07), (.60, .46, .34, .735, .08), (1.34, .455, .38, .745, .09), (1.43, .43, .42, .72, .09)], .06), .04),
             ('+', fender(RY, RR + .05, .615, .565, .42, .925, ((.2, .56), (1.6, .62)), .10), .05),
             ('-', w0, .02), ('-', w1, .02), ('-', slot, .02),
             ('-', rbox((0, -.96, .40), (.285, .46, .112), .03), .02)]
    prims += [('-', rbox((s * .378, -.735 + .056 * i, .865), (.03, .0145, .080), .012, (.35, 0, 0)), .008) for s in (-1, 1) for i in range(3)]
    prims += [('-', rbox((0, -.555, 1.0), (.5, .006, .5), .003), .006)]                                             # where the hood opens
    ob = solid('shell', prims, 15000, P['body'], h=.0095, box=(np.array((-1.0, -1.44, .28)), np.array((1.0, 1.50, 1.20)))); me = ob.data; me.materials.append(P['dark'])
    n = len(me.polygons); ct = np.empty(n * 3, F); me.polygons.foreach_get('center', ct); ct = ct.reshape(-1, 3); Q = (ct[:, 0], ct[:, 1], ct[:, 2]); dark = np.minimum(np.minimum(w0(Q), w1(Q)), slot(Q)) < .006
    dark |= (ct[:, 2] < .40) & (np.abs(ct[:, 0]) < .47) | (ct[:, 2] < .515) & (np.abs(ct[:, 0]) < .315) & (ct[:, 1] < -.4) | (ct[:, 2] < .52) & (ct[:, 1] > -.40) & (ct[:, 1] < .30)
    down = np.empty(n * 3, F); me.polygons.foreach_get('normal', down); down = down.reshape(-1, 3)[:, 2]; dark |= (down < -.30) & (ct[:, 2] < .62) & (ct[:, 1] < -.38) & (np.abs(ct[:, 0]) < .52)      # the belly ends at the edge, not halfway up
    for s in (-1, 1):
        for i in range(3): dark |= rbox((s * .378, -.735 + .056 * i, .865), (.03, .0145, .080), .012, (.35, 0, 0))(Q) < .004
    me.polygons.foreach_set('material_index', dark.astype(np.int32)); return ob


def tree(ob):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons([v.co for v in ob.data.vertices], [p.vertices[:] for p in ob.data.polygons])


def blade(m, p, d, L, w, mt, bend=.5, rows=4):
    """One leaf of grass: starts at p towards d, leans over and ends in a point."""
    p, d = V(p), V(d).normalized(); side = d.cross(Z); side = (side if side.length > .05 else X).normalized(); out = V((d.x, d.y, 0)); out = out.normalized() if out.length > .02 else Y; q = p.copy(); R = []
    for i in range(rows):
        t = i / (rows - 1); e = (d * (1 - bend * t) + out * bend * t * .9 - Z * bend * max(0, t - .45) * 1.1).normalized(); n = side.cross(e); k = w * (1 - t) ** .75 * (1 if i else .7); R.append((q.copy(), side * k, n * k * .38)); q += e * L / (rows - 1)
    R[-1] = (R[-1][0], V((0, 0, 0)), V((0, 0, 0))); m.loft(R, mt, 4, False)


def tuft(m, c, r, count, L, w, seed, up=1., lean=.75):
    rnd = random.Random(seed); G = ('grass1', 'grass1', 'grass2', 'grass3')
    for i in range(count):
        a = tau * i * .618; k = sqrt((i + .5) / count); o = V((cos(a) * r[0] * k, sin(a) * r[1] * k, 0)); d = V((o.x / r[0] * lean, o.y / r[1] * lean, up)) + V((rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), 0)); blade(m, V(c) + o - Z * .03, d, L * rnd.uniform(.72, 1.15) * (1 - .15 * k), w * rnd.uniform(.8, 1.2), P[rnd.choice(G)], rnd.uniform(.35, .8))


def daisy(m, c, n, r):
    c, n = V(c), V(n).normalized(); u = n.orthogonal().normalized(); v = n.cross(u)
    for i in range(11):
        a = tau * i / 11; d = u * cos(a) + v * sin(a); s = n.cross(d); m.loft([(c + d * r * .22, s * r * .10, n * r * .05), (c + d * r * .55 + n * r * .03, s * r * .22, n * r * .06), (c + d * r * .86 + n * r * .06, s * r * .20, n * r * .05), (c + d * r * 1.02 + n * r * .03, s * r * .08, n * r * .03)], P['petal'], 8)
    m.ball(c + n * r * .06, (r * .30, r * .30, r * .17), P['yellow'], 14, 7, Matrix((u, v, n)).transposed())


def bowed(x, y, z, r, n=1): return [(x * cos(t), y, z + r * sin(t)) for t in np.linspace(0, pi, 9)]


def details(T):
    m = Mesh(); hit = lambda o, d: T.ray_cast(V(o), V(d).normalized())[0]; top = lambda x, y, o=0: hit((x, y, 4), (0, 0, -1)) + V((0, 0, o)); nose = lambda x, z, o=0: (hit((x, -4, z), (0, 1, 0)) or V((x, -1.36, z))) + V((0, -o, 0))
    # sleepy headlight eyes
    for s in (-1, 1):
        a = V((s * .16, -1, .10)).normalized(); side = a.cross(Z).normalized(); up = side.cross(a); p = V((s * .225, -1.315, .955)); R = Matrix((side, -a, up)).transposed(); r = .128
        m.lathe(p, a, [(-.10, .115), (-.03, .150), (.035, .162), (.060, .158), (.066, .140), (.04, .128)], P['coral'], 28)
        m.ball(p + a * .012, r, P['eye'], 24, 12, R)
        g = (a - up * .20 - side * s * .06).normalized(); e = p + a * .012; gs = g.cross(Z).normalized(); gu = gs.cross(g)
        for q, h_, mt in ((.066, .005, 'iris'), (.040, .011, 'pupil')):
            m.loft([(e + g * (r * cos(t) + h_) , gs * r * sin(t), gu * r * sin(t)) for t in [math.asin(q / r) * k for k in (1.06, 1, .66, .33)]] + [(e + g * (r + h_), gs * 0, gu * 0)], P[mt], 20, False)
        m.ball(e + g * (r + .008) + gu * .026 + gs * .018, .013, P['petal'], 8, 5)
        # heavy lid, a slice of a slightly bigger ball
        rows = []
        for i in range(9):
            t = radians(100 - 88 * i / 8)
            rows.append([e + (R @ V((sin(u_) * cos(t) , -cos(u_) * cos(t), sin(t)))) * (r + .017) for u_ in np.linspace(-pi * .62, pi * .62, 19)])
        m.sheet(rows, P['coral'], .012); m.tube([q_ + a * .002 for q_ in rows[-1]], .011, P['coral'], 6)
        # chrome lashes would be too much. One small brow bolt
        m.bolt(e + up * (r + .012) - a * .02, up, .012, P['steel'])
    # cream grille, a mouth that has seen enough lawns
    HW, HH, zc = .205, .078, .735; ring = [V((HW * math.copysign(abs(cos(t)) ** .45, cos(t)), 0, zc + HH * math.copysign(abs(sin(t)) ** .55, sin(t)) - .035 * (cos(t)) ** 2)) for t in [tau * i / 36 for i in range(36)]]
    ring = [V((q.x, nose(q.x, q.z).y - .012, q.z)) for q in ring]; m.tube(ring, .026, P['cream'], 9, closed=True); m.loft([(V((0, nose(0, zc).y - .004, zc - .012)), X * HW * .98, Z * HH * .98), (V((0, nose(0, zc).y - .012, zc - .012)), X * HW * .96, Z * HH * .96)], P['soot'], 24, True, .6)
    for x in np.linspace(-.145, .145, 6): zb = -.035 * (x / HW) ** 2; m.tube([V((x, nose(x, zc).y - .018, zc + zb + k * HH * .9)) for k in (-1, 0, 1)], (.0135, .020), P['cream'], 7, axis=X, k=.7)
    # bumper with two caged lamps
    for z, w, y in ((.605, .33, -1.44), (.475, .30, -1.47)): m.tube(curve([(-w - .015, -1.27, z), (-w, y + .05, z), (-w + .05, y, z), (0, y - .015, z), (w - .05, y, z), (w, y + .05, z), (w + .015, -1.27, z)], 4), .031, P['coral'], 10)
    for s in (-1, 1):
        m.tube([(s * .30, -1.445, .605), (s * .285, -1.465, .54), (s * .27, -1.47, .475)], .027, P['coral'], 9)
        for x, z, y in ((.10, .605, -1.455), (.10, .475, -1.485)): m.lathe((s * x - .02, y, z), X, [(0, .034), (.04, .034)], P['steel'], 12)
        c = V((s * .185, -1.505, .520)); a = V((s * .10, -1, 0)).normalized(); sd = a.cross(Z).normalized(); up = sd.cross(a)
        m.lathe(c, a, [(-.055, .03), (-.045, .062), (.0, .088), (.028, .092), (.036, .084)], P['chrome'], 22); m.lathe(c, a, [(.018, .082), (.050, .062), (.066, .030), (.069, 0)], P['amber'], 18)
        for w in (sd, up): m.tube([c + a * (.034 + .052 * sin(t)) + w * .088 * cos(t) for t in np.linspace(0, pi, 9)], .0075, P['chrome'], 5)
        m.tube([c + a * .034 + sd * .088 * cos(t) + up * .088 * sin(t) for t in [tau * i / 20 for i in range(20)]], .009, P['chrome'], 6, closed=True)
        # frame rails under the hood
        m.tube([(s * .20, -1.32, .482), (s * .20, -.45, .482)], .028, P['navy'], 8)
        # bright side steps with rubber ribs
        m.box((s * .535, -.05, .500), (.062, .37, .034), P['coral'], .018)
        for i in range(8): m.box((s * .535, -.35 + i * .085, .536), (.046, .014, .006), P['dark'], .004)
        # navy pads with four bolts, where weapons stand
        h = top(s * .735, .82, .012); n = (T.ray_cast(V((s * .735, .82, 4)), -Z)[1]); 
        m.box((s * .735, .82, h.z), (.135, .155, .012), P['navy'], .010)
        for i in (-1, 1):
            for j in (-1, 1): m.bolt((s * .735 + i * .108, .82 + j * .128, h.z + .012), Z, .014, P['steel'])
        # rolled edges of the fenders: walk outwards from the hub until the sheet metal starts
        def lip(yc, zc, r0, least, a0, a1, n, rt):
            q = []
            for i in range(n):
                t = radians(a0 + (a1 - a0) * i / (n - 1)); d = V((0, sin(t), cos(t)))
                for k in range(80):
                    p = hit(V((s * 1.5, yc, zc)) + d * (r0 + k * .003), (-s, 0, 0))
                    if p and abs(p.x) > least: q.append(p + V((-s * .004, 0, 0)) + d * .004); break
            q = [q[0]] + [(a + b * 2 + c) / 4 for a, b, c in zip(q, q[1:], q[2:])] + [q[-1]]; m.tube(q, rt, P['cream'], 7)
        lip(RY, RR, RR + .02, .86, -76, 70, 37, .019); lip(FY, FR, FR + .02, .70, -64, 60, 25, .015)
        # tail lamps on the back corners
        c = V((s * .335, 1.415, .635)); a = V((s * .22, 1, .05)).normalized(); m.lathe(c, a, [(-.04, .07), (.02, .084), (.040, .084), (.046, .070)], P['cream'], 20); m.lathe(c, a, [(.03, .070), (.062, .055), (.078, .028), (.081, 0)], P['red'], 18)
        # stays for the bumper
        m.tube([(s * .30, 1.36, .47), (s * .30, 1.53, .465)], .022, P['navy'], 7)
    m.tube(curve([(-.50, 1.40, .50), (-.47, 1.50, .475), (-.36, 1.555, .465), (0, 1.575, .465), (.36, 1.555, .465), (.47, 1.50, .475), (.50, 1.40, .50)], 5), .036, P['chrome'], 12)
    for s in (-1, 1): m.ball((s * .50, 1.40, .50), .040, P['chrome'], 10, 6); m.lathe((s * .22 - .02, 1.568, .465), X, [(0, .044), (.04, .044)], P['steel'], 14)
    m.box((0, 1.495, .665), (.175, .010, .078), P['plate'], .008); m.box((0, 1.46, .665), (.10, .035, .03), P['navy'], .01)
    m.box((0, 1.48, .40), (.06, .10, .025), P['navy'], .012); m.lathe((0, 1.545, .42), Z, [(0, .016), (.03, .016), (.042, .030), (.065, .034), (.085, .026), (.094, 0)], P['chrome'], 14)                 # hitch
    # hood: chrome filler cap, pins and hinges
    for s in (-1, 1): h = top(s * .30, -1.12); m.lathe(h, V((s * .35, 0, 1)), [(-.01, .026), (.010, .026), (.012, .011), (.034, .010)], P['steel'], 10)
    h = top(0, -1.27); m.lathe(h, V((0, -.45, 1)), [(-.02, .040), (.008, .040), (.02, .030), (.022, 0)], P['chrome'], 16)
    # floor mat, pedals and the box under the seat
    m.box((0, -.04, .513), (.40, .33, .010), P['dark'], .008)
    for i in range(7): m.box((0, -.32 + i * .05, .5255), (.37, .010, .004), P['navy'], .003)
    m.box((0, .13, .530), (.235, .22, .030), P['navy'], .014)
    # lever with a coral ball
    b = V((.355, .02, .515)); m.box(b + Z * .035, (.050, .085, .045), P['dark'], .02); m.tube([b + Z * .07, b + V((.012, -.03, .24)), b + V((.026, -.075, .40))], .0135, P['steel'], 8); m.tube([b + V((.004, -.008, .12)), b + V((.010, -.028, .23))], .021, P['chrome'], 10); m.ball(b + V((.030, -.088, .435)), .042, P['coral'], 14, 8)
    m.box(b + Z * .083, (.014, .06, .004), P['soot'], .003)
    # dash
    m.box((0, -.388, 1.02), (.392, .012, .098), P['navy'], .010)
    for x in (-.285, .165, .315): c = V((x, -.380, 1.035)); m.lathe(c, Y, [(0, .068), (.012, .070), (.018, .063), (.010, .058)], P['chrome'], 22, False); m.lathe(c, Y, [(0, .060), (.008, .060)], P['dial'], 22)
    for x, k in ((-.165, 'coral'), (-.115, 'yellow'), (.075, 'coral')): m.lathe((x, -.378, 1.085 if k == 'yellow' else 1.04), Y, [(0, .017), (.015, .017), (.022, .010)], P[k], 12)
    m.tube([(x, -.40, 1.146) for x in (-.39, 0, .39)], .017, P['dark'], 8)
    return m.build('details')


def frame():
    """Roll frame, all of it clear of every driver. A navy plate on top."""
    m = Mesh()
    def bar(pts, r, mt, fil, n=11):
        pts = [V(p) for p in pts]; q = [pts[0]]
        for a, b, c in zip(pts, pts[1:], pts[2:]):
            u, w = a - b, c - b; f = min(fil, u.length * .48, w.length * .48); s0, e0 = b + u.normalized() * f, b + w.normalized() * f; q += [s0 * (1 - t) ** 2 + b * 2 * t * (1 - t) + e0 * t * t for t in (0, .25, .5, .75, 1)]
        m.tube(q + [pts[-1]], r, mt, n); return q
    r = .036; zt = 2.03
    for s in (-1, 1):
        bar([(s * .455, -.44, .62), (s * .452, -.43, 1.10), (s * .405, -.30, zt), (s * .405, .48, zt), (s * .440, .575, .70)], r, P['cream'], .13)
        for a, b, c in (((s * .4235, -.352, zt - .275), (s * .405, -.30, zt), (s * .405, -.09, zt)), ((s * .405, .28, zt), (s * .405, .48, zt), (s * .411, .497, zt - .24))): bar([a, b, c], r + .012, P['coral'], .135, 12)
        for p, d in (((s * .4235, -.352, zt - .275), (s * .047, -.13, -.93)), ((s * .405, -.09, zt), (0, 1, 0)), ((s * .405, .28, zt), (0, -1, 0)), ((s * .411, .497, zt - .24), (s * .035, .095, -1.33))): m.lathe(p, d, [(-.012, r), (-.010, r + .019), (.018, r + .019), (.020, r)], P['coral'], 14, closed=True)
        m.lathe((s * .452, -.43, 1.10), V((s * .047, -.13, -.93)), [(-.04, r), (-.035, r + .012), (.035, r + .012), (.04, r)], P['navy'], 14, closed=True)
        m.lathe((s * .4395, .572, .74), Z, [(-.06, r + .016), (.02, r + .016), (.035, r + .004)], P['navy'], 14)
    for y in (-.235, .415): m.tube([(-.405, y, zt), (.405, y, zt)], .030, P['cream'], 10)
    m.tube([(-.432, .555, .985), (.432, .555, .985)], .026, P['navy'], 9)
    m.box((0, .09, zt + .036), (.30, .345, .014), P['navy'], .012)
    for i in (-1, 1):
        for j in (-1, 1): m.bolt((i * .262, .09 + j * .305, zt + .050), Z, .017, P['steel'])
    return m.build('frame')


def cockpit():
    """The driver's seat, belts and steering wheel come from the buggy, untouched, so every driver's hands and pose fit. The empty seat and the wide dash stay behind."""
    with bpy.data.libraries.load(HERO) as (a, b): b.objects = ['Flight deck']
    ob = b.objects[0]; bpy.context.scene.collection.objects.link(ob); ob.data.transform(ob.matrix_world); ob.matrix_world = Matrix.Identity(4)
    MAP = {'03': 'navy', '13': 'seat', '12': 'cream', '05': 'navy', '07': 'soot', '14': 'belt', '04': 'steel', '10': 'coral', '20': 'badge', '21': 'dial', '06': 'chrome', '08': 'yellow'}
    bm = bmesh.new(); bm.from_mesh(ob.data); seen = set(); gone = []
    for v in bm.verts:
        if v in seen: continue
        st = [v]; seen.add(v); isl = []
        while st:
            q = st.pop(); isl.append(q)
            for e in q.link_edges:
                w = e.other_vert(q)
                if w not in seen: seen.add(w); st.append(w)
        hi = [max(q.co[i] for q in isl) for i in range(3)]; lo = [min(q.co[i] for q in isl) for i in range(3)]
        if hi[0] > .005 or lo[0] < -.59 or hi[1] < -.285 or (hi[2] < .98 and lo[1] < -.13 and hi[0] > -.012 and lo[0] > -.05): gone += isl          # other seat, dash, dials, tunnel
    bmesh.ops.delete(bm, geom=gone, context='VERTS'); bm.to_mesh(ob.data); bm.free(); me = ob.data; ks = [q.name[:2] for q in me.materials]; idx = [p.material_index for p in me.polygons]
    ring = [p.index for p in me.polygons if ks[p.material_index] == '13' and p.center.y < .035 and p.center.z > .93 and p.center.z < 1.33 and p.center.y < -.0 + .035 and abs(p.center.x + .295) < .23 and p.center.z > .94 + (-p.center.y - .03) * .0]
    me.materials.clear(); names = sorted(set(MAP.values()) | {'dark'})
    for k in names: me.materials.append(P[k])
    me.polygons.foreach_set('material_index', [names.index(MAP[ks[i]]) for i in idx]); comps = {}
    for i in ring: me.polygons[i].material_index = names.index('dark')                                      # a black steering wheel
    ob.data.transform(Matrix.Translation(C)); ob.name = 'deck'; m = Mesh()
    # the seat has a tear, a cross of tape and a second tear nobody bothered to tape
    for a in (-38, 38): m.box((.0, .478, 1.12), (.016, .004, .13), P['tape'], .003, (.14, radians(a), 0))
    for x, y, z, r in ((.212, .06, .815, .032), (.236, .00, .80, .026), (.20, -.06, .80, .024), (.225, .11, .80, .022)): m.ball((x, y, z), (r, r * 1.1, r * .8), P['foam'], 8, 5)
    return join('Cockpit', [ob, frame(), m.build('tears')])


def gnome():
    """The exhaust: a gnome in a pierced barrel, looking back at whoever drives. The smoke comes out of his hat. Built at its own foot."""
    m = Mesh(); r = .074
    m.lathe((0, 0, 0), Z, [(-.03, .098), (.012, .096), (.020, .080)], P['navy'], 20); m.lathe((0, 0, 0), Z, [(.01, r), (.225, r)], P['chrome'], 24)
    for z in (.028, .215): m.lathe((0, 0, z), Z, [(-.012, r), (-.010, r + .012), (.010, r + .012), (.012, r)], P['steel'], 22, closed=True)
    for k, z in enumerate((.065, .100, .135, .170)):
        for i in range(10): a = tau * (i + .5 * (k % 2)) / 10; o = V((cos(a), sin(a), 0)); m.lathe(o * (r - .006) + Z * z, o, [(0, .0125), (.0075, .0125)], P['soot'], 8)
    # body, belt, arms folded on the rim
    m.lathe((0, 0, .20), Z, [(0, .062), (.03, .070), (.07, .066), (.11, .046), (.125, .02)], P['coat'], 18)
    for s in (-1, 1): m.tube(curve([(s * .058, .0, .295), (s * .088, .030, .262), (s * .062, .072, .243), (s * .022, .084, .243)], 4), .0205, P['coat'], 8); m.ball((s * .018, .087, .243), (.024, .020, .018), P['skin'], 9, 6)
    h = V((0, .004, .372)); m.ball(h, (.060, .056, .060), P['skin'], 16, 9)
    # beard over the arms, moustache above clear skin, big nose, unimpressed eyes
    rows = [(V((0, .040, .352)), X * .056, Y * .026), (V((0, .062, .322)), X * .056, Y * .028), (V((0, .080, .288)), X * .040, Y * .024), (V((0, .092, .258)), X * .020, Y * .014), (V((0, .096, .240)), X * .004, Y * .004)]; m.loft(rows, P['beard'], 14)
    for s in (-1, 1):
        m.tube([(s * .004, .062, .349), (s * .026, .066, .352), (s * .050, .056, .343), (s * .066, .044, .352)], [.011, .0145, .011, .004], P['beard'], 8)
        m.ball((s * .023, .050, .391), (.0135, .011, .0150), P['eye'], 10, 6); m.ball((s * .021, .0600, .389), (.0062, .004, .0070), P['pupil'], 8, 5); m.box((s * .024, .0575, .403), (.017, .0085, .0050), P['skin'], .003, (0, s * .12, 0))
        m.tube([(s * .009, .058, .416), (s * .024, .060, .420), (s * .040, .052, .414)], [.004, .0062, .003], P['beard'], 6); m.ball((s * .060, .004, .372), (.012, .016, .020), P['skin'], 8, 5)
    m.ball((0, .068, .371), (.0165, .0175, .0155), P['coral'], 10, 6)
    # hat with a pipe for a tip
    m.lathe((0, 0, .408), V((0, -.10, 1)), [(-.004, .060), (.004, .076), (.018, .072), (.050, .056), (.095, .036), (.130, .025)], P['hat'], 20); t = V((0, -.0130, .535)); d = V((0, -.10, 1)).normalized()
    m.lathe(t, d, [(-.012, .029), (.004, .030), (.010, .026)], P['yellow'], 14); m.tube([t, t + d * .035, t + V((0, .012, .072)), t + V((0, .042, .100))], .0195, P['chrome'], 12, cap=False); e = t + V((0, .042, .100)); f = V((0, .73, .68)).normalized(); m.lathe(e, f, [(-.03, .0195), (0, .0265), (.006, .0235), (-.03, .014)], P['chrome'], 14, False); m.lathe(e, f, [(-.02, .017), (-.018, 0)], P['soot'], 12)
    return m.build('Gnome')


def swell(p):
    """Where a point of the bag goes when the bag is full: fatter, higher and further back. The front stays off the seat, the sides stay above the fenders."""
    x, y, z = p; h = (z - BAG.z) / .66; k = min(max(h, 0), 1); b = sin(pi * min(max(h * .92, 0), 1)) if h < 1.08 else sin(pi * .99); up = k * k * (3 - 2 * k)
    return V((x * (1 + .115 * b + .10 * up), y + max(0, y - .66) * (.235 * b + .10 * up) , z + .135 * up))


def bag():
    """Striped sack with the lawn of the last customer in it. Modelled as it hangs with a little grass in it, swell() makes the full one."""
    m = Mesh(); n = 64; prof = [(.735, .30, .29, 1.02), (.745, .385, .365, 1.02), (.80, .425, .405, 1.03), (.90, .445, .420, 1.035), (1.00, .470, .428, 1.04), (1.10, .515, .430, 1.045), (1.20, .525, .422, 1.045), (1.28, .490, .395, 1.045), (1.34, .430, .355, 1.045), (1.375, .385, .325, 1.045), (1.40, .375, .318, 1.045), (1.43, .405, .345, 1.05), (1.455, .425, .362, 1.05)]; prof = curve(prof[:-3], 2) + prof[-2:]
    pw = lambda a, e: math.copysign(abs(a) ** e, a); ring = []
    def at(j, i, o=0.):
        z, a, b, yc = prof[i]; t = tau * (j + .5) / n; f = (j % 4) - 1.5; full = min(1, max(0, (z - .75) / .2)) * (1 if z < 1.36 else 1.6); w = .013 * full * (1 if abs(f) < 1 else -.7); return V(((a + w + o) * pw(cos(t), .82), yc + (b + w + o) * pw(sin(t), .82), z))
    base = len(m.v)
    for i in range(len(prof)): m.v += [at(j, i) for j in range(n)]
    for i in range(len(prof) - 1):
        for j in range(n): q = (j + 1) % n; m.face([base + i * n + j, base + i * n + q, base + (i + 1) * n + q, base + (i + 1) * n + j], P['green' if (j // 4) % 2 else 'cloth'])
    k = len(m.v); m.v += [at(j, len(prof) - 1, -.022) - Z * .003 for j in range(n)] + [at(j, len(prof) - 3, -.03) for j in range(n)]; L = base + (len(prof) - 1) * n
    for j in range(n):
        q = (j + 1) % n; c = P['green' if (j // 4) % 2 else 'cloth']; m.face([L + j, L + q, k + q, k + j], c); m.face([k + j, k + q, k + n + q, k + n + j], c)
    m.face([base + j for j in range(n)][::-1], P['cloth'], True)
    m.loft([(V((0, 1.045, 1.36)), X * .36, Y * .30), (V((0, 1.045, 1.415)), X * .30, Y * .25), (V((0, 1.045, 1.44)), X * .12, Y * .10), (V((0, 1.045, 1.445)), X * 0, Y * 0)], P['grass3'], 20, True)
    tuft(m, (0, 1.045, 1.41), (.36, .30), 118, .285, .021, 5, 1.0, .85)
    daisy(m, (.13, 1.24, 1.625), (.20, .85, .75), .098); m.tube([(.12, 1.20, 1.40), (.135, 1.215, 1.52), (.13, 1.228, 1.61)], .010, P['grass3'], 6)
    # drawstring
    q = [(0.397 * pw(cos(t), .82), 1.045 + .338 * pw(sin(t), .82), 1.390 + .010 * sin(t * 6)) for t in [tau * i / 40 for i in range(40)]]; m.tube(q, .0165, P['rope'], 7, closed=True)
    # two belts over the shoulders, down the back corners
    from mathutils.bvhtree import BVHTree
    T = BVHTree.FromPolygons([V(v) for v in m.v[:base + len(prof) * n]], [f for f in m.f if max(f) < base + len(prof) * n]); 
    for s in (-1, 1):
        d = V((s * .80, .60, 0)).normalized(); w = V((-d.y, d.x, 0)); L_ = []
        for z in (.80, .88, .96, 1.04, 1.12, 1.19, 1.25, 1.30, 1.34, 1.372):
            row = []
            for u in (-.036, 0, .036): h, nn, _, _ = T.ray_cast(V((0, 1.045, z)) + d * 2 + w * u, -d); row.append(h + d * .016)
            L_.append(row)
        m.sheet(L_, P['leather'], .014) if s < 0 else m.sheet([r_[::-1] for r_ in L_], P['leather'], .014)
        c = L_[4][1] + d * .010; m.tube([c + w * x + Z * z for x, z in ((-.048, -.040), (.048, -.040), (.048, .040), (-.048, .040))], .0085, P['chrome'], 6, closed=True); m.tube([c - Z * .036 + d * .006, c + Z * .036 + d * .010], .006, P['chrome'], 6)
        for i in (1, 2, 6, 7): m.bolt(L_[i][1] + d * .002, d, .009, P['yellow'])
    # KEEP OFF THE GRASS, three planks on a rope
    y0 = 1.545; cz = 1.085; tl = radians(-7); R = Matrix.Rotation(tl, 3, 'X')
    for i, (dx, tw) in enumerate(((.008, .010), (-.008, -.012), (.004, .006))): m.box(V((dx, y0, cz)) + R @ V((0, 0, (1 - i) * .125)), (.300, .013, .0595), P['wood'], .008, R @ Matrix.Rotation(tw, 3, 'Y'))
    for s in (-1, 1): m.box(V((s * .215, y0 - .022, cz)), (.022, .010, .17), P['wood'], .005, R)
    for s in (-1, 1):
        for k in (1, -1): m.bolt(V((s * .215, y0 + .012, cz)) + R @ V((0, 0, k * .125)), Y, .011, P['steel'])
        p = V((s * .262, y0 + .014, cz)) + R @ V((0, 0, .150)); m.tube(curve([p - Z * .012, p + V((0, .014, .03)), p + V((-s * .018, -.03, .12)), V((s * .19, 1.375, 1.395))], 4), .0125, P['rope'], 7); m.ball(p + V((0, .008, 0)), .023, P['rope'], 9, 6); m.ball((s * .19, 1.385, 1.395), .024, P['rope'], 9, 6)
    return m.build('GrassBag')


def deck():
    """Blade deck: yellow, scratched and open on both sides, so the blades and the flip-flop show. The chute is on the right (-X)."""
    def twin(c, h, r, R=None): return rbox(c, h, r, R)
    zb = .172; notch = lambda Q: np.maximum(np.sqrt((Q[0] - F(.865)) ** 2 + (Q[1] - F(-.14)) ** 2) - F(.215), -(Q[2] - F(0))); notch.box = (np.array((.6, -.32, .1)), np.array((1, .05, .5)))
    prims = [('+', rbox((0, -.14, .243), (.815, .420, .072), .05), 0), ('+', cyl((0, -.14, .30), 2, .40, .045, .03), .04), ('+', rbox((-.84, -.12, .252), (.10, .205, .066), .035), .04),
             ('-', rbox((0, -.14, .17), (.785, .390, .115), .04), .01), ('-', rbox((-.87, -.12, .215), (.13, .172, .072), .03), .01), ('-', notch, .02), ('-', rbox((0, -.60, .165), (.63, .16, .062), .02), .02), ('-', rbox((0, .32, .165), (.63, .16, .062), .02), .02)]
    ob = solid('dk', prims, 4200, P['yellow'], h=.0085, box=(np.array((-1.0, -.62, .10)), np.array((.90, .34, .40)))); me = ob.data; me.materials.append(P['dark']); nor = [p.normal.z for p in me.polygons]
    me.polygons.foreach_set('material_index', [int(q < -.5 and p.center.z > .25) for q, p in zip(nor, me.polygons)])
    m = Mesh()
    for x, y in ((.755, -.50), (.755, .22), (-.755, -.50), (-.755, .22), (.10, -.52), (-.10, .24)): m.bolt((x, y, .318), Z, .017, P['steel'])
    for y in (-.29, .05): m.bolt((-.90, y, .318), Z, .013, P['steel'])
    for i in range(14): t = radians(105) + radians(150) * i / 13; q = V((.865 + .228 * cos(t), -.14 + .228 * sin(t), .3165)); m.ball(q, .010, P['navy'], 6, 4)
    for s in (-1, 1):
        for y in (-.44, .17): m.tube([(s * .33, y, .30), (s * .33, y, .42)], .016, P['steel'], 7)
    rnd = random.Random(2)
    for i in range(26): blade(m, (-.86 + rnd.uniform(-.03, .02), -.12 + rnd.uniform(-.15, .15), .150 + rnd.uniform(-.008, .012)), (-1, rnd.uniform(-.6, .6), rnd.uniform(-.06, .10)), rnd.uniform(.12, .21), .012, P[rnd.choice(('grass1', 'grass2', 'grass3'))], .25)
    return join('Deck', [ob, m.build('dkd')])


def flap():
    """Rubber flap over the chute, hinged along its top edge. Built at the hinge."""
    m = Mesh(); m.tube([(0, -.185, 0), (0, .185, 0)], .013, P['steel'], 8); m.sheet([[(-.012 - .030 * k, y, -.004 - .128 * k) for y in (-.175, -.09, 0, .09, .175)] for k in (0, .33, .66, 1)], P['coral'], .016)
    for y in (-.13, 0, .13): m.box((-.020, y, -.022), (.008, .022, .024), P['navy'], .004); m.bolt((-.032, y, -.024), -X, .009, P['steel'])
    return m.build('ChuteFlap')


def flipflop(m, c, u, n, L):
    """Sole centred on c, toes along u, up along n."""
    c, u, n = V(c), V(u).normalized(), V(n).normalized(); s = n.cross(u); pts = []
    for i in range(24): t = tau * i / 24; v = cos(t); pts.append((v * L / 2, sin(t) * L * (.19 + .035 * v)))
    for h0, h1, mt in ((0, .016, 'flop'), (.016, .026, 'petal')):
        k = len(m.v)
        for h in (h0, h1): m.v += [c + u * a + s * b + n * h for a, b in pts]
        N_ = len(pts)
        for i in range(N_): q = (i + 1) % N_; m.face([k + i, k + q, k + N_ + q, k + N_ + i], P[mt])
        m.face([k + i for i in range(N_)][::-1], P[mt], True); m.face([k + N_ + i for i in range(N_)], P[mt], True)
    toe = c + u * L * .27 + n * .026
    for w in (-1, 1): m.tube(curve([toe, toe - u * .015 + s * w * .016 + n * .024, c - u * L * .04 + s * w * L * .15 + n * .034, c - u * L * .14 + s * w * L * .185 + n * .016], 4), .0085, P['strap'], 6)


def blades():
    """Two blades, a chrome hub, and somebody's flip-flop. Built at its own axis, spins about Z."""
    m = Mesh(); m.lathe((0, 0, 0), Z, [(-.022, .05), (-.010, .085), (.015, .085), (.03, .05), (.10, .045)], P['steel'], 18); m.bolt((0, 0, -.024), -Z, .032, P['chrome'])
    for a in (0, pi):
        d = V((cos(a), sin(a), 0)); w = V((-d.y, d.x, 0)); rows = []
        for r, h, z in ((.03, .050, 0), (.30, .050, 0), (.46, .056, 0), (.60, .060, .010), (.655, .040, .022)): rows.append([d * r - w * h + Z * (z + .030 * (r > .4)), d * r - w * h * .4 + Z * (z + .006), d * r + w * h * .5 + Z * z, d * r + w * h * (1.0 if r < .62 else .7) - Z * .002 + Z * z])
        m.sheet(rows, P['steel'], .010)
        for r in (.12, .20): m.bolt(d * r + Z * .002, Z, .012, P['chrome'])
    # stuck on the tip, bent by the last corner
    flipflop(m, (.565, .028, .012), (.94, .30, .10), (-.12, .12, 1), .245); rnd = random.Random(8)
    for i in range(9): blade(m, (-.52 + rnd.uniform(-.1, .1), rnd.uniform(-.04, .04), .01), (rnd.uniform(-1, .2), rnd.uniform(-1, 1), .25), .10, .009, P[rnd.choice(('grass1', 'grass2'))], .3)
    return m.build('Blades')


# ------------------------------------------------------------------ running gear, each built at its own origin
def wheel(name, r, w, lugs, hub):
    """Left-hand wheel, outside is +X, centred on its hub. Chunky paddles, coral ring, cream dish."""
    m = Mesh(); T_ = P['tire']; k = r / .48
    m.lathe((0, 0, 0), X, [(-w * .80, r * .60), (-w * .95, r * .68), (-w, r * .78), (-w * .94, r * .87), (-w * .72, r * .915), (0, r * .925), (w * .72, r * .915), (w * .94, r * .87), (w, r * .78), (w * .95, r * .68), (w * .80, r * .60)], T_, 36, False)
    def paddle(a0, sx):
        rows = []
        for x, dr, da, hw, hh in ((.02, 0, 0, .075, .085), (.45, -.002, .12, .080, .085), (.80, -.030, .22, .086, .080), (.98, -.115, .26, .080, .060), (1.03, -.215, .28, .062, .025)):
            a = a0 + da; o = V((0, sin(a), cos(a))); tn = V((0, cos(a), -sin(a))); q = max(0, (x - .75) / .28); up = (o * (1 - q) + X * sx * q).normalized(); rows.append((X * sx * (x * w - q * .020 * k) + o * (r * (1 + dr) - hh * r * (1 - q)), tn * hw * r, up * hh * r))
        m.loft(rows, T_, 6, True, .62)
    for i in range(lugs): paddle(tau * i / lugs, 1); paddle(tau * (i + .5) / lugs, -1)
    m.lathe((0, 0, 0), X, [(-w * .80, r * .61), (-w * .86, r * .57), (-w * .70, r * .53), (w * .1, r * .50), (w * .80, r * .54), (w * .86, r * .60)], P['navy'], 30, False)
    m.lathe((0, 0, 0), X, [(w * .72, r * .52), (w * .90, r * .53), (w * 1.0, r * .57), (w * .98, r * .625), (w * .84, r * .63)], P['coral'], 32, False)
    m.lathe((0, 0, 0), X, [(w * .30, r * .52), (w * .52, r * .46), (w * .62, r * .30), (w * .50, r * .20), (w * .30, 0)], P['cream'], 28)
    for i in range(6): a = tau * i / 6; m.lathe((w * .55, sin(a) * r * .385, cos(a) * r * .385), X, [(-.01, r * .060), (.012 * k, r * .058), (.004, r * .042)], P['steel'], 10, False); m.lathe((w * .56, sin(a) * r * .385, cos(a) * r * .385), X, [(-.002, r * .044), (0, 0)], P['soot'], 10)
    m.lathe((0, 0, 0), X, [(w * .35, r * .175), (w * .86, r * .165), (w * .96, r * .13)], P['coral'], 18); m.ball((w * .95, 0, 0), (w * .22, r * .115, r * .115), P['yellow'], 14, 7)
    for i in range(5): a = tau * (i + .5) / 5; m.bolt((w * .57, sin(a) * r * .245, cos(a) * r * .245), X, .022 * r / .48 * hub, P['chrome'])
    return m.build(name)


def caliper(name, r, w, front):
    """Steers and rides with the wheel but does not spin."""
    m = Mesh(); m.lathe((0, 0, 0), X, [(-w * 1.02, r * .17), (-w * .6, r * .24), (w * .2, r * .22), (w * .3, r * .15)], P['navy'], 16); m.lathe((0, 0, 0), X, [(-w * .60, r * .44), (-w * .58, r * .455), (-w * .46, r * .455), (-w * .44, r * .44)], P['steel'], 24); m.box((-w * .52, r * .36, r * .10), (w * .24, r * .09, r * .15), P['coral'], .012, (-.3, 0, 0))
    if front: m.lathe((-w * 1.02 - .022, 0, 0), Z, [(-.062, .024), (.062, .024)], P['navy'], 12); [m.lathe((-w * 1.02 - .022, 0, s * .062), Z * s, [(0, .030), (.010, .030), (.016, .018)], P['yellow'], 12) for s in (-1, 1)]
    return m.build(name)


def axle_f():
    """Beam that rocks about its middle."""
    m = Mesh(); m.tube([(-.485, 0, 0), (-.40, 0, .006), (0, 0, .016), (.40, 0, .006), (.485, 0, 0)], (.030, .034), P['navy'], 10, axis=Y, k=.75); m.lathe((0, -.075, .016), Y, [(0, .034), (.01, .046), (.14, .046), (.15, .034)], P['yellow'], 16)
    m.tube([(-.375, .062, -.020), (.375, .062, -.020)], .013, P['steel'], 7)
    for s in (-1, 1): m.box((s * .372, .030, -.018), (.016, .040, .011), P['coral'], .005); m.lathe((s * .372, .062, -.034), Z, [(0, .019), (.030, .019)], P['coral'], 10)
    return m.build('Axle_F')


def axle_r():
    """Two stubs with a flange. The middle would only be seen by an ant."""
    m = Mesh()
    for s in (-1, 1): m.lathe((s * .36, 0, 0), X * s, [(0, 0), (0, .052), (.12, .052), (.13, .078), (.165, .078), (.172, .06)], P['navy'], 16); [m.bolt((s * .532, sin(tau * i / 6) * .064, cos(tau * i / 6) * .064), X * s, .010, P['steel']) for i in range(6)]
    return m.build('Axle_R')


def parts():
    paints(); sh = shell(); d = details(tree(sh)); body = join('Body', [sh, d])
    A = dict(Body=body, Cockpit=cockpit(), GrassBag=bag(), Gnome=gnome(), Deck=deck(), ChuteFlap=flap())
    R = dict(WheelF=wheel('WheelF', FR, FW, 11, 1), WheelR=wheel('WheelR', RR, RW, 13, 1), CaliperF=caliper('CaliperF', FR, FW, 1), CaliperR=caliper('CaliperR', RR, RW, 0), Axle_F=axle_f(), Axle_R=axle_r(), Blades=blades())
    for o in [*A.values(), *R.values()]: print('RESULT', o.name, tri_count(o))
    return A, R
