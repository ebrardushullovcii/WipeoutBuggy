"""CAPTAIN GORGEOUS and his manta, the kite captain. Forward is -Y, metres, origin under the comb he stands on. +X is his left.
He hangs from the manta by his own underpants, like his recruits, and has never looked better."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools import *
import anim
HI = 'draft' not in ARGS
HC, HR = V((0, -.1, 4.12)), (.70, .67, .80); PEAK = V((0, 1.45, 6.5)); K = V((0, -.2, 9.3)); TILT = anim.rot(-14); H = 6.2; E = lambda s: V((s * .285, -.57, 4.24)); ER = .235
km = lambda x, y, z=0: K + TILT @ V((x, y, z))
KE = lambda s: km(s * 1.35, -2.0, .1)
BONES = {'root': ((0, 0, 0), (0, 0, .6), None)}
def _b(n, p, q, par): BONES[n] = (tuple(p), tuple(q), par)
_b('hips', (0, .1, 1.95), (0, .08, 2.4), 'root'); _b('chest', (0, .06, 2.4), (0, 0, 3.3), 'hips'); _b('head', (0, -.02, 3.4), (0, -.05, 4.6), 'chest'); _b('wig', (0, .05, 4.55), (0, 0, 5.3), 'head'); _b('quiff', (0, -.35, 5.0), (0, -.9, 5.6), 'wig'); _b('grin', (0, -.6, 3.68), (0, -.9, 3.68), 'head'); _b('oh', (0, -.6, 3.62), (0, -.9, 3.62), 'head'); _b('hood', (0, -.05, 3.9), (0, -.05, 4.7), 'head')
_b('peak', PEAK, PEAK + Z * .6, 'root'); _b('comb', (0, -.1, .2), (0, -.9, .2), 'root'); _b('mirror', (1.36, -1.01, 3.42), (1.32, -1.06, 4.2), 'hand_L')
for s, t in ((1, '_L'), (-1, '_R')):
    e = E(s); _b('eye' + t, e, e - Y * .3, 'head'); _b('lid' + t, e, e + V((0, -.2, .2)), 'head'); _b('brow' + t, e + V((0, -.12, .3)), e + V((s * .3, -.1, .3)), 'head')
    L_ = s > 0; sh, el, wr, tip = (V((.74, .05, 3.08)), V((1.46, .1, 2.62)), V((1.36, -.88, 3.1)), V((1.36, -1.06, 3.6))) if L_ else (V((-.74, .05, 3.08)), V((-1.4, .15, 2.62)), V((-2.0, -.45, 3.0)), V((-2.25, -.85, 3.3)))
    _b('arm' + t, sh, el, 'chest'); _b('fore' + t, el, wr, 'arm' + t); _b('hand' + t, wr, tip, 'fore' + t)
    _b('thigh' + t, (s * .3, .08, 1.92), (s * .52, -.42, 1.28), 'hips'); _b('shin' + t, (s * .52, -.42, 1.28), (s * .6, -.02, .52), 'thigh' + t)
    _b('fin1' + t, km(s * 1.5, 0, .1), km(s * 3.0, .2, .4), 'kite'); _b('fin2' + t, km(s * 3.0, .2, .5), km(s * 4.6, .6, .4), 'fin1' + t); _b('fin3' + t, km(s * 4.6, .7, .35), km(s * 6.1, 1.6, -.1), 'fin2' + t); _b('horn' + t, km(s * .8, -2.0, -.05), km(s * .7, -3.1, -.3), 'kite')
    e = KE(s); _b('keye' + t, e, e - Y * .5, 'kite'); _b('klid' + t, e, e + V((0, -.3, .3)), 'kite')
_b('kite', K, km(0, -1.5), 'root'); TY = (2.35, 4.1, 5.8, 7.4, 8.9)
for i in range(4): _b('tail%d' % (i + 1), km(0, TY[i]), km(0, TY[i + 1]), 'kite' if i == 0 else 'tail%d' % i)

_o, BONES_ = {}, BONES       # parents first
while len(_o) < len(BONES_): _o.update({n: b for n, b in BONES_.items() if n not in _o and (b[2] is None or b[2] in _o)})
BONES.clear(); BONES.update(_o)


def chord(x):
    xs = [0, .1, .2, .35, .5, .65, .8, .92, 1]; return 2.3 * float(np.interp(x, xs, [-1.02, -1.0, -.93, -.72, -.45, -.13, .22, .5, .74])), 2.3 * float(np.interp(x, xs, [1.12, .98, .8, .56, .44, .45, .56, .69, .78]))
def lift(x): x = abs(x); return .8 * sin(min(1, x * 1.25) * pi * .62) - .66 * max(0, x - .55) ** 1.4 * 2
def thick(x): x = abs(x); return .13 + .62 * max(0, 1 - x / .4) ** 1.2 + .14 * (1 - x)


def paints():
    p = {}
    def add(k, *a, **q): p[k] = Paint('KC ' + k, *a, **q); return p[k]
    k = add('skin', 'd98548', .4, wear=0, grain=.35, ao=.55); m = k.math
    for s in (-1, 1):
        d = k.n('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; k.L(k.pos, d.inputs[0]); d.inputs[1].default_value = tuple(HC + V((s * .47, -.5, -.2))); r = k.n('ShaderNodeMapRange'); r.inputs[1].default_value = .24; r.inputs[2].default_value = .06; k.L(d.outputs['Value'], r.inputs[0]); k.color = k.mix(m('MULTIPLY', r.outputs[0], .55), k.color, rgb('ee6a52'))
    add('pale', 'f6c9a0', .35, wear=0, grain=.3, ao=.4); add('lip', '8f3f2c', .4, wear=0, grain=.2, ao=.3); add('mouth', '4a1024', .5, wear=0, grain=.3); add('tongue', 'f2707c', .35, wear=0, grain=.3); add('tooth', 'fffaf0', .12, wear=0, grain=.1, ao=.3); add('lash', '10182a', .5, wear=0, grain=.2)
    add('hair', '26348f', .2, wear=.35, wear_col='7fa0ff', grain=.7, ao=.8); add('hair2', '4f78f0', .18, wear=.3, wear_col='b8d0ff', grain=.5, ao=.6)
    w = add('suit', '119aa0', .5, wear=.2, wear_col='7fe0dc', grain=.5, ao=.65); add('lapel', 'fff2da', .5, wear=.2, wear_col='e6c79a', grain=.4, ao=.5); add('flame', 'ff6a22', .4, wear=.2, grain=.6); add('gold', 'ffb52a', .22, .45, wear=.4); add('navy', '1b3354', .5, wear=.3, wear_col='7f96ad'); add('teal', '12a5a8', .45, wear=.3); add('lime', 'b8e000', .4, wear=.2)
    c = add('pants', 'ffffff', .55, wear=0, grain=.3, ao=.45, image='hearts', image_scale=.95); add('elastic', 'b8e000', .6, wear=0, grain=.4); add('cord', '232a44', .6, wear=.2)
    e = add('eye', 'fffaf0', .12, wear=0, grain=.03, ao=.2)
    for s in (-1, 1): q = E(s); e.decal('iris', projector('ir%d' % s, (q.x - s * .02, q.y - ER, q.z), X, Z, .29, .29, .6), .15)
    e = add('keye', 'fffaf0', .14, wear=0, grain=.05, ao=.25)
    for s in (-1, 1): q = KE(s); e.decal('iris', projector('ki%d' % s, q + V((s * .02, -.5, -.22)), X, V((0, -.45, 1)), .74, .74, 1.4), .1)
    b = add('buckle', 'ffb52a', .25, .4, wear=.3); b.decal('buckle', projector('bk', (0, -.6, 2.36), X, Z, .62, .62, 1.2), .2)
    t = add('manta', 'f0148c', .4, wear=.25, wear_col='ff9ccb', grain=.6, ao=.6); sep = t.n('ShaderNodeSeparateXYZ'); t.decal('portrait', projector('po', km(0, .2, .6), -X, TILT @ -Y, 4.6, 4.6, 3), .15)
    u = add('belly', 'ffd9b0', .45, wear=0, grain=.45, ao=.55); u.decal('manta_face', projector('mf', km(0, -.35, -.6), X, TILT @ -Y, 4.4, 3.3, 3), .1); add('rim', 'ffbf2e', .32, wear=.3); add('klid', 'c40f74', .4, wear=0, grain=.3, ao=.4); add('stripe', 'f0148c', .42, wear=.2)
    for i in (0, 1): c = add('glass%d' % i, 'bfeaf5', .06, wear=0, grain=.05, ao=.1); c.decal('mirror%d' % i, projector('mi%d' % i, MC + MN * .06, MR_, MU, .92, .92, .6), .2)
    add('plaster', 'e8a878', .7, wear=.3, wear_col='ffe0b8', grain=.5); add('tape', '9fb0b8', .4, wear=.3, grain=.5); add('lump', 'ff6a78', .4, wear=0, grain=.4)
    return {k: v.finish() for k, v in p.items()}


MC = V((1.34, -1.02, 4.12)); MN = V((-.62, .72, .0)).normalized(); MU = V((0, 0, 1)); MR_ = MU.cross(-MN).normalized() * -1       # the mirror's middle and where it looks: at him


def limbs(o, bs, k=.1):
    c = coords(o); D_ = []
    for b in bs: a, q = [np.array(v, F) for v in BONES[b][:2]]; d = q - a; t = np.clip(((c - a) @ d) / (d @ d), 0, 1); D_.append(np.linalg.norm(c - a - t[:, None] * d, axis=1))
    A = np.exp(-(np.stack(D_, 1) - np.min(D_, 0)[:, None]) / k); A /= A.sum(1, keepdims=True); return put(o, four({b: A[:, i] for i, b in enumerate(bs)}))
B = lambda n: (V(BONES[n][0]), V(BONES[n][1]))
C = lambda a, b, ra, rb, k=.14, f=None: ('+', cone(a, b, ra, rb, f), k)


def captain(M):
    out = []; q = 1.45 if HI else .55; T = lambda n: max(60, int(n * q)); h = .042 if HI else .065
    # jumpsuit: chest like a barrel, waist like a wasp, enormous bell-bottoms, collar wide open
    pr = [('+', ell((0, .06, 2.95), (.82, .56, .58)), 0), ('+', ell((0, .1, 2.45), (.55, .44, .5)), .3), ('+', ell((0, .12, 1.98), (.58, .48, .38)), .15)] + [('+', ell((s * .34, -.3, 3.02), (.4, .26, .32)), .12) for s in (-1, 1)]
    for t in ('_L', '_R'): a, b = B('arm' + t); c, d = B('fore' + t); pr += [('+', ell(a, (.34, .32, .32)), .15), C(a, b, .27, .22), C(b, c.lerp(d, .55), .22, .27), C(c.lerp(d, .5), c.lerp(d, .8), .27, .36, .1)]
    top = solid('KC_S0123_Suit', pr, T(4200), M['suit'], h); out.append(limbs(top, ('hips', 'chest', 'arm_L', 'fore_L', 'arm_R', 'fore_R'), .12))
    for s, t in ((1, '_L'), (-1, '_R')):
        a, b = B('thigh' + t); c, d = B('shin' + t); o = solid('KC_S0123_Leg' + t, [C(a, b, .31, .25), C(b, c.lerp(d, .55), .25, .3), C(c.lerp(d, .5), c.lerp(d, .97), .3, .5, .2)], T(1100), M['suit'], h); out.append(limbs(o, ('hips', 'thigh' + t, 'shin' + t), .1)); m = Mesh()
        for i in range(7): e = tau * i / 7; n = V((cos(e), sin(e), 0)); f = d + Z * .05; lock(m, [f + n * .5, f + n * .47 + Z * .22 + V((.03, 0, 0)), f + n * .37 + Z * .42, f + n * .34 + Z * (.6 + .12 * (i % 2))], [.16, .13, .08, .01], M['flame'], 7, 2, Z, .35)
        g = V((s * .12, -1, 0)).normalized(); f = V((d.x, d.y, .43)); m.ball(f + g * .32 - Z * .02, (.27, .52, .19), M['gold'], 14, 7, (0, 0, s * .12)); m.box(f + g * .3 - Z * .12, (.27, .5, .07), M['navy'], .05, (0, 0, s * .12)); m.box(f - g * .12 - Z * .06, (.18, .13, .15), M['navy'], .05, (0, 0, s * .12)); out.append(put(m.build('KC_S0123_Boot' + t), 'shin' + t))
    # skin: chest in the open collar, neck, hands
    o = solid('KC_S0123_Chest', [('+', ell((0, -.2, 3.12), (.36, .4, .52), (-.12, 0, 0)), 0), C(V((0, .0, 3.2)), V((0, -.03, 3.65)), .32, .3, .1), ('&', lambda P: P[1] - F(.35), 0)], T(500), M['skin'], h); out.append(put(o, 'chest'))
    m = Mesh(); on = caster([top])
    for s in (-1, 1):       # collar like the wings of a stealth plane
        g = []
        for i, u in enumerate(np.linspace(0, 1, 6)): c0 = V((s * (.08 + .3 * u), -.62 + .5 * u ** 1.4, 2.62 + .82 * u)); w = V((s * (.56 - .3 * u), -.12 + .3 * u, .1 + .42 * u)); g.append([c0 + w * v + V((0, -.12, 0)) * sin(pi * v) for v in np.linspace(0, 1, 5)])
        e = sheet(m, g if s > 0 else [r[::-1] for r in g], M['flame'], .05, M['lapel']); m.tube(e, .035, M['gold'], 5, closed=True)
    m.tube([V((cos(a) * .37, -.02 - sin(a) * .33, 3.46 + .07 * sin(a))) for a in np.linspace(0, tau, 19)[:-1]], .11, M['lime'], 7, closed=True)       # a silk scarf in his crew's colour
    m.ball((0, -.44, 3.36), (.14, .1, .12), M['lime'], 9, 5)
    for x in (-1, 1): m.tube([V((0, -.45, 3.34)), V((x * .1, -.6, 3.16)), V((x * .16, -.62, 2.96)), V((x * .2, -.6, 2.8))], [(.06, .04), (.15, .05), (.17, .05), (.1, .03)], M['lime'], 7, axis=X)
    m.tube([V((cos(a) * .5, .1 - sin(a) * .46, 2.3 + .04 * cos(2 * a))) for a in np.linspace(0, tau, 25)[:-1]], (.17, .07), M['gold'], 7, closed=True, axis=Z, k=.6); m.lathe((0, -.42, 2.34), (0, -1, .04), [(-.05, .34), (.1, .34), (.15, .29), (.16, 0)], M['buckle'], 22); vs = len(m.v)
    o = m.build('KC_S0123_Collar'); w = st(coords(o)[:, 2], 2.45, 2.62); out.append(put(o, {'chest': w, 'hips': 1 - w})); m = Mesh(); own = []
    for t in ('_L', '_R'):          # four gold stripes, because he's a captain, and flames on the shoulders
        a, b = B('fore' + t); d = (b - a).normalized()
        for i in range(4): n0 = len(m.v); c = a.lerp(b, .3 + .11 * i); r = .275 + .018 * i; u = d.cross(Z).normalized(); v = d.cross(u); m.tube([c + (u * cos(e) + v * sin(e)) * r for e in np.linspace(0, tau, 15)[:-1]], (.035, .03), M['gold'], 5, closed=True, axis=d); own += ['fore' + t] * (len(m.v) - n0)
        n0 = len(m.v); a, b = B('arm' + t); s = 1 if t == '_L' else -1
        for i in range(6): e = -.9 + .36 * i; n = V((s * cos(e) * .3, sin(e) * -1, .72)).normalized(); d = (b - a).normalized(); p = a + n * .31; lock(m, [p - d * .1, p + d * .14, p + d * (.34 + .1 * (i % 2)) - n * .05], [.1, .09, .01], M['flame'], 6, 2, n, .4)
        own += ['arm' + t] * (len(m.v) - n0)
    o = m.build('KC_S0123_Stripes'); w = np.array(own); out.append(put(o, {b: (w == b).astype(float) for b in dict.fromkeys(own)}))
    # hands: one holds the mirror, the other is a finger gun
    c, tip = B('hand_L'); o = solid('KC_S0123_Hand_L', [('+', ell(c + V((-.02, -.1, .2)), (.19, .22, .25)), 0)] + [C(c + V((-.1, -.24, .08 + .11 * i)), c + V((.14, -.28, .1 + .11 * i)), .075, .07, .03) for i in range(4)] + [C(c + V((.1, .0, .3)), c + V((-.08, -.2, .52)), .08, .065, .04)], T(620), M['skin'], .04); out.append(put(o, 'hand_L'))
    c, tip = B('hand_R'); d = (tip - c).normalized(); u = d.cross(Z).normalized(); v = u.cross(d); o = solid('KC_S0123_Hand_R', [('+', ell(c + d * .2, (.2, .22, .2)), 0), C(c + d * .3 + v * .08, c + d * .78 + v * .1, .085, .07, .04), C(c + d * .15 + v * .16, c + d * .2 + v * .5, .085, .07, .05)] + [C(c + d * .36 - v * (.02 + .11 * i) + u * .02, c + d * .3 - v * (.04 + .11 * i) + u * .2, .078, .07, .03) for i in range(3)], T(620), M['skin'], .04); out.append(put(o, 'hand_R'))
    m = Mesh(); f = V((1.36, -1.01, 3.4)); m.tube([f - Z * .32, f, V((1.34, -1.02, 3.62))], [.075, .06, .07], M['gold'], 9); m.ball(f - Z * .36, .1, M['gold'], 9, 5); u, v = MN.cross(Z).normalized(), Z
    m.tube([MC + (u * cos(e) + v * sin(e)) * .5 for e in np.linspace(0, tau, 25)[:-1]], .085, M['gold'], 8, closed=True, axis=MN); m.lathe(MC - MN * .05, -MN, [(-.02, .48), (.05, .46), (.09, .3), (.1, 0)], M['gold'], 18)
    for i in range(5): e = pi / 2 + (i - 2) * .42; m.ball(MC + (u * cos(e) + v * sin(e)) * .62, .1 - .012 * abs(i - 2), M['stripe'], 8, 5)
    out.append(put(m.build('KC_S0123_Mirror'), 'mirror'))
    for i, c_ in ((0, '0'), (1, '123')): m = Mesh(); m.lathe(MC - MN * .02, MN, [(0, .46), (.05, .46), (.06, 0)], M['glass%d' % i], 22); out.append(put(m.build('KC_S%s_Glass' % c_), 'mirror'))
    return out


def head(M):
    out = []; q = 1.45 if HI else .55; T = lambda n: max(60, int(n * q)); h = .036 if HI else .06
    pr = [('+', ell(HC, HR), 0), ('+', ell(HC + V((0, -.12, -.42)), (.57, .52, .44)), .25), ('+', ell(HC + V((0, -.5, -.68)), (.3, .24, .22)), .15), ('-', ell(HC + V((0, -.78, -.7)), (.035, .1, .12)), .08), ('+', ell(HC + V((0, -.72, -.08)), (.12, .2, .15), (.25, 0, 0)), .08), ('+', ell(HC + V((0, -.8, -.14)), (.15, .13, .12)), .05)]
    pr += [('+', ell(HC + V((s * .69, .04, -.08)), (.1, .17, .22)), .06) for s in (-1, 1)]; o = solid('KC_S0123_Head', pr, T(2200), M['skin'], h); on = caster([o]); out.append(put(o, 'head')); W_ = lambda x, z, l: on(V((x, -.4, HC.z + z)), -Y, l, 3) or V((x, -.7, HC.z + z))
    def plate(m, rim, mt, l, rows=4):
        cx, cz = sum(p[0] for p in rim) / len(rim), sum(p[1] for p in rim) / len(rim); k0 = len(m.v); m.v.append(W_(cx, cz, l)); n = len(rim)
        for r in range(1, rows + 1): m.v += [W_(cx + (x - cx) * r / rows, cz + (z - cz) * r / rows, l) for x, z in rim]
        for i in range(n): m.face((k0, k0 + 1 + i, k0 + 1 + (i + 1) % n), mt)
        for r in range(rows - 1):
            for i in range(n): a, b = k0 + 1 + r * n + i, k0 + 1 + r * n + (i + 1) % n; m.face((a, a + n, b + n, b), mt)
    # the smile he practises, well below the nose
    f = lambda x: -.44 + .16 * x * x + .035 * x; g = lambda x: f(x) - .27 * (1 - x * x) ** .6; xs = np.linspace(-1, 1, 15); w = .38; m = Mesh(); rim = [(x * w, f(x)) for x in xs] + [(x * w, g(x)) for x in xs[::-1][1:-1]]; plate(m, rim, M['mouth'], .014)
    xs2 = np.linspace(-.93, .93, 13); plate(m, [(x * w, f(x) - .012) for x in xs2] + [(x * w, f(x) - .012 - .15 * (1 - x * x) ** .42) for x in xs2[::-1]], M['tooth'], .03, 3)
    for x in (-.6, -.3, 0, .3, .6): m.tube([W_(x * w, f(x) - .02, .036), W_(x * w, f(x) - .14 * (1 - x * x) ** .42, .036)], (.008, .006), M['lip'], 4)
    m.tube([W_(x, z, .012) for x, z in rim], .03, M['lip'], 6, closed=True); c = W_(.6 * w, f(.6) - .05, .08); ring = [c + V((sin(i * pi / 4) * (.13 if i % 2 == 0 else .035), 0, cos(i * pi / 4) * (.13 if i % 2 == 0 else .035))) for i in range(8)]; k = len(m.v); m.v += ring + [c - Y * .03, c + Y * .02]; [m.face((k + i, k + (i + 1) % 8, k + 8), M['tooth']) for i in range(8)]; [m.face((k + (i + 1) % 8, k + i, k + 9), M['tooth']) for i in range(8)]; out.append(put(m.build('KC_S0123_Grin'), 'grin'))
    m = Mesh(); rim = [(cos(e) * .19, -.53 + sin(e) * .16) for e in np.linspace(0, tau, 19)[:-1]]; plate(m, rim, M['mouth'], .014); plate(m, [(cos(e) * .11, -.62 + sin(e) * .05) for e in np.linspace(0, tau, 13)[:-1]], M['tongue'], .025, 2); m.tube([W_(x, z, .012) for x, z in rim], .034, M['lip'], 6, closed=True); out.append(put(m.build('KC_S0123_Oh'), 'oh'))
    for s, t in ((1, '_L'), (-1, '_R')):
        e = E(s); m = Mesh(); m.ball(e, (ER, ER, ER * 1.1), M['eye'], 18, 10, (pi / 2, 0, 0)); out.append(put(m.build('KC_S0123_Eye' + t), 'eye' + t)); m = Mesh(); ax_ = V((s * -.1, -.55, 1)).normalized(); u = (X - ax_ * ax_.x).normalized(); v = ax_.cross(u); R = ER * 1.13
        m.loft([(e + ax_ * sin(a) * R, u * cos(a) * R if i < 5 else V(), v * cos(a) * R if i < 5 else V()) for i, a in enumerate([(pi / 2) * i / 5 for i in range(6)])], M['skin'], 18, False); m.tube([e + (u * cos(a) + v * sin(a)) * R for a in np.linspace(0, tau, 19)[:-1]], .02, M['lash'], 5, closed=True)
        for a in ((-1.1, -.75, -.4) if s > 0 else (-2.04, -2.39, -2.74)): d = u * cos(a) + v * sin(a); m.tube([e + d * R, e + d * R * 1.22 + ax_ * .02, e + d * R * 1.42 + ax_ * .08], [.026, .02, .004], M['lash'], 4)
        out.append(put(m.build('KC_S0123_Lid' + t), 'lid' + t)); m = Mesh(); p = lambda x, z, l=.03: W_(s * x, z, l); lock(m, [p(.1, .37), p(.26, .47, .05), p(.44, .47, .05), p(.6, .34)], [.04, .062, .05, .012], M['hair'], 7, 3, Z); out.append(put(m.build('KC_S0123_Brow' + t), 'brow' + t))
    # what is really under the hair: pale, shiny, one last curl
    o = solid('KC_S0123_Bald', [('+', ell(HC + V((0, .03, .1)), (.715, .69, .745)), 0), ('&', lambda P: F(HC.z + .42) - P[2] - F(.18) * P[1], .03)], T(420), M['pale'], h); m = Mesh(); a = HC + V((0, .03, .84)); m.tube([a, a + V((.04, 0, .14)), a + V((-.05, -.02, .24)), a + V((-.02, -.05, .34)), a + V((.07, -.05, .32))], [.018, .018, .016, .014, .006], M['hair'], 5); out.append(put(join('KC_S0123_Bald', [o, m.build('c')]), 'head')); return out


def wig(M):
    out = []; q = 1.45 if HI else .55; T = lambda n: max(60, int(n * q)); m = Mesh()
    base_ = [('+', ell(HC + V((0, .1, .12)), (.8, .76, .78)), 0), ('-', rbox(HC + V((0, -.72, -.42)), (1.2, .66, .78), .1), .06), ('-', rbox(HC + V((0, 0, -.98)), (1.3, 1.3, .55), .05), .05), ('-', ell(HC + V((0, 0, -.05)), (.69, .66, .74)), .02)]
    q3 = lambda x, y, z: V((x, y, z)); sweep = lambda u, w: [q3(u * .5, -.66, 4.74), q3(u * .62, -.98, 5.02), q3(u * .78 + w * .1, -1.3, 5.5), q3(u * .8 + w * .1, -.98, 6.02), q3(u * .7, -.3, 5.98), q3(u * .56, .34, 5.62), q3(u * .46, .82, 5.0), q3(u * .32, .84, 4.3)]
    def pomp(code_, wild):
        """The pompadour: a fat roll far out over the forehead, everything else combed back from it."""
        rn = random.Random(5); jit = lambda a: V((rn.uniform(-a, a), rn.uniform(-a, a), rn.uniform(-a, a))) if wild else V()
        pr = [('+', ell((0, -.72, 5.5), (.84, .56, .52), (.25, 0, 0)), 0), ('+', ell((0, -.5, 5.02), (.6, .36, .42)), .2), ('+', ell((0, -.05, 5.35), (.72, .72, .5), (-.35, 0, 0)), .3), ('+', ell((0, .45, 4.95), (.64, .5, .62)), .3)] + base_
        for u in np.linspace(-.9, .9, 8): pr.append(('-', chain([tuple(p + jit(.06)) for p in sweep(u, 0)], [.01, .04, .06, .065, .06, .05, .04, .01], .05), .1))       # comb lines
        o = solid('pomp', pr, T(3400), M['hair'], .045 if HI else .065); m = Mesh()
        on_p = caster([o]); c = V((.03, 0, 4.95))
        for u in (-.62, .0, .62):       # shine, combed flat into the wave
            p = [on_p(V(a), V(a) - c, .0, 3) for a in curve([tuple(q) for q in sweep(u, .1)[1:7]], 3)]; p = [q for q in p if q]; k = len(p); m.tube(p, [(.02 + .11 * sin(pi * i / (k - 1)) ** .7, .012 + .04 * sin(pi * i / (k - 1)) ** .7) for i in range(k)], M['hair2'], 7, axis=X)
        a = V((.24, -.86, 5.04)); m.tube([a, a + V((.05, -.12, .08)), a + V((.14, -.17, -.04)), a + V((.13, -.12, -.2)), a + V((.02, -.07, -.28)), a + V((-.08, -.07, -.2)), a + V((-.05, -.1, -.1)), a + V((.02, -.12, -.12))], [.08, .1, .1, .085, .07, .055, .04, .012], M['hair'], 8, axis=Y)       # the famous curl
        for s in (-1, 1): [lock(m, [HC + V((s * .7, -.1 + .17 * i, .42)), HC + V((s * .83, -.02 + .17 * i, .05)), HC + V((s * .77, .02 + .19 * i, -.3 - .05 * i))], [.1, .13, .03], M['hair2' if i % 2 else 'hair'], 7, 2, Y, .6) for i in range(5)]
        if wild:
            for i in range(9): a = V((rn.uniform(-.6, .7), rn.uniform(-.9, .5), 5.55)); d = V((rn.uniform(-.5, .5), rn.uniform(-.4, .4), rn.uniform(.3, .6))); lock(m, [a, a + d * .6, a + d + V((.1, -.1, -.05)), a + d * 1.2 + V((.2, -.15, -.25))], [.08, .07, .05, .01], M['hair2' if i % 2 else 'hair'], 6, 2)
            for x in (-.45, 0, .45): m.box(HC + V((x, -.64 + .2 * x * x, .56)), (.15, .05, .11), M['tape'], .03, (.35, 0, x))       # so that's how it stays on
        n0 = 0
        o = join('KC_S%s_Wig' % code_, [o, m.build('l')])
        if wild: o.data.transform(Matrix.Translation(HC) @ anim.rot(0, 9, 0).to_4x4() @ Matrix.Translation(-HC))
        c = coords(o); w = st(-c[:, 1] + .8 * (c[:, 2] - 4.7), .2, 1.1) * st(c[:, 2], 4.75, 5.35); return put(o, {'quiff': w * .8, 'wig': 1 - w * .8})
    out += [pomp('013', 0), pomp('2', 1)]
    m = Mesh(); a = V((.1, -1.12, 5.2))
    lock(m, [a, a + V((.12, -.3, .1)), a + V((.2, -.42, -.25)), a + V((.12, -.3, -.6)), a + V((.2, -.42, -.75))], [.05, .07, .06, .05, .01], M['hair2'], 7, 3, X); out.append(put(m.build('KC_S1_Loose_Strand'), 'quiff')); return out


def underpants(M):
    """Three metres of stretched cotton: the weak spot."""
    out = []; m = Mesh(); a = V((0, .3, 2.12)); R = [(V((0, .12, 1.92)), .5, .44), (V((0, .2, 2.12)), .62, .46), (V((0, .5, 2.5)), .72, .42), (V((0, .86, 3.3)), .8, .4), (V((0, 1.14, 4.4)), .7, .33), (V((0, 1.34, 5.5)), .46, .23), (PEAK - Z * .12, .22, .14), (PEAK, .12, .1)]; q = curve([(*c, x, y) for c, x, y in R], 3)
    m.loft([(V(p[:3]), X * p[3], (Y * .94 + Z * -.34) * p[4]) for p in q], M['pants'], 20); m.tube([V((cos(e) * .6, .2 + sin(e) * .52, 2.2 + .12 * sin(e))) for e in np.linspace(0, tau, 23)[:-1]], (.075, .05), M['elastic'], 6, closed=True, axis=Z)
    m.lathe(PEAK - Z * .1, Z, [(-.12, .14), (-.1, .22), (.12, .22), (.14, .14)], M['gold'], 12); m.tube([PEAK + V((.17 * cos(e), 0, .26 + .17 * sin(e))) for e in np.linspace(0, tau, 13)[:-1]], .05, M['gold'], 6, closed=True, axis=Y); o = m.build('KC_S012_Pants'); c = coords(o); t = np.clip((c[:, 2] - 2.3) / (PEAK.z - 2.4), 0, 1); out.append(put(o, {'peak': t, 'hips': 1 - t}))
    m = Mesh()
    for (x, y, z), (u_, v_) in (((-.2, .98, 3.9), (.24, .2)), ((.3, .72, 3.0), (.2, .24))): m.box((x, y - .3, z), (u_, .04, v_), M['tape'], .03, (-.28, .15, .2)); m.box((x, y + .46, z), (u_, .04, v_), M['tape'], .03, (-.28, .15, .2))
    o = m.build('KC_S2_Patches'); c = coords(o); t = np.clip((c[:, 2] - 2.3) / (PEAK.z - 2.4), 0, 1); out.append(put(o, {'peak': t, 'hips': 1 - t}))
    # after the elastic snaps: over his head, looking out through the leg holes
    pr = [('+', ell(HC + V((0, .02, .02)), (.86, .84, .92)), 0), ('-', ell(HC + V((0, 0, 0)), (.78, .76, .84)), .02), ('-', rbox(HC + V((0, 0, -.95)), (2, 2, .52), .05), .04)] + [('-', ell(HC + V((s * .3, -.8, .1)), (.25, .5, .27)), .04) for s in (-1, 1)]
    o = solid('hood', pr, 1500 if HI else 800, M['pants'], .045); m = Mesh(); m.tube([HC + V((cos(e) * .84, sin(e) * .82 + .02, -.44)) for e in np.linspace(0, tau, 27)[:-1]], (.1, .05), M['elastic'], 6, closed=True, axis=Z); on = caster([o])
    for s in (-1, 1): r = [on(HC + V((s * .3 + cos(e) * .29, -.4, .1 + sin(e) * .31)), -Y, .02, 2) for e in np.linspace(0, tau, 19)[:-1]]; r = [p for p in r if p]; m.tube(r, .045, M['elastic'], 6, closed=True)
    m.tube([HC + V((0, .1, .9)), HC + V((.05, .3, 1.25)), HC + V((-.1, .62, 1.2)), HC + V((-.05, .85, .85))], [.34, .24, .16, .04], M['pants'], 9); out.append(put(join('KC_S3_Hood', [o, m.build('t')]), 'hood')); return out


def comb(M):
    """His board is his comb."""
    out = []; sp = [('+', rbox((-.42, -.1, .26), (.24, 2.5, .15), .12), 0), ('+', cyl((-.42, 2.35, .26), 2, .4, .14, .1), .15), ('-', cyl((-.42, 2.38, .26), 2, .16, .5, .02), .04), ('+', rbox((.72, -2.42, .24), (1.0, .17, .11), .08), .05), ('+', rbox((.72, 1.95, .24), (1.0, .17, .11), .08), .05)]
    out.append(put(solid('KC_S0123_Comb', sp, 900 if HI else 600, M['gold'], .055), 'comb')); parts = {'0123': Mesh(), '01': Mesh(), '0': Mesh()}; n = 15
    for i in range(n): y = -2.1 + 3.75 * i / (n - 1); m = parts['0' if i in (3, 10) else '01' if i in (2, 4, 11, 12) else '0123']; m.loft([(V((x, y, .24)), Y * w * a, Z * .09 * a) for x, a in ((-.3, 1), (.5, .95), (1.3, .7), (1.66, .3)) for w in (.085,)], M['gold'], 6, k=.7)
    for c_, m in parts.items(): out.append(put(m.build('KC_S%s_Teeth' % c_), 'comb'))
    m = Mesh()
    for y in (-.62, .5): m.tube([V((-.55, y, .4)), V((-.3, y, .62)), V((.1, y, .66)), V((.45, y, .6)), V((.62, y, .36))], (.13, .035), M['stripe'], 6, axis=Y)
    return out


def manta(M):
    out = []; Ti = TILT.transposed(); nx = 61 if HI else 29; nc = 20 if HI else 10; v, f, mi = [], [], []; xs = [-1 + 2 * i / (nx - 1) for i in range(nx)]
    for side in (1, -1):        # top sheet, then belly
        k0 = len(v)
        for x in xs:
            a, b = chord(abs(x))
            for j in range(nc + 1): u = j / nc; y = a + (b - a) * u; v.append(km(x * H, y, lift(x) + side * thick(x) * (max(0, 1 - (2 * u - 1) ** 2)) ** .6 * (1 if abs(x) < .999 else .3)))
        for i in range(nx - 1):
            for j in range(nc): q = (k0 + i * (nc + 1) + j, k0 + (i + 1) * (nc + 1) + j, k0 + (i + 1) * (nc + 1) + j + 1, k0 + i * (nc + 1) + j + 1); f.append(q if side > 0 else q[::-1]); mi.append(0 if side > 0 else (1 if abs(xs[i] + xs[i + 1]) / 2 < .47 else 0))
    me = D.meshes.new('manta'); me.from_pydata([tuple(p) for p in v], [], f); me.materials.append(M['manta']); me.materials.append(M['belly']); me.polygons.foreach_set('material_index', mi); me.shade_smooth(); o = D.objects.new('manta', me); bpy.context.scene.collection.objects.link(o); b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.004); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    m = Mesh(); m.tube([km(x * H, chord(abs(x))[0] - .04, lift(x)) for x in xs], [.06] + [.17] * (nx - 2) + [.06], M['rim'], 8); m.tube([km(x * H, chord(abs(x))[1] + .01, lift(x)) for x in xs], [.04] + [.07] * (nx - 2) + [.04], M['rim'], 6); body = join('KC_S0123_Manta', [o, m.build('r')])
    def fins(c, y_tail=False):
        q = (c - np.array(K, F)) @ np.array(TILT, F); x = q[:, 0]; ax = np.abs(x); a, b_, c_ = st(ax, 1.1, 2.0), st(ax, 2.5, 3.5), st(ax, 4.1, 5.1); W = {'kite': 1 - a}
        for s, t in ((1, '_L'), (-1, '_R')): k = x * s > 0; W['fin1' + t] = a * (1 - b_) * k; W['fin2' + t] = b_ * (1 - c_) * k; W['fin3' + t] = c_ * k
        return W
    out.append(put(body, four(fins(coords(body)))))
    for s, t in ((1, '_L'), (-1, '_R')):
        m = Mesh(); lock(m, [km(s * .85, -1.95, -.05), km(s * 1.02, -2.6, -.12), km(s * .85, -3.15, -.3), km(s * .45, -3.35, -.45), km(s * .22, -3.2, -.5)], [.3, .33, .28, .2, .05], M['rim'], 10, 3); out.append(put(m.build('KC_S0123_Horn' + t), 'horn' + t)); e = KE(s); m = Mesh(); m.ball(e, .46, M['keye'], 18, 10); out.append(put(m.build('KC_S0123_KEye' + t), 'keye' + t))
        m = Mesh(); ax_ = V((0, .35, 1)).normalized(); u = X; w_ = ax_.cross(u); R = .5; m.loft([(e + ax_ * sin(a) * R, u * cos(a) * R if i < 5 else V(), w_ * cos(a) * R if i < 5 else V()) for i, a in enumerate([(pi / 2) * i / 5 for i in range(6)])], M['klid'], 18, False); m.tube([e + (u * cos(a) + w_ * sin(a)) * R for a in np.linspace(0, tau, 19)[:-1]], .04, M['lash'], 5, closed=True)
        for a in ((-.9, -.55, -.2) if s > 0 else (-2.24, -2.59, -2.94)): d = u * cos(a) + w_ * sin(a); m.tube([e + d * R, e + d * R * 1.3 - Z * .02, e + d * R * 1.6 + Z * .1], [.055, .045, .01], M['lash'], 5)
        out.append(put(m.build('KC_S0123_KLid' + t), 'klid' + t))
    m = Mesh(); P = [km(0, y, .04 * sin(y)) for y in np.linspace(2.2, 8.9, 21)]; R = [.3 - .22 * i / 20 for i in range(21)]
    for i in range(10): m.tube(P[2 * i:2 * i + 3], R[2 * i:2 * i + 3], M['stripe' if i % 2 == 0 else 'rim'], 9)
    e = P[-1]
    for s in (-1, 1): m.tube([e - TILT @ Y * .1, e + V((s * .5, .05, .18)), e + V((s * 1.0, .15, .28)), e + V((s * 1.12, .15, .05))], [(.12, .08), (.4, .12), (.46, .1), (.2, .03)], M['rim'], 9, axis=Z)
    m.ball(e, .2, M['stripe'], 9, 5); o = m.build('KC_S0123_Tail'); c = coords(o); y = ((c - np.array(K, F)) @ np.array(TILT, F))[:, 1]; a, b_, c_ = [st(y, TY[i] - .6, TY[i] + .6) for i in (1, 2, 3)]; k = st(y, 2.1, 2.6); out.append(put(o, four({'kite': 1 - k, 'tail1': k * (1 - a), 'tail2': a * (1 - b_), 'tail3': b_ * (1 - c_), 'tail4': c_})))
    m = Mesh(); W_ = []
    for x, y in ((-3.0, -.4), (-1.1, 1.1), (1.1, 1.1), (3.0, -.4)):
        e = km(x, y, lift(x / H) - thick(x / H) * .8); n0 = len(m.v); m.tube([PEAK + V((x * .05, 0, .36)), e], .045, M['cord'], 5); W_ += [(None, 0)] * (len(m.v) - n0)
    o = m.build('KC_S012_Cords'); c = coords(o); z = c[:, 2]; t = (z > 7.6).astype(float); W = {n: a * t for n, a in fins(c).items()}; W['peak'] = 1 - t; out.append(put(o, four(W)))
    on = caster([body])
    def cross(name, p, side, L):
        m = Mesh(); n = TILT @ V((0, 0, side))
        for a in (.6, -.8): d = TILT @ V((cos(a), sin(a), 0)); pts = [on(km(*p) + d * q, n, .05 + (.05 if a < 0 else 0), 4) for q in np.linspace(-L, L, 7)]; pts = [x for x in pts if x]; m.tube(pts, (L * .3, .06), M['plaster'], 7, axis=d.cross(n), k=.6)
        o = m.build(name); return put(o, four(fins(coords(o))))
    out += [cross('KC_S123_Plaster1', (2.7, .1, 0), -1, .7), cross('KC_S123_Plaster2', (-2.9, .2, 0), 1, .7), cross('KC_S23_Plaster3', (-3.6, .2, 0), -1, .7), cross('KC_S23_Plaster4', (3.3, .0, 0), 1, .8)]; return out


TEXEL = (('Head', 2.4), ('Grin', 2.6), ('Oh', 2.4), ('_Eye', 2.6), ('_Lid', 2), ('Bald', 1.5), ('Brow', 1.6), ('Glass', 1.8), ('Hood', 1.4), ('Collar', 1.3), ('Hand', 1.5), ('Manta', .8), ('Tail', .8))
def make(): reset(); M = paints(); return M, captain(M) + head(M) + wig(M) + underpants(M) + comb(M) + manta(M)
def show(obs, k):
    for o in obs: o.hide_render = str(k) not in o.name.split('_')[1] or o.name == 'KC_S0123_Oh'


if __name__ == '__main__':
    M, obs = make()
    for k in range(4): print('STATE', k, sum(tri_count(o) for o in obs if str(k) in o.name.split('_')[1]))
    print({o.name[3:]: tri_count(o) for o in obs}); bpy.ops.wm.save_as_mainfile(filepath=WORK + '/kite-raw.blend')
    if 'look' in ARGS:
        for k, tag, A, T_, L in ((0, 'f', (8, -26, 3), (0, 0, 5.6), 38), (0, 's', (28, -3, 6), (0, 1.5, 5.6), 38), (0, 'c', (1.2, -6.8, 4.5), (0, -.3, 4.1), 45), (0, 't', (3, -8, 36), (0, 1.6, 8), 40), (0, 'b', (-10, 22, 8), (0, 0, 5.6), 38), (2, 'd', (2.6, -7.6, 4.6), (0, -.2, 4.1), 42), (3, 'e', (1.2, -7, 4.5), (0, -.3, 4.1), 45)): show(obs, k); quick(WORK + '/kcap_%s.png' % tag, A, T_, L, (700, 560), 8, -.1)
