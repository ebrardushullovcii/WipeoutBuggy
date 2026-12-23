"""TINY, the board giant. Forward is -Y, metres, origin on the ground between the feet. +X is his left."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

T0 = time.time()
BONES = {}      # name -> (head, tail, parent)
BC = V((0, -3.4, 4.9)); BL, BW = 4.8, 1.95      # board centre, half length, half width


def bones():
    def b(n, p, q, par=None): BONES[n] = (V(p), V(q), par)
    b('root', (0, 0, 0), (0, 0, 1)); b('pelvis', (0, .1, 4.6), (0, .1, 5.5), 'root'); b('spine', (0, .1, 5.5), (0, .1, 7.2), 'pelvis')
    b('chest', (0, .1, 7.2), (0, 0, 9.3), 'spine'); b('neck', (0, -.1, 9.3), (0, -.35, 9.95), 'chest'); b('head', (0, -.35, 9.95), (0, -.35, 13.2), 'neck')
    b('jaw', (0, -.7, 10.75), (0, -2.2, 10.0), 'head')
    for s, t in ((1, '_L'), (-1, '_R')):
        b('clavicle' + t, (s * .5, .05, 9.0), (s * 2.55, .05, 8.85), 'chest'); b('upperarm' + t, (s * 2.55, .05, 8.85), (s * 4.15, .2, 6.85), 'clavicle' + t)
        b('forearm' + t, (s * 4.15, .2, 6.85), (s * 4.95, -.75, 4.95), 'upperarm' + t); b('hand' + t, (s * 4.95, -.75, 4.95), (s * 5.35, -1.15, 3.9), 'forearm' + t)
        H = hand_frame(s); c = V((s * 4.95, -.75, 4.95)); b('fingers' + t, c + H @ V((0, .15, 1.6)), c + H @ V((0, .9, 1.5)), 'hand' + t)
        b('thumb' + t, c + H @ V((-s * .72, .3, .55)), c + H @ V((-s * .9, .9, 1.0)), 'hand' + t)
        b('thigh' + t, (s * 1.2, .1, 4.5), (s * 1.6, -.25, 2.6), 'pelvis'); b('calf' + t, (s * 1.6, -.25, 2.6), (s * 1.8, .2, .85), 'thigh' + t); b('foot' + t, (s * 1.8, .2, .85), (s * 1.95, -1.5, .3), 'calf' + t)
        b('eye' + t, (s * .8, -1.72, 11.86), (s * .8, -2.3, 11.86), 'head'); b('lid' + t, (s * .8, -1.72, 11.86), (s * .8, -2.4, 12.1), 'head'); b('brow' + t, (s * .8, -2.2, 12.5), (s * 1.5, -2.1, 12.6), 'head')
    b('dizzy', (0, -1.3, 11.86), (0, -1.8, 11.86), 'head'); b('gull', (0, .35, 14.55), (0, .35, 15.4), 'head')
    b('gullwing_L', (.32, .35, 15.0), (1.0, .4, 15.0), 'gull'); b('gullwing_R', (-.32, .35, 15.0), (-1.0, .4, 15.0), 'gull')
    b('board', BC, BC + Z * 1.5, 'root'); b('board_top', BC + Z * 1.75, BC + Z * 3.2, 'board')


def hand_frame(s):
    """columns: side (+x), forward, along the hand"""
    w = V((s * .4, -.42, -1.05)).normalized(); v = V((0, -1, 0)); v = (v - w * w.dot(v)).normalized(); u = v.cross(w)
    if u.x < 0: u = -u
    return Matrix((u, v, w)).transposed()


def paints():
    p = {}
    def add(k, *a, **q): p[k] = Paint('BG ' + k, *a, **q); return p[k]
    sk = add('skin', 'ffffff', .5, wear=0, grain=.32, ao=.62, attr=True, bump=.12, bump_scale=3)
    r, u = V((0, 1, 0)), V((.35, 0, 1))
    sk.decal('mum', projector('mum', (-3.6, -.35, 8.85), (.35, -1, 0), (.25, .1, .95), 1.25, 1.25, 1.8), .3)
    sk.decal('freckles', projector('fr', (0, -2.4, 11.5), X, Z, 3.3, 1.65, 1.8), .2)
    add('lip', 'c9604e', .42, wear=0, grain=.3, ao=.5)
    add('hair', 'c9571f', .42, wear=.7, wear_col='ffb545', grain=.9, ao=.85); add('tips', 'ffb23e', .4, wear=.4, wear_col='ffe08f', grain=.8, ao=.7)
    add('brow', '7c2f14', .45, wear=.4, wear_col='c9571f', grain=.6)
    e = add('eye', 'fffaf0', .16, wear=0, grain=.05, ao=.3)
    for s in (-1, 1): e.decal('iris', projector('ir%d' % s, (s * .76, -2.3, 11.84), X, Z, .66, .66, 1), .2)
    add('dizzy', 'fffaf0', .3, wear=0, grain=.05, ao=0)
    for s in (-1, 1): p['dizzy'].decal('dizzy', projector('dz%d' % s, (s * .8, -1.6, 11.86), X, Z, 1.06, 1.06, 1), .1)
    add('tooth', 'fff6e0', .25, wear=0, grain=.3, ao=.5); add('mouth', '5a1526', .5, wear=0, grain=.3); add('tongue', 'ee6a72', .4, wear=0, grain=.3)
    add('cloth', 'ffffff', .72, wear=.25, grain=.4, image='floral', image_scale=2.9, ao=.75)
    add('navy', '1b3354', .5, wear=.6, wear_col='7f96ad'); add('gold', 'ffae1f', .3, .35, wear=.5); add('cream', 'fff0d2', .45, wear=.3, wear_col='c9a878', grain=.4)
    add('red', 'ee3a22', .42, wear=.45); add('teal', '10aeb0', .4, wear=.45); add('orange', 'ff7a22', .3, wear=.25)
    add('tire', '262a33', .82, wear=.75, wear_col='6d6964', bump=.12, bump_scale=9); add('steel', 'b9c3c9', .3, .8, wear=.4); add('rope', 'e2bd80', .8, wear=.4, grain=.8)
    b = add('board', 'e8321f', .28, wear=.7, wear_col='fff0d2', grain=.45)
    b.decal('board_front', projector('bf', BC, X, Z, 3.92, 9.62, 2.4), .3).decal('board_back', projector('bb', BC, -X, Z, 3.92, 9.62, 2.4), .3)
    add('core', 'f2d9a0', .85, wear=0, grain=.9, ao=.5); add('dark', '1a1a24', .7, wear=0, grain=.3); add('tape', '9fb0b8', .4, wear=.3, grain=.5)
    add('plaster', 'f7c79c', .7, wear=.2, grain=.4); add('lump', 'ff5a66', .4, wear=0, grain=.4)
    add('note', 'fff8e4', .7, wear=0, grain=.2, ao=.3).decal('kick_me', projector('km', (0, 1.9, 7.3), -X, V((0, -.12, 1)), 2.3, 1.79, 2.5), .2)
    add('white', 'fffaf0', .55, wear=.1, grain=.3); add('grey', '8c9fae', .55, wear=.2, grain=.4); add('weed', '3f8f3a', .45, wear=.4, wear_col='8fce4a', grain=.9)
    return {k: v.finish() for k, v in p.items()}


# ------------------------------------------------------------------ skinning
def put(o, w):
    """w is a bone name, or a dict of bone -> weight array."""
    if isinstance(w, str): w = {w: np.ones(len(o.data.vertices))}
    for b, a in w.items():
        g = o.vertex_groups.new(name=b)
        for i in np.nonzero(a > .004)[0]: g.add([int(i)], float(a[i]), 'REPLACE')
    return o


def coords(o):
    c = np.empty(len(o.data.vertices) * 3, F); o.data.vertices.foreach_get('co', c); return c.reshape(-1, 3)


def soft(o, prims, k=.3, extra=None):
    """Weights from how close each vertex sits to each bone's shapes."""
    c = coords(o); P = (c[:, 0], c[:, 1], c[:, 2]); D = {}
    for b, f in prims:
        d = f(P); D[b] = np.minimum(D[b], d) if b in D else d
    names = list(D); A = np.stack([D[n] for n in names], 1); A = np.exp(-(A - A.min(1, keepdims=True)) / k)
    cut = np.sort(A, 1)[:, -4][:, None] if A.shape[1] > 4 else 0
    A = np.where(A < np.maximum(cut, .03), 0, A); A /= A.sum(1, keepdims=True)
    put(o, {n: A[:, i] for i, n in enumerate(names)}); return o


