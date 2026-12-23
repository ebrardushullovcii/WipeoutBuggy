"""Crowd carrier in the desert: nobody looks twice at a cactus, so the nine kids had their coat made out of one. It still has a zip, a belt, sleeves, a hat and eight feet."""
import coast
from kit import *
kids = coast.load('kids'); YELLOW, VIOLET = kids.YELLOW, kids.VIOLET
G = {k: (lambda k: lambda *q: globals()[k](*q))(k) for k in ('ribs', 'srib', 'flowers', 'hat_')}
old = coast.load('carrier', [
    ("coat = Paint('coat', VIOLET, .72, cloth='coat-cloth', cloth_size=1.15, wear=.25, shade=(.2, 1.6, '4c1a94', .55))", "coat = Paint('coat', '2fa04a', .6, art='cactus-coat', wear=.15, shade=(.2, 1.4, '14603a', .45)); sleeve = Paint('sleeve', '2fa04a', .6, art='cactus-sleeve', wear=.15); plain = Paint('plain coat', '2f9a48', .6, wear=.25); belt_ = Paint('belt', VIOLET, .6, wear=.2)"),
    ("coat, n, cap=0, w=[wz(z) for z in zs], fn=lambda p, i: surf(atan2(p[0], -p[1]), p[2]))", "coat, n, cap=0, w=[wz(z) for z in zs], vs=[(z - .3) / 2.75 for z in zs], fn=lambda p, i: ribs(surf, atan2(p[0], -p[1]), p[2]))"),
    ("belt(2.3, .062, line)", "belt(2.3, .07, belt_)"),
    (".13, coat, puff=.05); m.tube([(-.32", ".13, plain, puff=.05); m.tube([(-.32"),
    ("[coat, coat, line, line, dark], 18", "[plain, plain, line, line, dark], 18"),
    ("[.2, .31, .3, .29, .32, .37], coat, 14, cap=0, w=['top', mixw('top', u, .7), u, mixw(u, v, .5), v, v], axis=Y)", "[.2, .33, .325, .315, .34, .385], sleeve, 14, cap=0, w=['top', mixw('top', u, .7), u, mixw(u, v, .5), v, v], axis=Y, fn=srib(a, b, c, s))"),
    (coast.cut('carrier', "    m.loft([((0, 0, z), X * r, Y * r * 1.04)", " m.M = Matrix(); return m\n"), "    hat_(m, line, belt_); m.M = Matrix(); flowers(m, surf);")], G)


def ribs(surf, th, z):
    """15 ribs: every second column of the coat sinks in. They run out at the hem and under the collar."""
    k = ease((z - .46) / .42) * ease((3.02 - z) / .25); return surf(th, z, .012 - (.115 * k if round(th / tau * 30) % 2 else 0))
def srib(a, b, c, s):
    P = [a + V((-.16 * s, 0, .1)), a + V((.02 * s, 0, .02)), a.lerp(b, .5) + V((s * .05, 0, 0)), b, b.lerp(c, .55), c]; n = [0]
    def f(p, i): j = n[0] % 14; n[0] += 1; return P[i] + (V(p) - P[i]) * (.80 if j % 2 and 0 < i < 5 else 1)
    return f


def bloom(m, P, p, d, r, turn=0):
    """A chunky cactus flower. d is where it faces."""
    d = V(d).normalized(); u = (X if abs(d.x) < .8 else Y); v = d.cross(u).normalized(); u = v.cross(d)
    for i in range(6):
        t = turn + tau * i / 6; o = u * cos(t) + v * sin(t); k = d.cross(o); m.tube([p, p + (o * .55 + d * .42) * r, p + (o * 1.0 + d * .50) * r, p + (o * 1.18 + d * .42) * r], [(r * .12, r * .06), (r * .34, r * .09), (r * .30, r * .08), (r * .04, r * .03)], P['petal'], 5, axis=k, cap=2)
    m.ball(p + d * r * .32, (r * .30,) * 3, P['heart'], 7, 4)


def hat_(m, line, band):
    """Straw hat with the brim rolled up at the sides."""
    straw = Paint('straw', 'fff0b8', .75, art='straw', wear=0); m.straw = straw; m.part = 'hat'
    def curl(p, i): r = V((p[0], p[1])).length; return V((p[0] * (1 - .10 * max(0, r - .4)), p[1], p[2] + (.62 * max(0, abs(p[0]) - .26) ** 1.55 - .10 * max(0, abs(p[1]) / .6) ** 2 if r > .36 and i < 5 else 0)))
    m.loft([((0, 0, z), X * r, Y * r * 1.06) for z, r in ((.0, .3), (-.015, .58), (.012, .605), (.035, .58), (.035, .33), (.13, .325), (.14, .312), (.30, .30), (.40, .235), (.37, .10), (.345, 0))], [straw, straw, straw, straw, band, band, straw, straw, straw, straw], 20, cap=1, fn=curl)


def flowers(m, surf):
    P = dict(petal=Paint('petal', 'ff4f9a', .45, wear=0, grain=.6), heart=Paint('flower heart', YELLOW, .5, wear=0), bud=Paint('bud', '3fb257', .55, wear=.1)); m.part = 'flowers'; T = at((.035, -.07, 3.13), rot(-2, 4, 0)) @ at((0, .05, .6 * .885), rot(-7, 9, 0))
    m.bone = 'hat'; m.M = T; bloom(m, P, V((.27, -.23, .10)), (.75, -.75, .35), .155); m.M = Matrix()
    B = old.BONES
    for s, t, r in ((1, '.L', .20), (-1, '.R', .17)): a = V(B['arm' + t][0]); m.bone = 'arm' + t; bloom(m, P, a + V((s * .30, -.10, .13)), (s * .75, -.35, .8), r, .3)
    for th, z, r, b in ((-.80, 2.02, .16, 'mid'), (.64, 1.50, .14, 'mid'), (2.5, 2.5, .17, 'top'), (-2.35, 1.62, .17, 'mid')): p = surf(th, z, .0); m.bone = b if b != 'mid' else old.wz(z); bloom(m, P, p, (p.x, p.y, .25), r, th)
    for s, t in ((1, '.L'), (-1, '.R')):        # a young arm on each sleeve, pointing up as cactus arms do
        a, b = V(B['arm' + t][0]), V(B['cuff' + t][0]); m.bone = 'arm' + t; o = a.lerp(b, .60) + V((s * .22, 0, 0)); m.tube([o, o + V((s * .20, 0, .02)), o + V((s * .29, 0, .14)), o + V((s * .29, 0, .32)), o + V((s * .29, 0, .41))], [.10, .115, .12, .115, .03], P['bud'], 8, cap=2)


ENEMY = {**old.ENEMY}
