"""DODGY, the bumper car. Forward is -Y, metres, origin on the ground between the axles, at normal ride height.
Builds every part once, where it belongs. package.py bakes the paint, place.py puts the copies in place."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

C = V((0, 0, -.16))                      # the buggy's cockpit, moved down. Nothing else about it changes
AY, WX, WR, WW = .76, .56, .28, .10      # wheels: distance to the axles, centre x, radius, half width. They hide inside the ring
UP, DN, LOCK = .09, .13, 24              # travel from normal ride height, steering in degrees
RA, RB, RN = .985, 1.285, 3.0            # the ring's own line: half width, half length and how square it is
TX, TZ, RZ = .215, .225, .535            # the rubber: thickness outwards, half height, height of its middle
POLE = V((.60, .73, 1.10)); JOINT = V((.60, .73, 2.50)); TIP = V((.60, 1.04, 2.93)); HAT = V((.49, .21, 2.24)); HATR = .47
BELL = V((.49, .21, 2.115)); LAMP = V((0, -1.16, .985))
P = {}; HERO = os.path.join(ART, 'hero-buggy', 'buggy.blend')


def paints():
    def add(k, *a, **q): P[k] = Paint('BC ' + k, *a, **q); return P[k]
    t = add('tub', 'c4102c', .20, wear=.5, wear_col='ff9a86', grain=.45, shade=(.55, 1.05, '6a0a2c', .55)); glitter(t); below(t, .93, .700, .600)
    for s, im, r in ((1, 'bolt_l', Y), (-1, 'bolt_r', -Y)):
        t.decal(im, projector('bs%d' % s, (s * .88, -.02, .905), r, V((-s * .5, 0, 1)), 1.02, .299, .6), .2)
    t.decal('dodgy', projector('do', (-.06, .86, 1.1), -X, -Y, .86, .270, .6), .55)
    t.decal('seven', projector('se', (-.47, -.84, 1.1), X, Y, .30, .30, .6), .5)
    add('cream', 'fff0d2', .36, wear=.4, wear_col='c9a878', grain=.4)
    add('mint', '7fe0bf', .36, wear=.45, wear_col='e4fff4', grain=.45)
    add('red', 'd1172f', .32, wear=.4, wear_col='ff9a86', grain=.4)
    add('gold', 'ffb021', .26, .55, wear=.45, wear_col='fff0bd', grain=.55)
    add('navy', '1a2c4a', .42, .2, wear=.8, wear_col='8fa6b8', grain=.6)
    add('dark', '141a26', .7, wear=.25, wear_col='3d4a60', grain=.4)
    add('steel', 'b9c3c9', .28, .85, wear=.4, grain=.5)
    add('chrome', 'e3eaec', .12, .95, wear=.15, grain=.2)
    add('ringb', '191b22', .46, wear=.75, wear_col='6d6a6c', grain=.7, bump=.10, bump_scale=30, shade=(.30, .50, '5b4636', .35))
    add('ringc', 'f4deb4', .50, wear=.8, wear_col='b39470', grain=.55, bump=.10, bump_scale=30, shade=(.30, .52, '9c7c56', .5))
    r = add('tire', '24272f', .84, wear=.8, wear_col='75685a', grain=.7, bump=.15, bump_scale=22, shade=(0, .25, '6a543f', .0))
    r.decal('sidewall', projector('sw', (WX + WW, -AY, WR), Y, Z, .60, .60, .10), .55)
    e = add('emblem', 'd1172f', .35, wear=.2); e.decal('emblem', projector('em', (WX + WW, -AY, WR), Y, Z, .20, .20, .3), .4)
    add('plate', 'fff0d2', .5, wear=.3).decal('plate', projector('p', (0, 1.24, .915), -X, V((0, -.12, 1)), .44, .209, .4), .4)
    add('ticket', 'fff0d2', .7, wear=0, grain=.1).decal('ticket', projector('ti', (.46, -.84, 1.1), X, Y, .235, .125, .4), .3)
    add('coin', '14233b', .4, wear=.2, grain=.2).decal('coin', projector('co', (.405, -.29, .895), -X, Z, .158, .113, .10), .4)
    add('seat', '3fae92', .55, wear=.4, wear_col='a9f0da', grain=.6, bump=.08, bump_scale=40)
    add('belt', 'ffae1c', .7, wear=.4, grain=.5)
    badge = add('badge', '14233b', .4, wear=0, grain=.2)
    for i, x in enumerate((.296, -.296)): badge.decal('emblem', projector('b%d' % i, C + V((x, .275, 1.551)), X, V((0, .18, 1)), .125, .125, .1), .3)
    badge.decal('emblem', projector('b3', C + V((-.299, -.066, 1.148)), -X, V((0, -.5, .87)), .092, .092, .12), .3)
    dial = add('dial', '14233b', .35, wear=0, grain=.1)
    for i, x in enumerate((-.35, -.164, .047, .19)): dial.decal('gauge%d' % i, projector('g%d' % i, C + V((x, -.30, 1.059)), -X, Z, .138, .138, .1), .3)
    add('wood', 'c98a4a', .62, wear=.5, wear_col='f2cf98', grain=1.1, bump=.12, bump_scale=18)
    add('soot', '1c1a1e', .8, wear=0)
    for q in list(P.values()): P[q.name[3:]] = q.finish()
    P['lamp'] = glow('Bumper | Lamp', 'ffe9b0', 2.2); P['red_l'] = glow('Bumper | Tail lamps', 'ff1508', 1.1); P['bulb_a'] = glow('Bumper | Bulbs A', 'ffb52a', 2.4); P['bulb_b'] = glow('Bumper | Bulbs B', '7dffd0', 1.7)
    return P


def below(p, z, x, y):
    """Dark inside the hole, below a clean line."""
    sp = p.n('ShaderNodeSeparateXYZ'); p.L(p.pos, sp.inputs[0]); a = p.math('MULTIPLY', p.math('LESS_THAN', p.math('ABSOLUTE', sp.outputs[0]), x), p.math('LESS_THAN', p.math('ABSOLUTE', p.math('ADD', sp.outputs[1], .04)), y)); p.color = p.mix(p.math('MULTIPLY', a, p.math('LESS_THAN', sp.outputs[2], z)), p.color, rgb('141a26'))


def glitter(p):
    """Flakes in the lacquer: small cells, one in three bright, each with its own strength."""
    for scale, share, col, much in ((150, .66, (1, .50, .42, 1), .75), (75, .86, (1, .78, .50, 1), .8)):
        v = p.n('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = scale; p.L(p.pos, v.inputs['Vector']); sp = p.n('ShaderNodeSeparateColor'); p.L(v.outputs['Color'], sp.inputs[0])
        on = p.math('GREATER_THAN', sp.outputs[0], share); near = p.math('LESS_THAN', v.outputs['Distance'], .42)
        p.color = p.mix(p.math('MULTIPLY', p.math('MULTIPLY', on, near), p.math('MULTIPLY', sp.outputs[1], much)), p.color, col)


# ------------------------------------------------------------------ the ring
def line(a, b, n=720):
    """The ring's line seen from above: points, outward directions and distance along it, evenly spaced."""
    t = np.linspace(0, tau, 40001)[:-1]; pw = lambda q, e: np.sign(q) * np.abs(q) ** e
    p = np.stack([a * pw(np.cos(t), 2 / RN), b * pw(np.sin(t), 2 / RN)], 1); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[p, p[:1]], axis=0), axis=1))]
    s = np.arange(n) / n * d[-1]; q = np.stack([np.interp(s, d, np.r_[p[:, i], p[0, i]]) for i in (0, 1)], 1); g = np.roll(q, -1, 0) - np.roll(q, 1, 0); g /= np.linalg.norm(g, axis=1, keepdims=True)
    return q, np.stack([g[:, 1], -g[:, 0]], 1), s


