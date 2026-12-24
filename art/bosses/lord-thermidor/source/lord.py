"""LORD THERMIDOR, the biggest lobster from the restaurant's tank, on his serving trolley. Forward is -Y, metres, origin on the ground in the middle of the trolley. +X is his left.
make() sculpts everything. A part belongs to a damage step when that digit is in its S code. python lord.py [draft] look view[,view] step"""
from base import *
import artwork

UP = .45                                        # how far the head sits above the first sketch
ZT = 3.2                                        # table top
SH, EL, KN, WR = V((1.9, -.1, 5.95)), V((3.15, .15, 4.75)), V((3.95, -.5, 4.85)), V((4.2, -.9, 5.6))      # shoulder, elbow, second elbow, wrist of the left arm
BIG = 1.13; big = lambda p: WR + (V(p) - WR) * BIG           # the claws are sculpted at a handy size and then blown up around the wrist
PIN0 = V((3.72, -.95, 7.72)); PIN = big(PIN0); SMALL = .88        # hinge of the claw's moving half, size of the right claw next to the left one
EB = lambda s: V((s * .9, -.72, 9.1 + UP)); EC = lambda s: V((s * .99, -1.05, 9.83 + UP)); ER = .77         # eye stalk, eye
HINGE = V((0, -.35, 7.05 + UP))
WHEEL = {'FL': (2.35, -3.25), 'FR': (-2.35, -3.25), 'RL': (2.35, 3.25), 'RR': (-2.35, 3.25)}; WR_ = .8
LID, BELL, BOAT, PLATE = V((-1.9, 3.15, ZT)), V((1.95, -3.5, ZT)), V((-1.85, -3.45, ZT)), V((0, -.2, ZT))
TAIL = [(0, 1.0, 4.75), (0, 2.6, 4.65), (0, 4.1, 4.42), (0, 5.4, 3.75), (0, 6.35, 2.75), (0, 7.0, 1.75)]
ROLL = V((0, -1.72, 6.42))
flip = lambda p: V((-p[0], p[1], p[2]))
def tiny(p): p = flip(p); w = flip(WR); return w + (p - w) * SMALL       # from the left claw to the right one


def feeler(s):
    return [V((s * x, y, z + UP)) for x, y, z in ((.42, -2.05, 7.98), (.92, -2.5, 7.66), (1.5, -2.72, 7.7), (1.94, -2.62, 8.3), (2.06, -2.4, 9.2), (2.14, -2.1, 10.1), (2.6, -1.8, 10.92), (3.3, -1.6, 11.02), (3.62, -1.55, 10.55), (3.32, -1.55, 10.18), (3.0, -1.55, 10.4), (3.16, -1.55, 10.62))]
FR = [.17, .29, .25, .19, .16, .14, .122, .108, .095, .085, .07, .025]

BONES = {'root': ((0, 0, 0), (0, 0, 1), None)}
def _b(n, p, q, par): BONES[n] = (tuple(p), tuple(q), par)
_b('trolley', (0, 0, 1.6), (0, 0, 2.6), 'root')
for k, (x, y) in WHEEL.items(): _b('wheel_' + k, (x, y, WR_), (x, y - .6, WR_), 'trolley')
_b('platter', PLATE, PLATE + Z * .6, 'trolley'); _b('platter_lid', LID, LID + Z, 'trolley'); _b('bell', BELL, BELL + Z * .8, 'trolley'); _b('gravy', BOAT, BOAT + Z * .8, 'trolley')
_b('chest', (0, .2, 3.9), (0, .1, 5.9), 'trolley'); _b('head', (0, -.05, 6.75), (0, -.2, 8.3), 'chest'); _b('jaw', HINGE, (0, -2.0, 6.85 + UP), 'head')
_b('bib', (0, -1.55, 6.5), (0, -1.9, 5.3), 'chest'); _b('bib_roll', ROLL, ROLL + X * .8, 'chest')
for s, t in ((1, '_L'), (-1, '_R')):
    m = (lambda p: V(p)) if s > 0 else flip; c = (lambda p: V(p)) if s > 0 else tiny
    _b('stalk' + t, EB(s), EC(s), 'head'); _b('lid' + t, EC(s), EC(s) + V((0, -.5, .5)), 'stalk' + t)
    f = feeler(s); _b('feeler1' + t, f[0], f[3], 'head'); _b('feeler2' + t, f[3], f[5], 'feeler1' + t); _b('feeler3' + t, f[5], f[7], 'feeler2' + t)
    _b('arm1' + t, m(SH), m(EL), 'chest'); _b('arm2' + t, m(EL), m(KN), 'arm1' + t); _b('arm3' + t, m(KN), m(WR), 'arm2' + t); _b('claw' + t, m(WR), c(big((4.4, -.95, 7.4))), 'arm3' + t); _b('pincer' + t, c(PIN), c(big((3.4, -.95, 9.1))), 'claw' + t)
    _b('legs_F' + t[1], (s * 1.65, -.35, 4.35), (s * 2.6, -.4, 4.6), 'chest'); _b('legs_B' + t[1], (s * 1.6, .75, 4.35), (s * 2.6, .8, 4.6), 'chest')
_b('tail1', TAIL[0], TAIL[1], 'chest'); _b('tail2', TAIL[1], TAIL[3], 'tail1'); _b('tail3', TAIL[3], TAIL[4], 'tail2'); _b('fan', TAIL[5], (0, 8.0, 1.2), 'tail3')
_b('monocle', EC(-1) + V((0, -.98, -.05)), EC(-1) + V((0, -1.5, -.05)), 'head'); _b('napkin', flip((EL + KN) / 2 + Z * .5), flip((EL + KN) / 2 - Z * .4), 'arm2_R')
assert len(BONES) <= 45, len(BONES)
POINTS = {'Point_Hat': ('head', (0, -.25, 9.72)), 'Point_Foam': ('chest', (0, -1.3, 6.5)), 'Point_Globe': ('claw_L', tuple(big((4.5, -.95, 9.3)))), 'Point_Shirt': ('chest', (0, -1.95, 5.2))}


