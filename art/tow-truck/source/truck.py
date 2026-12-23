"""FETCH, the tow truck. Forward is -Y, metres, origin on the ground between the axles, at normal ride height.
Builds every part once, where it belongs. package.py bakes the paint, place.py puts the copies in place."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

LIFT, DY = .32, -.10                     # the buggy's cockpit, moved up and forward. Nothing else about it changes
C = V((0, DY, LIFT))
AY = 1.56                                # both axles
FX, FR, FW = 1.10, .62, .25              # front wheels: centre x, radius, half width
RX, RR, RW = 1.14, .70, .42              # rear wheels, two tyres each
UP, DN, LOCK = .20, .25, 28              # travel from normal ride height, steering in degrees
AXLE = {'F': (-1, FX, FR, FW, LOCK), 'R': (1, RX, RR, RW, 0)}
SPX, SPY = (.53, .51), .12               # spring eyes: x at the top and bottom, distance behind (front) or in front of (rear) the axle
SPT = {'F': 1.30, 'R': 1.32}; SPB = {'F': FR + .02, 'R': RR + .02}
LINK_A = V((.34, .66, .66)); LINK_B = {'F': V((.46, AY - .08, FR - .12)), 'R': V((.46, AY - .08, RR - .12))}
SHAFT_A = V((0, .58, .70)); SHAFT_B = {'F': V((0, AY - .36, FR + .01)), 'R': V((0, AY - .36, RR + .01))}
SLEW = V((0, .95, 2.05)); BOOM = V((0, .95, 2.20)); TIP = V((0, 2.80, 2.76)); WINCH = V((0, 1.22, 2.50))
RAM_A, RAM_B = V((0, 1.10, 1.90)), V((0, 1.72, 2.27))                     # hydraulic cylinder: on the post, on the boom
HANG = [V((0, 2.905, 2.70)), V((0, 2.905, 2.19)), V((0, 2.905, 1.68))]    # chain, chain, hook
SHORTS = V((.19, 2.905, 1.27)); EAR = V((.70, -.545, 1.99)); TONGUE = V((.15, -2.845, .80)); TAG = V((0, -2.80, .645)); BEACON = V((.45, .93, 2.21))
PAD = 1.32                               # floor in front of the kennel
P = {}; HERO = os.path.join(ART, 'hero-buggy', 'buggy.blend')


def paints():
    def add(k, *a, **q): P[k] = Paint('TT ' + k, *a, **q); return P[k]
    def coat(k, col, wear, deep):
        b = add(k, col, .30, wear=.55, grain=.5, wear_col=wear, shade=(.70, 1.55, deep, .55))
        b.decal('door', projector('dl' + k, (.76, -.08, .995), Y, Z, .66, .475, .30), .5).decal('door', projector('dr' + k, (-.76, -.08, .995), -Y, Z, .66, .475, .30), .5)
        return b
    coat('body', '2450d8', 'dfe9ff', '14246e').decal('hood', projector('h', (0, -1.55, 1.6), -X, -Y, .80, 2.0, .7), .6).decal('prints', projector('pr', (0, 0, 1.6), -X, -Y, 3.3, 5.2, 1.2), .45)
    coat('patch', 'ffae1c', 'fff0bd', 'e2701a')
    add('cream', 'fff0d2', .36, wear=.4, wear_col='c9a878', grain=.4).decal('roof', projector('rf', C + V((0, .07, 2.05)), -X, -Y, 1.10, .90, .5), .6)
    add('coral', 'ff4f2c', .34, wear=.5, wear_col='ffc6a0', grain=.55)
    add('yellow', 'ffae1c', .33, wear=.55, wear_col='fff0bd', grain=.55)
    add('navy', '1a2c4a', .42, .2, wear=.8, wear_col='8fa6b8', grain=.6)
    add('dark', '141a26', .7, wear=.25, wear_col='3d4a60', grain=.4)
    add('steel', 'b9c3c9', .28, .85, wear=.4, grain=.5)
    add('chrome', 'dfe7ea', .14, .95, wear=.2, grain=.25)
    add('iron', '5b6780', .36, .7, wear=1.0, wear_col='c3ced8', grain=1.0)
    t = add('tire', '24272f', .84, wear=.8, wear_col='75685a', grain=.7, bump=.15, bump_scale=22, shade=(0, .4, '6a543f', .0))
    t.decal('sidewall', projector('swf', (FX + FW, -AY, FR), Y, Z, 1.32, 1.32, .12), .55).decal('sidewall', projector('swr', (RX + RW, AY, RR), Y, Z, 1.49, 1.49, .12), .55)
    add('tailgate', 'ffae1c', .36, wear=.4, wear_col='ffd9b5').decal('tailgate', projector('t', (0, 2.50, .985), -X, Z, 1.16, .406, .3), .4)
    add('board', '14233b', .4, wear=.2).decal('board', projector('bo', (0, 2.45, 1.385), -X, V((0, -.22, 1)), 1.20, .34, .4), .4)
    add('plate', 'fff0d2', .5, wear=.3).decal('plate', projector('p', (0, 2.60, .66), -X, Z, .40, .173, .3), .4)
    add('tag', 'ffb21f', .30, .3, wear=.2).decal('tag', projector('ta', (0, -2.80, .485), X, Z, .27, .27, .2), .3)
    e = add('emblem', 'ff5230', .35, wear=.2)
    for k, (sy, x, r, w) in dict(f=(-1, FX, FR, .16), r=(1, RX, RR, .10)).items(): e.decal('emblem', projector('em' + k, (x + w, sy * AY, r), Y, Z, .25, .25, .4), .4)
    add('mat', 'b8874f', .95, wear=0, grain=.3, bump=.2, bump_scale=60).decal('mat', projector('ma', (0, 2.13, PAD + .03), -X, -Y, .50, .30, .2), .5)
    add('ticket', 'fff0d2', .7, wear=0, grain=.1).decal('ticket', projector('ti', C + V((.32, -.62, 1.22)), X, V((0, .40, 1)), .135, .19, .2), .4)
    add('shorts', 'ff5230', .8, wear=0, grain=.3, ao=.4).decal('shorts', projector('s1', SHORTS + V((0, .06, -.15)), -X, Z, .52, .52, .24), .0).decal('shorts', projector('s2', SHORTS + V((0, -.06, -.15)), X, Z, .52, .52, .24), .0)
    add('food', '8a4a26', .8, wear=0)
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
    add('rubber', '15171d', .38, wear=.3, wear_col='4a4f5e', grain=.4)
    add('heat', 'c9783a', .3, .85, wear=.4, wear_col='7a5fb0', grain=1.4)
    for q in list(P.values()): P[q.name[3:]] = q.finish()
    P['lamp'] = glow('Truck | Lamps', 'ffe9b0', 2.0); P['amber'] = glow('Truck | Amber', 'ff8a08', 1.5); P['red'] = glow('Truck | Tail lamps', 'ff1508', 1.1)
    return P


# ------------------------------------------------------------------ body field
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


def pod(pts, x0, x1, r, crown, lean=0):
    """A pair of fenders: a side view outline (y, z), pressed between x0 and x1, rounded by r. The top falls away by crown at its edges, more on the outside with lean."""
    q = np.array(curve(pts, 5, True)); xc, hw = (x0 + x1) / 2, (x1 - x0) / 2; c = q.mean(0); inn = c + (q - c) * (1 - r / np.linalg.norm(q - c, axis=1, keepdims=True))

    def f(Q):
        x, y, z = Q; u = (np.abs(x) - F(xc)) / F(hw); zz = z + F(crown) * u * u + F(lean) * np.maximum(u, 0) ** 2; a = poly2(np.broadcast_to(y, np.broadcast(x, y, z).shape), zz, inn); b = np.abs(np.abs(x) - F(xc)) - F(hw - r)
        return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - F(r)
    f.box = (np.array((-x1, q[:, 0].min(), q[:, 1].min() - crown - lean)), np.array((x1, q[:, 0].max(), q[:, 1].max()))); return f


FRONT = [(-2.42, .96), (-2.49, 1.18), (-2.39, 1.44), (-2.06, 1.65), (-1.60, 1.71), (-1.12, 1.60), (-.80, 1.28), (-.64, .92), (-.50, .72), (-.52, .62), (-.9, .60), (-1.6, .70), (-2.2, .84)]
HIP = [(.54, .66), (.55, .88), (.64, 1.24), (.88, 1.60), (1.26, 1.81), (1.70, 1.84), (2.12, 1.70), (2.41, 1.38), (2.50, 1.00), (2.44, .78), (2.2, .72), (1.5, .72), (.9, .64)]
CABIN = ((-.625, -.735, .785), (.625, .445, 3))


def inside(b, p, m=.012): return all(b[0][i] - m < p[i] < b[1][i] + m for i in range(3))


def shell():
    def hole(b, r): c = [(b[0][i] + b[1][i]) / 2 for i in range(3)]; return rbox(c, [(b[1][i] - b[0][i]) / 2 for i in range(3)], r)
    def twin(a): f = lambda Q: a((np.abs(Q[0]), Q[1], Q[2])); f.box = (np.array((-a.box[1][0], a.box[0][1], a.box[0][2])), a.box[1]); return f
    def coil(e): s = AXLE[e][0]; y = s * (AY - SPY); return twin(cone((SPX[1], y, SPB[e] - .1), (SPX[0], y, SPT[e] + .02), .165, .165))
    w0, w1 = (lambda Q: well(Q, 'F')), (lambda Q: well(Q, 'R')); ff, hp = pod(FRONT, .46, 1.41, .15, .03, .04), pod(HIP, .60, 1.62, .15, .02, .03)
    prims = [('+', run([(-2.56, .27, .93, 1.34, .16), (-2.44, .37, .86, 1.44, .19), (-2.05, .43, .92, 1.54, .22), (-1.56, .47, 1.08, 1.60, .24), (-1.1, .54, .98, 1.60, .24), (-.72, .62, .80, 1.52, .20), (-.55, .66, .70, 1.46, .18)], .16), 0),
             ('+', ff, .10), ('+', twin(ell((.61, -2.17, 1.33), (.205, .36, .20))), .06),
             ('+', run([(-.80, .70, .68, 1.34, .10), (-.55, .75, .66, 1.31, .10), (-.05, .765, .655, 1.275, .10), (.35, .76, .66, 1.31, .10), (.56, .74, .68, 1.38, .10)], .06), .05),
             ('+', twin(rbox((1.00, 0, .655), (.37, .66, .05), .035)), .05),
             ('+', rbox((0, .50, 1.36), (.735, .055, .26), .05), .04),
             ('+', hp, .08), ('+', rbox((0, 1.46, 1.19), (.72, .98, .09), .04), .05), ('+', rbox((0, 2.38, .99), (.80, .07, .30), .05), .05),
             ('-', w0, .025), ('-', w1, .025), ('-', rbox((0, -AY, .74), (.95, .42, .36), .06), .02), ('-', rbox((0, AY, .76), (.95, .42, .345), .06), .02), ('-', coil('F'), .02), ('-', coil('R'), .02), ('-', hole(CABIN, .05), .02),
             *[('-', rbox((s * .764, y_, 1.0), (.022, .007, .28), .004), .006) for s in (-1, 1) for y_ in (-.455, .30)],
             *[('-', rbox((s * .44, -1.55, 1.60), (.007, .90, .07), .004), .006) for s in (-1, 1)]]
    H = .0145; ax, d = sculpt(prims, np.array((-1.68, -2.66, .54)), np.array((1.68, 2.58, 1.92)), H); G_ = (ax[0][:, None, None], ax[1][None, :, None], ax[2][None, None, :]); lamp = ell((.61, -2.17, 1.33), (.205, .36, .20))
    ny = int(np.searchsorted(ax[1], -.40)); nx = int(np.searchsorted(ax[0], .30)); Q = (G_[0][nx:], G_[1][:, :ny], G_[2]); own = np.full(d.shape, F(1)); own[nx:, :ny] = np.minimum(ff(Q), lamp(Q)) - F(.03)
    ob = field_mesh('shell', ax, smax(d, -own, F(.012)), 15200, P['body']); new = field_mesh('new fender', ax, smax(d, own, F(.012)), 3200, P['patch'])
    for o in (ob, new):          # nobody sees the faces where the two meet
        bm = bmesh.new(); bm.from_mesh(o.data); fs = list(bm.faces); q = sample(ax, d, np.array([f.calc_center_median() for f in fs], F)); bmesh.ops.delete(bm, geom=[f for f, v in zip(fs, q) if v < -1.3 * H], context='FACES'); bm.to_mesh(o.data); bm.free()
    ob = join('shell', [ob, new])
    me = ob.data
    k_body, k_patch = [[m.name for m in me.materials].index(P[q].name) for q in ('body', 'patch')]; was = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', was)
    for q in ('dark', 'navy'): me.materials.append(P[q])
    n = len(me.polygons); ct = np.empty(n * 3, F); me.polygons.foreach_get('center', ct); ct = ct.reshape(-1, 3); Q = (ct[:, 0], ct[:, 1], ct[:, 2])
    dark = np.minimum(w0(Q), w1(Q)) < .018
    for e in 'FR': dark |= coil(e)(Q) < .02
    dark |= np.array([inside(CABIN, p) for p in ct])
    deck = (np.abs(ct[:, 0]) < .60) & (ct[:, 1] > .57) & (ct[:, 2] > 1.2) & (ct[:, 1] < 2.30) | (np.abs(ct[:, 0]) > .80) & (np.abs(ct[:, 1]) < .52) & (ct[:, 2] < .73)
    me.polygons.foreach_set('material_index', np.where(dark, 2, np.where(deck, 3, was)).astype(np.int32)); return ob


def tree(ob):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons([v.co for v in ob.data.vertices], [p.vertices[:] for p in ob.data.polygons])


def link(m, p, d, flat, mt, k=1.0):
    """One big link along d. Neighbours are turned a quarter."""
    k *= PITCH / .130
    d = V(d).normalized(); u = (X - d * X.dot(d)); u = (u if u.length > .2 else Y - d * Y.dot(d)).normalized(); w = d.cross(u); a = u if flat else w; q = []
    for i in range(12): t = tau * i / 12; q.append(V(p) + a * .052 * k * cos(t) + d * k * (.038 * math.copysign(min(1, abs(sin(t)) * 3), sin(t)) + .052 * sin(t)))
    m.tube(q, .0215 * k, mt, 6, axis=(w if flat else u), closed=True)


PITCH = .168


def bone(m, c, hl, r, mt, ax=X, up=Z):
    c = V(c); n = ax.cross(up); m.tube([c + ax * (hl * t) for t in (-1, -.6, 0, .6, 1)], [(r * 1.02, r * 1.02), (r * .88, r * .88), (r * .82, r * .82), (r * .88, r * .88), (r * 1.02, r * 1.02)], mt, 12, axis=up)
    for s in (-1, 1):
        for t in (-1, 1): m.ball(c + ax * s * (hl + r * .25) + up * t * r * .98, (r * 1.32, r * 1.18, r * 1.32), mt, 14, 8)


def details(T):
    m = Mesh()
    hit = lambda o, d: T.ray_cast(V(o), V(d).normalized())[0]
    nose = lambda x, z, o=0: (hit((x, -4, z), (0, 1, 0)) or V((x, -2.5, z))) + V((0, -o, 0))
    top = lambda x, y, o=0: (hit((x, y, 4), (0, 0, -1)) or V((x, y, 1.3))) + V((0, 0, o))
    # ---------------------------------------------------------------- nose
    # a tall old grille whose lower edge hangs in two soft lobes, like a hound's lips
    L = curve([(0, 1.315), (.13, 1.285), (.215, 1.17), (.265, 1.03), (.245, .925), (.135, .895), (0, .955), (-.135, .895), (-.245, .925), (-.265, 1.03), (-.215, 1.17), (-.13, 1.285)], 4, True)
    ring = [nose(x, z, .012) for x, z in L]; m.tube(ring, (.030, .034), P['chrome'], 8, closed=True, axis=X)
    def span(x):
        z = [a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(L, L[1:] + L[:1]) if (a[0] - x) * (b[0] - x) <= 0 and a[0] != b[0]]; return min(z), max(z)
    xs = np.linspace(-.255, .255, 15); m.sheet([[nose(x, span(x)[0] + (span(x)[1] - span(x)[0]) * k / 4, .006) for x in xs] for k in range(5)], P['soot'], .01)
    for x in np.linspace(-.21, .21, 8): a, b = span(x); m.tube([nose(x, a + .012, .02), nose(x, a * .6 + b * .4, .036), nose(x, b - .012, .02)], (.017, .022), P['cream'], 7, axis=X, k=.7)
    q = top(0, -2.36, -.004); m.lathe(q, V((0, -.25, 1)), [(-.02, .060), (.018, .056), (.030, .040), (.034, 0)], P['chrome'], 16); h = q + V((0, .02, .085)); K = P['chrome']
    m.tube([h + V((0, y, z)) for y, z in ((.115, .0), (.06, .002), (-.03, .0), (-.085, .012), (-.112, .046))], [.022, .029, .027, .027, .020], K, 10); m.ball(h + V((0, -.125, .066)), (.025, .032, .024), K, 10, 6); m.tube([h + V((0, -.14, .066)), h + V((0, -.196, .052))], [.017, .010], K, 8); m.tube([h + V((0, .11, .008)), h + V((0, .150, .040)), h + V((0, .160, .078))], [.009, .007, .004], K, 6)
    for s in (-1, 1): m.ball(h + V((s * .026, -.108, .050)), (.007, .016, .028), K, 7, 5); [m.tube([h + V((s * .014, y, -.01)), h + V((s * .017, y + dy, -.052))], [.010, .008], K, 6) for y, dy in ((-.07, -.03), (.08, .03))]
    # lamps that sit deep under drooping lids
    for s in (-1, 1):
        a = V((s * .07, -1, -.02)).normalized(); side = a.cross(Z).normalized(); up = side.cross(a); p = V((s * .61, -2.47, 1.33)); col = P['patch'] if s > 0 else P['body']
        m.lathe(p, a, [(-.12, .196), (-.01, .204), (.018, .200), (.025, .182)], P['navy'], 28, False)
        m.lathe(p, a, [(.0, .184), (.034, .178), (.040, .164), (.020, .154)], P['chrome'], 28, False)
        m.lathe(p, a, [(.014, .158), (.036, .122), (.042, .10)], P['lamp'], 28); m.lathe(p, a, [(.036, .104), (.056, .10), (.056, .086), (.048, .08)], P['steel'], 22, False); m.lathe(p, a, [(.042, .086), (.066, .062), (.074, 0)], P['lens'], 18)
        for k in (-.04, 0, .04): m.tube([p + a * .066 + side * w + up * k for w in (-.052, 0, .052)], .0055, P['steel'], 5)
        # lid: part of a ball, rolled so the outer corner hangs lower
        rl = radians(17) * s; U_ = up * cos(rl) + side * sin(rl) * (1 if side.x > 0 else -1); R_ = a.cross(U_).normalized(); U_ = R_.cross(a) * (1 if R_.cross(a).dot(up) > 0 else -1); rows = []
        for i in range(6):
            t = radians(14 + 58 * i / 5); rows.append([p - a * .035 + (U_ * sin(t) + a * cos(t)) * .222 * cos(f) + R_ * .222 * sin(f) for f in np.linspace(-1.42, 1.42, 15)])
        if (rows[1][7] - rows[0][7]).cross(rows[0][8] - rows[0][7]).dot(a + up) < 0: rows = [r[::-1] for r in rows]
        m.sheet(rows, col, .016); m.tube([v + a * .003 for v in rows[0]], .012, P['chrome'], 7)
        q = hit((s * 1.06, -4, 1.14), (0, 1, 0)); n = V((s * .3, -1, .1)).normalized(); m.lathe(q - n * .05, n, [(0, .072), (.07, .072), (.082, .064), (.082, .055)], P['navy'], 16); m.lathe(q - n * .05, n, [(.065, .057), (.092, .04), (.098, 0)], P['amber'], 12)
    # the bumper is a bone he won't give back, held on two irons
    m.v0 = len(m.v); bone(m, (0, -2.74, .74), .86, .088, P['cream'])
    for s in (-1, 1): m.tube([(s * .30, -2.70, .74), (s * .30, -2.52, .80), (s * .30, -2.30, .90)], .042, P['navy'], 9); m.lathe((s * .30, -2.74, .74), X, [(-.045, .092), (-.04, .106), (.04, .106), (.045, .092)], P['navy'], 16, closed=True)
    # collar strap under it, for the tag, and a tow strap that hangs out of the corner of the grille
    m.box((0, -2.755, .652), (.05, .035, .016), P['navy'], .006); m.sheet([[(TONGUE.x + w, y, z) for w in (-.046, -.02, 0, .02, .046)] for y, z in ((-2.50, .925), (-2.60, .915), (-2.70, .870), (-2.79, .845), (-2.85, .80))], P['coral'], .016)
    # hood: louvres, latch pins, chrome spine
    m.tube([top(0, y, .012) for y in np.linspace(-2.34, -.86, 12)], (.014, .016), P['chrome'], 7, axis=X)
    for s in (-1, 1):
        for i in range(6): q = hit((s * 3, -1.42 + i * .105, 1.50), (-s, 0, -.2)) if 0 else top(s * .335, -1.40 + i * .10); m.box(q + V((0, 0, .004)), (.075, .018, .014), P['navy'], .008)
        q = top(s * .36, -2.10); m.lathe(q, Z, [(-.01, .032), (.012, .032), (.014, .013), (.045, .011)], P['steel'], 10); m.tube([q + V((0, -.02, .030)), q + V((0, .045, .032))], .006, P['yellow'], 5)
        # flares
        for e, x, a0, a1 in (('F', 1.355, -88, 88), ('R', 1.565, -88, 88)):
            sy, _, r_, _, _ = AXLE[e]; q = []
            for i in range(27):
                t = radians(a0 + (a1 - a0) * i / 26); d = V((0, sin(t), cos(t))); o = V((s * x, sy * AY, r_ + UP - .02)); h = hit(o, d)
                if h and (h - o).length < 1.0: q.append(h + d * .018 + V((s * .022, 0, 0)))
            m.tube(q, (.040, .026), P['navy'], 7, axis=X)
            for p in q[2:-1:3]: m.bolt(p + V((s * .038, 0, 0)), V((s, 0, 0)), .012, P['steel'])
        # doors, steps
        q = hit((s * 3, .17, 1.20), (-s, 0, 0)); m.box(q + V((s * .016, 0, 0)), (.014, .07, .016), P['chrome'], .008)
        for y in np.linspace(-.42, .42, 8): m.box((s * 1.10, y, .708), (.20, .020, .008), P['steel'], .005)
        m.tube([(s * 1.365, -.60, .655), (s * 1.365, .60, .655)], .030, P['yellow'], 8)
        m.tube([(s * .34, -2.30, .97), (s * .34, -1.0, .97), (s * .34, -.72, .68), (s * .34, .72, .68), (s * .34, 1.02, 1.045), (s * .34, 2.32, 1.045)], .048, P['navy'], 9)
        # spring towers at the back, fuel cap, tail lamps
        c = V((s * SPX[0], AY - SPY, 1.27)); m.lathe(c, Z, [(0, .135), (.06, .132), (.12, .11), (.15, .07), (.155, 0)], P['navy'], 18); m.bolt(c + Z * .15, Z, .03, P['steel'])
        q = hit((s * 1.17, 5, 1.24), (0, -1, 0)); n = V((s * .10, 1, .12)).normalized(); m.lathe(q - n * .06, n, [(0, .135), (.085, .135), (.10, .122), (.10, .105)], P['cream'], 22); m.lathe(q - n * .06, n, [(.085, .108), (.115, .085), (.126, .045), (.126, 0)], P['red'], 20)
        q = hit((s * 1.17, 5, .98), (0, -1, 0)); n = V((s * .10, 1, .0)).normalized(); m.lathe(q - n * .05, n, [(0, .088), (.07, .088), (.082, .076)], P['cream'], 18); m.lathe(q - n * .05, n, [(.066, .076), (.092, .05), (.098, 0)], P['amber'], 14)
        for i in range(5): m.bolt(top(s * .70, .86 + i * .30), Z, .014, P['steel'])
    q = hit((-3, .72, 1.28), (1, 0, 0)); m.lathe(q, V((-1, -.35, .15)), [(-.03, .070), (.018, .068), (.03, .052), (.034, 0)], P['chrome'], 16)
    # ---------------------------------------------------------------- belly
    for y in (-2.24, -.62, .62, 2.26): m.tube([(-.35, y, .97 if y < -1 else 1.045 if y > 1 else .68), (.35, y, .97 if y < -1 else 1.045 if y > 1 else .68)], .036, P['navy'], 8)
    m.box((0, 0, .665), (.30, .55, .055), P['navy'], .03); m.box((0, 0, .612), (.36, .66, .012), P['steel'], .01)
    for s in (-1, 1):
        for y in (-LINK_A.y, LINK_A.y): m.box((s * LINK_A.x, y, LINK_A.z), (.05, .045, .06), P['navy'], .012)
    # ---------------------------------------------------------------- deck: post, kennel pad, counter
    m.lathe((0, SLEW.y, 0), Z, [(1.26, .30), (1.32, .30), (1.36, .225), (1.90, .185), (1.96, .235), (2.01, .235)], P['navy'], 24)
    for i in range(8): t = tau * (i + .5) / 8; m.bolt((cos(t) * .262, SLEW.y + sin(t) * .262, 1.325), Z, .018, P['steel'])
    for i in range(4): m.lathe((0, SLEW.y, 0), Z, [(1.46 + i * .105, .222 - i * .008), (1.505 + i * .105, .219 - i * .008)], P['yellow'], 24, closed=False) if i % 1 == 0 else 0
    m.box((0, 1.785, PAD - .075), (.36, .54, .075), P['cream'], .03)
    for x in (-.28, .28):
        for y in (1.34, 2.24): m.bolt((x, y, PAD), Z, .018, P['steel'])
    m.box((0, 2.13, PAD + .008), (.25, .15, .014), P['mat'], .01)
    c = V((.45, 1.98, 1.28)); m.lathe(c, Z, [(0, .125), (.03, .13), (.085, .100), (.095, .108), (.10, .100), (.06, .082), (.055, 0)], P['coral'], 20, True)
    for x, y in ((0, 0), (.035, .02), (-.03, .03), (.01, -.035), (-.035, -.02)): m.ball(c + V((x, y, .078)), (.024, .024, .018), P['food'], 7, 4)
    m.box((0, 2.40, 1.385), (.60, .030, .165), P['board'], .018, (radians(12.4), 0, 0))
    for s in (-1, 1): m.box((s * .625, 2.40, 1.37), (.026, .055, .19), P['yellow'], .012, (radians(12.4), 0, 0))
    m.tube([(-.63, 2.365, 1.565), (.63, 2.365, 1.565)], .024, P['steel'], 10)                              # roller the drag chain can run over
    # ---------------------------------------------------------------- tail
    m.box((0, 2.462, .985), (.60, .026, .215), P['tailgate'], .02)
    m.tube(curve([(-1.02, 2.46, .60), (-.80, 2.55, .56), (-.4, 2.59, .55), (.4, 2.59, .55), (.80, 2.55, .56), (1.02, 2.46, .60)], 4), .062, P['navy'], 12)
    for s in (-1, 1): m.lathe((s * 1.0, 2.468, .597), V((s, -.45, .15)), [(-.02, .070), (.035, .070), (.05, .05)], P['yellow'], 14); m.tube([(s * .34, 2.30, 1.03), (s * .34, 2.44, .80), (s * .34, 2.56, .56)], .040, P['navy'], 8)
    m.box((0, 2.585, .66), (.205, .012, .092), P['plate'], .01); m.box((0, 2.54, .62), (.05, .05, .03), P['navy'], .01)
    # tailpipe on the right, step on the left
    p = [(-.42, 1.98, .98), (-.52, 2.32, .84), (-.90, 2.40, .70), (-1.16, 2.50, .74), (-1.16, 2.62, .745)]; m.tube(curve(p, 4), .055, P['steel'], 12); a = V((0, 1, .02)); m.lathe((-1.16, 2.60, .745), a, [(-.12, .060), (-.05, .092), (.10, .100), (.112, .090), (.09, .078), (-.04, .06)], P['heat'], 18, False); m.lathe((-1.16, 2.60, .745), a, [(-.02, .07), (-.015, 0)], P['soot'], 14)
    m.box((1.22, 2.68, .62), (.33, .24, .022), P['steel'], .012); [m.box((1.22, 2.52 + .08 * i, .645), (.28, .012, .008), P['navy'], .004) for i in range(5)]
    for x in (.98, 1.46): m.tube([(x, 2.88, .60), (x, 2.44, .60), (x, 2.38, .82)], .026, P['navy'], 7)
    return m.build('details')


def cockpit():
    """The buggy's own seats, wheel, dash and belts. The new cab keeps to the lines of the buggy's cage, so every driver has the same room."""
    with bpy.data.libraries.load(HERO) as (a, b): b.objects = ['Flight deck']
    ob = b.objects[0]; bpy.context.scene.collection.objects.link(ob)
    MAP = {'03': 'navy', '13': 'seat', '12': 'coral', '05': 'navy', '07': 'soot', '14': 'belt', '04': 'steel', '10': 'coral', '20': 'badge', '21': 'dial', '06': 'chrome', '08': 'yellow'}
    me = ob.data; ks = [m_.name[:2] for m_ in me.materials]; idx = [p.material_index for p in me.polygons]; me.materials.clear(); names = sorted(set(MAP.values()))
    for k in names: me.materials.append(P[k])
    me.polygons.foreach_set('material_index', [names.index(MAP[ks[i]]) for i in idx]); me.transform(ob.matrix_world); ob.matrix_world = Matrix.Identity(4)
    g = ob.vertex_groups.new(name='far'); g.add([v.index for v in me.vertices if v.co.x > .02 and v.co.y > -.25], 1, 'REPLACE'); d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = .74; d.vertex_group = 'far'; d.vertex_group_factor = 1
    bake_mods(ob); ob.vertex_groups.clear(); ob.data.transform(Matrix.Translation(C)); ob.name = 'deck'
    twin = lambda a: a
    def mir(a): f = lambda Q: a((np.abs(Q[0]), Q[1], Q[2])); f.box = (np.array((-a.box[1][0], a.box[0][1], a.box[0][2])), a.box[1]); return f
    c = lambda *p: tuple(C + V(p))
    def lid(Q):
        x, y, z = Q; y = y - F(C.y); z = z - F(C.z); w = F(.655) - F(.04) * np.clip(y / F(.45), 0, 1); front = F(-.43) + F(.08) * (x / F(.66)) ** 2
        cz = F(2.015) - F(.050) * (x / F(.66)) ** 2 - F(.030) * np.maximum(0, (y - F(.15)) / F(.4)) ** 2; r = F(.085); a = np.abs(x) - w + r; b = np.maximum(front - y, y - F(.55)) + r; e = np.abs(z - cz) - F(.100) + r
        return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2 + np.maximum(e, 0) ** 2) + np.minimum(np.maximum(np.maximum(a, b), e), 0) - r
    lid.box = (np.array(c(-.70, -.50, 1.80)), np.array(c(.70, .60, 2.14)))
    room = rbox(c(0, -.10, 1.335), (.47, .46, .61), .08)          # five centimetres above the tallest hat
    side = mir(cone(c(.592, -.26, 1.845), c(.592, .02, 1.845), .036, .036))          # DJ Coconut's umbrella leans out of the window here
    prims = [('+', lid, 0), ('+', mir(chain([c(.590, -.560, .96), c(.598, -.538, 1.19), c(.517, -.210, 1.803), c(.497, -.112, 1.90)], [.062, .058, .046, .048], .01)), .03),
             ('+', mir(chain([c(.625, .555, .96), c(.632, .525, 1.16), c(.572, .425, 1.86), c(.54, .40, 1.95)], [.085, .082, .072, .08], .02)), .07), ('-', room, .02), ('-', side, .01)]
    roof = solid('roof', prims, 5200, P['cream'], h=.0120, box=(np.array(c(-.76, -.68, .90)), np.array(c(.76, .68, 2.17))))
    m = Mesh(); K = P['coral']
    # a peaked visor, like the cap of a harbour master
    rows = []
    for t in (0, .5, 1): rows.append([c(x, -.395 - .235 * t + (.06 + .07 * t) * (x / .62) ** 2, 2.035 - .085 * t - .055 * (x / .62) ** 2 - .02 * t * t) for x in np.linspace(-.60, .60, 13)])
    m.sheet(rows, P['body'], .026); m.tube(rows[2], .017, P['chrome'], 7)
    for i in range(5): t = (i - 2) / 2; p = V(c(t * .46, -.40 + .045 * t * t, 2.085 - .028 * t * t)); n = V((0, -.8, .5)); m.lathe(p, n, [(-.06, .02), (-.03, .036), (.03, .038), (.038, .032)], P['navy'], 12); m.lathe(p, n, [(.032, .033), (.056, .022), (.062, 0)], P['amber'], 10)
    for a, b_, r, mt in (((-.588, .49, 1.192), (.588, .49, 1.192), .043, P['navy']), ((-.572, -.513, 1.228), (.572, -.513, 1.228), .035, P['navy'])): m.tube([c(*a), c(*b_)], r, mt, 10)
    for j in (-1, 1):
        for k in (-1, 1): m.box(c(j * .296 + k * .109, .49, 1.26), (.033, .05, .10), P['belt'], .008, (-.45, 0, 0))
        m.tube([c(j * .580, -.44, 1.52), c(j * .66, -.445, 1.63), c(j * EAR.x, EAR.y - C.y, EAR.z - C.z)], .016, P['steel'], 7); m.ball(c(j * EAR.x, EAR.y - C.y, EAR.z - C.z), .030, P['steel'], 9, 6)
    rows = [[], [], []]
    for i in range(17):
        t = (i - 8) / 8; x = t * .579; y = -.584 + .052 * t * t
        for r_, q in zip(rows, ((x, y, 1.15), (x, y + .045, 1.27), (x, y + .09, 1.343 - .04 * t * t))): r_.append(c(*q))
    m.sheet(rows, P['glass'], .012); m.tube([V(p) + V((0, 0, .004)) for p in rows[2]], .016, P['chrome'], 7); m.tube(rows[0], .022, P['navy'], 7)
    # somebody gave the tow truck a parking ticket
    m.sheet([[c(x, -.655 + .40 * (z - 1.13), z) for x in (.255, .32, .385)] for z in (1.13, 1.22, 1.315)], P['ticket'], .004); m.tube([c(.10, -.655, 1.165), c(.42, -.620, 1.270)], .009, P['navy'], 5)
    return join('Cockpit', [ob, roof, m.build('trim')])


# ------------------------------------------------------------------ the crane
def slew():
    m = Mesh(); c = SLEW; m.lathe(c, Z, [(-.045, .24), (-.035, .315), (.03, .315), (.045, .28)], P['yellow'], 28)
    for i in range(18): t = tau * i / 18; m.box(c + V((cos(t) * .316, sin(t) * .316, -.005)), (.016, .014, .026), P['yellow'], .004, (0, 0, t))
    for s in (-1, 1):
        m.loft([(c + V((s * .425, .02, .0)), Y * .17, X * .024), (c + V((s * .425, .0, .16)), Y * .11, X * .024), (c + V((s * .425, 0, .235)), Y * .06, X * .024)], P['navy'], 12, True, .7); m.box(c + V((s * .34, .02, -.005)), (.105, .15, .03), P['navy'], .01); m.lathe(BOOM + V((s * .25, 0, 0)), X * s, [(0, .055), (.21, .055), (.22, .04)], P['steel'], 14)
        m.box(V((s * BEACON.x, BEACON.y, BEACON.z - .055)), (.09, .055, .016), P['navy'], .008); m.lathe(V((s * BEACON.x, BEACON.y, BEACON.z)), Z, [(-.05, .080), (.0, .082), (.012, .07)], P['navy'], 18); m.lathe(V((s * BEACON.x, BEACON.y, BEACON.z)), Z, [(.0, .066), (.09, .062), (.125, .045), (.14, 0)], P['amber'], 18)
    m.lathe(RAM_A - X * .14, X, [(0, .035), (.28, .035)], P['steel'], 10); m.box(RAM_A + V((0, -.08, .02)), (.05, .07, .16), P['navy'], .015)
    return m.build('Slew')


BOOM_PATH = curve([(.93, 2.20), (1.35, 2.265), (1.85, 2.385), (2.35, 2.55), (2.72, 2.745)], 5)


LEG = lambda t: .340 - .240 * t


def boom():
    """A crane that curves up like a happy dog's tail."""
    m = Mesh(); L = len(BOOM_PATH); Yl, N = P['yellow'], P['navy']; cut = [0, 2, 5, 7, 9, 11, 13, 15, 17, 18, L - 1]
    for s in (-1, 1):
        rows = []
        for i, (y, z) in enumerate(BOOM_PATH):
            a, b = BOOM_PATH[max(i - 1, 0)], BOOM_PATH[min(i + 1, L - 1)]; d = V((0, b[0] - a[0], b[1] - a[1])).normalized(); t = i / (L - 1); rows.append((V((s * LEG(t), y, z)), X * (.068 - .012 * t), d.cross(X) * (.098 + .020 * sin(pi * min(1, t * 1.6)) - .045 * t)))
        for k, (a, b) in enumerate(zip(cut, cut[1:])): m.loft(rows[a:b + 1], N if k % 2 == 0 else Yl, 12, True, .42)
    at = lambda i: (V((0, *BOOM_PATH[i])), LEG(i / (L - 1)))
    for i, r_ in ((7, .036), (11, .034), (15, .030)): p, x = at(i); m.tube([p - X * x, p + X * x], r_, P['coral'], 10)
    m.tube([RAM_B - X * .25, RAM_B + X * .25], .038, N, 10)
    for s in (-1, 1): m.loft([(V((s * .104, 2.66, 2.715)), X * .012, V((0, -.4, 1)) * .06), (V((s * .104, 2.80, 2.765)), X * .012, V((0, -.4, 1)) * .085), (V((s * .104, 2.89, 2.79)), X * .012, V((0, -.4, 1)) * .05)], N, 10, True, .8)
    m.lathe(TIP - X * .13, X, [(0, .034), (.26, .034)], P['steel'], 10); m.lathe(RAM_B - X * .13, X, [(0, .034), (.26, .034)], P['steel'], 10); m.box(RAM_B + V((0, 0, .03)), (.07, .06, .06), N, .015)
    for s in (-1, 1): m.box(WINCH + V((s * .15, 0, -.075)), (.016, .11, .13), N, .012); m.lathe(WINCH + V((s * .14, 0, 0)), X * s, [(0, .04), (.05, .04)], P['steel'], 10)
    m.box(WINCH + V((0, 0, -.185)), (.31, .10, .03), N, .012)
    n = V((0, .55, 1)).normalized(); p = V((0, 2.70, 2.835)); m.lathe(p, n, [(-.03, .03), (.03, .042), (.04, .036)], N, 12); m.lathe(p, n, [(.035, .038), (.065, .026), (.072, 0)], P['red'], 12)
    return m.build('Boom')


