"""Rattles, the shopping cart. Forward is -Y, origin on the ground between the axles. The seat, wheel, dash and belts are the buggy's own."""
from base import *
AY, WX, WR, WW = 1.38, .98, .46, .15; C = V((0, .10, .62)); LEAN = 14
B0, B1 = dict(z=1.02, x=.70, y0=-1.25, y1=1.22), dict(z=1.98, x=1.06, y0=-2.02, y1=1.62)      # basket at the floor and at the rim


def lerp(a, b, t): return a + (b - a) * t
def corner(t, sx, sy): x = lerp(B0['x'], B1['x'], t); z = lerp(B0['z'], B1['z'] + (.0 if sy < 0 else .14), t); return V((sx * x * (1 if sy > 0 else .93), lerp(B0['y0'], B1['y0'], t) if sy < 0 else lerp(B0['y1'], B1['y1'], t), z))
def basket(m, fine=1):
    W = M('chrome')
    for t, r in ((0, .038), (.28, .02), (.55, .02), (.80, .02), (1, .055)):
        c = [corner(t, -1, -1), corner(t, 1, -1), corner(t, 1, 1), corner(t, -1, 1)]; q = []
        for i in range(4):
            a, b, d = c[i - 1], c[i], c[(i + 1) % 4]; u, w = (a - b).normalized() * .16, (d - b).normalized() * .16; q += [b + u, b + (u + w) * .18, b + w]
        m.tube(q, r, W, 8 if t in (0, 1) else 5, closed=True)
    for s in (1, -1):
        for i in range(13): k = (i + .5) / 13; m.tube([corner(0, s, -1).lerp(corner(0, s, 1), k), corner(1, s, -1).lerp(corner(1, s, 1), k)], .017, W, 5)
    for sy, n in ((-1, 8), (1, 8)):
        for i in range(n): k = (i + .5) / n; m.tube([corner(0, -1, sy).lerp(corner(0, 1, sy), k), corner(1, -1, sy).lerp(corner(1, 1, sy), k)], .017, W, 5)
    for i in range(9): k = (i + .5) / 9; m.tube([corner(0, -1, -1).lerp(corner(0, 1, -1), k), corner(0, -1, 1).lerp(corner(0, 1, 1), k)], .018, W, 5)


def wheel(kind='plain'):
    """Hub in the origin, axle along X. The whole find when it lies on its stand."""
    m = kit.Mesh(); tm = M('tyre'); m.lathe((0, 0, 0), X, [(-WW, WR * .80), (-WW, WR * .92), (-WW * .7, WR), (WW * .7, WR), (WW, WR * .92), (WW, WR * .80)], tm, 32, cap=False); rim = M('rust' if kind == 'squeak' else 'red')
    for s in (1, -1): m.lathe((0, 0, 0), X, [(s * WW * .98, WR * .80), (s * WW * .75, WR * .74), (s * WW * .75, WR * .62)], M('chrome'), 32, cap=False)
    m.lathe((0, 0, 0), X, [(-WW * .8, WR * .64), (WW * .8, WR * .64), (WW * .8, WR * .78), (-WW * .8, WR * .78)], rim, 32, closed=True); m.lathe((0, 0, 0), X, [(-WW * 1.05, .10), (WW * 1.05, .10)], M('chrome'), 14)
    for i in range(5): a = tau * i / 5; d = V((0, cos(a), sin(a))); m.tube([d * .08, d * WR * .66], (.06, .035), rim, 8, axis=X)
    return m


