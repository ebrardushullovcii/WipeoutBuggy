"""Dresses Short Cut: road, ground, gates, hay drops, signs, the sunken barn, farmland all around, and the airport at the end.

  python look/build.py          from art/race-corn, after source/land.py and source/build.py. Opens race-corn.blend, writes race-corn-look.blend

The plain race stays the boss. Line, heights, jumps, markers and everything solid are taken from it and never changed:
 - every place comes from source/route.py, so after a change there, run source/land.py, source/build.py and this again
 - the hay stands are the only solid things. They keep their shape under the name '... Solid', which the game never draws
 - the ground keeps its plain colours in a layer called Kind, and the game takes the grip from those
Needs ../map-corn/look and ../map-airport/airport-kit.blend."""
import gzip, os, re, struct, sys
from collections import Counter
sys.path[:0] = [os.path.abspath(p) for p in ('look', 'source', '../map-corn/look')]
import bpy
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('race-corn.blend'))
from kit import *
import route as R, county, pieces, paint_race
from land import PATCH
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
s = bpy.context.scene; db = bpy.data; s.name = 'Short Cut'; COL = {c.name[:2]: c for c in s.collection.children}; q = np.load('work/land.npz'); GX, GY, H = (q[k].astype(float) for k in 'xyz'); X0, X1, Y0, Y1 = GX[0, 0], GX[0, -1], GY[0, 0], GY[-1, 0]; ST = 1.5
line = lambda a: tuple(float(v) for v in R.line(float(a))); yaw = lambda a: line(a)[2] - pi / 2


def ht(x, y): u, v = min(max((x - X0) / ST, 0), H.shape[1] - 1.001), min(max((y - Y0) / ST, 0), H.shape[0] - 1.001); i, j = int(u), int(v); a, b = u - i, v - j; return float((1 - b) * ((1 - a) * H[j, i] + a * H[j, i + 1]) + b * ((1 - a) * H[j + 1, i] + a * H[j + 1, i + 1]))


def road(a, u=0., h=0.): x, y, z = (float(v) for v in R.cross(float(a), float(u))); return V((x, y, z + h))
def beside(a, u, h=0.): p = road(a, u); p.z = ht(p.x, p.y) + h; return p


b = gzip.decompress(open('data/corn-cells.bin.gz', 'rb').read()); _, _, cnx, cny, _, cx0, cy0 = struct.unpack('<4s6i', b[:28]); cells = np.frombuffer(b, 'u1', cnx * cny, 28).reshape(cny, cnx) > 0; cx0 /= 100; cy0 /= 100


