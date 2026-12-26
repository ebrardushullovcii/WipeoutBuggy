"""The goose knight at the airport, with the scripts of ../../car-hunters/source: the coast's own goose, with new things on it.
The goose has a boarding pass, seat 1A, as big as a blanket. The knight took the job of the person who waves the planes in, so he wears the vest and a traffic cone, and his lance is a stop sign for planes.
blender -b -P goose.py"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); THERE = os.path.abspath(os.path.join(HERE, '../../car-hunters/source'))
import types


def bring(name, swaps=()):
    t = open(os.path.join(THERE, name + '.py'), encoding='utf8').read()
    for a, b in swaps: assert t.count(a) == 1, (name, t.count(a), a); t = t.replace(a, b)
    m = types.ModuleType(name); m.__file__ = os.path.join(HERE, name + '.py'); sys.modules[name] = m; exec(compile(t, 'goose ' + name, 'exec'), m.__dict__); return m


base = bring('base')
geese = bring('geese', [("'dam': dam_paint()}[place]", "'dam': dam_paint(), 'airport': AIRPORT()}[place]"), ("'dam': own.get('carpet')}[place]", "'dam': own.get('carpet'), 'airport': own.get('pole')}[place]"), ("'dam': .135}[place]", "'dam': .135, 'airport': .06}[place]"),
    ("own['rug'] if place == 'desert' else own['mat']", "own['rug' if place == 'desert' else 'mat']"), ("    if place == 'dam': y = -.80", "    if place == 'airport': FAR(m, c)\n    if place == 'dam': y = -.80")])
from kit import *
from geese import back, cover, ring, lance_path, LW, H
M_ = {}
def paint():
    if 'mat' not in M_: M_.update(mat=Paint('boarding pass', 'fffaf0', .7, art='pass-airport', wear=0, grain=.4), tag=Paint('neck tag', 'fffaf0', .6, art='tag-airport', wear=0), cord=Paint('cord', '1f5fd6', .6, wear=0), pole=Paint('pole', 'f4f6fa', .35, art='pole-airport', wear=.1), sign=Paint('stop sign', 'e0202a', .3, art='stop-airport', wear=0), rim=Paint('sign rim', 'ffffff', .4, wear=0), grip=Paint('grip', '222a3d', .7, wear=0),
        cone=Paint('cone', 'ff6a14', .4, art='cone-airport', wear=.1), foot=Paint('cone foot', 'ff6a14', .5, wear=.2), can=Paint('ear cup', 'ffd21f', .35, wear=0), dark=Paint('ear pad', '222a3d', .7, wear=0), egg=Paint('egg', 'ffe9c4', .4, art='egg-airport', wear=0))
    return M_


def boarding_pass(m, w):
    m.part = 'saddle'; P = paint(); cover(m, P['mat'], w, -.30, 1.02, 94)
    m.part = 'tag'; m.bone = 'neck_1'; y = -.86; z, a, b = back(y); n = 12; m.tube([V((sin(tau * i / n) * (a + .03), y - .10 * cos(tau * i / n + pi), z + cos(tau * i / n) * (b + .03))) for i in range(n)], (.030, .022), P['cord'], 4, closed=True, axis=Y)      # a suitcase tag around the neck
    q = V((0, y - .13, z - b - .02)); m.plate([(-.17, -.50), (.17, -.50), (.17, -.09), (.09, 0), (-.09, 0), (-.17, -.09)], .022, P['tag'], rot(-16), q, side=P['rim'], inset=.96)


def ears(m):
    """It's loud out here, so the goose has ear protectors too."""
    m.part = 'ears'; P = paint(); m.bone = 'beak'; c = V((0, -1.80, 1.50)); m.tube([c + V((.335 * sin(t), 0, .345 * cos(t))) for t in [radians(q) for q in range(-80, 81, 20)]], (.022, .050), P['dark'], 4, axis=X, cap=0)
    for s in (1, -1): b = c + X * s * .27 + Z * .03; m.lathe(b, X * s, [(0, .13), (.06, .145), (.075, .135)], P['dark'], 9, cap=0); m.lathe(b, X * s, [(.07, .135), (.13, .125), (.17, .07), (.175, 0)], P['can'], 9, cap=0)


