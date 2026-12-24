"""Concept pictures of the five new bosses: simple shapes, next to our real models.
python concept.py cast                          freezes one pose of the real models once
python concept.py <boss>|lineup [percent] [samples] [suffix]
Reads the sibling art folders and never changes them. Works in WORK, writes the pictures to OUT."""
import bpy, sys, os, glob, site, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); ART = os.path.join(ROOT, 'art')
for p in site.getsitepackages(): sys.path += glob.glob(p + '/bpy/*/python/lib/python*/site-packages')
sys.path.insert(0, os.path.join(ART, 'bosses', 'source'))
from kit import *
import anim
WORK = os.environ.get('WORK', '/tmp/c'); OUT = os.environ.get('OUT', WORK); D = bpy.data; T0 = time.time()
FONT = os.path.join(ART, 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
PINK, TEAL, NAVY, GOLD, WHITE, DARK = 'ff3d8b', '17a398', '1d2b52', 'e8a838', 'fff8ec', '23182a'


# ---------------------------------------------------------------- tools
_m = {}
def mat(c, rough=.42, metal=0, coat=0, em=0, vary=.07, soft=0):
    k = (c, rough, metal, em, soft)
    if k in _m: return _m[k]
    m = D.materials.new('c' + c); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; m.diffuse_color = rgb(c)
    p.inputs['Base Color'].default_value = rgb(c); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal; p.inputs['Coat Weight'].default_value = coat
    if em: p.inputs['Emission Color'].default_value = rgb(c); p.inputs['Emission Strength'].default_value = em
    elif vary:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .5; n.inputs['Detail'].default_value = 3; h = nt.nodes.new('ShaderNodeHueSaturation'); r = nt.nodes.new('ShaderNodeMapRange')
        r.inputs[3].default_value = 1 - vary * 2.4; r.inputs[4].default_value = 1 + vary * 1.6; g = nt.nodes.new('ShaderNodeNewGeometry')
        nt.links.new(g.outputs['Position'], n.inputs['Vector']); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], h.inputs['Value']); h.inputs['Color'].default_value = rgb(c); nt.links.new(h.outputs[0], p.inputs['Base Color'])
    if soft: p.inputs['Subsurface Weight'].default_value = soft; p.inputs['Subsurface Scale'].default_value = .3
    _m[k] = m; return m


def text(s, loc, size, c, right=X, up=Z, depth=.05, align='CENTER', width=1, em=0):
    cu = D.curves.new('t', 'FONT'); cu.body = s; cu.font = D.fonts.load(FONT, check_existing=True); cu.size = size; cu.extrude = depth; cu.align_x = align; cu.align_y = 'CENTER'; cu.resolution_u = 4
    o = D.objects.new('text', cu); bpy.context.scene.collection.objects.link(o); r, u = V(right).normalized(), V(up).normalized(); n = r.cross(u)
    o.matrix_world = Matrix.Translation(V(loc)) @ Matrix((r * width, u, n)).transposed().to_4x4(); cu.materials.append(mat(c, .5, em=em)); return o


def surface(obs):
    from mathutils.bvhtree import BVHTree
    v, f = [], []
    for o in obs: k = len(v); v += [o.matrix_world @ q.co for q in o.data.vertices]; f += [tuple(i + k for i in p.vertices) for p in o.data.polygons]
    t = BVHTree.FromPolygons(v, f)
    def on(p, n, lift=0, far=12):
        """The point of the surface at p, seen from outside along -n, and its normal."""
        n = V(n).normalized(); h = t.ray_cast(V(p) + n * far, -n); return (h[0] + h[1] * lift, h[1]) if h[0] else (V(p), n)
    return on


def eye(m, c, r, look=(0, -1, 0), lid=None, lidc=None, iris=.56, sq=1):
    """White ball, teal iris, big pupil, a light, and a lid that covers a share of it."""
    c = V(c); d = V(look).normalized(); m.ball(c, (r, r, r * sq), mat(WHITE, .16, vary=0, coat=.6), 28, 16)
    for k, col, a in ((iris + .06, '0c5b57', .985), (iris, '22b8ad', 1.0), (iris * .56, '10131f', 1.012)):
        rr = r * k; z = sqrt(max(r * r - rr * rr, 0)); m.lathe(c, d, [(z * a - .02 * r, rr), (z * a + .035 * r, rr * .97), (r * a + .01 * r, rr * .55), (r * a + .02 * r, 0.0001)], mat(col, .12, vary=0, coat=.8), 28)
    s = d.cross(Z).normalized(); u = s.cross(d); p = c + (d * .93 - s * .3 + u * .34).normalized() * r * 1.03; m.ball(p, r * .13, mat('ffffff', .1, em=.8), 12, 8)
    if lid:
        q = d.to_track_quat('-Y', 'Z').to_matrix(); R = r * 1.07; rows = []
        for i in range(9):
            t = lid * i / 8; e = V((0, -cos(pi * .5 - t), sin(pi * .5 - t)))
            rows.append([c + q @ V((sin(g) * R, -cos(g) * R * sin(t), cos(t) * R * 1.0)) for g in np.linspace(-pi * .62, pi * .62, 19)])
        k = len(m.v); m.v += [p for w in rows for p in w]; L = mat(lidc, .4)
        for i in range(8):
            for j in range(18): m.face((k + i * 19 + j, k + i * 19 + j + 1, k + i * 19 + 20 + j, k + i * 19 + 19 + j), L)


def ring(m, c, n, R, r, mt, k=48, sx=1):
    d = V(n).normalized(); u = (X if abs(d.x) < .8 else Y); v = d.cross(u).normalized(); u = v.cross(d); m.tube([V(c) + u * cos(t) * R * sx + v * sin(t) * R for t in np.linspace(0, tau, k, endpoint=False)], r, mt, 10, axis=d, closed=True)


def wavy(m, outline, z0, z1, mt, waves, out=.12, amp=.18):
    """A cloth hanging around an outline, with a scalloped rim."""
    n = len(outline); k = len(m.v); L = 6; cen = sum((V((*p, 0)) for p in outline), V()) / n
    for i in range(L):
        t = i / (L - 1)
        for j, p in enumerate(outline):
            q = V((*p, 0)); d = (q - cen).normalized(); w = abs(sin(pi * waves * j / n)); m.v.append(q + d * (.03 + out * t * (.5 + .9 * w)) + Z * (z0 + (z1 - amp * w - z0) * t))
    for i in range(L - 1):
        for j in range(n): m.face((k + i * n + j, k + i * n + (j + 1) % n, k + (i + 1) * n + (j + 1) % n, k + (i + 1) * n + j), mt)


def rrect(w, l, r, n=200):
    """Points around a rounded rectangle, half sizes w and l."""
    p = []
    for cx, cy, a0 in ((w - r, l - r, 0), (-w + r, l - r, pi / 2), (-w + r, -l + r, pi), (w - r, -l + r, 1.5 * pi)): p += [(cx + r * cos(a0 + a), cy + r * sin(a0 + a)) for a in np.linspace(0, pi / 2, 12)]
    P = np.array(p + p[:1]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.linspace(0, s[-1], n, endpoint=False); return list(zip(np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])))


def scales(m, on, pts, size, mt, lift=.0, tilt=.35, flat=.16):
    """Feathers or plates: (point, outward, down direction) on a surface."""
    for p, n, dn in pts:
        q, no = on(p, n, lift); dn = V(dn); dn = (dn - no * dn.dot(no)).normalized(); dn = (dn + no * tilt).normalized(); no2 = (no - dn * no.dot(dn)).normalized(); s = dn.cross(no2); a, b = size
        m.loft([(q - dn * b * .5, V(), V()), (q - dn * b * .3 + no2 * .03, s * a * .34, no2 * a * flat), (q + dn * b * .1, s * a * .5, no2 * a * flat), (q + dn * b * .36, s * a * .4, no2 * a * flat * .8), (q + dn * b * .5, s * a * .12, no2 * a * flat * .3), (q + dn * b * .53, V(), V())], mt, 10)


def heart(m, c, r, mt, thick=.3):
    pts = [(16 * sin(t) ** 3 / 17, (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) / 17) for t in np.linspace(0, tau, 44, endpoint=False)]
    rows = []; k = len(m.v)
    for y, s in ((-thick, .72), (-thick * .75, .92), (0, 1), (thick * .75, .92), (thick, .72)): rows.append([V(c) + V((a * s * r, y * r, (b * s + (1 - s) * .1) * r)) for a, b in pts])
    m.v += [p for q in rows for p in q]; n = len(pts)
    for i in range(4):
        for j in range(n): m.face((k + i * n + j, k + (i + 1) * n + j, k + (i + 1) * n + (j + 1) % n, k + i * n + (j + 1) % n), mt)
    m.face([k + j for j in range(n)], mt, True); m.face([k + 4 * n + j for j in range(n)][::-1], mt, True)


