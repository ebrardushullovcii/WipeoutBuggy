"""The goose knight on the farm, with the scripts of ../../car-hunters/source: the coast's own goose, with new things on it.
The goose came second at the county fair and hasn't got over it. The knight wears a beehive that somebody still lives in, and charges with a pitchfork.
python goose.py"""
import os, sys, types; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ART = os.path.dirname(os.path.dirname(HERE)); THERE = os.path.join(ART, 'car-hunters', 'source')


def bring(name, swaps):
    t = open(os.path.join(THERE, name + '.py'), encoding='utf8').read()
    for a, b in swaps: assert t.count(a) == 1, (name, t.count(a), a); t = t.replace(a, b)
    m = types.ModuleType(name); m.__file__ = os.path.join(HERE, name + '.py'); sys.modules[name] = m; exec(compile(t, 'goose ' + name, 'exec'), m.__dict__); return m


base = bring('base', [('ART = os.path.dirname(ROOT)', 'ART = %r' % ART), ("exec(compile(TEXT.replace(FEW,", "TEXT = TEXT.replace('ART = os.path.dirname(ROOT)', 'ART = \"%s\"')\nexec(compile(TEXT.replace(FEW," % ART)])
geese = bring('geese', [("'dam': dam_paint()}[place]", "'dam': dam_paint(), 'corn': FARM()}[place]"), ("'dam': own.get('carpet')}[place]", "'dam': own.get('carpet'), 'corn': own.get('wood')}[place]"), ("'dam': .135}[place]", "'dam': .135, 'corn': .055}[place]"),
    ("own['rug'] if place == 'desert' else own['mat']", "own['rug' if place == 'desert' else 'mat']"), ("    if place == 'dam': y = -.80", "    if place == 'corn': FAR(m, c)\n    if place == 'dam': y = -.80")])
from kit import *
from geese import back, cover, ring, lance_path, LW
F = {}
def paint():
    if 'mat' not in F: F.update(mat=Paint('blanket', 'ffffff', .8, art='blanket-corn', wear=0, grain=.4), bale=Paint('hay bale', 'f2c04a', .9, art='bale-corn', wear=0, grain=.6), skep=Paint('beehive', 'f0b93a', .8, art='skep', wear=0), hole=Paint('beehive door', '3a1c08', .9, wear=0), bee=Paint('bee', 'ffcf1f', .4, wear=0), stripe=Paint('bee stripes', '201c28', .4, wear=0), wing=Paint('bee wings', 'e8f4ff', .2, wear=0),
        wood=Paint('fork handle', 'b06a30', .7, wear=.2), steel=Paint('fork', 'c3cedc', .3, metal=.3, wear=.1), straw=Paint('straw', 'ffd95e', .8, wear=0), band=Paint('hat band', 'ff7fa6', .6, wear=0), collar=Paint('collar', 'e5262f', .5, wear=0), bell=Paint('cow bell', 'ffbf2a', .25, metal=.3, wear=.1), clapper=Paint('clapper', '5a3a12', .5, wear=0),
        blue=Paint('rosette', '2459c9', .5, wear=0), light=Paint('rosette light', '5f8ff0', .5, wear=0), middle=Paint('rosette middle', 'fbfaf4', .5, art='rosette', wear=0), egg=Paint('egg', 'ffc21f', .15, art='egg-corn', metal=.3, wear=0))
    return F


def saddle(m, w):
    P = paint(); m.part = 'saddle'; cover(m, P['mat'], w, -.30, 1.02, 94)
    m.part = 'bale'; m.bone = 'body'; y0, y1 = .56, .94; z = max(back(y0)[0] + back(y0)[2], back(y1)[0] + back(y1)[2]); X0, H0 = .36, .34      # something to lean on
    m.loft([((0, y, z - .06 + H0 / 2), X * X0 * k, Z * -H0 / 2 * k) for y, k in ((y0 - .02, .93), (y0, 1), (y1, 1), (y1 + .02, .93))], P['bale'], 8, k=.25, cap=3, vs=[0, .05, .95, 1])
    r = random.Random(4)
    for i in range(2): x = r.uniform(-.32, .32); y = r.choice((y0, y1)); q = V((x, y, z + H0 - .08)); m.tube([q, q + V((r.uniform(-.08, .08), .10 if y == y1 else -.05, r.uniform(.05, .11)))], [(.012, .006), (.003, .003)], P['straw'], 3)
    collar(m)


