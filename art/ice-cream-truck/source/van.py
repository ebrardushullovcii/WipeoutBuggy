"""SUNDAE DRIVER, the ice cream truck: a waffle hot rod dipped in strawberry sauce. Forward is -Y, metres, origin on the ground between the
axles, at normal ride height. Builds every part once. package.py bakes the paint, places the copies and saves."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

LIFT, DY = .22, .42; C = V((0, DY, LIFT))                    # the buggy's cockpit, moved. Nothing else about it changes
FY, RY = -1.55, 1.50                                         # axles
FX, FR, FW = 1.08, .50, .165; RX, RR, RW = 1.17, .66, .285   # wheel centre x, tyre radius, half width
UP, DN, LOCK, REAR_LOCK = .20, .25, 32, 0
END = {'F': (FY, FX, FR, FW, LOCK), 'R': (RY, RX, RR, RW, REAR_LOCK)}
COIL = .62                                                   # spring length at normal ride height, all four
SPRING_T = {'F': V((.50, FY, FR + .07 + COIL)), 'R': V((.62, RY, RR + .08 + COIL))}; SPRING_B = {'F': V((.50, 0, .07)), 'R': V((.62, 0, .08))}
LINK_A = {'F': V((.34, -.78, .56)), 'R': V((.36, .72, .56))}; LINK_B = {'F': V((.44, .06, -.05)), 'R': V((.50, -.09, -.08))}
SHAFT_A, SHAFT_B = V((0, .74, .60)), V((0, -.30, .02))       # only the rear wheels are driven, so it drifts
BANANA, DRUM, TOMORROW = V((0, -2.10, .60)), V((0, 2.47, 1.52)), V((0, 2.665, .715)); BOX = V((0, 2.27, 1.90)); REEL = [V((x, 2.29, 1.862)) for x in (.135, 0, -.135)]   # hundreds, tens, ones as read from behind
CHEST = V((0, 2.20, 1.62)); TILT = 13                        # the organ leans towards the player
PIPE = [(.86, 43.5, 1.10, .176), (.71, 32, .865, .156), (.56, 21, .643, .138), (.41, 7.8, .445, .118)]          # base x, angle, length, mouth radius; big to small
FLAVOR = ('straw', 'vanilla', 'mint', 'mango'); P = {}; HERO = os.path.join(ART, 'hero-buggy', 'buggy.blend')


def pipe_line(i, s):
    """Foot and direction of a cone. i 0 (big, outside) to 3, s +1 or -1."""
    x, a, L, r = PIPE[i]; d = Matrix.Rotation(radians(-TILT), 3, 'X') @ V((s * sin(radians(a)), 0, cos(radians(a)))); return CHEST + V((s * x, 0, .02)), d, L, r


def paints():
    def add(k, *a, **q): P[k] = Paint('IC ' + k, *a, **q); return P[k]
    add('sauce', 'e81e50', .17, wear=.22, wear_col='ff9fb4', grain=.45, ao=.5)
    w = add('waffle', 'd8892f', .62, wear=.35, wear_col='ffd08a', grain=.5, image='waffle', height='waffle_height', image_scale=.34)
    for s, r in ((1, Y), (-1, -Y)): w.decal('roundel', projector('door%d' % s, (s * .82, .30, .80), r, Z, .46, .46, .3), .4)
    P['sauce'].decal('roundel', projector('door_s1', (.82, .30, .80), Y, Z, .46, .46, .3), .4).decal('roundel', projector('door_s2', (-.82, .30, .80), -Y, Z, .46, .46, .3), .4)
    add('cone', 'e09a3e', .6, wear=.4, wear_col='ffd795', grain=.6, image='waffle', height='waffle_height', image_scale=.20)
    add('vanilla', 'fff0cf', .48, wear=.15, grain=.5, ao=.75, bump=.25, bump_scale=26)
    for k, c in (('straw', 'ff7f95'), ('mint', '93e6c4'), ('mango', 'ffb63d')): add(k, c, .48, wear=.15, grain=.6, ao=.75, bump=.25, bump_scale=26)
    add('cream', 'fff0d2', .34, wear=.4, wear_col='d6b380', grain=.35)
    add('icing', 'fff3dc', .30, wear=.15, grain=.3, ao=.6)
    add('minty', '7fdcc0', .32, wear=.5, wear_col='e6fff4', grain=.5)
    add('choc', '4a2418', .42, wear=.6, wear_col='a5694a', grain=.6)
    add('dark', '1d1212', .75, wear=.2, grain=.4)
    add('cherry', 'd0102f', .10, wear=0, grain=.35, ao=.4)
    add('stem', '6d8a2a', .5, wear=.3, grain=.6)
    add('banana', 'ffce2b', .42, wear=.3, wear_col='8a5a1e', grain=.7).decal('sticker', projector('st', (-.46, -2.62, .60), X, Z, .24, .176, .5), .3)
    add('bruise', '6b4216', .6, wear=.3, grain=1)
    add('steel', 'b9c3c9', .28, .85, wear=.4, grain=.5)
    add('chrome', 'e4e9ea', .12, .95, wear=.15, grain=.2)
    add('gold', 'f2b23a', .24, .75, wear=.4, wear_col='fff0bd', grain=.5)
    add('tire', '2b1a17', .82, wear=.8, wear_col='7a5442', grain=.7, bump=.15, bump_scale=26)
    add('seat', '3b2230', .85, wear=.35, wear_col='6b4456', grain=.7, bump=.1, bump_scale=40)
    add('belt', 'ffc62e', .7, wear=.4, grain=.5)
    add('sign', 'f0386b', .4, wear=.3, wear_col='ffd9c0').decal('sign', projector('sg', (0, 2.66, .985), -X, Z, 1.20, .44, .3), .4)
    add('tomorrow', 'ffc62e', .45, wear=.3).decal('tomorrow', projector('tm', (0, 2.68, .655), -X, Z, .50, .107, .3), .4)
    add('serving', '8fe6cb', .4, wear=.3).decal('serving', projector('sv', BOX + V((0, .08, 0)), -X, Z, .56, .32, .4), .4)
    add('digit', 'fff1d6', .5, wear=0, grain=.1, ao=.2)
    add('plate', 'fff0d2', .5, wear=.3).decal('plate', projector('p', (0, -2.32, .58), X, Z, .40, .173, .4), .3)
    b = add('badge', '4a2418', .4, wear=0, grain=.2)
    for i, x in enumerate((.296, -.296)): b.decal('badge', projector('b%d' % i, C + V((x, .275, 1.551)), X, Z, .125, .125, .1), .3)
    b.decal('badge', projector('b3', C + V((-.299, -.066, 1.148)), -X, V((0, -.5, .87)), .092, .092, .12), .3)
    d = add('dial', '4a2418', .35, wear=0, grain=.1)
    for i, x in enumerate((-.35, -.164, .047, .19)): d.decal('gauge%d' % i, projector('g%d' % i, C + V((x, -.30, 1.059)), -X, Z, .138, .138, .1), .3)
    add('glass', '3f8f9a', .12, .3, wear=0, grain=.2)
    add('lens', '9fe9f0', .12, wear=0, grain=.1, ao=.2)
    for q in list(P.values()): P[q.name[3:]] = q.finish()
    # the reels show their numbers through real UVs, so they get the strip as it is
    m = P['digit']; nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = Paint.img('digits'); u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'strip'; nt.links.new(u.outputs[0], t.inputs[0])
    for a in ('BAKE_COLOR', 'BAKE_SHADE'): nt.links.new(t.outputs[0], nt.nodes[a].inputs[0])
    P['lamp'] = glow('Ice | Lamps', 'fff0c0', 2.0); P['amber'] = glow('Ice | Amber', 'ff9a18', 1.3); P['red'] = glow('Ice | Cherry lamps', 'ff1226', 1.0)
    return P


# ------------------------------------------------------------------ body: a waffle, and the sauce it was dipped in
def well(Q, e, m=.035):
    ay, wx, wr, ww, lock = END[e]; x, y, z = Q; x = np.minimum(np.abs(x) - F(wx), F(0)); y = y - F(ay); d = None; dz = z - np.clip(z, F(wr - DN), F(wr + UP))
    for a in np.linspace(-lock, lock, 9 if lock else 1):
        c, s = cos(radians(a)), sin(radians(a)); u, v = x * F(c) + y * F(s), y * F(c) - x * F(s); r = np.sqrt(v * v + dz * dz) - F(wr + m - .05); b = np.abs(u) - F(ww + .015 + m - .05)
        g = np.sqrt(np.maximum(r, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(r, b), 0) - F(.05); d = g if d is None else np.minimum(d, g)
    return d


def run(st, k=.12):
    """Rounded box section that changes along Y. Stations: y, half width, z low, z high, corner radius."""
    st = np.array(curve(st, 6)); ys = st[:, 0]

    def f(Q):
        x, y, z = Q; yy = np.broadcast_to(y, np.broadcast(x, y, z).shape); hw, lo, hi, r = [np.interp(yy, ys, st[:, i]).astype(F) for i in (1, 2, 3, 4)]
        a = np.abs(x) - hw + r; b = np.abs(z - (lo + hi) / 2) - (hi - lo) / 2 + r; d = np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - r
        return smax(d, np.abs(y - F((ys[0] + ys[-1]) / 2)) - F((ys[-1] - ys[0]) / 2), F(k))
    w = st[:, 1].max(); f.box = (np.array((-w, ys[0], st[:, 2].min())), np.array((w, ys[-1], st[:, 3].max()))); return f


def fender(yc, zc, a, b, x0, x1, cut, k=.16, n=2.35, back=0):
    """Pontoon on both sides. back > 0 stretches the tail into a teardrop."""
    def f(Q):
        x, y, z = Q; u = (y - F(yc)); u = np.where(u > 0, u / F(a * (1 + back)), u / F(a)); v = (z - F(zc)) / F(b); m = F(n)
        d = smax(((np.abs(u) ** m + np.abs(v) ** m) ** (1 / m) - 1) * F(min(a, b)), np.abs(np.abs(x) - F((x0 + x1) / 2)) - F((x1 - x0) / 2), F(k))
        (y0, z0), (y1, z1) = cut; return smax(d, (F(z0) + (y - F(y0)) * F((z1 - z0) / (y1 - y0))) - z, F(.06))
    f.box = (np.array((-x1, yc - a, .4)), np.array((x1, yc + a * (1 + back), zc + b))); return f


CABIN = ((-.655, DY - .62, LIFT + .39), (.655, DY + .625, 3))
HEAD, HDIR = V((.62, -2.17, 1.08)), V((.07, -1, .02)).normalized()


def inside(b, p, m=.012): return all(b[0][i] - m < p[i] < b[1][i] + m for i in range(3))


def drips():
    """How far the sauce ran down, along the outside of the body."""
    rnd = random.Random(5); u, K = -5.0, []
    while u < 6: w = rnd.uniform(.085, .16); K.append((u + w / 2, w, rnd.choice((.05, .09, .15, .21, .28)) * rnd.uniform(.8, 1.15))); u += w
    us = np.arange(-5, 6, .004); y = np.zeros(len(us))
    for c, w, L in K: y = np.maximum(y, L * np.sqrt(np.clip(1 - ((us - c) / (w * .56)) ** 2, 0, 1)) ** .8)
    k = np.hanning(9); return us, np.convolve(y, k / k.sum(), 'same').astype(F)


DU, DL = drips()


def dip(Q):
    x, y, z = Q; s = np.broadcast(x, y, z).shape; yy = np.broadcast_to(y, s); u = yy + np.abs(np.broadcast_to(x, s))
    base = np.interp(yy, (-2.4, -2.1, -1.5, -.75, -.3, .3, .8, 1.5, 2.2, 2.6), (1.02, 1.02, 1.06, 1.04, 1.02, 1.02, 1.12, 1.28, 1.24, 1.20)).astype(F)
    return base - np.interp(u, DU, DL).astype(F) - z


def fields():
    def hole(b, r): c = [(b[0][i] + b[1][i]) / 2 for i in range(3)]; return rbox(c, [(b[1][i] - b[0][i]) / 2 for i in range(3)], r)
    def coil(e): t = SPRING_T[e]; a = cone(V((t.x, t.y, t.z - COIL - .05)), V((t.x, t.y, t.z - .075)), .125, .125); return lambda Q: a((np.abs(Q[0]), Q[1], Q[2]))
    lump = ell((SPRING_T['F'].x, FY, SPRING_T['F'].z - .03), (.20, .30, .17)); dollop = lambda Q: lump((np.abs(Q[0]), Q[1], Q[2]))          # closes the body over the front springs
    core = [(run([(-2.30, .33, .66, 1.12, .17), (-2.10, .40, .70, 1.22, .18), (-1.9, .435, .84, 1.275, .17), (-1.5, .46, .86, 1.33, .15), (-1.1, .485, .80, 1.37, .14), (-.7, .54, .52, 1.40, .13), (-.12, .74, .46, 1.43, .11)], .13), 0),
            (run([(-.36, .77, .46, 1.43, .10), (-.12, .80, .44, 1.24, .10), (.10, .81, .44, 1.13, .10), (.62, .81, .44, 1.13, .10), (.88, .80, .44, 1.30, .10), (1.08, .78, .46, 1.40, .10)], .08), .05),
            (run([(.96, .77, .50, 1.41, .09), (1.12, .77, 1.02, 1.42, .09), (1.9, .77, 1.04, 1.42, .09), (2.22, .78, .64, 1.42, .09), (2.60, .76, .62, 1.38, .10)], .09), .05),
            (fender(-1.62, .84, .74, .50, .66, 1.40, ((-2.4, .86), (-.75, .60)), .17, 2.4, .12), .07), (fender(1.46, .98, .90, .70, .72, 1.54, ((.6, .72), (2.4, .98)), .17, 2.5, .05), .08), (dollop, .12)]
    W0, W1, C0, C1, HC = (lambda Q: well(Q, 'F')), (lambda Q: well(Q, 'R')), coil('F'), coil('R'), hole(CABIN, .06)

    def base(Q, grow=0):
        d = None
        for f, k in core: e = f(Q); d = e if d is None else smin(d, e, k)
        return d - F(grow)

    def beam(Q):        # room for the axles and hubs at full travel
        x, y, z = Q; a = np.maximum(np.maximum(np.abs(y - F(FY)) - F(.15), z - F(.795)), np.abs(x) - F(1.0)); b = np.maximum(np.maximum(np.abs(y - F(RY)) - F(.15), z - F(.995)), np.abs(x) - F(1.0)); c = np.maximum(np.maximum(np.abs(y - F(RY)) - F(.23), z - F(1.055)), np.abs(x) - F(.26)); return np.minimum(np.minimum(a, b), c)

    def cuts(Q): return np.minimum(np.minimum(np.minimum(np.minimum(W0(Q), W1(Q)), np.minimum(C0(Q), C1(Q))), HC(Q)), beam(Q))
    return base, cuts, (W0, W1, C0, C1, beam)


def shell():
    base, cuts, wells = fields(); lo, hi, h = np.array((-1.62, -2.42, .36)), np.array((1.62, 2.72, 1.78)), .0165; ax, Q = grid(lo, hi, h); b, c = base(Q), -cuts(Q); v = dip(Q)
    lip = F(.018) + F(.016) * np.exp(-(np.clip(-v, 0, 9) / F(.035)) ** 2)                           # the sauce is thickest where it stopped running
    waf = smax(b, c, F(.025)); sau = smax(smax(b - lip, v, F(.03)), c, F(.025)); del b, c
    W, S_ = field_mesh('waffle', ax, waf, 0, P['waffle'], normals=False), field_mesh('sauce', ax, sau, 0, P['sauce'], normals=False); at = lambda g, p: sample(ax, g, np.array(p, F).reshape(-1, 3))
    out = []
    for ob, other, own, tris, k in ((W, sau, waf, 6800, 'waffle'), (S_, waf, sau, 11800, 'sauce')):
        me = ob.data; n = len(me.polygons); ct = np.empty(n * 3, F); me.polygons.foreach_get('center', ct); ct = ct.reshape(-1, 3); kill = at(other, ct) < -.022
        bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(kill)[0]], context='FACES'); bm.to_mesh(me); bm.free()
        q = ob.modifiers.new('d', 'DECIMATE'); q.ratio = min(1, tris / (2 * len(me.polygons))); bake_mods(ob); me = ob.data; me.shade_smooth()
        co = np.empty(len(me.vertices) * 3, F); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); g = np.stack([sample(ax, own, co + np.eye(3, dtype=F)[i] * h) - sample(ax, own, co - np.eye(3, dtype=F)[i] * h) for i in range(3)], 1); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-5)
        vn = np.empty(len(co) * 3, F); me.vertices.foreach_get('normal', vn); vn = vn.reshape(-1, 3); bad = (g * vn).sum(1) < .35; g[bad] = vn[bad]; me.normals_split_custom_set_from_vertices(g)
        me.materials.append(P['dark']); ct = np.empty(len(me.polygons) * 3, F); me.polygons.foreach_get('center', ct); ct = ct.reshape(-1, 3); X_ = (ct[:, 0], ct[:, 1], ct[:, 2]); dk = np.min([w(X_) for w in wells], 0) < .02
        nr = np.empty(len(me.polygons) * 3, F); me.polygons.foreach_get('normal', nr); nr = nr.reshape(-1, 3); dk &= ~((nr[:, 0] * np.sign(ct[:, 0]) > .35) & (np.abs(ct[:, 0]) > np.where(ct[:, 1] < 0, FX, RX)))          # the outer skin keeps its paint right up to the arch
        dk |= np.array([inside(CABIN, p) for p in ct]) | (ct[:, 2] < .475); me.polygons.foreach_set('material_index', dk.astype(np.int32)); out.append(ob)
    return out


def tree(obs):
    from mathutils.bvhtree import BVHTree
    v, f = [], []
    for o in obs: k = len(v); v += [p.co.copy() for p in o.data.vertices]; f += [[k + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(v, f)


def cherry(m, c, r, d=Z, mat='cherry', stem=1.5):
    """A cherry with a dimple and a bent stem."""
    d = V(d).normalized(); c = V(c); m.lathe(c, d, [(-r, 0), (-.93 * r, .37 * r), (-.62 * r, .79 * r), (-.1 * r, r), (.42 * r, .93 * r), (.78 * r, .62 * r), (.86 * r, .32 * r), (.70 * r, 0)], P[mat], 18)
    s = d.cross(Y if abs(d.y) < .8 else X).normalized(); q = [c + d * r * a + s * r * b for a, b in ((.68, 0), (1.15, .06), (1.6, .28), (1 + stem * .75, .62))]; m.tube(curve(q, 3), [r * .085] * 9 + [r * .15], P['stem'], 5)


def details(T):
    m = Mesh(); hit = lambda o, d: T.ray_cast(V(o), V(d).normalized())[0]; top = lambda x, y, o=0: hit((x, y, 4), (0, 0, -1)) + V((0, 0, o)); nose = lambda x, z, o=0: (hit((x, -4, z), (0, 1, 0)) or V((x, -2.3, z))) + V((0, -o, 0)); rnd = random.Random(11)
    for s in (-1, 1):
        # headlamps are ice cream cones lying on their side, with the sauce as a lid
        p = V((s * HEAD.x, HEAD.y, HEAD.z)); a = V((s * HDIR.x, HDIR.y, HDIR.z)); side = a.cross(Z).normalized(); up = side.cross(a); r = Matrix.Rotation(s * radians(9), 3, a); side, up = r @ side, r @ up
        m.lathe(p, a, [(-.62, .0), (-.60, .035), (-.02, .172), (.03, .176)], P['cone'], 24); m.lathe(p, a, [(-.03, .176), (-.02, .196), (.05, .200), (.065, .186)], P['cone'], 24, False)
        m.lathe(p, a, [(.04, .188), (.075, .182), (.082, .166), (.06, .156)], P['chrome'], 26, False); m.lathe(p, a, [(.055, .160), (.072, .125), (.078, .096)], P['lamp'], 26); m.lathe(p, a, [(.072, .100), (.092, .096), (.092, .082), (.082, .078)], P['chrome'], 22, False); m.lathe(p, a, [(.078, .084), (.102, .06), (.110, 0)], P['lens'], 18)
        rows = []
        for i in range(7):
            el = radians(24 + 66 * i / 6); R = .222
            rows.append([p + a * (-.03 + .13 * cos(el) * max(0, cos(az)) ** .8 - .045 * (1 - cos(az))) + side * R * cos(el) * sin(az) + up * (R * sin(el) - (.030 * max(0, sin(az * 3.2 + s)) ** 1.5 if i == 0 else 0)) for az in [radians(-112 + 224 * k / 22) for k in range(23)]])
        m.sheet(rows, P['sauce'], -.017)
        q = nose(s * 1.17, 1.00); n = V((s * .35, -1, .1)).normalized(); m.lathe(q - n * .03, n, [(0, .062), (.05, .062), (.06, .054)], P['cream'], 14); m.lathe(q - n * .03, n, [(.05, .052), (.078, .036), (.084, 0)], P['amber'], 12)
        # wafer running boards on chocolate brackets
        m.box((s * .965, -.06, .575), (.165, .70, .035), P['cone'], .018); m.box((s * .965, -.06, .532), (.150, .685, .014), P['icing'], .01); m.box((s * .965, -.06, .500), (.165, .70, .022), P['cone'], .015)
        for yy in (-.5, .38): m.box((s * .82, yy, .50), (.10, .03, .045), P['choc'], .012)
        h = hit((s * 3, .62, 1.02), (-s, 0, 0)); m.box(h + V((s * .02, 0, 0)), (.014, .06, .014), P['chrome'], .008)
        # cherry tail lamps
        q = hit((s * 1.13, 5, 1.24), (0, -1, 0)); m.lathe(q - Y * .03, Y, [(0, .150), (.05, .152), (.075, .125), (.08, .09)], P['chrome'], 22); c = q + Y * .125; m.lathe(c, V((0, .35, 1)), [(-.105, 0), (-.098, .04), (-.066, .083), (-.01, .105), (.045, .098), (.082, .066), (.09, .034), (.074, 0)], P['red'], 18); m.tube(curve([c + V((0, .02, .07)), c + V((s * .01, .04, .13)), c + V((s * .05, .05, .19))], 3), [.009] * 6 + [.016], P['stem'], 5)
        # rolled wafer tailpipes
        m.tube(curve([(s * .52, .98, .74), (s * .56, 1.22, 1.01), (s * .60, 1.75, 1.03), (s * .78, 2.18, .76), (s * 1.0, 2.40, .64), (s * 1.02, 2.60, .64)], 4), .052, P['steel'], 9)
        t0 = V((s * 1.02, 2.40, .64)); m.lathe(t0, Y, [(0, .06), (.01, .095), (.36, .095), (.365, .080), (.30, .07), (.10, .07)], P['cream'], 18, False); m.lathe(t0, Y, [(.12, .0), (.121, .071)], P['dark'], 12)
        for tw in (0, pi): m.tube([t0 + Y * (.02 + .33 * i / 15) + V((cos(tw + i * .62), 0, sin(tw + i * .62))) * .094 for i in range(16)], (.016, .008), P['choc'], 5)
        m.lathe(t0, Y, [(.335, .090), (.345, .108), (.375, .108), (.385, .090)], P['chrome'], 18, closed=True)
        # hood sides: three little chrome pipes of the engine underneath, blowing into the wind
        for i in range(3): q = V((s * .47, -1.02 + i * .16, 1.10)); m.tube(curve([q, q + V((s * .10, .02, .015)), q + V((s * .16, .10, .05))], 3), .034, P['chrome'], 9); m.lathe(q + V((s * .163, .105, .052)), V((s * .5, .8, .3)), [(-.01, .034), (.012, .040), (.014, .026), (-.02, .024)], P['chrome'], 10, False)
    # smile with a waffle iron for a grille
    HWd = .27; hi = lambda x: .905 + .085 * (x / HWd) ** 2; lo = lambda x: .755 + .205 * abs(x / HWd) ** 2.2; xs = np.linspace(-HWd, HWd, 17); fl = lambda x, z, o=0: V((x, nose(x, .90).y - o, z))
    m.sheet([[fl(x, lo(x) + (hi(x) - lo(x)) * k / 4, .010) for x in xs] for k in range(5)], P['dark'], .008); m.tube([fl(x, hi(x), .02) for x in xs] + [fl(x, lo(x), .02) for x in xs[-2:0:-1]], .024, P['chrome'], 8, closed=True)
    for g in np.arange(-.60, .61, .085):
        for w in (1, -1):
            q = [(g + w * t, .90 + t) for t in np.linspace(-.17, .13, 13)]; q = [(x, z) for x, z in q if abs(x) < HWd and lo(x) < z < hi(x)]
            if len(q) > 1: m.tube([fl(x, z, .018 if w > 0 else .025) for x, z in (q[0], q[-1])], .008, P['chrome'], 5)
    # hood: cherry ornament on a swirl of cream, centre crease of cream, sprinkles in the sauce
    h = top(0, -2.02); swirl(m, h - Z * .01, .115, .15); cherry(m, h + Z * .185, .075)
    n_ = 0
    for _ in range(900):
        x, y = rnd.uniform(-1.4, 1.4), rnd.uniform(-2.25, 2.0)
        if n_ >= 84 or (abs(x) < .72 and y > -.35) or (abs(x) < .36 and -1.5 < y < -.7): continue
        g = T.ray_cast(V((x, y, 4)), -Z)
        if not g[0] or g[1].z < .55 or g[0].z < 1.0: continue
        o, nn = g[0], g[1]; t = nn.orthogonal().normalized(); t = Matrix.Rotation(rnd.uniform(0, tau), 3, nn) @ t; L = rnd.uniform(.020, .028); m.tube([o + nn * .004 - t * L, o + nn * .006 - t * L * .8, o + nn * .006 + t * L * .8, o + nn * .004 + t * L], [.004, .0095, .0095, .004], P[rnd.choice(('cream', 'minty', 'belt', 'cream', 'choc'))], 5); n_ += 1
    # chassis
    for s in (-1, 1): m.tube([(s * .33, -2.12, .72), (s * .33, -1.98, .85), (s * .33, -1.12, .85), (s * .34, -.86, .50), (s * .34, .82, .50), (s * .34, 1.06, 1.01), (s * .34, 2.06, 1.01), (s * .34, 2.30, .66), (s * .34, 2.58, .66)], .045, P['cream'], 8)
    for e in 'FR':
        for s in (-1, 1): t = SPRING_T[e]; m.lathe((s * t.x, t.y, t.z + .01), Z, [(0, .11), (.025, .11), (.035, .085)], P['choc'], 14); q = LINK_A[e]; m.box((s * q.x, q.y, q.z), (.04, .04, .05), P['choc'], .012)
    m.box((0, .05, .455), (.62, .92, .03), P['choc'], .025); m.box((0, .60, .57), (.12, .16, .09), P['choc'], .03)
    # tail: counter, sign, spoon bumper
    m.box((0, 2.63, 1.300), (.80, .130, .028), P['cone'], .016); m.box((0, 2.635, 1.262), (.785, .118, .012), P['icing'], .008); m.box((0, 2.62, 1.235), (.77, .11, .016), P['cone'], .010)
    for x in (-.62, 0, .62): m.box((x, 2.62, 1.18), (.025, .07, .05), P['choc'], .012)
    m.box((0, 2.635, .985), (.61, .024, .228), P['sign'], .02)
    for x in (-.55, .55):
        for z in (.80, 1.17): m.bolt((x, 2.66, z), Y, .014, P['steel'])
    q = curve([(-.98, 2.70, .56), (-.6, 2.785, .52), (0, 2.80, .515), (.42, 2.79, .52)], 4); m.tube(q, [(.022, .040)] * 2 + [(.020, .030)] * (len(q) - 2), P['chrome'], 10, axis=Z); c = V((.72, 2.775, .53)); m.loft([(c + V((-.32, .012, -.008)), Z * .024, Y * .016), (c + V((-.24, .02, 0)), Z * .075, Y * .022), (c + V((-.08, .03, .01)), Z * .118, Y * .034), (c + V((.08, .025, .01)), Z * .112, Y * .032), (c + V((.18, .01, .01)), Z * .070, Y * .02), (c + V((.225, 0, .01)), Z * .012, Y * .008)], P['chrome'], 14)
    for s in (-1, 1): m.tube([(s * .34, 2.50, .66), (s * .34, 2.76, .53)], .036, P['choc'], 8)
    m.box((0, 2.83, .52), (.06, .05, .045), P['steel'], .012); m.lathe((0, 2.86, .555), Z, [(0, .02), (.03, .02), (.045, .034), (.07, .04), (.095, .03), (.103, 0)], P['chrome'], 12)
    # front plate and banana hinge
    m.box((0, -2.30, .58), (.21, .010, .093), P['plate'], .008); m.box((0, -2.25, .60), (.05, .05, .03), P['choc'], .01)
    organ(m); return m.build('details')


def swirl(m, c, r, h, mat='icing', turns=2.6, n=46):
    """Whipped cream: a ridged heap that turns as it rises."""
    c = V(c); rows = []
    for i in range(11):
        t = i / 10; rad = r * (1 - t) ** .72; row = []
        for j in range(20): a = tau * j / 20; g = 1 + .16 * cos(5 * (a - t * turns * 2.2)); row.append(c + V((cos(a) * rad * g, sin(a) * rad * g, h * t)))
        rows.append(row)
    k = len(m.v); m.v += [p for r_ in rows for p in r_]
    for i in range(10):
        for j in range(20): m.face([k + i * 20 + j, k + i * 20 + (j + 1) % 20, k + (i + 1) * 20 + (j + 1) % 20, k + (i + 1) * 20 + j], P[mat])


def organ(m):
    """Eight waffle cones on a wind chest, a pinned drum in front of them and the NOW SERVING box in the middle."""
    c = CHEST; m.box(c + V((0, 0, -.09)), (1.00, .115, .105), P['cream'], .045); m.box(c + V((0, 0, .015)), (1.02, .125, .018), P['gold'], .012)
    for s in (-1, 1): m.box((s * .70, c.y, 1.46), (.10, .10, .07), P['choc'], .02); m.lathe(V((s * .70, DRUM.y, DRUM.z)), X * s, [(-.035, .07), (.0, .13), (.04, .13), (.055, .09), (.06, 0)], P['gold'], 20); m.box((s * .71, DRUM.y, 1.41), (.03, .06, .10), P['gold'], .015)
    for i in range(4):
        for s in (-1, 1):
            p, d, L, r = pipe_line(i, s); m.lathe(p, d, [(-.03, .055), (.01, .062), (.035, .048)], P['gold'], 14); m.lathe(p, d, [(.02, .030), (L - .13, r * .80)], P['cone'], 20, False)
            m.lathe(p, d, [(L - .15, r * .80), (L - .135, r * .97), (L - .02, r * 1.10), (L, r * 1.08), (L - .005, r * .92), (L - .10, r * .80)], P['cone'], 20, False); m.lathe(p, d, [(L - .10, r * .82), (L - .099, 0)], P['dark'], 14)
            w = lambda q: .030 + (r * .80 - .030) * (q - .02) / (L - .15); m.lathe(p, d, [(q, w(q) + h) for q, h in ((L * .42, -.006), (L * .43, .009), (L * .475, .009), (L * .485, -.006))], P['cream'], 18, closed=True)
    # the ticket window
    b = BOX; m.box(b, (.285, .062, .165), P['serving'], .03)
    for s in (-1, 1): m.tube([(s * .17, b.y, 1.63), (s * .17, b.y, b.z - .15)], .022, P['gold'], 8)
    m.loft([(b + V((-.31, 0, .165)), Y * .085, Z * .012), (b + V((.31, 0, .165)), Y * .085, Z * .012)], P['cone'], 8, True, .6); swirl(m, b + V((0, 0, .17)), .062, .075); cherry(m, b + V((0, 0, .272)), .04)


def scoop(i):
    """One ball of ice cream with its frilly skirt, at its own origin: the mouth of the cone. Local Z is the way it jumps."""
    r = PIPE[i][3] * 1.13; m = Mesh(); rnd = random.Random(40 + i); N = 24; ph = [rnd.uniform(0, tau) for _ in range(4)]; rows = []
    for t, z, w in ((0, -.42, .55), (1, -.20, .86), (2, -.10, 1.05), (3, .0, 1.10), (4, .08, 1.02), (5, .20, .96), (6, .42, 1.0), (7, .72, .94), (8, 1.0, .76), (9, 1.2, .50), (10, 1.30, .22), (11, 1.325, 0)):
        row = []
        for j in range(N):
            a = tau * j / N; f = 1 + (.05 * sin(5 * a + ph[0]) + .03 * sin(9 * a + ph[1])) * (1 if 2 <= t <= 3 else .25 if t < 8 else 0) + (.02 * sin(3 * a + ph[2] + t) if 4 < t < 11 else 0); row.append(V((cos(a) * r * w * f, sin(a) * r * w * f, r * (z + (.05 * sin(5 * a + ph[3]) if 2 <= t <= 4 else 0)))))
        rows.append(row)
    k = len(m.v); m.v += [p for q in rows for p in q]; mt = P[FLAVOR[i]]
    for a in range(11):
        for j in range(N):
            q = [k + a * N + j, k + a * N + (j + 1) % N, k + (a + 1) * N + (j + 1) % N, k + (a + 1) * N + j]
            m.face(q[:3] if a == 10 else q, mt)
    if i == 0: cherry(m, (0, 0, r * 1.36), r * .30)
    if i in (1, 3):
        for _ in range(12):
            a, e = rnd.uniform(0, tau), rnd.uniform(.35, 1.4); n = V((cos(a) * cos(e), sin(a) * cos(e), sin(e))); o = V((0, 0, r * .33)) + n * r * 1.0; t = (Matrix.Rotation(rnd.uniform(0, tau), 3, n) @ n.orthogonal().normalized()) * .021; m.tube([o - t, o - t * .7, o + t * .7, o + t], [.004, .009, .009, .004], P[rnd.choice(('sauce', 'choc', 'minty', 'belt') if i == 1 else ('sauce', 'cream', 'choc'))], 5)
    if i == 2:
        for _ in range(9): a, e = rnd.uniform(0, tau), rnd.uniform(.2, 1.35); n = V((cos(a) * cos(e), sin(a) * cos(e), sin(e))); m.box(V((0, 0, r * .33)) + n * r * .97, (.017, .017, .012), P['choc'], .004, n.to_track_quat('Z', 'Y').to_matrix())
    o = m.build('Scoop%d' % (i + 1)); o.data.validate(); return o


def drum():
    """Music box drum, centred on its axle. The pins are sprinkles."""
    m = Mesh(); m.lathe((0, 0, 0), X, [(-.64, .10), (-.625, .118), (.625, .118), (.64, .10)], P['minty'], 24)
    for x in (-.60, .60): m.lathe((x, 0, 0), X, [(-.02, .115), (-.015, .134), (.015, .134), (.02, .115)], P['gold'], 24, closed=True)
    for k in range(8):
        for st, note in TUNE:
            if note == k: a = tau * st / STEPS; o = V((-.525 + .15 * k, cos(a) * .118, sin(a) * .118)); n = V((0, cos(a), sin(a))); m.tube([o - X * .030 + n * .012, o - X * .022 + n * .014, o + X * .022 + n * .014, o + X * .030 + n * .012], [.006, .016, .016, .006], P[('sauce', 'cream', 'choc', 'belt')[k % 4]], 6)
    return m.build('Drum')


# the truck's own bell tune from the sound list, then an answer. (step, pipe), pipes 0 low to 7 high: c#5 e5 f#5 a5 b5 c#6 e6 f#6. One step is a sixth of a second
STEPS = 32; TUNE = [(0, 3), (1, 1), (2, 2), (3, 5), (4.5, 4), (5.5, 3), (8, 4), (9, 2), (10, 3), (11, 6), (12.5, 5), (13.5, 4), (16, 3), (17, 1), (18, 2), (19, 5), (20.5, 7), (21.5, 6), (23, 5), (24, 4), (25, 5), (26, 4), (27, 2), (28.5, 1), (29, 0), (30.5, 3)]
NOTE_PIPE = [(0, -1), (0, 1), (1, -1), (1, 1), (2, -1), (2, 1), (3, -1), (3, 1)]          # which cone sings which note: big ones are low


def reel():
    """Number wheel. Turned by 36 degrees per digit about X. Shows 0 to the back when it is not turned."""
    m = Mesh(); r, w, n = .098, .058, 20; k = len(m.v)
    for s in (-1, 1): m.v += [V((s * w, cos(tau * j / n) * r, sin(tau * j / n) * r)) for j in range(n)]
    for j in range(n): m.face([k + j, k + (j + 1) % n, k + n + (j + 1) % n, k + n + j], P['digit'])
    for s in (-1, 1): m.lathe((s * w, 0, 0), X * s, [(0, r), (.005, r * .98), (.006, 0)], P['gold'], n)
    o = m.build('Reel'); uv = o.data.uv_layers.new(name='strip').data
    for p in o.data.polygons:
        if o.data.materials[p.material_index] is not P['digit']: continue
        A = [math.atan2(o.data.vertices[v].co.z, o.data.vertices[v].co.y) / tau for v in p.vertices]; A = [a + 1 if max(A) - a > .5 else a for a in A]
        for l, a in zip(p.loop_indices, A): uv[l].uv = (.5 - o.data.vertices[o.data.loops[l].vertex_index].co.x / w * .5, .95 + a)          # from behind, +X is on the left
    return o


def banana():
    m = Mesh(); q = curve([(-1.02, -2.36, .90), (-.96, -2.41, .82), (-.72, -2.545, .665), (-.38, -2.615, .575), (0, -2.64, .55), (.38, -2.615, .575), (.72, -2.545, .665), (.95, -2.42, .80), (1.02, -2.37, .88), (1.075, -2.33, .98)], 3); n = len(q); rad = [.045, .055, .068, .082, .095, .105, .112] + [.118] * (n - 15) + [.112, .100, .082, .062, .046, .038, .034, .036]
    rows = []; axes = []
    for i, p in enumerate(q): d = (V(q[min(i + 1, n - 1)]) - V(q[max(i - 1, 0)])).normalized(); u = (V((0, -.55, -.83)) - d * V((0, -.55, -.83)).dot(d)).normalized(); axes.append((V(p), u, d.cross(u)))
    k = len(m.v); K = 15
    for (p, u, v), r in zip(axes, rad):
        for j in range(K): a = tau * j / K; f = 1 + .055 * cos(5 * a); m.v.append(p + u * cos(a) * r * f + v * sin(a) * r * f)
    for i in range(n - 1):
        for j in range(K): m.face([k + i * K + j, k + i * K + (j + 1) % K, k + (i + 1) * K + (j + 1) % K, k + (i + 1) * K + j], P['bruise'] if i < 1 or i > n - 4 else P['banana'])
    m.face([k + j for j in range(K)][::-1], P['bruise'], True); m.face([k + (n - 1) * K + j for j in range(K)], P['bruise'], True)
    # held by two ice cream tongs
    for s in (-1, 1):
        c = V((s * .34, -2.62, .575)); m.tube([(s * .30, BANANA.y, BANANA.z), (s * .30, -2.38, .60), (s * .33, -2.50, .585)], .034, P['chrome'], 9); m.lathe((s * .24, BANANA.y, BANANA.z), X, [(0, .055), (.12, .055)], P['choc'], 12)
        m.tube([c + V((s * .02 * sin(t), 0, 0)) + (Y * cos(t) + Z * sin(t)) * .134 for t in [tau * i / 18 for i in range(18)]], (.013, .034), P['chrome'], 6, axis=X, closed=True)
    m.tube([(-.30, -2.30, .60), (.30, -2.30, .60)], .026, P['chrome'], 8); o = m.build('Banana'); return o


def tomorrow():
    m = Mesh(); t = TOMORROW; m.box((0, 2.665, .655), (.255, .010, .056), P['tomorrow'], .008)
    for s in (-1, 1): m.tube([(s * .19, 2.665, .705), (s * .19, 2.665, .765)], .007, P['steel'], 5)
    return m.build('Tomorrow')


def cockpit():
    """The buggy's own seats, wheel, dash and belts, plus its cage bar for bar. Only colours and what sits outside the drivers' space are new."""
    with bpy.data.libraries.load(HERO) as (a, b): b.objects = ['Flight deck']
    ob = b.objects[0]; bpy.context.scene.collection.objects.link(ob)
    MAP = {'03': 'choc', '13': 'seat', '12': 'minty', '05': 'choc', '07': 'dark', '14': 'belt', '04': 'steel', '10': 'cherry', '20': 'badge', '21': 'dial', '06': 'chrome', '08': 'gold'}
    me = ob.data; ks = [q.name[:2] for q in me.materials]; idx = [p.material_index for p in me.polygons]; me.materials.clear(); names = sorted(set(MAP.values()))
    for k in names: me.materials.append(P[k])
    me.polygons.foreach_set('material_index', [names.index(MAP[ks[i]]) for i in idx]); me.transform(ob.matrix_world); ob.matrix_world = Matrix.Identity(4)
    g = ob.vertex_groups.new(name='far'); g.add([v.index for v in me.vertices if v.co.x > .02 and v.co.y > -.25], 1, 'REPLACE'); d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = .74; d.vertex_group = 'far'; d.vertex_group_factor = 1; bake_mods(ob); ob.vertex_groups.clear(); ob.data.transform(Matrix.Translation(C)); ob.name = 'deck'
    m = Mesh()

    def bar(pts, r, mt, fil, n=10):
        pts = [V(p) for p in pts]; q = [pts[0]]
        for a, b_, c in zip(pts, pts[1:], pts[2:]): u, w = a - b_, c - b_; f = min(fil, u.length * .48, w.length * .48); s0, e0 = b_ + u.normalized() * f, b_ + w.normalized() * f; q += [s0 * (1 - t) ** 2 + b_ * 2 * t * (1 - t) + e0 * t * t for t in (0, .33, .67, 1)]
        m.tube([C + p for p in q + [pts[-1]]], r, mt, n)
    N, K = P['cream'], P['sauce']
    for j in (-1, 1):
        bar([(j * .592, .532, .557), (j * .611, .508, 1.137), (j * .534, .384, 1.874), (j * .364, .375, 1.949), (0, .375, 1.949)], .054, N, .123); bar([(j * .579, -.552, .726), (j * .595, -.533, 1.189), (j * .517, -.21, 1.803), (j * .495, -.114, 1.897), (j * .532, .39, 1.9)], .045, N, .095); bar([(j * .555, .411, 1.768), (j * .609, .576, 1.737), (j * .648, 1.243, 1.225)], .044, N, .12)
        m.tube([C + V((j * .6, .468, 1.376)), C + V((j * .567, .426, 1.626))], .063, K, 12)
        for A, B, r in (((j * .58, -.533, 1.17), (j * .566, -.472, 1.315), .056), ((j * .642, 1.09, 1.344), (j * .647, 1.18, 1.275), .056)): m.tube([C + V(A), C + V(B)], r, P['choc'], 12)
        bar([(j * .59, -.45, 1.321), (j * .742, -.438, 1.321), (j * .788, -.421, 1.389)], .016, P['chrome'], .036); c = C + V((j * .79, -.43, 1.44)); m.lathe(c, V((j * .22, 1, 0)), [(-.10, .02), (-.07, .06), (0, .085), (.03, .088), (.04, .078)], P['minty'], 16); m.lathe(c, V((j * .22, 1, 0)), [(.036, .076), (.040, 0)], P['chrome'], 14)
        for k in (-1, 1): m.box(C + V((j * .296 + k * .109, .49, 1.26)), (.033, .05, .10), P['belt'], .008, (-.45, 0, 0))
    for a, b_, r, mt in (((-.519, -.202, 1.815), (.519, -.202, 1.815), .044, N), ((-.588, .49, 1.192), (.588, .49, 1.192), .043, P['choc']), ((-.572, -.513, 1.228), (.572, -.513, 1.228), .035, P['choc'])): m.tube([C + V(a), C + V(b_)], r, mt, 10)
    rows = [[], [], []]
    for i in range(17):
        t = (i - 8) / 8; x = t * .579; y = -.584 + .052 * t * t
        for r_, q in zip(rows, ((x, y, 1.15), (x, y + .045, 1.27), (x, y + .09, 1.343 - .04 * t * t))): r_.append(C + V(q))
    m.sheet(rows, P['glass'], .012); m.tube([p + V((0, 0, .004)) for p in rows[2]], .016, P['chrome'], 7); m.tube(rows[0], .022, P['choc'], 7)
    awning(m); return join('Cockpit', [ob, m.build('cage')])


ROOF = C.z + 2.085


def awning(m):
    """Striped sun roof with a scalloped brim. The brim sticks out instead of hanging down, so no driver's scarf meets it."""
    NS, NT = 9, 6; U, W = NS * 4, NT * 4; yc = DY + .03; bump = lambda q: abs(sin(q * pi)) ** .6
    def pt(i, j):
        s, t = i / U * 2 - 1, j / W * 2 - 1; k = lambda v: max(0, abs(v) - .80) / .20; x = s * (.78 + .075 * bump(j / 4) * k(s)); y = yc + t * (.50 + .085 * bump(i / 4) * k(t)); return V((x, y, ROOF - .020 * s * s - .012 * t * t - .014 * max(k(s), k(t)) ** 1.6))
    G = [[pt(i, j) for i in range(U + 1)] for j in range(W + 1)]; k = len(m.v); n = U + 1; o = n * (W + 1); m.v += [p for r in G for p in r] + [p - Z * .026 for r in G for p in r]; I = lambda j, i: k + j * n + i
    for j in range(W):
        for i in range(U): a = [I(j, i), I(j, i + 1), I(j + 1, i + 1), I(j + 1, i)]; mt = P['sauce' if (i // 4) % 2 == 0 else 'cream']; m.face(a, mt); m.face([q + o for q in a[::-1]], P['cream'])
    for j in range(W):
        for i, f in ((0, 0), (U, 1)): a = [I(j, i), I(j + 1, i), I(j + 1, i) + o, I(j, i) + o]; m.face(a[::-1] if f else a, P['cream'], True)
    for i in range(U):
        for j, f in ((0, 1), (W, 0)): a = [I(j, i), I(j, i) + o, I(j, i + 1) + o, I(j, i + 1)]; m.face(a if f else a[::-1], P['sauce' if (i // 4) % 2 == 0 else 'cream'], True)
    m.box((0, yc, ROOF + .006), (.30, .30, .010), P['gold'], .008)
    for x in (-.55, .55): m.box((x, yc, ROOF - .012), (.13, .20, .012), P['gold'], .008)
    for x in (-.5, .5):
        for y in (-.12, .36): m.box((x, DY + y, ROOF - .055), (.02, .02, .045), P['choc'], .006)


def aim(a, b): return (V(a) - V(b)).to_track_quat('Z', 'Y').to_matrix().to_4x4()


# ------------------------------------------------------------------ running gear, each built at its own origin
def wheel(e):
    """Left-hand wheel, outside is +X, centred on its hub. A chocolate doughnut with vanilla icing and sprinkles."""
    _, _, R, w, _ = END[e]; rim = .56 * R if e == 'R' else .58 * R; m = Mesh(); T_ = P['tire']; rnd = random.Random(3 if e == 'F' else 4); h = R * .072
    c = R - h; m.lathe((0, 0, 0), X, [(-w * .84, rim), (-w * .97, rim + .05), (-w, (rim + c) / 2), (-w * .94, c - .045), (-w * .78, c - .010), (0, c + .004), (w * .78, c - .010), (w * .94, c - .045), (w, (rim + c) / 2), (w * .97, rim + .05), (w * .84, rim)], T_, 34, False)
    n = 19 if e == 'R' else 17
    for i in range(n):
        for sx in (1, -1):
            a0 = tau * (i + (.5 if sx < 0 else 0)) / n; rows = []
            for x, da, dr in ((.02, 0, 0), (.45, .10, -.002), (.80, .17, -.012), (.985, .19, -.05), (1.03, .195, -.105)):
                a = a0 + da * (.8 if e == 'F' else 1); o, t = V((0, sin(a), cos(a))), V((0, cos(a), -sin(a))); k = max(0, (x - .8) / .2); u = (o * (1 - min(k, 1)) + X * sx * min(k, 1)).normalized(); rows.append((V((sx * x * w, 0, 0)) + o * (R + dr - h * .55 * (1 - min(k, 1))), t * R * (.074 if x < 1 else .055), u * h * (.62 if x < 1 else .25)))
            m.loft(rows, T_, 6, True, .62)
    # icing with a wavy edge
    N = 44; ph = rnd.uniform(0, tau); edge = lambda a: (rim + c) / 2 + .040 * R / .5 + .022 * sin(7 * a + ph) + .012 * sin(11 * a + 1); rows = []
    for q, dx in ((0, -.02), (.12, .022), (.5, .034), (.86, .024), (1, -.006)): rows.append([V((w * (1 if .1 < q < .95 else .97) + dx, sin(a) * (rim + .012 + (edge(a) - rim - .012) * q), cos(a) * (rim + .012 + (edge(a) - rim - .012) * q))) for a in [tau * j / N for j in range(N)]])
    k = len(m.v); m.v += [p for r in rows for p in r]
    for i in range(4):
        for j in range(N): m.face([k + i * N + j, k + (i + 1) * N + j, k + (i + 1) * N + (j + 1) % N, k + i * N + (j + 1) % N], P['icing'])
    for i in range(26 if e == 'R' else 20): a = tau * (i + rnd.uniform(-.3, .3)) / (26 if e == 'R' else 20); r = rim + .02 + (edge(a) - rim - .04) * rnd.uniform(.25, .8); o = V((w + .034, sin(a) * r, cos(a) * r)); t = (Y * cos(q_) + Z * sin(q_)) * .021 if (q_ := rnd.uniform(0, tau)) is not None else 0; m.tube([o - t, o - t * .75, o + t * .75, o + t], [.004, .010, .010, .004], P[('sauce', 'minty', 'choc', 'belt')[i % 4]], 5)
    # mint smoothie rim, chrome lip, five holes, whipped cream and a cherry for a hub cap
    m.lathe((0, 0, 0), X, [(-w * .85, rim), (-w * .7, rim * .9), (w * .3, rim * .88), (w * .72, rim * .94), (w * .90, rim + .004)], P['minty'], 28, False); m.lathe((0, 0, 0), X, [(w * .84, rim - .012), (w * .96, rim - .006), (w * .985, rim + .012), (w * .90, rim + .016)], P['chrome'], 28, False)
    m.lathe((0, 0, 0), X, [(w * .30, rim * .90), (w * .44, rim * .72), (w * .58, rim * .42), (w * .60, 0)], P['minty'], 24)
    for i in range(5): a = tau * i / 5; d = V((.35, sin(a), cos(a))).normalized(); o = V((w * .47, sin(a) * rim * .66, cos(a) * rim * .66)); m.lathe(o - X * .01, V((1, sin(a) * .45, cos(a) * .45)), [(0, rim * .155), (.012, rim * .150), (.013, 0)], P['dark'], 12); m.lathe(o, V((1, sin(a) * .45, cos(a) * .45)), [(-.005, rim * .15), (.012, rim * .19), (.02, rim * .17), (.01, rim * .145)], P['chrome'], 12, False)
    k0 = len(m.v); swirl(m, (0, 0, 0), rim * .36, .075); cherry(m, (0, 0, .105), rim * .155 + .012)
    for i in range(k0, len(m.v)): p = m.v[i]; m.v[i] = V((w * .60 + p.z, p.x, p.y))
    return m.build('Wheel_' + e)


def caliper(e):
    w, rim = END[e][3], END[e][2] * .57; m = Mesh(); m.lathe((0, 0, 0), X, [(-w - .10, .08), (-w * .8, .11), (.0, .11), (w * .25, .08)], P['choc'], 14); m.lathe((0, 0, 0), X, [(-w * .55, rim * .74), (-w * .53, rim * .76), (-w * .36, rim * .76), (-w * .34, rim * .74)], P['steel'], 24); m.box((-w * .45, rim * .60, rim * .2), (.05, .055, .085), P['cherry'], .02, (-.35, 0, 0)); return m.build('Caliper_' + e)


def axle(e):
    m = Mesh(); N = P['cream']; ax, wx, r, w, _ = END[e]; L = .80 if e == 'F' else wx - w - .02
    if e == 'F':        # dropped beam, like a proper hot rod
        q = curve([(-L, 0, 0), (-.72, 0, -.03), (-.55, 0, -.02), (0, 0, -.02), (.55, 0, -.02), (.72, 0, -.03), (L, 0, 0)], 3); m.tube(q, (.030, .058), N, 10, axis=Y, k=.7); m.tube([(-L + .06, .15, -.02), (L - .06, .15, -.02)], .018, P['chrome'], 7)
    else:
        m.lathe((0, 0, 0), X, [(-L, .06), (-.26, .07), (-.16, .15), (.16, .15), (.26, .07), (L, .06)], N, 14); m.ball((0, .02, 0), (.165, .175, .165), P['cherry'], 18, 9); m.lathe((0, 0, .01), -Y, [(.12, .09), (.22, .06), (.30, .05), (.31, .03)], N, 12)
    b = SPRING_B[e]; q = LINK_B[e]
    for s in (-1, 1): m.lathe((s * b.x, 0, b.z - .045), Z, [(0, .07), (.022, .112), (.042, .112), (.05, .08)], P['choc'], 14); m.box((s * q.x, q.y * .7, q.z + .01), (.035, abs(q.y) * .5 + .03, .045), P['choc'], .012)
    return m.build('Axle_' + e)


def shock():
    m = Mesh(); a, b, n, tr = .04, COIL - .055, 7, 11; m.tube([V((.085 * cos(tau * n * i / (n * tr)), .085 * sin(tau * n * i / (n * tr)), -(a + (b - a) * i / (n * tr)))) for i in range(n * tr + 1)], .0195, P['sauce'], 6, axis=Z); sp = m.build('Spring')
    m = Mesh(); m.lathe((0, 0, 0), -Z, [(-.02, .03), (0, .045), (.27, .045), (.285, .05), (.36, .05), (.375, .036)], P['minty'], 12); m.lathe((0, 0, 0), -Z, [(.008, .045), (.01, .10), (.032, .10), (.036, .045)], P['choc'], 14, closed=True); tp = m.build('ShockTop')
    m = Mesh(); m.lathe((0, 0, 0), Z, [(0, .028), (.49, .028), (.493, 0)], P['chrome'], 10); m.lathe((0, 0, 0), Z, [(-.006, .035), (-.004, .10), (.02, .104), (.023, .035)], P['choc'], 14, closed=True); return sp, tp, m.build('ShockRod')


LINK, SHAFT = .72, .50


def bar_part(name, L, r, mt, eye):
    m = Mesh(); m.tube([(0, 0, -.03), (0, 0, -.07), (0, 0, -L + .07), (0, 0, -L + .03)], [r * .7, r, r, r * .7], mt, 9)
    for z in (0, -L): m.lathe((-.03, 0, z), X, [(0, eye), (.06, eye)], P['choc'], 10) if eye else m.ball((0, 0, z), r * 1.35, P['choc'], 9, 5)
    return m.build(name)


def parts():
    paints(); W, S_ = shell(); d = details(tree([W, S_])); print('RESULT waffle', tri_count(W), 'sauce', tri_count(S_), 'details', tri_count(d)); body = join('Body', [W, S_, d]); sp, tp, rd = shock()
    A = dict(Body=body, Cockpit=cockpit(), Banana=banana(), Tomorrow=tomorrow())
    R = dict(Wheel_F=wheel('F'), Wheel_R=wheel('R'), Caliper_F=caliper('F'), Caliper_R=caliper('R'), Axle_F=axle('F'), Axle_R=axle('R'), Spring=sp, ShockTop=tp, ShockRod=rd, Link=bar_part('Link', LINK, .032, P['cream'], .042), Shaft=bar_part('Shaft', SHAFT, .034, P['steel'], 0), Drum=drum(), Reel=reel(), **{'Scoop%d' % (i + 1): scoop(i) for i in range(4)})
    for o in [*A.values(), *R.values()]: print('RESULT', o.name, tri_count(o))
    return A, R
