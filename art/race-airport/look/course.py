"""The race's road as something to paint on: metres along it and metres to its left. Every piece of road has the same rows of points as the
shape the game makes solid, so the wheels never sink into the paint or float over it."""
import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; RACE = HERE.parent; sys.path[:0] = [str(HERE), str(RACE / 'source'), str(RACE.parent / 'map-airport/look')]
from tools import *
import route as R
GROUND = {}


def ground():
    """Heights and colours of the ground the car drives on, from the race's own file."""
    if not GROUND:
        me = bpy.data.objects['Headlands • ground'].data; n = len(me.vertices); co = np.empty(n * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3).astype(float); nx = int(round(np.argmax(co[:, 1] > co[0, 1] + .1))); Z = co[:, 2].reshape(-1, nx)
        im = bpy.data.images.load(str(HERE / 'ground.png')); w, h = im.size
        if (h, w) != Z.shape: raise RuntimeError('the ground has changed: run look/paint.py again')
        px = np.empty(w * h * 4, 'f'); im.pixels.foreach_get(px); bpy.data.images.remove(im)
        GROUND.update(Z=Z, C=px.reshape(h, w, 4)[::-1, :, :3].astype(float), x0=co[0, 0], y0=co[0, 1], k=co[1, 0] - co[0, 0], x1=co[-1, 0], y1=co[-1, 1])
    return GROUND


def _at(A, x, y): g = ground(); u, v = (x - g['x0']) / g['k'], (y - g['y0']) / g['k']; h, w = A.shape[:2]; i = min(max(int(floor(u)), 0), w - 2); j = min(max(int(floor(v)), 0), h - 2); a, b = min(max(u - i, 0), 1), min(max(v - j, 0), 1); return (1 - b) * (A[j, i] * (1 - a) + A[j, i + 1] * a) + b * (A[j + 1, i] * (1 - a) + A[j + 1, i + 1] * a)


def ht(x, y): return float(_at(ground()['Z'], x, y))
def tint(x, y): return _at(ground()['C'], x, y)


def place(a, w=0., h=0., turn=0., foot=None):
    """A place beside the road as a matrix: its +X runs along the road, its +Y to the left. foot='ground' puts it on the ground instead of the road's height."""
    x, y, t = (float(v) for v in R.line(float(a))); x, y = x - sin(t) * w, y + cos(t) * w; z = ht(x, y) if foot == 'ground' else float(R.surface(float(a), -float(w))); return at(x, y, z + h) @ rot('Z', degrees(t) + turn)


class Strip(Land):
    """A sheet with rows of points along a way: point(s, w) gives x, y, z and the way's direction there. w runs to the left."""
    def __init__(s, point, s0, s1, w0, w1, ds=1., dw=1.):
        n = max(1, ceil((s1 - s0) / ds - 1e-6)); m = max(1, ceil((w1 - w0) / dw - 1e-6)); s.s0, s.w0, s.ds, s.dw, s.s1, s.w1 = s0, w0, (s1 - s0) / n, (w1 - w0) / m, s1, w1; s.point = point
        A, W = np.meshgrid(s0 + s.ds * np.arange(n + 1), w0 + s.dw * np.arange(m + 1)); Land.__init__(s, point(A, W)[2], 0., 0.); gy, gx = np.gradient(s.Z) if min(s.Z.shape) > 1 else (0 * s.Z, 0 * s.Z); N = np.stack([-gx / s.ds, -gy / s.dw, np.ones_like(gx)], -1); s.N = N / np.linalg.norm(N, axis=-1, keepdims=True)

    def go(s, a, w): return ((a - s.s0) / s.ds, (w - s.w0) / s.dw)
    def back(s, i, j): return (s.s0 + i * s.ds, s.w0 + j * s.dw)


