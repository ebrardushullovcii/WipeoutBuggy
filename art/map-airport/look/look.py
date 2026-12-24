"""The finished look, on top of the plain map.

  python source/land.py && python source/shapes.py && python look/paint.py
  blender -b --factory-startup --python-exit-code 1 -P source/build.py          the plain map, as before
  blender -b map-airport.blend --python-exit-code 1 -P look/look.py             the look on top, saved into the same file. Plain Python with bpy works too

Nothing here moves a road, a ramp, a belt or a tower square, and nothing here stops a car. What was solid keeps its exact shape and
only gets new colours. Everything reads its place from work/map.json, so after a change of the layout the same commands put the look
where it belongs. It can run twice: what it added before goes away first."""
import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'source')]; os.chdir(HERE.parent)
from tools import *
import design, pieces, skins
if not bpy.data.filepath or Path(bpy.data.filepath).name != 'map-airport.blend': bpy.ops.wm.open_mainfile(filepath=str(Path('map-airport.blend').resolve()))
s = bpy.context.scene; db = bpy.data; plan = json.loads(Path('work/map.json').read_text()); X0, X1, Y0, Y1 = plan['extent']; land = np.load('work/map.npz'); Z = land['z'].astype(float); L = Land(Z, X0, Y0); rng = np.random.default_rng(12); col = {c.name[:2]: c for c in s.collection.children}
for o in [o for o in db.objects if o.get('look')]: db.objects.remove(o)
db.orphans_purge(do_recursive=True)
for m in db.materials:                                                                       # materials are made new each time, so a change of a number arrives
    if m.name in ('Airfield', 'Far fields', *(k[0] for k in KINDS.values())): m.name = 'old'
ht = L.z; PROPS, FLAT = col['07'], col['09']                                                # the game draws what's in 09 without a shadow: flat paint, small things and the skyline


def put(name, me, p, ang=0., c=PROPS, size=1.):
    o = db.objects.new(name, me); c.objects.link(o); o.location = p; o.rotation_euler.z = radians(ang); o.scale = (size,) * 3; o['look'] = 1; o['solid'] = 0; o.visible_shadow = c != FLAT; return o


P = pieces.everything(); made = {}


def piece(name, x, y, ang=0., z=None, c=PROPS, up=0., size=1.):
    if name not in made: made[name] = mesh(name + ' • float', P[name]())
    return put(name, made[name], (x, y, (ht(x, y) if z is None else z) + up), ang, c, size)


# ---- The ground: the plain colours move to a second layer, which tells the game how the car grips there. Dye only paints
g = db.objects['Airport • ground'].data; n = len(g.vertices)
if 'Kind' not in g.color_attributes:
    a = np.empty(n * 4, 'f'); g.color_attributes['Dye'].data.foreach_get('color', a); k = g.color_attributes.new(name='Kind', type='BYTE_COLOR', domain='POINT'); k.data.foreach_set('color', a)
C = np.load('work/paint.npz')['rgb'].reshape(-1, 3); g.color_attributes['Dye'].data.foreach_set('color', np.c_[C ** 2.2, np.ones(n)].astype('f').ravel()); g.color_attributes.active_color = g.color_attributes['Dye']; g.color_attributes.render_color_index = g.color_attributes.find('Dye'); g.materials.clear(); g.materials.append(db.materials.get('Airfield') or painted('Airfield', .4, .74, 0, .04))
# ---- The plain shapes that were only there to be seen make room
GONE = ('Hall roof', 'Curtain', 'Button plate', 'Button sign', 'Tower top', 'Departure board', 'Plane fin', 'Belt ', 'Berth', 'Foundation', 'Wayfinder', 'Spring • landing')
for o in list(db.objects):
    if o.type == 'MESH' and o.name.startswith(GONE) and not o.get('look') and not o.get('solid'): db.objects.remove(o)


db.orphans_purge(do_recursive=True)


# ---- What stops a car keeps every surface exactly where it was. Faces are only cut into smaller ones on the same plane, to hold more colours
def slices(Q, axis, stops):
    """Cuts a flat shape in space where p . axis passes each stop. Gives (which slice, points)."""
    out = [(0, Q)]
    for k, c in enumerate(stops):
        new = []
        for i, R in out:
            if i < k: new.append((i, R)); continue
            lo, hi = [], []
            for j in range(len(R)):
                p, q = R[j - 1], R[j]; d, e = p.dot(axis) - c, q.dot(axis) - c
                if (d < -1e-6 and e > 1e-6) or (d > 1e-6 and e < -1e-6): m = p.lerp(q, d / (d - e)); lo.append(m); hi.append(m)
                if e <= 1e-6: lo.append(q)
                if e >= -1e-6: hi.append(q)
            if len(lo) > 2 and any(p.dot(axis) < c - 1e-5 for p in lo): new.append((k, lo))
            if len(hi) > 2 and any(p.dot(axis) > c + 1e-5 for p in hi): new.append((k + 1, hi))
        out = new
    return out


