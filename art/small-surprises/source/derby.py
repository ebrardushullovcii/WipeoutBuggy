"""Tumbleweed Derby: the golden tumbleweed with a chest where the gopher should be, and twelve start numbers for the others. python derby.py

Made with the wildlife's own tools, on the tumbleweed's own skeleton, so its clips fit. Colours are in the points, like all wildlife: RGB is paint, alpha is shine."""
import json, os, sys; sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE); WILD = os.path.join(os.path.dirname(HOME), 'wildlife'); sys.path.insert(0, os.path.join(WILD, 'source'))
from kit import *
import tumbleweed as T
FONT = os.path.join(HOME, '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf'); OUT = os.path.join(HOME, 'tumbleweed-derby', 'tumbleweed-derby.blend')
GOLD = (('b8690c', 'ffb21e'), ('d98412', 'ffcf4a'), ('e89a1a', 'ffe07a'), ('ffb21e', 'fff0a8'))
YEL, NAVY, RED, CREAM, TEAL, STEEL = 'ffb21e', '17335a', 'ef4236', 'fff8ea', '12a7b5', 'c9d3da'


def box(f, c, h, color, bone, r=.02, turn=None, upto=3, shine=.35):
    """A box with cut edges, one colour."""
    if f.lod > upto: return
    c, q = V(c), (turn or M.Identity(3)); r = 0 if f.lod > 1 else min(r, *[.9 * x for x in h]); col = paint(color); rows = []
    for z, k in (((-h[2], r), (-h[2] + r, 0), (h[2] - r, 0), (h[2], r)) if r else ((-h[2], 0), (h[2], 0))): x, y = h[0] - k, h[1] - k; rows.append([f.v(c + q @ V(p), col, bone, shine) for p in ([(x, -y + r, z), (x, y - r, z), (x - r, y, z), (-x + r, y, z), (-x, y - r, z), (-x, -y + r, z), (-x + r, -y, z), (x - r, -y, z)] if r else [(x, -y, z), (x, y, z), (-x, y, z), (-x, -y, z)])])
    for a, b in zip(rows, rows[1:]): [f.face(a[i], a[(i + 1) % len(a)], b[(i + 1) % len(a)], b[i]) for i in range(len(a))]
    f.f.append(tuple(rows[0][::-1])); f.f.append(tuple(rows[-1]))


def golden(f):
    """The same ball, twig for twig, in gold. It shines, and a few stars hang in it."""
    old, T.TWIG = T.TWIG, GOLD; n = len(f.p); leaf = [paint(c) for c in ('8f7a3a', 'c9b45a', 'f0dd8c')]; T.ball(f); T.TWIG = old
    f.c = [(*(c[:3]), .85) for c in f.c]; rng = Random(5)
    for i in range((9, 6, 0, 0)[f.lod]):
        d = V((rng.gauss(0, .7), rng.gauss(0, 1), rng.gauss(0, 1))).normalized(); a = d.orthogonal().normalized(); b = d.cross(a); m = f.v(d * .99, paint('fffbe0'), 'ball', 1); e = f.v(d * .955, paint('ffd866'), 'ball', 1); ring = [f.v(d * .97 + (a * cos(t) + b * sin(t)) * (.085 if k % 2 == 0 else .034), paint('fff3b0'), 'ball', 1) for k in range(10) for t in [tau * k / 10]]
        for k in range(10): f.face(m, ring[k], ring[(k + 1) % 10]); f.face(e, ring[(k + 1) % 10], ring[k])


