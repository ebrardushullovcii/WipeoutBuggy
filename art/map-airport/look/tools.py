"""Tools for the airport's finished look: one palette, painted shapes, and paint that lies exactly on the ground.

Builds on the chunky shapes and letters of the giant dam's pieces, so the import treats all maps alike: every colour is painted
into the points, in a layer called Dye. There are no textures and nothing is see-through."""
import json, os, sys
from math import *
from pathlib import Path
import numpy as np
ART = Path(__file__).resolve().parents[2]; sys.dont_write_bytecode = True
sys.path.insert(0, str(ART / 'map-dam/pieces')); import kit as dam
from kit import Batch, words, outlines, rgb, mix, rot, at, painted, seg, LEVEL, simple, noise3
sys.path.insert(0, str(ART / 'map-airport/source'))
import bpy
from mathutils import Matrix, Vector as V
from mathutils.geometry import delaunay_2d_cdt

MINT, DEEP, TEAL, ORANGE, YELLOW, CREAM, CORAL, PINK, NIGHT, STEEL, RUBBER = '93dcc3', '3fb39c', '1f7d86', 'ff8638', 'ffcb35', 'fff2da', 'f9605f', 'ffb4c4', '22364a', '7f97a3', '343845'
GLASS, LEATHER = ('3f9fbd', '56b8cc', '2f86ab', '7fd0d6'), ('e0503f', '2f9c90', 'f2a531', '3f6fae', 'c9568c')
# name in the file, freq, roughness, glow and bump, as the import reads them
KINDS = dict(paint=('Airport enamel', 0, .42, 0, 0), floor=('Airport tarmac paint', 0, .62, 0, 0), rubber=('Airport rubber', .55, .7, 0, .03), glass=('Airport glass', 0, .12, .1, 0), lamp=('Signal lamp', 0, .3, 2.6, 0), leaf=('Airport roof grass', 1.1, .8, .04, .03), cloud=('Trade clouds', 0, .8, .45, 0)); _mats = {}


def material(k):
    if k not in _mats: n = KINDS[k]; _mats[k] = bpy.data.materials.get(n[0]) or painted(*n)
    return _mats[k]


def mesh(name, parts):
    """One mesh from several batches: {kind of material: Batch}. Points that share a place and a normal are joined."""
    parts = {k: b for k, b in parts.items() if b.f}; me = bpy.data.meshes.new(name); v = []; f = []; c = []; s = []; m = []
    for i, (k, b) in enumerate(parts.items()):
        n = len(v); v += [tuple(p) for p in b.v]; f += [tuple(q + n for q in w) for w in b.f]; c += b.c; s += b.sm; m += [i] * len(b.f); me.materials.append(material(k))
    me.from_pydata(v, [], f); me.polygons.foreach_set('use_smooth', s); me.polygons.foreach_set('material_index', m)
    a = me.color_attributes.new(name='Dye', type='BYTE_COLOR', domain='CORNER'); q = np.ones((len(me.loops), 4), 'f'); q[:, :3] = np.clip(np.concatenate([np.array(k) for k in c]), 0, 1) ** 2.2; a.data.foreach_set('color', q.ravel()); me.color_attributes.active_color = a; me.update(); return me


# ---- Paint that lies on the ground
def cut(P, a, b, c):
    """The part of a convex shape where a x + b y >= c."""
    out = []; n = len(P)
    for i in range(n):
        p, q = P[i - 1], P[i]; d, e = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if (d < 0) != (e < 0): t = d / (d - e); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        if e >= 0: out.append(q)
    return out


def area(P): return .5 * sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P)))


