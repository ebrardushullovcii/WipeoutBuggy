"""Crowd carrier on the farm: nine chicks in one cow. The front half has a plan. The back half has a different plan, and a sign."""
import small      # the same chicks look out of it
import borrow; from borrow import coast
from kit import *
kids = small.kids; G = {k: (lambda k: lambda *q: globals()[k](*q))(k) for k in ('cow_head', 'extras')}
old = coast.load('carrier', [
    ("coat = Paint('coat', VIOLET, .72, cloth='coat-cloth', cloth_size=1.15, wear=.25, shade=(.2, 1.6, '4c1a94', .55)); line = Paint('lining', YELLOW, .65, wear=.2)",
     "coat = Paint('coat', 'fbfaf4', .7, art='cow-coat', wear=0, ao=.6, grain=.6); sleeve = Paint('sleeve', 'fbfaf4', .7, art='cow-sleeve', wear=0, ao=.6, grain=.6); plain = Paint('plain coat', 'fbfaf4', .7, wear=0, ao=.6, grain=.6); black = Paint('black patch', '201c28', .7, wear=0); belt_ = Paint('belt', 'e5262f', .5, wear=.2); hoof = Paint('hoof', '3a2a34', .55, wear=.1); line = Paint('lining', 'ff9db4', .65, wear=.1)"),
    ("coat, n, cap=0, w=[wz(z) for z in zs], fn=", "coat, n, cap=0, w=[wz(z) for z in zs], vs=[(z - .3) / 2.75 for z in zs], fn="),
    ("belt(2.3, .062, line)", "belt(2.3, .05, plain, .012)"),
    ("    m.bone = wz(2.3); F = facing(0, 2.3, .05); m.M = F; m.tube([(-.13, 0, -.1), (.13, 0, -.1), (.13, 0, .1), (-.13, 0, .1)], .028, brass, 5, closed=True, axis=Y); m.M = Matrix()\n", ""),
    (".13, coat, puff=.05); m.tube([(-.32", ".13, black, puff=.05); m.tube([(-.32"),
    ("[coat, coat, line, line, dark], 18", "[plain, plain, line, line, dark], 18"),
    ("[.2, .31, .3, .29, .32, .37], coat, 14,", "[.2, .31, .3, .29, .32, .37], sleeve, 14,"),
    ("[line, line, line, dark, dark], 14, cap=0)", "[hoof, hoof, hoof, dark, dark], 14, cap=0)"),
    (coast.cut('carrier', "    m.part = 'disguise'; m.bone = 'head'", " m.M = Matrix(); return m\n"), "    cow_head(m, cx); m.M = Matrix(); extras(m, brass, belt_, line, black, plain);")], G)
from carrier import BONES, facing, wz