def chest(f):
    """The game's own chest at a bit more than half its size. The box sits on the gopher's body, the lid on his head, so it nods and pants in all his clips."""
    b, l = 'body', 'head'; W, D = .43, .27; z = -.44
    box(f, (0, 0, z), (W, D, .20), YEL, b, .03); box(f, (0, 0, z - .185), (W + .025, D + .025, .035), NAVY, b, .015); box(f, (0, 0, z + .19), (W + .025, D + .025, .03), NAVY, b, .012); f.ball((0, 0, z + .20), (W * .88, D * .86, .10), lambda u, a, p: mix(paint('ffb21e'), paint('ffe07a'), .5 + .5 * sin(p.x * 60) * sin(p.y * 60)), b, 14, 6, shine=.9)
    for s in (-1, 1):
        box(f, (s * .27, -.012, z), (.045, D + .012, .16), NAVY, b, .01, upto=1); f.tube([(s * (W + .03), .07 * cos(t), z + .02 + .07 * sin(t)) for t in [tau * i / 8 for i in range(9)]], .016, STEEL, b, 5, 8, X, 1, .8, caps=(0, 0))
        for x in (-1, 1): f.ball((s * (W + .01), x * (D + .01), z - .20), .05, NAVY, b, 7, 5, upto=1, shine=.4)
    f.tube([(0, -D + .01, z), (0, -D - .035, z)], .115, STEEL, b, 14, 1, Z, 2, .8, caps=(0, 2)); f.tube([(0, -D - .03, z), (0, -D - .046, z)], .090, RED, b, 14, 1, Z, 2, .4, caps=(0, 2))
    if f.lod < 2:
        P, F_, _ = digits('?'); a = len(f.p); [f.v(V((p.x * .13, -D - .052, z + p.y * .13)), paint(CREAM), b, .3) for p in P]; f.f += [tuple(a + i for i in q) for q in F_]
    lz = z + .235; rows = []; n = (9, 6, 4, 3)[f.lod]
    for x, k in ((-W - .02, 1), (W + .02, 1)): rows.append([f.v(V((x, (D + .01) * cos(pi * i / n) * k, lz + .235 * sin(pi * i / n) * k)), paint(YEL), l, .35) for i in range(n + 1)])
    [f.face(rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]) for i in range(n)]; f.f.append(tuple(rows[0][::-1])); f.f.append(tuple(rows[1])); f.face(rows[0][0], rows[1][0], rows[1][-1], rows[0][-1])
    for x in (-.27, .27, -W - .01, W + .01): w = .045; a, c = [[f.v(V((x + s * w, (D + .035) * cos(pi * i / n), lz + .26 * sin(pi * i / n))), paint(NAVY), l, .35) for i in range(n + 1)] for s in (-1, 1)]; [f.face(a[i], a[i + 1], c[i + 1], c[i]) for i in range(n)]; f.f.append(tuple(a[::-1])); f.f.append(tuple(c)); f.face(a[0], c[0], c[-1], a[-1])
    if f.lod < 2:
        for i in range(7): box(f, (-.30 + .10 * i, -D - .005, lz - .022), (.034, .018, .032), CREAM, l, .008); box(f, (-.25 + .10 * i, -D - .005, lz - .065), (.030, .016, .026), CREAM, b, .008) if i < 6 else None
    # the sunglasses it always wears
    y = -D - .055
    for s in (-1, 1): box(f, (s * .155, y, lz + .125), (.115, .020, .075), NAVY, l, .025); box(f, (s * .155, y - .020, lz + .125), (.092, .008, .055), '0b7f96', l, .01, shine=.95, upto=2); f.tube([(s * .27, y, lz + .15), (s * .30, 0, lz + .17)], .014, NAVY, l, 5, 1, Z, 1)
    box(f, (0, y, lz + .15), (.05, .014, .016), NAVY, l, .005)


NUM = (('ef4236', 'fff8ea'), ('fff8ea', '17335a'), ('1f6fd0', 'fff8ea'), ('ffc21f', '17335a'), ('3da34d', 'fff8ea'), ('23252d', 'ffc21f'), ('ff7a22', '17335a'), ('ff8fa0', '17335a'), ('12a7b5', 'fff8ea'), ('17335a', '8ff0f2'), ('b8bfc4', 'b3122e'), ('b7e04a', '17335a'))
GLYPH = {}
def digits(k):
    """The number as a flat mesh from the game's font, one unit high, in the middle."""
    if k not in GLYPH:
        c = bpy.data.curves.new('n', 'FONT'); c.font = bpy.data.fonts.load(FONT, check_existing=True); c.body = str(k); c.resolution_u = 2; o = bpy.data.objects.new('n', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); P = [v.co.copy() for v in m.vertices]; F_ = [tuple(p.vertices) for p in m.polygons]; lo, hi = [V([g(p[i] for p in P) for i in range(3)]) for g in (min, max)]; mid = (lo + hi) / 2; h = hi.y - lo.y; GLYPH[k] = ([(p - mid) / h for p in P], F_, (hi.x - lo.x) / h); bpy.data.objects.remove(o)
    return GLYPH[k]
