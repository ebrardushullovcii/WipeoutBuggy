"""Planet Gouda, the moon mouse. Forward is -Y, metres, +X is her left. At rest the ball just touches the ground."""
from base import *
C, R = V((0, 0, 7)), 7.0
BONES = {}
TILT = radians(25); AXIS = V((sin(TILT), 0, cos(TILT)))      # of her ring, and of the stripes in her fur
EYE, EYE_R = V((1.40, -6.15, 9.0)), 1.24
SHO, ELB, WRI = V((5.1, -4.35, 4.9)), V((5.1, -7.0, 3.9)), V((3.0, -8.05, 2.95))
HIP, ANK = V((2.95, -4.7, 1.75)), V((3.45, -5.75, 1.3))
EAR = V((4.75, .15, 14.35)); BELLY = V((0, -3.7, 3.25)); WHEEL = V((0, -7.95, 2.85))
TAIL = curve([(0, 6.3, 2.9), (.5, 8.0, 1.75), (2.4, 9.3, .75), (5.2, 9.2, .5), (7.8, 7.4, .5), (9.3, 4.6, .75), (9.7, 1.9, 1.7), (9.3, .3, 3.0), (8.6, .2, 4.0), (8.4, 1.0, 4.5)], 5)
W_, D_ = 1.55, 1.2      # mouth: half width, height
SIDES = ((1, '.L'), (-1, '.R'))
def flip(p, s): return V((p[0] * s, p[1], p[2]))
def ball_at(az, z, lift=0):
    """A point on the ball. az in degrees from the front, positive to her left."""
    k = sqrt(max(0, R * R - (z - C.z) ** 2)); p = V((sin(radians(az)) * k, -cos(radians(az)) * k, z)); return p + (p - C).normalized() * lift
MOUSE = V((0, -.35, .35))
def SM(x, y, z): return MOUSE + V((x, y, z)) * 1.25      # the small mouse of step 3
def ear_frame(s): return Matrix.Rotation(radians(17 * s), 3, 'Y') @ Matrix.Rotation(radians(-16 * s), 3, 'Z') @ Matrix.Rotation(radians(-6), 3, 'X')
def upper(x): return 6.72 + .17 * x * x      # upper edge of the mouth


def bones():
    def b(n, p, par, l=.8): BONES[n] = (tuple(V(p)), tuple(V(p) + Y * l), par)      # every bone points to +Y, so its axes are the world's
    b('root', (0, 0, 0), None, 1.5); b('body', C, 'root', 2); b('squash', C, 'body', 1.6); b('belly', BELLY, 'body', 1); b('pack', (0, 7.2, 8.2), 'body'); b('head', (0, -4.6, 7.9), 'body', 1); b('jaw', (0, -5.0, 6.6), 'head'); b('tongue', (0, -5.3, 5.85), 'jaw', .5); b('nose', (0, -7.45, 7.75), 'head', .4)
    for s, t in SIDES:
        b('cheek' + t, (s * 2.3, -5.4, 6.6), 'head'); b('eye' + t, flip(EYE, s), 'head', .6); b('lid' + t, flip(EYE, s), 'head', .5); b('brow' + t, (s * 1.4, -6.9, 10.35), 'head', .4); b('whiskers' + t, (s * 1.5, -7.2, 7.2), 'head', .4)
        E = flip(EAR, s); F_ = ear_frame(s); b('ear_1' + t, E + F_ @ V((0, 0, -2.35)), 'body'); b('ear_2' + t, E + F_ @ V((0, 0, .1)), 'ear_1' + t)
        b('arm_1' + t, flip(SHO, s), 'body'); b('arm_2' + t, flip(ELB, s), 'arm_1' + t); b('paw' + t, flip(WRI, s), 'arm_2' + t, .5); b('leg' + t, flip(HIP, s), 'body'); b('foot' + t, flip(ANK, s), 'leg' + t, .5)
    b('finger.R', (-2.28, -8.5, 3.4), 'paw.R', .3); b('helmet', flip(EAR, 1) + ear_frame(1) @ V((.75, 0, 2.05)), 'ear_2.L', .6); b('badge', ball_at(56, 7.75, .45), 'body', .4); b('cheese', WHEEL, 'body', .6); b('moons', (0, 0, 12.2), 'body', .6); b('crown', (0, 0, 13.8), 'body', .6)
    for i in range(5): b('tail_%d' % (i + 1), TAIL[(0, 9, 18, 27, 35)[i]], 'tail_%d' % i if i else 'body', .5)
    assert len(BONES) <= 45, len(BONES)