def tint(o, fn):
    c = coords(o); n = np.empty(len(c) * 3, F); o.data.vertices.foreach_get('normal', n); n = n.reshape(-1, 3)
    col = np.ones((len(c), 4), F); col[:, :3] = fn(c, n)
    a = o.data.color_attributes.new('Tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', col.ravel()); return o


SKIN, PALE, BURN, ROSE, DEEP = [np.array(rgb(c)[:3], F) for c in ('dd8a55', 'efab78', 'ff4058', 'ec6a55', 'b85f38')]
st = lambda a, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((a - lo) / (hi - lo), 0, 1))[:, None]


def skin_tint(c, n):
    x, y, z = c.T; col = np.tile(SKIN, (len(c), 1))
    belly = st(-n[:, 1], .2, .9) * st(z, 5, 6) * (1 - st(z, 8.6, 9.4)) * (1 - st(np.abs(x), 1.9, 2.7)); col += (PALE - col) * belly * .75
    burn = st(n[:, 1] + .25 * n[:, 2], .12, .62) * st(z, 4.9, 5.7) * (1 - st(np.abs(x), 3.1, 4.0)); top = st(n[:, 2], .55, .95) * st(z, 8.2, 9.0)
    calf = st(n[:, 1], .2, .8) * (1 - st(z, 2.2, 3)) * .7
    k = np.clip(np.maximum(np.maximum(burn, top * .85), calf), 0, 1)
    col += (BURN - col) * k * .92
    kn = 1 - st(np.sqrt((np.abs(x) - 1.6) ** 2 + (y + 1.1) ** 2 + (z - 2.55) ** 2), .3, .9); col += (ROSE - col) * kn * .5
    el = 1 - st(np.sqrt((np.abs(x) - 4.2) ** 2 + (y - .9) ** 2 + (z - 6.8) ** 2), .3, .9); col += (ROSE - col) * el * .5
    return col


def head_tint(c, n):
    x, y, z = c.T; ax = np.abs(x); col = np.tile(SKIN, (len(c), 1))
    def spot(px, py, pz, a, b): return 1 - st(np.sqrt((ax - px) ** 2 + (y - py) ** 2 + (z - pz) ** 2), a, b)
    for q, w, k in ((spot(0, -2.55, 11.4, .3, .62), BURN, .62), (spot(1.3, -1.8, 11.15, .2, .85), ROSE, .7), (spot(2.05, -.4, 11.5, .2, .7), ROSE, .7)): col += (w - col) * q * k
    stub = st(ax, 1.25, 1.75) * (1 - st(z, 10.6, 11.2)) * .3; col += (DEEP - col) * stub
    neck = st(n[:, 1], .2, .8) * (1 - st(z, 10.6, 11.4)); col += (BURN - col) * neck * .85
    cz = 10.38 + .27 * x * x; h = .24 * np.sqrt(np.clip(1 - (ax / 1.12) ** 2.4, 0, 1)); dz = np.abs(z - cz); front = st(-y, 1.2, 1.4)
    lip = (1 - st(dz - h, .1, .2)) * (1 - st(ax, .95, 1.2)) * front; col += (np.array(rgb('cf6a55')[:3], F) - col) * lip * .8
    gone = (1 - st(dz - h, .0, .035)) * (1 - st(ax, 1.08, 1.14)) * st(y, -2.12 + .33 * x * x, -2.02 + .33 * x * x) * front; col += (np.array(rgb('4a1020')[:3], F) - col) * gone
    return col


