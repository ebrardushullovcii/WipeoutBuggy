"""Rattles, the shopping cart. Forward is -Y, origin on the ground between the axles. The seat, wheel, dash and belts are the buggy's own."""
from base import *
AY, WX, WR, WW = 1.38, .98, .46, .15; C = V((0, .10, .62)); LEAN = 14
B0, B1 = dict(z=1.02, x=.70, y0=-1.25, y1=1.22), dict(z=1.98, x=1.21, y0=-2.02, y1=1.62)      # basket at the floor and at the rim


def lerp(a, b, t): return a + (b - a) * t
def corner(t, sx, sy): x = lerp(B0['x'], B1['x'], t); z = lerp(B0['z'], B1['z'] + (.0 if sy < 0 else .14), t); return V((sx * x * (1 if sy > 0 else .93), lerp(B0['y0'], B1['y0'], t) if sy < 0 else lerp(B0['y1'], B1['y1'], t), z))
def dent(p):
    """It has met a few lamp posts. Pushes the basket in at one front corner, out at one side, and lets the rim sag."""
    p = V(p); g = lambda c, s: exp(-sum(((p[i] - c[i]) / s[i]) ** 2 for i in range(3)))
    a, b, c = g((-1.0, -1.75, 1.80), (.55, .60, .50)), g((1.05, -.2, 1.5), (.5, .55, .40)), g((-.95, 1.1, 1.9), (.4, .45, .5)); return p + V((.34, .30, -.20)) * a + V((.13, 0, -.05)) * b + V((-.10, .05, -.14)) * c + V((0, 0, .022 * sin(p.y * 5.1 + p.x * 3)))
