"""ONE SECOND, the dragster. Forward is -Y, metres, origin on the ground between the axles, at normal ride height.
Builds every part once, where it belongs. package.py bakes the paint, place.py puts the copies in place."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

C = V((.295, -.55, -.24))                # the buggy's cockpit. Its driver sits at x -.295, so here they sit in the middle
FY, FX, FR = -2.55, .80, .38             # front axle: y, wheel centre x, radius
RY, RX, RR, RW = 1.55, 1.00, .85, .33    # rear axle, and the half width of a slick
UP, DN, LOCK = .10, .12, 25              # travel from normal ride height, steering in degrees
AXLE = {'F': (FY, FX, FR), 'R': (RY, RX, RR)}
SA = {'F': V((.165, -2.50, .665)), 'R': V((.385, 1.775, 1.235))}            # shock: top eye on the body
SB = {'F': V((.52, -2.55, .41)), 'R': V((.45, 1.62, .835))}                 # and its bottom eye on the axle
LA = {'F': V((.235, -1.74, .43)), 'R': V((.37, .82, .43))}                  # link: chassis end
LB = {'F': V((.50, -2.47, .35)), 'R': V((.46, 1.50, .73))}                  # and axle end
HA, HB = V((0, 1.31, .66)), V((0, 1.44, .80))                               # rubber boot from the engine to the axle
ENG = V((0, .74, .40)); HINGE = V((0, .99, 1.86)); HAT = V((0, .645, 2.105))
HOOP = V((0, -.080, 1.785)); UMB = V((0, 1.955, 1.06)); UD = V((0, .905, .425)).normalized(); RIB, POLE = 1.16, 1.27
P = {}; HERO = os.path.join(ART, 'hero-buggy', 'buggy.blend')


def paints():
    def add(k, *a, **q): P[k] = Paint('DR ' + k, *a, **q); return P[k]
    b = add('body', 'ff2583', .26, wear=.40, grain=.45, wear_col='ffd3e6', shade=(.20, .80, 'c00f62', .45))
    b.decal('side_l', projector('l', (.4, -1.5, .60), Y, Z, 3.2, .9, .9), .30).decal('side_r', projector('r', (-.4, -1.5, .60), -Y, Z, 3.2, .9, .9), .30)
    b.decal('top', projector('top', (0, -2.02, .80), -X, -Y, .80, 2.1, .6), .55)
    add('pink', 'ff2583', .28, wear=.5, wear_col='ffd3e6', grain=.5)
    add('ink', '17131d', .34, .1, wear=.8, wear_col='8d8494', grain=.6)
    add('cream', 'fff0d2', .36, wear=.4, wear_col='c9a878', grain=.4)
    add('yellow', 'ffae1c', .33, wear=.55, wear_col='fff0bd', grain=.55)
    add('teal', '17b8a6', .34, wear=.4, wear_col='c8fff4', grain=.4)
    add('dark', '141018', .7, wear=.25, wear_col='4a4152', grain=.4)
    add('steel', 'b9c3c9', .28, .85, wear=.4, grain=.5)
    add('chrome', 'dfe7ea', .13, .95, wear=.2, grain=.25)
    add('iron', '3a3a46', .42, .6, wear=1.0, wear_col='b4b8c4', grain=1.0, bump=.12, bump_scale=30)
    t = add('tire', '211f26', .80, wear=.7, wear_col='6f6460', grain=.7, bump=.08, bump_scale=26, shade=(0, .5, '6a543f', .0))
    t.decal('sidewall', projector('sw', (RX + RW, RY, RR), Y, Z, 1.68, 1.68, .16), .45)
    add('gum', 'ffd9b0', .6, wear=.2, grain=.3, ao=.3)
    add('plate', 'fff0d2', .45, wear=.3).decal('plate', projector('p', (0, 2.13, .60), -X, Z, .56, .24, .3), .4)
    e = add('emblem', 'ff2583', .33, wear=.2)
    e.decal('emblem', projector('em', (RX + .20, RY, RR), Y, Z, .30, .30, .4), .4).decal('emblem', projector('em2', (0, -.03, .80), -Y, Z, .2, .2, .1), .3)
    add('card', 'fff6e6', .55, wear=0, grain=.1)
    add('seat', '241f2c', .85, wear=.35, wear_col='5b5266', grain=.7, bump=.1, bump_scale=40)
    add('belt', 'ffae1c', .7, wear=.4, grain=.5)
    badge = add('badge', '17131d', .4, wear=0, grain=.2)
    badge.decal('emblem', projector('b1', C + V((-.296, .275, 1.551)), X, Z, .125, .125, .1), .3).decal('emblem', projector('b3', C + V((-.299, -.066, 1.148)), -X, V((0, -.5, .87)), .092, .092, .12), .3)
    dial = add('dial', '17131d', .35, wear=0, grain=.1)
    for i, x in enumerate((-.35, -.164)): dial.decal('gauge%d' % i, projector('g%d' % i, C + V((x, -.30, 1.059)), -X, Z, .138, .138, .1), .3)
    add('straw', 'f2c869', .82, wear=.3, wear_col='fff0bd', grain=1.0, bump=.12, bump_scale=55)
    add('ribbon', 'ff2583', .6, wear=0, grain=.2, image='ribbon', image_scale=.11)
    add('cloth', 'ff2583', .72, wear=0, grain=.35, ao=.35).decal('brake', projector('br', UMB + UD * 1.1, -X, UD.cross(X) if UD.cross(X).z > 0 else -UD.cross(X), 2.2, 2.2, 1.6), .05)
    add('cloth2', 'fff0d2', .72, wear=0, grain=.3, ao=.35).decal('brake', projector('br2', UMB + UD * 1.1, -X, UD.cross(X) if UD.cross(X).z > 0 else -UD.cross(X), 2.2, 2.2, 1.6), .05)
    add('wood', 'c98a4a', .55, wear=.4, wear_col='f0cf9a', grain=1.2)
    add('ball', 'd8f23a', .92, wear=0, grain=.4, bump=.3, bump_scale=90)
    add('lens', 'a8ecf4', .12, wear=0, grain=.1, ao=.2)
    add('glass', '1d3a5a', .10, .4, wear=0, grain=.2)
    add('shades', '120e18', .07, .3, wear=0, grain=.1, ao=.1)
    add('soot', '1c1a1e', .8, wear=0)
    add('throat', 'c8114f', .45, wear=0, grain=.3)
    add('rubber', '17151b', .45, wear=.4, wear_col='4f4856', grain=.4)
    add('heat', 'c9783a', .28, .85, wear=.4, wear_col='7a5fb0', grain=1.4)
    for q in list(P.values()): P[q.name[3:]] = q.finish()
    P['lamp'] = glow('Dragster | Lamps', 'ffe9b0', 2.0); P['red'] = glow('Dragster | Tail lamps', 'ff1508', 1.1); P['reflect'] = glow('Dragster | Reflectors', 'ff7a08', .7)
    return P


# ------------------------------------------------------------------ body
def run(st, k=.12):
    """Rounded box section that changes along Y. Stations: y, half width, z low, z high, corner radius."""
    st = np.array(curve(st, 6)); ys = st[:, 0]

    def f(Q):
        x, y, z = Q; yy = np.broadcast_to(y, y.shape); hw, lo, hi, r = [np.interp(yy, ys, st[:, i]).astype(F) for i in (1, 2, 3, 4)]
        a = np.abs(x) - hw + r; b = np.abs(z - (lo + hi) / 2) - (hi - lo) / 2 + r
        d = np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - r
        return smax(d, np.abs(y - F((ys[0] + ys[-1]) / 2)) - F((ys[-1] - ys[0]) / 2), F(k))
    w = st[:, 1].max(); f.box = (np.array((-w, ys[0], st[:, 2].min())), np.array((w, ys[-1], st[:, 3].max()))); return f


HULL = [(-3.04, .060, .505, .615, .05), (-2.93, .105, .475, .655, .085), (-2.55, .150, .475, .715, .11), (-2.0, .205, .410, .775, .14), (-1.5, .275, .325, .855, .17), (-1.12, .345, .260, .965, .19), (-.93, .375, .240, .995, .19), (-.62, .400, .228, .865, .13), (-.25, .405, .225, .905, .12), (.0, .385, .230, 1.02, .13), (.075, .365, .240, 1.03, .13)]
CABIN = ((-.310, -.925, .290), (.310, -.035, 3))


def inside(b, p, m=.012): return all(b[0][i] - m < p[i] < b[1][i] + m for i in range(3))


def shell():
    def hole(b, r): c = [(b[0][i] + b[1][i]) / 2 for i in range(3)]; return rbox(c, [(b[1][i] - b[0][i]) / 2 for i in range(3)], r)
    prims = [('+', run(HULL, .05), 0), ('-', hole(CABIN, .07), .035),
             # shut line where the nose comes off, and a duct on each side of the cowl
             ('-', lambda Q: np.abs(Q[1] - F(-1.32)) - F(.006), .006), ('+', run([(q[0], q[1] - .012, q[2] + .012, q[3] - .012, q[4]) for q in HULL], .06), 0), ('-', hole(CABIN, .07), .02),
             *[('-', rbox((s * .37, -1.12 + .085 * i, .74 + .012 * i), (.05, .022, .07), .015, (.25, 0, 0)), .012) for s in (-1, 1) for i in range(3)]]
    prims[2][1].box = (np.array((-.5, -1.35, .1)), np.array((.5, -1.29, 1.1)))
    ob = solid('shell', prims, 11800, P['body'], h=.0115, box=(np.array((-.47, -3.10, .16)), np.array((.47, .13, 1.10))))
    me = ob.data
    for q in ('dark',): me.materials.append(P[q])
    me.polygons.foreach_set('material_index', [1 if inside(CABIN, p.center, .02) else 0 for p in me.polygons]); return ob


def tree(ob):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons([v.co for v in ob.data.vertices], [p.vertices[:] for p in ob.data.polygons])


def frame(d):
    """Side and up for a direction."""
    d = V(d).normalized(); u = (X if abs(d.x) < .8 else Y); v = d.cross(u).normalized(); return v.cross(d), v


def details(T):
    m = Mesh(); hit = lambda o, d: T.ray_cast(V(o), V(d).normalized())[0]
    top = lambda x, y, o=0: hit((x, y, 4), (0, 0, -1)) + V((0, 0, o)); flank = lambda s, y, z, o=0: hit((s * 2, y, z), (-s, 0, 0)) + V((s * o, 0, 0))
    # a tennis ball on the tip, because somebody got hurt
    m.ball((0, -3.075, .56), .118, P['ball'], 26, 16)
    for s in (-1, 1): m.tube([V((0, -3.075, .56)) + V((s * (.052 + .052 * cos(2 * t)), -.118 * sin(t) * .93, .118 * cos(t) * .93)).normalized() * .1175 for t in np.linspace(0, tau, 40, False)], .0055, P['cream'], 6, closed=True)
    m.lathe((0, -2.985, .562), Y, [(-.02, .108), (.0, .112), (.03, .108)], P['ink'], 20)
    for s in (-1, 1):
        # headlamps on short stalks: with the needle nose they make a mosquito
        p = V((s * .235, -2.83, .735)); a = V((s * .10, -1, -.02)).normalized(); u, v = frame(a)
        m.tube([flank(s, -2.74, .62, -.03), V((s * .19, -2.77, .66)), p + V((0, .06, -.03))], .022, P['chrome'], 8)
        m.lathe(p, a, [(-.17, 0), (-.165, .035), (-.12, .085), (-.05, .118), (.02, .126), (.035, .126)], P['pink'], 26); m.lathe(p, a, [(.03, .130), (.05, .134), (.062, .124), (.05, .108)], P['chrome'], 26, closed=True); m.lathe(p, a, [(.042, .112), (.058, .078), (.062, .062)], P['lamp'], 24); m.lathe(p, a, [(.055, .066), (.076, .042), (.082, 0)], P['lens'], 18)
        # eyelid: it already regrets this
        rows = [[p + a * (.052 + .05 * cos(e)) + (u * cos(t) + v * sin(t)) * .137 * sin(e) for t in np.linspace(-.12, pi + .12, 15)] for e in (1.55, 1.2, .85)]
        if v.z < 0: rows = [[p + a * (.052 + .05 * cos(e)) + (u * cos(t) - v * sin(t)) * .137 * sin(e) for t in np.linspace(-.12, pi + .12, 15)] for e in (1.55, 1.2, .85)]
        m.sheet(rows, P['pink'], .010)
        # hood pins, screws along the shut line, side vents
        for y in (-2.32, -1.44): h = top(s * .115, y); m.lathe(h, Z, [(-.01, .024), (.010, .024), (.012, .010), (.036, .009)], P['steel'], 10); m.tube([h + V((0, -.016, .024)), h + V((0, .034, .025))], .005, P['yellow'], 5)
        for z in (.45, .60, .75): h = flank(s, -1.29, z); m.bolt(h, V((s, 0, 0)), .012, P['steel'])
        # chassis rails under the engine, the only thing that holds car and engine together
        m.tube([(s * .30, -.10, .33), (s * .355, .10, .33), (s * .37, .30, .33), (s * .37, 1.55, .33), (s * .345, 1.95, .37)], .044, P['pink'], 10)
        m.tube(curve([(s * .345, 1.90, .37), (s * .345, 1.80, .62), (s * .34, 1.775, 1.0), (s * .33, 1.77, 1.30)], 4), .036, P['pink'], 10)
        m.tube([(s * .355, .16, .34), (s * .30, .055, 1.02)], .028, P['pink'], 8)
        m.box(SA['R'] * 1 if s > 0 else V((-SA['R'].x, SA['R'].y, SA['R'].z)), (.05, .035, .05), P['ink'], .012); m.box(V((s * LA['R'].x, LA['R'].y, LA['R'].z - .02)), (.045, .05, .06), P['ink'], .012)
        q = V((s * SA['F'].x, SA['F'].y, SA['F'].z)); m.lathe(q + V((-s * .06, 0, 0)), V((s, 0, 0)), [(0, .045), (.045, .045), (.055, .03)], P['chrome'], 12); q = V((s * LA['F'].x, LA['F'].y, LA['F'].z)); m.lathe(q + V((-s * .06, 0, 0)), V((s, 0, 0)), [(0, .05), (.05, .05), (.065, .03)], P['chrome'], 12)
        # training wheels, straight off a child's bicycle
        m.tube(curve([(s * .34, 1.90, .37), (s * .36, 2.20, .375), (s * .37, 2.50, .335), (s * .37, 2.66, .305)], 4), .020, P['chrome'], 8)
        c = V((s * .37, 2.68, .30)); m.lathe(c, X, [(-.030, .070), (-.034, .082), (-.026, .098), (0, .102), (.026, .098), (.034, .082), (.030, .070)], P['ink'], 22, closed=True); m.lathe(c, X, [(-.024, 0), (-.026, .03), (-.014, .072), (.014, .072), (.026, .03), (.024, 0)], P['yellow'], 18); m.ball(c + V((s * .03, 0, 0)), (.018, .02, .02), P['chrome'], 8, 5)
        # tail lamps
        c = V((s * .405, 2.02, .64)); m.tube([(s * .345, 1.80, .62), c - Y * .03], .018, P['ink'], 6); m.lathe(c, Y, [(-.05, 0), (-.045, .05), (.0, .078), (.03, .080), (.04, .068)], P['yellow'], 20); m.lathe(c, Y, [(.028, .070), (.055, .052), (.066, 0)], P['red'], 18)
        # hoop behind the head
    m.tube(curve([(-.285, .045, .90), (-.290, .008, 1.30), (-.265, -.048, 1.60), (-.15, -.076, 1.755), (0, HOOP.y, HOOP.z), (.15, -.076, 1.755), (.265, -.048, 1.60), (.290, .008, 1.30), (.285, .045, .90)], 5), .031, P['ink'], 9)
    for s in (-1, 1): m.tube([(s * .2895, .027, 1.12), (s * .288, -.003, 1.36)], .041, P['yellow'], 12); h = top(s * .285, .045); m.lathe(h, Z, [(-.03, .06), (.012, .058), (.02, .045)], P['chrome'], 12)
    m.tube([(-.33, .058, 1.02 + .02), (.33, .058, 1.04)], .024, P['ink'], 8)
    for y, x, z, r in ((.62, .37, .33, .030), (1.45, .37, .33, .034), (1.775, .40, 1.235, .036), (1.95, .345, .37, .034)): m.tube([(-x, y, z), (x, y, z)], r, P['pink'] if y > 1.7 else P['ink'], 9)
    # where the umbrella plugs in: this tube makes a bend around the axle
    m.tube(curve([(-.34, 1.775, 1.02), (-.20, 1.845, 1.03), (.20, 1.845, 1.03), (.34, 1.775, 1.02)], 5), .034, P['pink'], 9)
    m.lathe(UMB, UD, [(-.16, .03), (-.15, .062), (.06, .062), (.075, .05)], P['ink'], 16); m.lathe(UMB, UD, [(-.04, .064), (-.035, .078), (.02, .078), (.025, .064)], P['yellow'], 16); m.box(UMB - UD * .10 + V((0, -.02, 0)), (.09, .05, .06), P['ink'], .015)
    # plate
    m.box((0, 2.07, .60), (.30, .012, .135), P['plate'], .008); m.tube([(-.20, 1.99, .37), (-.20, 2.055, .52)], .014, P['ink'], 6); m.tube([(.20, 1.99, .37), (.20, 2.055, .52)], .014, P['ink'], 6)
    m.box((0, 2.055, .60), (.32, .010, .155), P['ink'], .008)
    # fuel tank: a chrome barrel in front of the screen would block the view, so it lies under the tail
    c = V((0, 1.78, .44)); m.lathe(c, X, [(-.275, 0), (-.27, .055), (-.245, .095), (-.21, .108), (.21, .108), (.245, .095), (.27, .055), (.275, 0)], P['chrome'], 22)
    for s in (-1, 1): m.lathe(c + X * s * .13, X, [(-.018, .108), (-.016, .117), (.016, .117), (.018, .108)], P['ink'], 22, closed=True)
    # aviator screen on the cowl
    rows = [[], [], []]
    for i in range(15):
        t = (i - 7) / 7; x = t * .255; y = -.985 + .10 * t * t
        for r_, dz, dy in zip(rows, (-.02, .075, .150 - .05 * t * t), (0, .030, .058)): r_.append(top(x, y, 0) * 1 + V((0, dy, dz)) if False else V((x, y + dy, 1.0 - .07 * t * t + dz)))
    m.sheet(rows, P['glass'], .009); m.tube([p + V((0, 0, .003)) for p in rows[2]], .011, P['chrome'], 7); m.tube(rows[0], .015, P['ink'], 7)
    # padded edge around the cockpit
    q = []
    for t in np.linspace(0, tau, 40, False):
        x = .335 * math.copysign(abs(cos(t)) ** .45, cos(t)); y = -.49 + .435 * math.copysign(abs(sin(t)) ** .45, sin(t)); h = top(x, y); q.append((x, y, h.z if h and h.z > .7 else None))
    zs = [a[2] for a in q]; good = [i for i, z in enumerate(zs) if z]; q = [(x, y, z if z else np.interp(i, good, [zs[j] for j in good])) for i, (x, y, z) in enumerate(q)]
    m.tube([V(p) + Z * .008 for p in q], .026, P['ink'], 8, closed=True)
    # bicycle bell, for politeness
    h = V((.235, -1.05, .945)); h = top(h.x, h.y); m.lathe(h, V((.25, 0, 1)), [(-.02, .018), (.03, .018), (.032, .058), (.045, .058), (.070, .046), (.086, .020), (.088, 0)], P['chrome'], 20); m.ball(h + V((.022, 0, .094)), .012, P['yellow'], 8, 5); m.box(h + V((-.055, .02, .034)), (.035, .010, .006), P['ink'], .003, (0, 0, .5))
    m.box((0, -.40, .255), (.27, .52, .016), P['ink'], .01)
    return m.build('details')


def cockpit():
    """The buggy's own driver's seat, wheel, belts and two of its dials. The passenger is staying home."""
    with bpy.data.libraries.load(HERO) as (a, b): b.objects = ['Flight deck']
    ob = b.objects[0]; bpy.context.scene.collection.objects.link(ob)
    MAP = {'03': 'ink', '13': 'seat', '12': 'pink', '05': 'ink', '07': 'soot', '14': 'belt', '04': 'steel', '10': 'pink', '20': 'badge', '21': 'dial', '06': 'chrome', '08': 'yellow'}
    me = ob.data; ks = [m_.name[:2] for m_ in me.materials]; idx = [p.material_index for p in me.polygons]; me.materials.clear(); names = sorted(set(MAP.values()))
    for k in names: me.materials.append(P[k])
    me.polygons.foreach_set('material_index', [names.index(MAP[ks[i]]) for i in idx]); me.transform(ob.matrix_world); ob.matrix_world = Matrix.Identity(4)
    bm = bmesh.new(); bm.from_mesh(me); seen = set(); gone = []
    for v0 in bm.verts:
        if v0 in seen: continue
        st = [v0]; seen.add(v0); part = []
        while st:
            v = st.pop(); part.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in seen: seen.add(w); st.append(w)
        xs = [v.co.x for v in part]; dash = max(xs) - min(xs) > 1
        if dash or max(xs) > .02: gone += part
    bmesh.ops.delete(bm, geom=gone, context='VERTS'); bm.to_mesh(me); bm.free()
    ob.data.transform(Matrix.Translation(C)); ob.name = 'deck'
    m = Mesh(); m.box((0, -.925, .795), (.255, .045, .135), P['seat'], .035); m.box((0, -.96, .60), (.06, .05, .10), P['ink'], .02)
    for x in (-.045, 0, .045): m.lathe((x + .012, -.878, .705), Y, [(0, .013), (.012, .013), (.014, .008)], P['yellow'] if x else P['pink'], 10)
    return join('Cockpit', [ob, m.build('dash')])


# ------------------------------------------------------------------ engine
SC = [(.055, .335, .19, .20, .13), (.10, .345, .205, .205, .14), (.35, .335, .20, .20, .15), (.70, .300, .185, .185, .15), (1.00, .245, .15, .15, .13), (1.07, .215, .125, .125, .11)]       # the scoop: y, half width, below and above the lip line, corner
LIP = 1.86


def scoop(lid):
    s0 = [(y, w, LIP - a, LIP + b, r) for y, w, a, b, r in SC]; s1 = [(y, w - .05, LIP - a + .05, LIP + b - .05, max(.05, r - .045)) for y, w, a, b, r in SC]; s1 = [(-.10, *s1[0][1:])] + s1[1:-1] + [(.95, *s1[-2][1:])]
    cut = (lambda Q: F(LIP + .004) - Q[2]) if lid else (lambda Q: Q[2] - F(LIP - .004))
    ob = solid('lid' if lid else 'jaw', [('+', run(s0, .07), 0), ('-', run(s1, .05), .02), ('&', cut, .012)], 2600, P['pink'], h=.0105, box=(np.array((-.40, -.02, LIP - .26)), np.array((.40, 1.12, LIP + .26))))
    me = ob.data; me.materials.append(P['throat']); mid = [np.interp(p.center.y, [q[0] for q in SC], [q[1] for q in SC]) for p in me.polygons]
    def inner(p):
        c, n = p.center, p.normal
        return c.y > .085 and c.y < 1.0 and (V((c.x, 0, c.z - LIP)).dot(V((n.x, 0, n.z))) < -.02 or n.y < -.8 and c.y > .5)
    me.polygons.foreach_set('material_index', [1 if inner(p) else 0 for p in me.polygons]); return ob


def lips(m, lid):
    """Fat black lips along the front edge of one half."""
    k = 1 if lid else -1; y, w, a, b, r = SC[0]; h = b if lid else a; pts = []
    for t in np.linspace(0, pi, 17): x = cos(t); pts.append((.965 * (w - .012) * math.copysign(abs(x) ** .55, x), .052, LIP + k * (.012 + (h - .035) * abs(sin(t)) ** .55)))
    m.tube(pts, .034, P['ink'], 9)
    for s in (-1, 1): m.tube([(s * w * .955, .052, LIP + k * .014), (s * .325, .35, LIP + k * .010), (s * .285, .72, LIP + k * .010), (s * .235, .98, LIP + k * .010)], .012, P['ink'], 6)


def PIPE(i, s): return s * .640, .30 + i * .27 + .085, 1.80 + .12 * i           # where each pipe ends, front to back


def engine():
    jaw = scoop(False); m = Mesh(); lips(m, False)
    # block, sump and the two leaning banks
    m.box((0, .76, .60), (.215, .56, .17), P['iron'], .04); m.box((0, .78, .395), (.17, .50, .065), P['chrome'], .03)
    for i in range(9): m.box((0, .34 + i * .11, .36), (.150, .014, .045), P['chrome'], .006)
    for s in (-1, 1):
        R = Matrix.Rotation(s * .72, 3, 'Y'); o = V((s * .235, .76, .80)); m.box(o, (.105, .555, .145), P['iron'], .025, R)
        for i in range(5): m.box(o + R @ V((s * .100, 0, -.10 + i * .05)), (.016, .54, .011), P['steel'], .004, R)
        c = o + R @ V((0, 0, .185)); m.box(c, (.092, .52, .052), P['pink'], .034, R)
        for i in range(7): m.box(c + R @ V((0, -.36 + i * .12, .052)), (.064, .014, .012), P['chrome'], .005, R)
        for y in (-.47, .47): m.bolt(c + R @ V((0, y, .052)), R @ Z, .020, P['chrome'])
        # plug leads
        for i in range(4):
            y = .355 + i * .27; a = V((s * .435, y + .07, .845)); m.lathe(a, V((s, 0, .25)), [(-.04, .020), (.02, .020), (.03, .013)], P['cream'], 8); m.tube(curve([a + V((s * .02, 0, .005)), a + V((s * .06, .03, .05)), (s * .40, y + .16, 1.05), (s * .26, 1.10 + i * .015, 1.05), (s * .05, 1.27, 1.06 - i * .01)], 4), .0125, P['yellow'], 6)
        # eight pipes, four a side, straight up and proud of it
        for i in range(4):
            y = .30 + i * .27; h = 1.80 + .12 * i; q = curve([(s * .34, y, .735), (s * .465, y - .005, .755), (s * .535, y, .90), (s * .560, y + .015, 1.18), (s * .590, y + .045, h - .26), (s * .640, y + .085, h)], 4)
            m.box((s * .355, y, .735), (.022, .062, .062), P['steel'], .01); d = (V(q[-1]) - V(q[-3])).normalized(); m.tube([p for p in q if (V(p) - V(q[-1])).length > .19] + [V(q[-1]) - d * .17], .060, P['chrome'], 13, cap=False)
            m.lathe(q[-1], d, [(-.215, .056), (-.210, .067), (-.185, .069), (-.12, .070), (-.02, .080), (.012, .092), (.020, .084), (-.03, .066), (-.16, .052)], P['heat'], 16, False); m.lathe(V(q[-1]) - d * .12, d, [(0, .056), (.004, 0)], P['soot'], 14)
            j = 10; n = (V(q[j + 1]) - V(q[j])).normalized(); m.lathe(q[j], n, [(-.022, .061), (-.018, .073), (.018, .073), (.022, .061)], P['ink'], 14, closed=True)
        m.tube([(s * .575, .27, 1.20), (s * .575, 1.15, 1.20)], .013, P['ink'], 6)
    # distributor
    m.lathe((0, 1.27, .92), V((0, .1, 1)), [(0, .055), (.08, .055), (.085, .085), (.15, .082), (.17, .05), (.175, 0)], P['pink'], 18)
    # blower: a finned barrel in polished metal
    m.box((0, .72, 1.065), (.20, .46, .045), P['steel'], .015)
    rows = lambda y, k=1: (V((0, y, 1.335)), X * .250 * k, Z * .245 * k); m.loft([rows(.25, .90), rows(.265), rows(1.165), rows(1.18, .90)], P['steel'], 24, True, .72)
    for i in range(11): y = .325 + i * .078; m.loft([rows(y, 1.0), rows(y + .003, 1.075), rows(y + .025, 1.075), rows(y + .028, 1.0)], P['chrome'], 20, False, .72, closed=True)
    for s in (-1, 1): m.lathe((s * .10, 1.18, 1.335), Y, [(0, .08), (.02, .075), (.03, .05), (.032, 0)], P['chrome'], 16)
    m.box((0, .62, 1.60), (.255, .42, .055), P['ink'], .015); m.box((0, .62, 1.655), (.20, .36, .03), P['steel'], .01)
    for s in (-1, 1):
        for y in (.30, .62, .94): m.bolt((s * .228, y, 1.655), Z, .016, P['chrome'])
    # belt drive, right behind the driver's neck
    for z, r in ((1.335, .160), (.545, .115)): m.lathe((0, .255, z), -Y, [(-.02, .05), (.015, r + .018), (.022, r + .018), (.026, r - .01), (.108, r - .01), (.112, r + .018), (.120, r + .018), (.122, r * .7), (.108, r * .55), (.105, 0)], P['chrome'], 28)
    m.lathe((.150, .255, .90), -Y, [(.0, .03), (.026, .055), (.108, .055), (.112, .062), (.118, .05), (.12, 0)], P['yellow'], 18)
    loop = [V((.168 * cos(t), .188, 1.335 + .168 * sin(t))) for t in np.linspace(-.05, pi + .05, 17)] + [V((-.122 * cos(t), .188, .545 - .122 * sin(t))) for t in np.linspace(-.05, pi + .05, 15)]
    L_ = []
    for a, b in zip(loop, loop[1:] + loop[:1]): n = max(1, int((b - a).length / .034)); L_ += [a.lerp(b, i / n) for i in range(n)]
    m.tube(L_, (.036, .010), P['rubber'], 6, axis=Y, k=.6, closed=True)
    for i, p in enumerate(L_):
        if i % 2: continue
        t = (L_[(i + 1) % len(L_)] - L_[i - 1]).normalized(); nn = V((t.z, 0, -t.x)); m.box(p + nn * .012, (.006, .034, .009), P['rubber'], .002, Matrix((nn, Y, nn.cross(Y))).transposed())
    # three butterflies in the throat
    for x in (-.175, 0, .175): m.lathe((x, .34, LIP - .045), V((0, -1, .25)), [(0, .078), (.02, .082), (.03, .070), (.018, .062)], P['chrome'], 18, False); m.lathe((x, .335, LIP - .045), V((0, -1, .9)), [(-.004, .062), (.004, .062)], P['yellow'], 16)
    m.lathe(HINGE + V((-.17, .03, -.03)), X, [(0, .022), (.34, .022)], P['chrome'], 10)
    return join('Engine', [jaw, m.build('motor')])


def blower():
    """The upper half of the mouth, with the sunglasses. Turns about X at HINGE."""
    lid = scoop(True); m = Mesh(); lips(m, True)
    for s in (-1, 1):
        c = V((s * .165, .030, LIP + .155)); n = V((s * .16, -1, .10)).normalized(); r = X - n * n.x; r.normalize(); u = n.cross(r); u = u if u.z > 0 else -u
        # big round glasses, a size too big
        pts = [c + r * .150 * math.copysign(abs(cos(t)) ** .86, cos(t)) + u * (.118 * sin(t) - .012 * abs(cos(t))) for t in np.linspace(0, tau, 26, False)]
        k = len(m.v); m.v += [c + n * .030] + [p + n * .012 for p in pts]; [m.face([k, k + 1 + (i + 1) % 26, k + 1 + i] if (pts[1] - c).cross(pts[0] - c).dot(n) > 0 else [k, k + 1 + i, k + 1 + (i + 1) % 26], P['shades']) for i in range(26)]
        k = len(m.v); m.v += [c - n * .02] + [p - n * .012 for p in pts]; [m.face([k, k + 1 + i, k + 1 + (i + 1) % 26] if (pts[1] - c).cross(pts[0] - c).dot(n) > 0 else [k, k + 1 + (i + 1) % 26, k + 1 + i], P['shades']) for i in range(26)]
        m.tube(pts, .024, P['yellow'], 9, closed=True)
        for a, b in ((-.055, .045),): m.tube([c + r * (a + .0) + u * .058 + n * .036, c + r * (a + .055) + u * (.058 - .075) + n * .038], (.012, .003), P['cream'], 6, axis=r)
        m.tube(curve([c + r * s * .150 + u * .04, V((s * .365, .10, LIP + .17)), V((s * .345, .40, LIP + .165)), V((s * .315, .62, LIP + .13)), V((s * .305, .68, LIP + .08))], 4), .017, P['yellow'], 7)
    m.tube(curve([(-.030, .012, LIP + .175), (0, .002, LIP + .195), (.030, .012, LIP + .175)], 4), .018, P['yellow'], 7)
    return join('Blower', [lid, m.build('shades')])


def sunhat():
    """A straw hat for the engine, which burns easily."""
    m = Mesh(); c = HAT; N = 44; S_ = P['straw']; tilt = Matrix.Rotation(-.10, 3, 'X') @ Matrix.Rotation(.07, 3, 'Y')
    def pt(r, z, t, w=1): k = max(0, (r - .24) / .30); return c + tilt @ V((r * cos(t), r * sin(t) * 1.06, z + w * k * (.020 * sin(3 * t + .6) + .013 * sin(5 * t)) - .035 * k * k))
    rows = [(.0, .235), (.10, .236), (.175, .222), (.225, .185), (.243, .13), (.250, .06), (.256, .012), (.275, -.006)] + [(.275 + .03 * i, -.008 + (.007 if i % 2 else 0)) for i in range(1, 10)]
    ring = []
    for r, z in rows: k = len(m.v); m.v += [pt(max(r, .001), z, tau * j / N) for j in range(N)]; ring.append(k)
    for a, b in zip(ring, ring[1:]):
        for j in range(N): m.face([a + j, b + j, b + (j + 1) % N, a + (j + 1) % N], S_)
    ring2 = []
    for r, z in [(rows[-1][0] - .004, rows[-1][1] - .014), (.40, -.022), (.27, -.022), (.236, .0), (.23, .13), (.16, .205), (.001, .218)]: k = len(m.v); m.v += [pt(r, z, tau * j / N) for j in range(N)]; ring2.append(k)
    for a, b in zip([ring[-1]] + ring2, ring2):
        for j in range(N): m.face([a + j, b + j, b + (j + 1) % N, a + (j + 1) % N], S_)
    # rolled edge, a few straws that gave up, dotted ribbon and a flower
    m.tube([pt(.549, -.006, t) for t in np.linspace(0, tau, 60, False)], .013, S_, 6, closed=True)
    rnd = random.Random(4)
    for i in range(20): t = rnd.uniform(0, tau); p = pt(.545, -.004, t); o = tilt @ V((cos(t + rnd.uniform(-.7, .7)), sin(t + rnd.uniform(-.7, .7)), rnd.uniform(-.3, .5))); m.tube([p, p + o * rnd.uniform(.03, .075)], [.006, .002], S_, 4)
    k = len(m.v)
    for r, z in ((.252, .010), (.262, .012), (.257, .085), (.247, .087)): m.v += [pt(r, z, tau * j / N, 0) for j in range(N)]
    for i in range(3):
        for j in range(N): m.face([k + i * N + j, k + i * N + (j + 1) % N, k + (i + 1) * N + (j + 1) % N, k + (i + 1) * N + j], P['ribbon'])
    t0 = -.95; o = pt(.262, .050, t0, 0); n = tilt @ V((cos(t0), sin(t0), .25)).normalized(); u, v = frame(n)
    for i in range(6): a = tau * i / 6; d = u * cos(a) + v * sin(a); m.ball(o + d * .062 + n * .012, (.046, .034, .014), P['cream'], 10, 6, Matrix((d, n.cross(d), n)).transposed())
    m.ball(o + n * .022, .030, P['yellow'], 12, 7)
    return m.build('SunHat')


# ------------------------------------------------------------------ umbrella
STATES = ('closed', 'half', 'open', 'inside')
GORES, SUB, ROWS = 8, 6, 13


def umbrella(state):
    """One shape of the umbrella. All four have the same points in the same order, so they become shape keys."""
    m = Mesh(); A_ = UD; E1 = -X; E2 = A_.cross(X); E2 = E2 if E2.z > 0 else -E2; O = UMB; apex = POLE + (.32 if state == 'half' else 0)   # it shoots out first, or it would catch the wheels
    a0, a1 = dict(closed=(9, 3), half=(46, 40), open=(56, 82), inside=(108, 158))[state]                 # angle of the rib against the pole, at the top and at the tip
    def at(r, ax, t): return O + A_ * ax + (E1 * cos(t) + E2 * sin(t)) * r
    prof = [(.020, apex)]; ds = RIB / ROWS
    for i in range(ROWS): f = radians(a0 + (a1 - a0) * ((i + .5) / ROWS) ** (.8 if state == 'open' else 1)); r, ax = prof[-1]; prof.append((r + sin(f) * ds, ax - cos(f) * ds))
    n = GORES * SUB; open_ = dict(closed=0, half=.55, open=1, inside=1)[state]
    def ring(i, off=0, drop=0):
        s = i / ROWS; r, ax = prof[i]; out = []
        for j in range(n):
            u = (j % SUB) / SUB; w = sin(pi * u); g = tau * j / n + pi / GORES
            taut = r * (1 - .075 * w ** 1.0 * s); fold = r * (1 - .30 * math.exp(-((s - .66) / .10) ** 2)) + w * (.010 + .085 * s ** .8) * (1 - .55 * math.exp(-((s - .66) / .12) ** 2)) * (1 - open_) + w * .05 * s * open_ * (1 - open_) * 2
            rr = taut * open_ + fold * (1 - open_); t = g + (1 - open_) * (w * .55 * s + .9 * s); sag = (.045 * w * s) * open_ * (-1 if state == 'inside' else 1)
            p = at(rr + off * (0 if open_ < .5 else .3), ax + sag * 0 - (off if open_ >= .5 else 0), t) if off else at(rr, ax, t)
            if drop: p += (-A_ if state != 'inside' else A_) * drop * (.55 + .45 * abs(sin(pi * u * 2)) if True else 1) * (1 if open_ else .8) + (E1 * cos(t) + E2 * sin(t)) * .012 * (1 if open_ else .3)
            out.append(p)
        return out
    def skin(rows, flip, mats):
        k = len(m.v)
        for q in rows: m.v += q
        for i in range(len(rows) - 1):
            for j in range(n):
                f = [k + i * n + j, k + i * n + (j + 1) % n, k + (i + 1) * n + (j + 1) % n, k + (i + 1) * n + j]; m.face(f if flip else f[::-1], mats[(j // SUB) % 2])
    A2 = (P['cloth'], P['cloth2']); outer = [ring(i) for i in range(ROWS + 1)] + [ring(ROWS, 0, .5 * .11), ring(ROWS, 0, .11)]
    # the inner side, a little closer to the pole
    def ctr(q, i):
        ax_ = O + A_ * (q - O).dot(A_); d = ax_ - q
        if i == ROWS + 2: return q                                                  # both sides meet at the hem
        if state == 'inside': return q - d * .02 - A_ * .010
        if open_: return q + d * .02 - A_ * (.010 if i <= ROWS else 0)
        # closed: a plain lining, or it would look out from under the folds
        k = .92 * min((V(p) - O - A_ * (V(p) - O).dot(A_)).length for p in outer[i][::SUB]); return ax_ - d * min(1, k / max(d.length, 1e-6))
    skin(outer, False, A2); skin([[ctr(p, i) for p in q] for i, q in enumerate(outer)], True, A2)
    m.tube([O - A_ * .14, O + A_ * .30, O + A_ * .70, O + A_ * (apex + .02)], .026, P['wood'], 10)
    m.lathe(O + A_ * (apex - .005), A_, [(-.01, .045), (.018, .040), (.03, .018), (.075, .014), (.085, 0)], P['yellow'], 14)
    slide = dict(closed=.30, half=.62, open=.86, inside=1.02)[state]; c = O + A_ * slide; m.lathe(c, A_, [(-.05, .030), (-.045, .048), (.02, .048), (.03, .036)], P['ink'], 12)
    ax = prof[0][1] - .66 * RIB; br = .118 if state == 'closed' else .032; m.lathe(O + A_ * (ax + .02), A_, [(-.030, br - .006), (-.028, br + .010), (.028, br + .010), (.030, br - .006)], P['yellow'], 20, closed=True)
    k = 7; tw = (1 - open_) * .9
    side = -.016 if state == 'inside' else .012                                    # the ribs stay on the car's side of the cloth
    for g in range(GORES):
        t = tau * g / GORES + pi / GORES; rib = [at(max(.004, prof[i][0] - side), prof[i][1] - (.012 if open_ > .3 else 0), t + tw * i / ROWS) for i in range(0, ROWS + 1, 2)] + [at(prof[ROWS][0] - side / 2, prof[ROWS][1] - .012 * (open_ > .3), t + tw)]
        m.tube(rib, .008, P['ink'], 5, axis=E1 * -sin(t) + E2 * cos(t)); m.ball(rib[-1], .016, P['yellow'], 8, 5)
        a = at(.045, slide, t); b = at(max(.012, prof[k][0] - side * 1.33), prof[k][1] - .012, t + tw * k / ROWS); m.tube([a, (a + b) / 2, b], .007, P['ink'], 5, axis=E1 * -sin(t) + E2 * cos(t))
    return m


def make_umbrella():
    """Built open, because that's how it's painted. The other shapes wait in attributes until package.py turns them into shape keys."""
    M = {s: umbrella(s) for s in STATES}; ob = M['open'].build('Umbrella')
    for s in STATES:
        a = ob.data.attributes.new('k_' + s, 'FLOAT_VECTOR', 'POINT'); assert len(M[s].v) == len(ob.data.vertices); a.data.foreach_set('vector', np.array([tuple(p) for p in M[s].v], F).ravel())
    return ob


def show(ob, state):
    """Before the keys exist: put the mesh itself into one shape."""
    a = np.empty(len(ob.data.vertices) * 3, F); ob.data.attributes['k_' + state].data.foreach_get('vector', a); ob.data.vertices.foreach_set('co', a); ob.data.update()


# ------------------------------------------------------------------ running gear
def slick():
    """Rear wheel, outside is +X, centred on its hub. Smooth as a baby, wrinkled like its grandpa."""
    m = Mesh(); w = RW; T_ = P['tire']; N = 72
    prof = [(-.78, .47), (-.90, .50), (-.985, .56), (-1.0, .63), (-.985, .70), (-.955, .765), (-.90, .812), (-.80, .836), (-.55, .846), (-.30, .849), (-.285, .838), (-.255, .838), (-.24, .85), (0, .851)]
    prof += [(-a, r) for a, r in prof[-2::-1]]; k = len(m.v); m.lathe((0, 0, 0), X, [(a * w, r) for a, r in prof], T_, N, False)
    for i in range(k, len(m.v)):
        p = m.v[i]; r = sqrt(p.y ** 2 + p.z ** 2); t = math.atan2(p.y, p.z); a = max(0, 1 - abs(r - .60) / .17); p.x -= math.copysign(1, p.x) * a * .011 * (1 + sin(18 * t + 22 * (r - .6)))
    # a sticking plaster on the tread
    for a in (-.55, .55):
        R = []; 
        for i in range(9):
            q = (i - 4) / 4 * .20; x = q * cos(a); t = q * sin(a) / .85 + .35; R.append([V((x + o * -sin(a) * .045, sin(t + o * cos(a) * .045 / .85) * .857, cos(t + o * cos(a) * .045 / .85) * .857)) for o in (1, 0, -1)])
        m.sheet(R, P['gum'], .006)
    k0 = len(m.f); m.lathe((0, 0, 0), X, [(-w * .80, .48), (-.10, .42), (.02, .41), (.06, .30), (.06, .13)], P['ink'], 40, False)
    # deep chrome dish
    m.lathe((0, 0, 0), X, [(w * .78, .485), (w * .96, .490), (w * .985, .478), (w * .955, .458), (w * .55, .425), (.105, .395), (.095, .33)], P['chrome'], 48, False)
    for i in range(k0, len(m.f)): m.f[i] = m.f[i][::-1]         # dishes: what you see is their inside
    m.lathe((0, 0, 0), X, [(.10, .40), (.122, .385), (.130, .345), (.122, .32)], P['yellow'], 40, False)
    n = 40; k = len(m.v); prof = [(.118, .345), (.145, .30), (.150, .25), (.160, .175), (.175, .14)]
    m.lathe((0, 0, 0), X, prof, P['pink'], 40, False)
    for i in range(5):
        t = tau * i / 5; o = V((.150, sin(t) * .245, cos(t) * .245)); m.lathe(o, X, [(-.006, .068), (.012, .066), (.012, .052), (-.004, .050)], P['chrome'], 18, False); m.lathe(o, X, [(.001, .054), (.003, 0)], P['soot'], 16)
    for i in range(16): t = tau * (i + .5) / 16; m.bolt((w * .975, sin(t) * .474, cos(t) * .474), X, .012, P['steel'])
    m.lathe((0, 0, 0), X, [(.10, .16), (.185, .155), (.20, .14)], P['ink'], 30); m.lathe((0, 0, 0), X, [(.18, .142), (.204, .136), (.206, 0)], P['emblem'], 30)
    return m.build('WheelR')


def cycle():
    """Front wheel, off a bicycle. Outside is +X."""
    m = Mesh(); R = FR
    n, rad, tr = 48, R - .030, .030
    def torus(rad, a, b, mt, k=8, x=0):
        i0 = len(m.v)
        for i in range(n):
            t = tau * i / n
            for j in range(k): f = tau * j / k; m.v.append(V((x + a * sin(f), (rad + b * cos(f)) * sin(t), (rad + b * cos(f)) * cos(t))))
        for i in range(n):
            for j in range(k): m.face([i0 + i * k + j, i0 + i * k + (j + 1) % k, i0 + (i + 1) % n * k + (j + 1) % k, i0 + (i + 1) % n * k + j], mt)
    torus(rad, .034, .030, P['tire'], 10); torus(rad - .010, .037, .010, P['cream'], 8); torus(rad - .036, .022, .012, P['chrome'], 8)
    for i in range(26): t = tau * i / 26; m.box((0, sin(t) * (R - .001), cos(t) * (R - .001)), (.012 if i % 2 else .026, .010, .004), P['tire'], .002, Matrix((X, V((0, cos(t), -sin(t))), V((0, sin(t), cos(t))))).transposed())
    for i in range(20):
        t = tau * i / 20; e = (1 if i % 4 < 2 else -1) * .62; s = 1 if i % 2 else -1; m.tube([(s * .040, sin(t + e) * .034, cos(t + e) * .034), (s * .008, sin(t) * (rad - .038), cos(t) * (rad - .038))], .0042, P['steel'], 5)
    m.lathe((0, 0, 0), X, [(-.075, 0), (-.072, .018), (-.052, .020), (-.050, .042), (-.038, .042), (-.034, .024), (.034, .024), (.038, .042), (.050, .042), (.052, .020), (.080, .018), (.085, 0)], P['chrome'], 16)
    for t in (.6, .6 + pi): c = V((0, sin(t) * .20, cos(t) * .20)); m.box(c, (.013, .026, .052), P['reflect'], .006, Matrix((X, V((0, cos(t), -sin(t))), V((0, sin(t), cos(t))))).transposed())
    t = 2.2; m.tube([(0, sin(t) * (rad - .04), cos(t) * (rad - .04)), (0, sin(t) * (rad - .085), cos(t) * (rad - .085))], .007, P['pink'], 6)
    return m.build('WheelF')


def caliper_f():
    """Steers with the front wheel but doesn't spin. A playing card in the spokes makes it sound faster."""
    m = Mesh(); I = P['ink']
    m.lathe((0, 0, 0), X, [(-.135, .036), (-.130, .044), (-.090, .044), (-.082, .030), (-.078, .0)], I, 14); m.tube([(-.115, 0, -.05), (-.115, 0, .08)], .022, P['chrome'], 10)
    m.tube(curve([(-.115, .0, .05), (-.112, .10, .20), (-.105, .20, .30), (-.075, .25, .345)], 4), .013, P['pink'], 7); m.tube([(-.075, .25, .345), (.06, .262, .352)], .011, P['pink'], 6)
    rows = [[V((x * (1 - .25 * abs(i - 4) / 4 * .5), sin(t) * r_, cos(t) * r_)) for x, r_ in ((-.055, FR + .028), (-.03, FR + .046), (0, FR + .052), (.03, FR + .046), (.055, FR + .028))] for i, t in enumerate(np.linspace(-.05, 1.25, 9))]; m.sheet(rows, P['pink'], .007)
    # clothes peg and card
    m.box((-.082, .165, .235), (.030, .014, .044), P['wood'], .006, (.7, 0, 0)); m.box((-.046, .150, .205), (.050, .003, .052), P['card'], .001, (.9, 0, .1)); m.ball((-.05, .146, .206), (.017, .005, .017), P['pink'], 8, 5, (.9, 0, .1))
    return m.build('CaliperF')


