"""The things in her ring, each in its own middle, on one shared 1024 picture, no bones -> ../gouda-props.blend
python props.py            builds, bakes and saves (about a minute)
python props.py look       a picture of all of them -> work/props.png"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from base import *
import pack
OUT = os.path.join(ROOT, 'gouda-props.blend')
NAMES = ['Cheese_A', 'Cheese_B', 'Cheese_C', 'DeckChair', 'ParkingMeter', 'Surfer', 'PedalBoat', 'Popcorn', 'Satellite', 'Goldfish', 'Crumbs']


def paints():
    p = {}
    def add(k, *a, **q): p[k] = Paint('GR ' + k, *a, **q); return p[k]
    add('cheese', 'ffc83a', .42, wear=.3, wear_col='fff0a0', grain=.5, ao=.9, image='cheese', image_scale=2.2); add('rind', 'd9861a', .4, wear=.3, wear_col='ffe08a', grain=.6, ao=.7); add('red', 'd8301f', .35, wear=.35, wear_col='ff9a80', ao=.7); add('white', 'f6f1e4', .4, wear=.2, wear_col='c9ccd3', grain=.4, ao=.8); add('navy', '1b3354', .4, wear=.45, wear_col='7f96ad', ao=.6); add('gold', 'ffae1f', .28, .4, wear=.4, wear_col='fff0b0', ao=.7); add('steel', '9fb0bd', .3, .6, wear=.4, ao=.7); add('teal', '10aeb0', .35, wear=.35, wear_col='9ce8e0', ao=.7); add('wood', 'b8743a', .5, wear=.4, wear_col='f0c088', grain=1, ao=.7); add('orange', 'ff7a1a', .38, wear=.3, wear_col='ffc08a', grain=.5, ao=.8)
    add('skin', 'f0a878', .5, wear=0, grain=.6, ao=.7); add('hair', 'ffd257', .5, wear=.2, wear_col='fff0a8', ao=.9); add('eye', 'fffaf0', .15, wear=0, grain=.05, ao=.2); add('dark', '1a1a24', .35, wear=0); add('mouth', '6a1626', .5, wear=0); add('iris', '14a39c', .15, wear=0, ao=0); add('corn', 'fff2c4', .6, wear=.3, wear_col='ffffff', grain=.8, ao=1); add('corn2', 'ffc94a', .55, wear=0, grain=.8, ao=.9); add('water', '7fd6ea', .08, wear=.2, wear_col='e8fbff', grain=.5, ao=.35); add('foam', 'e6fbff', .3, wear=0, ao=.6)
    add('meter', 'fff0d2', .25, wear=0, ao=.2).decal('meter', projector('meter', (0, -.42, .98), X, Z, .92, .66, .6), .3)
    for k in ('popcorn', 'solar', 'board'):      # laid on by the Cloth coordinates
        q = add(k, 'ffffff', {'popcorn': .5, 'solar': .15, 'board': .25}[k], wear=0, grain=.2, ao=.5); t = q.nt.nodes.new('ShaderNodeTexImage'); t.image = q.img(k); a = q.nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Cloth'; q.nt.links.new(a.outputs['Vector'], t.inputs[0]); q.color = t.outputs[0]
    return {k: v.finish() for k, v in p.items()}


def cloth(o, fn):
    a = o.data.attributes.new('Cloth', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.array([(*fn(v.co), 0) for v in o.data.vertices], F).ravel()); return o


def holes(M, name, base, hs, tris, h=.05):
    """Cheese with clean, deep holes that are darker inside."""
    o = solid_(name, base + [('-', ell(c, k), .015) for c, k in hs], tris, M['cheese'], h); o.data.materials.append(M['rind'])
    for f in o.data.polygons: f.material_index = int(any((f.center - V(c)).length < k * 1.06 for c, k in hs))
    return o
def rock(M, seed, r, n=9):
    """A chunk broken out of the moon."""
    q = random.Random(seed); d = lambda: V((q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(-1, 1))).normalized(); R_ = my.rot(q.uniform(0, 90), q.uniform(0, 90), q.uniform(0, 90)); dirs = []; k = min(r); base = [('+', rbox((0, 0, 0), [a * .82 for a in r], .3, my.rot(12, 20, 8)), 0), ('+', ell(d() * k * .5, k * .85), .25), ('+', ell(d() * k * .6, k * .75), .25)]
    while len(dirs) < n:
        v = d()
        if all(v.dot(w) < .62 for w in dirs): dirs.append(v)
    hs = []
    for v in dirs:      # walk outwards until the surface, then put the hole there
        t = .2
        while min(f(np.array(tuple(v * t), F)[:, None]) for _, f, _ in base)[0] < 0: t += .04
        k = q.uniform(.26, .56); hs.append((v * (t + k * .15), k))
    return [holes(M, 'r', base, hs, 850)]
def cheese_a(M): return rock(M, 3, (1.6, 1.2, 1.05))
def cheese_b(M):      # a wedge with its rind
    a, b, c = V((-1.6, 0, 0)), V((1.25, -1.05, 0)), V((1.25, 1.05, 0)); f = lambda P: np.maximum(poly2(P[0], P[1], [(-1.65, 0), (1.3, -1.1), (1.55, 0), (1.3, 1.1)], .06), np.abs(P[2]) - F(.72)); f.box = (np.array((-1.9, -1.4, -.9)), np.array((1.9, 1.4, .9)))
    hs = [(p, k) for p, k in (((-.2, -.62, .1), .34), ((.75, -.9, -.3), .3), ((.6, 0, .74), .4), ((-.55, .15, .74), .24), ((.0, .55, -.2), .34), ((.8, .9, .35), .28), ((.3, -.2, -.74), .4), ((-1.0, -.25, -.4), .2))]
    o = holes(M, 'w', [('+', f, 0)], hs, 700); m = Mesh(); n = 7; pts = [((-1.0 + 2.0 * i / n)) for i in range(n + 1)]
    rows = [(V((1.42 + .16 * (1 - y * y), y * 1.1, 0)), V((.13, 0, 0)), V((0, 0, .78))) for y in pts]; m.loft(rows, M['red'], 6, k=.5); return [o, m.build('b')]
def cheese_c(M): return rock(M, 11, (1.15, 1.25, 1.5), 11)
def deckchair(M):
    m = Mesh(); w = .72
    for s in (-1, 1): m.box((s * w, .1, .05), (.07, 1.55, .09), M['wood'], .03, R=(radians(38), 0, 0)); m.box((s * (w + .13), .1, -.15), (.06, 1.25, .08), M['wood'], .03, R=(radians(-42), 0, 0)); m.box((s * (w + .13), -.35, .42), (.12, .62, .05), M['wood'], .03); m.bolt((s * (w + .2), .1, -.02), (s, 0, 0), .09, M['gold'])
    for y, z in ((-1.1, -.88), (1.3, 1.0)): m.tube([(-w - .1, y, z), (w + .1, y, z)], .08, M['navy'], 6)
    m.tube([(-w - .15, 1.0, -.98), (w + .15, 1.0, -.98)], .07, M['wood'], 6); c = curve([(-1.1, -.80), (-.62, -.74), (-.1, -.42), (.45, .15), (.95, .68), (1.27, 1.08)], 2)      # y, z of the cloth, hanging through
    n = 5
    for i in range(n):
        x0, x1 = -.62 + 1.24 * i / n, -.62 + 1.24 * (i + 1) / n; m.loft([(V(((x0 + x1) / 2, y, z)), V(((x1 - x0) / 2 * 1.42, 0, 0)), V((0, -.5, .6)).normalized() * .055) for y, z in c], M['red' if i % 2 == 0 else 'white'], 4, k=1)
    m.box((0, .98, .92), (.5, .1, .2), M['teal'], .09, R=(radians(45), 0, 0)); return [m.build('d')]
def meter(M):
    m = Mesh(); m.lathe((0, 0, -1.75), Z, [(0, .42), (.10, .42), (.18, .22), (.26, .12)], M['navy'], 10); m.lathe((0, 0, -1.5), Z, [(0, .10), (1.75, .10)], M['steel'], 8, cap=False); m.lathe((0, 0, .1), Z, [(0, .16), (.1, .30), (.2, .30), (.26, .22)], M['gold'], 10); f = lambda P: np.maximum(np.minimum(rect2(P[0], P[2], 0, .85, .60, .55, .16), np.sqrt((P[0]) ** 2 + (P[2] - F(1.2)) ** 2) - F(.60)), np.abs(P[1]) - F(.36)); f.box = (np.array((-.8, -.5, .1)), np.array((.8, .5, 1.95)))
    b = solid_('h', [('+', f, 0)], 300, M['orange'], .045); m.box((0, -.36, .98), (.5, .05, .36), M['navy'], .03); m.box((0, -.40, .98), (.45, .04, .32), M['meter'], .02); m.box((0, -.38, .47), (.16, .05, .06), M['steel'], .02); m.lathe((.6, 0, .8), X, [(0, .13), (.12, .13), (.12, .06), (.22, .06)], M['steel'], 8); m.box((.86, 0, .72), (.06, .07, .24), M['gold'], .03); m.tube(curve([(-.18, -.3, 1.72), (-.3, -.36, 1.95), (0, -.1, 2.02), (.28, .1, 1.9)], 2), (.045, .045), M['red'], 5)      # a ticket ribbon flying off
    m.box((.30, .08, 1.93), (.24, .02, .15), M['white'], .015, R=(.3, .5, .2)); return [b, m.build('m')]
def surfer(M):
    S = solid_('s', [('+', ell((0, 0, .1), (.44, .32, .52)), 0), ('+', ell((0, -.03, .98), (.40, .38, .42)), .1)] + [('+', chain([(s * .34, 0, .40), (s * .82, -.05, .82), (s * 1.12, -.12, 1.30)], [.15, .12, .13], .05), .08) for s in (-1, 1)] + [('+', chain([(s * .22, 0, -.30), (s * .55, -.12, -.72), (s * .78, .10, -1.18)], [.21, .16, .13], .05), .08) for s in (-1, 1)] + [('+', ell((s * .84, -.08, -1.28), (.14, .28, .10)), .06) for s in (-1, 1)] + [('+', ell((0, -.44, .94), (.10, .12, .09)), .03), ('-', ell((0, -.42, .74), (.12, .16, .13)), .02)], 400, M['skin'], .045)
    T = solid_('t', [('+', ell((0, 0, -.12), (.47, .35, .34)), 0)] + [('+', chain([(s * .22, 0, -.26), (s * .46, -.09, -.60)], [.27, .26], .05), .1) for s in (-1, 1)], 110, M['teal'], .05); m = Mesh(); m.ball((0, -.30, .74), (.10, .08, .11), M['mouth'], 6, 4)
    for s in (-1, 1): m.ball((s * .155, -.33, 1.09), (.135, .10, .16), M['eye'], 7, 4); m.ball((s * .15, -.41, 1.08), (.085, .04, .10), M['iris'], 6, 3); m.ball((s * .15, -.44, 1.08), (.045, .025, .055), M['dark'], 5, 2)
    r = random.Random(5)
    for i in range(7): a = tau * i / 7; q = V((cos(a) * .3, sin(a) * .26 + .05, 1.22)); m.tube([q, q + V((cos(a) * .15, sin(a) * .15, .16)), q + V((cos(a) * .22 + r.uniform(-.1, .1), sin(a) * .2, .34))], [.17, .13, .02], M['hair'], 4)
    m.ball((0, .06, 1.22), (.42, .39, .26), M['hair'], 8, 3); B = Mesh(); rows = [(V((1.18, .30, t * 1.55)), V((.36 * max(.03, (1 - abs(t) ** 2.6)) ** .6, .10, 0)), V((-.012, .05, 0))) for t in (-1, -.85, -.45, .45, .85, 1)]; B.loft(rows, M['board'], 6); bo = cloth(B.build('bo'), lambda c: ((c.x - 1.18) / .74 + .5, (c.z + 1.55) / 3.1)); bo.data.transform(T4(V((1.18, .3, 0))) @ rot4(0, 22, 0) @ T4(-V((1.18, .3, 0)))); m.tube(curve([(.80, .05, -1.05), (1.15, .5, -1.5), (.95, .42, -1.2)], 2), .03, M['navy'], 4); return [S, T, m.build('m'), bo]
def rot4(x, y, z): return my.rot(x, y, z).to_4x4()
def boat(M):
    f = []; m = Mesh()
    for s in (-1, 1): m.loft([(V((s * .62, y, z)), V((w, 0, 0)), V((0, 0, h))) for y, z, w, h in ((-1.62, .02, .10, .10), (-1.4, -.18, .30, .26), (-.8, -.26, .36, .32), (.6, -.26, .36, .32), (1.3, -.20, .30, .28), (1.5, -.12, .16, .18))], M['teal'], 8, k=.8)
    m.box((0, .05, .08), (.92, 1.1, .07), M['white'], .04)
    for s in (-1, 1): m.box((s * .42, .45, .30), (.33, .32, .14), M['orange'], .08); m.box((s * .42, .80, .68), (.33, .10, .38), M['orange'], .08, R=(-.22, 0, 0)); m.lathe((s * .42 - .2, -.62, .30), X, [(0, .03), (.4, .03)], M['steel'], 5); m.box((s * .42, -.62, .30), (.26, .12, .03), M['navy'], .02, R=(.7, 0, 0))
    n = curve([(0, -1.05, .05), (0, -1.2, .55), (0, -.98, .95), (0, -1.10, 1.32)], 2); m.tube(n, [.24, .23, .21, .18, .17, .18, .2], M['white'], 7); m.ball((0, -1.18, 1.45), (.27, .31, .27), M['white'], 8, 5); m.loft([(V((0, -1.42, 1.42)), V((.13, 0, 0)), V((0, 0, .09))), (V((0, -1.68, 1.36)), V((.12, 0, 0)), V((0, 0, .05))), (V((0, -1.82, 1.33)), V((.05, 0, 0)), V((0, 0, .03)))], M['orange'], 6)
    for s in (-1, 1): m.ball((s * .15, -1.36, 1.55), (.09, .07, .11), M['eye'], 6, 4); m.ball((s * .155, -1.425, 1.55), (.045, .03, .06), M['dark'], 5, 3)
    m.lathe((0, 1.42, .02), X, [(-.5, .06), (.5, .06)], M['steel'], 5); [m.box((0, 1.42 + cos(a) * .22, .02 + sin(a) * .22), (.42, .17, .035), M['red'], .02, R=(a, 0, 0)) for a in (0, tau / 4)]; m.lathe((0, -.35, .12), Z, [(0, .05), (.45, .05)], M['steel'], 5); m.lathe((0, -.35, .57), V((0, .5, 1)), [(0, .2), (.05, .2)], M['navy'], 9); return [m.build('b')]
def popcorn(M):
    B = Mesh(); n = 14; B.loft([(V((0, 0, z)), V((r, 0, 0)), V((0, r, 0))) for z, r in ((-1.3, .62), (.35, 1.0))], M['popcorn'], n, cap=False); b = B.build('b'); a = b.data.attributes.new('Cloth', 'FLOAT_VECTOR', 'CORNER'); uv = []
    for f in b.data.polygons:
        an = [(math.atan2(b.data.vertices[v].co.y, b.data.vertices[v].co.x) / tau) % 1 for v in f.vertices]; an = [q + 1 if max(an) - q > .5 else q for q in an]; uv += [(q, (b.data.vertices[v].co.z + 1.3) / 1.65, 0) for q, v in zip(an, f.vertices)]
    a.data.foreach_set('vector', np.array(uv, F).ravel()); m = Mesh(); m.lathe((0, 0, -1.32), Z, [(0, .6), (.06, .64)], M['gold'], n); m.lathe((0, 0, .30), Z, [(0, .98), (.02, 1.06), (.12, 1.06), (.14, .96), (.02, .9)], M['gold'], n, cap=False); r = random.Random(8); C_ = [(0, 0, .55, .55)]
    for i in range(10): t = tau * i / 7 if i < 7 else tau * i / 3 + .3; k = .68 if i < 7 else .30; C_.append((cos(t) * k, sin(t) * k, .52 if i < 7 else .95, r.uniform(.30, .38)))
    C_ += [(.85, -.45, 1.15, .24), (-.75, .3, 1.35, .22), (.15, .2, 1.72, .22), (-1.05, -.5, .75, .2)]
    for i, (x, y, z, k) in enumerate(C_):
        c = V((x, y, z)); m.ball(c, (k, k, k * .85), M['corn'], 6, 3, R=(r.random() * 3, r.random() * 3, 0))
        if i: d = V((r.uniform(-1, 1), -.6, r.uniform(0, 1))).normalized(); m.ball(c + d * k * .6, k * .62, M['corn2' if i % 3 == 0 else 'corn'], 5, 3)
    return [b, m.build('m')]
def satellite(M):
    m = Mesh(); m.box((0, 0, 0), (.42, .42, .55), M['white'], .08); m.box((0, 0, .2), (.45, .45, .09), M['gold'], .03); m.box((0, 0, -.28), (.45, .45, .07), M['orange'], .03); P = Mesh()
    for s in (-1, 1): m.tube([(s * .4, 0, 0), (s * .62, 0, 0)], .07, M['steel'], 6); P.box((s * 1.15, 0, 0), (.55, .05, .46), M['solar'], .02)
    p = cloth(P.build('p'), lambda c: ((abs(c.x) - .6) / 1.1, (c.z + .46) / .92)); [m.box((s * 1.15, .0, z), (.58, .07, .035), M['steel'], .02) for s in (-1, 1) for z in (-.48, .48)]
    d = V((.1, -1, .55)).normalized(); c = V((0, -.42, .35)); m.tube([c, c + d * .35], .06, M['steel'], 6); m.lathe(c + d * .3, d, [(0, .08), (.08, .34), (.24, .55), (.28, .55), (.13, .33), (.06, .05)], M['white'], 14, cap=False); m.tube([c + d * .35, c + d * .75], .03, M['steel'], 5); m.ball(c + d * .78, .085, M['red'], 7, 4)
    for x, y in ((-.25, .2), (.25, .25)): m.tube([(x, y, .5), (x * 2, y * 2, 1.15)], .025, M['steel'], 5); m.ball((x * 2, y * 2, 1.17), .08, M['orange'], 6, 4)
    m.box((.12, -.44, -.05), (.20, .02, .05), M['red'], .015, R=(0, .7, 0)); m.box((.12, -.45, -.05), (.20, .02, .05), M['red'], .015, R=(0, -.7, 0)); m.lathe((0, 0, -.55), -Z, [(0, .16), (.2, .28)], M['navy'], 9); return [p, m.build('s')]
def goldfish(M):
    m = Mesh(); m.lathe((0, 0, -.35), Z, [(-.98, .40), (-.80, .80), (-.35, 1.14), (.10, 1.18), (.50, 1.0), (.68, .86), (.84, .92), (.70, .78)], M['water'], 14, cap=False); m.lathe((0, 0, -1.33), Z, [(0, .42), (.03, .42)], M['navy'], 9); m.lathe((0, 0, .30), Z, [(0, .80), (.12, .5), (.12, 0)], M['foam'], 9, cap=False); m.tube([(cos(a) * .95, sin(a) * .95, .46) for a in np.linspace(0, tau, 13)[:-1]], .07, M['gold'], 4, closed=True)
    f = solid_('f', [('+', ell((0, 0, .92), (.42, .50, .55)), 0), ('+', ell((0, .1, .5), (.30, .34, .4)), .12), ('-', ell((0, -.52, .80), (.16, .16, .13)), .02)], 210, M['orange'], .05)
    for s in (-1, 1): m.ball((s * .27, -.34, 1.10), (.20, .17, .22), M['eye'], 7, 5); m.ball((s * .285, -.48, 1.10), (.11, .06, .125), M['iris'], 6, 3); m.ball((s * .285, -.53, 1.10), (.055, .03, .07), M['dark'], 5, 3); m.loft([(V((s * .38, .02, .85)), V((0, .12, .03)), V((.03, 0, .12))), (V((s * .72, .08, 1.0)), V((0, .2, 0)), V((.02, 0, .05))), (V((s * .92, .14, .92)), V((0, .24, 0)), V((.01, 0, .02)))], M['gold'], 5)
    m.ball((0, -.44, .79), (.12, .06, .10), M['mouth'], 5, 3); m.loft([(V((0, .15, 1.38)), V((.06, 0, 0)), V((0, .28, 0))), (V((0, .28, 1.68)), V((.03, 0, 0)), V((0, .22, 0))), (V((0, .42, 1.82)), V((.01, 0, 0)), V((0, .08, 0)))], M['gold'], 6); pass
    for x, y, z, r in ((.62, -.7, .75, .12), (-.8, -.4, .95, .09), (.35, -.8, 1.35, .07)): m.ball((x, y, z), r, M['water'], 5, 3)
    return [f, m.build('g')]
def crumbs(M):
    """One stretch of loose crumbs, 5 m long, flat like a ring. Twenty of them make a whole ring of dust and cheese."""
    m = Mesh(); r = random.Random(12)
    for i in range(46): k = r.choice((.07, .09, .12, .16, .24)); m.ball((r.uniform(-2.5, 2.5), r.gauss(0, .42), r.gauss(0, .12)), (k, k * r.uniform(.7, 1), k * r.uniform(.7, 1)), M[r.choice(('cheese', 'cheese', 'rind', 'corn'))], 5, 3, R=(r.random() * 3, r.random() * 3, 0))
    return [m.build('c')]


def finish(name, obs):
    for o in obs:
        if 'Cloth' not in o.data.attributes: o.data.attributes.new('Cloth', 'FLOAT_VECTOR', 'CORNER')
        elif o.data.attributes['Cloth'].domain == 'POINT':
            c = [tuple(o.data.attributes['Cloth'].data[l.vertex_index].vector) for l in o.data.loops]; o.data.attributes.remove(o.data.attributes['Cloth']); a = o.data.attributes.new('Cloth', 'FLOAT_VECTOR', 'CORNER'); a.data.foreach_set('vector', np.array(c, F).ravel())
    o = join('Gouda_Ring_' + name, obs); c = coords(o); mid = (c.min(0) + c.max(0)) / 2; return o, mid


if ARGS[:1] != ['look']:
    t0 = time.time(); reset(); M = paints(); S = bpy.context.scene; obs = []
    for n, f in zip(NAMES, (cheese_a, cheese_b, cheese_c, deckchair, meter, surfer, boat, popcorn, satellite, goldfish, crumbs)): o, mid = finish(n, f(M)); o['mid'] = [float(x) for x in mid]; obs.append(o)
    for o in S.objects: o.select_set(o in obs)
    for o in obs:
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name='UV')
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=radians(72), island_margin=0, area_weight=.4, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    for o in obs:
        k = {'Gouda_Ring_Crumbs': .45, 'Gouda_Ring_Surfer': 1.35, 'Gouda_Ring_ParkingMeter': 1.25, 'Gouda_Ring_Goldfish': 1.2}.get(o.name, 1.); uv = o.data.uv_layers[0].data; a = np.empty(len(uv) * 2, F); uv.foreach_get('uv', a); uv.foreach_set('uv', a * k)
    pack.pack(obs); m = bpy.data.materials.new('gouda-props'); m.use_nodes = True; m.use_backface_culling = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; T = {}
    for tag, node, px, smp in (('color', 'BAKE_COLOR', 1024, 14), ('orm', 'BAKE_ORM', 1024, 6)):
        cpu(S, smp); im = bpy.data.images.new('gouda-props-' + tag, px, px, alpha=False); im.generated_color = (.2, .2, .2, 1)
        if tag != 'color': im.colorspace_settings.name = 'Non-Color'
        for q in {q for o in obs for q in o.data.materials}: n = q.node_tree; t = n.nodes.get('TARGET') or n.nodes.new('ShaderNodeTexImage'); t.name = 'TARGET'; t.image = im; n.nodes.active = t; out = next(k for k in n.nodes if k.type == 'OUTPUT_MATERIAL'); n.links.new(n.nodes[node].outputs[0], out.inputs[0])
        bpy.ops.object.bake(type='EMIT', margin=6, use_clear=False); im.filepath_raw = os.path.join(WORK, im.name + '.png'); im.file_format = 'PNG'; im.save(); im.pack(); t = T[tag] = nt.nodes.new('ShaderNodeTexImage'); t.image = im; t.location = (-700, 300 if tag == 'color' else -50)
    sp = nt.nodes.new('ShaderNodeSeparateColor'); sp.location = (-400, -50); L = nt.links.new; L(T['color'].outputs[0], p.inputs['Base Color']); L(T['orm'].outputs[0], sp.inputs[0]); L(sp.outputs[1], p.inputs['Roughness']); L(sp.outputs[2], p.inputs['Metallic'])
    for i, o in enumerate(obs):
        o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); o.data.attributes.remove(o.data.attributes['Cloth']); o.data.transform(T4(-V(o['mid']))); del o['mid']; bpy.context.view_layer.update(); print('PROP', o.name, tri_count(o), 'tris', [round(x, 2) for x in o.dimensions]); o.location = ((i % 6) * 4.2 - 10.5, (i // 6) * 4.5, 0)
    for o in obs:      # nobody over 900
        if tri_count(o) > 900: q = o.modifiers.new('d', 'DECIMATE'); q.ratio = 895 / tri_count(o); q.use_collapse_triangulate = True; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d'); print('SLIM', o.name, tri_count(o))
    for o in list(bpy.data.objects):
        if o not in obs: bpy.data.objects.remove(o)
    bpy.data.orphans_purge(do_recursive=True); S.name = 'gouda-props'; save(OUT, compress=True); print('T', round(time.time() - t0, 1))
bpy.ops.wm.open_mainfile(filepath=OUT)
for i, n in enumerate(NAMES): bpy.data.objects['Gouda_Ring_' + n].location = ((i % 4) * 4.2 - 6.3, 0, 8.6 - 4 * (i // 4))
quick(WORK + '/props.png', (3, -34, 7), (0, 0, 4.6), 62, (1400, 1050), 24, floor='9aa0ad', bg=(.25, .33, .5), world=1.2)
