"""Builds race-corn.blend in plain grays, with the collections and marker names of the other races. After land.py.

  python source/build.py        (bpy 5.3.1)   or   blender -b --factory-startup --python-exit-code 1 -P source/build.py

Corn isn't exported from here. The game places it from data/corn-cells.bin.gz, because every patch can go flat. In this file it stands in collection 11, only to look at."""
import json, os, sys
sys.path[:0] = [os.path.abspath('source')]
from route import *
import bpy
from land import PATCH, FIELD, once
from mathutils import Matrix, Vector as V
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene; s.name = 'Short Cut | corn field to the airport, plain shapes'; s.unit_settings.system = 'METRIC'; db = bpy.data
NAMES = ['01   |   Land • field', '02   |   Drive • dirt road, kicks, shortcuts', '03   |   Water • none', '04   |   Rock • none', '05   |   Canopy • none', '06   |   Understorey • none', '07   |   Landmarks • arches and hay stands', '08   |   Flags • route furniture', '09   |   Breakaways • intact at frame 1',
         '10   |   Gameplay • forward local Y', '11   |   Staging • corn to look at, not exported', '12   |   Neighbours', '13   |   Lenses and light']
cols = {}
for n in NAMES: c = db.collections.new(n); s.collection.children.link(c); cols[int(n[:2])] = c
LIGHT, MID, DARK, JUMP, MARK, PATH, STRAW = 'd9dad8', 'a3a6a8', '6b7076', 'e8b27c', '8fc7c4', 'c8ab88', 'd9c48a'
q = np.load('work/land.npz'); GX, GY, H = q['x'], q['y'], q['z'].astype(float); gx0, gy0, ST = float(GX[0, 0]), float(GY[0, 0]), 1.5


def ht(x, y):
    i = min(max((x - gx0) / ST, 0), H.shape[1] - 1.001); j = min(max((y - gy0) / ST, 0), H.shape[0] - 1.001); a, b = int(i), int(j); r, t = i - a, j - b
    return float((1 - t) * (H[b, a] * (1 - r) + H[b, a + 1] * r) + t * (H[b + 1, a] * (1 - r) + H[b + 1, a + 1] * r))


def rgb(c): return np.array(list(bytes.fromhex(c))) / 255


def material(n, rough=.9):
    m = db.materials.new(n); m.use_nodes = True; nt = m.node_tree; v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Dye'; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Emission Strength'].default_value = 0.; nt.links.new(v.outputs[0], b.inputs['Base Color']); return m


soil, dirt, wood, enamel = material('Pigment • field'), material('Compressed sand • track'), material('Salted cedar'), material('Marine enamel', .7)


def mesh(n, p, f, col, mat, smooth=False):
    """Points, faces and one colour per point."""
    m = db.meshes.new(n); p = np.asarray(p, 'f').reshape(-1, 3)
    if isinstance(f, np.ndarray): k = f.shape[1]; m.vertices.add(len(p)); m.vertices.foreach_set('co', p.ravel()); m.loops.add(f.size); m.loops.foreach_set('vertex_index', f.astype('i').ravel()); m.polygons.add(len(f)); m.polygons.foreach_set('loop_start', np.arange(0, f.size, k, dtype='i')); m.polygons.foreach_set('use_smooth', np.full(len(f), smooth)); m.update()
    else: m.from_pydata(p.tolist(), [], f); m.update()
    m.materials.append(mat); a = m.color_attributes.new(name='Dye', type='BYTE_COLOR', domain='POINT'); c = np.ones((len(p), 4), 'f'); c[:, :3] = np.clip(col, 0, 1) ** 2.2; a.data.foreach_set('color', c.ravel()); m.validate(); return m


def obj(n, me, c, p=(0, 0, 0), t=0.): o = db.objects.new(n, me); cols[c].objects.link(o); o.location = p; o.rotation_euler.z = t; return o


