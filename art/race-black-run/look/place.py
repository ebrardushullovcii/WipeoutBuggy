"""Black Run's finished look, put on top of the plain race: the last run of the day, from the ski valley in the evening sun up through the clouds to a moon made of cheese.

The game's export calls place() (Game/Tools/races/BlackRun.json, "pieces"), look/photo.py calls it for pictures. It only works in memory, race-black-run.blend stays plain.
Everything finds its place through source/route.py and the plain shapes, so after a change of the layout nothing here has to be moved by hand.
Track, jumps, gravity and collision aren't touched: solid shapes that get a prettier skin stay as they are, renamed to ..._Solid, which the game never draws. look/check.py proves it."""
import json, sys
from math import *
from pathlib import Path
import bpy, numpy as np
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree
HERE = Path(__file__).resolve().parent
for folder in (HERE, HERE.parent / 'source'):
    if str(folder) not in sys.path: sys.path.insert(0, str(folder))
import things as T, pieces as P
from things import NIGHT, ORANGE, CREAM, SNOW, SHADE, ICE, DEEPICE, LAMP, GOLD
from route import *
db = bpy.data
def hexa(c): return np.array(list(bytes.fromhex(c))) / 255. if isinstance(c, str) else np.asarray(c, float)
def blend(a, b, t): t = np.clip(np.asarray(t, float), 0, 1); return hexa(a) + (hexa(b) - hexa(a)) * (t[..., None] if t.ndim else t)
def waves(x, y, size, seed):
    """Soft blotches between about -1 and 1, the same on every computer."""
    g = np.random.default_rng(seed); out = 0
    for k in range(6): a, f, p = g.uniform(0, tau), tau / size * g.uniform(.6, 1.6), g.uniform(0, tau, 2); out = out + np.sin((x * cos(a) + y * sin(a)) * f + p[0] + 1.3 * np.sin((y * cos(a) - x * sin(a)) * f * .7 + p[1]))
    return out / 2.6
def points(me): q = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', q); return q.reshape(-1, 3).astype(float)
def nearest(x, y, a0=-60., a1=L + 60, step=2.):
    """Station along the road, metres to the right of it, and the distance."""
    from scipy.spatial import cKDTree
    a = np.arange(a0, a1, step); lx, ly, t = line(a); d, i = cKDTree(np.c_[lx, ly]).query(np.c_[np.ravel(x), np.ravel(y)]); i = i.reshape(np.shape(x)); d = d.reshape(np.shape(x)); return a[i], (x - lx[i]) * np.sin(t[i]) - (y - ly[i]) * np.cos(t[i]), d
def paint(me, rgb, kind=False):
    """One colour per point, or per corner. Colours are as in a hex code. Ground keeps its plain ones in a layer called Kind, because the game reads from them what the car drives on."""
    dye = me.color_attributes['Dye']; corner = len(rgb) == len(me.loops) != len(me.vertices)
    if kind: raw = np.empty(len(dye.data) * 4, 'f'); dye.data.foreach_get('color', raw); me.color_attributes.new('Kind', dye.data_type, dye.domain).data.foreach_set('color', raw); dye = me.color_attributes['Dye']
    if corner: me.color_attributes.remove(dye); dye = me.color_attributes.new('Dye', 'BYTE_COLOR', 'CORNER')
    dye.data.foreach_set('color', np.c_[np.clip(rgb, 0, 1) ** 2.2, np.ones(len(rgb))].astype('f').ravel()); me.color_attributes.active_color = me.color_attributes['Dye']; me.color_attributes.render_color_index = me.color_attributes.find('Dye'); me.update()
def faces(me):
    """Middle of every face, and for every corner the face it belongs to."""
    n = len(me.polygons); m = np.empty(n * 3, 'f'); me.polygons.foreach_get('center', m); k = np.empty(n, 'i'); me.polygons.foreach_get('loop_total', k); return m.reshape(-1, 3).astype(float), np.repeat(np.arange(n), k)
def sheet(name, x, y, z, rgb, mat, smooth=True, flip=False):
    """A new grid of points with colours."""
    h, w = z.shape; i = np.arange(h * w).reshape(h, w)[:-1, :-1].ravel(); f = np.stack([i, i + 1, i + w + 1, i + w], 1); f = f[:, ::-1] if flip else f; me = db.meshes.new(name); me.from_pydata(np.stack([x, y, z], -1).reshape(-1, 3).tolist(), [], f.tolist()); me.polygons.foreach_set('use_smooth', np.full(len(f), smooth)); me.materials.append(mat); me.color_attributes.new('Dye', 'BYTE_COLOR', 'POINT'); paint(me, np.asarray(rgb).reshape(-1, 3)); return me


