"""The goose knight on the cruise ship, with the scripts of ../../car-hunters/source: the coast's own goose, with new things on it.
Housekeeping folds a towel animal for every cabin. This one was not a towel. The bellboy on its back wears the bell from the reception and charges with a boat hook.
blender -b -P goose.py"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ART = os.path.abspath(os.path.join(HERE, '../..')); THERE = os.path.join(ART, 'car-hunters', 'source')
import types


def bring(name, swaps):
    t = open(os.path.join(THERE, name + '.py'), encoding='utf8').read()
    for a, b in swaps: assert t.count(a) == 1, (name, t.count(a), a); t = t.replace(a, b)
    m = types.ModuleType(name); m.__file__ = os.path.join(HERE, name + '.py'); sys.modules[name] = m; exec(compile(t, 'goose ' + name, 'exec'), m.__dict__); return m


base = bring('base', [('ART = os.path.dirname(ROOT)', 'ART = %r' % ART), ("exec(compile(TEXT.replace(FEW,", "TEXT = TEXT.replace('ART = os.path.dirname(ROOT)', 'ART = \"%s\"')\nexec(compile(TEXT.replace(FEW," % ART)])
geese = bring('geese', [("'dam': dam_paint()}[place]", "'dam': dam_paint(), 'ship': SHIP()}[place]"), ("'dam': own.get('carpet')}[place]", "'dam': own.get('carpet'), 'ship': own.get('pole')}[place]"), ("'dam': .135}[place]", "'dam': .135, 'ship': .055}[place]"),
    ("own['rug'] if place == 'desert' else own['mat']", "own['rug' if place == 'desert' else 'mat']"), ("    if place == 'dam': y = -.80", "    if place == 'ship': FAR(m, c)\n    if place == 'dam': y = -.80")])
from kit import *
from geese import back, cover, ring, lance_path, LW, H
M_ = {}
def paint():
    if 'mat' not in M_: M_.update(mat=Paint('blanket', 'ffffff', .9, art='towel-ship', wear=0, grain=.7), towel=Paint('towel', 'ffffff', .9, wear=0, grain=.7), blue=Paint('towel blue', '1f6fe0', .9, wear=0, grain=.7), frame=Paint('sunglasses', 'ff3f93', .2, wear=0), glass=Paint('sunglasses glass', '141a33', .06, wear=0, ao=.2), shine=Paint('sunglasses shine', 'e8f4ff', .1, wear=0, ao=0),
        bell=Paint('bell', 'ffc12e', .14, metal=.35, wear=0), base=Paint('bell base', '2a1420', .35, wear=0), pole=Paint('boat hook', 'ffffff', .4, art='pole', wear=0), steel=Paint('steel', 'd5dfeb', .2, metal=.3, wear=0), egg=Paint('egg', 'ffe9c4', .4, art='egg-ship', wear=0))
    return M_


def towels(m, w):
    m.part = 'saddle'; P = paint(); cover(m, P['mat'], w, -.30, 1.02, 94, .04)
    m.part = 'towels'      # rolled up behind the knight, for the next cabins
    for i, (y, z, r, l) in enumerate(((.66, .0, .125, .40), (.90, -.07, .125, .38), (.79, .19, .115, .33))):
        c = V((0, y, back(y)[0] + back(y)[2] + .15 + z)); m.bone = 'body'; mm = P['blue'] if i == 2 else P['towel']; other = P['towel'] if i == 2 else P['blue']; m.tube([c - X * l, c - X * l * .5, c - X * l * .42, c + X * l * .42, c + X * l * .5, c + X * l], r, [mm, other, mm, other, mm], 9, axis=Y, cap=3)
    m.part = 'scarf'; y = -.80; z, a, b = back(y); m.bone = 'neck_1'; n = 12; c = V((0, y, z)); m.tube([c + V((sin(tau * i / n) * (a + .055), 0, cos(tau * i / n) * (b + .055))) for i in range(n)], (.055, .095), P['blue'], 6, axis=X, closed=True)


def disguise(m):
    """Ears folded from a face cloth, and the sunglasses that every towel animal gets."""
    P = paint(); m.part = 'ears'; m.bone = 'beak'
    for s in (1, -1): a = V((s * .15, -1.80, 1.74)); L = [a, a + V((s * .08, .05, .22)), a + V((s * .19, .10, .46)), a + V((s * .33, .10, .62))]; m.tube(L, [(.085, .05), (.145, .045), (.120, .035), (.015, .012)], P['towel'], 8, axis=X, sub=1, cap=2); m.tube([q + V((0, -.042, .0)) for q in L[:3]] + [L[3] + V((-s * .03, -.022, -.05))], [(.035, .012), (.075, .014), (.055, .012), (.006, .006)], P['blue'], 5, axis=X, sub=0, cap=2)
    m.part = 'sunglasses'
    for s in (1, -1):
        R = Matrix.Rotation(.75 * s, 3, 'Z') @ rot(-8); c = V((s * .2, -2.02, 1.645)) + R @ V((0, -.100, 0)); o = [(.185 * cos(t) * (1 + .10 * s * cos(t)), .150 * sin(t) - .02 * abs(cos(t))) for t in [tau * i / 10 for i in range(10)]]; m.plate(o, .03, P['glass'], R, c, puff=.02, side=P['frame']); m.tube([c + R @ V((x, -.006, z)) for x, z in o], .024, P['frame'], 4, closed=True, axis=R @ Y)
        m.plate([(-.09, .02), (-.05, .02), (.01, .10), (-.04, .10)], .006, P['shine'], R, c + R @ V((0, -.036, -.01))); m.tube([c + R @ V((s * .17, .0, .03)), V((s * .345, -1.88, 1.66)), V((s * .315, -1.66, 1.62))], .020, P['frame'], 4, cap=2)
    m.tube([(-.075, -2.215, 1.67), (0, -2.24, 1.70), (.075, -2.215, 1.67)], .022, P['frame'], 4, cap=0)


def bell(m, P_, p, a, h):
    """Please ring for the knight."""
    P = paint(); part = m.part; m.part = 'helmet'; c = lambda z: p(0, -.03, 0) + Z * z
    m.loft([(c(z), X * r, Y * r) for z, r in ((h * .72, a * 1.24), (h * .66, a * 1.50), (h * .76, a * 1.52), (h * .79, a * 1.40))], P['base'], 18, cap=0)
    m.loft([(c(z), X * r, Y * r) for z, r in ((h * .78, a * 1.36), (h * .84, a * 1.42), (h * 1.05, a * 1.34), (h * 1.26, a * 1.10), (h * 1.42, a * .72), (h * 1.49, a * .26), (h * 1.50, 0))], P['bell'], 18, cap=0)
    m.lathe(c(h * 1.47), Z, [(0, .040), (.10, .040), (.10, .085), (.135, .085), (.155, .05), (.158, 0)], [P['steel'], P['base'], P['base'], P['base'], P['base']], 9, cap=0); m.part = part


def boathook(m, _):
    P = paint(); m.part = 'boat hook'; L = lance_path(); m.tube(L, [.046, .050, .052, .052, .050, .048, .046, .044], P['pole'], 8, cap=3, sub=1, w=LW, axis=X, vs=[i / 7 for i in range(8)]); m.bone = 'noodle_1'; m.ball(V(L[0]), .075, P['blue'], 7, 5); m.tube([V(L[1]) + V((0, .05, -.01)), V(L[2]) + V((0, -.16, .03))], .070, P['blue'], 7)
    m.bone = 'noodle_3'; e = V(L[-1]); d = (V(L[-1]) - V(L[-2])).normalized(); b = V(L[-2]); m.lathe(b.lerp(e, .3), d, [(0, .055), (.0, .080), (.20, .072), (.23, .05)], P['steel'], 8, cap=0)
    m.tube([e - d * .02, e + d * .20, e + d * .36], [.048, .040, .010], P['steel'], 6, cap=2); q = lambda f, u: e + d * f + V((0, d.z, -d.y)).normalized() * u      # the point, and the hook that curls back
    s_ = -1 if q(0, 1).z > e.z else 1; m.tube([q(.02, 0), q(.13, s_ * .10), q(.14, s_ * .24), q(.02, s_ * .31), q(-.12, s_ * .27)], [.040, .042, .040, .034, .012], P['steel'], 6, sub=2, cap=2)


def egg(m): m.part = 'egg'; m.bone = 'egg'; m.ball((0, .45, 1.02), (.16, .16, .2), paint()['egg'], 10, 6)


def far(m, c):
    """The new things on the lightest version."""
    P = paint(); m.bone = 'rider_head'; m.loft([(c(z), X * r, Y * r) for z, r in ((.30, .36), (.40, .34), (.68, .16))], [P['base'], P['bell']], 5, cap=2)
    m.bone = 'body'; y = .78; m.tube([V((-.38, y, back(y)[0] + back(y)[2] + .16)), V((.38, y, back(y)[0] + back(y)[2] + .16))], (.24, .15), P['towel'], 4, axis=Y, cap=3)
    m.bone = 'beak'
    for s in (1, -1): m.tube([(s * .15, -1.80, 1.72), (s * .30, -1.72, 2.10)], [(.12, .05), (.08, .03)], P['towel'], 3, cap=2, axis=X)
    m.bone = 'noodle_3'; m.tube([V((-.37, -2.72, 1.86)), V((-.37, -2.86, 1.62)), V((-.37, -2.60, 1.56))], [.05, .06, .02], P['steel'], 3, cap=0)


geese.SHIP, geese.FAR = paint, far
geese.GEAR['ship'] = dict(feet=lambda m, s, t, c, b, O, plain: plain(), lance=boathook, egg=egg, saddle=lambda m, W, hy: towels(m, hy), shirt=lambda: Paint('rash guard', 'e8263c', .6, art='bellboy', wear=0), rein='1f6fe0', helmet=bell, goose_head=disguise, coverts=6)
if __name__ == '__main__':
    t = open(os.path.join(THERE, 'make.py'), encoding='utf8').read(); a = "place = sys.argv[sys.argv.index('--') + 1]"; assert a in t; t = t.replace(a, "place = 'ship'"); b = "for q in (*D.values(), *N.values())"
    light = geese.light
    def fresh(place): [setattr(q, 'm', None) for q in M_.values()]; return light(place)      # after a bake the first materials are gone
    geese.light = fresh
    if os.getenv('RAW'):       # shapes only, with colours but without a bake
        S = reset(); base.pictures(); old = os.path.join(base.COAST, base.NAME + '.blend')
        with bpy.data.libraries.load(old) as (x, y): y.objects = [base.NAME]
        arm = y.objects[0]; S.collection.objects.link(arm); o = base.hidden(geese.near('ship')).build(base.NAME + '_LOD0', geese.BONES); print('NEAR', tri_count(o)); f = geese.light('ship').build(base.NAME + '_LOD3', geese.BONES); print('FAR', tri_count(f)); bind(o, arm); bind(f, arm); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK, 'goose-raw.blend'))
    else: space = {'__name__': '__main__', '__file__': os.path.join(HERE, 'make.py')}; exec(compile(t, 'goose make', 'exec'), space)
