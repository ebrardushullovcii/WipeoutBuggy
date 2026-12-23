"""JUST FAMOUS, the stretch limo. Forward is -Y, metres, origin on the ground between the axles, at normal ride height.
Builds every part once, where it belongs. package.py bakes the paint, place.py puts the copies in place."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from kit import *

C = V((0, -.80, 0))                      # the buggy's cockpit, moved forward. Nothing else about it changes
AY = 2.15                                # both axles
WX, WR, WW = .95, .48, .17               # wheels: centre x, radius, half width
UP, DN, LOCK = .15, .20, 30              # travel from normal ride height, steering in degrees
AXLE = {'F': (-1, WX, WR, WW, LOCK), 'R': (1, WX, WR, WW, 0)}
SPX, SPY = (.42, .40), .12               # spring eyes: x at the top and bottom, distance from the axle towards the middle of the car
SPT, SPB = .93, WR + .02
LINK_A, LINK_B = V((.34, AY - .90, .43)), V((.44, AY - .08, WR - .10))
SHAFT_A, SHAFT_B = V((0, AY - .90, .47)), V((0, AY - .34, WR + .01))
ROLL, ROLL_R, ROLL_W = V((0, -3.125, .45)), .162, .90          # the rolled-up carpet: axis, radius, half width
TUB, TUB_R, WATER = V((0, 2.04, 1.0)), .66, 1.355              # hot tub: foot, radius, height of the water
FLAG = V((1.0, -2.62, 1.19)); POT = V((.50, 2.80, 1.02)); STEM = POT + V((0, 0, .27)); BUCKET = V((-.52, 2.80, 1.02))
LAMP = V((.80, -3.045, .905)); AERIAL = V((-.60, 1.36, 1.02))
P = {}; HERO = os.path.join(ART, 'hero-buggy', 'buggy.blend')


def paints():
    def add(k, *a, **q): P[k] = Paint('SL ' + k, *a, **q); return P[k]
    b = add('body', 'f6ebe4', .20, wear=.22, grain=.45, wear_col='d9a441', shade=(.34, 1.25, 'c99bc6', .62))
    for s, r in ((1, Y), (-1, -Y)):
        b.decal('side', projector('side%d' % s, (s * .76, .01, .70), r, Z, 2.30, .305, .30), .5)
        b.decal('film', projector('film%d' % s, (s * .68, WIN[2][0], 1.395), r, Z, .36, .30, .30), .5)
    b.decal('hood', projector('hood', (0, -2.06, 1.15), X, Y, .74, .74, .5), .6)
    add('gap', '3b2f45', .6, wear=0, grain=.1, ao=0)
    add('sticker', 'ffc22e', .4, wear=0).decal('sticker', projector('st', (-.885, 3.14, .645), -X, Z, .34, .146, .5), .2)
    add('gold', 'f2b02c', .20, .92, wear=.15, wear_col='ffe7a0', grain=.35)
    add('red', 'd01c2c', .92, wear=.12, wear_col='ff6a5a', grain=.5, bump=.25, bump_scale=70)
    add('velvet', 'b3152c', .82, wear=.35, wear_col='ee5a62', grain=.6, bump=.08, bump_scale=60)
    add('navy', '17253f', .42, .2, wear=.5, wear_col='6d84a6', grain=.5)
    add('dark', '141a26', .7, wear=.2, wear_col='3d4a60', grain=.4)
    add('steel', 'b9c3c9', .28, .85, wear=.4, grain=.5)
    add('chrome', 'dfe7ea', .14, .95, wear=.2, grain=.25)
    add('iron', '5b6780', .36, .7, wear=.8, wear_col='c3ced8', grain=1.0)
    add('film', '0b1526', .15, wear=0, grain=.25, ao=.2)
    add('filmback', '5d6b8c', .45, wear=0, grain=.4)
    add('teeth', 'fffdf6', .12, wear=0, grain=.12, ao=.55)
    add('wood', 'c07a3c', .55, wear=.5, wear_col='f0c186', grain=1.5)
    add('tile', '35c3c9', .25, wear=0, grain=.5)
    add('water', '38cfdb', .06, wear=0, grain=.7, ao=.25)
    add('foam', 'ffffff', .30, wear=0, grain=.1, ao=.35)
    add('leaf', '1f7a3a', .24, wear=.4, wear_col='8fce5a', grain=1.1); add('vein', 'a7d95f', .45, wear=0, grain=.4)
    add('soil', '4a2d1c', .95, wear=0, grain=1)
    p = add('pot', '0b1424', .5, wear=.1, grain=.2)
    p.decal('tux', projector('tux', POT + V((0, .16, .125)), -X, Z, .30, .25, .22), .15)
    f = add('flag', 'd8202f', .75, wear=0, grain=.3)
    for r in (Y, -Y): f.decal('flag', projector('fl%d' % r.y, FLAG + V((0, .20, .31)), r, Z, .37, .247, .3), .3)
    d = V((0, 1, .08)).normalized(); add('towel', 'fff0d2', .95, wear=0, grain=.3, bump=.2, bump_scale=60).decal('towel', projector('tw', TUB + V((0, TUB_R + .06, .25)), -X, Z, .40, .56, .3), .2)
    add('skin', 'e9a77c', .5, wear=0, grain=.5); add('skin2', '8a5232', .5, wear=0, grain=.5); add('skin3', 'c98455', .5, wear=0, grain=.5); add('neon', '19c7b0', .5, wear=0); add('sole', 'ffb21f', .7, wear=0)
    add('cap', 'ff5d93', .35, wear=0, grain=.3); add('nail', 'e01533', .2, wear=0); add('slipper', 'ff8fb4', .95, wear=0, bump=.3, bump_scale=60); add('bottle', '1d5a35', .12, wear=0); add('ice', 'dff6ff', .10, wear=0, grain=.3)
    add('plate', 'fff0d2', .4, wear=.2).decal('plate', projector('p', (0, 3.13, .775), -X, Z, .84, .266, .3), .4)
    t = add('tire', '24272f', .80, wear=.25, wear_col='75685a', grain=.7, bump=.12, bump_scale=22)
    for k, sy in (('f', -1), ('r', 1)): t.decal('sidewall', projector('sw' + k, (WX + WW, sy * AY, WR), Y, Z, 1.0, 1.0, .10), .55)
    add('emblem', 'd8202f', .3, wear=0); add('glass', '9fe0ec', .08, .1, wear=0, grain=.1)
    badge = add('badge', '14233b', .4, wear=0, grain=.2)
    for i, (x, y, z, r, up) in enumerate(((.296, .275, 1.551, X, .125), (-.296, .275, 1.551, X, .125))): badge.decal('emblem', projector('b%d' % i, C + V((x, y, z)), r, Z, up, up, .1), .3)
    badge.decal('emblem', projector('b3', C + V((-.299, -.066, 1.148)), -X, V((0, -.5, .87)), .092, .092, .12), .3)
    dial = add('dial', '14233b', .35, wear=0, grain=.1)
    for i, x in enumerate((-.35, -.164, .047, .19)): dial.decal('gauge%d' % i, projector('g%d' % i, C + V((x, -.30, 1.059)), -X, Z, .138, .138, .1), .3)
    add('lens', '8fe3f2', .12, wear=0, grain=.1, ao=.2); add('soot', '1c1a1e', .8, wear=0)
    for q in list(P.values()): P[q.name[3:]] = q.finish()
    for k, q in dict(plate=2.2, sticker=2.6, towel=1.7, dial=4.5, badge=3.6, pot=1.4).items(): P[k]['texel'] = q
    P['lamp'] = glow('Limo | Lamps', 'ffe9b0', 2.0); P['red lamp'] = glow('Limo | Tail lamps', 'ff1508', 1.1)
    return P


# ------------------------------------------------------------------ body field
WIN = [(.045, .185), (.445, .185), (.845, .185)]           # the three films on each side: centre along Y, half length


def well(Q, e, m=.035):
    """Everything a tyre can reach: full travel at every steering angle."""
    s, wx, r_, w, lock = AXLE[e]; x, y, z = Q; x = np.abs(x) - F(wx); y = y - F(s * AY); d = None; dz = z - np.clip(z, F(r_ - DN), F(r_ + UP))
    for a in (np.linspace(-lock, lock, 9) if lock else (0,)):
        c, n = cos(radians(a)), sin(radians(a)); u, v = x * F(c) + y * F(n), y * F(c) - x * F(n)
        r = np.sqrt(v * v + dz * dz) - F(r_ + m - .06); b = -u - F(w + .01 + m - .06)
        q = np.sqrt(np.maximum(r, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(r, b), 0) - F(.06); d = q if d is None else np.minimum(d, q)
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


def pod(pts, x0, x1, r, crown, lean=0, tilt=0, z0=0):
    """A pair of fenders: a side view outline (y, z), pressed between x0 and x1, rounded by r. The top falls away by crown at its edges, more on the outside with lean. tilt: how far it leans outwards per metre above z0."""
    q = np.array(curve(pts, 5, True)); xc, hw = (x0 + x1) / 2, (x1 - x0) / 2; c = q.mean(0); inn = c + (q - c) * (1 - r / np.linalg.norm(q - c, axis=1, keepdims=True))

    def f(Q):
        x, y, z = Q; xa = np.abs(x) - F(tilt) * (z - F(z0)); u = (xa - F(xc)) / F(hw); zz = z + F(crown) * u * u + F(lean) * np.maximum(u, 0) ** 2; a = poly2(np.broadcast_to(y, np.broadcast(x, y, z).shape), zz, inn); b = np.abs(xa - F(xc)) - F(hw - r)
        return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - F(r)
    t = abs(tilt) * .6; f.box = (np.array((-x1 - t, q[:, 0].min(), q[:, 1].min() - crown - lean)), np.array((x1 + t, q[:, 0].max(), q[:, 1].max()))); return f


FRONT = [(-2.93, .64), (-3.03, .74), (-3.06, .92), (-3.01, 1.08), (-2.80, 1.19), (-2.45, 1.245), (-2.10, 1.255), (-1.75, 1.20), (-1.50, 1.05), (-1.35, .80), (-1.24, .52), (-1.26, .37), (-1.5, .36), (-1.9, .42), (-2.5, .56)]
HIP = [(1.24, .37), (1.26, .54), (1.34, .82), (1.50, 1.05), (1.76, 1.19), (2.10, 1.25), (2.50, 1.24), (2.86, 1.19), (3.07, 1.08), (3.13, .88), (3.10, .62), (2.98, .50), (2.7, .46), (2.0, .42), (1.5, .36)]
FIN = [(2.42, 1.10), (2.42, 1.235), (2.66, 1.30), (2.94, 1.42), (3.16, 1.555), (3.215, 1.555), (3.20, 1.42), (3.15, 1.20), (3.10, 1.0), (2.8, 1.0)]
CABIN = ((-.625, C.y - .635, .465), (.625, C.y + .545, 3))
GREEN = (-.245, 1.30, 1.72)              # the rear cabin: front, back, roof


def inside(b, p, m=.012): return all(b[0][i] - m < p[i] < b[1][i] + m for i in range(3))


def greenhouse(Q):
    x, y, z = Q; r = F(.12); t = np.clip((z - F(1.08)) / F(.64), 0, 1.2); w = F(.705) - F(.075) * t; a = np.abs(x) - w + r
    b = np.maximum(F(GREEN[0]) + F(.05) * t - y, y - F(GREEN[1]) + F(.20) * t * t) + r; top = F(GREEN[2]) - F(.045) * (x / F(.66)) ** 2 - F(.04) * np.maximum(0, (y - F(.7)) / F(.55)) ** 2; e = np.maximum(z - top, F(.9) - z) + r
    return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2 + np.maximum(e, 0) ** 2) + np.minimum(np.maximum(np.maximum(a, b), e), 0) - r


greenhouse.box = (np.array((-.71, GREEN[0], .9)), np.array((.71, GREEN[1], GREEN[2])))


def twin(a): f = lambda Q: a((np.abs(Q[0]), Q[1], Q[2])); f.box = (np.array((-a.box[1][0], a.box[0][1], a.box[0][2])), a.box[1]); return f


SEAMS = (-1.33, -.27, .31, .76, 1.21)


def shell():
    def hole(b, r): c = [(b[0][i] + b[1][i]) / 2 for i in range(3)]; return rbox(c, [(b[1][i] - b[0][i]) / 2 for i in range(3)], r)
    def coil(e): s = AXLE[e][0]; y = s * (AY - SPY); return twin(cone((SPX[1], y, SPB - .1), (SPX[0], y, SPT - .06), .125, .125))
    w0, w1 = (lambda Q: well(Q, 'F')), (lambda Q: well(Q, 'R')); ff, hp = pod(FRONT, .50, 1.15, .13, .035, .04), pod(HIP, .60, 1.15, .13, .03, .04)
    prims = [('+', run([(-3.0, .52, .60, 1.00, .16), (-2.90, .60, .56, 1.07, .18), (-2.55, .62, .54, 1.12, .18), (-2.0, .62, .50, 1.15, .17), (-1.55, .68, .40, 1.17, .14), (-1.38, .72, .36, 1.155, .11)], .14), 0),
             ('+', run([(-1.50, .735, .32, 1.14, .09), (-1.38, .755, .32, 1.10, .09), (-1.10, .76, .32, 1.005, .09), (-.75, .76, .32, .965, .09), (-.42, .76, .32, 1.02, .09), (-.20, .76, .32, 1.12, .09), (.5, .76, .32, 1.135, .09), (1.48, .75, .34, 1.12, .09)], .05), .05),
             ('+', ff, .09), ('+', hp, .09), ('+', rbox((0, 2.18, .82), (.72, .92, .20), .06), .06), ('+', rbox((0, 2.80, .75), (.70, .30, .27), .07), .05),
             ('+', greenhouse, .035), ('+', pod(FIN, .985, 1.055, .034, 0, 0, .10, 1.1), .07),
             ('+', twin(rbox((.93, 0, .385), (.225, 1.34, .045), .035)), .04),
             ('-', w0, .025), ('-', w1, .025), *[('-', rbox((0, s * AY, .52), (.95, .36, .28), .06), .02) for s in (-1, 1)], *[('-', rbox((0, s * (AY - .35), .36), (.60, .60, .17), .05), .02) for s in (-1, 1)], ('-', coil('F'), .02), ('-', coil('R'), .02), ('-', hole(CABIN, .05), .025)]
    H = .0145; ax, d = sculpt(prims, np.array((-1.20, -3.12, .28)), np.array((1.20, 3.26, 1.80)), H)
    ob = field_mesh('shell', ax, d, 17400, P['body']); me = ob.data
    for q in ('dark', 'navy', 'velvet'): me.materials.append(P[q])
    n = len(me.polygons); ct = np.empty(n * 3, F); me.polygons.foreach_get('center', ct); ct = ct.reshape(-1, 3); Q = (ct[:, 0], ct[:, 1], ct[:, 2])
    dark = (np.minimum(w0(Q), w1(Q)) < .012) & (np.abs(ct[:, 0]) < 1.098)
    for e in 'FR': dark |= coil(e)(Q) < .02
    dark |= (np.abs(ct[:, 0]) < .64) & (np.abs(np.abs(ct[:, 1]) - AY) < .98) & (ct[:, 2] < .815) & (np.abs(ct[:, 1]) < 2.55)
    room = np.array([inside(CABIN, p) for p in ct])
    me.polygons.foreach_set('material_index', np.where(room, 3, np.where(dark, 1, 0)).astype(np.int32)); return ob


def tree(ob):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons([v.co for v in ob.data.vertices], [p.vertices[:] for p in ob.data.polygons])


# ------------------------------------------------------------------ stars
def star_ring(r, k=.52, n=6, sharp=.80):
    """Outline of a star with rounded points, starting at the top, as (across, up)."""
    q = []
    for i in range(5):
        a = tau * i / 5; tip = (sin(a) * r, cos(a) * r); l, g = [(sin(a + t * pi / 5) * r * k, cos(a + t * pi / 5) * r * k) for t in (-1, 1)]; mix = lambda p, o, t: (p[0] * t + o[0] * (1 - t), p[1] * t + o[1] * (1 - t))
        A, B = mix(tip, l, sharp), mix(tip, g, sharp)
        for j in range(n - 1): t = j / (n - 2); q.append(tuple((1 - t) ** 2 * A[m] + 2 * t * (1 - t) * tip[m] + t * t * B[m] for m in (0, 1)))
        q.append(g)
    return q


def layers(m, c, right, up, rings, mt, close=True):
    """Rings of equal length, each (points, height along the outward normal, material or None). The last one is closed with a fan."""
    r, u = V(right).normalized(), V(up).normalized(); n = r.cross(u); n = n if n.length else Y; c = V(c); N = len(rings[0][0]); at = []
    for pts, h, *_ in rings: at.append(len(m.v)); m.v += [c + r * a + u * b + n * h for a, b in pts]
    for i in range(1, len(rings)):
        q = rings[i][2] if len(rings[i]) > 2 and rings[i][2] else mt
        for j in range(N): m.face((at[i - 1] + j, at[i - 1] + (j + 1) % N, at[i] + (j + 1) % N, at[i] + j)[::-1], q)
    if close:
        q = rings[-1][2] if len(rings[-1]) > 2 and rings[-1][2] else mt; m.v.append(c + n * rings[-1][1]); k = len(m.v) - 1
        for j in range(N): m.face((at[-1] + j, at[-1] + (j + 1) % N, k)[::-1], q)


def star(m, c, right, up, r, t, mt, puff=.35):
    """A fat star, flat at the back, that swells towards its middle."""
    S_ = star_ring(r, n=6 if r > .05 else 4); k = lambda f: [(a * f, b * f) for a, b in S_]; layers(m, c, right, up, [(k(.96), -t * .3), (k(1), t * .15), (k(.99), t * .5), (k(.90), t * .85), (k(.5), t * (1 + puff * .7)), (k(.15), t * (1 + puff))], mt)


# ------------------------------------------------------------------ everything that is bolted on
def side_x(T, s, y, z): h = T.ray_cast(V((s * 3, y, z)), V((-s, 0, 0)))[0]; return h.x if h else s * .7


def films(m, T):
    """Windows that are only stuck on. The last one is coming off."""
    z0, hz = 1.395, .185
    for s in (-1, 1):
        for i, (yc, hy) in enumerate(WIN):
            crease = -.52 if i == 2 else 1.52 if i == 0 and s < 0 else 9; na, nb = (17, 21) if crease < 3 else (6, 7); G = []
            for b in np.linspace(-1, 1, na):
                row = []
                for a in np.linspace(-1, 1, nb):
                    u, v = a * sqrt(1 - .05 * b * b), b * sqrt(1 - .05 * a * a); t = u + v - crease; curl = V()
                    if t > 0:           # rolled around a pencil that lies along the crease
                        L = t / 2 * (hy + hz) * .98; R_ = .052 + .018 * L; f = L / R_; back = (L - R_ * sin(f)) / ((hy + hz) / 2) / 2; u, v = u - back, v - back; curl = V((s * R_ * (1 - cos(f)), 0, 0))
                    y, z = yc + u * hy, z0 + v * hz; row.append(V((side_x(T, s, y, z) + s * .007, y, z)) + curl)
                G.append(row)
            if s < 0: G = G[::-1]
            m.sheet(G, P['film'], .0045, P['filmback'])
        # a real gold frame around the fake glass
        y0, y1, r = WIN[0][0] - .222, WIN[2][0] + .222, .09; q = []
        for cy, cz, a0 in ((y1 - r, z0 + hz + .035 - r, 0), (y0 + r, z0 + hz + .035 - r, 90), (y0 + r, z0 - hz - .035 + r, 180), (y1 - r, z0 - hz - .035 + r, 270)):
            for a in (0, 30, 60, 90): q.append((cy + r * cos(radians(a0 + a)), cz + r * sin(radians(a0 + a))))
        ring = []
        for (a, b), (c, d) in zip(q, q[1:] + q[:1]): n = max(1, round(math.hypot(c - a, d - b) / .12)); ring += [(a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n)]
        m.tube([V((side_x(T, s, y, z) + s * .008, y, z)) for y, z in ring], (.017, .013), P['gold'], 7, closed=True, axis=X)


def details(T):
    m = Mesh(); G, N = P['gold'], P['navy']
    hit = lambda o, d: T.ray_cast(V(o), V(d).normalized())[0]
    nose = lambda x, z, o=0: (hit((x, -4, z), (0, 1, 0)) or V((x, -2.95, z))) + V((0, -o, 0))
    top = lambda x, y, o=0: (hit((x, y, 4), (0, 0, -1)) or V((x, y, 1.1))) + V((0, 0, o))
    # ---------------------------------------------------------------- the face: a very expensive smile under star sunglasses
    MW = .50; hi = lambda x: .905 + .080 * (x / MW) ** 2; lo = lambda x: .640 + .315 * abs(x / MW) ** 2.6; xs = np.linspace(-MW, MW, 25); bow = lambda x: .10 * (x / MW) ** 2; Y0 = min(nose(x, lo(x) + (hi(x) - lo(x)) * t).y - bow(x) for x in xs[1:-1] for t in (0, .5, 1)) + .012
    lip = lambda x, z, o: V((x, Y0 + bow(x) - o, z)); ring = [lip(x, hi(x), .004) for x in xs] + [lip(x, lo(x), .004) for x in xs[-2:0:-1]]
    m.tube(ring, (.034, .026), G, 9, closed=True, axis=Y); m.sheet([[lip(x, lo(x) + (hi(x) - lo(x)) * k / 4, -.004) for x in xs[::-1]] for k in range(4, -1, -1)][::-1], P['soot'], .07)
    e = np.linspace(-.455, .455, 11)
    for i, (a, b) in enumerate(zip(e, e[1:])):
        x = (a + b) / 2; w = (b - a) / 2 - .003; za, zb = lo(max(abs(a), abs(b)) * .96) + .006, hi(x) - .004; mt = G if i == 6 else P['teeth']; rows = []
        for t, k in ((0, .72), (.12, .94), (.5, 1), (1, .99)): p = lip(x, za + (zb - za) * t, .010 + .014 * sin(pi * min(1, t + .25))); rows.append((p, X * w * k, Y * .030))
        m.loft(rows, mt, 12, True, .55)
    for s in (-1, 1):
        r_ = V((-s * 1, -.0, 0)); right = V((1, s * .16, 0)); c = V((s * LAMP.x, LAMP.y, LAMP.z)); k = lambda f, R=.262: [(a * f, b * f) for a, b in star_ring(R)]
        circ = [(sin(tau * (i + .5 - 2.5) / 30) * .118, cos(tau * (i + .5 - 2.5) / 30) * .118) for i in range(30)]
        layers(m, c, right, Z, [(k(.92), -.10), (k(1.0), -.02), (k(1.0), .035), (k(.955), .056), (k(.88), .058), (k(.83), .042), (k(.83), .030, P['film']), (circ, .040, P['film'])], G, False)
        n = right.normalized().cross(Z); m.lathe(c, n, [(.034, .124), (.060, .120), (.066, .108), (.056, .100)], G, 26, False); m.lathe(c, n, [(.044, .104), (.074, .074), (.082, 0)], P['lamp'], 24)
        m.lathe(c, n, [(.076, .044), (.092, .034), (.097, 0)], P['lens'], 14)
    m.tube(curve([V((-.58, -3.075, .985)), V((-.34, -3.055, 1.045)), V((0, -3.045, 1.062)), V((.34, -3.055, 1.045)), V((.58, -3.075, .985))], 4), (.020, .024), G, 9, axis=Z)                 # the bridge of the glasses
    # a towel rail for the carpet
    for s in (-1, 1):
        x = s * (ROLL_W + .055); m.tube(curve([(s * .74, -2.80, .62), (s * .90, -2.93, .56), (x, -3.03, .485), (x, ROLL.y, ROLL.z)], 4), .034, G, 10); m.lathe((x, ROLL.y, ROLL.z), X * s, [(-.03, .050), (.012, .058), (.03, .052), (.05, .060), (.078, .045), (.092, 0)], G, 18)
    m.lathe((0, ROLL.y, ROLL.z), X, [(-ROLL_W - .06, .032), (ROLL_W + .06, .032)], G, 12)
    # ---------------------------------------------------------------- hood: the statue is busy taking its own picture
    q = top(0, -2.80, -.006); m.lathe(q, Z, [(0, .075), (.02, .072), (.034, .050), (.05, .046), (.056, 0)], G, 18); f = q + Z * .055
    for s, foot in ((-1, V((-.030, .012, 0))), (1, V((.034, -.018, 0)))): m.tube([f + foot, f + V((s * .024, .004, .062)), f + V((s * .015, 0, .125))], [.013, .015, .019], G, 8); m.ball(f + foot + V((0, -.012, .004)), (.014, .026, .010), G, 8, 5)
    m.loft([(f + V((0, y, z)), X * w, Y * d) for y, z, w, d in ((0, .108, .026, .022), (.004, .135, .027, .022), (.007, .165, .034, .025), (.010, .198, .044, .024), (.010, .214, .036, .020), (.009, .222, .014, .013), (.008, .240, .012, .012))], G, 12, True, .85); h = f + V((-.002, .004, .266)); m.ball(h, (.031, .032, .036), G, 14, 9)
    m.tube([h + V((.022, -.012, .024)), h + V((.004, -.024, .041)), h + V((-.022, -.010, .040)), h + V((-.034, .012, .020))], [.006, .014, .014, .005], G, 7)
    m.tube([f + V((-.040, .010, .203)), f + V((-.078, .016, .165)), f + V((-.030, -.004, .128))], [.013, .011, .010], G, 8); m.tube([f + V((.040, .008, .203)), f + V((.070, -.040, .228)), f + V((.084, -.088, .286))], [.013, .011, .010], G, 8); m.ball(f + V((.084, -.092, .292)), .014, G, 8, 6)
    m.box(f + V((.086, -.100, .312)), (.020, .005, .036), P['film'], .004, (-.35, 0, -.5))
    for s in (-1, 1): star(m, h + V((s * .0135, -.0290, .004)), V((1, s * .35, 0)), Z, .0165, .005, G)
    for s in (-1, 1):
        # flag sockets, belt line, door handles
        m.lathe((s * FLAG.x, FLAG.y, FLAG.z - .02), Z, [(-.02, .040), (.012, .040), (.022, .028), (.040, .022)], G, 14)
        ys = np.linspace(-1.50, 1.42, 32); edge = []
        for y in ys: z = top(s * .672, y).z if y < -.22 else 1.125; z = min(z, 1.13) - .062; edge.append(V((side_x(T, s, y, z) + s * .006, y, z)))
        m.tube(edge, (.022, .012), G, 7, axis=Z)
        for y in (-.40, .19, .64, 1.09): x = side_x(T, s, y, .955) + s * .02; m.tube([V((x - s * .02, y - .062, .955)), V((x + s * .008, y - .05, .955)), V((x + s * .008, y + .05, .955)), V((x - s * .02, y + .062, .955))], .0115, G, 7)
        # padded edge around the driver, over the cut in the metal
        q = [top(s * .655, y, .004) for y in np.linspace(-1.36, -.33, 14)]; q = [V((s * .634, p.y, p.z)) for p in q]; m.tube([V((s * .57, -1.445, top(.57, -1.47).z + .004)), V((s * .618, -1.425, q[0].z + .006))] + q + [V((s * .625, -.268, q[-1].z + .012))], .021, P['velvet'], 8, axis=Z)
        # running board with its own bit of red carpet
        m.sheet([[V((s * x, y, .4335 - .001 * abs(y))) for x in ((.775, .90, 1.02, 1.105) if s > 0 else (1.105, 1.02, .90, .775))] for y in np.linspace(-1.19, 1.19, 9)], P['red'], .012)
        m.tube([(s * 1.150, y, .392) for y in np.linspace(-1.27, 1.27, 9)], (.017, .030), G, 8, axis=X)
        for y in (-1.20, 1.20): m.tube([(s * .765, y, .440), (s * 1.12, y, .440)], .013, G, 6)
        # arches
        for e in 'FR':
            sy = AXLE[e][0]; q = []
            for i in range(29):
                t = radians(-94 + 188 * i / 28); d = V((0, sin(t), cos(t))); o = V((s * 1.095, sy * AY, WR + UP - .02)); h = hit(o, d)
                if h and (h - o).length < .9: q.append(h + d * .006 + V((s * .012, 0, 0)))
            m.tube(q, (.026, .016), G, 7, axis=X)
        # fins with rocket lamps
        q = [V((s * (1.02 + .10 * (z - 1.1)), y, z)) for y, z in ((2.44, 1.222), (2.66, 1.303), (2.94, 1.423), (3.14, 1.545), (3.205, 1.565))]; m.tube(curve(q, 3), (.012, .018), G, 7, axis=X)
        for z, r in ((1.02, .088), (.835, .070)):
            c = hit((s * .90, 5, z), (0, -1, 0)); a = V((s * .05, 1, .03)).normalized(); m.lathe(c - a * .05, a, [(0, r + .024), (.075, r + .024), (.090, r + .012), (.090, r)], G, 24); m.lathe(c - a * .05, a, [(.075, r + .002), (.105, r * .86), (.150, r * .50), (.178, 0)], P['red lamp'], 20)
        # trumpets instead of tailpipes
        p = [(s * .52, 2.50, .40), (s * .66, 2.78, .335), (s * .72, 3.0, .315), (s * .72, 3.12, .315)]; m.tube(curve(p, 4), .030, G, 10); m.lathe((s * .72, 3.10, .315), Y, [(-.10, .030), (0, .034), (.08, .046), (.14, .070), (.175, .102), (.186, .104), (.176, .092), (.13, .056), (.02, .028)], G, 22, False); m.lathe((s * .72, 3.10, .315), Y, [(.02, .034), (.025, 0)], P['soot'], 12)
        for y in (2.86, 2.93, 3.0): m.lathe((s * .705, y, .345), Z, [(0, .016), (.045, .016), (.05, .024), (.062, .024), (.066, 0)], G, 10)
    films(m, T)
    # the hatch to the driver, with a theatre curtain
    y0 = GREEN[0]; fr = [(-.40, 1.20), (.40, 1.20), (.40, 1.50), (-.40, 1.50)]; wall = lambda x, z: (hit((x, -.62, z), (0, 1, 0)) or V((x, y0, z))).y
    m.tube([V((x, wall(x, z) - .008, z)) for x, z in fr], (.020, .016), G, 7, closed=True, axis=Y); m.sheet([[V((x, wall(x, z) - .004, z)) for x in np.linspace(-.39, .39, 7)] for z in (1.21, 1.35, 1.49)], P['film'], .004)
    for s in (-1, 1):
        rows = [[V((s * (.385 - w * t), wall(.2, z) - .022 - .011 * sin(t * 26 + 1), z)) for t in np.linspace(0, 1, 15)][::s] for z, w in ((1.215, .22), (1.29, .15), (1.36, .22), (1.485, .37))]; m.sheet(rows, P['velvet'], .006)
        m.tube([V((s * .385, wall(.2, 1.29) - .036, 1.29)), V((s * .31, wall(.2, 1.29) - .042, 1.285)), V((s * .232, wall(.2, 1.29) - .034, 1.295))], .009, G, 6)
    rows = [[V((x, wall(x * .5, z) - .030 - .008 * sin(x * 60), z - (.022 * abs(sin(x * 15.7)) if z < 1.45 else 0))) for x in np.linspace(-.40, .40, 41)] for z in (1.505, 1.435)]; m.sheet(rows[::-1], P['velvet'], .006)
    # ---------------------------------------------------------------- hot tub on the trunk
    c = TUB; n = 26
    for i in range(n):
        a = tau * i / n; d = V((sin(a), cos(a), 0)); t = V((cos(a), -sin(a), 0)); w = pi * TUB_R / n * .965
        m.loft([(c + d * (TUB_R * k - .024) + Z * z, t * w * k * 1.18, d * .036) for z, k in ((-.02, .955), (.13, .990), (.28, 1.0), (.405, .985))], P['wood'], 8, True, .45)
    for z, k in ((.075, .985), (.315, 1.008)): m.lathe(c, Z, [(z - .021, TUB_R * k + .006), (z - .021, TUB_R * k + .024), (z + .021, TUB_R * k + .024), (z + .021, TUB_R * k + .006)], G, 40, closed=True)
    m.lathe(c, Z, [(.395, TUB_R - .072), (.392, TUB_R + .012), (.412, TUB_R + .030), (.438, TUB_R + .022), (.446, TUB_R - .030), (.430, TUB_R - .078)], P['body'], 44, closed=True); m.lathe(c, Z, [(.42, TUB_R - .070), (.10, TUB_R - .080), (.06, TUB_R - .14), (.055, 0)], P['tile'], 30, False)
    # towel over the rim, for everybody behind to read
    rows = []
    for y, z in ((TUB_R - .115, .30), (TUB_R - .105, .40), (TUB_R - .055, .462), (TUB_R - .005, .468), (TUB_R + .045, .440), (TUB_R + .056, .36), (TUB_R + .052, .24), (TUB_R + .050, .12), (TUB_R + .060, .005)): rows.append([c + V((x, y - .30 * x * x * (1 if z > .1 else .8) - TUB_R * 0 + .008 * sin(x * 30 + z * 9), z + .012 * sin(x * 9))) for x in np.linspace(.20, -.20, 13)])
    m.sheet(rows, P['towel'], .014)
    m.lathe(POT, Z, [(-.012, .105), (0, .118), (.17, .158), (.215, .165), (.222, .182), (.262, .184), (.270, .172), (.262, .160), (.225, .152)], P['pot'], 30, False); m.lathe(POT, Z, [(.232, .160), (.246, .08), (.252, 0)], P['soil'], 18)
    b = BUCKET; m.lathe(b, Z, [(-.012, .070), (.0, .092), (.02, .094), (.03, .082), (.13, .102), (.200, .118), (.216, .126), (.222, .116), (.205, .106), (.15, .100)], G, 26, False); m.lathe(b, Z, [(.165, .104), (.172, 0)], P['ice'], 14)
    for s in (-1, 1): m.tube([b + V((s * .116, .03, .18)), b + V((s * .150, .02, .165)), b + V((s * .150, -.02, .165)), b + V((s * .116, -.03, .18))], .010, G, 6)
    for i in range(9): a = i * 2.4; r = .070 if i else 0; m.box(b + V((cos(a) * r, sin(a) * r, .187 + .010 * (i % 3))), (.026, .026, .024), P['ice'], .007, (a, a * .7, a))
    a = V((.34, .10, 1)).normalized(); o = b + V((-.012, 0, .10)); m.lathe(o, a, [(0, .046), (.13, .047), (.165, .036), (.20, .019), (.225, .0165)], P['bottle'], 16); m.lathe(o, a, [(.19, .0225), (.285, .0195), (.290, .026), (.310, .026), (.318, 0)], G, 14); m.lathe(o, a, [(.075, .0485), (.128, .0485)], P['body'], 16, False)
    for s in (-1, 1): q = V((.50 + s * .062, 1.41, 1.028)); m.ball(q + V((0, .0, .010)), (.046, .100, .017), P['slipper'], 12, 6); m.ball(q + V((0, .046, .034)), (.052, .052, .036), P['slipper'], 12, 7); m.ball(q + V((0, .060, .072)), .020, P['foam'], 8, 5)
    # the gaps round doors and hood, as thin lines that lie on the metal: carved ones come out ragged
    def gap(pts, w, n): m.sheet([[V(p) + V(n) * .0022 + V(w) * k for k in ((-1, 1) if V(w).cross(V(n)).dot(V(pts[-1]) - V(pts[0])) > 0 else (1, -1))] for p in pts], P['gap'], .003)
    for s in (-1, 1):
        for y in SEAMS: gap([(side_x(T, s, y, z), y, z) for z in np.linspace(.475, 1.062, 14)], (0, .0055, 0), (s, 0, 0))
    # the hood: one line, down one side, round the front and back up the other
    r = .10; y0, y1, x0 = -2.60, -1.47, .47; way = [(-x0, y) for y in np.linspace(y1, y0 + r, 14)] + [(-x0 + r - r * cos(t), y0 + r - r * sin(t)) for t in np.linspace(0, pi / 2, 6)[1:]] + [(x, y0) for x in np.linspace(-x0 + r, x0 - r, 13)[1:]] + [(x0 - r + r * sin(t), y0 + r - r * cos(t)) for t in np.linspace(0, pi / 2, 6)[1:]] + [(x0, y) for y in np.linspace(y0 + r, y1, 14)[1:]]
    rows = []
    for i, (x, y) in enumerate(way):
        (xa, ya), (xb, yb) = way[max(0, i - 1)], way[min(len(way) - 1, i + 1)]; d = V((xb - xa, yb - ya, 0)).normalized(); w = V((d.y, -d.x, 0)) * .0055
        rows.append([V((x, y, 0)) + w * k + Z * (T.ray_cast(V((x + w.x * k, y + w.y * k, 3)), -Z)[0].z + .0022) for k in (1, -1)])
    m.sheet(rows, P['gap'], .003)
    # ---------------------------------------------------------------- tail: plate and bumper
    m.box((0, 3.095, .775), (.435, .022, .148), G, .02); m.box((0, 3.112, .775), (.42, .012, .133), P['plate'], .008)
    m.sheet([[V((x, T.ray_cast(V((x, 5, z)), -Y)[0].y + .006, z)) for x in np.linspace(-1.052, -.718, 9)] for z in np.linspace(.574, .716, 6)], P['sticker'], .005)
    for s in (-1, 1): m.lathe((s * .26, 3.09, .945), V((0, .5, -1)), [(-.03, .020), (.0, .026), (.02, .030), (.022, .022)], G, 12); m.lathe((s * .26, 3.09, .945), V((0, .5, -1)), [(.018, .024), (.020, 0)], P['lamp'], 10)
    m.tube(curve([(-1.13, 2.92, .52), (-1.03, 3.10, .47), (-.70, 3.205, .455), (0, 3.225, .455), (.70, 3.205, .455), (1.03, 3.10, .47), (1.13, 2.92, .52)], 5), (.050, .062), G, 12, axis=Z)
    for x in (-.50, .50): m.loft([(V((x, 3.235, z)), X * w, Y * d) for z, w, d in ((.375, .030, .030), (.40, .050, .046), (.51, .050, .046), (.545, .030, .030))], G, 14, True, .8); m.tube([(x, 3.18, .455), (x, 2.90, .52)], .030, N, 7)
    m.box((0, 3.215, .512), (.42, .075, .012), P['red'], .008)
    m.lathe(AERIAL, Z, [(-.02, .040), (.014, .040), (.028, .026), (.05, .018), (.06, 0)], G, 14)
    # ---------------------------------------------------------------- belly
    for s in (-1, 1): m.box((0, s * SHAFT_A.y, SHAFT_A.z), (.09, .05, .07), N, .02)
    m.box((0, 0, .315), (.40, .90, .016), P['steel'], .01)
    return m.build('details')


def cockpit():
    """The buggy's own seats, wheel, dash and belts, so every driver has the same room. The chauffeur sits in the open, like in the old days."""
    with bpy.data.libraries.load(HERO) as (a, b): b.objects = ['Flight deck']
    ob = b.objects[0]; bpy.context.scene.collection.objects.link(ob)
    MAP = {'03': 'navy', '13': 'velvet', '12': 'body', '05': 'navy', '07': 'soot', '14': 'gold', '04': 'gold', '10': 'red', '20': 'badge', '21': 'dial', '06': 'gold', '08': 'gold'}
    me = ob.data; ks = [m_.name[:2] for m_ in me.materials]; idx = [p.material_index for p in me.polygons]; me.materials.clear(); names = sorted(set(MAP.values()))
    for k in names: me.materials.append(P[k])
    me.polygons.foreach_set('material_index', [names.index(MAP[ks[i]]) for i in idx]); me.transform(ob.matrix_world); ob.matrix_world = Matrix.Identity(4)
    g = ob.vertex_groups.new(name='far'); g.add([v.index for v in me.vertices if v.co.x > .02 and v.co.y > -.25], 1, 'REPLACE'); d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = .74; d.vertex_group = 'far'; d.vertex_group_factor = 1
    bake_mods(ob); ob.vertex_groups.clear(); ob.data.transform(Matrix.Translation(C)); ob.name = 'deck'; c = lambda *p: tuple(C + V(p)); m = Mesh(); G = P['gold']
    # windscreen: low glass, tall gold frame
    rows = [[], [], []]; bar = []
    for i in range(17):
        t = (i - 8) / 8; x = t * .600; y = -.600 + .060 * t * t
        for r_, q in zip(rows, ((x, y, 1.10), (x, y + .045, 1.26), (x, y + .09, 1.40 - .04 * t * t))): r_.append(c(*q))
    m.sheet(rows, P['glass'], .012); m.tube([V(p) + V((0, 0, .004)) for p in rows[2]], .015, G, 8); m.tube(rows[0], .024, G, 8)
    for s in (-1, 1):
        m.tube(curve([c(s * .640, -.575, 1.03), c(s * .628, -.535, 1.18), c(s * .590, -.40, 1.50), c(s * .565, -.335, 1.66), c(s * .505, -.318, 1.735), c(s * .40, -.316, 1.752)], 4), [(.026, .036)] * 21, G, 10, axis=X)
        m.tube(curve([c(s * .625, -.50, 1.24), c(s * .74, -.52, 1.30), c(s * .80, -.53, 1.335)], 3), .012, G, 7); p = V(c(s * .845, -.535, 1.345)); m.lathe(p, Y, [(-.052, 0), (-.044, .050), (-.012, .088), (.004, .092), (.010, .084)], P['body'], 24, False); m.lathe(p, Y, [(.004, .092), (.012, .090), (.013, .080)], G, 24, False); m.lathe(p, Y, [(.006, .084), (.009, 0)], P['chrome'], 20)
    m.tube([c(x, -.316 - .010 * (1 - (x / .40) ** 2), 1.752 + .012 * (1 - (x / .40) ** 2)) for x in np.linspace(-.40, .40, 9)], (.036, .026), G, 10, axis=Y); star(m, c(0, -.362, 1.775), X, Z, .100, .026, G)
    return join('Cockpit', [ob, m.build('trim')])


