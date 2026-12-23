"""Kite surfer in the desert: the kite is a vulture now, with a napkin round its neck and its knife and fork ready. The surfer thinks they stand on a board. It is a serving plate, and they are the main course."""
import coast
from kit import *
kids = coast.load('kids')
old = coast.load('kite', [
    (coast.cut('kite', "    # manta\n", "    # cords from the kite"), "    H, lift, fw = vulture(m, cord)\n"),
    (coast.cut('kite', "    # little board, still strapped on\n", "    return m\n"), "    plate_(m); garnish(m, T, a, h)\n"),
    ("a_ * .01], P_['hair'], 8, sub=1)", "a_ * .01], P_['hair'], 7, sub=1)"), ("art='shorts-kite'", "art='shorts-desert'")], dict(vulture=lambda *k: vulture(*k), plate_=lambda *k: plate_(*k), garnish=lambda *k: garnish(*k)))
K, TILT, BONES = old.K, old.TILT, old.BONES; H = 2.75; W = lambda x, y, z: K + TILT @ V((x, y, z))
def paints():
    P = {k: Paint(k, *a, **q) for k, a, q in (
        ('wing', ('16324f', .5), dict(art='vulture', wear=.1)), ('feather', ('f4fbff', .5), dict(art='feather', wear=0)), ('navy', ('16324f', .5), dict(wear=.1)), ('fluff', ('f4fbff', .8), dict(wear=0, ao=.5)), ('bald', ('ff7f9c', .4), dict(wear=0)), ('beak', ('ffb31c', .3), dict(wear=.2)), ('beak tip', ('3a2438', .3), dict(wear=0)),
        ('bird eye', ('fff8e9', .2), dict(art='eye-vulture', wear=0, grain=.1, ao=.2)), ('napkin', ('ffffff', .75), dict(art='gingham', wear=0, grain=.3)), ('silver', ('dfe9f2', .22), dict(metal=.35, wear=0, grain=.4)), ('tongue', ('e0355f', .3), dict(wear=0)), ('handle', ('ffd21f', .35), dict(wear=.2)),
        ('lettuce', ('63c21e', .5), dict(wear=0, grain=1.6)), ('lemon', ('ffe03a', .4), dict(art='lemon', wear=0)), ('tomato', ('e8261c', .18), dict(wear=0)))}
    return P


def lift(x): return .34 * sin(min(1, abs(x) * 1.25) * pi * .62) - .28 * max(0, abs(x) - .55) ** 1.4 * 2
def fw(x):      # which wing bones carry a point, the same as for the manta
    s = '.L' if x > 0 else '.R'; x = abs(x) * H; return 'kite' if x < .5 else mixw('kite', 'fin_1' + s, ease((x - .5) / .5)) if x < 1 else 'fin_1' + s if x < 1.5 else mixw('fin_1' + s, 'fin_2' + s, ease((x - 1.5) / .5)) if x < 2 else 'fin_2' + s