# ---------------------------------------------------------------- 6 · Lord Thermidor
def thermidor():
    red, dark, silver, cloth, gold, navy = mat('e2321f', .3, coat=.5), mat('a81d17', .34, coat=.4), mat('cfd6de', .18, .9, vary=0), mat('fffaf0', .7), mat(GOLD, .28, .8), mat(NAVY, .45)
    m = Mesh(); B = 3.35                                                     # height of the table top
    m.box((0, .6, B), (3.0, 4.5, .16), silver, .08); m.box((0, .6, 1.35), (2.8, 4.2, .13), silver, .06)
    for x in (-1, 1):
        for y in (-3.4, 4.6):
            m.tube([(x * 2.7, y, 1.2), (x * 2.7, y, B)], .16, gold, 12); m.tube([(x * 2.7, y, .85), (x * 2.7, y, 1.4)], .22, silver, 10); wob = .5 if (x < 0 and y < 0) else 0; ax = V((cos(wob), sin(wob), 0))
            c = V((x * 2.7, y, .8)); m.lathe(c - ax * .32, ax, [(0, .45), (.05, .74), (.2, .8), (.44, .8), (.59, .74), (.64, .45)], navy, 28); m.lathe(c - ax * .37, ax, [(0, .2), (.06, .36), (.68, .36), (.74, .2)], gold, 20)
    m.tube([(-2.7, 5.1, B), (-2.7, 6.2, 5.0), (2.7, 6.2, 5.0), (2.7, 5.1, B)], .16, gold, 12)
    wavy(m, [(x, y + .6) for x, y in rrect(3.05, 4.55, .5, 240)], B + .19, 2.25, cloth, 22); m.loft([(V((0, .6, B + .2)), X * 3.02, Y * 4.52)], cloth) if False else m.box((0, .6, B + .17), (3.03, 4.53, .05), cloth, .04)
    m.lathe((0, .2, B + .22), Z, [(0, 2.0), (.1, 2.3), (.28, 2.75), (.34, 2.75), (.2, 2.1), (.18, 0.001)], silver, 48)
    # upright body, tail over the back like a folded napkin
    prim = [('+', ell((0, 0, 5.9), (1.75, 1.45, 2.2)), 0), ('+', ell((0, -.25, 8.05), (1.42, 1.3, 1.15)), .7), ('+', cone((0, -1.2, 8.35), (0, -2.05, 8.75), .42, .12), .4)]
    body = solid('body', prim, 30000, red, .07); on = surface([body])
    tail = curve([(0, .9, 4.8, 1.5), (0, 2.4, 4.9, 1.42), (0, 3.9, 4.75, 1.25), (0, 5.2, 4.1, 1.05), (0, 5.9, 3.1, .85)], 2)
    for i, (x, y, z, r) in enumerate(tail): d = V(tail[min(i + 1, len(tail) - 1)][:3]) - V(tail[max(i - 1, 0)][:3]); d.normalize(); u = d.cross(X).normalized(); m.lathe(V((x, y, z)) - d * .35, d, [(0, r * .8), (.12, r * .98), (.5, r * 1.02), (.78, r * .9)], red if i % 2 else dark, 26)
    for a in (-.9, -.45, 0, .45, .9): d = V((sin(a), .35, -cos(a))).normalized(); m.loft([(V((0, 5.95, 2.9)) + d * t, X.lerp(d.cross(Y).normalized(), .6) * w, Y * .13) for t, w in ((0, .25), (.6, .5), (1.4, .68), (1.9, .5), (2.05, .12))], red if abs(a) != .45 else dark, 12)
    # plates on the back and shoulders, shirt, bow tie
    for z, w in ((6.9, 1.6), (6.0, 1.86), (5.1, 1.84)): m.tube([on((sin(a) * w, -cos(a) * w, z), (sin(a), -cos(a), 0), .0)[0] for a in np.linspace(.95, tau - .95, 30)], (.22, .12), dark, 8, axis=Z)
    shirt = solid('shirt', [('+', ell((0, -1.0, 5.75), (1.08, .62, 1.75)), 0)], 5000, cloth, .06)
    for z in (6.3, 5.6, 4.9): p, _ = surface([shirt])((0, -1, z), (0, -1, 0)); m.ball(p, .12, gold, 14, 8)
    bk = mat('191522', .5); p = V((0, -1.62, 7.12)); m.ball(p, (.24, .2, .24), bk, 14, 8)
    for s in (-1, 1): m.loft([(p + X * s * t, Z * h, Y * .13) for t, h in ((.1, .14), (.5, .42), (.95, .56), (1.05, .5))], bk, 14, k=.7)
    # face
    for s in (-1, 1):
        m.tube([(s * .55, -.65, 8.8), (s * .8, -.95, 9.6)], [.34, .3], red, 16); eye(m, (s * .86, -1.08, 10.05), .78, (s * .05, -1, -.12), 1.35, 'c72818')
        lock(m, [(s * .5, -1.35, 8.75), (s * 1.6, -2.1, 9.7), (s * 3.0, -1.8, 11.2), (s * 4.3, -1.0, 11.5), (s * 4.9, -.8, 10.7), (s * 4.45, -.9, 10.2), (s * 4.1, -.9, 10.55)], [.17, .15, .13, .11, .09, .07, .05], dark, 10, 6)
        lock(m, [(s * .12, -1.95, 8.05), (s * .75, -2.05, 7.75), (s * 1.35, -1.8, 7.95), (s * 1.6, -1.65, 8.45), (s * 1.35, -1.7, 8.6)], [.13, .17, .13, .08, .03], dark, 10, 6)
    m.tube(curve([(-.5, -1.5, 7.72), (-.15, -1.62, 7.52), (.3, -1.6, 7.52), (.62, -1.42, 7.78)], 5), .055, mat('4a0d12', .6), 8)
    ring(m, (.88, -1.75, 10.02), (.05, -1, -.12), .74, .1, gold); m.lathe((.88, -1.72, 10.02), (.05, -1, -.12), [(0, .7), (.02, .7)], mat('d9f4ff', .05, 0, 1), 32) if False else None
    m.tube(curve([(1.6, -1.72, 9.9), (2.1, -1.5, 9.0), (1.7, -1.45, 7.9), (1.2, -1.45, 7.1)], 8), .045, gold, 6)
    # arms and the two claws
    blue = mat('2f7fe0', .5); lem = mat('ffe14a', .5)
    for s, k in ((-1, 1.16), (1, 1.0)):
        for a, b, r in (((s * 1.45, -.2, 6.7), (s * 2.9, -.7, 5.9), .52), ((s * 2.9, -.7, 5.9), (s * 3.7, -1.3, 7.0), .5)): m.tube([a, V(a).lerp(V(b), .5), b], [r * .8, r, r * .78], red, 18); m.ball(b, r * .98, dark, 18, 10)
        c = V((s * 4.35, -1.55, 8.5)); T = lambda x, y, z: tuple(c + V((s * x, y, z)) * k)
        cl = solid('claw', [('+', cone(T(-.45, 0, -1.3), T(-.1, 0, -.1), .5 * k, 1.12 * k, ((0, 1, 0), .72)), 0), ('+', chain([T(.45, 0, .2), T(.95, 0, 1.5), T(.55, 0, 2.7)], [.92 * k, .72 * k, .16 * k], .2), .45), ('+', chain([T(-.7, 0, .2), T(-1.15, 0, 1.2), T(-.75, 0, 2.2)], [.62 * k, .5 * k, .14 * k], .2), .3), ('-', chain([T(-.12, 0, 2.9), T(-.18, 0, 1.9), T(-.12, 0, .95)], [.42 * k, .26 * k, .12 * k], .1), .12)], 16000, red, .065)
        co = surface([cl]); cz = 1.55
        band = [co(V(T(0, 0, cz)) + V((cos(a), sin(a), 0)) * .1, (cos(a), sin(a), 0), .09)[0] for a in np.linspace(0, tau, 40, endpoint=False)]; m.tube(band, (.36 * k, .1), blue, 10, axis=Z, closed=True)
        r_ = random.Random(3 + s)
        for i in range(14): a = r_.uniform(0, tau); q, n = co(T(r_.uniform(-.8, .8), 0, r_.uniform(-.9, 1.1)), (0, -1, 0), .0); m.ball(q, r_.uniform(.05, .11), mat('ffd9b0', .5), 8, 5)
        for t in (.1, .3, .5, .7): q = V(T(.22 - .1 * t, 0, 1.0 + 1.5 * t)); m.ball(q + V((s * .12, 0, 0)), .13 * k, cloth, 10, 6)
        for i in range(5): y = -1.2 + i * 1.0; lock(m, [(s * 1.3, y * .5, 4.6), (s * 2.5, y, 4.9), (s * 3.6, y - .1, 4.2), (s * 4.0, y - .2, 3.3 - .25 * (i % 2))], [.2, .19, .14, .05], dark if i % 2 else red, 9, 4)
    m.tube([(3.0, -1.35, 6.4), (3.3, -1.5, 5.2), (3.35, -1.45, 4.3)], [(.55, .1), (.62, .12), (.7, .06)], cloth, 14)
    # things on the table
    b = V((-2.2, -3.1, B + .25)); m.lathe(b, Z, [(0, .55), (.08, .55), (.12, .5), (.5, .42), (.72, .2), (.78, .08), (.9, .12), (1.0, .001)], gold, 24)
    b = V((2.0, -3.0, B + .25)); m.lathe(b, Z, [(0, .4), (.15, .25), (.3, .5), (.75, .72), (.8, .7), (.7, .55), (.68, .001)], silver, 26); m.lathe(b + Z * .7, Z, [(0, .6), (.03, .6), (.06, .001)], mat('ffd23c', .15, coat=1), 20); lock(m, [b + V((.6, 0, .5)), b + V((1.2, 0, .8)), b + V((1.1, 0, .2)), b + V((.55, 0, .25))], [.08] * 4, silver, 8, 5)
    m.lathe((-.9, -3.45, B + .75), (0, -1, .5), [(-.4, .001), (-.35, .3), (-.1, .58), (0, .62), (.02, .56), (.03, .001)], lem, 26)
    # the card
    m.box((0, -4.32, 2.55), (1.75, .07, .85), cloth, .05); m.box((0, -4.28, 2.55), (1.86, .06, .96), gold, .05); text('CATCH OF THE DAY', (0, -4.41, 2.98), .34, NAVY); m.box((0, -4.42, 2.98), (1.62, .02, .03), mat('e2321f'), .01, (0, .06, 0)); text('GUEST', (0, -4.41, 2.22), .72, 'e2321f', right=(1, 0, .06), up=(-.06, 0, 1))
    m.build('trolley')


# ---------------------------------------------------------------- 7 · Big Brenda
def hen(m, white, dark, k=1):
    pass


