"""The Ice Cube and the loose things on UNSINKABLE 7's deck, as painted meshes: python build.py  (Blender 5.3 as a Python module). Writes ../ice-cube.blend.

One unit is one metre, Z is up. The cube slides along Y and is driven over along X. Colours are painted into the points, in a layer called Dye.
Every piece has lighter versions, _LOD1 and _LOD2. Ice Cube Solid is what a car touches and is never drawn.
Ice Inside is a piece of its own because it glows a little: the cube keeps the noon sun off it, and without that nobody would see the chest."""
import os, sys
from math import *
from pathlib import Path
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector as V, noise
HERE = Path(__file__).resolve().parent; SHIP = HERE.parents[2]; ART = SHIP.parent; sys.dont_write_bytecode = True
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0, str(SHIP / 'source'))
import ship_kit as k
rgb = lambda c: k.rgb(c) if isinstance(c, str) else np.asarray(c, float)
mix = lambda a, b, t: rgb(a) * (1 - t) + rgb(b) * t
SIZE, HALF = 12., 6.
FLOOR, CREST = 6.55, 7.05      # the melted groove: where the ramps meet the cube, and its middle
FOOT = HALF - .4 + FLOOR / tan(radians(25))
LEVEL = 0
at = lambda *n: n[min(LEVEL, len(n) - 1)]
clear, frost, snow, deep = 'a9def0', 'd8f4fb', 'f7fdff', '6fc3e2'


def groove(y):
    """How high the top of the cube is, y metres beside its middle: a round, melted dip between two shoulders."""
    a = abs(y); t = min(max((a - 2.7) / 2.0, 0), 1); return FLOOR + (SIZE - FLOOR) * (1 - sqrt(1 - t * t) if t < 1 else 1)


def top(x, y):
    """The cube's upper side: the groove, a crest in its middle, and edges that have melted round."""
    g = groove(y); dip = (CREST - FLOOR) * (1 - (x / HALF) ** 2) * (1 - (g - FLOOR) / (SIZE - FLOOR)); z = g + dip
    r = 1.0; ex, ey = max(abs(x) - (HALF - r), 0), max(abs(y) - (HALF - r), 0); d = min(hypot(ex, ey), r)
    return z - (r - sqrt(r * r - d * d)) * min(max((z - FLOOR) / 2, 0), 1)


class Mesh:
    def __init__(s): s.p, s.c, s.f, s.m, s.sm = [], [], [], [], []
    def grid(s, rows, colour, ice=False, smooth=True, alpha=1., flip=False):
        n, b = len(rows[0]), len(s.p)
        for r in rows:
            for q in r: s.p.append(V(q)); c = colour(V(q)) if callable(colour) else rgb(colour); s.c.append((*c, alpha))
        for j in range(len(rows) - 1):
            for i in range(n - 1):
                f = (b + j * n + i, b + j * n + i + 1, b + (j + 1) * n + i + 1, b + (j + 1) * n + i); s.f.append(f[::-1] if flip else f); s.m.append(int(ice)); s.sm.append(smooth)
    def batch(s, b, M=None, tint=None):
        o = len(s.p)
        for q, c in zip(b.v, b.c): s.p.append(M @ V(q) if M else V(q)); c = np.array(c); s.c.append((*(tint(c) if tint else c), 1.))
        s.f += [tuple(i + o for i in f) for f in b.f]; s.m += [0] * len(b.f); s.sm += [bool(x) for x in b.sm]
    def save(s, name, mats):
        me = bpy.data.meshes.new(name); me.from_pydata(s.p, [], s.f)
        used = sorted(set(s.m)); [me.materials.append(mats[i]) for i in used]; me.polygons.foreach_set('material_index', [used.index(i) for i in s.m]); me.polygons.foreach_set('use_smooth', s.sm)
        a = me.color_attributes.new(name='Dye', type='FLOAT_COLOR', domain='POINT'); a.data.foreach_set('color', [float(x) for c in s.c for x in c]); me.color_attributes.active_color = a; me.color_attributes.render_color_index = 0
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.set_sharp_from_angle(angle=radians(50)); me.validate(); me.update()
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); print(f'{name:22} {len(me.polygons):6} triangles'); return o