def vulture(m, cord):
    P = m.desert = paints(); m.part = 'wings'; Ti = TILT.transposed()
    lead = lambda x: float(np.interp(x, [0, .15, .3, .5, .65, .8], [-.86, -.84, -.74, -.46, -.36, -.30])); trail = lambda x: float(np.interp(x, [0, .08, .16, .3, .45, .6, .8], [1.02, .98, .82, .68, .66, .68, .62]))
    hs = [0, .12, .22, .32, .42, .52, .615, .71, .80]; xs = [-x for x in hs[:0:-1]] + hs; rows = []; ws = []
    for x in xs: i = hs.index(abs(x)); a, b = lead(abs(x)), trail(abs(x)) + (.055 if i % 2 else -.055) * (i > 0); th = .05 + .22 * max(0, 1 - abs(x) / .30) ** 1.2 + .03 * (1 - abs(x)); rows.append((W(x * H, (a + b) / 2, lift(x)), TILT @ Y * (b - a) / 2, TILT @ Z * th)); ws.append(fw(x))
    def art(p, u, f): q = Ti @ (V(p) - K); return (.5 + q.x / 5.6, (.0 if .25 < f < .75 else .5) + .5 * (1.2 - q.y) / 2.4)
    m.tx = .8; m.loft(rows, P['wing'], 10, w=ws, art=art, cap=3); m.tx = 1
    for s in (1, -1):       # finger feathers
        m.bone = 'fin_2' + ('.L' if s > 0 else '.R')
        for x0, y0, x1, y1, r in ((.77, -.20, .985, -.44, .10), (.785, .02, 1.0, -.10, .11), (.785, .25, .985, .24, .11), (.77, .47, .945, .58, .10)): A, B = (W(s * x * H, y, lift(x)) for x, y in ((x0, y0), (x1, y1))); m.tube([A, A.lerp(B, .55), A.lerp(B, .85), B], [(r, .03), (r * 1.15, .028), (r * .8, .022), (r * .12, .01)], P['feather'], 4, axis=(B - A).cross(TILT @ Z), vs=[1, .5, .3, 0], cap=0)
    m.part = 'tail'; m.bone = 'kite'
    for x in (-2, -1, 0, 1, 2): A, B = W(x * .07, .85, -.01), W(x * .27, 1.62 - .07 * x * x, -.02); m.tube([A, A.lerp(B, .6), A.lerp(B, .88), B], [(.09, .03), (.15, .025), (.11, .02), (.02, .01)], P['feather'], 4, axis=X, vs=[1, .5, .3, 0], cap=0)
    tl = [W(0, y, z) for y, z in ((1.1, -.03), (1.7, .01), (2.1, .0), (2.8, -.04), (3.5, .02), (3.95, .08))]; m.tube(tl, [.03, .028, .026, .024, .022, .02], cord, 3, w=['kite', 'tail_1', mixw('tail_1', 'tail_2', .5), 'tail_2', 'tail_2', 'tail_2'])
    for i, (b, y, z, r) in enumerate((('tail_1', 1.95, .01, 1.15), ('tail_2', 2.85, -.03, 1.05), ('tail_2', 3.75, .05, .95))):       # a proper kite tail, with bows
        m.bone = b; c = W(0, y, z); q = P['handle'] if i % 2 else P['napkin']; m.ball(c, (.06 * r, .075 * r, .06 * r), P['navy'], 5, 3)
        for s in (1, -1): m.tube([c, c + (TILT @ V((s * .15, 0, .05))) * r, c + (TILT @ V((s * .30, 0, .02))) * r], [(.03 * r, .025 * r), (.12 * r, .055 * r), (.155 * r, .02 * r)], q, 4, axis=TILT @ Y, cap=2)
    # neck, ruff and head
    m.part = 'vulture head'; m.bone = 'kite'; c = W(0, -.80, .05); d = TILT @ V((0, -1, .12)); n = 14
    m.loft([(c + d * y, X * r, (TILT @ V((0, .12, 1))) * r * .82) for y, r in ((-.16, .30), (-.02, .47), (.13, .44), (.20, .20))], P['fluff'], n, cap=0, fn=lambda p, i: (c + d * (-.16, -.02, .13, .20)[i]) + (V(p) - (c + d * (-.16, -.02, .13, .20)[i])) * (1 if i in (0, 3) else 1.09 if round(atan2((V(p) - c).x, (V(p) - c).z) / tau * n) % 2 else .90))
    m.tube([c, W(0, -1.0, .16), W(0, -1.16, .20)], [.17, .145, .15], P['bald'], 8, cap=0)
    M0 = m.M; m.M = Matrix.Translation(W(0, -1.24, .14)) @ rot(20).to_4x4(); m.ball((0, 0, .02), (.285, .30, .275), P['bald'], 12, 7, k=.95)
    for s in (1, -1):
        c = V((s * .135, -.205, .085)); R = Matrix.Rotation(.36 * s, 3, 'Z') @ rot(6); m.ball(c, (.135, .10, .15), P['bird eye'], 10, 6, R, art=kids.planar(c, R, .135, .15))
        m.tube([(s * .035, -.335, .165), (s * .15, -.325, .235), (s * .29, -.215, .265)], [(.035, .035), (.05, .045), (.018, .02)], P['navy'], 5)
    m.tube([(0, -.20, -.055), (0, -.36, -.045), (0, -.50, -.085), (0, -.565, -.20), (0, -.535, -.31)], [(.135, .105), (.115, .095), (.085, .08), (.055, .055), (.008, .01)], [P['beak'], P['beak'], P['beak'], P['beak tip']], 7, axis=X)
    m.tube([(0, -.20, -.15), (0, -.34, -.165), (0, -.43, -.155)], [(.105, .05), (.085, .04), (.03, .015)], P['beak'], 5, axis=X); m.tube([(.05, -.33, -.135), (.095, -.45, -.165), (.115, -.485, -.25), (.12, -.475, -.29)], [(.045, .018), (.05, .018), (.045, .016), (.012, .008)], P['tongue'], 4, axis=X)
    for x, y, z, l in ((-.03, .02, .28, .17), (.03, .05, .28, .21), (.0, .10, .27, .15)): m.tube([(x, y, z), (x * 2.2, y + .03, z + l * .6), (x * 5, y - .02, z + l)], [.02, .017, .003], P['navy'], 4)
    m.M = M0
    # napkin, tied behind the neck
    m.part = 'napkin'; c = W(0, -.97, -.27); f = (TILT @ V((0, .50, -1))).normalized(); u, th = X, X.cross(f)
    m.loft([(c - f * .08, u * .20, th * .05), (c + f * .06, u * .36, th * .035), (c + f * .30, u * .34, th * .02), (c + f * .56, u * .05, th * .012)], P['napkin'], 8, k=.8, art=lambda p, a, i: (.5 + p[0] / .8, .5 + (V(p) - c).dot(f) / .8))
    # knife and fork, held upright like a guest who has waited too long
    m.part = 'cutlery'
    for s, t in ((1, '.L'), (-1, '.R')):
        m.bone = 'fin_1' + t; x = .475; c = W(s * x * H, -.50, lift(x) + .02); d = (TILT @ V((s * .16, -.42, 1))).normalized(); u = (X - d * d.dot(X)).normalized(); v = d.cross(u); m.ball(c, (.15, .13, .125), P['navy'], 7, 4)
        for i in range(2): e = c + u * (-.06 + .12 * i) + v * .10 * (1 if v.y < 0 else -1); m.ball(e, (.066, .06, .085), P['navy'], 5, 3)
        m.tube([c - d * .21, c - d * .17, c + d * .19], [.05, .062, .045], P['handle'], 5, cap=1); q = c + d * .17; d = d * .80
        if s > 0: m.tube([q, q + d * .08, q + d * .13 - u * .015, q + d * .42 - u * .02, q + d * .60 + u * .035, q + d * .66 + u * .07], [(.03, .03), (.035, .028), (.085, .02), (.10, .018), (.065, .015), (.01, .008)], P['silver'], 4, axis=u)
        else:
            m.tube([q, q + d * .14, q + d * .22, q + d * .30], [(.03, .03), (.032, .026), (.115, .022), (.135, .022)], P['silver'], 4, axis=u)
            for i in (-1, 0, 1): m.tube([q + d * .28 + u * .10 * i, q + d * .50 + u * .105 * i, q + d * .60 + u * .10 * i], [(.034, .022), (.03, .02), (.008, .008)], P['silver'], 4, axis=u, cap=2)
    return H, lift, fw