def brenda():
    white, cream, red, beak, blue, gold, navy, pink = mat('fff4e0', .75), mat('ecd3a6', .8), mat('e0302a', .4, coat=.2), mat('ffae1f', .35, coat=.3), mat('2459c9', .4), mat(GOLD, .3, .75), mat(NAVY, .35, coat=.5), mat(PINK, .5)
    m = Mesh(); prim = [('+', ell((0, 1.4, 6.0), (3.35, 4.2, 2.75)), 0), ('+', ell((0, -1.3, 6.3), (2.75, 2.3, 2.6)), 1.2), ('+', chain([(0, -2.0, 7.4), (0, -2.9, 9.0), (0, -3.0, 10.3)], [2.0, 1.35, 1.2], .3), 1.4), ('+', ell((0, -3.1, 10.7), (1.45, 1.45, 1.4)), .5), ('+', ell((0, 5.0, 7.5), (1.5, 1.5, 1.5)), 1.2)]
    body = solid('hen', prim, 40000, white, .1); on = surface([body]); P = []; Q = []
    for i, z in enumerate(np.arange(4.3, 8.6, .52)):
        n = 26
        for j in range(n):
            a = tau * (j + .5 * (i % 2)) / n; d = V((cos(a) * .8, sin(a), 0)).normalized(); y0 = .8
            if sin(a) < -.86 and z > 7.4: continue
            if abs(cos(a)) < .42 and sin(a) > 0 and z > 6.6: continue
            (P if (i + j) % 5 else Q).append(((0, y0, z), d + Z * (.15 * (z - 6)), (d.x * .1, .55, -1)))
    scales(m, on, P[::-1], (1.05, 1.15), white, .0); scales(m, on, Q, (1.05, 1.15), cream, .0)
    N = []
    for i, z in enumerate(np.arange(8.2, 10.0, .42)):
        c = V((0, -2.35 - (z - 8.2) * .4, z))
        for j in range(16):
            a = tau * (j + .5 * (i % 2)) / 16
            if sin(a) < -.9: continue
            N.append((c, (cos(a), sin(a), .1), (0, 0, -1)))
    scales(m, on, N, (.72, .95), white, 0)
    # wings with hands on hips, tail
    for s in (-1, 1):
        for r_, (L, w) in enumerate(((3.1, .62), (2.6, .58), (2.0, .55))):
            for j in range(6 - r_): t = j / 5; a = -.1 + t * 1.25; p = V((s * (3.15 + .14 * r_), -.7 + 1.9 * t * .8, 7.2 - .3 * t)); d = V((s * .16, sin(a), -cos(a) * .95)).normalized(); m.loft([(p + d * L * q, d.cross(X).normalized() * w * h, X * .17 * h) for q, h in ((0, .5), (.35, .95), (.75, 1), (.95, .6), (1.03, .05))], white if (j + r_) % 2 else cream, 12)
        m.ball((s * 2.95, -.5, 7.35), (.75, 1.25, .95), white, 20, 12)
    for j, a in enumerate(np.linspace(-1.05, 1.05, 7)): d = V((sin(a) * .85, .55, cos(a))).normalized(); lock(m, [V((sin(a) * .8, 5.2, 7.6)), V((sin(a) * .9, 5.6, 7.9)) + d * 1.5, V((sin(a) * .9, 5.9, 7.7)) + d * 3.2, V((sin(a) * 1.0, 6.9, 7.2)) + d * 3.7], [.5, .75, .6, .1], white if j % 2 else cream, 12, 4, flat=.4)
    # head
    for s in (-1, 1):
        eye(m, (s * .78, -4.05, 10.95), .72, (s * .34, -1, .02), 1.0, '3a7fe0'); c = V((s * .78, -4.05, 10.95))
        for a in (.35, .75, 1.15): d = V((s * sin(a), -.55, cos(a) * .55)).normalized(); lock(m, [c + d * .72, c + d * 1.0 + Z * .08, c + d * 1.2 + Z * .26], [.08, .06, .01], mat(DARK, .5), 6, 3)
        m.ball((s * .36, -4.72, 9.42), (.32, .27, .62), red, 16, 10)
    m.loft([(V((0, -4.05, 10.35)), X * .72, Z * .5), (V((0, -4.75, 10.3)), X * .55, Z * .4), (V((0, -5.45, 10.05)), X * .22, Z * .2), (V((0, -5.65, 9.92)), X * .03, Z * .03)], beak, 18); m.loft([(V((0, -4.1, 9.95)), X * .56, Z * .26), (V((0, -4.7, 9.9)), X * .4, Z * .2), (V((0, -5.15, 9.86)), X * .05, Z * .05)], mat('e08a12', .4), 16)
    solid('comb', [('+', ell((0, -4.0 + .82 * i, 12.05 + h), (.34, .56, .75 + h * .6)), .28) for i, h in enumerate((0, .32, .42, .2))], 8000, red, .06)
    # legs in rubber boots
    for s, y, lift in ((-1, .2, 0), (1, 1.6, 0)):
        m.tube([(s * 1.5, 1.0, 4.0), (s * 1.6, y + .5, 2.9), (s * 1.6, y + .2, 1.9)], [1.0, .5, .34], beak, 16); c = V((s * 1.65, y, lift)); m.lathe(c + V((0, .25, .55)), Z, [(0, .72), (.6, .66), (1.5, .74), (1.6, .8), (1.75, .8), (1.78, .6)], navy, 26); m.ball(c + V((0, -.45, .5)), (.82, 1.35, .55), navy, 24, 12); m.box(c + V((0, -.4, .12)), (.85, 1.45, .12), gold, .1); ring(m, c + V((0, .25, 2.22)), Z, .78, .1, gold)
    # sash with letters, rosette
    body2 = surface([body]); path = []
    for a in np.linspace(0, tau, 72, endpoint=False): d = V((cos(a), sin(a), 0)); c = V((0, -1.4, 7.0 - 1.5 * cos(a) * 1.0)); path.append(body2(c, d, .17)[0])
    m.tube(path, (.52, .07), blue, 10, axis=Z, closed=True); m.tube([p + Z * .5 for p in path], .05, gold, 6, closed=True); m.tube([p - Z * .5 for p in path], .05, gold, 6, closed=True); m.build('hen parts'); m = Mesh()
    s = '1ST PLACE'; A = np.linspace(-2.36, -1.12, len(s))
    for ch, a in zip(s, A):
        if ch == ' ': continue
        d = V((cos(a), sin(a), 0)); c = V((0, -1.4, 7.0 - 1.5 * cos(a))); p, n = body2(c, d, .27); r = V((-sin(a) * 1, cos(a), 1.5 * sin(a) * .42)).normalized(); n = V((n.x, n.y, 0)).normalized(); r = (r - n * r.dot(n)).normalized(); text(ch, p, .82, 'ffd24a', right=r, up=n.cross(r) if n.cross(r).z > 0 else -n.cross(r), depth=.04)
    c, n = body2((0, -1.4, 5.45), V((.78, -1, 0)), .3); n = V((n.x, n.y, 0)).normalized(); r = n.cross(Z) * -1; q = Matrix((r, Z, n)).transposed()
    for j in range(16): a = tau * j / 16; d = r * cos(a) + Z * sin(a); m.loft([(c + d * .5, d.cross(n) * .2, n * .06), (c + d * 1.15, d.cross(n) * .3, n * .07), (c + d * 1.25, d.cross(n) * .16, n * .05)], blue if j % 2 else mat('ffd24a', .4), 8)
    m.lathe(c, n, [(-.05, .82), (.1, .82), (.14, .74), (.15, .001)], mat('ffd24a', .35), 32); text('1ST', c + n * .2, .62, NAVY, right=r, up=Z, depth=.03)
    for s in (-.35, .35): m.loft([(c + Z * -.6 + r * s, r * .3, n * .05), (c - Z * 2.0 + r * s * 2.2, r * .34, n * .05)], blue, 6, flat=True)
    # Keith on her back, a rooster of normal size
    k = V((.35, 2.4, 8.62)); kb, kt = mat('b5652b', .6), mat(TEAL, .4); m.ball(k + Z * .55, (.42, .62, .45), kb, 18, 10); m.tube([k + V((0, -.35, .75)), k + V((0, -.6, 1.25)), k + V((0, -.62, 1.5))], [.3, .2, .2], mat('e88a2c', .6), 14); m.ball(k + V((0, -.65, 1.6)), .24, mat('e88a2c', .6), 14, 8)
    for i in range(3): m.ball(k + V((0, -.78 + .17 * i, 1.9)), (.07, .12, .17), red, 8, 6)
    for a in (-.5, -.15, .2, .55): lock(m, [k + V((a * .3, .5, .7)), k + V((a * .6, 1.0, 1.5)), k + V((a, 1.6, 1.4)), k + V((a, 1.75, .9))], [.12, .16, .12, .02], kt, 8, 4, flat=.5)
    for s in (-1, 1): eye(m, k + V((s * .14, -.82, 1.66)), .1, (s * .3, -1, 0))
    m.lathe(k + V((0, -.88, 1.5)), (0, -1, .25), [(0, .08), (.5, .14), (.95, .42), (1.0, .42), (.97, .36), (.5, .05)], mat('e0302a', .4), 20)
    m.build('hen small')
    egg((-6.8, -3.4, 0), .3); egg((-9.6, -1.6, 0), 1.4)


def egg(at, ang):
    m = Mesh(); c = V(at); R = Matrix.Rotation(ang, 3, 'Z') @ Matrix.Rotation(.18, 3, 'Y'); prof = [(1.02 * -cos(t) + (.12 if t > pi / 2 else 0) * -cos(t), .72 * sin(t) * (1 - .1 * -cos(t))) for t in np.linspace(0.02, pi - .02, 20)]; m.lathe(c + Z * .98, R @ Z, prof, mat('fffaf0', .35, coat=.3), 32)
    for i in range(11):
        a, h = i * 2.4, -.55 + 1.15 * ((i * .618) % 1); r = .72 * sqrt(max(1 - h * h, 0)); p = c + Z * .98 + R @ V((cos(a) * r, sin(a) * r, h)); n = (R @ V((cos(a) * r, sin(a) * r, h * .7))).normalized(); u = n.cross(Z).normalized(); w = u.cross(n); col = mat((TEAL, 'ff8a2a')[i % 2], .5)
        for b in range(5): m.ball(p + (u * cos(b * tau / 5) + w * sin(b * tau / 5)) * .12, .075, col, 8, 5)
        m.ball(p + n * .03, .07, mat('ffd24a', .5), 8, 5)
    m.build('egg')


# ---------------------------------------------------------------- 8 · Excess Baggage
def tag(m, c, s, n=(0, -1, 0), r=X, size=1.0, col='fff3d0', w=1.0):
    c, n, r = V(c), V(n).normalized(), V(r).normalized(); u = n.cross(r) * -1; u = u if u.z > 0 else -u; R = Matrix((r, -n, u)).transposed(); m.box(c, (1.0 * size * w, .06, .5 * size), mat(col, .6), .05, R); ring(m, c + r * -.8 * size * w + n * .08, n, .13 * size, .035, mat(GOLD, .3, .8)); text(s, c + n * .09 + r * .12 * size, .46 * size, NAVY, right=r, up=u, depth=.02)