def caliper_r():
    m = Mesh(); m.lathe((0, 0, 0), X, [(-.28, .10), (-.20, .14), (-.05, .14), (.06, .11)], P['ink'], 18); m.lathe((0, 0, 0), X, [(-.215, .295), (-.21, .305), (-.18, .305), (-.175, .295)], P['steel'], 32); m.box((-.195, .20, .20), (.045, .075, .075), P['yellow'], .02, (-.78, 0, 0)); return m.build('CaliperR')


def axles():
    m = Mesh(); q = curve([(-.70, 0, 0), (-.52, 0, 0), (-.40, 0, -.055), (-.2, 0, -.068), (0, 0, -.068), (.2, 0, -.068), (.40, 0, -.055), (.52, 0, 0), (.70, 0, 0)], 3); m.tube(q, .026, P['chrome'], 10)
    for s in (-1, 1):
        m.lathe((s * .665, 0, -.045), Z, [(0, .036), (.09, .036)], P['ink'], 12); b = SB['F'] - V((0, FY, FR)); m.box((s * b.x, b.y, b.z - .015), (.030, .035, .028), P['ink'], .008); b = LB['F'] - V((0, FY, FR)); m.box((s * b.x, .04, -.018), (.026, .055, .026), P['ink'], .008)
    m.tube([(-.60, .10, -.055), (.60, .10, -.055)], .012, P['yellow'], 7); f = m.build('AxleF')
    m = Mesh(); m.lathe((0, 0, 0), X, [(-.80, .058), (-.60, .062), (-.20, .072), (-.13, .13), (.13, .13), (.20, .072), (.60, .062), (.80, .058)], P['ink'], 18); m.ball((0, 0, 0), (.175, .19, .19), P['ink'], 22, 11)
    m.lathe((0, .11, 0), Y, [(0, .165), (.022, .165), (.036, .150), (.058, .10), (.070, .05), (.072, 0)], P['chrome'], 24)
    for i in range(10): t = tau * i / 10; m.bolt((sin(t) * .150, .137, cos(t) * .150), Y, .011, P['steel'])
    m.lathe((0, -.02, -.02), HA - HB, [(.10, .11), (.17, .085), (.19, .07)], P['ink'], 14)
    for s in (-1, 1): b = SB['R'] - V((0, RY, RR)); m.box((s * b.x, b.y * .6, b.z - .01), (.045, .055, .05), P['pink'], .012); b = LB['R'] - V((0, RY, RR)); m.box((s * b.x, b.y * .6, b.z * .6), (.04, .05, .075), P['pink'], .012)
    return f, m.build('AxleR')