# ---------------------------------------------------------------- paint
def paints():
    p = {}
    def add(k, *a, **q):
        if DRAFT: q['wear'] = 0
        p[k] = Paint('LT ' + k, *a, **q); return p[k]
    def step(k, v, a, b): n = k.n('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; n.inputs[1].default_value = a; n.inputs[2].default_value = b; k.L(v, n.inputs[0]); return n.outputs[0]
    def freckles(k, scale, size, col, amount=1, where=None):
        v = k.n('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = scale; k.L(k.pos, v.inputs['Vector']); sp = k.n('ShaderNodeSeparateColor'); k.L(v.outputs[1], sp.inputs[0])
        f = k.math('MULTIPLY', step(k, k.math('SUBTRACT', k.math('MULTIPLY', sp.outputs[0], size), v.outputs[0]), 0, .02), amount); k.color = k.mix(f if where is None else k.math('MULTIPLY', f, where), k.color, rgb(col))
    def shell(n, c, deep, light, **q):
        k = add(n, c, .3, wear=.4, wear_col=light, grain=.7, ao=.7, bump=.1, bump_scale=2.2, **q); no = k.n('ShaderNodeSeparateXYZ'); k.L(k.nrm, no.inputs[0]); po = k.n('ShaderNodeSeparateXYZ'); k.L(k.pos, po.inputs[0])
        k.color = k.mix(k.math('MULTIPLY', step(k, no.outputs[2], .1, -.75), .55), k.color, rgb(light)); k.color = k.mix(k.math('MULTIPLY', step(k, no.outputs[1], .1, .9), .45), k.color, rgb(deep))
        freckles(k, 2.3, .3, 'ffd9a8', .92, step(k, no.outputs[2], -.35, .2)); freckles(k, 4.6, .22, 'ffd9a8', .85, step(k, no.outputs[2], -.1, .4)); return k
    shell('shell', 'e2321f', 'a81d17', 'ff7048'); shell('plate', 'a81d17', '7c1216', 'd8402a')
    add('fan', 'e2321f', .35, wear=.4, wear_col='ff7048', grain=.8, ao=.8)
    add('deep', '8c1518', .35, wear=0, grain=.6); add('horn', 'ffe2b4', .35, wear=.2, grain=.6); add('lip', 'b8241c', .3, wear=0, grain=.4, ao=.4)
    b = add('belly', 'ff3d8b', .5, wear=0, grain=.25, ao=.5); b.decal('sofa', projector('sofa', (0, -2.2, 5.1), X, Z, artwork.SOFA[0], artwork.SOFA[0], 4), .02); add('button', 'fffaf0', .3, wear=0, grain=.2, ao=.4)
    add('mouth', '3c0c14', .5, wear=0, grain=.3); add('tongue', 'f0806a', .35, wear=0, grain=.3); add('tooth', 'fff6e0', .22, wear=0, grain=.2, ao=.4)
    e = add('eye', 'fffaf0', .12, wear=0, grain=.05, ao=.2)
    for s in (-1, 1):
        q = EC(s); e.decal('iris', projector('ir%d' % s, (q.x - s * .06, q.y - ER, q.z - .1), X, Z, .98, .98, 1.2), .1)
        n = dizzy_way(s); e.decal('dizzy', projector('dz%d' % s, q + n * ER, Z.cross(n) if 0 else n.cross(Z) * -1, n.cross(Z.cross(n)) if 0 else (Z - n * n.z), 1.42, 1.42, 1.2), .1)
    for k in ('lid',): shell(k, 'c0261b', '8c1518', 'ff7048')
    add('gold', 'ffb02a', .26, .55, wear=.4, wear_col='fff0a8'); add('brass', 'f0921e', .26, .6, wear=.4, wear_col='ffe08a'); add('silver', 'cfd6de', .22, .6, wear=.35, wear_col='ffffff', grain=.35); add('steel', '93a2b3', .32, .55, wear=.4, wear_col='e8f0f8', grain=.5)
    add('navy', '1b3354', .5, wear=.4, wear_col='7f96ad'); add('tire', '1b3354', .7, wear=.3, wear_col='5f7a96', grain=.7); add('black', '161c2c', .5, wear=.25, wear_col='4a5a78', grain=.4)
    add('white', 'fffaf0', .75, wear=0, grain=.15, ao=.5); add('linen', 'fff2dc', .8, wear=0, grain=.3, ao=.6); add('under', 'd8c4b0', .9, wear=0, grain=.4, ao=.5); add('stripe', '2f6fc0', .8, wear=0, grain=.2, ao=.5)
    c = add('cloth', 'fff2dc', .8, wear=0, grain=.3, ao=.6)
    for s in (-1, 1): c.decal('crest', projector('cr%d' % s, (s * 3.1, .1, 2.72), (0, s, 0), Z, 3.0, 1.5, 1.2), .15)
    add('band', '2f7fe0', .42, wear=.4, wear_col='8cc4ff', grain=.4, ao=.4); add('plaster', 'e8a878', .7, wear=.3, wear_col='ffe0b8', grain=.5); add('gauze', 'fff0dc', .8, wear=0, grain=.3)
    add('leaf', '6cc02e', .5, wear=.3, wear_col='c8f07a', grain=1.4, ao=.8); add('leaf2', '3f9a2a', .5, wear=.3, wear_col='a8e060', grain=1.2, ao=.8); add('lemon', 'ffd21e', .45, wear=.2, grain=.5); add('pith', 'fff6cc', .5, wear=0, grain=.2); add('flesh', 'ffc400', .25, wear=0, grain=.5)
    add('butter', 'ffb014', .16, wear=0, grain=.5, ao=.3); add('glass', '1f7f74', .12, wear=.2, wear_col='8ce8d8', grain=.5); add('water', '3fb4e8', .08, wear=0, grain=.6, ao=.3); add('foam', 'f2fbff', .5, wear=0, grain=.2); add('chalk', 'e6f6ff', .3, wear=0, grain=.1, ao=0)
    ca = add('card', 'fff3da', .7, wear=0, grain=.1, ao=.25); ca.decal('card', projector('card', CARD, X, CUP, 2.9, 1.45, 1), .3)
    la = add('label', 'fff3da', .6, wear=0, grain=.1, ao=.2); la.decal('label', projector('label', BUCKET + V((.0, -.3, 1.45)), X, Z, .62, .62, 1), .1); la.decal('label', projector('label2', BUCKET + V((0, .3, 1.45)), -X, Z, .62, .62, 1), .1)
    return {k: v.finish() for k, v in p.items()}


def dizzy_way(s):
    """Where the spiral sits on the back of the eye: half a turn of the stalk brings it to the front."""
    ax = (EC(s) - EB(s)).normalized(); return Matrix.Rotation(pi, 3, ax) @ -Y
CARD = V((0, -5.0, 2.62)); CUP = V((0, -.1, 1)).normalized(); BUCKET = V((2.05, 3.2, ZT))


# ---------------------------------------------------------------- body
def chest_sdf():
    pr = [('+', ell((0, .15, 5.0), (1.95, 1.7, 1.7)), 0), ('+', ell((0, .12, 6.0), (2.0, 1.5, 1.0)), .8), ('+', ell((0, -.75, 4.95), (1.45, 1.15, 1.4)), .5), ('+', cone((0, 0, 6.4), (0, -.1, 7.1), 1.3, 1.15), .4)]
    for s in (-1, 1): pr.append(('+', ell((s * 1.8, -.1, 6.0), .66), .3))
    pr.append(('+', cone((0, .8, 4.7), (0, 1.5, 4.75), 1.35, 1.2), .4)); return pr


def head_sdf():
    u = UP; pr = [('+', ell((0, -.2, 8.1 + u), (1.88, 1.62, 1.38)), 0), ('+', ell((0, -1.3, 7.68 + u), (1.36, .98, .74)), .5), ('+', ell((0, -1.2, 7.0 + u), (1.14, 1.0, .52)), .3)]
    pr += [('+', cone((0, -1.7, 8.18 + u), (0, -2.95, 8.62 + u), .58, .3), .4), ('+', ell((0, -3.0, 8.62 + u), (.36, .33, .33)), .15)]          # the nose is held high
    pr.append(('+', chain([(0, -.95, 9.35 + u), (0, .1, 9.55 + u), (0, 1.05, 9.05 + u), (0, 1.4, 8.3 + u)], [.2, .27, .27, .2], .1), .45))
    for s in (-1, 1): pr += [('+', ell((s * 1.18, -.95, 7.6 + u), (.74, .78, .66)), .35), ('+', ell(EB(s) + V((0, 0, .02)), (.52, .52, .42)), .3), ('-', chain([(s * 1.55, -.15, 9.05 + u), (s * 1.98, -.1, 8.3 + u), (s * 1.8, -.2, 7.4 + u)], [.05, .13, .06], .05), .1), ('-', ell((s * .15, -3.27, 8.52 + u), (.08, .09, .07)), .05)]
    return pr


def smile(x): return 7.12 + UP - .15 * np.minimum(np.abs(x), 1.3) ** 2              # the mouth line: snooty, corners down
def fields(pr):
    def f(P):
        d = None
        for op, g, k in pr: e = g(P); d = e if d is None else smin(d, e, k) if op == '+' else smax(d, -e, k)
        return d
    return f
def cull(o, f, depth):
    """Removes the faces that lie deep inside another shape."""
    c = coords(o); d = f([c[:, 0], c[:, 1], c[:, 2]]); bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[q for q in bm.faces if all(d[v.index] < -depth for v in q.verts)], context='FACES'); bm.to_mesh(o.data); bm.free(); return o
def paintfaces(o, mt, test):
    o.data.materials.append(mt); k = len(o.data.materials) - 1
    for f in o.data.polygons:
        if test(f.center, f.normal): f.material_index = k
    return o


def body(M):
    h = .09 if DRAFT else .055; o = solid('LT_S0123_Chest', chest_sdf() + [('&', rbox((0, 0, 5.6), (4, 4, 2.0), .2), .15)], 950, M['shell'], h); put(o, 'chest'); out = [o]
    hd = head_sdf(); lo, hi = np.array((-2.3, -3.6, 6.7)), np.array((2.3, 1.9, 10.6)); ax, d = sculpt(hd, lo, hi, h); Q = np.meshgrid(*ax, indexing='ij', sparse=True); X_, Y_, Z_ = Q; zm = F(1) * smile(X_)
    inner = ell((0, -1.2, 7.12 + UP), (.98, .98, .42))(Q); up = smax(smax(d, -np.maximum(Z_ - zm - F(.02), Y_ + F(.45)), F(.08)), -inner, F(.08)); a = field_mesh('LT_S0123_Head', ax, up.astype(F), 2500, M['shell']); put(a, 'head')
    jw = smax(smax(d + F(.02), np.maximum(Z_ - zm + F(.0), Y_ + F(.5)), F(.1)), -inner, F(.08)); b = field_mesh('LT_S0123_Jaw', ax, jw.astype(F), 700, M['shell']); put(b, 'jaw')
    f = ell((0, -1.2, 7.12 + UP), (1.02, 1.02, .46))
    for q in (a, b): paintfaces(q, M['mouth'], lambda c, n: f([np.array([v]) for v in c])[0] < .02)
    out += [a, b]; hon = caster([a, b]); con = caster([o]); m = Mesh(); xs = np.linspace(-1.12, 1.12, 17)
    def lip(dz, r, bone, nm, mt, up=0):
        q = [hon((x, -1, float(smile(x)) + dz), -Y, -r * .25) for x in xs]; q = [p and p + Z * up for p in q]; m = Mesh(); m.tube([p for p in q if p], [r * (1 - .55 * abs(x / 1.12) ** 3) for x, p in zip(xs, q) if p], mt, 8, axis=Z); return put(m.build(nm), bone)
    out += [lip(.09, .11, 'head', 'LT_S0123_Lip_Up', M['shell']), lip(-.21, .19, 'jaw', 'LT_S012_Lip_Low', M['lip'], .11)]
    q = [hon((x, -1, 6.98 + UP + .3 * x * x), -Y, -.03) for x in np.linspace(-1.22, 1.22, 17)]; m = Mesh(); m.tube([p for p in q if p], [.17 * (1 - .5 * abs(i / 8 - 1) ** 3) for i, p in enumerate(q) if p], M['lip'], 8, axis=Z)          # in the end he smiles
    for i, s in ((0, -1), (-1, 1)): m.ball(q[i], .15, M['shell'], 8, 5)
    out.append(put(m.build('LT_S3_Smile'), 'jaw'))
    m = Mesh()
    for i in range(6): x = (i - 2.5) * .25; m.box((x, -1.93 + .32 * x * x, smile(x) + .13), (.115, .07, .13), M['tooth'], .04)
    out.append(put(m.build('LT_S0123_Teeth'), 'head')); m = Mesh(); m.ball((0, -1.2, 6.92 + UP), (.62, .75, .15), M['tongue'], 12, 6, (-.06, 0, 0)); out.append(put(m.build('LT_S0123_Tongue'), 'jaw'))
    m = Mesh()                                     # spines along the crown and the cheeks
    for y, r in ((-.55, .17), (.15, .2), (.8, .19), (1.3, .15)): p = hon((0, y, 8), Z if y < 1 else (0, .8, .6), -.04); m.lathe(p, (0, -.35, 1) if y < 1 else (0, .6, .8), [(0, r), (.2, r * .8), (.42, r * .3), (.48, 0)], M['horn'], 8)
    for s in (-1, 1):
        for x, y, z, r in ((1.6, -.7, 8.6, .13), (1.75, -.2, 8.9, .15)): p = hon((s * .3, y, z + UP), (s, -.1, .25), -.04); m.lathe(p, (s, -.35, .45), [(0, r), (.18, r * .8), (.36, r * .3), (.4, 0)], M['horn'], 8)
    out.append(put(m.build('LT_S0123_Spines'), 'head')); return out, hon, con


def around(con, z, a, lift):
    """A point on the chest at height z and angle a, counted from the front. +a goes to his left."""
    n = V((sin(a), -cos(a), 0)); p = con((n.x * .2, .1 + n.y * .2, z), n, lift); return p or V((n.x * 1.6, .1 + n.y * 1.6, z))


def front(M, con):
    """What everybody sees: shirt front, lapels, collar and bow tie. And what nobody may see: the pink belly."""
    out = []; p_ = artwork.SOFA[1]
    def tuft(x, z): a, b = (x + z - 5.1) / p_, (x - z + 5.1) / p_; return (abs(sin(pi * a)) * abs(sin(pi * b))) ** .55
    m = Mesh(); R, C = (15, 17) if DRAFT else (23, 25); g = []
    for i in range(R):
        v = i / (R - 1); z = 6.32 - 2.62 * v; r = []
        for j in range(C): u = j / (C - 1) * 2 - 1; a = u * 1.12 * (1 - .26 * (1 - v) ** 2); e = min(1, 5 * min(v, 1 - v, (1 - abs(u)) / 2 + 1e-6)); q = around(con, z, a, 0); n = V((sin(a), -cos(a), 0)); r.append(q + n * (-.05 + e * (.1 + .13 * tuft(q.x, z))))
        g.append(r)
    k = len(m.v); m.v += [q for r in g for q in r]
    for i in range(R - 1):
        for j in range(C - 1): m.face((k + i * C + j, k + (i + 1) * C + j, k + (i + 1) * C + j + 1, k + i * C + j + 1), M['belly'])
    for a in range(-4, 5):
        for b in range(-4, 5):
            x, z = (a + b) / 2 * p_, 5.1 + (a - b) / 2 * p_
            if 3.95 < z < 6.15 and abs(x) < 1.35: q = con((x, 0, z), -Y, .07); m.ball(q, (.1, .07, .1), M['button'], 7, 3)
    out.append(put(m.build('LT_S0123_Belly'), 'chest'))
    # the shirt front: starched, with pleats and three golden studs
    wide = lambda v: (.62 + .56 * min(1, v * 1.7) ** .8) * (1 - max(0, v - .86) ** 2 * 11)
    g = [[around(con, 6.62 - 2.82 * v + (.1 * (1 - u * u) if v > .9 else 0), u * wide(v), .27 + .025 * sin(u * 26) * (abs(u) > .3)) for u in np.linspace(-1, 1, 17)] for v in np.linspace(0, 1, 9)]
    m = Mesh(); e = sheet(m, g, M['white'], .09); m.tube(e, .055, M['linen'], 5, closed=True); m.tube([around(con, 6.6 - 2.72 * v, 0, .3) for v in np.linspace(0, 1, 9)], (.17, .03), M['linen'], 6, k=.6)
    for v in (.3, .54, .78): q = around(con, 6.6 - 2.72 * v, 0, .3); m.lathe(q, -Y, [(-.02, .15), (.06, .15), (.1, .09), (.13, .08), (.15, 0)], M['gold'], 10)
    out.append(put(m.build('LT_S012_Bib'), 'bib'))
    m = Mesh(); sp = [(ROLL + Y * cos(t) * (.12 + .045 * t) + Z * sin(t) * (.12 + .045 * t)) for t in np.linspace(0, 10, 22)]      # rolled up like a blind
    m.tube([ROLL - X * 1.0, ROLL + X * 1.0], .36, M['white'], 10, cap=True)
    for s in (-1, 1): m.tube([V((s * 1.02, q.y, q.z)) for q in [ROLL + (V((0, cos(t), sin(t))) * (.05 + .032 * t)) for t in np.linspace(0, 9.4, 11)]], .035, M['linen'], 5)
    m.tube([ROLL + V((x, -.36, -.1)) for x in (-1, 1)], (.05, .12), M['linen'], 5); out.append(put(m.build('LT_S012_Roll'), 'bib_roll'))
    m = Mesh()                                     # lapels: the edges of his shell, cut like a tailcoat
    for s in (-1, 1):
        g = []
        for v in np.linspace(0, 1, 9): z = 6.72 - 2.75 * v; a0 = 1.02 * wide(v) + .0; w = (.36 + .3 * bump01(v, .0, .42) + .12 * v) * (1 - .55 * max(0, v - .8) / .2); g.append([around(con, z - .12 * k * k, s * (a0 + w * k), .2 + .14 * sin(pi * min(1, k * 1.1)) - .12 * (k > .99)) for k in np.linspace(0, 1, 5)])
        if s < 0: g = [r[::-1] for r in g]
        e = sheet(m, g, M['plate'], .16)
    m.tube([around(con, 5.9, -1.35, .32) + V((-.1, .05, z)) for z in (-.02, .02)], .01, M['gold'], 5); out.append(put(m.build('LT_S0123_Lapels'), 'chest'))
    m = Mesh()                                     # collar with two folded corners
    ring = lambda z, r, k=1.: [V((sin(a) * r * 1.04, -.08 - cos(a) * r, z + .1 * cos(a) * -1)) for a in np.linspace(.13, tau - .13, 25)]
    g = [ring(6.62, 1.42), ring(6.85, 1.46), ring(7.12, 1.43)]; sheet(m, [r[::-1] for r in g], M['white'], .13)
    for s in (-1, 1): a = V((s * .2, -1.6, 6.98)); sheet(m, [[a + V((0, 0, .1)), a + V((s * .32, .02, .14)), a + V((s * .74, .18, .1))][::s], [a + V((s * .02, -.1, -.12)), a + V((s * .42, -.13, -.12)), a + V((s * .72, .0, -.06))][::s], [a + V((s * .06, -.17, -.32)), a + V((s * .3, -.22, -.38)), a + V((s * .5, -.12, -.28))][::s]], M['white'], .07)
    out.append(put(m.build('LT_S0123_Collar'), 'chest')); c = V((0, -1.92, 6.62))
    m = Mesh(); m.ball(c, (.25, .2, .27), M['black'], 12, 8, k=.8)                    # bow tie
    for s in (-1, 1): m.tube([c + V((s * .12, 0, 0)), c + V((s * .42, -.02, .02)), c + V((s * .85, .02, .04)), c + V((s * 1.12, .12, .05)), c + V((s * 1.18, .15, .05))], [(.17, .13), (.3, .19), (.46, .2), (.48, .13), (.42, .05)], M['black'], 12, axis=Z, k=.75); m.tube([c + V((s * .3, -.2, .03)), c + V((s * .75, -.2, .05))], (.035, .03), M['navy'], 5)
    out.append(put(m.build('LT_S01_Bow'), 'chest')); m = Mesh(); m.ball(c + V((0, .1, .1)), (.2, .16, .2), M['black'], 10, 6)      # untied
    for s, L in ((1, 2.0), (-1, 1.35)):
        P = [c + V((s * .1, .05, .08)), c + V((s * .55, -.08, -.02)), c + V((s * .72, -.2, -.5)), c + V((s * .62, -.32, -.5 - L * .4)), c + V((s * .74, -.34, -.5 - L * .8))]; q = curve(P, 4); m.tube(q, [(.06, .13)] + [(.05, .16 + .16 * i / len(q)) for i in range(1, len(q))], M['black'], 8, axis=Y, k=.7)
    out.append(put(m.build('LT_S23_Bow'), 'chest')); return out


def bump01(t, a, b): return sin(pi * min(1, max(0, (t - a) / (b - a))))


def back(M, con):
    """Overlapping plates over his back, like the tails of a coat."""
    m = Mesh()
    for i, (z1, z0) in enumerate(((6.75, 5.75), (5.95, 4.95), (5.15, 4.1))):
        g = [[around(con, z1 + (z0 - z1) * v - .16 * v * abs(sin((a - pi) * 2.5)), a, .05 + .22 * v ** .7) for a in np.linspace(1.72 + .06 * i, tau - 1.72 - .06 * i, 19)] for v in (0, .5, 1)]; e = sheet(m, [r[::-1] for r in g], M['plate'], .15); m.tube([p + V((0, 0, .0)) for p in g[-1]], .07, M['deep'], 5)
    return [put(m.build('LT_S0123_Back'), 'chest')]


def face(M, hon, con):
    out = []
    for s, t in ((1, '_L'), (-1, '_R')):
        e = EC(s); b = EB(s); ax = (e - b).normalized(); m = Mesh(); m.ball(e, ER, M['eye'], 18, 10, (pi / 2, 0, 0)); u = (X - ax * ax.x).normalized(); v = ax.cross(u); L = (e - b).length
        m.loft([(b + ax * d, u * r, v * r) for d, r in ((-.15, .42), (.02, .36), (.1, .33), (.22, .33), (.36, .4), (.5, .6), (.62, .77))], M['shell'], 14, False); m.tube([b + ax * .13 + (u * cos(a) + v * sin(a)) * .35 for a in np.linspace(0, tau, 13)[:-1]], .07, M['deep'], 6, closed=True)
        R = ER * 1.05; m.loft([(e - ax * sin(a) * R, u * cos(a) * R, v * cos(a) * R) for a in (.44, .8)], M['lid'], 16, False); m.tube([e - ax * sin(.44) * R + (u * cos(a) + v * sin(a)) * cos(.44) * R for a in np.linspace(0, tau, 17)[:-1]], .05, M['deep'], 5, closed=True); out.append(put(m.build('LT_S0123_Eye' + t), 'stalk' + t))
        m = Mesh(); R = ER * 1.09; q = V((s * -.1, -.3, 1)).normalized() if s > 0 else V((.06, -.1, 1)).normalized(); u = (X - q * q.x).normalized(); v = q.cross(u)       # heavy lids: he has seen better hotels
        rows = [(e + q * sin(a) * R, u * cos(a) * R if i < 6 else V(), v * cos(a) * R if i < 6 else V()) for i, a in enumerate([.16 + (pi / 2 - .16) * i / 6 for i in range(7)])]; m.loft(rows, M['lid'], 16, False); m.tube([e + q * sin(.16) * R + (u * cos(a) + v * sin(a)) * cos(.16) * R for a in np.linspace(0, tau, 19)[:-1]], .062, M['deep'], 5, closed=True)
        c = e + q * R * .5; w = [c + u * x * .84 + v * (-1 * sqrt(max(0, 1 - (x * .85) ** 2)) * .84) * (1 if v.y > 0 else -1) + q * (.16 - .16 * abs(x) ** 2 + (.1 * x * -s if s < 0 else .02 * x)) for x in np.linspace(-1, 1, 9)]; m.tube(w, [.05, .1, .13, .15, .155, .15, .13, .1, .05], M['deep'], 7); out.append(put(m.build('LT_S0123_Lid' + t), 'lid' + t))
        for code, kink in ((('S0123', 0),) if s > 0 else (('S01', 0), ('S23', 1))):
            P = feeler(s)
            if kink: a = P[4]; P = P[:5] + [a + V((-.0, .15, .7)), a + V((-.5, .1, .95)), a + V((-1.1, -.1, .45)), a + V((-1.55, -.15, -.35)), a + V((-1.85, -.1, -.95)), a + V((-2.2, -.05, -1.0)), a + V((-2.15, -.05, -.75))]
            q = curve([(*p, r) for p, r in zip(P, FR)], 3); m = Mesh(); m.tube([a[:3] for a in q], [a[3] for a in q], M['plate'], 7, cap=True); n = len(q); tt = np.repeat(np.linspace(0, len(P) - 1, n), 7)[:len(m.v)]; tt = np.pad(tt, (0, len(m.v) - len(tt)), 'edge')
            for i in range(5, n - 8, 4): a, b = V(q[i][:3]), V(q[i + 1][:3]); k0 = len(m.v); d = (b - a).normalized(); m.lathe(a, d, [(-.05, q[i][3] * .9), (-.03, q[i][3] * 1.22), (.05, q[i][3] * 1.22), (.07, q[i][3] * .9)], M['horn'], 7, cap=False); tt = np.concatenate([tt, np.full(len(m.v) - k0, i / (n - 1) * (len(P) - 1))])
            if kink: a = V(q[15][:3]); k0 = len(m.v); m.lathe(a - Z * .2, (-.15, 0, 1), [(0, .2), (.02, .27), (.42, .27), (.44, .2)], M['plaster'], 10); tt = np.concatenate([tt, np.full(len(m.v) - k0, 4.6)])
            o = m.build('LT_%s_Feeler%s' % (code, t)); w2, w3 = st(tt, 2.3, 3.7), st(tt, 4.4, 5.8); put(o, {'feeler1' + t: 1 - w2, 'feeler2' + t: w2 * (1 - w3), 'feeler3' + t: w3}); out.append(o)
    c = V(BONES['monocle'][0]); m = Mesh(); R = .76; n = 20       # monocle
    m.tube([c + V((cos(a) * R, 0, sin(a) * R)) for a in np.linspace(0, tau, n + 1)[:-1]], (.085, .1), M['gold'], 6, axis=Y, closed=True); m.lathe(c + V((-R - .02, 0, -.1)), -X, [(0, .09), (.12, .09), (.14, 0)], M['gold'], 8)
    out.append(put(m.build('LT_S0123_Monocle'), 'monocle')); m = Mesh()
    for a, L in ((.0, .5), (.14, .26)): d = V((.7, 0, .72)).normalized(); q = c + V((-.42 + a * .9, -.03, .28 + a * -1.0)); m.tube([q - d * L * .5, q + d * L * .5], [(.045, .012)] * 2, M['chalk'], 6, axis=Y.cross(d))
    out.append(put(m.build('LT_S0_Glint'), 'monocle')); m = Mesh(); h = c + V((.2, -.02, -.22)); r = random.Random(5)
    for i in range(7):
        a = tau * i / 7 + r.uniform(-.2, .2); P = [h]; q = h
        for j in range(1, 5):
            d = V((cos(a + r.uniform(-.35, .35)), 0, sin(a + r.uniform(-.35, .35)))); q = q + d * .24
            if (q - c).length > R - .06: q = c + (q - c).normalized() * (R - .05); P.append(q); break
            P.append(q)
        m.tube(P, [.032] * (len(P) - 1) + [.014], M['chalk'], 5)
    m.tube([h + V((cos(a), 0, sin(a))) * .2 for a in np.linspace(0, tau, 8)[:-1]], .022, M['chalk'], 4, closed=True); out.append(put(m.build('LT_S123_Crack'), 'monocle'))
    a = c + V((-R - .14, 0, -.12)); b = around(con, 6.1, -1.12, .42); m = Mesh(); P = curve([a, a + V((-.28, -.3, -.9)), a.lerp(b, .55) + V((-.55, -.75, -.35)), b + V((-.12, -.3, -.1)), b], 4); tt = []      # its chain
    for i in range(len(P) - 1):
        p, q = V(P[i]), V(P[i + 1]); d = (q - p).normalized(); sd = d.cross(Y if i % 2 else X).normalized(); k0 = len(m.v); L = (q - p).length; m.tube([p.lerp(q, .5) + d * cos(w) * L * .72 + sd * sin(w) * .12 for w in np.linspace(0, tau, 7)[:-1]], .045, M['gold'], 4, closed=True); tt += [i / (len(P) - 2)] * (len(m.v) - k0)
    m.lathe(b, (b - V((0, .1, 6.1))).normalized(), [(-.1, .13), (.05, .13), (.09, 0)], M['gold'], 10); tt += [1] * (len(m.v) - len(tt)); w = st(np.array(tt, F), 0, 1); o = m.build('LT_S0123_Chain'); put(o, {'monocle': 1 - w, 'chest': w}); out.append(o); return out


# ---------------------------------------------------------------- arms, claws, legs, tail
def claw_sdf(): return [('+', ell((4.42, -.95, 6.95), (1.32, .98, 1.3)), 0), ('+', cone((4.3, -.95, 5.75), (4.4, -.95, 6.6), .6, 1.0), .4), ('+', chain([(4.9, -.95, 7.3), (5.22, -.95, 8.25), (5.12, -.95, 9.1), (4.72, -1.0, 9.8)], [1.02, .84, .58, .17], .3), .35), ('-', ell((3.6, -.95, 8.05), (.72, .74, .72)), .15)]
def pincer_sdf(): return [('+', chain([(3.74, -.95, 7.62), (3.38, -.95, 8.4), (3.46, -.95, 9.1), (4.12, -1.0, 9.72)], [.64, .62, .45, .14], .25), 0)]


def limbs(M):
    out = []; h = .1 if DRAFT else .06; L = {}
    def seg(n, a, b, r0, r1, bone):
        o = solid(n, [('+', cone(a, b, r0, r1), 0), ('+', ell(V(a).lerp(V(b), .45), (r0 * 1.06,) * 3), .3)], 300, M['shell'], h); m = Mesh(); d = (V(b) - V(a)).normalized(); m.lathe(V(b) - d * r1 * .62, d, [(-.1, r1 * .7), (-.12, r1 * 1.08), (.1, r1 * 1.12), (.12, r1 * .7)], M['plate'], 16, cap=False)
        L[n] = put(join(n, [o, m.build('x')]), bone)
    seg('LT_S0123_Arm1_L', SH, EL, .6, .62, 'arm1_L'); seg('LT_S0123_Arm2_L', EL, KN, .6, .56, 'arm2_L'); seg('LT_S0123_Arm3_L', KN, WR, .54, .5, 'arm3_L')
    d = (WR - KN).normalized(); m = Mesh(); m.lathe(WR - d * .42, d, [(0, .56), (.0, .76), (.5, .8), (.54, .72), (.5, .6)], M['white'], 16, cap=False); m.tube([WR - d * .3 + r for r in ring_(d, .775, 16)], .035, M['linen'], 4, closed=True); q = WR - d * .12 + (-Y - d * -d.y).normalized() * .78; m.lathe(q, (0, -1, .3), [(0, .14), (.08, .14), (.12, .07), (.13, 0)], M['gold'], 10); L['cuff'] = put(m.build('LT_S0123_Cuff_L'), 'arm3_L')
    o = solid('LT_S0123_Claw_L', claw_sdf(), 1350, M['shell'], h); m = Mesh(); on = caster([o])
    for x, z, dx, dz, r in ((5.8, 6.9, 1, -.1, .17), (6.0, 7.6, 1, .1, .19), (6.05, 9.0, 1, .35, .14), (5.55, 9.5, 1, .8, .12)): p = on((4.6, -.95, z), (dx, 0, dz), -.05, 4); p and m.lathe(p, (dx, 0, dz + .4), [(0, r), (.14, r * .85), (.32, r * .3), (.36, 0)], M['horn'], 8)
    for z, r in ((8.35, .15), (8.75, .17), (9.12, .14), (9.42, .1)): p = on((5.3, -.95, z), (-1, 0, .1), -.05, 1.2); p and m.ball(p, (r * 1.1, r * 1.6, r), M['horn'], 8, 5)
    g = [[on((4.4 + sin(a) * .1, -.95 - cos(a) * .1, z), (sin(a), -cos(a), 0), .02 + lf, 4) for a in np.linspace(0, tau, 21)] for z, lf in ((6.02, .05), (6.3, .13), (6.62, .14), (6.68, .02))]; m.loft_grid = None
    for r in (g[1], g[2]): pass
    k = len(m.v); m.v += [p for r in g for p in r[:-1]]; n = 20
    for i in range(3):
        for j in range(n): m.face((k + i * n + j, k + i * n + (j + 1) % n, k + (i + 1) * n + (j + 1) % n, k + (i + 1) * n + j), M['plate'])
    L['claw'] = put(join('LT_S0123_Claw_L', [o, m.build('x')]), 'claw_L'); L['claw_on'] = on
    o = solid('LT_S0123_Pincer_L', pincer_sdf(), 520, M['shell'], h); m = Mesh(); on2 = caster([o])
    for z, r in ((8.55, .15), (8.95, .16), (9.28, .11)): p = on2((3.4, -.95, z), (1, 0, .1), -.05, 2); p and m.ball(p, (r * 1.1, r * 1.6, r), M['horn'], 8, 5)
    for z, r in ((8.1, .15), (8.7, .15), (9.25, .11)): p = on2((3.5, -.95, z), (-1, 0, .1), -.05, 2); p and m.lathe(p, (-1, 0, .5), [(0, r), (.14, r * .85), (.3, r * .3), (.33, 0)], M['horn'], 8)
    m.lathe(PIN0 + V((-.08, -.62, -.05)), -Y, [(0, .3), (.08, .3), (.13, .2), (.16, .0)], M['plate'], 12); L['pincer'] = put(join('LT_S0123_Pincer_L', [o, m.build('x')]), 'pincer_L')
    def loop(cx0, r0, cx1, r1, n=9): return [V((cx1 + cos(a) * r1, -.95 + sin(a) * r1, 0)) for a in np.linspace(-pi / 2, pi / 2, n)] + [V((cx0 + cos(a) * r0, -.95 + sin(a) * r0, 0)) for a in np.linspace(pi / 2, 1.5 * pi, n)]
    m = Mesh(); z = 8.42; P = [p + Z * (z + .05 * sin(i * 1.3) + .1 * (p.x - 4.4)) for i, p in enumerate(loop(3.38, .7, 5.22, .9))]; m.tube(P, (.3, .085), M['band'], 8, axis=Z, k=.55, closed=True)
    for dz in (-.2, .2): m.tube([p + Z * dz + (p - V((4.4, -.95, p.z))).normalized() * .07 for p in P], .045, M['band'], 4, closed=True)
    o = m.build('LT_S0_Band_L'); x = coords(o)[:, 0]; w = 1 - st(x, 3.7, 4.9); L['band'] = put(o, {'pincer_L': w, 'claw_L': 1 - w})
    n_ = V((.1, -1, .1)).normalized(); L['plaster'] = plaster('LT_S123_Plaster_Claw', L['claw_on'], (4.75, -1.0, 7.15), n_, .62, 'claw_L', M)
    for k in ('claw', 'pincer', 'band', 'plaster'): L[k].data.transform(Matrix.Translation(WR) @ Matrix.Scale(BIG, 4) @ Matrix.Translation(-WR))
    m = Mesh()                                     # five little legs on this side
    legs = {'legs_FL': Mesh(), 'legs_BL': Mesh()}
    for i in range(5):
        y = -.95 + .47 * i; b = V((1.35 + .32 * sin(pi * (i + .8) / 5.6), y, 4.35)); f = -.3 + .16 * i; m = legs['legs_FL' if i < 3 else 'legs_BL']; q = curve([(*b, .2), (*(b + V((.72, f * 1.2, .62))), .21), (*(b + V((1.4, f * 2.6, .42))), .19), (*(b + V((1.78, f * 3.5, -.28))), .14), (*(b + V((1.86, f * 3.8, -.82))), .03)], 2); m.tube([a[:3] for a in q], [a[3] for a in q], M['shell'], 7); a = V(q[4][:3]); m.ball(a, .24, M['plate'], 8, 5); m.tube([V(q[-3][:3]), V(q[-2][:3]), V(q[-1][:3]) + V((.02, 0, -.12))], [.14, .1, .02], M['horn'], 6)
    for k, m in legs.items(): L[k] = put(m.build('LT_S0123_%s' % ('LegsF_L' if 'F' in k else 'LegsB_L')), k)
    return L


def ring_(d, r, n): u = (X - d * d.x).normalized(); v = d.cross(u); return [(u * cos(a) + v * sin(a)) * r for a in np.linspace(0, tau, n + 1)[:-1]]


def mirrored():
    """The right side is a copy of the left one, with a smaller claw, and three wheels are the same. Copied after baking, this saves a good part of the picture."""
    out = []; pick = lambda *k: [o for o in list(D.objects) if o.type == 'MESH' and o.name.startswith('LT_S') and any(q in o.name for q in k)]
    for o in pick('Arm1_L', 'Arm2_L', 'Arm3_L', 'Cuff_L', 'Claw_L', 'Pincer_L', 'Band_L', 'LegsF_L', 'LegsB_L', 'Wheel_RL', 'Fork_RL'):
        q = mirror(o, o.name[:-1] + 'R')
        if 'Band' in q.name: q.name = q.name.replace('S0_', 'S01_')
        for g in q.vertex_groups: g.name = g.name[:-1] + 'R' if g.name != 'trolley' else 'trolley'
        if any(k in q.name for k in ('Claw', 'Pincer', 'Band')): w = flip(WR); q.data.transform(Matrix.Translation(w) @ Matrix.Scale(SMALL, 4) @ Matrix.Translation(-w))
        out.append(q)
        if q.name.endswith('RR'):
            c = q.copy(); c.data = q.data.copy(); c.name = q.name[:-2] + 'FR'; bpy.context.scene.collection.objects.link(c); c.data.transform(Matrix.Translation((0, WHEEL['FR'][1] - WHEEL['RR'][1], 0))); out.append(c)
            for g in c.vertex_groups: g.name = g.name.replace('RR', 'FR')
    return out


def tail(M):
    P = [V(p) for p in curve(TAIL, 8)]; n = len(P); out = []; cuts = np.linspace(2, n - 1, 7); m = Mesh(); vs = []
    def at(t): i = min(int(t), n - 2); f = t - i; p = P[i].lerp(P[i + 1], f); d = (P[min(i + 2, n - 1)] - P[max(i - 1, 0)]).normalized(); return p, d, d.cross(X).normalized() * -1
    for i in range(6):
        a, b = cuts[i], cuts[i + 1] + (1.3 if i < 5 else .2); u = i / 6; w0, h0 = 1.36 * (1 - .42 * u), 1.0 * (1 - .4 * u); k0 = len(m.v); rows = []
        for t, r in ((0, .86), (.12, .97), (.55, 1.04), (.86, 1.1), (1, 1.1), (1.0, .96)): p, d, up = at(a + (b - a) * t); up = up if up.z > 0 or up.y > 0 else -up; rows.append((p, X * w0 * r, up * h0 * r))
        m.loft(rows[:5], M['shell'], 14, False, .92); p, d, up = at(b - .5); up = up if up.z > 0 or up.y > 0 else -up; m.loft([(rows[4][0], rows[4][1] * .97, rows[4][2] * .97), (p, V(), V())], M['deep'], 14, False, .92); p, d, up = at(a + (b - a) * .93); up = up if up.z > 0 or up.y > 0 else -up; q = [p + X * cos(t) * w0 * 1.11 + up * sin(t) * h0 * 1.11 for t in np.linspace(-.35, pi + .35, 13)]; m.tube(q, [(.16, .05)] * 13, M['plate'], 6, axis=d)
        for s in (-1, 1): q = p + X * s * w0 * 1.03 - up * h0 * .3 - d * .1; m.tube([q - d * .25, q + X * s * .2 - up * .2, q + X * s * .28 - up * .55 + d * .15], [(.3, .16), (.24, .13), (.02, .02)], M['plate'], 7, axis=d)
        m.lathe(p + up * h0 * 1.05 - d * .15, (up + d * .5), [(0, .15), (.18, .11), (.34, 0)], M['horn'], 6)
        vs += [('tail1', 'tail1', 'tail2', 'tail2', 'tail3', 'tail3')[i]] * (len(m.v) - k0)
    o = m.build('LT_S0123_Tail'); w = np.array(vs); put(o, {b: (w == b).astype(float) for b in ('tail1', 'tail2', 'tail3')}); out.append(o)
    m = Mesh(); c, d, up = at(n - 1.05); up = up if up.z > 0 or up.y > 0 else -up       # the fan, pleated like a napkin
    for i in range(5):
        a = (i - 2) * .6; dr = (d * cos(a) + X * sin(a)).normalized(); sd = (X * cos(a) - d * sin(a)).normalized(); L = 2.25 if i == 2 else 2.4 - .15 * abs(i - 2); g = []; lay = (.1 if i % 2 else 0) - .06 * abs(i - 2)
        for v in (.08, .4, .78, 1.0):
            wd = .8 * v ** .75 * (1 - .18 * (v > .95)); g.append([c + dr * (L * v * (1 - .1 * (2 * k / 8 - 1) ** 2)) + sd * wd * (2 * k / 8 - 1) + up * ((.13 if k % 2 else -.07) * v + .62 * v * v + lay) for k in range(9)])
        k0 = len(m.f); sheet(m, g, M['fan'], .1, M['fan']); e = [*g[-1]]; m.tube(e, .1, M['horn'], 6)
        m.tube([c + dr * L * v + up * (.13 + .62 * v * v + lay) for v in (.1, .4, .75)], [.13, .1, .03], M['plate'], 6)
    m.ball(c, (.62, .5, .42), M['plate'], 12, 7); out.append(put(m.build('LT_S0123_Fan'), 'fan')); return out


def napkin(M):
    """Over his right arm, as a waiter would wear it."""
    a, b = flip(EL), flip(KN); d = (b - a).normalized(); c = a.lerp(b, .5); sd = V((d.y, -d.x, 0)).normalized(); sd = sd if sd.y < 0 else -sd; g = []; N = 15
    for v in np.linspace(-1, 1, N):
        r = []
        for u in np.linspace(-1, 1, 11):
            f = .07 * sin(u * 7.5 + (1 if v > 0 else 0)) * min(1, abs(v) * 1.6); w = .62 + .16 * abs(v)
            if abs(v) < .34: t = v / .34 * pi / 2; q = sd * sin(-t) * .74 + Z * cos(t) * .74
            else: q = sd * (-1 if v > 0 else 1) * (.76 + f + .12 * (abs(v) - .34)) - Z * ((abs(v) - .34) / .66 * (1.75 if v < 0 else 1.35) + .06 * sin(u * 9))
            r.append(c + d * u * w + q)
        g.append(r)
    m = Mesh(); k = len(m.f); sheet(m, g, M['white'], .08); s = M['stripe']; mi = m.mi(s)
    for i in range(N - 1):
        if i in (1, 3, N - 3):
            for j in range(10):
                for q in (0, 1): m.m[k + (i * 10 + j) * 2 + q] = mi
    return [put(m.build('LT_S0123_Napkin'), 'napkin')]


# ---------------------------------------------------------------- trolley
def oval(hx, hy, r, n=9):
    """Points around a table with round corners, starting at the back."""
    out = []
    for cx, cy, a0 in ((hx - r, hy - r, 0), (-(hx - r), hy - r, pi / 2), (-(hx - r), -(hy - r), pi), (hx - r, -(hy - r), 1.5 * pi)): out += [(cx + r * cos(a0 + pi / 2 * i / (n - 1)), cy + r * sin(a0 + pi / 2 * i / (n - 1))) for i in range(n)]
    return out


def evenly(P, n):
    """n points at equal distances along a closed line, with outward normals."""
    P = [np.array(p) for p in P]; P.append(P[0]); L = np.cumsum([0] + [np.linalg.norm(b - a) for a, b in zip(P, P[1:])]); out = []
    for i in range(n): s = L[-1] * i / n; k = min(int(np.searchsorted(L, s, 'right')) - 1, len(P) - 2); f = (s - L[k]) / max(1e-9, L[k + 1] - L[k]); p = P[k] + (P[k + 1] - P[k]) * f; out.append(p)
    return [(p, (lambda t: np.array((t[1], -t[0])) / np.linalg.norm(t))(out[(i + 1) % n] - out[i - 1])) for i, p in enumerate(out)]


def cloth(M):
    out = []; n = 96; E = evenly(oval(2.98, 4.48, .55), n); lobes = 24; V_ = (0, .1, .5, 1)
    def hem(i): return .13 * abs(sin(pi * lobes * i / n)) ** .7
    def P(i, v): (x, y), (nx, ny) = E[i % n]; f = .5 + .5 * sin(tau * lobes / 2 * i / n); o = .05 + v * (.07 + .17 * f); return V((x + nx * o, y + ny * o, ZT + .02 - (.93 + hem(i)) * v - .05 * (v > .05)))
    def tears(i, v):      # places where step 1 has lost some cloth
        for c, w, hgt in ((78, 6, .75), (100, 4, .55), (36, 7, .7)):
            c, w = c * n / 120, w * n / 120; a = 1 - abs(i + .5 - c) / w
            if a > 0 and v > 1 - hgt * a - .1: return True
        return False
    for code in ('S0', 'S123'):
        m = Mesh(); k = len(m.v); R = len(V_)
        for s in (0, 1): m.v += [P(i, v) - V((*E[i][1], 0)) * .07 * s for v in V_ for i in range(n)]
        q = lambda j, i, s: k + s * R * n + j * n + i % n
        live = lambda j, i: 0 <= j < R - 1 and not (code != 'S0' and tears(i % n, (V_[j] + V_[j + 1]) / 2))
        for j in range(R - 1):
            for i in range(n):
                if not live(j, i): continue
                m.face((q(j, i, 0), q(j, i + 1, 0), q(j + 1, i + 1, 0), q(j + 1, i, 0))[::-1], M['cloth']); m.face((q(j, i, 1), q(j, i + 1, 1), q(j + 1, i + 1, 1), q(j + 1, i, 1)), M['under'])
                if not live(j + 1, i): m.face((q(j + 1, i, 0), q(j + 1, i + 1, 0), q(j + 1, i + 1, 1), q(j + 1, i, 1))[::-1], M['linen'])
                for dj, a in ((-1, i), (1, i + 1)):
                    if not live(j, i + dj): m.face((q(j, a, 0), q(j + 1, a, 0), q(j + 1, a, 1), q(j, a, 1))[::-dj], M['linen'])
        c0 = len(m.v); m.v.append(V((0, 0, ZT + .02))); [m.face((q(0, i, 0), q(0, i + 1, 0), c0), M['cloth']) for i in range(n)]
        run = []                                   # golden trim along the scallops
        for i in range(n + 1):
            if live(R - 2, i) and i < n: run.append(P(i, 1)); continue
            if len(run) > 1: m.tube(run + ([P(i, 1)]), .065, M['gold'], 3, closed=False)
            run = []
        if code != 'S0': p = P(int(60 * n / 120), .45); 
        out.append(put(m.build('LT_%s_Cloth' % code), 'trolley'))
    m = Mesh()                                     # step 1 and later: a patch, sewn on in a hurry
    p = V((0, 0, 0)); i = int(48 * n / 120); a = P(i, .5); nn = V((*E[i][1], 0)); t = nn.cross(Z)
    for s_, col in ((.0, 'stripe'),): m.box(a + nn * .1, (.05, .36, .3), M[col], .03, (.12, 0, 0)); [m.box(a + nn * .15 + Y * y + Z * z, (.02, .06 if abs(z) > .1 else .02, .02 if abs(z) > .1 else .06), M['white'], .01) for y, z in ((-.3, .2), (0, .3), (.3, .25), (-.3, -.25), (0, -.3), (.3, -.2), (-.36, 0), (.36, 0))]
    out.append(put(m.build('LT_S123_Patch'), 'trolley')); return out


def wheel(M, name, x, y, bone, bad=False):
    m = Mesh(); R, w = WR_, .37; m.lathe((x, y, R), X, [(-w * .8, R * .55), (-w, R * .72), (-w, R * .88), (-w * .72, R), (-.06, R), (0, R * .93), (.06, R), (w * .72, R), (w, R * .88), (w, R * .72), (w * .8, R * .55)], M['tire'], 20)
    for s in (1 if x > 0 else -1,):
        m.lathe((x + s * w * .74, y, R), X * s, [(0, R * .56), (.07, R * .56), (.09, R * .48), (.02, R * .42)], M['silver'], 18, cap=False); m.lathe((x + s * w * .7, y, R), X * s, [(0, R * .44), (.05, R * .42), (.08, R * .24), (.2, R * .22), (.25, R * .13), (.26, 0)], M['gold'], 12)
        for i in range(5): a = tau * i / 5 + .3; m.bolt((x + s * (w * .7 + .06), y + cos(a) * R * .33, R + sin(a) * R * .33), X * s, .05, M['navy'])
    if bad: a = V((x, y - .05, R * 2)); m.box(a + Z * -.02, (.34, .24, .05), M['gauze'], .03, (.06, 0, .5)); m.box(a + V((0, .0, .0)), (.2, .34, .05), M['plaster'], .03, (.06, 0, -.6))
    return pivot(put(m.build(name), bone), (0, 0, 0))


def fork(M, name, x, y, broken=False):
    m = Mesh()
    for s in (-1, 1):
        if broken and s < 0: continue
        q = [(x + s * .5, y, 1.62), (x + s * .52, y, 1.2), (x + s * .52, y, WR_)] if not broken else [(x + .5, y, 1.62), (x + .52, y - .05, 1.2), (x + .42, y - .2, .75), (x + .2, y - .3, .32), (x + .15, y - .32, .06)]; m.tube(q, [(.36, .06), (.26, .055), (.2, .05)] if not broken else [(.36, .06), (.28, .06), (.25, .06), (.22, .06), (.2, .07)], M['steel'], 8, axis=Y, k=.8)
        if not broken: m.lathe((x + s * .55, y, WR_), X * s, [(0, .17), (.06, .17), (.12, .1), (.13, 0)], M['gold'], 10)
    m.box((x, y, 1.6), (.6, .42, .07), M['steel'], .04); m.lathe((x, y, 1.62), Z, [(0, .34), (.12, .34), (.16, .2), (.22, .2)], M['gold'], 14)
    if broken: m.tube([(x + .5, y - .22, .42), (x + .1, y - .28, .3), (x - .62, y - .25, .1)], [.09, .09, .09], M['steel'], 8); m.lathe((x - .6, y - .25, .11), -X, [(0, .15), (.09, .15), (.1, 0)], M['gold'], 8); m.tube([(x + .5, y - .1, 1.05), (x + .46, y - .16, .88)], .22, M['gauze'], 10)
    return put(m.build(name), 'trolley')


def trolley(M):
    out = []; m = Mesh()
    P = oval(2.72, 4.2, .5, 5); n = len(P); rows = [(1.68, .0), (1.72, .07), (1.98, .07), (2.02, 0)]; E = evenly(oval(2.72, 4.2, .5), 30)      # chassis: a silver tray with a golden line and a navy bumper all around
    m.loft([(V((0, 0, z)), V((0, 0, 0)), V()) for z in ()] or [(V((0, 0, 1.7)), X * 2.72, Y * 4.2), (V((0, 0, 1.78)), X * 2.8, Y * 4.28), (V((0, 0, 2.0)), X * 2.8, Y * 4.28), (V((0, 0, 2.06)), X * 2.7, Y * 4.2)], M['silver'], 32, True, .22)
    m.tube([V((*p, 1.86)) + V((*q, 0)) * .16 for p, q in E], (.16, .1), M['navy'], 6, axis=Z, closed=True); m.tube([V((*p, 2.08)) + V((*q, 0)) * .09 for p, q in E], .055, M['gold'], 3, closed=True)
    for sx in (-1, 1):
        for sy in (-1, 1): m.ball((sx * 2.72, sy * 4.2, 1.86), (.36, .36, .27), M['navy'], 8, 5); m.tube([(sx * 2.62, sy * 4.05, 2.0), (sx * 2.62, sy * 4.05, 3.1)], .15, M['silver'], 10); m.lathe((sx * 2.62, sy * 4.05, 2.02), Z, [(0, .24), (.1, .24), (.16, .16)], M['gold'], 10)
    out.append(put(m.build('LT_S0123_Chassis'), 'trolley')); m = Mesh()
    E = evenly(oval(2.86, 4.36, .5), 40); U = sorted([p for p, q in E if p[1] < 3.2 or abs(p[0]) > 2.6], key=lambda p: math.atan2(p[0], -p[1])); rail = [V((p[0], p[1], ZT + .52)) for p in U]; rail = [V((*rail[0].xy, ZT + .08))] + rail + [V((*rail[-1].xy, ZT + .08))]; m.tube(rail, .085, M['gold'], 6)     # gallery rail, open at the back
    for i in range(2, len(rail) - 1, 3): p = rail[i]; m.lathe((p.x, p.y, ZT), Z, [(0, .13), (.07, .12), (.1, .055), (.24, .1), (.5, .055)], M['silver'], 7, cap=False)
    for q in (rail[1], rail[-2]): m.ball(q + Z * .06, .15, M['gold'], 10, 6)
    out.append(put(m.build('LT_S0123_Rail'), 'trolley')); m = Mesh()
    for s in (-1, 1): m.tube(curve([(s * 2.5, 4.3, 2.75), (s * 2.5, 4.9, 2.78), (s * 2.42, 5.35, 2.68), (s * 2.1, 5.5, 2.62)], 2), .13, M['silver'], 7); m.ball((s * 2.5, 4.35, 2.75), .22, M['gold'], 10, 6); m.lathe((s * 1.75, 5.52, 2.6), X * -s, [(0, .2), (.1, .2), (.14, .15)], M['gold'], 10)
    m.tube([(x, 5.52, 2.6) for x in (-2.15, -1, 0, 1, 2.15)], .15, M['navy'], 10); out.append(put(m.build('LT_S0123_Handle'), 'trolley'))
    m = Mesh(); y_ = CUP.cross(X); f = X.cross(CUP); f = f if f.y < 0 else -f; g = [[CARD + X * x * 1.45 + CUP * z * .725 for x in np.linspace(-1, 1, 7)] for z in (1, 0, -1)]; k = len(m.f); sheet(m, g, M['card'], .1, M['linen']); m.tube([CARD + X * x * 1.47 + CUP * z * .745 - f * .02 for x, z in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0))], .06, M['gold'], 6, closed=True)
    for s in (-1, 1): a = CARD + X * s * 1.1 + CUP * .74; b = V((s * 1.1, -4.42, ZT + .52)); m.tube([a, a.lerp(b, .5) + V((0, -.1, .0)), b], .045, M['gold'], 5); m.lathe(a + f * .03, f, [(0, .1), (.06, .1), (.08, 0)], M['gold'], 8)
    out.append(put(m.build('LT_S0123_Card'), 'trolley'))
    for k in ('FL', 'RL'): c = 'S01' if k == 'FL' else 'S0123'; out += [wheel(M, 'LT_%s_Wheel_%s' % (c, k), *WHEEL[k], 'wheel_' + k, k == 'FL'), fork(M, 'LT_%s_Fork_%s' % (c, k), *WHEEL[k])]
    out.append(fork(M, 'LT_S23_Fork_FL', *WHEEL['FL'], True)); return out