BLOCKS = 22


def section(n=17):
    """The rubber cut through: fat and round outside, flat where it is bolted to the tub. (outwards, up)"""
    o = [(TX * abs(cos(t)) ** .86, TZ * math.copysign(abs(sin(t)) ** .86, sin(t))) for t in np.linspace(-pi / 2, pi / 2, n)]
    return o + [(-.055, TZ * .93), (-.088, TZ * .66), (-.080, .115), (-.004, .100), (-.004, -.13)]


def ring():
    m = Mesh(); sec = section(); k = len(sec); N = 1760; q, nn, _ = line(RA, RB, N); per = N // BLOCKS; cuts = (0, .035, .085, .25, .5, .75, .915, .965); rows = []
    for b in range(BLOCKS):
        for c in cuts:
            i = int(round((b + c) * per)) % N; e = min(c, 1 - c); g = .905 if c == 0 else .972 if e < .05 else 1.0 + .016 * sin(pi * c); f = len(m.v)
            for x, z in sec: x = x * g if x > 0 else x; z = z * (g if x > -.02 else 1); m.v.append(V((q[i, 0] + nn[i, 0] * x, q[i, 1] + nn[i, 1] * x, RZ + z)))
            rows.append((f, b))
    L = len(rows)
    for i, (f, b) in enumerate(rows):
        g = rows[(i + 1) % L][0]
        for j in range(k): m.face((f + j, g + j, g + (j + 1) % k, f + (j + 1) % k), P['ringc' if b % 2 else 'ringb'])
    ob = m.build('Ring'); me = ob.data
    if sum((p.normal.x * p.center.x + p.normal.y * p.center.y) for p in me.polygons if p.center.z < RZ + .05 and p.center.z > RZ - .05 and abs(p.center.x) > RA + .05) < 0: me.flip_normals()
    return ob


