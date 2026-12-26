"""Crowd carrier on the moon: there was one space suit and there were nine kids. They look out of the windows, and the sign says it is only one person."""
import borrow; from borrow import coast
from kit import *
kids = coast.load('kids'); G = {k: (lambda k: lambda *q: globals()[k](*q))(k) for k in ('helmet_', 'kitbag')}
old = coast.load('carrier', [
    ("coat = Paint('coat', VIOLET, .72, cloth='coat-cloth', cloth_size=1.15, wear=.25, shade=(.2, 1.6, '4c1a94', .55)); line = Paint('lining', YELLOW, .65, wear=.2)",
     "coat = Paint('coat', 'f3f6fc', .6, art='suit', wear=0, ao=.6, grain=.5); sleeve = Paint('sleeve', 'f3f6fc', .6, art='suit-sleeve', wear=0, ao=.6, grain=.5); plain = Paint('plain coat', 'f3f6fc', .6, wear=0, ao=.6, grain=.5); belt_ = Paint('belt', '22357e', .55, wear=.2); line = Paint('lining', 'ff7a1f', .5, wear=.1)"),
    ("coat, n, cap=0, w=[wz(z) for z in zs], fn=", "coat, n, cap=0, w=[wz(z) for z in zs], vs=[(z - .3) / 2.75 for z in zs], fn="),
    ("belt(2.3, .062, line)", "belt(2.3, .07, belt_)"),
    (".13, coat, puff=.05); m.tube([(-.32", ".13, plain, puff=.05); m.tube([(-.32"),
    ("[coat, coat, line, line, dark], 18", "[plain, plain, line, line, dark], 18"),
    ("[.2, .31, .3, .29, .32, .37], coat, 14,", "[.2, .31, .3, .29, .32, .37], sleeve, 14,"),
    (coast.cut('carrier', "    m.loft([((0, 0, z), X * r, Y * r * 1.04)", " m.M = Matrix(); return m\n"), "    m.M = Matrix(); helmet_(m, plain, line, T); kitbag(m, belt_, line);")], G)
from carrier import BONES, facing, wz


def helmet_(m, white, line, T):
    """A real helmet, open at the front. It hangs on the hat's bone, so it comes off when they do."""
    m.part = 'helmet'; m.bone = 'hat'; blue = Paint('helmet stripe', '22357e', .4, wear=0); lamp = Paint('lamp', 'ff3a2a', .15, wear=0, ao=.2); steel = Paint('aerial', 'c3cfdd', .3, metal=.3, wear=0); shell = Paint('helmet shell', 'f8faff', .22, wear=0, ao=.5); inside = Paint('helmet inside', '2a3352', .8, wear=0)
    m.M = T @ at((0, .06, .36), rot(80)); R = .56; ball = lambda z: sqrt(max(0, R * R - z * z)); q = .16
    m.loft([((0, 0, z), X * r, Y * r) for z, r in ((-R, 0), (-R * .86, ball(R * .86)), (-R * .50, ball(R * .5)), (0, R), (q, ball(q)), (q + .05, ball(q) + .025), (q + .075, ball(q) - .01), (q + .02, ball(q) - .06), (-.12, .45))], [shell, shell, shell, shell, line, line, line, inside], 18, cap=0)
    m.M = T @ at((0, .06, .36)); m.tube([(0, .53 * -cos(t) * -1, .555 * sin(t)) for t in (radians(a) for a in (100, 80, 55, 30, 5))], (.055, .025), blue, 5, axis=X, cap=2)
    for s in (1, -1): m.lathe((s * .53, .02, 0), X * s, [(0, .15), (.06, .15), (.08, .11)], blue, 9, cap=2)
    m.tube([(.56, .02, .05), (.66, .05, .42)], [.018, .010], steel, 4, cap=0); m.ball((.665, .05, .45), .045, lamp, 6, 4); m.M = Matrix()


def kitbag(m, navy, line):
    """A box of buttons nobody understands, air for one, and a sign in the hand."""
    box = Paint('chest box', 'dfe6f2', .4, art='suit-box', wear=0, ao=.3, grain=.2); side = Paint('box side', 'b9c5d8', .4, wear=0); hose = Paint('hose', 'ff7a1f', .4, wear=0); tank = Paint('tank', 'e7edf7', .3, wear=0); sign = Paint('sign', 'fffdf4', .6, art='suit-sign', wear=0, ao=.2, grain=.2); wood = Paint('stick', 'a8662c', .7, wear=0)
    m.part = 'badge'; m.bone = wz(1.42); m.M = facing(.62, 1.52, .09, -2, 4); m.plate([(-.20, -.17), (.20, -.17), (.20, .17), (-.20, .17)], .11, box, inset=.95, side=side); m.M = Matrix()
    a, b = facing(.62, 1.70, .12).translation, facing(1.15, 2.15, .06).translation; m.tube([a, a + V((.10, -.10, .14)), b + V((.06, -.06, -.12)), b], .038, hose, 6, sub=2, cap=0)
    m.part = 'tanks'
    for s in (1, -1): m.bone = wz(2.15); M = facing(pi + s * .74, 2.0, .13); m.M = M; m.lathe((0, 0, -.40), Z, [(0, .06), (.03, .13), (.60, .13), (.68, .08), (.70, .045), (.78, .045)], [tank, tank, tank, navy, navy], 9); m.M = Matrix()
    m.part = 'sign'; m.bone = 'hands'; m.M = at((1.40, -.74, 1.10), rot(-8, 5, 8)); m.tube([(0, 0, -.42), (0, 0, .30)], .032, wood, 5); m.plate([(-.34, -.20), (.34, -.20), (.34, .22), (-.34, .22)], .035, sign, c=(0, -.03, .42), inset=.98); m.M = Matrix()


ENEMY = {**old.ENEMY}