# ------------------------------------------------------------------ parts that move
def roll(c, r, w, turns, mt, t=.022, core=.035, per=22, cols=(-1, -.93, -.88, 0, .88, .93, 1), gold=None, lump=0, end=0):
    """A rolled-up carpet along X. Its ends show the spiral."""
    m = Mesh(); c = V(c); n = int(turns * per); q = []
    for i in range(n + 1): a = tau * i / per; q.append((core + (r - t / 2 - core) * i / n, a))
    k = len(cols); base = len(m.v); L = len(q)
    for side in (1, -1):
        for rr, a in q: m.v += [c + V((x * w, cos(a) * (rr + side * t / 2 * .86), sin(a) * (rr + side * t / 2 * .86))) for x in cols]
    if lump: m.v[base:] = [c + V(((p.x - c.x), (p.y - c.y) * f, (p.z - c.z) * f)) for p in m.v[base:] for f in (1 + lump * (sin(3 * math.atan2(p.y, p.z) + 2.2 * (p.x - c.x)) + .7 * sin(2 * math.atan2(p.y, p.z) - 3.4 * (p.x - c.x))),)]          # somebody is in there
    m.flat_at = [(x * w, sum(math.dist((q[j][0] * cos(q[j][1]), q[j][0] * sin(q[j][1])), (q[j - 1][0] * cos(q[j - 1][1]), q[j - 1][0] * sin(q[j - 1][1]))) for j in range(1, i + 1))) for i in range(L) for x in cols] * 2
    I = lambda sd, i, j: base + (0 if sd > 0 else L * k) + i * k + j; g = lambda j: gold if gold and abs((cols[j] + cols[j + 1]) / 2) > .87 else mt
    for i in range(L - 1):
        out = i >= L - 1 - per * 1.02; inn = i < per
        for j in range(k - 1):
            if out: m.face((I(1, i, j), I(1, i + 1, j), I(1, i + 1, j + 1), I(1, i, j + 1))[::-1], g(j))
            if inn: m.face((I(-1, i, j), I(-1, i + 1, j), I(-1, i + 1, j + 1), I(-1, i, j + 1)), g(j))
        for j, f in ((0, 0), (k - 1, 1)): b_ = (I(1, i, j), I(-1, i, j), I(-1, i + 1, j), I(1, i + 1, j)); m.face(b_[::-1] if f else b_, gold or mt, True)
    for j in range(k - 1): m.face((I(1, L - 1, j), I(-1, L - 1, j), I(-1, L - 1, j + 1), I(1, L - 1, j + 1))[::-1], g(j), True)
    return m