SHAPES = {'Squash_Front': (0, -1), 'Squash_Back': (0, 1), 'Squash_Left': (1, 0), 'Squash_Right': (-1, 0), 'Puffed': None}      # left is the car's own left, +X


def ring_shape(co, kind):
    """Where every point of the ring goes in one of its shapes. Works for any mesh of it, so the lighter ones get exactly the same shapes."""
    co = np.asarray(co, float); q, nn, _ = line(RA, RB, 1440); i = np.argmin(((co[:, None, :2] - q[None]) ** 2).sum(2), 1); off = ((co[:, :2] - q[i]) * nn[i]).sum(1); dz = co[:, 2] - RZ; out = co.copy(); o = np.clip(off / TX, 0, 1.05); w0 = np.clip(o * 1.6 + .25, 0, 1)
    if kind == 'Puffed':
        out[:, :2] += nn[i] * (np.maximum(off, 0) * .44)[:, None]; low = dz < 0; out[:, 2] = RZ + dz * np.where(low, 1 + .27 * w0, 1 + .30 * w0); return out
    d = np.array(SHAPES[kind], float); far = abs(d @ (RA, RB)) + TX; deep = co[:, :2] @ d; wall = far - .19; s = np.maximum(deep - wall + .05, 0); push = np.where(s > 0, s - .05 * (1 - np.exp(-s / .05)), 0)           # everything past the wall lies flat on it, with a soft shoulder
    out[:, :2] -= d[None] * push[:, None]; side = np.array((d[1], d[0])); w = np.clip((deep - (wall - .40)) / .40, 0, 1); w = w * w * (3 - 2 * w); out[:, 2] = RZ + dz * (1 + .27 * w * w0)
    along = co[:, :2] @ side; out[:, :2] += side[None] * (along * .035 * w * w0)[:, None]; return out


def ring_keys(ob):
    me = ob.data; co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); ob.shape_key_add(name='Basis', from_mix=False)
    for k in SHAPES: b = ob.shape_key_add(name=k, from_mix=False); b.data.foreach_set('co', ring_shape(co, k).astype(np.float32).ravel()); b.slider_max = 1; b.value = 0
    return ob


# ------------------------------------------------------------------ the tub
HULL = np.array([(.29, .70, .98), (.33, .86, 1.15), (.38, .945, 1.245), (.44, .968, 1.268), (.60, .968, 1.268), (.625, .90, 1.20), (.70, .888, 1.188), (.80, .888, 1.188), (.88, .897, 1.197), (.96, .880, 1.165), (1.03, .835, 1.09), (1.09, .770, .985), (1.16, .640, .82), (1.24, .43, .55)])
TOP = np.array(curve([(-1.30, .92), (-1.12, .99), (-.92, 1.075), (-.70, 1.150), (-.50, 1.115), (-.28, 1.02), (0, .985), (.25, 1.0), (.46, 1.075), (.62, 1.125), (.80, 1.115), (1.0, 1.05), (1.15, .97), (1.30, .88)], 6))


