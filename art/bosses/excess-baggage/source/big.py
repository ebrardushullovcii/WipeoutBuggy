"""The big one: an old leather trunk that nobody picked up for nine years. Forward is -Y, metres, origin on the ground. +X is his left."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
H = (4.6, 2.15, 4.65); C = (0, 0, 4.75); TOP = 9.4      # half size and middle of the lower part, and where the lid starts
HINGE = V((0, 2.15, TOP)); OPEN = -17                     # the lid never closes quite: two eyes are in the way
LID = about(HINGE, rot(OPEN)); EYE = V((1.62, -1.78, 9.78)); ER = 1.2
FLAP = V((0, 2.42, 1.62)); TAG = V((2.75, -1.5, 13.4)); GRIP = LID @ V((0, .1, 12.1))
S0, S1, S2, S3 = V((4.72, -.3, 7.7)), V((6.1, -.45, 5.75)), V((6.0, -.85, 3.75)), V((5.95, -1.1, 2.2))
up = lambda p: LID @ V(p)


def arm_frame(d, hint=(0, -1, .7)):
    """Columns: across the strap, out of its flat side, along it."""
    w = V(d).normalized(); n = V(hint); n = (n - w * n.dot(w)).normalized(); return Matrix((n.cross(w), n, w)).transposed()


def box_faces(P, c=C, h=H): return [F(h[i]) - np.abs(P[i] - F(c[i])) for i in range(3)]


def edges(width, c=C, h=H):
    """Everything closer than width to an edge of the box."""
    def f(P): a, b, d = box_faces(P, c, h); return np.maximum(np.minimum(a, b), np.minimum(np.maximum(a, b), d)) - F(width)
    return f


def shell(off=0, r=.62):
    a, b = rbox(C, [q + off for q in H], r + off), ell((0, -1.35, 4.5), (4.3 + off, 1.42 + off, 4.3 + off)); cheeks = [ell((s * 2.9, -2.25, 6.35), (.95 + off, .62 + off, .8 + off)) for s in (-1, 1)]; g = [ell((s * EYE.x, EYE.y + .1, 8.75), (1.45 + off, 1.0 + off, .75 + off)) for s in (-1, 1)]
    def f(P):
        d = smin(a(P), b(P), .5)
        for q in cheeks + g: d = smin(d, q(P), .55)
        return d
    f.box = (np.array((-5.2, -3.4, -.1)) - off, np.array((5.2, 2.6, 9.7)) + off); return f


MOUTH = [(-2.75, 6.02), (-2.2, 6.62), (-1.2, 7.05), (0, 7.2), (1.2, 7.1), (2.2, 6.72), (2.8, 6.2), (2.45, 5.92), (1.3, 5.98), (0, 6.02), (-1.3, 5.9), (-2.4, 5.78)]
def mid(x): return 6.05 + .55 * (1 - np.clip(np.abs(x) / 2.8, 0, 1) ** 2)
def jaw_w(c):
    x, y, z = c.T; d = mid(x) - z; return st(d, -.12, .2) * (1 - st(d, 1.1, 2.7)) * (1 - st(np.abs(x), 1.9, 3.1)) * (1 - st(y, -1.6, -.9))
def jawed(o): j = jaw_w(coords(o)); return put(o, {'big_jaw': j, 'big_body': 1 - j})


def paints(P):
    P['leather'] = Paint('EB leather', 'b0642c', .42, wear=.55, wear_col='e0a05c', grain=1.0, ao=.9, bump=.35, bump_scale=5, shade=(0, 4.5, '7d3f1a', .55)).finish()
    P['bind'] = Paint('EB bind', '70371a', .5, wear=.7, wear_col='c07a3e', grain=.8, ao=.7, bump=.25, bump_scale=7).finish()
    P['lidskin'] = Paint('EB lidskin', '9a5324', .45, wear=.35, wear_col='d8955a', grain=.7, ao=.7, bump=.2).finish(); P['bag'] = Paint('EB bag', '8a4636', .5, wear=0, grain=.6, ao=.8).finish()


def make(P):
    O = []; a = O.append; fine = FINE >= 1; body = shell(); wide = lambda c: put
    # ---- lower part
    out = np.array(MOUTH, float); my = lambda P_: np.maximum(poly2(P_[0], P_[2], out, .1), np.maximum(P_[1] + F(1.15), F(-4) - P_[1])); my.box = (np.array((-3.2, -4, 5.4)), np.array((3.2, -1.1, 7.6)))
    prims = [('+', body, 0), ('-', rbox((0, 0, 9.6), (4.2, 1.72, 1.15), .3), .12), ('-', my, .16), ('-', rbox((0, 2.5, 4.62), (2.85, 1.15, 2.85), .25), .1)] + [('-', ell((s * EYE.x, EYE.y, EYE.z), ER * 1.05), .12) for s in (-1, 1)]
    # creases: he has frowned for nine years
    for s in (-1, 1):
        for q in (((s * 3.25, -2.75, 7.35), (s * 3.42, -2.72, 6.4), (s * 3.05, -2.75, 5.35)), ((s * .35, -2.9, 8.5), (s * .22, -2.95, 8.0)), ((s * 1.0, -2.75, 5.0), (s * 1.9, -2.72, 5.12))): prims.append(('-', chain(q, [.05] + [.11] * (len(q) - 2) + [.04]), .22))
    o = solid('Body', prims, 8200 if fine else 7000, P['leather'], .06 / FINE); jawed(o); o['texel'] = .8; a(o); on = caster([o])
    bare = solid('bare', [('+', body, 0)], 9000, P['leather'], .09); con = caster([bare]); O_ = V((0, -1, 0))
    hole = solid('Throat', [('+', rbox((0, -1.45, 6.4), (2.9, .5, 1.1), .3), 0)], 300, P['dark'], .12); jawed(hole); cull(hole, lambda p: -(p[1] + F(1.5)) - F(9), 0) if 0 else None; a(hole)
    # ---- edges, corners, straps: rings cut out of the same shape, a bit bigger
    a(soft('Bind', [('+', shell(.08), 0), ('&', edges(.46), .05), ('-', rbox((0, 0, 9.8), (4.2, 1.72, 1.4), .3), .05), *[('-', ell((s * EYE.x, EYE.y, EYE.z), ER * 1.06), .05) for s in (-1, 1)]], 2800, P['bind'], .07, 'big_body', shell(-.03), 0)); O[-1]['texel'] = .7
    cz = (H[0] - .25, -H[1] + .25, .35); o = soft('Corner', [('+', shell(.17), 0), ('&', ell(cz, 1.32), .08), ('-', cyl((H[0] - 1.35, -H[1] - .2, 1.55), 1, .62, 1.2), .08)], 620, P['gold'], .055, 'big_body', shell(.02), 0, box=((3, -2.7, -.2), (5.2, -.6, 2.2))); o['twin'] = 'xy'; o['texel'] = 1.2; a(o)
    m = Mesh(); [nail(m, p, n, .13, P['steel']) for p, n in (((4.0, -2.36, .62), (0, -1, 0)), ((4.82, -1.6, .62), (1, 0, 0)), ((4.05, -2.36, 1.32), (0, -1, 0)), ((4.82, -1.75, 1.3), (1, 0, 0)))]; a(done(m, 'CornerNails', 'big_body', rep=14, twin='xy', lod=0))
    band = lambda P_: np.abs(P_[0] - F(3.62)) - F(.43); o = soft('Strap', [('+', shell(.13), 0), ('&', band, .06), ('-', rbox((0, 0, 9.8), (4.2, 1.72, 1.4), .3), .03)], 1000, P['navy'], .06, 'big_body', shell(.02), 0, box=((3, -3.6, -.25), (4.3, 2.8, 9.8))); o['twin'] = 'x'; a(o)
    def ring(m, c, R, w, h, r, mt, bar=True, prong=True, n=8):
        """Buckle. R columns: across, out, along."""
        c = V(c); p = []
        for i in range(24):
            t = tau * i / 24; e = .42; u, v = [math.copysign(abs(q) ** e, q) for q in (cos(t), sin(t))]; p.append(c + R @ V((u * w, 0, v * h)))
        m.tube(p, [(r, r)] * 24, mt, n, R.col[1], closed=True)
        if bar: m.tube([c + R @ V((-w, 0, 0)), c + R @ V((w, 0, 0))], r * .72, mt, n)
        if prong: m.tube([c + R @ V((0, r * .9, 0)), c + R @ V((0, r * 1.5, h * .5)), c + R @ V((0, r * 1.1, h * 1.12))], [r * .6, r * .55, r * .45], P['steel'], 7)
    m = Mesh(); z = 3.1; p = con((3.62, -3, z), O_, .16); ring(m, p, Matrix((X, -Y, Z)).transposed(), .66, .52, .13, P['gold']); a(done(m, 'StrapBuckle', 'big_body', twin='x', lod=1))
    m = Mesh()
    for z in (1.7, 2.2, 3.95, 4.45): p = con((3.62, -3, z), O_, .13); m.lathe(p - O_ * .02, O_, [(0, .12), (.05, .12), (.06, .07), (.0, .06)], P['gold'], 8, cap=False)
    a(done(m, 'StrapHoles', 'big_body', twin='x', lod=0))
    m = Mesh()
    for x in (3.3, 3.94): stitches(m, [(x, -3, q) for q in np.linspace(1.0, 8.9, 12)], lambda p, n: con(p, n, .145), lambda p: O_, P['thread'], .42, .24, .03)
    a(done(m, 'StrapThread', 'big_body', rep=10, twin='x', lod=0))
    m = Mesh()      # brass nails along the edges
    for x0, y0, n, pts in ((0, 0, (0, -1, 0), [(4.34, -3, z) for z in np.linspace(1.9, 8.9, 13)]), (0, 0, (1, 0, 0), [(6, -1.9, z) for z in np.linspace(1.9, 8.9, 13)]), (0, 0, (1, 0, 0), [(6, 1.9, z) for z in np.linspace(1.9, 8.9, 13)])):
        for q in pts:
            p = con(q, n, .08); p and nail(m, p, n, .115, P['gold'])
    a(done(m, 'Nails', 'big_body', rep=14, twin='x', lod=0))
    m = Mesh()      # thread around the front and on the sides
    stitches(m, [(x, -3, .85) for x in np.linspace(-3.0, 3.0, 10)], con, lambda p: O_, P['thread'], .4, .24, .035)
    stitches(m, [(6, y, 1.0) for y in np.linspace(-1.5, 1.5, 6)] + [(6, y, 8.6) for y in np.linspace(1.5, -1.5, 6)] + [(6, -1.5, 1.0)], con, lambda p: X, P['thread'], .4, .24, .035); stitches(m, [(-6, y, 1.0) for y in np.linspace(-1.5, 1.5, 6)] + [(-6, y, 8.6) for y in np.linspace(1.5, -1.5, 6)] + [(-6, -1.5, 1.0)], con, lambda p: -X, P['thread'], .4, .24, .035)
    a(done(m, 'Thread', 'big_body', rep=10, lod=0))
    # ---- mouth: a zipper that has been forced
    line = curve([(x, 0, z) for x, z in MOUTH], 4, True); cx, cz_ = 0, 6.42; m = Mesh(); q = []
    for p in line: d = V((p[0] - cx, 0, (p[2] - cz_) * 1.6)).normalized(); s = con((p[0] + d.x * .2, -3, p[2] + d.z * .2), O_, .03); q.append(s)
    m.tube(q, [(.1, .27)] * len(q), P['navy'], 8, O_, closed=True); o = done(m, 'Tape', {}, texel=1.2); jawed(o); a(o)
    m = Mesh()
    for i, (p, d) in enumerate(path_at(line, .44, True)):
        n = V((-d.z, 0, d.x)); c0 = V((cx, 0, cz_)); n = n if n.dot(c0 - V((p.x, 0, p.z))) > 0 else -n
        if abs(p.x) > (2.5 if p.z > mid(p.x) else 2.15): continue
        s = con((p.x - n.x * .12, -3, p.z - n.z * .12), O_, .06); R = Matrix((V((d.x, 0, d.z)).normalized(), O_, V(n))).transposed(); m.box(s + V(n) * .2 + Y * .1, (.15, .2, .25), P['gold'], .06, R); m.box(s + V(n) * .42 + Y * .1, (.19, .16, .09), P['gold'], .05, R)
    o = done(m, 'Teeth', {}, rep=52, texel=1.1); c_ = coords(o); jw = (c_[:, 2] < mid(c_[:, 0])).astype(float); near = jaw_w(c_)      # a tooth never bends
    v0 = 0; jj = np.zeros(len(c_))
    for k in range(0, len(c_), 48): g = slice(k, k + 48); jj[g] = near[g].mean()
    o.vertex_groups.clear(); put(o, {'big_jaw': jj, 'big_body': 1 - jj}); a(o)
    m = Mesh(); s = con((2.98, -3, 6.02), O_, .1); m.box(s, (.3, .2, .34), P['gold'], .09, rot(0, 32, 0)); m.tube([s + V((-.12, -.2, .1)), s + V((.05, -.34, -.1)), s + V((.12, -.24, -.3))], .07, P['gold'], 7)
    R = rot(-6, -9, 0); c = s + V((.16, -.24, -1.0)); m.box(c, (.26, .07, .62), P['gold'], .06, R); m.lathe(c + R @ V((0, -.06, -.32)), R @ V((0, -1, 0)), [(0, .16), (.05, .16), (.06, .1), (.01, .09)], P['navy'], 12, cap=False); a(done(m, 'Puller', 'big_body', lod=1))
    # ---- eyes, lids, locks for eyebrows, bags underneath
    for s, t in ((1, '_L'), (-1, '_R')):
        e = V((s * EYE.x, EYE.y, EYE.z)); a(eyeball('BigEye' + t, e, ER, 'big_eye' + t, .56))
        a(hood('BigLid' + t, e, ER, -22, -s * 9, 'big_lid' + t, P['lidskin'], P['bind']))
        m = Mesh()
        for k, (rr, w, dz) in enumerate(((1.24, .24, 0), (1.42, .2, -.12))): m.tube([e + V((cos(q) * rr * .92, -.62 - .42 * abs(sin(q)) - k * .02, sin(q) * rr + dz)) for q in np.linspace(pi * 1.12, pi * 1.88, 12)], [w * (.35 + .75 * sin(q) ** .7) for q in np.linspace(.05, pi - .05, 12)], P['bag'], 9)
        a(done(m, 'BigBag' + t, 'big_body'))
        # the lock hangs low over the eye
        O += lock('BigBrow' + t, e + V((s * .05, -1.14, .9)), rot(20, -s * 13, 0), 1.3, .42, 'big_lid' + t, P, texel=1.5)
    # ---- lid
    lc, lh = (0, -.03, 10.78), (4.72, 2.28, 1.36); outer = rbox(lc, lh, .62); dome = ell((0, 0, 11.35), (4.2, 1.95, 1.05))
    def lids(off=0):
        x, d = rbox(lc, [q + off for q in lh], .62 + off), ell((0, 0, 11.3), (4.3 + off, 2.0 + off, 1.12 + off))
        def f(P): return smin(x(P), d(P), .4)
        f.box = (np.array((-4.8, -2.4, 9.3)) - off, np.array((4.8, 2.4, 12.6)) + off); return f
    inner = rbox((0, 0, 9.9), (4.3, 1.86, 1.75), .35)
    def lifted(o): o.data.transform(LID); o['tilted'] = [v for c in LID.transposed() for v in c]; return o
    o = soft('Lid', [('+', lids(), 0), ('-', inner, .1), *[('-', chain(q, [.04, .1, .04]), .2) for q in (((-2.2, -2.35, 11.5), (0, -2.4, 11.62), (2.1, -2.35, 11.5)), ((-1.5, -2.35, 11.15), (.1, -2.4, 11.24), (1.6, -2.35, 11.12)))]], 3600 if fine else 3500, P['leather'], .06, 'big_lid'); lon = caster([o]); o['texel'] = .85; L = [o]; b = L.append
    b(soft('LidBind', [('+', lids(.08), 0), ('&', edges(.42, lc, lh), .05), ('-', inner, .05)], 2300, P['bind'], .07, 'big_lid', lids(-.03), 0)); L[-1]['texel'] = .7
    o = soft('LidCorner', [('+', lids(.17), 0), ('&', ell((lh[0] - .3, -lh[1] + .2, 11.85), 1.22), .08), ('-', cyl((3.35, -2.4, 10.85), 1, .55, 1.2), .08)], 620, P['gold'], .055, 'big_lid', lids(.02), 0, box=((3, -2.8, 10), (5.2, -.7, 12.7))); o['twin'] = 'xy'; o['texel'] = 1.2; b(o)
    o = soft('LidStrap', [('+', lids(.13), 0), ('&', band, .06), ('-', inner, .03)], 800, P['navy'], .06, 'big_lid', lids(.02), 0, box=((3, -2.8, 9.2), (4.3, 2.8, 12.8))); o['twin'] = 'x'; b(o)
    m = Mesh(); [nail(m, p, n, .13, P['steel']) for p, n in (((3.98, -2.47, 11.72), (0, -1, 0)), ((4.96, -1.62, 11.72), (1, 0, 0)), ((3.95, -1.5, 12.32), (0, 0, 1)))]; b(done(m, 'LidCornerNails', 'big_lid', rep=14, twin='xy', lod=0)); m = Mesh()
    for x in np.linspace(.35, 3.0, 5):
        for n, y in (((0, -1, 0), -3), ((0, 1, 0), 3)): p = lon((x, y, 9.66), n, .08); p and nail(m, p, n, .115, P['gold'])
    for y in np.linspace(-1.3, 1.3, 4): p = lon((6, y, 9.66), X, .08); p and nail(m, p, X, .115, P['gold'])
    b(done(m, 'LidNails', 'big_lid', rep=14, twin='x', lod=0)); m = Mesh(); stitches(m, [(x, -3, 10.02) for x in np.linspace(-3.1, 3.1, 8)], lon, lambda p: O_, P['thread'], .4, .24, .035); stitches(m, [(x, 3, 10.02) for x in np.linspace(-3.1, 3.1, 8)], lon, lambda p: Y, P['thread'], .4, .24, .035); stitches(m, [(3.1, y, 14) for y in np.linspace(-1.5, 1.5, 6)] + [(-3.1, y, 14) for y in np.linspace(1.5, -1.5, 6)] + [(3.1, -1.5, 14)], lon, lambda p: Z, P['thread'], .4, .24, .035); b(done(m, 'LidThread', 'big_lid', rep=10, lod=0))
    m = Mesh()      # catches for the locks, still on the lid
    for s in (-1, 1): p = lon((s * EYE.x, -3, 9.85), O_, .06); m.box(p + Z * .12, (.5, .1, .34), P['gold'], .08); m.box(p + V((0, -.12, .2)), (.26, .1, .2), P['gold'], .06); [nail(m, p + V((s2 * .36, -.1, .24)), O_, .07, P['steel']) for s2 in (-1, 1)]
    for s in (-1, 1): [m.tube([V((s * 2.4 + d - .42, 2.52, TOP + .05)), V((s * 2.4 + d + .42, 2.52, TOP + .05))], .16, P['gold'], 9) for d in (0,)]; m.box((s * 2.4, 2.4, TOP + .5), (.42, .12, .42), P['gold'], .08)
    b(done(m, 'Catches', 'big_lid', lod=1)); m = Mesh(); [m.box((s * 2.4, 2.32, TOP - .45), (.42, .12, .42), P['gold'], .08) for s in (-1, 1)]; a(done(m, 'HingeLow', 'big_body', lod=1))
    b(quilt((-4.25, 1.8, 11.45), (8.5, 0, 0), (0, -3.6, 0), (0, 0, -1), 28, 12, 7, .3, P['pink'], 'LidLining', 'big_lid')); m = Mesh()
    for j in (0, 1):
        for q0, q1, n in (((-4.24, 1.78, 0), (4.24, 1.78, 0), (0, -1, 0)), ((4.24, 1.78, 0), (4.24, -1.8, 0), (-1, 0, 0)), ((4.24, -1.8, 0), (-4.24, -1.8, 0), (0, 1, 0)), ((-4.24, -1.8, 0), (-4.24, 1.78, 0), (1, 0, 0))): 
            if j == 0: quilt(V(q0) + Z * 9.62, V(q1) - V(q0), (0, 0, 1.85), n, max(6, int((V(q1) - V(q0)).length * 1.8)), 3, max(2, round((V(q1) - V(q0)).length / 1.2)), .12, P['pink'], None, None, m=m)
    b(done(m, 'LidSides', 'big_lid')); b(patch('Stamp', 'stamp_unclaimed', (-2.35, -2.2, 11.3), X, Z, 2.1, 2.1, lon, 'big_lid', 'b0642c', lift=.012, texel=1.5, rough=.45)) if 0 else None
    m = Mesh(); [m.box((s * 1.75, .1, 12.42), (.36, .5, .12), P['gold'], .08) for s in (-1, 1)]; [m.tube([V((s * 1.75 - .3, .1, 12.62)), V((s * 1.75 + .3, .1, 12.62))], .17, P['gold'], 9) for s in (-1, 1)]; [nail(m, (s * 1.75, .1 + d, 12.52), Z, .09, P['steel']) for s in (-1, 1) for d in (-.36, .36)]; b(done(m, 'HandleFeet', 'big_lid', lod=1))
    q = curve([(-1.75, .1, 12.55), (-1.72, .1, 13.2), (-1.2, .1, 13.95), (0, .1, 14.2), (1.2, .1, 13.95), (1.72, .1, 13.2), (1.75, .1, 12.55)], 5); m = Mesh(); m.tube(q, [(.24 + .14 * sin(pi * i / (len(q) - 1)) ** 2, .3 + .22 * sin(pi * i / (len(q) - 1)) ** 2) for i in range(len(q))], P['bind'], 12, X)
    for i in (5, 7, 22, 24): m.tube([V(q[i]), V(q[i + 1])], [(.36, .46)] * 2, P['gold'], 12, X)
    b(done(m, 'Handle', 'big_handle'))
    m = Mesh(); sp = path_at(q[8:22], .3); [m.box(p + V((0, -.5 if 0 else -.44, 0)), (.02, .02, .02), P['thread'], .01) for p, d in ()]
    for k in (-1, 1): stitches(m, [V(p) + V((0, 0, 0)) for p in q[8:23]], lambda p, n: V(p) + V(n) * .47, lambda p, k=k: (0, k, .25), P['thread'], .3, .18, .028)
    b(done(m, 'HandleThread', 'big_handle', rep=10, lod=0))
    bar = Paint('EB barcode', 'fffdf5', .5, wear=0, grain=.1, ao=.2); bc = V((-1.05, -.52, 13.1)); bar.decal('barcode', projector('barcode', bc, rot(0, 10, 0) @ X, rot(0, 10, 0) @ Z, .56, 1.96, 3), .02); m = Mesh(); R = rot(0, 10, 0); m.box(bc + R @ V((0, 0, .0)), (.28, .025, .98), bar.finish(), .02, R); m.tube([V((-1.0, -.45, 13.95)), V((-1.0, .1, 14.42)), V((-1.0, .62, 13.95)), V((-.95, .55, 13.2))], [(.28, .025)] * 4, P['white'], 6, X); b(done(m, 'Barcode', 'big_handle', texel=1.6, lod=1))
    m = Mesh(); r = random.Random(3)      # what a spider can do in nine years
    hub = V((2.2, .1, 12.9)); ends = [V((1.78, .1, 13.4)), V((1.86, .1, 12.75)), V((2.4, .1, 12.42)), V((3.15, .1, 12.38)), V((2.6, .1, 13.05)) if 0 else V((1.35, .1, 13.9))]
    [m.tube([e, hub + (e - hub) * .08], .014, P['white'], 4) for e in ends]; [m.tube([hub + (ends[i] - hub) * k + V((0, 0, 0)) for i in (4, 0, 1, 2, 3)], .012, P['white'], 4) for k in (.3, .55, .8)]; b(done(m, 'Cobweb', 'big_lid', lod=0, texel=.4))
    O += [lifted(o) for o in L if o is not None]
    # ---- the tag on its cord
    m = Mesh(); c = TAG + V((.72, -.98, -1.5)); R = rot(-3, 9, 0); f = projector('heavy', c, R @ X, R @ Z, 3.2, 1.8, .7); g = projector('liquids', c, -(R @ X), R @ Z, 3.2, 1.8, .7); q = Paint('EB tag', 'fff0cf', .5, wear=0, grain=.15, ao=.2).decal('tag_heavy', f, .1).decal('tag_liquids', g, .1).finish()
    m.box(c, (1.6, .05, .9), q, .06, R); fr = [c + R @ V((math.copysign(abs(cos(t)) ** .35, cos(t)) * 1.68, 0, math.copysign(abs(sin(t)) ** .35, sin(t)) * .98)) for t in np.arange(28) * tau / 28]; m.tube(fr, .13, P['bind'], 8, closed=True); m.lathe(c + R @ V((-1.2, .1, 1.1)), R @ Y, [(-.22, .24), (.02, .24), (.02, .13), (-.22, .13)], P['gold'], 12, cap=False, closed=True); O.append(done(m, 'Tag', 'big_tag', texel=2.4))
    m = Mesh(); h = c + R @ V((-1.2, 0, 1.15)); m.tube(curve([h, h + V((-.1, -.05, .5)), TAG + V((-.3, -.1, .15)), TAG + V((-.42, .5, .3)), TAG + V((-.42, 1.3, .2))], 4), .055, P['cream'], 7); O.append(done(m, 'Cord', 'big_tag', lod=1))
    # ---- arms: two more straps, with buckles for fists
    J = [S0, S1, S2, S3]; pts = curve([S0 + V((-.55, 0, .2)), S0, S0.lerp(S1, .55) + V((.16, 0, .1)), S1, S1.lerp(S2, .5) + V((.06, 0, 0)), S2, S3, S3 + (S3 - S2).normalized() * .35], 4); m = Mesh(); rows = []
    for i, p in enumerate(pts): d = V(pts[min(i + 1, len(pts) - 1)]) - V(pts[max(i - 1, 0)]); R = arm_frame(d); rows.append((V(p), R.col[0] * .64, R.col[1] * .2))
    m.loft(rows, P['navy'], 14, k=.4); o = done(m, 'Arm', {}, twin='x'); c_ = coords(o)
    def along(c_):
        best = np.full(len(c_), 9e9); val = np.zeros(len(c_))
        for k in range(3): p, d = np.array(J[k]), np.array(J[k + 1] - J[k]); t = np.clip(((c_ - p) @ d) / (d @ d), 0 if k else -1, 1 if k < 2 else 2); q = ((c_ - p - t[:, None] * d) ** 2).sum(1); val = np.where(q < best, k + t, val); best = np.minimum(best, q)
        return val
    def arm_w(o): t = along(coords(o)); o.vertex_groups.clear(); w1, w2 = st(t, .72, 1.28), st(t, 1.72, 2.28); return put(o, {'big_arm1_L': 1 - w1, 'big_arm2_L': w1 * (1 - w2), 'big_arm3_L': w1 * w2})
    arm_w(o); O.append(o); m = Mesh()
    for e in (-.5, .5): stitches(m, [r_[0] + r_[1].normalized() * e for r_ in rows[4:-3]], lambda p, n: V(p) + V(n) * .2, lambda p: arm_frame(J[int(min(2, along(np.array([p]))[0]))+1] - J[int(min(2, along(np.array([p]))[0]))]).col[1], P['thread'], .42, .24, .032)
    o = done(m, 'ArmThread', {}, rep=10, twin='x', lod=0); arm_w(o); O.append(o); m = Mesh()
    for i in (13, 16, 19): R = arm_frame(V(pts[i + 1]) - V(pts[i - 1])); m.lathe(V(pts[i]) + R.col[1] * .19, R.col[1], [(0, .15), (.05, .15), (.06, .09), (.0, .08)], P['gold'], 9, cap=False)
    o = done(m, 'ArmHoles', {}, twin='x', lod=0); arm_w(o); O.append(o)
    R = arm_frame(S3 - S2); m = Mesh(); c = S3 + R.col[2] * .55; ring(m, c, R, 1.02, .92, .3, P['gold'], n=10); m.box(c + R @ V((0, .03, .0)), (.5, .3, .3), P['navy'], .1, R); O.append(done(m, 'Fist', 'big_arm3_L', twin='x', texel=1.3))
    m = Mesh(); m.lathe(S0 + V((-.42, 0, .15)), X, [(0, .98), (.16, .98), (.26, .84), (.3, .45), (.42, .4), (.5, .2)], P['gold'], 20); [nail(m, S0 + V((-.2, cos(q) * .74, .15 + sin(q) * .74)), X, .1, P['steel']) for q in np.arange(6) * tau / 6]; O.append(done(m, 'Shoulder', 'big_body', twin='x', lod=1))
    # ---- the back: a hatch, with everything he ever packed behind it
    m = Mesh(); a(soft('Flap', [('+', rbox((0, 2.38, 4.62), (3.08, .2, 3.08), .18), 0), ('+', ell((0, 2.42, 4.62), (2.5, .42, 2.5)), .3)], 800, P['leather'], .07, 'big_flap')); fon = caster([O[-1]]); a(soft('FlapBind', [('+', rbox((0, 2.38, 4.62), (3.2, .28, 3.2), .2), 0), ('-', rbox((0, 2.5, 4.62), (2.75, .9, 2.75), .3), .05)], 1000, P['bind'], .07, 'big_flap'))
    stitches(m, [(-2.45, 4, 2.15), (2.45, 4, 2.15), (2.45, 4, 7.1), (-2.45, 4, 7.1), (-2.45, 4, 2.15)], fon, lambda p: Y, P['thread'], .4, .24, .035); a(done(m, 'FlapThread', 'big_flap', rep=10, lod=0)); m = Mesh()
    for s in (-1, 1): m.box((s * 1.7, 2.78, 7.55), (.42, .14, .5), P['gold'], .09); nail(m, (s * 1.7, 2.92, 7.35), Y, .13, P['steel']); m.tube([V((s * 1.7 - .55, 2.66, 1.58)), V((s * 1.7 + .55, 2.66, 1.58))], .18, P['gold'], 9)
    a(done(m, 'FlapLocks', 'big_flap', lod=1)); a(patch('WayUp', 'way_up', (.1, 2.9, 4.7), -X + Z * .06, Z + X * .06, 2.5, 3.8, fon, 'big_flap'))
    a(quilt((-2.75, 1.95, 1.87), (5.5, 0, 0), (0, 0, 5.5), (0, -1, 0), 20, 20, 5, .16, P['pink'], 'FlapLining', 'big_flap')); a(quilt((-2.8, 1.38, 1.82), (5.6, 0, 0), (0, 0, 5.6), (0, 1, 0), 20, 20, 5, .32, P['pink'], 'BackLining', 'big_body'))
    a(quilt((-4.15, -1.68, 8.5), (8.3, 0, 0), (0, 3.36, 0), (0, 0, 1), 26, 10, 7, .3, P['pink'], 'TopLining', 'big_body'))
    m = Mesh()
    for q0, q1, n in (((-4.17, 1.7, 0), (4.17, 1.7, 0), (0, -1, 0)), ((4.17, 1.7, 0), (4.17, -1.7, 0), (-1, 0, 0)), ((-4.17, -1.7, 0), (-4.17, 1.7, 0), (1, 0, 0))): quilt(V(q0) + Z * 8.5, V(q1) - V(q0), (0, 0, .86), n, max(6, int((V(q1) - V(q0)).length * 1.6)), 2, max(2, round((V(q1) - V(q0)).length / 1.2)), .08, P['pink'], None, None, m=m)
    a(done(m, 'TopSides', 'big_body'))
    # ---- laundry
    m = Mesh(); sock(m, [(-4.0, -1.3, 9.62), (-4.05, -2.1, 9.72), (-4.1, -2.72, 9.2), (-4.1, -2.82, 8.2), (-4.0, -2.9, 7.55), (-3.45, -3.05, 7.3)], .36, P['sock_red'], P['red'], P['red'], .55, X); sock(m, [(.0, -1.3, 9.35), (.0, -2.1, 9.6), (.02, -2.7, 9.2), (.0, -2.85, 8.75), (.05, -2.95, 8.55)], .2, P['white'], P['teal'], P['teal'], .5, X) if 0 else None
    sock(m, [(-1.5, .3, 9.1), (-.6, .2, 9.35), (.4, .4, 9.3), (.9, -.1, 9.2), (1.0, -.7, 9.1)], .4, P['sock_navy'], P['navy'], P['navy'], .7); m.ball((-2.7, .5, 9.05), (.75, .6, .5), P['teal'], 12, 7); m.ball((2.7, .6, 9.05), (.7, .7, .5), P['hearts'], 12, 7); m.ball((-3.4, -.6, 9.0), (.5, .5, .42), P['sock_red'], 10, 6); a(done(m, 'Laundry', 'big_body'))
    g = [[V((3.12 + 1.35 * u + .1 * sin(v * 5), (-1.2 - 1.75 * min(1, v * 3) - .06 * sin(u * 14) * v - .12 * v), 9.62 + .12 * sin(min(1, v * 3) * pi) - max(0, v - .25) * (2.75 + .35 * (abs(u - .5) < .28) - .5 * u))) for u in np.linspace(0, 1, 11)] for v in np.linspace(0, 1, 13)]; m = Mesh(); sheet(m, g, P['floral'], -.07); m.tube(curve([(4.2, -2.95, 8.75), (4.75, -3.05, 8.25), (5.1, -3.0, 7.7)], 3), [(.36, .2), (.38, .2), (.4, .2), (.42, .2), (.43, .2), (.44, .2), (.45, .2)], P['floral'], 10, X); a(done(m, 'Shirt', 'big_body'))
    m = Mesh()      # behind the hatch
    sock(m, [(-1.9, 1.6, 6.6), (-1.2, 1.95, 6.2), (-.7, 1.9, 5.4), (-.1, 1.95, 5.1)], .34, P['sock_red'], P['red'], P['red'], .6); sock(m, [(2.0, 1.6, 3.0), (1.4, 1.95, 3.4), (1.3, 1.9, 4.2), (.7, 1.95, 4.5)], .34, P['sock_navy'], P['navy'], P['navy'], .6); m.ball((1.5, 1.72, 6.2), (.85, .34, .6), P['hearts'], 12, 7); m.ball((-1.5, 1.72, 3.1), (.8, .34, .62), P['teal'], 12, 7); a(done(m, 'BackLaundry', 'big_body', lod=1))
    # ---- where he has been
    for name, im, c, ang, w, h, sh, side in (('Coast', 'sticker_coast', (-1.75, -3, 3.55), 8, 2.35, 2.35, 'disc', 0), ('Ship', 'sticker_ship', (1.5, -3, 2.2), -9, 2.25, 2.25, 'disc', 0), ('Corn', 'sticker_corn', (1.75, -3, 4.25), 7, 1.35, 1.74, 'rect', 0), ('Redwater', 'sticker_redwater', (-1.5, -3, 1.75), -5, 2.2, 1.65, 'rect', 0), ('Dam', 'sticker_dam', (6, -.05, 3.0), -8, 2.35, 2.35, 'oct', 1), ('Coast2', 'sticker_corn', (-6, 0, 3.1), 9, 1.9, 2.44, 'rect', -1)):
        r_, u_ = (X, Z) if not side else (Y * side, Z); q = (radians(ang)); r2, u2 = r_ * cos(q) + u_ * sin(q), u_ * cos(q) - r_ * sin(q); on_ = lambda p, n, l=0, k=dict(Ship=.03, Corn=.045).get(name, .02): con(p, n, k if l else 0); o = patch(name, im, c, r2, u2, w, h, on_, {}, shape=sh); jawed(o) if not side else put(o, 'big_body'); a(o)
    D.objects.remove(bare); return O


def damage(P):
    """What half a fight leaves behind."""
    O = []; bare = solid('bare', [('+', shell(), 0)], 9000, P['leather'], .09); con = caster([bare]); O_ = V((0, -1, 0)); m = Mesh()
    plaster(m, P, (-2.95, -3, 4.95), O_, 40, 1.15, .42, con); plaster(m, P, (-2.95, -3, 4.95), O_, -40, 1.15, .42, con, .13); plaster(m, P, (6, .5, 6.4), X, 25, 1.2, .42, con); plaster(m, P, (-6, -.4, 6.9), -X, -20, 1.2, .42, con); O.append(done(m, 'BigPlasters', 'big_body'))
    m = Mesh(); g = P['teal']; c = V((2.6, -3, .95)); q = [con(c + V((x, 0, z)), O_, .05) for x, z in ((-.9, -.55), (.85, -.7), (1.0, .55), (-.75, .7))]; k = [q[0].lerp(q[1], t) for t in np.linspace(0, 1, 5)]; g2 = [[con(c + V(((1 - v) * ((1 - u) * -.9 + u * .85) + v * ((1 - u) * -.75 + u * 1.0), 0, (1 - v) * ((1 - u) * -.55 + u * -.7) + v * ((1 - u) * .7 + u * .55))), O_, .07) for u in np.linspace(0, 1, 7)] for v in np.linspace(0, 1, 6)]; e = sheet(m, g2, P['hearts'], .08); stitches(m, e, lambda p, n: V(p) + V(n) * .03, lambda p: O_, P['thread'], .3, .3, .045, True); O.append(done(m, 'BigPatch', 'big_body'))
    # the leather has split on one lid corner and the stuffing comes out, held by tape
    m = Mesh(); r = random.Random(5)
    for i in range(9): m.ball(up((-3.0 + r.uniform(-.5, .5), -2.2 + r.uniform(-.25, .1), 12.0 + r.uniform(-.3, .3))), r.uniform(.22, .4), P['white'], 9, 6)
    for x, ang in ((-3.5, 12), (-2.45, -14)): R = LID.to_3x3() @ rot(0, ang, 0); m.tube([up((x, -2.42, 11.1)), up((x + .02, -2.55, 11.7)), up((x + .05, -2.45, 12.2)), up((x + .08, -1.9, 12.55)), up((x + .1, -1.2, 12.62))], [(.26, .04)] * 5, P['tape'], 6, X)
    O.append(done(m, 'BigStuffing', 'big_lid')); D.objects.remove(bare); return O


if __name__ == '__main__':
    reset(); P = nice(1); paints(P); O = make(P); T = {o.name: tri_count(o) for o in O}; print(sum(T.values()), T)
    O = expand(O); print('with copies', sum(tri_count(o) for o in O)); bpy.ops.wm.save_as_mainfile(filepath=WORK + '/raw-big.blend')