yaw = lambda p: float(line(float(p))[2]) - pi / 2
def at_(p, u=0., h=0.): x, y, z = cross(float(p), float(u)); return V((float(x), float(y), float(z) + h))
def cut_at(i, l, u=0., h=0.): return V([float(v) for v in short(i, l, u)]) + V((0, 0, h))
def ahead(p, d=1.): t = yaw(p); return V((-sin(t), cos(t), 0)) * d
TOWN = (58., cutlen(0) - 58.)
VALLEY = [(UP + 70, 150), (UP + 175, -175), (UP + 260, 120), (UP + 330, 215), (UP + 395, -150), (UP + 470, 160), (UP + 540, -215), (UP + 150, -300), (UP + 420, 310)]          # villages below the climb: station and metres to the right


class Stage:
    def __init__(s):
        s.cols = {int(c.name[:2]): c for c in bpy.context.scene.collection.children}; s.mesh = {}
        v, f = [], []; n = 0
        for o in s.cols[1].objects:
            if o.data.name == 'Hinterland • moon': continue
            q = np.empty(len(o.data.loops), 'i'); o.data.loops.foreach_get('vertex_index', q); v.append(points(o.data)); f.append(q.reshape(-1, 3) + n); n += len(v[-1])
        s.ground = BVHTree.FromPolygons(np.concatenate(v).tolist(), np.concatenate(f).tolist(), all_triangles=True)
    def ht(s, x, y): hit = s.ground.ray_cast(V((x, y, 900.)), V((0, 0, -1)))[0]; return hit.z if hit else 0.
    def put(s, me, c, at, turn=0., size=1., name=None):
        """Something to look at. It never stops a car."""
        o = db.objects.new(name or me.name, me); s.cols[c].objects.link(o); o.location = at; o.rotation_euler.z = turn; o.scale = (size,) * 3
        if c == 7: o['solid'] = 0
        return o
    def steep(s, q, r=1.2): z = [s.ht(q.x + x, q.y + y) for x, y in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r))]; return max(z) - min(z)
    def stand(s, me, p, u, turn=0., size=1., sink=.1, name=None, c=7): q = at_(p, u); return s.put(me, c, (q.x, q.y, s.ht(q.x, q.y) - sink), yaw(p) + turn, size, name)
    def wear(s, name, me):
        """Every object with this plain shape gets the finished one. Only for things that aren't solid."""
        old = db.meshes[name]; old.name = name + ' plain'; me.name = name
        for o in bpy.context.scene.objects:
            if o.type == 'MESH' and o.data == old: assert not o.get('solid'), name; o.data = me
    def dress(s, name, me):
        """The plain solid shape stays exactly as it is, but nobody sees it. The finished one stands in the same spot."""
        old = db.meshes[name]; old.name = name + '_Solid'; me.name = name
        for o in [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.data == old]: o.hide_render = True; n = o.name; o.name = n + '_Solid'; new = s.put(me, 7, o.location, o.rotation_euler.z, name=n)
    def drop(s, name): old = db.meshes[name]; [db.objects.remove(o) for o in [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.data == old]]


