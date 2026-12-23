"""Kite surfer at the dam: the wardrobe in the drowned town was full of clothes moths, and one has been eating for years. It wears the scarf and is halfway through the underpants. Those underpants are all that holds the surfer up."""
import borrow; from borrow import coast
from kit import *
kids = coast.load('kids')
old = coast.load('kite', [
    (coast.cut('kite', "    # manta\n", "    # cords from the kite"), "    H, lift, fw = moth(m, cord)\n"),
    (coast.cut('kite', "    # little board, still strapped on\n", "    return m\n"), "    drawer(m); grub(m)\n"),
    ("a_ * .01], P_['hair'], 8, sub=1)", "a_ * .01], P_['hair'], 7, sub=1)"), ("art='shorts-kite'", "art='shorts-dam'"), ("Paint('shorts', 'b8e000'", "Paint('shorts', 'ffcf1f'")], dict(moth=lambda *k: moth(*k), drawer=lambda *k: drawer(*k), grub=lambda *k: grub(*k)))
K, TILT, BONES, PEAK = old.K, old.TILT, old.BONES, old.PEAK; H = 2.75; W = lambda x, y, z: K + TILT @ V((x, y, z))
def paints():
    return {k: Paint(k, *a, **q) for k, a, q in (
        ('wing', ('5a2487', .6), dict(art='moth', wear=0)), ('fluff', ('fff1d2', .85), dict(wear=0, ao=.5)), ('belly', ('fff1d2', .8), dict(art='moth-body', wear=0)), ('fur', ('8a2f9f', .8), dict(wear=0)), ('antenna', ('ffcf1f', .5), dict(art='antenna', wear=0)), ('moth eye', ('140a24', .06), dict(art='eye-moth', wear=0, grain=0, ao=0)),
        ('scarf', ('ff3f93', .85), dict(art='scarf', wear=0, grain=.4)), ('mouth', ('451225', .5), dict(wear=0)), ('tooth', ('ffffff', .3), dict(wear=0, grain=.2)), ('grub', ('d8f07a', .45), dict(wear=0)), ('grub feet', ('ff7a1f', .5), dict(wear=0)), ('ink', ('140a24', .2), dict(wear=0)), ('cheek', ('ff7fb0', .5), dict(wear=0)),
        ('drawer front', ('38b6f2', .45), dict(art='drawer', wear=0)), ('drawer', ('38b6f2', .5), dict(wear=.3)), ('inside', ('f3d9a4', .7), dict(wear=.1)), ('knob', ('ffcf1f', .25), dict(wear=0)), ('sock', ('ffffff', .8), dict(art='sock-dam', wear=0)), ('sock b', ('ff3f93', .8), dict(wear=0)))}


def lift(x): return .34 * sin(min(1, abs(x) * 1.25) * pi * .62) - .28 * max(0, abs(x) - .55) ** 1.4 * 2
def fw(x):      # which wing bones carry a point, the same as for the manta
    s = '.L' if x > 0 else '.R'; x = abs(x) * H; return 'kite' if x < .5 else mixw('kite', 'fin_1' + s, ease((x - .5) / .5)) if x < 1 else 'fin_1' + s if x < 1.5 else mixw('fin_1' + s, 'fin_2' + s, ease((x - 1.5) / .5)) if x < 2 else 'fin_2' + s