def well(Q, e, m=.03):
    """Everything a tyre can reach: full travel at every steering angle."""
    x, y, z = Q; x = np.abs(x) - F(WX); y = y - F((-1 if e == 'F' else 1) * AY); d = None; dz = z - np.clip(z, F(WR - DN), F(WR + UP))
    for a in (np.linspace(-LOCK, LOCK, 9) if e == 'F' else (0,)):
        c, n = cos(radians(a)), sin(radians(a)); u, v = x * F(c) + y * F(n), y * F(c) - x * F(n); r = np.sqrt(v * v + dz * dz) - F(WR + m - .05); b = np.abs(u) - F(WW + m - .05)
        q = np.sqrt(np.maximum(r, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(r, b), 0) - F(.05); d = q if d is None else np.minimum(d, q)
    return d


def tub_field(Q):
    x, y, z = Q; hw, hl = [np.interp(z, HULL[:, 0], HULL[:, i]).astype(F) for i in (1, 2)]; rho = ((np.abs(x) / hw) ** 3 + (np.abs(y) / hl) ** 3) ** F(1 / 3); d = (rho - 1) * hw
    return smax(smax(d, z - np.interp(y, TOP[:, 0], TOP[:, 1]).astype(F), F(.09)), F(.29) - z, F(.05))


tub_field.box = (np.array((-1.0, -1.30, .28)), np.array((1.0, 1.30, 1.20)))
RIM_Y0, RIM_Y1, RIM_X = -.640, .555, .640          # the hole you climb in through


def hole_rho(x, y): return ((np.abs(x) / F(RIM_X)) ** 5 + (np.abs(y - F((RIM_Y0 + RIM_Y1) / 2)) / F((RIM_Y1 - RIM_Y0) / 2)) ** 5) ** F(.2)


def shell():
    def twin(a): f = lambda Q: a((np.abs(Q[0]), Q[1], Q[2])); f.box = (np.array((-a.box[1][0], a.box[0][1], a.box[0][2])), a.box[1]); return f
    def pit(Q): return smax((hole_rho(Q[0], Q[1]) - 1) * F(.60), F(.690) - Q[2], F(.03))
    pit.box = (np.array((-.66, -.66, .66)), np.array((.66, .58, 1.4)))
    nose = ell((0, -1.02, .985), (.262, .24, .245)); H = .0135
    prims = [('+', tub_field, 0), ('+', nose, .11), ('+', twin(ell((.43, 1.10, .925), (.135, .13, .125))), .06), ('+', twin(ell((.545, -1.01, .865), (.085, .13, .08))), .05), ('+', rbox((0, 1.165, .915), (.245, .06, .125), .04), .05),
             ('-', lambda Q: well(Q, 'F'), .02), ('-', lambda Q: well(Q, 'R'), .02), ('-', pit, .045), ('-', rbox((0, .035, .60), (.615, .435, .285), .05), .02),
             ('-', cyl((LAMP.x, LAMP.y - .06, LAMP.z), 1, .200, .10, .02), .015)]
    ax, d = sculpt(prims, np.array((-1.03, -1.36, .24)), np.array((1.03, 1.36, 1.30)), H); ob = field_mesh('shell', ax, d, 24000, P['tub'])
    me = ob.data; me.materials.append(P['dark'])
    for f in me.polygons:          # behind the ring and in the wells it is plain black
        if f.center.z < .655: f.material_index = 1
    return ob


def tree(ob):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get())