def table(M):
    """Everything that stands on the tablecloth."""
    out = []; m = Mesh(); c = PLATE; ov = lambda r: (X * r * 1.06, Y * r)
    m.loft([(c + Z * z, *ov(r)) for z, r in ((.02, 1.6), (.04, 1.75), (.12, 1.8), (.2, 2.1), (.3, 2.5), (.38, 2.58), (.4, 2.5), (.3, 2.05), (.22, 1.75), (.2, .0))], M['silver'], 28, True); m.tube([c + Z * .38 + X * cos(a) * 2.68 + Y * sin(a) * 2.54 for a in np.linspace(0, tau, 29)[:-1]], .065, M['gold'], 5, closed=True); out.append(put(m.build('LT_S0123_Platter'), 'platter'))
    m = Mesh(); r_ = random.Random(4)              # lettuce
    for lay, (r0, r1, z0, mt, N) in enumerate(((1.35, 2.42, .34, 'leaf2', 60), (1.3, 2.12, .55, 'leaf', 60))):
        g = []
        for v in (0, .6, 1): g.append([c + V((cos(a) * 1.05, sin(a), 0)) * ((r0 + (r1 - r0) * v) * (1 + .08 * v * sin(a * 9 + lay * 2))) + Z * (z0 + .1 * v + .16 * v * v * sin(a * 13 + lay) + .08 * v * sin(a * 7 + 1)) for a in np.linspace(0, tau, N + 1)])
        sheet(m, g[::-1], M[mt], .06)
    out.append(put(m.build('LT_S012_Lettuce'), 'platter')); m = Mesh(); N = 40
    m.loft([(c + Z * .36, *ov(2.42)), (c + Z * .37, *ov(1.6)), (c + Z * .38, *ov(0))], M['water'], N, False)
    for i in range(26): a = r_.uniform(0, tau); q = r_.uniform(1.9, 2.4); m.ball(c + V((cos(a) * q * 1.06, sin(a) * q, .38)), r_.uniform(.08, .2), M['foam'], 7, 4)
    out.append(put(m.build('LT_S3_Water'), 'platter'))
    m = Mesh(); a = [(1.0, .0), (1.08, .02), (1.09, .1), (1.0, .14), (.99, .3), (.94, .56), (.8, .82), (.55, 1.03), (.25, 1.12), (.12, 1.14)]; m.lathe(LID, Z, [(z, r) for r, z in a], M['silver'], 28, cap=False); m.lathe(LID, Z, [(z - .03, r - .03) for r, z in a[:1] + a[4:]] + [(1.1, 0)], M['steel'], 18, cap=False)        # the silver lid, small as long as nobody needs it
    m.tube([LID + Z * .12 + V((cos(t), sin(t), 0)) * 1.07 for t in np.linspace(0, tau, 25)[:-1]], .035, M['gold'], 5, closed=True); m.lathe(LID + Z * 1.12, Z, [(0, .2), (.05, .2), (.07, .08), (.13, .08), (.18, .17), (.27, .19), (.35, .12), (.37, 0)], M['gold'], 14); out.append(put(m.build('LT_S0123_Cloche'), 'platter_lid'))
    m = Mesh(); m.lathe(BELL, Z, [(.0, .58), (.03, .64), (.1, .62), (.18, .52), (.34, .43), (.56, .36), (.7, .22), (.74, .1)], M['brass'], 18, cap=False); m.lathe(BELL, Z, [(.02, .55), (.2, .46), (.5, .3), (.6, 0)], M['steel'], 14, cap=False); m.tube([BELL + Z * .13 + V((cos(t), sin(t), 0)) * .605 for t in np.linspace(0, tau, 19)[:-1]], .035, M['gold'], 4, closed=True)        # bell with a navy handle
    m.lathe(BELL + Z * .7, Z, [(0, .11), (.05, .15), (.1, .1)], M['gold'], 10); m.lathe(BELL + Z * .8, Z, [(0, .08), (.14, .14), (.34, .15), (.5, .1), (.58, .12), (.66, .16), (.76, .12), (.8, 0)], M['navy'], 12); m.ball(BELL + Z * .06, .13, M['gold'], 8, 5); out.append(put(m.build('LT_S0123_Bell'), 'bell'))
    o = solid('LT_S0123_Gravy', [('+', ell((0, 0, .55), (.78, .46, .4)), 0), ('+', cone((-.55, 0, .62), (-1.08, 0, .86), .3, .15), .25), ('+', cyl((0, 0, .06), 2, .4, .06, .04), 0), ('+', cyl((0, 0, .16), 2, .16, .14, .04), .12), ('-', ell((0, 0, .85), (.76, .4, .42)), .06), ('-', cone((-.5, 0, .88), (-1.15, 0, 1.0), .24, .12), .08)], 650, M['silver'], .035)
    m = Mesh(); m.loft([(V((0, 0, .7)), X * .66, Y * .36), (V((0, 0, .73)), X * .4, Y * .2), (V((0, 0, .73)), V(), V())], M['butter'], 16, False); m.tube([(-.4, 0, .72), (-.75, 0, .78), (-1.02, 0, .9)], [(.18, .06), (.14, .06), (.09, .05)], M['butter'], 8, axis=Y); m.tube(curve([(.68, 0, .82), (.98, 0, .98), (1.18, 0, .72), (1.0, 0, .4), (.66, 0, .42)], 3), .07, M['gold'], 6); m.lathe((0, 0, .0), Z, [(0, .43), (.05, .43)], M['gold'], 14)
    o = join('LT_S0123_Gravy', [o, m.build('x')]); o.data.transform(Matrix.Translation(BOAT) @ Matrix.Rotation(radians(28), 4, 'Z')); out.append(put(o, 'gravy'))
    m = Mesh(); q = V((.15, -3.75, ZT)); ax = V((.1, -.75, .7)).normalized(); c = q + Z * .46; m.lathe(c, ax, [(-.5, 0), (-.46, .16), (-.3, .4), (-.1, .52), (0, .54)], M['lemon'], 14, cap=False); m.lathe(c, ax, [(0, .54), (.02, .53), (.02, .46)], M['pith'], 14, cap=False); m.lathe(c, ax, [(.01, .47), (.012, 0)], M['pith'], 14, cap=False)      # half a lemon
    u = (X - ax * ax.x).normalized(); v = ax.cross(u)
    for i in range(8): t = tau * i / 8; d = u * cos(t) + v * sin(t); sd = ax.cross(d); m.tube([c + d * .08 + ax * .02, c + d * .28 + ax * .025, c + d * .41 + ax * .02], [(.02, .02), (.115, .03), (.13, .02)], M['flesh'], 6, axis=sd)
    p = BUCKET; m.lathe(p, Z, [(0, .42), (.05, .5), (.75, .64), (.84, .7), (.9, .68), (.86, .6), (.6, .56), (.55, 0)], M['silver'], 16)         # sea water, a good year
    m.tube([p + Z * .85 + V((cos(t), sin(t), 0)) * .69 for t in np.linspace(0, tau, 17)[:-1]], .04, M['gold'], 4, closed=True)
    for s in (-1, 1): m.tube(curve([p + V((s * .66, 0, .72)), p + V((s * .84, 0, .66)), p + V((s * .82, 0, .48)), p + V((s * .6, 0, .5))], 2), .05, M['gold'], 5)
    m.lathe(p + V((0, 0, .45)), (.0, 0, 1), [(0, .33), (1.05, .33), (1.25, .28), (1.42, .14), (1.75, .115), (1.78, .15), (1.86, .15), (1.87, 0)], M['glass'], 12); m.lathe(p + V((0, 0, 1.13)), Z, [(0, .335), (.02, .345), (.58, .345), (.6, .335)], M['label'], 12, cap=False); m.lathe(p + V((0, 0, 2.12)), Z, [(0, .13), (.02, .16), (.2, .16), (.26, .1), (.27, 0)], M['gold'], 12)
    for i in range(6): t = tau * i / 6 + .4; m.box(p + V((cos(t) * .46, sin(t) * .46, .86)), (.14, .14, .13), M['foam'], .04, (.3 * i, .5, t))
    out.append(put(m.build('LT_S0123_Table'), 'trolley')); return out