def collar(m):
    """The cow bell in the middle, and the rosette where nobody can miss it."""
    P = paint(); m.part = 'collar'; m.bone = 'neck_1'; y = -.84; z, a, b = back(y); n = 12; m.tube([V((sin(tau * i / n) * (a + .025), y, z + cos(tau * i / n) * (b + .025))) for i in range(n)], (.024, .055), P['collar'], 4, closed=True, axis=Y)
    m.part = 'bell'; c = V((0, y - .06, z - b - .03)); d = V((0, -.10, -1)).normalized(); m.lathe(c, d, [(-.01, .05), (.02, .095), (.10, .125), (.22, .175), (.245, .185), (.235, .150), (.12, .10)], P['bell'], 7, cap=1); m.ball(c + d * .25, (.045, .045, .05), P['clapper'], 6, 4)
    m.part = 'rosette'; o = V((.30, y - .13, z - .02)); d = V((.30, -1, .06)).normalized(); u = Z.cross(d).normalized(); v = d.cross(u); k = 10
    for s in (-1, 1): m.tube([o - d * .02 - v * .10, o - v * .30 + u * s * .06, o - v * .47 + u * s * .13 + d * .02], [(.05, .012), (.062, .012), (.066, .010)], P['blue'] if s < 0 else P['light'], 4, axis=u, cap=2)
    for i in range(k): q = tau * i / k; e = u * cos(q) + v * sin(q); m.tube([o + e * .10, o + e * .235 + d * .01], [(.030, .018), (.070, .020)], P['blue'] if i % 2 else P['light'], 4, axis=d.cross(e), cap=2)
    R = Matrix((u, -d, v)).transposed(); m.plate([(.155 * cos(tau * i / 12), .155 * sin(tau * i / 12)) for i in range(12)], .05, P['middle'], R, o + d * .045, side=P['bell'], inset=.92)


def skep(m, P_, p, a, h):
    """The bees weren't asked."""
    P = paint(); part = m.part; m.part = 'helmet'; c = lambda z: p(0, -.03, 0) + Z * z; Q = [(.72, 1.22), (.68, 1.34), (.72, 1.46), (.96, 1.47), (1.18, 1.32), (1.36, 1.06), (1.50, .70), (1.58, .30), (1.60, 0)]
    m.loft([(c(h * z), X * a * r, Y * a * r * .94) for z, r in Q], P['skep'], 14, cap=0, vs=[0, 0, 0, .28, .52, .72, .87, .97, 1])
    for z, r in ((.80, 1.50), (.98, 1.49)): n = 11; m.tube([c(h * z) + V((sin(tau * i / n) * a * r, cos(tau * i / n) * a * r * .94, 0)) for i in range(n)], .026, P['straw'], 3, closed=True, axis=Z)
    f = c(h * 1.10) - Y * a * 1.31; m.ball(f, (.075, .035, .065), P['hole'], 8, 4)
    m.part = 'bees'
    for o, t in ((f + V((.02, -.09, .0)), 0), (c(h * 1.50) + V((.24, -.12, .06)), 40), (c(h * 1.30) + V((-.40, .05, .10)), -70)):
        R = rot(0, 0, t); m.loft([(o + R @ V((0, y, 0)), R @ X * r, Z * -r) for y, r in ((-.065, .02), (-.03, .042), (.0, .048), (.04, .04), (.075, .004))], [P['stripe'], P['bee'], P['stripe'], P['bee']], 6, cap=1)
        for s in (1, -1): m.tube([o + V((0, 0, .035)), o + R @ V((s * .075, .02, .085))], [(.012, .005), (.034, .006)], P['wing'], 4, axis=R @ Y, cap=2)
    m.part = part


def fork(m, _):
    P = paint(); m.part = 'pitchfork'; L = lance_path(); m.tube(L, [.044, .046, .046, .046, .044, .042, .038, .036], P['wood'], 6, cap=2, sub=1, w=LW, axis=X); m.bone = 'noodle_3'; e = V(L[-1]); d = (V(L[-1]) - V(L[-2])).normalized(); u = X; v = d.cross(u).normalized()
    m.tube([e - d * .16, e + d * .03], .058, P['steel'], 7, cap=3); m.tube([e + u * x + d * y for x, y in ((-.21, .13), (-.17, .06), (0, .02), (.17, .06), (.21, .13))], (.028, .024), P['steel'], 5, axis=v)
    for x in (-.21, 0, .21): b = e + u * x + d * (.02 if x == 0 else .12); m.tube([b, b + d * .24 - v * .03, b + d * (.62 if x == 0 else .52)], [.028, .025, .004], P['steel'], 5)
    r = random.Random(2)
    for i in range(5): q = e + u * r.uniform(-.2, .2) + d * r.uniform(.10, .34); m.tube([q, q + V((r.uniform(-.22, .22), r.uniform(-.14, .14), r.uniform(-.24, .10)))], [(.012, .008), (.004, .003)], P['straw'], 3)      # breakfast is still on it


