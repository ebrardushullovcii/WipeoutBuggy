"""Everything that grows: the corn, standing and flat, and the plants around it. Each has simpler shapes for farther away.

A plant is one mesh in the layer Dye. Its alpha says how far a point sways: 0 at the foot, 1 at the tips.
The corn keeps the layout's budget: 360, 72 and 12 triangles for a patch of 3 x 3 m."""
import sys
sys.path[:0] = ['../map-redwater/look']
from brush import *


class Leafy:
    """Triangles with a colour, a sway and a light direction for every corner."""
    def __init__(s, seed=1): s.v = []; s.f = []; s.c = []; s.w = []; s.n = []; s.r = Random(seed)

    def face(s, pts, cols, sway, up=.75, away=None, round_=False):
        """up: how much the light treats it like something that faces the sky. That keeps a field calm instead of glittering.
        round_: the light sees a ball around `away` instead of flat faces."""
        P = [V(p) for p in pts]; n = (P[1] - P[0]).cross(P[2] - P[0]); n = n.normalized() if n.length > 1e-9 else Z.copy()
        if away is not None and n.dot(sum(P, V()) / len(P) - V(away)) < 0: P = P[::-1]; cols = cols[::-1]; sway = sway[::-1]; n = -n
        if away is None and n.z < 0: P = P[::-1]; cols = cols[::-1]; sway = sway[::-1]; n = -n
        k = len(s.v); s.v += P; s.f.append(tuple(range(k, k + len(P)))); s.c += [rgb(c) for c in cols]; s.w += list(sway); s.n += [(((p - V(away)).normalized() if round_ else n) * (1 - up) + Z * up).normalized() for p in P]; return s

    def tris(s): return sum(len(f) - 2 for f in s.f)

    def save(s, name, mat=None):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in s.v], [], s.f); me.polygons.foreach_set('use_smooth', [True] * len(s.f))
        if mat: me.materials.append(mat)
        a = me.color_attributes.new(name='Dye', type='BYTE_COLOR', domain='POINT'); c = np.ones((len(s.v), 4), 'f'); c[:, :3] = np.clip(np.array(s.c), 0, 1) ** 2.2; c[:, 3] = np.clip(s.w, 0, 1); a.data.foreach_set('color', c.ravel())
        me.color_attributes.active_color = a; me.color_attributes.render_color_index = 0; me.normals_split_custom_set_from_vertices([tuple(n) for n in s.n]); me.update(); me.use_fake_user = True; return me


SOIL, STEM, LEAF, SUN, TIP, COB, SILK = '9a7426', 'c9a236', 'd6ae38', 'f0c140', 'ffd95e', 'ffb21e', 'e8784a'   # gold down to the foot, so near corn is as bright as the closed field far away
H = 1.5