def carpet_roll(): return roll(ROLL, ROLL_R, ROLL_W, 4, P['red'], t=.026, core=.040, per=24, gold=P['gold']).build('CarpetRoll')


def ripple(x, y): return .012 * sin(x * 9 + y * 4) + .010 * sin(y * 11 - x * 3)


def tub_water():
    m = Mesh(); c = V((TUB.x, TUB.y, WATER)); R_ = TUB_R - .092; k = len(m.v); n = 36; rs = (.12, .26, .42, .60, .80, 1.0); m.v.append(c + Z * ripple(0, 0))
    for r in rs: m.v += [c + V((x, y, ripple(x, y) * (1 - .5 * r))) for x, y in [(R_ * r * sin(tau * i / n), R_ * r * cos(tau * i / n)) for i in range(n)]]
    for i in range(n): m.face((k, k + 1 + (i + 1) % n, k + 1 + i), P['water'])
    for j in range(len(rs) - 1):
        for i in range(n): a = k + 1 + j * n; m.face((a + i, a + (i + 1) % n, a + n + (i + 1) % n, a + n + i), P['water'])
    ran = random.Random(12); put = []; keep = [(HEAD.x, HEAD.y + .02, .175)] + [(q.x, q.y, .075) for q in FEET]
    for i in range(1500):
        a, r = ran.uniform(0, tau), R_ * sqrt(ran.uniform(.02, 1)); s = ran.choice((.020, .028, .036, .046, .058)) * (1.0 if r > .33 else .8); x, y = sin(a) * r, cos(a) * r
        lump = .5 + .5 * sin(a * 3 + 1.0) * sin(r * 14)
        if r + s > R_ + .006 or r < .40 and lump < .55 or any(math.hypot(c.x + x - q[0], c.y + y - q[1]) < q[2] + s * .3 for q in keep) or any(math.hypot(x - q[0], y - q[1]) < (s + q[2]) * .76 for q in put): continue
        put.append((x, y, s))
        if len(put) == 74: break
    for x, y, s in put: m.ball(c + V((x, y, s * .30 + ripple(x, y) * .6)), (s, s, s * .92), P['foam'], 9 if s > .04 else 7, 5 if s > .04 else 4)
    return m.build('TubWater')


