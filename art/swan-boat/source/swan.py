"""NOT A DUCK, the swan pedal boat. Forward is -Y, metres, origin on the ground between the axles, at normal ride height.
Builds every part once, where it belongs. package.py bakes the paint, place.py puts the copies in place and moves them."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

LIFT, DY = .24, .22                       # the buggy's steering wheel and driver, moved up and back. Nothing else about them changes
C = V((0, DY, LIFT))
AY, WX, WR, WW = 1.32, .72, .26, .080     # wheels: distance of the axles from the middle, centre x, radius, half width
UP, DN, LOCK = .12, .14, 28               # travel from normal ride height, steering in degrees
NECK = curve([(-1.50, 1.00, .46), (-1.62, 1.28, .345), (-1.715, 1.54, .250), (-1.715, 1.80, .198), (-1.625, 2.05, .172), (-1.535, 2.28, .160), (-1.545, 2.50, .168)], 8)      # y, z and radius, from the chest to the head
J1, J2, J3 = 20, 29, 38; N1, N2, N3 = [V((0, NECK[i][0], NECK[i][1])) for i in (J1, J2, J3)]          # its three joints
HEAD = V((0, -1.67, 2.62)); JAW = V((0, -1.87, 2.535)); CROWN = V((0, -1.625, 2.815)); EYE = V((.148, -1.812, 2.672)); ER = .108
SHOULDER = V((1.142, -.40, 1.00)); WRIST = V((.92, -.03, 0))                      # wing: on the body, and in the wing's own space
CRANK = V((0, -.68, 1.235)); TAIL = V((0, 1.62, 1.25)); SIGN = V((-.19, 2.245, 1.06)); ROPE = V((.25, 2.15, .62)); HOOP_Y = 1.14
AERIAL = V((.76, HOOP_Y, 1.62)); TIP = V((0, -2.40, 2.49))          # where the little aerial is clamped on the hoop, and the end of the beak
P = {}; HERO = os.path.join(ART, 'hero-buggy', 'buggy.blend')
OUTLINE = curve([(0, -1.01), (.28, -.975), (.44, -.82), (.52, -.50), (.595, -.10), (.63, .35), (.61, .80), (.42, .985), (0, 1.02), (-.42, .985), (-.61, .80), (-.63, .35), (-.595, -.10), (-.52, -.50), (-.44, -.82), (-.28, -.975)], 5, True)     # the cockpit from above


def STICKER(s): n = V((s * .75, -.20, .60)).normalized(); r_ = Z.cross(n).normalized(); return V((s * .80, -1.13, 1.09)), r_, n.cross(r_)          # flat on the shoulder: place, right, up


def paints():
    def add(k, *a, **q): P[k] = Paint('SW ' + k, *a, **q); return P[k]
    WAVE = (.045, 1.55, .9)
    shell_ = add('shell', 'fff2dd', .24, wear=.35, grain=.32, wear_col='d9b98e', ao=.5)
    shell_.chips('b98f63', 1.0); shell_.bands([(.905, 'ff9a2e'), (.868, 'ffd27a'), (.838, '12968c')], WAVE)
    for s, r in ((1, Y), (-1, -Y)):
        shell_.decal('notaduck', projector('duck%d' % s, (s * .95, 0, .655), r, V((s * .30, 0, 1)), 1.56, .235, .5), .35)
        shell_.decal('returnby', projector('ret%d' % s, *STICKER(s), .31, .24, .4), .2)
    for a in (-1, 1):
        for b in (-1, 1): shell_.spot((a * (WX - .02), b * AY, .50), .72, 1.0, '10151f', .97, (1 / .20, 1 / .37, 1 / .36))          # the dark inside the wheel wells
    shell_.decal('number', projector('no', (0, -2.00, 1.25), X, V((0, .75, 1)), .34, .30, .7), .25)
    shell_.decal('plumes', projector('pl', (0, 1.62, 1.5), -X, -Y, 1.9, 1.15, 1.0), .35)
    [shell_.decal('plumes', projector('pf%d' % s, (s * .55, -1.62, 1.28), V((-s * .72, -.68, 0)) * -1, V((-s * .30, .25, .9)), .95, .75, .7), .3) for s in (-1, 1)]
    add('feather', 'fff4e2', .30, wear=.3, grain=.3, wear_col='d9b98e', ao=.75).chips('b98f63', .35)
    add('dash', 'fff4e2', .30, wear=.08, grain=.3, wear_col='d9b98e', ao=.75).chips('b98f63', .2)
    w = add('wing', 'fff4e2', .30, wear=.3, grain=.3, wear_col='d9b98e', ao=.8); w.chips('b98f63', .35); w.spot((.46, -1.02, 0), 1.292, 1.298, 'ff6a4a', inside=False, scale=(.55, 1, 0))
    w = add('hand', 'fff4e2', .30, wear=.3, grain=.3, wear_col='d9b98e', ao=.8); w.chips('b98f63', .35); w.spot(WRIST + V((.02, -.33, 0)), .680, .686, 'ff6a4a', inside=False, scale=(1, 1, 0))
    t = add('tail', 'fff4e2', .30, wear=.3, grain=.3, wear_col='d9b98e', ao=.8); t.spot(TAIL, .435, .441, 'ff6a4a', inside=False)
    h = add('head', 'fff6e6', .24, wear=.12, grain=.2, wear_col='d9b98e', ao=.5); [h.spot((s * .205, -1.79, 2.545), .02, .085, 'ff9c86', .62) for s in (-1, 1)]
    h.chips('b98f63', .15)
    add('neck', 'fff4e2', .24, wear=.15, grain=.3, wear_col='d9b98e', ao=.5).chips('b98f63', .55)
    add('bill', 'ff6a2c', .22, wear=.25, grain=.5, wear_col='ffc089', ao=.5)
    add('mouth', '6d1424', .5, wear=0); add('tongue', 'ff7d86', .3, wear=0, grain=.3)
    add('ink', '15161f', .28, wear=0, grain=.2, ao=.2); add('white', 'ffffff', .10, wear=0, grain=0, ao=.25); add('shine', 'ffffff', .05, wear=0, grain=0, ao=0)
    add('iris', '17a7a8', .08, wear=0, grain=.2, ao=0); add('irisdark', '0a5a66', .08, wear=0, grain=.1, ao=0); add('lid', '56b9c2', .32, wear=0, grain=.35, ao=.35)
    add('gold', 'ffbe2e', .20, .85, wear=.5, grain=.5, wear_col='fff0b0', ao=.6); add('jewel', 'ff2f4d', .08, wear=0, grain=.1, ao=.2)
    add('coral', 'ff5a3c', .34, wear=.45, wear_col='ffc6a0', grain=.5); add('inside', 'e9553a', .42, wear=.2, wear_col='ffb48e', grain=.6, ao=.75)
    add('teal', '12968c', .34, wear=.55, wear_col='a7e6d8', grain=.5)
    b = add('bench', '16a79a', .30, wear=.6, wear_col='bdf0e2', grain=.5, ao=.7); b.decal('norefunds', projector('nr', C + V((0, .45, 1.06)), -X, V((0, .22, 1)), .96, .150, .5), .4)
    add('yellow', 'ffb21f', .33, wear=.55, wear_col='fff0bd', grain=.5); add('navy', '1a2c4a', .42, .2, wear=.8, wear_col='8fa6b8', grain=.6); add('dark', '141a26', .7, wear=.15, wear_col='3d4a60', grain=.4)
    add('steel', 'b9c3c9', .28, .85, wear=.4, grain=.5); add('chrome', 'e4ebee', .13, .95, wear=.15, grain=.25)
    add('wood', 'c98d4f', .62, wear=.5, wear_col='f0cf9a', grain=1.0, ao=.7)
    t = add('tire', '24272f', .80, wear=.7, wear_col='75685a', grain=.6, shade=(0, .25, '6a543f', .0)); t.decal('sidewall', projector('sw', (WX + WW, -AY, WR), Y, Z, WR * 2, WR * 2, .12), .55)
    add('red', 'e2321e', .4, wear=.45, wear_col='ffb39a', grain=.4); add('ringwhite', 'fff8ea', .4, wear=.3, wear_col='d9b98e', grain=.3)
    add('signface', 'fff0d2', .55, wear=.35, wear_col='b98f63', ao=.4).decal('due', projector('due', SIGN + V((0, .03, -.385)), -X, Z, .80, .48, .1), .5)
    add('rope', 'd9b073', .85, wear=.3, wear_col='f6dcae', grain=.8, ao=.9)
    add('plate', 'fff0d2', .45, wear=.15).decal('feed', projector('feed', (.31, -.085, 1.335), -X, V((0, -.42, 1)), .37, .158, .2), .3)
    add('dial', '14233b', .30, wear=0, grain=.1).decal('timer', projector('ti', (-.005, -.10, 1.37), -X, V((0, -.42, 1)), .175, .175, .2), .3)
    add('seat', '232c3e', .85, wear=.35, wear_col='4c5b74', grain=.7); add('belt', 'ffae1c', .7, wear=.4, grain=.5); add('rubber', '15171d', .38, wear=.3, wear_col='4a4f5e', grain=.4); add('lens', 'ffe6b0', .12, wear=0, grain=.1, ao=.2)
    for q in list(P.values()): P[q.name[3:]] = q.finish()
    P['lamp'] = glow('Swan | Lamps', 'ffe2a0', 1.8); P['tail_red'] = glow('Swan | Tail lamps', 'ff2a10', 1.1)
    return P


# ------------------------------------------------------------------ the hull
def hull(Q):
    x, y, z = Q; s = np.clip((F(.94) - z) / F(.52), 0, 1); a = F(1.02) * (1 - F(.20) * s ** 2); b = F(2.20) * (1 - F(.10) * s ** 2); p = F(3.0)
    d = ((np.abs(x) / a) ** p + (np.abs(y) / b) ** p) ** (1 / p); d = (d - 1) * F(1.02); v = np.abs(y / F(2.2)); lo = F(.39) + F(.20) * v ** 3; hi = F(1.17) - F(.10) * v ** 5; r = F(.24)
    q, w = d + r, np.abs(z - (lo + hi) / 2) - (hi - lo) / 2 + r; return np.sqrt(np.maximum(q, 0) ** 2 + np.maximum(w, 0) ** 2) + np.minimum(np.maximum(q, w), 0) - r


hull.box = (np.array((-1.05, -2.25, .37)), np.array((1.05, 2.25, 1.20)))


def well(Q, m=.03):
    """Everything a wheel in its fork can reach: full travel at every steering angle."""
    x, y, z = Q; x = np.abs(x) - F(WX); dz = z - np.clip(z, F(WR - DN), F(WR + UP)); d = None
    for sy in (-1, 1):
        yy = y - F(sy * AY)
        for a in np.linspace(-LOCK, LOCK, 9) if sy < 0 else (0,):
            c, n = cos(radians(a)), sin(radians(a)); u, v = x * F(c) + yy * F(n), yy * F(c) - x * F(n); r = np.sqrt(v * v + dz * dz) - F(WR + m); b = -u - F(WW + .055 + m); q = np.maximum(r, b); d = q if d is None else np.minimum(d, q)
        e = np.sqrt(x * x + yy * yy)
        for r_, h in ((.172, .735), (.082, .775), (.052, .95)): d = np.minimum(d, np.maximum(e - F(r_), z - F(h)))          # the socket for the fork and its stem
    return d


def stalk(a, b, grow=0): q = NECK[a:b + 1]; return chain([(0, y, z) for y, z, _ in q], [k + grow for _, _, k in q])


def egg(Q, grow=0): return poly2(np.broadcast_to(Q[0], np.broadcast(Q[0], Q[1]).shape), np.broadcast_to(Q[1], np.broadcast(Q[0], Q[1]).shape), OUTLINE, grow)


FLOOR = .752


def shell():
    twin = lambda a: (lambda f: (setattr(f, 'box', (np.array((-a.box[1][0], a.box[0][1], a.box[0][2])), a.box[1])), f)[1])(lambda Q: a((np.abs(Q[0]), Q[1], Q[2])))
    pit = lambda Q: smax(egg(Q), F(FLOOR) - Q[2], F(.10))
    prims = [('+', hull, 0), ('+', ell((0, -1.50, 1.06), (.60, .56, .36)), .30), ('+', stalk(0, J1), .26),
             ('+', ell((0, 1.52, 1.04), (.74, .56, .30)), .26), ('+', twin(ell((.88, -.34, 1.00), (.20, .34, .16))), .16), ('+', twin(ell((.70, -1.86, .92), (.23, .26, .22))), .10), ('+', twin(ell((.66, 1.82, 1.02), (.22, .26, .20))), .10),
             ('-', pit, .05), ('-', lambda Q: well(Q), .02)]
    H = .0155; ax, d = sculpt(prims, np.array((-1.12, -2.34, .36)), np.array((1.12, 2.34, 2.0)), H); ob = field_mesh('shell', ax, d, 18500, P['shell']); me = ob.data
    for q in ('inside',): me.materials.append(P[q])
    n = len(me.polygons); ct = np.empty(n * 3, F); me.polygons.foreach_get('center', ct); ct = ct.reshape(-1, 3); Q = (ct[:, 0], ct[:, 1], ct[:, 2]); nz = np.empty(n * 3, F); me.polygons.foreach_get('normal', nz); nz = nz.reshape(-1, 3)[:, 2]
    e = poly2(ct[:, 0], ct[:, 1], OUTLINE); mt = np.zeros(n, np.int32); mt[(e < .012) & (ct[:, 2] > FLOOR - .03) & (nz < .8) | (e < -.03) & (ct[:, 2] > FLOOR - .03)] = 1; me.polygons.foreach_set('material_index', mt); return ob


def tree(ob):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons([v.co for v in ob.data.vertices], [p.vertices[:] for p in ob.data.polygons])


def cleat(m, p, d):
    """The little horn-shaped thing you tie a boat to."""
    p, d = V(p), V(d).normalized(); [m.lathe(p + d * k, Z, [(-.06, .022), (.035, .016)], P['chrome'], 8) for k in (-.04, .04)]; m.tube([p + d * t + Z * z for t, z in ((-.125, .062), (-.08, .046), (0, .042), (.08, .046), (.125, .062))], [.010, .018, .021, .018, .010], P['chrome'], 9)


def details(T):
    m = Mesh(); hit = lambda o, d: T.ray_cast(V(o), V(d).normalized())[0]; top = lambda x, y, o=0: (hit((x, y, 4), (0, 0, -1)) or V((x, y, 1.2))) + Z * o
    # rubber edge around the cockpit
    out = []
    for i, (x, y) in enumerate(OUTLINE):
        a, b = V((*OUTLINE[i - 1], 0)), V((*OUTLINE[(i + 1) % len(OUTLINE)], 0)); n = (b - a).cross(Z).normalized(); q = V((x, y, 0)) + n * .035; out.append(top(q.x, q.y, .004) - n * .016)
    m.tube(out, (.030, .034), P['coral'], 9, closed=True, axis=Z)
    # duckboards on the floor. He insists they are swanboards
    for i in range(9):
        y = -.80 + i * .17; w = max(.18, min(-min(p[0] for p in OUTLINE if abs(p[1] - y) < .12), .60) - .05); m.box((0, y, FLOOR + .012), (w, .066, .012), P['wood'], .006)
    # rub rail with coral bandages, bent around the bow
    q = [(x, y) for x, y in curve([(1.055, -1.02), (.985, -1.52), (.74, -2.02), (.38, -2.295), (0, -2.37), (-.38, -2.295), (-.74, -2.02), (-.985, -1.52), (-1.055, -1.02)], 6)]; q = [V((x, y, .70 - .05 * (y / -2.37) ** 2)) for x, y in q]; m.tube(q, .036, P['chrome'], 10, axis=Z)
    for s in (-1, 1):
        m.ball(q[0] if s > 0 else q[-1], .042, P['coral'], 18, 12)
        for f in (.245, .42): i = f * (len(q) - 1) if s > 0 else (1 - f) * (len(q) - 1); i = int(round(i)); m.tube([q[i - 1].lerp(q[i], .45), q[i], q[i].lerp(q[i + 1], .55)], .054, P['coral'], 12, axis=Z); [m.tube([q[i].lerp(q[i + e], .10 + .32 * k) + V((0, 0, 0)) for k in (0, .35)], .058, P['coral'], 12, axis=Z) for e in (-1, 1)]
        for i in (4, 14): j = i if s > 0 else len(q) - 1 - i; p = q[j]; h = hit(p + V((0, 0, 0)), -V((p.x, p.y, 0))); m.tube([p, (h or p) - V((p.x, p.y, 0)).normalized() * .02], .022, P['steel'], 8)
        # headlights that have seen better boats
        a = V((s * .16, -1, .02)).normalized(); p = V((s * .70, -2.085, .955)); m.lathe(p, a, [(-.14, .150), (-.02, .178), (.018, .186), (.040, .178), (.046, .160), (.026, .148)], P['chrome'], 30, False); m.lathe(p, a, [(.018, .152), (.040, .125), (.054, .07), (.057, 0)], P['lamp'], 26)
        for k in (-.055, .0, .055): w = sqrt(.142 ** 2 - k * k); sd = a.cross(Z).normalized(); m.tube([p + a * (.052 if abs(t) < .9 else .036) + sd * w * t + Z * k for t in (-1, -.6, 0, .6, 1)], .0065, P['chrome'], 6)
        # tail lamps
        q2 = hit((s * .70, 4, 1.00), (0, -1, 0)); a = V((s * .22, 1, .05)).normalized(); m.lathe(q2 - a * .05, a, [(-.02, .118), (.045, .128), (.066, .122), (.070, .104)], P['chrome'], 26, False); m.lathe(q2 - a * .05, a, [(.05, .106), (.082, .082), (.095, .04), (.097, 0)], P['tail_red'], 22)
        cleat(m, top(s * .80, .98), Y); cleat(m, top(s * .60, -1.22 - .30), V((s * .5, 1, 0)))
    # hoop behind the bench: grab rail, and the foot of the roof rack
    L = curve([(.80, HOOP_Y + .0, 1.05), (.785, HOOP_Y, 1.55), (.70, HOOP_Y, 2.02), (.50, HOOP_Y, 2.215), (.22, HOOP_Y, 2.245), (0, HOOP_Y, 2.247), (-.22, HOOP_Y, 2.245), (-.50, HOOP_Y, 2.215), (-.70, HOOP_Y, 2.02), (-.785, HOOP_Y, 1.55), (-.80, HOOP_Y, 1.05)], 4); m.tube(L, .030, P['chrome'], 10, axis=Y)
    for s in (-1, 1):
        h = top(s * .80, HOOP_Y); m.lathe(h, Z, [(-.02, .062), (.012, .062), (.022, .045), (.055, .040)], P['navy'], 14); m.tube([V(v) for v in L if v[2] > 1.62 and v[2] < 1.98 and v[0] * s > 0], .038, P['coral'], 10, axis=Y)
    # post in the middle of the pedal well, with a sprocket guard
    m.box((0, CRANK.y, FLOOR + .10), (.030, .070, .10), P['teal'], .012); m.tube([(0, CRANK.y - .06, FLOOR + .02), (0, CRANK.y - .02, CRANK.z), (0, CRANK.y + .06, FLOOR + .02)], .024, P['teal'], 8); m.lathe(CRANK - X * .055, X, [(0, .040), (.11, .040)], P['steel'], 14)
    # hooks for the sign, and the life ring
    for s in (-1, 1): p = SIGN + V((s * .352, 0, 0)); h = hit(p + Y, -Y); m.tube([(h or p) - Y * .03, p - Y * .01 + Z * .01, p + Y * .018 + Z * .012, p + Y * .020 + Z * .034], .012, P['chrome'], 7)
    c = V((.62, 0, .72)); h = hit(c + Y * 4, -Y); nrm = V((.38, 1, -.10)).normalized(); c = h + nrm * .055; U_ = nrm.cross(Z).normalized(); W_ = U_.cross(nrm); k = 40; pt = [c + U_ * cos(tau * i / k) * .185 + W_ * sin(tau * i / k) * .185 for i in range(k)]
    for j in range(8): a = j * 5; m.tube([pt[(a + i) % k] for i in range(6)], .062, P['red' if j % 2 else 'ringwhite'], 12, axis=nrm, cap=False)
    for j in range(4): t = tau * (j + .5) / 4 + pi / 8 * 0; [m.tube([c + U_ * cos(t + e) * .256 + W_ * sin(t + e) * .256 + nrm * .02 for e in (-.60, -.3, 0, .3, .60)], .0095, P['rope'], 6)]
    m.tube([c + W_ * .185 + nrm * .05, c + W_ * .29 + nrm * .02, c + W_ * .36 - nrm * .06], .012, P['rope'], 7)
    eye = hit(ROPE + Y * 2, -Y) or ROPE; m.tube([V((ROPE.x + cos(t) * .042, ROPE.y + .02 + 0 * t, ROPE.z + sin(t) * .042)) for t in [tau * i / 14 for i in range(14)]], .012, P['chrome'], 7, closed=True, axis=Y); m.lathe(eye - Y * .02, Y, [(0, .05), (.03, .05), (.04, .03)], P['chrome'], 14)
    # belly: a keel strip, worn by every ramp in town
    m.tube([(0, y, .425 + .20 * abs(y / 2.2) ** 3) for y in np.linspace(-1.75, 1.75, 11)], (.035, .022), P['coral'], 8, axis=X); return m.build('details')


# ------------------------------------------------------------------ where the driver sits
def cockpit():
    """The buggy's steering wheel and driver's belts, on a dash of fibreglass and an old moulded bench. The bench keeps behind the buggy's seats, so every driver has the same room."""
    with bpy.data.libraries.load(HERO) as (a, b): b.objects = ['Flight deck']
    ob = b.objects[0]; bpy.context.scene.collection.objects.link(ob); ob.data.transform(ob.matrix_world); ob.matrix_world = Matrix.Identity(4)
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table(); seen = set(); kill = []; names = [m_.name for m_ in ob.data.materials]
    for v0 in bm.verts:
        if v0 in seen: continue
        isl, st = [], [v0]; seen.add(v0)
        while st: v = st.pop(); isl.append(v); st += [e.other_vert(v) for e in v.link_edges if e.other_vert(v) not in seen and not seen.add(e.other_vert(v))]
        lo, hi = [min(v.co[i] for v in isl) for i in range(3)], [max(v.co[i] for v in isl) for i in range(3)]; mt = {names[f.material_index][:2] for v in isl for f in v.link_faces}
        wheel = lo[0] > -.55 and hi[0] < -.03 and hi[1] < .04 and lo[2] > .88 and hi[1] - lo[1] < .45 and not ('21' in mt or '14' in mt) and not (lo[1] < -.30 and hi[1] < -.28)
        belt = hi[0] < -.10 and lo[0] > -.48 and hi[1] < .26 and lo[1] > -.12 and ('14' in mt or lo[2] > 1.0 and lo[1] > .03 or hi[2] < .95) and hi[0] - lo[0] < .17
        if not (wheel or belt): kill += isl
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(ob.data); bm.free()
    MAP = {'13': 'coral', '14': 'belt', '04': 'chrome', '05': 'navy', '06': 'chrome', '03': 'navy', '08': 'yellow', '07': 'ink', '10': 'coral', '12': 'teal', '20': 'coral', '21': 'dial'}
    me = ob.data; ks = [n[:2] for n in names]; idx = [p.material_index for p in me.polygons]; me.materials.clear(); ns = sorted(set(MAP.values())); [me.materials.append(P[k]) for k in ns]; me.polygons.foreach_set('material_index', [ns.index(MAP.get(ks[i], 'navy')) for i in idx]); me.transform(Matrix.Translation(C)); ob.name = 'wheel'
    c = lambda *p: tuple(C + V(p)); lean = radians(-12.5); prims = [('+', rbox(c(0, .095, .655), (.585, .250, .075), .07), 0), ('+', rbox(c(0, .315, 1.06), (.585, .075, .435), .07, (lean, 0, 0)), .10)]
    for s in (-1, 1): prims += [('-', ell(c(s * .30, .02, .86), (.225, .275, .135)), .05), ('-', ell(c(s * .30, .02, 1.12), (.225, .245, .40)), .05), ('-', rbox(c(s * .30, .36, 1.33), (.10, .20, .022), .02), .012), ('-', rbox(c(s * .30, .34, 1.255), (.10, .20, .022), .02), .012)]
    prims += [('-', ell(c(0, .42, 1.58), (.055, .30, .20)), .06)]
    bench = solid('bench', prims, 4200, P['bench'], h=.0115, box=(np.array(c(-.66, -.32, .55)), np.array(c(.66, .60, 1.62))))
    dash = [('+', rbox((0, -.215, 1.275), (.575, .085, .095), .045, (radians(-14), 0, 0)), 0), ('+', cone((-.005, -.25, 1.345), (-.005, -.155, 1.365), .105, .112), .04), ('+', ell((-.30, -.24, 1.345), (.15, .09, .07)), .06)]
    dash = solid('dash', dash, 2400, P['dash'], h=.0115)
    m = Mesh(); n = V((0, 1, .42)).normalized(); up = V((0, -.42, 1)).normalized(); p = V((-.005, -.115, 1.365)); m.lathe(p, n, [(-.05, .098), (.018, .100), (.028, .094), (.022, .086)], P['chrome'], 26, False); m.lathe(p, n, [(.012, .088), (.0125, 0)], P['dial'], 26)
    p = V((.31, -.110, 1.335)); R = Matrix((X, n, up)).transposed(); m.box(p + n * .012, (.185, .010, .079), P['plate'], .006, R); [m.bolt(p + n * .022 + X * a * .160 + up * b * .056, n, .009, P['steel']) for a in (-1, 1) for b in (-1, 1)]
    # legs under the bench, and a paper cup nobody admits to
    for s in (-1, 1): [m.tube([c(s * .46, y, .60), c(s * .50, y, FLOOR - LIFT + .0)], .022, P['chrome'], 8) for y in (-.12, .22)]
    q = V(c(.0, -.10, .735)); m.lathe(q, Z, [(-.012, .045), (.0, .046)], P['teal'], 14)
    m.tube([(-.60, -.215, 1.24), (.60, -.215, 1.24)], .030, P['navy'], 10); D = tree(dash); q = [D.ray_cast(V((x, -.30, 3)), -Z)[0] for x in np.linspace(-.53, .53, 25)]; m.tube([p + V((0, -.012, .012)) for p in q if p], .020, P['coral'], 8, axis=Z)
    return join('Cockpit', [ob, bench, dash, m.build('trim')])


