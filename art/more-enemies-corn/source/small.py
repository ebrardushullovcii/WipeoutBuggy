"""Small surfers on the farm: chicks. They got as far as their feet, then the waves were good. The other half of the egg is the helmet, and they ride the egg box."""
import borrow; from borrow import coast
from kit import *
G = {k: (lambda k: lambda *q: globals()[k](*q))(k) for k in ('shell_pants', 'egg_box')}; G['SHELL_'] = lambda: SHELL
kids = coast.load('kids', [
    ("'a': ('fdb27a', 'f4805c', '7a3b1c', '4d2314', '5a2a16')", "'a': ('ffd428', 'ff8a1c', 'ffe466', 'f5bd12', '8a4a08')"), ("'b': ('8a4a2a', '9c4a32', '2b1a2b', '1c111f', '20131f')", "'b': ('fff1cf', 'ff9a2c', 'ffffff', 'ecd9a8', 'a07a3c')"), ("'c': ('d98a50', 'd2653f', 'e8501f', 'ab2f14', '8d2a12')", "'c': ('a86432', 'ff8a1c', '8a4a22', '6b3417', '3a1a0c')"),
    ("        if ears: m.ball(p(1.0", "        if False: m.ball(p(1.0"),
    ("    m.ball(p(0, -.95, .41), (a * nose, a * nose * 1.05, a * nose * .85), P['pink'], 8, 6)\n", "    m.tube([p(0, -.80, .43), p(0, -1.12, .425), p(0, -1.42, .37)], [(a * nose * 1.75, a * nose * 1.05), (a * nose * 1.25, a * nose * .8), (a * .02, a * .02)], P['pink'], 8, axis=X)\n"),
    ("    m.body([(.2, .1, .09), (.245, .142, .122), (.3, .138, .118), (.35, .122, .105)], P['shorts'], 12, cap=1, vs=[.22, .4, .75, 1])\n", "    shell_pants(m, P)\n"),
    ("[.076, .086], P['shorts'], 8, cap=2, art=lambda p, u, f: (u, .12))", "[.076, .080], P['skin'], 8, cap=2)"),
    ("m.tube([(s * .08, 0, .18), (s * .086, 0, .07)], [.058, .054], P['skin'], 7, cap=0)", "m.tube([(s * .08, 0, .18), (s * .086, 0, .07)], [.040, .036], P['pink'], 6, cap=0)"),
    (coast.cut('kids', "    m.part = 'board'; m.bone = 'board'\n", "    return m\n"), "    egg_box(m, P)\n"),
    ("floaty=Paint('floaty', 'ff8a1c', .25, art='floaty', wear=0)", "floaty=Paint('floaty', 'ff8a1c', .25, art='floaty', wear=0), shell=SHELL_(), white=Paint('egg white', 'fbfaf4', .35, wear=0, ao=.5), flag=Paint('flag', 'e5262f', .6, wear=0, ao=.2)"),
    ("deck=Paint('board', YELLOW, .3, art='board-small', wear=.5), fin=Paint('fin', VIOLET, .4, wear=.3)", "deck=Paint('egg box', '2fa8c8', .85, art='eggbox', wear=0), cup=Paint('egg cups', '2fa8c8', .85, wear=0)")], G)
from kids import *


def zigzag(m, c, R, rows, mat, n, tooth):
    """A bowl whose last row has broken teeth. rows: (height, half width)."""
    def f(p, i): return p if i < len(rows) - 1 else V(p) + R @ Z * (tooth if round(atan2((R.transposed() @ (V(p) - c)).x, (R.transposed() @ (V(p) - c)).y) / tau * n) % 2 else -tooth)
    m.loft([(c + R @ Z * z, R @ X * r, R @ Y * r * .92) for z, r in rows], mat, n, cap=0, fn=f, art=lambda p, u, q: (u, .5 + (R.transposed() @ (V(p) - c)).z * 1.6))


def shell_pants(m, P): zigzag(m, V((0, .0, .20)), I3, [(-.045, 0), (-.035, .075), (.005, .140), (.075, .182), (.150, .192), (.150, .180)], P['shell'], 14, .030)
SHELL = Paint('shell', 'fbfaf4', .35, art='shell', wear=0, ao=.5)
def sprout(m, P, p, a, h, seg=1):
    """The other half of the egg, with three feathers where it broke."""
    R = rot(-12, 9, 0); zigzag(m, p(0, .06, .74), rot(180, 0, 0) @ rot(12, 9, 0), [(-.205, 0), (-.190, .085), (-.130, .175), (-.050, .228), (.020, .243), (.020, .230)], SHELL, 14 if seg else 12, .026)
    for x, d in ((-.30, -.35), (0, .1), (.32, .4)): m.tube([p(x, -.72, .74), p(x + d * .3, -1.02, .74), p(x + d * .8, -1.12, .62)], [(a * .13, a * .06), (a * .14, a * .06), (a * .01, a * .01)], P['hair'], 5, axis=X)
kids.sprout = sprout
TOP = 1.142      # middle of the board, above the hands


def egg_box(m, P):
    """As long and wide as the surfboard, so every grip and every clip still fits."""
    m.part = 'board'; m.bone = 'board'; T = .024; L = lambda y: (.15 if abs(y) > .55 else .178)
    m.loft([((0, y - .035, TOP), X * w, Z * t) for y, w, t in ((-.585, .150, .014), (-.565, .178, T), (.565, .178, T), (.585, .150, .014))], P['deck'], 8, k=.45, art=lambda p, u, f: (p[0] / .36 + .5, (p[1] + .62) / 1.17) if not .25 < f < .75 else (.02 + .02 * u, .02))
    for i in range(5):
        for s in (1, -1): c = V((s * .088, -.47 + .22 * i, TOP + T - .004)); m.lathe(c, Z, [(0, .082), (.060, .060)] + ([(.062, .046), (.030, .036)] if (i, s) not in ((1, 1), (3, -1)) else []), P['cup'], 6, cap=0 if (i, s) not in ((1, 1), (3, -1)) else 2)
    m.part = 'eggs'
    for i, s in ((1, 1), (3, -1)): m.ball((s * .088, -.47 + .22 * i, TOP + .105), (.056, .056, .072), P['white'], 8, 5)
    m.part = 'flag'; A = V((0, -.545, TOP)); C = V((0, -.50, TOP + .82)); m.tube([A, C], .015, P['cup'], 4, axis=X, cap=2); m.M = at(C - Z * .20, rot(0, 0, -72)); m.plate([(0, -.17), (.50, -.02), (0, .17)], .022, P['flag'], inset=.98); m.M = Matrix(); m.ball(C + Z * .02, .035, P['white'], 6, 4)


def look(k):
    """The coast's small_look() for chicks, who have no hair roots."""
    def f():
        M = bpy.data.materials; paint = lambda n, c: M[n].node_tree.nodes['BASE'].outputs[0].__setattr__('default_value', rgb(c)); L = kids.LOOKS[k]
        for n, c in (('a face face-grin', L[0]), ('a skin', L[0]), ('a blush', L[1]), ('a hair', L[2]), ('a brow', L[4]), ('flag', dict(b='2f6fd0', c='ff7fa6')[k])): paint(n, c)
    return f
ENEMY = {**kids.ENEMY, 'looks': {k: look(k) for k in 'bc'}}