def quads(ny, nx): i = np.arange(ny * nx).reshape(ny, nx)[:-1, :-1].ravel(); return np.stack([i, i + 1, i + nx + 1, i + nx], 1)


class Shape:
    """Flat faces, each with its own points and colour. Front faces point out."""
    def __init__(b): b.v = []; b.f = []; b.c = []

    def face(b, pts, c): k = len(b.v); b.v += [tuple(map(float, p)) for p in pts]; b.f.append(tuple(range(k, k + len(pts)))); b.c += [rgb(c)] * len(pts); return b

    def box(b, p, d, c, t=0.):
        R = Matrix.Rotation(t, 3, 'Z'); h = V(d) / 2; at = lambda i, j, k: V(p) + R @ V((i * h.x, j * h.y, k * h.z))
        for g in ([(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], [(-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1)], [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)], [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)], [(1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)], [(-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)]): b.face([at(*k) for k in g], c)
        return b

    def tube(b, p, q, r, c, n=12, r2=None):
        p, q = V(p), V(q); d = (q - p).normalized(); a = d.orthogonal().normalized(); e = d.cross(a); r2 = r if r2 is None else r2; A, B = [[o + (a * cos(tau * i / n) + e * sin(tau * i / n)) * w for i in range(n)] for o, w in ((p, r), (q, r2))]
        for i in range(n): j = (i + 1) % n; b.face([A[i], A[j], B[j], B[i]], c)
        return b.face(A[::-1], c).face(B, c)

    def text(b, word, p, w, h, c, t=0.):
        """Letters in the game's own font, w by h metres, facing local -Y."""
        cu = db.curves.new('t', 'FONT'); cu.body = word; cu.font = font; cu.align_x = cu.align_y = 'CENTER'; cu.resolution_u = 2; o = db.objects.new('t', cu); s.collection.objects.link(o); bpy.context.view_layer.update(); me = db.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        P = np.array([v.co[:] for v in me.vertices]); lo, hi = P.min(0), P.max(0); P = (P - (lo + hi) / 2) / np.maximum(hi - lo, 1e-6); R = Matrix.Rotation(t, 3, 'Z'); P = [V(p) + R @ V((a * w, 0, e * h)) for a, e, _ in P]
        for f in me.polygons: b.face([P[i] for i in f.vertices], c)
        db.objects.remove(o); db.curves.remove(cu); db.meshes.remove(me); return b

    def mesh(b, n, mat): return mesh(n, b.v, b.f, np.array(b.c), mat)
    def save(b, n, c, mat=None, p=(0, 0, 0), t=0.): return obj(n, b.mesh(n, mat or enamel), c, p, t)


font = db.fonts.load(os.path.abspath('../screens/fonts/BowlbyOne-Regular.ttf'))
def yaw(p): return float(line(float(p))[2]) - pi / 2
def at_(p, u=0., h=0.): x, y, z = cross(float(p), float(u)); return V((float(x), float(y), float(z) + h))
def beside(p, u, h=0.): w = at_(p, u); w.z = ht(w.x, w.y) + h; return w