# ------------------------------------------------------------------ neck and face
def neck_1(): return solid('Neck_1', [('+', stalk(J1, J2, .003), 0)], 1700, P['neck'], h=.0115)
def neck_2(): return solid('Neck_2', [('+', stalk(J2, J3, .006), 0)], 1500, P['neck'], h=.0115)


BILL = ([(0, -1.86, 2.575), (0, -2.02, 2.548), (0, -2.17, 2.508), (0, -2.285, 2.492)], [.150, .110, .112, .098])
lip = lambda y: F(2.548) + (y + F(1.88)) * F(.150) - F(.016) * np.sin(np.clip((y + F(1.88)) / F(-.45), 0, 1) * F(pi))        # the line of the mouth, turned down at the corners


def bill(name, upper):
    pts, rs = BILL; segs = [cone(pts[i], pts[i + 1], rs[i], rs[i + 1], ((0, 0, 1), F(.62) if upper else F(.66))) for i in range(3)]

    def f(Q): d = smin(smin(segs[0](Q), segs[1](Q), F(.05)), segs[2](Q), F(.05)); e = lip(Q[1]) - Q[2]; return smax(d if upper else d + F(.012), e if upper else -e + F(.004), F(.016))
    f.box = (np.array((-.15, -2.40, 2.36)), np.array((.15, -1.72, 2.70))); prims = [('+', f, 0)] + ([] if upper else [('-', ell((0, -2.07, 2.518), (.070, .20, .030)), .012)])
    o = solid(name, prims, 2200 if upper else 1400, P['bill'], h=.0052); me = o.data; me.materials.append(P['mouth'])
    for p in me.polygons:
        e = p.center.z - float(lip(np.float32(p.center.y)))
        if upper and p.normal.z < -.75 and e < .008 or not upper and p.normal.z > .55 and e > -.045 and abs(p.center.x) < .083: p.material_index = 1
    return o


