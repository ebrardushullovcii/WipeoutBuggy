"""Kite surfer on the moon: no wind, no kite. So he hooked his underpants to a small satellite that has been looking for the way home for years, and now both are lost. He stands on its spare dish."""
import borrow; from borrow import coast
from kit import *
kids = coast.load('kids')
old = coast.load('kite', [
    (coast.cut('kite', "    # manta\n", "    # cords from the kite"), "    H, lift, fw = satellite(m, cord)\n"),
    (coast.cut('kite', "    # little board, still strapped on\n", "    return m\n"), "    dish(m)\n"),
    ("art='shorts-kite'", "art='shorts-moon'"), ("Paint('shorts', 'b8e000'", "Paint('shorts', '2b3f9e'")], dict(satellite=lambda *k: satellite(*k), dish=lambda *k: dish(*k)))
K, TILT, BONES, PEAK = old.K, old.TILT, old.BONES, old.PEAK; H = 2.75; W = lambda x, y, z: K + TILT @ V((x, y, z)); Ti = TILT.transposed()
def paints():
    return {k: Paint(k, *a, **q) for k, a, q in (
        ('panel', ('1f56c8', .28), dict(art='sat-panel', wear=0)), ('gold', ('f2ab26', .28), dict(metal=.35, wear=0, grain=1.6)), ('white', ('f4f7ff', .4), dict(wear=.1)), ('steel', ('c3cfdd', .3), dict(metal=.3, wear=0)), ('inside', ('dbe4f2', .5), dict(wear=0)),
        ('sat eye', ('fff8e9', .15), dict(art='eye-worried', wear=0, grain=.1, ao=.2)), ('lid', ('d9821a', .4), dict(wear=0)), ('red', ('ff3a2a', .3), dict(wear=0)), ('ink', ('141a33', .4), dict(wear=0)), ('tongue', ('ff6873', .5), dict(wear=0)), ('note', ('fffdf4', .7), dict(art='sat-note', wear=0)))}


def lift(x): return 0
def fw(x):      # which wing bones carry a point, the same as for the manta
    s = '.L' if x > 0 else '.R'; x = abs(x) * H; return 'kite' if x < .5 else mixw('kite', 'fin_1' + s, ease((x - .5) / .5)) if x < 1 else 'fin_1' + s if x < 1.5 else mixw('fin_1' + s, 'fin_2' + s, ease((x - 1.5) / .5)) if x < 2 else 'fin_2' + s