def eye(e): return (SA[e] - SB[e]).length


def shock():
    """Three parts that share one line. Local -Z runs from the top eye to the bottom eye. Front and back use the same."""
    L = eye('F'); m = Mesh(); a, b, n, tr = .045, L - .055, 6.5, 12
    m.tube([V((.052 * cos(tau * i / tr), .052 * sin(tau * i / tr), -(a + (b - a) * i / (n * tr)))) for i in range(int(n * tr) + 1)], .0135, P['yellow'], 6, axis=Z); sp = m.build('Spring')
    m = Mesh(); m.lathe((0, 0, 0), -Z, [(-.035, 0), (-.03, .024), (.20, .026), (.21, .032), (.255, .032), (.26, .02)], P['ink'], 14); m.lathe((0, 0, 0), -Z, [(.020, .026), (.022, .066), (.040, .066), (.044, .026)], P['chrome'], 16, closed=True); tp = m.build('ShockTop')
    m = Mesh(); m.lathe((0, 0, 0), Z, [(-.02, .02), (.0, .024), (.03, .017), (L - .15, .017), (L - .148, 0)], P['chrome'], 10); m.lathe((0, 0, 0), Z, [(.022, .02), (.024, .066), (.042, .066), (.046, .02)], P['chrome'], 16, closed=True); rd = m.build('ShockRod'); return sp, tp, rd