class Skin(Coat):
    """Paint on a strip. All shapes are given in metres along the way and to its left."""
    def __init__(s, strip, lift=.04): Coat.__init__(s, strip, lift)

    def lay(s, P, col, go=None, up=0., tone=0.):
        q = s.land; P = [q.go(*(go(*p) if go else p)) for p in P]
        P = [(min(max(a, 0), s.land.Z.shape[1] - 1), min(max(b, 0), s.land.Z.shape[0] - 1)) for a, b in P]
        if abs(area(P)) > 1e-5: Coat.lay(s, P, (lambda i, j: col(*q.back(i, j))) if callable(col) else col, None, up, tone)

    def band(s, a0, a1, w0, w1, col, up=0., step=2.):
        """Between two lines beside the way. w0 and w1 may be functions of the metre."""
        f0, f1 = (w if callable(w) else (lambda a, w=w: w) for w in (w0, w1)); n = max(1, ceil((a1 - a0) / step - 1e-6)); q = np.linspace(a0, a1, n + 1)
        for a, b in zip(q, q[1:]): s.lay([(a, f0(a)), (b, f0(b)), (b, f1(b)), (a, f1(a))], col, None, up)

    def write(s, word, a, w, width, height, col, up=.01, back=False):
        """Letters on the road for whoever drives along, or for whoever comes towards you."""
        e = -1 if back else 1; s.text(word, width, height, col, lambda u, v: (a + e * v, w - e * u), 0, 0, up)

    def solid(s):
        """Points, normals, faces and colours in the world."""
        q = s.land; A, W = np.array([q.back(v[0], v[1]) for v in s.v]).T; x, y, z, t = q.point(A, W); lift = np.array([v[2] for v in s.v]) - np.array([q.z(v[0], v[1]) for v in s.v]); base = np.array([q.z(v[0], v[1]) for v in s.v]); N = np.array(s.n); c, i = np.cos(t), np.sin(t)
        return np.stack([x, y, base + lift], -1), np.stack([c * N[:, 0] - i * N[:, 1], i * N[:, 0] + c * N[:, 1], N[:, 2]], -1), s.f, s.c


def skin_mesh(name, coats):
    """One mesh from several layers of paint: [(coat, kind of material)]."""
    kinds = list(dict.fromkeys(k for _, k in coats)); P, N, F, C, M = [], [], [], [], []; n = 0
    for c, k in coats:
        if not c.f: continue
        p, q, f, col = c.solid(); P.append(p); N.append(q); F += [[i + n for i in g] for g in f]; C += col; M += [kinds.index(k)] * len(f); n += len(p)
    me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate(P).tolist(), [], F)
    for k in kinds: me.materials.append(material(k))
    me.polygons.foreach_set('material_index', M); me.polygons.foreach_set('use_smooth', [True] * len(F)); a = me.color_attributes.new(name='Dye', type='BYTE_COLOR', domain='CORNER'); q = np.ones((len(me.loops), 4), 'f'); q[:, :3] = np.clip(np.concatenate([np.array(k) for k in C]), 0, 1) ** 2.2; a.data.foreach_set('color', q.ravel())
    me.color_attributes.active_color = a; me.normals_split_custom_set_from_vertices(np.concatenate(N).tolist()); me.update(); return me


_S = np.arange(-70, R.L + 90, .25); _T = np.stack([*R.line(_S), R.racing(_S), np.maximum(R.width(_S), R.racing(_S) + .5)])


def fast(a):
    """x, y, direction, half the racing road and half the whole road at a metre of the route, from a table."""
    f = (a + 70.) * 4; i = min(max(int(f), 0), len(_S) - 2); t = f - i; p, q = _T[:, i], _T[:, i + 1]; return (p + (q - p) * t).tolist()


def road_point(a, w): x, y, t = R.line(a); return x - np.sin(t) * w, y + np.cos(t) * w, R.surface(a, -w), t
def kick_point(i): return lambda a, w: (*road_point(a, w)[:2], R.ramp_z(i, a, -w), R.line(a)[2])
def cut_point(i): t0 = float(R.line(R.cuts[i][0])[2]); return lambda l, w: (*R.short(i, l, -w), t0 + 0 * l)


def on_cut(a, w, more=.6):
    """Does this place on the road lie under one of the shortcuts?"""
    x, y, _ = R.line(a); t = float(R.line(a)[2]); x, y = float(x) - sin(t) * w, float(y) + cos(t) * w
    for i, (a0, _) in enumerate(R.cuts):
        x0, y0, t0 = (float(v) for v in R.line(a0)); l = (x - x0) * cos(t0) + (y - y0) * sin(t0); u = (x - x0) * sin(t0) - (y - y0) * cos(t0)
        if 0 < l < R.cutlen(i) and abs(u) < float(R.shortcut_width(i, l)) + more: return True
    return False