def plate_(m):
    """A serving platter: wide and low enough to stand on, narrow enough that the kicking legs pass it in Fall."""
    P = m.desert; m.part = 'plate'; m.bone = 'board'; c = (0, -.38, 0); w = .385; pr = ((.070, .68), (.150, .99), (.162, .97), (.128, .80), (.122, 0)); m.loft([((0, c[1], z), X * w * r, Y * .66 * r) for z, r in pr], P['silver'], 14, cap=1)
    n = 16; e = lambda i, r, z: V((w * r * sin(tau * i / n), c[1] - .66 * r * cos(tau * i / n), z)); calm = lambda i: abs(sin(tau * i / n)) > .7      # only a narrow green edge where the sandals stand
    R = [[m.vert(e(i, *q) if calm(i) else e(i, r + (.05 if i % 2 else -.03) * k, z + (.028 if i % 2 else -.012) * k)) for i in range(n)] for r, z, k, q in ((.80, .135, 0, (.93, .158)), (1.0, .190, 1, (1.04, .164)), (.93, .16, .8, (.98, .148)))]      # wavy lettuce all around
    for a, b in ((0, 1), (1, 2)):
        for i in range(n): j = (i + 1) % n; f = (R[a][i], R[a][j], R[b][j], R[b][i]); f = f if a == 0 else f; no = (m.v[f[1]] - m.v[f[0]]).cross(m.v[f[2]] - m.v[f[0]]); f = f if (no.z > 0) == (a == 0) else f[::-1]; m.face(f, P['lettuce'], [(0, 0), (.09, 0), (.09, .12), (0, .12)], [(.5, .5)] * 4)
    for x, y, r, t in ((.19, -.86, 20, .10), (-.21, .04, -30, .10)): M = Matrix.Translation((x, y, .195)) @ rot(-16, 0, r).to_4x4(); m.M = M; m.plate([(.12 * cos(t_), .12 * sin(t_) + .06) for t_ in [tau * i / 9 for i in range(9)]], .04, P['lemon'], inset=.97); m.M = Matrix()
    for x, y in ((-.17, -.92), (.21, .13)): m.ball((x, y, .19), .052, P['tomato'], 6, 4)


def garnish(m, T, a, h):
    """A sprig of lettuce and a slice of lemon in the hair."""
    P = m.desert; m.part = 'garnish'; m.bone = 'head'; m.M = T
    for g, l, w in ((-.55, .30, .085), (.05, .36, .10), (.6, .28, .08)): b = V((a * .80, -a * .02, h * .95)); d = V((.42 + .1 * g, -.10 + g * .42, .9)).normalized(); m.tube([b, b + d * l * .5, b + d * l * .82, b + d * l + X * .05], [(.02, .02), (w, .016), (w * 1.05, .014), (w * .3, .008)], P['lettuce'], 4, axis=(-d.y, d.x, 0))
    m.plate([(.105 * cos(t_), .105 * sin(t_)) for t_ in [tau * i / 9 for i in range(9)]], .035, P['lemon'], rot(-6, 0, 48), (a * 1.02, -a * .10, h * 1.0), inset=.97); m.M = Matrix()


ENEMY = {**old.ENEMY}
