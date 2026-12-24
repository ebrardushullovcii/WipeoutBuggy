"""Abandon Ship's finished look, put on top of the plain race: down through a cruise ship that is sinking, and nobody aboard makes a fuss about it.

The game's export calls place() (Game/Tools/races/AbandonShip.json, "pieces"), look/photo.py calls it for pictures. It only works in memory, race-ship.blend stays plain.
Everything finds its place through source/route.py and source/rooms.py, so after a change of the layout nothing here has to be moved by hand.
Track, jumps and collision aren't touched: the floors and walls that stop a car only get new colours, and everything else is only to look at. look/check.py proves it."""
import json, sys
from math import *
from pathlib import Path
import bpy, numpy as np
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree
HERE = Path(__file__).resolve().parent
for folder in (HERE, HERE.parent / 'source'):
    if str(folder) not in sys.path: sys.path.insert(0, str(folder))
import ship_kit as k, things as T
from things import Piece, at as put_at, white, cream, navy, teal, aqua, coral, gold, wood, pink, orange, STEEL, STEEL_DARK, RED, PLANK, PLANK_DARK, INK, FOAM, STRAW
from route import *
import rooms
db = bpy.data
def hexa(c): return np.array(list(bytes.fromhex(c))) / 255. if isinstance(c, str) else np.asarray(c, float)
def blend(a, b, t): t = np.clip(np.asarray(t, float), 0, 1); return hexa(a) + (hexa(b) - hexa(a)) * (t[..., None] if t.ndim else t)
def over(c, tone, t): return c + (hexa(tone) - c) * np.clip(np.asarray(t, float), 0, 1)[..., None]
def waves(x, y, size, seed):
    """Soft blotches between about -1 and 1, the same on every computer."""
    g = np.random.default_rng(seed); out = 0
    for i in range(6): a, f, p = g.uniform(0, tau), tau / size * g.uniform(.6, 1.6), g.uniform(0, tau, 2); out = out + np.sin((x * cos(a) + y * sin(a)) * f + p[0] + 1.3 * np.sin((y * cos(a) - x * sin(a)) * f * .7 + p[1]))
    return out / 2.6
def points(me): q = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', q); return q.reshape(-1, 3).astype(float)
def faces(me):
    """Middle of every face, and for every corner the face it belongs to."""
    n = len(me.polygons); m = np.empty(n * 3, 'f'); me.polygons.foreach_get('center', m); q = np.empty(n, 'i'); me.polygons.foreach_get('loop_total', q); return m.reshape(-1, 3).astype(float), np.repeat(np.arange(n), q)
def paint(me, rgb, kind=False):
    """One colour per point, or per corner. Colours are as in a hex code. Ground keeps its plain ones in a layer called Kind, because the game reads from them what the car drives on."""
    dye = me.color_attributes['Dye']; corner = len(rgb) == len(me.loops) != len(me.vertices)
    if kind: raw = np.empty(len(dye.data) * 4, 'f'); dye.data.foreach_get('color', raw); me.color_attributes.new('Kind', dye.data_type, dye.domain).data.foreach_set('color', raw); dye = me.color_attributes['Dye']
    if corner: me.color_attributes.remove(dye); dye = me.color_attributes.new('Dye', 'BYTE_COLOR', 'CORNER')
    dye.data.foreach_set('color', np.c_[np.clip(rgb, 0, 1) ** 2.2, np.ones(len(rgb))].astype('f').ravel()); me.color_attributes.active_color = me.color_attributes['Dye']; me.color_attributes.render_color_index = me.color_attributes.find('Dye'); me.update()


yaw = lambda p: float(line(float(p))[2]) - pi / 2                          # turns local +Y into the way forward
def at_(p, u=0., h=0.): x, y, z = cross(float(p), float(u)); return V((float(x), float(y), float(z) + h))
def cut_at(i, l, u=0., h=0.): return V([float(v) for v in short(i, l, u)]) + V((0, 0, h))
def ahead(p, d=1.): t = float(line(float(p))[2]); return V((cos(t), sin(t), 0)) * d
def right(p, d=1.): t = float(line(float(p))[2]); return V((sin(t), -cos(t), 0)) * d
ROOMS = [('deck', -99., INSIDE[0]), ('kitchen', INSIDE[0], J[0] + 8), ('ballroom', J[0] + 8, at(8)), ('cabins', at(8), J[1] + 9), ('stairs', J[1] + 9, SLIDE[0] - 1), ('slide', SLIDE[0] - 1, SLIDE[1] + 27), ('cars', SLIDE[1] + 27, J[3] + 5), ('beach', J[3] + 5, at(19) + 30), ('field', at(19) + 30, 9999.)]
def room(a):
    """Which room a station is in, as a number from ROOMS."""
    return np.clip(np.searchsorted([q[1] for q in ROOMS], np.asarray(a, float), 'right') - 1, 0, len(ROOMS) - 1)
NUMBER = {q[0]: i for i, q in enumerate(ROOMS)}
MID = float(line(J[3])[1]); STERN, BOW = -56., float(line(J[3])[0]) + 3.5    # the hull, as in source/build.py


class Stage:
    def __init__(s, picture=False):
        s.picture = picture; s.cols = {int(c.name[:2]): c for c in bpy.context.scene.collection.children}; k.materials(); me = db.meshes['Headlands • ground']; q = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', q)
        s.ground = BVHTree.FromPolygons(points(me).tolist(), q.reshape(-1, 3).tolist(), all_triangles=True); s.made = {}; s.taken = []; s.walls = [Wall(r, part) for part in rooms.layers for r in part.walls()]; s.joins = [Wall(r, part) for part in rooms.layers for r in joins(part)]
    def ht(s, x, y): hit = s.ground.ray_cast(V((x, y, 900.)), V((0, 0, -1)))[0]; return hit.z if hit else 0.
    def put(s, me, c, at, turn=0., size=1., name=None):
        """Something to look at. It never stops a car."""
        o = db.objects.new(name or me.name, me); s.cols[c].objects.link(o); o.location = at; o.rotation_euler.z = turn; o.scale = (size,) * 3
        if c == 7: o['solid'] = 0
        return o
    def wear(s, name, me):
        """Every object with this plain shape gets the finished one. Only for things that aren't solid."""
        old = db.meshes[name]; old.name = name + ' plain'; me.name = name
        for o in bpy.context.scene.objects:
            if o.type == 'MESH' and o.data == old: assert not o.get('solid') and o.users_collection[0].name[:2] != '04', name; o.data = me
    def one(s, make, *a):
        """The same thing again shares its mesh."""
        q = (make.__name__, *a)
        if q not in s.made: s.made[q] = make(*a)
        return s.made[q]


def joins(part, most=5.):
    """Where the road's wall ends and a shortcut's begins, the plain walls leave a hole of 2 to 4 m. These are the pieces that fill them: from one end to the nearest one of another wall."""
    ends = [(i, tuple(r[e])) for i, r in enumerate(part.walls()) for e in (0, -1)]; out = []
    for n, (i, p) in enumerate(ends):
        for j, q in ends[n + 1:]:
            if i != j and .05 < hypot(p[0] - q[0], p[1] - q[1]) < most: out.append([p, q])
    return out
class Wall:
    """One stretch of wall: metres along it, and for each of them the foot, the top, the station of the road, and which way the room is."""
    def __init__(w, row, part):
        q = np.array(row); w.p = q[:, :2]; w.z, w.top, w.a = q[:, 2], q[:, 3], q[:, 4]; w.s = np.r_[0, np.cumsum(np.hypot(*np.diff(w.p, axis=0).T))]; w.long = w.s[-1]; d = np.gradient(w.p, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]
        far = [np.mean(part.height(*(w.p + n * e).T)[1]) for e in (1.2, -1.2)]; w.n = n if far[0] < far[1] else -n; w.hand = 1 if far[0] < far[1] else -1; w.cut = any(np.mean(c[2]) < np.mean(part.lanes(*w.p.T)[2]) - .3 for c in part.lanes(*w.p.T)[3])
    def at(w, s, h=0., off=0.):
        """Metres along, metres up from the floor (or down from the top if negative), metres into the room."""
        x, y, z, t, nx, ny = (np.interp(s, w.s, v) for v in (w.p[:, 0], w.p[:, 1], w.z, w.top, w.n[:, 0], w.n[:, 1])); return V((x + nx * off, y + ny * off, z + h if h >= 0 else t + h))
    def high(w, s): return float(np.interp(s, w.s, w.top) - np.interp(s, w.s, w.z))
    def frame(w, s, off=0., h=0.): p = w.at(s, h, off); n = (np.interp(s, w.s, w.n[:, 0]), np.interp(s, w.s, w.n[:, 1])); return p, atan2(n[0], -n[1])      # where a thing hangs, and how it's turned
    def parts(w, name):
        """The stretches of this wall that belong to a room."""
        on = room(w.a) == NUMBER[name]; i = np.flatnonzero(on)
        if not len(i): return []
        cutp = np.split(i, np.flatnonzero(np.diff(i) > 1) + 1); return [(w.s[q[0]], w.s[min(q[-1] + (q[-1] + 1 < len(w.s)), len(w.s) - 1)]) for q in cutp]
    def strip(w, b, s0, s1, h0, h1, c, off=.07):
        """A flat band on the wall. h1 as a string means so far below the top."""
        S = np.r_[s0, w.s[(w.s > s0 + .05) & (w.s < s1 - .05)], s1]; lo, hi = ([w.at(q, h if h >= 0 else max(w.high(q) + h, 0), off) for q in S] for h in (h0, h1)); n = len(S); b.add(lo + hi, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], c)