def wire(m, a, b, r, mat, n=5, k=5, cut=1): a, b = V(a), V(b); m.tube([dent(a.lerp(b, cut * i / k)) for i in range(k + 1)], r, mat, n)
def basket(m):
    W = M('chrome')
    for t, r in ((0, .040), (.27, .021), (.52, .021), (.77, .021), (1, .056)):
        c = [corner(t, -1, -1), corner(t, 1, -1), corner(t, 1, 1), corner(t, -1, 1)]; q = []
        for i in range(4):
            a, b, d = c[i - 1], c[i], c[(i + 1) % 4]; u, w = (a - b).normalized() * .16, (d - b).normalized() * .16; q += [b + u, b + (u + w) * .18, b + w] + [(b + w).lerp(d - w, j / 7) for j in range(1, 7)]
        m.tube([dent(p) for p in q], r, W, 9 if t in (0, 1) else 5, closed=True)
    for s in (1, -1):
        for i in range(13): k = (i + .5) / 13; wire(m, corner(0, s, -1).lerp(corner(0, s, 1), k), corner(1, s, -1).lerp(corner(1, s, 1), k), .017, M('rust') if (s, i) in ((-1, 3), (1, 8)) else W, cut=.62 if (s, i) == (1, 4) else 1)
    for sy in (-1, 1):
        for i in range(8): k = (i + .5) / 8; wire(m, corner(0, -1, sy).lerp(corner(0, 1, sy), k), corner(1, -1, sy).lerp(corner(1, 1, sy), k), .017, M('rust') if (sy, i) == (-1, 1) else W, cut=.55 if (sy, i) == (-1, 2) else 1)
    for i in range(9): k = (i + .5) / 9; wire(m, corner(0, -1, -1).lerp(corner(0, 1, -1), k), corner(0, -1, 1).lerp(corner(0, 1, 1), k), .018, W, k=2)
    m.tube([dent(corner(1, -1, -1).lerp(corner(1, 1, -1), .30) + V((0, -.02, 0))), dent(corner(1, -1, -1).lerp(corner(1, 1, -1), .40) + V((0, -.02, 0)))], .068, M('grey'), 8)      # taped
    m.tube([dent(corner(.98, 1, -1).lerp(corner(.98, 1, 1), .52)), dent(corner(.98, 1, -1).lerp(corner(.98, 1, 1), .58))], .070, M('grey'), 8)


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
        m.tube(curve([(s * .80, -1.38, .92), (s * .84, -.2, .70), (s * .86, 1.0, .74), (s * .90, 1.62, 1.25), (s * 1.10, 1.98, 2.02)], 4), .062, Q, 10); m.tube([(s * .80, -1.36, .93), (s * .80, -1.30, 1.04)], .05, Q, 8); m.tube([(s * .84, .7, .72), (s * .72, .75, 1.03)], .045, Q, 8)
    for y, z in ((-1.2, .88), (-.1, .70), (.62, .715)): m.tube([(-.84, y, z), (.84, y, z)], .04, Q, 8)
    basket(m); m.tube([(-1.20, 1.98, 2.04), (1.20, 1.98, 2.04)], .05, Q, 9); m.lathe((-.86, 1.98, 2.04), X, [(0, .095), (1.72, .095)], M('red'), 18); m.box((.72, 2.02, 2.14), (.13, .10, .11), M('navy'), .03); m.lathe((.72, 2.10, 2.16), Y, [(0, .075), (.03, .075)], M('gold'), 14)
    for i in range(3): m.tube([(.72 + .02 * i, 2.09, 2.09 - .05 * i), (.73 + .02 * i, 2.10, 2.04 - .05 * i)], .014, M('steel'), 6)      # the chain that never comes off
    f.add('Body', m); m = kit.Mesh(); m.box((0, 2.05, 2.17), (.46, .04, .13), label('market', 'yellow', (0, 2.10, 2.17), -X, Z, .90, .25), .03); f.add('Handle', m); m = kit.Mesh(); m.sheet([[dent((.945 + .53 * z + .04 * sin(5 * y), .42 + y, 1.38 + z)) for y in np.linspace(0, .56, 7)] for z in (.36, .18, 0)], label('flyer', 'cream', (1.12, .70, 1.56), -Y, Z, .60, .42, .6), .012); f.add('Flyer', m)
    # engine: two fire extinguishers on the lower rack
    m = kit.Mesh()
    for s in (1, -1): p = V((s * .45, 1.32, .84)); m.lathe(p, Y, [(-.55, .10), (-.50, .20), (-.40, .24), (.42, .24), (.55, .18), (.62, .09), (.72, .08), (1.02, .15), (1.04, .12), (.8, .05)], M('red'), 20, cap=False); m.lathe(p, Y, [(-.12, .245), (.16, .245)], M('cream'), 20); [m.lathe(p + Y * y, Y, [(-.03, .255), (.03, .255)], M('navy'), 20) for y in (-.32, .32)]; m.tube([p + V((0, .56, .10)), p + V((0, .5, .26)), p + V((-s * .46, .3, .24))], .025, M('ink'), 7)
    f.add('Engine', m, (0, 1.32, .84), 'Body')
    m = kit.Mesh()      # face: two torches taped to the front, and a bent wire that looks like a grin
    for s in (1, -1): p = V((s * .62, -2.02, 1.72)); m.lathe(p, -Y, [(-.30, .10), (.05, .11), (.16, .21), (.30, .22), (.30, .18), (.26, .17)], M('yellow'), 20, cap=False); m.lathe(p, -Y, [(.24, .185), (.27, .15), (.28, 0)], M('gloww'), 18); [m.lathe(p + Y * y, Y, [(-.035, .125), (.035, .125)], M('steel'), 14) for y in (.05, .18)]
    m.tube(curve([(-.55, -1.93, 1.40), (-.30, -1.92, 1.27), (0, -1.92, 1.23), (.30, -1.92, 1.27), (.55, -1.93, 1.44)], 4), .035, M('ink'), 8); f.add('Face', m, (0, -1.9, 1.6), 'Body')
    m = kit.Mesh()      # shopping at the front
    m.tube(curve([(-.50, -1.45, 1.10), (-.56, -1.60, 1.7), (-.62, -1.72, 2.35)], 4), [.07, .09, .10, .105, .105, .10, .095, .085, .05], M('straw'), 10); m.box((.42, -1.42, 1.62), (.17, .17, .32), M('white'), .02, rz(12)); m.sheet([[V((.42, -1.42, 0)) + rz(12) @ V((x, y, z)) for x in (-.17, .17)] for y, z in ((-.17, 1.94), (0, 2.10), (.17, 1.94))], M('teal'), .02)
    m.ball((-.05, -1.45, 1.42), (.30, .27, .27), M('green'), 20, 12); [m.tube([V((-.05, -1.45, 1.42)) + V((.305 * sin(u) * cos(w), .275 * cos(u), .275 * sin(u) * sin(w))) for u in np.linspace(.15, pi - .15, 8)], .012, M('moss'), 5) for w in np.arange(7) * tau / 7]; m.tube([(.12, -1.62, 1.3), (.18, -1.74, 1.95), (.2, -1.80, 2.2)], [.04, .04, .07], M('white'), 8); [m.sheet([[(.2 + x, -1.80 + y, z) for x in (-.035, .035)] for y, z in ((0, 2.15), (d * .6, 2.42), (d, 2.55))], M('green'), .012) for d in (-.22, -.04, .16)]; f.add('Shopping', m, (0, -1.45, 1.1), 'Body')
    with bpy.data.libraries.load(os.path.join(ART, 'hero-buggy', 'buggy.blend')) as (a, b): b.objects = ['Flight deck']
    o = b.objects[0]; bpy.context.scene.collection.objects.link(o); me = o.data; ks = [q.name[:2] for q in me.materials]; MAP = {'03': 'navy', '13': 'red', '12': 'yellow', '05': 'navy', '07': 'ink', '14': 'teal', '04': 'steel', '10': 'yellow', '20': 'cream', '21': 'cream', '06': 'chrome', '08': 'yellow'}; idx = [p.material_index for p in me.polygons]; me.materials.clear(); nm = sorted(set(MAP.values())); [me.materials.append(M(k)) for k in nm]; me.polygons.foreach_set('material_index', [nm.index(MAP[ks[i]]) for i in idx]); me.transform(Matrix.Translation(C) @ o.matrix_world); o.matrix_world = Matrix.Identity(4); f.add('Cockpit', o)
    for n, sx, sy in (('FL', -1, -1), ('FR', 1, -1), ('RL', -1, 1), ('RR', 1, 1)):
        p = V((sx * WX, sy * AY, WR)); m = kit.Mesh(); m.lathe((p.x - sx * .12, p.y, .84), Z, [(0, .10), (.10, .10)], Q, 14); [m.box((p.x + x, p.y, .62), (.02, .09, .22), Q, .015) for x in (-.20, .20)]; m.box((p.x, p.y, .85), (.22, .11, .03), Q, .02); m.tube([(p.x - sx * .12, p.y, .90), (sx * .80, p.y * .93, .92)], .05, Q, 8); f.add('Fork_' + n, m, (p.x, p.y, .85), 'Body'); m = wheel('squeak' if n == 'FL' else 'plain'); o = m.build('w'); o.data.transform(Matrix.Translation(p) @ (ry(5) if n == 'FL' else ry(0)).to_4x4()); f.add('Wheel_' + n, o, p, 'Fork_' + n)
    return f
