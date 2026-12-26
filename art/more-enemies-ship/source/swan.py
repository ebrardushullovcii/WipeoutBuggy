"""Kite surfer on the cruise ship: the waiter folds the napkins into swans. This one was folded so well that it flew off, with a guest on the hook. The menu he stands on asks for formal dress."""
import borrow; from borrow import coast
from kit import *
kids = coast.load('kids')
old = coast.load('kite', [
    (coast.cut('kite', "    # manta\n", "    # cords from the kite"), "    H, lift, fw = napkin(m, cord)\n"),
    (coast.cut('kite', "    # little board, still strapped on\n", "    return m\n"), "    menu(m)\n"),
    ("a_ * .01], P_['hair'], 8, sub=1)", "a_ * .01], P_['hair'], 7, sub=1)"), ("art='shorts-kite'", "art='shorts-ship'"), ("Paint('shorts', 'b8e000'", "Paint('shorts', '1b2a5c'")], dict(napkin=lambda *k: napkin(*k), menu=lambda *k: menu(*k)))
K, TILT, BONES, PEAK = old.K, old.TILT, old.BONES, old.PEAK; H = 2.75; W = lambda x, y, z: K + TILT @ V((x, y, z)); Ti = TILT.transposed()
def paints():
    return {k: Paint(k, *a, **q) for k, a, q in (
        ('linen', ('fffaf0', .85), dict(art='swan', wear=0, ao=.8)), ('fold', ('fffaf0', .85), dict(wear=0, ao=.8)), ('hem', ('1f4fc4', .8), dict(wear=0)), ('gold', ('ffc12e', .25), dict(wear=0, metal=.3)), ('beak', ('ff7a1f', .5), dict(wear=0)), ('olive', ('8fae2a', .3), dict(wear=0)), ('pimento', ('e8261c', .3), dict(wear=0)), ('pick', ('f0c987', .6), dict(wear=0)),
        ('ribbon', ('1f4fc4', .5), dict(art='ribbon', wear=0)), ('menu', ('fff6e2', .55), dict(art='menu', wear=0)), ('leather', ('7a1f2e', .5), dict(wear=.3)))}


def lift(x): return .34 * sin(min(1, abs(x) * 1.25) * pi * .62) - .28 * max(0, abs(x) - .55) ** 1.4 * 2
def fw(x):      # which wing bones carry a point, the same as for the manta
    s = '.L' if x > 0 else '.R'; x = abs(x) * H; return 'kite' if x < .5 else mixw('kite', 'fin_1' + s, ease((x - .5) / .5)) if x < 1 else 'fin_1' + s if x < 1.5 else mixw('fin_1' + s, 'fin_2' + s, ease((x - 1.5) / .5)) if x < 2 else 'fin_2' + s