def repaint(name, colour, kind='paint'):
    """colour(points of a face, its normal) gives [(points, colour)]."""
    old = db.meshes.get(name)
    if not old: raise RuntimeError('no plain shape called ' + name)
    b = Batch(3)
    for f in old.polygons:
        Q = [old.vertices[i].co.copy() for i in f.vertices]
        for R, c in colour(Q, f.normal.copy()): b.add(R, [list(range(len(R)))], c, False, None, .015)
    new = mesh('new', {kind: b}); [setattr(o, 'data', new) for o in db.objects if o.type == 'MESH' and o.data == old]; db.meshes.remove(old); new.name = name


ZUP = V((0, 0, 1)); plain = lambda c: (lambda Q, n: [(Q, c)]); middle_ = lambda Q: sum(Q, V()) / len(Q)
def stripes(stops, cols): return lambda Q, n: [(R, cols[i]) for i, R in slices(Q, ZUP, stops)]


def carousel(Q, n):
    """The kickers are baggage carousels: a kerb, black rubber plates and an orange hub."""
    m = middle_(Q); r = hypot(m.x, m.y); k = int(floor(degrees(atan2(m.y, m.x)) % 360 / 10 + 1e-6))
    if len(Q) > 4: return [(R, YELLOW if (i + j) % 2 else NIGHT) for i, A in slices(Q, V((1, 0, 0)), [0]) for j, R in slices(A, V((0, 1, 0)), [0])]
    if r > 11.9: return [(Q, 'c9c3cf')]
    if r > 10.9: return [(Q, YELLOW if k % 2 else NIGHT)]
    if r > 6.6: return [(Q, ('3a3e4e', '4d5267')[k % 2])]
    return [(Q, (ORANGE, CREAM)[k // 2 % 2])]


def engine(Q, n):
    if abs(n.z) > .9 and middle_(Q).z > 12.3:                                                # the fan
        out = [(0, Q)]
        for j in range(8): a = pi * j / 8; out = [(i + q, R) for i, A in out for q, R in slices(A, V((cos(a), sin(a), 0)), [0])]
        return [(R, ('2b3548', '6d8494', NIGHT)[int((degrees(atan2(middle_(R).y, middle_(R).x)) % 360) // 22.5) % 3 % 2 + (0)]) for i, R in out]
    if abs(n.z) > .9: return [(Q, CREAM if middle_(Q).z > 6 else '4a5264')]
    return [(R, (NIGHT, ORANGE, CREAM, CREAM, DEEP, CREAM, 'c5d0d4')[i]) for i, R in slices(Q, ZUP, [.8, 2.2, 4.2, 6.6, 9.4, 10.6])] if middle_(Q).z < 12 else [(Q, 'c5d0d4')]


repaint('Kicker', carousel); repaint('Test engine', engine); repaint('Engine post', plain(STEEL)); repaint('Hall post', stripes([1.2, 5.6, 6.8], [STEEL, CREAM, YELLOW, CREAM])); repaint('Board post', stripes([1.1], [DEEP, CREAM])); repaint('Race post', stripes([1.6, 14.2], [NIGHT, CREAM, NIGHT])); repaint('Arch • gate', plain(YELLOW))
repaint('Control tower', stripes([.9, 5, 8.5, 13.5, 17, 22, 25.5], [STEEL, CREAM, DEEP, CREAM, DEEP, CREAM, ORANGE, CREAM])); repaint('LOCK • rising barrier', lambda Q, n: [(R, CORAL if i % 2 else CREAM) for i, R in slices(Q, V((0, 1, .8)), np.arange(-9, 14, 2.))])
for n_ in ('Garage wall', 'Garage frame', 'Tank base'): repaint(n_, plain('c9b8a8'))         # the real tank stands there in the game
# ---- Paint on the ground
flat = lambda name, coat, kind='floor': put(name, coat.mesh(name + ' • float', kind), (0, 0, 0), 0, FLAT)
flat('Runway paint', skins.runway(L, plan)); flat('Taxiway paint', skins.taxiways(L, plan)); flat('Button rings', skins.button_rings(L, plan)); flat('Aircraft stands', skins.stands(L, plan)); flat('Boarding stairs paint', skins.stairs(L, plan), 'paint'); flat('Odd spots', skins.odd_spots(L, plan))
for name, c in skins.belts(L, plan): flat('Belt ' + name, c, 'rubber')
for i, (q, word) in enumerate(zip(plan['piers'], ('LOST', 'LUGGAGE', "INT'L"))): c, gl = skins.terminal(L, q, word, i); flat('Terminal %d frame' % (i + 1), c, 'paint'); flat('Terminal %d glass' % (i + 1), gl, 'glass')
for i, q in enumerate(plan['cases']): flat('Giant suitcase %d' % (i + 1), skins.suitcase(L, q, i))
for i, (x, y, deg, top) in enumerate(plan['planes']):
    v = skins.LIVERY[i]; flat('Parked plane %d' % (i + 1), skins.plane_skin(L, frame(x, y, deg), *design.PLANE, v)); put('Plane tail %d' % (i + 1), mesh('Plane tail %d • float' % (i + 1), pieces.tail(design.PLANE[0], design.PLANE[2], v)), (x, y, top - design.PLANE[2]), deg)
# ---- Flight 9: the same place, name and origin as before, because the game moves this mesh along the runway
F = plan['flight9']; l, span, h = F[3:6]; u = np.arange(-l / 2 - 6, l / 2 + 6.1); v = np.arange(-span / 2 - 1, span / 2 + 1.1); U, W_ = np.meshgrid(u, v); own = Land(np.maximum(design.plane(U, W_, l, span, h), -1.6), u[0], v[0]); q = skins.LIVERY[4]; skin = skins.plane_skin(own, lambda a, b: (a, b), l, span, h, q, True, True); body = skin.mesh('skin', 'floor'); fin = mesh('fin', pieces.tail(l, h, q)); a, b = put('Flight 9 look', fin, (0, 0, 0)), put('skin', body, (0, 0, 0))
with bpy.context.temp_override(active_object=a, object=a, selected_editable_objects=[a, b], selected_objects=[a, b]): bpy.ops.object.join()
o = db.objects['Flight 9 • float']; old = o.data; o.data = a.data; db.objects.remove(a); db.meshes.remove(old); o.data.name = 'Flight 9 • float'
# ---- Pieces with a place of their own
for i, (x, y, t, z) in enumerate(plan['halls']):
    c_, s_ = cos(radians(t)), sin(radians(t)); piece('Hall roof ' + 'ABCD'[i], x, y, t, z); piece('Curtain', x + 11.4 * c_, y + 11.4 * s_, t, z)
for b in plan['belts']: x, y, z = b['button']; piece('Button balloon', x, y, degrees(atan2(-y, -x)), z)
x, y, z = plan['tower']; piece('Tower top', x, y, 0, z); piece('Tower foot', x, y, 0, z); x, y, t, z = plan['board']; piece('Departure board', x, y, t, z)
x, y, z = plan['engine']; way = degrees(atan2(plan['catch'][1] - y, plan['catch'][0] - x)); e = frame(x, y, way); piece('Engine test sign', *e(-26, 0), way, z); x, y, t, z = plan['race_out']; piece('Security sign', x, y, t, z); x, y, t, z = plan['race_in']; piece('Arrivals sign', x, y, t, z)
# ---- Smaller things. They stand beside the ways, never on them, and well away from every ramp, button, tower square, loot and landing place
roads = [Way(q) for q in plan['roads']]; line = np.vstack([w.q for w in roads]); W = plan['runway']; ex, ey, _ = plan['engine']; cx, cy, _ = plan['catch']; LANE = design.LANE
spots = [(q[0], q[1], 16.) for q in plan['kickers']] + [(*b['button'][:2], 9.) for b in plan['belts']] + [(q[1], q[2], 8.) for q in plan['sites']] + [(q[0], q[1], 6.) for q in plan['resets']] + [(q[1], q[2], 7.) for q in plan['loot']] + [(cx, cy, 16.), (ex, ey, 14.), (plan['stairs'][0], plan['stairs'][1] - 16, 26.)] + [(q[0], q[1], 27.) for q in plan['planes']]
spots += [(*frame(*q[:3])(u, 0), 24.) for q in plan['piers'] for u in range(-44, 45, 11)] + [(q[0], q[1], 24.) for q in plan['cases']]; used = []


def free(x, y, r=1.5, road=12.5):
    u, v = design.local(x, y, cx, cy, degrees(atan2(cy - ey, cx - ex))); far = (np.hypot(x / design.OVAL[0], y / design.OVAL[1]) - 1) * min(design.OVAL)
    return np.min(np.hypot(line[:, 0] - x, line[:, 1] - y)) > road + r and not (abs(y - W['y']) < W['half'] + r + 1 and abs(x) < 272) and all(hypot(x - a, y - b) > c + r for a, b, c in spots + used) and not (-14 < u < LANE[0] and abs(v) < LANE[1] / 2 + r) and hypot(x, y) > 28 and far < 20 and not (abs(x) < 14 and abs(y) < 62)


def near(name, x, y, ang, r=1.5, reach=0., c=PROPS, tries=40, road=12.5):
    """The first free place round a wish. Nothing at all if there is none, so a new layout never gets something in its way."""
    for k in range(tries):
        a, d = k * 2.4, reach * sqrt(k / tries); p = (x + d * cos(a), y + d * sin(a))
        if free(*p, r, road): used.append((*p, r)); return piece(name, *p, ang, c=c)


for i, w in enumerate(roads):                                                                # signs beside the ways: names first, then the jokes
    a = .30 * w.length; e = 1 if i % 2 else -1; t = lambda a: degrees(atan2(w(a + 1, 0)[1] - w(a - 1, 0)[1], w(a + 1, 0)[0] - w(a - 1, 0)[0])); (lambda o: o and setattr(o.location, 'z', o.location.z + .45))(near('Way sign %d' % i, *w(w.length - 24, 14 * e), t(w.length - 24), 2.5, 12)); near('Poster %d' % i, *w(a, 17 * e), t(a) + 180 - 18 * e, 4, 14, road=11); a = .62 * w.length; near('Poster %d' % (i + 4), *w(a, -17 * e), t(a) + 18 * e, 4, 14, road=11)
for x in np.arange(-252, 253, 28.):                                                          # lamps along the runway
    for e in (-1, 1):
        y = W['y'] + e * (W['half'] + 1.3)
        if np.min(np.hypot(line[:, 0] - x, line[:, 1] - y)) > 13: piece('Runway lamp', x, y, c=FLAT)
for x, y, t in ((-272, -108, 20), (268, -112, 160), (30, -104, 95), (-120, 142, 60), (190, 20, 200)): near('Windsock', x, y, t, 1.5, 22)
for x, y, t in ((-90, 128, 20), (92, 128, 170), (-226, 100, 75), (188, -196, 250), (-30, 118, 185)): near('Baggage train', x, y, t, 8, 24)
for i, (x, y, t) in enumerate(((-34, 104, -90), (24, 104, -90), (-24, 118, -60), (232, 128, 200), (-222, 152, -80), (-182, -196, 30), (128, -236, 100), (60, 140, -100))): near('Seat row', x, y, t, 3, 16)
for k in range(54):                                                                          # bags wherever people have waited
    a = plan['halls'][k % 4] if k < 28 else plan['board'] if k < 38 else plan['stairs'] if k < 44 else plan['planes'][k % 4]; r = rng.uniform(17, 42); t = rng.uniform(0, tau); near('Bags %d' % (k % 4) if k % 7 else 'Trolley', a[0] + r * cos(t), a[1] + r * sin(t), rng.uniform(0, 360), 1.6, 9, FLAT)
for x, y in [(h + k * 11, W['y'] + e * (W['half'] + 3)) for h in W['humps'] for k in (-1, 1) for e in (-1, 1)] + [frame(*plan['stairs'][:3])(u, v) for u in (-30, -18, -6) for v in (-14.5, 14.5)]: (lambda ok: ok and piece('Cone', x, y, rng.uniform(0, 90), c=FLAT))(np.min(np.hypot(line[:, 0] - x, line[:, 1] - y)) > 12.5)
near('Water kiosk', 30, 236, -90, 5, 20); near('Lamp', -60, 108, 90, 1, 10); near('Lamp', 48, 108, 90, 1, 10)
exec(compile((HERE / 'beyond.py').read_text(encoding='utf8'), 'beyond.py', 'exec'))
exec(compile((HERE / 'garden.py').read_text(encoding='utf8'), 'garden.py', 'exec'))
for m in list(db.meshes):
    if not m.users: db.meshes.remove(m)
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(Path(os.getenv('SAVE', 'map-airport.blend')).resolve()), compress=True)
A = [o for o in db.objects if o.type == 'MESH' and not o.hide_render]; T = {m: sum(len(p.vertices) - 2 for p in m.polygons) for m in {o.data for o in A}}; print('MAP saved:', len(A), 'things of', len(T), 'kinds,', sum(T.values()), 'triangles to load,', sum(T[o.data] for o in A), 'on the map'); [print('  %7d x %-4d %s' % (T[m], sum(o.data == m for o in A), m.name)) for m in sorted(T, key=T.get)[::-1][:24]]
