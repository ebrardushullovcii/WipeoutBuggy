"""Small surfers at the dam: they raided the laundry room. Their board is an ironing board, the iron is still on it and still on, and they thought underpants were a helmet."""
import borrow; from borrow import coast
from kit import *
kids = coast.load('kids', [
    (coast.cut('kids', "    m.part = 'board'; m.bone = 'board'\n", "    return m\n"), "    ironing_board(m, P); iron(m, P); briefs(m, P); windsock(m, P)\n"),
    ("floaty=Paint('floaty', 'ff8a1c', .25, art='floaty', wear=0)", "floaty=Paint('floaty', 'ff3f93', .25, art='floaty-dam', wear=0)"),
    ("deck=Paint('board', YELLOW, .3, art='board-small', wear=.5), fin=Paint('fin', VIOLET, .4, wear=.3)", "cover=Paint('cover', 'ff3f93', .7, art='cover-a', wear=0, grain=.4, ao=.3), rim=Paint('rim', 'ff2f8a', .6, wear=0, ao=.2), wire=Paint('wire', 'aebbd0', .3, metal=.3, wear=0), rubber=Paint('rubber', '16264f', .7, wear=0), hot=Paint('hot plate', 'e3ebf5', .2, metal=.3, wear=0), case=Paint('iron', '2fd0e8', .25, wear=.2), pants=Paint('briefs', 'f4f7ff', .75, art='briefs', wear=0), blue=Paint('elastic', '2f62e0', .7, wear=0), sock=Paint('sock', 'ff2f8a', .8, wear=0, ao=.3), inside=Paint('sock inside', 'b80f5c', .9, wear=0), band=Paint('sock band', 'fff6ea', .8, wear=0, ao=.3)"),
    ("('floaty', 'ff8a1c', 0), ", "")], dict(ironing_board=lambda *k: ironing_board(*k), iron=lambda *k: iron(*k), briefs=lambda *k: briefs(*k), windsock=lambda *k: windsock(*k)))
from kids import *
TOP = 1.142      # middle of the board, above the hands


def ironing_board(m, P):
    """As long and wide as the surfboard, so every grip and every clip still fits. Front is -Y, where it is pointed, as they are."""
    m.part = 'board'; m.bone = 'board'; T = .026
    rows = [(-.625, .022), (-.595, .080), (-.50, .135), (-.34, .172), (-.12, .186), (.32, .186), (.425, .145)]
    m.loft([((0, y, TOP), X * w, Z * T * (1 if 0 < i < 6 else .6)) for i, (y, w) in enumerate(rows)], P['cover'], 8, k=.72, art=lambda p, u, f: ((.75 if .25 < f < .75 else .25) + .25 * p[0] / .19, 1 - (p[1] + .625) / 1.05))
    edge = [(w * 1.01, y) for y, w in rows[:-1]]; ring = [(0, -.640)] + edge + [(.10, .440), (-.10, .440)] + [(-x, y) for x, y in edge[::-1]]; m.tube([(x, y, TOP) for x, y in ring], (.018, .015), P['rim'], 3, closed=True, axis=Z)
    m.tube([(.115, .41, TOP), (.115, .555, TOP), (-.115, .555, TOP), (-.115, .41, TOP)], .013, P['wire'], 4, cap=0, axis=Z)      # where the iron should be standing
    for s in (1, -1):        # its legs, folded, but one never stays shut
        a, b = (V((.13, -.30, TOP - .035)), V((-.10, .50, TOP - .045))) if s > 0 else (V((.0, .10, TOP - .03)), V((.12, .50, TOP - .13))); m.tube([a, b], .013, P['wire'], 4, cap=0); m.tube([b + V((-.075, 0, 0)), b + V((.075, 0, 0))], .022, P['rubber'], 4)


