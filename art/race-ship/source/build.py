"""Puts the gray track into race-ship.blend, with the 13 collections and the marker names of the other two races.
python source/build.py   (Blender 5.3 as a Python module: pip install bpy). Run land.py first."""
import bpy, json, random, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path[:0] = [str(HERE)]
from route import *
import rooms
from mathutils import Matrix, Vector as V

bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.name = 'Abandon Ship | the ship to the corn'; s.unit_settings.system = 'METRIC'; db = bpy.data; rnd = random.Random(7)
NAMES = ['01   |   Land • sea floor, beach, corn', '02   |   Drive • road, kicks, shortcuts', '03   |   Water • only to look at', '04   |   Ship • floor and walls', '05   |   Canopy • none yet', '06   |   Understorey • corn',
         '07   |   Landmarks • hull, roof, gates', '08   |   Flags • route furniture', '09   |   Breakaways • intact at frame 1', '10   |   Gameplay • forward local Y', '11   |   Staging • hide for export', '12   |   Neighbours • only to look at', '13   |   Lenses']
cols = {}
for n in NAMES: c = db.collections.new(n); s.collection.children.link(c); cols[int(n[:2])] = c


# ---- Paint. The names tell the game's import what a surface is made of, and neither may hold the word for frozen water
def material(n, rough=.85, glow=0.):
    m = db.materials.new(n); m.use_nodes = True; t = m.node_tree; v = t.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Dye'; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; t.links.new(v.outputs[0], b.inputs['Base Color'])
    if glow: t.links.new(v.outputs[0], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = glow; return m
soil = material('Pigment • beach'); dirt = material('Compressed sand • track', .9); wood = material('Salted cedar • deck', .8); enamel = material('Marine enamel', .6); lamp = material('Lamp glow', .5, 3.); water = material('Lagoon • ripples', .35)
white, light, mid, dark, ink, amber, teal = 'e6e6e2', 'cfcfcb', 'aaaaa7', '83858a', '4a4e55', 'c79a4c', '5b8f8c'      # grays, amber for what throws you up, teal for shortcuts
col = lambda c: np.array(list(bytes.fromhex(c))) / 255. if isinstance(c, str) else np.asarray(c, float)


def obj(n, me, c, p=(0, 0, 0), t=0.): o = db.objects.new(n, me); cols[c].objects.link(o); o.location = p; o.rotation_euler.z = t; return o


def mesh(n, p, f, rgb, mat, smooth=False):
    """Points, faces (all with the same number of corners) and a colour for each point."""
    p = np.asarray(p, 'f').reshape(-1, 3); m = db.meshes.new(n)
    if isinstance(f, np.ndarray):
        k = f.shape[1]; m.vertices.add(len(p)); m.vertices.foreach_set('co', p.ravel()); m.loops.add(f.size); m.loops.foreach_set('vertex_index', f.astype('i').ravel()); m.polygons.add(len(f)); m.polygons.foreach_set('loop_start', np.arange(0, f.size, k, dtype='i')); m.polygons.foreach_set('use_smooth', np.full(len(f), smooth)); m.update()
    else: m.from_pydata(p.tolist(), [], f); m.update()
    m.materials.append(mat); a = m.color_attributes.new(name='Dye', type='BYTE_COLOR', domain='POINT'); c = np.ones((len(p), 4), 'f'); c[:, :3] = np.clip(rgb, 0, 1) ** 2.2; a.data.foreach_set('color', c.ravel()); m.validate(); return m


def quads(ny, nx): i = np.arange(ny * nx).reshape(ny, nx)[:-1, :-1].ravel(); return np.stack([i, i + 1, i + nx + 1, i + nx], 1)


class Shape:
    """Flat faces, each with its own points and colour."""
    def __init__(b): b.v = []; b.f = []; b.c = []
    def face(b, pts, c): k = len(b.v); b.v += [tuple(map(float, p)) for p in pts]; b.f.append(tuple(range(k, k + len(pts)))); b.c += [col(c)] * len(pts)
    def box(b, p, d, c, t=0.):
        R = Matrix.Rotation(t, 3, 'Z'); h = V(d) / 2; q = lambda i, j, k: V(p) + R @ V((i * h.x, j * h.y, k * h.z))
        for g in ([(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], [(-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1)], [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)], [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)], [(1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)], [(-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)]): b.face([q(*k) for k in g], c)
    def tube(b, p, q, r, c, n=10, r2=None):
        p, q = V(p), V(q); d = (q - p).normalized(); a = d.orthogonal().normalized(); e = d.cross(a); r2 = r if r2 is None else r2; A, B = ([o + (a * cos(tau * i / n) + e * sin(tau * i / n)) * k for i in range(n)] for o, k in ((p, r), (q, r2)))
        for i in range(n): j = (i + 1) % n; b.face([A[i], A[j], B[j], B[i]], c)
        b.face(A[::-1], c); b.face(B, c)
    def text(b, word, p, w, h, c, t=0.):
        """The game's own font, w by h metres, facing local -Y."""
        cu = db.curves.new('t', 'FONT'); cu.body = word; cu.font = font; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = .02; cu.resolution_u = 2; o = db.objects.new('t', cu); s.collection.objects.link(o); bpy.context.view_layer.update(); me = db.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        P = np.array([v.co[:] for v in me.vertices]); lo, hi = P.min(0), P.max(0); P = (P - (lo + hi) / 2) / np.maximum(hi - lo, 1e-6); R = Matrix.Rotation(t, 3, 'Z'); P = [V(p) + R @ V((x * w, -z * .12, y * h)) for x, y, z in P]
        for f in me.polygons: b.face([P[i] for i in f.vertices], c)
        db.objects.remove(o); db.curves.remove(cu); db.meshes.remove(me)
    def save(b, n, c, mat, p=(0, 0, 0), t=0.): return obj(n, mesh(n, b.v, b.f, np.array(b.c), mat), c, p, t)
