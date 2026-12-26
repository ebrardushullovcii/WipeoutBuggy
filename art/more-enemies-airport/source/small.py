"""Small surfers at the airport: the children's suitcase you can ride on looks like a duck. They found a whole belt of them."""
import borrow; from borrow import coast
from kit import *
kids = coast.load('kids', [
    (coast.cut('kids', "    m.part = 'board'; m.bone = 'board'\n", "    return m\n"), "    duck(m, P); cap(m, P); label(m, P)\n"),
    ("floaty=Paint('floaty', 'ff8a1c', .25, art='floaty', wear=0)", "floaty=Paint('floaty', 'e0243f', .25, art='floaty-airport', wear=0)"),
    ("deck=Paint('board', YELLOW, .3, art='board-small', wear=.5), fin=Paint('fin', VIOLET, .4, wear=.3)", "duck=Paint('duck', 'ffcf1f', .3, wear=.25, ao=.4), wing=Paint('duck wing', 'ffb000', .35, wear=0, ao=.4), beak=Paint('beak', 'ff6a1f', .3, wear=0, ao=.3), zip=Paint('zip', '16264f', .6, wear=0), eyew=Paint('duck eye', 'ffffff', .15, wear=0, ao=.2), ink=Paint('ink', '140a24', .15, wear=0, ao=0), steel=Paint('steel', 'aebbd0', .3, metal=.3, wear=0), capa=Paint('cap red', 'e0243f', .6, wear=0), capb=Paint('cap blue', '2f62e0', .6, wear=0), minor=Paint('minor', 'ffffff', .5, art='minor', wear=0, ao=.2)"),
    ("('floaty', 'ff8a1c', 0), ", "")], dict(duck=lambda *k: duck(*k), cap=lambda *k: cap(*k), label=lambda *k: label(*k)))
from kids import *
TOP = 1.19      # middle of the case. Its underside is where the board's was, on their hands


def duck(m, P):
    """As long as the surfboard and as wide, so every grip and every clip still fits. The head looks where they run, to -Y."""
    m.part = 'board'; m.bone = 'board'
    m.loft([((0, y, TOP + dz), X * w, Z * h) for y, w, h, dz in ((-.52, .05, .03, .02), (-.49, .125, .062, .01), (-.36, .180, .080, 0), (0, .192, .084, 0), (.30, .175, .078, .004), (.43, .110, .055, .022), (.47, .04, .022, .035))], P['duck'], 8, k=.78)
    m.tube([(x * .196, y, TOP) for x, y in ((0, -.535), (.68, -.49), (.97, -.34), (1.02, 0), (.94, .30), (.55, .44), (-.55, .44), (-.94, .30), (-1.02, 0), (-.97, -.34), (-.68, -.49))], (.012, .014), P['zip'], 3, closed=True, axis=Z)
    m.tube([(0, .42, TOP + .03), (0, .52, TOP + .10), (0, .56, TOP + .20)], [(.075, .045), (.055, .03), (.012, .010)], P['duck'], 5, axis=X, cap=2)      # the tail
    for s in (1, -1):
        m.ball((s * .185, .06, TOP + .02), (.030, .17, .055), P['wing'], 5, 3, rot(-8))
        for y in (-.34, .28): m.lathe((s * .125 - .022, y, TOP - .088), X, [(0, .042), (.044, .042)], P['zip'], 5)
    m.tube([(-.055, .24, TOP + .07), (-.055, .30, TOP + .145), (.055, .30, TOP + .145), (.055, .24, TOP + .07)], .014, P['steel'], 4, cap=0, axis=Y)      # the handle
    # neck and head, high enough to be seen in a crowd
    m.part = 'duck head'; m.tube([(0, -.38, TOP + .04), (0, -.41, TOP + .17), (0, -.42, TOP + .27)], [.125, .098, .10], P['duck'], 7, cap=0, axis=X); c = V((0, -.435, TOP + .37)); m.ball(c, (.155, .158, .150), P['duck'], 9, 5)
    m.ball(c + V((0, -.175, -.030)), (.098, .105, .036), P['beak'], 7, 4, rot(6))
    for s in (1, -1): e = c + V((s * .072, -.112, .062)); m.ball(e, (.046, .036, .054), P['eyew'], 6, 3); m.ball(e + V((-s * .008, -.030, .0)), (.024, .013, .030), P['ink'], 4, 2)
    m.tube([c + V((0, .02, .14)), c + V((0, .06, .21)), c + V((0, .13, .22))], [(.034, .02), (.024, .018), (.006, .006)], P['duck'], 4, axis=X, cap=2)      # one feather stands up


def cap(m, P):
    """Four quarters in two colours."""
    m.part = 'cap'; m.bone = 'head'; a, h = .235, .47; M0 = m.M; m.M = at((0, 0, .435)) @ at((0, .010, h * .74), rot(-9, 0, 0)); n = 8
    prof = [(0, 1.12), (.095, 1.05), (.165, .78), (.205, .40), (.215, 0)]
    for k in range(2):      # quarters: every other three faces in the other colour
        L0 = len(m.f); m.loft([((0, 0, z), X * a * r, Y * a * r * .97) for z, r in prof], P['capa' if k else 'capb'], n, cap=0)
        keep = [i for i in range(L0, len(m.f)) if int((atan2(*(sum((m.v[v] for v in m.f[i]), V()) / len(m.f[i]))[:2]) + pi) / tau * 4 - 1e-6) % 2 == k]
        for q in ('f', 'mi', 'uv', 'art', 'flat', 'tag'): l = getattr(m, q); l[L0:] = [l[i] for i in keep]
    m.plate([(-.15, 0), (-.10, -.105), (0, -.135), (.10, -.105), (.15, 0)], .016, P['capa'], rot(90), (0, -.225, .012))      # the peak
    m.M = M0


def label(m, P):
    """Who travels alone gets one around the neck."""
    m.part = 'label'; m.bone = 'body'; m.plate([(-.075, -.045), (.075, -.045), (.075, .045), (-.075, .045)], .012, P['minor'], rot(-14), (0, -.128, .385), inset=.97)


COLOURS = {'b': ('ff6fb0', 'f0428f'), 'c': ('54c6ff', '2f9bea')}
def look(k):
    old = kids.small_look(k)
    def f():
        old()
        for n, c in zip(('duck', 'duck wing'), COLOURS[k]): bpy.data.materials[n].node_tree.nodes['BASE'].outputs[0].default_value = rgb(c)
    return f
ENEMY = {**kids.ENEMY, 'looks': {'b': look('b'), 'c': look('c')}}
