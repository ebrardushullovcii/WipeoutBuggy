"""Dresses the plain valley and writes ski-look.blend. Starts from map-ski.blend every time, so a change of layout only needs another run.

  python ../source/land.py && python ../source/shapes.py      in art/map-ski, for work/map.json and work/map.npz
  python look/firs.py                                          the trees, once
  python look/build.py [output file]

What stops a car stays the layout's own plain shape: it's renamed to "... Solid", which the game never draws. Everything you see is a new model
that stops nothing, put where the plain one stood. Only the race's barrier is both, because it moves."""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent; MAP = HERE.parent; sys.path[:0] = [str(HERE), str(MAP.parent / 'map-redwater/look')]
import bpy, bmesh, numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
from kit import *
import ground, light, lifts, sights, small, far
OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else MAP / 'ski-look.blend'
bpy.ops.wm.open_mainfile(filepath=str(MAP / 'map-ski.blend')); s = bpy.context.scene; plan = json.loads((MAP / 'work/map.json').read_text()); land = np.load(MAP / 'work/map.npz'); Z = land['z']; X0, X1, Y0, Y1 = plan['extent']
cols = {c.name[:2]: c for c in s.collection.children}; g = next(o for o in s.objects if o.name.endswith('ground')); ground.apply(g, plan, land, ground.material()); light.light(s)


def ht(x, y):
    x = min(max(x - X0, 0), X1 - X0 - 1e-6); y = min(max(y - Y0, 0), Y1 - Y0 - 1e-6); i, j = int(x), int(y); u, v = x - i, y - j; return float((Z[j, i] * (1 - u) + Z[j, i + 1] * u) * (1 - v) + (Z[j + 1, i] * (1 - u) + Z[j + 1, i + 1] * u) * v)


m = dict(timber=painted('Ski timber', rough=.72), enamel=painted('Ski enamel', rough=.42), steel=painted('Ski steel', rough=.45), snow=painted('Ski snow', rough=.7), glaze=painted('Ski glaze', rough=.12), cloth=painted('Ski flag cloth', rough=.8), stone=painted('Ski mountain', rough=.85), lamp=painted('Ski lamp', rough=.4, glow=1.6), cloud=painted('Ski cloud', rough=1., glow=.25))


def put(me, p, turn=0., col='06', scale=None, tilt=None):
    o = bpy.data.objects.new(me.name, me); cols[col].objects.link(o); o.location = p; o.rotation_euler = tilt or (0, 0, turn); o['solid'] = 0
    if scale: o.scale = scale if hasattr(scale, '__len__') else (scale,) * 3
    return o


def swap(o, me): o.data = me; o['solid'] = 0


earth = BVHTree.FromPolygons([V(v.co) for v in g.data.vertices], [tuple(q.vertices) for q in g.data.polygons]); at_ = np.array([v.co[:] for v in g.data.vertices]); ends = np.array([e.vertices[:] for e in g.data.edges]); bumps = np.vstack([at_, at_[ends].mean(1)])


def fit(o, most=.7):
    """Lays something flat onto the snow: smaller faces, each corner as high above the real ground as it was meant to be, then up wherever a bump still looks out. The idea is fit() in art/map-corn/look/build.py."""
    bpy.context.view_layer.update(); M = o.matrix_world.copy(); base = M.translation.z; b = bmesh.new(); b.from_mesh(o.data); b.transform(M); bmesh.ops.triangulate(b, faces=b.faces); over = b.verts.layers.float.new('over')
    for v in b.verts: v[over] = v.co.z - base
    for _ in range(5):
        long = [e for e in b.edges if e.calc_length() > most]
        if not long: break
        bmesh.ops.subdivide_edges(b, edges=long, cuts=1); bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3])
    for v in b.verts: v.co.z = earth.ray_cast(V((v.co.x, v.co.y, 200)), V((0, 0, -1)))[0].z + v[over]
    c = np.array([v.co[:] for v in b.verts]); lo, hi = c.min(0), c.max(0); here = bumps[((bumps[:, :2] > lo[:2]) & (bumps[:, :2] < hi[:2])).all(1)]
    for _ in range(8):
        b.faces.ensure_lookup_table(); tree = BVHTree.FromBMesh(b); up = {}
        for q in here:
            hit, _, i, _ = tree.ray_cast(V(q) + V((0, 0, 3)), V((0, 0, -1)), 6)
            if hit and hit.z < q[2] + .03:
                for v in b.faces[i].verts: up[v] = max(up.get(v, 0), q[2] + .04 - hit.z)
        if not up: break
        for v, d in up.items(): v.co.z += d
    b.transform(M.inverted()); b.to_mesh(o.data); b.free(); o.data.update()