def cow_head(m, cx):
    """The part everybody is supposed to look at. Horns and ears come off when it bursts, the snout falls down like the coast's mustache."""
    face = Paint('cow face', 'fbfaf4', .6, art='cow-face', wear=0, ao=.5, grain=.5); snout = Paint('snout', 'ff9db4', .5, wear=0, ao=.5); dark = Paint('nostril', '7a2d4a', .6, wear=0); eye = Paint('cow eye', 'fff8e9', .2, art='eye-left', wear=0, grain=.1, ao=.3); horn = Paint('horn', 'f0c98a', .4, wear=.2); black = Paint('cow black', '201c28', .7, wear=0); lash = Paint('lashes', '201c28', .5, wear=0); tongue = Paint('cow tongue', 'e8506f', .5, wear=0); ring = Paint('nose ring', 'ffc93c', .25, metal=.4, wear=0)
    T = at((cx, -.07, 3.13), rot(-2, 4, 0)); m.part = 'disguise'; m.bone = 'head'; m.tube([(cx, 0, 2.95), (cx, -.04, 3.28)], .17, face, 8, cap=0); m.M = T
    m.loft([((0, y, z), X * w, Y * d) for z, w, d, y in ((.04, .20, .20, -.05), (.12, .30, .28, -.05), (.28, .335, .31, -.02), (.44, .345, .315, 0), (.58, .30, .28, .01), (.67, .18, .18, .02), (.70, 0, 0, .02))], face, 16, cap=1, art=lambda p, u, f: (.5 + .5 * p[0] / .36, p[2] / .72))
    for s in (1, -1):
        R = Matrix.Rotation(.28 * s, 3, 'Z'); c = V((s * .150, -.265, .475)); m.ball(c, (.110, .070, .135), eye, 12, 7, R, art=kids.planar(c, R, .110, .135)); m.tube([c + R @ V((x, -.045, z)) for x, z in ((-.115, .075), (0, .150), (.115, .075))], [(.012, .02), (.022, .03), (.012, .02)], lash, 5, axis=Z)
        for i in (-1, 0, 1): b = c + R @ V((.075 * s + .030 * i, -.055, .115 - .030 * i * s)); m.tube([b, b + R @ V((s * .05 + .02 * i, -.05, .055))], [.012, .003], lash, 4)
    m.ball((0, -.245, .135), (.27, .205, .165), snout, 14, 7)
    m.tube([(-.17, -.415, .080), (-.06, -.455, .055), (.07, -.455, .055), (.18, -.405, .095)], [(.010, .012)] * 4, dark, 5, axis=Z, sub=1); m.tube([(.09, -.42, .055), (.11, -.465, -.02), (.115, -.455, -.115)], [(.055, .018), (.060, .020), (.035, .014)], tongue, 6, axis=X, cap=2)
    m.bone = 'mustache'       # nostrils and ring
    for s in (1, -1): m.ball((s * .095, -.432, .185), (.040, .022, .030), dark, 8, 4)
    m.tube([(.055 * cos(t), -.470, .115 + .055 * sin(t)) for t in [tau * i / 12 for i in range(12)]], .013, ring, 5, closed=True, axis=Y)
    m.bone = 'hat'
    for s in (1, -1):
        m.tube([(s * .17, .02, .62), (s * .30, .01, .70), (s * .36, -.01, .84), (s * .30, -.03, .97)], [.070, .062, .044, .008], horn, 8, sub=1)
        m.tube([(s * .27, .04, .52), (s * .43, .02, .55), (s * .60, -.01, .48), (s * .70, -.02, .39)], [(.05, .03), (.105, .035), (.105, .032), (.015, .01)], black if s > 0 else face, 8, axis=Y.cross(V((s, 0, 0))), art=lambda p, u, f: (.3, .3)); m.tube([(s * .36, -.012, .545), (s * .47, -.028, .53), (s * .60, -.040, .47)], [(.035, .012), (.062, .014), (.02, .008)], snout, 6, axis=Z)
    for x, y, l in ((-.10, -.14, .10), (0, -.20, .16), (.11, -.12, .11)): m.tube([(x * .6, .04, .66), (x, y * .7, .76), (x * 1.2, y - .06, .72 - l * .5)], [(.07, .05), (.085, .05), (.01, .01)], black, 6, axis=X)
    m.M = Matrix()


def extras(m, brass, red, pink, black, plain):
    """Collar and bell, the udder at the front, because that's where there was room, a tail, and an ear tag."""
    m.part = 'bell'; m.bone = 'top'; m.loft([((.035, .015, z), X * r, Y * r * .84) for z, r in ((2.90, .72), (2.90, .78), (3.02, .70), (3.02, .62))], red, 20, cap=0)
    c = facing(.66, 2.72, .10).translation; m.lathe(c + Z * .10, V((0, -.12, -1)), [(-.02, .03), (0, .075), (.12, .105), (.22, .150), (.235, .165), (.235, .13), (.16, .05)], brass, 12, cap=1); m.ball(c + V((0, -.03, -.15)), .045, black, 7, 4)
    m.part = 'udder'; m.bone = 'base'; c = facing(0, 1.36, .02).translation; m.ball(c + V((0, .06, 0)), (.27, .21, .17), pink, 12, 6)
    for x, y in ((-.15, -.05), (-.05, -.13), (.07, -.12), (.16, -.04)): m.tube([c + V((x, y + .05, -.10)), c + V((x * 1.1, y - .01, -.215))], [.042, .030], pink, 6, cap=2)
    m.part = 'cow tail'; m.bone = 'base'; c = facing(pi - .42, 1.50, .02).translation; m.tube([c, c + V((.10, .18, .10)), c + V((.18, .30, -.12)), c + V((.16, .30, -.46))], [.05, .040, .032, .028], plain, 7, sub=1, cap=0); m.tube([c + V((.16, .30, -.42)), c + V((.17, .31, -.56)), c + V((.15, .30, -.74))], [.035, .085, .01], black, 7, cap=2)
    tag = Paint('tag', 'ffcf1f', .4, art='tag', wear=0, ao=.2); m.part = 'tag'; m.bone = 'hat'; m.M = at((.635, -.13, 3.47), rot(0, 14, 8)); m.plate([(-.075, -.07), (.075, -.07), (.075, .06), (-.075, .06)], .016, tag, inset=.96); m.M = Matrix()


ENEMY = {**old.ENEMY}
