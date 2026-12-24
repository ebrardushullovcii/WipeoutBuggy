"""Shared set-up for Cuckoo Klaus. Sculpting, lofting and paint come from the other bosses (../../source/kit.py).

A model is a list of pieces. A piece is one mesh that is unwrapped and painted once, and stands in one or many places, each with a bone and
the damage steps it belongs to. That's how 60 shingles share one corner of the picture."""
import sys, os, glob, time, random, math
import bpy
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); BOSS = os.path.join(os.path.dirname(ROOT), 'source'); ART = os.path.dirname(os.path.dirname(ROOT)); WORK = os.path.join(ROOT, 'work'); os.makedirs(WORK, exist_ok=True)
for p in glob.glob(os.path.join(os.path.dirname(os.path.dirname(bpy.__file__)), '..', '..', 'python', 'lib', 'python3*', 'site-packages')) + glob.glob(os.path.join(sys.prefix, 'lib', 'python3*', 'site-packages', 'bpy', '*', 'python', 'lib', 'python3*', 'site-packages')): sys.path.append(p)      # openvdb, when Blender runs as a Python module
sys.path.insert(1, BOSS)
import kit
from kit import *
degrees = math.degrees
MAPS = os.path.join(HERE, 'maps'); ROOT = os.path.dirname(HERE); D = bpy.data


def _img(cls, name):
    if name not in cls.images or cls.images[name].name not in D.images: cls.images[name] = D.images.load(next(p for p in (os.path.join(d, name + '.png') for d in (MAPS, os.path.join(BOSS, 'maps'))) if os.path.exists(p)))
    return cls.images[name]
Paint.img = classmethod(_img)


def R3(rx=0, ry=0, rz=0): return Euler((radians(rx), radians(ry), radians(rz))).to_matrix()
def T(p, R=None, s=1): return Matrix.Translation(V(p)) @ (R.to_4x4() if R is not None else Matrix()) @ Matrix.Diagonal((*((s,) * 3 if isinstance(s, (int, float)) else s), 1))
MX = Matrix.Diagonal((-1, 1, 1, 1))      # the other side
def aim(d, up=Z):
    """Turns a piece whose tip points up and whose face looks to -Y so that the tip points along d and the face along -up x."""
    z = V(d).normalized(); y = V(up); y = (y - z * z.dot(y)).normalized(); return Matrix((y.cross(z), y, z)).transposed()


class Bits(Mesh):
    """Mesh with a shade of its own for every plank."""
    def __init__(s): super().__init__(); s.shades = []
    def shade(s, k0, v): s.shades.append((k0, len(s.v), v))
    def plank(s, c, h, m, r=.04, R=None, v=None):
        k = len(s.v); s.box(c, h, m, r, R); s.shade(k, v if v is not None else 1)
    def build(s, name):
        o = Mesh.build(s, name); c = np.ones((len(s.v), 4), F)
        for a, b, v in s.shades: c[a:b, :3] = v if isinstance(v, (int, float)) else np.array(v)
        tint(o, c); return o


def tint(o, c):
    a = o.data.color_attributes.get('Tint') or o.data.color_attributes.new('Tint', 'FLOAT_COLOR', 'POINT'); c = np.asarray(c, F); c = np.c_[c, np.ones(len(c), F)] if c.shape[1] == 3 else c; a.data.foreach_set('color', c.ravel())


def coords(o): c = np.empty(len(o.data.vertices) * 3, F); o.data.vertices.foreach_get('co', c); return c.reshape(-1, 3)
def st(a, lo, hi): t = np.clip((a - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)


def extrude(m, pts, y0, y1, mt, side=None, r=0):
    """A flat outline (x, z), from y0 to y1. r rounds the front edge a little."""
    P = [V((x, 0, z)) for x, z in pts]; n = len(P)
    if sum(P[i - 1].x * P[i].z - P[i].x * P[i - 1].z for i in range(n)) < 0: P = P[::-1]
    def ring(y, d):
        k = len(m.v)
        for i in range(n):
            a, b = P[i] - P[i - 1], P[(i + 1) % n] - P[i]; q = V((a.z, 0, -a.x)).normalized() + V((b.z, 0, -b.x)).normalized(); m.v.append(P[i] - q * (d / max(.6, q.length ** 2 / 2 + .2)) + Y * y)
        return k
    a = ring(y0, r) if r else None; b = ring(y0 + r, 0); c = ring(y1, 0); s = side or mt
    for i in range(n):
        j = (i + 1) % n
        if r: m.face((a + j, a + i, b + i, b + j), s)
        m.face((b + j, b + i, c + i, c + j), s, True)
    from mathutils.geometry import tessellate_polygon
    k = a if r else b
    for t in tessellate_polygon([[V((p.x, p.z, 0)) for p in P]]):
        A, B, C = [P[i] for i in t]; t = t if (B - A).cross(C - A).y < 0 else t[::-1]; m.face([k + i for i in t], mt, True); m.face([c + i for i in t][::-1], s, True)


PIECES = []
class Piece:
    """lod: how much of it is left from 35 and from 80 m, 0 leaves it out. alone: paint it without the rest around it."""
    def __init__(s, name, ob, spots, lod=(.42, .13), texel=1, alone=False, near=1): s.name, s.ob, s.spots, s.lod, s.texel, s.alone = name, ob, spots, (near, *lod), texel, alone


def add(name, ob, bone='case', steps='012', at=None, **k):
    """bone: a name, or weights per vertex. at: list of (matrix, bone, steps) for pieces that stand in many places."""
    ob = ob.build(name) if isinstance(ob, Mesh) else ob; ob.name = ob.data.name = name
    p = Piece(name, ob, at if at is not None else [(Matrix(), bone, steps)], **k); PIECES.append(p); return p
