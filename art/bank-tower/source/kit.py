"""Mesh kit: small functions that add to one mesh at a time (start ... done). The same primitives as our other towers, on Clamantha's own paint sheet."""
import os
import sys
from math import *
import bpy
import bmesh
from mathutils import Matrix, Quaternion, Vector as V
SRC = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(SRC)
if SRC not in sys.path: sys.path.insert(0, SRC)
from sheet import NAMES, SIZE, TILES

X, Y, Z, O = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), V((0, 0, 0))
F = -Y                                          # the front
GLOW = {'xp', 'xplight', 'glow', 'neonr', 'neont', 'easy', 'windows', 'atm', 'takeover', 'serving'}
MATERIALS = ('M_Clam_Paint', 'M_Clam_Glow', 'M_Clam_Glass', 'M_Clam_Pearl')


class G:                                        # the mesh that is being made
    vs, fs, uvs, smooth, slot = [], [], [], [], []


def start(): G.vs, G.fs, G.uvs, G.smooth, G.slot = [], [], [], [], []


def materials():
    images = []
    for kind in ('Paint', 'ORM'):
        i = bpy.data.images.load(os.path.join(SRC, 'Clamantha_%s.png' % kind)); i.pack(); images.append(i)
    images[1].colorspace_settings.name = 'Non-Color'
    out = []
    for name in MATERIALS:
        m = bpy.data.materials.new(name); m.use_nodes = True
        n, link = m.node_tree.nodes, m.node_tree.links.new
        b = n['Principled BSDF']
        t = n.new('ShaderNodeTexImage'); t.image = images[0]; t.location = (-810, 260); color = t; link(t.outputs[0], b.inputs[0])
        if name.endswith(('Paint', 'Pearl')):
            t = n.new('ShaderNodeTexImage'); t.image = images[1]; t.location = (-810, -140)
            s = n.new('ShaderNodeSeparateColor'); s.location = (-400, -120); link(t.outputs[0], s.inputs[0])
            link(s.outputs[1], b.inputs['Roughness']); link(s.outputs[2], b.inputs['Metallic'])
            if name.endswith('Pearl'): link(color.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .16
        elif name.endswith('Glow'):
            b.inputs['Roughness'].default_value = .35; link(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .55
        else:
            b.inputs['Roughness'].default_value = .08; b.inputs['Alpha'].default_value = .30; m.surface_render_method = 'BLENDED'
        out.append(m)
    return out


# ───────── faces ─────────
def face(ids, tile, uv=None, smooth=True):
    """tile is a name on the sheet. 'glass:cream' takes the see-through material. uv runs from 0 to 1 inside the tile"""
    slot = 0
    if tile.startswith('glass:'): tile = tile[6:]; slot = 2
    elif tile in GLOW: slot = 1
    elif tile == 'pearl': slot = 3                 # mother-of-pearl shines a little by itself, or it goes gray inside the shell
    if uv is None: uv = [(.5 + .46 * cos(tau * i / len(ids)), .5 + .46 * sin(tau * i / len(ids))) for i in range(len(ids))]
    x, y, w, h = TILES[tile]; e = .010
    G.fs.append(ids); G.smooth.append(smooth); G.slot.append(slot)
    G.uvs.extend([((x + w * (e + (1 - 2 * e) * u)) / SIZE, 1 - (y + h - h * (e + (1 - 2 * e) * v)) / SIZE) for u, v in uv])


def outward(me):
    'closed pieces that were made inside out get turned'
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); seen = set(); flip = []
    for f in bm.faces:
        if f in seen: continue
        part = [f]; seen.add(f); closed = True
        for g in part:
            for e in g.edges:
                if len(e.link_faces) != 2: closed = False
                for q in e.link_faces:
                    if q not in seen: seen.add(q); part.append(q)
        if closed and sum(g.calc_center_median().dot(g.normal) * g.calc_area() for g in part) < 0: flip += part
    if flip: bmesh.ops.reverse_faces(bm, faces=flip)
    bm.to_mesh(me); bm.free()


def finish(name, mats, angle=62):
    me = bpy.data.meshes.new(name); me.from_pydata(G.vs, [], G.fs)
    used = sorted(set(G.slot))
    for k in used: me.materials.append(mats[k])
    me.polygons.foreach_set('use_smooth', G.smooth); me.polygons.foreach_set('material_index', [used.index(k) for k in G.slot])
    uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', [c for p in G.uvs for c in p])
    me.validate(); me.update(); outward(me); me.set_sharp_from_angle(angle=radians(angle)); return me


# ───────── frames ─────────
def polar(a): return X * cos(a) + Y * sin(a)


def frame(d):
    w = V(d).normalized(); u = Y if abs(w.x) > .93 else X; v = w.cross(u).normalized(); return v.cross(w), v, w


def turn(degrees_, axis): return Matrix.Rotation(radians(degrees_), 4, axis)
def move(p): return Matrix.Translation(V(p))
def scale(x, y=None, z=None): return Matrix.Diagonal((x, x if y is None else y, x if z is None else z, 1))


def moved(first, M):
    'transform everything made since vertex number first'
    for i in range(first, len(G.vs)): G.vs[i] = M @ V(G.vs[i])


def here(): return len(G.vs)


# ───────── shapes ─────────
def fold(x):
    x %= 2; return x if x <= 1 else 2 - x


def join(rows, tile, smooth=True, cap=True, closed=False, colors=None, wrap=True, rep=1):
    'skin over rows of points with the same length'
    base, k, n = len(G.vs), len(rows), len(rows[0]); G.vs.extend(sum([list(r) for r in rows], []))
    for j in range(k if closed else k - 1):
        for i in range(n if wrap else n - 1):
            a = base + j * n; b = base + ((j + 1) % k) * n; q = (i + 1) % n; e = 1e-6
            u0, u1 = (fold(i / n * rep + e), fold((i + 1) / n * rep - e)) if rep > 1 else (i / n, (i + 1) / n)
            face([a + i, a + q, b + q, b + i], colors(i, j) if colors else tile, [(u0, j / k), (u1, j / k), (u1, (j + 1) / k), (u0, (j + 1) / k)], smooth)
    if cap and not closed:
        face(list(range(base, base + n))[::-1], colors(0, 0) if colors else tile, smooth=False); face(list(range(base + (k - 1) * n, base + k * n)), colors(0, k - 2) if colors else tile, smooth=False)


def lathe(p, d, profile, tile, n=24, cap=True, colors=None, phase=0, rep=1):
    'profile: (distance along d, radius)'
    u, v, w = frame(d); p = V(p); ring_ = [u * cos(tau * i / n + phase) + v * sin(tau * i / n + phase) for i in range(n)]
    join([[p + w * h + r * e for e in ring_] for h, r in profile], tile, n > 7, cap, False, colors, True, rep)


def rod(a, b, r, tile, n=12, bevel=0, r2=None):
    a, b = V(a), V(b); l = (b - a).length; q = r if r2 is None else r2
    lathe(a, b - a, [(0, r), (l, q)] if not bevel else [(0, r - bevel), (bevel, r), (l - bevel, q), (l, q - bevel)], tile, n)


def bolt(p, d, r=.08, tile='steel'): p = V(p); d = V(d).normalized(); rod(p - d * .014, p + d * r * .73, r, tile, 6)


def pins(p, d, R, count, r, tile='steel'):
    u, v, w = frame(d)
    for i in range(count): t = tau * (i + .5) / count; bolt(V(p) + R * (u * cos(t) + v * sin(t)), w, r, tile)


def pipe(pts, r, tile, n=10, closed=False, colors=None, rep=1):
    pts = [V(p) for p in pts]; rows = []
    for i, p in enumerate(pts):
        if closed or 0 < i < len(pts) - 1: w = (pts[(i + 1) % len(pts)] - pts[i - 1]).normalized()
        else: w = (pts[1] - pts[0] if not i else pts[-1] - pts[-2]).normalized()
        if not i: u, v, w = frame(w)
        else: v = w.cross(u).normalized(); u = v.cross(w)
        q = r[i] if isinstance(r, (list, tuple)) else r
        rows.append([p + q * (u * cos(tau * j / n) + v * sin(tau * j / n)) for j in range(n)])
    join(rows, tile, True, not closed, closed, colors, True, rep)


def ring(p, d, R, r, tile, n=24, k=8): lathe(p, d, [(r * sin(tau * i / k), R + r * cos(tau * i / k)) for i in range(k + 1)], tile, n, False)


def smooth_line(pts, k=4):
    'a soft curve through the points'
    pts = [V(p) for p in pts]; out = []
    for i in range(len(pts) - 1):
        a, b, c, d = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        out += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in [j / k for j in range(k)]]
    return out + [pts[-1]]