def lin(a, b, n): return [a + (b - a) * i / n for i in range(n + 1)]
def speckle(q, a, b, f=.45): t = .5 + .5 * noise.noise(q * f) + .25 * noise.noise(q * f * 3.1); return mix(a, b, min(max(t, 0), 1))


def shell(s):
    """The two big sides are windows. Everything a car drives on is solid, frosty ice."""
    n, m = at(28, 14, 6), at(26, 14, 6)
    ys = sorted(set([-HALF, HALF] + [round(y, 3) for y in lin(-HALF, HALF, at(40, 20, 10))] + [-4.7, -2.7, 2.7, 4.7])); xs = sorted(set(lin(-HALF, HALF, n) + ([-5.6, 5.6] if LEVEL < 2 else [])))
    s.grid([[(x, y, top(x, y)) for y in ys] for x in xs], lambda q: speckle(q, frost, snow) if abs(q.y) < 4.8 else mix(frost, snow, .8), flip=True)
    for sd in (1, -1):                                              # the windows, inside a frosted frame
        edge = .55; zs = lin(0, 1, at(10, 6, 3)); f = lambda x, t: (x, sd * HALF, .02 + t * (top(x, sd * HALF) - .02))
        inner = [x for x in xs if abs(x) < HALF - edge - .01]; inner = [-HALF + edge] + inner + [HALF - edge]; tall = lambda x, t: (x, sd * HALF, edge + t * (top(x, sd * HALF) - edge * 1.0 - edge))
        s.grid([[tall(x, t) for x in inner] for t in zs], lambda q: speckle(q, clear, deep, .22), True, alpha=.3, flip=sd > 0)
        for a, b in ((-HALF, -HALF + edge), (HALF - edge, HALF)): s.grid([[f(x, t) for x in (a, b)] for t in zs], frost, flip=sd > 0)
        s.grid([[(x, sd * HALF, z) for x in inner] for z in (.02, edge)], snow, flip=sd > 0); s.grid([[(x, sd * HALF, z) for x in inner] for z in (tall(0, 1)[2], top(0, sd * HALF))], snow, flip=sd > 0)
        for x0, w in ((-3.4, .5), (-2.5, .18)):                    # a long shine, as on every cartoon ice cube
            s.grid([[(sd * (x0 + u + z * .32 - .9), sd * (HALF + .03), z) for u in (0, w)[::sd]] for z in lin(2.6, 7., 4)], 'ffffff', flip=sd > 0)
        for x in (-HALF, HALF):                                    # the ends beside the ramp
            s.grid([[(x, y, t * top(x, y)) for y in ys if y * sd >= 0] for t in lin(0, 1, at(6, 3, 2))], lambda q: speckle(q, frost, clear), flip=x > 0) if sd > 0 else s.grid([[(x, y, t * top(x, y)) for y in ys if y * sd >= 0] for t in lin(0, 1, at(6, 3, 2))], lambda q: speckle(q, frost, clear), flip=x > 0)
    if LEVEL < 2:                                                   # the melted ground water it slides on
        n = at(40, 20); s.grid([[((5.9 + r) * (abs(cos(t)) ** .5) * copysign(1, cos(t)), (5.9 + r) * (abs(sin(t)) ** .5) * copysign(1, sin(t)), .05 - r * .03) for t in lin(0, tau, n)] for r in (0, .5 + .0, 1.1)], lambda q: mix(snow, deep, .35), flip=True)


def ramps(s):
    n = at(16, 8, 3); w = at(10, 6, 2)
    for sd in (1, -1):
        prof = [(HALF - .4 + (FOOT - HALF + .4) * t, FLOOR * (1 - t)) for t in lin(0, 1, n)]; wide = lambda x: HALF - .25 - .5 * (x - HALF) / (FOOT - HALF) + .12 * noise.noise(V((x * .5, sd * 3, 1)))
        def paint(q): lane = min(abs(abs(q.y) - 1.35) / .5, 1); return mix(speckle(q, frost, snow), rgb('9bdaee'), .75 * (1 - lane))
        rows = [[(sd * x, wide(x) * u, z + .03) for u in lin(-1, 1, w * 2)] for x, z in prof]; s.grid(rows, paint, flip=sd < 0)
        for side in (1, -1): s.grid([[(sd * x, side * wide(x), (z + .03) * t) for x, z in prof] for t in (0, .5, 1)], lambda q: speckle(q, clear, deep), flip=(side > 0) == (sd > 0))
        for i in range(at(5, 5, 0)):                               # little arrows worn into it, so everybody sees that it's meant to be driven up
            x = FOOT - 2 - i * 2.4; z = (FOOT - x) * tan(radians(25)) + .07; q = [(x, -1.1), (x - 1.1, 0), (x, 1.1), (x - .55, 1.1), (x - 1.65, 0), (x - .55, -1.1)]; zz = lambda a: (FOOT - a) * tan(radians(25)) + .09
            b = k.Batch('keep'); v = [V((sd * a, y, zz(a))) for a, y in q]; fs = [(0, 1, 4, 5), (1, 2, 3, 4)]; b.add(v, fs if sd > 0 else [f[::-1] for f in fs], k.coral); s.batch(b)


