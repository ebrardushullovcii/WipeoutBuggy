"""The goose knight on the moon, with the scripts of ../../../../car-hunters/source: the coast's own goose, with new things on it.
The goose has two fire extinguishers on its back, because a goose needs no rocket. The knight wears a toaster and charges with the aerial from somebody's roof.
blender -b -P goose.py"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ART = os.path.abspath(os.path.join(HERE, '../../../..')); THERE = os.path.join(ART, 'car-hunters', 'source')
import types


def bring(name, swaps):
    t = open(os.path.join(THERE, name + '.py'), encoding='utf8').read()
    for a, b in swaps: assert t.count(a) == 1, (name, t.count(a), a); t = t.replace(a, b)
    m = types.ModuleType(name); m.__file__ = os.path.join(HERE, name + '.py'); sys.modules[name] = m; exec(compile(t, 'goose ' + name, 'exec'), m.__dict__); return m


base = bring('base', [('ART = os.path.dirname(ROOT)', 'ART = %r' % ART), ("exec(compile(TEXT.replace(FEW,", "TEXT = TEXT.replace('ART = os.path.dirname(ROOT)', 'ART = \"%s\"')\nexec(compile(TEXT.replace(FEW," % ART)])
geese = bring('geese', [("'dam': dam_paint()}[place]", "'dam': dam_paint(), 'moon': MOON()}[place]"), ("'dam': own.get('carpet')}[place]", "'dam': own.get('carpet'), 'moon': own.get('steel')}[place]"), ("'dam': .135}[place]", "'dam': .135, 'moon': .055}[place]"),
    ("own['rug'] if place == 'desert' else own['mat']", "own['rug' if place == 'desert' else 'mat']"), ("    if place == 'dam': y = -.80", "    if place == 'moon': FAR(m, c)\n    if place == 'dam': y = -.80")])
from kit import *
from geese import back, cover, ring, lance_path, LW, H
M_ = {}
def paint():
    if 'mat' not in M_: M_.update(mat=Paint('blanket', 'f3f6fc', .7, art='blanket-moon', wear=0, grain=.5), red=Paint('extinguisher', 'e8202a', .22, art='extinguisher', wear=.1), dark=Paint('nozzle', '222a3d', .6, wear=.1), steel=Paint('steel', 'd5dfeb', .25, metal=.3, wear=0), strap=Paint('straps', 'ff7a1f', .6, wear=0), toaster=Paint('toaster', 'd8e1ec', .2, art='toaster', metal=.2, wear=0), plain=Paint('toaster plain', 'd8e1ec', .25, metal=.2, wear=0), toast=Paint('toast', 'f0b45a', .8, wear=0), crust=Paint('crust', '9a5420', .8, wear=0), knob=Paint('knob', 'e8202a', .3, wear=0),
        glass=Paint('goggles', '3fd0ff', .08, wear=0, ao=.2), egg=Paint('egg', 'ffe9c4', .4, art='egg-moon', wear=0))
    return M_


def jets(m, w):
    m.part = 'saddle'; P = paint(); cover(m, P['mat'], w, -.30, 1.02, 94)
    for s in (1, -1):       # one on each side, behind the knight. They blow to the back
        m.part = 'extinguishers'; m.bone = 'body'; a = V((s * .43, .30, 1.70)); d = V((s * .05, 1, -.10)).normalized(); m.lathe(a, d, [(-.10, .05), (-.08, .12), (0, .165), (.62, .165), (.71, .12), (.75, .06), (.80, .06)], [P['red']] * 5 + [P['steel']], 9, vs=[0, .02, .05, .95, .98, 1, 1], cap=1)
        e = a + d * .80; m.lathe(e, d, [(0, .055), (.24, .15), (.22, .11), (.06, .03)], P['dark'], 7, cap=0); m.tube([e + Z * .05, e + V((0, -.09, .15)), e + V((0, -.26, .17))], (.035, .014), P['dark'], 4, axis=X)      # the lever that should not be pulled
        for k in (.14, .50): q = a + d * k; ring(m, q, d, .172, .022, P['strap'], 8, 3); m.tube([q - V((s * .15, 0, .05)), V((s * .16, q.y, back(q.y)[0] + back(q.y)[2] + .03))], (.012, .045), P['strap'], 4, axis=Y, cap=0)


def goggles(m):
    m.part = 'goggles'; P = paint(); m.bone = 'beak'; c = V((0, -1.80, 1.50)); n = 10; m.tube([c + V((.318 * sin(tau * i / n), 0, .328 * cos(tau * i / n))) for i in range(n)], (.020, .045), P['strap'], 4, axis=X, closed=True)
    for s in (1, -1): b = V((s * .13, -1.86, 1.86)); d = V((s * .15, -.85, .30)).normalized(); m.lathe(b, d, [(-.03, .125), (.05, .130), (.06, .100)], P['dark'], 9, cap=0); m.lathe(b, d, [(.045, .102), (.075, .05), (.08, 0)], P['glass'], 9, cap=0)      # pushed up, for style


def toaster(m, P_, p, a, h):
    """Two slices, medium. It's warm in there."""
    P = paint(); part = m.part; m.part = 'helmet'; c = lambda z: p(0, -.03, 0) + Z * z; k = .42
    m.loft([(c(z), X * x, Y * y) for z, x, y in ((h * .72, a * 1.22, a * 1.10), (h * .68, a * 1.40, a * 1.28), (h * .74, a * 1.46, a * 1.34), (h * 1.42, a * 1.38, a * 1.26), (h * 1.50, a * 1.20, a * 1.08))], [P['plain'], P['plain'], P['toaster'], P['plain']], 14, k=k, cap=2, vs=[0, 0, 0, 1, 1])
    for y in (-.42, .42):
        o = c(h * 1.50) + Y * a * y; m.plate([(a * .92, -.05), (a * .92, .17), (a * 1.02, .25), (a * .70, .33), (0, .30), (-a * .70, .33), (-a * 1.02, .25), (-a * .92, .17), (-a * .92, -.05)][::-1], .075, P['toast'], rot(-3 if y < 0 else 5, 6 if y < 0 else -7, 0), o, side=P['crust'], inset=.88)
    m.tube([c(h * 1.12) + X * a * 1.36, c(h * 1.12) + X * a * 1.62], (.045, .022), P['dark'], 4, axis=Y); m.ball(c(h * 1.12) + X * a * 1.66, (.045, .06, .045), P['knob'], 6, 4)
    q = c(h * .82) + Y * a * 1.28; m.tube([q, q + V((.03, .12, -.02)), q + V((.09, .20, -.18)), q + V((.04, .24, -.36))], .020, P['dark'], 4, sub=1, cap=0); m.ball(q + V((.04, .24, -.40)), (.045, .035, .055), P['knob'], 5, 4); m.part = part