def trunk():
    lea, dark, brass, navy, pink, cloth = mat('a8602c', .45, coat=.2), mat('74401d', .5), mat('e0a640', .25, .85, vary=0), mat(NAVY, .55), mat(PINK, .6), mat('fff8ec', .7)
    m = Mesh(); W, T = 4.75, 2.5; T1 = Matrix.Translation((0, 0, 0)) @ Matrix.Rotation(radians(4), 4, 'Y')
    low = solid('case', [('+', rbox((0, 0, 4.1), (W, T, 3.6), .42), 0), ('-', rbox((0, 0, 7.6), (W - .4, T - .4, 1.1), .2), .1)], 9000, lea, .09)
    lidR = Matrix.Translation((0, T, 7.75)) @ Matrix.Rotation(radians(-21), 4, 'X') @ Matrix.Translation((0, -T, -7.75)); lid = solid('lid', [('+', rbox((0, 0, 9.55), (W, T, 1.75), .42), 0), ('-', rbox((0, 0, 8.0), (W - .4, T - .4, 1.0), .2), .1)], 8000, lea, .09); lid.matrix_world = lidR
    m.box((0, .25, 7.2), (W - .42, T - .7, .5), pink, .3); m.box((0, 1.9, 8.9), (W - .5, .3, 1.7), pink, .2)
    for i in range(-3, 4): m.ball((i * 1.2, 1.55, 9.0 + .55 * (i % 2)), .12, cloth, 8, 5)
    # brass corners, seams, straps with buckles, the handle
    L = Mesh()
    for x in (-1, 1):
        for y in (-1, 1): m.ball((x * (W - .28), y * (T - .28), .82), (.62, .62, .62), brass, 18, 12); L.ball((x * (W - .36), y * (T - .36), 10.82), .62, brass, 18, 12)
        m.box((x * 2.7, -T - .02, 3.95), (.42, .1, 3.45), navy, .05); L.box((x * 2.7, -T - .02, 9.6), (.42, .1, 1.72), navy, .05); L.box((x * 2.7, 0, 11.34), (.42, T, .09), navy, .05); c = V((x * 2.7, -T - .16, 5.3))
        for a, b in (((-.62, 0), (.1, .5)), ((.62, 0), (.1, .5)), ((0, .5), (.7, .1)), ((0, -.5), (.7, .1))): m.box(c + V((a[0], 0, a[1])), (b[0], .1, b[1]), brass, .04)
        L.loft([(V((x * 1.55, -T - .22, 8.75)) + V((x * t, 0, .34 * abs(t) - (.18 if t < 0 else 0))), Z * h, Y * .16) for t, h in ((-1.15, .14), (-.6, .3), (.3, .32), (1.1, .2))], brass, 14, k=.6)
    m.tube([(-W + .05, -T, 7.55), (W - .05, -T, 7.55)], .16, brass, 10); L.tube([(-W + .05, -T, 7.95), (W - .05, -T, 7.95)], .16, brass, 10)
    L.tube(curve([(-1.5, 0, 11.2), (-1.45, 0, 12.5), (-.9, 0, 13.1), (.9, 0, 13.1), (1.45, 0, 12.5), (1.5, 0, 11.2)], 6), (.3, .42), dark, 16, axis=Y)
    for x in np.linspace(-4.1, 4.1, 15): m.box((x, -T + .08, 7.95), (.2, .13, .34 + .06 * (int(x * 3) % 2)), brass, .06)
    L.build('lid parts').matrix_world = lidR
    for s in (-1, 1): eye(m, (s * 1.5, -1.35, 8.75), 1.05, (-s * .12, -1, -.1), .95, '8c4c20')
    # socks and a shirt hang out of the mouth
    for x, c, l in ((-3.6, 'e0302a', 1.6), (3.55, TEAL, 2.0), (3.0, 'ffd24a', 1.1)):
        for i in range(6): m.lathe((x, -T - .28, 7.5 - l * i / 6), (0, 0, -1), [(0, .28), (l / 6, .28)], mat(c if i % 2 else 'fff8ec', .8), 14)
        m.ball((x + .14, -T - .4, 7.5 - l - .1), (.34, .5, .27), mat(c, .8), 14, 8)
    # strap arms, buckle fists, corner feet
    for s in (-1, 1):
        p = curve([(s * (W - .1), 0, 5.9), (s * (W + 1.3), -.5, 5.2), (s * (W + 1.5), -1.6, 3.9), (s * (W + 1.0), -2.5, 4.3 + (1.3 if s > 0 else 0))], 7); m.tube(p, (.16, .46), navy, 12, axis=Y); c = V(p[-1]) + V((0, -.3, .3))
        for a, b in (((-.75, 0), (.17, .85)), ((.75, 0), (.17, .85)), ((0, .75), (.9, .17)), ((0, -.75), (.9, .17)), ((0, 0), (.1, .8))): m.box(c + V((a[0], 0, a[1])), (b[0], .2, b[1]), brass, .08)
    # stickers and the tag
    for x, z, a, c, s, w in ((-.9, 5.6, .16, '39b3c9', 'COAST', 1.0), (1.0, 4.9, -.12, 'd9542b', 'REDWATER', 1.35), (-.75, 3.4, -.1, '4f8f5a', 'THE DAM', 1.15), (.95, 2.5, .14, '2f6fd0', 'UNSINKABLE', 1.5), (-.95, 1.5, .08, 'e8a21f', 'CORN', .9)):
        R = Matrix.Rotation(-a, 3, 'Y'); m.box((x, -T - .05, z), (w + .1, .05, .56), cloth, .04, R); m.box((x, -T - .09, z), (w, .04, .46), mat(c, .5), .04, R); text(s, V((x, -T - .15, z)), .42, 'fff8ec', right=R @ X, up=R @ Z, depth=.01, width=.86)
    m.tube(curve([(-3.9, -T - .1, 7.2), (-4.3, -T - .6, 6.3), (-4.0, -T - .4, 5.6)], 5), .05, brass, 6); tag(m, (-3.9, -T - .42, 4.9), 'HEAVY', size=1.15, r=(1, 0, -.15), w=1.05); m.build('case parts')


def middle(at, ang):
    keep = set(D.objects); m = Mesh(); sky, rib, navy, brass, pink, cloth = mat('46b4e6', .25, coat=.6), mat('2f93c6', .3, coat=.5), mat(NAVY, .4), mat('e0a640', .25, .85), mat(PINK, .6), mat('fff8ec', .7)
    solid('mid', [('+', rbox((0, 0, 3.0), (3.0, 1.7, 2.1), .55), 0), ('-', ell((1.7, -2.3, 1.7), (.9, .9, .8)), .2)], 7000, sky, .07); R = Matrix.Translation((0, 1.7, 5.1)) @ Matrix.Rotation(radians(-24), 4, 'X') @ Matrix.Translation((0, -1.7, -5.1)); l = solid('mid lid', [('+', rbox((0, 0, 6.1), (3.0, 1.7, 1.0), .5), 0)], 5000, sky, .07); l.matrix_world = R; m.box((0, .2, 5.1), (2.7, 1.3, .35), pink, .2); m.box((0, 1.2, 5.7), (2.7, .25, .8), pink, .2)
    for x in (-2.2, -1.1, 0, 1.1, 2.2): m.tube([(x, -1.68, 1.4), (x, -1.74, 3), (x, -1.68, 4.7)], (.16, .1), rib, 8, axis=X)
    for s in (-1, 1):
        eye(m, (s * .95, -1.0, 5.95), .8, (s * .15, -1, 0), None)
        for y in (-1, 1): c = V((s * 2.4, y * 1.15, .45)); ax = V((cos(s * y * .9), sin(s * y * .9), 0)); m.lathe(c - ax * .2, ax, [(0, .25), (.05, .42), (.35, .42), (.4, .25)], navy, 20); m.tube([c, c + Z * .7], .16, brass, 8)
    for i in range(9): m.box((-2.3 + i * .575, -1.62, 5.2 + .06 * sin(i * 2)), (.2, .1, .26), cloth, .05, (0, .15 * sin(i * 3), 0))
    m.loft([(V((.5, -1.75, 5.1)), X * .4, Y * .1), (V((.55, -2.05, 4.3)), X * .34, Y * .1), (V((.6, -1.95, 3.0)), X * .5, Y * .08), (V((.6, -1.95, 2.5)), X * .02, Y * .02)], mat('e0302a', .6), 12, k=.6); m.tube(curve([(-.9, 1.3, 6.8), (-1.0, 1.9, 8.6), (.2, 2.1, 9.3), (1.2, 2.0, 8.8), (.9, 1.3, 6.8)], 6), .13, brass, 10); text('FRAGILE', (-1.0, -1.86, 2.6), .6, 'e0302a', right=(-1, 0, .08), up=(0, 0, -1), depth=.02); m.build('mid parts'); return group(keep, at, ang)


def small(at, ang):
    keep = set(D.objects); m = Mesh(); pink, cloth, navy, brass = mat(PINK, .35, coat=.5), mat('fff8ec', .5), mat(NAVY, .4), mat('e0a640', .25, .85)
    b = solid('vanity', [('+', rbox((0, 0, 1.3), (1.2, .78, .55), .28), 0)], 3000, pink, .035); R = Matrix.Translation((0, .78, 1.9)) @ Matrix.Rotation(radians(-20), 4, 'X') @ Matrix.Translation((0, -.78, -1.9)); l = solid('vanity lid', [('+', rbox((0, 0, 2.2), (1.2, .78, .34), .26), 0)], 3000, pink, .035); l.matrix_world = R; m.box((0, .1, 1.88), (1.05, .6, .1), mat('7c1240', .6), .05); on = surface([b])
    for x, z in ((-.8, 1.0), (-.25, 1.45), (.3, .98), (.85, 1.4), (-.85, 1.6), (.55, 1.65)): p, n = on((x, 0, z), (0, -1, 0), .0); m.ball(p, (.14, .03, .14), cloth, 12, 6)
    for s in (-1, 1):
        eye(m, (s * .5, -.62, 2.25), .46, (0, -1, .05), None)
        for y in (-.5, .5): m.tube([(s * .85, y, .95), (s * 1.0, y - .1, .5), (s * .9, y - .05, .12)], [.12, .08, .1], navy, 10); m.ball((s * .9, y - .14, .1), (.14, .22, .1), navy, 10, 6)
    m.lathe((.35, -.8, 1.85), Z, [(0, .1), (.3, .02)], cloth, 10); m.lathe((-.4, -.8, 1.85), Z, [(0, .07), (.17, .02)], cloth, 10); m.tube(curve([(-.4, .6, 2.6), (-.3, .9, 3.2), (.3, .9, 3.2), (.4, .6, 2.6)], 5), .07, brass, 8); tag(m, (.95, -1.0, .75), 'BITES', size=.42, r=(1, 0, .2), w=1.05); m.build('vanity parts'); return group(keep, at, ang)


def group(before, at, ang, sc=1):
    e = D.objects.new('group', None); bpy.context.scene.collection.objects.link(e)
    for o in [o for o in D.objects if o not in before and o is not e and not o.parent]: o.parent = e
    e.location = at; e.rotation_euler.z = ang; e.scale = (sc,) * 3; return e


def baggage():
    trunk(); middle((-9.6, -2.4, 0), radians(20)); small((-5.9, -6.2, 0), radians(24))


