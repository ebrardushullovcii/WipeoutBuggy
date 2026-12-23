"""The small one: a vanity case on four thin legs, and the angriest of them all. Hot pink all over, so it is weak all over. Forward is -Y, metres."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
H = (1.2, .68, .58); C = (0, 0, 1.3); TOP = 1.86; HINGE = V((0, .68, TOP)); LID = about(HINGE, rot(-22)); EYE = V((.52, -.52, 1.98)); ER = .52
HIP = {n: V((x * .86, y * .4, .82)) for n, x, y in (('FL', 1, -1), ('FR', -1, -1), ('BL', 1, 1), ('BR', -1, 1))}; TAIL = V((0, .72, 1.45)); TONGUE = V((-.3, -.75, 1.12))
def knee(n): p = HIP[n]; return V((p.x * 1.12, p.y * 1.1 + (-.13 if n[0] == 'F' else .12), .46))
def foot(n): p = HIP[n]; return V((p.x * 1.08, p.y * 1.1, .1))
MOUTH = [(-.82, 1.12), (-.45, 1.3), (0, 1.36), (.45, 1.31), (.82, 1.14), (.68, 1.03), (.3, 1.1), (0, 1.12), (-.3, 1.1), (-.68, 1.02)]
def mid(x): return 1.1 + .12 * (1 - np.clip(np.abs(x) / .85, 0, 1) ** 2)
def jaw_w(c): x, y, z = c.T; d = mid(x) - z; return st(d, -.03, .05) * (1 - st(d, .22, .48)) * (1 - st(np.abs(x), .72, 1.02)) * (1 - st(y, -.5, -.25))
def jawed(o): j = jaw_w(coords(o)); o.vertex_groups.clear(); return put(o, {'small_jaw': j, 'small_body': 1 - j})


def shell(off=0):
    a, b, j = rbox(C, [q + off for q in H], .3 + off), ell((0, -.4, 1.34), (1.1 + off, .5 + off, .56 + off)), ell((0, -.72, .97), (.78 + off, .33 + off, .2 + off))
    def f(P): return smin(smin(a(P), b(P), .16), j(P), .12)
    f.box = (np.array((-1.35, -1.2, .6)) - off, np.array((1.35, .8, 2.0)) + off); return f


def paints(P):
    P['dots'] = Paint('EB dots', 'ffffff', .3, wear=0, grain=.2, ao=.75, image='dots', image_scale=.48).finish(); P['hood'] = Paint('EB hood', 'e8307c', .35, wear=0, grain=.3, ao=.6).finish(); P['tongue'] = Paint('EB tongue', 'ff6a4a', .35, wear=0, grain=.35, ao=.6).finish()


def make(P):
    O = []; a = O.append; body = shell(); O_ = V((0, -1, 0)); out = np.array(MOUTH, float); my = lambda q: np.maximum(poly2(q[0], q[2], out, .03), np.maximum(q[1] + F(.3), F(-2) - q[1])); my.box = (np.array((-1, -1.6, .9)), np.array((1, -.25, 1.5)))
    o = solid('Small', [('+', body, 0), ('-', rbox((0, 0, 1.94), (1.02, .5, .3), .1), .04), ('-', my, .04), *[('-', ell((s * EYE.x, EYE.y, EYE.z), ER * 1.05), .04) for s in (-1, 1)]], 7500 if FINE >= 1 else 5000, P['dots'], .019 / FINE); jawed(o); a(o); bare = solid('bare', [('+', shell(), 0)], 7000, P['dots'], .03); con = caster([bare])
    hole = solid('SmallThroat', [('+', rbox((0, -.42, 1.2), (.9, .16, .3), .1), 0)], 260, P['dark'], .045); jawed(hole); a(hole)
    a(soft('SmallRim', [('+', shell(.045), 0), ('&', lambda q: np.abs(q[2] - F(1.8)) - F(.055), .02), ('-', rbox((0, 0, 1.94), (1.02, .5, .3), .1), .01), *[('-', ell((s * EYE.x, EYE.y, EYE.z), ER * 1.07), .015) for s in (-1, 1)]], 1000, P['cream'], .02, 'small_body', shell(-.01), 0, box=((-1.4, -1.2, 1.65), (1.4, .85, 1.95)))); a(soft('SmallPiping', [('+', shell(.03), 0), ('&', lambda q: np.abs(q[2] - F(.83)) - F(.035), .015)], 700, P['cream'], .022, 'small_body', shell(-.01), 0, box=((-1.4, -1.3, .7), (1.4, .85, .95))))
    o = soft('SmallCorner', [('+', shell(.055), 0), ('&', ell((1.12, .6, .82), .4), .03)], 420, P['gold'], .022, 'small_body', shell(.0), 0, box=((.6, .15, .6), (1.4, .85, 1.35))); a(o); o['twin'] = 'x'; o = soft('SmallCornerF', [('+', shell(.055), 0), ('&', ell((1.16, -.58, .82), .38), .03)], 420, P['gold'], .022, 'small_body', shell(.0), 0, box=((.6, -1.0, .6), (1.4, -.15, 1.35))); o['twin'] = 'x'; a(o)
    # ---- mouth, one tooth
    line = curve([(x, 0, z) for x, z in MOUTH], 4, True); m = Mesh(); s_ = []
    for p in line: d = V((p[0] * .8, 0, (p[2] - 1.18) * 2)).normalized(); s_.append(con((p[0] + d.x * .04, -3, p[2] + d.z * .035), O_, .0))
    m.tube(s_, [(.035, .055)] * len(s_), P['hood'], 7, O_, closed=True); o = done(m, 'SmallLips', {}); jawed(o); a(o)
    m = Mesh(); t = con((.36, -3, 1.06), O_, .0); m.tube(curve([t + V((0, .06, -.06)), t + V((.01, -.02, .1)), t + V((.03, -.05, .26)), t + V((.045, -.03, .38))], 3), [.12, .125, .13, .125, .12, .112, .1, .085, .068, .04][:10], P['ivory'], 10, X); a(done(m, 'SmallTooth', 'small_jaw', texel=1.4))
    # ---- eyes
    for s, t in ((1, '_L'), (-1, '_R')):
        e = V((s * EYE.x, EYE.y, EYE.z)); a(eyeball('SmallEye' + t, e, ER, 'small_eye' + t, .58)); a(hood('SmallHood' + t, e, ER, -27, -s * 20, 'small_lids', P['hood'], P['hood'])); O += lock('SmallBrow' + t, e + V((s * .03, -.42, .47)), rot(20, -s * 24, 0), .46, .13, 'small_lids', P, .42, texel=1.3)
        m = Mesh(); m.tube([e + V((cos(k) * ER * 1.02, -ER * (.45 + .4 * abs(sin(k))), sin(k) * ER)) for k in np.linspace(pi * 1.15, pi * 1.85, 10)], [.065 * (.4 + .7 * sin(k)) for k in np.linspace(.05, pi - .05, 10)], P['hood'], 7); a(done(m, 'SmallBag' + t, 'small_body'))
    # ---- lid
    lc, lh = (0, -.01, 2.1), (1.23, .71, .25); L = []; b = L.append; inner = rbox((0, 0, 1.9), (1.06, .54, .32), .1); dome = ell((0, 0, 2.2), (1.12, .6, .24))
    def ls(off=0):
        x, y = rbox(lc, [q + off for q in lh], .22 + off), ell((0, 0, 2.2), (1.12 + off, .6 + off, .25 + off))
        def f(P_): return smin(x(P_), y(P_), .1)
        f.box = (np.array((-1.25, -.75, 1.8)) - off, np.array((1.25, .75, 2.5)) + off); return f
    b(soft('SmallLid', [('+', ls(), 0), ('-', inner, .03)], 3600 if FINE >= 1 else 2200, P['dots'], .02, 'small_lid')); b(soft('SmallLidRim', [('+', ls(.045), 0), ('&', lambda q: np.abs(q[2] - F(1.93)) - F(.055), .02), ('-', inner, .01)], 900, P['cream'], .02, 'small_lid', ls(-.01), 0)); o = soft('SmallLidCorner', [('+', ls(.055), 0), ('&', ell((1.15, -.63, 2.3), .33), .03)], 380, P['gold'], .022, 'small_lid', ls(0), 0, box=((.6, -.85, 1.95), (1.4, -.1, 2.5))); o['twin'] = 'xy'; b(o)
    b(quilt((-1.05, .52, 2.21), (2.1, 0, 0), (0, -1.04, 0), (0, 0, -1), 20, 10, 6, .07, P['pink'], 'SmallLidLining', 'small_lid')); m = Mesh()
    for q0, q1, n in (((-1.05, .53, 0), (1.05, .53, 0), (0, -1, 0)), ((1.05, .53, 0), (1.05, -.53, 0), (-1, 0, 0)), ((1.05, -.53, 0), (-1.05, -.53, 0), (0, 1, 0)), ((-1.05, -.53, 0), (-1.05, .53, 0), (1, 0, 0))): quilt(V(q0) + Z * 1.88, V(q1) - V(q0), (0, 0, .34), n, 6, 2, 3, .02, P['pink'], None, None, m=m)
    b(done(m, 'SmallLidSides', 'small_lid')); m = Mesh(); [m.tube([V((s * .7 - .2, .74, 1.87)), V((s * .7 + .2, .74, 1.87))], .05, P['gold'], 8) for s in (-1, 1)]; m.box((0, -.78, 2.02), (.13, .05, .13), P['gold'], .03); m.ball((0, -.85, 1.98), (.07, .05, .07), P['gold'], 9, 5); b(done(m, 'SmallClasp', 'small_lid'))
    for o in L: o.data.transform(LID); o['tilted'] = [v for c in LID.transposed() for v in c]
    O += L; a(quilt((-1.0, -.48, 1.68), (2.0, 0, 0), (0, .96, 0), (0, 0, 1), 18, 8, 6, .07, P['pink'], 'SmallLining', 'small_body')); m = Mesh(); m.ball((-.35, .2, 1.8), (.2, .16, .13), P['sock_red'], 9, 5); m.ball((.4, .22, 1.8), (.22, .16, .12), P['teal'], 9, 5); a(done(m, 'SmallThings', 'small_body'))
    # ---- the tail is a handle, the collar tag is a warning
    m = Mesh(); [m.box((s * .3, .7, 1.45), (.1, .06, .1), P['gold'], .03) for s in (-1, 1)]; a(done(m, 'SmallTailFeet', 'small_body')); m = Mesh(); q = curve([(-.3, .74, 1.45), (-.33, .98, 1.62), (-.24, 1.16, 1.88), (0, 1.22, 1.98), (.24, 1.16, 1.88), (.33, .98, 1.62), (.3, .74, 1.45)], 3); m.tube(q, [.05 + .045 * sin(pi * i / (len(q) - 1)) for i in range(len(q))], P['navy'], 9, X); [m.tube([V(q[i]), V(q[i + 1])], .1, P['gold'], 9, X) for i in (4, 13)]; a(done(m, 'SmallTail', 'tail'))
    c = V((-1.1, -.98, .98)); R = rot(-8, 12, -16); f = projector('bites', c, R @ X, R @ Z, .8, .62, .3); q = Paint('EB bites', 'fff0cf', .5, wear=0, grain=.15, ao=.2).decal('tag_bites', f, .1).finish(); m = Mesh(); m.box(c, (.4, .018, .31), q, .02, R); fr = [c + R @ V((math.copysign(abs(cos(t)) ** .35, cos(t)) * .42, 0, math.copysign(abs(sin(t)) ** .35, sin(t)) * .33)) for t in np.arange(22) * tau / 22]; m.tube(fr, .035, P['navy'], 6, closed=True); m.tube(curve([c + R @ V((0, 0, .33)), c + R @ V((.05, .06, .5)), V((-1.12, -.62, 1.7))], 3), .02, P['cream'], 6); a(done(m, 'SmallTag', 'small_body', texel=2.6))
    # ---- legs like a chihuahua
    for n, h in HIP.items():
        k_, f = knee(n), foot(n); m = Mesh(); m.ball(h, (.15, .15, .14), P['hood'], 10, 6); m.tube(curve([h, h.lerp(k_, .5), k_, k_.lerp(f, .5), f], 3), [.12, .11, .1, .09, .082, .078, .08, .075, .068, .064, .062, .062, .064], P['hood'], 9); m.lathe(f + V((0, -.02, -.1)), Z, [(0, .125), (.09, .13), (.13, .1), (.17, .085), (.19, .095), (.21, .06)], P['gold'], 11); m.ball(f + V((0, -.09, -.05)), (.1, .12, .055), P['gold'], 9, 5); o = done(m, 'SmallLeg' + n, {}); c_ = coords(o); w = st(-c_[:, 2], -.54, -.38); put(o, {'small_leg1_' + n: 1 - w, 'small_leg2_' + n: w}); a(o)
    D.objects.remove(bare); return O


def ending(P):
    """Only for step 3: the family photo in the lid and a happy tongue."""
    O = []; c = V((0, 0, 2.115)); f = projector('photo', c, (1, 0, 0), (0, -1, 0), 1.3, .94, .3); f.matrix_basis = LID @ f.matrix_basis; bpy.context.view_layer.update(); q = Paint('EB photo', 'fffaf0', .4, wear=0, grain=.05, ao=.15).decal('photo', f, .1).finish(); m = Mesh(); m.box(c, (.65, .47, .012), q, .008); [m.box(c + V((x * .62, y * .44, -.016)), (.1, .1, .012), P['gold'], .006, rot(0, 0, 45)) for x in (-1, 1) for y in (-1, 1)]; o = done(m, 'Photo', 'small_lid', texel=2.6); o.data.transform(LID); O.append(o)
    m = Mesh(); q = curve([(-.3, -.42, 1.16, .12, .05), (-.3, -.8, 1.15, .17, .055), (-.3, -1.02, 1.08, .19, .05), (-.31, -1.12, .9, .2, .05), (-.33, -1.15, .7, .19, .05), (-.34, -1.13, .56, .1, .04), (-.34, -1.12, .51, .01, .01)], 3); m.tube([p[:3] for p in q], [(p[3], p[4]) for p in q], P['tongue'], 10, X); O.append(done(m, 'Tongue', 'tongue')); return O


def damage(P):
    O = []; bare = solid('bare', [('+', shell(), 0)], 7000, P['dots'], .03); con = caster([bare]); O_ = V((0, -1, 0)); m = Mesh(); plaster(m, P, (-.95, -3, 1.5), O_, 35, .27, .1, con, .02, .33); plaster(m, P, (-.95, -3, 1.5), O_, -35, .27, .1, con, .04, .33); plaster(m, P, (3, .05, 1.3), X, 20, .32, .11, con, .02, .33); O.append(done(m, 'SmallPlasters', 'small_body'))
    m = Mesh(); up = lambda x, y, z: LID @ V((x, y, z)); c = up(.62, -.15, 2.5); q = V((LID.to_3x3() @ Z)); m.ball(c, (.2, .2, .22), P['red'], 12, 7); m.tube([c + V((-.1, 0, .12)), c + V((0, 0, .235)), c + V((.1, 0, .12))], [(.06, .012)] * 3, P['pad'], 6, Y); m.tube([c + V((0, -.1, .12)), c + V((0, 0, .24)), c + V((0, .1, .12))], [(.06, .012)] * 3, P['pad'], 6, X); O.append(done(m, 'SmallLump', 'small_lid')); D.objects.remove(bare); return O


if __name__ == '__main__':
    reset(); P = nice(1); paints(P); O = make(P); T = {o.name: tri_count(o) for o in O}; print(sum(T.values()), T); O = expand(O); print('with copies', sum(tri_count(o) for o in O)); 
    if 'end' in sys.argv: ending(P)
    if 'damage' in sys.argv: damage(P)
    bpy.ops.wm.save_as_mainfile(filepath=WORK + '/raw-small.blend')