def aerial(m, _):
    """It still gets two channels."""
    P = paint(); m.part = 'aerial'; L = lance_path(); m.tube(L, [.036, .040, .042, .042, .040, .036, .030, .026], P['steel'], 6, cap=2, sub=1, w=LW, axis=X); m.bone = 'noodle_1'; m.tube([V(L[1]) + V((0, .05, -.01)), V(L[2]) + V((0, -.16, .03))], .075, P['strap'], 7)
    for i, (y, l) in enumerate(((-.62, .50), (-.95, .45), (-1.28, .40), (-1.61, .34), (-1.94, .28), (-2.27, .22))):
        S = np.array(curve(L, 6)); q = V([float(np.interp(-y, -S[:, 1], S[:, k])) for k in range(3)]); m.bone = {0: 'noodle_1', 1: 'noodle_1', 2: 'noodle_2', 3: 'noodle_2', 4: 'noodle_3', 5: 'noodle_3'}[i]; m.tube([q - X * l, q + X * l], .024, P['steel'], 4); m.ball(q, (.05, .045, .05), P['strap'], 4, 2)
        for s in (1, -1): m.ball(q + X * s * l, .040, P['knob'], 4, 3)
    m.bone = 'noodle_3'; m.ball(V(L[-1]), .085, P['knob'], 7, 5)


def egg(m): m.part = 'egg'; m.bone = 'egg'; m.ball((0, .45, 1.02), (.16, .16, .2), paint()['egg'], 10, 6)


def far(m, c):
    """The new things on the lightest version."""
    P = paint(); m.bone = 'rider_head'; m.loft([(c(z), X * .34, Y * .30) for z in (.33, .70)], P['plain'], 4, cap=2, fn=lambda p, i: V((c(0).x + (.31 if p[0] > c(0).x + 1e-4 else -.31 if p[0] < c(0).x - 1e-4 else 0), p[1], p[2])) if 0 else p); m.loft([(c(z), X * .20, Y * .12) for z in (.70, .98)], P['toast'], 4, cap=2)
    m.bone = 'body'
    for s in (1, -1): m.tube([(s * .43, .22, 1.70), (s * .46, 1.05, 1.62)], .18, P['red'], 4, cap=3)
    m.bone = 'noodle_1'; m.plate([(-.48, 0), (.48, 0), (.30, .9), (-.30, .9)], .02, P['steel'], rot(-83), (-.43, -.70, 1.99)) if 0 else [m.tube([(-.43 - l, y, z), (-.43 + l, y, z)], .05, P['knob'], 3, cap=0) for y, z, l in ((-.7, 1.99, .48), (-1.3, 2.06, .40))]


geese.MOON, geese.FAR = paint, far
geese.GEAR['moon'] = dict(feet=lambda m, s, t, c, b, O, plain: plain(), lance=aerial, egg=egg, saddle=lambda m, W, hy: jets(m, hy), shirt=lambda: Paint('rash guard', 'f3f6fc', .6, art='spacesuit', wear=0), rein='ff7a1f', helmet=toaster, goose_head=goggles, coverts=6)
if __name__ == '__main__':
    t = open(os.path.join(THERE, 'make.py'), encoding='utf8').read(); a = "place = sys.argv[sys.argv.index('--') + 1]"; assert a in t; t = t.replace(a, "place = 'moon'"); b = "for q in (*D.values(), *N.values())"
    light = geese.light
    def fresh(place): [setattr(q, 'm', None) for q in M_.values()]; return light(place)      # after a bake the first materials are gone
    geese.light = fresh
    if os.getenv('RAW'):       # shapes only, with colours but without a bake
        S = reset(); base.pictures(); old = os.path.join(base.COAST, base.NAME + '.blend')
        with bpy.data.libraries.load(old) as (x, y): y.objects = [base.NAME]
        arm = y.objects[0]; S.collection.objects.link(arm); o = base.hidden(geese.near('moon')).build(base.NAME + '_LOD0', geese.BONES); print('NEAR', tri_count(o)); f = geese.light('moon').build(base.NAME + '_LOD3', geese.BONES); print('FAR', tri_count(f)); bind(o, arm); bind(f, arm); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK, 'goose-raw.blend'))
    else: space = {'__name__': '__main__', '__file__': os.path.join(HERE, 'make.py')}; exec(compile(t, 'goose make', 'exec'), space)
