"""Cuckoo Klaus. Forward is -Y, metres, +X is his left. He stands on the ground, the case starts at 4.2."""
from base import *
DZ = 8.85                      # middle of the clock face
DC = V((0, -2.55, DZ))         # and its front
TURN = V((0, -3.13, DZ))       # where the two hands turn
DOOR = V((0, -2.15, 12.2))     # the small door
HEART = V((0, -.95, 3.32))
SWING = V((0, -.95, 6.9))
STAGE = V((0, -.95, 4.72))
EYE = lambda s: V((s * .63, -2.4, DZ + .5))
HIP = lambda s: V((s * 2.42, .1, 4.75)); KNEE = lambda s: V((s * 2.5, -.05, 3.2)); ANKLE = lambda s: V((s * 2.7, .12, 1.4))
CHAIN = lambda s: V((s * 3.46, -.5, 9.75))
BIRD = V((0, -1.15, 11.62)); GLOVE = V((0, -1.34, 12.2))
ARM0, REACH = -1.2, 17.0       # the arm starts here, and is this long when it's out
CELLS = 8
SIDE = ((1, '.L'), (-1, '.R'))
BONES = {}


def roofz(x): return 10.15 + 4.35 * (1 - min(1., abs(x) / 4.1)) ** 1.35


def bones():
    def b(n, p, q, par): BONES[n] = (tuple(V(p)), tuple(V(q)), par)
    b('root', (0, 0, 0), (0, 0, 1), None); b('case', (0, 0, 4.6), (0, 0, 6.6), 'root'); b('roof', (0, 1.9, 11.0), (0, 1.9, 13), 'case')
    for s, t in SIDE: e = EYE(s); b('eye' + t, e, e - Y * .6, 'case'); b('lid' + t, e, e + V((0, -.5, .4)), 'case'); b('brow' + t, (s * .6, -2.9, DZ + 1.1), (s * 1.1, -2.9, DZ + 1.1), 'case')
    b('jaw', (0, -2.35, DZ - .75), (0, -2.7, DZ - 1.1), 'case'); b('door_small', (-.68, -2.2, 12.2), (-.68, -2.2, 12.9), 'case')
    for i in range(4): y = ARM0 - .22 * i; b('arm_%d' % (i + 1), (0, y, 12.1), (0, y - .2, 12.1), 'case')
    b('glove', GLOVE, GLOVE - Y * .5, 'case'); b('cuckoo', BIRD, BIRD + Z * .5, 'case'); b('cuckoo_head', BIRD + Z * .72, BIRD + Z * 1.2, 'cuckoo')
    for s, t in SIDE: b('wing' + t, BIRD + V((s * .3, 0, .62)), BIRD + V((s * .6, 0, .62)), 'cuckoo')
    for s, t in SIDE: b('door_big' + t, (s * 1.24, -2.2, 5.6), (s * 1.24, -2.2, 6.4), 'case')
    b('stage', STAGE, STAGE + Z * .6, 'case')
    for s, t in SIDE: c = CHAIN(s); b('chain_1' + t, c, c - Z * 1.2, 'case'); b('chain_2' + t, c - Z * 1.2, c - Z * 2.4, 'chain_1' + t); b('cone' + t, c - Z * 2.4, c - Z * 4.4, 'chain_2' + t)
    for s, t in SIDE: b('thigh' + t, HIP(s), KNEE(s), 'case'); b('calf' + t, KNEE(s), ANKLE(s), 'thigh' + t); b('boot' + t, ANKLE(s), ANKLE(s) + V((0, -1.2, -.5)), 'calf' + t)
    b('pendulum', SWING, HEART, 'case')
    b('spring_1', (-2.05, -2.2, 7.05), (-2.05, -2.8, 7.05), 'case'); b('spring_2', (-1.35, -.9, 12.6), (-1.5, -.9, 13.4), 'roof'); b('spring_3', (2.75, .9, 6.3), (3.4, .9, 6.3), 'case')
    b('chimney', (1.95, .9, 12.0), (1.95, .9, 14), 'roof'); b('key', (0, 2.1, 8.0), (0, 2.9, 8.0), 'case'); b('door_back', (-.62, 2.15, 12.1), (-.62, 2.15, 12.8), 'case'); b('snow', (0, -2.0, 4.8), (0, -2, 5.8), 'case')


def paints():
    p = {}
    def a(k, *q, **w): p[k] = Paint('CK ' + k, *q, **w); return p[k]
    for k, i in (('woodv', 'wood_v'), ('woodh', 'wood_h'), ('pinev', 'pine_v'), ('pineh', 'pine_h')): a(k, 'ffffff', .55, wear=.45, wear_col='c98a52' if 'wood' in k else 'ffe0a8', grain=.6, ao=.85, image=i, image_scale=2.6, attr=True, bump=.1)
    a('cream', 'fff0cf', .45, wear=.3, wear_col='c9a064', grain=.45, ao=.8); a('gold', 'ffb01e', .27, .45, wear=.4, wear_col='fff0b0', grain=.5, ao=.8); a('brass', 'dd9a2c', .3, .6, wear=.5, wear_col='ffe39a', grain=.6, ao=.7)
    a('navy', '13294a', .42, wear=.5, wear_col='5f7fa6', grain=.5, ao=.7); a('red', 'd8362c', .45, wear=.4, wear_col='ff9a6a', grain=.7, ao=.8); a('red2', 'b3261f', .5, wear=.4, wear_col='f07a50', grain=.8, ao=.8)
    a('green', '3f8f4f', .5, wear=.5, wear_col='9fd06a', grain=.9, ao=.85); a('green2', '2b6f41', .5, wear=.4, wear_col='7fbf5a', grain=.8, ao=.8)
    a('white', 'fffaf0', .5, wear=0, grain=.3, ao=.75); a('yolk', 'ffb41c', .6, wear=0, grain=.5, ao=.7)
    a('snow', 'f3f9ff', .6, wear=0, grain=.25, ao=.0); p['snow'].color = snowy(p['snow']); a('ice', 'a6dff5', .08, wear=.3, wear_col='ffffff', grain=.6, ao=.3)
    a('dark', '2a1220', .8, wear=0, grain=.3, ao=.6); a('mouth', '58142a', .5, wear=0, grain=.2, ao=.5); a('tongue', 'e8505a', .4, wear=0, grain=.3); a('tooth', 'fff3d8', .25, wear=0, grain=.3, ao=.5)
    a('glass', 'ffd06a', .15, wear=0, grain=.7, ao=.8)
    d = a('dial', 'fffaf0', .32, wear=.12, wear_col='e0c090', grain=.16, ao=.75); d.decal('dial', projector('dial', DC, X, Z, 4.2, 4.2, 1.4), .6)
    e = a('eye', 'fffaf0', .14, wear=0, grain=.05, ao=.35)
    for s in (-1, 1): e.decal('iris', projector('ir%d' % s, EYE(s) + V((s * -.03, -.5, -.02)), X, Z, .66, .66, 1), .2)
    a('lid', 'a4552a', .45, wear=.4, wear_col='e09a5a', grain=.8, ao=.6)
    a('pink', 'ff3d8b', .22, wear=.2, wear_col='ff9cc8', grain=.35, ao=.5)
    a('sockr', 'd8362c', .85, wear=.1, grain=.6, ao=.8, bump=.35, bump_scale=9); a('sockw', 'fff6e6', .85, wear=0, grain=.4, ao=.8, bump=.35, bump_scale=9)
    a('boot', 'ffc21f', .26, wear=.35, wear_col='fff0b0', grain=.45, ao=.8); a('boot2', 'f49a12', .3, wear=.3, wear_col='ffd98a', grain=.5, ao=.8); a('rubber', '1b2230', .75, wear=.5, wear_col='56657c', grain=.5, ao=.8)
    a('leather', '9a5f2e', .7, wear=.6, wear_col='d9a066', grain=.9, ao=.8, bump=.15)
    b = a('teal', 'ffffff', .5, wear=0, grain=.4, ao=.75, attr=True); a('beak', 'ff8a1e', .35, wear=.2, grain=.4, ao=.6); a('glove', 'd8261f', .28, wear=.25, wear_col='ff8a6a', grain=.4, ao=.8).decal('ding', projector('ding', GLOVE + V((-.03, -.4, .1)), X, Z, .74, .32, .8), .15)
    q = a('beye', 'fffaf0', .14, wear=0, grain=.05, ao=.3)
    for s in (-1, 1): q.decal('iris', projector('bi%d' % s, BIRD + V((s * .125, -.42, .94)), X, Z, .17, .17, .6), .2)
    a('brick', 'c8553a', .75, wear=.4, wear_col='f0a080', grain=1, ao=.8); a('plaster', 'f7c79c', .7, wear=.2, grain=.4)
    a('scale', '9a6234', .6, wear=.7, wear_col='e0aa6a', grain=.9, ao=.9)
    a('hotel', 'fff0cf', .45, wear=.25, wear_col='c9a064', grain=.4, ao=.7).decal('hotel', projector('hotel', (0, -2.6, 4.415), X, Z, 4.7, .436, 1), .4)
    for k, w, c, sz in (('tick', X, V((60, -40, 0)), (1.0, .46)), ('tock', X, V((64, -40, 0)), (1.0, .46)), ('lobby', -X, V((0, 2.3, 6.1)), (2.3, 1.2)), ('exit', -X, V((0, 2.3, 13.15)), (.86, .336)), ('early', X, V((68, -40, 0)), (1.25, .536))): a('s_' + k, 'fff0cf', .5, wear=.15, grain=.3, ao=.4).decal(k, projector(k, c, w, Z, *sz, 1), .3)
    return {k: v.finish() for k, v in p.items()}


def snowy(p):
    """Blue in the hollows, white on top."""
    s = p.n('ShaderNodeSeparateXYZ'); p.L(p.nrm, s.inputs[0]); m = p.n('ShaderNodeMapRange'); m.inputs[1].default_value = -.5; m.inputs[2].default_value = .55; p.L(s.outputs[2], m.inputs[0]); return p.mix(m.outputs[0], rgb('8fc4ea'), p.color)


# ------------------------------------------------------------------ small pieces that stand in many places
def leaf(M, L=.95, W=.27, n=7):
    """Carved leaf with a wavy edge, standing on z = 0, showing its face to -y."""
    m = Mesh(); t_ = np.linspace(0, 1, n); g = []
    for i, t in enumerate(t_):
        w = W * sin(pi * min(1, t * .93 + .07) ** .75) * (1.12 if i % 2 else .86) + .012; y = -.18 * sin(pi * t * .9); z = L * t
        g.append([(-w, y + .02, z + .05), (-w * .5, y - .075, z), (0, y - .02, z - .02), (w * .5, y - .075, z), (w, y + .02, z + .05)])
    k = 0; m.v = [V(p) for r in g for p in r] + [V((0, .07, z)) for z in (0, L * .5, L)]; q = lambda i, j: i * 5 + j; e = n * 5
    for i in range(n - 1):
        for j in range(4): m.face((q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)), M['green'] if j in (0, 3) else M['green'])
    h = (n - 1) // 2
    for i in range(n - 1): a, b = e + (0 if i < h else 1), e + (1 if i < h else 2); m.face((q(i + 1, 0), a if i >= h else b, q(i, 0)), M['green2']); m.face((q(i, 4), a if i >= h else b, q(i + 1, 4)), M['green2'])
    m.face((q(h, 0), e + 1, e), M['green2']) if 0 else None; m.face((q(0, 0), e + 1, e), M['green2']); m.face((e, e + 1, q(0, 4)), M['green2']); m.face((q(n - 1, 0), e + 2, e + 1), M['green2']); m.face((e + 1, e + 2, q(n - 1, 4)), M['green2']); return m