def frame(s):
    """The eye on side s: where it looks, which way is up on it, and the axis its lid turns about. The inner corner hangs lower, that is the insult."""
    f = V((s * .72, -.69, -.02)).normalized(); side = f.cross(Z).normalized() * s; u = (side.cross(f) * s).normalized(); u = u if u.z > 0 else -u; r = radians(20); h = side * cos(r) + u * sin(r) * (1 if side.dot(V((s * 1.0, 1.0, 0))) > 0 else -1); h.normalize(); w = h.cross(f).normalized(); return V((s * EYE.x, EYE.y, EYE.z)), f, w if w.dot(u) > 0 else -w, h


def head():
    prims = [('+', ell(HEAD, (.232, .285, .235)), 0), ('+', stalk(J3, len(NECK) - 1, .009), .10), ('+', ell((0, -1.82, 2.585), (.155, .15, .135)), .09)]
    for s in (-1, 1): prims += [('+', cone((s * .045, -1.880, 2.742), (s * .175, -1.745, 2.790), .040, .030), .10)]
    prims += [('-', ell((s * EYE.x, EYE.y, EYE.z), ER + .012), .012) for s in (-1, 1)]          # sockets, so the lids have room
    o = solid('head', prims, 6000, P['head'], h=.0062); m = Mesh(); up = bill('upper', True); U = tree(up)
    # black skin around the bill, and a point that runs to each eye
    T = tree(o); q = []
    for i in range(32):
        t = tau * i / 32; x, z = sin(t) * (.140 - .030 * max(0, cos(t))), 2.576 + cos(t) * (.094 if cos(t) > 0 else .088); h = T.ray_cast(V((x, -2.6, z)), Y)[0]; q.append(V((x, min(h.y if h else -1.9, -1.880 - .055 * (1 - (x / .15) ** 2)) - .003, z)))
    m.tube(q, (.026, .016), P['ink'], 8, closed=True, axis=Y)
    for s in (-1, 1):
        h, n, _, _ = U.ray_cast(V((s * .056, -2.03, 3)), -Z); m.ball(h - n * .004, (.010, .026, .009), P['ink'], 12, 7, (radians(8), s * radians(28), s * radians(14)))
        c, f, u, h = frame(s); m.ball(c, ER, P['white'], 24, 14); g = (f + V((-s * .10, -.05, -.14))).normalized()          # looks down on you, a little
        cap = lambda r, a0, mt, n=22: m.lathe(c, g, [(cos(a) * r, sin(a) * r) for a in np.linspace(radians(a0), 0, 5)], mt, n)
        cap(ER + .0015, 38, P['irisdark']); cap(ER + .0030, 33, P['iris']); cap(ER + .0048, 17, P['ink']); k = (g + u * .22 - h * .24 * (1 if h.dot(V((s, 1, 0))) > 0 else -1)).normalized(); m.lathe(c, k, [(cos(q) * (ER + .0062), sin(q) * (ER + .0062)) for q in (.135, .10, .05, 0)], P['shine'], 12); k2 = (g - u * .20 + h * .20 * (1 if h.dot(V((s, 1, 0))) > 0 else -1)).normalized(); m.lathe(c, k2, [(cos(q) * (ER + .0062), sin(q) * (ER + .0062)) for q in (.060, .03, 0)], P['shine'], 8)
        a = c + (-h * (1 if h.dot(V((s, 1, 0))) > 0 else -1) * .92 + f * .40 - u * .10).normalized() * (ER + .002); b = V((s * .118, -1.925, 2.612)); m.tube([b, b.lerp(a, .5) + f * .012, a], [.030, .020, .007], P['ink'], 8)
        pts = [c + (f * cos(t) * .55 + u * -.62 + h * sin(t)).normalized() * (ER + .001) for t in np.linspace(-1.05, 1.05, 11)]; m.tube(pts, [.004, .0065, .008, .0085, .009, .009, .009, .0085, .008, .0065, .004], P['ink'], 6)
    return join('Neck_3', [o, up, m.build('face')])