# ================================ 01 land. All of it counts as grass in the game, so the road stays the fast way
import gzip, struct
b = gzip.decompress(Path('data/corn-cells.bin.gz').read_bytes()); _, _, cnx, cny, _, cx0, cy0 = struct.unpack('<4s6i', b[:28]); cells = np.frombuffer(b, 'u1', cnx * cny, 28).reshape(cny, cnx) > 0; cx0 /= 100; cy0 /= 100
from scipy.ndimage import gaussian_filter
iy, ix = ((GY - cy0) // PATCH).astype(int), ((GX - cx0) // PATCH).astype(int); under = gaussian_filter(np.where((iy >= 0) & (iy < cny) & (ix >= 0) & (ix < cnx), cells[np.clip(iy, 0, cny - 1), np.clip(ix, 0, cnx - 1)], 0).astype(float), .8)
C = rgb('9fae92') * (1 - .38 * under[..., None])           # darker where corn stands, in place of shadows from single plants
f = quads(*H.shape); z = H.ravel()[f]; flat = abs(z[:, 0] - z[:, 2]) <= abs(z[:, 1] - z[:, 3]); f = np.where(flat[:, None], f[:, [0, 1, 2, 0, 2, 3]], f[:, [0, 1, 3, 1, 2, 3]]).reshape(-1, 3)       # each square splits along its flatter diagonal
obj('Headlands • ground', mesh('Headlands • ground', np.stack([GX, GY, H], -1).reshape(-1, 3), f, C.reshape(-1, 3), soil, True), 1)
X1_, Y1_ = float(GX[0, -1]), float(GY[-1, 0]); fx, fy = [np.r_[np.linspace(a - 800, a, 12), np.linspace(a, c, 80)[1:-1], np.linspace(c, c + 800, 12)] for a, c in ((gx0, X1_), (gy0, Y1_))]; xx, yy = np.meshgrid(fx, fy); ex, ey = np.clip(xx, gx0, X1_), np.clip(yy, gy0, Y1_)
edge = np.array([[ht(a, c) for a, c in zip(r, t)] for r, t in zip(ex, ey)]); out = np.hypot(xx - ex, yy - ey); zz = edge - .2 + (BASE + 6 + 7 * np.sin(xx * .008 + 1) * np.sin(yy * .007) - edge) * ease(0, 260, out); f = quads(*zz.shape); f = f[(out.ravel()[f] > 0).any(1)]
obj('Hinterland • far', mesh('Hinterland • far', np.stack([xx, yy, zz], -1).reshape(-1, 3), f, np.tile(rgb('a9b39c'), (zz.size, 1)), soil, True), 1)
# ================================ 02 road. The repeat isn't drawn again, and where two roads meet, only one of them has a surface
SA = np.concatenate([np.arange(a0, a1, .5) for a0, a1 in once]); SX, SY, ST_ = line(SA)


def inside_other(x, y, a, margin=0.):
    """Is this place on another stretch of road than the one around station a?"""
    out = np.zeros(np.shape(x), bool); R = racing(SA) + margin
    for k in np.flatnonzero((SA % 4 < .5)): far = abs(SA[k] - a) > 40; out |= far & (np.hypot(SX[k] - x, SY[k] - y) < R[k] - .0) & (abs((x - SX[k]) * np.cos(ST_[k]) + (y - SY[k]) * np.sin(ST_[k])) < 2.1)
    return out


pieces = []; edges = [once[0][0]] + [v for p, _, _, _, g in jumps if not again(p) for v in (p - KICK, p + g)] + [once[1][1]]
for a0, a1 in zip(edges[::2], edges[1::2]): pieces += [(a0, a1)] if not (a0 < LAP0 + LAP < a1) else [(a0, LAP0 + LAP), (FORK, a1)]
for k, (a0, a1) in enumerate(pieces):
    a = np.linspace(a0, a1, ceil(a1 - a0) + 1)[:, None]; r = racing(a); wide = np.maximum(width(a), r + .5); half = np.concatenate([np.linspace(0, 1, 9)[1:] * (r - 1.1), r - 1., r - .9, r, r + .1, r + .1 + (wide - r - .1) * np.linspace(0, 1, 4)[1:]], 1); u = np.concatenate([-half[:, ::-1], 0 * r, half], 1); a = a + 0 * u; r = r + 0 * u; x, y, z = cross(a, u); near_ = inside_other(x, y, a)
    c = rgb(PATH) * np.ones((*z.shape, 3)); c = c * (1 + .03 * np.sin(.23 * a + .72 * u)[..., None]); kerb = (abs(u) > r - .95) & (abs(u) < r + .05) & ~near_; c[kerb] = np.where((np.floor(a / 2.6) % 2 == 0)[..., None], rgb(DARK), rgb(LIGHT))[kerb]; c[abs(u) > r + .05] = rgb('b9ad92')
    for p, _ in crests: c[(abs(a - p) < 2) & (abs(u) < r - 1)] = rgb(JUMP)
    f = quads(*z.shape); late = (a0 >= FORK) or a1 == LAP0 + LAP
    if late: f = f[~near_.ravel()[f].all(1)]               # the way out gives way to the lap, and the lap's end to its beginning
    obj('Packed sand • %04d' % max(a0, 0), mesh('Packed sand • %04d' % max(a0, 0), np.stack([x, y, z], -1).reshape(-1, 3), f, c.reshape(-1, 3), dirt, True), 2)
for i, p in [(i, p) for i, p in enumerate(J) if not again(p)]:
    b = Shape(); rows = np.linspace(p - KICK, p, 21); U = np.linspace(-27, 27, 37)
    for u0, u1 in zip(U, U[1:]):
        for j, (a0, a1) in enumerate(zip(rows, rows[1:])): b.face([(*[float(v) for v in cross(a, u)[:2]], float(ramp_z(i, a, u))) for a, u in ((a0, u0), (a0, u1), (a1, u1), (a1, u0))], (JUMP if j % 4 < 2 else 'dba56e') if abs(u0 + u1) < 28 else 'b9ad92')
    b.save('Kick %d • deck' % (i + 1), 2, wood)
for i in (0, 1):                                           # the shortcuts: bare field, the colour of straw. Corn hides them until somebody drives through
    d = cutlen(i); l = np.linspace(0, d, ceil(d) + 1); T = np.linspace(-1, 1, 13); ll = np.repeat(l[:, None], 13, 1); x, y, z = short(i, ll, T[None] * shortcut_width(i, ll)); c = rgb(STRAW) * np.ones((*z.shape, 3)); c[np.floor(ll / 3) % 2 == 0] *= .95
    if i: c[roof(ll, 0) > .05] = rgb(JUMP)
    near_ = np.array([np.hypot(SX - x_, SY - y_).argmin() for x_, y_ in zip(x.ravel(), y.ravel())]).reshape(x.shape); right = (x - SX[near_]) * np.sin(ST_[near_]) - (y - SY[near_]) * np.cos(ST_[near_]); away = np.hypot(SX[near_] - x, SY[near_] - y); skip = (away < racing(SA[near_]) + .3) | ((right > 0) & (away < 40)); f = quads(*z.shape); f = f[~skip.ravel()[f].all(1)]
    obj(PLACES[i] + ' • boardwalk', mesh(PLACES[i] + ' • boardwalk', np.stack([x, y, z], -1).reshape(-1, 3), f, c.reshape(-1, 3), dirt, True), 2)
# ================================ 07 landmarks
b = Shape()                                                # a hay stand: two posts on each side, hay hangs between them
for k in (-1, 1):
    for x in (16.5, 23.): b.tube((k * x, 0, -4), (k * x, 0, 9.), .45, MID, 8)
    b.box((k * 15.5, 0, 9.3), (17., 1.4, .7), DARK).box((k * 19.7, 0, 10.7), (6., 2.4, 2.1), STRAW)
trestle = b.mesh('Breakaway • trestle', enamel); b = Shape()
for k in range(5): b.tube((-6 + 3 * k, -1.5, 1.5), (-6 + 3 * k, 1.5, 1.5), 1.45, (STRAW, 'cbb67b')[k % 2], 14)
b.box((0, 0, 3.1), (14.4, .5, .4), DARK); span = b.mesh('Breakaway • cargo span', enamel)
for j, p in enumerate(bridges, 1): obj('Breakaway • trestle', trestle, 7, at_(p), yaw(p)); obj('DROP %d • cargo span' % j, span, 9, at_(p, 0, 7.5), yaw(p))


def gate(name, p, word, c1):
    b = Shape()
    for k in (-1, 1): b.box((k * 17.5, 0, 4.), (2., 2., 16.), c1)
    b.box((0, 0, 12.6), (36, 1.4, 4.2), DARK).text(word, (0, -.75, 12.6), min(29, len(word) * 2.7), 2.7, LIGHT).save(name, 7, enamel, at_(p), yaw(p))


gate('Race derby • START', 4., 'SHORT CUT', MID); gate('Race derby • FINISH', L + 1.5, 'FINISH', MID)
gate('Race derby • LAP', LAP0 + 22., 'LAP 1 OF 2', LIGHT)
# The airport's fence, 40 m past the finish, with a hole the shape of you and your car: two wheels, a body, a head
b = Shape(); hole = lambda x: 5.6 if abs(x) < 1.6 else 4.4 if abs(x) < 3.2 else 3.4 if abs(x) < 6 else 0
for x in np.arange(-30, 30, .8): x = float(x) + .4; h0 = hole(x); b.box((x, 0, (h0 + 7.4) / 2 - .2 * (h0 == 0)), (.8, .25, 7.4 - h0 + .4 * (h0 == 0)), (LIGHT, MID)[int(abs(x) // 2.4) % 2])
b.save('Airport fence • hole', 7, enamel, at_(L + 42), yaw(L + 42))
b = Shape().box((0, 0, 0), (20, .5, .5), JUMP); o = b.save('LOCK • rising barrier', 8, enamel, at_(L + 41, 0, 9.), yaw(L + 41)); o['blocking'] = False
MX, MY = 250., 80.                                         # a scarecrow in the middle of the lap, for finding your way
Shape().tube((0, 0, -2), (0, 0, 24), 1.1, MID, 8).box((0, 0, 19), (17, 2, 2), MID).box((0, 0, 15), (6, 3, 9), LIGHT).box((0, 0, 26), (5, 5, 5), LIGHT).box((0, 0, 28.8), (9, 9, .9), DARK).save('Scarecrow', 7, enamel, (MX, MY, ht(MX, MY)))
w = beside(JUMP_AT[1] - 8, -36); Shape().box((0, 0, 3.4), (4, 9, 3), MID).box((0, 2.4, 6.4), (3.6, 3.6, 3.4), LIGHT).tube((-3, 2.4, 2.6), (3, 2.4, 2.6), 2.7, DARK, 14).tube((-2.4, -3, 1.5), (2.4, -3, 1.5), 1.6, DARK, 12).save('Tractor', 7, enamel, w, yaw(JUMP_AT[1]) + 1.2)
w = V((*[float(v) for v in line(LAP0 + 420)[:2]], 0)) + V((48, 0, 0)); Shape().tube((0, 0, -3), (0, 0, 26), 8, MID, 16).tube((0, 0, 26), (0, 0, 32), 8.6, LIGHT, 16, 1.).save('Silo', 7, enamel, (w.x, w.y, ht(w.x, w.y)))
# ================================ 08 route furniture, nothing of it is solid
post = Shape().tube((0, 0, -.5), (0, 0, .9), .14, DARK, 8).tube((0, 0, .9), (0, 0, 1.35), .15, LIGHT, 8).mesh('PASS_Post', enamel); flag = Shape().tube((0, 0, -.4), (0, 0, 6.), .1, DARK, 7).face([(0, 0, 5.9), (0, 0, 3.2), (2.2, 0, 4.1), (2.4, 0, 5.4)], JUMP).face([(0, .02, 5.9), (2.4, .02, 5.4), (2.2, .02, 4.1), (0, .02, 3.2)], JUMP).mesh('Sail 0', enamel)


def on_cut(x, y):
    for i in (0, 1):
        x0, y0, t0 = line(cuts[i][0]); l = (x - x0) * cos(t0) + (y - y0) * sin(t0); u = (x - x0) * sin(t0) - (y - y0) * cos(t0)
        if -8 < l < cutlen(i) + 8 and abs(u) < float(shortcut_width(i, min(max(l, 0), cutlen(i)))) + 2: return True
    return False


for a0, a1 in ((-24, LAP0 + LAP), (FORK, L + 28)):
    for a in np.arange(a0, a1, 9.):
        if any(p - 1 < a < p + g + 2 for p, _, _, _, g in jumps): continue
        for k in (-1, 1):
            w = at_(a, k * (float(racing(a)) + .8))
            if not on_cut(w.x, w.y) and not inside_other(np.array(w.x), np.array(w.y), a, 1.2): o = obj('PASS_Post', post, 8, w, yaw(a)); o['blocking'] = False
for i, (p, g, m, h, gap) in enumerate(jumps):
    if again(p): continue
    for k in (-1, 1):
        for l in (-19, -10, -1.5): w = at_(p + l, k * 15.5); w.z = float(ramp_z(i, p + l, k * 15.5)); obj('Sail 0', flag, 8, w, yaw(p) + pi * (k < 0))
        for l in (gap + 3, gap + 15): obj('Sail 0', flag, 8, at_(p + l, k * (float(racing(p + l)) + .85)), yaw(p) + pi * (k < 0))


for i in (0, 1):                                           # two flags at each mouth, so you find the lane from the road
    for l in (30., cutlen(i) - 30.):
        for k in (-1, 1):
            x, y, _ = (float(v) for v in short(i, l, k * (float(shortcut_width(i, l)) + 1.)))
            if not inside_other(np.array(x), np.array(y), -999., 1.5): obj('Sail 0', flag, 8, (x, y, ht(x, y)), yaw(cuts[i][0]) + pi * (k < 0))


def board(word, p, u, turn=0., wide=9., c=DARK, up=5., t2=None, name='Course sign'):
    """Sign beside the road, high enough to stand out of the corn."""
    b = Shape()
    for k in (-1, 1): b.tube((k * wide * .36, .3, -2), (k * wide * .36, .3, up), .2, MID, 8)
    b.box((0, 0, up), (wide, .3, 2.6), c).text(word, (0, -.16, up + (.45 if t2 else 0)), wide * .86, 1.05 if t2 else 1.4, LIGHT)
    if t2: b.text(t2, (0, -.16, up - .75), wide * .7, .6, JUMP)
    return b.save(name, 8, enamel, beside(p, u), yaw(p) + turn)


side = -1.                                                 # both detours swing out to the right, so the shortcut is on the left
board('STRAIGHT THROUGH', cuts[0][0] + 6, -17, 0, 13, t2='IF YOU DARE'); board('OVER THE BARN', cuts[1][0] + 6, -17, 0, 11, t2='IT IS ONLY CORN')
for k, p in zip((1, 0, 2), (JUMP_AT[1], JUMP_AT[0], JUMP_AT[2])): board(('HAY DITCH', 'TRACTOR', 'LAST JUMP')[k], p - 36, 17, 0, 9)
board('LAP 1: LEFT', LAP0 + SPLIT - 12, -18, 0, 10); board('LAP 2: STRAIGHT ON', LAP0 + SPLIT - 12, 18, 0, 13)
b = Shape()                                                # closes the way out in the first lap. The game has to hide it in the second
for x in np.arange(-13.5, 14, 3.): b.box((float(x), 0, 1.2), (2.9, 1.4, 2.6), (STRAW, 'cbb67b')[int(abs(x)) % 2])
for x in (-9, -4.5, 0, 4.5, 9): b.face([(x + .3, -.72, .3), (x + 1.3, -.72, .3), (x - .2, -.72, 1.25), (x + 1.3, -.72, 2.2), (x + .3, -.72, 2.2), (x - 1.2, -.72, 1.25)], DARK)
o = b.save('Lap 1 • way out closed', 8, enamel, at_(FORK + 50), yaw(FORK + 50)); o['blocking'] = False; o['only_in_lap'] = 1
for name, p in (('Line • START', 0.), ('Line • LAP', LAP0), ('Line • FINISH', L)):
    b = Shape()
    for i in range(20):
        for j in range(2): u = -10. + i; b.face([tuple(at_(p + j + a, u + e, .06)) for a, e in ((0, 0), (0, 1), (1, 1), (1, 0))], DARK if (i + j) % 2 else LIGHT)
    b.save(name, 8)


# ================================ 10 markers, named as on race-coast. They follow both laps, so the game needs no idea of laps for them
def point(tag, p, t, **kw):
    o = obj(tag, None, 10, p, t); o.empty_display_type = 'ARROWS'; o.empty_display_size = 1.26
    for k, v in kw.items(): o[k] = v
    return o


def marker(tag, p, u=0., h=.06, **kw): return point(tag, at_(p, u, h), yaw(p), station_m=float(p), **kw)
def free_lane(p, before=36, after=7): return not any(j[0] - before < p < j[0] + j[4] + after for j in jumps)


def spread(a, b, every, **kw):
    """Stations about `every` metres apart that keep clear of the jumps."""
    out = []; p = a
    while p <= b: k = next((p + d for d in np.arange(0, 80, 2.) if free_lane(p + d, **kw)), None); out.append(float(k)); p = k + every
    return [v for v in out if v <= b]


CP = [0.] + spread(74, L - 60, 118) + [L]; RESET = spread(-10, L + 30, 47)
for i, p in enumerate(CP): marker('CP %02d' % i, p, clear_half_width=float(max(14, width(p))), order=i)
for i, p in enumerate(np.arange(-20, L + 14, 10)):
    if not any(j[0] - 21 < p < j[0] + j[4] + 10 for j in jumps): marker('Line %03d' % i, p)
for i, p in enumerate(RESET): marker('Reset %02d' % i, p, 0, .42)
ITEM = [58., cuts[0][0] - 40, cuts[0][0] + 118, cuts[1][0] - 30, cuts[1][0] + 122, JUMP_AT[1] - 62, JUMP_AT[0] + 60, FORK + 66, JUMP_AT[2] + 70]; assert all(free_lane(p) and not again(p) for p in ITEM), [(p, free_lane(p)) for p in ITEM]
for j, p in enumerate(ITEM):
    for i, u in enumerate([-5.4, -1.8, 1.8, 5.4]): marker('Item %02d.%d' % (j, i), p, u, 1)
for j, p in enumerate([-3, -10, -17, -24]):
    for i, u in enumerate([-3.5, 3.5]): marker('Grid %02d' % (2 * j + i + 1), p, u)
marker('Tank 03', L + 38, -3); marker('RaceGate', L + 40, 0, barrier='LOCK • rising barrier'); rescue = []
for i, (p, g, m, h, gap) in enumerate(jumps, 1):
    marker('Jump %d • lip' % i, p, gap_m=float(gap)); marker('Jump %d • catch' % i, p + gap); marker('Jump %d • miss reset' % i, p + gap + 7, 0, .63, forward_speed=21)
    for k in (-1, 1): w = at_(p + gap * .56, k * 4.6); w.z = ht(w.x, w.y) + .4; point('Jump %d • catch volume %d' % (i, k), w, yaw(p), target='Jump %d • miss reset' % i); rescue.append(dict(marker='Jump %d • catch volume %d' % (i, k), target='Jump %d • miss reset' % i, right_m=[-42, 0] if k < 0 else [0, 42], from_lip_m=[-1, gap + 2], below_world_z_m=round(float(grade(p + gap)) - 1.3, 3)))
for j, p in enumerate(bridges, 1): marker('Release %d' % j, p + 7, trigger_target='DROP %d • cargo span' % j); marker('Pivot %d' % j, p, 0, 7.5)
for i, name in enumerate(cut_names):
    d = cutlen(i); t = yaw(cuts[i][0]); st = np.linspace(36, d - 36, 5); lim = [24.] + [(a + c) / 2 for a, c in zip(st, st[1:])] + [d - 24.]; pt = lambda l, u=0., h=0.: V([float(v) for v in short(i, l, u)]) + V((0, 0, h))
    for k, l in enumerate(st):
        point(name + ' • line %d' % k, pt(l, 0, .14), t); point(name + ' • recover %d' % k, pt(l + 5, 0, .59), t, forward_speed=19)
        for e in (-1, 1): w = pt(l, e * (float(shortcut_width(i, l)) + 2.1)); w.z = ht(w.x, w.y) + .4; tag = name + ' • catch %d.%d' % (k, e); point(tag, w, t, target=name + ' • recover %d' % k); rescue.append(dict(marker=tag, target=name + ' • recover %d' % k, side=e, from_fork_m=[round(float(v), 2) for v in lim[k:k + 2]], outside_deck_m=[0, 13], below_deck_m=.65))
    point(name + ' • fork', pt(0), t, main_m=float(cuts[i][0])); point(name + ' • join', pt(d), t, main_m=float(cuts[i][1]))
Path('recovery.json').write_text(json.dumps(rescue, indent=2, ensure_ascii=False) + '\n')
# ================================ 11 corn to look at: a point per patch, one shared piece of corn on each
with db.libraries.load(os.path.abspath('../map-corn/plants/corn.blend')) as (a, b): b.meshes = ['Corn_LOD0', 'Corn_LOD1']
plant = {m.name.split('.')[0]: m for m in b.meshes}; j, i = np.nonzero(cells); px, py = cx0 + (i + .5) * PATCH, cy0 + (j + .5) * PATCH; me = db.meshes.new('Corn cells'); me.vertices.add(len(px)); me.vertices.foreach_set('co', np.c_[px, py, [ht(a, c) for a, c in zip(px, py)]].astype('f').ravel()); me.update()
field = obj('Corn cells', me, 11); field.instance_type = 'VERTS'; field.show_instancer_for_render = field.show_instancer_for_viewport = False; one = obj('Corn patch • one of them', plant['Corn_LOD1'], 11); one.parent = field; plant['Corn_LOD0'].use_fake_user = True
# ================================ 13 light and a camera
sun = db.lights.new('Evening', 'SUN'); sun.energy = 3.6; sun.angle = .06; sun.color = (1, .95, .88); obj('Sun', sun, 13, (0, 0, 150)).rotation_euler = (.85, -.35, -.7); s.world = db.worlds.new('Plain sky'); s.world.use_nodes = True; bg = s.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (.72, .78, .86, 1); bg.inputs[1].default_value = .75
cam = db.cameras.new('start'); cam.lens = 24; cam.clip_end = 5000; o = obj('start', cam, 13, at_(-34, 0, 5)); o.rotation_euler = (at_(20, 0, 3) - o.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = o
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 16; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 3; s.view_settings.view_transform = 'Standard'; s.render.resolution_x, s.render.resolution_y = 1600, 900
bpy.ops.outliner.orphans_purge(do_recursive=True)
for f in list(db.fonts): db.fonts.remove(f)
bpy.context.preferences.filepaths.save_version = 0; tri = lambda m: sum(len(p.vertices) - 2 for p in m.polygons)
print('markers', len(cols[10].objects), 'checkpoints', len(CP), 'resets', len(RESET), 'item rows', len(ITEM), 'corn patches', int(cells.sum()), 'triangles without corn', sum(tri(o.data) for o in s.objects if o.type == 'MESH' and not o.name.startswith('Corn')))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('race-corn.blend'), compress=True); print('MB', round(os.path.getsize('race-corn.blend') / 1e6, 1))