class Land:
    """A ground of squares, 1 m each, and paint on top. Shapes are cut along the ground's own triangles, so they follow it exactly and a few centimetres are enough to keep the ground from showing through."""
    def __init__(s, Z, x0, y0, step=1.):
        s.Z = np.asarray(Z, float); s.x0, s.y0, s.k = x0, y0, step; gy, gx = np.gradient(s.Z, step); n = np.stack([-gx, -gy, np.ones_like(gx)], -1); s.N = n / np.linalg.norm(n, axis=-1, keepdims=True)

    def _cell(s, x, y): u, v = (x - s.x0) / s.k, (y - s.y0) / s.k; i = min(max(int(floor(u)), 0), s.Z.shape[1] - 2); j = min(max(int(floor(v)), 0), s.Z.shape[0] - 2); return i, j, u - i, v - j

    def z(s, x, y):
        i, j, a, b = s._cell(x, y); Z = s.Z; p, q, r, t = Z[j, i], Z[j, i + 1], Z[j + 1, i + 1], Z[j + 1, i]; return float(p + (q - p) * a + (r - q) * b if a >= b else p + (t - p) * b + (r - t) * a)

    def normal(s, x, y): i, j, a, b = s._cell(x, y); n = (1 - a) * ((1 - b) * s.N[j, i] + b * s.N[j + 1, i]) + a * ((1 - b) * s.N[j, i + 1] + b * s.N[j + 1, i + 1]); return n / np.linalg.norm(n)

    def pieces(s, P):
        if area(P) < 0: P = P[::-1]
        k = s.k; ys = [q[1] for q in P]
        for j in range(int(floor((min(ys) - s.y0) / k + 1e-7)), int(ceil((max(ys) - s.y0) / k - 1e-7))):
            y = s.y0 + j * k; R = cut(cut(P, 0, 1, y), 0, -1, -y - k)
            if len(R) < 3: continue
            xs = [q[0] for q in R]
            for i in range(int(floor((min(xs) - s.x0) / k + 1e-7)), int(ceil((max(xs) - s.x0) / k - 1e-7))):
                x = s.x0 + i * k; C = cut(cut(R, 1, 0, x), -1, 0, -x - k)
                if len(C) < 3: continue
                e = x - y
                for g in (1, -1):
                    T = cut(C, g, -g, g * e)
                    if len(T) > 2 and abs(area(T)) > 2e-4: yield T