# ------------------------------------------------------------------ body
def body(M):
    pr = []; wt = []
    def a(bone, f, k=.35): pr.append(('+', f, k)); wt.append((bone, f))
    a('pelvis', ell((0, .15, 4.95), (1.95, 1.5, 1.15)))
    a('spine', ell((0, -.42, 6.35), (2.28, 1.95, 1.65)), .5); a('chest', ell((0, .12, 8.0), (2.55, 1.55, 1.6)), .6)
    for s, t in ((1, '_L'), (-1, '_R')):
        a('chest', ell((s * 1.08, -1.2, 8.2), (1.22, .62, .82), (.1, 0, s * .18)), .22)
        a('chest', ell((s * 1.75, .62, 7.7), (.95, .9, 1.55)), .4); a('chest', ell((s * 1.02, 1.15, 8.45), (.85, .5, .95), (0, s * .25, 0)), .25)
        a('clavicle' + t, cone((s * .5, .25, 9.35), (s * 2.3, .15, 9.0), .72, .85), .4)
        a('upperarm' + t, ell((s * 2.85, .08, 8.65), (1.22, 1.2, 1.2)), .3); a('upperarm' + t, cone((s * 2.9, .1, 8.5), (s * 4.1, .2, 6.95), .95, .72), .3)
        a('upperarm' + t, ell((s * 3.4, -.38, 7.85), (.62, .62, .95), (0, -s * .66, 0)), .25); a('upperarm' + t, ell((s * 3.6, .62, 7.75), (.6, .55, 1.0), (0, -s * .66, 0)), .25)
        a('forearm' + t, cone((s * 4.15, .2, 6.85), (s * 4.45, -.15, 6.1), .74, .98), .25); a('forearm' + t, cone((s * 4.45, -.15, 6.1), (s * 4.95, -.75, 4.95), .98, .8), .2)
        a('thigh' + t, cone((s * 1.15, .1, 4.5), (s * 1.58, -.2, 2.8), 1.2, .86), .3); a('calf' + t, ell((s * 1.6, -.52, 2.6), (.6, .5, .6)), .25)
        a('calf' + t, cone((s * 1.6, -.2, 2.6), (s * 1.8, .15, .9), .78, .6), .25); a('calf' + t, ell((s * 1.72, .28, 1.95), (.72, .66, .85)), .25)
        a('foot' + t, ell((s * 1.88, -.45, .72), (.82, 1.3, .5), (0, 0, s * .12)), .25)
        for i in range(5):
            x = s * (1.88 + .14 * 1.0) + (i - 2) * .35 * 1; big = 1 - .1 * (i if s > 0 else 4 - i)
            a('foot' + t, ell((x, -1.72 + .06 * (i - 2) ** 2 * .6, .58), (.24 * big, .36, .27 * big)), .07)
    pr.append(('-', chain([(0, 1.95, 9.2), (0, 1.88, 8.2), (0, 1.78, 7.0), (0, 1.8, 5.8)], [.2, .28, .24, .15]), .3))
    pr.append(('-', ell((0, -2.5, 6.0), (.17, .3, .2)), .16)); pr.append(('-', chain([(0, -1.95, 8.7), (0, -2.1, 7.6)], [.16, .12]), .3))
    o = solid('BG_S0123_Body', pr, 13200, M['skin'], .075, .2); soft(o, wt, .22); tint(o, skin_tint)
    # shorts
    ps = [('+', ell((0, .1, 4.95), (2.2, 1.82, 1.25)), 0)]; ws = [('pelvis', ell((0, .1, 5.2), (2.2, 1.8, 1.0)))]
    for s, t in ((1, '_L'), (-1, '_R')):
        f = cone((s * 1.2, .08, 4.6), (s * 1.72, -.22, 2.55), 1.4, 1.52); ps.append(('+', f, .25)); ws.append(('thigh' + t, f))
        # folds
        for i in range(5):
            q = tau * i / 5 + .4; ps.append(('-', chain([(s * 1.6 + 1.62 * cos(q), -.1 + 1.62 * sin(q), 3.9), (s * 1.72 + 1.66 * cos(q), -.2 + 1.66 * sin(q), 2.3)], [.02, .2]), .3))
    ps.append(('&', on(lambda P: np.maximum(F(2.42) - P[2] + F(.06) * np.abs(P[0]), P[2] - F(5.62))), .08))
    for s in (1, -1): ps.append(('-', cone((s * 1.6, -.15, 3.0), (s * 1.75, -.25, 1.6), 1.18, 1.42), .05))
    sh = solid('sh', ps, 3300, M['cloth'], .07, .2); soft(sh, ws, .4)
    m = Mesh(); q = [(2.13 * cos(t), .06 - 0 + 1.82 * sin(t), 5.62 + .06 * sin(t)) for t in np.linspace(0, tau, 33)[:-1]]
    m.tube(q, (.17, .27), M['red'], 8, axis=(1, 0, 0), closed=True); m.tube([(a * 1.075, b * 1.08, c) for a, b, c in q], (.03, .06), M['cream'], 6, axis=X, closed=True)
    for s in (-1, 1):
        lock(m, [(0, -2.02, 5.6), (s * .35, -2.25, 5.85), (s * .75, -2.2, 5.6), (s * .4, -2.18, 5.42), (0, -2.05, 5.58)], [.075] * 5, M['cream'], 7); lock(m, [(0, -2.05, 5.58), (s * .2, -2.25, 5.2), (s * .28, -2.22, 4.7 - .15 * s)], [.075, .08, .1], M['cream'], 7)
    w = put(m.build('w'), 'pelvis'); sh = join('BG_S0123_Shorts', [sh, w])
    return [o, sh]


def on(fn): return fn


def hands(M):
    out = []
    for s, t in ((1, '_L'), (-1, '_R')):
        c = V((s * 4.95, -.75, 4.95)); H = hand_frame(s); at = lambda u, v, w: c + H @ V((u, v, w)); R = H
        pr = [('+', cone(at(0, 0, -.2), at(0, 0, .6), .74, .7), 0), ('+', rbox(at(0, .08, 1.05), (.92, .52, .8), .42, R), .25)]; ws = [('hand' + t, pr[0][1]), ('hand' + t, pr[1][1])]
        for i in range(4):
            u = (-.69 + .46 * i); L = 1 - .06 * abs(i - 1.4)
            f = chain([at(u, .12, 1.6), at(u, .72, 1.62 + .1 * L), at(u, 1.13, 1.2), at(u, .98, .74), at(u, .66, .72)], [.31, .32, .3, .27, .22], .05); pr.append(('+', f, .05)); ws.append(('fingers' + t, chain([at(u, .45, 1.65), at(u, 1.13, 1.2), at(u, .8, .72)], [.3, .3, .26])))
        f = chain([at(-s * .62, .2, .5), at(-s * 1.0, .62, .72), at(-s * .88, 1.12, .86), at(-s * .45, 1.4, .92)], [.4, .35, .32, .25], .06); pr.append(('+', f, .1)); ws.append(('thumb' + t, chain([at(-s * .95, .55, .7), at(-s * .45, 1.4, .92)], [.34, .28])))
        pr.append(('-', chain([at(-1.4, .74, 1.2), at(1.4, .74, 1.2)], [.2, .2]), .05))
        o = solid('BG_S0123_Hand' + t, pr, 2500, M['skin'], .05); soft(o, ws, .16)
        def ht(p, n, at=at):
            col = np.tile(SKIN, (len(p), 1))
            for i in range(4):
                k = np.array(at(-.69 + .46 * i, .8, 1.75), F); d = 1 - st(np.linalg.norm(p - k, axis=1), .12, .5); col += (ROSE - col) * d * .6
            return col
        tint(o, ht); out.append(o)
    return out