def corn(x, y): i, j = int((x - cx0) // PATCH), int((y - cy0) // PATCH); return 0 <= i < cnx and 0 <= j < cny and bool(cells[j, i])


soil = painted('Short Cut ground', .4, .88, 0, .035); track = painted('Short Cut track', .7, .8, 0, .02); enamel = painted('Short Cut enamel', 0, .5); wood = painted('Short Cut cedar', 1.4, .85, 0, .022); straw = painted('Short Cut straw', 1.1, .82, 0, .03); lamp = painted('Short Cut lamps', 0, .5, .85); cloudy = painted('Short Cut clouds', 0, .9, .5); far = painted('Short Cut far land', .05, .9)
db.materials['Marine enamel'].use_fake_user = True                          # the game's export paints its release plates with it
plain = {}                                                                   # the layout's own pieces by mesh name
for o in list(s.objects):
    if o.type == 'MESH': plain.setdefault(re.sub(r'\.\d+$', '', o.data.name), []).append(o)
K = {}


def keep(name, piece, mat):
    seen = set()
    for i, f in enumerate(piece.f):                                          # thin things show both sides. Each side needs corners of its own
        k = frozenset(f)
        if k in seen: n = len(piece.v); piece.v += [piece.v[v] for v in f]; piece.f[i] = list(range(n, n + len(f)))
        seen.add(k)
    if name in db.meshes: db.meshes[name].name = 'layout ' + name
    K[name] = piece.save(name, mat); assert not K[name].validate(), name; return name


def put(name, p, t=0., size=1., c='07', label=None):
    """t in radians. Nothing here stops a car."""
    o = db.objects.new(label or name, K[name]); COL[c].objects.link(o); o.location = p; o.rotation_euler.z = t; o.scale = (size,) * 3; o['solid'] = 0; return o


def swap(old, name, piece=None, mat=None):
    """The finished piece takes over the layout's object, with its place, its name and what the game knows about it."""
    if piece: keep(name, piece, mat or enamel)
    for o in plain[old]: o.data = K[name]
    return name


# ---- The ground: new colours, the same heights
g = plain['Headlands • ground'][0]; me = g.data; n = len(me.vertices); old = np.empty(n * 4, 'f'); me.color_attributes['Dye'].data.foreach_get('color', old); kind = me.color_attributes.new(name='Kind', type='BYTE_COLOR', domain='POINT'); kind.data.foreach_set('color', old)
C = paint_race.ground(q, cells, (cx0, cy0, PATCH)).reshape(-1, 3); me.color_attributes['Dye'].data.foreach_set('color', np.c_[C ** 2.2, np.ones(n)].astype('f').ravel()); me.materials[0] = soil
hinter = plain['Hinterland • far'][0]; hinter.data.materials[0] = soil; a = hinter.data.color_attributes['Dye']; k = hinter.data.color_attributes.new(name='Kind', type='BYTE_COLOR', domain='POINT'); c = np.empty(len(a.data) * 4, 'f'); a.data.foreach_get('color', c); k.data.foreach_set('color', c); a.data.foreach_set('color', np.tile([*(rgb('5f8f55') ** 2.2), 1], len(a.data)).astype('f'))
bpy.context.view_layer.update(); under = BVHTree.FromPolygons([hinter.matrix_world @ v.co for v in hinter.data.vertices], [tuple(p.vertices) for p in hinter.data.polygons])
# ---- The road and the lanes: the same surfaces, painted face by face
for name, os_ in list(plain.items()):
    if name.startswith('Packed sand'): paint_race.road(os_[0], R); os_[0].data.materials[0] = track
    if name.endswith('boardwalk'): paint_race.lane(os_[0], R, R.PLACES.index(name.split(' •')[0])); os_[0].data.materials[0] = straw
# Where roads and lanes join, one lies up to 19 cm above the other, and its edge would show as a dark crack. So edges slope down onto what's below. The car drives on Track_solid, which stays
sheets = [n for n in plain if n.startswith('Packed sand') or n.endswith('boardwalk')]; tree = lambda o, faces: BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], faces); tucked = 0
beds = {n: tree(plain[n][0], [tuple(p.vertices) for p in plain[n][0].data.polygons]) for n in [*sheets, 'Headlands • ground']}
for n in sheets:
    o = plain[n][0]; away = o.matrix_world.inverted(); lane_ = n.endswith('boardwalk'); sides = Counter(k for p in o.data.polygons for k in p.edge_keys); rim = tree(o, [(*k, k[0]) for k, c in sides.items() if c == 1]); below = [b for m, b in beds.items() if m != n and (m.startswith('Packed') or lane_ and m.startswith('Head'))]
    for v in o.data.vertices:
        p = o.matrix_world @ v.co; low = [h[0].z for b in below if (h := b.ray_cast(p + V((0, 0, .5)), V((0, 0, -1)), 1.))[0]]
        if low and (z := max(low) + (.15 if lane_ else .06) * rim.find_nearest(p)[3] - .01) < p.z: v.co = away @ V((p.x, p.y, z)); tucked += 1
print('edges laid down:', tucked, 'points')
for name in ('Line • START', 'Line • LAP', 'Line • FINISH'): plain[name][0].data.materials[0] = track
# ---- Jumps
for i, p in [(i, p) for i, p in enumerate(R.J) if not R.again(p)]:
    o = plain['Kick %d • deck' % (i + 1)][0]; o0 = road(p); t = yaw(p)

    def P(l, u, i=i, p=p, o0=o0): x, y, _ = R.cross(p + l, u); return V((float(x), float(y), float(R.ramp_z(i, p + l, u)) + .015))
    last = R.which[i] == 2; swap('Kick %d • deck' % (i + 1), 'Kick %d • planks' % (i + 1), pieces.deck(P, *((('ffc95a', 'ffd98a'), ('ef6a4c', 'f4f1e6'), ('4a5270', '5b6488', '555d80')) if last else ())), wood)
# ---- The sunken barn
x0, y0, t0 = line(R.cuts[1][0]); d = R.BARN[0] * R.cutlen(1)


def P(l, u):
    x, y = x0 + l * cos(t0) + u * sin(t0), y0 + l * sin(t0) - u * cos(t0); w = float(R.shortcut_width(1, l)); z = float(R.deck(1, l, min(max(u, -w), w))) if abs(u) < w - .3 else ht(x, y); return V((x, y, max(z, ht(x, y)) + .05))


lane = plain['Over the Barn • boardwalk'][0]


def lift(me, near, least=.025):
    """Raises a skin wherever something below it still looks through: the ground's and the lane's own triangles, at their points and the middles of their edges."""
    lo, hi = [np.array([f(v.co[k] for v in me.vertices) for k in range(3)]) for f in (min, max)]; Q = []
    for o in near: co = np.array([o.matrix_world @ v.co for v in o.data.vertices]); ed = np.array([e.vertices[:] for e in o.data.edges]); Q += [co, co[ed].mean(1)]
    Q = np.vstack(Q); Q = Q[((Q > lo - 1) & (Q < hi + 1)).all(1)]; same = {}; key = lambda v: (round(v.co.x, 1), round(v.co.y, 1))
    for v in me.vertices: same.setdefault(key(v), []).append(v)
    for turn in range(12):
        tree = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); up = {}
        for p in Q:
            hit, _, i, _ = tree.ray_cast(V(p) + Z * 3, -Z, 6)
            if hit is not None and hit.z - p[2] < least:
                for k in me.polygons[i].vertices: k = key(me.vertices[k]); up[k] = max(up.get(k, 0), least + .004 - hit.z + p[2])
        if not up: break
        for k, d in up.items():
            for v in same[k]: v.co.z += d
    me.update(); print('Lifted', me.name, 'in', turn, 'rounds,', len(up), 'places left')