class Coat:
    """A layer of paint on a Land. go turns the coordinates of a shape into those of the land."""
    def __init__(s, land, lift=.06): s.land, s.lift, s.v, s.n, s.f, s.c, s.at = land, lift, [], [], [], [], {}

    def lay(s, P, col, go=None, up=0., tone=0.):
        """P: a convex shape. col: a colour, or a function of the place on the land."""
        if go: P = [go(*p) for p in P]
        for T in s.land.pieces(P):
            ids = []
            for x, y in T:
                k = (round(x, 3), round(y, 3), round(up, 3)); i = s.at.get(k)
                if i is None: i = s.at[k] = len(s.v); s.v.append((x, y, s.land.z(x, y) + s.lift + up)); s.n.append(s.land.normal(x, y))
                if not ids or ids[-1] != i: ids.append(i)
            while len(ids) > 1 and ids[0] == ids[-1]: ids.pop()                               # two corners in one place, first and last
            if len(set(ids)) < 3 or len(set(ids)) != len(ids): continue
            s.f.append(ids); s.c.append([np.clip(rgb(col(*s.v[i][:2]) if callable(col) else col) * (1 + tone), 0, 1) for i in ids])

    def shape(s, E, col, go=None, up=0., holes=()):
        """Any outline, also one with corners that go in."""
        R = [E, *holes]; pts = [V(p) for q in R for p in q]; rings = []; n = 0
        for q in R: rings.append(list(range(n, n + len(q)))); n += len(q)
        P, _, T, *_ = delaunay_2d_cdt(pts, [], rings, 1, 1e-6); inside = lambda x, y: sum(((q[j][1] > y) != (q[j - 1][1] > y)) and x < (q[j - 1][0] - q[j][0]) * (y - q[j][1]) / (q[j - 1][1] - q[j][1]) + q[j][0] for q in R for j in range(len(q))) % 2
        for t in T:
            q = [tuple(P[i]) for i in t]; m = [sum(k[i] for k in q) / len(q) for i in (0, 1)]
            if inside(*m): s.lay(q, col, go, up)

    def ring(s, r0, r1, col, go, a0=0., a1=tau, n=48, up=0., squash=1.):
        """Part of a round band. col may be a list: one colour after the other round it."""
        for i in range(n):
            a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; q = [(r * cos(t), r * squash * sin(t)) for r, t in ((r0, a), (r1, a), (r1, b), (r0, b))]; s.lay(q if r0 > 1e-6 else q[1:], col[i * len(col) // n] if isinstance(col, list) else col, go, up)

    def text(s, word, width, height, col, go, u=0., v=0., up=0., stretch=False, tol=.02):
        """Letters in the game's font, fitted into width x height round (u, v)."""
        L = [simple(q, tol) for q in outlines(word)]; L = [q for q in L if len(q) > 2]; A = [p for q in L for p in q]; lo, hi = ([f(p[i] for p in A) for i in (0, 1)] for f in (min, max)); k = min(width / (hi[0] - lo[0]), height / (hi[1] - lo[1])); kx, ky = (width / (hi[0] - lo[0]), height / (hi[1] - lo[1])) if stretch else (k, k)
        q = [[(u + (p.x - (lo[0] + hi[0]) / 2) * kx, v + (p.y - (lo[1] + hi[1]) / 2) * ky) for p in e] for e in L]; s.shape(q[0], col, go, up, q[1:]); return kx * (hi[0] - lo[0]), ky * (hi[1] - lo[1])

    def mesh(s, name, kind='floor', origin=(0, 0, 0)):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(np.subtract(p, origin)) for p in s.v], [], s.f); me.materials.append(material(kind)); me.polygons.foreach_set('use_smooth', [True] * len(s.f))
        a = me.color_attributes.new(name='Dye', type='BYTE_COLOR', domain='CORNER'); q = np.ones((len(me.loops), 4), 'f'); q[:, :3] = np.concatenate([np.array(k) for k in s.c]) ** 2.2; a.data.foreach_set('color', q.ravel()); me.color_attributes.active_color = a; me.normals_split_custom_set_from_vertices([tuple(n) for n in s.n]); me.update(); return me


def frame(x, y, deg):
    """Metres along a direction and to its left, turned into the map's."""
    c, s = cos(radians(deg)), sin(radians(deg)); return lambda u, v: (x + u * c - v * s, y + u * s + v * c)


def oblong(l, w, r=.5, n=4, u=0., v=0.):
    """A rectangle with round corners."""
    r = min(r, l / 2, w / 2); return [(u + sx * (l / 2 - r) + r * cos(a), v + sy * (w / 2 - r) + r * sin(a)) for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))) for a in [pi / 2 * (k + i / n) for i in range(n + 1)]]


def disc(r, n=20, u=0., v=0.): return [(u + r * cos(tau * i / n), v + r * sin(tau * i / n)) for i in range(n)]


class Way:
    """Metres along a road and to its left."""
    def __init__(s, line): s.q = np.asarray(line, float)[:, :2]; d = np.gradient(s.q, axis=0); s.t = d / np.linalg.norm(d, axis=1)[:, None]; s.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.q, axis=0), axis=1))]; s.length = float(s.s[-1])

    def __call__(s, a, o): x, y, c, d = (np.interp(a, s.s, k) for k in (*s.q.T, *s.t.T)); n = hypot(c, d); return (x - o * d / n, y + o * c / n)

    def strip(s, coat, a0, a1, o0, o1, col, up=0., step=2.):
        n = max(1, ceil((a1 - a0) / step - 1e-6)); at_ = np.linspace(a0, a1, n + 1)
        for a, b in zip(at_, at_[1:]): coat.lay([s(a, o0), s(b, o0), s(b, o1), s(a, o1)], col, None, up)
