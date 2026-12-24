"""The middle one: a hard shell on four wheels that never agree. Forward is -Y, metres, origin on the ground."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
H = (2.92, 1.5, 2.5); C = (0, 0, 3.45); TOP = 5.95; HINGE = V((0, 1.5, TOP)); LID = about(HINGE, rot(-19)) @ about((0, 0, 6.3), rot(0, 5, 0))
EYES = {'_L': (V((1.12, -1.2, 6.32)), 1.0), '_R': (V((-1.02, -1.22, 6.12)), .82)}; WHEELS = {n: V((x * 2.25, y * 1.0, .95)) for n, x, y in (('FL', 1, -1), ('FR', -1, -1), ('BL', 1, 1), ('BR', -1, 1))}
TIE = V((.98, -1.75, 3.8)); GRIP = LID @ V((0, .7, 7.35)); GRIP2 = LID @ V((0, .7, 8.5))
MOUTH = [(-1.95, 4.5), (-1.1, 4.2), (0, 4.12), (1.05, 4.36), (2.15, 5.1), (1.95, 4.5), (1.25, 3.62), (.1, 3.12), (-.95, 3.22), (-1.65, 3.75)]
def mid(x): return 3.72 + .13 * x + .16 * x * x
def jaw_w(c): x, y, z = c.T; d = mid(x) - z; return st(d, -.1, .15) * (1 - st(d, .7, 1.7)) * (1 - st(np.abs(x), 1.4, 2.3)) * (1 - st(y, -1.1, -.6))
def jawed(o): j = jaw_w(coords(o)); o.vertex_groups.clear(); return put(o, {'mid_jaw': j, 'mid_body': 1 - j})


def ribbed(c, h, r, off, belly, calm=None, amp=.12):
    b = rbox(c, [q + off for q in h], r + off)
    def f(P):
        d = b(P)
        if belly: d = smin(d, belly(off)(P), .35)
        x, y, z = [np.abs(P[i] - F(c[i])) for i in range(3)]; fr = np.clip((y - F(h[1] - .45)) / F(.3), 0, 1); w = np.maximum(np.cos(P[0] * F(tau / .84)), -.35) * fr * np.clip((F(h[0] - .5) - x) / F(.25), 0, 1) + np.maximum(np.cos(P[1] * F(tau / .75)), -.35) * (1 - fr) * np.clip((F(h[1] - .35) - y) / F(.2), 0, 1); w = w * np.clip((F(h[2] - .3) - z) / F(.3), 0, 1) if c[2] < 5 else w
        if calm: w = w * calm(P)
        return d - F(amp) * w
    f.box = (np.array(c) - np.array(h) - off - .55, np.array(c) + np.array(h) + off + .55); return f


def calm(P): return np.clip((np.sqrt((P[0] / F(2.35)) ** 2 + ((P[2] - F(4.3)) / F(1.5)) ** 2) - F(1)) * F(3), 0, 1) if True else 1
def shell(off=0): return ribbed(C, H, .55, off, lambda o: ell((0, -.95, 3.4), (2.8 + o, 1.0 + o, 2.4 + o)), lambda P: np.where(P[1] < 0, calm(P), F(1)))


def paints(P):
    P['shell'] = Paint('EB shell', '46b4e6', .24, wear=.35, wear_col='bfe9fb', grain=.45, ao=.8, shade=(.8, 3.4, '2b86c0', .5)).finish(); P['blue'] = Paint('EB blue', '236fa6', .4, wear=.4, wear_col='8fd0ee', grain=.4).finish(); P['bluelid'] = Paint('EB bluelid', '2f93c9', .35, wear=0, grain=.4, ao=.7).finish()


def make(P):
    O = []; a = O.append; body = shell(); O_ = V((0, -1, 0)); out = np.array(MOUTH, float); my = lambda q: np.maximum(poly2(q[0], q[2], out, .08), np.maximum(q[1] + F(.7), F(-3) - q[1])); my.box = (np.array((-2.5, -3, 2.7)), np.array((2.7, -.6, 5.6)))
    dent = [('-', ell((-2.45, -1.95, 2.95), (.8, .62, .72)), .25), ('-', chain([(-3.0, -1.5, 3.5), (-2.4, -1.6, 2.95), (-1.8, -1.95, 2.5)], [.05, .13, .04]), .15)]
    o = solid('Mid', [('+', body, 0), ('-', rbox((0, 0, 6.05), (2.6, 1.15, .8), .25), .1), ('-', my, .12), *dent, *[('-', ell(e, r * 1.05), .1) for e, r in EYES.values()]], 11000 if FINE >= 1 else 6000, P['shell'], .045 / FINE); jawed(o); a(o); on = caster([o]); bare = solid('bare', [('+', shell(), 0)], 9000, P['shell'], .07); con = caster([bare])
    hole = solid('MidThroat', [('+', rbox((0, -.9, 4.1), (2.3, .35, 1.15), .25), 0)], 300, P['dark'], .1); jawed(hole); a(hole)
    # rim, bumpers, tape
    rim = lambda q: np.abs(q[2] - F(5.72)) - F(.2); a(soft('MidRim', [('+', shell(.09), 0), ('&', rim, .05), ('-', rbox((0, 0, 6.05), (2.6, 1.15, .8), .25), .03), *[('-', ell(e, r * 1.06), .04) for e, r in EYES.values()]], 1500, P['navy'], .055, 'mid_body', shell(-.02), 0, box=((-3.4, -2.6, 5.4), (3.4, 2, 6.1))))
    o = soft('MidBumper', [('+', rbox(C, [q + .16 for q in H], .72), 0), ('&', ell((2.7, -1.25, 1.2), 1.02), .08)], 620, P['navy'], .055, 'mid_body', shell(.0), 0, box=((1.6, -2.0, .7), (3.3, -.1, 2.4))); o['twin'] = 'xy'; a(o); m = Mesh(); [nail(m, p, n, .1, P['gold']) for p, n in (((2.35, -1.67, 1.45), (0, -1, 0)), ((3.09, -1.0, 1.45), (1, 0, 0)))]; a(done(m, 'MidBumperNails', 'mid_body', rep=14, twin='xy', lod=0))
    q = radians(5); band = lambda p: np.abs((p[2] - F(2.0)) * F(cos(q)) - p[0] * F(sin(q))) - F(.47); a(soft('MidTape', [('+', shell(.035), 0), ('&', band, .02), *[(o_, f, k) for o_, f, k in dent]], 2200, P['red'], .055, 'mid_body', shell(.0), 0, box=((-3.4, -2.6, .9), (3.4, 2, 3.1)))); a(patch('Fragile', 'tape_fragile', (-.55, -3, 1.98), X * cos(q) + Z * sin(q), Z * cos(q) - X * sin(q), 2.75, .78, caster([O[-1], O[0]]), 'mid_body', r=.02, lift=.13, n=16))
    # ---- mouth
    line = curve([(x, 0, z) for x, z in MOUTH], 4, True); m = Mesh(); s_ = []
    for p in line: d = V((p[0], 0, (p[2] - 3.95) * 1.5)).normalized(); s_.append(con((p[0] + d.x * .12, -3, p[2] + d.z * .12), O_, .0))
    m.tube(s_, [(.09, .17)] * len(s_), P['blue'], 8, O_, closed=True); o = done(m, 'MidLips', {}); jawed(o); a(o); m = Mesh(); rn = random.Random(8); k_ = 0; ids = []
    for i, (p, d) in enumerate(path_at(line, .56, True)):
        n = V((-d.z, 0, d.x)); n = n if n.z * (mid(p.x) - p.z) > 0 else -n
        if p.x > 1.72 or p.x < -1.6 or (abs(p.x - 1.0) < .45 and p.z < mid(p.x)): continue
        up_ = p.z > mid(p.x); l = rn.uniform(.24, .33) if up_ else rn.uniform(.17, .24); s = con((p.x, -3, p.z), O_, -.12); R = Matrix((V((d.x, 0, d.z)).normalized(), O_, V(n))).transposed() @ rot(0, rn.uniform(-9, 9), 0); v0 = len(m.v); m.box(s + V(n) * (l * .72), (.235, .13, l), P['gold'] if k_ == 5 else P['ivory'], .07, R); ids.append((v0, len(m.v))); k_ += 1
    o = done(m, 'MidTeeth', {}, rep=26, texel=1.2); c_ = coords(o); w = jaw_w(c_); jj = np.zeros(len(c_))
    for i, j in ids: jj[i:j] = w[i:j].mean() if c_[i:j, 2].mean() < mid(c_[i:j, 0].mean()) else 0
    o.vertex_groups.clear(); put(o, {'mid_jaw': jj, 'mid_body': 1 - jj}); a(o)
    m = Mesh(); q = curve([(.9, -.95, 4.0, .2, .1), (.95, -1.45, 3.95, .26, .12), (1.0, -1.98, 3.66, .3, .1), (1.06, -2.24, 3.1, .33, .08), (1.14, -2.34, 2.4, .42, .08), (1.24, -2.4, 1.7, .54, .08), (1.3, -2.42, 1.4, .5, .08), (1.35, -2.42, .95, .03, .04)], 3); m.tube([p[:3] for p in q], [(p[3], p[4]) for p in q], P['tie'], 10, X, k=.55); a(done(m, 'MidTie', 'tongue', texel=1.3))
    # ---- eyes: far too open, and not the same size
    for t, (e, r) in EYES.items():
        s = 1 if t == '_L' else -1; a(eyeball('MidEye' + t, e, r, 'mid_eye' + t, .46)); a(hood('MidHood' + t, e, r, -58, -s * 6, 'mid_lids', P['bluelid'], P['blue'])); O += lock('MidBrow' + t, e + V((s * .02, -r * .62, r * 1.13)), rot(24, (-17 if s > 0 else 14), 0), r * .92, r * .29, 'mid_lids', P, .75, texel=1.4)
        m = Mesh(); m.tube([e + V((cos(k) * r * 1.02, -r * (.5 + .38 * abs(sin(k))), sin(k) * r)) for k in np.linspace(pi * 1.12, pi * 1.88, 11)], [r * .14 * (.4 + .7 * sin(k)) for k in np.linspace(.05, pi - .05, 11)], P['blue'], 8); a(done(m, 'MidBag' + t, 'mid_body'))
    c = con((.02, -3, 5.08), O_, .04); m = Mesh(); m.box(c, (.62, .13, .3), P['steel'], .08); [m.lathe(c + V((x - .15, -.1, 0)), X, [(0, .2), (.03, .235), (.27, .235), (.3, .2)], P['navy'], 12) for x in (-.38, 0, .38)]; a(done(m, 'MidNose', 'mid_body')); a(patch('Dials', 'dials', c + V((0, -.36, 0)), X, Z, 1.08, .3, lambda p, n, l=0: V((p[0], c.y - .335 - l, p[2])), 'mid_body', 'c3ccd2', r=.05, texel=3.4))
    # ---- lid
    lc, lh = (0, -.02, 6.68), (3.0, 1.58, .74); L = []; b = L.append; inner = rbox((0, 0, 6.1), (2.68, 1.24, .95), .25); ls = lambda off=0: ribbed(lc, lh, .5, off, lambda o: ell((0, 0, 6.95), (2.7 + o, 1.35 + o, .58 + o)))
    b(soft('MidLid', [('+', ls(), 0), ('-', inner, .08)], 6000 if FINE >= 1 else 3500, P['shell'], .045, 'mid_lid')); b(soft('MidLidRim', [('+', rbox(lc, [q + .09 for q in lh], .59), 0), ('&', lambda q: np.abs(q[2] - F(6.13)) - F(.19), .05), ('-', inner, .03)], 1300, P['navy'], .055, 'mid_lid', rbox(lc, lh, .5), .03))
    o = soft('MidLidBumper', [('+', rbox(lc, [q + .16 for q in lh], .66), 0), ('&', ell((2.8, -1.35, 7.25), .85), .08)], 560, P['navy'], .055, 'mid_lid', rbox(lc, lh, .5), .03, box=((1.8, -2.1, 6.3), (3.4, -.3, 7.8))); o['twin'] = 'xy'; b(o)
    b(quilt((-2.65, 1.2, 7.03), (5.3, 0, 0), (0, -2.4, 0), (0, 0, -1), 22, 10, 6, .2, P['pink'], 'MidLidLining', 'mid_lid')); m = Mesh()
    for q0, q1, n in (((-2.66, 1.22, 0), (2.66, 1.22, 0), (0, -1, 0)), ((2.66, 1.22, 0), (2.66, -1.22, 0), (-1, 0, 0)), ((2.66, -1.22, 0), (-2.66, -1.22, 0), (0, 1, 0)), ((-2.66, -1.22, 0), (-2.66, 1.22, 0), (1, 0, 0))): quilt(V(q0) + Z * 6.02, V(q1) - V(q0), (0, 0, 1.02), n, max(5, int((V(q1) - V(q0)).length * 2)), 3, max(2, round((V(q1) - V(q0)).length / .9)), .07, P['pink'], None, None, m=m)
    b(done(m, 'MidLidSides', 'mid_lid')); m = Mesh(); [m.tube([V((s * 1.6 - .5, 1.66, 5.98)), V((s * 1.6 + .5, 1.66, 5.98))], .12, P['gold'], 8) for s in (-1, 1)]; [m.box((s * 1.15, .7, 7.42), (.26, .3, .1), P['navy'], .06) for s in (-1, 1)]; b(done(m, 'MidFeet', 'mid_lid', lod=1))
    m = Mesh(); [m.tube([V((s * 1.15, .7, 7.3)), V((s * 1.15, .7, 8.6))], .13, P['steel'], 9) for s in (-1, 1)]; [m.lathe((s * 1.15, .7, 8.5), Z, [(0, .19), (.16, .19)], P['navy'], 10) for s in (-1, 1)]; b(done(m, 'MidRods', 'mid_handle1')); m = Mesh(); [m.tube([V((s * 1.15, .7, 8.45)), V((s * 1.15, .7, 9.6))], .09, P['steel'], 8) for s in (-1, 1)]
    q = curve([(-1.25, .7, 9.5), (-1.15, .7, 9.85), (-.6, .7, 9.98), (.6, .7, 9.98), (1.15, .7, 9.85), (1.25, .7, 9.5)], 3); m.tube(q, [(.24, .27)] * len(q), P['navy'], 10, Y); m.lathe((0, .7, 10.12), Z, [(0, .3), (.1, .3), (.14, .2)], P['gold'], 12); b(done(m, 'MidGrip', 'mid_handle2'))
    bar = Paint('EB barcode2', 'fffdf5', .5, wear=0, grain=.1, ao=.2); bc = V((.72, .36, 9.1)); bar.decal('barcode', projector('barcode2', bc, X, Z, .46, 1.5, 2), .02); m = Mesh(); m.box(bc, (.23, .02, .75), bar.finish(), .015); m.tube([V((.72, .4, 9.75)), V((.72, .7, 10.28)), V((.72, 1.02, 9.75)), V((.75, .98, 9.3))], [(.23, .02)] * 4, P['white'], 6, X); b(done(m, 'MidBarcode', 'mid_handle2', texel=1.4, lod=1))
    for o in L: o.data.transform(LID); o['tilted'] = [v for c in LID.transposed() for v in c]
    O += L; a(quilt((-2.55, -1.12, 5.35), (5.1, 0, 0), (0, 2.24, 0), (0, 0, 1), 22, 9, 6, .2, P['pink'], 'MidLining', 'mid_body')); m = Mesh()
    for q0, q1, n in (((-2.57, 1.13, 0), (2.57, 1.13, 0), (0, -1, 0)), ((2.57, 1.13, 0), (2.57, -1.13, 0), (-1, 0, 0)), ((-2.57, -1.13, 0), (-2.57, 1.13, 0), (1, 0, 0))): quilt(V(q0) + Z * 5.32, V(q1) - V(q0), (0, 0, .58), n, max(5, int((V(q1) - V(q0)).length * 2)), 2, max(2, round((V(q1) - V(q0)).length / .9)), .05, P['pink'], None, None, m=m)
    a(done(m, 'MidSides', 'mid_body'))
    # ---- laundry
    m = Mesh(); sock(m, [(-2.2, -.8, 6.0), (-2.25, -1.35, 6.12), (-2.3, -1.78, 5.8), (-2.32, -1.82, 5.1), (-2.28, -1.86, 4.72), (-1.95, -2.0, 4.58)], .25, P['sock_navy'], P['navy'], P['navy'], .55, X, 9); sock(m, [(-1.0, .3, 5.75), (-.3, .2, 5.95), (.5, .4, 5.9), (.8, 0, 5.85)], .3, P['sock_red'], P['red'], P['red'], .7, None, 9); m.ball((1.7, .4, 5.72), (.6, .5, .4), P['hearts'], 11, 6); m.ball((-1.8, .4, 5.72), (.6, .5, .4), P['teal'], 11, 6)
    g = [[V((3.06 + .17 * min(1, v * 4) + .03 * sin(u * 12) * v, -1.0 + 1.9 * u, 5.98 + .05 * sin(min(1, v * 4) * pi) - max(0, v - .2) * (1.5 + .3 * (abs(u - .5) > .16)))) for u in np.linspace(0, 1, 10)] for v in np.linspace(0, 1, 8)]; sheet(m, g, P['hearts'], .06); a(done(m, 'MidLaundry', 'mid_body'))
    m = Mesh(); h = curve([(-3.0, -.75, 3.2), (-3.35, -.7, 3.25), (-3.48, 0, 3.3), (-3.35, .7, 3.25), (-3.0, .75, 3.2)], 3); m.tube(h, [(.16, .24)] * len(h), P['navy'], 9, X); [m.box((-3.0, y, 3.2), (.12, .24, .24), P['gold'], .06) for y in (-.75, .75)]; a(done(m, 'MidSideHandle', 'mid_body')); a(patch('MidDam', 'sticker_dam', (3, .15, 3.35), Y, Z, 1.45, 1.45, con, 'mid_body', shape='oct')); a(patch('MidCoast', 'sticker_redwater', (-.9, 3, 3.9), -X + Z * .15, Z + X * .15, 2.2, 1.65, con, 'mid_body')); a(patch('MidShip', 'sticker_ship', (1.2, 3, 3.3), -X - Z * .1, Z - X * .1, 1.7, 1.7, con, 'mid_body', shape='disc'))
    # ---- wheels
    for n, p in WHEELS.items():
        m = Mesh(); m.lathe(p + Z * .06, -Z, [(0, .42), (.14, .42), (.2, .3)], P['navy'], 14); c = V((p.x, p.y + .16, .47)); m.box(c + V((0, -.03, .16)), (.1, .2, .26), P['steel'], .06)
        for s in (-1, 1): m.lathe(c + X * s * .12, X * s, [(0, .36), (.03, .455), (.2, .455), (.25, .38), (.24, .24)], P['rubber'], 16); m.lathe(c + X * s * .34, X * s, [(0, .25), (.05, .23), (.08, .1)], P['gold'], 10)
        a(done(m, 'MidWheel' + n, 'mid_wheel_' + n))
    D.objects.remove(bare); return O


def damage(P):
    O = []; bare = solid('bare', [('+', shell(), 0)], 9000, P['shell'], .07); con = caster([bare]); O_ = V((0, -1, 0)); m = Mesh(); plaster(m, P, (-2.35, -3, 3.0), O_, 35, .85, .3, con, .04); plaster(m, P, (-2.35, -3, 3.0), O_, -35, .85, .3, con, .1); plaster(m, P, (2.3, -3, 3.3), O_, 15, .75, .28, con); plaster(m, P, (-6, .1, 4.6), -X, -12, .8, .3, con); O.append(done(m, 'MidPlasters', 'mid_body'))
    m = Mesh(); pts = [(2.6, 4.0), (2.3, 3.75), (2.42, 3.5), (2.05, 3.2)]; r = random.Random(2)
    for p, q in (((2.75, 2.9), (1.4, 1.55)), ((1.75, 2.0), (2.35, 1.35))):      # cracks in the shell
        a_, b_ = V((p[0], -3, p[1])), V((q[0], -3, q[1])); ps = [a_.lerp(b_, t) + V((r.uniform(-.1, .1), 0, r.uniform(-.1, .1))) for t in np.linspace(0, 1, 7)]; ps = [con(x, O_, .01) for x in ps]; m.tube(ps, [.01, .035, .04, .035, .04, .025, .008], P['navy'], 5)
    O.append(done(m, 'MidCracks', 'mid_body')); m = Mesh()
    for x, g in ((.9, 10), (1.75, -12)): m.tube([LID @ V((x, -1.72, 6.25)), LID @ V((x + .03, -1.74, 6.75)), LID @ V((x + .06, -1.5, 7.42)), LID @ V((x + .1, -.9, 7.6)), LID @ V((x + .12, -.3, 7.64))], [(.24, .035)] * 5, P['tape'], 6, X)
    O.append(done(m, 'MidTapeUp', 'mid_lid')); D.objects.remove(bare); return O


if __name__ == '__main__':
    reset(); P = nice(1); paints(P); O = make(P); T = {o.name: tri_count(o) for o in O}; print(sum(T.values()), T); O = expand(O); print('with copies', sum(tri_count(o) for o in O)); bpy.ops.wm.save_as_mainfile(filepath=WORK + '/raw-middle.blend')