def details(T):
    m = Mesh(); G, N, K = P['gold'], P['navy'], P['chrome']
    def down(x, y): h = T.ray_cast(V((x, y, 1.6)), -Z); return h[0], h[1]
    def out(x, y, z): d = V((x / 1.0, y / 1.3, 0)).normalized(); h = T.ray_cast(V((x, y, z)) + d * .8, -d); return h[0], h[1]
    # gold trim: where the tub meets the ring, and around the hole
    q, nn, _ = line(.905, 1.205, 88); m.tube([(a, b, .785) for a, b in q], (.024, .030), G, 8, axis=Z, closed=True)
    rim = []
    for i in range(72):
        t = tau * i / 72; pw = lambda a: math.copysign(abs(a) ** .4, a); x, y = RIM_X * 1.035 * pw(cos(t)), (RIM_Y0 + RIM_Y1) / 2 + (RIM_Y1 - RIM_Y0) / 2 * 1.035 * pw(sin(t)); p, _n = down(x, y); rim.append(p + V((0, 0, .004)))
    z = np.array([p.z for p in rim]); z = (np.roll(z, 1) + z * 2 + np.roll(z, -1)) / 4; rim = [V((p.x, p.y, a)) for p, a in zip(rim, z)]; m.tube(rim, .027, G, 8, axis=Z, closed=True)
    # one big happy headlight, half asleep
    L = LAMP; m.lathe(L, -Y, [(-.03, .205), (.02, .218), (.085, .226), (.118, .222), (.126, .208), (.110, .192), (.070, .180), (.066, .150)], K, 40, False); m.lathe(L, -Y, [(.055, .186), (.080, .178), (.098, .150)], P['cream'], 36, False); m.lathe(L, -Y, [(.096, .152), (.104, .150), (.108, .143), (.104, .138)], P['gold'], 32, False)
    m.lathe(L, -Y, [(.094, .142), (.118, .110), (.130, .060), (.133, 0)], P['lamp'], 32, False)
    lid = []
    for i in range(9):
        a = radians(24 + 66 * i / 8); lid.append([L + V((cos(b) * .234 * cos(a), -.060 - (.234 * cos(a) * sin(b)) * .62, .234 * sin(a) + .010 * cos(b))) for b in np.linspace(radians(-14), radians(194), 23)])
    m.sheet(lid, P['tub'], .016); m.tube(lid[0], .015, G, 7)
    for s in (-1, 1):          # little amber lamps, tail lamps
        p = V((s * .545, -1.135, .865)); d = V((s * .18, -1, .04)); m.lathe(p, d, [(-.05, .068), (.0, .070), (.018, .062), (.012, .054)], K, 18, False); m.lathe(p, d, [(0, .056), (.030, .044), (.040, 0)], P['bulb_a'], 16, False)
        p = V((s * .43, 1.215, .925)); d = V((s * .22, 1, .05)); m.lathe(p, d, [(-.07, .112), (.0, .118), (.030, .108), (.022, .092)], G, 26, False); m.lathe(p, d, [(.0, .095), (.035, .084), (.056, .05), (.062, 0)], P['red_l'], 22, False)
        for i in range(3): m.lathe(p, d, [(.052 - .010 * i, .034 + .026 * i), (.060 - .012 * i, .038 + .026 * i), (.050 - .014 * i, .043 + .026 * i)], P['red_l'], 20, False)
    R = Matrix.Rotation(radians(-6.8), 3, 'X'); m.box((0, 1.238, .915), (.226, .012, .110), P['plate'], .008, R)
    for sx in (-1, 1):
        for sz in (-1, 1): m.bolt(V((0, 1.238, .915)) + R @ V((sx * .200, .012, sz * .086)), Y, .013, P['steel'])
    # fairground bulbs around the back
    q, _n, _s = line(.790, 1.055, 34); k = 0
    for x, y in q:
        if y < -.02 or (V((x, y)) - V((POLE.x, POLE.y))).length < .16: continue
        p, u = down(x, y); k += 1
        m.lathe(p, u, [(-.02, .046), (.010, .046), (.018, .034)], G, 12); m.lathe(p, u, [(.012, .026), (.030, .040), (.050, .040), (.070, .026), (.078, 0)], P['bulb_a' if k % 2 else 'bulb_b'], 12, False)
    # handles, a step plate on each side, bolts that hold the ring
    for s in (-1, 1):
        a, _u = down(s * .755, -.16); b, _u = down(s * .755, .30); h = .085; m.tube(curve([a - Z * .02, a + V((0, .012, h * .7)), a + V((0, .07, h)), b + V((0, -.07, h)), b + V((0, -.012, h * .7)), b - Z * .02], 4), .017, K, 9)
        for p in (a, b): m.lathe(p, Z, [(-.01, .036), (.012, .036), (.020, .024)], K, 14)
    # socket of the pole
    p, u = down(POLE.x, POLE.y); m.lathe(p - Z * .03, Z, [(0, .135), (.045, .130), (.060, .105), (.075, .070), (.13, .062), (.135, .045)], G, 26)
    for i in range(6): t = tau * i / 6; m.bolt(p + V((cos(t) * .108, sin(t) * .108, .018)), Z, .013, P['steel'])
    pts = [down(.50, .62)[0], V((.52, .66, 1.17)), V((.545, .695, 1.18)), V((.585, .72, 1.14))]; m.tube(curve([pts[0] - Z * .02, *pts[1:]], 4), .011, P['soot'], 6)
    # someone's ticket, still stuck to the hood
    m.sheet([[down(.46 + x, -.84 + y)[0] + V((0, 0, .007 + .022 * max(0, x) / .118 * max(0, y) / .063)) for x in np.linspace(-.118, .118, 13)] for y in np.linspace(-.063, .063, 7)], P['ticket'], .003)
    return m.build('details')


# ------------------------------------------------------------------ the cockpit
def cockpit():
    """The buggy's own seats, wheel, dash and belts, so every driver has the same room."""
    with bpy.data.libraries.load(HERO) as (a, b): b.objects = ['Flight deck']
    ob = b.objects[0]; bpy.context.scene.collection.objects.link(ob)
    MAP = {'03': 'navy', '13': 'seat', '12': 'cream', '05': 'navy', '07': 'soot', '14': 'belt', '04': 'steel', '10': 'red', '20': 'badge', '21': 'dial', '06': 'chrome', '08': 'gold'}
    me = ob.data; ks = [m_.name[:2] for m_ in me.materials]; idx = [p.material_index for p in me.polygons]; me.materials.clear(); names = sorted(set(MAP.values()))
    for k in names: me.materials.append(P[k])
    me.polygons.foreach_set('material_index', [names.index(MAP[ks[i]]) for i in idx]); me.transform(ob.matrix_world); ob.matrix_world = Matrix.Identity(4)
    g = ob.vertex_groups.new(name='far'); g.add([v.index for v in me.vertices if v.co.x > .02 and v.co.y > -.25], 1, 'REPLACE'); d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = .74; d.vertex_group = 'far'; d.vertex_group_factor = 1
    bake_mods(ob); ob.vertex_groups.clear(); ob.data.transform(Matrix.Translation(C)); ob.name = 'deck'; m = Mesh(); c = lambda *p: tuple(C + V(p))
    m.tube([c(-.600, .49, 1.192), c(.600, .49, 1.192)], .038, P['chrome'], 10)
    for j in (-1, 1):
        for k in (-1, 1): m.box(c(j * .296 + k * .109, .49, 1.26), (.033, .05, .10), P['belt'], .008, (-.45, 0, 0))
    # the coin box: one coin, one ride
    b = V((.405, -.318, .895)); m.box(b, (.088, .032, .064), P['coin'], .010); m.box(b + V((0, .020, -.086)), (.060, .030, .026), P['gold'], .008); m.box(b + V((0, .052, -.086)), (.040, .004, .014), P['soot'], .002)
    m.box(b + V((0, 0, .080)), (.092, .036, .015), P['gold'], .010); m.box(b + V((0, .004, .098)), (.030, .005, .004), P['soot'], .001); m.lathe(b + V((0, .004, .092)), Y, [(-.004, .030), (.004, .030)], P['gold'], 20)
    return join('Cockpit', [ob, m.build('trim')])