def satellite(m, cord):
    P = m.moon = paints(); art = lambda p, u, f: (lambda q: (.5 + q.x / 5.6, (.0 if .25 < f < .75 else .5) + .5 * (.72 - q.y) / 1.44))(Ti @ (V(p) - K))
    m.part = 'panels'; m.tx = .8
    for s in (1, -1):
        for x0, x1 in ((.66, 1.68), (1.78, 2.75)):      # flapping is not what they were made for
            xs = [x0, (x0 + x1) / 2, x1]; m.loft([(W(s * x, 0, 0), TILT @ Y * .72, TILT @ Z * .045) for x in xs], P['panel'], 8, k=.3, cap=3, w=[fw(s * x / H) for x in xs], art=art)
    m.tx = 1
    for s in (1, -1): xs = [.30, .8, 1.3, 1.75, 2.2, 2.72]; m.tube([W(s * x, 0, .035) for x in xs], .045, P['steel'], 5, w=[fw(s * x / H) for x in xs], cap=0, axis=Y)
    # the body, wrapped in foil like leftovers
    m.part = 'satellite'; m.bone = 'kite'; up = TILT @ Z; f = lambda p, i: V(p) + V((sin(p[1] * 23 + p[2] * 9), 0, cos(p[0] * 21 + i * 2))) * .012
    m.loft([(W(0, y, 0), X * r, up * r * .92) for y, r in ((.62, .30), (.58, .40), (.20, .43), (-.25, .43), (-.62, .40), (-.66, .32))], P['gold'], 12, k=.55, cap=3, fn=f)
    m.loft([(W(0, y, 0), X * r, up * r * .92) for y, r in ((.10, .44), (.10, .475), (-.04, .475), (-.04, .44))], P['white'], 12, k=.55, cap=0)
    m.lathe(W(0, .60, 0), TILT @ Y, [(0, .13), (.08, .15), (.24, .24), (.22, .17), (.10, .05)], P['ink'], 9, cap=0)
    # a face: two lenses and a mouth that would like to phone home
    m.part = 'satellite face'; M0 = m.M; m.M = Matrix.Translation(W(0, -.66, .04)) @ rot(16).to_4x4()
    for s in (1, -1):
        c = V((s * .205, -.09, .10)); R = Matrix.Rotation(.22 * s, 3, 'Z'); m.lathe((s * .19, .05, .10), (s * .1, -1, 0), [(0, .19), (.13, .20), (.16, .17)], P['steel'], 10, cap=0); m.ball(c, (.165, .10, .165), P['sat eye'], 11, 6, R, art=kids.planar(c, R, .165, .165))
        m.tube([(s * .06, -.17, .335), (s * .21, -.19, .30), (s * .36, -.13, .20)], [(.03, .025), (.045, .03), (.02, .02)], P['lid'], 5, axis=Y)
    m.tube([(-.16, -.045, -.20), (-.07, -.07, -.145), (.05, -.07, -.15), (.15, -.045, -.215)], [.02, .032, .032, .02], P['ink'], 5, sub=1)
    m.M = M0
    # its dish, which listens hard, and an aerial with a lamp
    m.part = 'aerials'; T = Matrix.Translation(W(.05, .12, .40)) @ rot(-38, 10).to_4x4(); m.M = T; m.tube([(0, 0, -.06), (0, 0, .13)], .045, P['steel'], 5, cap=0); m.lathe((0, 0, .12), Z, [(0, 0), (.02, .16), (.10, .32), (.185, .42), (.20, .40), (.115, .29), (.05, .12), (.04, 0)], [P['white']] * 4 + [P['inside']] * 3, 12, cap=0); m.tube([(0, 0, .15), (0, 0, .42)], .018, P['steel'], 4, cap=0); m.ball((0, 0, .44), .05, P['red'], 6, 4); m.M = Matrix()
    a = W(-.22, .42, .34); b = W(-.42, .62, .98); m.tube([a, b], [.022, .012], P['steel'], 4, cap=0); m.ball(b, .055, P['red'], 6, 4)
    # its cable, with the plug still on, where the coast's ray has its tail
    m.part = 'cable'; path = [(0, .74, -.02), (.10, 1.10, -.10), (-.05, 1.55, .04), (.08, 2.1, -.03), (-.06, 2.7, .03), (.04, 3.3, -.02), (0, 3.70, .02)]; w = ['kite', 'kite', mixw('kite', 'tail_1', .7), mixw('tail_1', 'tail_2', .5), 'tail_2', 'tail_2', 'tail_2']
    m.tube([W(*p) for p in path], .042, P['red'], 5, sub=2, w=w, cap=0, axis=X); m.bone = 'tail_2'; d = TILT @ Y; m.lathe(W(0, 3.66, .02), d, [(0, .05), (.06, .13), (.22, .15), (.26, .13)], P['ink'], 8)
    for s in (1, -1): m.tube([W(s * .065, 3.90, .02), W(s * .065, 4.10, .02)], .026, P['steel'], 4)
    return H, lift, fw


def dish(m):
    """Low at the sides, so the kicking legs pass, as with the desert's platter."""
    P = m.moon; m.part = 'dish'; m.bone = 'board'; c = (0, -.39, 0)
    m.loft([((c[0], c[1], z), X * r * .78, Y * r) for z, r in ((.055, 0), (.065, .30), (.115, .50), (.200, .62), (.215, .60), (.150, .47), (.115, .28), (.110, 0))], [P['white']] * 4 + [P['inside']] * 3, 16, cap=0)
    m.loft([((c[0], c[1], z), X * r * .78, Y * r) for z, r in ((.195, .625), (.212, .640), (.226, .625), (.212, .600))], P['red'], 16, cap=0)
    m.tube([(0, -.93, .20), (0, -1.08, .32), (0, -1.02, .47)], [.022, .022, .02], P['steel'], 4, cap=0); m.ball((0, -1.02, .50), .055, P['red'], 6, 4)
    m.plate([(-.17, -.12), (.17, -.12), (.17, .12), (-.17, .12)], .016, P['note'], rot(-12, 0, 6), (.0, -1.115, .27))


ENEMY = {**old.ENEMY}