HEAD = V((.02, 1.84, WATER + .105)); FEET = [V((-.135, 2.33, WATER)), V((.135, 2.36, WATER))]


def foot(m, f, a, across, s, skin, nail, k=1):
    """A bare foot from the ankle up: a points to the toes, across is where the big toe isn't, s 1 or -1 for right or left."""
    a = V(a).normalized(); w = V(across); w = (w - a * w.dot(a)).normalized(); n = a.cross(w); m.loft([(f + a * t * k, w * p * k, n * q * k) for t, p, q in ((-.10, .038, .046), (-.03, .042, .044), (.03, .052, .036), (.085, .062, .029), (.115, .062, .025), (.130, .050, .020))], skin, 14, True)
    for i in range(5):
        x = (-.041, -.010, .014, .035, .053)[i] * -s * k; l = (.052, .040, .035, .029, .022)[i] * k; r = (.0215, .0135, .0125, .0115, .0110)[i] * k; p = f + a * (.128 - .012 * max(0, i - 2)) * k + w * x; m.tube([p - a * .02 * k, p + a * l * .6, p + a * l], [r * .9, r, r * .72], skin, 7); m.ball(p + a * l * .78 + n * r * .72, (r * .62, r * .30, r * .72), nail, 6, 4)


def famous():
    """Whoever it is, they are hiding from photographers who never came. Looks back at the player."""
    m = Mesh(); h = HEAD; S_ = P['skin']; G = P['gold']; m.ball(h, (.150, .152, .165), S_, 20, 12)
    rows = []           # bathing cap: the upper back of a slightly larger ball
    for i in range(8):
        t = radians(90 - 12.2 * i); rows.append([h + V((sin(a) * cos(t) * .158, cos(a) * cos(t) * .160 - .004, sin(t) * .174 + (.030 * cos(a) - .012) * cos(t))) for a in [tau * j / 22 for j in range(23)]])
    m.sheet(rows[::-1], P['cap'], .010); m.tube(rows[-1][:-1], .012, P['cap'], 7, closed=True)
    for a, e in ((-.9, .62), (.9, .62), (0, 1.05), (2.2, .7), (-2.2, .7), (3.14, 1.0)): d = V((sin(a) * cos(e), cos(a) * cos(e), sin(e))); p = h + V((d.x * .158, d.y * .160, d.z * .174 + .006)); r = Z.cross(d).normalized(); star(m, p, r if r.length else X, d.cross(r), .036, .010, G)
    for s in (-1, 1): p = h + V((s * .070, .140, .035)); r = V((-1, s * .42, 0)).normalized(); k = lambda f: [(a * f, b * f) for a, b in star_ring(.082)]; layers(m, p, r, Z, [(k(.94), -.006), (k(1), .004), (k(1), .016), (k(.90), .024), (k(.72), .022), (k(.72), .016, P['film']), (k(.3), .020, P['film'])], G); m.tube([p + V((s * .062, -.012, .012)), h + V((s * .156, .02, .04)), h + V((s * .150, -.05, .035))], .008, G, 6)
    m.tube([h + V((-.018, .165, .040)), h + V((0, .170, .046)), h + V((.018, .165, .040))], .009, G, 6); m.ball(h + V((0, .158, -.010)), (.024, .030, .022), S_, 10, 7)
    m.tube(curve([h + V((.02, .152, -.075)), h + V((.12, .150, -.090)), h + V((.185, .06, -.03)), h + V((.188, .0, .10)), h + V((.180, -.01, .25)), h + V((.182, -.01, .30))], 4), .019, P['red'], 9); m.lathe(h + V((.182, -.01, .285)), Z, [(0, .020), (.004, .026), (.05, .026), (.054, .017), (.03, .014)], G, 12, False)
    for s, f in zip((-1, 1), FEET): foot(m, f, (s * .20, -.25, 1), X, s, S_, P['nail'])        # toes up at the other end
    return m.build('Famous')