def slab(p, u, v, w, poly, h, tile, bevel=0, smooth=False, side=None, face_uv=None):
    'a flat shape in the plane u, v with thickness h along w'
    p = V(p); pts = [V((a, b)) for a, b in poly]; rows = []
    for z, e in ([(-h / 2, bevel), (-h / 2 + bevel, 0), (h / 2 - bevel, 0), (h / 2, bevel)] if bevel else [(-h / 2, 0), (h / 2, 0)]):
        row = []
        for i, a in enumerate(pts):
            t = (a - pts[i - 1]).normalized(); r = (pts[(i + 1) % len(pts)] - a).normalized(); q = t + r
            x, y = a + e * V((-q.y, q.x)) / max(.25, 1 + t.dot(r)); row.append(p + u * x + v * y + w * z)
        rows.append(row)
    if not side: return join(rows, tile, smooth)
    join(rows, side, smooth, False); b = len(G.vs) - len(rows) * len(pts); n = len(pts)
    x0, x1 = min(q.x for q in pts), max(q.x for q in pts); y0, y1 = min(q.y for q in pts), max(q.y for q in pts)
    uv = [((q.x - x0) / (x1 - x0), (q.y - y0) / (y1 - y0)) for q in pts]
    face(list(range(b + (len(rows) - 1) * n, b + len(rows) * n)), tile, uv, False)
    face(list(range(b, b + n))[::-1], tile, [(1 - a, c) for a, c in uv][::-1], False)