# ---------------------------------------------------------------- the walls, room by room
def walls(s):
    paint(me := db.meshes['Upper decks • walls'], np.tile(hexa('f4efe2'), (len(me.vertices), 1))); paint(me := db.meshes['Car deck • walls'], np.tile(hexa('e4e6e2'), (len(me.vertices), 1)))
    skins = {q[0]: Piece('Walls • ' + q[0]) for q in ROOMS[:7]}
    for w in s.walls:
        for name in skins:
            for s0, s1 in w.parts(name): globals()['wall_' + name](w, skins[name], s0, s1)
    for w in s.joins:                                                      # the holes between two walls get the same skin, with a plain wall behind it that you see from outside
        name = ROOMS[int(room(w.a[0]))][0]; b = skins[name]; q = [w.at(v, 0) for v in (0, w.long)]; t = [w.at(v, -1e-6) for v in (0, w.long)]; down = V((0, 0, -1)); f4 = [q[0] + down, q[1] + down, t[1], t[0]]
        for e in (1, -1): b.add(f4[::e], [(0, 1, 2, 3)], 'f4efe2')
        globals()['wall_' + name](w, b, 0., w.long)
    for name, b in skins.items():
        if b.f: s.put(b.mesh(), 7, (0, 0, 0))
def steps(s0, s1, want): n = max(1, round((s1 - s0) / want)); return np.linspace(s0, s1, n + 1)
def cap(w, b, s0, s1, c, wide=.32, up=.12):
    S = np.r_[s0, w.s[(w.s > s0 + .05) & (w.s < s1 - .05)], s1]; rows = [[w.at(q, -1e-6, e) + V((0, 0, z)) for q in S] for e, z in ((wide, -.3), (wide, up), (-wide, up), (-wide, -.3))]; b.rows(rows, c, False)
def wall_deck(w, b, s0, s1):
    w.strip(b, s0, s1, 0, -.01, white); w.strip(b, s0, s1, .5, .9, teal, .09); cap(w, b, s0, s1, wood); g = steps(s0, s1, 14)
    for q in (g[1:] + g[:-1]) / 2: p, t = w.frame(q, .1, w.high(q) * .5 + .2); k.life_ring(b, p, (cos(t), sin(t), 0), (0, 0, 1), .62, .16)
def wall_kitchen(w, b, s0, s1):
    g = steps(s0, s1, 1.25); w.strip(b, s0, s1, 0, .45, navy)
    for i, (p, q) in enumerate(zip(g, g[1:])):
        for j in range(3): w.strip(b, p, q, .45 + 1.2 * j, 1.65 + 1.2 * j, ('9fdcdc' if (i + j) % 2 else 'fffaf0'))
    w.strip(b, s0, s1, 4.05, 4.35, coral, .1); w.strip(b, s0, s1, 4.35, -.9, 'fff3dc'); w.strip(b, s0, s1, -.9, -.01, coral); cap(w, b, s0, s1, white)
def wall_ballroom(w, b, s0, s1):
    g = steps(s0, s1, 7.5); w.strip(b, s0, s1, 0, .8, '8a4f2a'); w.strip(b, s0, s1, .8, -.9, 'b7323f'); w.strip(b, s0, s1, .8, 1., gold, .1); w.strip(b, s0, s1, -.9, -.6, gold, .12); w.strip(b, s0, s1, -.6, -.01, cream); cap(w, b, s0, s1, gold)
    for i, (p, q) in enumerate(zip(g, g[1:])):
        o, t = w.frame(p); h = w.high(p); b.m = put_at(*o, t); b.box((0, -.2, h / 2 - .3), (1.1, .5, h - .5), cream, 0, .06); b.box((0, -.26, .5), (1.5, .7, 1.), gold, 0, .08); b.box((0, -.26, h - .9), (1.5, .7, .6), gold, 0, .08)
        o, t = w.frame((p + q) / 2); h = w.high((p + q) / 2); b.m = put_at(*o, t)
        if i % 2:                                                          # a tall window, and the sea a little higher than it should be
            T.arch(b, 1.75, h - 1.7, gold, -.1, z=1.15); T.arch(b, 1.5, h - 2.15, 'bdeaf6', -.14, z=1.35); lean = .22 * (1 if i % 4 == 1 else -1); b.add([(-1.5, -.17, 1.35), (1.5, -.17, 1.35), (1.5, -.17, 2.9 + lean), (.5, -.17, 2.8), (-.5, -.17, 3.), (-1.5, -.17, 2.9 - lean)], [tuple(range(6))], '2f8fc4'); [b.box((x, -.2, 1.35 + (h - 2.6) / 2), (.1, .08, h - 2.6), white, 0, .01) for x in (-.5, .5)]
            for e in (-1, 1): b.rows([[V((e * (2.6 - r * (.25 + .5 * (1 - z / (h - 1.4)) ** 2)) + .0, -.2 - .16 * (j % 2), .95 + z)) for j, r in enumerate(np.linspace(0, 2.4, 7))] for z in (0, (h - 1.4) * .35, (h - 1.4) * .6, h - 1.4)], 'ffd98a' if i % 4 == 1 else 'fff0d0', True)
        else:
            for x, z, a, c in ((0, 1.5, 4.6, .14), (0, h - 1.5, 4.6, .14)): b.box((x, -.12, z), (a, .1, c), gold, 0, .02)
            for x in (-2.3, 2.3): b.box((x, -.12, h / 2), (.14, .1, h - 3.), gold, 0, .02)
            b.box((0, -.2, h * .5), (.3, .3, 1.), gold, 0, .05); b.glow(lambda: [b.ball((x, -.5, h * .5 + .75), (.24, .24, .4), 'ffe2a0', 7, 4) for x in (-.5, .5)]); b.box((0, -.4, h * .5 + .2), (1.2, .1, .1), gold, 0, .02)
        b.m = Matrix()
def wall_cabins(w, b, s0, s1):
    g = steps(s0, s1, 1.); w.strip(b, s0, s1, 0, .55, navy)
    for i, (p, q) in enumerate(zip(g, g[1:])): w.strip(b, p, q, .55, -1.1, ('fff1d6' if i % 2 else 'ffd9c4'))
    w.strip(b, s0, s1, -1.1, -.01, teal); w.strip(b, s0, s1, -1.35, -1.1, gold, .1); w.strip(b, s0, s1, 1.9, 2.15, gold, .22); cap(w, b, s0, s1, white)
def wall_stairs(w, b, s0, s1):
    g = steps(s0, s1, 2.); w.strip(b, s0, s1, 0, .7, '8a4f2a'); w.strip(b, s0, s1, .7, -.9, 'cfe9e2'); w.strip(b, s0, s1, 1.2, 1.4, gold, .1); w.strip(b, s0, s1, -.9, -.01, navy); cap(w, b, s0, s1, gold)
def wall_slide(w, b, s0, s1):
    g = steps(s0, s1, 1.6); w.strip(b, s0, s1, 0, -.01, 'bdf0f2'); cap(w, b, s0, s1, coral, .42, .2)
    for i, (p, q) in enumerate(zip(g, g[1:])): m = (p + q) / 2; h = w.high(p); e = w.high(q); b.add([w.at(p, 0, .1), w.at(q, 0, .1), w.at(q, .7, .1), w.at(m, 1.25, .1), w.at(p, .7, .1)], [tuple(range(5))], '2fa4d6')