def bar_part(name, L, r, mt):
    m = Mesh(); m.tube([(0, 0, -.03), (0, 0, -.07), (0, 0, -L + .07), (0, 0, -L + .03)], [r * .7, r, r, r * .7], mt, 10)
    for z in (0, -L): m.lathe((-.030, 0, z), X, [(0, r * 1.5), (.06, r * 1.5)], P['ink'], 12)
    return m.build(name)


def boot():
    L = (HA - HB).length; m = Mesh(); prof = [(-.03, .06)]
    for i in range(5): z = L * i / 5; prof += [(z + .004, .075), (z + L * .10, .092)]
    m.lathe((0, 0, 0), -Z, prof + [(L, .07)], P['rubber'], 16); return m.build('Shaft')


# ------------------------------------------------------------------ racks. Each only shows while a weapon stands on it
RACK = {  # middle of the tray, half width and half depth, and where its legs hold on
    'Nose': (V((0, -2.10, .875)), (.29, .27), [(s * .150, y, .70 + .02 * (y > -2.1)) for s in (-1, 1) for y in (-2.28, -1.95)]),
    'Cowl': (V((0, -1.46, .985)), (.27, .24), [(s * .215, y, .80 + .03 * (y > -1.4)) for s in (-1, 1) for y in (-1.60, -1.36)]),
    'Front': (V((.98, -1.52, .42)), (.30, .30), [(.225, -1.70, .43), (.280, -1.36, .39), (.245, -1.54, .62)]),
    'Side': (V((.98, -.54, .42)), (.30, .30), [(.375, -.74, .32), (.375, -.34, .32), (.385, -.54, .58)]),
    'Pipe': (V((1.04, .42, .42)), (.30, .28), [(.405, .24, .33), (.405, .58, .33)]),
    'Rear': (V((1.06, 1.62, 1.95)), (.31, .30), [(.345, 1.775, 1.02), (.40, 1.775, 1.235), (.345, 1.95, .40)])}