def receipt():
    """Four metres of paper that never tear off. Ten pieces, so it can flutter. Hangs at the coin box, (-0.30, 2.06, 2.10)."""
    f = Find('Receipt'); par = None; L = .40; mt = label('receipt', 'white', (0, 2.0, 0), X, Y, .24, 4.0, .4)
    for i in range(10): m = kit.Mesh(); m.sheet([[(x, L * (i + k), 0) for x in (-.11, 0, .11)] for k in (0, .5, 1.03)], mt, .008); f.add('Paper_%02d' % (i + 1), m, (0, L * i, 0), par); par = 'Paper_%02d' % (i + 1)
    return f
def flutter(t): return {'Paper_%02d' % i: ((4 + 2.6 * i) * sin(tau * t / .8 - i * .8) - (3 if i > 1 else 24), 0, (1.5 + .7 * i) * sin(tau * t / 1.6 - i * .5)) for i in range(1, 11)}
CLIPS = {'Receipt': dict(Flutter=Clip(1.6, flutter, True, 'While driving. Play it faster with speed, stop it at a stand'))}
RACKS = dict(Roof=2.98, Front=1.02, Rear=1.50, Rim=2.17)      # height of the surface weapons stand on
def crate(m, c, w=.29, d=.29, h=.24, seed=0):
    """A vegetable crate, upside down. c is the middle of its top."""
    c = V(c); r = random.Random(seed); [m.box(c + V((x, 0, -.016)), (w * .235, d, .016), M('wood' if i % 2 else 'straw'), .008) for i, x in enumerate(np.linspace(-w * .76, w * .76, 4))]
    for z in (-.085, -.165): [m.box(c + V((0, s * d, z)), (w, .012, .032), M('straw'), .006, rx(r.uniform(-2, 2))) for s in (1, -1)]; [m.box(c + V((s * w, 0, z)), (.012, d, .032), M('wood'), .006) for s in (1, -1)]
    [m.box(c + V((sx * (w - .025), sy * (d - .025), -h / 2)), (.022, .022, h / 2), M('woodd'), .006) for sx in (1, -1) for sy in (1, -1)]
