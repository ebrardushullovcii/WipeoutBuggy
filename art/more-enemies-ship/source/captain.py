"""Crowd carrier on the cruise ship: nine kids in one captain's coat. They brought their own wheel, and so far nobody has asked for a licence."""
import borrow; from borrow import coast
from kit import *
kids = coast.load('kids'); G = {k: (lambda k: lambda *q: globals()[k](*q))(k) for k in ('hat_', 'bridge')}
old = coast.load('carrier', [
    ("coat = Paint('coat', VIOLET, .72, cloth='coat-cloth', cloth_size=1.15, wear=.25, shade=(.2, 1.6, '4c1a94', .55)); line = Paint('lining', YELLOW, .65, wear=.2)",
     "coat = Paint('coat', '2346b8', .7, art='captain-coat', wear=0, ao=.55, grain=.5); sleeve = Paint('sleeve', '2346b8', .7, art='captain-sleeve', wear=0, ao=.55, grain=.5); plain = Paint('plain coat', '2346b8', .7, wear=0, ao=.55, grain=.5); belt_ = Paint('belt', 'ffffff', .5, wear=.1); line = Paint('lining', 'ffc12e', .45, wear=.1)"),
    ("coat, n, cap=0, w=[wz(z) for z in zs], fn=", "coat, n, cap=0, w=[wz(z) for z in zs], vs=[(z - .3) / 2.75 for z in zs], fn="),
    ("belt(2.3, .062, line)", "belt(2.3, .07, belt_)"),
    (".13, coat, puff=.05); m.tube([(-.32", ".13, plain, puff=.05); m.tube([(-.32"),
    ("[coat, coat, line, line, dark], 18", "[plain, plain, line, line, dark], 18"),
    ("[.2, .31, .3, .29, .32, .37], coat, 14,", "[.2, .31, .3, .29, .32, .37], sleeve, 14,"),
    ("frame = Paint('frames', 'ff4f2e', .3, wear=0)", "frame = Paint('frames', 'ffc12e', .3, wear=0)"),
    (coast.cut('carrier', "    m.loft([((0, 0, z), X * r, Y * r * 1.04)", " m.M = Matrix(); return m\n"), "    hat_(m, line); m.M = Matrix(); bridge(m, line);")], G)
from carrier import BONES, facing, wz


def hat_(m, gold):
    """A captain's cap, three sizes too large."""
    m.part = 'hat'; white = Paint('cap', 'ffffff', .55, wear=0, ao=.45); band = Paint('cap band', '16264f', .5, wear=0); peak = Paint('cap peak', '101528', .12, wear=0, ao=.2); badge = Paint('cap badge', 'ffc12e', .3, art='anchor', wear=0, ao=.2, grain=.2)
    m.loft([((0, 0, z), X * r, Y * r * 1.06) for z, r in ((.0, .33), (0, .365), (.15, .375), (.16, .39), (.25, .53), (.30, .545), (.35, .49), (.385, .30), (.37, 0))], [band, band, gold, white, white, white, white, white], 18, cap=0, fn=lambda p, i: V((p[0], p[1], p[2] + (.07 * max(0, -p[1] / .5) if i > 3 else 0))))
    m.loft([((0, -.02, z), X * r, Y * r) for z, r in ((.03, .34), (.025, .40), (.0, .43), (-.01, .40))], peak, 18, cap=0, fn=lambda p, i: V((p[0], p[1] * (1 + (.42 if i in (1, 2) else .30) * max(0, -p[1] / .43) ** 1.5), p[2] - (.10 * max(0, -p[1] / .43) ** 2 if i else 0))))
    m.tube([(.375 * sin(t), -.40 * cos(t) - .01, .045) for t in [radians(d) for d in range(-80, 81, 20)]], (.022, .016), gold, 5, axis=Z, cap=0)      # braid over the peak
    m.plate([(.125 * cos(tau * i / 10), .135 * sin(tau * i / 10)) for i in range(10)], .035, badge, rot(-10), (0, -.475, .235), side=gold, inset=.93)


def bridge(m, gold):
    """What a captain needs: a name badge that says so, and a wheel that isn't connected to anything."""
    white = Paint('card', 'ffffff', .4, wear=0); badge = Paint('badge', 'ffffff', .35, art='badge-ship', wear=0, ao=.2, grain=.2); wood = Paint('wheel', 'a4581f', .4, wear=.2); medal = Paint('medal', 'ff3f5e', .5, wear=0)
    m.part = 'badge'; m.bone = wz(1.95); m.M = facing(.60, 1.93, .075, -3, -5); m.plate([(-.25, -.17), (.25, -.17), (.25, .17), (-.25, .17)], .03, badge, inset=.98, side=white); m.M = Matrix()
    m.bone = wz(2.25); m.M = facing(-.70, 2.12, .06, 0, 4)      # medals for swimming
    for i, x in enumerate((-.13, 0, .13)): m.tube([(x, 0, .16), (x, -.01, .02)], (.045, .012), (medal, white, medal)[i], 4, axis=X); m.lathe((x, 0, -.05), -Y, [(-.012, .062), (.012, .062), (.022, .045)], gold, 8)
    m.M = Matrix()
    m.part = 'wheel'; m.bone = 'hands'; m.M = at((1.37, -.80, 1.04), rot(-14, 4, 10)); R = .265; n = 16; m.tube([(R * cos(tau * i / n), 0, R * sin(tau * i / n)) for i in range(n)], (.040, .034), wood, 6, closed=True, axis=Y); m.lathe((0, .045, 0), -Y, [(0, .075), (.085, .075), (.105, .045)], gold, 10)
    for i in range(4): a = pi * i / 4 + .2; e = V((cos(a), 0, sin(a))); m.tube([e * -.40, e * -.36, e * -.29, e * .29, e * .36, e * .40], [.022, .034, .020, .020, .034, .022], wood, 5, axis=Y)
    m.M = Matrix()


ENEMY = {**old.ENEMY}