# ---------------------------------------------------------------- 9 · Cuckoo Klaus
def klaus():
    wood, plank, red, snow, cream, gold, green, navy, pink = mat('6b3d22', .6), mat('84502e', .6), mat('d8362c', .5), mat('ffffff', .6, vary=.03, soft=.2), mat('ffe9c0', .55), mat(GOLD, .28, .8), mat('3f8f4f', .55), mat(NAVY, .5), mat(PINK, .3, coat=.6)
    m = Mesh(); z0, z1 = 5.2, 11.9; FY = -2.5
    m.box((0, 0, (z0 + z1) / 2), (3.0, 2.4, (z1 - z0) / 2), wood, .15)
    k = len(m.v); m.v += [V((x, y, z)) for y in (-2.4, 2.4) for x, z in ((-3, z1 - .1), (3, z1 - .1), (0, 14.6))]; [m.face([k + i for i in q], wood, True) for q in ((0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0))]
    for i in range(9): x = -2.67 + i * .667; m.box((x, -2.41, (z0 + z1) / 2), (.31, .06, 3.3), plank if i % 2 else wood, .04)
    for s in (-1, 1):
        m.box((s * 3.0, -2.35, (z0 + z1) / 2), (.24, .24, 3.5), cream, .08); m.box((s * 3.0, 2.35, (z0 + z1) / 2), (.24, .24, 3.5), cream, .08)
        d = V((s * 3.0, 0, -2.75)).normalized(); n = V((s * 2.75, 0, 3.0)).normalized(); a = math.atan2(2.75, 3.0) * s; top = V((0, 0, 14.75))
        for r in range(6):
            for j in range(9): p = top + d * (.4 + r * .86) + Y * (-3.2 + j * .8 + (.4 if r % 2 else 0) * .5) + n * (.18 + .03 * (j % 2)); m.box(p, (.52, .39, .11), red if (r + j) % 4 else mat('b82a24', .5), .07, (0, a + .1 * s, 0))
        m.box(top + d * 2.55 + n * .02, (2.75, 3.35, .1), wood, .05, (0, a, 0)); m.box(top + d * 2.6 - Y * 3.42 + n * .0, (2.8, .14, .32), cream, .06, (0, a, 0))
    pr = [('+', chain([(-2.6, y, 12.75), (-1.2, y, 14.2), (0, y, 15.2), (1.2, y, 14.2), (2.5, y, 12.9)], [.42, .62, .7, .62, .45], .3), .5) for y in np.linspace(-2.7, 2.7, 5)]; solid('snow', pr, 14000, snow, .09)
    for i, x in enumerate(np.linspace(-3.5, 3.5, 17)): z = 14.62 - abs(x) * .917; L = .45 + .4 * ((i * 7) % 5) / 4; m.lathe((x, -3.45, z - .1), (0, 0, -1), [(0, .15), (L * .6, .08), (L, .005)], mat('d5f1ff', .12, coat=.8), 10); m.ball((x, -3.3, z + .02), (.32, .3, .2), snow, 12, 8)
    m.box((1.9, 1.0, 14.1), (.42, .42, 1.0), mat('b9653c', .7), .06); m.ball((1.9, 1.0, 15.2), (.55, .55, .25), snow, 14, 8)
    # the clock is his face
    c = V((0, FY - .1, 8.75)); R = 2.25; m.lathe(c + Y * .2, -Y, [(0, R + .32), (.3, R + .34), (.42, R + .2), (.38, R), (.3, R), (.3, .001)], gold, 64); m.lathe(c, -Y, [(.11, R + .02), (.13, 0.001)], mat('fffdf6', .5, vary=.02), 64)
    for i, s in enumerate('XII I II III IV V VI VII VIII IX X XI'.split()): a = tau * i / 12; text(s, c + V((sin(a) * 1.88, -.17, cos(a) * 1.82)), .6, NAVY, right=(cos(a), 0, -sin(a)), up=(sin(a), 0, cos(a)), depth=.02, width=.8)
    for s in (-1, 1): eye(m, c + V((s * .68, -.12, .42)), .6, (-s * .1, -1, -.05), .75, 'd9b98e'); m.loft([(c + V((s * (.12 + t), -.68, 1.02 + h)), Z * w, Y * .16) for t, h, w in ((0, -.08, .13), (.45, .14, .24), (1.05, .34, .14))], wood, 12, k=.7)
    m.ball(c + V((0, -.5, -.18)), (.3, .42, .28), mat('e8894a', .4), 18, 10); m.loft([(c + V((x, -.2, -.86 + .18 * x * x)), Z * h, Y * .1) for x, h in ((-.85, .03), (-.5, .24), (0, .33), (.5, .24), (.85, .03))], mat('5a1a22', .5), 14); m.box(c + V((0, -.3, -.7)), (.42, .05, .1), mat('ffffff', .3), .04)
    for a, L, w in ((-.52, 1.95, .13), (.62 * pi, 1.2, .17)): d = V((sin(a), 0, cos(a))); e = d.cross(Y); p = c - Y * .82; m.loft([(p - d * .3, e * w, Y * .05), (p + d * L * .72, e * w, Y * .05), (p + d * L * .74, e * w * 2.4, Y * .05), (p + d * L, e * .01, Y * .02)], navy, 8, k=.6); m.ball(p + d * L, .07, gold, 8, 5)
    m.lathe(c - Y * .74, -Y, [(0, .22), (.14, .22), (.18, .001)], gold, 20)
    # carved leaves and flowers
    for s in (-1, 1):
        for x, z, a in ((2.72, 11.5, .3), (2.85, 10.7, 1.1), (2.8, 6.6, 2.0), (2.6, 5.9, 2.7), (1.75, 5.65, 1.9), (2.1, 11.75, -.5)): d = V((s * sin(a), 0, cos(a))); m.loft([(V((s * x, -2.72, z)) + d * t, d.cross(Y) * w, Y * .14) for t, w in ((-.62, .03), (-.2, .34), (.2, .36), (.7, .02))], green, 10)
        for x, z in ((2.5, 11.1), (2.55, 6.25)):
            for b in range(6): m.ball((s * x + cos(b * tau / 6) * .2, -2.92, z + sin(b * tau / 6) * .2), (.13, .08, .13), snow, 8, 5)
            m.ball((s * x, -2.98, z), .12, mat('ffd24a', .4), 8, 5)
        m.box((s * .62, -2.62, 5.95), (.55, .12, .62), mat('b84a2c', .5), .05, (0, 0, s * -.25)); heart(m, (s * .62, -2.8, 6.0), .22, cream)
        # fir cones on chains are his arms
        ch = curve([(s * 3.15, -.6, 8.6), (s * 4.3, -1.0, 7.7), (s * 4.9, -1.5, 6.3)], 7)
        for i, p in enumerate(ch): ring(m, p, (1, 0, 0) if i % 2 else (0, 1, .3), .16, .055, gold, 12)
        p = V(ch[-1]); m.lathe(p, (s * .1, -.15, -1), [(0, .2), (.3, .62), (1.0, .78), (1.8, .55), (2.3, .1)], wood, 18)
        for r in range(6):
            for j in range(9): a = tau * (j + .5 * (r % 2)) / 9; q = [.6, .78, .82, .74, .56, .32][r]; m.ball(p + V((cos(a) * q + s * .04 * r, sin(a) * q - .06 * r, -.28 - r * .37)), (.23, .23, .13), plank, 8, 5)
    # legs, socks, ski boots
    for s, lift in ((-1, 0), (1, .55)):
        x = s * 2.35; y = -.9 if lift else .3
        for i in range(8): t0, t1 = i / 8, (i + 1) / 8; P = lambda t: V((x, y * t, 5.3 + (2.0 + lift - 5.3) * t)); a = P(t0); b = P(t1); m.lathe(a, b - a, [(0, .6), ((b - a).length * .5, .66), ((b - a).length, .6)], mat('d8362c' if i % 2 else 'fff8ec', .85), 20)
        c2 = V((x, y, lift)); yel = mat('ffc21f', .28, coat=.6); solid('boot', [('+', cone(tuple(c2 + V((0, .1, 1.0))), tuple(c2 + V((0, .15, 2.35))), .92, .95), 0), ('+', rbox(tuple(c2 + V((0, -.65, .62))), (.98, 1.75, .6), .42), .45)], 6000, yel, .06); m.box(c2 + V((0, -.65, .13)), (1.02, 1.85, .13), navy, .08)
        for z, y_ in ((1.05, -1.0), (1.7, -.85), (2.3, -.8)): m.box(c2 + V((0, y_ + .02, z)), (.75, .16, .13), navy, .06); m.box(c2 + V((s * .45, y_ - .12, z)), (.2, .14, .18), gold, .05)
        ring(m, c2 + V((0, .15, 2.95)), Z, .86, .2, mat('e9e2d2', .9), 26)
    # pendulum with the heart
    a = .2; p0 = V((0, -.4, 5.3)); d = V((sin(a), 0, -cos(a))); m.tube([p0, p0 + d * 2.0], .11, gold, 10); heart(m, p0 + d * 2.55 , .98, pink); m.build('clock')
    # the cuckoo on its folding arm
    m = Mesh(); o = V((0, -2.6, 12.45)); door = mat('b84a2c', .5); m.box(o + V((0, .12, .1)), (.8, .1, .8), mat('2a1510', .8), .05); [m.box(o + V((s * 1.25, -.25, .1)), (.42, .08, .78), door, .05, (0, 0, s * .9)) for s in (-1, 1)]
    N = 5; dirn = V((-1, -.62, -.05)).normalized(); side = Z
    for i in range(N):
        a, b = o + dirn * i * .92, o + dirn * (i + 1) * .92; h = .42
        for s in (-1, 1): m.tube([a + side * s * h, b - side * s * h], .085, gold, 8); m.ball(b - side * s * h, .13, navy, 8, 6)
    e = o + dirn * (N * .92 + .55); te = mat(TEAL, .5); m.ball(e, (.72, .8, .74), te, 22, 12); m.ball(e + V((0, 0, .8)), .55, te, 20, 12); ring(m, e + V((0, 0, .95)), Z, .55, .1, mat('e0302a', .6), 24); m.lathe(e + V((-.12, -.45, .72)), dirn, [(0, .22), (.5, .02)], mat('ff9a1f', .4), 12)
    for s in (-1, 1): eye(m, e + V((s * .26 - .1, -.4, .95)), .19, dirn, .9, '0e7a72')
    f = e + dirn * 1.75 + Z * .05; s1 = dirn.cross(Z).normalized(); m.tube([e + s1 * .55, e + s1 * .5 + dirn * .7, f], [.24, .3, .2], te, 12); gl = mat('e0302a', .28, coat=.6); m.ball(f + dirn * .35, (.72, .8, .68), gl, 22, 12); m.ball(f + dirn * .2 + s1 * -.55 + Z * .3, (.28, .42, .28), gl, 14, 8); m.lathe(f - dirn * .55, dirn, [(0, .4), (.35, .46), (.45, .4)], mat('fff8ec', .6), 20); lock(m, [e - s1 * .6, e - s1 * 1.2 + Z * .1, e - s1 * 1.1 + Z * .9], [.2, .3, .16], te, 10, 4); m.build('cuckoo')