# ------------------------------------------------------------------ the pole
def candy(m, pts, r, a, b, n=12, pitch=.30):
    """A round bar with a painted spiral: the edges of its faces wind around it, so the stripes stay clean. pitch is metres for one turn."""
    pts = [V(p) for p in pts]; rings = []; u = X.copy(); way = 0
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); v = d.cross(u).normalized(); u = v.cross(d).normalized(); way += (p - pts[i - 1]).length if i else 0; k = len(m.v)
        for j in range(n): t = tau * (j / n + way / pitch); m.v.append(p + (u * cos(t) + v * sin(t)) * r)
        rings.append(k)
    for f, g in zip(rings, rings[1:]):
        for j in range(n): m.face((f + j, f + (j + 1) % n, g + (j + 1) % n, g + j), P[a if j < n / 2 else b])


def coil(m, a, b, r, w, turns, mt, n=12, k=6):
    a, b = V(a), V(b); L = (b - a).length; N = int(turns * n); m.tube([a + (b - a) * (i / N) + V((r * cos(tau * i / n), r * sin(tau * i / n), 0)) for i in range(N + 1)], w, mt, k, axis=Z)


def pole():
    m = Mesh(); p = POLE; G = P['gold']; coil(m, p + Z * .055, p + Z * .20, .056, .0155, 5, P['steel']); m.lathe(p, Z, [(-.02, .036), (.21, .036)], P['dark'], 12); m.lathe(p, Z, [(.195, .048), (.200, .066), (.225, .066), (.24, .048)], G, 20)
    z0, z1 = p.z + .22, JOINT.z - .03; candy(m, [(p.x, p.y, z0 + (z1 - z0) * i / 44) for i in range(45)], .038, 'cream', 'red')
    m.lathe(JOINT, Z, [(-.055, .046), (-.050, .062), (-.012, .062), (0, .050)], G, 20)
    # two arms that hold the hat
    h = HAT - Z * .055; d = (h - p); d.z = 0; d.normalize(); sd = V((-d.y, d.x, 0)); base = V((p.x, p.y, h.z))
    m.lathe(base, Z, [(-.06, .044), (-.055, .058), (.040, .058), (.045, .044)], G, 18); m.lathe(base - Z * .34, Z, [(-.035, .044), (-.030, .055), (.030, .055), (.035, .044)], G, 18)
    m.tube([base + d * .03, h + d * .02], .022, G, 9); m.tube(curve([base - Z * .34 + d * .03, base - Z * .28 + d * .16, base - Z * .10 + d * .32, h - Z * .01 + d * -.04], 4), .017, G, 8)
    m.tube(curve([p + V((.045, .02, .25)), p + V((.066, .02, .5)), p + V((.044, .02, .8)), p + V((.062, .02, 1.05)), p + V((.045, .02, 1.33))], 5), .009, P['soot'], 6)          # the wire
    return m.build('Pole')


def pole_top():
    m = Mesh(); a = JOINT; G = P['gold']; coil(m, a + Z * .005, a + Z * .16, .050, .014, 6, P['steel']); m.lathe(a, Z, [(-.01, .034), (.17, .034)], P['dark'], 12); m.lathe(a, Z, [(.155, .044), (.160, .058), (.185, .058), (.195, .044)], G, 18)
    c = curve([a + Z * .18, a + Z * .27, a + V((0, .035, .36)), a + V((0, .11, .415)), TIP - V((0, .045, .0))], 6); candy(m, c, .031, 'cream', 'red'); m.lathe(TIP - Y * .055, Y, [(-.02, .034), (-.015, .046), (.012, .046), (.02, .034)], P['steel'], 16)
    m.ball(TIP + Y * .02, .075, G, 22, 12); return m.build('PoleTop')