def flag():
    m = Mesh(); c = FLAG; m.tube([c + Z * -.0, c + Z * .47], .0095, P['gold'], 8); star(m, c + V((-.006, 0, .492)), Y, Z, .034, .012, P['gold']); star(m, c + V((.006, 0, .492)), -Y, Z, .034, .012, P['gold'])
    m.sheet([[c + V((flap(y), y, z + .10 * (y - .012) * -.12)) for y in np.linspace(.012, .385, 14)] for z in (.19, .25, .31, .37, .43)], P['flag'], .006); return m.build('Flag')


def flap(y, ph=0, k=1): return .030 * k * min(1, y / .16) * sin(y * 17 + ph)


def leaf(m, p, d, up, L, w, bend=.5, mt=None):
    """One fat rubber plant leaf: from p along d, its shiny side towards up."""
    d = V(d).normalized(); u = V(up); u = (u - d * u.dot(d)).normalized(); r = d.cross(u); rows = []; mid = []
    for i in range(10):
        t = i / 9; f = bend * t * t; q = V(p) + d * L * (t - .22 * bend * t ** 3) - u * L * .42 * f; n = (u + d * f * .9).normalized(); h = w * (sin(pi * min(1, t * 1.02 + .02) ** .80) ** .72 if t < .98 else .02); rows.append([q + r * h * a + n * (.16 * h * a * a) for a in (-1, -.55, 0, .55, 1)]); mid.append(q + n * .003)
    if (rows[1][2] - rows[0][2]).cross(rows[0][3] - rows[0][2]).dot(u) < 0: rows = [q[::-1] for q in rows]
    m.sheet(rows, mt or P['leaf'], .010); m.tube(mid[:-1], [(.0075 * (1 - .8 * i / 9), .005) for i in range(9)], P['vein'], 5, axis=r)