font = db.fonts.load(str((ROOT / '../screens/fonts/BowlbyOne-Regular.ttf').resolve()))
yaw = lambda a: float(line(float(a))[2]) - pi / 2                          # turns local +Y into the way forward


def on(a, u=0., h=0.): x, y, z = cross(float(a), float(u)); return V((float(x), float(y), float(z) + h))
def cut_at(i, l, u=0., h=0.): return V([float(v) for v in short(i, l, u)]) + V((0, 0, h))
def free(a, before=36, after=7): return not any(j[0] - before < a < j[0] + j[4] + after for j in jumps)
def mixed(a, b, k): return col(a) + (col(b) - col(a)) * np.clip(np.asarray(k, float), 0, 1)[..., None]


# ================================================================ 01 land
q = np.load(ROOT / 'work/land.npz'); GX, GY, H = q['x'], q['y'], q['z'].astype(float); X, Y = np.meshgrid(GX, GY); f = quads(*H.shape); z = H.ravel()[f]; flat = abs(z[:, 0] - z[:, 2]) <= abs(z[:, 1] - z[:, 3])
f = np.where(flat[:, None], f[:, [0, 1, 2, 0, 2, 3]], f[:, [0, 1, 3, 1, 2, 3]]).reshape(-1, 3); obj('Headlands • ground', mesh('Headlands • ground', np.stack([X, Y, H], -1).reshape(-1, 3), f, q['rgb'].reshape(-1, 3), soil, True), 1)
from scipy.interpolate import RegularGridInterpolator
_ht = RegularGridInterpolator((GY, GX), H); ht = lambda x, y: float(_ht((min(max(y, GY[0]), GY[-1]), min(max(x, GX[0]), GX[-1]))))


# ================================================================ 02 road
def road(a0, a1):
    a = np.linspace(a0, a1, ceil(a1 - a0) + 1)[:, None]; r = racing(a); w = np.maximum(shoulder(a) + 1.5, r + .5)
    half = np.concatenate([np.linspace(0, 1, 11)[1:] * (r - 1.3), r - 1.25, r - .95, r - .45, r + .05, r + .35, r + .35 + (w - r - .35) * np.linspace(0, 1, 7)[1:]], 1); u = np.concatenate([-half[:, ::-1], 0 * r, half], 1); a = a + 0 * u; r = r + 0 * u; x, y, z = cross(a, u)
    c = mixed(light, mid, ease(.55, .8, np.sin(a * 2 * pi / 13)) * .5); kerb = ease(r - 1.25, r - .95, abs(u)) * ease(r + .35, r + .05, abs(u)); c = c + (np.where((np.floor(a / 2.6) % 2 == 0)[..., None], col(ink), col(white)) - c) * kerb[..., None]
    for p, _ in crests: c = c + (col(white) - c) * (.8 * ease(3.2, 1.2, abs(a - p)) * ease(1., .85, abs(u) / r))[..., None]
    n = 'Packed road • %04d' % max(a0, 0); obj(n, mesh(n, np.stack([x, y, z], -1).reshape(-1, 3), quads(*x.shape), c.reshape(-1, 3), dirt, True), 2)
