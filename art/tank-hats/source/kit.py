"""Small mesh kit for the tank hats. Metres, Z up, front is -Y. A hat's origin is where it touches the rim of the tank, in the middle of its opening.

Angles go round Z: 0 is +X, the side of the hat that hangs outwards on the healthy tank, and -90 is the front.
"""
import os
import sys
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau

import bpy
import numpy as np
from mathutils import Matrix, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
ART = os.path.dirname(HOME)
sys.dont_write_bytecode = True
exec(open(HERE + '/regions.py', encoding='utf8').read())
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
LEVEL = 0                       # 0 full, 1 lighter, 2 lightest


def at(*choices):
    """The number for the version being built: at(64, 32, 16)."""
    return choices[min(LEVEL, len(choices) - 1)]


def smooth(a, b, x):
    t = max(0., min(1., (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def frame(w):
    w = V(w).normalized()
    u = (X if abs(w.x) < .9 else Y)
    v = w.cross(u).normalized()
    return v.cross(w), v, w


def paint_at(region, u, v, inset=2.5):
    x, y, w, h = R[region]
    return (x + inset + u * (w - 2 * inset)) / 2048, 1 - (y + inset + (1 - v) * (h - 2 * inset)) / 2048


class Mesh:
    def __init__(s):
        s.v, s.f, s.uv, s.smooth = [], [], [], []

    def face(s, ids, uv, region, smooth_=True):
        keep = [i for i in range(len(ids)) if (s.v[ids[i]] - s.v[ids[i - 1]]).length > 1e-4]
        if len(keep) < 3:
            return
        s.f.append([ids[i] for i in keep]); s.uv.append([paint_at(region, *uv[i]) for i in keep]); s.smooth.append(smooth_)

    def grid(s, rows, region, rep=1, closed=True, vs=None, us=(0, 1), smooth_=True, flip=False):
        """Rows of points become a surface. Seen from outside, points run left to right and rows run upwards. rep: how often the paint repeats round it."""
        n, b = len(rows[0]), len(s.v)
        s.v += [V(p) for r in rows for p in r]
        length = [0]
        for a, c in zip(rows, rows[1:]):
            length.append(length[-1] + sum((V(p) - V(q)).length for p, q in zip(a, c)) / n + 1e-9)
        t = vs or [l / length[-1] for l in length]
        m = n if closed else n - 1; per = m / rep
        for j in range(len(rows) - 1):
            for i in range(m):
                q = (i + 1) % n; u0 = (i % per) / per; u1 = u0 + 1 / per; u0, u1 = (us[0] + (us[1] - us[0]) * k for k in (u0, u1))
                ids = [b + j * n + i, b + j * n + q, b + (j + 1) * n + q, b + (j + 1) * n + i]; uv = [(u0, t[j]), (u1, t[j]), (u1, t[j + 1]), (u0, t[j + 1])]
                s.face(ids[::-1] if flip else ids, uv[::-1] if flip else uv, region, smooth_)

    def turn(s, fn, params, n, region, rep=1, vs=None, phase=0, **kw):
        """fn(angle, parameter) -> point, all the way round. Parameters run up the outside, or outwards along the underside."""
        s.grid([[fn(phase + tau * i / n, t) for i in range(n)] for t in params], region, rep, True, vs, **kw)

    def lathe(s, profile, n, region, rep=1, M=None, vs=None, **kw):
        M = M or Matrix()
        s.turn(lambda a, k: M @ V((profile[k][0] * cos(a), profile[k][0] * sin(a), profile[k][1])), range(len(profile)), n, region, rep, vs, **kw)

    def ball(s, c, r, region, n=12, k=7, M=None):
        r = r if hasattr(r, '__len__') else (r,) * 3; M = M or Matrix(); c = V(c)
        s.turn(lambda a, t: c + M @ V((r[0] * cos(a) * cos(t), r[1] * sin(a) * cos(t), r[2] * sin(t))), [-pi / 2 + pi * j / k for j in range(k + 1)], n, region)

    def tube(s, pts, rad, region, n=8, rep=1, cap=True, ribs=0, up=None):
        """A pipe along points. ribs: how deep the grooves are, one per repeat."""
        pts = [V(p) for p in pts]; rad = rad if hasattr(rad, '__len__') else [rad] * len(pts); rows = []; u = None
        for i, p in enumerate(pts):
            w = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            if u is None: u, v, w = frame(w) if up is None else (V(up).cross(w).cross(w).normalized() * -1, V(up).cross(w).normalized() * -1, w); v = w.cross(u)
            else: v = w.cross(u).normalized(); u = v.cross(w)
            row = []
            for k in range(n):
                a = tau * k / n; r = rad[i] * (1 - ribs * (.5 + .5 * cos(a * rep)) if ribs else 1); row.append(p + u * r * cos(a) + v * r * sin(a))
            rows.append(row)
        if cap: rows = [[pts[0]] * n] + rows + [[pts[-1]] * n]
        s.grid(rows, region, rep)

    def slab(s, outline, thick, M, front, back=None, side='cream', edge=None):
        """A flat plate. outline: points in the plate's own x and y, anticlockwise. It faces the plate's +z. front and back are painted across its box."""
        xs, ys = [p[0] for p in outline], [p[1] for p in outline]; w, h = max(xs) - min(xs), max(ys) - min(ys)
        uv = [((x - min(xs)) / w, (y - min(ys)) / h) for x, y in outline]; b = len(s.v); n = len(outline)
        for z in (-thick / 2, thick / 2): s.v += [M @ V((x, y, z)) for x, y in outline]
        s.face(list(range(b + n, b + 2 * n)), uv, front, False)
        s.face(list(range(b, b + n))[::-1], [(1 - a, c) for a, c in uv][::-1], back or front, False)
        for i in range(n):
            q = (i + 1) % n; s.face([b + i, b + q, b + n + q, b + n + i], [(0, 0), (1, 0), (1, 1), (0, 1)], side, False)

    def patch(s, fn, region, nu, nv, us=(0, 1), vs=(0, 1)):
        """A sticker. fn(u, v) -> point for u, v from 0 to 1."""
        s.grid([[fn(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)], region, 1, False, [vs[0] + (vs[1] - vs[0]) * j / nv for j in range(nv + 1)], us)

    def add(s, o, M=None):
        """Another Mesh, moved by a matrix."""
        b = len(s.v); s.v += [M @ p if M else p for p in o.v]; s.f += [[i + b for i in f] for f in o.f]; s.uv += o.uv; s.smooth += o.smooth

    def build(s, name, sharp=48):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); uv = me.uv_layers.new(name='UVMap')
        uv.data.foreach_set('uv', [c for f in s.uv for p in f for c in p]); me.polygons.foreach_set('use_smooth', s.smooth)
        import bmesh
        b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=2e-4); bmesh.ops.triangulate(b, faces=b.faces, quad_method='SHORT_EDGE'); b.to_mesh(me); b.free()
        me.set_sharp_from_angle(angle=radians(sharp)); me.materials.append(material()); me.update()
        return me


def bow(pts, k=6):
    """A soft curve through points."""
    out = []; pts = [V(p) for p in pts]
    for i in range(len(pts) - 1):
        a, b, c, d = (pts[max(0, min(len(pts) - 1, j))] for j in (i - 1, i, i + 1, i + 2))
        out += [.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in (q / k for q in range(k))]
    return out + [pts[-1]]


def material():
    m = bpy.data.materials.get('M_TankHats')
    if m: return m
    m = bpy.data.materials.new('M_TankHats'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']
    i = bpy.data.images.load(HERE + '/maps/Tank_Hats.png', check_existing=True); i.name = 'Tank_Hats.png'
    if not i.packed_file: i.pack()
    n = t.nodes.new('ShaderNodeTexImage'); n.image = i; n.location = (-400, 200); t.links.new(n.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .42
    return m


def tris(me): me.calc_loop_triangles(); return len(me.loop_triangles)