def loot():
    """The loot box from art/weapons-and-items, as it stands there. Its picture becomes paint in its points."""
    with bpy.data.libraries.load(str(ART / 'weapons-and-items' / 'items.blend')) as (a, b): b.objects = [n for n in a.objects if n in ('LootBox_Mesh', 'LootBox_Shades') or 'LootBox' in n and 'Rig' in n]; b.actions = [n for n in a.actions if n == 'Loot_Idle']
    sc = bpy.context.scene; [sc.collection.objects.link(o) for o in b.objects]
    rig = next(o for o in b.objects if o.type == 'ARMATURE'); rig.animation_data_create(); [setattr(t, 'mute', True) for t in rig.animation_data.nla_tracks]; act = next(x for x in bpy.data.actions if x.name.startswith('Loot_Idle')); rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]; sc.frame_set(1); out = []
    deps = bpy.context.evaluated_depsgraph_get()
    for o in b.objects:
        if o.type != 'MESH': continue
        e = o.evaluated_get(deps); me = bpy.data.meshes.new_from_object(e); me.transform(o.matrix_world); mat = me.materials[0]; img = next(n.image for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE' and any(l.to_socket.name in ('Base Color', 'Color', 'A', 'B') for l in n.outputs[0].links)); w, h = img.size
        px = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(h, w, 4)[..., :3]; uv = me.uv_layers.active.data; col = np.zeros((len(me.vertices), 3)); cnt = np.zeros(len(me.vertices))
        for l in me.loops: x, y = uv[l.index].uv; c = px[int(y % 1 * h) % h, int(x % 1 * w) % w]; col[l.vertex_index] += c; cnt[l.vertex_index] += 1
        col /= np.maximum(cnt, 1)[:, None]; col = np.where(col <= .04045, col / 12.92, ((col + .055) / 1.055) ** 2.4) if img.colorspace_settings.name == 'sRGB' else col
        me.color_attributes.new(name='C', type='FLOAT_COLOR', domain='POINT').data.foreach_set('color', np.c_[col, np.ones(len(col))].ravel().astype(np.float32))
        for ratio in (.45, .12):
            q = bpy.data.objects.new('q', me); sc.collection.objects.link(q); d = q.modifiers.new('d', 'DECIMATE'); d.ratio = ratio; bpy.context.view_layer.update(); x = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); c = np.empty(len(x.vertices) * 4, np.float32); x.color_attributes['C'].data.foreach_get('color', c)
            out.append((ratio, [v.co.copy() for v in x.vertices], [tuple(p.vertices) for p in x.polygons], c.reshape(-1, 4)[:, :3].astype(float))); bpy.data.objects.remove(q)
    for o in list(b.objects): bpy.data.objects.remove(o)
    return out


