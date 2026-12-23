"""BELLY FLO, the whale. Metres, faces -Y, origin on the ground under the belly. +X is its left."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
HI = 'draft' not in ARGS; h_ = .06 if HI else .1

E = lambda s: V((s * 1.72, -4.95, 4.02)); ER = .84                      # eyes
PEG = V((0, -.55, 5.66)); HINGE = V((0, -2.5, 2.9)); C = V((0, -.6, 2.7))
line = lambda x: 2.12 + .125 * x * x                                     # smile, height over x
BONES = {'root': ((0, 0, 0), (0, 0, 1), None), 'whale': (tuple(C), (0, -.6, 3.7), 'root')}
def _b(n, p, q, par='whale'): BONES[n] = (tuple(p), tuple(q), par)
_b('back', (0, -.6, 5.6), (0, -.6, 6.4)); _b('belly_F', (0, -5, 1.2), (0, -5.8, 1.2)); _b('belly_B', (0, 3, 1.2), (0, 3.8, 1.2))
for s, t in ((1, '_L'), (-1, '_R')):
    _b('belly' + t, (s * 3.2, -.8, 1.4), (s * 4, -.8, 1.4)); _b('cheek' + t, (s * 2.45, -4.3, 2.5), (s * 3.1, -4.9, 2.5))
    e = E(s); _b('eye' + t, e, e - Y * .8); _b('lid' + t, e, e + V((0, -.6, .6))); _b('brow' + t, e + V((0, -.5, .95)), e + V((s * .8, -.5, .95)))
    _b('flip1' + t, (s * 2.9, -1.7, 2.2), (s * 4.7, -1.5, 2.1)); _b('flip2' + t, (s * 5.0, -1.4, 2.05), (s * 6.8, -.4, 1.95), 'flip1' + t)
_b('jaw', HINGE, (0, -5.4, 1.7)); _b('tail1', (0, 2.9, 3.05), (0, 4.9, 3.45)); _b('tail2', (0, 4.9, 3.45), (0, 6.5, 4.55), 'tail1'); _b('fluke', (0, 6.5, 4.55), (0, 7.6, 6.0), 'tail2')
_b('peg', PEG, PEG + Z, 'root'); _b('spout', PEG, PEG + Z, 'back'); _b('spout_top', PEG + Z * 4, PEG + Z * 5, 'spout')
STUCK = [(-1.55, -2.7, 14), (1.5, -2.2, -22), (-1.25, .75, 205), (1.45, 1.1, 158)]
def bottom(x, y): return 2.95 - 2.75 * sqrt(max(.05, 1 - (x / 3.45) ** 2 - ((y + 1.2) / 4.7) ** 2))
for i, (x, y, a) in enumerate(STUCK): _b('stuck_%d' % (i + 1), (x, y, bottom(x, y)), (x, y, bottom(x, y) - .6), 'root')


def paints():
    p = {}
    def add(k, *a, **q): p[k] = Paint('BF ' + k, *a, **q); return p[k]
    k = add('skin', '2a63d6', .36, wear=0, grain=.55, ao=.7, attr=False, bump=.1, bump_scale=2.2)
    m = k.math; sep = k.n('ShaderNodeSeparateXYZ'); k.L(k.pos, sep.inputs[0]); x, y, z = sep.outputs
    def step(v, a, b): n = k.n('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; n.inputs[1].default_value = a; n.inputs[2].default_value = b; k.L(v, n.inputs[0]); return n.outputs[0]
    k.color = k.mix(step(z, 3.2, 5.9), k.color, rgb('163a94'))
    # paler freckles over the back
    vo = k.n('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 1.15; k.L(k.pos, vo.inputs['Vector']); sp = m('MULTIPLY', m('LESS_THAN', vo.outputs[0], .17), step(z, 3.4, 4.4)); k.color = k.mix(m('MULTIPLY', sp, .6), k.color, rgb('6fb0ff'))
    # cream front, below a line that runs back from the smile
    fr = step(m('MULTIPLY', y, -1), 1.6, 4.6); sm = m('MULTIPLY_ADD', m('MULTIPLY', x, x), .125, 2.12); bk = m('MAXIMUM', m('SUBTRACT', y, .8), 0); base = m('MULTIPLY_ADD', m('MULTIPLY', bk, bk), .075, 1.5)
    zb = m('ADD', m('MULTIPLY', sm, fr), m('MULTIPLY', base, m('SUBTRACT', 1, fr))); belly = step(m('SUBTRACT', zb, z), -.035, .035)
    cream = k.mix(0, rgb('ffe9c6'), rgb('ffe9c6'))
    # sore pink from every earlier flop
    nz = k.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .5; k.L(k.pos, nz.inputs['Vector']); r2 = m('ADD', m('MULTIPLY', m('MULTIPLY', x, x), .13), m('MULTIPLY', m('POWER', m('ADD', y, .9), 2), .085)); sore = m('MULTIPLY', step(m('ADD', r2, m('MULTIPLY', nz.outputs[0], .5)), 1.35, .45), step(z, 1.5, .5)); cream = k.mix(m('MULTIPLY', sore, .85), cream, rgb('ff5a5f'))
    k.color = k.mix(belly, k.color, cream)
    for s in (-1, 1):       # rosy cheeks
        d = k.n('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; k.L(k.pos, d.inputs[0]); d.inputs[1].default_value = (s * 2.75, -4.5, 3.0); k.color = k.mix(m('MULTIPLY', step(d.outputs['Value'], .75, .2), .75), k.color, rgb('ff7f8c'))
    a = k.n('ShaderNodeVertexColor'); a.layer_name = 'Tint'; k.color = k.mix(1, k.color, a.outputs[0], 'MULTIPLY')
    add('skin2', '1f4fc0', .36, wear=0, grain=.6, ao=.5, bump=.1, bump_scale=2.2); add('lid', '1f4cb4', .4, wear=0, grain=.3, ao=.4); add('lash', '101a33', .5, wear=0, grain=.2)
    e = add('eye', 'fffaf0', .14, wear=0, grain=.05, ao=.25)
    for s in (-1, 1): q = E(s); e.decal('iris', projector('ir%d' % s, (q.x - s * .12, q.y - ER, q.z - .03), X, Z, 1.02, 1.08, 1.5), .15)
    add('brow', '0f2a66', .45, wear=.3); add('tooth', 'fff6e0', .22, wear=0, grain=.3, ao=.5); add('mouth', '6d1a30', .5, wear=0, grain=.3); add('tongue', 'f2707c', .35, wear=0, grain=.3)
    add('coral', 'ff5230', .4, wear=.3); add('cream', 'fff0d2', .42, wear=.25, wear_col='d8b88a', grain=.4); add('navy', '1b3354', .5, wear=.4, wear_col='7f96ad')
    add('orange', 'ff8a1f', .25, wear=.25); add('yellow', 'ffc62b', .3, wear=.2); add('beak', 'ff6a1f', .35, wear=.2); add('black', '15151d', .2, wear=0, grain=.1); add('wood', 'e3a45c', .6, wear=.6, wear_col='ffe0a8', grain=1.1); add('steel', 'c3ccd2', .28, .8, wear=.4)
    add('plaster', 'e39a63', .7, wear=.3, wear_col='ffd9ae', grain=.5); add('white', 'fff8ea', .55, wear=.1, grain=.3)
    for n, c in (('w0', '39aef0'), ('w1', '8fdcff'), ('w2', 'f4fcff')): add(n, c, .12, wear=0, grain=.3, ao=.25)
    t = add('tag', 'fff0d2', .4, wear=.2)
    for s in (-1, 1): t.decal('05', projector('n%d' % s, (s * 3.75, -2.55, 3.62), (0, s, 0), Z, .98, .98, 1.6), .5)
    return {k: v.finish() for k, v in p.items()}


# ------------------------------------------------------------------ squash: translation-only pads
KB, KS, KE = .4, .3, .3         # the most weight each pad ever gets
def share(c):
    x, y, z = c.T; t = np.clip((z - .2) / 5.4, 0, 1); low = 1 - .55 * t
    return t * KB, np.clip(np.abs(x) / 3.4, 0, 1) * low * KS, np.clip(np.abs(y + 1.2) / 4.8, 0, 1) * low * KE
def pads(c):
    x, y, z = c.T; t, a, e = share(c); return {'back': t, 'belly_L': a * (x > 0), 'belly_R': a * (x <= 0), 'belly_F': e * (y < -1.2), 'belly_B': e * (y >= -1.2), 'whale': 1 - t - a - e}


def body(M):
    pr = [('+', ell((0, -1.2, 2.95), (3.45, 4.7, 2.75)), 0), ('+', ell((0, -3.1, 3.05), (3.2, 3.0, 2.65)), .6)]
    T = [(0, 2.0, 3.0), (0, 4.4, 3.3), (0, 6.0, 4.2), (0, 7.0, 5.5)]; pr.append(('+', chain(T, [2.15, 1.32, .84, .56], .3), .9))
    for s in (-1, 1):
        pr += [('+', ell(E(s) + V((s * .05, .1, .55)), (1.08, .85, .62)), .35), ('-', ell(E(s) + V((0, -.45, 0)), (.86, .6, .84)), .15), ('+', ell((s * 2.5, -4.35, 2.95), (.75, .85, .62)), .4)]
        for a, b, ra, rb in (((0, 7.0, 5.5), (s * 1.5, 7.6, 6.2), .55, .85), ((s * 1.5, 7.6, 6.2), (s * 2.9, 8.05, 6.35), .85, .28)): pr.append(('+', cone(a, b, ra, rb, ((0, -.62, .78), .38)), .3))
    pr.append(('-', ell(PEG + Z * .12, (.42, .5, .25)), .2))
    def slot(P):
        x, y, z = P; ax = np.abs(x); c = F(2.12) + F(.125) * x * x; hh = F(.13) * np.sqrt(np.clip(1 - (ax / F(2.75)) ** 2.4, 0, 1)) + F(.02); return np.maximum(np.maximum(np.abs(z - c) - hh, ax - F(2.75)) * F(.85), y + F(3.3))
    slot.box = (np.array((-3, -6.8, 1.8)), np.array((3, -3.1, 3.4))); pr.append(('-', slot, .06))
    ax, d = sculpt(pr, np.array((-3.9, -6.7, -.1)), np.array((3.9, 8.9, 7.2)), h_)
    X_, Y_, Z_ = np.meshgrid(*ax, indexing='ij', sparse=True)         # throat pleats
    g = np.cos(X_ * F(tau / .62)); zt = 1.5 + (2.12 + .125 * X_ * X_ - 1.5) * st(-Y_, 1.6, 4.6); k = st(zt - Z_, .12, .4) * (1 - st(Y_, .6, 2.6)); sf3 = -3.1 - 3.0 * np.sqrt(np.clip(1 - (X_ / 3.2) ** 2 - ((Z_ - 3.05) / 2.65) ** 2, .02, 1)); k = k * (1 - (Y_ > sf3 + .22) * (np.abs(Z_ - 2.12 - .125 * X_ * X_) < .45) * (Y_ < -2.9)); d = d + F(.055) * (F(.5) - F(.5) * g).clip(0, 1) ** 6 * k * 1.9
    o = field_mesh('BF_Body', ax, d.astype(F), 11500, M['skin']); c = coords(o); x, y, z = c.T
    W = pads(c); low = np.clip((line(x) - z) / .12 + .5, 0, 1) * st(-y, 2.9, 4.6) * (1 - st(np.abs(x), 2.6, 3.0)) * st(z, .35, 1.1)
    ck = np.zeros(len(c)); CK = {}
    for s, t in ((1, '_L'), (-1, '_R')): CK[t] = np.exp(-(((x - s * 2.6) / .85) ** 2 + ((y + 4.5) / .95) ** 2 + ((z - 2.75) / .6) ** 2)) * .8 * (1 - low * .5); ck = ck + CK[t]
    q = st(y, 1.8, 4.2); r = st(y, 4.3, 5.7); f = st(y, 6.1, 7.0); body_ = (1 - q) * np.clip(1 - low - ck, 0, 1)
    W = {n: a * body_ for n, a in W.items()}; W.update(jaw=low * (1 - q), cheek_L=CK['_L'] * (1 - q), cheek_R=CK['_R'] * (1 - q), tail1=q * (1 - r), tail2=q * r * (1 - f), fluke=q * r * f); put(o, four(W))
    col = np.ones((len(c), 4), F); hh = .13 * np.sqrt(np.clip(1 - (np.abs(x) / 2.75) ** 2.4, 0, 1)) + .02
    sf = -3.1 - 3.0 * np.sqrt(np.clip(1 - (x / 3.2) ** 2 - ((z - 3.05) / 2.65) ** 2, .02, 1)); gone = (np.abs(z - line(x)) < hh + .03) & (np.abs(x) < 2.72) & (y > sf + .14) & (y < -3.1); col[gone, :3] = 1
    o.data.materials.append(M['mouth'])         # the lining gets its own paint, so its edge is crisp
    for f in o.data.polygons:
        p = f.center; hh1 = .13 * sqrt(max(0, 1 - (abs(p.x) / 2.75) ** 2.4)) + .02; sf1 = -3.1 - 3.0 * sqrt(max(.02, 1 - (p.x / 3.2) ** 2 - ((p.z - 3.05) / 2.65) ** 2))
        if abs(p.z - line(p.x)) < hh1 + .05 and abs(p.x) < 2.74 and sf1 + .1 < p.y < -2.9: f.material_index = 1
    hole = np.linalg.norm(c - np.array(PEG), axis=1) < .42; col[hole, :3] = (.12, .12, .3)
    a = o.data.color_attributes.new('Tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', col.ravel()); return o


def face(M):
    out = []
    for s, t in ((1, '_L'), (-1, '_R')):
        e = E(s); m = Mesh(); m.ball(e, ER, M['eye'], 24, 14, (pi / 2, 0, 0)); out.append(put(m.build('BF_Eye' + t), 'eye' + t))
        # lid is a half shell. At rest it looks up and back, so only its rim shows
        m = Mesh(); n = 20; rows = []; ax_ = V((0, -.42, 1)).normalized(); u = X; v = ax_.cross(u)
        for i in range(8): a = (pi / 2) * i / 7; rows.append((e + ax_ * sin(a) * ER * 1.09, u * cos(a) * ER * 1.09 if i < 7 else V(), v * cos(a) * ER * 1.09 if i < 7 else V()))
        m.loft(rows, M['lid'], n, False); m.tube([e + (u * cos(a) + v * sin(a)) * ER * 1.09 for a in np.linspace(0, tau, n + 1)[:-1]], .06, M['lash'], 6, closed=True); out.append(put(m.build('BF_Lid' + t), 'lid' + t))
        m = Mesh(); p = e + V((0, -.62, .98)); lock(m, [p + V((-s * .62, .02, -.05)), p + V((-s * .3, -.06, .06)), p + V((s * .25, .0, .16)), p + V((s * .82, .28, -.02))], [.12, .2, .19, .05], M['brow'], 10, 3, Z, .8); out.append(put(m.build('BF_Brow' + t), 'brow' + t))
    # two buck teeth, a tongue, and the palate behind them
    m = Mesh()
    for i in (-1, 1): m.box((i * .36, -5.93, line(.36) - .12), (.31, .13, .42), M['tooth'], .11, (.12, 0, i * .05))
    out.append(put(m.build('BF_Teeth'), 'whale')); m = Mesh(); m.ball((0, -4.75, 1.93), (1.15, 1.05, .17), M['tongue'], 16, 7, (-.08, 0, 0)); out.append(put(m.build('BF_Tongue'), 'jaw')); return out


def cap(M):
    """Water polo cap with ear guards, tight over the head behind the eyes."""
    e2 = ell((0, -3.1, 3.05), (3.29, 3.09, 2.74)); e1 = ell((0, -1.2, 2.95), (3.54, 4.79, 2.84)); fr = lambda P: F(5.12) - F(.62) * (P[1] + F(5.05)) - P[2] + F(.0); bk = lambda P: P[1] + F(1.35) + F(.12) * (P[2] - F(4))
    low = lambda P: F(3.0) - P[2]
    o = solid('cap', [('+', e2, 0), ('+', e1, .6), ('&', fr, .05), ('&', bk, .05), ('&', low, .05)], 1500, M['coral'], .08 if HI else .11)
    # keep only the outer skin, the rest is inside the head
    b = bmesh.new(); b.from_mesh(o.data); T = lambda v: ((v.x / 3.05) ** 2 + ((v.y + 3.1) / 2.85) ** 2 + ((v.z - 3.05) / 2.5) ** 2 < 1) and ((v.x / 3.3) ** 2 + ((v.y + 1.2) / 4.55) ** 2 + ((v.z - 2.95) / 2.6) ** 2 < 1)
    bmesh.ops.delete(b, geom=[v for v in b.verts if T(v.co)], context='VERTS'); b.to_mesh(o.data); b.free()
    # cream stripes: flat bands laid on the cap
    m = Mesh(); s2 = lambda x, y: max(3.05 + 2.74 * sqrt(max(0, 1 - (x / 3.29) ** 2 - ((y + 3.1) / 3.09) ** 2)), 2.95 + 2.84 * sqrt(max(0, 1 - (x / 3.54) ** 2 - ((y + 1.2) / 4.79) ** 2)))
    ys = np.linspace(-5.02, -1.5, 14)
    for w0, x0 in ((.34, 0), (.1, .68), (.1, -.68)): m.tube([(x0, y, s2(x0, y) + .02) for y in ys], (w0, .045), M['cream'], 8, axis=X, k=.6)
    # piping round the edge
    def rim(f): return f
    edge = []
    for a in np.linspace(-1, 1, 25):
        x = a * 3.12; lo, hi = -5.6, -1.2
        for _ in range(26):
            y = (lo + hi) / 2; z = s2(x, y); lo, hi = (lo, y) if z > 5.12 - .62 * (y + 5.05) else (y, hi)
        edge.append((x, y, s2(x, y) + .02))
    m.tube(edge, .1, M['cream'], 7, axis=Z)
    edge = [(3.42 * sin(a) * .99, -1.42 - .12 * (3.1 + 2.62 * cos(a) - 4), 2.95 + 2.83 * cos(a)) for a in np.linspace(-1.5, 1.5, 25)]; m.tube(edge, .1, M['cream'], 7, axis=Y)
    for s in (-1, 1):
        p = V((s * 3.28, -2.55, 3.62)); d = V((s, -.02, .12)); m.lathe(p, d, [(-.3, .92), (.18, .92), (.28, .84), (.3, .6), (.3, 0)], M['navy'], 20, False); m.lathe(p + d * .3, d, [(-.05, .74), (.05, .74), (.09, .66), (.09, 0)], M['tag'], 20, False)
        for i in range(6): a = tau * i / 6; m.ball(p + d * .29 + V((0, cos(a) * .83, sin(a) * .83)), .07, M['cream'], 6, 4)
    q = m.build('cap2'); o = join('BF_Cap', [o, q]); W = pads(coords(o)); return [put(o, four(W))]


def flippers(M):
    out = []
    for s, t in ((1, '_L'), (-1, '_R')):
        N = (0, -.12, 1); pr = [('+', cone((s * 2.7, -1.75, 2.25), (s * 4.6, -1.55, 2.12), 1.0, 1.0, (N, .46)), 0), ('+', cone((s * 4.6, -1.55, 2.12), (s * 6.3, -.95, 2.0), 1.0, 1.32, (N, .36)), .3), ('+', cone((s * 6.3, -.95, 2.0), (s * 7.35, .35, 1.95), 1.32, .72, (N, .34)), .35)]
        o = solid('BF_Flipper' + t, pr, 1000, M['skin2'], .06); c = coords(o); w = st(np.abs(c[:, 0]), 4.5, 5.6); put(o, {'flip1' + t: 1 - w, 'flip2' + t: w}); out.append(o)
        m = Mesh()        # inflated armband: two fat rings and a valve
        for k, (px, r, mt) in enumerate(((3.72, .33, 'orange'), (4.2, .36, 'cream'), (4.7, .33, 'orange'))):
            ct = V((s * px, -1.62 + (px - 3.7) * .14, 2.17)); m.tube([ct + V((s * .04 * sin(a), cos(a) * 1.2, sin(a) * .68)) for a in np.linspace(0, tau, 21)[:-1]], [(r * (1 + .05 * sin(5 * j)), r * .95) for j in range(20)], M[mt], 8, closed=True, axis=X)
        m.lathe((s * 4.2, -1.75, 3.13), (0, -.1, 1), [(0, .13), (.16, .11), (.17, .16), (.27, .16), (.28, 0)], M['navy'], 8, False); out.append(put(m.build('BF_Armband' + t), 'flip1' + t))
    return out


def skin_of(o):
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
    def on(p, n, lift):
        h = t.ray_cast(V(p) + V(n) * 3, -V(n)); return h[0] + V(n) * lift if h[0] else V(p)
    return on


def extras(M, on):
    out = []; m = Mesh(); Mt = M     # toddler duck ring round the tail
    c = V((0, 4.35, 3.35)); ax_ = V((0, .93, .28)).normalized(); up = V((0, -.28, .93)).normalized(); R = 1.58
    n = 24
    for j in range(n):
        pass
    m.tube([c + X * cos(a) * R + up * sin(a) * R for a in np.linspace(0, tau, n + 1)[:-1]], [.5 + .012 * (-1) ** j for j in range(n)], M['yellow'], 10, closed=True, axis=ax_)
    hd = c + up * 2.55 - ax_ * .08; m.ball(hd - up * .45, (.42, .42, .55), M['yellow'], 12, 6); m.ball(hd + up * .28, .68, M['yellow'], 16, 9)
    f = V((0, 1, .12)).normalized()          # the duck looks back at whoever is being left behind
    m.ball(hd + up * .2 + f * .68, (.36, .4, .13), M['beak'], 12, 6); 
    for s in (-1, 1): m.ball(hd + up * .46 + f * .5 + X * s * .3, .15, M['white'], 10, 6); m.ball(hd + up * .47 + f * .62 + X * s * .31, .09, M['black'], 8, 5)
    lock(m, [hd + up * .85, hd + up * 1.1 - f * .1, hd + up * 1.12 - f * .4], [.16, .13, .02], M['yellow'], 8); out.append(put(m.build('BF_DuckRing'), 'tail1'))
    m = Mesh(); p = PEG         # clothes peg, biting the blowhole shut
    for s in (-1, 1):
        lean = s * .13
        rows = [(-.2, .09, .2), (.05, .2, .27), (.5, .19, .27), (.9, .17, .27), (1.35, .15, .27), (1.95, .11, .25)]; q = [(p + V((s * (.17 + (.0 if z < .9 else (z - .9) * .28)), 0, z)), X * a, Y * b) for z, a, b in rows]; m.loft(q, M['wood'], 8, k=.45)
    m.lathe(p + V((0, -.36, .92)), Y, [(0, .2), (.72, .2)], M['steel'], 10); 
    for y in (-.3, 0, .3): m.tube([p + V((cos(a) * .3, y, .92 + sin(a) * .26)) for a in np.linspace(0, tau, 13)[:-1]], .055, M['steel'], 6, closed=True, axis=Y)
    out.append(put(m.build('BF_Peg'), 'peg'))
    m = Mesh()                  # crossed plasters on the sore belly
    for a in (.7, -.75):
        d = V((cos(a), sin(a), 0)); pts = []
        for q in np.linspace(-.85, .85, 9): w = V((.1, -3.9, 0)) + d * q; pts.append(on((w.x, w.y, .5), (0, -.35, -.94), .05 + (.05 if a < 0 else 0)))
        m.tube(pts, (.3, .06), M['plaster'], 8, axis=d.cross(Z), k=.6)
    o = m.build('BF_Plaster'); out.append(put(o, four(pads(coords(o)))))
    m = Mesh(); rnd = random.Random(4)      # blowhole jet: a braided column with a mushroom head
    H = 4.6
    m.tube([p + Z * (q * H - .2) for q in np.linspace(0, 1, 7)], [.3, .34, .3, .34, .4, .55, .8], M['w1'], 12)
    for i in range(6): a0 = tau * i / 6; m.tube([p + V((cos(a0 + q * 3.2) * r, sin(a0 + q * 3.2) * r, q * H - .2)) for q, r in zip(np.linspace(0, 1, 9), (.22, .27, .28, .28, .3, .33, .4, .52, .75))], [.12, .15, .16, .16, .17, .18, .2, .2, .1], M[('w0', 'w2')[i % 2]], 6)
    for i in range(11): a = tau * i / 11; k = .8 + .35 * (i % 2); m.tube([p + V((cos(a) * r * k, sin(a) * r * k, H + z)) for r, z in ((.3, -.2), (.85, .5), (1.45, .55), (1.85, .05), (2.0, -.6))], [.24, .28, .25, .18, .02], M[('w1', 'w0', 'w2')[i % 3]], 7)
    for i in range(12): a = rnd.uniform(0, tau); r = rnd.uniform(.0, 1.5); m.ball(p + V((cos(a) * r, sin(a) * r, H + rnd.uniform(.3, .75))), rnd.uniform(.18, .4), M['w2'], 8, 5)
    o = m.build('BF_Spout'); q = st(coords(o)[:, 2] - p.z, .4, 4.2); out.append(put(o, {'spout': 1 - q, 'spout_top': q})); return out


def stuck(on):
    """Light squashed surfers, belly side of the whale, faces out."""
    with D.libraries.load(WORK + '/flat.blend') as (a, b): b.objects = ['Flat_Low']
    src = b.objects[0]; out = []; K = 1.12
    for i, (x, y, a) in enumerate(STUCK):
        z = bottom(x, y); e = .3; n = V((bottom(x + e, y) - bottom(x - e, y), bottom(x, y + e) - bottom(x, y - e), -2 * e)).normalized()      # out of the belly
        u = V((cos(radians(a)), sin(radians(a)), 0)); u = (u - n * n.dot(u)).normalized(); up = n.cross(u) * -1; R = Matrix((u, -n, up)).transposed()
        if R.determinant() < 0: R = Matrix((-u, -n, up)).transposed()
        me = src.data.copy(); me.transform(Matrix.Translation(V((x, y, z)) + n * .05) @ R.to_4x4() @ Matrix.Scale(K, 4) @ Matrix.Translation((0, 0, -1.05)))
        # wrap it round the belly
        o = D.objects.new('BF_Stuck_%d' % (i + 1), me); bpy.context.scene.collection.objects.link(o); c = coords(o); 
        q = V((x, y, z)); hs = [on(p, n, .07 + (V(p) - q).dot(n)) for p in c]; c = np.array([tuple(p) for p in hs], F); me.vertices.foreach_set('co', c.ravel()); me.update(); put(o, 'stuck_%d' % (i + 1)); out.append(o)
    D.objects.remove(src); return out


def make():
    reset(); M = paints(); B = body(M); on = skin_of(B); obs = [B] + face(M) + cap(M) + flippers(M) + extras(M, on) + stuck(on); return M, obs


if __name__ == '__main__':
    M, obs = make()
    for o in obs: print(o.name, tri_count(o))
    print('TOTAL', sum(tri_count(o) for o in obs)); bpy.ops.wm.save_as_mainfile(filepath=WORK + '/whale-raw.blend')
    if 'bake' in ARGS:
        sur = [o for o in obs if 'Stuck' in o.name]
        for o in obs: o['texel'] = 1.7 if any(k in o.name for k in ('Eye', 'Brow', 'Lid')) else .55 if 'Spout' in o.name else 1.15 if 'Cap' in o.name or 'Peg' in o.name or 'Duck' in o.name else 1
        bake_atlas('whale', [o for o in obs if o not in sur], 4096, 8)
        for o in obs: del o['texel']
        bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=WORK + '/whale-baked.blend')
    if 'look' in ARGS:
        for o in obs:
            if 'Spout' in o.name: o.hide_render = True
        quick(WORK + '/raw_f.png', (7, -19, 5.5), (0, -.5, 3.1), 42, (800, 560), 8, 0); D.objects['QL_floor'].hide_render = True; D.objects['QL_sun'].rotation_euler = (2.4, .2, .4)
        quick(WORK + '/raw_b.png', (-5, -15, -9), (0, -.3, 2.6), 42, (800, 560), 8, 0)