me = K[keep('Sunken barn', pieces.barn(P, d, R.BARN[1], 22.), wood)]; lift(me, (g, lane)); top = db.objects.new('Sunken barn', me); COL['07'].objects.link(top); top['solid'] = 0
# ---- Gates, hay drops, the fence
swap('Race derby • START', 'Start • corn on the cob', pieces.start()); swap('Race derby • LAP', 'Lap line • pitchforks', pieces.lap_line()); swap('Race derby • FINISH', 'Finish • board', pieces.finish()); swap('Airport fence • hole', 'Fence with a hole', pieces.fence()); swap('LOCK • rising barrier', 'Rising bar', pieces.barrier()); swap('Lap 1 • way out closed', 'Way out closed', pieces.not_yet())
keep('Hay stand', pieces.hay_stand(), enamel); keep('Suitcase stand', pieces.bag_stand(), enamel); keep('Hay load', pieces.hay_load(), enamel); keep('Suitcase load', pieces.bag_load(), enamel); stands = plain['Breakaway • trestle']; stands[0].data.name = 'Breakaway • trestle Solid'; loads = sorted(plain['Breakaway • cargo span'], key=lambda o: o.name); assert len(stands) == len(loads) == 3
for i, (o, w) in enumerate(zip(sorted(stands, key=lambda o: o.name), R.bridges)): assert (o.location - road(w)).length < .1; o['solid'] = 1; put('Suitcase stand' if i == 2 else 'Hay stand', o.location, o.rotation_euler.z)
for i, o in enumerate(loads): o.data = K['Suitcase load' if i == 2 else 'Hay load']
# ---- Signs, in the layout's order
for o in plain['Course sign'] if 'Course sign' in plain else []: db.objects.remove(o)
SIGN = [('STRAIGHT THROUGH', 13, ORANGE, INK, 'IF YOU DARE', R.cuts[0][0] + 6, -17, -1), ('OVER THE BARN', 11.5, RED, CREAM, 'IT IS ONLY CORN', R.cuts[1][0] + 6, -17, -1), ('TRACTOR', 9, GOLD, INK, 'IT WAS HERE FIRST', R.JUMP_AT[1] - 36, 18, 0), ('HAY DITCH', 9, GOLD, INK, 'SOFT, IN THEORY', R.JUMP_AT[0] - 36, 18, 0), ('LAST JUMP', 9.5, '26304a', 'ffc95a', 'AIRSPACE BEGINS HERE', R.JUMP_AT[2] - 36, 18, 0),
        ('LAP 1', 9, TEAL, CREAM, 'MORE CORN', R.LAP0 + R.SPLIT - 12, -18.5, -1), ('LAP 2: STRAIGHT ON', 13, '26304a', 'ffc95a', 'TO THE AIRPORT', R.LAP0 + R.SPLIT - 12, 19, 0)]
for o in [o for o in list(s.objects) if o.type == 'MESH' and re.sub(r'\.\d+$', '', o.name) == 'Course sign']: db.objects.remove(o)
for i, (word, wide, col, ink, small, a, u, turn) in enumerate(SIGN): put(keep('Sign • ' + word.capitalize(), pieces.signpost(word, wide, col, ink, small, turn, 5., i), enamel), beside(a, u), yaw(a), c='08')
WIT = [('SPEED LIMIT: YES', 'e8f0f2', RED, None, 96., 17), ('CORN HAS EARS', TEAL, CREAM, 'WATCH WHAT YOU SAY', R.cuts[0][0] + 92, 17.5), ('SCENIC ROUTE', VIOLET, 'ffe07a', 'ALSO THE SLOW ONE', R.cuts[0][0] + 38, 18), ('BARN BELOW', CREAM, INK, 'MIND THE ROOF', R.cuts[1][0] + 100, 18), ('NO SHORT CUTS', RED, CREAM, 'SIGNED, THE CORN', R.LAP0 + R.LAP - 46, 16)]
for i, (word, col, ink, small, a, u) in enumerate(WIT): put(keep('Sign • ' + word.capitalize(), pieces.signpost(word, 9.5, col, ink, small, None, 4.2, 10 + i), enamel), beside(a, u), yaw(a), c='08')
# ---- Paint on the road where the laps part, pressed onto it