def cone(m, P_, p, a, h):
    """It was standing on the runway and nobody stood in it."""
    P = paint(); part = m.part; m.part = 'helmet'; c = lambda z: p(0, -.03, 0) + Z * z
    m.loft([(c(z), X * r, Y * r) for z, r in ((h * .72, a * 1.24), (h * .66, a * 1.50), (h * .68, a * 1.78), (h * .80, a * 1.78), (h * .82, a * 1.34))], P['foot'], 16, k=.62, cap=0)
    m.loft([(c(z), X * r, Y * r) for z, r in ((h * .80, a * 1.32), (h * 1.20, a * 1.02), (h * 1.75, a * .62), (h * 2.30, a * .24), (h * 2.34, a * .16))], P['cone'], 12, cap=2, art=lambda q, u, f: (u, (q[2] / h - .80) / 1.54)); m.part = part


SIGN = V((-.37, -2.74, 2.06))
def stop(m, _):
    """Planes have to stop too. The sign says so."""
    P = paint(); m.part = 'lance'; L = lance_path(); m.tube(L, [.046, .050, .052, .052, .050, .048, .046, .044], P['pole'], 7, cap=2, sub=1, w=LW, axis=X); m.bone = 'noodle_1'; m.tube([V(L[1]) + V((0, .05, -.01)), V(L[2]) + V((0, -.16, .03))], .080, P['grip'], 7)
    m.bone = 'noodle_3'; e = V(L[-1]); m.tube([e + V((0, .05, .02)), e + V((0, -.03, .10)), SIGN + V((0, .035, .10))], .040, P['pole'], 6, cap=2)
    r = .47; o = [(r * cos(tau * (i + .5) / 8), r * sin(tau * (i + .5) / 8)) for i in range(8)]; [m.plate(o, .03, P['sign'], rot(-6 * k, 0, 0 if k > 0 else 180), SIGN + V((0, -.014 * k, .10)), side=P['rim'], inset=.97) for k in (1, -1)]      # to be read from both sides


def egg(m): m.part = 'egg'; m.bone = 'egg'; m.ball((0, .45, 1.02), (.16, .16, .2), paint()['egg'], 10, 6)


def far(m, c):
    """The new things on the lightest version."""
    P = paint(); m.bone = 'rider_head'; m.loft([(c(z), X * r, Y * r) for z, r in ((.33, .40), (.42, .30), (1.0, .05))], [P['foot'], P['cone']], 5, cap=2)
    m.bone = 'noodle_3'; r = .47; m.plate([(r * cos(tau * (i + .5) / 6), r * sin(tau * (i + .5) / 6)) for i in range(6)], .05, P['sign'], rot(-6), SIGN + Z * .10)


geese.AIRPORT, geese.FAR = paint, far
geese.GEAR['airport'] = dict(feet=lambda m, s, t, c, b, O, plain: plain(), lance=stop, egg=egg, saddle=lambda m, W, hy: boarding_pass(m, hy), shirt=lambda: Paint('rash guard', 'ff7a14', .6, art='vest-airport', wear=0), rein='1f5fd6', helmet=cone, goose_head=ears, coverts=6)
if __name__ == '__main__':
    t = open(os.path.join(THERE, 'make.py'), encoding='utf8').read(); a = "place = sys.argv[sys.argv.index('--') + 1]"; assert a in t; t = t.replace(a, "place = 'airport'")
    light = geese.light
    def fresh(place): [setattr(q, 'm', None) for q in M_.values()]; return light(place)      # after a bake the first materials are gone
    geese.light = fresh
    if os.getenv('RAW'):       # shapes only, with colours but without a bake
        S = reset(); base.pictures(); old = os.path.join(base.COAST, base.NAME + '.blend')
        with bpy.data.libraries.load(old) as (x, y): y.objects = [base.NAME]
        arm = y.objects[0]; S.collection.objects.link(arm); o = base.hidden(geese.near('airport')).build(base.NAME + '_LOD0', geese.BONES); print('NEAR', tri_count(o)); f = geese.light('airport').build(base.NAME + '_LOD3', geese.BONES); print('FAR', tri_count(f)); bind(o, arm); bind(f, arm); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK, 'goose-raw.blend'))
    else: space = {'__name__': '__main__', '__file__': os.path.join(HERE, 'make.py')}; exec(compile(t, 'goose make', 'exec'), space)