def wall_cars(w, b, s0, s1):
    g = steps(s0, s1, 1.5); w.strip(b, s0, s1, 0, .3, INK)
    for i, (p, q) in enumerate(zip(g, g[1:])): d = min(.7, w.long - q); b.add([w.at(p, .3, .08), w.at(q, .3, .08), w.at(min(q + .7, s1), 1.4, .08), w.at(min(p + .7, s1), 1.4, .08)], [(0, 1, 2, 3)], gold if i % 2 else INK)
    w.strip(b, s0, s1, 1.4, 4., '4a7a9c'); w.strip(b, s0, s1, 4., 4.35, gold, .1); w.strip(b, s0, s1, 4.35, -.01, 'eef0ec'); cap(w, b, s0, s1, STEEL_DARK); n = steps(s0, s1, 9)
    for q in n[1:-1]: o, t = w.frame(q); h = w.high(q); b.m = put_at(*o, t); b.box((0, -.16, h / 2), (.55, .4, h), STEEL, 0, .05); [b.ball((0, -.38, z), .1, STEEL_DARK, 6, 3) for z in np.arange(.8, h, 1.4)]; b.m = Matrix()


# ---------------------------------------------------------------- what stands along the walls
def along(s, name, things, cut=None, gap=1.2, start=2., seed=1, every=None):
    """Lines things up along the walls of a room. things: (mesh, how much wall it needs, metres into the room, turn, size)."""
    i = seed
    for w in s.walls:
        if cut is not None and w.cut != cut: continue
        for s0, s1 in w.parts(name):
            q = s0 + start
            while True:
                me, wide, off, turn, size = things[i % len(things)]
                if q + wide > s1 - 1.: break
                if any(w is v and q < e1 and q + wide > e0 for v, e0, e1 in s.taken): q += 2.; continue
                p, t = w.frame(q + wide / 2, off); s.put(me, 7, p - V((0, 0, .06 if off < .5 else .25)), t + turn, size); q += wide + (every or gap); i += 1
def furniture(s):
    o = s.one; q = [w for w in s.walls for s0, s1 in w.parts('ballroom') if s1 - s0 > 60]
    for n, w in enumerate(q[:2]):                                          # the band, on both sides of the dance floor
        s0, s1 = max(w.parts('ballroom'), key=lambda v: v[1] - v[0]); m = s0 + (s1 - s0) * (.62 if n else .3); s.taken.append((w, m - 7, m + 7)); s.put(o(T.bandstand), 7, *w.frame(m, .5)); s.put(o(T.quartet), 7, *w.frame(m, 1.7), .8)
    along(s, 'kitchen', [(o(T.stove), 6.8, .1, 0, 1), (o(T.plate_stack, 0), 5.6, .1, 0, 1), (o(T.fridge), 4., .1, 0, 1), (o(T.pan_rail), 10.4, .1, 0, 1), (o(T.plate_stack, 2), 5.6, .1, 0, 1), (o(T.sink), 10.6, .1, 0, 1), (o(T.plate_stack, 1), 5.6, .1, 0, 1), (o(T.menu), 7., .1, 0, 1)], False)
    along(s, 'kitchen', [(o(T.buffet_side, 0), 9.6, 1.5, 0, 1), (o(T.plate_stack, 1), 5.6, .1, 0, 1), (o(T.buffet_side, 1), 9.6, 1.5, 0, 1), (o(T.king_window), 10., .1, 0, 1), (o(T.plate_stack, 2), 5.6, .1, 0, 1)], True, seed=0)
    along(s, 'ballroom', [(o(T.table, 0), 5., 1.7, .4, .82), (o(T.champagne), 4.4, 1.9, 0, .8), (o(T.table, 1), 5., 1.7, 1.4, .82), (o(T.piano), 6., 2., 1.9, .72)], gap=6., every=9.)
    along(s, 'cabins', [(o(T.door, i), 4.2, .1, 0, 1) if i >= 0 else (o(T.trolley), 3., 1.1, .1, 1) for i in (0, 1, -1, 2, 3, 4, -1, 5)], False, gap=2.6)
    along(s, 'cabins', [(o(T.door, 1), 4.2, .1, 0, 1), (o(T.bed), 4.8, 1.95, pi / 2, .84), (o(T.door, 4), 4.2, .1, 0, 1), (o(T.bathtub), 4., 1.9, .5, 1.)], True, gap=2.2, seed=0)
    along(s, 'stairs', [(o(T.portrait, i), 6.6, .1, 0, 1.28) for i in range(6)], gap=2.6, seed=0)
    along(s, 'cars', [(o(T.parked, 0), 5., 1.5, pi / 2, 1.05), (o(T.leak, 0), 6.2, .1, 0, 1), (o(T.parked, 1), 5., 1.5, pi / 2, 1.05), (o(T.parked, 2), 5., 1.5, -pi / 2, 1.05), (o(T.pillar_sign, 'C7', 'BELOW SEA LEVEL'), 4.8, .1, 0, 1), (o(T.parked, 3), 5., 1.5, pi / 2, 1.05), (o(T.leak, 1), 6.2, .1, 0, 1), (o(T.parked, 5), 5., 1.5, pi / 2, 1.05), (o(T.parked, 4), 5., 1.5, -pi / 2, 1.05), (o(T.leak, 2), 6.2, .1, 0, 1)], gap=3.)


# ---------------------------------------------------------------- the roof: beams and lamps with open sky between them
def spots_of(a0, a1): return [(at_(p), yaw(p), float(shoulder(p)) + rooms.WALL, float(ceiling(p))) for p in np.arange(a0, a1, 6.)]
STYLE = dict(kitchen=(white, coral, STEEL), ballroom=(cream, gold, cream), cabins=(white, teal, white), stairs=(cream, navy, gold), cars=('4a7a9c', gold, '4a7a9c'))
def roof(s, name, kind, spots):
    """The same beams as in source/build.py, dressed for the room. The panels are a mesh of their own, because only they cast a shadow."""
    main, edge, foot = STYLE[kind]; b = Piece(name + ' • roof'); g = Piece(name + ' • lamps'); c = Piece(name + ' • ceiling')
    L = [Matrix.Translation((p.x, p.y, h)) @ Matrix.Rotation(t, 4, 'Z') for p, t, w, h in spots]
    for j, ((p, t, w, h), m) in enumerate(zip(spots, L)):
        b.m = m; b.box((0, 0, .75), (2 * w, .8, 1.2), main, 0, .05); b.box((0, 0, .1), (2 * w, 1., .22), edge, 0, .03)
        for e in (-1, 1): b.box((e * w, 0, -1.8), (.8, .8, 5.), foot, 0, .04); b.box((e * w, 0, -4.1), (1.1, 1.1, .5), edge, 0, .05); b.add([(e * (w - .4), -.2, 0), (e * (w - 3.2), -.2, 0), (e * (w - .4), -.2, -2.8)], [(0, 1, 2)], edge if kind != 'cars' else main); b.add([(e * (w - .4), .2, 0), (e * (w - 3.2), .2, 0), (e * (w - .4), .2, -2.8)], [(0, 1, 2)], edge if kind != 'cars' else main)
        if kind == 'ballroom': n = 9; b.rows([[V((x, y, -.05 - .0 * x)) for x in np.linspace(-w, w, n)] for y in (-.4, .4)], gold, False)
        b.m = Matrix(); g.m = m
        if kind == 'kitchen' and j % 2 == 0:
            for x in (-6.5, 6.5): g.pole((x, 0, 0), (x, 0, -1.), .06, INK, .06, 5); T.lathe(g, [(1.3, -1.9), (1.1, -1.35), (.3, -1.), (0, -.95)], 12, [coral, coral, white], (x, 0, 0)); g.glow(lambda: g.ball((x, 0, -1.85), (.75, .75, .3), 'fff0c0', 9, 4))
        elif kind == 'ballroom' and j % 2 == 0:
            for x in (-7.5, 7.5): g.pole((x, 0, 0), (x, 0, -1.3), .07, gold, .07, 5); T.lathe(g, [(.2, -1.9), (1.2, -1.6), (1.25, -1.45), (.2, -1.3)], 10, gold, (x, 0, 0)); g.glow(lambda: [g.ball((x + 1.1 * cos(a), 1.1 * sin(a), -1.15), (.16, .16, .32), 'ffdf8a', 6, 3) for a in [tau * i / 6 for i in range(6)]])
        elif kind == 'cabins' and j % 2 == 0: [g.box((x, 0, -.1), (4.4, 1.3, .3), gold, 0, .04) for x in (-6, 6)]; g.glow(lambda: [g.box((x, 0, -.24), (4., 1., .16), 'fff0c8', 0, .03) for x in (-6, 6)])
        elif kind == 'stairs' and j % 2 == 0: g.glow(lambda: [g.ball((x, 0, -.5), .55, 'fff0c8', 10, 6) for x in (-9, 0, 9)])
        elif kind == 'cars' and j % 2 == 0: [g.box((x, 0, -.08), (7., .7, .2), STEEL, 0, .03) for x in (-7, 7)]; g.glow(lambda: [g.box((x, 0, -.22), (6.6, .4, .16), 'eafbff', 0, .03) for x in (-7, 7)])
        g.m = Matrix()
        if j + 1 < len(spots) and (V(spots[j + 1][0]) - V(p)).length < 9:
            e = L[j + 1]; w1 = spots[j + 1][2]; two = lambda f: [[m @ V(f(q, w)), e @ V(f(q, w1))] for q in np.linspace(-1, 1, 13)]
            if kind == 'kitchen': [b.rows([[mm @ V((x + 1. * cos(a), 0, 2.4 + 1. * sin(a))) for a in [tau * i / 8 for i in range(8)]] for mm in (m, e)], STEEL if j % 2 else STEEL_DARK, True, True) for x in (-13, 13)]
            if kind == 'cars' and h - p.z > 14.2: [b.rows([[mm @ V((x + r * cos(a), 0, 1.7 + r + r * sin(a))) for a in [tau * i / 7 for i in range(7)]] for mm in (m, e)], c_, True, True) for x, r, c_ in ((-15, .5, coral), (-13.7, .32, white), (15, .5, teal), (13.7, .32, gold))]
            if j % 3 == 0:
                if kind == 'ballroom': rows = two(lambda q, w_: (q * w_, 0, 1.5 - 1.3 * abs(sin(q * pi * 1.5)))); [c.add([*rows[i], *rows[i + 1]], [(0, 1, 3, 2)], coral if i % 2 else 'fff3dc', True) for i in range(12)]
                else: c.rows(two(lambda q, w_: (q * w_, 0, 1.55)), dict(kitchen='fff3dc', cabins='d8f0ee', stairs='bfe3ee', cars='7d9bb0')[kind], False); [c.rows([[mm @ V((x_ * ww, 0, 1.75)) for x_ in (q0, q0 + .06)] for mm, ww in ((m, w), (e, w1))], edge, False) for q0 in (-.68, .62)]
    if f'{name} • roof' in db.meshes: s.wear(name + ' • roof', b.mesh()); s.wear(name + ' • lamps', g.mesh())
    if c.f: s.put(c.mesh(), 7, (0, 0, 0))