def rect(a, b, r, k=2):
    a /= 2; b /= 2
    if not r: return [(-a, -b), (a, -b), (a, b), (-a, b)]
    return [(i * (a - r) + r * cos(t), j * (b - r) + r * sin(t)) for i, j, t0 in [(1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi), (1, -1, pi * 1.5)] for t in [t0 + pi / 2 * q / k for q in range(k + 1)]]


def box(p, size, tile, bevel=0, axes=(X, Y, Z), radius=0):
    a, c, h = size
    if radius or not bevel: poly = rect(a, c, radius)
    else: poly = [(-a / 2 + bevel, -c / 2), (a / 2 - bevel, -c / 2), (a / 2, -c / 2 + bevel), (a / 2, c / 2 - bevel), (a / 2 - bevel, c / 2), (-a / 2 + bevel, c / 2), (-a / 2, c / 2 - bevel), (-a / 2, -c / 2 + bevel)]
    slab(p, *axes, poly, h, tile, bevel, radius > 0)


def beam(a, b, size, tile, bevel=0): a, b = V(a), V(b); box((a + b) * .5, (*size, (a - b).length), tile, bevel, frame(b - a))


def sticker(p, d, w, h, tile, disc=False, lean=0):
    'a flat picture that faces d'
    u, v, d = frame(d); p = V(p)
    if abs(d.z) < .94: u = Z.cross(d).normalized(); v = d.cross(u)
    if lean: u, v = u * cos(lean) + v * sin(lean), v * cos(lean) - u * sin(lean)
    poly = [(.5 * cos(tau * i / 28), .5 * sin(tau * i / 28)) for i in range(28)] if disc else rect(1, 1, .06, 2)
    i = len(G.vs); G.vs.extend([p + u * w * x + v * h * y for x, y in poly]); face(list(range(i, len(G.vs))), tile, [(x + .5, y + .5) for x, y in poly], False)


def sign(p, d, w, h, tile, thick=.12, back='navy', lean=0):
    'a board with a picture on the front'
    u, v, d = frame(d); u = Z.cross(d).normalized(); v = d.cross(u); p = V(p)
    if lean: u, v = u * cos(lean) + v * sin(lean), v * cos(lean) - u * sin(lean)
    slab(p, u, v, d, rect(w, h, .08 * min(w, h), 2), thick, back, thick * .2); sticker(p + d * (thick / 2 + .012), d, w * .97, h * .96, tile, lean=lean)


def ball(p, r, tile, n=12, k=7, axes=(X, Y, Z), colors=None):
    u, v, w = axes; a, b, h = r if isinstance(r, tuple) else (r, r, r)
    join([[V(p) + h * w * sin(t) + (a * u * cos(i * tau / n) + b * v * sin(i * tau / n)) * cos(t) for i in range(n)] for t in [pi * (j / k - .5) * .996 for j in range(k + 1)]], tile, colors=colors)


