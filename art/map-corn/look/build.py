"""Dresses the corn field: ground, corn, roofs, gates, landmarks, farm things and the land beyond, on top of the layout.

  python look/build.py          from art/map-corn, after source/land.py. Opens map-corn.blend, writes corn-look.blend and look/plants/Corn.blend

The layout stays the boss. Roads, ramps, squares, markers and everything solid are taken from it and never changed:
 - a solid piece keeps its shape under the name '... Solid', which the game never draws, and the finished piece stands around it
 - roofs, planks and glass take their heights from the ground, places come from work/map.json
So after a change in source/design.py, run source/land.py, source/build.py and this again."""
import json, os, re, sys
sys.path[:0] = [os.path.abspath('look')]
import bpy
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('map-corn.blend'))
from kit import *
import paint, crops, roofs, county, evening
from scipy.spatial import cKDTree
s = bpy.context.scene; db = bpy.data; s.name = 'Crop Circle County'; plan = json.load(open('work/map.json')); land = np.load('work/map.npz'); Zg = land['z'].astype(float); X0, X1, Y0, Y1 = plan['extent']; COL = {c.name[:2]: c for c in s.collection.children}


def ht(x, y): u, v = min(max(x - X0, 0), X1 - X0 - 1e-3), min(max(y - Y0, 0), Y1 - Y0 - 1e-3); i, j = int(u), int(v); a, b = u - i, v - j; return float((1 - a) * ((1 - b) * Zg[j, i] + b * Zg[j + 1, i]) + a * ((1 - b) * Zg[j, i + 1] + b * Zg[j + 1, i + 1]))


def normal(x, y, e=1.): return V((ht(x - e, y) - ht(x + e, y), ht(x, y - e) - ht(x, y + e), 2 * e)).normalized()


soil = painted('County ground', .4, .88, 0, .035); enamel = painted('County enamel', 0, .5); wood = painted('County cedar', 1.4, .68, 0, .022); straw = painted('County straw', 1.1, .82, 0, .03); lamp = painted('County lamps', 0, .5, .85); glass = painted('County greenhouse glass', 0, .16, .32); green = painted('County leaves', 0, .82, .1); cloudy = painted('County clouds', 0, .9, .5); far = painted('County far land', 0, .9)
# ---- The ground: new colours, the same heights, and the layout's colours kept for the tires
g = s.objects['Corn field • ground']; me = g.data; n = len(me.vertices); old = np.empty(n * 4, 'f'); me.color_attributes['Dye'].data.foreach_get('color', old); kind = me.color_attributes.new(name='Kind', type='BYTE_COLOR', domain='POINT'); kind.data.foreach_set('color', old); C = paint.ground(plan, land).reshape(-1, 3); me.color_attributes['Dye'].data.foreach_set('color', np.c_[C ** 2.2, np.ones(n)].astype('f').ravel()); me.color_attributes.active_color = me.color_attributes['Dye']; me.color_attributes.render_color_index = me.color_attributes.find('Dye'); me.materials.clear(); me.materials.append(soil)
# ---- The layout's plain shapes: solid ones stay, unseen. The rest makes room
for o in list(s.objects):
    if o.type != 'MESH' or o is g: continue
    t = re.sub(r'\.\d+$', '', o.data.name)
    if t.startswith(('Kicker', 'Arch post', 'Race post', 'Arch • gate', 'Scarecrow pole', 'Silo leg', 'Stranded bow')): o.data.name = o.name = t.replace(' Solid', '') + ' Solid'; assert o['solid']
    elif t.startswith(('Arch beam', 'Scarecrow stake', 'Silo float', 'Wayfinder', 'Spring • landing', 'Cache', 'Far land', 'Berth', 'Foundation')): db.objects.remove(o)
K = {}