def on_road(name, a, u, mat):
    """Lays a flat piece onto the road, with enough points to follow it."""
    import bmesh
    me = K[name].copy(); me.name = name + ' • %d' % a; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces)
    for _ in range(3): long = [e for e in bm.edges if e.calc_length() > 1.2]; long and bmesh.ops.subdivide_edges(bm, edges=long, cuts=1); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    for v in bm.verts: v.co = road(a + v.co.y, u + v.co.x, .035)
    bm.to_mesh(me); bm.free(); K[me.name] = me; o = db.objects.new(me.name, me); COL['08'].objects.link(o); o['solid'] = 0


keep('Arrow left', pieces.arrow('ffe07a', 1), enamel); keep('Arrow on', pieces.arrow('fff0cf'), enamel); keep('Word lap 1', pieces.ground_word('LAP 1', 3.4, 'ffe07a', 7.4), enamel); keep('Word lap 2', pieces.ground_word('LAP 2', 3.4, 'fff0cf', 7.4), enamel); f0 = R.LAP0 + R.SPLIT
for a in (f0 - 44, f0 - 14): on_road('Arrow left', a, -4.6, enamel); on_road('Arrow on', a, 4.6, enamel)
on_road('Word lap 1', f0 - 30, -4.8, enamel); on_road('Word lap 2', f0 - 30, 4.8, enamel)
# ---- Furniture along the road: the layout's places, new shapes. In the airport's part the posts are runway lamps
kit = ['Airfield fence', 'Baggage train', 'Bags 0', 'Bags 1', 'Bags 2', 'Bags 3', 'Button balloon', 'Cone', 'Cumulus 0', 'Cumulus 1', 'Hangar 0', 'Hangar 2', 'Lamp', 'Main hall', 'Radar', 'Runway lamp', 'Tower foot', 'Tower top', 'Trolley', 'Whole plane 0', 'Whole plane 1', 'Whole plane 2', 'Windsock', 'Water kiosk', 'Fuel tanks', 'Poster 0', 'Poster 3', 'Poster 5']
with db.libraries.load(os.path.abspath('../map-airport/airport-kit.blend')) as (a, b): b.meshes = [n + ' • float' for n in kit]
for n, me in zip(kit, b.meshes): me.name = 'Airport • ' + n; K[n] = me
with db.libraries.load(os.path.abspath('../map-corn/look/plants/Corn.blend')) as (a, b): PLANTS = list(a.meshes); b.meshes = PLANTS[:]
for n in PLANTS:                                                             # the plain race has corn of its own
    if n in db.meshes: db.meshes[n].name = 'layout ' + n
for n, me in zip(list(PLANTS), b.meshes): me.name = n; K[n] = me; me.use_fake_user = False
last = R.JUMP_AT[2]; keep('Road post', pieces.post(), enamel); keep('Pennant', pieces.flag(), enamel); keep('Way into the corn', pieces.lane_gate(12.4), enamel); xy = lambda o: (o.location.x, o.location.y); end = np.array([road(a) for a in np.arange(last + 1, R.L + 45, 3.)])[:, :2]
for o in plain['PASS_Post']: lamp_ = np.hypot(*(end - xy(o)).T).min() < 30; o.data = K['Runway lamp' if lamp_ else 'Road post']; o.scale = (1.5,) * 3 if lamp_ else (1, 1, 1)
mouths = [(i, l) for i in (0, 1) for l in (30., R.cutlen(i) - 30.)]; at_mouth = np.array([[float(v) for v in R.short(i, l, k * (float(R.shortcut_width(i, l)) + 1.))[:2]] for i, l in mouths for k in (-1, 1)])
for o in plain['Sail 0']:
    if np.hypot(*(at_mouth - xy(o)).T).min() < .2: db.objects.remove(o)
    else: o.data = K['Pennant']
for i, l in mouths: x, y, _ = (float(v) for v in R.short(i, l)); w = float(R.shortcut_width(i, l)); put('Way into the corn', (x, y, min(ht(x + k * w * sin(line(R.cuts[i][0])[2]), y - k * w * cos(line(R.cuts[i][0])[2])) for k in (-1, 1))), yaw(R.cuts[i][0]) + pi * (l > 60))
# ---- What lies in the jumps, below everybody who makes it
for k in (0, 1, 2):
    p = R.JUMP_AT[k]; i = R.J.index(p); gap = R.jumps[i][4]; x, y, _ = R.cross(p + gap * .5, 0); z = ht(float(x), float(y)); at_ = V((float(x), float(y), z))
    if k == 0: put(keep('Hay ditch', pieces.hay_heap(), enamel), at_, yaw(p))
    if k == 1: put(keep('Tractor', county.tractor(), enamel), at_, yaw(p) + .5, 1.25)
    if k == 2: [put('Airfield fence', beside(p + gap * .5, u), yaw(p) - pi / 2) for u in (-15.1, 15.1)]