def grid(f, nu, nv, tile, uv=lambda u, v: (u, v), smooth=True, flip=False):
    'a surface f(u, v), u and v from 0 to 1. Faces look along dU x dV'
    b = len(G.vs); G.vs.extend([V(f(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)])
    for j in range(nv):
        for i in range(nu):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; q = q[::-1] if flip else q
            face([b + c * (nu + 1) + a for a, c in q], tile, [uv(a / nu, c / nv) for a, c in q], smooth)


def ribbon(path, width, tile, across=X, thick=.03, uv=None, back=None):
    'a strip of paper or cloth along a line, with two sides'
    pts = [V(p) for p in path]; n = len(pts); length = [0]
    for a, b in zip(pts, pts[1:]): length.append(length[-1] + (b - a).length)
    side = [];
    for i in range(n):
        t = (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]).normalized(); side.append(V(across).cross(t).normalized())
    uv = uv or (lambda u, s: (u, 1 - s)); w = [V(across) * (width[i] if isinstance(width, (list, tuple)) else width) / 2 for i in range(n)]
    for sgn, tl in ((1, tile), (-1, back or tile)):
        b = len(G.vs); G.vs.extend([p + d * sgn * thick / 2 + q * s for p, d, q in zip(pts, side, w) for s in (-1, 1)])
        for i in range(n - 1):
            q = [b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2]; t0, t1 = length[i] / length[-1], length[i + 1] / length[-1]; u = [uv(0, t0), uv(1, t0), uv(1, t1), uv(0, t1)]
            if sgn < 0: q, u = q[::-1], u[::-1]
            face(q, tl, u, True)


def star(p, r, tile='xp', axes=(X, Y, Z), fat=.24, flat=False):
    'the game\'s XP drop: a puffy star that faces -Y. 60 triangles, or 38 with a flat back for stars that lie on something'
    u, v, w = axes; p = V(p); b = len(G.vs); q = lambda i: r * (1 if i % 2 == 0 else .56)
    ang = [pi / 2 + pi * i / 5 for i in range(10)]
    G.vs.extend([p + (u * cos(a) + w * sin(a)) * q(i) for i, a in enumerate(ang)])
    if flat: face([b + i for i in range(10)][::-1], tile, [(.5 + .5 * cos(a) * (1 if i % 2 == 0 else .56), .5 + .5 * sin(a) * (1 if i % 2 == 0 else .56)) for i, a in enumerate(ang)][::-1])
    for s in (-1,) if flat else (-1, 1):
        c = len(G.vs); G.vs.extend([p + (u * cos(a) + w * sin(a)) * q(i) * .70 + v * s * fat * r for i, a in enumerate(ang)] + [p + v * s * fat * r * 1.12])
        for i in range(10):
            j = (i + 1) % 10; U = lambda k, m: (.5 + .5 * m * cos(ang[k]) * (1 if k % 2 == 0 else .56), .5 + .5 * m * sin(ang[k]) * (1 if k % 2 == 0 else .56))
            A, B = ([b + i, b + j, c + j, c + i], [c + i, c + j, c + 10]); UA, UB = [U(i, 1), U(j, 1), U(j, .7), U(i, .7)], [U(i, .7), U(j, .7), (.5, .5)]
            if s > 0: A, B, UA, UB = A[::-1], B[::-1], UA[::-1], UB[::-1]
            face(A, tile, UA); face(B, tile, UB)


def loft(sections, tile, n=20, colors=None, cap=True):
    'sections: (center, half width, half height, squareness) with the long axis given by the centers. Upright cross sections'
    C = [V(s[0]) for s in sections]; rows = []
    for i, (c, a, b, *e) in enumerate(sections):
        w = (C[min(len(C) - 1, i + 1)] - C[max(0, i - 1)]).normalized(); e = e[0] if e else 1.
        side = w.cross(Z).normalized() if abs(w.z) < .96 else X; up = side.cross(w).normalized()
        rows.append([V(c) + side * a * copysign(abs(cos(t)) ** e, cos(t)) + up * b * copysign(abs(sin(t)) ** e, sin(t)) for t in [tau * j / n for j in range(n)]])
    join(rows, tile, True, cap, colors=colors)