def keep(name, piece, mat):
    seen = set()
    for i, f in enumerate(piece.f):                                          # thin things show both sides. Each side needs corners of its own
        k = frozenset(f)
        if k in seen: n = len(piece.v); piece.v += [piece.v[v] for v in f]; piece.f[i] = list(range(n, n + len(f)))
        seen.add(k)
    if name in db.meshes: db.meshes[name].name = 'layout ' + name            # the plain shape gives its name to the finished one
    K[name] = piece.save(name, mat); assert not K[name].validate(), name; return name


def put(name, x, y, z=None, turn=0., size=1., c='06', lean=0., sink=0., up=None):
    """Stands on the ground, unless z is given. lean 0 to 1: how much it follows the slope. Nothing here is solid."""
    o = db.objects.new(name, K[name]); COL[c].objects.link(o); w = V(up) if up else Z.lerp(normal(x, y), lean).normalized(); o.location = (x, y, (ht(x, y) if z is None else z) - sink); o.rotation_euler = (Z.rotation_difference(w).to_matrix().to_4x4() @ rot('Z', turn)).to_euler(); o.scale = (size,) * 3
    if c != '09': o['solid'] = 0
    return o


K.update({k: m for k, m in crops.make(green).items()}); os.makedirs('look/plants', exist_ok=True)
import bmesh
from mathutils.bvhtree import BVHTree
Pg = [v.co.copy() for v in g.data.vertices]; earth = BVHTree.FromPolygons(Pg, [tuple(p.vertices) for p in g.data.polygons]); bumps = np.vstack([land_ := np.array(Pg), land_[np.array([e.vertices[:] for e in g.data.edges])].mean(1)]); near_ = cKDTree(bumps[:, :2])


def fit(o, most=1.3, least=.022):
    """Presses a roof or a mat onto the ground: smaller faces, then as high above the real triangles as it was meant to be, then up wherever a ridge still looks out."""
    me = o.data; bpy.context.view_layer.update(); M = o.matrix_world.copy(); back = M.inverted(); bm = bmesh.new(); bm.from_mesh(me); bm.transform(M); bmesh.ops.triangulate(bm, faces=bm.faces); over = bm.verts.layers.float.new('over')
    for v in bm.verts: v[over] = v.co.z - ht(v.co.x, v.co.y)
    for _ in range(6):
        long = [e for e in bm.edges if (e.verts[0].co - e.verts[1].co).length > most and max(abs(v[over]) for v in e.verts) < .3]
        if not long: break
        bmesh.ops.subdivide_edges(bm, edges=long, cuts=1); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    for v in bm.verts: hit = earth.ray_cast(V((v.co.x, v.co.y, 200)), -Z)[0]; v.co.z = (hit.z if hit else ht(v.co.x, v.co.y)) + v[over]
    c = np.array([v.co[:] for v in bm.verts]); mid = (c.min(0) + c.max(0)) / 2; here = [V(bumps[i]) for i in near_.query_ball_point(mid[:2], hypot(*(c.max(0) - mid)[:2])) if (np.abs(bumps[i, :2] - mid[:2]) < (c.max(0) - mid)[:2]).all()]; same = {}
    for v in bm.verts: same.setdefault((round(v.co.x, 2), round(v.co.y, 2)), []).append(v)
    for _ in range(8):
        bm.faces.ensure_lookup_table(); tree = BVHTree.FromBMesh(bm); up = {}
        for q in here:
            hit, _, i, _ = tree.ray_cast(q + Z * 3, -Z, 6)
            if hit is not None and -.9 < hit.z - q.z < least:
                for v in bm.faces[i].verts: k = (round(v.co.x, 2), round(v.co.y, 2)); up[k] = max(up.get(k, 0), least + .003 - hit.z + q.z)
        if not up: break
        for k, d in up.items():
            for v in same[k]: v.co.z += d
    bm.verts.layers.float.remove(over); bm.transform(back); bm.to_mesh(me); bm.free(); me.validate(); me.update(); return o