def hat():
    """The striped canopy, seen from below by everyone who gets hit. Its flat top is the rack for a weapon or a baby."""
    m = Mesh(); c = HAT; n, sub = 16, 4; N_ = n * sub; prof = [(.300, .055), (.375, .040), (.435, .005), (HATR, -.035)]; rows = []
    for r, z in prof: rows.append([c + V((r * cos(tau * i / N_), r * sin(tau * i / N_), z)) for i in range(N_ + 1)])
    for k in (.35, .7, 1):
        rows.append([c + V(((HATR + .012 * k) * cos(tau * i / N_), (HATR + .012 * k) * sin(tau * i / N_), -.035 - k * (.052 + .040 * abs(sin(pi * i / sub))))) for i in range(N_ + 1)])
    for j in range(n):
        m.sheet([[r[i] for i in range(j * sub, (j + 1) * sub + 1)] for r in rows], P['cream' if j % 2 else 'mint'], .010, P['cream'])
    m.lathe(c, Z, [(.030, .322), (.062, .330), (.074, .322), (.078, .300), (.074, 0)], P['navy'], 40, True)          # the flat top
    m.lathe(c, Z, [(-.028, HATR - .006), (-.022, HATR + .016), (-.036, HATR + .022), (-.046, HATR + .010)], P['gold'], 48, closed=True)
    m.tube([c + V((.335 * cos(tau * i / 40), .335 * sin(tau * i / 40), .112)) for i in range(40)], .011, P['gold'], 7, axis=Z, closed=True)
    for i in range(8): t = tau * (i + .5) / 8; q = c + V((.335 * cos(t), .335 * sin(t), 0)); m.tube([q + Z * .045, q + Z * .112], .009, P['gold'], 7)
    for i in range(4): t = tau * i / 4 + .4; m.bolt(c + V((.24 * cos(t), .24 * sin(t), .076)), Z, .015, P['steel'])
    for i in range(n):          # a bulb where two stripes meet
        t = tau * i / n; u = V((cos(t), sin(t), 0)); q = c + u * (HATR + .014) - Z * .036; m.lathe(q, u, [(-.012, .020), (.010, .020)], P['gold'], 10); m.lathe(q, u, [(.006, .016), (.020, .023), (.034, .020), (.045, 0)], P['bulb_a' if i % 2 else 'bulb_b'], 10, False)
    for i in range(8): t = tau * (i + .5) / 8; u = V((cos(t), sin(t), 0)); m.tube([c - Z * .050, c + u * .24 - Z * .022, c + u * (HATR - .03) - Z * .055], .008, P['gold'], 6)          # ribs
    m.lathe(c, Z, [(-.085, .030), (-.080, .046), (-.030, .050), (.03, .046)], P['gold'], 18); return m.build('Canopy')


def bell():
    """Hangs under the canopy from its own hook. Swings about BELL."""
    m = Mesh(); c = BELL; m.tube([c + V((.018 * cos(tau * i / 12), 0, .018 * sin(tau * i / 12) - .012)) for i in range(12)], .006, P['steel'], 6, axis=Y, closed=True)
    m.lathe(c - Z * .03, -Z, [(0, .012), (.005, .030), (.030, .050), (.075, .062), (.105, .078), (.122, .098), (.130, .100), (.128, .090), (.105, .068), (.03, .040)], P['gold'], 26); m.lathe(c - Z * .03, -Z, [(.092, .0755), (.100, .080), (.106, .079)], P['red'], 26, False)
    m.tube([c - Z * .06, c - Z * .165], .007, P['steel'], 6); m.ball(c - Z * .172, .026, P['steel'], 12, 7); return m.build('Bell')


# ------------------------------------------------------------------ the wheels
def wheel():
    """Outside is +X, centred on its hub."""
    m = Mesh(); w, r = WW, WR; ri = .168; T_ = P['tire']; G = P['gold']
    m.lathe((0, 0, 0), X, [(-w * .55, ri), (-w * .92, ri + .020), (-w, r * .78), (-w * .93, r * .91), (-w * .72, r * .965), (0, r * .975), (w * .72, r * .965), (w * .93, r * .91), (w, r * .78), (w * .92, ri + .020), (w * .55, ri)], T_, 40, False)
    for i in range(20):
        t = tau * i / 20
        for s in (-1, 1): a = t + s * tau / 80; m.box((s * w * .46, sin(a) * r * .966, cos(a) * r * .966), (w * .34, .026, r * .034), T_, .006, Matrix.Rotation(-a, 3, 'X') @ Matrix.Rotation(s * .35, 3, 'Z'))
    m.lathe((0, 0, 0), X, [(w * .5, ri + .004), (w * .86, ri + .006), (w * .90, ri - .006), (w * .55, ri - .022), (w * .30, .125), (w * .45, .10), (w * .72, .085)], G, 30, False)
    for i in range(5): t = tau * i / 5; m.lathe((w * .32, sin(t) * .128, cos(t) * .128), X, [(0, .017), (.012, .017), (.0125, 0)], P['soot'], 10)
    m.lathe((0, 0, 0), X, [(w * .55, .102), (w * .85, .098), (w * .98, .088), (w * 1.0, .080)], P['chrome'], 24, False); m.lathe((0, 0, 0), X, [(w * .99, .084), (w * 1.02, 0)], P['emblem'], 20)
    m.lathe((0, 0, 0), X, [(-w * .55, ri + .002), (-w * .2, .14), (-w * .1, .05), (-w * .1, 0)], P['dark'], 22); return m.build('Wheel')