# ---------------------------------------------------------------- the land
def land(s):
    look = np.load(HERE.parent / 'data/neighbours-look.npz'); from scipy.ndimage import map_coordinates; N = np.load(HERE.parent / 'data/neighbours.npz'); f0 = radians(START)
    def sampled(k, x, y, off): return np.stack([map_coordinates(look[k][..., c].astype(float), [(y - off[1] - N[k + '_y'][0]) / 2, (x - off[0] - N[k + '_x'][0]) / 2], order=1, mode='nearest') for c in range(3)], -1) / 255
    glow = [at_(a, u) for a, u in VALLEY]
    for name in ('Headlands • ground', 'Hinterland • ski valley', 'Hinterland • far', 'Hinterland • moon'):
        me = db.meshes[name]; q = points(me); x, y, z = q.T; no = np.empty(len(q) * 3, 'f'); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3); steep = 1 - np.clip(no[:, 2], 0, 1)
        if name.endswith('moon'): paint(me, sampled('moon', x, y, MOON), True); continue
        S, U, d = nearest(x, y); coarse = name.endswith('far'); big, mid, small = waves(x, y, 210, 1), waves(x, y, 62, 2) * (not coarse), waves(x, y, 19, 3) * (not coarse)
        c = blend('efeeff', 'cfd2f7', .5 + .5 * big); c = c + (hexa('ffe6ea') - c) * (np.clip(mid * .8, 0, 1) * .75)[:, None]                                                  # snow in the evening: lilac, blue and a little pink
        drift = np.sin((x * .8 + y * .6) * .23 + 1.8 * mid + small) * (not coarse); c = c + (hexa('b9c4f3') - c) * (ease(.55, .95, drift) * .55)[:, None]; c = c + (hexa('ffffff') - c) * (ease(-.5, -.95, drift) * .7)[:, None]           # brush strokes of the wind
        band = .5 + .5 * np.sin(z * .75 + 1.3 * small); rock = blend('6f6bb0', '9a95d2', 1. * (band > .62)); ice = blend('4fa6de', 'c4f2fb', ease(-1, 1, small + np.sin(z * 1.1 + mid)))
        gap = sum(window(p - 4, p + j[4] + 3, S, 5) for p, j in zip(J, jumps)) * (d < 95); wall = ease(.16, .34, steep); c = c + (rock - c) * (wall * (1 - gap) * (.45 if coarse else ease(.0, .5, small + .6)))[:, None]; c = c + (ice - c) * np.clip(gap * ease(.03, .16, steep), 0, 1)[:, None]
        road = grade(S); deep = gap * ease(4, 11, road - z); c = c + (hexa('5d8fdc') - c) * (deep * .8)[:, None]                                                                    # deep down in the gaps it's blue
        w = shoulder(S); side = d - w; on = (S < SKY).astype(float); c = c + (blend('dfe3fb', 'c9d2f6', (np.floor(np.abs(U) / 1.5) % 2)) - c) * (ease(3, 0, side) * on * .8)[:, None]; c = c + (hexa('ffffff') - c) * (window(.5, 5, side, 2) * on * .8)[:, None]         # a rolled edge, then the bank the snow plough left
        low = ease(34, 6, z); c = c + (blend('8f93dd', 'a7a4e6', .5 + .5 * mid) - c) * (low * .85)[:, None]                                                                       # the valley already lies in the shadow
        for g in glow: r = np.hypot(x - g.x, y - g.y); c = c + (hexa('ffd9a8') - c) * (ease(48, 14, r) * low * .8)[:, None]
        front = x * cos(f0) + y * sin(f0); near = (ease(10, -52, front) if name.startswith('Head') else 1. * name.endswith('ski valley')) * ease(1.16, .98, np.hypot((x - SKI[0]) / 300, (y - SKI[1]) / 255))
        if np.any(near): c = c + (sampled('ski', x, y, SKI) - c) * np.broadcast_to(near, len(q))[:, None]
        paint(me, c, True)


def belly(s):
    """The moon from below: a wheel of cheese with real holes. The road looks at it for 600 metres."""
    old = db.meshes['Moon • belly']; q = points(old); n = 97; rim = q[:n]; t = np.linspace(0, tau, 331); k = np.linspace(0, pi / 2, 62)[:, None]; r = np.cos(k) ** .8; ez = np.interp(t, np.linspace(0, tau, n), rim[:, 2]); low = q[:, 2].min(); depth = np.sin(k); dx, dy = np.cos(t) * r, np.sin(t) * r
    x, y, z = MOON[0] + 294 * dx, MOON[1] + 249 * dy, ez * (1 - depth) + depth * low; g = np.random.default_rng(12); holes = []
    while len(holes) < 46:
        a, b, h = g.uniform(0, tau), g.uniform(.12, 1.25), g.uniform(9, 27) * (1 if len(holes) > 7 else 1.45); c = np.array([MOON[0] + 294 * cos(a) * cos(b) ** .8, MOON[1] + 249 * sin(a) * cos(b) ** .8, float(np.interp(a, np.linspace(0, tau, n), rim[:, 2])) * (1 - sin(b)) + sin(b) * low])
        if all(np.linalg.norm(c - o) > h + e + 5 for o, e in holes): holes.append((c, h))
    c = blend('ffe070', 'ffb53a', ease(0, 1, depth) * np.ones_like(t)); c = c + (hexa('ffe795') - c) * (np.clip(waves(x, y, 90, 5), 0, 1) * .6)[..., None]; c = c + (hexa('ee9a28') - c) * (ease(.10, .0, depth) * np.ones_like(t))[..., None]; mid = np.array([MOON[0], MOON[1], (low + 90) / 2]); X, Y, Z = x.copy(), y.copy(), z.copy()
    for o, h in holes:
        d = np.sqrt((x - o[0]) ** 2 + (y - o[1]) ** 2 + (z - o[2]) ** 2) / h; inn = (mid - o) / np.linalg.norm(mid - o); push = h * .55 * np.sqrt(np.clip(1 - d ** 2, 0, 1)) * (depth > .02); X, Y, Z = X + inn[0] * push, Y + inn[1] * push, Z + inn[2] * push
        c = c + (hexa('fff0b4') - c) * (window(.98, 1.12, d, .07))[..., None]; c = c + (blend('a8560f', 'f0a02c', ease(.25, 1, d)) - c) * ease(1.02, .93, d)[..., None]
    s.wear('Moon • belly', sheet('b', X, Y, Z, c, T.snow_(), flip=True))