def iron(m, P):
    m.part = 'iron'; m.bone = 'board'; c = V((0, .235, TOP + .022)); n = 7
    def pointed(p, i): y = (p[1] - c.y) / .15; return V((p[0] * (1 - .62 * max(0, -y) ** 1.6), p[1] - .05 * max(0, -y) ** 2, p[2]))
    m.loft([(c + Z * z, X * w, Y * l) for z, w, l in ((0, .088, .15), (.026, .088, .15), (.030, .078, .138), (.075, .062, .105), (.092, .030, .07))], [P['hot'], P['hot'], P['case'], P['case']], n, k=.85, cap=2, fn=pointed)
    m.tube([c + V((0, -.075, .07)), c + V((0, -.085, .150)), c + V((0, .065, .160)), c + V((0, .095, .06))], [(.020, .018), (.024, .020), (.024, .020), (.020, .018)], P['rubber'], 4, cap=0, axis=X)


def briefs(m, P):
    """Head through the waist, one hole over each ear for the breeze."""
    m.part = 'briefs'; m.bone = 'head'; a, h = .235, .47; M0 = m.M; m.M = at((0, 0, .435)) @ at((0, .012, h * .80), rot(-11, 5, 0))
    prof = [(-.018, 1.10), (.050, 1.11), (.052, 1.075), (.115, 1.00), (.168, .74), (.196, .36), (.200, 0)]
    m.loft([((0, 0, z), X * a * r, Y * a * r * .98) for z, r in prof], [P['blue'], P['blue'], P['pants'], P['pants'], P['pants'], P['pants']], 12, cap=0, vs=[0, .19, .20, .42, .65, .85, 1])
    for s in (1, -1):
        d = V((s * .80, -.60, .42)).normalized(); r = .088; u = d.cross(Y).normalized(); v = d.cross(u); c = V((d.x * a * .97, d.y * a * .97, .118)); m.tube([c + (u * cos(t) + v * sin(t)) * r for t in [tau * i / 6 for i in range(6)]], .019, P['blue'], 3, closed=True, axis=d)
        m.lathe(c, d, [(.012, r), (.016, 0)], P['root'], 6, cap=0)
    m.M = M0


def windsock(m, P):
    """A wind sock, so they get seen in a crowd, and it is a sock. The mast stands at the nose: there it stays clear of head and ground when the board slams down."""
    m.part = 'windsock'; m.bone = 'board'; A = V((.0, -.47, TOP)); C = V((.0, -.43, TOP + .86)); m.tube([A, A.lerp(C, .80)], .016, P['wire'], 3, axis=X, cap=0)
    d = V((.45, 1, 0)).normalized(); p = lambda a, z: C + d * a + Z * z; side = d.cross(Z)      # along the leg, round the heel, down to the toes
    rows = [(p(-.10, -.15), Z * .185, side * .185), (p(.13, -.145), Z * .172, side * .172), (p(.27, -.145), Z * .160, side * .160), (p(.44, -.19), (Z * .8 + d * .6) * .175, side * .148), (p(.54, -.38), (d + Z * .25) * .150, side * .130), (p(.57, -.58), d * .100, side * .095)]
    m.loft(rows, [P['band'], P['sock'], P['sock'], P['band'], P['sock']], 6, cap=2)
    e = p(-.09, -.15); m.loft([(e - d * .001, V(), V()), (e, Z * .183, side * .183)], P['inside'], 6, cap=0)      # it is open


COVERS = {'b': ('cover-b', 'f0263c'), 'c': ('cover-c', '8a3df0')}
def look(k):
    old = kids.small_look(k)
    def f(): old(); bpy.data.materials['cover'].node_tree.nodes['ART'].image = bpy.data.images[COVERS[k][0] + '.png']; bpy.data.materials['rim'].node_tree.nodes['BASE'].outputs[0].default_value = rgb(COVERS[k][1])
    return f
ENEMY = {**kids.ENEMY, 'looks': {'b': look('b'), 'c': look('c')}}