def jaw():
    o = bill('jaw', False); m = Mesh(); y = [-1.95, -2.02, -2.10, -2.17, -2.215]; m.loft([(V((0, t, float(lip(F(t))) - .022 + .004 * i)), X * w, Z * .010) for i, (t, w) in enumerate(zip(y, (.030, .044, .048, .038, .014)))], P['tongue'], 12); return join('Beak', [o, m.build('tongue')])


def lid(s=1):
    """Upper lid with lashes, for the eye on the +X side. Turn it about its own axis to blink."""
    m = Mesh(); c, f, u, h = frame(s); R = ER + .008; pt = lambda ph, th, r=R: c + (h * cos(ph) + (f * cos(th) + u * sin(th)) * sin(ph)) * r; th = [radians(a) for a in (24, 44, 66, 90, 116, 145)]; ph = np.linspace(.06, pi - .06, 19)
    rows = [[pt(a, t) for a in ph] for t in th]; n = (rows[1][9] - rows[0][9]).cross(rows[0][10] - rows[0][9]); rows = rows if n.dot(rows[0][9] - c) > 0 else [r[::-1] for r in rows]; m.sheet(rows, P['lid'], .010)
    edge = [pt(a, th[0] - .02, R + .003) for a in ph]; m.tube(edge, [.004 + .0105 * sin(a) ** .7 for a in ph], P['ink'], 8); outer = 1 if h.dot(V((s, 1, 0))) > 0 else -1
    for a, l in ((.30, .115), (.56, .105), (.84, .085)):
        a = a if outer > 0 else pi - a; p = pt(a, th[0], R); d = (p - c).normalized(); w = (d * .55 + h * outer * .85 + u * .30).normalized(); m.tube([p, p + w * l * .5 + u * .004, p + (w * .8 + u * .65).normalized() * l], [.012, .0085, .0015], P['ink'], 7)
    return m.build('Lid')