def plant():
    """The rubber plant. It is also the bodyguard, so it wears sunglasses and an earpiece."""
    m = Mesh(); c = STEM; L_ = P['leaf']; stem = curve([c - Z * .03, c + V((.01, -.01, .14)), c + V((-.012, -.004, .30)), c + V((.0, .0, .46))], 4); m.tube(stem, [.020 - .0007 * i for i in range(len(stem))], P['wood'], 9)
    for i, (h, a, L, w, up, bend) in enumerate(((.10, 60, .27, .075, .30, .7), (.12, -65, .27, .075, .35, .7), (.17, 175, .27, .078, .5, .7), (.24, 118, .27, .076, .75, .6), (.25, -122, .27, .076, .75, .6), (.34, 62, .24, .068, 1.0, .5), (.35, -58, .24, .068, 1.0, .5), (.42, 180, .24, .060, 1.7, .4))):
        a = radians(a); d = V((sin(a), cos(a), up)); leaf(m, c + V((0, 0, h)), d, Z - d * .2 if up < 1.5 else V((-sin(a), -cos(a), .3)), L, w, bend)
    q = c + V((0, .045, .155)); leaf(m, q, (0, .10, 1), (0, 1, 0), .37, .118, .12)          # the face
    p = q + V((0, .050, .225))
    for s in (-1, 1): m.loft([(p + V((s * .055, y, -.004)), X * w, Z * h) for y, w, h in ((-.004, .047, .034), (.012, .050, .037), (.020, .044, .031))], P['film'], 14, True, .72); m.tube([p + V((s * .098, .006, .012)), p + V((s * .122, -.03, .016)), p + V((s * .110, -.075, .004))], .0065, P['dark'], 6)
    m.tube([p + V((-.020, .010, .012)), p + V((0, .013, .017)), p + V((.020, .010, .012))], .008, P['film'], 6); m.tube([p + V((x, .012, .031 - .05 * x * x)) for x in np.linspace(-.105, .105, 9)], (.006, .008), P['film'], 6)
    m.tube([p + V((x, .006, -.105 + .010 * (x / .035) ** 2 * -1)) for x in (-.035, -.015, .012, .032)], .0055, P['soot'], 6)           # not amused
    e = p + V((.118, -.018, -.01)); m.ball(e, (.012, .012, .016), P['foam'], 8, 5); m.tube([e + V((.010 * cos(i * 1.05) + .012 * sin(i / 34 * pi), .010 * sin(i * 1.05) - .02 * i / 34, -.010 - .235 * i / 34)) for i in range(35)], .0045, P['foam'], 5)
    return m.build('Plant')