# ---------------------------------------------------------------- 10 · Planet Gouda
def gouda():
    fur, light, peach, suit, orange, pink, tailc, cheese, rind, gold = mat('7f93b8', .85), mat('c9d4e8', .85), mat('ffc9a3', .7), mat('f7f5f0', .5), mat('ff7a1a', .45), mat(PINK, .5), mat('d9a7a0', .6), mat('ffcf3f', .5, soft=.15), mat('e0572a', .45), mat(GOLD, .28, .8)
    m = Mesh(); C = V((0, 0, 8.0)); R = 6.9
    ball = solid('mouse', [('+', ell(tuple(C), (R, R, R * .97)), 0), ('+', ell((-1.45, -6.0, 9.6), (1.75, 1.5, 1.45)), .6), ('+', ell((1.45, -6.0, 9.6), (1.75, 1.5, 1.45)), .6)], 50000, fur, .14); on = surface([ball])
    solid('muzzle', [('+', ell((0, -6.9, 9.7), (1.15, .95, .85)), 0), ('+', ell((-1.5, -6.55, 9.45), (1.5, 1.2, 1.12)), .5), ('+', ell((1.5, -6.55, 9.45), (1.5, 1.2, 1.12)), .5)], 9000, light, .08)
    p, n = on((0, 0, 5.0), (0, -1, -.35)); solid('belly', [('+', ell((0, -5.1, 5.2), (3.5, 1.75, 2.9), (.5, 0, 0)), 0), ('-', ell((0, -7.05, 5.0), (.28, .5, .28)), .25)], 12000, pink, .09)
    for s in (-1, 1):
        eye(m, (s * 1.35, -6.15, 11.6), 1.12, (s * .05, -1, -.02), .7, '6c80a6'); E = V((s * 5.1, .4, 14.1)); d = V((s * .35, -1, .1)).normalized(); m.lathe(E + d * -.35, d, [(0, .3), (.05, 2.3), (.35, 2.6), (.65, 2.45), (.6, 2.0), (.42, 1.6), (.4, .001)], fur, 44); m.lathe(E + d * .1, d, [(0, 2.05), (.06, 2.0), (.1, .001)], peach, 40)
        for a in (-.25, 0, .25): lock(m, [(s * 1.7, -7.5, 9.6), (s * 3.2, -7.9, 9.8 + a * 2.5), (s * 4.7, -7.4, 9.8 + a * 5.5)], [.06, .05, .01], mat(DARK, .5), 6, 5)
        # arms that hold a wheel of cheese, running feet
        m.tube(curve([(s * 5.2, -4.0, 8.2), (s * 4.3, -6.2, 7.3), (s * 2.6, -7.7, 6.7)], 5), [.95 - .03 * i for i in range(11)], suit, 18); ring(m, (s * 2.75, -7.6, 6.75), (-s * .7, -.6, -.2), .68, .17, orange, 26); m.ball((s * 2.1, -8.0, 6.55), (.75, .62, .6), light, 18, 10)
        for i in range(3): m.ball((s * (1.5 + .3 * i), -8.45, 6.35 + .3 * i), (.24, .26, .2), light, 10, 6)
        f = V((s * 2.4, -2.6 if s > 0 else -.6, 1.0 if s > 0 else 1.35)); m.tube([(s * 2.1, -1.2, 2.2), f + Z * .3], [.8, .6], suit, 16); m.ball(f + V((0, -.55, -.1)), (.72, 1.25, .62), mat('ffffff', .35, coat=.4), 20, 10); m.box(f + V((0, -.5, -.58)), (.72, 1.25, .12), orange, .1); ring(m, f + Z * .42, Z, .66, .14, orange, 24)
    m.ball((0, -7.95, 10.15), (.5, .4, .36), mat('3a2433', .2, coat=.8), 18, 10); m.loft([(V((x, -7.6 + abs(x) * .35, 9.0 + .12 * x * x)), Z * h, Y * .2) for x, h in ((-.95, .03), (-.5, .2), (0, .27), (.5, .2), (.95, .03))], mat('5a1a2c', .5), 14); [m.box((s * .24, -7.88, 8.92), (.21, .1, .34), mat('fffdf2', .25), .06) for s in (-1, 1)]
    # wheel of cheese with a bite
    solid('wheel', [('+', cyl((0, -8.7, 6.3), 1, 1.75, .55, .15), 0), ('-', ell((-1.0, -8.7, 7.9), .75), .05), ('-', ell((-.1, -8.7, 8.15), .7), .05), ('-', ell((.7, -9.3, 5.7), .42), .05), ('-', ell((-.6, -9.3, 5.6), .3), .05), ('-', ell((.1, -9.3, 6.7), .26), .05)], 8000, cheese, .05); ring(m, (0, -8.4, 6.3), Y, 1.75, .2, rind, 48) if False else None
    # burst spacesuit: a collar and vest far too small, the helmet hangs on one ear
    for a0, a1, side in ((.5, 1.9, 1), (-1.9, -.5, 1)):
        g = []
        for t in np.linspace(0, 1, 9): g.append([on(C + V((0, 0, 0)), V((sin(a) * cos(b), -cos(a) * cos(b), sin(b))), .16)[0] for a in np.linspace(a0, a1, 16) for b in [.05 + .75 * t + .06 * sin(a * 9) * (t < .1)]])
        k = len(m.v); m.v += [p for r in g for p in r]; [m.face((k + i * 16 + j, k + i * 16 + j + 1, k + i * 16 + 17 + j, k + i * 16 + 16 + j), suit) for i in range(8) for j in range(15)]
        m.tube(g[0], .17, orange, 10); m.tube(g[4], .14, orange, 8); m.tube([r[0] for r in g], .17, orange, 10); m.tube([r[-1] for r in g], .17, orange, 10)
    c, n = on(C, V((.9, -.62, .42)), .34); r = Z.cross(n).normalized(); u = n.cross(r); m.lathe(c, n, [(-.05, .95), (.06, .95), (.1, .85), (.1, .001)], mat(NAVY, .4), 36); ring(m, c + n * .06, n, .92, .08, gold, 36); text('CHEESE', c + n * .15 + u * .12, .38, 'ffcf3f', right=r, up=u, depth=.02); text('1', c + n * .15 - u * .42, .5, 'fff8ec', right=r, up=u, depth=.02)
    h = V((-5.4, .1, 16.9)); m.lathe(h, (-.35, -.2, 1), [(0, .9), (.1, 1.25), (.5, 1.42), (1.1, 1.3), (1.55, .85), (1.75, .001)], suit, 32); ring(m, h, (-.35, -.2, 1), 1.1, .2, orange, 30); m.ball(h + V((-.3, -.95, .85)), (.95, .5, .6), mat('2b5fa8', .06, coat=1), 22, 12)
    lock(m, [(0, 6.4, 5.0), (2.5, 9.0, 3.6), (6.0, 9.0, 2.2), (8.6, 6.4, 3.6), (9.8, 5.0, 6.0), (9.0, 4.6, 7.2)], [.7, .6, .5, .4, .28, .1], tailc, 14, 7)
    m.build('mouse parts'); orbit(C)


def orbit(C, R=12.2, tilt=radians(-20), roll=radians(14)):
    """Ten things in her ring."""
    Q = Matrix.Rotation(roll, 3, 'Y') @ Matrix.Rotation(-tilt, 3, 'X'); at = lambda a, dr=0, dz=0: C + Q @ V((cos(a) * (R + dr), sin(a) * (R + dr), dz)); m = Mesh(); ch, white, red, wood, gray = mat('ffcf3f', .5), mat('fff8ec', .6), mat('e0302a', .5), mat('b98247', .6), mat('8b98a8', .35, .5); r = random.Random(5)
    dust = mat('ffe9a0', .5, em=.5)
    for i in range(620): m.ball(at(r.uniform(0, tau), r.gauss(0, .75), r.gauss(0, .13)), r.uniform(.07, .24), dust if i % 3 else ch, 8, 5)
    for a, s in ((-2.45, 1.25), (-.4, 1.0), (.9, 1.2)): p = at(a); solid('rock', [('+', ell(tuple(p), (s, s * .8, s * .75)), 0), ('+', ell(tuple(p + V((.6, .1, .3))), s * .6), .3), ('-', ell(tuple(p + V((-.2, -s * .85, .1))), .38), .06), ('-', ell(tuple(p + V((.7, -s * .6, .35))), .26), .06)], 3000, ch, .06)
    p = at(-1.02); [m.tube([p + V((s * .75, -.7, -.7)), p + V((s * .75, .9, 1.0))], .07, wood, 6) for s in (-1, 1)]; [m.tube([p + V((s * .75, .8, -.7)), p + V((s * .75, -.8, .25))], .07, wood, 6) for s in (-1, 1)]
    for i in range(5): m.box(p + V((-.56 + .28 * i, .12, .1)), (.14, .03, 1.02), red if i % 2 else white, .02, (-.85, 0, 0))
    p = at(-1.95, 0, .6); m.tube([p - Z * 1.4, p + Z * .3], .1, gray, 10); m.ball(p + Z * .8, (.48, .32, .66), gray, 18, 12, k=.8); m.box(p + V((0, -.3, .95)), (.3, .06, .18), white, .04); text('0:00', p + V((0, -.38, .95)), .22, 'e0302a', depth=.01)
    p = at(.35); m.box(p, (.55, .5, .5), white, .1); [m.box(p + X * s * 1.5, (.85, .05, .5), mat('2459c9', .3), .03) for s in (-1, 1)]; m.lathe(p + V((0, -.5, .2)), (0, -1, .3), [(0, .1), (.3, .55), (.33, .5), (.1, .05)], mat(GOLD, .3, .8), 18)
    p = at(-2.95, 0, .3); [m.ball(p + V((r.gauss(0, .3), r.gauss(0, .3), r.gauss(0, .3))), r.uniform(.25, .42), mat('fff3cf', .7), 12, 8) for _ in range(10)]
    p = at(-.12, 0, .2); m.lathe(p - Z * .7, Z, [(0, .4), (.1, .75), (.7, .95), (1.2, .75), (1.3, .7)], mat('bfeaf6', .1, coat=1), 26); m.ball(p + V((0, -.72, 0)), (.42, .25, .28), mat('ff8a2a', .3), 14, 8); eye(m, p + V((-.15, -.95, .1)), .1)
    m.build('ring')
    if 'surfer' in CAST: put('surfer', Matrix.Translation(at(-1.62, .2, -.3)) @ Matrix.Rotation(.7, 4, 'Y') @ Matrix.Rotation(.5, 4, 'X'), 1.15)
    if 'king' in CAST: put('king', Matrix.Translation(at(-.72, .6, .3)) @ Matrix.Rotation(-.25, 4, 'Y'), .5)


# ---------------------------------------------------------------- the real models
CAST = {}
def frozen(path, clip=None, frame=1, keep=lambda o: True):
    with D.libraries.load(os.path.join(ART, path)) as (a, b): b.objects = a.objects
    S = bpy.context.scene; L = [o for o in b.objects if o]; [S.collection.objects.link(o) for o in L]
    ms = [o for o in L if o.type == 'MESH' and keep(o)]
    for o in L: o.hide_viewport = False; o.hide_set(False)
    if clip: arm = next(o for o in L if o.type == 'ARMATURE'); arm.animation_data.action = None; anim.use(arm, clip, frame)
    else: S.frame_set(frame)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in ms: e = o.evaluated_get(dg); q = D.meshes.new_from_object(e, depsgraph=dg); q.transform(e.matrix_world); out.append(q)
    D.batch_remove(L); return out


def make_cast():
    reset(); step = lambda k: (lambda o: '_S' in o.name and k in o.name.split('_')[1]); got = {}
    got['tiny'] = frozen('bosses/board-giant.blend', 'Walk', 5, step('0')); got['surfer'] = frozen('surfers/surfer.blend', None, 1); got['king'] = frozen('bosses/surfer-king/surfer-king.blend', 'Float', 10, lambda o: '3' in o.name.split('_')[1])
    with D.libraries.load(os.path.join(ART, 'hero-buggy', 'buggy.blend')) as (a, b): b.collections = ['HERO BUGGY']
    c = b.collections[0]; bpy.context.scene.collection.children.link(c); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); got['buggy'] = []
    for i in dg.object_instances:
        o = i.object
        if o.type in ('MESH', 'CURVE', 'FONT') and not o.hide_render: q = D.meshes.new_from_object(o, depsgraph=dg); q.transform(i.matrix_world); got['buggy'].append(q)
    for o in list(D.objects): D.objects.remove(o, do_unlink=True)
    for k, ms in got.items():
        obs = [D.objects.new('%s.%03d' % (k, i), q) for i, q in enumerate(ms)]; c = D.collections.new('cast ' + k); [c.objects.link(o) for o in obs]; c.use_fake_user = True; print(k, len(obs), sum(len(q.polygons) for q in ms))
    bpy.ops.wm.save_as_mainfile(filepath=WORK + '/cast.blend', compress=False)