def flower(M):
    """An edelweiss, .5 across, facing -y. Nobody sees its back, so it has none."""
    m = Mesh()
    for k, (n, r, w, y) in enumerate(((7, .255, .088, 0), (6, .165, .072, -.05))):
        for i in range(n):
            e = tau * (i + .5 * k) / n; d = V((sin(e), 0, cos(e))); u = V((cos(e), 0, -sin(e))); a = len(m.v)
            m.v += [d * .02 + Y * y, d * r * .6 - u * w + Y * (y - .01), d * r * .55 + Y * (y - .065), d * r * .6 + u * w + Y * (y - .01), d * r + Y * (y - .03)]
            for q in ((0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3)): q = [a + z for z in q]; m.face(q if (m.v[q[1]] - m.v[q[0]]).cross(m.v[q[2]] - m.v[q[0]]).y < 0 else q[::-1], M['white'])
    for i in range(5): e = tau * i / 5; m.ball((sin(e) * .05, -.09, cos(e) * .05), .042, M['yolk'], 4, 3)
    return m


def tile(M, mt):
    """Roof shingle with a round end, lying in the plane y (across) and -z (down the slope), facing +x. Hangs from its top."""
    m = Mesh(); w, l = .33, .82; pts = [(-w, 0), (-w, -l + .24), (-w * .72, -l + .07), (0, -l), (w * .72, -l + .07), (w, -l + .24), (w, 0)]; k = len(m.v); th = .1
    m.v += [V((th, y, z)) for y, z in pts] + [V((0, y * 1.03, z * 1.02)) for y, z in pts]; n = len(pts); m.face(range(n), mt)
    for i in range(n): j = (i + 1) % n; m.face((i, n + i, n + j, j), mt, True)
    a = (m.v[1] - m.v[0]).cross(m.v[2] - m.v[0])
    if a.x < 0: m.f = [q[::-1] for q in m.f]
    return m


def heart2(u, v, s=1.):
    """Signed distance to a heart about as wide as 2 s, its middle at 0."""
    return poly2(u, v, HEARTLINE * s, 0)
HEARTLINE = np.array([(1.0 * sin(t) ** 3, (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) / 15.5 + .12) for t in np.linspace(0, tau, 41)[:-1]])