# ------------------------------------------------------------------ paint
class Field:
    """Little helper to write masks as node maths on a Paint."""
    def __init__(s, p):
        s.p = p; sep = p.n('ShaderNodeSeparateXYZ'); p.L(p.pos, sep.inputs[0]); s.x, s.y, s.z = sep.outputs; s.ax = p.math('ABSOLUTE', s.x)
        n = p.n('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.5; n.inputs['Detail'].default_value = 3; p.L(p.pos, n.inputs['Vector']); s.wob = p.math('SUBTRACT', n.outputs[0], .5)
    def ell(s, c, r, mirror=False):
        m = s.p.math; q = [m('DIVIDE', m('SUBTRACT', a, float(b)), float(d)) for a, b, d in zip((s.ax if mirror else s.x, s.y, s.z), c, r)]
        return m('SUBTRACT', m('SQRT', m('ADD', m('ADD', m('MULTIPLY', q[0], q[0]), m('MULTIPLY', q[1], q[1])), m('MULTIPLY', q[2], q[2]))), 1)
    def join(s, *a, k=.25):
        out = a[0]
        for b in a[1:]: out = s.p.math('SMOOTH_MIN', out, b, k)
        return out
    def mask(s, f, wob=.12, edge=.03, at=0):
        """1 where the field is below at."""
        r = s.p.n('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs[1].default_value = at + edge; r.inputs[2].default_value = at - edge; s.p.L(s.p.math('MULTIPLY_ADD', s.wob, wob, f) if wob else f, r.inputs[0]); return r.outputs[0]


def furry(p, size=3.6, dark=.55, bump=.5, keep=None):
    """Painted fur strokes over whatever the paint has, and into its normals. keep: where there are none."""
    mp = p.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / size,) * 3; p.L(p.pos, mp.inputs[0]); t = p.n('ShaderNodeTexImage'); t.image = p.img('fur'); t.projection = 'BOX'; t.projection_blend = .25; p.L(mp.outputs[0], t.inputs[0])
    a = p.math('MULTIPLY', t.outputs[1], dark)
    if keep is not None: a = p.math('MULTIPLY', a, p.math('SUBTRACT', 1, keep))
    tone = p.mix(1, p.color, t.outputs[0], 'SOFT_LIGHT'); tone = p.mix(.5, tone, t.outputs[0]); p.color = p.mix(a, p.color, tone); p.tick = p.math('MULTIPLY', a, bump); return p


def finish(p):
    m = p.finish()
    if hasattr(p, 'tick'):
        b = p.n('ShaderNodeBump'); b.inputs['Distance'].default_value = .1; b.inputs['Strength'].default_value = .8; p.L(p.tick, b.inputs['Height']); p.L(b.outputs[0], p.nt.nodes['BAKE_SHADE'].inputs['Normal'])
    return m


def paints():
    p = {}
    def add(k, *a, **q): p[k] = Paint('PG ' + k, *a, **q); return p[k]
    # the ball: planet stripes, light face, hot pink belly, dark mouth
    b = add('ball', '7f93b8', .72, wear=0, grain=.35, ao=.55); f = Field(b); m = b.math
    d = b.n('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; b.L(b.pos, d.inputs[0]); d.inputs[1].default_value = AXIS; t = m('SUBTRACT', d.outputs['Value'], float(C.dot(AXIS))); t = m('MULTIPLY_ADD', f.wob, 1.3, t)
    rp = b.n('ShaderNodeValToRGB'); rp.color_ramp.interpolation = 'EASE'; el = rp.color_ramp.elements; b.L(m('MULTIPLY_ADD', t, 1 / 14, .5), rp.inputs[0])
    stops = [(0, '7689b4'), (.30, '7689b4'), (.33, '9db1d6'), (.42, '9db1d6'), (.45, '5f73a3'), (.50, '5f73a3'), (.53, '879bc3'), (.63, '879bc3'), (.655, '53689b'), (.70, '53689b'), (.725, 'a2b5d9'), (.79, 'a2b5d9'), (.815, '6277a8'), (.87, '6277a8'), (.90, '9aaed2'), (1, '9aaed2')]
    while len(el) < len(stops): el.new(.5)
    for e, (q, c) in zip(el, stops): e.position = q; e.color = rgb(c)
    b.color = b.mix(.85, b.color, rp.outputs[0])
    spot = f.ell(ball_at(-52, 11.4), (1.7, 1.7, .85)); b.color = b.mix(f.mask(spot, .5, .05), b.color, rgb('6277a8')); b.color = b.mix(f.mask(spot, .5, .05, -.2), b.color, rgb('b4c5e4')); b.color = b.mix(f.mask(spot, .6, .1, -.6), b.color, rgb('93a7cd'))
    face = f.join(f.ell((1.42, -6.3, 9.25), (1.95, 2.4, 1.85), True), f.ell((2.0, -5.7, 6.9), (2.55, 2.6, 2.0), True), f.ell((0, -6.6, 6.6), (2.2, 2.4, 1.9)), k=.35); fm = f.mask(face, .28, .05); b.color = b.mix(fm, b.color, rgb('c9d4e8'))
    b.color = b.mix(m('MULTIPLY', f.mask(f.ell((2.85, -6.8, 6.6), (1.1, 1.3, .95), True), .1, .55, -.3), .85), b.color, rgb('ffa880'))      # cheeks
    bel = f.ell(BELLY + V((0, -1.6, -.05)), (2.85, 3.0, 2.72)); bm = f.mask(bel, .16, .012); b.color = b.mix(f.mask(bel, .16, .05, .09), b.color, rgb('a9bcdd')); b.color = b.mix(bm, b.color, rgb('ff3d8b')); b.color = b.mix(m('MULTIPLY', f.mask(f.ell((-.9, -7.2, 4.4), (1.3, 1.0, .8)), .1, .5, -.2), .35), b.color, rgb('ff8dbb'))
    ds = b.n('ShaderNodeVectorMath'); ds.operation = 'DISTANCE'; b.L(b.pos, ds.inputs[0]); ds.inputs[1].default_value = C
    inside = m('MULTIPLY', m('MULTIPLY', m('LESS_THAN', ds.outputs['Value'], 6.78), m('LESS_THAN', f.ax, W_ + .15)), m('MULTIPLY', m('LESS_THAN', f.y, -3.), m('MULTIPLY', m('GREATER_THAN', f.z, 5.3), m('LESS_THAN', f.z, 7.35)))); b.color = b.mix(inside, b.color, rgb('5a1526'))
    b.color = b.mix(f.mask(f.ell((0, -6.95, 3.35), (.42, .5, .42)), 0, .25), b.color, rgb('c2185f'))
    furry(b, 3.6, .62, .5, m('MAXIMUM', bm, inside)); b.fm = fm
    furry(add('fur', '7f93b8', .72, wear=0, grain=.6, ao=.6), 2.6, .55, .5); furry(add('fur3', '6a7da8', .72, wear=0, grain=.6, ao=.6), 2.6, .4, .4); add('fur2', '9aaed2', .7, wear=0, grain=.6, ao=.7); add('light', 'd3ddee', .7, wear=0, grain=.4, ao=.7); add('brow', '4c5f8f', .6, wear=0, grain=.6)
    e = add('earin', 'ffc9a3', .6, wear=0, grain=.7, ao=.7); g = Field(e); e.color = e.mix(e.math('MULTIPLY', g.mask(g.ell((EAR.x - .1, 0, EAR.z - .5), (1.35, 9, 1.35), True), .1, .6, -.1), .55), e.color, rgb('f59a78'))
    q = add('eye', 'fffaf0', .12, wear=0, grain=.05, ao=.25)
    for s in (-1, 1): q.decal('iris', projector('ir%d' % s, flip(EYE, s) + V((-s * .13, -1.25, -.1)), X, Z, 1.62, 1.62, 1.6), .15)
    add('lid', '9db1d6', .6, wear=0, grain=.5, ao=.4); add('nose', '2b2440', .2, wear=0, grain=.3, ao=.3); add('tooth', 'fff6e0', .22, wear=0, grain=.25, ao=.5); add('tongue', 'd9604f', .4, wear=0, grain=.4, ao=.5); add('whisker', '24304e', .4, wear=0)
    add('paw', 'e9a090', .55, wear=0, grain=.5, ao=.75); add('tail', 'd9a7a0', .55, wear=0, grain=.6, ao=.7); add('tail2', 'bd837f', .55, wear=0, grain=.6, ao=.7)
    v = add('suit', 'f6f4ee', .62, wear=0, grain=.3, ao=.85, image='suit'); nt = v.nt; t = next(n for n in nt.nodes if n.type == 'TEX_IMAGE'); t.projection = 'FLAT'; q = nt.nodes.new('ShaderNodeAttribute'); q.attribute_name = 'Cloth'; nt.links.new(q.outputs['Vector'], t.inputs[0])
    add('white', 'f4f2ec', .5, wear=.25, wear_col='c9ccd3', grain=.35, ao=.8); add('lining', 'e2711a', .75, wear=0, grain=.6, ao=.9); add('orange', 'ff7a1a', .42, wear=.35, wear_col='ffc08a', grain=.4, ao=.7); add('navy', '1b3354', .45, wear=.5, wear_col='7f96ad', ao=.6); add('gold', 'ffae1f', .28, .4, wear=.4, wear_col='fff0b0', grain=.4, ao=.7); add('steel', 'b9c3c9', .3, .7, wear=.4); add('teal', '10aeb0', .35, wear=.35, ao=.6)
    add('visor', 'ffb52e', .1, .75, wear=0, grain=.5, ao=.4); add('dark', '1a1a24', .7, wear=0)
    c = add('cheese', 'ffc83a', .42, wear=.15, wear_col='fff0a0', grain=.4, ao=.8, image='cheese', image_scale=2.6); add('rind', 'c8261c', .3, wear=.3, wear_col='ff8a70', grain=.5, ao=.6); add('bite', 'ffd95c', .55, wear=0, grain=.6, ao=.8)
    for s in (-1, 1): p['eye'].decal('iris', projector('is%d' % s, SM(s * .118, -.44, 1.245), X, Z, .17, .17, .5), .1)
    add('ear3', 'ffc9a3', .6, wear=0, grain=.6, ao=.6); furry(add('furs', '7f93b8', .72, wear=0, grain=.6, ao=.6), .55, .4, .3); furry(add('furl', 'c9d4e8', .72, wear=0, grain=.5, ao=.6), .55, .4, .3)
    p['rind'].decal('label', projector('label', WHEEL + V((0, -.6, -.35)), X, Z, 2.2, 2.2, 1.2), .5)
    BD = ball_at(56, 7.75); bn = (BD - C).normalized(); br = Z.cross(bn).normalized(); br = -br if br.x < 0 else br
    add('badge', '1b3354', .4, wear=0, grain=.2, ao=.3).decal('badge', projector('badge', BD + bn * .6, br, V((0, 0, 1)) - bn * bn.z, 2.0, 2.0, 2), .3)
    add('flag', 'ff7a1a', .7, wear=0, grain=.3, ao=.4); nt = p['flag'].nt; t = nt.nodes.new('ShaderNodeTexImage'); t.image = p['flag'].img('flag'); q = nt.nodes.new('ShaderNodeAttribute'); q.attribute_name = 'Cloth'; nt.links.new(q.outputs['Vector'], t.inputs[0]); p['flag'].color = t.outputs[0]
    add('gauge', 'fff0d2', .3, wear=0, grain=.1, ao=.3).decal('gauge', projector('gauge', (0, 10.0, 8.9), -X, Z, 1.5, 1.5, 3), .3); add('plaster', 'f7c79c', .7, wear=.2, grain=.4)
    return {k: finish(v) for k, v in p.items()}


def cloth_uv(o, uv):
    a = o.data.attributes.new('Cloth', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.array([(*q, 0)[:3] for q in uv], F).ravel()); return o


# ------------------------------------------------------------------ the ball
def mouth_slot(P):
    x = P[0]; ax = np.abs(x); t = np.sqrt(np.clip(1 - (ax / F(W_)) ** 2.4, 0, 1)); top = F(6.72) + F(.17) * x * x; bot = top - F(D_) * t; return np.maximum(np.maximum(np.abs(P[2] - (top + bot) / 2) - (top - bot) / 2, ax - F(W_)), P[1] + F(4.75))
mouth_slot.box = (np.array((-W_ - .2, -9, 5.2)), np.array((W_ + .2, -4.6, 7.4)))


def weights(c):
    """Bones that pull on the ball, from where a point lies."""
    x, y, z = c.T; ax = np.abs(x); d = lambda p, r: np.sqrt(((x - p[0]) / r[0]) ** 2 + ((y - p[1]) / r[1]) ** 2 + ((z - p[2]) / r[2]) ** 2); up = upper(x); W = {}
    front = st(-y, 3.2, 4.8)[:, 0]
    face = (1 - st(d((0, -6.4, 8.0), (4.3, 4, 3.5)), .62, 1.05)[:, 0]) * front
    inside = (np.linalg.norm(c - np.array(C, F), axis=1) < 6.8) & (ax < W_ + .1) & (y < -3.5) & (z > 5.2) & (z < 7.4)
    low = np.clip((up - .10 - z) / .16 + .5, 0, 1); jaw = low * (1 - st(d((0, -6.6, 5.9), (2.2, 2.2, 1.35)), .55, 1.05)[:, 0]); jaw = np.where(inside, np.maximum(jaw, low * st(-y, 4.7, 5.6)[:, 0]), jaw)
    face = np.where(inside, 1, np.maximum(face, jaw))
    bel = (1 - st(d(BELLY + V((0, -1.7, 0)), (3.3, 3.2, 3.1)), .55, 1.05)[:, 0]) * (1 - face) * front
    for s, t in SIDES: W['cheek' + t] = (1 - st(d((s * 2.65, -5.9, 6.55), (2.15, 2.1, 1.95)), .4, 1.0)[:, 0]) * (~inside) * (1 - jaw)
    ck = W['cheek.L'] + W['cheek.R']; W['jaw'] = jaw * np.where(inside, 1, 1); W['head'] = np.clip(face - ck - jaw, 0, 1); W['belly'] = np.clip(bel - ck, 0, 1); W['squash'] = np.clip(1 - sum(W.values()), 0, 1); return three(W)


def three(W):
    names = list(W); A = np.stack([W[n] for n in names], 1).astype(float)
    if A.shape[1] > 3: A = np.where(A < np.sort(A, 1)[:, -3][:, None], 0, A)
    A = np.where(A < .01, 0, A); A /= A.sum(1, keepdims=True); return {n: A[:, i] for i, n in enumerate(names)}


def ball(M):
    pr = [('+', ell(C, R), 0), ('+', ell(BELLY, (3.55, 3.35, 3.0)), .9), ('+', ell((0, -6.4, 7.45), (1.55, 1.35, .95)), .7), ('+', ell((0, 6.5, 2.9), (.95, .9, .85)), .5)]
    for s in (-1, 1): pr += [('+', ell((s * 2.55, -5.55, 6.55), (1.95, 1.75, 1.72)), .22), ('+', ell((s * 2.9, -3.9, 2.0), (1.6, 1.7, 1.3)), .7), ('-', ell((s * 1.42, -6.95, 9.05), (1.3, .95, 1.28)), .25)]
    pr += [('+', chain([(x, -7.0 + .16 * x * x, upper(x) - D_ * sqrt(max(0, 1 - (abs(x) / W_) ** 2.4)) - .06) for x in (-1.42, -.95, 0, .95, 1.42)], [.08, .17, .21, .17, .08], .05), .22), ('-', mouth_slot, .09), ('-', ell((0, -7.15, 3.35), (.3, .55, .3)), .3)]
    o = solid_('PG_S012_Ball', pr, 13000, M['ball'], .075, .3); put(o, weights(coords(o))); return o


def features(M, on):
    out = []
    for s, t in SIDES:
        e = flip(EYE, s); m = Mesh(); m.ball(e, EYE_R, M['eye'], 18, 12, (pi / 2, 0, 0)); out.append(put(m.build('PG_S012_Eye' + t), 'eye' + t)); f = ell(e, EYE_R + .1)
        l = solid_('PG_S012_Lid' + t, [('+', f, 0), ('-', ell(e, EYE_R + .005), .02), ('&', lambda P, e=e, s=s: F(e.z + .62) - P[2] - (P[1] - F(e.y)) * F(.12) - (P[0] - F(e.x)) * F(.10 * s), .08)], 360, M['lid'], .05); out.append(put(l, 'lid' + t))
        m = Mesh(); q = lambda x, y, z: V((s * x, y, z)); lock(m, [q(.42, -7.0, 10.75), q(.95, -7.0, 11.05), q(1.75, -6.75, 11.0), q(2.6, -6.2, 10.45)], [.12, .25, .25, .02], M['brow'], 7, 3, Z, .75); lock(m, [q(.8, -6.95, 11.0), q(1.35, -6.75, 11.35), q(1.95, -6.4, 11.45)], [.14, .16, .01], M['brow'], 7, 3, Z, .75); out.append(put(m.build('PG_S012_Brow' + t), 'brow' + t))
    m = Mesh(); m.ball((0, -7.98, 7.78), (.5, .42, .36), M['nose'], 16, 10, k=.9); out.append(put(m.build('PG_S012_Nose'), 'nose'))
    for tag, L in (('S01', (1, -1)), ('S2', (1,))):
        obs = [solid_('t', [('+', rbox((s * .4, -6.88, 6.28), (.37, .13, .55), .13, (-.08, 0, s * .06)), 0), ('-', ell((s * .4, -7.45, 5.7), (.5, .5, .3)), .1)], 300, M['tooth'], .04) for s in L]
        if tag == 'S2': m = Mesh(); m.box((-.42, -6.86, 6.66), (.3, .1, .13), M['tooth'], .05, (0, .25, 0)); obs.append(m.build('stump'))
        out.append(put(join('PG_%s_Teeth' % tag, obs), 'head'))
    o = solid_('PG_S012_Tongue', [('+', ell((0, -5.95, 5.78), (.85, 1.0, .26), (.12, 0, 0)), 0), ('-', cone((0, -7, 6.1), (0, -5.3, 5.98), .06, .05), .12)], 420, M['tongue'], .06); out.append(put(o, 'tongue')); m = Mesh(); lock(m, [(0, -5.0, 6.75), (0, -5.05, 6.45), (0, -5.05, 6.2), (0, -5.05, 6.05)], [.12, .1, .17, .02], M['tongue'], 8); out.append(put(m.build('PG_S012_Uvula'), 'head'))
    # whiskers, one bent from step 1
    def whisk(m, s, i, bent=False):
        z = 7.42 - .27 * i; a = V((s * 1.12, -7.45 + .1 * i, z)); d = V((s * 1, -.32, .30 - .3 * i)).normalized(); q = [a + d * k * 3.3 + Z * (-.5 * k * k) + V((0, .5 * k * k, 0)) for k in np.linspace(0, 1, 5)]
        if bent: q = q[:3] + [q[2] + V((s * .25, -.2, -.75)), q[2] + V((s * 1.0, -.35, -.65))]
        lock(m, q, [.075, .07, .06, .045, .012], M['whisker'], 6, 2)
    for s, t in SIDES:
        for tag, bent in ((('S012', None),) if s > 0 else (('S0', None), ('S12', 1))):
            m = Mesh(); [whisk(m, s, i, i == bent) for i in range(3)]; out.append(put(m.build('PG_%s_Whiskers%s' % (tag, t)), 'whiskers' + t))
    # crumbs around the mouth
    m = Mesh(); w = []; r = random.Random(5)
    for x, z, k, b in ((-1.75, 5.75, .17, 'cheek.R'), (-2.35, 6.2, .1, 'cheek.R'), (1.95, 5.65, .13, 'cheek.L'), (2.7, 6.0, .19, 'cheek.L'), (1.55, 7.25, .09, 'cheek.L'), (.75, 5.25, .15, 'jaw'), (-.55, 5.2, .11, 'jaw'), (-1.05, 7.35, .08, 'head'), (-3.0, 6.9, .13, 'cheek.R')):
        p = on((x, -6, z), (x * .25, -1, -.15 if z < 6 else 0), .02); n0 = len(m.v); m.ball(p, (k * 1.2, k, k), M['bite'], 6, 4, (r.random() * 3, r.random() * 3, 0), .8); w += [b] * (len(m.v) - n0)
    out.append(put(m.build('PG_S012_Crumbs'), {b: np.array([q == b for q in w], float) for b in set(w)})); return out


def tufts(M, on):
    """Chunky locks where the fur would stand up."""
    m = Mesh(); r = random.Random(6)
    def fan(p, n, d, size, k=3, mat='ball', spread=.5, flat=.45, raise_=.35):
        p, n, d = V(p), V(n).normalized(), V(d); d = (d - n * d.dot(n)).normalized(); e = n.cross(d)
        for i in range(k):
            a = (i - (k - 1) / 2) * spread; g = (d * cos(a) + e * sin(a)); L = size * (1 - .22 * abs(i - (k - 1) / 2)) * r.uniform(.9, 1.1); q = [p - g * .2 * L - n * .12, p + g * .3 * L + n * .1 * L, p + g * .72 * L + n * raise_ * .7 * L, p + g * L + n * raise_ * L]
            lock(m, q, [.2 * L, .23 * L, .14 * L, .004], M[mat], 5, 2, e, flat)
    top = [((-.5, -1.5, 13.75), (0, -.15, 1), (-.45, -1, 0), 1.9, 3), ((-1.1, -.2, 13.85), (-.1, 0, 1), (-.9, .2, .3), 1.5, 3), ((.6, -1.0, 13.8), (.1, -.1, 1), (.9, -.6, .1), 1.5, 2)]
    for p, n, d, z, k in top: fan(p, n, d, z, k, 'ball', .55, .5, .75)
    for s in (-1, 1):
        for az, z, L in ((36, 7.4, 1.5), (38, 6.5, 1.35), (34, 5.7, 1.1)): p = ball_at(s * az, z, .75 if z < 7 else .45); fan(p, V((s * .75, -.7, 0)), V((s * 1, .5, -.25 + .2 * (z - 6.5))), L, 2, 'ball', .55, .34, .25)      # cheeks
        E = flip(EAR, s) + ear_frame(s) @ V((0, -.3, -2.3)); fan(E, V((0, -1, .3)), V((s * .5, -.2, 1)), 1.5, 3, 'ball', .5, .5, .3); fan(E + V((-s * .6, .8, .2)), V((-s * .5, .6, .6)), V((s * .4, .2, 1)), 1.4, 2, 'ball', .5, .5, .3)
        for az, z in ((118, 10.9), (150, 11.7), (95, 11.4)): fan(ball_at(s * az, z), ball_at(s * az, z) - C, V((0, 0, -1)), 1.3, 3, 'ball', .5, .4, .22)
        for az, z in ((78, 1.3), (110, 1.1), (145, 1.5)): fan(ball_at(s * az, z), ball_at(s * az, z) - C, V((s * .4, .2, -1)), 1.15, 3, 'ball', .5, .4, .25)
    k0 = len(m.v)      # a fringe all round the bare belly
    N = 28
    for i in range(N):
        a = tau * (i + .5) / N; p = on(BELLY + V((cos(a) * 3.05, -2, sin(a) * 2.95)), (0, -1, 0), 0) if True else None
        if p is None or p.z < .5: continue
        n = (p - V((0, -1.0, 4.2))).normalized(); fan(p, n, BELLY + V((0, -4, 0)) - p, r.uniform(.6, .85), 2, 'light', .55, .34, .14)
    o = m.build('PG_S012_Tufts'); put(o, weights(coords(o))); return [o]


def ears(M):
    out = []
    for s, t in SIDES:
        E, A = flip(EAR, s), ear_frame(s); L = lambda x, y, z: E + A @ V((x, y, z)); pr = [('+', ell(E, (2.55, .62, 2.55), A), 0), ('-', ell(L(0, -.62, .1), (2.05, .55, 2.05), A), .18), ('+', cone(L(0, .15, -2.0), L(-s * .5, .3, -3.3), .75, 1.0), .5)]
        if s < 0: pr.append(('-', ell(L(1.75, 0, 2.05), (.42, 1.2, .55), A @ Matrix.Rotation(.7, 3, 'Y')), .12))      # an old bite
        o = solid_('PG_S012_Ear' + t, pr, 1700, M['fur'], .07); m = Mesh(); m.ball(L(0, -.2, .08), (2.0, .2, 2.0), M['earin'], 24, 10, A)
        i = m.build('PG_S012_EarIn' + t)
        for q in (o, i): c = coords(q); h = (c - np.array(E, F)) @ np.array(A, F)[:, 2]; k = st(h, -1.0, 1.0)[:, 0]; put(q, {'ear_1' + t: 1 - k, 'ear_2' + t: k}); out.append(q)
    return out


def limbs(M):
    out = []
    for s, t in SIDES:
        S, E, W = [flip(q, s) for q in (SHO, ELB, WRI)]; I = S - (S - C).normalized() * 1.0
        o = solid_('PG_S012_Arm' + t, [('+', chain([S.lerp(E, .45), E, W], [.78, .72, .5], .25), 0)], 620, M['fur'], .07); c = coords(o); k = st((c - np.array(E, F)) @ np.array((W - E).normalized(), F) - .0, -.6, .6)[:, 0]; put(o, {'arm_1' + t: 1 - k, 'arm_2' + t: k}); out.append(o)
        d = (E - S).normalized(); m = Mesh(); L = (E - S).length; m.lathe(S, d, [(-1.0, .9), (-.5, 1.08), (.0, 1.14), (.35, 1.02), (.5, .98), (.75, 1.1), (1.15, 1.05), (1.35, .96)], M['white'], 18, False); m.lathe(S, d, [(1.28, .99), (1.3, 1.12), (1.62, 1.12), (1.66, .99), (1.62, .84), (1.3, .84)], M['orange'], 18, closed=True); m.lathe(S, d, [(1.6, .92), (1.66, 1.0), (1.86, .98), (1.9, .88), (1.86, .78), (1.6, .78)], M['navy'], 18, closed=True)
        m.lathe(S, d, [(.38, 1.0), (.4, 1.07), (.52, 1.07), (.54, 1.0)], M['orange'], 18)
        out.append(put(m.build('PG_%s_Sleeve%s' % ('S012' if s > 0 else 'S01', t)), 'arm_1' + t))
        q = lambda x, y, z: V((s * (x + .28), y, z)); pr = [('+', cone(q(2.95, -7.98, 3.0), q(2.45, -8.1, 2.95), .42, .52), 0), ('+', ell(q(2.2, -8.12, 2.92), (.52, .52, .68)), .2)]; ws = [('paw' + t, pr[0][1]), ('paw' + t, pr[1][1])]
        for i in range(4): z = 3.42 - .33 * i; f = chain([q(2.12, -8.42, z), q(1.78, -8.72, z), q(1.36, -8.68, z + .02 * (1.5 - i))], [.2, .215, .19], .05); pr.append(('+', f, .06)); ws.append(('paw' + t, chain([q(1.9, -8.6, z), q(1.36, -8.68, z)], [.2, .19])))
        f = chain([q(2.3, -7.95, 3.4), q(2.0, -7.95, 3.95), q(1.55, -7.98, 4.12)], [.24, .22, .18], .05); pr.append(('+', f, .1)); ws.append(('paw' + t, f))
        o = solid_('PG_S012_Paw' + t, pr, 1250, M['paw'], .045); soft(o, ws, .1); out.append(o); m = Mesh()
        for i in range(4): z = 3.42 - .33 * i; m.ball(q(1.25, -8.76, z), (.13, .1, .1), M['light'], 7, 4)      # nails
        out.append(put(m.build('PG_S012_Nails' + t), 'paw' + t))
        if s < 0:      # one moment, please: a big finger that only comes out of the fist for that
            o = solid_('PG_S012_Finger.R', [('+', chain([(-2.2, -8.42, 3.2), (-2.2, -8.46, 4.1), (-2.17, -8.42, 5.3)], [.40, .37, .40], .12), 0), ('+', ell((-2.2, -8.46, 4.3), (.42, .43, .28)), .15)], 260, M['paw'], .05); out.append(put(o, 'finger.R')); m = Mesh(); m.ball((-2.17, -8.75, 5.38), (.25, .12, .3), M['light'], 8, 5); out.append(put(m.build('PG_S012_FingerNail.R'), 'finger.R'))
        # legs and moon boots
        H, A = flip(HIP, s), flip(ANK, s); o = solid_('PG_S012_Leg' + t, [('+', cone(H + (H - A) * .4, A, 1.0, .62), 0)], 260, M['fur'], .09); out.append(put(o, 'leg' + t)); T = Matrix.Rotation(s * .28, 3, 'Z'); g = lambda x, y, z: A + T @ V((x, y, z)); Rt = Matrix.Rotation(s * .28, 3, 'Z')
        o = solid_('PG_S012_Boot' + t, [('+', cone(g(0, .1, .25), g(0, 0, -.15), .74, .74), 0), ('+', ell(g(0, -.75, -.3), (.78, 1.0, .6), Rt), .3), ('+', ell(g(0, -.1, -.35), (.72, .8, .5), Rt), .2), ('&', lambda P, z=A.z - .72: F(z) - P[2], .05)], 700, M['white'], .06); m = Mesh(); outline = lambda k, z: [(g(cos(a) * .8 * k, -.5 + sin(a) * 1.3 * k, z)) for a in [tau * i / 20 for i in range(20)]]
        m.loft([(g(0, -.48, z), Rt @ X * .8 * k, Rt @ Y * 1.28 * k) for z, k in ((-.98, .92), (-.94, .98), (-.76, 1.0), (-.72, .96))], M['navy'], 20, k=.85); m.loft([(g(0, -.48, z), Rt @ X * .82 * k, Rt @ Y * 1.3 * k) for z, k in ((-.76, .98), (-.74, 1.0), (-.6, 1.0), (-.58, .95))], M['orange'], 20, k=.85)
        m.lathe(g(0, .08, 0), Z, [(.32, .7), (.3, .86), (.52, .9), (.62, .82), (.6, .66)], M['orange'], 16); m.tube([g(cos(a) * .8, .02 + sin(a) * .82, -.02 + .06 * sin(a)) for a in np.linspace(0, tau, 15)[:-1]], (.05, .13), M['navy'], 6, axis=X, closed=True); m.box(g(0, -.82, .03), (.2, .07, .15), M['gold'], .04, Rt)
        for i in range(3): m.tube([g(x, -1.05 - .22 * i + .15 * x * x, .22 - .13 * i - .02 - .3 * x * x) for x in (-.45, -.2, 0, .2, .45)], .06, M['orange'], 5)
        out.append(put(join('PG_S012_Boot' + t, [o, m.build('b')]), 'foot' + t))
    # tail
    m = Mesh(); L = len(TAIL); rad = [.62 * (1 - i / (L - 1)) ** .75 + .15 for i in range(L)]
    for i in range(0, L - 1, 3): j = min(i + 3, L - 1); m.tube(TAIL[i:j + 1], [rad[q] * (1.0 if q not in (i, j) else .9) for q in range(i, j + 1)], M['tail' if (i // 3) % 2 else 'tail2'], 9, axis=X if i > 24 else Z)
    m.ball(TAIL[-1], .2, M['tail2'], 8, 5); o = m.build('PG_S012_Tail'); c = coords(o); T_ = np.array(TAIL, F); u = np.linalg.norm(c[:, None] - T_[None], axis=2).argmin(1).astype(float); pv = [0, 9, 18, 27, 35]; W = {}
    for i in range(5): a = 0 if i == 0 else 1; lo = st(u, pv[i] - 3, pv[i] + 3)[:, 0] if i else np.ones(len(c)); hi = st(u, pv[i + 1] - 3, pv[i + 1] + 3)[:, 0] if i < 4 else 0; W['tail_%d' % (i + 1)] = lo - hi
    out.append(put(o, three(W))); return out


# ------------------------------------------------------------------ what changes when she is hurt
HOLES = [(-34, 11.9, .95), (24, 12.7, .72), (66, 10.4, .8), (-78, 9.6, 1.0), (-52, 3.3, .8), (128, 11.2, .95), (-140, 10.9, .85), (-108, 5.2, 1.05), (-118, 12.3, .5), (-60, 7.2, .55), (-150, 2.2, .7)]
def damage(M, on):
    out = []; s = -1; E, A = flip(EAR, s), ear_frame(s); L = lambda x, y, z: E + A @ V((x, y, z))
    def plaster(m, p, n, d, l, w):      # a strip with a pad, bent over whatever is below
        p, n, d = V(p), V(n).normalized(), V(d); d = (d - n * d.dot(n)).normalized(); e = n.cross(d); m.loft([(p + d * l * t - n * (.10 * t * t * l), e * w * k, n * .06) for t, k in ((-1.04, .55), (-.92, .9), (-.5, 1), (0, 1), (.5, 1), (.92, .9), (1.04, .55))], M['plaster'], 10, k=.6); m.loft([(p + n * .06 + d * l * t, e * w * .72, n * .035) for t in (-.3, 0, .3)], M['white'], 8, k=.5)
    m = Mesh(); a = L(1.25, -.62, 1.55); n = A @ V((.1, -1, .05)); plaster(m, a, n, A @ V((1, 0, .8)), .85, .27); plaster(m, a + n * .07, n, A @ V((1, 0, -.9)), .85, .27); out.append(put(m.build('PG_S12_EarPlaster'), 'ear_2.R'))
    m = Mesh(); p = ball_at(20, 11.75, .05); plaster(m, p, p - C, V((1, 0, .35)), .95, .3); out.append(put(m.build('PG_S12_HeadPlaster'), 'squash'))
    i = 24; m = Mesh(); d = V(TAIL[i + 1]) - V(TAIL[i - 1]); [m.lathe(V(TAIL[i]) + d.normalized() * z, d, [(-.17, .34), (-.13, .46), (.13, .45), (.17, .33)], M['white'], 10, closed=False) for z in (-.3, 0, .3)]; q = V(TAIL[i]) + Z * .45
    for k in (-1, 1): m.tube(curve([q, q + V((.1, k * .4, .35)), q + V((.1, k * .75, .3)), q + V((0, k * .55, .0)), q], 3), (.05, .13), M['white'], 5, axis=X)
    out.append(put(m.build('PG_S12_TailBandage'), 'tail_3'))
    # cheese holes: a bowl each and a lip of fur, the ball itself is cut open after baking
    m = Mesh()
    for az, z, k in HOLES:
        p = ball_at(az, z); n = (p - C).normalized(); u = (Z.cross(n)).normalized(); v = n.cross(u); b0 = p - n * (.06 * k * k); prof = [(a, k * sin(a) ** .8, -.62 * k * cos(a)) for a in np.linspace(pi / 2, .001, 6)]
        rows = [(b0 + n * h, u * max(q, .01), v * max(q, .01)) for a, q, h in prof]; i0 = len(m.f); m.loft(rows, M['cheese'], 14, False); c = b0 + n * .5
        w = m.v[m.f[i0][0]]; g = (m.v[m.f[i0][1]] - w).cross(m.v[m.f[i0][2]] - w)
        if g.dot(b0 + n * .3 - w) < 0: m.f[i0:] = [f[::-1] for f in m.f[i0:]]
        r = random.Random(az); m.tube([b0 + (u * cos(a) + v * sin(a)) * k * (1.05 + .05 * sin(3 * a)) for a in [tau * i / 16 for i in range(16)]], [.13 + r.uniform(-.03, .03) for _ in range(16)], M['ball'], 6, axis=n, closed=True)
        for dx, dy, q in ((.35, .2, .2), (-.3, -.35, .15)): m.ball(b0 + (u * dx + v * dy) * k - n * .5 * k, (q * k, q * k, .06), M['bite'], 8, 4, Matrix((u, v, n)).transposed())
    o = m.build('PG_S2_Holes'); put(o, weights(coords(o))); out.append(o); return out + moons(M) + small_mouse(M)


def moons(M):
    m = Mesh(); c = V(BONES['moons'][0])
    for i in range(4):
        a = tau * i / 4; p = c + V((cos(a) * 7.5, sin(a) * 7.2, .5 * sin(2 * a))); u = V((cos(a), sin(a), 0)); w = V((-sin(a), cos(a), 0))
        if i % 2: m.ball(p, .62, M['cheese'], 12, 8)
        else:      # a crescent
            rows = [(p + (u * cos(t) + Z * sin(t)) * .62, (u * cos(t) + Z * sin(t)) * max(.02, .3 * sin((t - .6) / (tau - 1.2) * pi)), w * max(.02, .24 * sin((t - .6) / (tau - 1.2) * pi))) for t in np.linspace(.6, tau - .6, 12)]; m.loft(rows, M['bite'], 7)
    return [put(m.build('PG_S012_Moons'), 'moons')]


def small_mouse(M):
    """Step 3: how big she really is, sitting in the collar of the empty suit. Moved by the same bones, see TINY in moves.py."""
    out = []; r = random.Random(3); s_ = 1.25; el = lambda c, q, R=None: ell(SM(*c), tuple(x * s_ for x in ((q,) * 3 if isinstance(q, (int, float)) else q)), R)
    # the suit: a crumpled heap with folds
    def heap(P):
        x, y, z = P[0], P[1] - F(.1), P[2]; a = np.arctan2(y, x); q = np.sqrt((x / 2.7) ** 2 + (y / 2.2) ** 2 + (z / 1.12) ** 2); fold = .10 * np.sin(a * 9 + 2.2 * q) + .06 * np.sin(a * 17 - 5 * q) + .05 * np.sin(z * 9 + a * 3); return ((q - 1) * 1.1 - fold) * .7
    heap.box = (np.array((-3.4, -2.9, -.1)), np.array((3.4, 3.0, 1.6))); pr = [('+', heap, 0)]
    arm = {}
    for s in (-1, 1): arm[s] = [(s * 1.7, -.3, .75), (s * 2.6, -1.0, .55), (s * 3.2, -1.9, .42), (s * 3.0, -2.6, .36)]; pr.append(('+', chain(arm[s], [.62, .56, .5, .5], .1), .25))
    pr += [('-', cyl((0, -.35, 1.25), 2, .78, .75, .1), .15), ('&', lambda P: F(.0) - P[2], .02)]
    o = solid_('PG_S3_Suit', pr, 4200, M['white'], .05); m = Mesh()
    ring = [V((cos(a) * .98, -.35 + sin(a) * .92, 1.12 + .1 * sin(a))) for a in [tau * i / 24 for i in range(24)]]; m.tube(ring, .13, M['gold'], 8, closed=True); [m.bolt(ring[i] + V((ring[i].x, ring[i].y + .35, 0)).normalized() * .1, V((ring[i].x, ring[i].y + .35, 0)), .08, M['navy']) for i in range(0, 24, 4)]
    for s in (-1, 1):
        q = [V(p) for p in arm[s]]
        for i, k in ((1, 'orange'), (3, 'orange')): d = (q[i] - q[i - 1]).normalized(); m.lathe(q[i], d, [(-.16, .54), (-.12, .63), (.12, .63), (.16, .54)], M[k], 16)
        d = (q[3] - q[2]).normalized(); m.lathe(q[3] + d * .2, d, [(0, .5), (.02, .57), (.24, .55), (.26, .42), (.12, .40)], M['navy'], 16, False); m.lathe(q[3] + d * .2, d, [(.12, .02), (.13, .43)], M['dark'], 12)
    m2 = Mesh(); m2.tube([ring[0] + V((.12, -.2, -.25)), V((1.35, -1.6, .75)), V((1.2, -2.25, .30))], (.2, .05), M['navy'], 7, axis=X, k=.5); out.append(put(join('PG_S3_Suit', [o, m.build('b'), m2.build('c')]), 'squash'))
    m = Mesh()      # the burst zip runs down the front, and the seams of the panels
    from mathutils.bvhtree import BVHTree
    me = out[-1].data; tr = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    def skin(x, y, z=3): h = tr.ray_cast(V((x, y, z)), -Z); return (h[0], h[1]) if h[0] else (None, None)
    for i in range(12):
        p, n = skin(-.45 - .03 * i, -1.42 - .1 * i)
        if p: m.box(p + n * .02, (.10, .035, .04), M['gold'], .015, (0, 0, .25)); m.box(p + n * .02 + V((.24 + .02 * i, .02, -.02)), (.10, .035, .04), M['gold'], .015, (0, 0, -.2))
    for x0, y0, x1, y1, k, w in ((-1.0, .9, -2.4, .9, 'orange', .13), (1.0, .9, 2.4, .9, 'orange', .13), (-.95, -.9, -1.9, -1.55, 'orange', .1), (.75, 1.2, 1.0, 2.2, 'navy', .09)):
        q = [skin(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for t in np.linspace(0, 1, 12)]; q = [a + b * .015 for a, b in q if a]; m.tube(q, (w, .035), M[k], 6, axis=V((y1 - y0, x0 - x1, 0)).normalized()) if len(q) > 3 else None
    out.append(put(m.build('PG_S3_Seams'), 'squash'))
    # her tail sticks out of a sleeve
    q = V(arm[1][3]) + (V(arm[1][3]) - V(arm[1][2])).normalized() * .25; m = Mesh(); m.tube(curve([q, q + V((-.1, -.4, -.12)), q + V((.15, -.8, -.18)), q + V((.55, -.95, -.05)), q + V((.7, -.75, .25)), q + V((.5, -.62, .38))], 3), [.10 - .0045 * i for i in range(16)], M['tail'], 8); out.append(put(m.build('PG_S3_Tail'), 'tail_1'))
    # boots and helmet around her
    for s, p, a in ((1, (2.7, 1.2, 0), .7), (-1, (-2.75, .75, 0), -1.0)):
        T = Matrix.Rotation(a, 3, 'Z') @ (Matrix.Rotation(1.35, 3, 'Y') if s < 0 else Matrix.Identity(3)); up = .72 if s < 0 else 0; g = lambda x, y, z: V(p) + V((0, 0, up)) + T @ V((x, y, z)); m = Mesh(); m.loft([(g(0, -.15, z), T @ X * .62 * k, T @ Y * .95 * k) for z, k in ((0, .94), (.04, 1), (.2, 1), (.24, .95))], M['navy'], 16, k=.85); m.loft([(g(0, y, z), T @ X * a_, T @ Y * b_) for y, z, a_, b_ in ((-.15, .22, .58, .9), (-.15, .5, .56, .85), (.05, .8, .5, .62), (.18, 1.05, .5, .52), (.18, 1.35, .53, .55))], M['white'], 16, False); m.lathe(g(0, .18, 1.3), T @ Z, [(-.1, .53), (-.08, .62), (.14, .62), (.16, .5), (-.05, .46)], M['orange'], 16); m.lathe(g(0, .18, 1.3), T @ Z, [(-.02, .02), (-.01, .5)], M['dark'], 12); out.append(put(m.build('PG_S3_Boot' + ('.L' if s > 0 else '.R')), 'foot' + ('.L' if s > 0 else '.R')))
    # the mouse
    b = solid_('PG_S3_Mouse', [('+', el((0, .02, .52), (.30, .26, .36)), 0), ('+', el((0, -.02, 1.08), (.33, .30, .30)), .1), ('+', el((0, -.25, 1.02), (.17, .16, .12)), .08)] + [('+', el((s * .17, -.17, 1.0), (.15, .14, .12)), .05) for s in (-1, 1)] + [('-', el((s * .12, -.33, 1.2), (.12, .10, .125)), .03) for s in (-1, 1)] + [('-', el((0, -.36, .925), (.085, .12, .032)), .02)], 2600, M['furs'], .022, .06); c = coords(b); z = (c[:, 2] - MOUSE.z) / 1.25; k = st(z, .72, .84)[:, 0]; put(b, {'body': 1 - k, 'head': k}); c = (c - np.array(MOUSE, F)) / 1.25
    b.data.materials.append(M['furl']); b.data.materials.append(M['tongue'])
    for f in b.data.polygons: q = (f.center - MOUSE) / 1.25; f.material_index = 2 if (abs(q.x) < .085 and .89 < q.z < .96 and -.36 < q.y < -.27) else 1 if (q.y < -.10 and q.z > .86 and q.z < 1.33 - .6 * abs(abs(q.x) - .12)) or (q.y < -.1 and q.z < .8 and abs(q.x) < .2) else 0
    out.append(b); m = Mesh(); m.ball(SM(0, -.415, 1.085), .05 * s_, M['nose'], 10, 7); out.append(put(m.build('PG_S3_Nose'), 'nose')); m = Mesh(); [m.box(SM(s * .026, -.375, .915), (.024 * s_, .014 * s_, .036 * s_), M['tooth'], .01) for s in (-1, 1)]; [lock(m, [SM(s * .1, -.36, 1.05 - .02 * i), SM(s * .24, -.38, 1.07 - .05 * i), SM(s * .38, -.33, 1.07 - .08 * i)], [.009, .008, .002], M['whisker'], 5, 2) for s in (-1, 1) for i in range(3)]; out.append(put(m.build('PG_S3_Face'), 'head'))
    for s, t in SIDES:
        m = Mesh(); m.ball(SM(s * .12, -.285, 1.2), .112 * s_, M['eye'], 16, 10, (pi / 2, 0, 0)); out.append(put(m.build('PG_S3_Eye' + t), 'eye' + t)); e = SM(s * .12, -.285, 1.2); l = solid_('PG_S3_Lid' + t, [('+', ell(e, .122 * s_), 0), ('-', ell(e, .113 * s_), .004), ('&', lambda P, e=e: F(e.z + .095) - P[2] - (P[1] - F(e.y)) * F(.1), .01)], 220, M['furs'], .012, .03); out.append(put(l, 'lid' + t))
        m = Mesh(); T = Matrix.Rotation(radians(20 * s), 3, 'Y') @ Matrix.Rotation(radians(-14 * s), 3, 'Z'); c0 = SM(s * .27, .03, 1.48); m.ball(c0, tuple(x * s_ for x in (.24, .06, .24)), M['furs'], 18, 10, T); m.ball(c0 + T @ V((0, -.045 * s_, 0)), tuple(x * s_ for x in (.185, .04, .185)), M['ear3'], 16, 8, T); out.append(put(m.build('PG_S3_Ear' + t), 'ear_1' + t))
        m = Mesh(); lock(m, [SM(s * .045, -.3, 1.405), SM(s * .115, -.31, 1.415), SM(s * .2, -.27, 1.365)], [.012, .024, .004], M['brow'], 6, 2); out.append(put(m.build('PG_S3_Brow' + t), 'brow' + t))
        a = SM(s * .24, -.08, .72); e = SM(s * .34, -.28, .62) if s < 0 else SM(s * .36, -.24, .66); w = SM(s * .10, -.42, .74); m = Mesh(); m.tube([a, a.lerp(e, .55)], [.085, .08], M['furs'], 9); u1 = len(m.v); m.tube([a.lerp(e, .5), e, e.lerp(w, .5), w], [.08, .08, .065, .055], M['furs'], 9); u2 = len(m.v); m.ball(w + V((-s * .03, -.03, .02)), (.075, .07, .08), M['paw'], 10, 7); [m.ball(w + V((-s * .07, -.07, .05 - .045 * i)), (.045, .03, .024), M['paw'], 7, 5) for i in range(3)]; i = np.arange(len(m.v)); out.append(put(m.build('PG_S3_Arm' + t), {'arm_1' + t: (i < u1) * 1., 'arm_2' + t: ((i >= u1) & (i < u2)) * 1., 'paw' + t: (i >= u2) * 1.}))
    m = Mesh(); m.ball(SM(0, -.50, .76), (.14, .10, .12), M['bite'], 7, 5, (.3, .4, .2), .8); m.ball(SM(.06, -.56, .82), (.03, .02, .03), M['cheese'], 6, 4); out.append(put(m.build('PG_S3_Crumb'), 'cheese'))
    for o in out: o['texel'] = 1.3 if o.name == 'PG_S3_Seams' else 1.4 if o.name in ('PG_S3_Suit', 'PG_S3_Boot.L', 'PG_S3_Boot.R', 'PG_S3_Tail') else 5
    return out


# ------------------------------------------------------------------ the burst spacesuit
def vest_edges(u):
    """u 0..1 from her right front edge round the back to her left one -> azimuth, lower and upper height."""
    az = -29 - 302 * u; a = abs(((az + 180) % 360) - 180); k = min(1, max(0, (a - 29) / 26)); top = 5.0 + 3.6 * ease3(k) + .9 * max(0, (a - 90) / 90); low = 3.9 - 2.0 * ease3(min(1, (a - 29) / 55)); return az, low, top
def ease3(t): return t * t * (3 - 2 * t)


def vest(M):
    out = []; NU, NV = 84, 12; r = random.Random(12); jag = [r.uniform(-.55, .3) if i % 2 else r.uniform(0, .5) for i in range(NU // 3 + 2)]
    def pt(u, v):
        az, lo, hi = vest_edges(u); i = u * NU / 3; k = i % 1; tear = jag[int(i)] * (1 - k) + jag[int(i) + 1] * k; lo += tear * (1.0 if u < .32 or u > .7 else .45); z = lo + (hi - lo) * v; puff = (abs(sin(pi * u * 16)) * abs(sin(pi * min(v, .999) * 4))) ** .45; e = min(1, min(u, 1 - u) * 30, v * 5 + .2); sag = .12 * sin(u * 57) * (1 - v)
        return ball_at(az, z, .10 + .22 * puff * e + .1 * (1 - e) + sag * .5 + .25 * (1 - v) ** 3)
    def half(name, u0, u1, n):
        m = Mesh(); P = [[pt(u0 + (u1 - u0) * i / n, j / NV) for i in range(n + 1)] for j in range(NV + 1)]; uv = []; at = lambda k, j, i: k * (NV + 1) * (n + 1) + j * (n + 1) + i
        for k in (0, 1):
            for j in range(NV + 1):
                for i in range(n + 1): p = P[j][i]; m.v.append(p - (p - C).normalized() * .12 * k); uv.append((1 - u0 - (u1 - u0) * i / n, j / NV, k))
        for j in range(NV):
            for i in range(n): m.face((at(0, j, i), at(0, j + 1, i), at(0, j + 1, i + 1), at(0, j, i + 1)), M['suit']); m.face((at(1, j, i), at(1, j, i + 1), at(1, j + 1, i + 1), at(1, j + 1, i)), M['lining'])
        rim = [(0, i) for i in range(n + 1)] + [(j, n) for j in range(1, NV + 1)] + [(NV, i) for i in range(n - 1, -1, -1)] + [(j, 0) for j in range(NV - 1, 0, -1)]
        for a, b in zip(rim, rim[1:] + rim[:1]): m.face((at(0, *a), at(0, *b), at(1, *b), at(1, *a)), M['lining'])
        v = (m.v[m.f[0][1]] - m.v[m.f[0][0]]).cross(m.v[m.f[0][2]] - m.v[m.f[0][0]])
        if v.dot(m.v[m.f[0][0]] - C) < 0: m.f = [q[::-1] for q in m.f]
        o = m.build(name); cloth_uv(o, uv); return put(o, 'squash')
    out.append(half('PG_S01_VestR', 0, .5, NU // 2)); out.append(half('PG_S012_VestL', .5, 1, NU // 2))
    # what's left of her right half when it has torn: a rag that hangs from the back seam
    o = half('PG_S2_VestRag', .36, .5, 12); c = o.data; q = np.empty(len(c.vertices) * 3, F); c.vertices.foreach_get('co', q); q = q.reshape(-1, 3); uu = np.arctan2(-q[:, 0], q[:, 1]); q[:, 2] -= 1.4 * np.clip(uu / .8, 0, 1) ** 2 * 1.0; w = q - np.array(C, F); w *= ((R + .2) / np.linalg.norm(w, axis=1, keepdims=True)).clip(1, None); c.vertices.foreach_set('co', (w + np.array(C, F)).ravel()); c.update(); out.append(o)
    # neck ring in three pieces, zip teeth, straps
    for tag, a, b in (('S01', 0.0, .46), ('S012', .54, 1.0)):
        m = Mesh(); q = [pt(a + (b - a) * i / 26, 1) for i in range(27)]; q = [p + (p - C).normalized() * .12 for p in q]; m.tube(q, .2, M['gold'], 8); [m.bolt(q[i] + (q[i] - C).normalized() * .16, q[i] - C, .13, M['navy']) for i in range(2, 26, 4)]; m.ball(q[0], .27, M['navy'], 9, 6); m.ball(q[-1], .27, M['navy'], 9, 6)
        u = a if a == 0 else b
        for j in range(1, 13): p = pt(u, j / 13); n = (p - C).normalized(); m.box(p + n * .06, (.17, .07, .09), M['gold'], .03, Matrix((n.cross(Z).normalized(), n, n.cross(n.cross(Z)).normalized())).transposed())
        s = -1 if a == 0 else 1; q = [ball_at(s * z_, h, .42) for z_, h in ((168, 9.6), (140, 9.3), (112, 8.6), (88, 7.4), (72, 6.0), (66, 4.6), (70, 3.2))]; q = [V(p) for p in curve(q, 3)]; m.loft([(p, (q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)]).normalized().cross((p - C).normalized()) * .3, (p - C).normalized() * .07) for i, p in enumerate(q)], M['navy'], 8, k=.5)
        p = q[13]; n = (p - C).normalized(); d = (q[14] - q[12]).normalized(); m.box(p + n * .1, (.42, .1, .3), M['gold'], .06, Matrix((d.cross(n), n, d)).transposed()); m.box(p + n * .16, (.22, .1, .13), M['navy'], .04, Matrix((d.cross(n), n, d)).transposed()); out.append(put(m.build('PG_%s_Trim%s' % (tag, '.R' if s < 0 else '.L')), 'squash'))
    out += pack(M); return out


def pack(M):
    """Life support for a mouse of normal size."""
    o = solid_('PG_S012_Pack', [('+', rbox((0, 8.0, 8.35), (1.75, 1.05, 1.75), .4), 0), ('+', rbox((0, 8.75, 9.0), (1.15, .55, .95), .25), .1), ('+', rbox((0, 8.6, 7.25), (1.25, .5, .4), .18), .06)], 900, M['white'], .07); m = Mesh()
    for s in (-1, 1):
        m.lathe((s * 2.05, 8.2, 8.3), Z, [(-1.75, .02), (-1.7, .42), (-1.45, .6), (1.3, .6), (1.6, .42), (1.65, .2), (1.95, .2), (2.0, .02)], M['teal'], 14); m.lathe((s * 2.05, 8.2, 8.3), Z, [(1.55, .3), (1.55, .36), (1.8, .36), (1.82, .28)], M['gold'], 10)
        for z in (-1.05, .85): m.lathe((s * 2.05, 8.2, 8.3 + z), Z, [(-.12, .61), (-.1, .68), (.1, .68), (.12, .61)], M['navy'], 14)
    m.lathe((0, 9.2, 8.95), Y, [(-.1, .88), (.12, .9), (.2, .8), (.16, .72)], M['gold'], 20, False); m.lathe((0, 9.2, 8.95), Y, [(-.1, .76), (.12, .76)], M['gauge'], 20)
    for i, k in enumerate(('orange', 'teal', 'gold')): m.lathe((-.7 + .7 * i, 9.02, 7.25), Y, [(0, .2), (.18, .2), (.22, .13)], M[k], 10)
    m.box((0, 8.0, 10.2), (1.3, .55, .14), M['orange'], .06); q = curve([(1.1, 8.6, 6.8), (1.9, 9.1, 5.6), (3.1, 8.4, 4.6), (3.7, 7.9, 3.3), (3.2, 8.4, 2.4)], 4); m.tube(q, [.2 + .03 * (i % 2) for i in range(len(q))], M['orange'], 8); m.lathe(q[-1], V(q[-1]) - V(q[-2]), [(-.1, .27), (.25, .27), (.28, .18), (.05, .16)], M['steel'], 9)
    m.tube([(-1.3, 8.1, 10.0), (-1.4, 8.2, 11.4), (-1.55, 8.4, 12.6)], .05, M['steel'], 5); m.ball((-1.57, 8.42, 12.7), .18, M['orange'], 9, 6); return [put(join('PG_S012_Pack', [o, m.build('b')]), 'pack')]


def extras(M, on):
    out = []; H = V(BONES['helmet'][0]); A = ear_frame(1) @ Matrix.Rotation(radians(14), 3, 'Y') @ Matrix.Rotation(radians(8), 3, 'X'); g = lambda x, y, z: H + A @ V((x, y, z))
    o = solid_('PG_S012_Helmet', [('+', ell(g(0, 0, .75), (1.42, 1.42, 1.3), A), 0), ('-', ell(g(0, 0, .55), (1.22, 1.22, 1.15), A), .03), ('&', lambda P: -((P[0] - F(H.x)) * F(A[0][2]) + (P[1] - F(H.y)) * F(A[1][2]) + (P[2] - F(H.z)) * F(A[2][2])) - F(.05), .04)], 900, M['white'], .055); m = Mesh()
    v = solid_('v', [('+', ell(g(0, -.28, .8), (1.12, 1.28, .82), A), 0)], 380, M['visor'], .06); q = [g(cos(a) * 1.13, -.28 - 1.02 + .55 * (cos(a) ** 2) * 1.2, .8 + sin(a) * .74) for a in np.linspace(0, tau, 21)[:-1]]; m.tube(q, .11, M['navy'], 6, closed=True); m.lathe(g(0, 0, -.02), A.col[2], [(-.14, 1.3), (-.1, 1.5), (.12, 1.5), (.18, 1.38), (.1, 1.24), (-.1, 1.2)], M['gold'], 22, closed=True)
    m.tube([g(0, sin(a) * 1.44, .75 + cos(a) * 1.33) for a in np.linspace(-.35, 1.7, 9)], (.24, .05), M['orange'], 6, axis=A.col[0]); [m.lathe(g(s * 1.36, 0, .75), A.col[0] * s, [(-.1, .4), (.14, .4), (.2, .28)], M['orange'], 12) for s in (-1, 1)]; m.tube([g(1.5, .1, 1.0), g(1.75, .15, 1.9), g(1.7, .2, 2.5)], .045, M['steel'], 5); m.ball(g(1.7, .2, 2.58), .15, M['orange'], 8, 5)
    out.append(put(join('PG_S012_Helmet', [o, v, m.build('b')]), 'helmet'))
    # badge: straight, later hanging by one thread
    def badge(tag, T):
        p = V(BONES['badge'][0]) - (ball_at(56, 7.75) - C).normalized() * .05; n = (ball_at(56, 7.75) - C).normalized(); m = Mesh(); m.lathe(p, n, [(-.06, .02), (-.06, .9), (.0, 1.0), (.08, .97), (.12, .85), (.13, .02)], M['badge'], 26); m.lathe(p, n, [(-.02, .98), (.04, 1.06), (.12, 1.04), (.14, .95), (.06, .92)], M['gold'], 26, closed=True); o = m.build('PG_%s_Badge' % tag)
        return put(o, 'badge')
    out.append(badge('S0', None))
    # her flag, on the top of the world
    P0 = V((-.15, 1.5, 13.2)); d = V((-.1, .03, 1)).normalized(); m = Mesh(); m.tube([P0, P0 + d * 3.7], .085, M['steel'], 7); m.ball(P0 + d * 3.75, .2, M['gold'], 10, 6); a = m.build('a'); m = Mesh(); uv = []; NX, NZ = 9, 4
    for k in (0, 1):
        for j in range(NZ + 1):
            for i in range(NX + 1): u, v_ = i / NX, j / NZ; m.v.append(P0 + d * (2.15 + 1.5 * v_) + V((1, -.08, 0)) * (2.35 * u + .08) + V((0, 1, 0)) * (.2 * sin(u * 6.5 + v_) * u ** .5 + .05 * k) + V((0, 0, -.18 * u * u))); uv.append((1 - u if k else u, v_))
    at = lambda k, j, i: k * (NZ + 1) * (NX + 1) + j * (NX + 1) + i
    for j in range(NZ):
        for i in range(NX): m.face((at(0, j, i), at(0, j, i + 1), at(0, j + 1, i + 1), at(0, j + 1, i)), M['flag']); m.face((at(1, j, i), at(1, j + 1, i), at(1, j + 1, i + 1), at(1, j, i + 1)), M['flag'])
    v = (m.v[m.f[0][1]] - m.v[m.f[0][0]]).cross(m.v[m.f[0][2]] - m.v[m.f[0][0]])
    if v.y > 0: m.f = [q[::-1] for q in m.f]
    b = m.build('b'); [cloth_uv(b, uv)]; cloth_uv(a, [(0, 0)] * len(a.data.vertices)); out.append(put(join('PG_S012_Flag', [a, b]), 'crown'))
    out += wheels(M); return out


def wheels(M):
    """The cheese wheel: one bite, half gone, only the rind."""
    out = []; Rw, H = 2.05, .5; r = random.Random(9)
    def bites(cs): return [('-', cyl(WHEEL + V((x, 0, z)), 1, k, 2, .02), .05) for x, z, k in cs]
    holes = [('-', ell(WHEEL + V((x, -.5 * f, z)), (k, .2, k)), .05) for x, z, k, f in ((.9, .8, .2, 1), (-.4, -1.2, .16, 1), (1.2, -.5, .14, 1), (-1.2, .3, .17, 1))]
    def rind(name, cut): return solid_(name, [('+', cyl(WHEEL, 1, Rw, H, .16), 0), ('-', cyl(WHEEL, 1, Rw - .1, 2, .02), .02)] + bites(cut), 420, M['rind'], .045)
    one = [(1.05, 1.6, .6), (.4, 1.95, .55), (1.65, 1.1, .45)]; half = one + [(-.4, 1.5, .7), (.65, .8, .75), (.0, .4, .55), (-1.05, 1.85, .7), (1.8, .5, .5), (1.2, .2, .45), (-.8, .8, .55)]
    for tag, cut, n in (('S0', one, 900), ('S1', half, 800)):
        o = solid_('c', [('+', cyl(WHEEL, 1, Rw - .06, H - .03, .1), 0)] + bites(cut), n, M['cheese'], .045); q = rind('r', cut); L = [o, q]
        m = Mesh(); keep = (0, -.0); m.lathe(WHEEL + V((0, -H + .02, -.35)), -Y, [(0, 1.1), (.05, 1.1), (.07, 1.02)], M['rind'], 22) if tag == 'S0' else None
        if tag == 'S0': L.append(m.build('l'))
        out.append(put(join('PG_%s_Cheese' % tag, L), 'cheese'))
    m = Mesh(); o = solid_('PG_S2_Cheese', [('+', cyl(WHEEL, 1, Rw, H, .16), 0), ('-', cyl(WHEEL, 1, Rw - .16, 2, .02), .02)] + bites([(0.2, 2.2, 1.3), (-1.5, 1.4, .4)]), 700, M['rind'], .045); q = solid_('c', [('+', cyl(WHEEL, 1, Rw - .1, H - .06, .05), 0), ('-', cyl(WHEEL, 1, Rw - .3, 2, .02), .02)] + bites([(0.2, 2.2, 1.4), (-1.5, 1.4, .5)]) + bites([(cos(a) * 1.69, sin(a) * 1.69, .16) for a in np.linspace(3.4, 6.1, 7)]), 500, M['cheese'], .045); out.append(put(join('PG_S2_Cheese', [o, q]), 'cheese')); return out


def make():
    reset(); bones(); M = paints(); t0 = time.time(); obs = [ball(M)]; from mathutils.bvhtree import BVHTree; me = obs[0].data; tree = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    def on(p, n, lift=0, far=8):
        n = V(n).normalized(); h = tree.ray_cast(V(p) + n * far, -n); return h[0] + n * lift if h[0] else None
    obs += features(M, on) + tufts(M, on) + ears(M) + limbs(M) + vest(M) + extras(M, on)
    if 'damage' in globals(): obs += damage(M, on)
    for o in obs: assert o.vertex_groups, o.name; bad = {g.name for g in o.vertex_groups} - set(BONES); assert not bad, (o.name, bad)
    for s in '0123': print('STEP', s, sum(tri_count(o) for o in obs if s in o.name.split('_')[1]))
    print({o.name[3:]: tri_count(o) for o in obs}); print('MADE', round(time.time() - t0, 1), 's'); return M, obs