CHEST = loot(); box = np.array([v for _, p, _, _ in CHEST for v in p]); print('chest', box.min(0).round(2), box.max(0).round(2))
def inside(s):
    """What was in the drink when it froze."""
    mid = (box.min(0) + box.max(0)) / 2; big = 5.0 / float(np.ptp(box[:, 0])); icy = lambda c: np.minimum(np.array(c) * 1.5, 1) * .85 + rgb(clear) * .15
    s.grid([[(x, 0, z) for x in lin(-5.9, 5.9, at(10, 6, 1))] for z in lin(.1, 6.4, at(6, 3, 1))], lambda q: speckle(q, 'e4f8fd', 'b5e4f2', .3)); s.grid([[(x, -.02, z) for x in lin(-5.9, 5.9, at(10, 6, 1))] for z in lin(.1, 6.4, at(6, 3, 1))], lambda q: speckle(q, 'e4f8fd', 'b5e4f2', .3), flip=True)   # milky ice behind it all
    s.grid([[(x, y, .12) for y in (-5.9, 5.9)] for x in (-5.9, 5.9)], 'c4ebf5', flip=True)
    if LEVEL < 2:
        for sd in (1, -1):                                         # one for each window, back to back
            M = Matrix.Translation((.9 * sd, sd * 3.5, 3.5)) @ Matrix.Rotation(radians(180 if sd > 0 else 0) + .16, 4, 'Z') @ Matrix.Rotation(.13, 4, 'Y') @ Matrix.Scale(big, 4) @ Matrix.Translation(-V(mid))
            for q, p, f, c in CHEST:
                if q != (.45, .12)[LEVEL]: continue
                b = k.Batch(); b.v, b.f, b.c, b.sm = p, f, [icy(x) for x in c], [True] * len(f); s.batch(b, M)
    else:
        b = k.Batch(); b.box((0, 0, 3.3), (3.6, 6., 2.8), 'c98a2e', 0, .3); s.batch(b)
    for sd in (1, -1):
        b = k.Batch(); n = at(24, 14, 8); R = 1.75; M = Matrix.Translation((sd * -3.75, sd * 4.9, 3.1)) @ Matrix.Rotation(radians(90), 4, 'X') @ Matrix.Rotation(.3, 4, 'Z')
        for z in (.16, -.16): b.add([V((0, 0, z))] + [V((R * .88 * cos(tau * i / n), R * .88 * sin(tau * i / n), z)) for i in range(n)], [(0, 1 + i, 1 + (i + 1) % n)[::1 if z > 0 else -1] for i in range(n)], 'fff3a0')
        b.rows([[V((r * cos(tau * i / n), r * sin(tau * i / n), z)) for i in range(n)] for r, z in ((R * .88, .17), (R, .12), (R, -.12), (R * .88, -.17))], 'ffc81e', True, True)
        if LEVEL < 2:
            for z in (.18, -.18):
                for i in range(8): a, w = tau * i / 8, .3; v = [V((R * q * cos(a + e), R * q * sin(a + e), z)) for q, e in ((.14, 0), (.76, -w), (.83, 0), (.76, w))]; b.add(v, [(0, 1, 2, 3)[::1 if z > 0 else -1]], 'ffd83a')
        s.batch(b, M)
        if LEVEL == 0:
            b = k.Batch(); rng = np.random.default_rng(3 + sd)
            for _ in range(16): b.ball((rng.uniform(-4.6, 4.6), sd * 5.3, rng.uniform(1.2, 10.4)), float(rng.uniform(.08, .24)), 'ffffff', 7, 5)
            s.batch(b)


def writing(s):
    for sd in (1, -1):
        b = k.Batch('keep'); y = sd * (HALF + .05); place = lambda u, w, z0: V((-sd * u, y, z0 + w))
        for text, z, size in (('PROPERTY', 9.55, 1.15), ('OF THE BAR', 8.0, .95)):
            q, t = k.letters(text, size, at(2, 1, 1)); f = [tuple(int(i) for i in x) for x in t]; b.add([place(a, w, z) for a, w in q], f, k.navy)
        s.batch(b)


def cracks(s, many):
    """One more long crack for every bump, across both windows and up over the edge."""
    for i in range(many):
        for sd in (1, -1):
            rng = np.random.default_rng(40 + i * 2 + (sd > 0)); x, z = (-4.8, 2.2, -1.2, 5.)[i], (1., .8, 10.9, 9.8)[i]; a = (1.05, 1.9, -1.2, 3.75)[i]; b = k.Batch('keep'); pts = [(x, z)]
            for j in range(9):
                a2 = a + rng.uniform(-.75, .75); st = rng.uniform(.7, 1.25); x += cos(a2) * st; z += sin(a2) * st
                if abs(x) > 5.3 or not .7 < z < 11: break
                pts.append((x, z))
                if LEVEL < 2 and j % 2: c, e = cos(a2 + 1.1), sin(a2 + 1.1); line(b, [(x, z), (x + c * .9, z + e * .9), (x + c * 1.3 + .2, z + e * 1.7)], sd, .08, .03 * i + .015)
            line(b, pts, sd, .17, .03 * i); s.batch(b)