def roofs(s):
    roof(s, 'Kitchen', 'kitchen', spots_of(70, J[0] - 24)); roof(s, 'Ballroom', 'ballroom', spots_of(J[0] - 24, at(8))); roof(s, 'Cabins', 'cabins', spots_of(at(8), J[1] - 24)); roof(s, 'Stairwell', 'stairs', spots_of(J[1] - 24, SLIDE[0] - 4)); roof(s, 'Car deck', 'cars', spots_of(SLIDE[1] + 28, J[3] - 8))
    for i, name in enumerate(cut_names): roof(s, name, ('kitchen', 'cabins')[i], [(cut_at(i, l), yaw(cuts[i][0]), float(shortcut_width(i, l)) + 1 + rooms.WALL, max(float(deck(i, min(l + e, cutlen(i)))) for e in range(0, 40, 4)) + 13.2) for l in np.arange(58, cutlen(i) - 50, 6.)])


# ---------------------------------------------------------------- the floors
FLOOR = json.loads((HERE.parents[2] / 'Game/Tools/races/AbandonShip.json').read_text(encoding='utf8'))['floor']      # colours and sizes, the same ones the game's material draws with
def cedar(me, old, name):
    """Road and floor get paints of their own, so the game knows which pieces its material draws: Game/Tools/ship_floor.py."""
    if name not in db.materials: m = db.materials[old].copy(); m.name = name
    me.materials.clear(); me.materials.append(db.materials[name])
def ways(me, u, a, f):
    """What the game's material draws from: metres to the right of the road's middle and along it, and metres outside the kerb."""
    v = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', v)
    for name, p, q in (('Way', u, a), ('Edge', f, np.zeros(len(f)))): me.uv_layers.new(name=name).data.foreach_set('uv', np.c_[p, q][v].astype('f').ravel())
def lane(part, x, y): a, u, *_ = part.lanes(x, y); return u, a, np.abs(u) - racing(a)
def tones(what): return np.array([hexa(r[what]) for r in FLOOR['rooms']])
def dress(s, me, u, a, f, x, y):
    """Colours for faces. The game draws its own, much finer and only from the three numbers above. These are for pictures from Blender."""
    if not s.picture: return
    c_ = FLOOR['colours']; r = room(a); side = tones('floor')[r].copy(); plank = np.array([q.get('plank', 0) > 0 for q in FLOOR['rooms']])[r]; side *= (1 + plank * .05 * np.sin(np.floor(y) * 12.9 + np.floor(x / 5 + np.floor(y) * .37) * 7.1))[:, None]
    c = tones('road')[r].copy(); land = (r >= NUMBER['beach'])[:, None]; two = np.floor(a / 2.6) % 2 == 0; put = lambda on, tone: np.where(on[:, None], tone, c)
    c = put(f > -1.28, hexa(c_['white'])); c = put((f > -.9) & two, np.where(land, hexa(c_['kerb_ashore']), hexa(c_['kerb']))); c = put(f > .1, np.where(land, hexa(c_['white']), hexa(c_['rim']))); c = put(f > .36, side)
    m, face = faces(me); paint(me, c[face])
def floors(s):
    """The floor beside the road says which room you're in before any sign does. Under the road it has the road's own colours, so nothing shows where it comes through."""
    for i, part in enumerate(rooms.layers):
        for me in [m for m in db.meshes if m.name.startswith(('Upper decks', 'Car deck')[i] + ' • floor')]:
            q = points(me); ways(me, *lane(part, q[:, 0], q[:, 1])); cedar(me, 'Salted cedar • deck', 'Ship floor • cedar'); m, _ = faces(me); dress(s, me, *lane(part, m[:, 0], m[:, 1]), m[:, 0], m[:, 1])


    X, Y_, z, cell = rooms.layers[0].grid(2.); h, n = X.shape; i = np.arange(h * n).reshape(h, n)[:-1, :-1][cell]; q = np.stack([X, Y_, z - .85], -1).reshape(-1, 3); f = np.stack([i, i + n, i + n + 1, i + 1], 1); used, f = np.unique(f, return_inverse=True); f = f.reshape(-1, 4)      # what the car deck sees of the decks above it
    me = db.meshes.new('Upper decks • belly'); me.from_pydata(q[used].tolist(), [], f.tolist()); me.materials.append(k.enamel); me.color_attributes.new('Dye', 'BYTE_COLOR', 'POINT'); m, face = faces(me); rib = np.where((np.floor(m[:, 0] / 2) % 4 == 0)[:, None], hexa(gold), np.where((np.floor(m[:, 1] / 2) % 5 == 0)[:, None], hexa(STEEL), hexa('5f87a3'))); paint(me, rib[face]); s.put(me, 7, (0, 0, 0))


# ---------------------------------------------------------------- the road
def under(me, u):
    """Where the road runs beside a shortcut, its shoulder would stick out through the shortcut's planks. There it dips exactly as the surface you drive on does already: under_piers in Game/Tools/export_race.py."""
    q = points(me); z = q[:, 2].copy()
    for i in range(2):
        x, y, t = (float(v) for v in line(cuts[i][0])); d = cutlen(i); l = (q[:, 0] - x) * cos(t) + (q[:, 1] - y) * sin(t); v = np.abs((q[:, 0] - x) * sin(t) - (q[:, 1] - y) * cos(t)); on = np.flatnonzero((np.abs(u) >= 8) & (l > -2) & (l < d + 2))
        q[on, 2] = np.minimum(q[on, 2], [float(short(i, min(max(l[k], 0), d))[2]) - .14 + .22 * max(v[k] - float(shortcut_width(i, l[k])) - .6, 0) for k in on])
    if (q[:, 2] < z).any(): me.vertices.foreach_set('co', q.astype('f').ravel()); me.update()