def head(M):
    out = []
    grin = [(-1.12, -1.72, 10.72), (-.72, -2.05, 10.5), (0, -2.26, 10.38), (.72, -2.05, 10.5), (1.12, -1.72, 10.72)]
    line = lambda x: 10.38 + .27 * x * x
    pr = [('+', ell((0, -.4, 11.95), (1.88, 1.72, 1.5)), 0), ('+', rbox((0, -.72, 10.72), (1.82, 1.35, 1.0), .85), .55), ('+', ell((0, -1.55, 10.0), (1.15, .72, .62)), .4)]
    for s in (-1, 1):
        pr += [('+', ell((s * 1.18, -1.55, 11.02), (.62, .55, .5)), .35), ('+', cone((s * .3, -1.95, 12.42), (s * 1.3, -1.6, 12.5), .32, .34), .3), ('-', ell((s * .8, -2.15, 11.86), (.62, .42, .6)), .2),
               ('+', ell((s * 2.0, -.25, 11.5), (.26, .45, .6), (0, s * .2, -s * .3)), .12), ('-', ell((s * 2.22, -.42, 11.52), (.16, .24, .38), (0, s * .2, -s * .3)), .1)]
    pr += [('+', cone((0, -1.95, 12.1), (0, -2.3, 11.5), .2, .3), .25), ('+', ell((0, -2.4, 11.44), (.52, .46, .4)), .12)]
    for s in (-1, 1): pr += [('+', ell((s * .4, -2.2, 11.36), (.24, .28, .22)), .1), ('-', ell((s * .22, -2.46, 11.07), (.11, .16, .09)), .06)]
    # lips stay close to the skin tone and well clear of the nose
    pr += [('+', chain([(x, y - .02, z + .17) for x, y, z in grin], [.05, .1, .13, .1, .05], .03), .16), ('+', chain([(x * .96, y - .05, z - .2) for x, y, z in grin], [.05, .13, .17, .13, .05], .03), .16)]
    def slot(P):
        x, y, z = P; ax = np.abs(x); c = F(10.38) + F(.27) * x * x; h = F(.24) * np.sqrt(np.clip(1 - (ax / F(1.12)) ** 2.4, 0, 1)) + F(.012)
        return np.maximum(np.maximum(np.abs(z - c) - h, ax - F(1.12)) * F(.8), y + F(1.25))
    slot.box = (np.array((-1.3, -2.8, 9.9)), np.array((1.3, -1.2, 11.0))); pr.append(('-', slot, .05))
    pr.append(('+', cone((0, 0, 9.0), (0, -.3, 10.2), 1.25, 1.2), .3))
    o = solid('BG_S0123_Head', pr, 7600, M['skin'], .045, .2); c = coords(o); x, y, z = c.T
    low = np.clip((line(x) - z) / .1 + .5, 0, 1) * st(-y, .5, 1.5)[:, 0]; nk = 1 - st(z, 9.5, 10.15)[:, 0]
    low = low * (1 - nk); put(o, {'jaw': low, 'neck': nk * (1 - low), 'head': (1 - low) * (1 - nk)}); tint(o, head_tint); out.append(o)
    m = Mesh(); m2 = Mesh()  # teeth
    for i in range(-3, 4):
        px = i * .27; m.box((px, -1.98 + .27 * px * px, line(px) + .2), (.132, .1, .21), M['tooth'], .055, (0, 0, .5 * px * .8))
    out.append(put(m.build('BG_S0123_Teeth'), 'head'))
    for i in (-1, 1): m2.box((i * .56, -1.99 + .27 * .3, line(.56) - .12), (.17, .1, .25), M['tooth'], .07, (0, 0, i * .22))
    m2.ball((0, -1.55, 10.14), (.6, .5, .14), M['tongue'], 14, 7); out.append(put(m2.build('BG_S012_Teeth_Low'), 'jaw'))
    m2 = Mesh(); m2.box((.56, -1.91, line(.56) - .12), (.17, .1, .25), M['tooth'], .07, (0, 0, .22)); m2.ball((-.25, -2.2, 10.12), (.42, .75, .1), M['tongue'], 14, 7, (.35, 0, -.2)); out.append(put(m2.build('BG_S3_Teeth_Low'), 'jaw'))
    # eyes, lids, brows
    for s, t in ((1, '_L'), (-1, '_R')):
        e = V((s * .8, -1.72, 11.86)); m = Mesh(); m.ball(e, (.6, .58, .6), M['eye'], 22, 14, (pi / 2, 0, 0)); out.append(put(m.build('BG_S0123_Eye' + t), 'eye' + t))
        f = ell(e, (.665, .665, .665)); cut = lambda P: F(12.02) - P[2] + (P[1] + F(1.7)) * F(-.02)
        l = solid('BG_S0123_Lid' + t, [('+', f, 0), ('&', cut, .06)], 260, M['skin'], .05); tint(l, lambda c, n: np.tile(SKIN * .4 + ROSE * .6, (len(c), 1))); out.append(put(l, 'lid' + t))
        m = Mesh(); lock(m, [(s * .05, -2.32, 12.3), (s * .4, -2.36, 12.36), (s * .95, -2.2, 12.5), (s * 1.42, -1.92, 12.44), (s * 1.78, -1.56, 12.2)], [.15, .23, .24, .18, .02], M['brow'], 12, 3, Z, .8); out.append(put(m.build('BG_S0123_Brow' + t), 'brow' + t))
    m = Mesh()
    for s in (-1, 1): m.ball((s * .8, -1.42, 11.86), (.6, .12, .6), M['dizzy'], 22, 8, (0, 0, s * .1))
    out.append(put(m.build('BG_S0123_Dizzy'), 'dizzy'))
    return out