# ---- What you jump from
for i, (x, y, deg, l, h, top) in enumerate(plan['barns']): fit(put(keep('Barn roof %d' % (i + 1), roofs.barn(ht, x, y, deg, l, h, i), wood), x, y)); a = radians(deg); [put(K.get('Drum weathervane') and 'Drum weathervane' or keep('Drum weathervane', county.vane(), enamel), x + k * (l / 2 - .6) * cos(a), y + k * (l / 2 - .6) * sin(a), None, 40 * i + 70 * k, 1.25, '07', 0, -.1) for k in (-1, 1)]
q = plan['greenhouses']; a, b = roofs.greenhouses(ht, q); fit(put(keep('Greenhouse frames', a, enamel), q['x'], q['y'])); fit(put(keep('Greenhouse glass', b, glass), q['x'], q['y']))
x, y, deg, h, _ = plan['ramp']; fit(put(keep('Long jump', roofs.ramp(ht, x, y, deg, h), wood), x, y))
for k, n in enumerate(('Cherry pie', 'Berry pie', 'Pumpkin pie')): keep(n, roofs.pie(k), enamel)
for i, (x, y, z, a, b) in enumerate(plan['kickers']): put(('Cherry pie', 'Berry pie', 'Pumpkin pie')[i % 3], x, y, z, 0, 1, '06', up=(-a, -b, 1))


def draped(b, x, y, t, z, over=.03):
    """Lays a flat piece onto the ground where it will lie."""
    M = at(x, y) @ rot('Z', t); b.v = [V((*v[:2], v[2] + ht(*(M @ V(v))[:2]) - z + over)) for v in b.v]; return b


# ---- Entrances, landmarks and the race gate, each around its solid shape
for i, f in enumerate((county.gate_ship, county.gate_bus, county.gate_fair, county.gate_barn)): x, y, t, z = plan['gates'][i]; put(keep('Gate • ' + plan['names'][i], f(), enamel), x, y, z, t); u, v = x + 3 * cos(radians(t)), y + 3 * sin(radians(t)); fit(put(keep('Doormat %d' % (i + 1), draped(county.mat(i), u, v, t, z), straw), u, v, z, t, 1, '07'))
x, y, t, z = plan['race_out']; put(keep('Race gate • Short Cut', county.race_gate(), enamel), x, y, z, t); bar = s.objects['LOCK • rising barrier']; size = [tuple(v) for v in bar.bound_box]; bar.data = K[keep('LOCK • rising barrier', county.barrier(), enamel)]
x, y, z = plan['scarecrow']; put(keep('Scarecrow', county.scarecrow(), enamel), x, y, z, 140)
x, y, z = plan['silo']; way = atan2(plan['catch'][1] - y, plan['catch'][0] - x); put(keep('Popcorn silo', county.silo([(9 * cos(way + pi / 3 + k * tau / 3 - way), 9 * sin(way + pi / 3 + k * tau / 3 - way)) for k in range(3)]), enamel), x, y, z, degrees(way)); put(keep('Popcorn kettle', county.kettle(), enamel), x, y, None, degrees(way), 1, '07', 1., -.03); x, y, z = plan['catch']; fit(put(keep('Butter target', draped(county.butter(), x, y, 20, ht(x, y)), enamel), x, y, ht(x, y), 20, 1, '07'))
x, y, t, z = plan['bow']; put(keep('Stranded bow • UNSINKABLE 7', county.ship(1), enamel), x, y, z, t); put(keep('Stranded bow • the rest of it', county.ship(0), enamel), x, y, z, t, 1, '09')
# ---- Tower squares: the plate lies exactly where the layout's did
for n, k in (('Berth', 0), ('Berth linked', 1)): keep(n, county.pallet(k), wood)
for r, x, y, t, i in plan['sites']: put('Berth linked' if i else 'Berth', x, y, ht(x, y) + .086, degrees(t))
for i, q in enumerate(plan['groups']): put(keep('Foundation ' + q['name'], county.yard(q['corners']), straw), q['x'], q['y'], q['h'] + .045, q['deg'])
# ---- Free places
roads = cKDTree(np.vstack([np.array(q)[:, :2] for q in plan['roads']])); ditch = cKDTree(np.array(plan['ditch'])[:, :2]); harvest = cKDTree(np.vstack([np.array(q)[:, :2] for q in plan['harvest']])); sites = np.array([q[1:3] for q in plan['sites']]); P = plan['corn']['patch']; corn = land['corn']
busy = [(q[0], q[1], 13.5) for q in plan['kickers']] + [(x, y, h / .46 + 1 + l / 2) for x, y, _, l, h, _ in plan['barns']] + [(plan['silo'][0], plan['silo'][1], 13), (plan['catch'][0], plan['catch'][1], 9), (*plan['race_out'][:2], 17), (*plan['race_in'][:2], 13)] + [(q[0], q[1], 15) for q in plan['gates']] + [(x, y, r + 4) for x, y, r in plan['circles']] + [(plan['ramp'][0] - 6, plan['ramp'][1], 28), (plan['bow'][0], plan['bow'][1], 34)] + [(q[1], q[2], 4) for q in plan['loot']]
gh = plan['greenhouses']