def rack(name):
    m = Mesh(); c, (w, h), legs = RACK[name]; n = 5
    for i in range(n): m.box(c + V((0, h * (-.82 + 1.64 * i / (n - 1)), -.014)), (w - .012, h * .145, .012), P['wood'], .006)
    for x in (-.62, .62): m.tube([c + V((x * w, -h, -.040)), c + V((x * w, h, -.040))], .016, P['ink'], 8)
    m.tube(curve([c + V((sx * w * a, sy * h * b, .036)) for sx, sy, a, b in ((1, -1, 1, .8), (1, 1, 1, .8), (1, 1, .8, 1), (-1, 1, .8, 1), (-1, 1, 1, .8), (-1, -1, 1, .8), (-1, -1, .8, 1), (1, -1, .8, 1))], 2, True), .012, P['chrome'], 7, closed=True)
    for sx in (-1, 1):
        for sy in (-1, 1): m.tube([c + V((sx * w * .62, sy * h * .97, -.04)), c + V((sx * w * .80, sy * h * .99, .036))], .009, P['chrome'], 6)
    for i, p in enumerate(legs):
        p = V(p); e = c + V((max(-w * .62, min(w * .62, p.x - c.x)), max(-h * .8, min(h * .8, p.y - c.y)), -.045)); k = (p + e) / 2
        if name == 'Rear': q = curve([p, (.50, 1.79 - .05 * i, 1.55), (.58, 1.74 - .10 * i, 1.875), e], 5)
        else: q = [p, k + V((0, 0, -.03 if name in ('Front', 'Side', 'Pipe') and i < 2 else 0)), e]
        if name == 'Rear' and i == 2: continue
        m.tube(q, .019, P['yellow'] if i % 2 else P['ink'], 8); m.ball(p, .032, P['chrome'], 10, 6)
    return m.build('Rack_' + name)


def parts():
    paints(); sh = shell(); d = details(tree(sh)); f, r = axles(); sp, tp, rd = shock()
    A = dict(Body=join('Body', [sh, d]), Cockpit=cockpit(), Engine=engine(), Blower=blower(), SunHat=sunhat(), Umbrella=make_umbrella())
    R = dict(WheelF=cycle(), WheelR=slick(), CaliperF=caliper_f(), CaliperR=caliper_r(), AxleF=f, AxleR=r, Spring=sp, ShockTop=tp, ShockRod=rd, LinkF=bar_part('LinkF', (LA['F'] - LB['F']).length, .019, P['chrome']), LinkR=bar_part('LinkR', (LA['R'] - LB['R']).length, .026, P['yellow']), Shaft=boot(), **{'Rack' + k: rack(k) for k in RACK})
    for o in [*A.values(), *R.values()]: print('RESULT', o.name, tri_count(o))
    return A, R