def winch():
    m = Mesh(); m.lathe(WINCH, X, [(-.128, .055), (-.128, .135), (-.108, .135), (-.104, .072), (.104, .072), (.108, .135), (.128, .135), (.128, .055)], P['coral'], 22)
    for k in range(4):
        for i in range(8): t = tau * (i + k * .5) / 8; link(m, WINCH + V((-.075 + .05 * k, cos(t) * .098, sin(t) * .098)), V((0, -sin(t), cos(t))), i % 2, P['iron'], .55)
    for i in range(6): t = tau * i / 6; m.bolt(WINCH + V((-.128, cos(t) * .10, sin(t) * .10)), -X, .013, P['steel'])
    return m.build('Winch')


SLACK_A, SLACK_B = V((0, 1.30, 2.60)), V((0, 2.755, 2.875))


def slack():
    """The loose chain from the drum to the tip. Turn it about the line between its ends to swing it, scale it at right angles to pull it tight."""
    m = Mesh(); L = (SLACK_B - SLACK_A).length; n = round(L / PITCH); P_ = [V((0, L * i / n, -.115 * sin(pi * i / n))) for i in range(n + 1)]
    for i in range(n): link(m, (P_[i] + P_[i + 1]) / 2, P_[i + 1] - P_[i], i % 2, P['iron'], .95)
    o = m.build('Slack'); o.data.transform(slack_frame()); return o