def damage(M, L, hon, con):
    """Plasters, and nobody has to feel sorry for him."""
    return [plaster('LT_S23_Plaster_Head', hon, (-1.15, -.6, 8.6 + UP), (-.7, -.7, .35), .42, 'head', M), plaster('LT_S23_Plaster_Cheek', hon, (1.35, -1.0, 7.85 + UP), (.7, -.8, .1), .36, 'head', M)]


def plaster(name, on, p, n, ln, bone, M, w=.34):
    m = Mesh(); n = V(n).normalized(); u = n.cross(Z).normalized(); v = n.cross(u)
    for a in (.6, -.8): d = u * cos(a) + v * sin(a); P = [on(V(p) + d * q, n, .05 + (.045 if a < 0 else 0), 3) for q in np.linspace(-ln, ln, 5)]; m.tube([x for x in P if x], (ln * w, .05), M['plaster'], 6, axis=d.cross(n), k=.6)
    m.box(on(p, n, .13, 3), (ln * .26, .03, ln * .26), M['gauze'], .02, n.to_track_quat('-Y', 'Z').to_matrix()); return put(m.build(name), bone)


def make(both=True):
    reset(); M = paints(); obs, hon, con = body(M); obs += front(M, con) + back(M, con) + face(M, hon, con); L = limbs(M); left = [o for o in L.values() if isinstance(o, bpy.types.Object)]
    obs += left + tail(M) + napkin(M) + cloth(M) + trolley(M) + table(M) + damage(M, L, hon, con)
    if both: obs += mirrored()
    return M, obs