def heart_plate(m, c, s, mt, th=.05, n=20, y0=0):
    P = [HEARTLINE[i] for i in range(0, 40, 40 // n)]; extrude(m, [(c[0] + p[0] * s, c[2] + p[1] * s) for p in P], c[1] - th, c[1], mt, r=th * .4)


def strokes(n):
    """A Roman number as strokes: (x, lean of the top, width)"""
    W = {'I': .15, 'V': .34, 'X': .34}; gap = .05; t = sum(W[c] for c in n) + gap * (len(n) - 1); x = -t / 2; out = []
    for c in n:
        w = W[c]; m = x + w / 2; x += w + gap
        if c == 'I': out.append((m, 0, .115))
        elif c == 'V': out += [(m - .075, -.075, .115), (m + .075, .075, .075)]
        else: out += [(m, -.1, .115), (m, .1, .075)]
    return out, t


def numeral(m, n, mt, h=.235, th=.075, y=0.):
    q, w = strokes(n)
    for x, lean, b in q:
        pts = [(x - lean - b / 2, -h), (x - lean + b / 2, -h), (x + lean + b / 2, h), (x + lean - b / 2, h)]; extrude(m, pts, y - th, y, mt, r=.018)
    for z in (-h, h): m.box((0, y - th * .5, z), (w / 2 + .025, th * .58, .034), mt, .012)
NUM = ('XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')
def hour(i): e = tau * i / 12; return V((sin(e) * 1.67, DC.y, DZ + cos(e) * 1.67))


# ------------------------------------------------------------------ the case
def case(M):
    rnd = random.Random(4); sh = lambda: rnd.uniform(.82, 1.14); m = Bits(); W, H = M['woodv'], M['woodh']
    gable = lambda x: roofz(x) - .34
    # front: standing boards, with holes for the doors and the face
    n = 11; w = 5.36 / n
    for i in range(n):
        x0 = -2.68 + w * i; c = x0 + w / 2; top = min(gable(x0), gable(x0 + w)) + .12; cuts = [(DZ - (1.9 ** 2 - min(abs(x0), abs(x0 + w)) ** 2) ** .5, DZ + (1.9 ** 2 - min(abs(x0), abs(x0 + w)) ** 2) ** .5)] if min(abs(x0), abs(x0 + w)) < 1.8 else []
        if abs(c) < 1.2: cuts = [(4.4, 6.46)] + cuts
        if abs(c) < .6: cuts += [(11.45, 12.98)]
        z = 4.55; v = sh()
        for a, b in cuts + [(top, 99)]:
            if a - z > .15:
                if b == 99: k = len(m.v); y = rnd.uniform(-.02, .02); extrude(m, [(x0 + .012, z), (x0 + w - .012, z), (x0 + w - .012, gable(x0 + w) + .1), (x0 + .012, gable(x0) + .1)], -2.17 + y, -1.97 + y, W, r=.035); m.shade(k, v)
                else: m.plank((c, -2.07 + rnd.uniform(-.02, .02), (z + a) / 2), (w / 2 - .012, .1, (a - z) / 2), W, .035, None, v)
            z = b
    # back: the same, with the emergency exit
    for i in range(9):
        w = 5.36 / 9; x0 = -2.68 + w * i; c = x0 + w / 2; top = min(gable(x0), gable(x0 + w)) + .12; z = 4.55; v = sh()
        for a, b in ([(11.4, 12.85)] if abs(c) < .6 else []) + [(top, 99)]:
            if a - z > .1: k = len(m.v); t = [(x0 + w - .015, gable(x0 + w) + .1), (x0 + .015, gable(x0) + .1)] if b == 99 else [(x0 + w - .015, a), (x0 + .015, a)]; extrude(m, [(x0 + .015, z), (x0 + w - .015, z)] + t, 1.97, 2.17 + rnd.uniform(-.02, .02), W); m.shade(k, v)
            z = b
    # sides: lying boards that overlap like on a chalet
    for s in (-1, 1):
        for i in range(10): z = 4.86 + .6 * i; m.plank((s * 2.66, 0, z), (.11, 2.0, .315), H, .04, R3(0, s * 5, 0), sh())
    m.plank((0, 0, 4.52), (2.7, 2.05, .1), H, .03, None, .7)
    # dark inside, so nobody looks through him
    for y, f in ((-.1, -1), (.5, 1)): extrude(m, [(-2.6, 4.6), (2.6, 4.6)] + [(x, gable(x)) for x in (2.6, 1.8, 1.1, .5, 0, -.5, -1.1, -1.8, -2.6)], y - .02, y + .02, M['dark'])
    for c, h in (((0, -1.1, 6.5), (1.35, .95, .03)), ((0, -1.1, 11.42), (.8, .95, .03)), ((0, 1.3, 11.35), (.8, .8, .03)), ((1.3, -1.1, 5.5), (.03, .95, .95)), ((-1.3, -1.1, 5.5), (.03, .95, .95)), ((.75, -1.1, 12.2), (.03, .95, .8)), ((-.75, -1.1, 12.2), (.03, .95, .8)), ((.75, 1.3, 12.1), (.03, .8, .8)), ((-.75, 1.3, 12.1), (.03, .8, .8))): m.box(c, h, M['dark'], .01)
    add('Case', m, near=.72, texel=.95, lod=(.75, .3))
    # ledge around the bottom with the name of the hotel, cream and gold
    m = Mesh(); C, G = M['cream'], M['gold']; m.box((0, -2.36, 4.42), (3.02, .24, .2), M['hotel'], .05); m.box((0, 2.36, 4.42), (3.02, .24, .2), C, .05)
    for s in (-1, 1): m.box((s * 2.8, 0, 4.42), (.24, 2.2, .2), C, .05)
    for y in (-2.4, 2.4): m.box((0, y, 4.655), (3.1, .28, .05), G, .025)
    for s in (-1, 1): m.box((s * 2.86, 0, 4.655), (.26, 2.2, .05), G, .025); [m.bolt((s * 2.72, y * 2.6, 4.42), (0, y, 0), .09, M['gold']) for y in (-1, 1)]
    add('Ledge', m, texel=1.25, lod=(.6, .3))
    # corner posts, turned on a lathe
    m = Mesh(); C, G = M['cream'], M['gold']
    for prof, mt in (([(0, .3), (.12, .3), (.2, .2)], G), ([(.2, .19), (.5, .235), (1.3, .25), (1.9, .2), (2.1, .165)], C), ([(2.1, .17), (2.16, .26), (2.32, .26), (2.38, .17)], G), ([(2.38, .165), (2.62, .23), (2.86, .165)], C), ([(2.86, .17), (2.92, .26), (3.08, .26), (3.14, .17)], G), ([(3.14, .165), (3.4, .2), (4.2, .25), (5.2, .235), (5.5, .19)], C), ([(5.5, .2), (5.6, .3), (5.85, .3)], G)): m.lathe((0, 0, 0), Z, prof, mt, 10, cap=mt is G)
    add('Post', m, near=.85, at=[(T((sx * 2.74, sy * 2.2, 4.7)), 'case', '012') for sx in (-1, 1) for sy in (-1, 1)], lod=(.5, .16))


def carving(M):
    """Leaves and edelweiss around his face, up into the gable and on the sides."""
    L, K = [], []; rnd = random.Random(12)
    def put(x, z, deg, s=1., y=-2.3, tip=8): L.append((T((x, y - rnd.uniform(0, .05), z), R3(0, deg, 0) @ R3(-tip + rnd.uniform(-4, 4), 0, rnd.uniform(-8, 8)), s), 'case', '012'))
    for s in (-1, 1):
        for z, d in ((6.75, 62), (6.75, 100), (6.72, 25), (6.78, 135), (6.8, -5)): put(s * 1.95, z, s * d, .92)      # below the face
        for z, x, d in ((10.55, 1.95, 60), (10.6, 1.95, 98), (10.7, 1.85, 28), (10.55, 1.95, 135), (10.75, 1.7, -8)): put(s * x, z, s * d, .92)
        for x, z, d, q in ((1.55, 12.05, -20, .8), (1.3, 12.3, 5, .7), (1.7, 11.75, -48, .8)): put(s * x, z - .1, s * d, q)
        for x, z, d, q in ((.2, 13.25, 62, .85), (.15, 13.35, 25, .8)): put(s * x, z, s * d, q, -2.35)
        K += [(T((s * 1.98, -2.5, 6.78), None, 1.35), 'case', '012'), (T((s * 1.98, -2.5, 10.62), None, 1.35), 'case', '012'), (T((s * 2.42, -2.42, 7.12), None, .85), 'case', '012'), (T((s * 2.4, -2.42, 10.2), None, .85), 'case', '012'), (T((s * 1.42, -2.35, 12.1), None, .95), 'case', '012')]
    K.append((T((0, -2.55, 13.35), None, 1.5), 'case', '012')); put(0, 13.4, 0, .7, -2.35)
    L = [(m, b, '01' if m.translation.z > 13 else s) for m, b, s in L]      # these would poke through the crooked roof
    add('Leaf', leaf(M), at=L, lod=(.45, .2), texel=1.2); add('Flower', flower(M), at=K, lod=(.35, .1), texel=1.2)


def windows(M):
    """One on each side: warm light, shutters with golden hearts and a box of geraniums."""
    m = Mesh(); C = M['cream']; x = 0      # built facing -y, then turned
    m.box((0, .04, 0), (.62, .03, .72), M['glass'], .01); m.box((0, -.03, 0), (.045, .04, .72), C, .015); m.box((0, -.03, .1), (.62, .04, .045), C, .015)
    for s in (-1, 1): m.box((s * .66, -.05, 0), (.075, .1, .82), C, .03); m.box((0, -.05, s * .78), (.74, .1, .075), C, .03)
    for s in (-1, 1): c = s * 1.12; m.box((c, -.03, 0), (.33, .05, .8), M['green'], .03); [m.box((c, -.075, z), (.27, .03, .055), M['green2'], .02) for z in (-.58, -.38, .58)]; heart_plate(m, (c, -.075, .12), .2, M['gold'], .05, 10)
    m.box((0, -.3, -.98), (.98, .22, .16), M['pineh'], .04); m.box((0, -.53, -.98), (.9, .02, .05), M['gold'], .01); rnd = random.Random(2)
    for i in range(9): m.ball((-.85 + .212 * i, -.3 + rnd.uniform(-.12, .06), -.72 + rnd.uniform(-.03, .1)), rnd.uniform(.14, .18), M['red' if i % 3 else 'white'], 6, 4)
    for i in range(6): m.ball((-.8 + .32 * i, -.36, -.82), (.2, .16, .09), M['green2'], 6, 4)
    o = m.build('Window'); tint(o, np.ones((len(o.data.vertices), 3))); add('Window', o, near=.72, at=[(T((s * 2.8, .25, 8.3), R3(0, 0, s * 90)), 'case', '012') for s in (-1, 1)], lod=(.4, .14))


def balcony(M):
    m = Bits(); C, G = M['cream'], M['gold']; y = -2.85; m.plank((0, -2.55, 11.22), (1.5, .42, .07), M['pineh'], .03, None, 1); m.box((0, y - .13, 11.22), (1.56, .05, .1), G, .03)
    for i in range(9):
        x = -1.32 + .33 * i; extrude(m, [(x - .13, 11.28), (x + .13, 11.28), (x + .13, 11.4), (x + .07, 11.47), (x + .13, 11.54), (x + .13, 11.62), (x, 11.7), (x - .13, 11.62), (x - .13, 11.54), (x - .07, 11.47), (x - .13, 11.4)], y - .05, y + .03, C if i % 2 else M['red'])
    m.box((0, y, 11.34), (1.5, .06, .045), M['green'], .02)
    for s in (-1, 1): m.box((s * 1.46, -2.5, 11.45), (.05, .4, .16), C, .02); m.lathe((s * 1.47, y, 11.28), Z, [(0, .1), (.42, .1), (.45, .14), (.56, .1), (.62, .001)], G, 8); m.lathe((s * .95, -2.2, 10.98), V((0, -.8, .35)), [(0, .1), (.5, .07)], G, 6)
    add('Balcony', m, texel=1.2, lod=(.5, .16))
    # frame of the small door
    m = Mesh(); arc = [(.78 * cos(e), 12.35 + .62 * sin(e)) for e in np.linspace(0, pi, 9)]; m.tube([(.78, -2.2, 11.3)] + [(x, -2.2, z) for x, z in arc] + [(-.78, -2.2, 11.3)], (.11, .13), C, 6, axis=Y); m.tube([(.67, -2.26, 11.3)] + [(x * .87, -2.26, 12.33 + (z - 12.35) * .88) for x, z in arc] + [(-.67, -2.26, 11.3)], .04, G, 5, axis=Y)
    for i in range(7): e = pi * i / 6; m.ball((.8 * cos(e), -2.33, 12.35 + .64 * sin(e)), .055, G, 6, 4)
    add('Doorframe', m, lod=(.5, .2))
    m = Mesh(); arc = [(.6 * cos(e), 12.33 + .5 * sin(e)) for e in np.linspace(0, pi, 9)]; extrude(m, [(-.62, 11.3), (.62, 11.3)] + arc, -2.24, -2.14, M['red'], r=.03); extrude(m, [(-.46, 11.44), (.46, 11.44)] + [(x * .76, 12.31 + (z - 12.33) * .74) for x, z in arc], -2.275, -2.23, C, r=.02)
    heart_plate(m, (0, -2.27, 12.05), .29, G, .06, 20); m.ball((.5, -2.33, 11.95), .07, G, 8, 5); [m.box((-.52, -2.27, z), (.14, .03, .04), G, .012) for z in (11.55, 12.35)]
    add('Door_Small', m, 'door_small', texel=1.3, lod=(.5, .2))


def doors(M):
    """The two big doors, their frame and the round stage behind them."""
    m = Mesh(); C, G = M['cream'], M['gold']
    for s in (-1, 1): m.box((s * 1.33, -2.2, 5.58), (.1, .14, .9), C, .04)
    m.box((0, -2.2, 6.52), (1.44, .15, .09), C, .04); [m.ball((s * 1.33, -2.34, 6.52), .08, G, 8, 5) for s in (-1, 1)]
    add('Bigframe', m, lod=(.6, .3)); m = Mesh(); g = M['green']; m.box((.61, 0, 0), (.6, .06, .9), g, .03)      # hinge at x = 0, opens to the outside
    for z, h in ((.42, .38), (-.42, .38)): m.box((.61, -.06, z), (.46, .03, h), C, .025); m.box((.61, -.085, z), (.37, .025, h - .09), M['red'], .02)
    for z in (-.42, .42): m.lathe((.61, -.1, z), -Y, [(0, .17), (.05, .15), (.07, .05), (.1, .001)], G, 8, cap=False); [m.box((.61 + .22 * cos(e), -.115, z + .22 * sin(e)), (.075, .012, .035), G, .008, R3(0, -degrees(e), 0)) for e in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)]
    for z in (-.8, .0, .8): m.box((.16, -.08, z), (.17, .025, .04), G, .012); m.lathe((0, -.06, z - .07), Z, [(0, .05), (.14, .05)], G, 6)
    m.tube([(1.08 + .075 * cos(e), -.13, -.02 + .09 * sin(e)) for e in np.linspace(0, tau, 9)[:-1]], .022, G, 5, axis=Y, closed=True)
    add('Door_Big', m, near=.8, at=[(T((-1.24, -2.22, 5.58)), 'door_big.R', '012'), (T((1.24, -2.22, 5.58)) @ MX, 'door_big.L', '012')], lod=(.4, .16))
    m = Mesh(); m.lathe(STAGE, Z, [(-.02, .5), (0, 1.02), (.05, 1.08), (.14, 1.08), (.17, 1.02)], G, 28); k = len(m.v)
    for r0, r1, a, b in ((0, .55, 'red', 'cream'), (.55, 1.0, 'cream', 'red')):
        for i in range(10):
            e0, e1 = tau * i / 10, tau * (i + 1) / 10; q = [STAGE + V((r * cos(e), r * sin(e), .175)) for r, e in ((r0, e0), (r1, e0), (r1, (e0 + e1) / 2), (r1, e1), (r0, e1))][(1 if r0 == 0 else 0):]; j = len(m.v); m.v += q; m.face(range(j, j + len(q)), M[a if i % 2 else b], True)
    m.lathe(STAGE + Z * .17, Z, [(0, .16), (.08, .13), (.12, .06), (1.0, .05), (1.05, .1)], G, 8); m.lathe(STAGE + Z * 1.2, Z, [(0, .17), (.03, .19), (.14, .15), (.26, .09), (.32, .001)], M['brass'], 10)
    for i in range(10): e = tau * (i + .5) / 10; m.ball(STAGE + V((1.07 * cos(e), 1.07 * sin(e), .1)), .06, M['cream'], 6, 4)
    add('Stage', m, 'stage', alone=True, lod=(.4, .12))


def rear(M):
    """What's on his back: the key that winds him up, the emergency exit and a sign from the hotel."""
    m = Mesh(); G = M['gold']; B = M['brass']; k = V((0, 2.1, 8.0)); m.lathe(k, Y, [(0, .16), (.75, .16), (.8, .24), (1.0, .24), (1.05, .16)], B, 12)
    for s in (-1, 1): m.tube([k + V((s * (.62 + .48 * cos(e)), .92, .55 * sin(e) * (1 + .12 * cos(e)))) for e in np.linspace(0, tau, 19)[:-1]], (.17, .13), G, 8, axis=Y, closed=True)
    add('Key', m, 'key', lod=(.45, .14)); m = Mesh(); m.lathe(k, Y, [(-.02, .75), (.12, .75), (.16, .66), (.16, .3)], G, 24); [m.bolt(k + V((.55 * cos(e), .16, .55 * sin(e))), Y, .07, M['navy']) for e in [tau * i / 6 for i in range(6)]]
    m.box((0, 2.24, 6.1), (1.2, .05, .64), M['s_lobby'], .03); [m.bolt((x, 2.29, z), Y, .06, M['navy']) for x in (-1.08, 1.08) for z in (5.58, 6.62)]
    m.box((0, 2.24, 13.15), (.46, .05, .19), M['s_exit'], .02); [m.box((s * .68, 2.2, 12.12), (.07, .1, .78), M['cream'], .03) for s in (-1, 1)]; m.box((0, 2.2, 12.9), (.75, .1, .06), M['cream'], .02)
    m.tube([(.42 * cos(e), 2.75 + .1 * sin(e), 14.6 + .42 * sin(e)) for e in np.linspace(-.6, pi + .6, 12)], .08, B, 6, axis=Y)      # the ring he hung on
    add('Rear', m, lod=(.5, .2)); m = Bits(); m.plank((0, 2.2, 12.1), (.6, .06, .74), M['pinev'], .03, None, 1); [m.box((0, 2.27, z), (.52, .03, .07), M['navy'], .02) for z in (11.65, 12.5)]; m.ball((.45, 2.33, 12.1), .07, G, 8, 5); add('Door_Back', m, 'door_back', lod=(.5, .25))


# ------------------------------------------------------------------ the face
def face(M):
    A = '0123'; sc = lambda P: (P[0], P[1] - F(DC.y), P[2] - F(DZ))
    top = lambda x: F(-.60) + F(.13) * x * x
    def wide(z): return np.interp(-z, [.4, .75, 1.0, 1.24], [.86, .83, .68, .40])
    def slot(P):      # mouth and jaw together
        x, y, z = sc(P); w = np.interp(-z, [.3, .78, 1.02, 1.26], [.86, .84, .70, .42]).astype(F); d = np.maximum(np.abs(x) - w, np.maximum(z - top(x), F(-1.24) - z)); return np.maximum(d * F(.85), y - F(.42))
    slot.box = (np.array((-.95, -2.75, DZ - 1.3)), np.array((.95, -2.1, DZ - .4)))
    pr = [('+', cyl((0, DC.y + .22, DZ), 1, 2.06, .22, .05), 0)] + [('-', ell(EYE(s), (.60, .60, .60)), .07) for s in (-1, 1)] + [('-', slot, .05)]
    add('Dial', solid('Dial', pr, 2200, M['dial'], .042, .12), steps=A, texel=1.75, lod=(.45, .2))
    m = Mesh(); m.lathe(DC, Y, [(.3, 2.0), (-.06, 2.02), (-.14, 2.08), (-.14, 2.2), (-.05, 2.3), (.12, 2.32), (.3, 2.26)], M['gold'], 48, cap=False); m.lathe(DC, Y, [(.12, 2.31), (.16, 2.42), (.32, 2.42), (.36, 2.3)], M['navy'], 48, cap=False)
    for i in range(12): e = tau * (i + .5) / 12; m.ball(DC + V((2.15 * sin(e), -.14, 2.15 * cos(e))), (.075, .05, .075), M['cream'], 7, 4)
    m.box((0, -2.18, DZ - .95), (.9, .03, .5), M['mouth'], .01); add('Rim', m, steps=A, lod=(.5, .22))
    for i, n in enumerate(NUM):
        m = Mesh(); numeral(m, n, M['navy']); st_ = '0' if n == 'VII' else A; o = m.build('N'); add('N_' + n, o, at=[(T(hour(i) + V((0, .01, 0))), 'case', st_)], lod=(.5, .2), texel=.7)
    # eyes, wooden lids and carved eyebrows
    m = Mesh(); m.ball(EYE(1), .565, M['eye'], 20, 12, (pi / 2, 0, 0)); add('Eye.L', m, 'eye.L', A, texel=1.7, lod=(.45, .2)); m = Mesh(); m.ball(EYE(-1), .565, M['eye'], 20, 12, (pi / 2, 0, 0)); add('Eye.R', m, 'eye.R', A, texel=1.7, lod=(.45, .2))
    e = V(); lid = solid('Lid', [('+', ell(e, (.625,) * 3), 0), ('-', ell(e, (.572,) * 3), 0), ('&', lambda P: F(.10) - P[2] - (P[1]) * F(-.05), .03), ('&', lambda P: P[1] - F(.42), .02)], 420, M['lid'], .035); add('Lid', lid, at=[(T(EYE(1), R3(-6, 0, 0)), 'lid.L', A), (T(EYE(-1), R3(-6, 0, 0)), 'lid.R', A)], lod=(.45, .25))
    # an eyebrow is a carved wooden leaf with three grooves
    f = [('+', chain([(-.62, .02, -.12), (-.25, -.06, .03), (.2, -.07, .11), (.58, .02, .03), (.74, .1, -.12)], [.115, .175, .185, .13, .045], .1), .0)] + [('-', chain([(-.52 + d * .5, -.27, -.03 + d), (0, -.32, .08 + d), (.5 + d * .4, -.2, .02 + d * .6)], [.02, .04, .015], .03), .05) for d in (-.12, .0, .12)]
    b = solid('Brow', f, 520, M['pineh'], .03); tint(b, np.tile((.52, .36, .26), (len(b.data.vertices), 1))); add('Brow', b, at=[(T((.66, -2.92, DZ + 1.1), R3(0, -4, 0)), 'brow.L', A), (T((-.66, -2.92, DZ + 1.1), R3(0, 4, 0)) @ MX, 'brow.R', '01')], lod=(.45, .2), texel=1.3)
    # the jaw: a wooden block like a nutcracker's, on golden rails
    def chin(P):
        x, y, z = sc(P); w = (np.interp(-z, [.3, .78, 1.02, 1.26], [.86, .84, .70, .42]) - .045).astype(F); lo = top(x) - F(.15); d = np.maximum(np.abs(x) - w, np.maximum(z - lo, F(-1.2) - z)); return np.maximum(d * F(.85), np.maximum(F(-.09) - y, y - F(.25)))
    chin.box = (np.array((-.95, -2.75, DZ - 1.3)), np.array((.95, -2.25, DZ - .5))); o = solid('Jaw', [('+', lambda P: chin(P) + F(.03), 0)], 480, M['dial'], .035, box=(np.array((-1, -2.8, DZ - 1.4)), np.array((1, -2.2, DZ - .5)))); add('Jaw', o, 'jaw', A, texel=1.7, lod=(.5, .25))
    m = Mesh()
    for i in range(-3, 4):
        if i: x = i * .2 - .02 * (i > 0); m.box((x, -2.44, DZ - .69 + .13 * x * x), (.095, .06, .1), M['gold' if i == 2 else 'tooth'], .03)
    add('Teeth', m, steps=A, lod=(.5, .27)); m = Mesh(); m.ball((.05, -2.36, DZ - .84), (.42, .22, .08), M['tongue'], 12, 6)
    for s in (-1, 1): m.box((s * .42, -2.44, DZ - .80 + .03), (.085, .055, .085), M['tooth'], .03)
    for s in (-1, 1): m.lathe((s * .8, -2.68, DZ - .83), -Y, [(-.05, .085), (.02, .085), (.05, .05)], M['gold'], 8)
    add('Tongue', m, 'jaw', A, lod=(.5, .27))
    # his nose is the axle of the hands, with a golden ball in front
    m = Mesh(); m.lathe(DC, -Y, [(-.05, .3), (.06, .3), (.12, .22), (.2, .13), (.9, .12)], M['gold'], 14); m.ball(DC - Y * .93, (.235, .2, .235), M['red'], 14, 9); m.lathe(DC - Y * .78, -Y, [(-.02, .13), (.0, .19), (.05, .19), (.07, .13)], M['gold'], 14); add('Nose', m, steps=A, texel=1.3, lod=(.45, .2))


def hands(M):
    """Loose pieces the game turns. Built at 0, pointing to twelve."""
    m = Mesh(); N, G = M['navy'], M['gold']; extrude(m, [(-.09, -.52), (.09, -.52), (.15, -.35), (.1, -.18), (.13, .3), (.1, 1.2), (.24, 1.42), (.2, 1.52), (.09, 1.56), (-.09, 1.56), (-.2, 1.52), (-.24, 1.42), (-.1, 1.2), (-.13, .3), (-.1, -.18), (-.15, -.35)], -.05, .05, N, r=.025)
    extrude(m, [(-.12, 1.54), (.12, 1.54), (.17, 1.66), (0, 2.06), (-.17, 1.66)], -.06, .055, G, r=.03); m.lathe((0, .06, 0), -Y, [(0, .22), (.12, .22), (.15, .18)], N, 14); m.lathe((0, -.05, 1.36), -Y, [(0, .1), (.03, .07)], G, 8); big = m.build('Klaus_Hand_Big')
    m = Mesh(); extrude(m, [(-.08, -.34), (.08, -.34), (.11, -.18), (.14, .25), (.11, .68), (-.11, .68), (-.14, .25), (-.11, -.18)], -.05, .05, N, r=.025); extrude(m, [(-.13, .66), (.13, .66), (.24, .82), (.22, .94), (.12, 1.0), (0, 1.22), (-.12, 1.0), (-.22, .94), (-.24, .82)], -.055, .055, G, r=.03); m.lathe((0, .06, 0), -Y, [(0, .25), (.11, .25), (.13, .2)], N, 14); small = m.build('Klaus_Hand_Small'); small.data.transform(Matrix.Translation(Y * .16)); return big, small      # both hang on the same point, the small one behind the big one


# ------------------------------------------------------------------ roof
def slope(s, x):
    """Frame on the roof at x: down the slope, outwards."""
    d = V((1, 0, (roofz(x + .02) - roofz(x - .02)) / .04)).normalized(); d.x *= s; n = V((-d.z * s, 0, abs(d.x))); return V((s * x, 0, roofz(x))), d, n


def roof(M):
    xs = [4.1, 3.7, 3.2, 2.7, 2.2, 1.7, 1.2, .8, .4, 0]; up = [(x, roofz(x)) for x in xs] + [(-x, roofz(x)) for x in xs[-2::-1]]; m = Bits(); add_ = lambda n, q, st='01': add(n, q, 'roof', st)
    SP = [(Matrix(), 'roof', '01'), (CROOKED(), 'roof', '2')]; both = lambda L: [(m_, 'roof', '01') for m_ in L] + [(CROOKED() @ m_, 'roof', '2') for m_ in L]
    lo = [(x, z - .3) for x, z in up]; k = len(m.v); n = len(up)
    for y in (-2.85, 2.9): m.v += [V((x, y, z)) for x, z in up] + [V((x, y, z)) for x, z in lo]
    for i in range(n - 1): a, b, c, d = i, i + 1, 2 * n + i + 1, 2 * n + i; m.face((a, b, c, d), M['red2']); m.face((n + i, 2 * n + n + i, 3 * n + i + 1, n + i + 1), M['woodh'])
    for i in (0, n - 1): q = (i, 2 * n + i, 3 * n + i, n + i); m.face(q if i == 0 else q[::-1], M['red2'], True)
    # boards along the gable: red, with a scalloped cream edge and golden studs
    for y0, y1, back in ((-3.08, -2.84, 0), (2.88, 3.02, 1)):
        e = [(x * 1.012, roofz(x) + .06) for x in xs]; e = e + [(-x, z) for x, z in e[-2::-1]]; i_ = [(x, z - .5) for x, z in e]; i_[0] = (e[0][0], i_[0][1]); extrude(m, e + i_[::-1], y0, y1, M['red'], r=.04)
        for i in range(n - 1): a, b = V((e[i][0], y0 - .02, e[i][1] - .1)), V((e[i + 1][0], y0 - .02, e[i + 1][1] - .1)); m.tube([a, b], .045, M['cream'], 5) if not back else None
    o = m.build('Roof'); add('Roof', o, at=SP, lod=(.7, .35), texel=.8)
    pts = []; q = 0; prev = None; xs_ = np.linspace(-4.0, 4.0, 200); acc = [0.]
    for a, b in zip(xs_[:-1], xs_[1:]): acc.append(acc[-1] + math.hypot(b - a, roofz(b) - roofz(a)))
    N = 25; m = Mesh(); m.lathe((0, 0, 0), -Y, [(-.03, .2), (.05, .2), (.09, .16)], M['cream'], 10); m.lathe((0, -.09, 0), -Y, [(0, .07), (.03, .06), (.05, .001)], M['gold'], 6, cap=False)
    P = [np.interp((i + .5) / N * acc[-1], acc, xs_) for i in range(N)]; add('Scallop', m, near=.7, at=both([T((x, -3.0, roofz(x) - .47)) for x in P]), lod=(.4, .16), texel=1.2)
    # shingles, three rows per side below the snow
    for k_, mt in enumerate(('red', 'red2')):
        L = []; rnd = random.Random(8 + k_)
        for s in (-1, 1):
            for r, x in enumerate((3.42, 2.8, 2.24, 1.7)):
                p, d, nn = slope(s, x); fr = Matrix((nn, Y * 1, -d)).transposed() if s > 0 else Matrix((nn, -Y, -d)).transposed()
                for i in range(9):
                    if (i + r + (rnd.random() < .22)) % 2 == k_: y = -2.55 + .63 * i + (.3 if r % 2 else 0); y < 2.75 and L.append(T(p + V((0, y, 0)) + nn * .015, fr @ R3(rnd.uniform(-3, 3), 3.5 + rnd.uniform(-1, 1), 0)))
        add('Shingle%d' % k_, tile(M, M[mt]), at=both(L), lod=(.75, .4), texel=.9)
    # a thick cap of snow that hangs over the front, and pillows sliding off the eaves
    def cap(P):
        x, y, z = P; ax = np.abs(x); zr = F(10.15) + F(4.35) * np.maximum(1 - ax / F(4.1), 0) ** F(1.35); c = F(.6) + F(.12) * ax
        edge = F(2.05) + F(.38) * np.sin(y * F(1.9) + np.sign(x) * F(1.1)) + F(.2) * np.sin(y * F(4.3) + F(.6) + x * F(.3)); th = F(.36) + F(.07) * np.sin(y * F(2.3) + x) + F(.06) * np.sin(x * F(3.1) + y * F(1.3)); d = np.abs(z - zr - th * F(.75)) * c - th; e = ax - edge; f = np.abs(y + F(.06)) - (F(3.2) + F(.08) * np.sin(x * F(3.2)))
        return smax(smax(d, e, F(.55)), f, F(.45))
    cap.box = (np.array((-3.0, -3.5, 11.0)), np.array((3.0, 3.5, 15.6))); o = solid('Snowcap', [('+', cap, 0)], 2800, M['snow'], .085, .1); add('Snowcap', o, at=SP, lod=(.4, .13), texel=.75)
    pr = []; rnd = random.Random(3)
    for s in (-1, 1):
        for y in (-2.6, -1.75, -.7, .45, 1.3, 2.35): p, d, nn = slope(s, 3.75 + rnd.uniform(-.1, .1)); r = rnd.uniform(.32, .46); pr.append(('+', ell(p + V((0, y, .1)), (r * 1.15, r * 1.35, r * .62), (0, s * .35, 0)), .25))
    o = solid('Pillows', pr, 1000, M['snow'], .075, .12); add('Pillows', o, at=SP, lod=(.4, .14), texel=.7)
    # icicles
    m = Mesh(); m.lathe((0, 0, .06), -Z, [(0, .1), (.3, .066), (.45, .062), (1, .001)], M['ice'], 5, cap=False); L = []; rnd = random.Random(6)
    for i in range(22): x = -4.0 + 8.0 * (i + rnd.uniform(.2, .8)) / 22; h = rnd.uniform(.35, .8) * (1.2 if abs(x) > 2.4 else .8); L.append(T((x, -2.95 + rnd.uniform(-.04, .06), roofz(x) - (.62 if abs(x) < 4 else .3)), None, (.9 + h * .5, .9 + h * .5, h)))
    for s in (-1, 1):
        for i in range(12): y = -2.6 + 5.3 * (i + rnd.uniform(.2, .8)) / 12; h = rnd.uniform(.35, .95); L.append(T((s * 4.05, y, 9.9), None, (.9 + h * .5, .9 + h * .5, h)))
    add('Icicle', m, at=both(L), lod=(.8, .45), texel=.8)
    # crooked chimney with a hat of snow
    m = Mesh(); c = V((1.95, .9, 11.7)); R = R3(0, 5, 0); m.box(c + R @ V((0, 0, 1.45)), (.42, .42, 1.55), M['cream'], .05, R); rnd = random.Random(9)
    for z in range(9):
        for f in range(4):
            if rnd.random() < .62: w = R @ R3(0, 0, 90 * f); m.box(c + R @ V((0, 0, .9 + .235 * z)) + w @ V((rnd.uniform(-.2, .2), -.43, 0)), (.17, .035, .09), M['brick'], .02, w)
    m.box(c + R @ V((0, 0, 3.02)), (.54, .54, .1), M['navy'], .04, R); m.lathe(c + R @ V((0, 0, 3.1)), R @ Z, [(0, .3), (.4, .27), (.42, .33), (.52, .33), (.52, .22), (.2, .2)], M['brick'], 12, cap=False); m.lathe(c + R @ V((0, 0, 3.3)), R @ Z, [(0, .21), (.01, .001)], M['dark'], 12, cap=False)
    add('Chimney', m, near=.7, at=[(Matrix(), 'chimney', '01'), (CROOKED(), 'chimney', '2')], lod=(.5, .16)); pr = [('+', ell(c + R @ V((x, y, 3.16)), (.36, .34, .17)), .15) for x, y in ((-.3, -.3), (.3, -.28), (.32, .3), (-.28, .32), (.45, 0), (-.45, 0))]; o = solid('Chimneysnow', pr, 420, M['snow'], .05); add('Chimneysnow', o, at=[(Matrix(), 'chimney', '01'), (CROOKED(), 'chimney', '2')], lod=(.4, .15))
def CROOKED(): c = V((0, 0, 11.2)); return Matrix.Translation(c + V((.22, -.02, .1))) @ R3(-1.5, 7.5, 3).to_4x4() @ Matrix.Translation(-c)


# ------------------------------------------------------------------ weights, legs, pendulum
def cones(M):
    A = '0123'; m = Mesh(); r, w = .19, .115
    def link(z, turn): return T((0, 0, z), R3(0, 0, 90 * turn))
    m.tube([(w * cos(e), 0, r * sin(e)) for e in np.linspace(0, tau, 11)[:-1]], .052, M['brass'], 5, axis=Y, closed=True); L = []
    for s, t in SIDE:
        for i in range(8): L.append((Matrix.Translation(CHAIN(s)) @ link(-.18 - .3 * i, i % 2), 'chain_%d%s' % (1 if i < 4 else 2, t), '012'))
    add('Link', m, near=.85, at=L, lod=(.5, .2)); m = Mesh()      # bracket and wheel under the eaves
    m.box((-.42, 0, .02), (.5, .1, .09), M['navy'], .03); m.lathe((0, -.13, .02), Y, [(0, .24), (.06, .24), (.09, .16), (.17, .16), (.2, .24), (.26, .24)], M['gold'], 14); m.bolt((0, -.13, .02), -Y, .1, M['navy']); add('Bracket', m, at=[(Matrix.Translation(CHAIN(1)), 'case', '012'), (Matrix.Translation(CHAIN(-1)) @ MX, 'case', '012')], lod=(.5, .2))
    # fir cone: rows of wooden scales, closed at the tip, with a dab of snow
    m = Mesh(); H = 2.15; prof = lambda t: .53 * sin(pi * min(1, .16 + .84 * (1 - t)) ** 1.0) ** .75 if t < 1 else .02; prof = lambda t: float(np.interp(t, [0, .1, .3, .5, .75, .92, 1], [.26, .43, .53, .5, .34, .17, .05]))
    m.lathe((0, 0, -.12), -Z, [(H * t, prof(t) * .8) for t in np.linspace(0, 1, 8)], M['woodv'], 9); m.lathe((0, 0, .12), -Z, [(-.02, .1), (.06, .17), (.2, .25), (.3, .22)], M['gold'], 10); tn = 9
    for i in range(tn):
        t = (i + .15) / tn; n = max(5, round(15 * prof(t) / 1.0) + 1); 
        for j in range(n):
            e = tau * (j + .5 * (i % 2)) / n; d = V((cos(e), sin(e), 0)); u = V((-sin(e), cos(e), 0)); r = prof(t); q = pi * r / n * 1.28; z = -.12 - H * t; l = .34 * (1 - .35 * t); b = V((0, 0, z)); out = r * .2 + .07
            m.loft([(b + d * r * .72 - Z * -.02, u * q * .8, d * .03 + Z * .05), (b + d * (r + out * .55) - Z * l * .45, u * q, d * .055 + Z * .02), (b + d * (r + out * .62) - Z * l * .8, u * q * .62, d * .045)], M['scale'], 4, k=.9)
    m.ball((.05, -.1, -.13), (.36, .34, .14), M['snow'], 9, 5); o = m.build('Cone'); tint(o, np.ones((len(o.data.vertices), 3))); add('Cone', o, near=.8, at=[(Matrix.Translation(CHAIN(s) - Z * 2.42), 'cone' + t, A) for s, t in SIDE], lod=(.4, .13), texel=1.1)


def pendulum(M):
    m = Mesh(); B, G = M['brass'], M['gold']; top = 4.62; y = HEART.y; m.lathe((0, y, 4.0), Z, [(0, .085), (top - 4.0, .085)], B, 8); m.lathe((0, y, 4.02), Z, [(-.1, .17), (0, .25), (.1, .25), (.2, .12), (.34, .12), (.38, .18), (.46, .18), (.5, .1)], G, 14)
    for s in (-1, 1): lock(m, [(s * .05, y, 4.1), (s * .28, y, 4.3), (s * .46, y, 4.18), (s * .42, y, 4.0), (s * .3, y, 4.06)], [.07, .075, .07, .055, .03], G, 6, 3, Y)
    add('Rod', m, 'pendulum', '0123', lod=(.5, .22))
    def f(P):
        d = heart2(P[0], P[2] - F(HEART.z), .92); t = F(.34) * np.sqrt(np.clip(1 - (1 - np.minimum(-d, F(.62)) / F(.62)) ** 2, 0, 1)); return np.where(d > 0, np.sqrt(d * d + np.maximum(np.abs(P[1] - F(y)), 0) ** 2), (np.abs(P[1] - F(y)) - t) * F(.75))
    f.box = (np.array((-1.0, y - .45, HEART.z - 1.1)), np.array((1.0, y + .45, HEART.z + 1.05))); o = solid('Heart', [('+', f, 0)], 1300, M['pink'], .05, .1, smooth=2); add('Heart', o, 'pendulum', '0123', lod=(.4, .14), texel=1.2)


def wool(z, t):
    """What pulls on a sock. Its foot stays inside the boot, so the shin leans over the edge and never through the front."""
    h, b = st(z, 2.95, 3.45), 1 - st(z, 2.5, 3.0); return {'thigh' + t: h, 'calf' + t: 1 - h - b, 'boot' + t: b}


def legs(M):
    A = '012'; m = Mesh(); s = 1; H, K, An = HIP(1), KNEE(1), ANKLE(1)
    # short leather trousers: only the ends of the legs look out, with an embroidered seam
    h = V((H.x, H.y, 4.4)); m.lathe(h, -Z, [(0, .7), (.3, .74), (.7, .83), (.73, .72), (.4, .6)], M['leather'], 16, cap=False); m.lathe(h, -Z, [(.44, .79), (.46, .83), (.56, .85), (.58, .81)], M['green'], 16, cap=False)
    for i in range(6): e = tau * i / 6; m.ball(h + V((.84 * sin(e), -.84 * cos(e), -.51)), .06, M['gold'], 5, 3)
    add('Cuff', m, at=[(Matrix(), 'thigh.L', A), (MX, 'thigh.R', A)], lod=(.45, .2))
    def sock(name, z1, puff, spots):
        """Wool stocking from z1 down into the boot. Stripes with a swell each."""
        m = Mesh(); z0 = 1.9; n = max(3, round((z1 - z0) / .24)); rows = []; at = lambda z: K.lerp(H, (z - K.z) / (H.z - K.z)) if z > K.z else An.lerp(K, (z - An.z) / (K.z - An.z))
        for i in range(n):
            a, b = z1 - (z1 - z0) * i / n, z1 - (z1 - z0) * (i + 1) / n; R_ = .56 + .06 * sin(i * 1.7) * puff + .03 + (.05 if abs((a + b) / 2 - K.z) < .3 else 0); mt = M['sockr' if i % 2 else 'sockw']
            m.loft([(at(a), X * (R_ - .035), Y * (R_ - .035)), (at(a * .72 + b * .28), X * (R_ + .02), Y * (R_ + .02)), (at(a * .28 + b * .72), X * (R_ + .02), Y * (R_ + .02)), (at(b), X * (R_ - .035), Y * (R_ - .035))], mt, 16, cap=False)
        if puff > 1:      # slipped down: fat rings on top of the boot, and a bare wooden leg above
            m.loft([(at(z), X * .33, Y * .33) for z in (4.3, 3.3, 2.7)], M['pinev'], 12, cap=False)
            for j, (z, r) in enumerate(((2.92, .6), (2.72, .72), (2.5, .8), (2.3, .76))): c = at(z); m.tube([c + V((r * .82 * cos(e), r * .82 * sin(e) - .02 * j, .05 * sin(e * 2 + j))) for e in np.linspace(0, tau, 17)[:-1]], .15, M['sockr' if j % 2 else 'sockw'], 8, axis=Z, closed=True)
        o = m.build(name); tint(o, np.ones((len(o.data.vertices), 3))); z = coords(o)[:, 2]; add(name, o, at=[(mx, wool(z, t), q) for mx, t, q in spots], lod=(.45, .2), texel=1.1)
    sock('Sock', 4.4, 1, [(Matrix(), '.L', '012'), (MX, '.R', '0')]); sock('Sockdown', 2.45, 1.4, [(MX, '.R', '12')])
    # ski boots
    c = An; q = lambda x, y, z: V((c.x + x, c.y + y, z)); BIG = Matrix.Translation(V((c.x, c.y, 0))) @ Matrix.Diagonal((1.13, 1.12, 1.08, 1)) @ Matrix.Translation(-V((c.x, c.y, 0)))      # drawn a little smaller than he wears them
    f = [('+', rbox(q(0, -.72, .72), (.72, 1.0, .5), .36), 0), ('+', ell(q(0, -1.25, .74), (.74, .72, .56)), .2), ('+', cone(q(0, .22, .75), q(0, .02, 2.0), .74, .74), .35), ('+', ell(q(0, .42, .62), (.66, .5, .5)), .2), ('-', ell(q(0, .02, 2.55), (.6, .6, .55)), .06), ('&', lambda P: F(.27) - P[2], .05), ('&', lambda P: P[2] - F(2.36), .08)]
    shell = solid('Boot', f, 1500, M['boot'], .06, .1); tint(shell, np.ones((len(shell.data.vertices), 3))); from tools import caster; on = caster([shell]); add('Boot', shell, at=[(BIG, 'boot.L', '0123'), (MX @ BIG, 'boot.R', '0123')], lod=(.4, .15), texel=1.1)
    m = Mesh(); P2 = [(-.6, 1.02), (.6, 1.02), (.7, .6), (.62, -.2), (.76, -1.1), (.66, -1.75), (.3, -2.02), (-.3, -2.02), (-.66, -1.75), (-.76, -1.1), (-.62, -.2), (-.7, .6)]
    for z0, z1, k in ((.0, .3, 1.03),): m.loft([(V((0, 0, 0)), V((0, 0, 0)), V())], M['rubber']) if 0 else None
    ring = lambda z, k: [q(x * k, y * k - .0 * z, z) for x, y in P2]; R0 = len(m.v); m.v += ring(.0, .98) + ring(.09, 1.05) + ring(.27, 1.05) + ring(.34, .97); n = 12
    for j in range(3):
        for i in range(n): a = R0 + j * n; i2 = (i + 1) % n; m.face((a + i, a + n + i, a + n + i2, a + i2), M['rubber'], j == 1)
    m.face([R0 + i for i in range(n)], M['rubber'], True); m.face([R0 + 3 * n + i for i in range(n)][::-1], M['rubber'], True)
    for y in (-1.75, -1.1, -.45, .2, .82): m.box(q(0, y, .12), (.79 if abs(y + 1.1) < .1 or y == -1.75 else .72, .12, .1), M['navy'], .03)
    m.box(q(0, -2.0, .33), (.32, .16, .1), M['navy'], .04); m.box(q(0, 1.0, .33), (.36, .14, .12), M['navy'], .04)
    # straps follow the shell, with a lever on the outside
    def strap(z, y0, tilt, a0=-115, a1=115, r=(.05, .1)):
        pts = []
        for e in np.linspace(radians(a0), radians(a1), 13):
            d = V((sin(e), -cos(e), 0)); p = on(q(0, y0, z + tilt * cos(e)), d, .035)
            if p: pts.append(p)
        m.tube(pts, r, M['navy'], 6, axis=Z) if 0 else m.loft([(p, Z * r[1], V((p.x - c.x, p.y - c.y - y0, 0)).normalized() * r[0]) for p in pts], M['navy'], 6, k=.7)
        e = radians(52); d = V((sin(e), -cos(e), 0)); p = on(q(0, y0, z + tilt * cos(e)), d, .1); w = V((cos(e), sin(e), 0)); R = Matrix((w, -d, Z)).transposed(); m.box(p, (.21, .05, .15), M['gold'], .03, R); m.box(p + d * .07 + Z * .02, (.1, .04, .19), M['brass'], .025, R); m.bolt(p + w * .15 + d * .04, d, .05, M['navy'])
    strap(1.98, .02, -.05); strap(1.34, .1, -.02, -100, 100); strap(.92, -.72, .06, -88, 88, (.05, .09)); strap(.8, -1.2, .05, -86, 86, (.05, .09))
    m.lathe(q(0, .02, 2.26), Z, [(-.06, .75), (0, .83), (.12, .83), (.18, .72)], M['navy'], 18, cap=False); m.tube([q(0, .72, 2.05), q(0, .92, 2.3), q(0, .8, 2.55), q(0, .66, 2.4)], .055, M['red'], 6, axis=X)
    add('Bootparts', m, near=.85, at=[(BIG, 'boot.L', '0123'), (MX @ BIG, 'boot.R', '0123')], lod=(.42, .14))
    p = BIG @ on(q(0, .06, 1.64), -Y, .1)
    for k, side, x in (('tick', 1, 60), ('tock', -1, 64)): m = Mesh(); m.box((x, -40 + .06, 0), (.5, .045, .23), M['s_' + k], .03); [m.bolt((x + i * .42, -39.985, j * .16), -Y, .03, M['navy']) for i in (-1, 1) for j in (-1, 1)]; add('Badge_' + k, m, at=[(T((side * p.x, p.y, p.z), R3(-5, 0, 0)) @ T((-x, 40.03, 0)), 'boot' + ('.L' if side > 0 else '.R'), '0123')], lod=(.4, .25), texel=1.6)


# ------------------------------------------------------------------ the cuckoo and his arm
TEAL, TEAL_D, BELLY = [np.array(rgb(h)[:3], F) for h in ('17a398', '0d6f72', 'bff0dc')]
def bird(M):
    A = '0123'; B = lambda x, y, z: BIRD + V((x, y, z)); L = []
    pr = [('+', ell(B(0, .02, .2), (.19, .165, .17)), 0), ('+', cone(B(0, .02, .26), B(0, .0, .5), .165, .24), .06), ('+', ell(B(0, 0, .55), (.31, .2, .19)), .08)] + [('+', ell(B(s * .135, -.15, .555), (.15, .1, .11), (.15, 0, s * .2)), .012) for s in (-1, 1)]
    pr += [('+', ell(B(s * .068, -.168, .405 - .088 * i), (.064, .042, .042)), .012) for s in (-1, 1) for i in range(3)] + [('+', cone(B(0, .16, .2), B(0, .5, .34), .11, .05, ((1, 0, 0), .55) and None), .08)]
    o = solid('Birdbody', pr, 1200, M['teal'], .022, .06); c = coords(o) - np.array(BIRD, F); f = st(-c[:, 1], .06, .13) * (1 - st(np.abs(c[:, 0]), .17, .27)) * st(c[:, 2], .1, .2); x, z = np.abs(c[:, 0]), c[:, 2]; line = np.maximum.reduce([1 - st(x, .004, .02)] + [(1 - st(np.abs(z - q), .004, .018)) * (1 - st(x, .11, .15)) for q in (.27, .36, .45)]) * st(z, .15, .2) * (1 - st(z, .62, .66)); f = np.maximum(f, 0)[:, None]; tint(o, (TEAL * (1 - f) + BELLY * f) * (1 - .38 * line[:, None] * f)); add('Birdbody', o, 'cuckoo', A, alone=True, texel=2.2, lod=(.35, .1))
    pr = [('+', ell(B(0, -.03, .93), (.25, .235, .235)), 0), ('+', cone(B(0, 0, .68), B(0, -.02, .82), .16, .17), .06)] + [('+', ell(B(s * .15, -.17, .82), (.1, .09, .08)), .04) for s in (-1, 1)]
    o = solid('Birdhead', pr, 800, M['teal'], .022, .06); c = coords(o) - np.array(BIRD, F); f = (st(-c[:, 1], .08, .16) * (1 - st(c[:, 2], .84, .9)) * st(c[:, 2], .7, .76))[:, None]; tint(o, TEAL * (1 - f) + BELLY * f); add('Birdhead', o, 'cuckoo_head', A, alone=True, texel=2.2, lod=(.35, .1))
    m = Mesh(); [m.ball(B(s * .115, -.2, .945), (.115, .085, .135), M['beye'], 14, 9, (pi / 2, 0, 0)) for s in (-1, 1)]
    m.loft([(B(0, -.2, .86), X * .1, Z * .06), (B(0, -.34, .85), X * .085, Z * .045), (B(0, -.5, .81), X * .012, Z * .01)], M['beak'], 8); m.loft([(B(0, -.2, .8), X * .08, Z * .035), (B(0, -.32, .79), X * .06, Z * .025), (B(0, -.41, .775), X * .01, Z * .01)], M['beak'], 8)
    for s in (-1, 1): lock(m, [B(s * .02, -.3, .99), B(s * .13, -.31, 1.05), B(s * .23, -.24, 1.12)], [.028, .04, .012], M['dark'], 6, 2)      # angry brows
    m.lathe(B(0, -.03, 1.06), V((0, -.12, 1)), [(-.06, .22), (-.05, .25), (.045, .205), (.05, .16)], M['red'], 16, cap=False); m.ball(B(.02, .22, 1.08), .055, M['red'], 7, 5)
    for a, b in ((.14, .02), (-.06, -.1)): m.loft([(B(.02, .24, 1.08), X * .02, Z * .045), (B(a * .6, .42, 1.05 + b * .3), X * .015, Z * .07), (B(a, .62, .98 + b), X * .012, Z * .055)], M['red'], 6)
    add('Birdface', m, 'cuckoo_head', A, alone=True, texel=3., lod=(.4, .14)); m = Mesh()
    for i, (a, b, r) in enumerate(((-.05, .42, .06), (.06, .36, .055), (.0, .3, .05))): lock(m, [B(a * .3, .0 + .06 * i, 1.12), B(a, .04 + .08 * i, 1.12 + b * .6), B(a * 2.4, .12 + .1 * i, 1.12 + b)], [r, r, .008], M['teal'], 6, 2)
    lock(m, [B(0, .3, .28), B(0, .5, .36), B(0, .68, .5)], [.07, .09, .02], M['teal'], 6, 2, X); [lock(m, [B(s * .06, .3, .27), B(s * .14, .48, .32), B(s * .2, .62, .42)], [.05, .065, .015], M['teal'], 6, 2, X) for s in (-1, 1)]
    o = m.build('Birdcrest'); tint(o, np.tile(TEAL_D, (len(o.data.vertices), 1))); c = coords(o)[:, 2] > BIRD.z + 1.0; add('Birdcrest', o, {'cuckoo_head': c.astype(F), 'cuckoo': 1 - c.astype(F)}, A, alone=True, texel=1.6, lod=(.4, .16))
    # arms like a bodybuilder's, ending in feathers
    pr = [('+', ell(B(.34, 0, .62), (.13, .13, .13)), 0), ('+', cone(B(.36, 0, .62), B(.62, -.02, .6), .09, .09), .04), ('+', ell(B(.5, -.02, .665), (.13, .1, .105)), .03), ('+', cone(B(.62, -.02, .6), B(.6, -.06, .88), .085, .075), .03), ('+', ell(B(.63, -.04, .72), (.085, .085, .11)), .03), ('+', ell(B(.59, -.08, .93), (.095, .085, .085)), .03)]
    pr += [('+', cone(B(.55 + .05 * i, -.08 + .03 * i, .96), B(.53 + .075 * i, -.12 + .05 * i, 1.08 - .02 * abs(i - 1)), .04, .025), .02) for i in range(3)] + [('+', cone(B(.4 + .1 * i, .06, .56), B(.42 + .12 * i, .12, .38 + .05 * i), .05, .02), .03) for i in range(3)]
    o = solid('Wing', pr, 620, M['teal'], .02, .06); c = coords(o) - np.array(BIRD, F); f = (1 - st(c[:, 2], .4, .52) * (1 - st(c[:, 2], .96, 1.03)))[:, None]; tint(o, TEAL * (1 - f) + TEAL_D * f); add('Wing', o, at=[(Matrix(), 'wing.L', A), (T((2 * BIRD.x, 0, 0)) @ MX, 'wing.R', A)], alone=True, texel=1.8, lod=(.35, .1))
    m = Mesh()
    for s in (-1, 1):
        m.tube([B(s * .1, .02, .12), B(s * .11, .0, .02)], .035, M['beak'], 6)
        for a in (-35, 0, 35): d = V((sin(radians(a)), -cos(radians(a)), 0)); m.tube([B(s * .11, .0, .02), V(B(s * .11, 0, .02)) + d * .13 - Z * .0], [.035, .02], M['beak'], 5)
    add('Birdfeet', m, 'cuckoo', A, alone=True, texel=1.2, lod=(.5, .25))


def arm(M):
    """Lazy tongs, drawn all the way out along -y. squash() folds every section back into the case."""
    G, B = M['gold'], M['brass']; cell = REACH / CELLS; h = .42
    for k in range(4):
        m = Mesh(); y0 = ARM0 - cell * 2 * k
        for i in range(2):
            a, b = y0 - cell * i, y0 - cell * (i + 1); d = V((0, b - a, 2 * h)); L = d.length / 2 + .07; an = math.degrees(math.atan2(2 * h, cell))
            for s in (-1, 1): m.box((s * .1, (a + b) / 2, 12.1), (.045, L, .095), G if s > 0 else B, .02, R3(s * -an, 0, 0))
            m.lathe((-.2, (a + b) / 2, 12.1), X, [(0, .06), (.02, .13), (.38, .13), (.4, .06)], M['navy'], 8)
            for z in (-h, h): m.lathe((-.19, a, 12.1 + z), X, [(0, .05), (.02, .1), (.36, .1), (.38, .05)], M['navy'], 7)
        add('Arm_%d' % (k + 1), m, 'arm_%d' % (k + 1), '012', alone=True, lod=(.5, .2), texel=.7)
    # boxing glove, .95 wide, knuckles to -y
    g = GLOVE; pr = [('+', ell(g + V((0, -.12, .04)), (.5, .42, .46)), 0), ('+', ell(g + V((0, -.32, -.06)), (.47, .3, .38)), .12), ('+', cone(g + V((0, .1, 0)), g + V((0, .38, 0)), .36, .3), .12), ('+', chain([g + V((.4, .05, -.05)), g + V((.52, -.2, .05)), g + V((.34, -.42, .12))], [.15, .17, .13], .05), .04), ('-', chain([g + V((-.42, -.42, -.16)), g + V((0, -.62, -.18)), g + V((.42, -.42, -.16))], [.02, .025, .02], .02), .07)]
    o = solid('Glove', pr, 1000, M['glove'], .035, .08); add('Glove', o, 'glove', '012', alone=True, texel=2.4, lod=(.4, .14)); m = Mesh(); m.lathe(g + V((0, .34, 0)), Y, [(0, .33), (.03, .38), (.2, .38), (.24, .3)], M['cream'], 16); m.lathe(g + V((0, .58, 0)), Y, [(0, .16), (.3, .16)], M['brass'], 8)
    m.box(g + V((0, .74, .28)), (.24, .2, .035), M['pineh'], .015); m.box(g + V((0, .74, .14)), (.05, .05, .14), M['brass'], .01); o = m.build('Glovecuff'); tint(o, np.ones((len(o.data.vertices), 3))); add('Glovecuff', o, 'glove', '012', alone=True, lod=(.45, .2))
FOLD = .22                     # how deep one folded section is
def squash(k):
    """Takes section k from drawn out to folded, the way it lies in the rest pose."""
    cell = REACH / CELLS; y0 = ARM0 - cell * 2 * k; l = FOLD / 2; h = .42; H = (h * h + (cell / 2) ** 2 - (l / 2) ** 2) ** .5; return T((0, ARM0 - FOLD * k, 12.1)) @ Matrix.Diagonal((1, l / cell, min(1.6, H / h) if 0 else 1.5, 1)) @ T((0, -y0, -12.1))


def coil(m, pts, r, turns, thick, mt, n=9, sides=5):
    """Spring along a curve of points."""
    q = [V(p) for p in curve(pts, 12)]; N = int(turns * n); out = []
    for i in range(N + 1):
        t = i / N * (len(q) - 1); j = min(int(t), len(q) - 2); p = q[j].lerp(q[j + 1], t - j); d = (q[min(j + 2, len(q) - 1)] - q[max(j - 1, 0)]).normalized(); u = d.cross(Y if abs(d.y) < .8 else X).normalized(); v = d.cross(u); e = tau * turns * i / N; out.append(p + (u * cos(e) + v * sin(e)) * r)
    m.tube(out, thick, mt, sides, axis=(q[1] - q[0]).normalized())


def snowed(M):
    """Only for the clip Stopped: snow in every opening. The bone snow hides it the rest of the time."""
    rnd = random.Random(5); pr = [('+', ell((0, -2.35, 5.15), (1.35, .75, .8)), 0), ('+', ell((-.6, -2.7, 4.85), (.75, .5, .45)), .3), ('+', ell((.65, -2.65, 5.0), (.7, .55, .6)), .3), ('+', ell((0, -2.3, 5.95), (.9, .5, .45)), .3)]
    o = solid('Snowed', pr, 460, M['snow'], .09, .15); a = [('+', ell((0, -2.35, 11.75), (.75, .55, .42)), 0), ('+', ell((.2, -2.7, 11.6), (.5, .4, .3)), .2), ('+', ell((-.35, -2.6, 11.9), (.4, .35, .3)), .2)]; b = solid('b', a, 260, M['snow'], .07, .12)
    c = []      # a drift on the lower half of his face and on his nose
    for i in range(9): e = radians(110 + 160 * i / 8 - 10); c.append(('+', ell((2.0 * sin(e), -2.68, DZ + 2.0 * cos(e)), (.42, .3, .34 + .12 * sin(i * 2.1))), .2))
    c.append(('+', ell((0, -3.48, DZ + .2), (.24, .2, .13)), .0)); d = solid('d', c, 700, M['snow'], .07, .12); add('Snowed', join('Snowed', [o, b, d]), 'snow', '012', alone=True, lod=(.4, .14), texel=.6)


# ------------------------------------------------------------------ damage
def plaster(m, M, p, n, up, s=1., rot=0):
    n = V(n).normalized(); R = Matrix((V(up).cross(-n) if 0 else (-n).cross(V(up)), -n, V(up))).transposed(); R = Matrix((V(up).normalized().cross(n), -n, V(up).normalized())).transposed(); R = R if R.determinant() > 0 else Matrix((n.cross(V(up).normalized()), -n, V(up).normalized())).transposed()
    for q in (45 + rot, -45 + rot): W = R @ R3(0, q, 0); m.box(V(p) - R.col[1] * (.03 if q > 0 else .055), (.62 * s, .03, .17 * s), M['plaster'], .02, W); m.box(V(p) - R.col[1] * (.045 if q > 0 else .07), (.17 * s, .03, .15 * s), M['cream'], .02, W)


def damage(M):
    # a crack in his face and what's left of the seven
    m = Mesh(); y = DC.y - .012; pts = [(-1.95, .55), (-1.55, .62), (-1.42, .38), (-1.2, .5), (-1.05, .22), (-.98, .28)]; w = [.05, .055, .05, .045, .03, .004]
    def crack(P, W):
        for (a, b), wa, wb in zip(zip(P, P[1:]), W, W[1:]): a, b = V((a[0], y, DZ + a[1])), V((b[0], y, DZ + b[1])); d = (b - a).normalized(); u = V((-d.z, 0, d.x)); k = len(m.v); m.v += [a - u * wa, a + u * wa, b + u * wb, b - u * wb]; m.face((k, k + 3, k + 2, k + 1) if 1 else 0, M['dark'], True)
    crack([(1.98, -.35), (1.7, -.15), (1.5, -.42), (1.28, -.2), (1.12, -.38), (.98, -.3)][::1], w); crack([(1.5, -.42), (1.42, -.7), (1.22, -.78), (1.18, -.95)], [.04, .035, .025, .004]); crack([(1.7, -.15), (1.62, .1), (1.72, .3)], [.035, .025, .004]); f = m.f; m.f = [q if (m.v[q[1]] - m.v[q[0]]).cross(m.v[q[2]] - m.v[q[0]]).y < 0 else q[::-1] for q in f]
    p = hour(7); [m.lathe(p + V((x, -.0, z)), -Y, [(-.02, .035), (.05, .03), (.06, .05), (.08, .04)], M['brass'], 6) for x, z in ((-.2, .18), (.2, .16), (.02, -.2))]; add('Crack', m, steps='123', lod=(1, .5))
    # plasters on roof and case
    m = Mesh(); s = 1; q, d, n = slope(-1, 2.9); plaster(m, M, q + V((0, -1.7, 0)) + n * .14, n, -d, 1.5); plaster(m, M, (2.02, -2.2, 11.35) if 0 else (-2.5, -2.22, 5.6), -Y, Z, .62, 12); plaster(m, M, (0, -3.12, 14.12), -Y, Z, .8, 10); add('Plasters', m, steps='1', lod=(.5, .27)); D.objects['Plasters'].data.materials
    m = Mesh(); plaster(m, M, (2.35, -2.22, 11.2) if 0 else (-2.5, -2.22, 5.6), -Y, Z, .62, 12); plaster(m, M, (1.28, DC.y - .02, DZ - .45), -Y, Z, .55, 8); add('Plasters2', m, steps='2', lod=(.5, .27))
    # a hole with boards nailed over it, springs, a dangling cog
    m = Bits(); c = V((1.98, -2.19, 5.6)); e_ = [(c.x + r * cos(a) * .8, c.z + r * sin(a)) for a, r in zip(np.linspace(0, tau, 12)[:-1], (.72, .5, .75, .55, .8, .52, .7, .5, .78, .55, .66))]; extrude(m, e_, -2.2, -2.15, M['dark'])
    for a, z, h in ((14, .32, .72), (-18, -.08, .74), (7, -.45, .68)): R = R3(0, a, 0); k = c + V((.02, -.08 - .05 * (z == -.08), z)); m.plank(k, (h, .05, .15), M['pineh'], .03, R, 1.0 if z > 0 else .86); [m.lathe(k + R @ V((x, -.05, 0)), -Y, [(0, .05), (.03, .035)], M['navy'], 6) for x in (-h + .12, h - .12)]
    add('Boards', m, steps='2', lod=(.5, .27))
    B, G = M['brass'], M['gold']
    def spring(name, bone, pts, r, turns, end, cog=False):
        m = Mesh(); coil(m, pts, r, turns, .055, B, 9, 4); e = V(pts[-1])
        if cog: ro = R3(20, 0, 25); d = ro @ -Y; m.lathe(e, d, [(-.07, .34), (.07, .34)], G, 14); [m.box(e + ro @ V((.38 * cos(a), 0, .38 * sin(a))), (.075, .07, .07), G, .015, ro @ R3(0, -degrees(a), 0)) for a in [tau * i / 8 for i in range(8)]]; m.lathe(e + d * .07, d, [(0, .12), (.03, .1)], M['navy'], 8)
        else: m.ball(e, .19, M[end], 10, 6)
        add(name, m, bone, '2', lod=(.45, .22))
    spring('Spring_1', 'spring_1', [(-2.05, -2.15, 7.05), (-2.15, -2.75, 7.15), (-2.35, -3.1, 6.7), (-2.45, -3.15, 5.9)], .24, 8, 'gold', True)
    spring('Spring_2', 'spring_2', [(-1.35, -.9, 12.4), (-1.6, -.95, 13.5), (-1.95, -1.05, 14.3), (-2.5, -1.15, 14.6)], .27, 9, 'red'); spring('Spring_3', 'spring_3', [(2.65, .9, 6.3), (3.3, .9, 6.45), (3.75, .95, 6.1), (3.9, .95, 5.4)], .22, 7, 'gold')
    m = Mesh(); [m.box((-2.05 + .02, -2.2, 7.05), (.34, .05, .34), M['dark'], .02, R3(0, a, 0)) for a in (10, 50)]; m.box((-1.42, -.9, 12.95), (.4, .4, .3), M['dark'], .1, R3(0, -50, 0)) if 0 else None; add('Holes', m, steps='2', lod=(.6, .4))


# ------------------------------------------------------------------ what's left of him
PILE = {}      # board -> (bone, how far it stood away when the walls still stood)
def pile(M):
    rnd = random.Random(21); H, W = M['woodh'], M['pineh']; S3 = '3'
    def board(name, bone, x, y, z, l, w, a, mt, th=.15, v=1., tilt=(0, 0)):
        m = Bits(); R = R3(tilt[0], tilt[1], a); m.plank((x, y, z), (l, w, th), mt, .05, R, v); [m.lathe(V((x, y, z)) + R @ V((s * (l - .25), q * w * .5, th)), R @ Z, [(-.02, .08), (.03, .05)], M['navy'], 6) for s in (-1, 1) for q in (-1, 1)]; add('Pile_' + name, m, bone, S3, lod=(.5, .27), texel=.8)
    # two and two crosswise, neat as in a shop
    k = [('door_big.L', 0, -1.25, 0), ('door_big.R', 0, 1.15, 0), ('door_small', -1.45, 0, 90), ('door_back', 1.5, 0, 90), ('chain_1.L', 0, -1.1, 0), ('chain_1.R', 0, 1.2, 0), ('stage', -1.3, 0, 90), ('key', 1.35, 0, 90), ('spring_3', 0, -1.0, 0), ('chimney', 0, 1.05, 0)]
    for i, (b, x, y, a) in enumerate(k): lay = i // 2; board('%02d' % i, b, x, y, .17 + .33 * lay, 2.95 - .12 * lay, .82, a + rnd.uniform(-5, 5), (H, W, M['red'], W, H)[(i * 3 + lay) % 5], .155, rnd.uniform(.85, 1.12))
    m = Mesh(); coil(m, [(2.6, -1.6, .2), (2.9, -1.9, .9), (3.3, -2.0, 1.5), (3.7, -1.8, 1.7)], .24, 7, .055, M['brass'], 9, 4); coil(m, [(-2.5, 1.4, .3), (-2.8, 1.5, 1.4), (-3.1, 1.5, 2.1)], .24, 6, .055, M['brass'], 9, 4); m.ball((3.7, -1.8, 1.7), .19, M['gold'], 10, 6); m.ball((-3.1, 1.5, 2.1), .19, M['red'], 10, 6); add('Pile_springs', m, 'spring_1', S3, lod=(.4, .2))
    pr = [('+', ell((-2.6, -.2, .1), (1.1, 1.3, .45)), 0), ('+', ell((2.7, 1.2, .1), (1.2, 1.1, .5)), .2), ('+', ell((.6, 2.4, .1), (1.6, .9, .45)), .3), ('+', ell((-1.6, -2.1, .05), (.9, .6, .3)), .2)]; pr.append(('&', lambda P: F(.0) - P[2], .03)); add('Pile_snow', solid('Pile_snow', pr, 900, M['snow'], .09, .15), 'root', S3, lod=(.4, .15), texel=.5)
    m = Mesh(); g = GLOVE; m.tube([g + V((0, 0, -.5)), g + V((0, 0, .75))], .035, M['pinev'], 6); P = []      # the white flag. The bone glove waves it
    for j in range(4): P.append([g + V((.05 + .19 * i, .07 * sin(i * 1.2 + j * .4), .72 - .17 * j - .02 * i)) for i in range(5)])
    from tools import sheet; sheet(m, P, M['white'], .03); o = m.build('Flag'); tint(o, np.ones((len(o.data.vertices), 3))); add('Flag', o, 'glove', S3, alone=True, lod=(.6, .4))


def props(M):
    """Loose pieces with their own origin: the two hands, a spring and the seven that fall off."""
    for o, h in zip(hands(M), (120, 250)): add(o.name, o, at=[(Matrix.Translation(TURN) @ R3(0, h, 0).to_4x4(), 'case', '3')], texel=1.1)      # the beaten one has them on, at twenty past eight
    m = Mesh(); coil(m, [(0, 0, -.45), (0, 0, 0), (0, 0, .45)], .26, 4, .06, M['brass'], 8, 3); add('Klaus_Spring', m, at=[]); m = Mesh(); numeral(m, 'VII', M['navy'], th=.11, y=.055); add('Klaus_Number_Seven', m, at=[], texel=.7)


def make():
    T0 = time.time(); reset(); bones(); M = paints(); PIECES.clear()
    for f in (case, carving, windows, balcony, doors, rear, face, roof, cones, pendulum, legs, bird, arm, snowed, damage, pile, props):
        n = len(PIECES); f(M); print('%-9s %5.1f s %6d tris' % (f.__name__, time.time() - T0, sum(tri_count(p.ob) * len(p.spots) for p in PIECES[n:])), flush=True)
    for s in '0123': print('STEP', s, sum(tri_count(p.ob) * sum(s in q[2] for q in p.spots) for p in PIECES))
    return M


POINTS = {'Point_Hat': ('case', (0, .07, 15.15)), 'Point_Foam': ('roof', (0, -1.6, 13.6)), 'Point_Globe': ('cuckoo', tuple(BIRD + V((0, -.62, .5)))), 'Point_Shirt': ('case', (0, -2.62, 5.7))}

# Share of the triangles from up close, from 35 m and from 80 m, where the usual cut isn't right. 0 leaves the piece out
LODS = {'Dial': (.6, .2, .07), 'Snowcap': (.75, .22, .07), 'Snowed': (.65, .2, .07), 'Boot': (.85, .27, .13), 'Bootparts': (.7, .22, .12), 'Sock': (1, .3, .2), 'Cone': (.7, .27, .05), 'Heart': (.8, .25, .09), 'Pillows': (.6, .16, 0), 'Scallop': (1, .25, .1), 'Leaf': (.8, .32, .09), 'Flower': (.75, .22, .05), 'Window': (.62, .24, .06), 'Post': (.72, .28, .08), 'Rim': (.75, .3, .12), 'Icicle': (1, .55, .2), 'Link': (.7, .24, .08), 'Birdbody': (.8, .25, .06), 'Wing': (.8, .22, .06), 'Birdhead': (.85, .25, .06), 'Glove': (.85, .28, .08), 'Case': (.72, .5, .16), 'Shingle0': (1, .75, 0), 'Shingle1': (1, .75, 0), 'Roof': (1, .6, .3), 'Chimney': (.65, .28, .08), 'Door_Big': (.75, .28, .09), 'Key': (.8, .25, .06), 'Rear': (.8, .28, .08), 'Stage': (.8, .22, .05), 'Balcony': (.85, .3, .08), 'Door_Small': (.9, .3, .1)}
def lods(name, l): return LODS.get(name, (l[0], l[1] * .62, l[2] * .5))