def slack_frame():
    d = (SLACK_B - SLACK_A).normalized(); M = Matrix((X, d, X.cross(d))).transposed().to_4x4(); M.translation = SLACK_A; return M


def sheave():
    m = Mesh(); m.lathe(TIP, X, [(-.060, .03), (-.060, .160), (-.046, .160), (-.018, .092), (.018, .092), (.046, .160), (.060, .160), (.060, .03)], P['coral'], 22)
    for i in range(5):
        t = tau * i / 5
        for s in (-1, 1): m.lathe(TIP + V((s * .0605, cos(t) * .09, sin(t) * .09)), X * s, [(0, .024), (.001, 0)], P['soot'], 8)
    return m.build('Sheave')


def ram():
    """Two parts on one line. Local -Z runs from the post to the boom."""
    L = (RAM_A - RAM_B).length; m = Mesh(); m.lathe((0, 0, 0), -Z, [(-.04, .030), (.0, .052), (L * .66, .052), (L * .68, .040)], P['coral'], 14); a = m.build('RamTop')
    m = Mesh(); m.lathe((0, 0, 0), Z, [(-.03, .035), (.0, .040), (.04, .032), (.05, .026), (L * .80, .026)], P['chrome'], 12); return a, m.build('RamRod')


def hang(i):
    a, b = HANG[i], HANG[i + 1]; n = round((a - b).length / PITCH); m = Mesh(); k = (a - b).length / n / PITCH
    for j in range(n): link(m, a.lerp(b, (j + .5) / n), -Z, (j + i * n) % 2, P['iron'], k * 1.0)
    return m.build('Hang_%d' % (i + 1))