def number(k):
    def make(f):
        """A round board at each end of the axle. It hangs on the root, so it stays upright while the ball rolls."""
        col, ink = NUM[k - 1]; P, F_, wide = digits(k)
        for s in (-1, 1):
            x = s * .90; n = f.n(26, 8); f.tube([(x, 0, 0), (x + s * .035, 0, 0)], .47, col, 'root', 26, 1, Z, 3, .25, caps=(2, 2), least=8)
            if f.lod < 2: f.tube([(x + s * .02, .455 * cos(t), .455 * sin(t)) for t in [tau * i / 20 for i in range(21)]], .032, ink, 'root', 6, 20, X, 1, .3, caps=(0, 0)); f.tube([(x - s * .02, 0, 0), (0, 0, 0)], .030, '96632f', 'root', 6, 1, Z, 0)
            if f.lod < 3:
                h = min(.60, .74 / wide); a = len(f.p)
                for p in P: f.v(V((x + s * .041, s * p.x * h, p.y * h)), paint(ink), 'root', .25)
                f.f += [tuple(a + i for i in (q if s > 0 else q)) for q in F_]
    return make


def burst(r):
    def move(t, i):
        """The bump that ends it: the ball squashes, springs up, spins and is gone on frame 23. The chest hops out and lands on frame 32."""
        p = {}; k = keys(i, (0, 0), (4, 1), (9, -.7), (13, .35), (17, 0)); out = keys(i, (12, 0), (22, 1)); s = max(.001, (1 + .5 * smooth(8, 14, i)) * (1 - out)); up = .55 * smooth(4, 13, i)
        p['ball'] = dict(r=(-38 * i - 260 * out, 0, 0), t=(0, 0, up - .18 * max(0, k)), s=(s * (1 + .18 * k), s * (1 + .18 * k), s * (1 - .25 * k)))
        z = keys(i, (0, 0), (4, -.08), (14, .95), (21, 1.05)); z = z if i <= 21 else max(-.28, 1.05 - .5 * 9.81 * ((i - 21) / 30 * 1.42) ** 2); hop = .16 * pulse(i, 32, 39) if i > 32 else 0; land = pulse(i, 31, 36) + .4 * pulse(i, 39, 43)
        p['body'] = dict(t=(0, 0, z + hop), r=(keys(i, (0, 0), (8, 18), (20, -14), (31, 0)), 0, keys(i, (4, 0), (28, 360))), s=(1 + .16 * land, 1 + .16 * land, 1 - .24 * land)); p['head'] = dict(r=(-keys(i, (0, 0), (10, 5), (18, 52), (31, 30), (34, 58), (40, 8), (46, 0)), 0, 0), t=(0, 0, 0)); p['jaw'] = {}; return p
    r.clip('Golden_Burst', 48, move, 'The ball flies apart and the chest hops out', loop=False)


if __name__ == '__main__':
    s = start('Tumbleweed Derby'); rig = Rig('Tumbleweed', T.BONES, s); mat = material(); levels(s, rig, mat, 'GoldenTumbleweed', golden); levels(s, rig, mat, 'ChestInside', chest); [levels(s, rig, mat, 'StartNumber_%02d' % k, number(k), dict(depth=.12)) for k in range(1, 13)]
    T.poses(rig) if False else None; burst(rig); a = rig.o; a.animation_data.action = None
    with bpy.data.libraries.load(os.path.join(WILD, 'Tumbleweed.blend')) as (x, y): y.actions = x.actions
    # frame 1 first, like everything else here. The wildlife's own clips start at 0
    for act in sorted(bpy.data.actions, key=lambda q: q.name):
        act.use_fake_user = True; n = act.frame_range[1] - act.frame_range[0]
        for _, fc in curves(act):
            for c in fc:
                for k in c.keyframe_points: k.co[0] += 1; k.handle_left[0] += 1; k.handle_right[0] += 1
                c.update()
        act.use_frame_range = True; act.frame_start, act.frame_end = 1, n + 1; tr = a.animation_data.nla_tracks.new(); tr.name = act.name; st = tr.strips.new(act.name, 1, act); st.action_slot = act.slots[0]; tr.mute = True; print('RESULT clip', act.name, st.frame_start, st.frame_end)
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.name.endswith('LOD0'): o.hide_render = True
    for f_ in list(bpy.data.fonts): bpy.data.fonts.remove(f_)
    bpy.data.orphans_purge(do_recursive=True); s.frame_start, s.frame_end = 1, 49; s.frame_set(1); bpy.context.preferences.filepaths.save_version = 0; os.makedirs(os.path.dirname(OUT), exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print('RESULT saved', round(os.path.getsize(OUT) / 1e6, 2), 'MB', {o.name: o['triangles'] for o in bpy.data.objects if 'triangles' in o})