def crown():
    m = Mesh(); a = V((.17, .16, 1)).normalized(); u = a.cross(Y).normalized(); w = u.cross(a); G = P['gold']; k = 50; ring = lambda r, z: [CROWN + u * cos(tau * i / k) * r(i) + w * sin(tau * i / k) * r(i) + a * z(i) for i in range(k)]; tri = lambda i: 1 - abs((i * 5 / k) % 1 - .5) * 2
    A = [ring(lambda i: .128, lambda i: -.02), ring(lambda i: .134, lambda i: .035), ring(lambda i: .140 + .016 * tri(i), lambda i: .058 + .050 * tri(i) ** 1.2), ring(lambda i: .144 + .034 * tri(i), lambda i: .076 + .100 * tri(i) ** 1.25)]
    B = [[CROWN + (p - CROWN) - ((p - CROWN) - a * (p - CROWN).dot(a)).normalized() * .016 for p in r] for r in A]; k0 = len(m.v); m.v += [p for r in A for p in r] + [p for r in B for p in r]; I = lambda s, r, i: k0 + (s * 4 + r) * k + i % k
    for r in range(3):
        for i in range(k): m.face([I(0, r, i), I(0, r, i + 1), I(0, r + 1, i + 1), I(0, r + 1, i)], G); m.face([I(1, r, i), I(1, r + 1, i), I(1, r + 1, i + 1), I(1, r, i + 1)], G)
    for i in range(k): m.face([I(0, 3, i), I(0, 3, i + 1), I(1, 3, i + 1), I(1, 3, i)], G); m.face([I(0, 0, i + 1), I(0, 0, i), I(1, 0, i), I(1, 0, i + 1)], G)
    for z, r_, t in ((-.012, .134, .013), (.040, .138, .011)): m.tube([CROWN + (u * cos(tau * i / 32) + w * sin(tau * i / 32)) * r_ + a * z for i in range(32)], t, G, 7, closed=True, axis=a)
    for j in range(5):
        t = tau * (j + .5) / 5; m.ball(CROWN + (u * cos(t) + w * sin(t)) * .176 + a * .191, .028, G, 12, 8); t = tau * j / 5; n = u * cos(t) + w * sin(t); m.ball(CROWN + n * .138 + a * .014, (.019, .019, .019), P['jewel'], 8, 6)
    o = m.build('Crown'); me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return o