swap('Tractor', 'Tractor') if 'Tractor' in plain else None
for o in plain.get('Tractor', []): o.scale = (2.2,) * 3; o['solid'] = 0
swap('Silo', 'Butter silo', pieces.butter()); swap('Scarecrow', 'Lifeguard scarecrow', county.scarecrow()); plain['Scarecrow'][0].rotation_euler.z = -2.2
a, b = county.ufo(); keep('UFO', a, enamel); keep('UFO • light', b, lamp); [put(n, (128, 96, ht(128, 96) + 34), 1.1) for n in ('UFO', 'UFO • light')]
put(keep('Race gate • Short Cut', county.race_gate(), enamel), beside(-62, 0), 0.)
# ---- Spectators, where nobody lands
for i in range(3): keep('Cow stand %d' % i, pieces.cows(i), enamel)
# (station, metres to the right, turned by)
for i, (a, u) in enumerate(((22, 19), (40, -19), (R.cuts[0][0] - 28, -19), (R.cuts[0][0] + 150, 20), (R.cuts[1][0] - 62, 19.5), (R.cuts[1][0] + 160, 20), (R.JUMP_AT[1] - 52, -19), (R.JUMP_AT[0] + 78, 17.5), (R.LAP0 + R.LAP - 20, 18))): put('Cow stand %d' % (i % 3), beside(a, u), yaw(a) + pi / 2 * (1 if u > 0 else -1) * .72 + (0 if u > 0 else 0))
# ---- Free places
SA = np.concatenate([np.arange(a, b, 1.) for a, b in R.once]); SX, SY, _ = R.line(SA); near = cKDTree(np.c_[SX, SY]); half = R.racing(SA); jumps_ = [(p, R.jumps[i][4], R.fall[i][3]) for i, p in enumerate(R.J) if not R.again(p)]; r = Random(11); count = {}


def off(x, y): d, i = near.query((x, y)); return d - half[i], SA[i]


def plant(n, x, y, size=1., gap=1.6, turn=None):
    """Grass, flowers and hedges, only where no corn stands and nobody drives."""
    e, a = off(x, y)
    if e < gap or corn(x, y) or not (X0 + 2 < x < X1 - 2 and Y0 + 2 < y < Y1 - 2) or any(-24 < a - p < fall + 4 and e < 17 for p, _, fall in jumps_): return False
    for i in (0, 1):
        x0, y0, t0 = line(R.cuts[i][0]); l = (x - x0) * cos(t0) + (y - y0) * sin(t0); u = (x - x0) * sin(t0) - (y - y0) * cos(t0)
        if -10 < l < R.cutlen(i) + 10 and abs(u) < (24 if i else 13): return False
    put(n + '_LOD0', (x, y, ht(x, y) - .04), r.uniform(0, tau) if turn is None else turn + r.uniform(-.2, .2), size * r.uniform(.88, 1.14)); count[n[:-3]] = count.get(n[:-3], 0) + 1; return True


farm = lambda a: a < last - 4
for a in np.arange(-40, R.L + 40, .9):                                       # a green edge between the kerb and the corn
    if R.again(a) or r.random() > .62: continue
    k = r.choice((-1, 1)); p = road(a, k * (float(R.racing(a)) + r.uniform(1.7, 3.2))); wave = sin(a * .09 + k) + r.uniform(-.6, .6)
    if farm(a): plant('Sunflower_%02d' % r.randrange(3) if wave > .95 else 'Tuft_%02d' % r.choice((0, 1, 1, 2)), p.x, p.y, r.uniform(.75, 1.05) if wave > .95 else r.uniform(.8, 1.4))
    elif r.random() < .5: plant('Tuft_%02d' % r.choice((0, 2, 2)), p.x, p.y, r.uniform(.7, 1.1), 2.)
for i in range(3600):                                                       # the open land round the corn
    x, y = r.uniform(X0, X1), r.uniform(Y0, Y1); e, a = off(x, y); wave = sin(x * .045 + 1.7 * sin(y * .03)) + sin(y * .05 + 1.3 * sin(x * .027)); air = x < 40 and y > 175
    if e > 78: continue
    if air: r.random() < .25 and plant('Tuft_%02d' % r.choice((0, 2, 2)), x, y, r.uniform(.8, 1.4), 4.)
    elif wave > 1.05: plant('Sunflower_%02d' % r.randrange(3), x, y, r.uniform(.95, 1.3), 5.)
    elif wave < -1.2: r.random() < .5 and plant('Pumpkin_%02d' % r.randrange(3), x, y, r.uniform(1., 1.7), 4.)
    elif r.random() < .55: plant('Tuft_%02d' % r.choice((0, 1, 1, 2)), x, y, r.uniform(1., 1.7), 3.)
    elif r.random() < .12: plant('Hedge_%02d' % r.randrange(2), x, y, r.uniform(1., 1.6), 12.)
for i, f in enumerate((lambda: county.bales(1), lambda: county.bales(0))): keep(('Grumpy bale', 'Hay bale')[i], f(), enamel)
for p, gap, fall in jumps_:                                                  # bales to both sides of every jump on the farm, far from where cars come down
    if p == last: continue
    for k in (-1, 1):
        for l, u in ((-17, 29.4), (-11, 29.8), (-4, 29.2), (gap + 9, 27.6), (gap + 21, 28.4)): w = beside(p + l, k * u); put('Grumpy bale' if (l + u) % 3 > 1.4 else 'Hay bale', (w.x, w.y, w.z - .05), yaw(p) + r.uniform(-.5, .5) - k * .4, 1.5)


