"""Kite surfer on the farm: he hangs from a crow. The crow has done nights all week, carried two of them today already, and would like to land."""
import borrow; from borrow import coast
from kit import *
kids = coast.load('kids', [("'k': ('f2a467', 'e8694a', '5b3524', '3a2018', '3f2217')", "'k': ('f2a467', 'e8694a', 'e8641c', 'b9440f', 'a8420f')")])
old = coast.load('kite', [
    (coast.cut('kite', "    # manta\n", "    # cords from the kite"), "    H, lift, fw = bird(m)\n"),
    ("art='shorts-kite'", "art='shorts-corn'"), ("Paint('shorts', 'b8e000'", "Paint('shorts', 'ff7fa6'"), ("art='board-kite'", "art='board-corn'"), ("Paint('deck', '35207a'", "Paint('deck', 'c98a4a'")], dict(bird=lambda *k: bird(*k)))
K, TILT = old.K, old.TILT; H = 2.75; W = lambda x, y, z: K + TILT @ V((x, y, z))
def lift(x): return .30 * sin(min(1, abs(x) * 1.25) * pi * .62) - .30 * max(0, abs(x) - .50) ** 1.3 * 2
def fw(x):      # which wing bones carry a point, the same as for the manta
    s = '.L' if x > 0 else '.R'; x = abs(x) * H; return 'kite' if x < .5 else mixw('kite', 'fin_1' + s, ease((x - .5) / .5)) if x < 1 else 'fin_1' + s if x < 1.5 else mixw('fin_1' + s, 'fin_2' + s, ease((x - 1.5) / .5)) if x < 2 else 'fin_2' + s