def line(b, pts, sd, w, out):
    y = sd * (HALF + .09 + out); n = len(pts); v = []
    for j, (x, z) in enumerate(pts):
        p, q = pts[max(j - 1, 0)], pts[min(j + 1, n - 1)]; d = V((q[0] - p[0], q[1] - p[1])).normalized(); r = w * (1 - .85 * j / max(n - 1, 1)); v += [V((min(max(x - d.y * r, -5.9), 5.9), y, max(z + d.x * r, .1))), V((min(max(x + d.y * r, -5.9), 5.9), y, max(z - d.x * r, .1)))]
    f = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(n - 1)]; b.add(v, f if sd < 0 else [q[::-1] for q in f], 'ffffff')


def solid(s):
    """The same outline with few faces: the groove, its shoulders, the ramps and the walls."""
    ys = [-6, -4.7, -4.2, -3.5, -2.7, 0, 2.7, 3.5, 4.2, 4.7, 6]; xs = [-6, -4, -2, 0, 2, 4, 6]; flat = lambda x, y: groove(y) + (CREST - FLOOR) * (1 - (x / HALF) ** 2) * (1 - (groove(y) - FLOOR) / (SIZE - FLOOR))
    s.grid([[(x, y, flat(x, y)) for y in ys] for x in xs], frost, flip=True)
    for sd in (1, -1):
        s.grid([[(x, sd * 6, z * flat(x, 6)) for x in xs] for z in (0, 1)], frost, flip=sd > 0); s.grid([[(sd * 6, y, z * flat(6, y)) for y in ys] for z in (0, 1)], frost, flip=sd > 0)
        a, b = HALF - .4, FOOT; s.grid([[(sd * a, y, FLOOR) for y in (-5.7, 5.7)], [(sd * b, y, 0) for y in (-5.7, 5.7)]], frost, flip=sd < 0)
        for side in (1, -1): s.grid([[(sd * a, side * 5.7, 0), (sd * b, side * 5.7, 0)], [(sd * a, side * 5.7, FLOOR), (sd * b, side * 5.7, 0)]], frost, flip=(side > 0) == (sd > 0))


def crate(b, p, size, c, M=None):
    M = M or Matrix.Identity(3); v = [V(p) + M @ V([size[i] * .5 * q[i] for i in range(3)]) for q in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))]; b.add(v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], c)


def lounger(s, main):
    """Chunkier than the ones on the map, because these move and are seen from a car: thick cushions, a pillow, two wheels at the head end. 2.1 m long, the head end is -X, like the plain shapes had it."""
    b = k.Batch(); w = k.white
    if LEVEL == 2: b.box = lambda p, size, c, rot=0, bev=0: crate(b, p, size, c, rot if isinstance(rot, Matrix) else None)
    for y in (-.36, .36):
        b.box((.12, y, .33), (2.0, .09, .11), w, 0, .03); b.box((.95, y, .16), (.09, .09, .33), w, 0, .02)
        if LEVEL < 2: b.pole((-.72, y * 1.16 - .05, .17), (-.72, y * 1.16 + .05, .17), .17, k.navy, None, at(14, 8)); b.pole((-.72, y * 1.16 - .065, .17), (-.72, y * 1.16 + .065, .17), .07, k.gold, None, 8)
        else: b.box((-.72, y * 1.16, .17), (.3, .1, .3), k.navy, 0, .05)
    n = at(6, 6, 3); L = 1.5 / n
    for i in range(n): b.box((1.12 - L * (i + .5), 0, .45), (L * at(.96, 1, 1), .8, .15), main if i % 2 else w, 0, at(.05, .04, .0))
    M = Matrix.Rotation(radians(48), 3, 'Y'); o = V((-.36, 0, .45)); n = at(4, 4, 2); L = .92 / n
    for i in range(n): b.box(o + M @ V((-L * (i + .5), 0, 0)), (L * at(.96, 1, 1), .8, .15), main if i % 2 == 0 else w, M, at(.05, .04, .0))
    b.box(o + M @ V((-.72, 0, .13)), (.3, .58, .16), k.gold, M, .07)
    if LEVEL == 0:                                                  # a towel with a rubber duck on it. It has reserved this one since 1987
        b.box((.62, 0, .54), (.62, .84, .04), k.aqua, .06, .015); b.box((.62, .0, .565), (.1, .84, .02), w, .06, .005); b.ball((.62, 0, .69), (.17, .13, .12), k.gold, 10, 7); b.ball((.5, 0, .84), .1, k.gold, 10, 7); b.box((.39, 0, .83), (.09, .08, .035), k.orange, 0, .012)
        for y in (-.045, .045): b.ball((.425, y * 1.3, .87), .02, '17131f', 6, 4)
    s.batch(b)