def free(x, y, m=.5, solid=False):
    """No corn, road, square, ramp, loot or driving line here. m: how much room it needs. solid: something that a car can hit, which stays farther away."""
    i, j = int((x - X0) // P), int((y - Y0) // P)
    if any(0 <= j + b < corn.shape[0] and 0 <= i + a < corn.shape[1] and corn[j + b, i + a] for a in ((-1, 0, 1) if solid else (0,)) for b in ((-1, 0, 1) if solid else (0,))): return False
    if abs(x) < 9 + m and abs(y) < 62: return False
    c, s_ = cos(radians(gh['deg'])), sin(radians(gh['deg'])); u, v = (x - gh['x']) * c + (y - gh['y']) * s_, (y - gh['y']) * c - (x - gh['x']) * s_
    if abs(u) < gh['gap'] * gh['n'] / 2 + 2 and abs(v) < gh['long'] / 2 + 9: return False
    if solid and hypot(x / 40, y / 40) < 1 or hypot(x, y) < 30: return False
    return roads.query((x, y))[0] > (7.5 if not solid else 10) + m and np.hypot(*(sites - (x, y)).T).min() > 6.5 + m + 2 * solid and all(hypot(x - a, y - b) > q + m for a, b, q in busy) and (not solid or (harvest.query((x, y))[0] > 13.5 or hypot(x / 300, y / 255) > 1.) and ditch.query((x, y))[0] > 14)


r = Random(7); count = {}


def plant(n, x, y, size=1., gap=.3, lean=.3, c='07', turn=None):
    if not (X0 + 1 < x < X1 - 1 and Y0 + 1 < y < Y1 - 1) or not free(x, y): return False
    put(n + '_LOD0', x, y, None, r.uniform(0, 360) if turn is None else turn + r.uniform(-14, 14), size * r.uniform(.88, 1.14), c, lean, .04); count[n[:-3]] = count.get(n[:-3], 0) + 1; return True


def drum(n, x, y, turn=0., size=1., m=1.):
    if free(x, y, m, True): put(n, x, y, None, turn, size, '07', .8); count['Drum'] = count.get('Drum', 0) + 1; busy.append((x, y, 1.2)); return True


for n, f, m in (('Drum fence', county.fence, enamel), ('Drum hay bale', lambda: county.bales(0), straw), ('Drum grumpy bale', lambda: county.bales(1), straw), ('Drum milk can', county.milkcan, enamel), ('Drum mailbox', county.mailbox, enamel)): keep(n, f(), m)
SIGNS = [('NO SURFING\nUNTIL IT RAINS', None, TEAL, CREAM), ('PLEASE DO NOT\nDRAW ON THE CORN', None, CREAM, INK), ('CORN: 5', 'CORN MAZE: ALSO 5', GOLD, INK), ('ALIENS\nUSE SIDE ENTRANCE', None, INK, 'a4ffc0'), ('PIES COOLING', 'DO NOT DRIVE ON THEM', RED, CREAM), ('SHORT CUT\nUNDER REPAIR', None, ORANGE, INK), ('BEWARE OF THE HEN', None, CREAM, RED), ('LOST: ONE BARN', 'LAST SEEN ABOVE GROUND', CREAM, INK)]
for i, (t, small, c, ink) in enumerate(SIGNS): keep('Drum sign %d' % i, county.sign(t, c, ink, 4.2, 1.9, small), enamel)
# Every Drum is a moving part of its own in the game, so there are few of them.
# ---- The yard round the tank, and the grass between it and the corn
for i in range(1500):
    t, d = r.uniform(0, tau), r.uniform(36, 64); x, y = d * cos(t), d * sin(t); plant('Tuft_%02d' % r.choice((0, 0, 2, 1)), x, y, r.uniform(.9, 1.5)) if sin(t * 5 + d * .16) + r.uniform(-.7, .7) > .1 else None
for i in range(300):
    t = i * tau / 300; d = 58.4 + r.uniform(-.8, .8); (sin(t * 7 + 1) > .1) and plant('Sunflower_%02d' % r.randrange(3), d * cos(t), d * sin(t), r.uniform(.85, 1.1), turn=degrees(atan2(-.36, -.78)))
for t in (22, 58, 118, 163, 201, 247, 292, 333):
    x, y = 51 * cos(radians(t)), 51 * sin(radians(t)); [plant('Pumpkin_%02d' % r.randrange(3), x + r.uniform(-4, 4), y + r.uniform(-4, 4), r.uniform(.9, 1.5)) for _ in range(6)]
for t, d in ((35, 50), (74, 54), (140, 52), (152, 55), (218, 51), (262, 52), (318, 53)):
    x, y = d * cos(radians(t)), d * sin(radians(t)); drum('Drum grumpy bale', x, y, t + 90, 1.1); drum('Drum hay bale', x + 2.6, y + .4, t, 1.); drum('Drum milk can', x - 1.9, y + .9, 0, 1.)
# ---- Along the ditch: high grass on the lips, a few sunflowers, nothing on the way
for x, y, _ in plan['ditch']:
    for k in (-1, 1):
        for _i in range(5): d = r.uniform(12, 21); t = r.uniform(0, tau); u, v = x + r.uniform(-1.5, 1.5), y + k * d; q = ditch.query((u, v))[0]; 9 < q < 21.5 and sin(u * .11 + k) + r.uniform(-.8, .8) > 0 and plant(r.choice(('Tuft_01', 'Tuft_01', 'Tuft_00')), u, v, r.uniform(1., 1.7))
# ---- The bank round the field: fences, hedges, sunflowers, pumpkin patches
for k in range(120):
    t = k * tau / 120; x, y = 311 * cos(t), 264 * sin(t); w = degrees(atan2(264 * cos(t), -311 * sin(t)))
    if k % 12 < 2: [drum('Drum fence', x + j * 4.05 * cos(radians(w)), y + j * 4.05 * sin(radians(w)), w) for j in (-.5, .5)]
for i in range(5200):
    t = r.uniform(0, tau); d = r.uniform(1.03, 1.32); x, y = 300 * d * cos(t), 255 * d * sin(t); k = sin(t * 9 + d * 7) + .8 * sin(t * 23 + 2)
    if k > 1.05: plant('Sunflower_%02d' % r.randrange(3), x, y, r.uniform(.9, 1.25), turn=205)
    elif k > -.5: plant('Tuft_%02d' % r.choice((0, 1, 1, 2)), x, y, r.uniform(1., 1.8))
    elif k > -1.3 and r.random() < .16: plant('Hedge_%02d' % r.randrange(2), x, y, r.uniform(1., 1.7))
    elif k <= -1.3 and r.random() < .5: plant('Pumpkin_%02d' % r.randrange(3), x, y, r.uniform(.9, 1.6))
for i, (x, y, t) in enumerate([(-178, -28, 170), (14, 46, 180), (-49, 40, 215), (-150, 226, 200), (44, -46, 60), (300, 40, 270), (-283, -30, 20), (-118, -58, 20), (150, -78, 200), (-236, 30, 200), (230, 208, 220), (45, 46, 230)]):
    for q in range(40):                                                       # the nearest place that is free
        u, v = x + q * .6 * cos(q * 2.4), y + q * .6 * sin(q * 2.4)
        if drum('Drum sign %d' % (i % 8), u, v, t, 1.15, 1.5): break
for x, y, t in ((-270, 78, 20), (206, -188, 140), (-76, 262, 0), (232, 196, 60), (-318, 30, 90), (318, -40, 270)): drum('Drum mailbox', x, y, t, 1.2)
for k in range(8): t = k * tau / 8 + .1; x, y = 318 * cos(t), 271 * sin(t); drum(('Drum hay bale', 'Drum grumpy bale')[k % 2], x, y, r.uniform(0, 360), r.uniform(1.1, 1.5))
# ---- The UFO over its favourite circle
x, y, _ = plan['circles'][0]; a, b = county.ufo(); keep('UFO', a, enamel); keep('UFO • light', b, lamp); [put(n, x, y, ht(x, y) + 36, -68, 1., '07') for n in ('UFO', 'UFO • light')]


# ---- The land beyond: a patchwork of fields up to violet hills
def smooth_(a, b, x): t = min(max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t)


def beyond(x, y):
    e = max(X0 - x, x - X1, Y0 - y, y - Y1, 0); base = ht(min(max(x, X0), X1), min(max(y, Y0), Y1)) - .25; roll = 11 + 8 * sin(x * .0062 + 1) * sin(y * .0053) + 3.5 * sin(x * .019 + y * .013) + 85 * smooth_(700, 1500, e) * (.55 + .45 * sin(x * .0042 + 1.3 * sin(y * .003)) * cos(y * .0037)) ; return base + (roll - base) * smooth_(0, 170, e)


FIELDS = [('f0c54a', 'd9a336'), ('9a78d0', '79a850'), ('8cbb4e', '5f9a48'), ('f0c54a', 'e2ad3c'), ('94603e', '744a34'), ('c6cd58', '9cb648'), ('f6de82', 'dfb95a'), ('d192cf', '88b256')]; BORDER = [0, .035, .222, .407, .593, .778, .965, 1]; W = len(BORDER) - 1


def lines(a, b, m, rnd):
    """Where fields end: the map's own edges, m fields between them, and more outside, a little wider each time."""
    left, right = [a], [b]
    for q, k in ((left, -1), (right, 1)):
        while abs(q[-1] - (a if k < 0 else b)) < 1480: q.append(q[-1] + k * (rnd.uniform(92, 128) + .05 * abs(q[-1] - (a if k < 0 else b))))
    e = left[::-1] + [a + (b - a) * i / m for i in range(1, m)] + right; return [u + (v - u) * f for u, v in zip(e, e[1:]) for f in BORDER[:-1]] + [e[-1]]


rnd = Random(21); gx, gy = lines(X0, X1, 6, rnd), lines(Y0, Y1, 5, rnd); w = len(gx); L = Batch(3)


def bent(x, y): k = smooth_(10, 260, max(X0 - x, x - X1, Y0 - y, y - Y1, 0)); return x + k * (34 * sin(y * .0061 + 1) + 13 * sin(y * .017)), y + k * (30 * sin(x * .0057 + 2) + 12 * sin(x * .015))


for y in gy:
    for x in gx: q = bent(x, y); L.v.append(V((*q, beyond(*q) - .3)))
for j in range(len(gy) - 1):
    for i in range(w - 1):
        x, y = (gx[i] + gx[i + 1]) / 2, (gy[j] + gy[j + 1]) / 2
        if X0 < x < X1 and Y0 < y < Y1: continue
        k = Random(i // W * 7919 + j // W * 104729); two = k.choice(FIELDS); turned = k.random() < .5; edge = i % W in (0, W - 1) or j % W in (0, W - 1); e = max(X0 - x, x - X1, Y0 - y, y - Y1, 0)
        c = mix('4a8048', '5f9a4c', rnd.random()) if edge else mix(*two, .12 * rnd.random() + .8 * ((i if turned else j) % 2)); c = mix(mix(c, 'c090c4', .6 * smooth_(380, 1100, e)), '8a74bf', .85 * smooth_(850, 1450, e)); L.f.append((j * w + i, j * w + i + 1, j * w + w + i + 1, j * w + w + i)); L.c.append([c] * 4); L.sm.append(True)
rim = [(x, Y0, 0, -1) for x in np.linspace(X0, X1, 171)] + [(X1, y, 1, 0) for y in np.linspace(Y0, Y1, 146)] + [(x, Y1, 0, 1) for x in np.linspace(X1, X0, 171)] + [(X0, y, -1, 0) for y in np.linspace(Y1, Y0, 146)]     # a grassy bank hides the seam
rows = [[V((x, y, ht(x, y) - .03)), V((x + a * 5, y + b * 5, beyond(x + a * 5, y + b * 5) + .5)), V((x + a * 11, y + b * 11, beyond(x + a * 11, y + b * 11) - 1.2))] for x, y, a, b in rim]
for a, b in zip(rows, rows[1:] + rows[:1]): [L.add([a[k], a[k + 1], b[k + 1], b[k]], [[0, 1, 2, 3]], ['6fa54a', '4f8a48'][k], True, None, .03, (*a[k][:2], -99)) for k in (0, 1)]
db.meshes['Far land'].name = 'layout Far land'; me = L.save('Far land', far); bm = __import__('bmesh').new(); bm.from_mesh(me); __import__('bmesh').ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free(); K['Far land'] = me; put('Far land', 0, 0, 0, c='09')
HOMES = [(382, 118, 200, 0), (412, 92, 160, 1), (398, 70, 190, 2), (-398, -150, 20, 1), (-420, -118, 60, 0), (90, 352, 180, 1), (60, 372, 200, 0), (-210, 338, 150, 2), (-60, -352, 10, 0), (-96, -368, -20, 1), (330, -330, 120, 1), (352, -306, 90, 0), (560, 330, 200, 1), (-600, 260, 90, 1), (-120, -640, 0, 1), (260, 620, 180, 0), (700, -120, 220, 0), (-420, 330, 140, 1)]
for k in range(3): a, b = county.house(k); keep('Farm %d' % k, a, enamel); keep('Farm %d • windows' % k, b, lamp)
for x, y, t, k in HOMES: [put(n, x, y, beyond(x, y), t, 1.35, '09') for n in ('Farm %d' % k, 'Farm %d • windows' % k)]
keep('Wind pump', county.windpump(), enamel); keep('Tractor', county.tractor(), enamel); q = Piece(130); county.cow(q, Matrix()); keep('Cow', q, enamel)
for x, y, t in ((372, 150, 200), (-392, -96, 30), (120, 346, 170), (-30, -346, 0), (372, -268, 100), (-470, 200, 60)): put('Wind pump', x, y, beyond(x, y), t, 1.5, '09')
for x, y, t in ((366, 92, 220), (-372, -138, 30), (110, 330, 160), (-80, -334, 20)): put('Tractor', x, y, beyond(x, y), t, 1.4, '09')
for i in range(26): x, y = [(362, 40), (-366, -190), (170, 332), (20, -330), (358, -190)][i % 5]; x += r.uniform(-14, 14) * (1 if abs(x) < 300 else .8); y += r.uniform(-18, 18) if abs(x) > 300 else r.uniform(-6, 14) * (1 if y > 0 else -1); put('Cow', x, y, beyond(x, y), r.uniform(0, 360), 1.15, '09')
homes = np.array([q[:2] for q in HOMES])


def grove(n, x, y, size=1.):
    if X0 - 5 < x < X1 + 5 and Y0 - 5 < y < Y1 + 5 or np.hypot(*(homes - (x, y)).T).min() < 20 or hypot(x - plan['bow'][0] + 34, y - plan['bow'][1]) < 52: return
    put(n + '_LOD0', x, y, beyond(x, y), r.uniform(0, 360), size * r.uniform(.85, 1.2), '09', 0, .3); count[n[:-3]] = count.get(n[:-3], 0) + 1


for i in range(300): t = r.uniform(0, tau); d = 1 + .75 * r.random() ** 1.6; grove(r.choice(('Oak_00', 'Oak_00', 'Poplar_00')), 372 * d * cos(t), 322 * d * sin(t) if True else 0, 1.25)
for x0, y0, dx, dy in ((352, -130, 9, 0), (-398, 130, 9, 0), (-180, 308, 0, 9), (180, -352, 0, 9)):
    for i in range(6):
        for j in range(8): grove('Apple_%02d' % r.randrange(2), x0 + (i * 9 if dx else j * 9), y0 + (j * 9 if dx else i * 9), 1.1)
for x0, y0, t in ((360, 160, 90), (-380, -80, 80), (130, 318, 10), (-20, -318, 5), (366, -240, 95), (-240, 316, -8)): [grove('Poplar_00', x0 + i * 8 * cos(radians(t)), y0 + i * 8 * sin(radians(t)), 1.2) for i in range(9)]
for k in range(4): keep('Evening cloud %d' % k, county.cloud(k), cloudy)
for j in range(13): t = j * tau / 13 + .35; put('Evening cloud %d' % (j % 4), cos(t) * (1050 + 90 * (j % 3)), sin(t) * (1000 + 70 * (j % 4)), (230, 330, 270, 400)[j % 4], degrees(t) + 90, (1.7, 1.2, 2.1, 1.5)[j % 4], '09')
# ---- Corn: still the layout's cells, one plant mesh on each. The game plants its own from data/corn-cells.bin.gz
for n in ('Corn patch', 'Corn patch • middle', 'Corn patch • far', 'Corn patch • flat'):
    if n in db.meshes: db.meshes[n].name = 'layout ' + n
s.objects['Corn patch • one of them'].data = K['Corn_LOD1']
copies = []
for n, m in list(K.items()):
    if '_LOD' in n: c = m.copy(); m.name = 'x'; c.name = n; c.use_fake_user = True; copies.append(c); m.name = n + ' '
db.libraries.write(os.path.abspath('look/plants/Corn.blend'), set(copies), fake_user=True, compress=True)
for c in copies: db.meshes.remove(c)
for n, m in K.items():
    if '_LOD' in n: m.name = n; assert m.name == n, m.name
HEAVY = {n: k for n, m in K.items() for k in [sum(len(p.vertices) - 2 for p in m.polygons)] if '_LOD' not in n and k > 1500}
evening.evening(s); cam = s.camera; cam.location = (-150, -470, 210); cam.rotation_euler = (V((0, 0, 0)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.clip_end = 6000
for m in list(db.meshes):
    if m.name.startswith('layout ') or (not m.users and not m.use_fake_user): m.use_fake_user = False; m.users or db.meshes.remove(m)
for f in list(db.fonts): db.fonts.remove(f)
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.getenv('SAVE_AS', 'corn-look.blend')), compress=True)
print('Placed:', count); print('Heaviest, triangles:', HEAVY)