# ------------------------------------------------------------------ running gear, each built at its own origin
def tyre(m, w, r):
    """Whitewalls and low blocks in three rows. Outside is +X."""
    T_ = P['tire']; ri = r * .66
    m.lathe((0, 0, 0), X, [(-w * .80, ri), (-w * .96, ri + r * .05), (-w * 1.02, r * .80), (-w * .92, r * .915), (-w * .55, r * .95), (w * .55, r * .95), (w * .92, r * .915), (w * 1.02, r * .80), (w * .96, ri + r * .05), (w * .80, ri)], T_, 40, False)

    def blk(a, x, hx, ht, tw, lo, hi, sh=0):
        o = V((0, sin(a), cos(a))); t = V((0, cos(a), -sin(a))); k = len(m.v); s = 1 if x > 0 else -1
        for rr, g in ((lo, 1), (hi, .84)):
            for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): m.v.append(V((x + i * hx * g + tw * j * hx, 0, 0)) + t * (j * ht * g) + o * (rr - (sh if i * s > 0 else 0)))
        for q in ([4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]):
            q = [k + i for i in q]; n = (m.v[q[1]] - m.v[q[0]]).cross(m.v[q[2]] - m.v[q[0]]); c = sum((m.v[i] for i in q), V()) / 4 - sum((m.v[k + i] for i in range(8)), V()) / 8; m.face(q if n.dot(c) > 0 else q[::-1], T_, True)
    N = 24
    for i in range(N): a = tau * i / N; h = pi * r / N; blk(a, 0, w * .27, h * .74, .35, r * .92, r); [blk(a + h, s * w * .70, w * .24, h * .74, -.2 * s, r * .89, r * .995, r * .025) for s in (-1, 1)]
    return ri