for q in sand: road(*q)
for i, (p, *_) in enumerate(jumps):                                        # wooden kicks with a wing on both sides
    for name, lanes in (('Kick %d • deck' % (i + 1), [(u, u + 1.5) for u in np.arange(-15, 15, 1.5)]), ('Runout %d • wings' % (i + 1), [(u, u + 1.5) for u in np.r_[np.arange(-27, -15, 1.5), np.arange(15, 27, 1.5)]])):
        b = Shape(); rows = np.linspace(p - KICK, p, 31)
        for u0, u1 in lanes:
            for j, (a0, a1) in enumerate(zip(rows, rows[1:])):
                P = [(*[float(v) for v in cross(a, u)[:2]], float(ramp_z(i, a, u))) for a, u in ((a0, u0), (a0, u1), (a1, u1), (a1, u0))]; m = (u0 + u1) / 2; arrow = ((a0 - p) + abs(m) * .55) % 6.7 < 2.3 and abs(m) < 9.5; b.face(P, white if arrow else amber if abs(m) < 15 else mid)
        b.save(name, 2, wood)
for i, name in enumerate(cut_names):
    d = cutlen(i); rows = np.linspace(0, d, ceil(d) + 1); b = Shape()
    for a, c in zip(rows, rows[1:]):
        w0, w1 = (float(shortcut_width(i, k)) for k in (a, c)); T = np.linspace(-1, 1, 13)
        for t0, t1 in zip(T, T[1:]): u = (t0 + t1) / 2 * w0; edge = abs(u) > w0 - 1.2; b.face([[float(k) for k in short(i, l, t * w)] for l, t, w in ((a, t0, w0), (a, t1, w0), (c, t1, w1), (c, t0, w1))], (white if int(a / 2) % 2 else teal) if edge else white if (a + abs(u) * .8) % 14 < 1.6 and abs(u) < 5 else teal if int(a) % 2 else '6b9a97')
    b.save(name + ' • boardwalk', 2, wood)