def napkin(m, cord):
    P = m.ship = paints(); m.part = 'wings'
    lead = lambda x: float(np.interp(x, [0, .12, .30, .55, .80, 1], [-.55, -.80, -1.02, -.95, -.62, -.12])); trail = lambda x: float(np.interp(x, [0, .12, .30, .50, .75, 1], [.55, .92, 1.12, 1.05, .80, .30]))
    hs = [0, .07, .14, .22, .30, .38, .46, .54, .62, .70, .78, .86, .93, 1]; xs = [-x for x in hs[:0:-1]] + hs; rows = []
    for i, x in enumerate(xs):      # pleated like a fan: every other row stands higher and reaches further back
        k = hs.index(abs(x)); a, b = lead(abs(x)), trail(abs(x)) + (.13 if k % 2 else 0); z = lift(x) + (.085 if k % 2 else -.02) * (k > 0); rows.append((W(x * H, (a + b) / 2, z), TILT @ Y * (b - a) / 2, TILT @ Z * (.030 if k else .10)))
    def art(p, u, f): q = Ti @ (V(p) - K); return (.5 + q.x / 5.6, (.0 if .25 < f < .75 else .5) + .5 * (1.4 - q.y) / 2.8)
    m.tx = .8; m.loft(rows, P['linen'], 8, w=[fw(x) for x in xs], art=art, cap=3); m.tx = 1
    # the folded body, with an edge on top
    m.part = 'swan'; m.bone = 'kite'; up = TILT @ Z; keel = lambda p, i: V(p) + up * (.10 * max(0, 1 - abs((Ti @ (V(p) - K)).x) / .12) if (Ti @ (V(p) - K)).z > .05 else 0)
    m.loft([(W(0, y, z), X * a, up * b) for y, z, a, b in ((1.05, .16, .02, .02), (.75, .08, .22, .17), (.30, .0, .37, .28), (-.20, -.02, .40, .30), (-.60, .03, .30, .27), (-.86, .10, .19, .22))], P['fold'], 10, k=1.35, cap=3, fn=keel)
    for i in range(-2, 3): a = i * .34; b = W(i * .06, .72, .14); e = W(sin(a) * .52, 1.05 + .52 * cos(a) * .6, .55 - .06 * abs(i)); m.tube([b, b.lerp(e, .55), e], [(.05, .02), (.13, .022), (.012, .012)], P['fold'], 5, axis=X, cap=2)      # tail fan
    m.part = 'neck'      # an S, folded flat
    L = [(0, -.62, .06), (0, -1.02, .16), (0, -1.28, .46), (0, -1.20, .82), (0, -1.02, 1.12), (0, -1.06, 1.38), (0, -1.28, 1.48)]; m.tube([W(*p) for p in L], [(.24, .24), (.20, .22), (.155, .18), (.125, .15), (.115, .135), (.135, .145), (.120, .115)], P['fold'], 8, k=1.3, sub=2, axis=X, cap=2)
    m.lathe(W(0, -1.10, .23), TILT @ V((0, -.55, .75)), [(-.075, .225), (-.075, .262), (.075, .245), (.075, .205)], P['gold'], 14, cap=0)      # its napkin ring
    m.tube([W(0, -1.22, 1.46), W(0, -1.46, 1.44), W(0, -1.72, 1.33)], [(.125, .095), (.090, .055), (.012, .012)], P['beak'], 7, k=1.2, axis=X, cap=2)
    for s in (1, -1):      # olives for eyes, on a toothpick
        c = W(s * .165, -1.20, 1.555); R = TILT @ Matrix.Rotation(.5 * s, 3, 'Z'); m.ball(c, .088, P['olive'], 9, 6, R); m.ball(c + R @ V((s * .020, -.070, .012)), (.040, .032, .040), P['pimento'], 7, 4, R)
    m.tube([W(-.30, -1.20, 1.56), W(.30, -1.20, 1.56)], .012, P['pick'], 4, axis=Z)
    # ribbon, where the coast's ray has its tail
    m.part = 'ribbon'; path = [(0, .80, .02), (.05, 1.25, .06), (-.04, 1.75, .02), (.04, 2.35, .06), (-.04, 3.0, .02), (.02, 3.65, .08), (0, 4.05, .16)]; w = ['kite', mixw('kite', 'tail_1', .4), 'tail_1', mixw('tail_1', 'tail_2', .6), 'tail_2', 'tail_2', 'tail_2']
    m.tube([W(*p) for p in path], [(.06, .02), (.15, .02), (.16, .02), (.17, .02), (.17, .02), (.18, .02), (.19, .02)], P['ribbon'], 5, axis=X, sub=2, w=w, cap=2, k=.8, art=lambda p, u, f: (.5 + p[0] * 2.3, ((Ti @ (V(p) - K)).y - .8) / 3.3)); m.bone = 'tail_2'
    for s in (1, -1): m.tube([W(0, 3.98, .15), W(s * .20, 4.12, .22), W(s * .40, 4.04, .20), W(s * .38, 3.88, .14)], [(.03, .03), (.10, .03), (.12, .03), (.03, .02)], P['hem'], 6, axis=Y, cap=2)
    return H, lift, fw


def menu(m):
    """As wide as the surfboard. The words are on both sides, for whoever he flies over."""
    P = m.ship; m.part = 'menu'; m.bone = 'board'; art = lambda p, u, f: (.75 + .25 * p[0] / .235 if .25 < f < .75 else .25 - .25 * p[0] / .235, (.55 - p[1]) / 1.5)
    rows = [(-.93, .225), (-.90, .235), (.50, .235), (.53, .225)]; m.loft([((0, y, .135), X * w, Z * (.012 if i in (0, 3) else .024)) for i, (y, w) in enumerate(rows)], P['menu'], 12, k=.25, art=art)
    for s in (1, -1): m.tube([(s * .235, y, .135) for y in (-.93, -.2, .53)], .022, P['leather'], 5, axis=X)
    for y in (-.93, .53): m.tube([(-.235, y, .135), (.235, y, .135)], .022, P['leather'], 5)
    m.tube([(.10, .53, .13), (.13, .72, .08), (.08, .86, .05)], [(.02, .01), (.03, .01), (.045, .012)], P['gold'], 5, axis=X)      # a tassel, it is that kind of restaurant


ENEMY = {**old.ENEMY}