def hook():
    m = Mesh(); c = HANG[2]; Yl = P['yellow']
    m.tube([c + V((.0, .0, -.02)) + V((cos(t) * .055, 0, sin(t) * .055)) for t in [tau * i / 14 for i in range(14)]], .020, P['steel'], 7, closed=True, axis=Y)
    m.lathe(c + V((0, 0, -.085)), -Z, [(-.02, .05), (0, .085), (.10, .092), (.115, .07)], P['coral'], 18); m.lathe(c + V((0, 0, -.19)), -Z, [(0, .055), (.03, .055)], P['steel'], 14)
    q = curve([(0, -.21, .056), (-.01, -.27, .062), (-.075, -.35, .072), (-.125, -.45, .084), (-.10, -.565, .096), (.015, -.625, .100), (.135, -.575, .090), (.195, -.47, .070), (.215, -.40, .046), (.232, -.345, .014)], 4)
    m.tube([c + V((x, 0, z)) for x, z, r in q], [(r * .86, r) for x, z, r in q], Yl, 14, axis=Y)
    for a, b in ((14, 18), (22, 26)): m.tube([c + V((x, 0, z)) for x, z, r in q[a:b + 1]], [(r * .86 + .005, r + .005) for x, z, r in q[a:b + 1]], P['navy'], 14, axis=Y)
    m.tube([c + V((0, .0, -.235)), c + V((.10, 0, -.30)), c + V((.198, 0, -.375))], (.013, .024), P['steel'], 8, axis=X)
    return m.build('Hook')