def wheel():
    """Outside is +X, centred on its hub. A gold star that everybody can see turning."""
    m = Mesh(); ri = tyre(m, WW, WR); G = P['gold']; w = WW
    m.lathe((0, 0, 0), X, [(-w * .80, ri + .004), (-w * .86, ri - .035), (0, ri - .050), (w * .80, ri - .028), (w * .86, ri + .004)], P['navy'], 34, False); m.lathe((0, 0, 0), X, [(w * .84, ri + .010), (w * 1.02, ri + .010), (w * 1.10, ri - .006), (w * 1.06, ri - .026), (w * .84, ri - .034)], G, 40, False)
    m.lathe((0, 0, 0), X, [(w * .86, ri - .030), (w * .60, ri - .060), (w * .48, .17), (w * .55, .10), (w * .56, 0)], P['velvet'], 36)
    k = lambda f: [(a * f, b * f) for a, b in star_ring(ri - .020, .46)]; layers(m, (0, 0, 0), Y, Z, [(k(.98), w * .55), (k(1), w * .74), (k(.985), w * .90), (k(.93), w * .98), (k(.45), w * 1.10), (k(.36), w * 1.10)], G)
    m.lathe((0, 0, 0), X, [(w * 1.0, .078), (w * 1.26, .070), (w * 1.36, .055), (w * 1.38, .0)], G, 24); m.lathe((0, 0, 0), X, [(w * 1.365, .046), (w * 1.44, .030), (w * 1.47, 0)], P['velvet'], 18)
    for i in range(5): t = tau * (i + .5) / 5; m.lathe((w * .54, sin(t) * .205, cos(t) * .205), X, [(0, .026), (.018, .026), (.030, .016), (.033, 0)], G, 12)
    m.lathe((0, 0, 0), X, [(-.13, .20), (-.05, .20), (-.02, .10)], P['dark'], 20); return m.build('Wheel')


def caliper():
    """Steers and rides with the wheel but does not spin."""
    m = Mesh(); m.lathe((0, 0, 0), X, [(-.26, .07), (-.20, .095), (-.08, .095), (-.05, .07)], P['navy'], 16); m.lathe((0, 0, 0), X, [(-.165, .215), (-.160, .222), (-.140, .222), (-.135, .215)], P['steel'], 26); m.box((-.150, .165, .075), (.040, .048, .080), P['red'], .016, (-.35, 0, 0)); return m.build('Caliper')


def axle():
    """Front axle at its own centre. The rear one is the same part turned around."""
    m = Mesh(); N = P['navy']; m.lathe((0, 0, 0), X, [(-.70, .050), (-.68, .058), (-.26, .058), (-.15, .11), (.15, .11), (.26, .058), (.68, .058), (.70, .050)], N, 14); m.ball((0, 0, 0), (.150, .160, .145), N, 18, 9); m.lathe((0, -.07, 0), -Y, [(0, .13), (.03, .13), (.045, .115), (.09, .08), (.11, .04), (.115, 0)], P['gold'], 20); m.lathe((0, 0, .01), Y, [(.10, .09), (.20, .062), (.31, .052), (.32, .036)], N, 14)
    for i in range(8): t = tau * i / 8; m.bolt((sin(t) * .118, -.098, cos(t) * .118), -Y, .010, P['steel'])
    for s in (-1, 1): m.box((s * SPX[1], SPY * .55, .0), (.08, SPY * .75, .020), N, .012); m.box((s * LINK_B.x, .06, -.07), (.04, .036, .05), N, .012); m.lathe((s * SPX[1], SPY, .012), Z, [(0, .098), (.012, .098), (.02, .075)], P['gold'], 16)
    return m.build('Axle')


def coil_length(): return (V((SPX[0], 0, SPT)) - V((SPX[1], 0, SPB))).length


def shock():
    """Three parts that share one line. Local -Z runs from the top eye to the bottom eye."""
    L = coil_length(); m = Mesh(); a, b, n, tr = .035, L - .035, 6, 12; q = [V((.078 * cos(tau * n * i / (n * tr)), .078 * sin(tau * n * i / (n * tr)), -(a + (b - a) * i / (n * tr)))) for i in range(int(n * tr) + 1)]; m.tube(q, .017, P['red'], 6, axis=Z); sp = m.build('Spring')
    m = Mesh(); m.lathe((0, 0, 0), -Z, [(-.02, 0), (-.015, .038), (.215, .038), (.23, .030)], P['gold'], 14); m.lathe((0, 0, 0), -Z, [(.010, .038), (.012, .092), (.030, .092), (.035, .038)], P['navy'], 16, closed=True); tp = m.build('ShockTop')
    m = Mesh(); m.lathe((0, 0, 0), Z, [(0, .024), (.26, .024), (.265, 0)], P['chrome'], 10); rd = m.build('ShockRod'); return sp, tp, rd


def bar_part(name, L, r, mt, eye):
    m = Mesh(); m.tube([(0, 0, -.04), (0, 0, -.08), (0, 0, -L + .08), (0, 0, -L + .04)], [r * .7, r, r, r * .7], mt, 10)
    for z in (0, -L): m.lathe((-.04, 0, z), X, [(0, eye), (.08, eye)], P['navy'], 12) if eye else m.ball((0, 0, z), r * 1.35, P['navy'], 10, 6)
    return m.build(name)


def parts():
    import carpet
    paints(); sh = shell(); body = join('Body', [sh, details(tree(sh))]); sp, tp, rd = shock()
    A = dict(Body=body, Cockpit=cockpit(), CarpetRoll=carpet_roll(), TubWater=tub_water(), Famous=famous(), Flag=flag(), Plant=plant())
    R = dict(Wheel=wheel(), Caliper=caliper(), Axle=axle(), Spring=sp, ShockTop=tp, ShockRod=rd, Link=bar_part('Link', (LINK_A - LINK_B).length, .030, P['gold'], .042), Shaft=bar_part('Shaft', (SHAFT_A - SHAFT_B).length, .030, P['steel'], 0))
    R['Guests'] = carpet.guests()
    for o in [*A.values(), *R.values()]: print('RESULT', o.name, tri_count(o))
    return A, R