# ---------------------------------------------------------------- the road
def climb(a):
    """From blue snow over pink clouds to cheese."""
    t = ease(UP, EDGE + 6, a); return np.where((t < .5)[..., None], blend('a3b9f7', 'f0bdec', t * 2), blend('f0bdec', 'ffd24a', t * 2 - 1))
def road(s):
    for k, (a0, a1) in enumerate(sand):
        me = db.meshes['Packed snow • %04d' % max(a0, 0)]; rows = ceil(a1 - a0) + 1; w = len(me.vertices) // rows; assert w * rows == len(me.vertices); a = np.linspace(a0, a1, rows); q = points(me).reshape(rows, w, 3); x, y, t = line(a); u = (q[..., 0] - x[:, None]) * np.sin(t)[:, None] - (q[..., 1] - y[:, None]) * np.cos(t)[:, None]; A = np.repeat(a[:, None], w, 1)
        r = racing(a)[:, None]; base = climb(A); on = ease(over - ARCH, over - ARCH + 3, A) * ease(over + ARCH, over + ARCH - 3, A); base = base + (hexa('86d6ee') - base) * on[..., None]; soft = blend(base, 'ffffff', .12 + .1 * waves(q[..., 0], q[..., 1], 26, 7))          # one tone per point
        m, face = faces(me); lv = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', lv); lv = lv.reshape(-1, 3); row, col_ = (lv // w).min(1), (lv % w).min(1); U = (u[row, col_] + u[row, col_ + 1]) / 2; R = r[row, 0]; f = np.abs(U) - R; aa = a[row] + .5
        c = soft.reshape(-1, 3)[lv]; cloud = climb(aa); rib = (col_ % 2 == 0) & (f < -1.28); c = np.where(rib[:, None, None], c * .945, c)                                          # the grooves of the snow groomer
        far = np.where((aa > UP - 20)[:, None], blend(blend('ffffff', cloud, .35), 'fff3c4', ease(EDGE - 70, EDGE, aa)), hexa('eeeeff')); pick = [((f > -1.28) & (f < -.9), hexa(CREAM)), ((f >= -.9) & (f < .1), np.where((np.floor(row / 3) % 2 == 0)[:, None], hexa(NIGHT), hexa('fff3d6'))), ((f >= .1) & (f < .36), hexa('ffffff')), (f >= .36, far)]
        for which, tone in pick: c = np.where(which[:, None, None], np.broadcast_to(tone, (len(c), 3))[:, None], c)
        paint(me, c.reshape(-1, 3))
    for i in range(3):
        me = db.meshes['Kick %d • deck' % (i + 1)]; m, face = faces(me); x, y, t = line(J[i]); l = (m[:, 0] - x) * np.cos(t) + (m[:, 1] - y) * np.sin(t); k = np.floor(l / 1.01).astype(int); c = np.where((k % 2 == 0)[:, None], hexa('b77a48'), hexa('a5683a')); u = np.abs((m[:, 0] - x) * np.sin(t) - (m[:, 1] - y) * np.cos(t)); c = np.where((u > 13.5)[:, None], hexa(NIGHT), c); paint(me, c[face])
        me = db.meshes['Runout %d • snow' % (i + 1)]; m, face = faces(me); paint(me, blend('ffffff', 'cdd3f8', .5 + .5 * np.sin(m[:, 0] * .8) * np.sin(m[:, 1] * .7))[face])
    # ---- The two shortcuts: six roofs, and a gutter of ice
    for i, name in enumerate(cut_names):
        me = db.meshes[name + ' • boardwalk']; m, face = faces(me); x, y, t = line(cuts[i][0]); l = (m[:, 0] - x) * cos(t) + (m[:, 1] - y) * sin(t); u = (m[:, 0] - x) * sin(t) - (m[:, 1] - y) * cos(t); w = np.array([float(shortcut_width(i, v)) for v in l]); cell = np.floor((u / w + 1) * 7).astype(int); row = np.floor(l).astype(int); edge = np.abs(u) > w * .86
        if i == 0:
            d = (TOWN[1] - TOWN[0]) / 6; house = np.floor((l - TOWN[0]) / d).astype(int); inside = (house >= 0) & (house < 6); roof = np.array([hexa(c) for c in ('c9473f', '3f8f86', '8a5cc0', 'c9473f', '3f77c4', '3f8f86')])[np.clip(house, 0, 5)]; tile = np.where(((row + cell) % 2 == 0)[:, None], roof, roof * .86); ridge = np.abs((l - TOWN[0]) / d % 1 - .0) * d < 1.1
            c = np.where(inside[:, None], tile, np.where((row % 2 == 0)[:, None], hexa('c88a52'), hexa('b4763f'))); snow = waves(m[:, 0], m[:, 1], 13, 9) + .5 * (np.abs(u) / w) > .62; c = np.where((snow & inside)[:, None], hexa('f4f3ff'), c); c = np.where((ridge & inside)[:, None], hexa(CREAM), c)
        else: c = blend('8fe0f2', '5fb9e6', ease(.2, .8, np.abs(u) / w)); c = np.where((row % 6 < 1)[:, None], hexa('c9f6fd'), c); c = np.where((np.abs(np.abs(u) / w - .5) < .08)[:, None], hexa('e8fdff'), c)
        c = np.where(edge[:, None], np.where((np.floor(l / 2) % 2 == 0)[:, None], hexa(NIGHT), hexa(CREAM)), c); paint(me, c[face])
    # ---- Orange arrows wherever the road throws you up: thin overlays with sharp edges, so the road needs no more points
    v, f, col = [], [], []
    def arrows(at, a, half, slope, c, n=8, thick=1.5, lift=.07):
        """An arrowhead across the road, pointing on. at(a, u) gives a point on the surface."""
        us = np.linspace(-half, half, 2 * n + 1); steps = 4
        for j in range(steps + 1):
            for u in us: p = at(a - slope * abs(u) - thick + thick * j / steps, u); v.append((float(p[0]), float(p[1]), float(p[2]) + lift)); col.append(hexa(c))
        b = len(v) - (steps + 1) * len(us); W = len(us)
        for j in range(steps): f.extend((b + j * W + i, b + j * W + i + 1, b + (j + 1) * W + i + 1, b + (j + 1) * W + i) for i in range(W - 1))
    for p, _ in crests:
        for q, c in ((.3, 'ffb14a'), (-2.4, ORANGE), (-5.1, ORANGE)): arrows(cross, p + q, float(racing(p)) - 2, .32, c)
    for p, (h, _) in zip(lips, HOPS):
        z = np.arange(p + .2, p - RAMP * h * .8, -3.4)
        for i, q in enumerate(z): arrows(cross, q, float(racing(q)) - 2, .32, GOLD if i % 2 == 0 else ORANGE, thick=1.9)
    for i, p in enumerate(J):
        def deck_(a, u, i=i): x, y, t = line(a); return x + sin(t) * u, y - cos(t) * u, ramp_z(i, a, u)
        for k, q in enumerate(np.arange(p - .3, p - 13.5, -3.3)): arrows(deck_, q, 12.6, .38, ORANGE if k % 2 == 0 else CREAM, thick=2.)
    for p in (72., 118.):
        for q, c in ((.6, 'ffb14a'), (-2.1, ORANGE), (-4.8, ORANGE)): arrows(lambda l, u: short(0, l, u), p + q, float(shortcut_width(0, p)) * .8, .4, c)
    for l in np.arange(64, cutlen(1) - 50, 18): arrows(lambda l, u: short(1, l, u), l, float(shortcut_width(1, l)) * .5, .7, 'ffffff', n=4, thick=1.3)
    me = db.meshes.new('Line • arrows'); me.from_pydata(v, [], f); me.materials.append(db.materials['Marine enamel']); me.color_attributes.new('Dye', 'BYTE_COLOR', 'POINT'); paint(me, np.array(col)); s.put(me, 8, (0, 0, 0))
    for name in ('Line • START', 'Line • FINISH'):
        me = db.meshes[name]; m, face = faces(me); raw = np.empty(len(me.vertices) * 4, 'f'); me.color_attributes['Dye'].data.foreach_get('color', raw); dark = raw.reshape(-1, 4)[:, 0] < .4; paint(me, np.where(dark[:, None], hexa(NIGHT), hexa('ffffff' if name.endswith('START') else 'fff0b0')))
    # ---- The bridge of ice keeps its shape, because you drive on it
    me = db.meshes['Ice bridge']; m, face = faces(me); no = np.empty(len(me.polygons) * 3, 'f'); me.polygons.foreach_get('normal', no); no = no.reshape(-1, 3); k = np.arange(len(m)); paint(me, np.where((no[:, 2] > .3)[:, None], hexa('a9e9f6'), np.where((np.abs(no[:, 2]) < .5)[:, None], blend('6fc3ea', 'b5effa', (k // 11 % 3) / 2), blend('3f86cf', '64ade0', (k // 11 % 2))))[face])


def cloud_road(s):
    """What carries the road through the sky: lumps of cloud, warm where the sun gets to them, violet below."""
    a = np.arange(SKY - 8, EDGE + 6.1, 2.2); w = np.array([float(shoulder(q)) for q in a])[:, None] + 2.; t = np.linspace(0, 1, 23)[None]; A = a[:, None] + 0 * t; ang = t * pi; puff = 1 + .28 * np.sin(A * .37 + 5 * t) * np.sin(A * .23 + 9 * t + 1) + .16 * np.sin(A * .9 + 13 * t); side = np.cos(ang); out = 1.9 * puff * np.sin(np.minimum(ang, pi - ang) * 1.2 + .1) * (np.abs(side) > .3)
    u = np.sign(-side) * np.abs(side) ** .55 * w + np.sign(-side) * out; h = .12 + 7.2 * np.sin(ang) ** .8 * puff; u[:, 0], u[:, -1], h[:, 0], h[:, -1] = -w[:, 0], w[:, 0], .02, .02; x, y, tt = line(A); z = surface(A, np.clip(u, -w, w)) - h
    c = blend('fff1ea', 'a98fdc', ease(.3, 7, h)); c = c + (hexa('ffc9b4') - c) * (window(1, 3.2, h, 1.4) * .7)[..., None]; e = ease(EDGE - 120, EDGE, A); c = c + (blend('ffe9a0', 'd98a3a', ease(.3, 7, h)) - c) * e[..., None]
    s.wear('Cloud road', sheet('c', x + np.sin(tt) * u, y - np.cos(tt) * u, z, c, T.snow_(), flip=True))
    puffs = [P.puff(k) for k in range(3)]
    for k, me in enumerate(puffs):
        me.name = 'Cloud %d' % (k + 1); q = points(me); z = q[:, 2]; c = blend('9a8ad8', 'fbe3f2', ease(-5, 3, z)); c = c + (hexa('fff4ea') - c) * ease(3, 7, z)[:, None]; paint(me, c)
    g = np.random.default_rng(31)
    for i, p in enumerate(np.arange(UP - 6, EDGE - 10, 13.)):
        k = (-1) ** i; size = g.uniform(.6, 1.5); u = k * (float(shoulder(p)) + 5 + 10 * size + g.uniform(0, 26)); s.put(puffs[i % 3], 12, at_(p, u, -4 - 7 * size - g.uniform(0, 9)), g.uniform(0, tau), size)
    for i in range(34):                                                    # and more of them further away, at the height of the road
        p = g.uniform(UP - 40, L - 30); u = g.choice([-1, 1]) * g.uniform(110, 420); s.put(puffs[i % 3], 12, at_(p, 0, g.uniform(-26, 24)) + V((sin(yaw(p) + pi / 2), -cos(yaw(p) + pi / 2), 0)) * u, g.uniform(0, tau), g.uniform(1.6, 3.6))


# ---------------------------------------------------------------- what stands along it
def houses(s):
    n = 6; t = yaw(cuts[0][0]); d = (TOWN[1] - TOWN[0]) / n; spots = []
    for k in range(n): l = TOWN[0] + d * (k + .5); top = min(float(deck(0, l + e)) for e in np.linspace(-d / 2, d / 2, 7)) - .35; w = float(shortcut_width(0, l)); p = cut_at(0, l); g = min(s.ht(*cut_at(0, l, u)[:2]) for u in (-6, 0, 6)) - .3; spots.append(((p.x, p.y, g), t, 2 * w - 1.2, d - 3, top - g))
    s.wear('Chalets', T.chalets(spots)); me = db.meshes['Chalet Roofs • posts']; m, face = faces(me); paint(me, np.tile(hexa(T.LOG_DARK), (len(me.vertices), 1)))
    p = J[1]; top, foot = [], []
    for i, u in enumerate(np.arange(-26, 26.1, 2.6)): a = at_(p, u) + ahead(p, .9); a.z = float(ramp_z(1, p, u)) - 1.7; e = a + ahead(p, 2.4 + .8 * sin(i * 2.3)); e.z = float(grade(p + 24)) - 11; top.append(tuple(a)); foot.append(tuple(e))
    s.wear('Frozen waterfall', T.frozen_fall(top, foot, tuple(ahead(p))))
    p = T.Piece('Icicles', 60); g = np.random.default_rng(3)                 # icicles under the bridge, but not where the road passes below
    for v in np.arange(-ARCH + 3, ARCH - 5, 4.):
        if abs(v + 2) < 20: continue
        for k in (-1, 1): q, e = (at_(over + b, k * (float(shoulder(over + b)) + 1.9), -.9) for b in (v, v + 4)); p.add(T.icicles(tuple(q), tuple(e), 4, int(900 + v * 3 + k), .6, 2.2, .24))
    s.put(p.mesh(), 7, (0, 0, 0))


def gates(s):
    s.dress('Race derby • START', T.gate('BLACK RUN', float(shoulder(4.)) + 3.4)); s.dress('Race derby • FINISH', T.gate('FINISH', float(shoulder(L)) + 3.4, True))
    for j, p in enumerate(bridges, 1): side = max(float(shoulder(a)) for a in (p - 2, p, p + 2)) + (18, 7, 14)[j - 1]; s.dress('Breakaway • trestle %d' % j, T.trestle(side, j))
    for j, me in enumerate((T.gondola(), T.cannon(), T.satellite()), 1): s.wear('Breakaway • cargo span %d' % j, me)


def furniture(s):
    s.wear('PASS_Post', T.post()); s.wear('Sail 0', T.sail()); s.wear('Ring', T.ring()); s.wear('Plain fir 8', T.fir(0)); s.wear('Plain fir 12', T.fir(1))
    for word, small, w in (('CHALET ROOFS', 'QUIET HOURS: ALWAYS', 9), ('BOB RUN', 'NO BOB NEEDED', 9), ('CLOSED', None, 9), ('FROZEN WATERFALL', None, 12), ('SKI JUMP', None, 9), ('LAST LIFT UP', 'NEXT STOP: MOON', 9)): s.signs[word] = T.sign(word, small, w)
    for o, me in zip([o for o in sorted(s.cols[8].objects, key=lambda o: o.name) if o.data.name.startswith('Course sign')], s.signs.values()): o.data.name += ' plain'; o.data = me


def fun(s):
    """Everything to look at. All of it beside the road, none of it solid."""
    b = [o for o in s.cols[7].objects if o.data.name == 'Weather balloon'][0]; b.rotation_euler.z = yaw(lips[2]) - .35; s.wear('Weather balloon', T.balloon()); s.wear('Record holder', T.judges())
    x, y, t = line(at(7) + 118.); r = 50; mx, my = float(x - sin(t) * r), float(y + cos(t) * r); s.put(T.fondue(), 7, (mx, my, s.ht(mx, my) - .6), t + 2.2, 1.75)                       # in the middle of the ice loop
    off = lambda p, k, more: k * (float(shoulder(p)) + more)
    s.stand(T.frozen_surfer(), J[1] + 74, off(J[1] + 74, -1, 7), .5, 1.25); s.stand(T.frozen_fish(), J[1] + 92, off(J[1] + 92, 1, 7), -.5, 1.25)
    men = [T.snowman(k) for k in range(3)]
    for p, k, more, i in ((52, 1, 5, 0), (60, 1, 7, 2), (at(7) + 120, 1, 5, 1), (at(7) + 127, 1, 6, 2), (at(7) + 134, 1, 5, 0), (at(7) + 141, 1, 7, 1), (at(7) + 163, 1, 6, 2), (J[2] - 58, -1, 5, 0), (at(4) - 30, 1, 6, 1)): s.stand(men[i], p, off(p, k, more), -k * .5, 1.25)
    bird = T.penguin(); g = np.random.default_rng(6)
    for p, k in ((26, -1), (J[0] - 44, -1), (J[1] - 46, -1), (J[2] - 46, 1), (at(8) + 40, 1), (at(9) - 30, -1)):
        spots = [(i * 2.4 + g.uniform(-.6, .6), 4 + g.uniform(0, 2.5), g.uniform(-.5, .5), g.uniform(.95, 1.35)) for i in range(4)]
        while max(s.steep(at_(p + l, off(p + l, k, u))) for l, u, *_ in spots) > .8: p += 2.          # on to the next flat place: against the wall of the ice bridge they'd hang in the air
        for l, u, turn, size in spots: s.stand(bird, p + l, off(p + l, k, u), -k * (1.1 + turn), size)
    l = cutlen(1) * .52; q = cut_at(1, l, float(shortcut_width(1, l)) + 7.5); s.put(T.bob(), 7, (q.x, q.y, s.ht(q.x, q.y) - .1), yaw(cuts[1][0]) + .5, 1.1)
    # ---- The last lift up, on the right of the climb. Its masts stand on clouds
    far = lambda p: float(shoulder(p)) + 34.; spots = list(np.arange(UP + 6, EDGE - 4, 61.)); mast = T.mast(); tops = []
    for p in spots: q = at_(p, far(p), 1.5); s.put(mast, 7, q, yaw(p)); tops.append((q + V((0, 0, 15.2)), yaw(p)))
    lines = []; seats = [T.chair(0), T.chair(1)]
    for e in (-3, 3):
        way = []
        for (p, a), (q, b) in zip(tops, tops[1:]):
            p, q = p + V((cos(a), sin(a), 0)) * e, q + V((cos(b), sin(b), 0)) * e; n = 10; pts = [p.lerp(q, i / n) - V((0, 0, 2.6 * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]; way += pts[:-1]
            for i in (3, 8): s.put(seats[e > 0], 7, pts[i] - V((0, 0, .1)), a + (0 if e > 0 else pi))
        lines.append([tuple(v) for v in way + [q]])
    s.put(T.ropes(lines), 8, (0, 0, 0))


def distance(s):
    """Far away, only to look at: villages in the valley, woods, mountains, stars, and the moon's own things."""
    homes = [T.village(k) for k in range(3)]
    for i, (p, u) in enumerate(VALLEY): q = at_(p, u); s.put(homes[i % 3], 12, (q.x, q.y, s.ht(q.x, q.y) - .5), i * 1.3, 1.5)
    woods = [T.wood(k) for k in range(3)]; g = np.random.default_rng(44); taken = [(at_(p, u).x, at_(p, u).y, 40) for p, u in VALLEY]; n = 0
    lx, ly, _ = line(np.arange(-60, L, 4.)); cl = np.hstack([np.array(short(i, np.arange(0, cutlen(i), 4.))[:2]) for i in (0, 1)])
    while n < 90:
        x, y = g.uniform(-420, 1000), g.uniform(-1000, 420); d = np.hypot(lx - x, ly - y).min()
        if d < 95 or d > 420 or np.hypot(cl[0] - x, cl[1] - y).min() < 60 or hypot((x - MOON[0]) / 330, (y - MOON[1]) / 285) < 1 or hypot((x - SKI[0]) / 330, (y - SKI[1]) / 285) < 1 or any(hypot(x - a, y - b) < r for a, b, r in taken): continue
        hits = [s.ht(x + a, y + b) for a, b in ((0, 0), (12, 0), (-12, 0), (0, 12), (0, -12))]
        if max(hits) - min(hits) > 13: continue
        taken.append((x, y, 26)); s.put(woods[n % 3], 12, (x, y, min(hits) - .3), g.uniform(0, tau), g.uniform(.85, 1.35)); n += 1
    peaks = [T.mountain(k) for k in range(4)]
    for i in range(30): a = tau * i / 30 + g.uniform(-.06, .06); f = 1 + .13 * (i % 2) + g.uniform(-.03, .03); s.put(peaks[int(g.integers(4))], 12, (550 + 1700 * f * cos(a), -450 + 1560 * f * sin(a), -40), g.uniform(-.5, .5), g.uniform(1.5, 2.6))
    sky = P.stars(); q = points(sky); idx = np.empty(len(sky.loops), 'i'); sky.loops.foreach_get('vertex_index', idx); tot = np.empty(len(sky.polygons), 'i'); sky.polygons.foreach_get('loop_total', tot); keep = [f.index for f in sky.polygons if f.center.normalized().z > .3]; import bmesh; b = bmesh.new(); b.from_mesh(sky); b.faces.ensure_lookup_table(); ok = set(keep); bmesh.ops.delete(b, geom=[f for f in b.faces if f.index not in ok], context='FACES'); b.to_mesh(sky); b.free(); s.put(sky, 12, (550, -450, 0), 0, 2.4)
    # ---- What stands on the moon already, seen from the climb
    look = np.load(HERE.parent / 'data/neighbours-look.npz'); up = FINISH - float(np.load(HERE.parent / 'data/neighbours.npz')['moon_gate'][2]) + .08; make = dict(swan=P.swan, lever=P.lever, arm=P.lever_arm, jumper=P.jumper, puff0=lambda: P.puff(0), puff1=lambda: P.puff(1), puff2=lambda: P.puff(2)); made = {}
    for n, (kind, m) in enumerate(json.loads(str(look['things']))):
        if kind not in make or (kind.startswith('puff') and n % 5 > 1): continue                                                                                                 # fewer clouds than on the map itself, so the cheese shows
        m = Matrix(m); m.translation += V((*MOON, up)); p = m.translation; d = np.hypot(lx - p.x, ly - p.y).min(); a, u, _ = nearest(np.array([p.x]), np.array([p.y]), L - 80, L + 60, 1.)
        if d < 16 or (kind.startswith('puff') and abs(u[0]) < 48 and d < 70): continue
        if kind not in made: made[kind] = make[kind](); made[kind].name = 'Moon thing • ' + kind
        o = s.put(made[kind], 12, (0, 0, 0)); o.matrix_world = m


def evening():
    """A low sun behind the start, so the whole run lies in warm light and every bump throws a long blue shadow."""
    o = db.objects['Winter sun']; o.rotation_euler = V((-.80, -.36, .47)).normalized().to_track_quat('Z', 'Y').to_euler(); o.data.color = (1, .80, .60); o.data.energy = 4.2


def place():
    s = Stage(); s.signs = {}
    houses(s); cloud_road(s); gates(s); furniture(s); fun(s); distance(s); belly(s); road(s); land(s); evening()
    bpy.context.view_layer.update(); return s