def stand(k, seed=1):
    """Twelve plants in three rows. k: 0 whole plants, 1 three leaves each, 2 one block with a combed top."""
    q = Leafy(seed); r = q.r
    if k == 2:                                                               # twelve triangles: four sides and a top of two roofs along the rows
        a, b, h = 1.5, .5, H
        low, mid, top = SOIL, mix(LEAF, SOIL, .2), mix(LEAF, SUN, .6); P = [(-a, -a), (a, -a), (a, a), (-a, a)]
        for i in range(4): (x, y), (u, v) = P[i], P[(i + 1) % 4]; q.face([(x, y, -.4), (u, v, -.4), (u, v, h * .72), (x, y, h * .72)], [low, low, mid, mid], [0, 0, .5, .5], .55, (0, 0, .5))
        for i in range(4): (x, y), (u, v) = P[i], P[(i + 1) % 4]; q.face([(x, y, h * .72), (u, v, h * .72), (0, 0, h * .97)], [mid, mid, top], [.5, .5, .8], .8, (0, 0, 0))
        return q
    for i in range(12):
        x, y = (i % 4 - 1.5) * .75 + r.uniform(-.13, .13), (i // 4 - 1) * 1. + r.uniform(-.1, .1); h = H * r.uniform(.82, 1.); t = r.uniform(0, tau); luck = r.random(); leaf, sun = mix(LEAF, STEM, luck * .6), mix(SUN, LEAF, .35 * luck)
        at = lambda d, e, z: (x + d * cos(e), y + d * sin(e), z)
        if k == 1:
            for j in range(3): e = t + j * tau / 3; q.face([at(0, e, -.3), at(.5, e + .5, h * .62), at(.1, e, h * 1.02), at(.34, e - .75, h * .5)], [mix(SOIL, LEAF, .25), mix(sun, TIP, .3), TIP, mix(leaf, SUN, .45)], [0, .5, 1, .4], .8, at(0, 0, h * .4))
            continue
        for j in range(3): e = t + j * tau / 3; q.face([at(.05, e, -.35), at(.05, e + tau / 3, -.35), at(.03, e + tau / 3, h * .84), at(.03, e, h * .84)], [SOIL, SOIL, STEM, STEM], [0, 0, .8, .8], .45, at(0, 0, h * .4))
        for j in range(6):                                                   # leaves climb round the stem, rise and hang over
            e = t + j * 2.4; z = h * (.12 + .115 * j); l = (.7 - .05 * j) * r.uniform(.88, 1.12); w = .16 - .012 * j; g = e + pi / 2; m = l * .52; up = h * (.2 - .012 * j)
            c = mix(leaf, sun, min(1, .1 + j / 4.5)); off = lambda p, d: (p[0] + d * cos(g), p[1] + d * sin(g), p[2])
            a, b, tip = at(.02, e, z), at(m, e, z + up), at(l, e + .12, z + up * (.15 + .12 * j))
            q.face([off(a, -.035), off(a, .035), off(b, w), off(b, -w)], [mix(c, SOIL, .45), mix(c, SOIL, .45), c, mix(c, TIP, .25)], [z / h * .5, z / h * .5, z / h * .8 + .1, z / h * .8 + .1], .7); q.face([off(b, -w), off(b, w), tip], [mix(c, TIP, .25), c, mix(sun, TIP, .65)], [z / h * .8 + .1, z / h * .8 + .1, 1], .7)
        if i % 3 == 0:                                                       # every third one shows its cob
            e = t + 1.2; a, b, c0 = at(.06, e, h * .44), at(.17, e, h * .56), at(.2, e, h * .8); s_ = .1; g = e + pi / 2; q.face([a, (b[0] + s_ * cos(g), b[1] + s_ * sin(g), b[2]), c0, (b[0] - s_ * cos(g), b[1] - s_ * sin(g), b[2])], [LEAF, COB, SILK, COB], [.4, .5, .6, .5], .4, at(0, 0, h * .5)); e2 = t + 3.; q.face([at(.01, e2, h * .8), at(.13, e2, h * 1.03), at(.02, e2, h * .97)], [SUN, TIP, SILK], [.8, 1, 1], .6)
        else:
            for j in range(3): e = t + .4 + j * tau / 3; q.face([at(.02, e + 1.5, h * .8), at(.02, e - 1.5, h * .8), at(.17, e, h * 1.03)], [STEM, STEM, TIP], [.8, .8, 1], .6)
    return q


def flat(k, seed=5):
    """The same patch lying down: bright straw, all combed one way, a few cobs. It's what you see of a lane from far away, so it's pale.
    Its edge is ragged, reaches 15 to 45 cm over the 3 m of the patch and lies a little lower than the middle, so neighbours slide under each other and no square shows."""
    q = Leafy(seed); r = q.r; straw = ['f0d27c', 'e6c060', 'f7e19a', 'dcb04e']
    n = 10 if k else 28; edge = []
    for i in range(n):
        t = (i + r.uniform(-.25, .25)) * tau / n; b = 1.5 / max(abs(cos(t)), abs(sin(t))); b = min(b, 1.85) + (.45 if i % 2 else .15) * r.uniform(.8, 1.); edge.append((b * cos(t), b * sin(t), .05 if k else .03))
    for i in range(n): q.face([(0, 0, .09 if k else .07), edge[i], edge[(i + 1) % n]], [straw[0] if k else 'dcb964', *['ecca72' if k else 'd6b059'] * 2], [0] * 3, 1.)
    if k: return q
    for i in range(18):                                                      # long stalks with their leaves, so a lane looks combed
        x, y = -1.5 + (i % 3) * .85 + r.uniform(-.12, .12), -1.38 + (i // 3) * .54 + r.uniform(-.14, .14); t = r.uniform(-.16, .16); l = r.uniform(1.25, 1.6); w = r.uniform(.1, .17); c = straw[i % 4]; z = .075 + .01 * (i % 4); d, e = cos(t), sin(t)
        at = lambda u, v, h: (x + u * d - v * e, y + u * e + v * d, h); q.face([at(0, -.05, z), at(l * .6, -w, z + .025), at(l * .6, w, z + .025), at(0, .05, z)], [mix(c, 'a8803a', .5), c, c, mix(c, 'a8803a', .5)], [0] * 4, .93); q.face([at(l * .6, -w, z + .025), at(l, r.uniform(-.08, .08), z + .05), at(l * .6, w, z + .025)], [c, 'fbeab0', c], [0] * 3, .93)
    for i in range(3):
        x, y, t = r.uniform(-1.1, 1.1), r.uniform(-1.1, 1.1), r.uniform(0, tau); d, e = cos(t), sin(t); p = lambda u, v, z: (x + u * d - v * e, y + u * e + v * d, z); q.face([p(-.2, 0, .12), p(0, -.09, .14), p(.22, 0, .12), p(0, 0, .24)], [COB, COB, 'ffd75e', 'ffc233'], [0] * 4, .5); q.face([p(-.2, 0, .12), p(0, .09, .14), p(.22, 0, .12), p(0, 0, .24)], [COB, COB, 'ffd75e', 'ffc233'], [0] * 4, .5)
    for i in range(12):                                                      # loose stalks over all four edges
        t = i * tau / 12 + r.uniform(-.2, .2); x, y = 1.35 * cos(t), 1.35 * sin(t); e, l, w = r.uniform(-.5, .5) + (pi if x < 0 else 0), r.uniform(.6, .9), r.uniform(.05, .09); d, g = cos(e), sin(e); c = straw[i % 4]
        q.face([(x - g * w, y + d * w, .075), (x + g * w, y - d * w, .075), (x + l * d, y + l * g, .06)], [c, c, 'fbeab0'], [0] * 3, .93)
    return q


def tuft(kind, k):
    """Meadow grass with clover (0), long grass with seed heads (1), daisies (2)."""
    q = Leafy(20 + kind); r = q.r; n = (16, 8, 4)[k]; tall = (.42, .85, .4)[kind]; low, top = [('3f7d45', 'a8c957'), ('6f8a3c', 'ecd488'), ('3a7a52', '9cc75c')][kind]; f = (16 / n) ** .5
    for i in range(n):
        t = i * 2.4 + r.uniform(-.3, .3); d = .32 * sqrt((i + .5) / n); h = tall * r.uniform(.7, 1.1); w = .055 * f; x, y = d * cos(t), d * sin(t); l = d * .7 + .16 * tall; g = t + pi / 2; q.face([(x - w * cos(g), y - w * sin(g), -.05), (x + w * cos(g), y + w * sin(g), -.05), (x + l * cos(t), y + l * sin(t), h)], [low, low, top], [0, 0, 1], .7)
    if kind != 1 and k < 2:
        for i in range((5, 3)[k]):
            t = i * 2.1 + 1; d = r.uniform(.1, .34); h = tall * r.uniform(.8, 1.15); x, y = d * cos(t), d * sin(t); s = .085; c, m = ('c08ad0', 'e7b7ea') if kind == 0 else ('fff6e2', 'ffc233')
            for j in range(3): e = j * tau / 3 + t; q.face([(x + s * cos(e), y + s * sin(e), h), (x + s * cos(e + 2.09), y + s * sin(e + 2.09), h), (x, y, h + .05)], [c, c, m], [1, 1, 1], .8)
    return q


def sunflower(kind, k):
    """As tall as the car's roof bar and always facing the last sun, so a row of them looks at you from the east."""
    q = Leafy(40 + kind); r = q.r; h = (2.3, 2.9, 1.8)[kind]; n = (14, 9, 6)[k]; size = (.72, .84, .6)[kind]; F = Matrix.Translation((.1, 0, h)) @ Matrix.Rotation(-pi / 2 + .32, 4, 'Y') @ Matrix.Identity(4)
    stem = '5f8a34'; pts = [(0, 0, -.2), (-.05, .02, h * .55), (0, 0, h)]
    for a, b in zip(pts, pts[1:]):
        for j in range(3 if k < 2 else 1):
            e, g = j * tau / 3, (j + 1) * tau / 3; w = .05; q.face([(a[0] + w * cos(e), a[1] + w * sin(e), a[2]), (a[0] + w * cos(g), a[1] + w * sin(g), a[2]), (b[0] + w * cos(g), b[1] + w * sin(g), b[2]), (b[0] + w * cos(e), b[1] + w * sin(e), b[2])], ['3b5a24', '3b5a24', stem, stem], [a[2] / h * .8, a[2] / h * .8, b[2] / h * .8, b[2] / h * .8], .4, (a[0], a[1], (a[2] + b[2]) / 2))
    for i in range((5, 4, 2)[k]):
        t = i * 2.4; z = h * (.22 + .13 * i); l = .78 - .07 * i; w = .27; g = t + pi / 2; q.face([(0, 0, z), (l * .55 * cos(t) + w * cos(g), l * .55 * sin(t) + w * sin(g), z + .16), (l * cos(t), l * sin(t), z), (l * .55 * cos(t) - w * cos(g), l * .55 * sin(t) - w * sin(g), z + .16)], ['4a7430', '6d9c3c', 'a5c250', '5d8c38'], [z / h * .7] * 4, .7)
    p = lambda d, t, z: tuple(F @ V((d * cos(t), d * sin(t), z)))
    for i in range(n): t = i * tau / n; u = pi / n * 1.15; q.face([p(size * .4, t - u, .02), p(size * .75, t - u * .8, .06), p(size * r.uniform(.95, 1.08), t, -.03), p(size * .75, t + u * .8, .06), p(size * .4, t + u, .02)], ['f08a1c', 'ffb81f', 'ffdf5a', 'ffc62e', 'f08a1c'], [1] * 5, .3)
    m = (9, 6, 5)[k]; q.face([p(size * .46, i * tau / m, .05) for i in range(m)], ['5b3520'] * m, [1] * m, .2)
    if k == 0: q.face([p(size * .24, i * tau / 6, .1) for i in range(6)], ['8f5a26'] * 6, [1] * 6, .2)
    return q


def pumpkin(kind, k):
    """One, two or three of them on a vine. Low enough to roll over."""
    q = Leafy(60 + kind); r = q.r; n = (10, 7, 5)[k]; rings = (5, 4, 3)[k]
    for j in range((1, 2, 3)[kind]):
        a = j * 2.2 + kind; d = 0 if j == 0 else .75; x, y = d * cos(a), d * sin(a); s = (.42, .34, .27)[j] * (1.15 if kind == 0 else 1.); hue = ['f07a1a', 'f59a2c', 'e8611c'][(j + kind) % 3]
        def P(i, m): u = pi * m / rings; t = tau * i / n; w = s * sin(u) * (1 + .09 * cos(t * n / 2)) if k == 0 else s * sin(u); return (x + w * cos(t), y + w * sin(t), s * .72 * (1 - cos(u)) * .98 - .06)
        for m in range(rings):
            for i in range(n):
                f = [P(i, m), P(i + 1, m), P(i + 1, m + 1), P(i, m + 1)]; f = f[1:] if m == 0 else f[:3] if m == rings - 1 else f; c = mix(hue, '8c3512', max(0, .55 - m / rings)); c = mix(c, 'ffc25a', .3 * (m / rings) * (i % 2)); q.face(f, [c] * len(f), [0] * len(f), .25, (x, y, s * .6), True)
        if k < 2: q.face([(x - .04, y, s * 1.36), (x + .04, y, s * 1.36), (x + .1, y + .05, s * 1.36 + .18)], ['5a6b2a'] * 3, [0] * 3, .4)
    for i in range((8, 5, 2)[k]): t = i * 2.4; d = r.uniform(.45, 1.); x, y = d * cos(t), d * sin(t); w = r.uniform(.2, .3); z = r.uniform(.12, .26); q.face([(x + w * cos(t + e), y + w * sin(t + e), z + (.07 if i_ % 2 else -.05)) for i_, e in enumerate((0, 1.25, 2.5, 3.8, 5.1))], [mix('3f7a3a', '86b04a', r.random())] * 5, [.25] * 5, .8)
    return q


def crown(q, blobs, k, dark, mid, light, seed=0):
    """Round clumps of leaves, painted from dark below to bright above."""
    n, m = [(9, 5), (7, 4), (5, 3)][k]; top = max(b[2] + b[3] for b in blobs); low = min(b[2] - b[3] for b in blobs); r = Random(seed)
    for x, y, z, s, sq in blobs:
        wob = [[1 + r.uniform(-.13, .13) for _ in range(n)] for _ in range(m + 1)]
        def P(i, j): u = pi * j / m; t = tau * (i + .5 * (j % 2)) / n; w = s * wob[j][i % n]; return V((x + w * sin(u) * cos(t), y + w * sin(u) * sin(t), z - w * sq * cos(u)))
        def tint(p): h = min(max((p.z - low) / (top - low), 0), 1); return mix(mix(dark, mid, min(1, h * 1.9)), light, max(0, h * 1.9 - .9))
        for j in range(m):
            for i in range(n):
                f = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]; f = f[1:] if j == 0 else f[:3] if j == m - 1 else f; q.face(f, [tint(p) for p in f], [.35 + .4 * (p.z - low) / (top - low) for p in f], .2, (x, y, z), True)


def tree(kind, k):
    """0, 1: apple trees. 2: a tall poplar. 3: a round oak. Only outside the playground, so they stop nobody."""
    q = Leafy(80 + kind); trunk = '6b4a38'; n = (7, 5, 3)[k]; h, w = [(3.4, .32), (3., .3), (3., .34), (4.4, .55)][kind]
    for (a, ra), (b, rb) in (((-.6, w * 1.5), (h * .45, w * .85)), ((h * .45, w * .85), (h * 1.15, w * .6))):
        for i in range(n): t, u = tau * i / n, tau * (i + 1) / n; q.face([(ra * cos(t), ra * sin(t), a), (ra * cos(u), ra * sin(u), a), (rb * cos(u), rb * sin(u), b), (rb * cos(t), rb * sin(t), b)], [mix(trunk, '3d2a2a', .4)] * 2 + [trunk] * 2, [0, 0, .1, .1], .15, (0, 0, (a + b) / 2))
    blobs = [[(0, 0, 4.6, 2.1, .8), (1.5, .4, 4.2, 1.5, .8), (-1.3, .8, 4.3, 1.5, .85), (.1, -1.4, 4.2, 1.45, .8)], [(0, .2, 4., 1.9, .85), (1.2, -.7, 3.9, 1.4, .8), (-1.2, -.3, 3.8, 1.5, .85)], [(0, 0, 4.4, 1.35, 1.7), (.1, 0, 8., 1.25, 2.), (0, .1, 11.2, .85, 2.2)], [(0, 0, 7.6, 3.6, .8), (2.7, .8, 6.6, 2.5, .8), (-2.4, 1.5, 6.8, 2.6, .8), (-.4, -2.6, 6.6, 2.5, .8), (.5, .6, 9.3, 2.4, .8)]][kind]
    crown(q, blobs[:1] + blobs[1:] if k < 2 else blobs, k, *[('2c5b48', '5c9447', 'c9cf5a'), ('2c5b48', '6a9a43', 'd6c955'), ('25564f', '4c8a4d', 'b9c455'), ('2a4f4a', '4f8446', 'd9b84c')][kind], kind)
    if kind < 2 and k < 2:
        r = q.r
        for i in range((16, 8)[k]):
            b = blobs[i % len(blobs)]; t, u = r.uniform(0, tau), r.uniform(.7, 1.9); d = b[3] * 1.02; x, y, z = b[0] + d * sin(u) * cos(t), b[1] + d * sin(u) * sin(t), b[2] - d * b[4] * cos(u); s = .2
            for j in range(4): e = j * pi / 2; p = [(x + s * cos(e), y + s * sin(e), z), (x + s * cos(e + pi / 2), y + s * sin(e + pi / 2), z), (x, y, z + s), (x, y, z - s)]; q.face(p[:3], ['e23b2e', 'e23b2e', 'ff8a5a'], [.6] * 3, .3, (x, y, z)); q.face([p[0], p[1], p[3]], ['e23b2e', 'e23b2e', '9c2030'], [.6] * 3, .1, (x, y, z))
    return q


def hedge(kind, k):
    q = Leafy(100 + kind); crown(q, [[(0, 0, .55, .85, .8), (.95, .15, .5, .7, .8), (-.9, -.1, .45, .68, .8)], [(0, 0, .75, 1.05, .8), (.9, .5, .5, .7, .8)]][kind], k, '28564a', '4f8c48', 'b5c653', kind + 9); return q


KINDS = {'Corn': (stand, 3), 'CornFlat': (flat, 2), **{'Tuft_%02d' % i: ((lambda k, i=i: tuft(i, k)), 3) for i in range(3)}, **{'Sunflower_%02d' % i: ((lambda k, i=i: sunflower(i, k)), 3) for i in range(3)},
         **{'Pumpkin_%02d' % i: ((lambda k, i=i: pumpkin(i, k)), 3) for i in range(3)}, **{'Apple_%02d' % i: ((lambda k, i=i: tree(i, k)), 3) for i in range(2)}, 'Poplar_00': ((lambda k: tree(2, k)), 3), 'Oak_00': ((lambda k: tree(3, k)), 3), **{'Hedge_%02d' % i: ((lambda k, i=i: hedge(i, k)), 3) for i in range(2)}}


def make(mat):
    """Every plant and distance version by name, for example Corn_LOD0."""
    out = {}; count = {}
    for n, (f, levels) in KINDS.items():
        for k in range(levels): q = f(k); out['%s_LOD%d' % (n, k)] = q.save('%s_LOD%d' % (n, k), mat); count.setdefault(n, []).append(q.tris())
    print('Plants, triangles near to far:', count); return out
