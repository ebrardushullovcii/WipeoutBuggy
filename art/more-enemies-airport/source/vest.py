"""Kite surfer at the airport: the life vest was under the seat, as promised, and it did inflate. It just didn't stop. The board is the safety card, which nobody has read."""
import borrow; from borrow import coast
from kit import *
kids = coast.load('kids')
old = coast.load('kite', [
    (coast.cut('kite', "    # manta\n", "    # cords from the kite"), "    H, lift, fw = vest(m, cord)\n"),
    (coast.cut('kite', "    # little board, still strapped on\n", "    return m\n"), "    card(m); mask(m)\n"),
    ("art='shorts-kite'", "art='shorts-airport'"), ("Paint('shorts', 'b8e000'", "Paint('shorts', '12a79c'")], dict(vest=lambda *k: vest(*k), card=lambda *k: card(*k), mask=lambda *k: mask(*k)))
K, TILT, BONES, PEAK = old.K, old.TILT, old.BONES, old.PEAK; H = 2.75; W = lambda x, y, z: K + TILT @ V((x, y, z))
def paints():
    return {k: Paint(k, *a, **q) for k, a, q in (
        ('vest', ('ffcf1f', .4), dict(art='vest', wear=0, ao=.5)), ('seam', ('ff9d00', .5), dict(wear=0)), ('strap', ('16264f', .7), dict(art='strap', wear=0)), ('buckle', ('16264f', .35), dict(wear=0)), ('valve', ('e0243f', .3), dict(wear=0)), ('whistle', ('ff6a1f', .25), dict(wear=0)), ('light', ('fffbe0', .1), dict(wear=0, ao=0)),
        ('card', ('ffffff', .3), dict(art='safety-card', wear=0, ao=.3)), ('card edge', ('2f62e0', .4), dict(wear=0)), ('mask', ('ffcf1f', .3), dict(wear=0)), ('mask in', ('fff1d2', .5), dict(wear=0)), ('hose', ('eaf6ff', .3), dict(wear=0)))}


def lift(x): return .34 * sin(min(1, abs(x) * 1.25) * pi * .62) - .28 * max(0, abs(x) - .55) ** 1.4 * 2
def fw(x):      # which wing bones carry a point, the same as for the manta
    s = '.L' if x > 0 else '.R'; x = abs(x) * H; return 'kite' if x < .5 else mixw('kite', 'fin_1' + s, ease((x - .5) / .5)) if x < 1 else 'fin_1' + s if x < 1.5 else mixw('fin_1' + s, 'fin_2' + s, ease((x - 1.5) / .5)) if x < 2 else 'fin_2' + s