def moth(m, cord):
    P = m.dam = paints(); m.part = 'wings'; Ti = TILT.transposed()
    lead = lambda x: float(np.interp(x, [0, .08, .3, .5, .65, .80, .92, .98, 1], [-.70, -.74, -.98, -1.20, -1.33, -1.33, -1.14, -.86, -.62]))
    trail = lambda x: float(np.interp(x, [0, .08, .18, .30, .42, .52, .59, .625, .70, .82, .92, .98, 1], [.70, 1.02, 1.20, 1.24, 1.06, .74, .36, .12, .04, -.10, -.28, -.42, -.52]))
    hs = [0, .08, .18, .30, .42, .52, .59, .625, .70, .82, .92, .98, 1]; xs = [-x for x in hs[:0:-1]] + hs; rows = []
    for x in xs: a, b = lead(abs(x)), trail(abs(x)); th = .035 + .10 * max(0, 1 - abs(x) / .25); rows.append((W(x * H, (a + b) / 2, lift(x)), TILT @ Y * (b - a) / 2, TILT @ Z * th))
    def art(p, u, f): q = Ti @ (V(p) - K); return (.5 + q.x / 5.6, (.0 if .25 < f < .75 else .5) + .5 * (1.4 - q.y) / 2.8)
    m.tx = .8; m.loft(rows, P['wing'], 8, w=[fw(x) for x in xs], art=art, cap=3); m.tx = 1
    # round, furry and well fed
    m.part = 'moth body'; m.bone = 'kite'; up = TILT @ Z; n = 12
    m.loft([(W(0, y, z), X * r, up * r * .95) for y, z, r in ((1.62, -.06, .02), (1.50, -.05, .16), (1.15, -.03, .28), (.70, -.02, .345), (.25, -.01, .34), (-.15, 0, .28))], P['belly'], n, cap=0, art=lambda p, u, f: (u, ((Ti @ (V(p) - K)).y - -.15) / 1.77 * -1 + 1))
    tuft = lambda c, k: (lambda p, i: V(c) + (V(p) - V(c)) * (1.10 if (round(atan2((V(p) - V(c)).x, (V(p) - V(c)).z) / tau * 14) + i) % 2 else .90) if 0 < i < k else V(p))
    m.ball(W(0, -.50, .03), (.47, .40, .43), P['fluff'], 14, 5, TILT, fn=tuft(W(0, -.50, .03), 5))
    for s in (1, -1):        # little legs that hold on to nothing
        for y, l in ((-.55, .34), (-.25, .40)): m.tube([W(s * .22, y, -.22), W(s * .42, y - .08, -.40), W(s * .34, y - .16, -.40 - l * .6)], [.055, .045, .03], P['fur'], 5)
    # head
    m.part = 'moth head'; M0 = m.M; m.M = Matrix.Translation(W(0, -1.02, .06)) @ rot(14).to_4x4(); m.ball((0, 0, 0), (.33, .29, .29), P['fur'], 12, 7)
    m.ball((0, -.16, -.11), (.20, .16, .12), P['fluff'], 10, 5)
    for s in (1, -1):
        c = V((s * .205, -.165, .07)); R = Matrix.Rotation(.55 * s, 3, 'Z') @ rot(4); m.ball(c, (.175, .13, .185), P['moth eye'], 11, 6, R, art=kids.planar(c, R, .175, .185)); m.ball((s * .27, -.225, -.115), (.05, .025, .035), P['cheek'], 5, 3, R)
        # antennae like two feathers
        a = V((s * .10, -.08, .25)); L = [a, a + V((s * .10, -.07, .22)), a + V((s * .30, -.13, .46)), a + V((s * .56, -.15, .66)), a + V((s * .80, -.12, .74)), a + V((s * .95, -.06, .70))]; R_ = [.02, .10, .165, .165, .12, .015]
        q = curve([(*p, r) for p, r in zip(L, R_)], 2); m.tube([p[:3] for p in q], [(p[3] * (1.12 if i % 2 else .80), .020) for i, p in enumerate(q)], P['antenna'], 4, axis=V((s * -.6, -.1, .8)).cross(Y), cap=0, vs=[i / (len(q) - 1) for i in range(len(q))])
    m.loft([((0, -.285, -.135), X * .105, Z * .055), ((0, -.325, -.140), X * .092, Z * .042)], P['mouth'], 8, cap=2); m.plate([(-.035, -.035), (.035, -.035), (.035, .035), (-.035, .035)], .03, P['tooth'], c=(0, -.33, -.128))
    # a bite of the underpants, still in its mouth
    m.part = 'snack'; bite = Paint('bite', 'fff4e4', .75, art='undies', wear=0); m.loft([((x, y, z), X * w, Y * .018) for x, y, z, w in ((.055, -.335, -.150, .040), (.075, -.365, -.215, .085), (.060, -.360, -.300, .110), (.095, -.345, -.375, .045))], bite, 6, cap=2, art=lambda p, u, f: ((Ti @ (V(p) - K)).x * 2.6 + .45, (Ti @ (V(p) - K)).z * 1.1 + .55))
    m.M = M0
    # the scarf, tied round its neck and trailing where the coast's ray has its tail
    m.part = 'scarf'; c = W(0, -.80, .03); m.loft([(c + TILT @ V((0, y, 0)), X * r, up * r * .92) for y, r in ((.09, .30), (.10, .39), (-.02, .43), (-.12, .39), (-.10, .28))], P['scarf'], 12, cap=0, art=lambda p, u, f: (.5 + (Ti @ (V(p) - c)).y * 1.6, u))
    path = [(.18, -.72, .44), (.20, -.35, .55), (.14, .20, .44), (.08, .85, .36), (.02, 1.45, .22), (0, 2.05, .10), (.05, 2.7, .02), (-.03, 3.35, .08), (.0, 3.95, .16)]; w = ['kite', 'kite', 'kite', 'kite', mixw('kite', 'tail_1', .6), mixw('tail_1', 'tail_2', .5), 'tail_2', 'tail_2', 'tail_2']
    m.tube([W(*p) for p in path], [(.10, .04), (.15, .022), (.17, .022), (.18, .022), (.18, .022), (.19, .022), (.19, .022), (.20, .022), (.21, .022)], P['scarf'], 6, axis=X, sub=2, w=w, cap=2, vs=None, k=.8, art=lambda p, u, f: (.5 + p[0] * 2.3, ((Ti @ (V(p) - K)).y + .72) / 4.7))
    m.bone = 'tail_2'
    for i in range(4): x = -.15 + .10 * i; m.tube([W(x, 3.94, .16), W(x * 1.15, 4.18, .17)], [(.034, .02), (.022, .014)], P['fluff'] if i % 2 else P['sock b'], 4, axis=X, cap=2)
    return H, lift, fw