def hair(M):
    m = Mesh(); H, T = M['hair'], M['tips']
    f = solid('cap', [('+', ell((0, -.18, 12.35), (1.98, 1.78, 1.32)), 0), ('+', ell((0, .55, 11.4), (1.75, 1.15, 1.35)), .3), ('&', lambda P: F(12.72) - P[2] - (P[1] + F(.6)) * F(1.5), .1)], 700, H, .08)
    knot = V((0, .3, 13.7)); rnd = random.Random(12)
    dome = lambda a, z: V((sin(a) * 2.02 * sqrt(max(0, 1 - ((z - 12.1) / 1.95) ** 2)), -.15 - cos(a) * 1.95 * sqrt(max(0, 1 - ((z - 12.1) / 1.95) ** 2)), z))
    for i in range(13):   # crown: uneven locks combed up and slightly to one side
        a = -1.62 + 3.24 * i / 12; z = 12.98 - .1 * abs(a); w = (.27, .36, .3, .4, .28)[i % 5]; q = a + .16
        lock(m, [dome(a, z) * 1 + V((0, 0, -.05)), dome(a, z + .28) + V((sin(a), -cos(a), .2)) * (.1 + .1 * (i % 2)), dome(q, 13.55) + V((sin(q), -cos(q), 1)) * (.06 + .07 * (i % 3)), (sin(q) * .5, .3 - cos(q) * .5, 13.98), (0, .3, 13.9)], [.13, w, w * 1.05, w * .85, .2], T if i in (4, 9) else H, 8, 3, X)
    for row, (z0, k, n) in enumerate(((10.55, .0, 9), (11.35, .5, 8))):   # sides and back fall from the knot to the nape
        for i in range(n):
            a = 1.75 + (2 * pi - 3.5) * (i + k) / 8; w = .42 + .07 * sin(i * 2.4); o_ = V((sin(a), -cos(a), 0)); f_ = .14 * row
            lock(m, [(sin(a) * .35, .3 - cos(a) * .35, 13.85), dome(a, 13.4) + o_ * f_, dome(a, 12.5) + o_ * (.1 + f_), dome(a, 11.6) + o_ * (.12 + f_), dome(a, max(z0 + .1, 11.0)) + o_ * .08 + Z * min(0, z0 - 11.0) * .6, dome(a, 11.0) + o_ * (.42 + f_) + Z * (z0 - 11.25)], [.2, w * .9, w, w, w * .7, .02], T if (i + row) % 5 == 2 else H, 8, 2, X)
    for s in (-1, 1): lock(m, [(s * 1.9, -.75, 12.6), (s * 2.0, -.95, 11.9), (s * 1.95, -1.08, 11.2), (s * 1.78, -1.35, 10.6)], [.24, .3, .27, .02], H, 9, 3, X)
    # top knot, wound like a nest
    for k, (r, z, q) in enumerate(((.78, 13.98, .36), (.86, 14.36, .33), (.72, 14.68, .27))):
        n = 18; m.tube([knot * 1 + V((cos(t) * r, sin(t) * r, z - 13.7 + .07 * sin(3 * t + k))) for t in np.linspace(0, tau, n + 1)[:-1]], [q * (1 + .12 * sin(5 * j + k)) for j in range(n)], (H, T, H)[k], 8, closed=True)
    m.ball((0, .3, 14.3), (.7, .7, .4), H, 12, 6)
    for i in range(12):   # twigs
        a = i * .55 + rnd.uniform(-.2, .2); t = V((-sin(a), cos(a), rnd.uniform(-.1, .45))).normalized(); p = knot + V((cos(a) * .92, sin(a) * .92, rnd.uniform(.35, .95)))
        m.tube([p - t * .3, p + t * .15 + V((cos(a), sin(a), 0)) * .06, p + t * rnd.uniform(.4, .62) + V((cos(a), sin(a), .2)) * .2], [.05, .055, .035], M['brow'], 5)
    # headband
    q = [(2.0 * cos(t), -.25 + 1.93 * sin(t), 12.78 - .0 * sin(t)) for t in np.linspace(0, tau, 33)[:-1]]
    m.tube(q, (.13, .25), M['red'], 8, axis=X, closed=True); m.tube([(a * 1.062, (b + .25) * 1.065 - .25, c) for a, b, c in q], (.03, .05), M['cream'], 6, axis=X, closed=True)
    o = join('BG_S0123_Hair', [f, m.build('h')]); return [put(o, 'head')]


def gull(M):
    m = Mesh(); W, G = M['white'], M['grey']; c = V((0, .35, 15.0))
    m.ball(c, (.42, .62, .42), W, 14, 8, (.12, 0, 0)); m.ball(c + V((0, -.42, .55)), (.3, .32, .31), W, 14, 8)
    lock(m, [c + V((0, -.3, .1)), c + V((0, -.42, .4))], [.3, .25], W, 10); lock(m, [c + V((0, -.68, .56)), c + V((0, -.95, .52)), c + V((0, -1.12, .4))], [.12, .1, .02], M['gold'], 8)
    lock(m, [c + V((0, .4, .05)), c + V((0, .8, .1)), c + V((0, 1.1, .15))], [(.3), .22, .1], G, 8, axis=X, flat=.3)
    for s in (-1, 1): m.ball(c + V((s * .17, -.64, .68)), (.1, .06, .11), W, 8, 5); m.ball(c + V((s * .17, -.7, .68)), (.045, .03, .05), M['dark'], 7, 4)
    out = [put(m.build('BG_S0123_Gull'), 'gull')]
    for s, t in ((1, '_L'), (-1, '_R')):
        m = Mesh(); p = c + V((s * .36, -.05, .08)); lock(m, [p, p + V((s * .1, .2, .02)), p + V((s * .12, .7, -.02)), p + V((0, 1.1, .05))], [.26, .34, .24, .03], G, 9, 3, Z, .3); out.append(put(m.build('BG_S0123_Gull_Wing' + t), 'gullwing' + t))
    return out