TEXEL = (('Eye', 2.1), ('Card', 1.9), ('Belly', 1.5), ('Monocle', 1.5), ('Lid', 1.3), ('Head', 1.3), ('Lip', 1.4), ('Cloche', 1.8), ('Bell', 1.3), ('Table', 1.25), ('Chassis', .6), ('Cloth', 1.1), ('Claw', 1.2), ('Pincer', 1.2), ('Water', .6), ('Roll', .6), ('Chest', .6), ('Handle', .7), ('Fork', .7), ('Lettuce', .7), ('Wheel', .8), ('Tongue', .5), ('Back', .85), ('Platter', .75))
def show(obs, k, hide=('Roll',)):
    for o in obs: o.hide_render = str(k) not in o.name.split('_')[1] or any(h in o.name for h in hide)


VIEWS = {'f': ((-9, -34, 9), (0, .3, 5.6), 72), 'front': ((0, -34, 7), (0, 0, 5.7), 72), 'mouth': ((1.5, -12, 7.6), (0, -1, 7.6), 100), 'lie': ((-9, -22, 9), (0, -1, 3.4), 56), 'lieside': ((26, -8, 5), (0, -1, 3.2), 56), 'eyes': ((0, -16, 10), (0, -.8, 9), 62), 's': ((34, -4, 8), (0, 1.8, 5.2), 66), 'b': ((13, 31, 13), (0, 2, 4.8), 66), 'face': ((-2.6, -15, 10.2), (0, -.8, 8.8), 72), 'belly': ((3, -16, 6), (0, -1, 5.3), 72), 'table': ((-6, -13, 7), (0, -3.4, 3.4), 46), 'claw': ((7, -15, 8), (4.4, -.9, 7.7), 72), 'low': ((-9, -16, 1.8), (0, -2, 2.2), 40), 'top': ((-9, -12, 22), (0, 0, 3), 40)}

if __name__ == '__main__':
    import time; T = time.time(); M, obs = make()
    for k in range(4): print('STATE', k, sum(tri_count(o) for o in obs if str(k) in o.name.split('_')[1]))
    print(sorted(((tri_count(o), o.name) for o in obs), reverse=True)[:70]); bpy.ops.wm.save_as_mainfile(filepath=WORK + '/raw.blend'); print('T', round(time.time() - T, 1))