def bird(m):
    P = {k: Paint(k, *a, **q) for k, a, q in (
        ('wing', ('2b2446', .5), dict(art='crow', wear=0)), ('feather', ('2b2446', .5), dict(wear=.15)), ('light feather', ('57498c', .55), dict(wear=0)), ('beak', ('ff9a1f', .35), dict(wear=.1)), ('beak dark', ('d8740c', .4), dict(wear=0)), ('tongue', ('ff6f8c', .5), dict(wear=0)),
        ('crow eye', ('fff8e9', .2), dict(wear=0, grain=.1, ao=.3)), ('pupil', ('140a24', .1), dict(wear=0)), ('lid', ('6a5aa8', .55), dict(wear=0)), ('bags', ('8a4f86', .6), dict(wear=0)), ('mask', ('ff7fa6', .6), dict(wear=0)), ('mask band', ('ffffff', .6), dict(wear=0)), ('sweat', ('8fdcff', .08), dict(wear=0, ao=0)), ('claw', ('ff9a1f', .5), dict(wear=0)))}
    m.part = 'wings'; Ti = TILT.transposed(); up = TILT @ Z
    lead = lambda x: float(np.interp(x, [0, .15, .35, .55, .75, .90, 1], [-.50, -.66, -.92, -1.00, -.78, -.42, -.10])); trail = lambda x: float(np.interp(x, [0, .15, .35, .55, .72, 1], [.62, .74, .70, .52, .34, .16]))
    hs = [0, .10, .22, .36, .50, .64, .76]; xs = [-x for x in hs[:0:-1]] + hs
    def art(p, u, f): q = Ti @ (V(p) - K); return (.5 + q.x / 5.6, (.0 if .25 < f < .75 else .5) + .5 * min(.98, max(.02, (1.1 - q.y) / 2.2)))
    rows = [(W(x * H, (lead(abs(x)) + trail(abs(x))) / 2, lift(x)), TILT @ Y * (trail(abs(x)) - lead(abs(x))) / 2, up * (.045 + .10 * max(0, 1 - abs(x) / .25))) for x in xs]; m.tx = .8; m.loft(rows, P['wing'], 8, w=[fw(x) for x in xs], art=art, cap=3); m.tx = 1
    for s in (1, -1):       # the long feathers at the ends, like tired fingers. Some went missing
        for i, (x0, y0, x1, y1, w) in enumerate(((.74, -.62, 1.02, -.62, .12), (.75, -.40, 1.05, -.28, .13), (.74, -.18, 1.01, .10, .13), (.72, .04, .94, .44, .13), (.66, .20, .80, .72, .13), (.52, .34, .58, .92, .14), (.36, .52, .38, 1.04, .15))):
            if (i, s) == (5, -1): continue
            a, b = W(s * x0 * H, y0, lift(x0)), W(s * x1 * H, y1, lift(min(x1, 1)) - .07); c = a.lerp(b, .55) + up * .02; m.tube([a, c, b], [(w, .028), (w * 1.05, .024), (w * .15, .008)], P['feather' if i % 2 else 'light feather'], 5, axis=(b - a).cross(up), w=[fw(s * x0), fw(s * min(1, (x0 + x1) / 2)), fw(s * min(1, x1))], cap=2)
    m.part = 'crow body'; m.bone = 'kite'
    m.loft([(W(0, y, z), X * r, up * r * .92) for y, z, r in ((1.12, .02, .10), (.80, -.02, .27), (.35, -.06, .43), (-.10, -.05, .48), (-.50, .00, .40), (-.75, .06, .28))], P['feather'], 12, cap=1)
    m.part = 'tail'
    for x, l, k in ((-.34, 1.55, 0), (0, 1.80, 1), (.34, 1.50, 0)): m.tube([W(x * .25, .85, .02), W(x * .7, 1.35, .03), W(x * 1.35, .85 + l * .62, .0), W(x * 1.5, .85 + l * .78, -.02)], [(.10, .035), (.17, .03), (.17, .025), (.03, .01)], P['light feather' if k else 'feather'], 6, axis=X, cap=2, w=['kite', mixw('kite', 'tail_1', .5), 'tail_1', 'tail_1'])
    m.part = 'tail feather'; m.tube([W(0, 2.1, 0), W(.10, 2.6, .03), W(-.06, 3.15, .02), W(.02, 3.55, .08)], [(.02, .01), (.10, .02), (.10, .02), (.01, .008)], P['light feather'], 5, axis=X, cap=2, w=['tail_1', 'tail_2', 'tail_2', 'tail_2'])       # one that is on its way out
    m.part = 'claws'
    for s in (1, -1):
        a = W(s * .18, .35, -.42); e = a + V((s * .03, .05, -.36)); m.tube([a, e], .034, P['claw'], 5, cap=0); [m.tube([e, e + V((s * .02 + x * .12, y, -.09)), e + V((s * .02 + x * .13, y * 1.2, -.17))], [.030, .026, .006], P['claw'], 4) for x, y in ((-1, -.05), (0, -.13), (1, -.05))]
    # a head that has given up on standing straight
    m.part = 'crow head'; M0 = m.M; m.M = Matrix.Translation(W(0, -1.02, .13)) @ rot(16, 9, 0).to_4x4(); m.ball((0, 0, 0), (.40, .37, .36), P['feather'], 14, 8)
    m.tube([(0, -.26, -.03), (0, -.55, -.05), (0, -.80, -.11), (0, -.98, -.20)], [(.20, .10), (.17, .09), (.10, .06), (.012, .01)], P['beak'], 9, axis=X, cap=2); m.tube([(0, -.24, -.15), (0, -.50, -.23), (0, -.72, -.30)], [(.15, .05), (.12, .045), (.03, .02)], P['beak dark'], 8, axis=X, cap=2)
    m.tube([(.03, -.42, -.15), (.07, -.62, -.21), (.12, -.70, -.33), (.13, -.70, -.47)], [(.07, .02), (.075, .022), (.075, .022), (.05, .015)], P['tongue'], 6, axis=X, cap=2)
    for s in (1, -1):
        R = Matrix.Rotation(.34 * s, 3, 'Z') @ rot(4); c = V((s * .205, -.255, .115)); r = (.165, .120, .180); m.ball(c, r, P['crow eye'], 12, 7, R)
        m.ball(c + R @ V((-s * .010, -.100, -.075)), (.055, .030, .055), P['pupil'], 8, 4, R)
        m.loft([(c + R @ V((0, 0, z)), R @ X * r[0] * 1.09 * k, R @ Y * r[1] * 1.13 * k) for z, k in ((-.030 if s > 0 else .015, 1.0), (.05, .97), (.11, .80), (.160, .48), (.186, 0))], P['lid'], 12, cap=1)       # half closed, one more than the other
        m.tube([c + R @ V((.15 * cos(t), -.075, .165 * sin(t) - .035)) for t in (pi * 1.15, pi * 1.35, pi * 1.5, pi * 1.65, pi * 1.85)], [(.016, .02), (.034, .03), (.040, .034), (.034, .03), (.016, .02)], P['bags'], 6, axis=Z, cap=3)
    m.M = m.M @ rot(20, 0, 0).to_4x4()      # the sleep mask is ready
    m.plate([(.30 * cos(t) * (1 if abs(cos(t)) > .3 else .9), .10 * sin(t) + (.03 if abs(cos(t)) < .3 and sin(t) < 0 else 0)) for t in [tau * i / 14 for i in range(14)]], .06, P['mask'], rot(-38, 0, 0), (0, -.235, .305), puff=.02)
    m.tube([(.27 * s_, y, z) for s_, y, z in ((1, -.20, .30), (1.36, .05, .20), (.9, .32, .12), (0, .41, .08), (-.9, .32, .12), (-1.36, .05, .20), (-1, -.20, .30))], (.028, .014), P['mask band'], 5, axis=Z, cap=0); m.M = M0
    m.part = 'sweat'
    for x, y, z, r in ((.52, -1.02, .42, .055), (.62, -.80, .60, .040), (-.55, -.95, .48, .045)): m.tube([W(x, y, z - r), W(x, y, z + r * .4), W(x * 1.06, y + .02, z + r * 2.4)], [r * .8, r, r * .08], P['sweat'], 6)
    return H, lift, fw


ENEMY = {**old.ENEMY}