def road(s):
    for a0, a1 in sand:
        me = db.meshes['Packed road • %04d' % max(a0, 0)]; rows = ceil(a1 - a0) + 1; w = len(me.vertices) // rows; assert w * rows == len(me.vertices); a = np.repeat(np.linspace(a0, a1, rows), w); q = points(me); x, y, t = line(a); u = (q[:, 0] - x) * np.sin(t) - (q[:, 1] - y) * np.cos(t); f = np.abs(u) - racing(a); ways(me, u, a, f); cedar(me, 'Compressed sand • track', 'Ship floor • track')
        n = len(me.polygons); lv = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', lv); lv = lv.reshape(n, -1); U, A = u[lv].mean(1), a[lv].mean(1); m, _ = faces(me); dress(s, me, U, A, np.abs(U) - racing(A), m[:, 0], m[:, 1]); under(me, u)
    upper = rooms.layers[0]
    for i in range(4):
        me = db.meshes['Kick %d • deck' % (i + 1)]; x, y, t = line(J[i]); q = points(me); a = J[i] + (q[:, 0] - x) * np.cos(t) + (q[:, 1] - y) * np.sin(t); u = (q[:, 0] - x) * np.sin(t) - (q[:, 1] - y) * np.cos(t); ways(me, u, a, np.abs(u) - racing(a)); cedar(me, 'Salted cedar • deck', 'Ship floor • cedar'); m, face = faces(me)
        if s.picture: v = np.abs((m[:, 0] - x) * np.sin(t) - (m[:, 1] - y) * np.cos(t)); paint(me, np.where((v > 13.5)[:, None], hexa(FLOOR['colours']['rim']), hexa(FLOOR['colours']['kick']))[face])
        me = db.meshes['Runout %d • wings' % (i + 1)]; m, face = faces(me); l = (m[:, 0] - x) * np.cos(t) + (m[:, 1] - y) * np.sin(t); u = np.abs((m[:, 0] - x) * np.sin(t) - (m[:, 1] - y) * np.cos(t)); paint(me, np.where((np.floor((l + u) / 2.6) % 2 == 0)[:, None], hexa(gold), hexa(INK))[face] if i > 1 else np.where((np.floor(u / 1.5) % 2 == 0)[:, None], hexa(cream), hexa(coral))[face])
    # ---- The two shortcuts: teal, like everything that saves you a way, with white and golden blocks along both sides
    for i, name in enumerate(cut_names):
        me = db.meshes[name + ' • boardwalk']; q = points(me); ways(me, *lane(upper, q[:, 0], q[:, 1])); cedar(me, 'Salted cedar • deck', 'Ship floor • cedar'); m, face = faces(me); x, y, t = line(cuts[i][0]); l = (m[:, 0] - x) * cos(t) + (m[:, 1] - y) * sin(t); u = (m[:, 0] - x) * sin(t) - (m[:, 1] - y) * cos(t); w = np.array([float(shortcut_width(i, v)) for v in l]); c_ = FLOOR['colours']
        if s.picture: _, st, out = lane(upper, m[:, 0], m[:, 1]); c = np.where((np.abs(u) > w - 1.4)[:, None], np.where((np.floor(l / 2.6) % 2 == 0)[:, None], hexa(c_['gold']), hexa(c_['white'])), hexa(c_['shortcut'])); paint(me, np.where((out < -2.2)[:, None], tones('road')[room(st)], c)[face])
    # ---- Two arrows wherever the road throws you up, in a colour that stands out from the room's road, and orange ones on the kicks: thin overlays with sharp edges, so the road needs no more points
    v, f, col = [], [], []; TWO = dict(deck=('fff0c8', gold), kitchen=(orange, orange), ballroom=('fff0c8', gold), cabins=(gold, orange), stairs=('fff0c8', gold), slide=(orange, orange), cars=(gold, orange), beach=(orange, orange), field=(orange, orange))
    def arrows(where, a, half, slope, c, n=8, thick=1.5, lift=.07):
        """An arrowhead across the road, pointing on. where(a, u) gives a point on the surface."""
        us = np.linspace(-half, half, 2 * n + 1); steps_ = 4
        for j in range(steps_ + 1):
            for u in us: p = where(a - slope * abs(u) - thick + thick * j / steps_, u); v.append((float(p[0]), float(p[1]), float(p[2]) + lift)); col.append(hexa(c))
        b = len(v) - (steps_ + 1) * len(us); W = len(us)
        for j in range(steps_): f.extend((b + j * W + i, b + j * W + i + 1, b + (j + 1) * W + i + 1, b + (j + 1) * W + i) for i in range(W - 1))
    for p, _ in crests:
        for q, c in zip((.3, -3.2), TWO[ROOMS[int(room(p))][0]]): arrows(cross, p + q, float(racing(p)) - 3.5, .6, c)
    for i, p in enumerate(J):
        def deck_(a, u, i=i): x, y, t = line(a); return x + sin(t) * u, y - cos(t) * u, ramp_z(i, a, u)
        for n, q in enumerate(np.arange(p - .3, p - 11., -4.6)): arrows(deck_, q, 11.5, .55, orange, thick=2.)
    for i, tops in ((0, (.38, .64)), (1, (.32, .5, .68))):
        for q in tops:
            for d, c in zip((.6, -2.9), ('fff0c8', gold)): p = cutlen(i) * q; arrows(lambda l, u: short(i, l, u), p + d, float(shortcut_width(i, p)) * .66, .6, c)
        for l in (30., cutlen(i) - 34): arrows(lambda l_, u: short(i, l_, u), l, float(shortcut_width(i, l)) * .5, .7, 'ffffff', n=4, thick=1.3)
    me = db.meshes.new('Line • arrows'); me.from_pydata(v, [], f); me.materials.append(db.materials['Marine enamel']); me.color_attributes.new('Dye', 'BYTE_COLOR', 'POINT'); paint(me, np.array(col)); s.put(me, 8, (0, 0, 0))
    b = Piece('Line • words')                                              # what the crew has painted on the floor
    def words_(text, a, u, size, c, most=15.): T.words(b, text, lambda x, w: V([float(q) for q in cross(a + w, u + x)]) + V((0, 0, .08)), size, c, most, .8)
    for text, p, size, c in (('NO RUNNING', 22, 3., white), ('DRIVING IS FINE', 18, 1.5, white), ('PLEASE WASH TYRES', 128, 2., navy), ('MAY I HAVE THIS DANCE', 458, 2.2, 'ffe9b0'), ('QUIET PLEASE', at(8) + 20, 3., 'ffe9b0'), ('ADULTS ONLY', SLIDE[0] + 14, 2.6, navy), ('NOW EVERYBODY', SLIDE[0] + 72, 2.2, navy), ('DECK C', SLIDE[1] + 44, 4., 'ffe06a'), ('LONG STAY', CAR - 6, 3., 'ffe06a'), ('LAND THIS WAY', J[2] + 74, 2.4, 'ffe06a')): words_(text, float(p), 0., size, c)
    s.put(b.mesh(), 8, (0, 0, 0))
    b = Piece('Line • skirts')                                             # the edges of the two shortcuts slope down to the floor, or they'd look like a crack
    for i in range(2):
        d = cutlen(i); l = np.linspace(0, d, int(d) + 1); w = [float(shortcut_width(i, q)) for q in l]
        for e in (-1, 1): b.rows([[cut_at(i, q, e * (v + o), h) for q, v in zip(l, w)] for o, h in ((-.05, .012), (.55, -.2))], teal, False)
        for q, way in ((0, -1), (d, 1)): v = float(shortcut_width(i, q)); b.rows([[cut_at(i, q, u, h) + ahead(cuts[i][0], way * o) for u in np.linspace(-v, v, 17)] for o, h in ((-.05, .012), (.7, -.09))], teal, False)
    me = b.mesh(); q = points(me); ways(me, *lane(upper, q[:, 0], q[:, 1])); cedar(me, 'Salted cedar • deck', 'Ship floor • cedar'); m, _ = faces(me); dress(s, me, *lane(upper, m[:, 0], m[:, 1]), m[:, 0], m[:, 1]); s.put(me, 8, (0, 0, 0))      # drawn like the road and the floor beside them, or you'd see lines across the fork
    for name in ('Line • START', 'Line • FINISH'):
        me = db.meshes[name]; m, face = faces(me); raw = np.empty(len(me.vertices) * 4, 'f'); me.color_attributes['Dye'].data.foreach_get('color', raw); paint(me, np.where((raw.reshape(-1, 4)[:, 0] < .4)[:, None], hexa(navy), hexa('fffdf4')))


