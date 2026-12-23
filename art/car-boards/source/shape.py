"""A fold-out board in five hinged panels: middle, two wings, nose and tail.

The board is described by its plan (what you see from above) and one height curve. Every panel is a closed piece of its
own, so nothing looks hollow while it unfolds. Metres, Z up, the nose points to -Y. The deck is at height 0 under the
wheels, because that is where the car stands."""
from common import kit
from kit import *

DECK = -.012                                            # a hair under the tyres, so they never flicker through the paint


class Board:
    """w: half the width under the car. hinge: half the width of the middle panel. front, back: where nose and tail fold.
    nose, tail: their length. nose_w, tail_w: half width along them, for 0 to 1. nose_end, tail_end: how much of the
    length is left at each place across (-1 to 1), for swallowtails, bones and bites. bands: where stripes along the rail change colour, 1 is the rail."""
    def __init__(s, w, hinge, front, back, nose, tail, nose_w, tail_w, nose_end=None, tail_end=None, thick=.3, rise=.75, kick=.3, split=0., cols=None, grid=(), bands=()):
        s.grid = grid; s.bands = bands; s.skin = None; s.cols, s.split, s.w, s.hinge, s.front, s.back, s.nose, s.tail, s.thick, s.rise, s.kick = cols or {}, split, w, hinge, front, back, nose, tail, thick, rise, kick
        s.wide = {'nose': nose_w, 'tail': tail_w}
        s.end = {'nose': nose_end or (lambda u: 1.), 'tail': tail_end or (lambda u: 1.)}

    def panel(s, x, y):
        if y < s.front: return 'nose'
        if y > s.back: return 'tail'
        return 'middle' if abs(x) <= s.hinge else 'wing.L' if x > 0 else 'wing.R'

    def plan(s, part, u, v):
        """Across (-1 to 1) and along (0 at the hinge, 1 at the tip) to x and y."""
        if part == 'nose': return u * s.w * s.wide[part](v), s.front - v * s.nose * s.end[part](u)
        if part == 'tail': return u * s.w * s.wide[part](v), s.back + v * s.tail * s.end[part](u)
        return u * s.w, s.front + v * (s.back - s.front)

    def height(s, y):
        """The rocker: flat under the car, up at both ends."""
        if y < s.front: return DECK + s.rise * ((s.front - y) / s.nose) ** 2.1
        if y > s.back: return DECK + s.kick * ((y - s.back) / s.tail) ** 2.1
        return DECK

    def near_edge(s, x, y):
        """0 in the middle, 1 at the rail."""
        if s.front <= y <= s.back: return abs(x) / s.w
        part = 'nose' if y < s.front else 'tail'
        d = (s.front - y) / s.nose if part == 'nose' else (y - s.back) / s.tail
        lo, u = 0., 0.
        for _ in range(12):                             # the end curve depends on u and the width on v, so close in on both
            v = min(1., d / s.end[part](u)); u = max(-1., min(1., x / max(.02, s.w * s.wide[part](v))))
        return s.round(u, v)

    def deck(s, x, y, up=True):
        """The height of the finished mesh, which cuts the curves a little short. Paint lies on this."""
        h = s.skin.ray_cast(V((x, y, 9 if up else -9)), V((0, 0, -1 if up else 1)))[0]
        return h.z if h else s.top(x, y) if up else s.bottom(x, y)

    @staticmethod
    def round(u, v=0.): return min(1., (abs(u) ** 9 + max(0., v) ** 14) ** (1 / 9))

    def top(s, x, y, q=None): q = s.near_edge(x, y) if q is None else q; return s.height(y) - s.thick * .42 * (1 - sqrt(max(0., 1 - q ** 9)))
    def bottom(s, x, y, q=None): q = s.near_edge(x, y) if q is None else q; return s.height(y) - s.thick + s.thick * .58 * (1 - sqrt(max(0., 1 - q ** 4)))


RIM = (.55, .8, .9, .955, .985, 1.)
def across(level, split=0.):
    r = {0: RIM, 1: (.6, .9, .97, 1.), 2: (.9, 1.)}[level]
    return [-x for x in r[::-1]] + ([0.] if level else [-.28, split, .28]) + list(r)