def caliper():
    """Steers and rides with the wheel but does not spin."""
    m = Mesh(); m.lathe((0, 0, 0), X, [(-.126, .040), (-.118, .054), (-.075, .054), (-.045, .045)], P['navy'], 14); m.lathe((0, 0, 0), X, [(-.088, .118), (-.085, .124), (-.075, .124), (-.072, .118)], P['steel'], 22, closed=False); m.box((-.080, .095, .045), (.026, .030, .045), P['gold'], .010, (-.35, 0, 0)); return m.build('Caliper')


# ------------------------------------------------------------------ racks for weapons
# name: middle of the tray's top, half width and half depth, and where its tubes hold on to the tub. All are hidden until a part stands there
RACKS = {
    'Hood': ((0, -.80, 1.235), (.26, .20), [(.20, -.92, 1.05), (-.20, -.92, 1.05), (.21, -.70, 1.10), (-.21, -.70, 1.10)]),
    'Deck': ((-.05, .90, 1.185), (.29, .23), [(.12, 1.02, 1.03), (-.24, 1.02, 1.03), (.12, .76, 1.09), (-.24, .76, 1.09)]),
    'Back_L': ((.46, 1.62, 1.00), (.27, .24), [(.58, 1.02, .97), (.24, 1.12, .96)]), 'Back_R': ((-.46, 1.62, 1.00), (.27, .24), [(-.58, 1.02, .97), (-.24, 1.12, .96)]),
    'Side_L': ((1.16, .20, .98), (.24, .26), [(.82, .06, .94), (.82, .32, .94)]), 'Side_R': ((-1.16, .20, .98), (.24, .26), [(-.82, .06, .94), (-.82, .32, .94)]),
    'Rear_L': ((1.14, .82, .98), (.24, .26), [(.78, .66, .94), (.70, .90, .94)]), 'Rear_R': ((-1.14, .82, .98), (.24, .26), [(-.78, .66, .94), (-.70, .90, .94)]),
    'Front_L': ((1.10, -.86, .98), (.24, .26), [(.78, -.62, .94), (.74, -.84, .92)]), 'Front_R': ((-1.10, -.86, .98), (.24, .26), [(-.78, -.62, .94), (-.74, -.84, .92)]),
}


def racks():
    """Wooden trays with a gold rail, on tubes that go into the tub."""
    out = {}
    for n, (c, (w, h), L) in RACKS.items():
        m = Mesh(); c = V(c)
        for i in range(4): m.box(c + V((0, h * (-.75 + .5 * i), -.012)), (w - .01, h * .235, .010), P['wood'], .004)
        for y in (-h * .62, h * .62): m.box(c + V((0, y, -.032)), (w - .02, .016, .010), P['navy'], .004)
        q = [(w, -h), (w, h), (-w, h), (-w, -h)]; e = .06; p = []
        for (x, y) in q: sx, sy = math.copysign(1, x), math.copysign(1, y); o = [(x * 1.03 - sx * e, y * 1.03, .030), (x * 1.03 - sx * e * .3, y * 1.03 - sy * e * .3, .030), (x * 1.03, y * 1.03 - sy * e, .030)]; p += o if x * y > 0 else o[::-1]
        m.tube([c + V(r) for r in p], .011, P['gold'], 6, axis=Z, closed=True)
        for x, y in q: m.tube([c + V((x * .90, y * .98, -.03)), c + V((x * .92, y * 1.03, .030))], .009, P['gold'], 5)
        for a in L:
            a = V(a); b = c + V((max(-w * .7, min(w * .7, a.x - c.x)), max(-h * .7, min(h * .7, a.y - c.y)), -.045)); k = (a + b) / 2 + V((0, 0, -.03 if (a.xy - b.xy).length > .15 else 0)); m.tube(curve([a, k, b], 3), .017, P['steel'], 8); m.ball(a, .030, P['gold'], 8, 5)
        out['Rack_' + n] = m.build('Rack_' + n)
    return out


def parts():
    paints(); sh = shell(); body = join('Body', [sh, details(tree(sh))])
    A = dict(Body=body, Cockpit=cockpit(), Ring=ring()); R = dict(Pole=pole(), PoleTop=pole_top(), Canopy=hat(), Bell=bell(), Wheel=wheel(), Caliper=caliper(), **racks())
    for o in [*A.values(), *R.values()]: print('RESULT', o.name, tri_count(o))
    return A, R