def shorts():
    """What is left of the last customer. The dog keeps the seat."""
    c = SHORTS; prims = [('+', chain([(c.x, c.y, c.z - .03), (c.x, c.y, c.z - .13)], [.075, .125], .02), 0), ('+', cone((c.x - .07, c.y, c.z - .15), (c.x - .115, c.y + .02, c.z - .30), .085, .105), .05), ('+', cone((c.x + .07, c.y, c.z - .15), (c.x + .105, c.y - .02, c.z - .29), .085, .105), .05)]
    fl = [(op, (lambda f: (lambda g: (setattr(g, 'box', f.box), g)[1])(lambda Q: f((Q[0], (Q[1] - F(c.y)) * F(1.55) + F(c.y), Q[2]))))(f), k) for op, f, k in prims]
    fl += [('-', cone((c.x - .12, c.y, c.z - .37), (c.x - .128, c.y, c.z - .45), .10, .10), .01), ('-', cone((c.x + .11, c.y, c.z - .36), (c.x + .12, c.y, c.z - .45), .10, .10), .01), ('-', ell((c.x + .055, c.y + .10, c.z - .165), .062), .006), ('-', ell((c.x - .0, c.y + .10, c.z - .155), .050), .006)]
    o = solid('sh', fl, 900, P['shorts'], h=.009, box=(np.array(c) - (.27, .16, .44), np.array(c) + (.27, .16, .06))); me = o.data; me.materials.append(P['cream'])
    for p in me.polygons:
        if p.center.z > c.z - .055 or (p.center - (c + V((.03, .10, -.16)))).length < .075 and p.normal.y > -.2 and p.center.y < c.y + .062: p.material_index = 1
    m = Mesh(); m.tube([c + V((.0, -.03, -.0)), c + V((.0, -.06, -.06)), c + V((.03, -.085, -.12))], .008, P['cream'], 5); return join('Shorts', [o, m.build('string')])