def gear(M):
    out = []
    for s, t in ((1, '_L'), (-1, '_R')):   # car tyres as bracelets
        m = Mesh(); a, b = V((s * 4.45, -.15, 6.1)), V((s * 4.95, -.75, 4.95)); d = (b - a).normalized(); c = a.lerp(b, .74); w = .42
        m.lathe(c, d, [(-w + .06, .86), (-w, 1.0), (-w + .08, 1.2), (w - .08, 1.2), (w, 1.0), (w - .06, .82), (0, .8), ], M['tire'], 24, cap=False, closed=True)
        u = d.cross(Y).normalized(); v = d.cross(u); N = 11
        for i in range(N):
            for q in (-1, 1):
                e = tau * (i + (.5 if q > 0 else 0)) / N; n = u * cos(e) + v * sin(e); R = Matrix((d.cross(n), d, n)).transposed(); m.box(c + n * 1.23 + d * q * .2, (.2, .18, .1), M['tire'], .04, R @ Matrix.Rotation(q * .3, 3, 'Z'))
        for q in (-1, 1): m.lathe(c + d * q * (w + .01), d * q, [(0, .9), (.04, .92), (.04, .99), (0, 1.01)], M['cream'], 24, cap=False)
        out.append(put(m.build('BG_S0123_Tyre' + t), 'forearm' + t))
        # arm floaties
        a, b = V((s * 2.9, .1, 8.5)), V((s * 4.1, .2, 6.95)); d = (b - a).normalized(); c = a.lerp(b, .46)
        m = Mesh(); pf = [(-.62, 1.02), (-.66, 1.24), (-.5, 1.46), (-.2, 1.5), (-.02, 1.38), (.02, 1.38), (.2, 1.5), (.5, 1.42), (.66, 1.18), (.62, .96)]
        m.lathe(c, d, pf, M['teal'], 26, cap=False, closed=True); m.lathe(c, d, [(-.14, 1.47), (-.1, 1.53), (.1, 1.53), (.14, 1.47)], M['cream'], 26, cap=False)
        v = V((s * .75, -.3, .6)); v = (v - d * d.dot(v)).normalized(); m.lathe(c + v * 1.42 + d * .34, v, [(0, .16), (.12, .15), (.14, .1), (.3, .1), (.32, .001)], M['cream'], 10, cap=False)
        for i in range(5):
            e = tau * i / 5 + .6; n = d.cross(X).normalized(); r = (n * cos(e) + d.cross(n) * sin(e)); m.ball(c + r * 1.5 - d * .34, (.17, .17, .17), M['gold'], 8, 5); m.ball(c + r * 1.47 + d * .36, (.15, .15, .15), M['gold'], 8, 5)
        out.append(put(m.build('BG_%s_Floatie%s' % ('S01' if s > 0 else 'S0', t)), 'upperarm' + t))
        m = Mesh(); u = d.cross(X).normalized(); v = d.cross(u); N = 20; rows = []   # popped
        q = [c + d * (.45 + .1 * sin(3 * e)) + (u * cos(e) + v * sin(e)) * (1.08 + .1 * sin(5 * e)) for e in np.linspace(0, tau, N + 1)[:-1]]; m.tube(q, [(.12 + .05 * sin(i * 2.3), .34 + .1 * sin(i * 1.7)) for i in range(N)], M['teal'], 8, axis=u, closed=True)
        p = c + V((s * .7, -.75, -.5)); lock(m, [p, p + V((s * .15, -.25, -.5)), p + V((s * .05, -.2, -1.1)), p + V((s * .2, -.3, -1.5))], [.32, .4, .3, .06], M['teal'], 9, 3, X, .22); m.ball(p + V((s * .1, -.36, -.75)), (.16, .06, .16), M['cream'], 8, 5)
        out.append(put(m.build('BG_%s_Floatie_Popped%s' % ('S23' if s > 0 else 'S123', t)), 'upperarm' + t))
        # sandals
        m = Mesh(); f = lambda x, y, z: V((s * 1.88, -.52, 0)) + Matrix.Rotation(s * .1, 3, 'Z') @ V((x, y, z)); Q = Matrix.Rotation(s * .1, 3, 'Z')
        for z0, z1, g, mt in ((0, .24, 1, 'navy'), (.2, .36, .97, 'gold')): m.loft([(f(0, 0, z), Q @ X * .98 * g * e, Q @ Y * 1.78 * g * e) for z, e in ((z0, .95), (z0 + .03, 1), (z1 - .04, 1), (z1, .95))], M[mt], 24, k=.8)
        for y, w in ((-1.05, .2), (-.5, .2)): m.tube([f(x, y + .1 * abs(x), z) for x, z in curve([(-.95, .3), (-.92, .75), (-.5, 1.1 + (y + 1.05) * .5), (0, 1.2 + (y + 1.05) * .5), (.5, 1.1 + (y + 1.05) * .5), (.92, .75), (.95, .3)], 2)], (.07, w), M['red'], 8, axis=X)
        m.ball(f(0, -.8, 1.33), (.3, .3, .12), M['gold'], 12, 6); m.lathe((s * 1.77, .1, 1.12), V((s * .1, .2, -1)), [(-.16, .66), (-.12, .74), (.12, .72), (.16, .64)], M['navy'], 18); out.append(put(m.build('BG_S0123_Sandal' + t), 'foot' + t))
    # necklace of stolen tower parts
    m = Mesh(); q = curve([(0, 1.35, 9.75), (1.25, .9, 9.75), (1.6, -.4, 9.4), (1.15, -1.55, 8.95), (0, -2.05, 8.3), (-1.15, -1.55, 8.95), (-1.6, -.4, 9.4), (-1.25, .9, 9.75)], 4, True); m.tube(q, .11, M['rope'], 8, closed=True)
    c = V((0, -2.32, 7.92)); n = V((0, -1, .1)).normalized(); u, v = X, n.cross(X)
    m.tube([c + (u * cos(e) + v * sin(e)) * .62 for e in np.linspace(0, tau, 25)[:-1]], .12, M['red'], 8, closed=True); m.ball(c, .2, M['gold'], 12, 6)
    for i in range(5): e = tau * i / 5 + .3; m.tube([c, c + (u * cos(e) + v * sin(e)) * .6], .075, M['red'], 7)
    for s in (-1, 1): p = V((s * .78, -1.95, 8.55)); m.lathe(p, V((s * .3, -1, .1)), [(-.05, .27), (.04, .29), (.09, .24)], M['steel'], 8); m.lathe(p, V((s * .3, -1, .1)), [(.08, .15), (.1, .001)], M['dark'], 8, cap=False)
    out.append(put(m.build('BG_S0123_Necklace'), 'chest'))
    m = Mesh(); R = Matrix.Rotation(-.1, 3, 'X')  # the note
    rows = []
    for i in range(7): x = -1.12 + i * .373; rows.append((V((x, 1.93 - .1 * x * x * .9 + .02, 7.3)), R @ V((0, 0, .87)), V((0, .025, 0))))
    m.loft(rows, M['note'], 4 * 3, k=.35)
    for s in (-1, 1): m.box((s * .92, 1.9, 8.1), (.36, .03, .13), M['tape'], .02, (0, s * .7, 0))
    out.append(put(m.build('BG_S0123_Note'), 'chest'))
    return out