def fan(b, B, paint, part, level):
    """Nose or tail in rings around the middle of the hinge, so the painted rail is one clean band."""
    side, top = ((7, 30), (4, 14), (2, 8))[level]; c = B.split
    way = [(1, i / side) for i in range(side)] + [(c + (1 - c) * (1 - i / (top // 2)), 1) for i in range(top // 2)] + [(c - (1 + c) * i / (top // 2), 1) for i in range(top // 2)] + [(-1, 1 - i / side) for i in range(side + 1)]
    edge = []
    for u, v in way:                                    # out to the rounded rim
        lo, hi = 0., 1.
        for _ in range(24): m = (lo + hi) / 2; lo, hi = (m, hi) if B.round(c + (u - c) * m, v * m) < .9999 else (lo, m)
        edge.append((c + (u - c) * hi, v * hi))
    k = len(edge); b.bone = part; b.m = PAINT; gap = .008 * (1 if part == 'tail' else -1); rims = []; flip = part == 'nose'
    tops = sorted({*((.14, .28, .41, .53, .64, .74, .83, .9, .945, .975, .99, 1.), (.4, .7, .9, .945, 1.), (.7, .945, 1.))[level], *B.bands}); lows = ((.4, .7, .9, .945, 1.), (.6, .945, 1.), (.945, 1.))[level]
    for face_, deep, rings in (('top', B.top, tops), ('bottom', B.bottom, lows)):
        P = []
        for u, v, q in [(c, 0., 0.)] + [(c + (u - c) * q, v * q, q) for q in rings for u, v in edge]: x, y = B.plan(part, u, v); P.append(V((x, y + (gap if v == 0 else 0), deep(x, y, q))))
        F, C = [], []
        for j in range(len(rings)):
            for i in range(k - 1):
                a, d = 1 + j * k + i, 1 + (j - 1) * k + i; f = [0, a, a + 1] if not j else [d, a, a + 1, d + 1]; m = sum((P[q] for q in f), V()) / len(f)
                F.append(f[::-1] if flip != (face_ == 'bottom') else f); C.append(paint(part, face_, m.x, m.y, rings[j] if j else 0))
        k0 = len(b.lit); b.add(P, F, C, True, None, .004)
        for i in range(k0, len(b.lit)): b.lit[i] = True    # no painted shadows here: the long thin faces would smear them
        rims.append([P[1 + j * k] for j in range(len(rings) - 1, -1, -1)] + [P[0]] + [P[1 + j * k + k - 1] for j in range(len(rings))])
    f = list(range(len(rims[0]) + len(rims[1]))); b.add(rims[0] + rims[1][::-1], [f if flip else f[::-1]], paint(part, 'core', 0, 0, 0), False, None, .004)      # the hinge side


def panels(b, B, paint, level=0):
    """The five closed pieces. paint(part, side, x, y, edge) gives the colour, side is 'top' or 'bottom'."""
    n = (20, 9, 5)[level]
    jobs = []
    for part in ('nose', 'tail'): fan(b, B, paint, part, level) if part not in B.grid else jobs.append((part, part, sorted({*across(level, B.split), *(B.cols.get(part, ()) if level < 2 else ())}), [1 - (1 - i / n) ** (1.9 if not level else 1.5) for i in range(n + 1)]))
    h = B.hinge / B.w; m = (8, 4, 2)[level]; along = [i / m for i in range(m + 1)]
    rim = sorted({q for q in {0: RIM, 1: (.6, .9, .97, 1.), 2: (.9, 1.)}[level] if q > h + .05} | set(B.bands))
    jobs += [('middle', 'middle', [-h, -h / 2, B.split, h / 2, h], along), ('wing.L', 'middle', [h] + rim, along), ('wing.R', 'middle', [-q for q in rim[::-1]] + [-h], along)]
    for bone, part, U, W in jobs:
        gap = .008                                      # a thin dark line between the panels
        T, D, uv = [], [], []
        for v in W:
            for u in U:
                x, y = B.plan(part, u, v); q = B.round(u, v if part != 'middle' else 0.)
                if part == 'middle':
                    y += gap * (1 if v == 0 else -1 if v == 1 else 0)
                    if abs(u) == h: x -= copysign(gap, x) * (1 if bone == 'middle' else -1)
                T.append(V((x, y, B.top(x, y, q)))); D.append(V((x, y, B.bottom(x, y, q)))); uv.append(q)
        k, r = len(U), len(W); N = len(T); F, C = [], []; flip = part == 'nose'
        def face(f, c): F.append(f[::-1] if flip else f); C.append(c)
        for j in range(r - 1):
            for i in range(k - 1):
                f = [j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i]; c = sum((T[a] for a in f), V()) / 4; e = sum(uv[a] for a in f) / 4
                face(f, paint(part if part != 'middle' else bone, 'top', c.x, c.y, e)); face([N + a for a in f[::-1]], paint(part if part != 'middle' else bone, 'bottom', c.x, c.y, e))
        core = paint(bone, 'core', 0, 0, 0); smooth = len(F)
        for i in range(k - 1):                          # closing the joints. Rails and tips are closed already
            face([i + 1, i, N + i, N + i + 1], core)
            if part == 'middle': a = (r - 1) * k + i; face([a, a + 1, N + a + 1, N + a], core)
        for j in range(r - 1):
            a, d = j * k, (j + 1) * k
            if abs(U[0]) < 1: face([a, d, N + d, N + a], core)
            if abs(U[-1]) < 1: a, d = a + k - 1, d + k - 1; face([d, a, N + a, N + d], core)
        b.bone = bone; b.m = PAINT; n0 = len(b.sm); b.add(T + D, F, C, True, None, .006)
        for i in range(n0 + smooth, len(b.sm)): b.sm[i] = False                                                 # sharp at the joints
    B.skin = BVHTree.FromPolygons(b.v, b.f)


def decal(b, B, outline, col, lift=.008, side='top', step=.15, edge=None):
    """Flat paint laid over the board: an outline in x and y, cut at the hinges and bent with the deck."""
    g = bmesh.new(); vs = [g.verts.new((x, y, 0)) for x, y in outline]; g.faces.new(vs); g.normal_update()
    if g.faces[:][0].normal.z < 0: bmesh.ops.reverse_faces(g, faces=g.faces[:])
    bmesh.ops.triangulate(g, faces=g.faces[:])
    xs = [p[0] for p in outline]; ys = [p[1] for p in outline]
    cuts = [((h, 0, 0), (1, 0, 0)) for h in (-B.hinge, B.hinge)] + [((0, y, 0), (0, 1, 0)) for y in (B.front, B.back)]
    y = floor(min(ys) / step) * step
    while y < max(ys):
        if y < B.front or y > B.back: cuts.append(((0, y, 0), (0, 1, 0)))
        y += step
    for u in (.82, .91): cuts += [((s * u * B.w, 0, 0), (1, 0, 0)) for s in (-1, 1)]
    for co, no in cuts: bmesh.ops.bisect_plane(g, geom=g.verts[:] + g.edges[:] + g.faces[:], dist=1e-5, plane_co=co, plane_no=no)
    parts = {}
    for f in g.faces: c = f.calc_center_median(); parts.setdefault(B.panel(c.x, c.y), []).append([v.co.copy() for v in f.verts])
    g.free(); up = side == 'top'
    for bone, fs in parts.items():
        P, F, key = [], [], {}
        for f in fs:
            q = []
            for p in f:
                k = (round(p.x, 4), round(p.y, 4))
                if k not in key: key[k] = len(P); P.append(V((p.x, p.y, B.deck(p.x, p.y, up) + (lift if up else -lift))))
                q.append(key[k])
            F.append(q if up else q[::-1])
        k0 = len(b.lit); b.bone = bone; b.add(P, F, col, True, None, .004)
        if bone in ('nose', 'tail'):
            for i in range(k0, len(b.lit)): b.lit[i] = True    # like the nose and tail under it


def words(b, B, text, y, size, col, view='behind', edge=None, fit=None, depth=.03, line=.92, x=0.):
    """Letters painted thick on the deck. behind: read by whoever follows the board. front: by whoever is in its way. under: on the bottom, along the board."""
    def place(p, q, z):
        a, c = {'behind': (x - p, y - q), 'front': (x + p, y + q), 'under': (x + q, y + p)}[view]
        return V((a, c, B.bottom(a, c) - z - depth / 2)) if view == 'under' else V((a, c, B.top(a, c) + z + depth / 2))
    if b.level > 1: return
    b.bone = lambda p: {B.panel(p.x, p.y): 1.}
    old = b.d; b.d = -1; b.letters(text, size, col, place, depth, res=2 - b.level, cuts=[i * .25 for i in range(-9, 10)], fit=fit, line=line, edge=edge); b.d = old


def disc(x, y, r, n=28, ry=None): return [(x + r * cos(tau * i / n), y + (ry or r) * sin(tau * i / n)) for i in range(n)]
def strip(points, half):
    """A band along a line. half: one half width or one per point."""
    h = half if isinstance(half, (list, tuple)) else [half] * len(points); L, R = [], []
    for i, p in enumerate(points):
        a, c = V((*points[max(0, i - 1)], 0)), V((*points[min(len(points) - 1, i + 1)], 0)); d = (c - a).normalized(); n = V((-d.y, d.x, 0))
        L.append((p[0] + n.x * h[i], p[1] + n.y * h[i])); R.append((p[0] - n.x * h[i], p[1] - n.y * h[i]))
    return L + R[::-1]


def fin(b, B, x, y, size, col, cant=0., tip=None):
    """A chunky fin under the tail, swept back."""
    b.bone = 'fins'; z = B.bottom(x, y) + .05; n = 6; P, F = [], []
    for i in range(n + 1):
        t = i / n; l = .6 * (1 - t) ** .75 + .13; mid = .45 * t ** 1.5; th = .13 * (1 - t) ** .6 + .035
        for a, c in ((-l, 0), (-l * .4, th), (l * .5, th * .7), (l * .8, 0), (l * .5, -th * .7), (-l * .4, -th)): P.append(V((x + c * size + cant * t * size, y + (mid + a) * size, z - t * .95 * size)))
    for i in range(n):
        for j in range(6): F.append([i * 6 + j, i * 6 + (j + 1) % 6, (i + 1) * 6 + (j + 1) % 6, (i + 1) * 6 + j])
    F.append([n * 6 + j for j in range(6)]); b.add(P, F, [col] * (n * 4) + [tip or col] * (n * 2 + 1), True, None, .01)
    g = b.f[-len(F):]; m = sum(P, V()) / len(P); out = 0
    for f in g: q = [b.v[i] for i in f]; out += (q[1] - q[0]).cross(q[2] - q[0]).dot(sum(q, V()) / len(q) - m)
    if out < 0: b.f[-len(F):] = [f[::-1] for f in g]


def hinge(b, B, x, y, along, col='e0a02c', dark='7a4a1c', half=.13):
    """A brass hinge across a joint: two leaves with fat screws and a barrel."""
    z = B.top(x, y); q = 0 if along == 'y' else 90; M = Matrix.Translation((x, y, z)) @ rot('Z', q); b.d = 1
    for s in (-1, 1):
        a = M @ V((s * .1, 0, 0)); b.bone = B.panel(a.x, a.y); b.box((s * .1, 0, .012), (.15, half * 2, .024), col, M, .01)
        for k in (-1, 1): p = V((s * .115, k * half * .55, .028)); b.ball(p, (.03, .03, .016), dark, 8, 5, M)
    b.lathe([(.034, -half), (.034, half)], 8, mix(col, 'ffffff', .25), M @ at(0, 0, .02) @ rot('X', 90)); b.d = 0


def chock(b, B, x, y, half, way, col, lit):
    """A rubber wedge in front of or behind a wheel. way: -1 when it stands in front."""
    b.bone = B.panel(x, y); z = DECK; l, h = .2, .13; P = [V((x + a * half, y + way * c, z + d)) for a in (-1, 1) for c, d in ((0, 0), (.055, h * .8), (.09, h), (l, h * .45), (l + .03, 0))]
    F = [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[i, i + 5, i + 6, i + 1] for i in range(4)]; C = [col, col, col, lit, lit, col]
    if way < 0: F = [f[::-1] for f in F]
    b.m = RUBBER; n = len(b.f); b.add(P, F, C, False, None, .01); b.m = PAINT
    q = [b.v[i] for i in b.f[n]]; c = (q[1] - q[0]).cross(q[2] - q[0])
    if c.x > 0: b.f[n:] = [f[::-1] for f in b.f[n:]]