# ---------------------------------------------------------------- where the ship is broken
def torn(s):
    """At every gap you see the floor from the side: planks, steel and pipes, like a cut cake."""
    b = Piece('Torn decks'); g = np.random.default_rng(9)
    for i, (p, *_, gap) in enumerate(jumps[:3] + jumps[3:]):
        for q, way in ((p, 1), (p + gap, -1)):
            if i == 3 and way < 0: continue                                # the beach
            W = float(shoulder(q)) + rooms.WALL; low = lambda u: (float(ramp_z(i, q, np.clip(u, -26, 26))) if way > 0 else float(surface(q, np.clip(u, -float(shoulder(q)), float(shoulder(q)))))) + float(berm(max(abs(u) - float(shoulder(q)), 0)))
            U = np.linspace(-W, W, 34); f = ahead(q, way); x, y, t = line(q); P = lambda u, h, o=0.: V((float(x) + sin(float(t)) * u, float(y) - cos(float(t)) * u, low(u) + h)) + f * o
            for h0, h1, c in ((-.32, -1., wood), (-1., -1.5, STEEL_DARK), (-1.5, -3.1, '5c4a5a'), (-3.1, -3.6, STEEL_DARK), (-3.6, -5.2, 'f3ead6'), (-5.2, -5.7, coral)): b.rows([[P(u, h, .02) for u in U] for h in (h0, h1)], c, False)
            for u0 in np.arange(-W + .7, W - .7, 1.5):
                d = g.uniform(.5, 1.9) * (.6 if way < 0 else 1); a = P(u0, -.52, d / 2 - .2); b.box(a, (1.3, d + .4, .2), [PLANK, PLANK_DARK, 'c98f50'][int(g.integers(3))], float(t) - pi / 2 + g.uniform(-.06, .06), .02)
            for u0, r, c in ((-W * .62, .34, coral), (-W * .3, .22, gold), (W * .18, .4, STEEL), (W * .55, .26, aqua)): b.pole(P(u0, -2.3, -.3), P(u0, -2.3, 1.1), r, c, r, 9); b.pole(P(u0, -2.3, 1.12), P(u0, -2.3, 1.14), r * .8, INK, n=9)
            for u0 in np.arange(-W + 3, W - 2, 6.): b.glow(lambda: b.box(P(u0, -4.4, .06), (1.4, .06, .9), 'ffe2a0', float(t) - pi / 2, .02))
    s.put(b.mesh(), 7, (0, 0, 0)); p = J[1] + jumps[1][4]
    s.put(T.broken_stairs(14.), 7, at_(p, 0, .2) - ahead(p, .3), yaw(p)); s.put(s.one(T.broken_stairs, 11.), 7, at_(J[1], 0, 0) * 1. + V((0, 0, float(ramp_z(1, J[1], 0)) - float(cross(J[1], 0)[2]) - 5.4)) + ahead(J[1], 9.8), yaw(J[1]))
    # ---- What floats below, and what made the hole
    o = s.one; float_ = [(T.table, 0), (T.duck_boat, 0), (T.champagne,), (T.trolley,), (T.table, 1), (T.duck_boat, 1)]
    for i in (0, 1):
        for j in range(9): p = J[i] + g.uniform(-3, jumps[i][4] + 3); u = g.uniform(-46, 46); q = at_(p, u); s.put(o(*float_[int(g.integers(len(float_)))]), 7, (q.x, q.y, -.25), g.uniform(0, tau), 1.3)
    p = J[2] + 8.; q = at_(p, -28.5); s.put(T.big_duck(), 7, (q.x, q.y, -1.2), yaw(p) + pi / 2 - .25, 1.6)


# ---------------------------------------------------------------- the ship from outside
def hull(s):
    beam = lambda x: 150. * np.sqrt(1 - np.clip((x - 400) / (BOW - 400), 0, 1) ** 2.6) * np.sqrt(1 - np.clip((-12 - x) / (-12 - STERN), 0, 1) ** 3); rise = lambda x: 21. + 11 * ease(380, BOW, x)
    x = STERN + (BOW - STERN) * (1 - np.cos(np.linspace(0, pi, 160))) / 2; y = beam(x); ring = np.r_[np.c_[x, y], np.c_[x, -y][::-1]]; ring = ring[np.r_[True, np.hypot(*np.diff(ring, axis=0).T) > .01]]; run = np.r_[0, np.cumsum(np.hypot(*np.diff(ring, axis=0).T))]; d = np.gradient(ring, axis=0); d /= np.hypot(*d.T)[:, None]; nrm = np.c_[-d[:, 1], d[:, 0]]; nrm *= np.sign((nrm * (ring - (240, 0))).sum(1).mean())
    way = np.sign(d[80, 0] * nrm[80, 1] * -1); P = lambda r, z, o=0.: V((np.interp(r, run, ring[:, 0]) + np.interp(r, run, nrm[:, 0]) * o, np.interp(r, run, ring[:, 1]) + np.interp(r, run, nrm[:, 1]) * o + MID, z)); X_ = lambda r: float(np.interp(r, run, ring[:, 0])); door = lambda r: X_(r) > BOW - 60 and abs(float(np.interp(r, run, ring[:, 1]))) < 36
    b = Piece('Hull'); out = [(-7.5, 2.4, RED), (2.4, 3.1, white), (3.1, 11.5, white), (11.5, 13.6, teal), (13.6, 14.1, gold), (14.1, 99., white)]; inn = [(-7.5, 2.2, '2b5a78'), (2.2, 2.7, gold), (2.7, 9., 'cfe3e4'), (9., 9.6, coral), (9.6, 99., 'f3ead6')]
    for r0, r1 in zip(run, run[1:]):
        if door((r0 + r1) / 2): continue
        for bands, o in ((out, 0.), (inn, -.8)):
            for z0, z1, c in bands: t0, t1 = min(z1, rise(X_(r0))), min(z1, rise(X_(r1))); b.add([P(r0, z0, o), P(r1, z0, o), P(r1, t1, o), P(r0, t0, o)], [(0, 1, 2, 3)], c)
        t0, t1 = rise(X_(r0)), rise(X_(r1)); b.add([P(r0, t0, .5), P(r1, t1, .5), P(r1, t1, -1.3), P(r0, t0, -1.3)], [(0, 1, 2, 3)], wood); b.add([P(r0, t0 - .6, .5), P(r1, t1 - .6, .5), P(r1, t1, .5), P(r0, t0, .5)], [(0, 1, 2, 3)], teal); b.add([P(r0, t0 - .6, -1.3), P(r1, t1 - .6, -1.3), P(r1, t1, -1.3), P(r0, t0, -1.3)], [(0, 1, 2, 3)], teal)
    names_ = []; total = run[-1]; near = lambda x_, side: min((r for r in np.arange(0, total, 1.) if np.sign(np.interp(r, run, ring[:, 1])) == side), key=lambda r: abs(X_(r) - x_))
    for x_, side, text, size in ((495, 1, 'UNSINKABLE 7', 5.4), (495, -1, 'UNSINKABLE 7', 5.4), (150, 1, 'EVERYONE ON HOLIDAY SINCE 1987', 4.), (150, -1, 'EVERYONE ON HOLIDAY SINCE 1987', 4.)):
        r = near(x_, side); half = k.width(text, size) / 2 + 3; names_.append((r, half, 7.2)); right_ = 1 if (P(r + 1, 0) - P(r, 0)).cross(V((0, 0, 1))).dot(P(r, 0, 1) - P(r, 0)) > 0 else -1; T.words(b, text, lambda u, w: P(r + right_ * u, 7.4 + w, .14), size, navy, None, 2.)
    for r in np.arange(6, total, 9.):
        for z in (7.4, 17.6):
            if z + 3 > rise(X_(r)) + 1.5 or door(r) or any(abs(r - q) < h and z == 7.4 for q, h, _ in names_): continue
            n = (P(r, 0, 1) - P(r, 0)).normalized(); k.porthole(b, P(r, z, .02), V((0, 0, 1)).cross(n), 1.15, '1d4256' if int(r * 7) % 4 else 'ffd98a')
    for r in np.arange(4, total, 12.):                                     # ribs and windows on the inside, which you see from the slide
        if not door(r) and X_(r) < 80: n = (P(r, 0, -1) - P(r, 0)).normalized(); b.box(P(r, 8, -1.05), (.7, .5, 26), white, atan2(n.y, n.x) - pi / 2, .04); k.porthole(b, P(r + 6, 6., -.84), V((0, 0, 1)).cross(n), 1.3, '8fd6ea')
    s.wear('Hull', b.mesh()); b = Piece('Hull • flags'); tops = []
    for r in np.arange(0, total - 1, total / round(total / 24)):
        if door(r): tops.append(None); continue
        q = P(r, rise(X_(r)), -.4); b.pole(q, q + V((0, 0, 6.)), .14, white, .09, 7); b.ball(q + V((0, 0, 6.2)), .26, gold, 7, 4); tops.append(q + V((0, 0, 5.8)))
    for i, (p, q) in enumerate(zip(tops, tops[1:] + tops[:1])):
        if p and q and (p - q).length < 34: b.use(T.part('pennants', tuple(p), tuple(q), 1.4, 1.4, 2.8, .04, i))
    s.put(b.mesh(), 7, (0, 0, 0)); boat = s.one(T.lifeboat)
    for x_ in (-30, 40, 130, 230, 330, 420):
        for side in (1, -1): r = near(x_, side); n = (P(r, 0, 1) - P(r, 0)).normalized(); s.put(boat, 7, P(r, rise(X_(r)) - .2, -.4), atan2(n.y, n.x) - pi / 2, 1.15)
    # ---- The door in the bow, folded up, and its frame
    b = Piece('Bow door • open')
    for e in (-1, 1):
        for i in range(11): b.box((BOW - 3, MID + e * 37., -1.5 + 3.1 * i), (7.2, 3.2, 3.08), gold if i % 2 else INK, 0, .03)
        b.glow(lambda: b.ball((BOW - 6.8, MID + e * 37., 22), .9, 'ff9a3c', 10, 6))
    b.box((BOW - 6, MID, 35.), (14, 77, 3), white, 0, .1); b.box((BOW - 6, MID, 33.4), (14.2, 77.2, .5), gold, 0, .05); b.m = put_at(BOW + 1.02, MID, 35., pi / 2); T.words(b, 'WE HAVE ARRIVED', lambda u, w: V((u, -.0, w)), 1.9, navy); b.m = put_at(BOW - 13.05, MID, 35., -pi / 2); T.words(b, 'MIND THE STEP', lambda u, w: V((u, 0, w)), 1.9, coral); b.m = Matrix()
    for j in range(6): t = radians(24 + 9 * j); w = 72 - 6 * j; b.box((BOW + 2 + j * 5.2, MID, 37. + 9 * sin(t) * j / 3), (6.4, w, 1.2), white if j % 2 else teal, 0, .08); b.box((BOW + 2 + j * 5.2, MID, 36.2 + 9 * sin(t) * j / 3), (5.6, w - 2, .6), RED if j % 2 else white, 0, .05)
    s.wear('Bow door • open', b.mesh())