# ---- The land beyond: always above the layout's hinterland, a patchwork of fields up to violet hills, and the airport's lawns in the west
def smooth_(a, b, x): t = min(max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t)
def out_(x, y): return max(X0 - x, x - X1, Y0 - y, y - Y1, 0)


ye = line(R.L)[1]; AIR = (-345., ye + 6)                                     # the middle of the airport's buildings


def beyond(x, y):
    e = out_(x, y); hit = under.ray_cast(V((x, y, 200)), -Z)[0]; low = (hit.z if hit else ht(x, y)) + .35
    hill = 95 * smooth_(620, 1400, e) * (.55 + .45 * sin(x * .0042 + 1.3 * sin(y * .003)) * cos(y * .0037)); return low + hill


FIELDS = [('f0c54a', 'd9a336'), ('9a78d0', '79a850'), ('8cbb4e', '5f9a48'), ('f0c54a', 'e2ad3c'), ('94603e', '744a34'), ('c6cd58', '9cb648'), ('f6de82', 'dfb95a'), ('d192cf', '88b256')]; BORDER = [0, .035, .222, .407, .593, .778, .965, 1]; W = len(BORDER) - 1; rnd = Random(5)


def lines(a, b, m):
    """Where fields end: the ground's own edges, m fields between them, and more outside, a little wider each time."""
    left, right = [a], [b]
    for q_, k in ((left, -1), (right, 1)):
        while abs(q_[-1] - (a if k < 0 else b)) < 1380: q_.append(q_[-1] + k * (rnd.uniform(92, 128) + .05 * abs(q_[-1] - (a if k < 0 else b))))
    e = left[::-1] + [a + (b - a) * i / m for i in range(1, m)] + right; return [u + (v - u) * f for u, v in zip(e, e[1:]) for f in BORDER[:-1]] + [e[-1]]


gx, gy = lines(X0, X1, 6), lines(Y0, Y1, 5); w = len(gx); L = Batch(3)


def bent(x, y): k = smooth_(10, 260, out_(x, y)); return x + k * (34 * sin(y * .0061 + 1) + 13 * sin(y * .017)), y + k * (30 * sin(x * .0057 + 2) + 12 * sin(x * .015))


for y in gy:
    for x in gx: p = bent(x, y); L.v.append(V((*p, beyond(*p))))