# ------------------------------------------------------------------ feathers
def feather(root, tip, r0, r1, thick, k=0): return cone(root, tip, r0, r1, ((0, 0, 1), thick))


def plume(root, a, l, r0, r1, z0, z1, thick=.30, roll=13, plane=None):
    """One flat feather in the XY plane at angle a, rolled a little about its own length so that it lies over its neighbour like a roof tile."""
    E1, E2, E3 = plane or (X, Y, Z); d = E1 * cos(radians(a)) + E2 * sin(radians(a)); n = Matrix.Rotation(radians(roll), 3, d) @ E3; root = V(root); return cone(tuple(root + E3 * z0), tuple(root + d * l + E3 * z1), r0, r1, (tuple(n), thick))


def wing():
    """The arm of the wing on the +X side, spread: X runs outwards, Y backwards. Pivot at the shoulder."""
    pr = [('+', chain([(0, 0, 0), (.30, -.045, .012), (.62, -.055, .012), tuple(WRIST)], [.105, .110, .100, .090], .0), 0)]
    for i in range(5): pr.append(('+', plume((.085 + .152 * i, .05, 0), 84 - 1.5 * i, .30 + .018 * i, .115, .128, -.012, -.034), .008))
    for i in range(5): pr.append(('+', plume((.075 + .150 * i, .0, 0), 84 - 1.5 * i, .165 + .012 * i, .105, .116, .022, .010, .36), .008))
    return solid('Wing', pr, 4000, P['wing'], h=.0095, pad=.04)


