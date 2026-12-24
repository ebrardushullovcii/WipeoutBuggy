"""Put Black Run into Blender in plain grays, with race-coast's 13 collections and marker names. Run source/land.py first.
python source/build.py   (bpy 5.3.1)   or   blender -b --factory-startup --python-exit-code 1 -P source/build.py
Orange throws you up. Light gray is snow, darker gray is the road, blue-gray is a shortcut."""
import bpy, os, sys, json
sys.path[:0] = [os.path.abspath('source')]
from route import *
from land import mountain, sample, LOW, SKIZ, MOONZ
from mathutils import Matrix, Vector as V
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.name = 'Black Run | ski valley to the moon'; s.unit_settings.system = 'METRIC'; db = bpy.data
NAMES = ['01   |   Land • snow and moon', '02   |   Drive • packed snow, roofs and ice', '03   |   Water • none', '04   |   Rock • the ice bridge', '05   |   Canopy • none', '06   |   Understorey • none', '07   |   Landmarks • houses and gates',
         '08   |   Flags • route furniture', '09   |   Breakaways • intact at frame 1', '10   |   Gameplay • forward local Y', '11   |   Staging • hide for export', '12   |   Neighbours • only to look at', '13   |   Lenses']
cols = {}
for n in NAMES: c = db.collections.new(n); s.collection.children.link(c); cols[int(n[:2])] = c
q = np.load('work/land.npz'); GX, GY, H = q['x'], q['y'], q['z'].astype(float); gx0, gy0, gx1, gy1, ST = float(GX[0, 0]), float(GY[0, 0]), float(GX[0, -1]), float(GY[-1, 0]), 1.5
N = np.load('data/neighbours.npz')
def ht(x, y):
    i = min(max((x - gx0) / ST, 0), H.shape[1] - 1.001); j = min(max((y - gy0) / ST, 0), H.shape[0] - 1.001); a, b = int(i), int(j); r, t = i - a, j - b
    return float((1 - t) * (H[b, a] * (1 - r) + H[b, a + 1] * r) + t * (H[b + 1, a] * (1 - r) + H[b + 1, a + 1] * r))
# ---- Paint: plain grays, named so that the game's import finds the right parent for each
SNOW, HILL, ROAD, LIGHT, DARK, MOON_, STONE, KICK, KICK2, ICE = 'd3d8d8', 'b9c0c1', 'a2a6aa', 'eceeef', '5f656b', 'a9ada8', '868b90', 'e8b27c', 'd99a5c', 'b4c2cb'
def material(n, rough=.85):
    m = db.materials.new(n); m.use_nodes = True; t = m.node_tree; v = t.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Dye'; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; t.links.new(v.outputs[0], b.inputs['Base Color']); return m
snow = material('Pigment • snow'); track = material('Packed snow • track', .8); enamel = material('Marine enamel', .6); wood = material('Salted cedar', .8); far_ = material('Far • haze', .95)
col = lambda c: np.array(list(bytes.fromhex(c))) / 255. if isinstance(c, str) else np.asarray(c, float)
def mix(a, b, t): return col(a) + (col(b) - col(a)) * np.clip(t, 0, 1)
def obj(n, me, c, p=(0, 0, 0), t=0., solid=None):
    o = db.objects.new(n, me); cols[c].objects.link(o); o.location = p; o.rotation_euler.z = t
    if solid is not None: o['solid'] = int(solid)                        # the game's import reads this in collection 07
    return o
def mesh(n, p, f, rgb, mat, smooth=False):
    """Points, faces and one colour per point."""
    m = db.meshes.new(n); p = np.asarray(p, 'f').reshape(-1, 3)
    if isinstance(f, np.ndarray):
        k = f.shape[1]; m.vertices.add(len(p)); m.vertices.foreach_set('co', p.ravel()); m.loops.add(f.size); m.loops.foreach_set('vertex_index', f.astype('i').ravel()); m.polygons.add(len(f)); m.polygons.foreach_set('loop_start', np.arange(0, f.size, k, dtype='i')); m.polygons.foreach_set('use_smooth', np.full(len(f), smooth)); m.update()
    else: m.from_pydata(p.tolist(), [], f); m.update()
    m.materials.append(mat); a = m.color_attributes.new(name='Dye', type='BYTE_COLOR', domain='POINT'); c = np.ones((len(p), 4), 'f'); c[:, :3] = np.clip(rgb, 0, 1) ** 2.2; a.data.foreach_set('color', c.ravel()); m.validate(); return m