# ---- The plain shapes: hide what's solid, collect the rest by name
plain = {}
for c in ('06', '07'):
    for o in list(cols[c].objects): plain.setdefault(o.data.name.split('.')[0], []).append(o)
for n, l in plain.items():
    if l[0].get('solid') and not n.startswith('LOCK'): l[0].data.name = n + ' Solid'
gone = lambda n: [bpy.data.objects.remove(o) for o in plain[n]]

# ---- Gondolas
hall = lifts.station(m); names = plan['names']; boards = lifts.signs(m, names); cabins = [lifts.cabin(m, 'Gondola cabin %d' % k, c, k != 1) for k, c in enumerate(('e23a3a', 'ffb92e', '2f86ea'))]; rope, pylon = lifts.ropes(m), lifts.pylon(m)
for k, (x, y, t, z) in enumerate(plan['stations']):
    a = radians(t); w = lambda u, v: (x + u * cos(a) - v * sin(a), y + u * sin(a) + v * cos(a))
    for me in (*hall.values(), boards[names[k]], rope): put(me, (x, y, z), a)
    for i in range(1, 5): u = -14 - 48 * i; h = z + 12.95 + (-14 - u) * 3 / 16; put(pylon, (*w(u, 0), h - 1.2), a, '09')
gone('Station roof'); bpy.data.objects.remove(next(o for o in cols['09'].objects if o.name == 'Far land'))
for i, o in enumerate(plain['Cabin float']): swap(o, cabins[(i + i // 3) % 3])
# ---- Chairlifts. The game finds the chairs by the name of their mesh and moves them
bpy.data.meshes['Chair float'].name = 'plain chair'; chair = lifts.chair(m); mast = lifts.mast(m); wheel = lifts.wheel(m); link = lifts.rope(m)
for o in plain['Chair float']: swap(o, chair)
for o in plain['Lift stake']: swap(o, mast)
for o in plain['Lift rope link']: swap(o, link)
for q in plan['ropes']:
    a = atan2(q[-1][1] - q[0][1], q[-1][0] - q[0][0])
    for x, y, z in (q[0], q[-1]): put(wheel, (x, y, z - 12.5), a)
# ---- Snowman, ski jump, cannon
x, y, r, h, z = plan['snowman']; look = radians(-65)
for me in sights.snowman(m).values(): put(me, (x, y, z), look)
o = plain['Snowman head float'][0]; o.data.name = 'plain head'; swap(o, sights.head(m)); o.location = (x, y, z + h - 6); o.rotation_euler.z = look
x, y, t, z = plan['race_out']; a = radians(t)
for me in sights.gate(m).values(): put(me, (x, y, z), a)
o = plain['LOCK • rising barrier'][0]; o.data.name = 'plain barrier'; o.data = sights.barrier(m)
x, y, z = plan['cannon']; leg = sights.cannon_leg(m); way = atan2(plan['catch'][1] - y, plan['catch'][0] - x)
for me in sights.cannon(m).values(): put(me, (x, y, z), way)
for k in range(3): a = way + pi / 3 + k * tau / 3; put(leg, (x + 9 * cos(a), y + 9 * sin(a), z), a)
gone('Cannon float'); fit(put(sights.pad(m), (x, y, ht(x, y) + .02))); swap(plain['Spring • landing'][0], sights.target(m)); fit(plain['Spring • landing'][0])
# ---- Igloos and rink
for me in sights.igloos(m, plan, ht).values(): put(me, (0, 0, 0))
put(sights.rink(m, plan, ht), (0, 0, 0)); goal = None
# ---- Tower squares, flags, fences, door mats
pads = [small.berth(m, k) for k in (0, 1)]
for o in plain['Berth']: swap(o, pads[int('Berth.001' == o.data.name)])
for o, q in zip(plain['Foundation'], plan['groups']): swap(o, small.foundation(m, [tuple(c) for c in q['corners']], q['name']))
flag, fence, mat = small.slope_flag(m), small.fence(m), small.doormat(m)
for o, c in zip(plain['Slope flag'], plain['Slope flag cloth']): swap(o, flag); o.location.z += .3; o.rotation_euler.z = c.rotation_euler.z
gone('Slope flag cloth')
for o in plain['Fence stake']: swap(o, fence); o.location.z -= 1.2
for o, q in zip(plain['Wayfinder • landing'], plan['roads']): swap(o, mat); o.rotation_euler.z = atan2(q[6][1] - q[0][1], q[6][0] - q[0][0]); o.location.z = ht(*q[0][:2])

# ---- Where something small may stand
roads = [np.array(q) for q in plan['roads']]; near_road = cKDTree(np.vstack([q[:, :2] for q in roads])); near_ring = cKDTree(np.array(plan['ring'])[:, :2])
round_ = [(x, y, 8.5) for _, x, y, *_ in plan['sites']] + [(x, y, 13.5) for x, y, _ in plan['kickers']] + [(x, y, 15.5) for x, y, _ in plan['igloos']] + [(x, y, 6) for x, y, _ in plan['resets']] + [(x, y, 6) for _, x, y, _ in plan['loot']] + [(x, y, 3) for q in plan['ropes'] for x, y, _ in q] + [(q[0], q[1], 17) for q in plan['stations']] + [(*plan['cannon'][:2], 14), (*plan['catch'][:2], 14), (0, 0, 42), (*plan['race_in'][:2], 20), (*plan['snowman'][:2], 17), (*plan['race_out'][:2], 20)]; round_ = np.array(round_, float)


def free(x, y, more=0., slope=True, road=9.5):
    if hypot(x / 300, y / 255) > .97: return False
    if near_road.query((x, y))[0] < road + more or near_ring.query((x, y))[0] < 10 + more: return False
    if (np.hypot(round_[:, 0] - x, round_[:, 1] - y) < round_[:, 2] + more).any(): return False
    a, b, c, d = plan['rink']
    if hypot((x - a) / (c + 3 + more), (y - b) / (d + 3 + more)) < 1: return False
    for q in plan['slopes'] if slope else ():
        c, d = cos(radians(q['deg'])), sin(radians(q['deg'])); u = q['lip'] - (x * c + y * d)
        if abs(y * c - x * d) < q['wide'] / 2 + 3 + more and -62 < u < q['foot'] + 3: return False
    return True


# ---- Piste discs on both sides of every run, and small signs. Never in the way: they stop nothing
for k, q in enumerate(roads):
    disc = small.marker(m, k); d = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]
    for i, at_m in enumerate(np.arange(14, d[-1] - 36, 21)):
        j = int(np.searchsorted(d, at_m)); t = q[min(j + 3, len(q) - 1)] - q[max(j - 3, 0)]; a = atan2(t[1], t[0]); e = 1 if i % 2 else -1; x, y = q[j, 0] - e * 7.6 * sin(a), q[j, 1] + e * 7.6 * cos(a)
        if near_road.query((x, y))[0] > 6.5 and (np.hypot(round_[:, 0] - x, round_[:, 1] - y) > np.minimum(round_[:, 2], 6.)).all(): put(disc, (x, y, ht(x, y)), a)
r = Random(12); boards = small.signs(m); jokes = small.jokes(m)


def near(x, y, more=0., road=10.5):
    """The free place closest to where it should go."""
    for d in np.arange(0, 60, 1.5):
        for k in range(16):
            u, v = x + d * cos(tau * k / 16), y + d * sin(tau * k / 16)
            if free(u, v, more, True, road): round_.resize((len(round_) + 1, 3), refcheck=False); round_[-1] = (u, v, 3.5); return u, v
    raise RuntimeError('no room near %s %s' % (x, y))


def facing(me, x, y, to, more=0., tilt=0.): u, v = near(x, y, more); return put(me, (u, v, ht(u, v)), atan2(to[1] - v, to[0] - u) + pi / 2 + tilt)


for n, x, y, to in (('Sign hotel', 128, -28, (90, -10)), ('Sign heating', 176, 14, (130, 20)), ('Sign rink', -52, -30, (-20, -40)), ('Sign record', 84, 104, (50, 80)), ('Sign sneeze', -92, 46, (-60, 20)), ('Sign sneeze', 34, -132, (30, -90)), ('Sign sneeze', 118, 60, (80, 40)), ('Sign slope', -18, 118, (0, 70)), ('Sign last ski', -96, -108, (-60, -70)), ('Sign level', 46, 36, (10, 20)), ('Sign tank', -40, 40, (-80, 60)), ('Sign school', 88, 78, (50, 50)), ('Sign mogul', -196, -30, (-150, -30))): facing(boards[n], x, y, to)
facing(jokes['Frozen bar'], -62, -46, (-30, -60), 1.5, -pi / 2); facing(jokes['Soup dog'], -70, -52, (-40, -40), 0, -pi / 2); facing(jokes['Soup dog'], 120, 96, (90, 60), 0, -pi / 2)
for n, spots in (('Skis in the snow', ((-128, 52), (96, 122), (60, -98), (-60, -160), (205, 60), (-20, 170))), ('Sledge', ((-104, 60), (128, -88), (-38, -96), (90, 170))), ('Snowballs', ((-52, 32), (52, -34), (-110, -64), (140, 78), (-150, 78))), ('Surfer in the snow', ((-24, 96), (100, -92), (-140, -120), (190, 100), (-190, 60)))):
    for x, y in spots: facing(jokes[n], x, y, (r.uniform(-90, 90), r.uniform(-90, 90)))
x, y, a, d = plan['rink']; ice = ht(x, y) + .04; goal = jokes['Hockey goal']; put(goal, (x - a * .8, y, ice), 0.); put(goal, (x + a * .8, y, ice), pi)
snow = [jokes['Snow heap %d' % k] for k in range(3)]; n = 0
for _ in range(2600):
    x, y = r.uniform(X0, X1), r.uniform(Y0, Y1)
    if n < 90 and free(x, y, .5): up = V((ht(x - 2, y) - ht(x + 2, y), ht(x, y - 2) - ht(x, y + 2), 4.)).to_track_quat('Z', 'Y'); put(snow[r.randrange(3)], (x, y, ht(x, y) - .04), 0, '06', r.uniform(.7, 1.3), (up.to_matrix().to_4x4() @ rot('Z', r.uniform(0, 360))).to_euler()); n += 1
# Metre boards along the landing of the ski jump
q = next(q for q in plan['slopes'] if 'Ski' in q['name']); c, d = cos(radians(q['deg'])), sin(radians(q['deg']))
for k, far_ in enumerate((20, 40, 60, 80)):
    me = small.metre(m, str(far_), [BLUE, BLUE, 'd9412f', 'd9412f'][k])
    for e in (-1, 1): v = e * (q['wide'] / 2 + 2); u = q['lip'] - far_; x, y = u * c - v * d, u * d + v * c; put(me, (x, y, ht(x, y)), radians(q['deg']))
put(small.tracks(m, ht, plan, lambda x, y, k: free(x, y, k - 3, True, 8.5)), (0, 0, 0))

# ---- Trees. Big ones only behind the rim, where nobody can drive. Young ones inside bend out of the way
with bpy.data.libraries.load(str(HERE / 'plants/Snow.blend')) as (have, want): want.meshes = [k for k in have.meshes if k.endswith('_LOD0')]
wood = {me.name.rsplit('_LOD', 1)[0]: me for me in want.meshes}; big = [wood[k] for k in sorted(wood) if k.startswith('Snowfir')]; young = [wood[k] for k in sorted(wood) if k.startswith('Youngfir')]
SIGHTS = []                                                              # x, y, radius: houses and what has to stay in view


def beyond(x, y):
    """Height of the snow outside the ground's edge, the same as the far snow's."""
    if X0 <= x <= X1 and Y0 <= y <= Y1: return ht(x, y)
    l = hypot(x, y); k = min(abs((X1 if x > 0 else X0) / x) if x else 9, abs((Y1 if y > 0 else Y0) / y) if y else 9); u, v = x * k, y * k; return far.height(x, y, u, v, l * (1 - k), ht)


def scenery(parts, x, y, turn=0., sink=1., size=1., radius=12.):
    z = min(beyond(x + radius * .5 * cos(q), y + radius * .5 * sin(q)) for q in np.linspace(0, tau, 8)) - sink; SIGHTS.append((x, y, radius)); return [put(me, (x, y, z), turn, '09', size) for me in parts.values()]


scenery(far.hotel(m), 352, -30, 0., -1.5, 1., 30)
kinds = [far.chalet(m, k) for k in range(3)]; scenery(far.church(m), 318, -262, radians(-40), .5, 1., 16)
for i, (x, y) in enumerate(((290, -238), (304, -226), (276, -262), (296, -270), (334, -240), (340, -272), (312, -292), (262, -284), (352, -218), (330, -204), (358, -250), (286, -302), (-318, 214), (-300, 236), (-330, 188), (-304, -214), (-286, -236), (-326, -196))): scenery(kinds[i % 3], x, y, atan2(-y, -x) + pi / 2 + r.uniform(-.3, .3), .6, 1.15, 9)
q = next(q for q in plan['slopes'] if 'Ski' in q['name']); scenery(far.judges(m), 292 * cos(radians(73)), 280 * sin(radians(73)), radians(180 + 215), 0., 1.2, 9)
for me in far.mountains(m, plan, ht).values(): put(me, (0, 0, 0), 0., '09')
put(far.rim(m, plan, ht), (0, 0, 0), 0., '09')
puffs = [far.cloud(m, k) for k in range(2)]
for k, (deg, dist, up, size) in enumerate(((35, 1500, 430, 1.7), (80, 1350, 360, 1.3), (118, 1600, 470, 2.), (160, 1500, 390, 1.5), (222, 1450, 420, 1.6), (300, 1500, 450, 1.9), (338, 1400, 370, 1.4))): put(puffs[k % 2], (dist * cos(radians(deg)), dist * sin(radians(deg)), up), radians(deg + 90), '09', size)
trees = 0
clump = lambda x, y: sin(x * .031 + 1.7 * sin(y * .023)) + sin(y * .037 + 1.3 * sin(x * .019 + 2)) + .6 * sin(x * .09) * sin(y * .083)
for _ in range(30000):
    a, k = r.uniform(0, tau), 1.045 + r.random() ** 1.5 * .95; x, y = 300 * k * cos(a), 255 * k * sin(a)
    if trees >= 1400 or clump(x, y) < r.uniform(.1, .9) or any(hypot(x - u, y - v) < w for u, v, w in SIGHTS): continue
    if any(abs((x - p) * sin(b) - (y - q) * cos(b)) < 11 and (x - p) * cos(b) + (y - q) * sin(b) < 6 for p, q, t, _ in plan['stations'] for b in (radians(t),) if hypot(x - p, y - q) < 260): continue      # the gondolas' lane
    p, q, t, _ = plan['race_out']; b = radians(t); u, v = (x - p) * cos(b) + (y - q) * sin(b), -(x - p) * sin(b) + (y - q) * cos(b)
    if u > -95 and abs(v) < 34 + max(0, u) * .2: continue
    p, q, t = plan['race_in'][:3]
    if hypot(x - p, y - q) < 24 or hypot(x - plan['snowman'][0], y - plan['snowman'][1]) < 26: continue
    if x > 300 and -70 < y < 12 and x < 352: continue
    SIGHTS.append((x, y, 3.1)); put(big[r.choice((0, 0, 1, 1, 2))], (x, y, beyond(x, y) - .15), r.uniform(0, tau), '05', r.uniform(.8, 1.3)); trees += 1
small_ones = 0
for _ in range(9000):
    x, y = r.uniform(-295, 295), r.uniform(-250, 250)
    if small_ones < 210 and clump(x * 1.7, y * 1.7) > .55 and free(x, y, 1.5): put(young[r.randrange(3)], (x, y, ht(x, y) - .05), r.uniform(0, tau), '05', r.uniform(.8, 1.35)); small_ones += 1
for me in list(bpy.data.meshes):
    if me.users == 0: bpy.data.meshes.remove(me)
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
seen = [o for o in s.objects if o.type == 'MESH' and not o.data.name.endswith(' Solid')]; tri = lambda me: sum(len(p.vertices) - 2 for p in me.polygons)
print('LOOK', len(seen), 'parts of', len({o.data.name for o in seen}), 'models,', trees, 'trees,', small_ones, 'young ones,', round(sum(tri(me) for me in {o.data for o in seen if '_LOD' not in o.data.name}) / 1e3), 'k triangles in different models,', round(OUT.stat().st_size / 1e6, 1), 'MB')