def drawer(m):
    """Low enough at the sides that the kicking legs pass, as with the desert's platter."""
    P = m.dam; m.part = 'drawer'; m.bone = 'board'; y0, y1, w = -.98, .20, .36
    m.loft([((0, (y0 + y1) / 2, z), X * a, Y * b) for z, a, b in ((.075, .335, .565), (.085, .355, .585), (.215, .365, .59), (.215, .325, .55), (.150, .32, .545))], [P['drawer'], P['drawer'], P['inside'], P['inside']], 4 * 3, cap=1, k=.32); m.loft([((0, (y0 + y1) / 2, .149), X * .33, Y * .555), ((0, (y0 + y1) / 2, .150), X * .32, Y * .545)], P['inside'], 12, k=.32, cap=2)
    m.plate([(-.44, .02), (.44, .02), (.44, .36), (-.44, .36)], .07, P['drawer front'], c=(0, -1.00, 0), inset=.97, side=P['drawer'])
    for s in (1, -1): m.ball((s * .22, -1.075, .235), (.055, .06, .055), P['knob'], 7, 4)
    def sock(q, mat, r=.055): m.tube(q, [(r, r * .7), (r * 1.1, r * .75), (r, r * .7), (r * 1.15, r * .8), (r * .7, r * .5)], mat, 5, cap=3, sub=0, axis=X)
    sock([(.36, -.93, .20), (.375, -1.00, .395), (.38, -1.075, .33), (.38, -1.085, .16), (.44, -1.11, .09)], P['sock'], .045); sock([(-.30, .10, .19), (-.33, .20, .27), (-.33, .27, .19), (-.33, .28, .06), (-.38, .33, .0)], P['sock b']); m.ball((.13, .06, .19), (.11, .08, .06), P['sock'], 6, 3); m.ball((-.14, -.86, .19), (.10, .075, .06), P['sock b'], 6, 3)


def grub(m):
    """The moth's children eat at the same table."""
    P = m.dam; m.part = 'grub'; m.bone = 'wedgie'
    L = [(.015, .435, 2.50), (.075, .355, 2.43), (.125, .335, 2.34), (.150, .335, 2.24)]
    for i, p in enumerate(L[1:]): m.ball(p, (.062, .062, .058) if i else (.058,) * 3, P['grub'], 7, 4)
    h = V((.105, .335, 2.515)); m.ball(h, (.082, .078, .078), P['grub'], 8, 5)
    for s in (1, -1): m.ball(h + V((.012 + s * .034, -.066, .020)), (.027, .018, .032), P['tooth'], 6, 3); m.ball(h + V((.012 + s * .032, -.082, .018)), (.013, .009, .017), P['ink'], 4, 3); m.tube([h + V((s * .03, 0, .07)), h + V((s * .06, -.01, .135))], [.012, .016], P['grub feet'], 4)


ENEMY = {**old.ENEMY}