def wing_tip():
    """The hand with the long feathers. Pivot at the wrist, in the wing's space."""
    w = WRIST; pr = [('+', chain([tuple(w), tuple(w + V((.16, .005, 0))), tuple(w + V((.30, .04, 0)))], [.094, .086, .06]), 0)]
    for a, l in zip((82, 67, 53, 40, 28, 17, 7), (.36, .47, .58, .68, .76, .81, .80)): pr.append(('+', plume(w + V((.02, .02, 0)), a, l, .080, .122, -.014, -.030), .008))
    for a, l in ((76, .21), (56, .27), (37, .32), (19, .34)): pr.append(('+', plume(w + V((.01, .01, 0)), a, l, .085, .112, .020, .010, .36), .008))
    return solid('WingTip', pr, 4400, P['hand'], h=.0095, pad=.04)


def tail():
    """Stands up at the back like an open fan."""
    pl = (X, V((0, .62, .785)), V((0, -.785, .62))); pr = [('+', ell(TAIL, (.27, .21, .15)), 0)]
    for a, l in ((22, .37), (44, .45), (67, .51), (90, .53), (113, .51), (136, .45), (158, .37)): pr.append(('+', plume(TAIL, a, l, .080, .128, 0, 0, .34, 10 if a < 90 else -10 if a > 90 else 0, pl), .010))
    for a, l in ((34, .22), (62, .28), (90, .30), (118, .28), (146, .22)): pr.append(('+', plume(TAIL, a, l, .085, .115, -.045, -.040, .42, 10 if a < 90 else -10 if a > 90 else 0, pl), .010)); pr.append(('+', plume(TAIL, a, l, .085, .115, .045, .040, .42, -10 if a < 90 else 10 if a > 90 else 0, pl), .010))
    return solid('Tail', pr, 4800, P['tail'], h=.0105, pad=.05)


# ------------------------------------------------------------------ small things that move
def pedals():
    m = Mesh(); c = CRANK; Ch, Yl = P['chrome'], P['yellow']; a = .172; m.tube([c + X * -.375, c + X * .375], .018, P['steel'], 10)
    m.lathe(c + X * .060, X, [(0, .030), (0, .120), (.024, .120), (.024, .030)], P['coral'], 28, closed=True)
    for i in range(14): t = tau * i / 14; m.box(c + V((.072, cos(t) * .126, sin(t) * .126)), (.009, .013, .016), P['coral'], .004, (t - pi / 2, 0, 0))
    for i, (x, s) in enumerate(((-.325, 1), (-.155, -1), (.155, 1), (.325, -1))):
        y, z = cos(.6 + (0 if i < 2 else pi / 2)) * a * s, sin(.6 + (0 if i < 2 else pi / 2)) * a * s; e = 1 if x > 0 else -1; e *= -1 if abs(x) < .3 else 1; r = c + X * (x - e * .066); m.tube([r, r + V((0, y, z))], (.013, .020), Ch, 9); m.lathe(r - X * .02, X, [(0, .030), (.04, .030)], Ch, 12); m.lathe(r + V((-.018, y, z)), X, [(0, .024), (.036, .024)], Ch, 12)
        p = c + V((x, y, z)); tl = math.atan2(z, y) + pi / 2; m.box(p, (.050, .062, .026), Yl, .012, (tl, 0, 0)); R = Matrix.Rotation(tl, 3, 'X'); [m.box(p + R @ V((0, q, w)), (.041, .009, .006), P['navy'], .003, (tl, 0, 0)) for q in (-.036, 0, .036) for w in (-.027, .027)]
    return m.build('Pedals')


