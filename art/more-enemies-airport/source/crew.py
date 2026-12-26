"""Crowd carrier at the airport: nine kids in one flight attendant. The name tag says ONE, because somebody asked."""
import borrow; from borrow import coast
from kit import *
kids = coast.load('kids'); G = {k: (lambda k: lambda *q: globals()[k](*q))(k) for k in ('hat_', 'service')}
old = coast.load('carrier', [
    ("coat = Paint('coat', VIOLET, .72, cloth='coat-cloth', cloth_size=1.15, wear=.25, shade=(.2, 1.6, '4c1a94', .55)); line = Paint('lining', YELLOW, .65, wear=.2)",
     "coat = Paint('coat', 'e0243f', .65, art='uniform', wear=0, ao=.55, grain=.5); sleeve = Paint('sleeve', 'e0243f', .65, art='uniform-sleeve', wear=0, ao=.55, grain=.5); plain = Paint('plain coat', 'e0243f', .65, wear=0, ao=.55, grain=.5); belt_ = Paint('belt', '16264f', .55, wear=.2); line = Paint('lining', 'ffffff', .65, wear=0)"),
    ("coat, n, cap=0, w=[wz(z) for z in zs], fn=", "coat, n, cap=0, w=[wz(z) for z in zs], vs=[(z - .3) / 2.75 for z in zs], fn="),
    ("belt(2.3, .062, line)", "belt(2.3, .07, belt_)"),
    (".13, coat, puff=.05); m.tube([(-.32", ".13, plain, puff=.05); m.tube([(-.32"),
    ("[coat, coat, line, line, dark], 18", "[plain, plain, line, line, dark], 18"),
    ("[.2, .31, .3, .29, .32, .37], coat, 14,", "[.2, .31, .3, .29, .32, .37], sleeve, 14,"),
    ("frame = Paint('frames', 'ff4f2e', .3, wear=0)", "frame = Paint('frames', 'ffcf1f', .3, wear=0)"),
    (coast.cut('carrier', "    m.loft([((0, 0, z), X * r, Y * r * 1.04)", " m.M = Matrix(); return m\n"), "    hat_(m, line, belt_); m.M = Matrix(); service(m, belt_, line);")], G)
from carrier import BONES, facing, surf, wz


def hat_(m, line, navy):
    """A small round hat, at the angle they practised."""
    m.part = 'hat'; shell = Paint('pillbox', 'e0243f', .6, art='pillbox', wear=0, ao=.4); gold = Paint('wings', 'ffcf1f', .25, metal=.3, wear=0)
    m.loft([((0, 0, z), X * r, Y * r * 1.04) for z, r in ((-.02, .30), (-.02, .355), (.05, .365), (.26, .375), (.31, .345), (.33, 0))], shell, 18, cap=1, vs=[1, 1, .95, .3, .2, 0])
    m.loft([((0, 0, z), X * r, Y * r * 1.04) for z, r in ((.02, .37), (.02, .385), (.085, .385), (.085, .37))], line, 18, cap=0)
    m.ball((0, -.385, .185), (.055, .03, .055), gold, 8, 4)
    for s in (1, -1): m.plate([(s * .05, -.03), (s * .22, .035), (s * .25, .085), (s * .14, .075), (s * .05, .045)], .03, gold, rot(0, 0, 20 * s), (0, -.372, .185))


def service(m, navy, line):
    """Everything she needs: a scarf, a name and one cup of coffee for everybody."""
    badge = Paint('badge', 'ffffff', .35, art='crew-badge', wear=0, ao=.2, grain=.2); white = Paint('card', 'ffffff', .4, wear=0); scarf = Paint('scarf', 'ffcf1f', .7, wear=0, ao=.5); dots = Paint('scarf knot', 'ff6a1f', .7, wear=0); tray = Paint('tray', 'c3d0de', .3, metal=.3, wear=0); cup = Paint('cup', 'ffffff', .3, wear=0); coffee = Paint('coffee', '4a2413', .15, wear=0); juice = Paint('juice', 'ff3b1f', .15, wear=0); nap = Paint('napkin', '9be0f5', .7, wear=0)
    m.part = 'badge'; m.bone = wz(2.02); m.M = facing(.60, 2.02, .075, -3, -5); m.plate([(-.24, -.135), (.24, -.135), (.24, .135), (-.24, .135)], .04, badge, inset=.98, side=white); m.M = Matrix()
    m.part = 'scarf'; m.bone = 'top'; ring = [(.035 + .56 * sin(t), -.50 * cos(t) - .02, 3.13 - .06 * cos(t)) for t in [tau * i / 16 for i in range(16)]]; m.tube(ring, (.075, .10), scarf, 6, closed=True, axis=Z); k = V((-.30, -.55, 3.05)); m.ball(k, (.105, .085, .095), dots, 8, 5)
    for a, b in ((-.34, -.20), (-.05, -.30)): m.tube([k, k + V((a * .55, -.07, b * .55)), k + V((a, -.09, b * 1.25))], [(.05, .04), (.12, .03), (.15, .018)], scarf, 6, axis=X, cap=2)
    # the tray, held up high and nearly straight
    m.part = 'tray'; m.bone = 'hands'; m.M = at((1.36, -.86, 1.16), rot(6, 5, 0))
    m.lathe((0, 0, 0), Z, [(0, .30), (-.012, .40), (.045, .44), (.055, .42), (.012, .36), (.012, 0)], tray, 16, cap=1)
    m.lathe((.12, -.08, .012), Z, [(0, .075), (.19, .105), (.19, .085), (.155, .080), (.155, 0)], [cup, cup, cup, coffee], 10, cap=0); m.tube([(.21, -.08, .05), (.29, -.08, .07), (.29, -.08, .14), (.22, -.08, .16)], .018, cup, 5, axis=Y)
    m.lathe((-.15, -.05, .012), Z, [(0, .07), (.25, .085), (.25, .070), (.20, .066), (.20, 0)], [juice, juice, white, juice], 9, cap=0); m.tube([(-.15, -.05, .10), (-.10, -.08, .40)], .013, white, 4)
    m.plate([(-.10, -.10), (.10, -.10), (.10, .10), (-.10, .10)], .02, nap, rot(-90, 0, 20), (.0, .17, .02)); m.M = Matrix()


ENEMY = {**old.ENEMY}