def load_cast():
    with D.libraries.load(WORK + '/cast.blend') as (a, b): b.collections = [c for c in a.collections if c.startswith('cast ')]
    for c in b.collections: CAST[c.name[5:]] = c


def put(who, M, sc=1):
    e = D.objects.new(who, None); bpy.context.scene.collection.objects.link(e); e.instance_type = 'COLLECTION'; e.instance_collection = CAST[who]; e.matrix_world = M @ Matrix.Scale(sc, 4); return e


def stand(who, x, y, ang, z=0): return put(who, Matrix.Translation((x, y, z)) @ Matrix.Rotation(ang, 4, 'Z'))


# ---------------------------------------------------------------- places and pictures
def sky(c, strength, sun, energy=4.2, tint=(1, .93, .82), horizon=None):
    S = bpy.context.scene; w = D.worlds.new('sky'); S.world = w; w.use_nodes = True; nt = w.node_tree; b = nt.nodes['Background']; b.inputs[1].default_value = strength
    g = nt.nodes.new('ShaderNodeTexCoord'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); r = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(g.outputs['Generated'], s.inputs[0]); nt.links.new(s.outputs[2], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs[0]); r.color_ramp.elements[0].color = rgb(horizon or c); r.color_ramp.elements[0].position = .0; r.color_ramp.elements[1].color = rgb(c); r.color_ramp.elements[1].position = .45
    l = D.lights.new('sun', 'SUN'); l.energy = energy; l.angle = .05; l.color = tint; o = D.objects.new('sun', l); S.collection.objects.link(o); o.rotation_euler = sun


def ground(c, size=260, height=None, step=2.5, rough=.9):
    n = int(size * 2 / step); m = Mesh(); f = height or (lambda x, y: 0); q = [-size + step * i for i in range(n + 1)]; m.v = [V((x, y, f(x, y))) for y in q for x in q]; mt = mat(c, rough, vary=.06)
    for i in range(n):
        for j in range(n): k = i * (n + 1) + j; m.face((k, k + 1, k + n + 2, k + n + 1), mt)
    return m.build('ground')


def flat(x, y, r=26): return min(1, max(0, (sqrt(x * x + y * y) - r) / 40)) ** 1.5


def place_ship():
    sky('3f9be8', .85, (.75, .12, -.55), 4.6, horizon='bfe6f7'); hill = lambda x, y: flat(x, y) * 3.2 * (sin(y / 11) * .5 + sin(x / 17 + 1) * .5) if y < 95 else -9
    g = ground('d9a566', 240, hill, 3); g.visible_shadow = True; m = Mesh(); line = mat('a87642', .8); white, turq, red = mat('f7fbfb', .4), mat('2cc4c4', .12, coat=.6), mat('e0302a', .5)
    for x in np.arange(-60, 60.1, 1.5): m.v += [V((x + dx, y, hill(x, y) + .02)) for y in np.arange(-45, 91, 4) for dx in (-.045, .045)]; k = len(m.v) - 70; n = 35 - 1; k = len(m.v) - 2 * len(np.arange(-45, 91, 4)); [m.face((k + 2 * i, k + 2 * i + 1, k + 2 * i + 3, k + 2 * i + 2), line) for i in range(len(np.arange(-45, 91, 4)) - 1)]
    sea = Mesh(); sea.box((0, 420, -12), (900, 330, 1), mat('1f8fc4', .15, coat=.5), .1); sea.build('sea')
    m.tube([(-44, 78, 0), (-46, 80, 40)], [10, 9], white, 40); m.tube([(-44.8, 78.8, 20), (-45.6, 79.6, 31)], [9.9, 9.45], turq, 40); m.tube([(-46, 80, 40), (-46.3, 80.4, 43)], [9.6, 9.4], mat(NAVY, .4), 40)
    text('DAYS SINCE WE SANK', (-43.8, 68.2, 15), 1.45, NAVY, depth=.1); text('0', (-43.8, 68.4, 9.5), 7, 'e0302a', depth=.1)
    for i, (r, z) in enumerate(((22, 5), (16, 9.5), (10, 14))): m.lathe((46, 88, z - 5), Z, [(0, r), (4.2, r), (4.5, r + .7), (5.0, r + .7), (5.1, r - .5), (5.1, .01)], white if i != 1 else mat('bff0ee', .4), 60)
    for x in range(-90, 91, 6): m.tube([(x, 94, -1), (x, 94, 2.6)], .2, white, 8)
    for z in (1.4, 2.6): m.tube([(-90, 94, z), (90, 94, z)], .22, white, 8)
    r = random.Random(2)
    for x, y, a in ((-21, 17, .5), (-26, 11, .9), (23, 25, -.4), (31, 20, -1.0), (-15, 27, .1)):
        R = Matrix.Rotation(a, 3, 'Z'); h = hill(x, y); p = V((x, y, h)); m.box(p + Z * .55, (.8, 1.7, .1), white, .06, R); m.box(p + R @ V((0, 1.5, 1.05)), (.8, .1, .75), white, .06, R @ Matrix.Rotation(-.6, 3, 'X')); [m.box(p + R @ V((s * .4, 0, .68)), (.18, 1.6, .05), turq, .03, R) for s in (-1, 1)]; [m.tube([p + R @ V((s * .7, t, 0)), p + R @ V((s * .7, t, .5))], .06, white, 6) for s in (-1, 1) for t in (-1.4, 1.4)]
    for x, y in ((-24, 15), (27, 23)): h = hill(x, y); m.tube([(x, y, h), (x, y, h + 4.6)], .1, white, 8); [m.lathe((x, y, h + 4.9), Z, [(0, .0)], white) if False else None]; k = len(m.v); m.v += [V((x, y, h + 5.2))] + [V((x + cos(a) * 2.9, y + sin(a) * 2.9, h + 4.1)) for a in np.linspace(0, tau, 12, endpoint=False)]; [m.face((k, k + 1 + i, k + 1 + (i + 1) % 12), red if i % 2 else white, True) for i in range(12)]
    m.build('deck')


def place_corn():
    sky('5b4a9e', .8, (1.02, .1, -.75), 4.6, (1, .74, .48), horizon='ffb48a'); hill = lambda x, y: flat(x, y, 30) * 4 * (sin(y / 16 + 1) * .5 + sin(x / 21) * .6 + .3); ground('c2904a', 240, hill, 3); r = random.Random(4); P = []
    m = Mesh(); st, lf, cob = mat('b5a03c', .7), mat('d9b13a', .65), mat('ffc83a', .5)
    for s in range(2):
        q = Mesh(); h = 2.5 + .3 * s; q.tube([(0, 0, 0), (.06, 0, h)], [.05, .025], st, 5)
        for i in range(7): a = i * 2.4 + s; z = .4 + i * .3; d = V((cos(a), sin(a), 0)); q.loft([(V((0, 0, z)), d.cross(Z) * .04, Z * .02), (V((0, 0, z + .35)) + d * .4, d.cross(Z) * .1, Z * .02), (V((0, 0, z + .25)) + d * .85, d.cross(Z) * .05, Z * .01), (V((0, 0, z)) + d * 1.05, V(), V())], lf, 4)
        q.ball((.12, 0, 1.45), (.1, .1, .24), cob, 8, 6); [q.tube([(.06, 0, h), (.06 + .2 * cos(a), .2 * sin(a), h + .35)], .02, st, 4) for a in (0, 2, 4)]; o = q.build('corn'); P.append(o.data); D.objects.remove(o)
    c = bpy.context.scene.collection
    for i in range(9000):
        x, y = r.uniform(-75, 75), r.uniform(-14, 105)
        if (abs(x) < 17 and y < 11.5) or (abs(x) < 21 and y < 7) or y < 6 - (abs(x) - 21) * .5: continue
        o = D.objects.new('c', P[i % 2]); c.objects.link(o); o.location = (x, y, hill(x, y)); o.rotation_euler.z = r.uniform(0, 6); o.scale = (1.25,) * 3
    red, white, roof = mat('b8322a', .7), mat('fff0dc', .7), mat('5b3b46', .7); b = V((44, 84, hill(44, 84))); m.box(b + Z * 5, (9, 12, 5), red, .1); k = len(m.v); m.v += [b + V((x, y, z)) for y in (-13, 13) for x, z in ((-10, 9.6), (0, 17), (10, 9.6))]; [m.face([k + i for i in f], mt, True) for f, mt in (((0, 1, 2), red), ((3, 5, 4), red), ((0, 3, 4, 1), roof), ((1, 4, 5, 2), roof))]; m.box(b + V((0, -12.1, 3)), (3, .15, 3), white, .1); m.box(b + V((0, -12.15, 11.5)), (1.2, .15, 1.2), mat('ffd98a', .5, em=3), .1)
    p = V((-47, 92, 24)); m.lathe(p, (0, .15, 1), [(-1.5, 1), (-1.0, 5), (0, 8), (.5, 8), (1.2, 4), (3.2, 3), (4.2, .01)], mat('8fa3b8', .25, .8), 40); [m.ball(p + V((cos(a) * 6.4, sin(a) * 6.4, -.5)), .6, mat('8dff9a', .3, em=6), 10, 6) for a in np.linspace(0, tau, 10, endpoint=False)]; m.build('farm')