def ball(s):
    """1.2 m, six panels and two white caps. Its middle is its origin."""
    n, m, R = at(24, 12, 8), at(14, 8, 5), .6; cols = [k.coral, k.white, k.gold, k.white, k.teal, k.white]
    for p in range(6):
        w = n // 6 or 1; rows = [[(R * cos(t) * cos(a), R * sin(t) * cos(a), R * sin(a)) for t in lin(tau * p / 6, tau * (p + 1) / 6, w)] for a in lin(-pi / 2, pi / 2, m)]; s.grid(rows, cols[p])
    for sd in (1, -1):
        r = at(.17, .17, .2); c = sqrt(R * R - r * r) + .012; q = at(16, 10, 6); b = k.Batch('keep'); v = [V((0, 0, sd * (R + .012)))] + [V((r * cos(tau * i / q), r * sin(tau * i / q), sd * c)) for i in range(q)]; b.add(v, [(0, 1 + i, 1 + (i + 1) % q)[::sd] for i in range(q)], k.navy, True); s.batch(b)


def melt(s):
    """What is left of it in the closed pool: water 48 x 24 m that nobody asked for, and the last lumps. Its origin is in the middle, on the water."""
    n = at(48, 24, 12); edge = lambda t, r: ((abs(cos(t)) ** .55 * copysign(1, cos(t)) * 24 * r + 0, abs(sin(t)) ** .55 * copysign(1, sin(t)) * 12 * r, 0)); wob = lambda t: 1 + .03 * sin(t * 5) + .02 * sin(t * 9 + 1)
    rows = [[V(edge(t, r * wob(t))) for t in lin(0, tau, n)] for r in (.0, .55, .93, .95, 1.)]; b = len(s.p); s.grid(rows, lambda q: rgb('3fd5d3')); m = n + 1
    for i, c in enumerate(('2fc4cf', '3fd5d3', '6be3e0', 'f4feff', 'f4feff')): 
        for j in range(m): s.c[b + i * m + j] = (*rgb(c), 1.)
    for x, y, r in ((-13, 3, 2.1), (6, -5, 1.5), (14, 4.5, 1.1), (-3, 6.5, .8)):
        q = k.Batch(); q.box((x, y, .25), (r * 1.5, r * 1.3, r * 1.1), frost, x, r * .22); s.batch(q)


mats = {0: k.shader('Ship toys', 0, .4), 1: k.shader('Ship ice', 0, .15), 2: k.shader('Ship inside ice', 0, .4, .55)}
nt = mats[1].node_tree; bs = nt.nodes['Principled BSDF']; nt.links.new(next(n for n in nt.nodes if n.type == 'VERTEX_COLOR').outputs['Alpha'], bs.inputs['Alpha'])
def cube(n): return lambda s: (shell(s), ramps(s), writing(s), cracks(s, n))
PIECES = {**{f'Ice Cube {n}': cube(n) for n in range(5)}, 'Ice Inside': inside, 'Lounger Aqua': lambda s: lounger(s, k.aqua), 'Lounger Coral': lambda s: lounger(s, k.coral), 'Loose Ball': ball, 'Pool Melt': melt}
for name, make in PIECES.items():
    for LEVEL in range(3): s = Mesh(); make(s); s.m = [2] * len(s.m) if name == 'Ice Inside' else s.m; s.save(name + (f'_LOD{LEVEL}' if LEVEL else ''), mats)
LEVEL = 0; s = Mesh(); solid(s); s.save('Ice Cube Solid', mats)
for o in bpy.data.objects: o['foot'] = FOOT
for x in [a for a in bpy.data.actions]: bpy.data.actions.remove(x)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(HERE.parent / 'ice-cube.blend'), compress=True)
