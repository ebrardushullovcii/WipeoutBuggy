"""Crowd carrier at the dam: nobody stops a man in a hi-vis coat with a clipboard, so the nine kids borrowed both from the dam keeper's hut. The badge says he is an adult."""
import borrow; from borrow import coast
from kit import *
kids = coast.load('kids'); G = {k: (lambda k: lambda *q: globals()[k](*q))(k) for k in ('hat_', 'papers')}
old = coast.load('carrier', [
    ("coat = Paint('coat', VIOLET, .72, cloth='coat-cloth', cloth_size=1.15, wear=.25, shade=(.2, 1.6, '4c1a94', .55)); line = Paint('lining', YELLOW, .65, wear=.2)",
     "coat = Paint('coat', 'dcff1f', .6, art='hivis-coat', wear=0, ao=.55, grain=.5); sleeve = Paint('sleeve', 'dcff1f', .6, art='hivis-sleeve', wear=0, ao=.55, grain=.5); plain = Paint('plain coat', 'dcff1f', .6, wear=0, ao=.55, grain=.5); belt_ = Paint('belt', '16264f', .55, wear=.2); line = Paint('lining', 'ff6a1f', .65, wear=.1)"),
    ("coat, n, cap=0, w=[wz(z) for z in zs], fn=", "coat, n, cap=0, w=[wz(z) for z in zs], vs=[(z - .3) / 2.75 for z in zs], fn="),
    ("belt(2.3, .062, line)", "belt(2.3, .07, belt_)"),
    (".13, coat, puff=.05); m.tube([(-.32", ".13, plain, puff=.05); m.tube([(-.32"),
    ("[coat, coat, line, line, dark], 18", "[plain, plain, line, line, dark], 18"),
    ("[.2, .31, .3, .29, .32, .37], coat, 14,", "[.2, .31, .3, .29, .32, .37], sleeve, 14,"),
    ("frame = Paint('frames', 'ff4f2e', .3, wear=0)", "frame = Paint('frames', 'f0263c', .3, wear=0)"),
    (coast.cut('carrier', "    m.loft([((0, 0, z), X * r, Y * r * 1.04)", " m.M = Matrix(); return m\n"), "    hat_(m, line, belt_); m.M = Matrix(); papers(m, belt_, line);")], G)
from carrier import BONES, facing, wz


def hat_(m, line, navy):
    """A hard hat with the lamp from the roof of the keeper's car."""
    m.part = 'hat'; shell = Paint('hard hat', 'ffffff', .25, art='hard-hat', wear=0, ao=.4); white = Paint('hat rim', 'ffffff', .25, wear=0); lamp = Paint('lamp', 'ff2b1f', .12, wear=0, ao=.2); shine = Paint('lamp shine', 'ffc9a0', .1, wear=0, ao=0); top = lambda y: .375 * sqrt(max(0, 1 - (y / .375) ** 2)) + .035
    m.loft([((0, 0, z), X * r, Y * r * 1.08) for z, r in ((.02, .30), (-.012, .40), (.012, .425), (.04, .40))], white, 18, cap=1, fn=lambda p, i: V((p[0], p[1] - (.17 * max(0, -p[1] / .42) ** 2 if i in (1, 2, 3) else 0), p[2] - (.05 * max(0, -p[1] / .42) ** 2 if i else 0))))
    m.loft([((0, 0, z), X * r, Y * r * 1.06) for z, r in ((.035, .355), (.13, .350), (.24, .310), (.33, .225), (.385, .11), (.40, 0))], shell, 18, cap=0, vs=[0, .20, .38, .6, .8, 1])
    for x in (-.13, 0, .13): m.tube([(x, y, sqrt(max(0, 1 - (x / .36) ** 2)) * (.365 * sqrt(max(0, 1 - (y / .385) ** 2))) + .035) for y in (-.33, -.22, -.08, .08, .22, .33)], (.026, .022), line if x == 0 else white, 5, axis=X, cap=0)
    m.lathe((0, .02, .385), Z, [(0, .125), (.05, .125), (.055, .10)], navy, 10, cap=0); m.lathe((0, .02, .435), Z, [(0, .10), (.10, .098), (.145, .07), (.165, 0)], lamp, 10, cap=0); m.ball((.045, -.055, .525), (.025, .022, .045), shine, 6, 4)


def papers(m, navy, line):
    """Everything an inspector needs."""
    white = Paint('card', 'ffffff', .4, wear=0); badge = Paint('badge', 'ffffff', .35, art='badge', wear=0, ao=.2, grain=.2); sheet = Paint('list', 'fffdf2', .6, art='list', wear=0, ao=.2, grain=.2); board = Paint('clipboard', '8a4f24', .6, wear=.2); steel = Paint('clip', 'c3d0de', .25, metal=.35, wear=0); radio = Paint('radio', '16264f', .5, wear=.2); knob = Paint('radio light', 'ff2b1f', .2, wear=0)
    m.part = 'badge'; m.bone = wz(1.95); m.M = facing(.60, 1.93, .075, -3, -5); m.plate([(-.20, -.25), (.20, -.25), (.20, .25), (-.20, .25)], .03, badge, inset=.98, side=white); m.tube([(-.05, .0, .25), (0, .02, .37), (.05, .0, .25)], (.022, .01), line, 4, axis=Y); m.M = Matrix()
    m.part = 'radio'; m.bone = wz(2.3); m.M = facing(-.72, 2.27, .10, 0, 6); m.plate([(-.09, -.17), (.09, -.17), (.09, .15), (-.09, .15)], .11, radio, inset=.90); m.tube([(-.05, 0, .14), (-.055, 0, .42)], [.022, .014], radio, 5); m.ball((-.055, 0, .43), .028, knob, 5, 3); m.ball((.035, -.055, .09), (.025, .02, .025), knob, 5, 3); m.M = Matrix()
    m.part = 'clipboard'; m.bone = 'hands'; m.M = at((1.37, -.80, 1.08), rot(-14, 4, 10)); m.plate([(-.27, -.35), (.27, -.35), (.27, .35), (-.27, .35)], .03, board, inset=.98); m.plate([(-.235, -.315), (.235, -.315), (.235, .30), (-.235, .30)], .012, sheet, c=(0, -.022, 0), inset=.99); m.plate([(-.11, .27), (.11, .27), (.08, .39), (-.08, .39)], .05, steel, c=(0, -.02, 0)); m.M = Matrix()


ENEMY = {**old.ENEMY}