# ------------------------------------------------------------------ board
def rocker(z): t = np.clip((z - F(BC.z)) / F(BL), -1.05, 1.05); return np.where(t > 0, F(.55) * np.abs(t) ** 3, F(.22) * np.abs(t) ** 3)


def board_f(P):
    x, y, z = P; t = (z - F(BC.z)) / F(BL); w = F(BW) * np.clip(1 - np.abs(t) ** F(3.2), 0, 1) ** F(.6) * (1 - F(.07) * t)
    yy = y - F(BC.y) - rocker(z); e = smax(np.abs(x) - w, np.abs(z - F(BC.z)) - F(BL), .1) * F(.72); return smax(e, np.abs(yy) - F(.24), F(.26))


CRACK = [(-2.4, 7.45), (-1.35, 7.18), (-.95, 7.55), (-.3, 7.14), (.2, 7.52), (.75, 7.2), (1.2, 7.58), (2.4, 7.3)]


def seam(P):
    xs = np.array([c[0] for c in CRACK]); zs = np.array([c[1] for c in CRACK]); return P[2] - np.interp(P[0], xs, zs).astype(F)


def board(M):
    out = []; bx = ((-2.2, -4, -.05), (2.2, -2.3, 9.9))
    for nm, st_, sg, bone, tr in (('Board_Lower', 'S0123', 1, 'board', 2300), ('Board_Upper', 'S013', -1, 'board_top', 1300)):
        o = solid('b', [('+', board_f, 0), ('&', (lambda P, sg=sg: sg * seam(P) * F(.75)), 0)], tr, M['board'], .05, box=bx); o.data.materials.append(M['core'])
        for f in o.data.polygons:
            if abs(float(seam([np.array([v], F) for v in f.center])[0])) < .035 and abs(f.normal.y) < .6: f.material_index = 1
        m = Mesh(); q = []
        for i in range(61):
            t = sin(pi / 2 * (-1 + i / 30)) * .9999; z = BC.z + t * BL; w = BW * (1 - abs(t) ** 3.2) ** .6 * (1 - .07 * t); q.append((w, BC.y + float(rocker(np.array([z], F))[0]), z))
        for s in (-1, 1):
            r = [(s * a * .985, b, c) for a, b, c in q if (c - np.interp(s * a, [k[0] for k in CRACK], [k[1] for k in CRACK])) * sg < 0]; m.tube(r, (.13, .2), M['cream'], 8, axis=X)
        if sg > 0:
            for z in (5.55, 3.5): m.tube(curve([(-.85, BC.y + .2, z), (-.8, BC.y + .72, z), (0, BC.y + .84, z), (.8, BC.y + .72, z), (.85, BC.y + .2, z)], 3), .16, M['navy'], 8); [m.lathe((x, BC.y + .2, z), Y, [(0, .34), (.12, .32), (.16, .2)], M['gold'], 12) for x in (-.85, .85)]
            for x in (-1.0, 0, 1.0): z = 1.35 + .25 * abs(x); m.loft([((x, BC.y + .2, z), (0, 0, .55), (.09, 0, 0)), ((x, BC.y + .75, z - .28), (0, 0, .38), (.07, 0, 0)), ((x, BC.y + 1.2, z - .62), (0, 0, .13), (.04, 0, 0))], M['navy'], 10)
        k = m.build('r'); o = join('BG_%s_%s' % (st_, nm), [o, k]); out.append(put(o, bone))
    m = Mesh()   # steel band hiding the weak line until the first damage step
    y = BC.y + .06; q = [(1.9 * c, y + .36 * s_, 7.37) for c, s_ in [(math.copysign(abs(cos(e)) ** .3, cos(e)), math.copysign(abs(sin(e)) ** .5, sin(e))) for e in np.linspace(0, tau, 33)[:-1]]]
    m.tube(q, (.07, .42), M['navy'], 8, axis=X, k=.6, closed=True)
    for dz in (-.4, .4): m.tube([(a * 1.01, (b - y) * 1.1 + y, c + dz) for a, b, c in q], .055, M['gold'], 6, closed=True)
    for x in (-1.44, -.72, 0, .72, 1.44):
        for g in (-1, 1): m.bolt((x, y + g * .42, 7.37), (0, g, 0), .13, M['gold'])
    out.append(put(m.build('BG_S0_Board_Band'), 'board'))
    m = Mesh(); rnd = random.Random(2)   # cracks and tape for step 1
    def crack(p, yy):
        m.tube([(a, yy(b), b) for a, b in p], [(.02 + .055 * sin(pi * (i + .6) / len(p)), .03) for i in range(len(p))], M['dark'], 5, axis=X)
    yf = lambda z: BC.y + float(rocker(np.array([z], F))[0]) - .235
    crack(CRACK[1:-1], yf); crack([(-.95, 7.55), (-.8, 8.0), (-1.0, 8.4)], yf); crack([(.2, 7.52), (.45, 6.7), (.2, 6.1), (.55, 5.4), (.3, 4.9)], yf); crack([(1.2, 7.58), (1.0, 8.1), (1.15, 8.5)], yf); crack([(-.3, 7.14), (-.75, 6.4), (-1.3, 6.1), (-1.2, 5.5)], yf)
    for x, a in ((-1.25, .15), (.55, -.2), (1.5, .1)): m.box((x, yf(7.4) - .02, 7.4), (.2, .04, .78), M['tape'], .02, (-.02, a, 0))
    out.append(put(m.build('BG_S1_Board_Cracks'), 'board'))
    m = Mesh(); yb = lambda z: BC.y - .27   # patches for step 2
    crack([(.2, 7.4), (.45, 6.7), (.2, 6.1), (.55, 5.4), (.3, 4.9)], yf); crack([(-.95, 7.3), (-.75, 6.4), (-1.3, 6.1), (-1.2, 5.5)], yf); crack([(-1.6, 2.4), (-.9, 2.9), (-.5, 2.6), (-.1, 3.2)], yf)
    for a, c, z in ((.8, 1.0, 3.1), (-.8, 1.0, 3.1)): m.box((c, yb(z), z), (.78, .05, .17), M['tape'], .02, (0, a, 0))
    m.box((-1.05, yb(4.6), 4.7), (.5, .05, .42), M['steel'], .03, (0, .12, 0)); [m.bolt((-1.05 + a * .38, yb(4.6) - .05, 4.7 + b * .3), -Y, .07, M['navy']) for a in (-1, 1) for b in (-1, 1)]
    out.append(put(m.build('BG_S23_Board_Patches'), 'board'))
    return out