def sign():
    m = Mesh(); c = SIGN + V((0, 0, -.385)); m.box(c + Y * .012, (.392, .017, .232), P['signface'], .008); [m.box(c + V((s * .30, -.014, 0)), (.030, .010, .215), P['wood'], .006) for s in (-1, 1)]
    for s in (-1, 1): x = s * .352; m.tube([SIGN + V((x, .018, .018)), SIGN + V((x + s * .012, .020, -.06)), SIGN + V((x, .034, -.165))], .0125, P['rope'], 8); m.tube([SIGN + V((x + cos(t) * .020, .012 + sin(t) * .024, .022 - .012 * cos(t))) for t in [tau * i / 10 for i in range(10)]], .011, P['rope'], 7, closed=True); m.ball(SIGN + V((x, .035, -.182)), (.022, .020, .022), P['rope'], 9, 6)
    return m.build('Sign')


def rope():
    """The tow rope, torn off a jetty. Three strands, a bandage and a frayed end."""
    m = Mesh(); q = [V(p) for p in curve([tuple(ROPE + V((0, .02, -.03))), (ROPE.x, 2.175, .47), (ROPE.x + .02, 2.27, .25), (ROPE.x + .01, 2.45, .105), (ROPE.x - .05, 2.62, .052), (ROPE.x - .15, 2.78, .046)], 7)]; L = len(q); fr = []; u = X
    for i, p in enumerate(q): d = (q[min(i + 1, L - 1)] - q[max(i - 1, 0)]).normalized(); v = d.cross(u).normalized(); u = v.cross(d).normalized(); fr.append((p, u.copy(), v))
    for k in range(3): m.tube([p + (u * cos(i * .62 + tau * k / 3) + v * sin(i * .62 + tau * k / 3)) * .017 for i, (p, u, v) in enumerate(fr)], .0195, P['rope'], 7)
    e = (q[-1] - q[-2]).normalized(); m.tube([q[-6], q[-5], q[-4]], .041, P['coral'], 12); ran = random.Random(4)
    for i in range(14): d = (e + V((ran.uniform(-.55, .55), ran.uniform(-.4, .4), ran.uniform(-.15, .42)))).normalized(); a = q[-1] - e * .02 + V((ran.uniform(-.02, .02), 0, ran.uniform(-.012, .015))); b = a + d * ran.uniform(.09, .16); b.z = max(b.z, .012); m.tube([a, a.lerp(b, .5) + Z * .008, b], [.0085, .007, .002], P['rope'], 5)
    m.tube([ROPE + V((cos(t) * .034, .02, -.02 + sin(t) * .040)) for t in [tau * i / 12 for i in range(12)]], .017, P['rope'], 7, closed=True, axis=Y); return m.build('Rope')


# ------------------------------------------------------------------ running gear, each built at its own origin
def wheel():
    """A furniture wheel, far too small for all this. Outside is +X."""
    m = Mesh(); w, r = WW, WR; T_ = P['tire']; m.lathe((0, 0, 0), X, [(-w * .55, r * .60), (-w * .92, r * .66), (-w, r * .80), (-w * .90, r * .93), (-w * .62, r * .985), (-w * .28, r), (-w * .20, r * .965), (w * .20, r * .965), (w * .28, r), (w * .62, r * .985), (w * .90, r * .93), (w, r * .80), (w * .92, r * .66), (w * .55, r * .60)], T_, 44, False)
    for s in (-1, 1): m.lathe((0, 0, 0), X * s, [(w * .45, r * .63), (w * .80, r * .635), (w * .86, r * .59), (w * .62, r * .54), (w * .50, r * .30), (w * .72, r * .27)], P['coral'], 36, False); m.lathe((0, 0, 0), X * s, [(w * .60, r * .275), (w * 1.00, r * .25), (w * 1.10, r * .18), (w * 1.12, 0)], P['chrome'], 24, False)
    for s in (-1, 1):
        for i in range(5): t = tau * i / 5; m.box((s * w * .60, sin(t) * r * .42, cos(t) * r * .42), (.010, .020, r * .15), P['yellow'], .006, (-t, 0, 0))
    return m.build('Wheel')


def fork():
    """The caster's fork. Steers and rides with the wheel but does not spin."""
    m = Mesh(); S = P['steel']; x = WW + .030; rows = lambda s: [((s * x, 0, -.045), Y * .030, X * .010), ((s * x, 0, 0), Y * .058, X * .012), ((s * x, 0, .12), Y * .062, X * .012), ((s * x, 0, .26), Y * .080, X * .012), ((s * (x - .006), 0, .312), Y * .085, X * .012)]
    for s in (-1, 1): m.loft(rows(s), S, 14, True, .7); m.lathe((s * (x + .008), 0, 0), X * s, [(0, .034), (.014, .034), (.018, .024)], P['chrome'], 6)
    m.box((0, 0, .322), (x + .012, .086, .012), S, .008); m.lathe((0, 0, 0), Z, [(.328, .062), (.345, .066), (.362, .062)], P['navy'], 18); m.lathe((0, 0, 0), Z, [(.36, .034), (.55, .034), (.556, .024)], P['chrome'], 14); return m.build('Fork')


def parts():
    paints(); sh = shell(); body = join('Body', [sh, details(tree(sh))])
    A = dict(Body=body, Cockpit=cockpit(), Neck_1=neck_1(), Neck_2=neck_2(), Neck_3=head(), Beak=jaw(), Lid=lid(), Wing=wing(), WingTip=wing_tip(), Tail=tail())
    R = dict(Crown=crown(), Pedals=pedals(), Sign=sign(), Rope=rope(), Wheel=wheel(), Caliper=fork())
    for o in [*A.values(), *R.values()]: print('RESULT', o.name, tri_count(o), flush=True)
    return A, R
