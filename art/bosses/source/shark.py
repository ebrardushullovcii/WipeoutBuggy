"""PONY JOANIE and PRINCESS, the shark rider. Forward is -Y, metres, origin on the ground under the saddle. +X is their left.
Princess swims half buried, so everything below z = 0 is under the sand until she rears up."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools import *
import pony
HI = 'draft' not in ARGS; h_ = .075 if HI else .12
E = lambda s: V((s * 1.62, -4.95, 4.12)); ER = .86
HINGE = V((0, -2.55, 1.55)); SEAT = V((0, -.3, 4.72))
lip = lambda x: 1.52 + .13 * min(abs(x), 2.7) ** 2                      # the grin, height over x
def front(x, z, k=1.0):                                                  # y of the head's surface at a given x and height
    q = 1 - (x / (2.9 * k)) ** 2 - ((z - 2.5) / (2.65 * k)) ** 2; return -3.4 - 3.35 * k * sqrt(max(q, 0))
BONES = {'root': ((0, 0, 0), (0, 0, 1), None)}
def _b(n, p, q, par): BONES[n] = (tuple(p), tuple(q), par)
_b('body', (0, 1.0, 2.2), (0, 2.4, 2.2), 'root'); _b('neck', (0, -1.0, 2.3), (0, -2.2, 2.35), 'body'); _b('head', (0, -2.4, 2.4), (0, -5.0, 2.8), 'neck'); _b('jaw', HINGE, (0, -5.8, 1.0), 'head')
_b('tail1', (0, 3.6, 2.2), (0, 6.0, 2.4), 'body'); _b('tail2', (0, 6.2, 2.5), (0, 8.3, 2.9), 'tail1'); _b('tail3', (0, 8.5, 3.0), (0, 10.4, 5.6), 'tail2')
_b('mane1', (0, -3.0, 5.2), (0, -3.4, 6.2), 'head'); _b('mane2', (0, -1.7, 4.7), (0, -1.7, 5.6), 'neck'); _b('ponytail', (0, 9.35, 3.75), (0, 9.9, 2.4), 'tail3'); _b('saddle', SEAT, SEAT + Z * .6, 'body')
_b('dizzy', (0, -4.6, 3.6), (0, -5.2, 3.6), 'head'); _b('loose', (0, -3.1, 4.9), (0, -3.1, 5.6), 'root')
for s, t in ((1, '_L'), (-1, '_R')):
    e = E(s); _b('eye' + t, e, e - Y * .8, 'head'); _b('lid' + t, e, e + V((0, -.6, .6)), 'head'); _b('brow' + t, e + V((0, -.4, 1.0)), e + V((s * .8, -.4, 1.0)), 'head')
    _b('ear' + t, (s * 1.3, -3.15, 4.95), (s * 1.62, -3.05, 6.5), 'head'); _b('pect' + t, (s * 1.9, -.9, 1.25), (s * 3.3, -.6, 1.0), 'body'); _b('sock' + t, (s * 3.3, -.55, .98), (s * 4.5, .1, .8), 'pect' + t)
pony.bones(BONES, SEAT)


def along(c):
    """Weights of the body, from nose to tail."""
    y = c[:, 1]; a = 1 - st(y, -2.9, -1.7); b = (1 - st(y, -1.6, -.3)) * (1 - a); t1, t2, t3 = st(y, 2.7, 4.5), st(y, 5.3, 7.0), st(y, 7.8, 9.1)
    return {'head': a, 'neck': b, 'body': (1 - a - b) * (1 - t1), 'tail1': t1 * (1 - t2), 'tail2': t2 * (1 - t3), 'tail3': t3}
def ride(o): return put(o, four(along(coords(o))))


def paints():
    p = {}
    def add(k, *a, **q): p[k] = Paint('SR ' + k, *a, **q); return p[k]
    def step(k, v, a, b): n = k.n('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; n.inputs[1].default_value = a; n.inputs[2].default_value = b; k.L(v, n.inputs[0]); return n.outputs[0]
    k = add('skin', '40566e', .42, wear=0, grain=.75, ao=.75, bump=.12, bump_scale=2.4); m = k.math; sep = k.n('ShaderNodeSeparateXYZ'); k.L(k.pos, sep.inputs[0]); x, y, z = sep.outputs
    k.color = k.mix(step(k, z, 2.6, 5.4), k.color, rgb('2b3d54'))
    vo = k.n('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = .95; k.L(k.pos, vo.inputs['Vector']); k.color = k.mix(m('MULTIPLY', m('LESS_THAN', vo.outputs[0], .2), step(k, z, 2.6, 3.6)), k.color, rgb('5f7d99'))
    ln = m('MULTIPLY_ADD', m('MULTIPLY', x, x), .13, 2.02); bk = step(k, y, -3.6, -1.2); zb = m('ADD', m('MULTIPLY', ln, m('SUBTRACT', 1, bk)), m('MULTIPLY', bk, 1.35))      # cream below the grin and along the belly
    nz = k.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .9; k.L(k.pos, nz.inputs['Vector']); zb = m('ADD', zb, m('MULTIPLY_ADD', nz.outputs[0], .5, -.25)); k.color = k.mix(step(k, m('SUBTRACT', zb, z), -.05, .05), k.color, rgb('f4e2c4'))
    for s in (-1, 1):       # rouge, because she's a princess
        q = k.n('ShaderNodeVectorMath'); q.operation = 'DISTANCE'; k.L(k.pos, q.inputs[0]); q.inputs[1].default_value = (s * 2.55, -4.35, 3.0); k.color = k.mix(m('MULTIPLY', step(k, q.outputs['Value'], .7, .3), .7), k.color, rgb('f08a86'))
    add('lid', '33485f', .42, wear=0, grain=.3, ao=.4); add('shadow', '26a6b0', .4, wear=0, grain=.3, ao=.3); add('lash', '10182a', .5, wear=0, grain=.2)
    e = add('eye', 'fffaf0', .14, wear=0, grain=.05, ao=.25)
    for s in (-1, 1): q = E(s); e.decal('iris', projector('ir%d' % s, (q.x - s * .1, q.y - ER, q.z - .02), X, Z, 1.0, 1.0, 1.5), .15)
    dz = add('dizzy', 'fffaf0', .3, wear=0, grain=.05, ao=0)
    for s in (-1, 1): q = E(s); dz.decal('dizzy', projector('dz%d' % s, (q.x, q.y - ER, q.z), X, Z, 1.66, 1.66, 1.6), .1)
    add('pink', 'ff2388', .3, wear=0, grain=.35, ao=.35); add('mouth', '4a1024', .5, wear=0, grain=.3); add('tongue', 'ff6f9f', .35, wear=0, grain=.3); add('tooth', 'fff6e0', .22, wear=0, grain=.35, ao=.5)
    def wool(n, c, **q):
        w = add(n, c, .85, wear=0, grain=.6, ao=.7, **q); mp = w.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.05,) * 3; w.L(w.pos, mp.inputs[0]); t = w.n('ShaderNodeTexImage'); t.image = w.img('knit'); t.projection = 'BOX'; t.projection_blend = .2; w.L(mp.outputs[0], t.inputs[0]); w.color = w.mix(1, w.color, t.outputs[0], 'MULTIPLY')
    wool('knit', 'ff5a38'); wool('knit2', 'fff0d6'); wool('ear', 'c07a3e')
    add('yarn', 'ffbf2e', .8, wear=.35, wear_col='fff0a8', grain=1, ao=.85); add('yarn2', 'f09a1c', .8, wear=.35, wear_col='ffd860', grain=1, ao=.85)
    add('gold', 'ffb02a', .28, .4, wear=.5); add('leather', '8c4a28', .55, wear=.7, wear_col='d99a5a', grain=.8); add('teal', '12a5a8', .5, wear=.3); add('cream', 'fff0d2', .5, wear=.25, wear_col='d8b88a', grain=.4); add('navy', '1b3354', .5, wear=.4, wear_col='7f96ad'); add('coral', 'ff5230', .45, wear=.3)
    add('plaster', 'e8a878', .7, wear=.3, wear_col='ffe0b8', grain=.5); add('lump', 'ff6a78', .4, wear=0, grain=.4); add('ribbon', 'ff5230', .45, wear=.15, grain=.5)
    for i in range(4):
        c = add('blanket%d' % i, '139a9e', .85, wear=.15, grain=.6, ao=.6)
        for s in (-1, 1): c.decal('pony%d' % i, projector('pn%d%d' % (i, s), (s * 2.6, .5, 3.0), (0, s, 0), (-s * .35, 0, 1), 3.05, 2.35, 2.6), .05)
    p.update(pony.paints(SEAT)); return {k: v.finish() for k, v in p.items()}


def shape():
    pr = [('+', ell((0, .6, 2.15), (2.5, 4.6, 2.45)), 0), ('+', ell((0, -3.4, 2.5), (2.9, 3.35, 2.65)), 1.1), ('+', ell((0, -5.95, 3.15), (1.7, 1.95, 1.12), (.1, 0, 0)), 1.2)]
    pr.append(('+', chain([(0, 3.2, 2.2), (0, 6.2, 2.5), (0, 8.4, 2.95), (0, 9.3, 3.4)], [1.95, 1.12, .62, .5], .4), .9))
    fl = lambda n, s: (tuple(V(n).normalized()), s)
    for a, b, ra, rb in (((0, 8.7, 3.3), (0, 10.3, 5.7), .95, .75), ((0, 10.3, 5.7), (0, 11.5, 7.5), .75, .16), ((0, 8.8, 2.9), (0, 10.1, 1.3), .7, .2)): pr.append(('+', cone(a, b, ra, rb, fl((1, 0, 0), .3)), .35))
    for a, b, ra, rb in (((0, 2.0, 4.2), (0, 2.8, 6.3), 1.35, .95), ((0, 2.8, 6.3), (0, 3.9, 8.2), .95, .2)): pr.append(('+', cone(a, b, ra, rb, fl((1, 0, 0), .27)), .4))       # the fin is her backrest
    for s in (-1, 1):
        e = E(s); pr += [('+', ell(e + V((s * .05, .3, .42)), (1.12, 1.05, .82)), .5), ('-', ell(e + V((s * .05, -.5, -.02)), (.88, .66, .88)), .12), ('+', ell((s * 2.35, -4.2, 2.55), (.85, 1.1, .7)), .5)]
        pr.append(('-', ell((s * .62, -7.45, 3.3), (.17, .3, .13), (0, 0, s * .4)), .1))
        for i in range(4): y = -2.62 + .5 * i; pr.append(('-', gill(s, y), .1))
    return pr


def gill(s, y):
    pts = [(s * (r * cos(a)), y + .34 * (a - .1) ** 2 * 2, 2.35 + r2 * sin(a)) for a in np.linspace(-.45, .8, 6) for r, r2 in ((2.72, 2.5),)]; return chain(pts, [.05, .16, .2, .2, .15, .04], .05)


def body(M):
    full = shape(); lo, hi = np.array((-3.4, -8.1, -.9)), np.array((3.4, 12.0, 8.8)); ax, d = sculpt(full, lo, hi, h_); X_, Y_, Z_ = np.meshgrid(*ax, indexing='ij', sparse=True)
    zm = F(1.52) + F(.13) * np.minimum(np.abs(X_), F(2.7)) ** 2; mouth = np.maximum(Z_ - zm - F(.02), Y_ - F(-2.35)); up = smax(d, -mouth, F(.1))                    # the upper jaw ends at the grin
    P = (X_, Y_, Z_); up = smax(up, -ell((0, -4.05, 1.75), (2.2, 2.35, .95))(P), F(.12)); o = field_mesh('SR_S0123_Body', ax, up.astype(F), 15000 if HI else 9000, M['skin']); ride(o)
    dark(o, M, lambda p: (p.x / 2.9) ** 2 + ((p.y + 3.4) / 3.35) ** 2 + ((p.z - 2.5) / 2.65) ** 2 < .80 and p.y < -1.6 and p.z < lip(p.x) + 1.7 and p.z > .3)
    s_ = tuple(slice(None, int(np.searchsorted(ax[1], -1.2))) if i == 1 else slice(None, int(np.searchsorted(ax[2], 3.6))) if i == 2 else slice(None) for i in range(3)); ax2 = [ax[0], ax[1][s_[1]], ax[2][s_[2]]]; X2, Y2, Z2 = np.meshgrid(*ax2, indexing='ij', sparse=True)
    zj = F(1.40) + F(.13) * np.minimum(np.abs(X2), F(2.7)) ** 2; hr = np.sqrt((Y2 - F(HINGE.y)) ** 2 + (Z2 - F(1.1)) ** 2) - F(1.05); j = smax(d[s_] + F(.03), Z2 - zj, F(.12)); j = np.maximum(j, np.minimum(Y2 - F(-2.6), hr)); j = smax(j, -ell((0, -4.05, 1.6), (2.05, 2.15, .8))((X2, Y2, Z2)), F(.12))
    k = field_mesh('SR_S0123_Jaw', ax2, j.astype(F), 3800 if HI else 2500, M['skin']); put(k, 'jaw'); dark(k, M, lambda p: (p.x / 2.9) ** 2 + ((p.y + 3.4) / 3.35) ** 2 + ((p.z - 2.5) / 2.65) ** 2 < .78 and p.y < -2.0 and p.y < -2.75 and p.z > .7)
    return [o, k]


def dark(o, M, inside):
    o.data.materials.append(M['mouth'])
    for f in o.data.polygons:
        if inside(f.center): f.material_index = 1


def teeth(M):
    out = []; r = random.Random(3); m = Mesh(); xs = np.linspace(-2.45, 2.45, 41)      # gums, always hot pink
    m.tube([(x, front(x, lip(x) + .16) + .3, lip(x) + .13) for x in xs], [(.17, .2)] * 41, M['pink'], 7); g1 = put(m.build('SR_S0123_Gum_Up'), 'head'); m = Mesh(); m.tube([(x * .96, front(x * .96, lip(x) - .2) + .38, lip(x) - .16) for x in xs], [(.17, .2)] * 41, M['pink'], 7); g2 = put(m.build('SR_S0123_Gum_Low'), 'jaw'); out += [g1, g2]
    def row(ms, up, skip):
        n = 15 if up else 14
        for i in range(n):
            u = (i + .5) / n * 2 - 1; x = 2.42 * u * (1 if up else .93); big = 1 - .42 * abs(u); y = front(x, lip(x)) + (.26 if up else .42); z = lip(x) + (.1 if up else -.12); L = (.98 if up else .72) * big * (1.12 if i % 2 else .95); w = .29 * big + .03
            t = V((1, (front(x + .05, lip(x)) - front(x - .05, lip(x))) / .1, .26 * x)).normalized(); d = V((0, -.1, -1 if up else 1)); nrm = t.cross(d).normalized()
            m = ms[1] if i in skip else ms[0]; q = r.uniform(-.05, .05); m.loft([(V((x, y, z)) + d * L * k + t * q * k, t * w * a, nrm * w * .55 * a) for k, a in ((-.1, .92), (.25, 1), (.6, .62), (.88, .26), (1, .06))], M['tooth'], 7)
    A = [Mesh(), Mesh()]; row(A, True, (3, 8, 9)); B = [Mesh(), Mesh()]; row(B, False, (4, 9)); out += [put(A[0].build('SR_S0123_Teeth_Up'), 'head'), put(A[1].build('SR_S01_Teeth_Up2'), 'head'), put(B[0].build('SR_S0123_Teeth_Low'), 'jaw'), put(B[1].build('SR_S0_Teeth_Low2'), 'jaw')]
    m = Mesh(); m.ball((0, -4.05, 1.02), (1.25, 1.55, .22), M['tongue'], 16, 7, (-.1, 0, 0)); out.append(put(m.build('SR_S012_Tongue'), 'jaw'))
    m = Mesh(); q = curve([(0, -3.3, 1.2, .95), (.05, -4.6, 1.3, 1.0), (.3, -5.8, 1.6, .95), (.75, -6.7, 1.25, .92), (1.1, -7.15, .62, .82), (1.35, -7.6, .3, .6), (1.45, -7.95, .26, .12)], 3); m.tube([a[:3] for a in q], [(a[3], .17) for a in q], M['tongue'], 12, axis=X); out.append(put(m.build('SR_S3_Tongue_Out'), 'jaw')); return out


def face(M):
    out = []
    for s, t in ((1, '_L'), (-1, '_R')):
        e = E(s); m = Mesh(); m.ball(e, ER, M['eye'], 22, 12, (pi / 2, 0, 0)); out.append(put(m.build('SR_S012_Eye' + t), 'eye' + t)); m = Mesh(); m.ball(e, ER, M['dizzy'], 22, 12, (pi / 2, 0, 0)); out.append(put(m.build('SR_S3_Eye' + t), 'eye' + t))
        m = Mesh(); ax_ = V((s * -.12, -.5, 1)).normalized(); u = (X - ax_ * ax_.x).normalized(); v = ax_.cross(u); R = ER * 1.08
        rows = [(e + ax_ * sin(a) * R, u * cos(a) * R if i < 6 else V(), v * cos(a) * R if i < 6 else V()) for i, a in enumerate([(pi / 2) * i / 6 for i in range(7)])]; m.loft(rows, M['lid'], 20, False); m.loft([(e + ax_ * sin(a) * R * 1.015, u * cos(a) * R * 1.015, v * cos(a) * R * 1.015) for a in (.02, .2, .4)], M['shadow'], 20, False)
        m.tube([e + (u * cos(a) + v * sin(a)) * R for a in np.linspace(0, tau, 21)[:-1]], .055, M['lash'], 5, closed=True)
        for a in (-1.15, -.75, -.35) if s > 0 else (-1.99, -2.39, -2.79): d = u * cos(a) + v * sin(a); m.tube([e + d * R, e + d * R * 1.2 + ax_ * .1, e + d * R * 1.4 + ax_ * .34], [.085, .06, .012], M['lash'], 5)
        out.append(put(m.build('SR_S0123_Lid' + t), 'lid' + t)); p = e + V((0, -.45, 1.02)); m = Mesh(); lock(m, [p + V((-s * .8, -.05, -.24)), p + V((-s * .3, -.1, .04)), p + V((s * .35, -.02, .2)), p + V((s * 1.0, .3, .1))], [.12, .2, .2, .05], M['lash'], 9, 3, Z, .8); out.append(put(m.build('SR_S0123_Brow' + t), 'brow' + t))
    return out


def dizzy(M):
    m = Mesh()
    for s in (-1, 1): m.ball(E(s), ER * 1.035, M['dizzy'], 18, 10, (pi / 2, 0, 0))
    return [put(m.build('SR_S012_Dizzy'), 'dizzy')]


def fins(M):
    out = []; N = (0, .12, 1)
    for s, t in ((1, '_L'), (-1, '_R')):
        o = solid('SR_S0123_Fin' + t, [('+', cone((s * 1.7, -.9, 1.25), (s * 3.3, -.55, 1.0), 1.05, .85, (N, .4)), 0), ('+', cone((s * 3.3, -.55, 1.0), (s * 4.55, .35, .8), .85, .34, (N, .36)), .3)], 700, M['skin'], .07); c = coords(o); w = st(np.abs(c[:, 0]), 2.9, 3.7); put(o, {'pect' + t: 1 - w, 'sock' + t: w}); out.append(o)
        o = solid('SR_S012_Sock' + t, [('+', cone((s * 3.5, -.42, .97), (s * 4.6, .37, .8), .95, .5, (N, .47)), 0)], 500, M['knit2'], .06); out.append(o); m = Mesh(); d = V((s * .84, .6, -.12)).normalized(); q = V((s * 3.3, -.5, 1.0)); sd = V((-s * .5, .85, 0)).normalized()
        m.tube([q + sd * cos(a) * .92 + Z * sin(a) * .45 for a in np.linspace(0, tau, 19)[:-1]], .11, M['knit'], 7, closed=True); f = q + d * .72 + Z * .47
        m.tube([f + d * (.42 - .5 * cos(a)) * 1.0 + sd * sin(a) * .5 - Z * (.1 + .12 * (.42 - .5 * cos(a))) for a in np.linspace(.95, tau - .95, 13)], (.15, .08), M['gold'], 7, axis=Z, k=.6)       # a golden horseshoe on each sock
        out.append(put(join('SR_S012_Sock' + t, [o, m.build('b')]), 'sock' + t))
    m = Mesh()
    return out


def gills(M, on):
    m = Mesh()
    for s in (-1, 1):
        for i in range(4):
            y = -2.62 + .5 * i; pts = []
            for a in np.linspace(-.42 + .07 * i, .78 - .06 * i, 9): n = V((s * cos(a), 0, sin(a))); q = on((0 + n.x * 1.2, y + .34 * (a - .1) ** 2 * 2, 2.35 + n.z * 1.2), n, .0); pts.append(q if q else V((s * 2.6, y, 2.4)))
            m.tube(pts, [(.03, .04), (.1, .08), (.16, .12), (.2, .14), (.21, .14), (.2, .14), (.15, .12), (.09, .08), (.03, .04)], M['pink'], 7, axis=Y)
    return [ride(m.build('SR_S0123_Gills'))]


def wrap(on, y0, y1, a0, a1, R, C, lift, cz=2.2):
    g = []
    for y in np.linspace(y0, y1, R):
        r = []
        for a in np.linspace(a0, a1, C): n = V((sin(a), 0, cos(a))); q = on((n.x * .6, y, cz + n.z * .6), n, lift, 8); k = sqrt(max(.05, 1 - ((y - .6) / 4.6) ** 2)); e = V((n.x * (2.5 * k + lift), y, 2.15 + n.z * (2.45 * k + lift))); r.append(q if q and (y < .55 or (q - V((0, y, 2.15))).length < (e - V((0, y, 2.15))).length + .12) else e)
        g.append(r)
    return g


def costume(M, on, onh):
    out = []; W = ride
    for i in range(4):          # saddle blanket, one per damage step
        m = Mesh(); g = wrap(on, -.95, 1.95, -1.72, 1.72, 11, 25, .09); e = sheet(m, g, M['blanket%d' % i], .1); m.tube([p + V((0, 0, 0)) for p in e[::1]], .085, M['cream'], 6, closed=True)
        if i < 3:
            for r in (g[0], g[-1]): pass
            for s in (0, -1):
                for k in range(1, 9): p = g[k][s]; m.lathe(p - Z * .05, -Z, [(0, .05), (.08, .12), (.36, .1), (.4, 0)], M['yarn'], 6)
        o = m.build('SR_S%d_Blanket' % i); out.append(W(o))
    m = Mesh(); s0 = SEAT       # saddle with a horn
    g = wrap(on, -1.0 + .15, .72, -.72, .72, 8, 11, .2); sheet(m, g, M['leather'], .18); m.tube([V((x, .72 + .05, on((x, .72, 3), Z, .42).z + .12 - x * x * .12)) for x in np.linspace(-.8, .8, 9)], [(.12, .16)] + [(.17, .24)] * 7 + [(.12, .16)], M['leather'], 8)
    p = on((0, -.95, 3), Z, .1); m.lathe(p, (0, -.25, 1), [(0, .24), (.3, .15), (.45, .15), (.5, .28), (.6, .27), (.64, 0)], M['gold'], 12); out.append(put(m.build('SR_S0123_Saddle'), 'saddle'))
    # bonnet
    def cap(y0, y1, a, lift, R, C):
        g = []
        for i, y in enumerate(np.linspace(y0, y1, R)):
            k = 1 - .32 * (1 - i / (R - 1)) ** 2; g.append([onh((sin(t * k) * .5, y, 2.6 + cos(t * k) * .5), (sin(t * k), 0, cos(t * k)), lift, 8) or V((0, y, 5)) for t in np.linspace(-a, a, C)])
        return g
    for st_, a in (('012', 1.0),):
        m = Mesh(); g = cap(-4.35, -1.95, a, .09, 9, 17); e = sheet(m, g, M['knit'], .1); m.tube(e, .1, M['knit2'], 6, closed=True)
        for j in range(1, 16, 2): p = g[0][j]; m.ball(p + V((0, -.08, -.06)), .15, M['knit2'], 7, 4)
        for s in (0, -1): p = g[5][s]; m.tube([p, p + V((0, -.02, -.3)), p + V((0, 0, -.62))], .05, M['teal'], 5); m.lathe(p + V((0, 0, -.6)), -Z, [(0, .06), (.1, .15), (.5, .13), (.55, 0)], M['yarn'], 7)
        out.append(put(m.build('SR_S%s_Bonnet' % st_), 'head'))
    for s, t in ((1, '_L'), (-1, '_R')):
        a, b = V((s * 1.3, -3.2, 4.72)), V((s * 1.75, -3.05, 6.5)); o = solid('ear', [('+', chain([a, a.lerp(b, .5) + V((s * .08, 0, 0)), b], [.62, .55, .1], .2), 0), ('-', ell(a.lerp(b, .47) + V((0, -.42, 0)), (.33, .36, .78), (0, s * .16, 0)), .1)], 600, M['ear'], .06)
        m = Mesh(); m.ball(a.lerp(b, .45) + V((s * .03, -.1, 0)), (.3, .1, .72), M['knit2'], 10, 6, (0, s * .16, 0)); m.tube([a + V((cos(q) * .64, sin(q) * .5, .1 + s * .1 * cos(q) * -1)) for q in np.linspace(0, tau, 13)[:-1]], .1, M['knit2'], 6, closed=True); out.append(put(join('SR_S012_Ear' + t if s > 0 else 'SR_S01_Ear' + t, [o, m.build('e')]), 'ear' + t))
    m = Mesh(); C_ = V((0, -3.15, 4.9)); arch = [onh((sin(a) * .5, -3.1, 2.6 + cos(a) * .5), (sin(a), 0, cos(a)), .16, 8) for a in np.linspace(-1.0, 1.0, 13)]; m.tube(arch, (.34, .09), M['knit'], 8, axis=Y, k=.7); m.tube([p + Z * .02 - Y * .36 for p in arch], .08, M['knit2'], 6); m.tube([p + Z * .02 + Y * .36 for p in arch], .08, M['knit2'], 6); loose = [m.build('band')]
    for s, t in ((1, '_L'), (-1, '_R')): q = D.objects[('SR_S012_Ear' if s > 0 else 'SR_S01_Ear') + t].copy(); q.data = q.data.copy(); q.vertex_groups.clear(); bpy.context.scene.collection.objects.link(q); loose.append(q)
    out.append(put(join('SR_S3_Ears', loose), 'loose'))
    # mane of yarn, thinner with every step
    r = random.Random(8); part = {'012': Mesh(), '01': Mesh(), '0': Mesh()}; own = {}; vs = {k: [] for k in part}
    ys = np.linspace(-4.35, -1.05, 23)
    for i, y in enumerate(ys):
        for s in (-1, 1):
            k = ('012', '01', '0')[(i * 2 + (s > 0)) % 3]; p = onh((s * .1, y, 4), Z, .05, 8) or on((s * .1, y, 4), Z, .05, 8); m = part[k]; n0 = len(m.v); L = r.uniform(.85, 1.25); f = .55 if i < 5 else 0
            pts = [p, p + V((s * .25, -.1 - f * .5, .55 * L)), p + V((s * .72, -.05 - f * 1.4, .62 * L - f * .2)), p + V((s * 1.12 * L, .1 - f * 1.9, .1 - f * .3)), p + V((s * 1.18 * L, .1 - f * 2.0, -.62 * L)), p + V((s * 1.42 * L, .2 - f * 2.0, -1.05 * L))]; lock(m, pts, [.12, .18, .17, .15, .13, .03], M[('yarn', 'yarn2')[(i + (s > 0)) % 2]], 6, 2, Y); vs[k] += [('mane1' if y < -2.45 else 'mane2')] * (len(m.v) - n0)
    for k, m in part.items(): o = m.build('SR_S%s_Mane' % k); w = np.array(vs[k]); out.append(put(o, {b: (w == b).astype(float) for b in ('mane1', 'mane2')}))
    # horse tail of yarn, with a bow
    for k, n in (('012', 5), ('01', 5)):
        m = Mesh()
        for i in range(n): a = tau * (i + (.5 if k == '01' else 0)) / n; c = V((cos(a) * .3, 9.45 + sin(a) * .3, 3.6)); lock(m, [c, c + V((cos(a) * .35, .5 + sin(a) * .2, -.5)), c + V((cos(a) * .5, .8 + sin(a) * .4, -1.4)), c + V((cos(a) * .3, .6 + sin(a) * .3, -2.4)), c + V((cos(a) * .1, .9, -3.0))], [.2, .32, .34, .24, .05], M[('yarn', 'yarn2')[i % 2]], 7, 2, X)
        out.append(put(m.build('SR_S%s_Horsetail' % k), 'ponytail'))
    m = Mesh(); c = V((0, 9.2, 3.95)); m.ball(c - Y * .45, (.34, .3, .34), M['ribbon'], 10, 6)
    for s in (-1, 1): m.tube([c - Y * .45, c + V((s * .45, -.52, .12)), c + V((s * .95, -.52, .24)), c + V((s * 1.42, -.45, .32)), c + V((s * 1.55, -.42, .34))], [(.14, .12), (.32, .2), (.52, .24), (.6, .2), (.42, .06)], M['ribbon'], 9, axis=Z.cross(Y), k=.8); m.tube([c - Y * .5, c + V((s * .45, -.6, -.75)), c + V((s * .8, -.5, -1.5))], [(.1, .06), (.26, .05), (.34, .05)], M['ribbon'], 7, axis=Y)
    out.append(put(m.build('SR_S012_Bow'), 'tail3'))
    # bridle: band over the snout, rings, and the reins
    m = Mesh(); band = [onh((sin(a) * .5, -6.2, 2.9 + cos(a) * .5), (sin(a), 0, cos(a)), .05, 6) for a in np.linspace(-1.75, 1.75, 17)]; band = [p for p in band if p]; m.tube(band, (.2, .07), M['leather'], 8, axis=Y, k=.7)
    for p, s in ((band[0], -1), (band[-1], 1)): m.lathe(p, X, [(-.07, .3), (.07, .3), (.07, .19), (-.07, .19)], M['gold'], 14, closed=True)
    m.lathe(band[len(band) // 2] + Z * .02, (0, -.1, 1), [(0, .3), (.12, .26), (.15, 0)], M['gold'], 12); out.append(put(m.build('SR_S0123_Bridle'), 'head')); hand = pony.HAND_R(SEAT); out.append(reins(M, band, hand, onh, on)); return out


def reins(M, band, hand, onh, on):
    m = Mesh(); ts = []; n = 13
    for p, s in ((band[0], -1), (band[-1], 1)):
        a = V(p); mid = V((s * 2.15, -4.0, 5.1)); mid2 = V((s * .9, -2.0, 6.0)); q = curve([a, V((s * 2.55, -5.2, 4.1)) if 0 else a.lerp(mid, .5) + V((s * .55, 0, .0)), mid, mid2, hand], 3); m.tube(q, (.085, .035), M['leather'], 6); ts += [min(1, max(0, (V(c).y + 3.4) / 2.0)) for c in q for _ in range(6)]
    o = m.build('SR_S012_Reins'); t = np.array(ts); t = t * t * (3 - 2 * t); return put(o, {'head': 1 - t, 'r_fore_R': t})


def damage(M, on, onh):
    out = []
    def cross(name, p, n, L, bone):
        m = Mesh(); n = V(n).normalized(); u = n.cross(Z).normalized(); v = n.cross(u)
        for a in (.6, -.8):
            d = u * cos(a) + v * sin(a); pts = [(onh if p[1] < -2.4 else on)(V(p) + d * q, n, .06 + (.05 if a < 0 else 0), 3) for q in np.linspace(-L, L, 7)]; pts = [x for x in pts if x]
            if len(pts) > 2: m.tube(pts, (L * .33, .06), M['plaster'], 7, axis=d.cross(n), k=.6)
        return put(m.build(name), bone) if isinstance(bone, str) else ride(m.build(name))
    out += [cross('SR_S123_Plaster_Nose', (-.7, -6.6, 3.6), (-.3, -.4, 1), .62, 'head'), cross('SR_S123_Plaster_Side', (2.2, 2.6, 2.9), (1, .1, .5), .8, None), cross('SR_S23_Plaster_Cheek', (2.3, -3.6, 3.6), (1, -.2, .6), .7, 'head'), cross('SR_S23_Plaster_Tail', (-1.0, 5.2, 3.0), (-1, .2, .6), .62, None)]
    p = onh((-.75, -4.2, 4), Z, 0, 6) or V((-.75, -4.2, 5)); m = Mesh(); m.lathe(p - Z * .2, (-.15, -.1, 1), [(0, .62), (.35, .6), (.8, .42), (1.0, .2), (1.04, 0)], M['lump'], 14); out.append(put(m.build('SR_S23_Lump'), 'head'))
    # the bonnet's empty side after the ear came off: loose wool
    m = Mesh(); r = random.Random(2)
    for i in range(6): a = V((-1.0 + r.uniform(-.3, .3), -3.2 + r.uniform(-.3, .3), 5.0)); d = V((r.uniform(-.5, .2), r.uniform(-.5, .5), r.uniform(.4, .9))); lock(m, [a, a + d * .6, a + d + V((-.2, 0, -.05)), a + d * 1.2 + V((-.4, 0, -.4))], [.05, .05, .05, .02], M['knit2'], 5, 2)
    out.append(put(m.build('SR_S2_Loose_Wool'), 'head')); return out


def make():
    reset(); M = paints(); B = body(M); on = caster([B[0]]); obs = B + teeth(M) + face(M) + dizzy(M) + fins(M) + gills(M, on) + costume(M, on, on) + damage(M, on, on) + pony.make(M, SEAT); return M, obs


TEXEL = (('Eye', 2.2), ('J_Head', 2.4), ('J_Grin', 2.4), ('J_Gasp', 2.4), ('J_Hat', 1.6), ('J_', 1.5), ('Blanket', 1.3), ('Dizzy', 1.2), ('Teeth', .9), ('Body', .85))
def show(obs, k):
    for o in obs: o.hide_render = str(k) not in o.name.split('_')[1] or o.name == 'SR_S012_Dizzy'


if __name__ == '__main__':
    M, obs = make()
    for k in range(4): print('STATE', k, sum(tri_count(o) for o in obs if str(k) in o.name.split('_')[1]))
    print({o.name: tri_count(o) for o in obs}); bpy.ops.wm.save_as_mainfile(filepath=WORK + '/shark-raw.blend')
    if 'look' in ARGS:
        for k, tag, A, T, L in ((0, 'f', (9, -22, 8), (0, 0, 3.6), 38), (0, 's', (25, -1, 6), (0, 1.6, 3.6), 38), (0, 't', (2, -6, 34), (0, 1.4, 2), 40), (2, 'd', (-12, -20, 9), (0, 0, 3.6), 38), (3, 'e', (8, -19, 6), (0, -1.5, 3.6), 42), (0, 'r', (3.6, -9.6, 9.0), (0, -.4, 6.6), 50)): show(obs, k); quick(WORK + '/sr_%s.png' % tag, A, T, L, (760, 520), 8, -.1)