def sun_deck(s):
    b = Piece('Sun deck and funnel'); g = np.random.default_rng(12)
    def slab(x0, x1, y0, y1):
        """A deck of planks with a white edge and a railing."""
        n = int((y1 - y0) / 1.5)
        for i in range(n): w = (y1 - y0) / n; b.box(((x0 + x1) / 2, y0 + w * (i + .5), 30.6), (x1 - x0, w - .06, 1.), ('dda463', 'd0944f', 'e6b173')[(i * 5) % 3], 0, .02)
        b.box(((x0 + x1) / 2, (y0 + y1) / 2, 29.9), (x1 - x0 + .8, y1 - y0 + .8, .9), white, 0, .1)
    slab(STERN + 8, 66, 27, 100); slab(STERN + 26, 66, -74, -27); slab(-102, -62, -27, 27)
    for x0, y0, x1, y1 in ((-48, 100, 66, 100), (-48, 27, -48, 100), (-30, -74, 66, -74), (-30, -74, -30, -27), (-102, -27, -102, 27), (-102, 27, -62, 27), (-102, -27, -62, -27)):
        p, q = V((x0, y0, 31.1)), V((x1, y1, 31.1)); n = max(2, round((q - p).length / 4)); [b.pole(p.lerp(q, i / n), p.lerp(q, i / n) + V((0, 0, 1.5)), .08, white, .08, 5) for i in range(n + 1)]; [b.pole(p + V((0, 0, h)), q + V((0, 0, h)), r, c, r, 6) for h, r, c in ((1.5, .11, wood), (.8, .05, white))]
    # ---- The pool, whose water has noticed something
    x0, y0, a, c = 48., 47., 13., 8.; n = 40; R = lambda q, r, z: V((x0 + (a + r) * cos(q), y0 + (c + r) * sin(q), z))
    for i in range(n): p, q = tau * i / n, tau * (i + 1) / n; b.add([R(p, 0, 31.7), R(q, 0, 31.7), R(q, 1.4, 31.7), R(p, 1.4, 31.7)], [(0, 1, 2, 3)], white if i % 4 else aqua); b.add([R(p, 1.4, 31.7), R(q, 1.4, 31.7), R(q, 1.6, 31.1), R(p, 1.6, 31.1)], [(0, 1, 2, 3)], teal)
    b.add([R(tau * i / n, 0, 31.62) for i in range(n)], [tuple(range(n))], '45cbe6'); b.use(T.rubber(), put_at(x0 + 5, y0 + 1, 31.4, 2.4, .22)); s.wear('Sun deck and funnel', b.mesh())
    s.put(T.funnel(), 7, (20, 62, 30)); o = s.one
    def set_(me, x, y, t=0., size=1.): s.put(me, 7, (x, y, 31.1), t, size)
    for i, (x, y) in enumerate(((-38, 36), (-26, 42), (-12, 34), (0, 40), (30, 32), (-40, 60), (-20, 74), (-36, 88), (50, 64), (58, 84), (38, 84), (-16, -36), (0, -42), (16, -34), (34, -40), (50, -34), (-14, -58), (10, -62), (44, -60), (-70, -16), (-84, 4), (-72, 16))): set_(o(T.beach_set, i % 3), x, y, g.uniform(-.6, .6))
    for x, y in ((-44, 48), (60, 32), (60, -48), (-24, -66), (-96, -20), (-96, 20), (6, 92)): set_(o(T.palm), x, y, g.uniform(0, tau))
    set_(o(T.quartet), 27, -33.5, 0. + pi, 1.25)
    b = Piece('Long flags'); top = V((20, 62, 87)); [b.use(T.part('pennants', tuple(top), q, sag, 1.9, 3.2, .06, i)) for i, (q, sag) in enumerate((((-62, 27, 40), 6), ((66, 30, 48), 4), ((66, -30, 48), 7), ((-30, -72, 38), 9), ((-48, 98, 38), 4)))]; [b.pole((x, y, 31), (x, y, z + .4), .26, white, .16, 8) for x, y, z in ((-62, 27, 40), (-30, -72, 38), (-48, 98, 38))]; s.put(b.mesh(), 7, (0, 0, 0))


def gates(s):
    s.wear('Race derby • START', T.start_gate(float(shoulder(4.)) + 3)); s.wear('Race derby • FINISH', T.finish_gate(float(shoulder(L + 1.5)) + 3)); s.wear('Corn derby • gate', T.corn_gate()); s.wear('LOCK • rising barrier', T.barrier())
    s.wear('House • front', T.house(float(shoulder(INSIDE[0])) + rooms.WALL, float(ceiling(INSIDE[0])) - 0.)); boards = sorted((o for o in s.cols[7].objects if o.data and o.data.name.startswith('Hanging board')), key=lambda o: o.name)
    for o, (word, small, w, h, face) in zip(boards, (('KITCHEN', 'STAFF AND CARS ONLY', 12, 2.8, navy), ('ROOM SERVICE', 'OVER THE BUFFET', 13, 2.6, teal), ('BALLROOM', 'DRESS CODE: SWIMWEAR', 13, 2.8, navy), ('CABINS', 'BREAKFAST IS FLOATING', 12, 2.8, navy), ('ADJOINING ROOMS', 'KNOCK FIRST', 15, 2.6, teal), ('STAIRS. SORT OF', 'PLEASE HOLD THE RAIL', 16, 2.8, navy), ('CAR DECK', 'ENGINES ON. NOW', 12, 2.8, navy), ('MIND THE HOLE', 'IT WAS THE DUCK', 16, 2.8, RED), ('EXIT', 'THANK YOU FOR SINKING WITH US', 12, 2.8, '2f8a5a'))): o.data = T.sign(word, small, w, h, face)
    for o in [o for o in s.cols[7].objects if o.data and o.data.name.startswith('Cabin doorway')]: o.data = s.one(T.doorway, 9.4)
    for me, make in (('DROP 1 • cargo span', T.chandelier), ('DROP 2 • cargo span', T.cargo_boat), ('DROP 3 • cargo span', T.cargo_car), ('PASS_Post', T.bollard), ('Sail 0', T.pennant), ('FLY_Chair', T.deckchair), ('FLY_Pot', T.pot), ('FLY_Case', T.suitcase), ('FLY_Cone', T.cone)): s.wear(me, make())
    for me in [m for m in db.meshes if m.name.startswith('Rope')]: paint(me, np.tile(hexa(gold), (len(me.vertices), 1)))