def damage(M):
    out = []
    def plaster(m, c, n, L=.5, W=.17, r=0):
        n = V(n).normalized(); u = (Z.cross(n) if abs(n.z) < .9 else X).normalized(); v = n.cross(u); Q = Matrix((u, v, n)).transposed() @ Matrix.Rotation(r, 3, 'Z')
        for a, w, h, k in ((L, W, 0, 'plaster'), (L * .33, W * .8, .04, 'cream')): m.box(V(c) + n * h, (a, w, .045), M[k], .035, Q)
    m = Mesh(); plaster(m, (.95, -1.86, 13.0), (.35, -1, .7), .42, .15, .5); plaster(m, (.95, -1.9, 13.02), (.35, -1, .7), .42, .15, -.9); out.append(put(m.build('BG_S123_Plaster_Head'), 'head'))
    m = Mesh(); plaster(m, (-1.0, -2.02, 6.75), (-.45, -1, .2), .6, .2, .5); plaster(m, (-1.02, -2.06, 6.76), (-.45, -1, .2), .6, .2, -.8); out.append(put(m.build('BG_S123_Plaster_Belly'), 'spine'))
    m = Mesh(); lock(m, [(-1.15, -.75, 13.0), (-1.4, -1.0, 13.7), (-1.5, -1.05, 14.15)], [.52, .5, .34], M['lump'], 14, 3); m.ball((-1.5, -1.05, 14.15), .36, M['lump'], 14, 8)
    plaster(m, (-1.58, -1.38, 14.22), (-.2, -1, .3), .3, .11, .6); plaster(m, (-1.58, -1.41, 14.23), (-.2, -1, .3), .3, .11, -.8); out.append(put(m.build('BG_S23_Lump'), 'head'))
    m = Mesh(); a, b = V((4.2, .13, 6.72)), V((4.5, -.2, 5.98)); d = (b - a).normalized()   # bandaged forearm
    for i in range(4): m.lathe(a.lerp(b, i / 3.2), d + V((.12 * (-1) ** i, .1, 0)), [(-.16, .98), (-.12, 1.06), (.12, 1.07), (.16, .98)], M['cream'], 18)
    lock(m, [a + V((.6, -.9, -.2)), a + V((.9, -1.2, -.5)), a + V((.85, -1.3, -1.1))], [.14, .16, .05], M['cream'], 7, 3, X, .3); out.append(put(m.build('BG_S23_Bandage'), 'forearm_L'))
    m = Mesh(); m.box((-1.45, -1.62, 3.5), (.45, .06, .42), M['red'], .04, (.05, .15, -.05)); m.box((1.9, 1.24, 3.6), (.4, .06, .4), M['gold'], .04, (0, -.2, .1))
    out.append(put(m.build('BG_S23_Patches'), {'thigh_L': np.repeat([0., 1.], 24), 'thigh_R': np.repeat([1., 0.], 24)}))
    m = Mesh(); rnd = random.Random(8)   # washed up
    for i in range(7):
        t = pi * (.95 + 1.1 * i / 6); x, y = 1.95 * cos(t), -.4 + 1.85 * sin(t); lock(m, [(x * .5, y * .4, 14.0), (x * .95, y * .97, 13.3), (x * 1.1, y * 1.1, 12.6 - rnd.random() * .3), (x * 1.14, y * 1.1, 11.9 - rnd.random() * .5 * (abs(x) > 1))], [.2, .3, .24, .03], M['weed'], 7, 3, Y, .35)
    for i in range(5): e = tau * i / 5; p = V((1.35, -1.5, 13.55)); n = V((.5, -1, .7)).normalized(); u = n.cross(Z).normalized(); v = n.cross(u); lock(m, [p, p + (u * cos(e) + v * sin(e)) * .35, p + (u * cos(e) + v * sin(e)) * .72], [.24, .18, .06], M['orange'], 8)
    out.append(put(m.build('BG_S3_Seaweed'), 'head')); return out


def rig():
    d = bpy.data.armatures.new('BG_Rig'); a = bpy.data.objects.new('BG_Rig', d); bpy.context.scene.collection.objects.link(a)
    bpy.context.view_layer.objects.active = a; a.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    for n, (p, q, par) in BONES.items():
        b = d.edit_bones.new(n); b.head, b.tail = p, q
        if par: b.parent = d.edit_bones[par]
    bpy.ops.object.mode_set(mode='OBJECT'); a.select_set(False); d.display_type = 'STICK'
    for o in bpy.data.objects:
        if o.name.startswith('BG_S'): m = o.modifiers.new('Rig', 'ARMATURE'); m.object = a; o.parent = a
    return a


def make():
    reset(); bones(); M = paints(); obs = []
    for f in (body, hands, head, hair, gull, gear, board, damage):
        t = time.time(); r = f(M); obs += r; print('PART', f.__name__, sum(tri_count(o) for o in r), '%.1fs' % (time.time() - t), flush=True)
    return M, obs


if __name__ == '__main__':
    M, obs = make()
    for k in range(4): print('STATE', k, sum(tri_count(o) for o in obs if str(k) in o.name.split('_')[1]))
    rig(); bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/work/giant-raw.blend'); print('TIME', time.time() - T0)