def ear():
    """Side mirror for +X. Hangs from its arm by a hinge, like the ear of a hound."""
    m = Mesh(); c = EAR; rows = []
    for z, w, t, dx, dy in ((.012, .030, .026, 0, 0), (-.03, .062, .034, .010, .0), (-.12, .094, .036, .030, .005), (-.24, .118, .036, .044, .012), (-.34, .120, .034, .046, .016), (-.41, .092, .028, .040, .018), (-.448, .040, .016, .034, .018)):
        rows.append((c + V((dx + .045 * (w / .12), dy, z)), X * w, Y * t))
    m.loft(rows, P['navy'], 18, True, .92)
    # the glass faces the driver
    f = lambda x, z: c + V((.092 + x, .050, -.255 + z)); O = [(cos(t), sin(t)) for t in [tau * i / 18 for i in range(18)]]; a = [f(x * .092, z * .150) for x, z in O]; k = len(m.v); m.v += [f(0, 0) + V((0, .006, 0))] + a
    for i in range(18): q = [k, k + 1 + (i + 1) % 18, k + 1 + i]; m.face(q, P['chrome'])
    m.tube(a, .013, P['coral'], 6, closed=True, axis=Y); m.lathe(c - Y * .035, Y, [(0, .028), (.07, .028)], P['steel'], 10); return m.build('Ear')