for j in range(len(gy) - 1):
    for i in range(w - 1):
        x, y = (gx[i] + gx[i + 1]) / 2, (gy[j] + gy[j + 1]) / 2
        if X0 < x < X1 and Y0 < y < Y1: continue
        k = Random(i // W * 7919 + j // W * 104729); two = k.choice(FIELDS); turned = k.random() < .5; edge = i % W in (0, W - 1) or j % W in (0, W - 1); e = out_(x, y); lawn = hypot((x - AIR[0]) / 260, (y - AIR[1]) / 210) < 1.25
        c = mix('4a8048', '5f9a4c', rnd.random()) if edge and not lawn else mix('6fb27a', '8cc489', .5 * rnd.random() + .5 * (i % 2)) if lawn else mix(*two, .12 * rnd.random() + .8 * ((i if turned else j) % 2)); c = mix(mix(c, 'c090c4', .6 * smooth_(380, 1100, e)), '8a74bf', .85 * smooth_(850, 1350, e)); L.f.append((j * w + i, j * w + i + 1, j * w + w + i + 1, j * w + w + i)); L.c.append([c] * 4); L.sm.append(True)
rim = [(x, Y0, 0, -1) for x in np.linspace(X0, X1, 236)] + [(X1, y, 1, 0) for y in np.linspace(Y0, Y1, 176)] + [(x, Y1, 0, 1) for x in np.linspace(X1, X0, 236)] + [(X0, y, -1, 0) for y in np.linspace(Y1, Y0, 176)]     # a grassy bank hides the seam
rows = [[V((x, y, ht(x, y) - .03)), V((x + a * 4, y + b * 4, max(beyond(x + a * 4, y + b * 4) + .15, ht(x, y) - .4))), V((x + a * 11, y + b * 11, beyond(x + a * 11, y + b * 11) - 1.2))] for x, y, a, b in rim]
for a, b in zip(rows, rows[1:] + rows[:1]): [L.add([a[k], a[k + 1], b[k + 1], b[k]], [[0, 1, 2, 3]], ['6fa54a', '4f8a48'][k], True, None, .03, (*a[k][:2], -99)) for k in (0, 1)]
me = L.save('Far land', far); bm = __import__('bmesh').new(); bm.from_mesh(me); __import__('bmesh').ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free(); K['Far land'] = me; put('Far land', (0, 0, 0), c='12')
# ---- The runway goes on behind the fence, up to the airport
strip = Batch(4); xs = np.arange(line(R.L + 58)[0], -640, -5.); zz = lambda x, y: max(beyond(x, y), ht(x, y) if out_(x, y) < 12 else -9) + (.12 if out_(x, y) > 14 else .06 if out_(x, y) <= 0 else .3); tone = lambda x: mix('3d4462', '474f6e', .5 + .5 * sin(x * .7))
for x0_, x1_ in zip(xs, xs[1:]):
    for v0, v1, c in ((-14, -12.4, None), (-12.4, -6, 0), (-6, -.5, 0), (-.5, .5, 1), (.5, 6, 0), (6, 12.4, 0), (12.4, 14, None)): i = int(round((xs[0] - x0_) / 5)); hue = ('ef6a4c' if i % 2 else 'f4f1e6') if c is None else ('f4f1e6' if i % 4 < 2 else tone(x0_)) if c else tone(x0_ + v0); strip.add([(x0_, ye - v0, zz(x0_, ye - v0)), (x0_, ye - v1, zz(x0_, ye - v1)), (x1_, ye - v1, zz(x1_, ye - v1)), (x1_, ye - v0, zz(x1_, ye - v0))], [[0, 1, 2, 3]], hue, True, None, .02, (x0_, ye, -99))
K['Runway'] = strip.save('Runway', track); put('Runway', (0, 0, 0), c='12')


def lone(n, x, y, t=0., size=1., sink=0.): return put(n, (x, y, (beyond(x, y) if out_(x, y) > 0 else ht(x, y)) - sink), t, size, '12' if out_(x, y) > 0 else '07')


# The kit's front is +X, which looks back at whoever comes in
lone('Main hall', -470, ye + 118, -.62, 1.); keep('Tower shaft', pieces.tower_shaft(), enamel); [lone(n, -300, ye - 62, .4, 1.25) for n in ('Tower foot', 'Tower shaft', 'Tower top')]; lone('Hangar 0', -300, ye + 96, -.5); lone('Hangar 2', -262, ye + 142, -.7); lone('Radar', -420, ye - 120, .3); lone('Fuel tanks', -250, ye - 120, 1.2)
for i, (x, y, t) in enumerate(((-262, ye + 44, 2.3), (-330, ye - 104, .9), (-380, ye + 52, 2.7))): lone('Whole plane %d' % i, x, y, t)
for x, y in ((-196, ye - 22), (-60, ye + 30)): lone('Windsock', x, y, 2.6)
lone('Baggage train', -96, ye + 24, pi, 1.15); lone('Water kiosk', -140, ye - 27, .9); lone('Button balloon', -212, ye + 74, 0, 2.4)
for i, (a, u) in enumerate(((last + 52, 21), (last + 74, -20), (R.L - 52, 18.5), (R.L + 12, -17), (R.L + 30, 18), (R.L + 34, -16))): p = beside(a, u); put(('Bags 0', 'Bags 2', 'Bags 1', 'Bags 3', 'Trolley', 'Bags 2')[i], p, r.uniform(0, tau), 1.5)
for a in (last + 40, last + 64, R.L - 8, R.L + 20): [put('Cone', beside(a, k * 15.5), 0, 1.3) for k in (-1, 1)]
for a in (last + 60, last + 96, R.L + 22): [put('Lamp', beside(a, k * 17.5), yaw(a) + (0 if k < 0 else pi)) for k in (-1, 1)]
for k in (-1, 1):                                                            # the fence goes on to both sides
    for i in range(4): p = beside(R.L + 42, k * (45.2 + 30.2 * i)) if Y0 < ye - k * (45.2 + 30.2 * i) < Y1 else None; p and put('Airfield fence', p, yaw(R.L + 42) - pi / 2, 1.)
# blossom trees like the airport's, in the version it draws far away
with db.libraries.load(os.path.abspath('../map-airport/plants/Blossom.blend')) as (a, b): b.meshes = ['Blossom_%02d_LOD2' % i for i in range(3)]
leaves = painted('Short Cut leaves', 0, .82, .1)
for i, me in enumerate(b.meshes): me.name = 'Blossom tree %d' % i; me.materials.clear(); me.materials.append(leaves); K[me.name] = me
homes = [(-300, ye - 62), (-470, ye + 118), (-262, ye + 44), (-330, ye - 104), (-380, ye + 52), (-300, ye + 96), (-262, ye + 142)]
for i in range(150):
    t = r.uniform(0, tau); d = r.uniform(.45, 1.5); x, y = AIR[0] + 240 * d * cos(t), AIR[1] + 190 * d * sin(t)
    if abs(y - ye) < 30 or out_(x, y) < 14 or min(hypot(x - a, y - b) for a, b in homes) < 46: continue
    lone('Blossom tree %d' % (i % 3), x, y, r.uniform(0, tau), r.uniform(1.5, 2.3), .3)
# ---- Farms, trees, cows and clouds. The same as round the corn field
HOMES = [(585, 60, 200, 0), (612, 34, 160, 1), (560, 190, 190, 2), (420, -230, 60, 1), (452, -218, 100, 0), (200, -232, 90, 2), (40, -240, 80, 1), (12, -226, 110, 0), (330, 420, -80, 0), (362, 432, -60, 1), (120, 440, -100, 1), (700, -120, 180, 0), (640, 340, 210, 1), (-60, -330, 60, 0), (250, 620, 180, 0), (560, -340, 120, 1)]
for k in range(3): a, b = county.house(k); keep('Farm %d' % k, a, enamel); keep('Farm %d • windows' % k, b, lamp)
for x, y, t, k in HOMES: [lone(n, x, y, radians(t), 1.35) for n in ('Farm %d' % k, 'Farm %d • windows' % k)]
keep('Wind pump', county.windpump(), enamel); q_ = Piece(130); county.cow(q_, Matrix()); keep('Cow', q_, enamel)
for x, y, t in ((560, 110, 200), (380, -215, 30), (290, 400, 170), (90, -222, 0), (590, 260, 100)): lone('Wind pump', x, y, radians(t), 1.5)
for x, y, t in ((560, 20, 220), (240, -222, 30), (170, 400, 160)): lone('Tractor', x, y, radians(t), 1.5)
for i in range(24): x, y = [(548, 80), (320, -200), (230, 380), (110, -196), (545, 235)][i % 5]; x += r.uniform(-16, 16); y += r.uniform(-16, 16); lone('Cow', x, y, r.uniform(0, tau), 1.2)
spots = np.array([p[:2] for p in HOMES])


def grove(n, x, y, size=1.):
    if out_(x, y) < 5 or np.hypot(*(spots - (x, y)).T).min() < 22 or hypot((x - AIR[0]) / 260, (y - AIR[1]) / 210) < 1.2: return
    lone(n + '_LOD0', x, y, r.uniform(0, tau), size * r.uniform(.85, 1.2), .3); o = s.collection.children[COL['12'].name].objects[-1]; count[n[:-3]] = count.get(n[:-3], 0) + 1


cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
for i in range(330): t = r.uniform(0, tau); d = 1 + .8 * r.random() ** 1.6; grove(r.choice(('Oak_00', 'Oak_00', 'Poplar_00')), cx + 395 * d * cos(t), cy + 320 * d * sin(t), 1.25)
for x0_, y0_ in ((535, -60), (150, -290), (420, 372)): [grove('Apple_%02d' % r.randrange(2), x0_ + 9 * i, y0_ + 9 * j, 1.1) for i in range(7) for j in range(6)]
for x0_, y0_, t in ((530, 130, 1.5), (60, -190, .1), (300, 372, .05), (470, -185, -.1)): [grove('Poplar_00', x0_ + i * 8 * cos(t), y0_ + i * 8 * sin(t), 1.2) for i in range(9)]
for k in range(4): keep('Evening cloud %d' % k, county.cloud(k), cloudy)
for j in range(13): t = j * tau / 13 + .35; put('Evening cloud %d' % (j % 4), (cx + cos(t) * (1050 + 90 * (j % 3)), cy + sin(t) * (1000 + 70 * (j % 4)), (230, 330, 270, 400)[j % 4]), t + pi / 2, (1.7, 1.2, 2.1, 1.5)[j % 4], '12')
# ---- Corn to look at, light and a camera
one = s.objects['Corn patch • one of them']; one.data = K['Corn_LOD1']
for o in [o for o in s.objects if o.type == 'LIGHT']: db.objects.remove(o)
import evening; tenth = COL['10']; evening.evening(s); sun = s.objects['Evening sun']; tenth.objects.unlink(sun); COL['13'].objects.link(sun); sun.rotation_euler = V((-.16, -.84, .52)).to_track_quat('Z', 'Y').to_euler(); s.camera.data.clip_end = 6000
for m in list(db.meshes):
    if not m.users or (m.use_fake_user and m.users == 1): m.use_fake_user = False; db.meshes.remove(m)
for f in list(db.fonts): db.fonts.remove(f)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.getenv('SAVE_AS', 'race-corn-look.blend')), compress=True)
tri = lambda m: sum(len(p.vertices) - 2 for p in m.polygons); print('Placed:', count); size = {}
for o in s.objects:
    if o.type == 'MESH' and '_LOD' not in o.data.name: size.setdefault(o.data.name, [tri(o.data), 0])[1] += 1
for n, (t, k) in sorted(size.items(), key=lambda q: -q[1][0] * q[1][1])[:45]: print('%8d x %3d  %s' % (t, k, n))
print('pieces', len(size), 'placed', sum(k for _, k in size.values()), 'triangles', sum(t * k for t, k in size.values()), 'MB', round(os.path.getsize(os.getenv('SAVE_AS', 'race-corn-look.blend')) / 1e6, 1))
