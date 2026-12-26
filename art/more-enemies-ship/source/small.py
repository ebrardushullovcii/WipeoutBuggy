"""Small surfers on the cruise ship: the pool bar only serves grown-ups, so they took the biggest cocktail they could find. The rubber ring is the glass."""
import borrow; from borrow import coast
from kit import *
kids = coast.load('kids', [
    (coast.cut('kids', "    m.part = 'board'; m.bone = 'board'\n", "    return m\n"), "    rubber_ring(m, P); umbrella(m, P); fruit(m, P)\n"),
    ("floaty=Paint('floaty', 'ff8a1c', .25, art='floaty', wear=0)", "floaty=Paint('floaty', '12b5d8', .25, art='floaty-ship', wear=0)"),
    ("deck=Paint('board', YELLOW, .3, art='board-small', wear=.5), fin=Paint('fin', VIOLET, .4, wear=.3)", "ring=Paint('ring', 'ffffff', .2, art='ring-a', wear=0, ao=.35), valve=Paint('valve', '16264f', .4, wear=0), stick=Paint('stick', 'f0c987', .6, wear=0), paper=Paint('paper', 'ffffff', .7, art='paper-a', wear=0, ao=.3), under=Paint('paper inside', 'ffe3a8', .8, wear=0), knob=Paint('stick end', 'e8263c', .3, wear=0), rind=Paint('rind', 'ff8a1c', .5, wear=0), slice=Paint('slice', 'ffb02e', .4, art='orange', wear=0), cherry=Paint('cherry', 'd3102c', .12, wear=0, ao=.2), stalk=Paint('stalk', '3f8a2c', .5, wear=0)"),
    ("('floaty', 'ff8a1c', 0), ", "")], dict(rubber_ring=lambda *k: rubber_ring(*k), umbrella=lambda *k: umbrella(*k), fruit=lambda *k: fruit(*k)))
from kids import *
TOP = 1.150      # middle of the ring, above the hands


def rubber_ring(m, P):
    """Pulled long, so it fits the same grips and clips as the surfboard."""
    m.part = 'board'; m.bone = 'board'; n = 16; L = [(.215 * sin(tau * i / n), -.07 - .405 * cos(tau * i / n), TOP) for i in range(n)]; m.tube(L, (.072, .098), P['ring'], 8, closed=True, axis=Z)
    c = V((.12, .29, TOP + .065)); m.lathe(c, (.15, .1, 1), [(-.02, .022), (.025, .020), (.027, .028), (.042, .028)], P['valve'], 6, cap=2)


def umbrella(m, P):
    """The mast. It is seen from far away, so a crowd of them looks like a very large order."""
    m.part = 'umbrella'; m.bone = 'board'; a = V((0, -.46, TOP)); t = V((0, -.40, TOP + .82)); d = (t - a).normalized(); m.tube([a, t + d * .055], .014, P['stick'], 4, cap=2); m.ball(t + d * .06, .030, P['knob'], 6, 4)
    u = X; v = d.cross(u).normalized(); n = 16; R = (Matrix((u, v, d)).transposed() @ rot(13, 9, 0)); o = t
    def edge(k, z, w=0): return [o + R @ V((cos(tau * i / n) * k * (1 - (w if i % 2 else 0)), sin(tau * i / n) * k * (1 - (w if i % 2 else 0)), z + (.018 if i % 2 else 0))) for i in range(n)]
    def cone(rows, mat, flip):
        tip = m.vert(o + R @ V((0, 0, rows[0]))); ids = [[m.vert(p) for p in edge(k, z, w)] for k, z, w in rows[1:]]
        for i in range(n):
            j = (i + 1) % n; q = [tip, ids[0][i], ids[0][j]]; A = [((i + .5) / n, 1), (i / n, .55), ((i + 1) / n, .55)]; f = lambda ix, ar: m.face(ix[::-1] if flip else ix, mat, [(m.v[k].x, m.v[k].y) for k in (ix[::-1] if flip else ix)], ar[::-1] if flip else ar); f(q, A)
            for r in range(len(ids) - 1): f([ids[r][i], ids[r + 1][i], ids[r + 1][j], ids[r][j]], [(i / n, .55), (i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, .55)])
    cone([.030, (.18, -.055, .0), (.355, -.150, .035)], P['paper'], False); cone([.005, (.340, -.150, .035)], P['under'], True)


def fruit(m, P):
    m.part = 'fruit'; m.bone = 'board'; c = V((-.13, .30, TOP + .115)); R = rot(8, 0, 35); n = 10; m.plate([(.115 * cos(tau * i / n), .115 * sin(tau * i / n)) for i in range(n)], .034, P['slice'], R, c, side=P['rind'], inset=.93)
    c = V((.03, .37, TOP + .10)); m.ball(c, .062, P['cherry'], 8, 6); m.tube([c + Z * .05, c + V((.03, .02, .14)), c + V((.09, .03, .20))], .010, P['stalk'], 4, cap=0)


LOOK = {'b': ('ring-b', 'paper-b'), 'c': ('ring-c', 'paper-c')}
def look(k):
    old = kids.small_look(k)
    def f(): old(); [bpy.data.materials[n].node_tree.nodes['ART'].__setattr__('image', bpy.data.images[p + '.png']) for n, p in zip(('ring', 'paper'), LOOK[k])]
    return f
ENEMY = {**kids.ENEMY, 'looks': {'b': look('b'), 'c': look('c')}}