def cart():
    f = Find('Cart'); m = kit.Mesh(); Q = M('chrome')
    for s in (1, -1):      # frame under the basket, like a real one: two long rails that rise to the handle
        m.tube(curve([(s * .80, -1.38, .92), (s * .84, -.2, .70), (s * .86, 1.0, .74), (s * .90, 1.62, 1.25), (s * .96, 1.98, 2.02)], 4), .062, Q, 10); m.tube([(s * .80, -1.36, .93), (s * .80, -1.30, 1.04)], .05, Q, 8); m.tube([(s * .84, .7, .72), (s * .72, .75, 1.03)], .045, Q, 8)
    for y, z in ((-1.2, .88), (-.1, .70), (.95, .735)): m.tube([(-.84, y, z), (.84, y, z)], .04, Q, 8)
    basket(m); m.tube([(-1.08, 1.98, 2.04), (1.08, 1.98, 2.04)], .05, Q, 9); m.lathe((-.86, 1.98, 2.04), X, [(0, .095), (1.72, .095)], M('red'), 18); m.box((0, 2.0, 2.17), (.34, .05, .11), M('yellow'), .03); m.box((.72, 2.02, 2.14), (.13, .10, .11), M('navy'), .03); m.lathe((.72, 2.10, 2.16), Y, [(0, .075), (.03, .075)], M('gold'), 14)
    f.add('Body', m)
    # engine: two fire extinguishers on the lower rack
    m = kit.Mesh()
    for s in (1, -1): p = V((s * .34, .80, .98)); m.lathe(p, Y, [(-.55, .10), (-.50, .20), (-.40, .24), (.42, .24), (.55, .18), (.62, .09), (.72, .08), (1.02, .15), (1.04, .12), (.8, .05)], M('red'), 20, cap=False); m.lathe(p, Y, [(-.12, .245), (.16, .245)], M('cream'), 20); [m.lathe(p + Y * y, Y, [(-.03, .255), (.03, .255)], M('navy'), 20) for y in (-.32, .32)]; m.tube([p + V((0, .56, .10)), p + V((0, .5, .26)), p + V((-s * .34, .3, .24))], .025, M('ink'), 7)
    f.add('Engine', m, (0, .8, .98), 'Body')
    m = kit.Mesh()      # face: two torches taped to the front, and a bent wire that looks like a grin
    for s in (1, -1): p = V((s * .62, -2.02, 1.72)); m.lathe(p, -Y, [(-.30, .10), (.05, .11), (.16, .21), (.30, .22), (.30, .18), (.26, .17)], M('yellow'), 20, cap=False); m.lathe(p, -Y, [(.24, .185), (.27, .15), (.28, 0)], M('gloww'), 18); [m.lathe(p + Y * y, Y, [(-.035, .125), (.035, .125)], M('steel'), 14) for y in (.05, .18)]
    m.tube(curve([(-.55, -1.93, 1.40), (-.30, -1.92, 1.27), (0, -1.92, 1.23), (.30, -1.92, 1.27), (.55, -1.93, 1.44)], 4), .035, M('ink'), 8); f.add('Face', m, (0, -1.9, 1.6), 'Body')
    m = kit.Mesh()      # shopping at the front
    m.tube(curve([(-.50, -1.45, 1.10), (-.56, -1.60, 1.7), (-.62, -1.72, 2.35)], 4), [.07, .09, .10, .105, .105, .10, .095, .085, .05], M('straw'), 10); m.box((.42, -1.42, 1.62), (.17, .17, .32), M('white'), .02, rz(12)); m.sheet([[V((.42, -1.42, 0)) + rz(12) @ V((x, y, z)) for x in (-.17, .17)] for y, z in ((-.17, 1.94), (0, 2.10), (.17, 1.94))], M('teal'), .02)
    m.ball((-.05, -1.45, 1.42), (.30, .27, .27), M('green'), 18, 11); m.tube([(.12, -1.62, 1.3), (.18, -1.74, 1.95), (.2, -1.80, 2.2)], [.04, .04, .07], M('white'), 8); [m.sheet([[(.2 + x, -1.80 + y, z) for x in (-.035, .035)] for y, z in ((0, 2.15), (d * .6, 2.42), (d, 2.55))], M('green'), .012) for d in (-.22, -.04, .16)]; f.add('Shopping', m, (0, -1.45, 1.1), 'Body')
    with bpy.data.libraries.load(os.path.join(ART, 'hero-buggy', 'buggy.blend')) as (a, b): b.objects = ['Flight deck']
    o = b.objects[0]; bpy.context.scene.collection.objects.link(o); me = o.data; ks = [q.name[:2] for q in me.materials]; MAP = {'03': 'navy', '13': 'red', '12': 'yellow', '05': 'navy', '07': 'ink', '14': 'teal', '04': 'steel', '10': 'yellow', '20': 'cream', '21': 'cream', '06': 'chrome', '08': 'yellow'}; idx = [p.material_index for p in me.polygons]; me.materials.clear(); nm = sorted(set(MAP.values())); [me.materials.append(M(k)) for k in nm]; me.polygons.foreach_set('material_index', [nm.index(MAP[ks[i]]) for i in idx]); me.transform(Matrix.Translation(C) @ o.matrix_world); o.matrix_world = Matrix.Identity(4); f.add('Cockpit', o)
    for n, sx, sy in (('FL', -1, -1), ('FR', 1, -1), ('RL', -1, 1), ('RR', 1, 1)):
        p = V((sx * WX, sy * AY, WR)); m = kit.Mesh(); m.lathe((p.x - sx * .12, p.y, .84), Z, [(0, .10), (.10, .10)], Q, 14); [m.box((p.x + x, p.y, .62), (.02, .09, .22), Q, .015) for x in (-.20, .20)]; m.box((p.x, p.y, .85), (.22, .11, .03), Q, .02); m.tube([(p.x - sx * .12, p.y, .90), (sx * .80, p.y * .93, .92)], .05, Q, 8); f.add('Fork_' + n, m, (p.x, p.y, .85), 'Body'); m = wheel('squeak' if n == 'FL' else 'plain'); o = m.build('w'); o.data.transform(Matrix.Translation(p)); f.add('Wheel_' + n, o, p, 'Fork_' + n)
    return f
def bricks():
    """Stands under a corner without a wheel."""
    m = kit.Mesh(); r = random.Random(1)
    for i in range(3): [m.box((x if i % 2 else 0, 0 if i % 2 else x, .09 + .175 * i), ((.12, .24, .085) if i % 2 else (.24, .12, .085)), M('brick'), .02, rz(r.uniform(-6, 6))) for x in (-.13, .13)]
    return m