def tongue():
    m = Mesh(); c = TONGUE; ys = ((0, 0), (-.012, -.07), (-.016, -.14), (-.010, -.20), (.0, -.235)); w = (.046, .046, .046, .046, .040)
    m.sheet([[c + V((x * w[i], dy - .010 * (1 - abs(x)), dz)) for x in (-1, -.5, 0, .5, 1)] for i, (dy, dz) in enumerate(ys)], P['coral'], .016)
    [m.tube([c + V((s * .032, dy - .011, dz)) for dy, dz in ys], .005, P['navy'], 5) for s in (-1, 1)]
    m.tube([c + V((cos(t) * .036, .008, -.252 + sin(t) * .036)) for t in [tau * i / 12 for i in range(12)]], .011, P['steel'], 6, closed=True, axis=Y); return m.build('Tongue')


def tag():
    m = Mesh(); c = TAG; m.tube([c + V((0, cos(t) * .026, -.012 + sin(t) * .026)) for t in [tau * i / 12 for i in range(12)]], .009, P['steel'], 6, closed=True, axis=X)
    m.lathe(c + V((0, .012, -.160)), -Y, [(0, .125), (.006, .135), (.018, .135), (.024, .125)], P['tag'], 30); m.lathe(c + V((0, .010, -.036)), -Y, [(0, .026), (.018, .026)], P['tag'], 12); return m.build('Tag')


def beacon():
    """The mirror inside the lamp, for +X. Spins about Z."""
    m = Mesh(); c = V((BEACON.x, BEACON.y, BEACON.z)); m.sheet([[c + V((cos(t) * r, sin(t) * r, z)) for t in np.linspace(.25, pi - .25, 9)] for z, r in ((.012, .076), (.095, .072), (.135, .050))], P['chrome'], .006); return m.build('Beacon')


def counter(name, x):
    """One digit with a picture strip of its own. Shift its U by a tenth per digit."""
    R = Matrix.Rotation(radians(12.4), 4, 'X'); c = V((0, 2.40, 1.385)); w, h = .088, .125; q = [(x + w, .0345, -h), (x - w, .0345, -h), (x - w, .0345, h), (x + w, .0345, h)]; me = bpy.data.meshes.new(name); me.from_pydata([c + R @ V(p) for p in q], [], [(0, 1, 2, 3)]); me.update()
    uv = me.uv_layers.new(name='UV').data
    for i, p in enumerate(((0, 0), (.1, 0), (.1, 1), (0, 1))): uv[i].uv = p
    if me.polygons[0].normal.y < 0: me.flip_normals()
    m = bpy.data.materials.get('Truck_Digits')
    if not m:
        m = bpy.data.materials.new('Truck_Digits'); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(MAPS, 'digits.png')); nt.links.new(t.outputs[0], p.inputs['Base Color']); nt.links.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .35; p.inputs['Roughness'].default_value = .5; m['glow'] = 1; m['own'] = 1
    me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


# ------------------------------------------------------------------ running gear, each built at its own origin
def tyre(m, x0, w, r):
    """Chunky blocks in three rows. Outside is +X."""
    T_ = P['tire']; ri = r * .66
    m.lathe((x0, 0, 0), X, [(-w * .80, ri), (-w * .96, ri + r * .06), (-w, r * .80), (-w * .90, r * .905), (-w * .55, r * .935), (w * .55, r * .935), (w * .90, r * .905), (w, r * .80), (w * .96, ri + r * .06), (w * .80, ri)], T_, 36, False)

    def blk(a, x, hx, ht, tw, lo, hi, sh=0):
        o = V((0, sin(a), cos(a))); t = V((0, cos(a), -sin(a))); k = len(m.v); s = 1 if x > x0 else -1
        for rr, g in ((lo, 1), (hi, .80)):
            for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): m.v.append(V((x + i * hx * g + tw * j * hx, 0, 0)) + t * (j * ht * g) + o * (rr - (sh if i * s > 0 else 0)))
        for q in ([4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]):
            q = [k + i for i in q]; n = (m.v[q[1]] - m.v[q[0]]).cross(m.v[q[2]] - m.v[q[0]]); c = sum((m.v[i] for i in q), V()) / 4 - sum((m.v[k + i] for i in range(8)), V()) / 8; m.face(q if n.dot(c) > 0 else q[::-1], T_, True)
    N = 20
    for i in range(N):
        a = tau * i / N; h = pi * r / N
        blk(a, x0, w * .27, h * .72, .35, r * .90, r); [blk(a + h, x0 + s * w * .72, w * .235, h * .70, -.2 * s, r * .87, r * .995, r * .03) for s in (-1, 1)]
        for s in (-1, 1): p = a + h; o = V((0, sin(p), cos(p))); t = V((0, cos(p), -sin(p))); k = len(m.v); m.v += [V((x0 + s * w * 1.0, 0, 0)) + o * r * .80 + t * h * .5 * j for j in (-1, 1)] + [V((x0 + s * w * 1.045, 0, 0)) + o * r * .84 + t * h * .5 * j for j in (-1, 1)] + [V((x0 + s * w * .96, 0, 0)) + o * r * .955 + t * h * .55 * j for j in (-1, 1)]; [m.face([k + i for i in (q if s > 0 else q[::-1])], T_, True) for q in ((0, 2, 3, 1), (2, 4, 5, 3), (0, 4, 2), (1, 3, 5))]
    return ri