# ---------------------------------------------------------------- the beach, the fields, the sea
def land(s):
    me = db.meshes['Headlands • ground']; q = points(me); x, y, z = q.T; no = np.empty(len(q) * 3, 'f'); me.vertices.foreach_get('normal', no); steep = 1 - np.clip(no.reshape(-1, 3)[:, 2], 0, 1); big, mid, small = waves(x, y, 180, 1), waves(x, y, 46, 2), waves(x, y, 12, 3); from scipy.spatial import cKDTree
    a = np.arange(J[3], L + 60, 1.); lx, ly, _ = line(a); d, i = cKDTree(np.c_[lx, ly]).query(q[:, :2]); e = d - shoulder(a[i]); c = blend('f7dfa6', 'eecb88', .5 + .5 * mid); c = over(c, 'e2b873', ease(.4, .8, np.sin(x * .55 + y * .2 + 1.4 * small)) * .3); c = over(c, 'c99a5e', ease(1.5, .5, z) * .8); c = over(c, 'fffdf2', window(.15, .55, z + .18 * small, .14) * .9); c = over(c, '3fb6c8', ease(-.1, -2.2, z)); c = over(c, '1f7fa8', ease(-2, -6.5, z))
    green = ease(LIP + 60, LIP + 170, x + 24 * mid) * ease(1.6, 3.6, z); c = over(c, 'a8c06a', green * ease(-.2, .7, mid + .4 * small)); field = ease(LIP + 118, LIP + 150, x) * ease(105, 84, np.abs(y - MID)); c = over(c, 'b07a48', field); c = over(c, '8f5c36', field * (.5 + .5 * np.sin(y * 2.7)) * .5); ma, mw = mown(); md, mi = cKDTree(np.c_[line(ma)[0], line(ma)[1]]).query(q[:, :2]); straw = ease(L - 200, L - 150, ma[mi]) * ease(1.2, -1.2, md - mw[mi] + .8 * small) * field; c = over(c, blend('e8cd88', 'd8b566', .5 + .5 * small), straw * .85); hills = ease(1040, 1110, x) + ease(100, 135, np.abs(y - MID)) * ease(LIP + 80, LIP + 140, x)
    patch = (np.floor((x + 40 * np.sin(y / 90)) / 70) * 3 + np.floor((y + 30 * np.sin(x / 80)) / 55) * 5) % 5; tone = np.array([hexa(v) for v in ('8fb556', 'e2c25c', '79a550', 'c9b45a', 'a3c065')])[patch.astype(int)]; c = c + (tone - c) * np.clip(hills, 0, 1)[:, None]; c = over(c, 'c98f5a', ease(.22, .4, steep) * .6 * (z > 1)); c = over(c, 'fff0c4', window(.3, 3.5, e, 1.5) * (x > LIP + 18) * .5); paint(me, c, True)
LIP = float(line(J[3])[0])
def mown():
    """How far from the road the corn begins. It keeps back from the last 150 m, so nothing hides the finish, and leaves a lane behind the gate."""
    a = np.arange(J[3], L + 240, 1.); return a, shoulder(a) + 11 * ease(L - 200, L - 130, a) * ease(L + 110, L + 60, a) - 5 * ease(L + 90, L + 130, a)
def ashore(s):
    o = s.one; g = np.random.default_rng(21)
    def stand(me, p, u, turn=0., size=1., c=7, sink=.1): q = at_(p, u); return s.put(me, c, (q.x, q.y, s.ht(q.x, q.y) - sink), yaw(p) + turn, size)
    off = lambda p, side, more: side * (float(shoulder(p)) + more); q0 = J[3] + jumps[3][4]
    stand(T.castle(), q0 + 34, off(q0 + 34, -1, 7), .3, 1.3); stand(T.queue(), q0 + 52, off(q0 + 52, 1, 6), -pi / 2 - .2, 1.35); stand(o(T.quartet), q0 + 78, off(q0 + 78, -1, 6), pi / 2 + .2, 1.3, sink=-.7)
    for i, (p, side, more) in enumerate(((20, 1, 9), (28, -1, 14), (40, 1, 22), (58, -1, 12), (66, 1, 16), (72, -1, 22), (92, 1, 8), (102, -1, 9), (112, 1, 15), (120, -1, 16))): stand(o(T.beach_set, i % 3), q0 + p, off(q0 + p, side, more), g.uniform(-.7, .7) + (pi if side > 0 else 0) * 0, 1.15)
    for p, side, more in ((30, 1, 6), (47, -1, 6), (84, 1, 5), (98, -1, 16), (118, 1, 6), (134, -1, 5)): stand(o(T.palm), q0 + p, off(q0 + p, side, more), g.uniform(0, tau), g.uniform(1, 1.3))
    for i, (p, side, more) in enumerate(((14, -1, 14), (12, 1, 30), (16, -1, 44))): stand(o(T.duck_boat, i % 2), q0 + p, off(q0 + p, side, more), g.uniform(-1, 1), 1.3, sink=.2)
    stand(T.scarecrow(), at(21) + 14, off(at(21) + 14, 1, 14), .5 + pi, 1.35)
    # ---- Corn: the plants of the corn field, whole ones beside the road, simple ones further in
    plants = [o(T.corn, True), o(T.corn, False), o(T.stubble)]; a, w = mown(); lx, ly, _ = line(a); old = db.meshes['Corn patch']; far = k.Batch('keep')
    for t in [t for t in s.cols[6].objects if t.data == old]: d = (np.hypot(lx - t.location.x, ly - t.location.y) - w).min(); t.data = plants[2 if d < .8 else int(d > 15)]; t.scale = (1.3,) * 3
    for i, x in enumerate(np.arange(LIP + 160, 1060, 3.4)):                # the rest of the field, in one piece: a tent for every nine plants
        for j, y in enumerate(np.arange(MID - 104, MID + 104.1, 3.4)):
            d = (np.hypot(lx - x, ly - y) - w).min()
            if (d < 58 and abs(y - MID) < 90 and x < 1040) or d < 4: continue
            z = s.ht(x, y); h = 2.3 + .5 * sin(i * 2.1 + j * 3.7); k.Plain.add(far, [V((x + e * 1.8, y + f * 1.8, z - .3)) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [V((x + e * 1.8, y + f * 1.8, z + h * .7)) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [V((x, y, z + h))], [(q, (q + 1) % 4, 4 + (q + 1) % 4, 4 + q) for q in range(4)] + [(4 + q, 4 + (q + 1) % 4, 8) for q in range(4)], [k.rgb('8a8a3a')] * 4 + [k.rgb('cfae4a')] * 4 + [k.rgb('f5d765')])
    m = Piece('Corn far'); m.use(far); s.put(m.mesh(), 12, (0, 0, 0))
    for i in range(26):
        t = radians(-88 + 176 * i / 25); r = g.uniform(250, 330); x, y = 830 + r * 1.15 * cos(t), MID + r * sin(t)
        if x > 640: s.put(o(T.trees, i % 3), 12, (x, y, s.ht(x, y) - .4), g.uniform(0, tau), g.uniform(.9, 1.4))
    for x, y, t in ((1075, MID + 150, 1.2), (1120, MID - 120, -.9), (800, MID + 175, .5)): s.put(o(T.barn), 12, (x, y, s.ht(x, y) - .5), t, 1.25)
def sea(s):
    g = np.random.default_rng(5); o = s.one
    for i, (x, y, t) in enumerate(((-520, 260, 2.4), (-430, -420, -1.), (120, 640, 1.4), (-760, -90, 1.9), (260, -640, 5.6), (-300, 620, 3.4))): s.put(T.wreck(i), 12, (x, y, (-2, -8, 2, 0, -8, 4)[i]), t)
    for i in range(18): t = radians(100 + 160 * g.uniform()); r = g.uniform(30, 160); x, y = -40 + (r + 30) * cos(t), MID + (150 + r) * sin(t); s.put(o(T.duck_boat, i % 2), 12, (x - 60, y, -.2), g.uniform(0, tau), 1.5)
    for i in range(16): t = tau * i / 16 + g.uniform(-.1, .1); s.put(o(T.cloud, i % 3), 12, (300 + 1500 * cos(t), MID + 1500 * sin(t), g.uniform(170, 420)), t + pi / 2, g.uniform(1.2, 2.2))


def afternoon():
    """A warm sun from behind the start and to the side, low enough to shine into the rooms."""
    for o in bpy.context.scene.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN': o.rotation_euler = V((-.52, -.42, .74)).normalized().to_track_quat('Z', 'Y').to_euler(); o.data.color = (1, .88, .70); o.data.energy = 4.4


def place(picture=False):
    """picture: also paint road and floor, for Blender. In the game a material draws them, and points that share one colour are lighter."""
    s = Stage(picture)
    road(s); floors(s); walls(s); furniture(s); roofs(s); torn(s); hull(s); sun_deck(s); gates(s); land(s); ashore(s); sea(s); afternoon()
    bpy.context.view_layer.update(); return s