def quads(ny, nx): i = np.arange(ny * nx).reshape(ny, nx)[:-1, :-1].ravel(); return np.stack([i, i + 1, i + nx + 1, i + nx], 1)
def grid(n, c, x, y, z, rgb, mat, keep=None, smooth=True, flip=False):
    """A sheet of points, without the squares that aren't kept. Each square is split along its flatter diagonal, so slopes have no saw teeth."""
    f = quads(*z.shape); f = f if keep is None else f[keep.ravel()[f].all(1)]; h = z.ravel()[f]; f = np.where((abs(h[:, 0] - h[:, 2]) <= abs(h[:, 1] - h[:, 3]))[:, None], f[:, [0, 1, 2, 0, 2, 3]], f[:, [0, 1, 3, 1, 2, 3]]).reshape(-1, 3)
    if flip: f = f[:, ::-1]
    used, new = np.unique(f, return_inverse=True); return obj(n, mesh(n, np.stack([x, y, z], -1).reshape(-1, 3)[used], new.reshape(-1, 3), np.broadcast_to(rgb, z.shape + (3,)).reshape(-1, 3)[used], mat, smooth), c)
class Shape:
    """Flat faces, each with its own points and colour."""
    def __init__(b): b.v = []; b.f = []; b.c = []
    def face(b, pts, c): k = len(b.v); b.v += [tuple(map(float, p)) for p in pts]; b.f.append(tuple(range(k, k + len(pts)))); b.c += [col(c)] * len(pts)
    def box(b, p, d, c, t=0.):
        R = Matrix.Rotation(t, 3, 'Z'); h = V(d) / 2; q = lambda i, j, k: V(p) + R @ V((i * h.x, j * h.y, k * h.z))
        for g in ([(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], [(-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1)], [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)], [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)], [(1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)], [(-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)]): b.face([q(*k) for k in g], c)
    def tube(b, p, q, r, c, n=10, r2=None):
        p, q = V(p), V(q); d = (q - p).normalized(); a = d.orthogonal().normalized(); e = d.cross(a); r2 = r if r2 is None else r2
        A, B = ([k + (a * cos(tau * i / n) + e * sin(tau * i / n)) * w for i in range(n)] for k, w in ((p, r), (q, r2)))
        for i in range(n): j = (i + 1) % n; b.face([A[i], A[j], B[j], B[i]], c)
        b.face(A[::-1], c); b.face(B, c)
    def ball(b, p, r, c, n=12):
        p = V(p); P = [[p + V((r * cos(t) * sin(k), r * sin(t) * sin(k), -r * cos(k))) for t in np.linspace(0, tau, n, False)] for k in np.linspace(.12, pi - .12, n // 2 + 1)]
        for A, B in zip(P, P[1:]):
            for i in range(n): j = (i + 1) % n; b.face([A[i], A[j], B[j], B[i]], c)
        b.face(P[0][::-1], c); b.face(P[-1], c)
    def text(b, word, p, w, h, c, t=0.):
        """Letters as a plate, w by h metres, read when looking along +Y."""
        cu = db.curves.new('t', 'FONT'); cu.body = word; cu.align_x = 'CENTER'; cu.resolution_u = 2; o = db.objects.new('t', cu); s.collection.objects.link(o); bpy.context.view_layer.update(); me = db.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        P = np.array([v.co[:] for v in me.vertices]); lo, hi = P.min(0), P.max(0); P = (P - (lo + hi) / 2) / np.maximum(hi - lo, 1e-6); R = Matrix.Rotation(t, 3, 'Z'); P = [V(p) + R @ V((a * w, 0, e * h)) for a, e, g in P]
        for f in me.polygons: b.face([P[i] for i in f.vertices], c)
        db.objects.remove(o); db.curves.remove(cu); db.meshes.remove(me)
    def mesh(b, n, mat): return mesh(n, b.v, b.f, np.array(b.c), mat)
    def save(b, n, c, mat, p=(0, 0, 0), t=0., solid=None): return obj(n, b.mesh(n, mat), c, p, t, solid)
yaw = lambda p: float(line(float(p))[2]) - pi / 2
def at_(p, u=0., h=0.): x, y, z = cross(float(p), float(u)); return V((float(x), float(y), float(z) + h))
def beside(p, u, h=0.): q = at_(p, u); q.z = ht(q.x, q.y) + h; return q
def cut_at(i, l, u=0., h=0.): return V([float(v) for v in short(i, l, u)]) + V((0, 0, h))
def ahead(p, d=1.): t = yaw(p); return V((-sin(t), cos(t), 0)) * d
# ================================================================ 01 land. Steep ground is a little darker, so hills can be read
def shade(z, step, light=SNOW, dark=HILL):
    gy, gx = np.gradient(z, step); return mix(light, dark, ease(.12, .85, np.hypot(gx, gy))[..., None])
grid('Headlands • ground', 1, GX, GY, H, shade(H, ST), snow)
def ski(x, y): return sample('ski', x, y, SKI, SKIZ)
X, Y = N['ski_x'][::3] + SKI[0], N['ski_y'][::3] + SKI[1]; xx, yy = np.meshgrid(X, Y); zz = ski(xx, yy); inside = (xx > gx0) & (xx < gx1) & (yy > gy0) & (yy < gy1)
grid('Hinterland • ski valley', 1, xx, yy, np.where(inside, zz - 2.5, zz), shade(zz, 6.), snow, ~((xx > gx0 + 8) & (xx < gx1 - 8) & (yy > gy0 + 8) & (yy < gy1 - 8)))
sx0, sx1, sy0, sy1 = X[0], X[-1], Y[0], Y[-1]
# Land beyond, only to look at: it starts at the edges of both and runs on down the mountain, flat under the climb
near = lambda a, b, c, d, n: np.r_[np.linspace(a, b, 14)[:-1], np.linspace(b, c, n)[:-1], np.linspace(c, d, 16)]
xx, yy = np.meshgrid(near(-1200, sx0, gx1, 2300, 60), near(-2000, sy0, gy1, 1100, 60)); m_ = mountain(xx, yy); a = np.arange(SKY, L + 260, 20.); cx, cy, _ = line(a); d = np.min(np.hypot(xx[..., None] - cx, yy[..., None] - cy), -1); m_ += ease(420, 120, d) * (LOW + 2 - m_)
ox, oy = np.maximum(np.maximum(gx0 - xx, xx - gx1), 0), np.maximum(np.maximum(gy0 - yy, yy - gy1), 0); out1 = np.hypot(ox, oy); e1 = np.array([[ht(a, b) for a, b in zip(r, t)] for r, t in zip(xx, yy)])
out2 = np.hypot(np.maximum(np.maximum(sx0 - xx, xx - sx1), 0), np.maximum(np.maximum(sy0 - yy, yy - sy1), 0)); e2 = ski(np.clip(xx, sx0, sx1), np.clip(yy, sy0, sy1))
z = m_ + 9 * np.sin(xx * .011 + 1) * np.sin(yy * .013); w1, w2 = ease(170, 0, out1), ease(170, 0, out2); z = z * (1 - w1) * (1 - w2) + (e1 * w1 + e2 * w2 * (1 - w1)) * (1 - (1 - w1) * (1 - w2)) / np.maximum(w1 + w2 * (1 - w1), 1e-9)
under_near = (out1 == 0) | (out2 == 0); z = np.where(under_near, z - 6, z); deep = (np.minimum(np.minimum(xx - gx0, gx1 - xx), np.minimum(yy - gy0, gy1 - yy)) > 60) | (np.minimum(np.minimum(xx - sx0, sx1 - xx), np.minimum(yy - sy0, sy1 - yy)) > 60)
grid('Hinterland • far', 1, xx, yy, z, mix(SNOW, HILL, .55), snow, ~deep)
# The moon ends at its own round edge and has a round belly, so it floats
mx, my, mz, oval = (q[k].astype(float) for k in ('mx', 'my', 'mz', 'oval')); a = np.arctan2((my - MOON[1]) / 249, (mx - MOON[0]) / 294); f = np.minimum(1, 1 / np.maximum(oval, 1e-6))
rx, ry = MOON[0] + (mx - MOON[0]) * f, MOON[1] + (my - MOON[1]) * f; ring = oval < 1.012; from scipy.ndimage import map_coordinates
rz = map_coordinates(mz, [(ry - my[0, 0]) / 2, (rx - mx[0, 0]) / 2], order=1); grid('Hinterland • moon', 1, rx, ry, rz, shade(mz, 2., MOON_, '8d918d'), snow, ring)
t = np.linspace(0, tau, 97); r = np.cos(np.linspace(0, pi / 2, 12))[:, None] ** .8; ex, ey = MOON[0] + 294 * np.cos(t), MOON[1] + 249 * np.sin(t); ez = map_coordinates(mz, [(ey - my[0, 0]) / 2, (ex - mx[0, 0]) / 2], order=1); drop = np.sin(np.linspace(0, pi / 2, 12))[:, None]
bx, by = MOON[0] + 294 * np.cos(t) * r, MOON[1] + 249 * np.sin(t) * r; bz = ez * (1 - drop) + drop * 24; grid('Moon • belly', 12, bx, by, bz, mix(MOON_, DARK, .45 * drop[..., None]), far_, flip=True)
# ================================================================ 02 road
kerb = lambda a: np.where((np.floor(a / 2.6) % 2 == 0)[..., None], col(DARK), col(LIGHT))
for k, (a0, a1) in enumerate(sand):
    a = np.linspace(a0, a1, ceil(a1 - a0) + 1)[:, None]; r = racing(a); full = np.maximum(window(over - ARCH - 2, over + ARCH + 2, a, 6), window(SKY - 14, L + 60, a, 12)); wide = np.maximum(np.maximum(width(a), r + .5), (shoulder(a) + 2) * full)
    half = np.concatenate([np.linspace(0, 1, 13)[1:] * (r - 1.3), r - 1.25, r - .95, r + .05, r + .35, r + .35 + (wide - r - .35) * np.linspace(0, 1, 9)[1:]], 1); u = np.concatenate([-half[:, ::-1], 0 * r, half], 1); a = a + 0 * u; r = r + 0 * u; x, y, z = cross(a, u)
    c = mix(ROAD, 'b4b8bb', ease(.6, .8, np.sin(a * tau / 13))[..., None] * .6); c = c + (kerb(a) - c) * (ease(r - 1.25, r - .95, abs(u)) * ease(r + .35, r + .05, abs(u)))[..., None]; c = c + (col('c3c8ca') - c) * (ease(r + .2, r + .5, abs(u)))[..., None]
    for p, q_ in crests: c = c + (col(KICK) - c) * (ease(5, 2.5, abs(a - p + 3)) * ease(1., .85, abs(u) / r))[..., None]                                        # orange: here you take off
    for p, (h, _) in zip(lips, HOPS): c = c + (col(KICK) - c) * (ease(p - RAMP * h * .75, p - RAMP * h * .75 + 1, a) * ease(p + 1.5, p + .5, a) * ease(1., .85, abs(u) / r))[..., None]
    grid('Packed snow • %04d' % max(a0, 0), 2, x, y, z, c, track)
for i, (p, *_) in enumerate(jumps):                                       # wooden kicks with a snow wing on both sides
    for name, U, mat in (('Kick %d • deck' % (i + 1), [np.linspace(-15, 15, 21)], wood), ('Runout %d • snow' % (i + 1), [np.linspace(-27, -15, 9), np.linspace(15, 27, 9)], track)):
        b = Shape(); rows = np.linspace(p - 20, p, 41)
        for us in U:
            for u0, u1 in zip(us, us[1:]):
                for j, (a0, a1) in enumerate(zip(rows, rows[1:])):
                    P = [(float(line(a)[0] + sin(line(a)[2]) * u), float(line(a)[1] - cos(line(a)[2]) * u), float(ramp_z(i, a, u))) for a, u in ((a0, u0), (a0, u1), (a1, u1), (a1, u0))]; mid = abs(u0 + u1) / 2
                    b.face(P, KICK2 if ((a0 - p) + mid * .55) % 6.7 < 2.3 and mid < 9.5 else KICK if mat is wood else HILL)
        b.save(name, 2, mat)
def strip(name, i, paint, mat):
    l_ = np.linspace(0, cutlen(i), ceil(cutlen(i)) + 1); b = Shape(); T = np.linspace(-1, 1, 15)
    for a, c in zip(l_, l_[1:]):
        w0, w1 = (float(shortcut_width(i, k)) for k in (a, c))
        for t0, t1 in zip(T, T[1:]): b.face([cut_at(i, l, t * w) for l, t, w in ((a, t0, w0), (a, t1, w0), (c, t1, w1), (c, t0, w1))], paint((a + c) / 2, abs(t0 + t1) / 2 * w0, w0))
    b.save(name, 2, mat)
arrow = lambda l, u: (l + u * .8) % 14 < 1.6 and u < 5
TOWN = (58., cutlen(0) - 58.)
strip('Chalet Roofs • boardwalk', 0, lambda l, u, w: (DARK if int(l / 2) % 2 else LIGHT) if u > w - .8 else KICK if any(-9 < l - p < 1 for p in (72., 118.)) else DARK if arrow(l, u) else ('9fb0ba' if TOWN[0] < l < TOWN[1] and int((l - TOWN[0]) / ((TOWN[1] - TOWN[0]) / 6)) % 2 else ICE), wood)
strip('Bob Run • boardwalk', 1, lambda l, u, w: (DARK if int(l / 2) % 2 else LIGHT) if u > w - .8 else DARK if arrow(l, u) else ICE if int(l / 6) % 2 else 'a7b6c0', wood)
# ================================================================ 04 the bridge of ice: you drive over it and then under it. What you see is what you drive on
b = Shape(); xs = np.linspace(-ARCH, ARCH, 24); R = []
for v in xs:
    k = min(1, abs(v) / 30.); a = over + v; w = float(shoulder(a)) + 2; o = []
    for u in (-w, -10.6, -7.6, 0, 7.6, 10.6, w): x, y, z = cross(a, u); o.append((x, y, float(z) - .45))
    for u in (w - 2.5, 5, -5, 2.5 - w): x, y, z = cross(a, u); o.append((x, y, float(grade(a)) - 2.6 - 5. * k ** 4))
    R.append(o)
for i, (p, q_) in enumerate(zip(R, R[1:])):
    for j in range(11): k = (j + 1) % 11; b.face([p[j], q_[j], q_[k], p[k]], ICE if j in (6, 10) else '94a3ad')
b.face(R[0], ICE); b.face(R[-1][::-1], ICE); b.save('Ice bridge', 4, snow)
# ================================================================ 07 landmarks
b = Shape(); n = 6; t = yaw(cuts[0][0])                                   # six chalets under the roofs. You drive over them, so they never stop a car
for k in range(n):
    d = (TOWN[1] - TOWN[0]) / n; l = TOWN[0] + d * (k + .5); top = min(float(deck(0, l + e)) for e in np.linspace(-d / 2, d / 2, 7)) - .35; w = float(shortcut_width(0, l)); p = cut_at(0, l); g = min(ht(*cut_at(0, l, u)[:2]) for u in (-6, 0, 6)) - .6
    b.box((p.x, p.y, (top + g) / 2), (2 * w - 1.2, d - 3, top - g), [STONE, '9aa0a5'][k % 2], t); b.box((p.x, p.y, top - .1), (2 * w - .3, d - 1.2, .5), LIGHT, t)
b.save('Chalets', 7, enamel, solid=0); b = Shape()
for l in np.arange(20, cutlen(0) - 10, 11):                               # posts under the planks before and after them
    if TOWN[0] - 2 < l < TOWN[1] + 2: continue
    for k in (-1, 1):
        p = cut_at(0, l, k * (float(shortcut_width(0, l)) - .7)); g = ht(p.x, p.y)
        if p.z - g > .8: b.tube((p.x, p.y, g - 1), (p.x, p.y, p.z - .15), .3, STONE, 7)
b.save('Chalet Roofs • posts', 7, wood, solid=0)
b = Shape(); w = 20.                                                      # the frozen waterfall under the second lip: ice columns, only to look at
p = J[1]
for i, u in enumerate(np.arange(-26, 26.1, 2.6)): a = at_(p, u) + ahead(p, .9); a.z = float(ramp_z(1, p, u)) - .5; e = a + ahead(p, 2.4 + .8 * sin(i * 2.3)); e.z = float(grade(p + 24)) - 11; b.tube(a, e, 1.15, [ICE, 'c3d0d7'][i % 2], 7, 1.7)
b.save('Frozen waterfall', 7, enamel, solid=0)
def gate(name, p, word, side, c):
    b = Shape()
    for k in (-1, 1): b.tube((k * side, 0, -5), (k * side, 0, 12), 1.2, c, 12); b.ball((k * side, 0, 12.6), 1.7, LIGHT)
    b.box((0, 0, 11.6), (2 * side, 1.2, 4), DARK); b.text(word, (0, -.65, 11.6), min(1.6 * side, len(word) * 2.7), 2.6, LIGHT); b.save(name, 7, enamel, at_(p), yaw(p), solid=1)
gate('Race derby • START', 4., 'BLACK RUN', float(shoulder(4.)) + 3.4, STONE); gate('Race derby • FINISH', L + 1.5, 'FINISH', float(shoulder(L)) + 3.4, STONE)
b = Shape()                                                              # Soft clouds carry the road through the sky. They never stop a car
av = np.arange(SKY - 8, EDGE + 6, 5.)
def cloud(a): w = float(shoulder(a)) + 2.; puff = 1 + .22 * sin(a * .37) + .16 * sin(a * .9 + 1); return [at_(a, u, -h) for u, h in ((-w, .12), (-w - 1.2 * puff, 1.6), (-w + 2, 4.2 * puff), (-w * .45, 6.4 * puff), (w * .45, 6.4 * puff), (w - 2, 4.2 * puff), (w + 1.2 * puff, 1.6), (w, .12))]
R = [cloud(a) for a in av]
for i, (p, q_) in enumerate(zip(R, R[1:])):
    for j in range(7): b.face([p[j], q_[j], q_[j + 1], p[j + 1]][::-1], [LIGHT, 'e0e3e5', 'd0d4d7', 'c4c9cc', 'd0d4d7', 'e0e3e5', LIGHT][j])
b.save('Cloud road', 7, snow, solid=0)
# ---- The three DROPs: posts beyond the shoulder, and what hangs between them
def span(k):
    b = Shape()
    if k == 1:                                                            # a gondola
        b.box((0, 0, 1.2), (13.6, 3.6, 3.2), KICK); b.box((0, 0, 3.), (14.2, 4., .5), DARK)
        for x in (-4.6, -1.6, 1.6, 4.6): b.box((x, -1.82, 1.6), (2.2, .1, 1.3), LIGHT)
        for x in (-4, 4): b.tube((x, 0, 3.2), (x, 0, 5.2), .2, DARK, 6)
    elif k == 2: b.tube((-7, 0, 1.6), (4, 0, 1.6), 1.7, KICK, 14); b.tube((4, 0, 1.6), (7.2, 0, 1.6), 1.7, DARK, 14, 2.4); b.box((-3, 0, -.4), (5, 3, .8), DARK)      # a snow cannon
    else:                                                                 # a satellite
        b.box((0, 0, 1.6), (4, 3.4, 3.2), KICK)
        for e in (-1, 1): b.box((e * 5, 0, 1.6), (5.4, 2.6, .3), DARK); b.box((e * 5, 0, 1.78), (4.8, .2, .1), LIGHT)
        b.tube((0, -1.7, 1.6), (0, -2.6, 1.6), .5, LIGHT, 12, 1.7)
    b.text('LOOK UP', (0, -2.65 if k == 3 else -1.95 if k == 1 else -2.45, .1 if k != 2 else 3.6), 7, .8, DARK); return b.mesh('Breakaway • cargo span %d' % k, enamel)
for j, p in enumerate(bridges, 1):
    side = max(float(shoulder(a)) for a in (p - 2, p, p + 2)) + (18, 7, 14)[j - 1]; b = Shape()
    for k in (-1, 1): b.tube((k * side, 0, -12 if p > SKY - 40 else min(-2., min(ht(*at_(p, k * side)[:2]) - at_(p).z, 0) - 1.)), (k * side, 0, 13), .8, STONE, 10)
    b.tube((-side, 0, 12.8), (side, 0, 12.8), .3, DARK, 7); b.save('Breakaway • trestle %d' % j, 7, enamel, at_(p), yaw(p), solid=1); obj('DROP %d • cargo span' % j, span(j), 9, at_(p, 0, 7.5), yaw(p))
# ---- Things to laugh at up there, all beside the road and open to drive through
b = Shape(); b.ball((0, 0, 0), 5., LIGHT, 14); b.tube((0, 0, -5), (0, 0, -10), .08, DARK, 5); b.box((0, 0, -10.8), (1.6, 1.6, 1.6), DARK); b.save('Weather balloon', 7, enamel, at_(lips[2] + 26, 41, 13), solid=0)
b = Shape(); b.box((0, 0, 0), (9, 7, .5), LIGHT); b.box((0, .9, .6), (2.6, 2.2, .8), STONE); b.tube((0, .9, 1.), (0, .9, 3.), .75, KICK, 10); b.ball((0, .9, 3.7), .8, LIGHT, 10); b.text('RECORD: 1 STAR', (0, -3.52, 1.6), 8, 1., DARK); b.save('Record holder', 7, enamel, at_(lips[4] + 34, -44, 7), yaw(lips[4]) + .4, solid=0)
RINGS = [(lips[k] + f * HOPS[k][0], h) for k, f, h in ((1, .34, 6.2), (3, .36, 7.2), (5, .38, 8.4))]
b = Shape(); P = [V((5.6 * cos(a), 0, 5.6 * sin(a))) for a in np.linspace(0, tau, 25)]
for i, (p, q_) in enumerate(zip(P, P[1:])): b.tube(p, q_, .42, KICK if i // 3 % 2 else LIGHT, 7)
ring_mesh = b.mesh('Ring', enamel)
for p, h in RINGS: obj('Ring', ring_mesh, 7, at_(p, 0, h), yaw(p), solid=0)
# ================================================================ 08 route furniture, all drive-through
def checker(name, p):
    b = Shape(); w = 13 if p > 9 else 10
    for i in range(2 * w):
        for j in range(2): b.face([at_(p + j + a, i - w + e, .06) for a, e in ((0, 0), (0, 1), (1, 1), (1, 0))], DARK if (i + j) % 2 else LIGHT)
    b.save(name, 8, enamel)
checker('Line • START', 0.); checker('Line • FINISH', L)
b = Shape()
for z0, z1, c in ((-.5, .6, DARK), (.6, 1., LIGHT), (1., 1.4, KICK2)): b.tube((0, 0, z0), (0, 0, z1), .13, c, 7)
post = b.mesh('PASS_Post', enamel); b = Shape(); b.tube((0, 0, -.4), (0, 0, 6), .1, DARK, 6)
for e in (0, .02): P = [(0, e, 5.9), (0, e, 3.2), (2.3, e, 4.6)]; b.face(P if e else P[::-1], KICK2)
flag = b.mesh('Sail 0', enamel)
def on_cut(x, y):
    for i, (a0, _) in enumerate(cuts):
        x0, y0, t0 = line(a0); l = (x - x0) * cos(t0) + (y - y0) * sin(t0); u = (x - x0) * sin(t0) - (y - y0) * cos(t0)
        if -8 < l < cutlen(i) + 8 and abs(u) < float(shortcut_width(i, min(max(l, 0), cutlen(i)))) + 2: return True
    return False
for a in np.arange(-24, L + 28, 9.):
    if any(p - 1 < a < p + j[4] + 2 for j in jumps for p in (j[0],)): continue
    for k in (-1, 1):
        q_ = at_(a, k * (float(racing(a)) + .8))
        if not on_cut(q_.x, q_.y): obj('PASS_Post', post, 8, q_, yaw(a))
for i, (p, g, m, h, gap) in enumerate(jumps):
    for k in (-1, 1):
        for l in (-19, -10, -1.5): q_ = at_(p + l, k * 15.5); q_.z = float(ramp_z(i, p + l, k * 15.5)); obj('Sail 0', flag, 8, q_, yaw(p) + pi * (k < 0))
        for l in (gap + 3, gap + 15): obj('Sail 0', flag, 8, at_(p + l, k * (float(racing(p + l)) + .85)), yaw(p) + pi * (k < 0))
def board(word, p, u, turn=0., w=9., t2=None):
    """Sign beside the road, read from the car."""
    b = Shape(); up = 4.4
    for k in (-1, 1): b.tube((k * w * .36, .3, -4), (k * w * .36, .3, up), .2, STONE, 7)
    b.box((0, 0, up), (w, .3, 2.6), DARK); b.text(word, (0, -.17, up + (.45 if t2 else 0)), w * .86, 1.05 if t2 else 1.3, LIGHT)
    if t2: b.text(t2, (0, -.17, up - .7), w * .75, .55, KICK)
    b.save('Course sign', 8, enamel, beside(p, u), yaw(p) + turn)
board('CHALET ROOFS', cuts[0][0] - 1, -18.5, -.12, 9, 'QUIET HOURS: ALWAYS'); board('BOB RUN', cuts[1][0] - 1, -18.5, -.12, 9, 'NO BOB NEEDED')      # both shortcuts go straight on
board('CLOSED', J[0] - 34, 19); board('FROZEN WATERFALL', J[1] - 34, 19, 0, 12); board('SKI JUMP', J[2] - 34, 19); board('LAST LIFT UP', UP - 20, -31, 0, 9, 'NEXT STOP: MOON')
# Fir trees as plain cones, far enough beside the road
rnd = np.random.default_rng(1911); sA = np.arange(-40, L, 2.); lx, ly, _ = line(sA); sh = shoulder(sA); cl = np.hstack([np.array(short(i, np.arange(0, cutlen(i), 3.))[:2]) for i in (0, 1)]); firs = []
for h in (8., 12.): b = Shape(); b.tube((0, 0, -1), (0, 0, h * .2), .3, DARK, 6); b.tube((0, 0, h * .15), (0, 0, h), h * .24, '7e878a', 8, .05); firs.append(b.mesh('Plain fir %d' % h, enamel))
steep = np.hypot(*np.gradient(H, ST)); taken = []
while len(taken) < 260:
    a = rnd.uniform(-30, UP - 30); u = rnd.choice([-1, 1]) * rnd.uniform(24, 85); p = at_(a, u); d = np.hypot(lx - p.x, ly - p.y) - sh; i, j = int((p.x - gx0) / ST), int((p.y - gy0) / ST)
    if not (3 < i < H.shape[1] - 3 and 3 < j < H.shape[0] - 3) or d.min() < 8 or np.hypot(cl[0] - p.x, cl[1] - p.y).min() < 32 or steep[j, i] > .6 or any(abs(a - k) < 70 and abs(u) < 60 for k in J) or any(np.hypot(p.x - x, p.y - y) < 5 for x, y in taken): continue
    taken.append((p.x, p.y)); obj('Plain fir', firs[len(taken) % 2], 8, (p.x, p.y, ht(p.x, p.y) - .1), rnd.uniform(0, tau))
# ================================================================ 10 markers, named as on race-coast
def point(tag, p, t, **kw):
    o = obj(tag, None, 10, p, t); o.empty_display_type = 'ARROWS'; o.empty_display_size = 1.26
    for k, v in kw.items(): o[k] = v
    return o
def marker(tag, p, u=0., h=.06, **kw): return point(tag, at_(p, u, h), yaw(p), station_m=float(p), **kw)
def free_lane(p, before=36, after=7): return not any(j[0] - before < p < j[0] + j[4] + after for j in jumps)
CP = [0, 80, 326, 430, 520, 640, 742, 850, 978, 1070, 1210, 1352, 1490, 1562, 1705, 1880, 2010, L]
for i, p in enumerate(CP): marker('CP %02d' % i, p, clear_half_width=float(max(14, width(p))), order=i)
for i, p in enumerate(np.arange(-20, L + 14, 10)):
    if not any(j[0] - 21 < p < j[0] + j[4] + 10 for j in jumps): marker('Line %03d' % i, p)
RESET = [-10, 60, 122, 184, 240, 296, 326, 392, 440, 486, 512, 584, 640, 690, 742, 800, 860, 920, 980, 1030, 1076, 1130, 1190, 1250, 1310, 1352, 1396, 1474, 1520, 1562, 1622, 1690, 1770, 1860, 1960, 2080, 2130]; assert all(free_lane(p) for p in RESET), [p for p in RESET if not free_lane(p)]
for i, p in enumerate(RESET): marker('Reset %02d' % i, p, 0, .42)
ITEM = [46, 246, 400, 470, 620, 790, 1000, 1165, 1330, 1500, lips[1] - 14, lips[3] - 16, lips[5] - 18]; assert all(free_lane(p) for p in ITEM)
for j, p in enumerate(ITEM):
    for i, u in enumerate([-5.4, -1.8, 1.8, 5.4]): marker('Item %02d.%d' % (j, i), p, u, 1)
for j, p in enumerate([-3, -10, -17, -24]):
    for i, u in enumerate([-3.5, 3.5]): marker('Grid %02d' % (2 * j + i + 1), p, u)
marker('Tank 03', L + 38, -3); marker('RaceGate', L + 12, 0, barrier='none', map_offset_x=MOON[0], map_offset_y=MOON[1], map_offset_z=MOONZ)      # the moon's own arrival spot; there's no gate that closes
for i, (p, h) in enumerate(RINGS): marker('Ring %02d' % i, p, 0, h, radius_m=5.2)
for i, (p, g, m, h, gap) in enumerate(jumps, 1):
    marker('Jump %d • lip' % i, p, gap_m=float(gap)); marker('Jump %d • catch' % i, p + gap); marker('Jump %d • miss reset' % i, p + gap + 7, 0, .63, forward_speed=21)
    for k in (-1, 1): q_ = at_(p + gap * .56, k * 4.6); q_.z = ht(q_.x, q_.y) + .4; point('Jump %d • catch volume %d' % (i, k), q_, yaw(p), target='Jump %d • miss reset' % i)
for j, p in enumerate(bridges, 1): marker('Release %d' % j, p + 7, trigger_target='DROP %d • cargo span' % j); marker('Pivot %d' % j, p, 0, 7.5)
rescue = []
for i, (p, g, m, h, gap) in enumerate(jumps, 1):
    for k in (-1, 1): rescue.append(dict(marker='Jump %d • catch volume %d' % (i, k), target='Jump %d • miss reset' % i, right_m=[-42, 0] if k < 0 else [0, 42], from_lip_m=[-1, gap + 2], below_world_z_m=round(float(grade(p + gap)) - 1.3, 3)))
for i, name in enumerate(cut_names):
    d = cutlen(i); t = yaw(cuts[i][0]); st = np.linspace(48, d - 48, 5); lim = [34.] + [(a + c) / 2 for a, c in zip(st, st[1:])] + [d - 34.]
    for k, l in enumerate(st):
        point(name + ' • line %d' % k, cut_at(i, l, 0, .14), t); point(name + ' • recover %d' % k, cut_at(i, l + 5, 0, .59), t, forward_speed=19)
        for e in (-1, 1):
            q_ = cut_at(i, l, e * (float(shortcut_width(i, l)) + 2.1)); q_.z = ht(q_.x, q_.y) + .4; tag = name + ' • catch %d.%d' % (k, e); point(tag, q_, t, target=name + ' • recover %d' % k); rescue.append(dict(marker=tag, target=name + ' • recover %d' % k, side=e, from_fork_m=[round(float(v), 2) for v in lim[k:k + 2]], outside_deck_m=[0, 13], below_deck_m=.65))
    point(name + ' • fork', cut_at(i, 0), t, main_m=float(cuts[i][0])); point(name + ' • join', cut_at(i, d), t, main_m=float(cuts[i][1]))
Path('recovery.json').write_text(json.dumps(rescue, indent=2, ensure_ascii=False) + '\n', encoding='utf8')
# ================================================================ light and sky
sun = db.lights.new('Winter sun', 'SUN'); sun.energy = 3.4; sun.angle = .03; sun.color = (1, .95, .88); o = db.objects.new('Winter sun', sun); cols[13].objects.link(o); o.rotation_euler = V((-.5, .45, .62)).normalized().to_track_quat('Z', 'Y').to_euler()
w = s.world = db.worlds.new('Clear and cold'); w.use_nodes = True; t = w.node_tree; co = t.nodes.new('ShaderNodeTexCoord'); sp = t.nodes.new('ShaderNodeSeparateXYZ'); ra = t.nodes.new('ShaderNodeValToRGB'); t.links.new(co.outputs['Generated'], sp.inputs[0]); t.links.new(sp.outputs[2], ra.inputs[0]); t.links.new(ra.outputs[0], t.nodes['Background'].inputs[0]); e = ra.color_ramp.elements
e[0].position = 0; e[0].color = (*(col('dde3e8') ** 2.2), 1); e[1].position = .6; e[1].color = (*(col('7f93a6') ** 2.2), 1); t.nodes['Background'].inputs[1].default_value = .8
s.render.engine = 'CYCLES'; s.cycles.samples = 16; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 3; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.resolution_x, s.render.resolution_y = 1600, 900
cam = db.cameras.new('start'); cam.lens = 24; cam.clip_end = 5000; o = obj('start', cam, 13, at_(-34, 0, 5)); o.rotation_euler = (at_(20, 0, 3) - o.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = o
bpy.ops.outliner.orphans_purge(do_recursive=True)
for f in list(db.fonts): db.fonts.remove(f)
bpy.context.preferences.filepaths.save_version = 0
print('markers', len(cols[10].objects), 'objects', len(s.objects), 'triangles', sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in s.objects if o.type == 'MESH')); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('race-black-run.blend'), compress=True); print('MB', round(os.path.getsize('race-black-run.blend') / 1e6, 1))