# ================================================================ 04 the ship: floor and walls, exactly what rooms.py makes
for k, part in enumerate(rooms.layers):
    X, Y, z, cell = part.grid(); nx = X.shape[1]; f = quads(*X.shape)[cell.ravel()]; used, new = np.unique(f, return_inverse=True); f = new.reshape(-1, 4); P = np.stack([X, Y, z], -1).reshape(-1, 3)[used]; e = part.height(P[:, 0], P[:, 1])[1]
    tile = ((np.floor(P[:, 0] / 6) + np.floor(P[:, 1] / 6)) % 2); c = mixed(light, mid, .5 * tile); c = c + (col(dark) - c) * (ease(2, 7, e) * .55)[:, None]; n = ['Upper decks', 'Car deck'][k] + ' • floor'
    where = np.floor(P[f].mean(1)[:, 0] / 150).astype(int)                 # in pieces of 150 m, so the game doesn't always draw all of it
    for j, w in enumerate(np.unique(where)): g = f[where == w]; u, m = np.unique(g, return_inverse=True); nn = '%s %d' % (n, j); obj(nn, mesh(nn, P[u], m.reshape(-1, 4), c[u], wood, True), 4)
    b = Shape(); sill = Shape()
    for row in part.walls():
        mx, my, *_ = row[len(row) // 2]
        for (x0, y0, z0, t0, s0), (x1, y1, z1, t1, s1) in zip(row, row[1:]):
            up = min(1.2, t0 - z0, t1 - z1); P = [(x0, y0, z0 - 1.), (x1, y1, z1 - 1.), (x1, y1, z1 + up), (x0, y0, z0 + up)]; Q = [(x0, y0, z0 + up), (x1, y1, z1 + up), (x1, y1, max(t1, z1 + up)), (x0, y0, max(t0, z0 + up))]
            sm = (s0 + s1) / 2; x, y, t = line(sm); side = (mx * 0 + (x0 + x1) / 2 - float(x)) * sin(float(t)) - ((y0 + y1) / 2 - float(y)) * cos(float(t)); inward = V((float(x) - x0, float(y) - y0, 0)); nrm = (V(P[1]) - V(P[0])).cross(V(P[3]) - V(P[0]))
            if nrm.dot(inward) < 0: P = P[::-1]; Q = Q[::-1]
            b.face(P, dark); b.face(Q, light if int(sm / 24) % 2 else white)
    b.save(['Upper decks', 'Car deck'][k] + ' • walls', 4, enamel)

# ================================================================ 07 the roof: beams and lamps with open sky between them. Nothing here is solid
def beams(name, spots):
    """spots: middle, direction, half width, height, every 6 m."""
    b = Shape(); g = Shape()
    for j, (p, t, w, h) in enumerate(spots):
        p = V((p.x, p.y, h)); b.box(p + V((0, 0, .7)), (2 * w, .9, 1.4), dark, t)
        for k in (-1, 1): q = V((cos(t), sin(t), 0)) * k * w; b.box(p + q - V((0, 0, 1.8)), (.8, .8, 5.), dark, t)
        if j % 2 == 0: g.box(p - V((0, 0, .1)), (min(w, 14), .7, .25), 'fff4dc', t)
        if j % 3 == 0: b.box(p + V((-sin(t) * 3, cos(t) * 3, 1.6)), (2 * w, 6.4, .4), mid, t)
    if spots: b.save(name + ' • roof', 7, enamel); g.save(name + ' • lamps', 7, lamp)
def roof(name, a0, a1): beams(name, [(on(a), yaw(a), float(shoulder(a)) + rooms.WALL, float(ceiling(a))) for a in np.arange(a0, a1, 6.)])
roof('Kitchen', 70, J[0] - 24); roof('Ballroom', J[0] - 24, at(8)); roof('Cabins', at(8), J[1] - 24); roof('Stairwell', J[1] - 24, SLIDE[0] - 4); roof('Car deck', SLIDE[1] + 28, J[3] - 8)
for i, name in enumerate(cut_names): beams(name, [(cut_at(i, l), yaw(cuts[i][0]), float(shortcut_width(i, l)) + 1 + rooms.WALL, max(float(deck(i, min(l + k, cutlen(i)))) for k in range(0, 40, 4)) + 13.2) for l in np.arange(58, cutlen(i) - 50, 6.)])


def sign(word, p, t, w=15., h=2.6, c=ink): b = Shape(); b.box((0, 0, 0), (w, .5, h), c); b.text(word, (0, -.27, 0), w * .86, h * .56, white); return b.save('Hanging board', 7, enamel, p, t)
def hang(word, a, drop=2.6, **k): p = on(a); p.z = float(ceiling(a)) - drop; return sign(word, p, yaw(a), **k)
b = Shape(); w = float(shoulder(INSIDE[0])) + rooms.WALL                   # the front of the house on the sun deck, with a wide door
top = float(ceiling(INSIDE[0]))
for k in (-1, 1): b.box((k * (w + 14), 0, top / 2 - 3), (28, 2, top + 6), light)
b.box((0, 0, top + 3), (2 * w + 56, 2, 6.), white); b.text('ABANDON SHIP', (0, -1.1, top + 3), 30, 3.4, ink); b.save('House • front', 7, enamel, V((INSIDE[0], 0, 0)), yaw(0))
hang('KITCHEN', 92, w=11); hang('ROOM SERVICE', 0, w=13); db.objects.remove(db.objects['Hanging board.001'])
p = cut_at(0, 62, 0, 10.4); sign('ROOM SERVICE', p, yaw(cuts[0][0]), 13, 2.4, '3f6f6c'); hang('BALLROOM', J[0] - 6, 3.4, w=13); hang('CABINS', at(8) + 8, w=10)
p = cut_at(1, 62, 0, 10.4); sign('ADJOINING ROOMS', p, yaw(cuts[1][0]), 15, 2.4, '3f6f6c'); hang('STAIRS. SORT OF', J[1] - 6, 3.4, w=16); hang('CAR DECK', SLIDE[1] + 34, w=12); hang('MIND THE HOLE', J[2] - 8, 3.4, w=16); hang('EXIT', J[3] - 14, 3., w=9)
for l in (.32, .5, .68):                                                  # doors between the cabins, one behind each sill
    b = Shape(); w = 9.4
    for k in (-1, 1): b.box((k * w, 0, 4.4), (1., 1., 9.), teal)
    b.box((0, 0, 9.3), (2 * w + 1, 1., 1.), teal); b.save('Cabin doorway', 7, enamel, cut_at(1, cutlen(1) * l), yaw(cuts[1][0]))

# ---- The hull, with the look and size of the gray map: 300 m wide, 24 m tall above the water at the bow
STERN, BOW, MID = -56., float(line(J[3])[0]) + 3.5, float(line(J[3])[1]); DECK = 21.; DOOR = 36.
def beam(x): a, b_ = np.clip((x - 400) / (BOW - 400), 0, 1), np.clip((-12 - x) / (-12 - STERN), 0, 1); return 150. * np.sqrt(1 - a ** 2.6) * np.sqrt(1 - b_ ** 3)
x = STERN + (BOW - STERN) * (1 - np.cos(np.linspace(0, pi, 160))) / 2; y = beam(x); ring = np.r_[np.c_[x, y], np.c_[x, -y][::-1]]; b = Shape()
rise = lambda x: DECK + 11 * float(ease(380, BOW, x))
side = 1 if sum(a[0] * b_[1] - b_[0] * a[1] for a, b_ in zip(ring, np.roll(ring, -1, 0))) > 0 else -1      # which way round the ring runs
for (x0, y0), (x1, y1) in zip(ring, np.roll(ring, -1, 0)):
    if hypot(x1 - x0, y1 - y0) < .01: continue
    door = x0 > BOW - 60 and abs(y0) < DOOR and abs(y1) < DOOR
    for z0, z1, c in ((-7.5, 2.2, ink), (2.2, 7., mid), (7., 99., light)):
        t0, t1 = min(z1, rise(x0)), min(z1, rise(x1))
        if door: continue
        P = [(x0, y0 + MID, z0), (x1, y1 + MID, z0), (x1, y1 + MID, t1), (x0, y0 + MID, t0)]; k = .8 / hypot(x1 - x0, y1 - y0); nx, ny = (y1 - y0) * k, (x0 - x1) * k      # the inside stands .8 m in from the outside
        Q = [(px - side * nx, py - side * ny, pz) for px, py, pz in P]; out = P if side > 0 else P[::-1]; b.face(out, c); b.face(Q[::-1] if side > 0 else Q, c)
b.save('Hull', 7, enamel); b = Shape()
for k in (-1, 1): b.box((BOW - 3, MID + k * (DOOR + 1.), 14), (7, 3, 34), dark)
b.box((BOW - 6, MID, 35.), (14, 2 * DOOR + 5, 3), dark)
for j in range(6): t = radians(24 + 9 * j); r = 11.; b.box((BOW + 2 + j * 5.2, MID, 37. + 9 * sin(t) * j / 3), (6.4, 2 * DOOR - 6 * j, 1.2), white if j % 2 else light)      # the bow door, folded up
b.save('Bow door • open', 7, enamel); b = Shape()
for x0, x1, y0, y1 in ((STERN + 8, 66, 27, 100), (STERN + 26, 66, -74, -27)): b.box(((x0 + x1) / 2, (y0 + y1) / 2, 30.6), (x1 - x0, y1 - y0, 1.), mid)
b.box((-62 - 20, 0, 30.6), (40, 54, 1.), mid); b.tube((20, 62, 30), (20, 62, 74), 12, white, 20); b.tube((20, 62, 66), (20, 62, 78), 12.3, ink, 20); b.save('Sun deck and funnel', 7, enamel)

# ---- Gates
def gate(name, a, word):
    b = Shape(); w = float(shoulder(a)) + 3
    for k in (-1, 1): b.box((k * w, 0, 5.5), (2.4, 2.4, 19.), light)
    b.box((0, 0, 13.), (2 * w, 1.6, 4.), ink); b.text(word, (0, -.9, 13.), min(26, 2.7 * len(word)), 2.6, white); b.save(name, 7, enamel, on(a), yaw(a))
gate('Race derby • START', 4., 'EVERYBODY OUT'); gate('Race derby • FINISH', L + 1.5, 'FINISH')
b = Shape()
for k in (-1, 1): b.box((k * 17, 0, 6), (3, 3, 20), dark)
b.box((0, 0, 17), (37, 3, 2), dark); b.text('CORN', (0, -1.6, 17), 7, 1.5, white); b.save('Corn derby • gate', 7, enamel, on(L + 40), yaw(L + 40))
b = Shape(); b.box((0, 0, 0), (30, .7, 7.), amber); o = b.save('LOCK • rising barrier', 8, enamel, on(L + 40, 0, 12.4), yaw(L + 40)); o['closed_z'] = float(grade(L + 40)) + 3.5; o['blocking'] = False
for name, a in (('Line • START', 0.), ('Line • FINISH', L)):
    b = Shape()
    for i in range(20):
        for j in range(2): u = -10 + i; b.face([on(a + j + p, u + e, .06) for p, e in ((0, 0), (0, 1), (1, 1), (1, 0))], ink if (i + j) % 2 else white)
    b.save(name, 8, enamel)

# ================================================================ 09 what you can drop: a chandelier, a lifeboat and a car. They hang 7.5 m up
def drop(j, shape): a = bridges[j - 1]; shape.save('DROP %d • cargo span' % j, 9, enamel, on(a, 0, 7.5), yaw(a)); b = Shape(); h = float(ceiling(a)) - float(grade(a)) - 7.5; [b.tube((k * 5, 0, 3.), (k * 4, 0, max(h, 4.) + 1), .12, ink, 6) for k in (-1, 1)]; b.save('Rope', 7, enamel, on(a, 0, 7.5), yaw(a))
b = Shape(); b.box((0, 0, 2.6), (3, 3, 2.6), white)
for i in range(16): t = tau * i / 16; p, q = [(6.6 * cos(k), 3.8 * sin(k), .9) for k in (t, t + tau / 16)]; b.tube(p, q, .45, amber, 7); b.tube(p, (p[0], p[1], 2.4), .3, white, 6, .1)
for i in range(4): t = tau * i / 4 + .4; b.tube((0, 0, 2.), (6.6 * cos(t), 3.8 * sin(t), 1.), .25, amber, 6)
drop(1, b); b = Shape(); n = 12
for i in range(n):                                                         # a lifeboat, lying across the road
    x0, x1 = -7 + 14 * i / n, -7 + 14 * (i + 1) / n; r = lambda x: 2.7 * sqrt(max(1 - (x / 7.4) ** 4, .02)); sec = lambda x: [(x, r(x) * sin(t), 3. - 2.6 * cos(t) * (1 if abs(t) < pi / 2 else .3)) for t in np.linspace(-pi, pi, 11)[:-1]]; A, B = sec(x0), sec(x1)
    for k in range(10): b.face([A[k], A[(k + 1) % 10], B[(k + 1) % 10], B[k]], light if 2 < k < 8 else amber)
b.box((-7, 0, 2.6), (.4, 1.6, 2), dark); b.box((7, 0, 2.6), (.4, 1.6, 2), dark); drop(2, b)
b = Shape(); b.box((0, 0, 1.7), (13.4, 4.6, 1.5), mid); b.box((0, 0, 3.1), (7., 4.0, 1.5), ink); [b.tube((x, y - .4, .95), (x, y + .4, .95), .9, dark, 12) for x in (-4.4, 4.4) for y in (-2.1, 2.1)]; drop(3, b)

# ================================================================ 08 loose things you can knock over, posts and corn. All of it can be driven through
def loose(name, make): b = Shape(); make(b); return mesh(name, b.v, b.f, np.array(b.c), enamel)
chair = loose('FLY_Chair', lambda b: (b.box((0, 0, .45), (.8, 1.9, .16), white), b.box((0, .95, .8), (.8, .16, .9), white), b.box((0, -.6, .2), (.7, .12, .4), dark), b.box((0, .6, .2), (.7, .12, .4), dark)))
pot = loose('FLY_Pot', lambda b: (b.tube((0, 0, 0), (0, 0, .8), .6, mid, 12), b.tube((0, 0, .8), (0, 0, .9), .66, dark, 12), b.tube((0, 0, .9), (0, 0, 1.05), .12, ink, 6)))
case = loose('FLY_Case', lambda b: (b.box((0, 0, .5), (1.4, .5, 1.), teal), b.box((0, 0, 1.08), (.5, .1, .16), ink)))
cone = loose('FLY_Cone', lambda b: (b.box((0, 0, .05), (.7, .7, .1), ink), b.tube((0, 0, .1), (0, 0, 1.), .28, amber, 10, .06)))
def scatter(me, first, last, n):
    for _ in range(n):
        a = rnd.uniform(first, last); w = float(racing(a)); u = rnd.choice((-1, 1)) * rnd.uniform(w + .8, float(shoulder(a)) + .6)
        if free(a, 24, 4): o = obj(me.name, me, 8, on(a, u, .04), rnd.uniform(0, tau))
scatter(chair, -30, 60, 16); scatter(pot, 100, J[0] - 30, 26); scatter(chair, J[0] + 30, at(8) - 10, 22); scatter(case, at(8) + 10, J[1] - 30, 34); scatter(cone, SLIDE[1] + 6, J[3] - 26, 34)
b = Shape(); b.tube((0, 0, -.4), (0, 0, 1.3), .14, white, 7); post = mesh('PASS_Post', b.v, b.f, np.array(b.c), enamel)
b = Shape(); b.tube((0, 0, -.4), (0, 0, 6.), .1, ink, 6); b.face([(0, 0, 5.9), (0, 0, 3.4), (2.3, 0, 4.6)], amber); b.face([(2.3, .02, 4.6), (0, .02, 3.4), (0, .02, 5.9)], amber); flag = mesh('Sail 0', b.v, b.f, np.array(b.c), enamel)
def over_cut(p, room=2.):
    for i, (a0, _) in enumerate(cuts):
        x, y, t = line(a0); l = (p.x - x) * cos(t) + (p.y - y) * sin(t); u = (p.x - x) * sin(t) - (p.y - y) * cos(t)
        if -8 < l < cutlen(i) + 8 and abs(u) < float(shortcut_width(i, min(max(l, 0), cutlen(i)))) + room: return True
    return False
for a in np.arange(-24, L + 28, 9.):
    if any(j[0] - 1 < a < j[0] + j[4] + 2 for j in jumps): continue
    for k in (-1, 1):
        p = on(a, k * (float(racing(a)) + .8))
        if not over_cut(p): obj('PASS_Post', post, 8, p, yaw(a))['blocking'] = False
for i, (p, *_, gap) in enumerate(jumps):
    for k in (-1, 1):
        for l in (-19, -10, -1.5): q = on(p + l, k * 15.5); q.z = float(ramp_z(i, p + l, k * 15.5)); obj('Sail 0', flag, 8, q, yaw(p) + pi * (k < 0))
b = Shape()                                                                # a patch of corn: six plain spikes, 2 m high
for x, y in ((-1.1, -.9), (.2, -1.1), (1.2, -.6), (-.8, .8), (.4, .6), (1.3, 1.1)): b.tube((x, y, -.2), (x, y, 2.), .42, '9c9a78', 4, .08)
corn = mesh('Corn patch', b.v, b.f, np.array(b.c), soil); n = 0
a = np.arange(J[3], L + 80, 2.); cx, cy, _ = line(a); w = shoulder(a)
for x in np.arange(LIPX := float(line(J[3])[0]) + 150, 1040, 4.6):
    for y in np.arange(MID - 92, MID + 92, 4.6):
        px, py = x + rnd.uniform(-1, 1), y + rnd.uniform(-1, 1); d = np.hypot(cx - px, cy - py) - w
        if 1.5 < d.min() < 60 and rnd.random() < 1.3 - d.min() / 70: obj('Corn patch', corn, 6, (px, py, ht(px, py)), rnd.uniform(0, tau)); n += 1
m = mesh('Sea • far', [(-3000, -3000, 0), (4000, -3000, 0), (4000, 3000, 0), (-3000, 3000, 0)], [(0, 1, 2, 3)], np.tile(col('8fa3b0'), (4, 1)), water); obj('Sea • far', m, 3)

# ================================================================ 10 markers, named as on race-coast
def point(tag, p, t, **kw):
    o = obj(tag, None, 10, p, t); o.empty_display_type = 'ARROWS'; o.empty_display_size = 1.26
    for k, v in kw.items(): o[k] = v
    return o
def marker(tag, a, u=0., h=.06, **kw): return point(tag, on(a, u, h), yaw(a), station_m=float(a), **kw)
CP = [0, 72, J[0] - 26, J[0] + 74, 520, 640, at(8) + 16, at(12) + 16, J[1] + 78, 1200, SLIDE[1] + 10, 1430, 1560, J[2] + 70, J[3] - 30, J[3] + 90, at(20) + 30, at(21) + 40, L]
for i, a in enumerate(CP): marker('CP %02d' % i, a, clear_half_width=float(max(14, width(a))), order=i)
for i, a in enumerate(np.arange(-20, L + 14, 10)):
    if not any(j[0] - 21 < a < j[0] + j[4] + 10 for j in jumps): marker('Line %03d' % i, a)
RESET = [a for a in np.r_[-10, np.arange(26, L - 10, 44)] if free(a, 38, 9)] + [j[0] + j[4] + 12 for j in jumps]; RESET.sort()
for i, a in enumerate(RESET): marker('Reset %02d' % i, a, 0, .42)
ITEM = [30, 138, J[0] + 66, 506, 616, 760, 884, J[1] + 74, SLIDE[1] + 12, 1396, CAR + 50, CAR + 146, J[2] + 82, J[3] + 96, at(21)]
for j, a in enumerate(ITEM):
    assert free(a, 24, 20), a
    for i, u in enumerate((-5.4, -1.8, 1.8, 5.4)): marker('Item %02d.%d' % (j, i), a, u, 1)
for j, a in enumerate((-3, -10, -17, -24)):
    for i, u in enumerate((-3.5, 3.5)): marker('Grid %02d' % (2 * j + i + 1), a, u)
marker('Tank 03', L + 38, -3); marker('RaceGate', L + 40, 0, barrier='LOCK • rising barrier')
marker('ShipLean', SLIDE[0], 0, first_m=float(INSIDE[0]), last_m=float(J[3]))      # the part of the course that belongs to the ship, for the code that turns gravity
rescue = []
for i, (p, *_, gap) in enumerate(jumps, 1):
    marker('Jump %d • lip' % i, p, gap_m=float(gap)); marker('Jump %d • catch' % i, p + gap); marker('Jump %d • miss reset' % i, p + gap + 7, 0, .63, forward_speed=21); below = float(grade(p + gap)) - 1.3
    for k in (-1, 1): q = on(p + gap * .56, k * 4.6); q.z = below - 2; point('Jump %d • catch volume %d' % (i, k), q, yaw(p), target='Jump %d • miss reset' % i); rescue.append(dict(marker='Jump %d • catch volume %d' % (i, k), target='Jump %d • miss reset' % i, right_m=[-42, 0] if k < 0 else [0, 42], from_lip_m=[-1, gap + 2], below_world_z_m=round(below, 3)))
for j, a in enumerate(bridges, 1): marker('Release %d' % j, a + 7, trigger_target='DROP %d • cargo span' % j); marker('Pivot %d' % j, a, 0, 7.5)
for i, name in enumerate(cut_names):
    d = cutlen(i); t = yaw(cuts[i][0]); st = np.linspace(48, d - 48, 5); lim = [34.] + [(a + c) / 2 for a, c in zip(st, st[1:])] + [d - 34.]
    for k, l in enumerate(st):
        point(name + ' • line %d' % k, cut_at(i, l, 0, .14), t); point(name + ' • recover %d' % k, cut_at(i, l + 5, 0, .59), t, forward_speed=19)
        for e in (-1, 1): tag = name + ' • catch %d.%d' % (k, e); point(tag, cut_at(i, l, e * (float(shortcut_width(i, l)) + 2.1), .4), t, target=name + ' • recover %d' % k); rescue.append(dict(marker=tag, target=name + ' • recover %d' % k, side=e, from_fork_m=[round(float(v), 2) for v in lim[k:k + 2]], outside_deck_m=[0, 13], below_deck_m=.65))
    point(name + ' • fork', cut_at(i, 0), t, main_m=float(cuts[i][0])); point(name + ' • join', cut_at(i, d), t, main_m=float(cuts[i][1]))
(ROOT / 'recovery.json').write_text(json.dumps(rescue, indent=2, ensure_ascii=False) + '\n')

# ================================================================ light
sun = db.lights.new('Noon', 'SUN'); sun.energy = 2.7; sun.angle = .03; o = obj('Noon', sun, 13); o.rotation_euler = V((-.35, .42, .84)).normalized().to_track_quat('Z', 'Y').to_euler()
w = s.world = db.worlds.new('Sky'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .72, .82, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6
cam = db.cameras.new('start'); cam.lens = 24; cam.clip_end = 5000; o = obj('start', cam, 13, on(-34, 0, 5)); o.rotation_euler = (on(20, 0, 3) - o.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = o
s.render.engine = 'CYCLES'; s.cycles.samples = 16; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 4; s.view_settings.view_transform = 'Standard'; s.render.resolution_x, s.render.resolution_y = 1600, 900
db.orphans_purge(do_recursive=True)
for f in list(db.fonts): db.fonts.remove(f)
bpy.context.preferences.filepaths.save_version = 0; tri = lambda m: sum(len(p.vertices) - 2 for p in m.polygons)
print('markers', len(cols[10].objects), 'resets', len(RESET), 'item rows', len(ITEM), 'objects', len(s.objects), 'corn', n, 'triangles', sum(tri(o.data) for o in s.objects if o.type == 'MESH')); bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'race-ship.blend'), compress=True); print('MB', round((ROOT / 'race-ship.blend').stat().st_size / 1e6, 1))