def place_airport():
    sky('8fc4e8', .85, (.95, .1, .6), 4.4, (1, .86, .76), horizon='ffc2c4'); hill = lambda x, y: flat(x, y, 30) * 3 * (sin(y / 15) * .5 + sin(x / 19 + 2) * .5) if y < 70 else -.2; ground('9cc47a', 240, hill, 3); m = Mesh(); mint, orange, yellow, glass, dark, white = mat('a5e0c8', .5), mat('ff8a2a', .5), mat('ffd24a', .5), mat('5fa8c8', .08, .3, coat=1), mat('3b4252', .7), mat('fff8ec', .5)
    m.box((3, 8, .06), (90, 7.2, .1), dark, .04); [m.box((x, 8, .17), (.35, 7.0, .02), yellow, .01, (0, 0, .0)) for x in np.arange(-86, 88, 3)]; [m.box((3, 8 + s * 7.4, .16), (90, .25, .18), orange, .05) for s in (-1, 1)]
    for x in (-40, 0, 40): m.tube([(x, 84, -3), (x, 112, -3)], (22, 15), mt := mat('7fb866', .9), 40, axis=X); m.box((x, 83, 3.5), (17, 1, 4), glass, .1); m.box((x, 82.6, 8), (18, 1.2, .9), mint, .3); [m.box((x + d, 82.4, 3.5), (.3, 1, 4), white, .05) for d in range(-16, 17, 4)]
    text('LOST LUGGAGE INTERNATIONAL', (-3, 81.2, 34.5), 5.2, 'ff8a2a', depth=.4); t = V((62, 74, 0)); m.tube([t, t + Z * 24], [3, 2.4], white, 28); m.lathe(t + Z * 24, Z, [(0, 2.6), (2, 6), (5.5, 6.8), (6.2, 5.8), (6.5, .01)], mint, 32); m.lathe(t + Z * 26.3, Z, [(0, 6.2), (2.4, 6.95)], glass, 32); m.box(t + Z * 33, (3.4, 1.6, 2.3), mat('b5652b', .5), .3, (0, .2, .4))
    q = V((-64, 58, 0)); m.tube(curve([q + V((-18, 0, 7)), q + V((-14, 0, 7)), q + V((8, 0, 7)), q + V((17, 0, 6.6)), q + V((19, 0, 6.2))], 4), [1.2, 2, 2.6, 3, 3, 3, 3, 3, 3, 3, 3, 3, 2.8, 2.2, 1.6, 1, .3][:17], white, 26); m.box(q + V((0, -10, 5.6)), (3, 12, .3), mint, .2, (0, 0, .25)); m.box(q + V((-16, 0, 11)), (2.4, .3, 4), orange, .2, (0, -.3, 0))
    for x, y, c, a in ((-19, 11, 'e0302a', .3), (-24, 7, '2f6fd0', -.5), (21, 7.5, '17a398', .5), (27, 10, 'e8a21f', -.2)): m.box((x, y, 1.6), (.9, 1.5, 1.35), mat(c, .5), .25, (0, 0, a)); m.box((x, y, 1.6), (.95, .2, 1.4), white, .1, (0, 0, a))
    m.build('airport')


def fir(m, p, h, snow, green):
    for i in range(4): z = h * (.12 + .21 * i); w = h * (.3 - .062 * i); m.lathe(V(p) + Z * z, Z, [(0, w), (h * .05, w * .85), (h * .32, .02)], green, 12); m.lathe(V(p) + Z * (z + h * .055), Z, [(0, w * .86), (h * .28, .02)], snow, 12)
    m.tube([p, V(p) + Z * h * .2], h * .035, mat('6b3d22', .7), 8)


def place_ski():
    sky('3d8fe0', .75, (.85, .1, -.7), 3.6, (1, .95, .88), horizon='d5ecfb'); hill = lambda x, y: flat(x, y, 28) * (2.4 * sin(y / 13 + .5) + 1.6 * sin(x / 15) + max(0, y - 40) ** 1.35 * .2); ground('eef4fb', 240, hill, 3, .75); m = Mesh(); snow, green, r = mat('ffffff', .6, vary=.02), mat('2f7a55', .8), random.Random(8)
    for i in range(80):
        x, y = r.uniform(-105, 105), r.uniform(26, 120)
        if abs(x) < 26 and y < 60: continue
        fir(m, (x, y, hill(x, y) - .3), r.uniform(6, 13), snow, green)
    for x, y, c in ((-34, 48, 'e0302a'), (37, 54, 'ffc21f'), (-6, 74, 'e0302a')): h = hill(x, y); ice = mat('dcecfa', .35, coat=.3); m.lathe((x, y, h - 1), Z, [(0, 8.5), (2.5, 8.2), (5, 6), (6.6, 3), (7.1, .01)], ice, 28); m.tube([(x, y - 10.5, h - .6), (x, y - 5, h - .6)], [3.0, 3.0], snow, 24); m.lathe((x, y - 10.6, h - .6), -Y, [(0, 2.1), (.04, .01)], mat('24406e', .7), 24); m.tube([(x, y, h + 6), (x, y, h + 10)], .12, mat('6b3d22', .6), 6); m.box((x + 1.5, y, h + 9), (1.4, .05, .9), mat(c, .5), .03)
    a, b = V((-90, 60, 27)), V((95, 74, 33)); [m.tube([a + Y * d, b + Y * d], .09, mat(NAVY, .4), 6) for d in (0, 4)]
    for i in range(9): p = a.lerp(b, (i + .4) / 9); m.tube([p, p - Z * 2.6], .08, mat(NAVY, .4), 6); m.box(p - Z * 3.0, (1.6, .5, .12), mat('ffc21f', .5), .06); m.box(p + V((0, .5, -2.2)), (1.6, .1, .75), mat('e0302a', .5), .06)
    for x, y, c in ((-17, 6, 'e0302a'), (-21, 12, '2459c9'), (19, 9, 'ffc21f'), (24, 4, 'e0302a')): h = hill(x, y); m.tube([(x, y, h), (x, y, h + 3.2)], .09, mat('6b3d22', .6), 6); k = len(m.v); m.v += [V((x, y, h + 3.2)), V((x, y, h + 2.1)), V((x + 1.7, y, h + 2.65))]; m.face((k, k + 1, k + 2), mat(c, .5))
    m.build('valley')


def place_moon():
    sky('05060f', .5, (.8, .25, -.75), 4.4, (1, .96, .9), horizon='0b1026'); S = bpy.context.scene; r = random.Random(3); pits = [(-26, 17, 8), (31, 27, 11), (-48, 44, 15), (6, 48, 11), (-17, -14, 3.2), (23, -5, 3.4), (62, 62, 16), (-80, 20, 12), (-8, 80, 14), (15, 21, 3.2), (-37, -2, 4.5)]
    def hill(x, y):
        z = flat(x, y, 24) * 2.5 * (sin(y / 17) + sin(x / 14 + 1)) * .6
        for a, b, q in pits:
            d = sqrt((x - a) ** 2 + (y - b) ** 2) / q
            if d < 1.7: z += q * (.2 * math.exp(-((d - 1.05) / .2) ** 2) - (.36 * (1 - d * d) if d < 1 else 0))
        return z
    ground('ecc85a', 200, hill, 1.4, .75); f = D.lights.new('fill', 'SUN'); f.energy = 1.0; f.color = (.6, .75, 1); o = D.objects.new('fill', f); S.collection.objects.link(o); o.rotation_euler = (1.0, 0, 1.0)
    m = Mesh(); star = mat('ffffff', .5, em=5); E = V((58, 190, 72)); blue = mat('2f8fe0', .4, em=.35); land = mat('5fb85a', .6, em=.25); m.ball(E, 24, blue, 48, 28)
    for i in range(230): a, h = r.uniform(-1.0, 1.0), r.uniform(.02, .85); d = V((sin(a) * cos(h), cos(a) * cos(h), sin(h))); m.ball(d * 360, r.uniform(.25, .8), star, 6, 4)
    for i in range(16): a, h = r.uniform(-1.2, 1.2), r.uniform(-1, 1); d = V((sin(a) * cos(h), -cos(a) * cos(h), sin(h))); m.ball(E + d * 22.2, (r.uniform(3, 6), 2.4, r.uniform(2, 4.5)), land if i % 3 else mat('ffffff', .6, em=.4), 14, 8, R=d.to_track_quat('-Y', 'Z').to_matrix())
    for x, y in ((-20, 7), (18.5, 9)): h = hill(x, y); m.tube([(x, y, h), (x, y, h + 4)], .08, mat('cfd6de', .3, .8), 8); m.box((x + 1.2, y, h + 3.3), (1.2, .04, .65), mat('e0302a', .5), .02)
    m.build('space')


BOSSES = {   # place, turn, what stands where, camera, target, lens, exposure
    'lord-thermidor': (thermidor, place_ship, 24, (-8.6, -6.2, .5), (-11.6, -5.0, .2), (15.2, 5.2, -.32), (1.6, -40, 6.2), (1.6, 0, 6.1), 39, -.25),
    'big-brenda': (brenda, place_corn, 30, (-3.6, -9.4, .35), (5.4, -6.6, -.2), (15.8, 4.6, -.32), (1.6, -40, 6.8), (1.6, 0, 6.5), 37, -.05),
    'excess-baggage': (baggage, place_airport, 14, (2.6, -9.6, .45), (8.4, -5.4, -.2), (16.2, 4.4, -.3), (1.3, -42, 6.4), (1.3, 0, 6.3), 38, -.25),
    'cuckoo-klaus': (klaus, place_ski, 20, (-9.0, -4.6, .5), (-12.2, -3.0, .2), (14.4, 4.2, -.32), (1.0, -42, 6.6), (1.0, 0, 7.6), 37, -.2),
    'planet-gouda': (gouda, place_moon, 16, (-8.6, -13.0, .5), (-5.4, -13.6, .1), (19.4, 3.0, -.36), (1.5, -50, 7.2), (1.8, 0, 8.4), 38, .0)}


def shoot(path, loc, tgt, lens, size, pct, spp, exposure):
    S = bpy.context.scene; c = D.objects.new('cam', D.cameras.new('cam')); S.collection.objects.link(c); c.location = loc; c.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_end = 3000; S.camera = c
    S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = spp; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .03; S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.max_bounces = 4; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 2; S.cycles.caustics_reflective = S.cycles.caustics_refractive = False
    S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = exposure; S.render.resolution_x, S.render.resolution_y = size; S.render.resolution_percentage = pct; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 88; S.render.filepath = path; bpy.ops.render.render(write_still=True); print('SHOT', path, round(time.time() - T0, 1), flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]; pct = int(a[1]) if len(a) > 1 else 50; spp = int(a[2]) if len(a) > 2 else 24; tail = a[3] if len(a) > 3 else ''
    if a[0] == 'cast': make_cast(); sys.exit()
    reset(); load_cast()
    if a[0] == 'lineup':
        x = -39
        for k, (make, _, turn, *_r) in BOSSES.items():
            before = set(D.objects); make(); x += {'planet-gouda': 13.5, 'excess-baggage': 8}.get(k, 6); group(before, (x, 0, 0), radians(turn * .6)); x += {'planet-gouda': 13.5, 'lord-thermidor': 9, 'big-brenda': 12.5, 'excess-baggage': 7}.get(k, 6)
        stand('tiny', -47, 1, .2); stand('buggy', -39.5, -7, .4); stand('surfer', -36, -7, .1); sky('6fb4ea', .85, (.8, .1, -.6), 4.4, horizon='dff1fb'); ground('e6cfa0', 260, None, 20); shoot(OUT + '/all-five' + tail + '.jpg', (-1, -132, 18), (-1, 0, 7.6), 43, (2200, 620), pct, spp, -.25)
    else:
        make, place, turn, car, kid, tiny, loc, tgt, lens, ex = BOSSES[a[0]]; before = set(D.objects); make(); group(before, (0, 0, 0), radians(turn)); print('MADE', round(time.time() - T0, 1), flush=True)
        if len(a) > 4: sky('9cc4e8', .9, (.8, .1, -.6), 4.2); ground('d9cfc0', 200, None, 20); q = eval(a[4]); shoot(OUT + '/' + a[0] + tail + '.jpg', q[0], q[1], q[2], (1200, 900), pct, spp, -.2)
        else: place(); stand('buggy', *car); stand('surfer', *kid); stand('tiny', *tiny); shoot(OUT + '/' + a[0] + tail + '.jpg', loc, tgt, lens, (1600, 900), pct, spp, ex)