def vest(m, cord):
    P = m.port = paints(); Ti = TILT.transposed(); up = TILT @ Z
    def art(p, u, f): q = Ti @ (V(p) - K); return (.5 + q.x / 5.6, (.0 if .25 < f < .75 else .5) + .5 * (1.4 - q.y) / 2.8)
    # one fat tube that goes round like the real one: down one side, round the neck, down the other
    m.part = 'vest'; half = [(.52, 1.10, .26), (.95, 1.12, .40), (1.62, .98, .47), (2.12, .48, .50), (2.26, -.15, .50), (1.98, -.74, .49), (1.35, -1.06, .47), (.66, -1.15, .45)]; L = half + [(0, -1.17, .43)] + [(-x, y, r) for x, y, r in half[::-1]]
    q = curve(L, 2); m.tx = .8; m.tube([W(x, y, lift(x / H)) for x, y, r in q], [(r, r * .82) for x, y, r in q], P['vest'], 10, axis=up.cross(Y), w=[fw(x / H) for x, y, r in q], art=lambda p, u, f: (art(p, u, 0)[0], min(.985, max(.515, art(p, u, 0)[1]))), cap=3)      # both halves look the same out there
    # the part in the middle, with the instructions on both sides
    xs = [-1.95, -1.4, -.8, -.3, .3, .8, 1.4, 1.95]; m.loft([(W(x, 0, lift(x / H)), TILT @ Y * .98, up * .075) for x in xs], P['vest'], 8, k=.55, w=[fw(x / H) for x in xs], art=art, cap=0); m.tx = 1
    # what you should pull, blow and hear
    m.part = 'vest things'
    for s in (1, -1):
        a = 1.62 * s; m.bone = 'fin_1' + ('.L' if s > 0 else '.R'); b = W(a * .98, -1.30, lift(a / H) - .22); m.tube([b, b + V((0, -.16, -.10)), b + V((-.06 * s, -.22, -.34)), b + V((-.12 * s, -.18, -.52))], [.075, .07, .06, .055], P['valve'], 6, axis=X); m.lathe(b + V((-.12 * s, -.18, -.50)), (-.1 * s, .05, -1), [(0, .085), (.10, .085), (.12, .05)], P['seam'], 7)
    b = W(.80, -1.50, lift(.80 / H) - .10); m.bone = fw(.80 / H); m.tube([b + V((0, .1, .1)), b, b + V((.02, -.03, -.34))], .016, cord, 4, cap=0); m.lathe(b + V((-.07, -.03, -.44)), X, [(0, .11), (.14, .11)], P['whistle'], 9); m.tube([b + V((0, -.04, -.36)), b + V((0, -.27, -.37))], (.05, .035), P['whistle'], 5, axis=X, cap=2)
    m.bone = 'kite'; c = W(-.55, -1.46, lift(.2) + .16); m.ball(c, (.12, .13, .15), P['light'], 8, 5); m.lathe(c - Z * .12, Z, [(-.06, .12), (.05, .14)], P['valve'], 8)
    # the belt trails where the coast's ray has its tail. It is still not buckled
    m.part = 'belt'; w = ['kite', 'kite', mixw('kite', 'tail_1', .6), mixw('tail_1', 'tail_2', .5), 'tail_2', 'tail_2', 'tail_2']
    for s in (1, -1): m.tube([W(*p) for p in ((s * .75, .75, .16), (s * .50, 1.35, .22), (s * .30, 1.9, .10), (s * .22, 2.5, .02), (s * .20, 3.1, .08), (s * .26, 3.6 - .2 * s, .16), (s * .32, 3.95 - .3 * s, .12))], [(.10, .022)] * 7, P['strap'], 4, axis=X, sub=2, w=w, cap=2)
    m.bone = 'tail_2'
    for s in (1, -1): c = W(s * .33, 4.05 - .3 * s, .12); R = TILT; m.loft([(c + TILT @ V((0, y, 0)), X * a, up * .045) for y, a in (((-.14, .13), (.10, .15), (.12, .10)) if s > 0 else ((-.14, .15), (.0, .15), (.05, .08), (.22, .08)))], P['buckle'] if s < 0 else P['valve'], 6, k=.5)
    return H, lift, fw


def card(m):
    """Stiff enough to surf on. Both feet stand on DO NOT SURF."""
    P = m.port; m.part = 'card'; m.bone = 'board'; rows = [(-1.10, .30), (-1.02, .205), (-.88, .135), (-.66, .105), (-.30, .10), (.06, .105), (.26, .13)]
    m.loft([((0, y, z), X * .42, (Z * .9 + Y * (.45 if i < 2 else 0)) * .020) for i, (y, z) in enumerate(rows)], P['card'], 8, k=.35, cap=0, art=lambda p, u, f: (.5 + p[0] / .86, 1 - (p[1] + 1.10) / 1.36))
    for s in (1, -1): m.tube([(s * .425, y, z) for y, z in rows], .024, P['card edge'], 4, axis=X, cap=3)
    for y, z in (rows[0], rows[-1]): m.tube([(-.425, y, z), (.425, y, z)], .024, P['card edge'], 4, axis=Y, cap=3)


def mask(m):
    """An oxygen mask fell out of somewhere, too."""
    P = m.port; m.part = 'mask'; m.bone = 'wedgie'; a = PEAK + V((.05, .06, .02)); c = V((.34, .42, 2.20)); m.tube([a, V((.24, .46, 2.58)), c + Z * .10], .016, P['hose'], 4, cap=0, sub=1); m.lathe(c + Z * .10, -Z, [(0, .03), (.03, .075), (.15, .115), (.15, .095), (.05, .055), (.05, 0)], [P['mask'], P['mask'], P['mask'], P['mask in'], P['mask in']], 9, cap=0)


ENEMY = {**old.ENEMY}