def rim(m, x0, w, ri, dish):
    N, Cr = P['navy'], P['cream']
    m.lathe((x0, 0, 0), X, [(-w * .80, ri + .004), (-w * .86, ri - .035), (0, ri - .055), (w * .80, ri - .03), (w * .86, ri + .004)], N, 32, False)
    n, tr = 30, .034; k = len(m.v); cx = x0 + w * .88; rad = ri - .004
    for i in range(n):
        t = tau * i / n
        for j in range(7): f = tau * j / 7; m.v.append(V((cx + tr * .8 * sin(f), (rad + tr * cos(f)) * sin(t), (rad + tr * cos(f)) * cos(t))))
    for i in range(n):
        for j in range(7): m.face([k + i * 7 + j, k + i * 7 + (j + 1) % 7, k + (i + 1) % n * 7 + (j + 1) % 7, k + (i + 1) % n * 7 + j][::-1], P['coral'])
    return cx


def wheel_f():
    """Front wheel, outside is +X, centred on its hub. The hubcap is an upturned dog bowl."""
    m = Mesh(); ri = tyre(m, 0, FW, FR); rim(m, 0, FW, ri, 0); Cr = P['cream']
    m.lathe((0, 0, 0), X, [(.195, ri - .036), (.165, ri - .09), (.170, ri - .16), (.10, .16), (.09, .05)], Cr, 32, False)
    for i in range(8): t = tau * i / 8; m.lathe((.150, sin(t) * (ri - .115), cos(t) * (ri - .115)), V((1, sin(t) * .18, cos(t) * .18)), [(0, .034), (.014, .034), (.0145, .0)], P['soot'], 10)
    m.lathe((0, 0, 0), X, [(.08, .185), (.10, .195), (.115, .185), (.19, .145), (.205, .150), (.21, .142), (.195, .125)], P['chrome'], 28, False); m.lathe((0, 0, 0), X, [(.196, .128), (.200, 0)], P['emblem'], 24)
    m.lathe((0, 0, 0), X, [(-.18, .22), (-.05, .22), (-.02, .10)], P['dark'], 20); return m.build('WheelF')


def wheel_r():
    """Rear wheel: two tyres on one hub, with a deep dish."""
    m = Mesh(); w = .198; ri = tyre(m, RW - w, w, RR); tyre(m, -RW + w, w, RR); cx = rim(m, RW - w, w, ri, 1); rim(m, -RW + w, w, ri, 0); Cr = P['cream']
    m.lathe((0, 0, 0), X, [(.385, ri - .036), (.222, ri - .064), (.075, ri - .10), (.06, ri - .14), (.05, .16)], Cr, 32, False)
    for i in range(8): t = tau * i / 8; m.lathe((.062, sin(t) * (ri - .185), cos(t) * (ri - .185)), X, [(0, .040), (.012, .040), (.0125, 0)], P['soot'], 10)
    m.lathe((0, 0, 0), X, [(.04, .175), (.10, .165), (.115, .145), (.24, .125), (.262, .130), (.268, .122), (.255, .11)], P['chrome'], 26, False); m.lathe((0, 0, 0), X, [(.256, .112), (.260, 0)], P['emblem'], 24)
    for i in range(8): t = tau * (i + .5) / 8; m.bolt((.112, sin(t) * .150, cos(t) * .150), X, .016, P['steel'])
    m.lathe((0, 0, 0), X, [(-.30, .24), (-.05, .24), (.0, .12)], P['dark'], 20); return m.build('WheelR')


def caliper():
    """Steers and rides with the wheel but does not spin."""
    m = Mesh(); m.lathe((0, 0, 0), X, [(-.36, .09), (-.27, .12), (-.10, .12), (-.06, .08)], P['navy'], 16); m.lathe((0, 0, 0), X, [(-.225, .255), (-.22, .265), (-.195, .265), (-.19, .255)], P['steel'], 26); m.box((-.205, .20, .09), (.050, .060, .10), P['coral'], .02, (-.35, 0, 0)); return m.build('Caliper')


def axle():
    """Front axle at its own centre. The rear one is the same part turned around."""
    m = Mesh(); N = P['navy']; m.lathe((0, 0, 0), X, [(-.80, .060), (-.78, .072), (-.30, .072), (-.18, .13), (.18, .13), (.30, .072), (.78, .072), (.80, .060)], N, 14)
    m.ball((0, 0, 0), (.175, .185, .170), N, 18, 9); m.lathe((0, -.08, 0), -Y, [(0, .15), (.03, .15), (.045, .135), (.10, .09), (.125, .05), (.13, 0)], P['yellow'], 20); m.lathe((0, 0, .01), Y, [(.12, .10), (.22, .07), (.33, .058), (.34, .04)], N, 14)
    for i in range(8): t = tau * i / 8; m.bolt((sin(t) * .138, -.108, cos(t) * .138), -Y, .011, P['steel'])
    for s in (-1, 1): m.box((s * SPX[1], SPY * .55, .0), (.09, SPY * .75, .022), N, .012); m.box((s * LINK_B['F'].x, .06, -.08), (.045, .04, .06), N, .012); m.lathe((s * SPX[1], SPY, .012), Z, [(0, .118), (.012, .118), (.02, .09)], P['yellow'], 16)
    return m.build('Axle')


def coil_length(e='F'): return (V((SPX[0], 0, SPT[e])) - V((SPX[1], 0, SPB[e]))).length


def shock():
    """Three parts that share one line. Local -Z runs from the top eye to the bottom eye."""
    L = coil_length(); m = Mesh(); a, b, n, tr = .04, L - .045, 7, 12; q = [V((.094 * cos(tau * n * i / (n * tr)), .094 * sin(tau * n * i / (n * tr)), -(a + (b - a) * i / (n * tr)))) for i in range(int(n * tr) + 1)]; m.tube(q, .021, P['coral'], 6, axis=Z); sp = m.build('Spring')
    m = Mesh(); m.lathe((0, 0, 0), -Z, [(-.02, 0), (-.015, .045), (.33, .045), (.345, .035)], P['yellow'], 14); m.lathe((0, 0, 0), -Z, [(.010, .045), (.012, .112), (.035, .112), (.04, .045)], P['navy'], 16, closed=True); tp = m.build('ShockTop')
    m = Mesh(); m.lathe((0, 0, 0), Z, [(0, .030), (.40, .030), (.405, 0)], P['chrome'], 10); rd = m.build('ShockRod'); return sp, tp, rd


def bar_part(name, L, r, mt, eye):
    m = Mesh(); m.tube([(0, 0, -.04), (0, 0, -.08), (0, 0, -L + .08), (0, 0, -L + .04)], [r * .7, r, r, r * .7], mt, 10)
    for z in (0, -L): m.lathe((-.04, 0, z), X, [(0, eye), (.08, eye)], P['navy'], 12) if eye else m.ball((0, 0, z), r * 1.35, P['navy'], 10, 6)
    return m.build(name)


def parts():
    paints(); sh = shell(); body = join('Body', [sh, details(tree(sh))]); sp, tp, rd = shock(); rt, rr = ram()
    A = dict(Body=body, Cockpit=cockpit(), Slew=slew(), Boom=boom(), Winch=winch(), Slack=slack(), Sheave=sheave(), Hang_1=hang(0), Hang_2=hang(1), Hook=hook(), Shorts=shorts(), Ear=ear(), Tongue=tongue(), Tag=tag(), Beacon=beacon())
    R = dict(WheelF=wheel_f(), WheelR=wheel_r(), Caliper=caliper(), Axle=axle(), Spring=sp, ShockTop=tp, ShockRod=rd, RamTop=rt, RamRod=rr, Link=bar_part('Link', (LINK_A - LINK_B['F']).length, .036, P['yellow'], .05), Shaft=bar_part('Shaft', (SHAFT_A - SHAFT_B['F']).length, .034, P['steel'], 0))
    D = dict(Count_10=counter('Count_10', -.191), Count_1=counter('Count_1', -.437))
    for o in [*A.values(), *R.values()]: print('RESULT', o.name, tri_count(o))
    return A, R, D