def racks():
    """Home-made places for weapons. Each one only shows when a weapon stands on it."""
    f = Find('Racks'); Q = M('chrome'); z = RACKS['Roof']; m = kit.Mesh()      # a pallet on four mops
    for i, y in enumerate(np.linspace(-.98, 1.38, 9)): m.box((0, y, z - .02), (1.0, .118, .02), M('wood' if i % 3 else 'straw'), .008, rz((-1) ** i * .6))
    [m.box((x, .20, z - .085), (.05, 1.27, .045), M('woodd'), .01) for x in (-.90, 0, .90)]
    for sx in (1, -1):
        for sy, y0, y1 in ((-1, -1.12, -.92), (1, 1.28, 1.30)):
            a, b = V((sx * (1.03 if sy < 0 else 1.13), y0, 1.55)), V((sx * .92, y1, z - .13)); m.tube([a, b], .026, M('yellow'), 8); [m.tube([a.lerp(b, k), a.lerp(b, k + .045)], .040, M('grey'), 8) for k in (.27, .02)]; c = b - Z * .03; m.lathe(c, Z, [(-.05, .05), (.02, .10), (.03, .06)], M('red'), 10)
            for i in range(9): q = tau * i / 9; d = V((cos(q), sin(q), 0)); m.tube([c + d * .05, c + d * .13 - Z * .05, c + d * .15 - Z * (.15 + .03 * (i % 3))], [.024, .026, .018], M('cream'), 5)
    f.add('Rack_Roof', m); m = kit.Mesh()      # a second, shorter pallet behind it
    for i, y in enumerate(np.linspace(1.68, 2.46, 4)): m.box((0, y, z - .02), (1.0, .118, .02), M('straw' if i % 2 else 'wood'), .008, rz((-1) ** i * .8))
    [m.box((x, 2.0, z - .085), (.05, .55, .045), M('woodd'), .01) for x in (-.80, .80)]
    for sx in (1, -1):
        a, b = V((sx * .98, 2.0, 2.10)), V((sx * .80, 2.30, z - .13)); m.tube([a, b], .026, M('yellow'), 8); c = b - Z * .03; m.lathe(c, Z, [(-.05, .05), (.02, .10), (.03, .06)], M('red'), 10)
        for i in range(9): q = tau * i / 9; d = V((cos(q), sin(q), 0)); m.tube([c + d * .05, c + d * .13 - Z * .05, c + d * .15 - Z * (.15 + .03 * (i % 3))], [.024, .026, .018], M('cream'), 5)
    f.add('Rack_Back', m)
    for n, y, z, s in (('Front', -2.88, RACKS['Front'], -1), ('Rear', 2.92, RACKS['Rear'], 1)):
        for x, k in ((.50, 'L'), (-.50, 'R')):
            m = kit.Mesh(); crate(m, (x, y, z), seed=int(x * 10 + y * 7)); [m.tube(([(x + e, -1.32, .90), (x + e, -1.9, .80), (x + e, -3.14, .78)] if s < 0 else [(x + e, 1.96, 2.0), (x + e, 2.10, 1.42), (x + e, 3.18, 1.26)]), .026, Q, 7) for e in (-.17, .17)]; f.add('Rack_%s_%s' % (n, k), m)
    for x, k in ((1, 'L'), (-1, 'R')): m = kit.Mesh(); crate(m, (x * 1.09, 1.22, RACKS['Rim']), .30, .30, seed=3 + x); m.tube([(x * 1.09, 1.50, RACKS['Rim'] - .10), (x * 1.14, 1.66, 1.98)], .024, M('grey'), 7); f.add('Rack_Rim_' + k, m)
    return f
def bricks():
    """Stands under a corner without a wheel."""
    m = kit.Mesh(); r = random.Random(1)
    for i in range(3): [m.box((x if i % 2 else 0, 0 if i % 2 else x, .09 + .175 * i), ((.12, .24, .085) if i % 2 else (.24, .12, .085)), M('brick'), .02, rz(r.uniform(-6, 6))) for x in (-.13, .13)]
    return m
def stand():
    f = Find('Bricks'); f.add('Bricks', bricks()); return f
def spare(kind='plain'):
    """One of the four wheels to find: standing in a little heap of sand, with a price tag."""
    f = Find('Lost_wheel'); m = wheel(kind); o = m.build('w'); o.data.transform((Matrix.Translation((0, 0, .50)) @ (rz(24) @ ry(-9)).to_4x4())); f.add('Wheel', o, (0, 0, .50)); m = kit.Mesh(); m.ball((0, 0, -.02), (.62, .50, .14), M('sand'), 18, 6); f.add('Heap', m); return f
def hop(t): return dict(Wheel=dict(move=(0, 0, .16 + .10 * S(t, 1.6)), rot=(0, 0, 360 * t / 3.2)))
def found(t): return dict(Wheel=dict(move=(0, 0, K(t, (0, .2), (.35, 1.5), (.8, 1.9))), rot=(0, 0, K(t, (0, 0), (.8, 900), soft=False)), size=K(t, (0, 1), (.2, 1.3), (.6, 1.1), (.8, .001))))
CLIPS['Lost_wheel'] = dict(Wait=Clip(3.2, hop, True, 'Floats and turns, so you see it from far away'), Found=Clip(.8, found, False, 'Collected'))
FINDS = dict(Cart=cart, Racks=racks, Receipt=receipt, Bricks=stand, Lost_wheel=spare)