def hat(m):
    """A small straw hat, for the photo."""
    P = paint(); m.part = 'goose hat'; m.bone = 'beak'; c = V((0, -1.76, 1.79)); R = rot(-14); n = 10; f = lambda q: [(c + R @ Z * z, R @ X * r, R @ Y * r) for z, r in q]
    m.loft(f(((-.005, .18), (-.012, .36), (.012, .37), (.035, .205))), P['straw'], n, cap=0); m.loft(f(((.03, .207), (.085, .200))), P['band'], n, cap=0); m.loft(f(((.085, .196), (.19, .17), (.235, .12), (.25, 0))), P['straw'], n, cap=0)
    b = c + R @ V((.17, -.12, .06))
    for i in range(4): q = tau * i / 4; e = R @ V((cos(q), -.3, sin(q))); m.ball(b + e * .045, (.034, .028, .034), P['wing'], 5, 3)
    m.ball(b + R @ V((.01, -.035, 0)), .028, P['bee'], 5, 3)


def egg(m): m.part = 'egg'; m.bone = 'egg'; m.ball((0, .45, 1.02), (.16, .16, .2), paint()['egg'], 10, 6)


def far(m, c):
    """The new things on the lightest version."""
    P = paint(); m.bone = 'rider_head'; m.loft([(c(z), X * r, Y * r) for z, r in ((.33, .36), (.55, .33), (.80, 0))], P['skep'], 4, cap=0); m.bone = 'body'; z = back(.75)[0] + back(.75)[2] + .08; m.loft([((0, y, z), X * .36, Z * -.19) for y in (.56, .94)], P['bale'], 4, cap=3)
    m.bone = 'neck_1'; m.plate([(.26, .16), (-.26, .16), (0, -.28)], .03, P['blue'], rot(0, 0, 16), (.30, -1.00, back(-.84)[0])); m.bone = 'noodle_3'; e = V(lance_path()[-1]); m.plate([(-.22, 0), (.22, 0), (.20, .5), (-.20, .5)], .02, P['steel'], rot(105), e); m.bone = 'beak'; m.loft([((0, -1.76, z), X * r, Y * r) for z, r in ((1.79, .36), (2.0, 0))], P['straw'], 4, cap=0)


geese.FARM, geese.FAR = paint, far
geese.GEAR['corn'] = dict(feet=lambda m, s, t, c, b, O, plain: plain(), lance=fork, egg=egg, saddle=lambda m, W, hy: saddle(m, hy), shirt=lambda: Paint('rash guard', '2f6fd0', .7, art='shirt-corn', wear=0), rein='e5262f', helmet=skep, goose_head=hat, coverts=6)
if __name__ == '__main__':
    t = open(os.path.join(THERE, 'make.py'), encoding='utf8').read(); a = "place = sys.argv[sys.argv.index('--') + 1]"; assert a in t; t = t.replace(a, "place = 'corn'"); light = geese.light
    def fresh(place): [setattr(q, 'm', None) for q in F.values()]; return light(place)      # after a bake the first materials are gone
    geese.light = fresh
    if os.getenv('RAW'):       # shapes only, with colours but without a bake
        S = reset(); base.pictures(); old = os.path.join(base.COAST, base.NAME + '.blend')
        with bpy.data.libraries.load(old) as (x, y): y.objects = [base.NAME]
        arm = y.objects[0]; S.collection.objects.link(arm); o = base.hidden(geese.near('corn')).build(base.NAME + '_LOD0', geese.BONES); print('NEAR', tri_count(o)); f = geese.light('corn').build(base.NAME + '_LOD3', geese.BONES); print('FAR', tri_count(f)); bind(o, arm); bind(f, arm); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK, 'goose-raw.blend'))
    else: space = {'__name__': '__main__', '__file__': os.path.join(HERE, 'make.py')}; exec(compile(t, 'goose make', 'exec'), space)
