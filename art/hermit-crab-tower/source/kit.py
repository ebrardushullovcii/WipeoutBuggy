"""Mesh helpers in the family of the other towers: lathes, pipes, slabs, soft bodies, pictures on curved skin.
Everything is collected in G and becomes one part with done(). Metres, Z up, front is -Y."""
import os
import random
import sys
from math import asin, atan2, copysign, ceil, cos, degrees, exp, hypot, pi, radians, sin, sqrt, tau

import bpy
import bmesh  # after bpy: the Python module brings it
from mathutils import Euler, Matrix, Quaternion, Vector as V
from mathutils.bvhtree import BVHTree

SRC = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(SRC)
sys.path.insert(0, SRC)
sys.dont_write_bytecode = True
from tiles import GLOW, GRID, NAMES  # noqa: E402

X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
F, O = -Y, V((0, 0, 0))
T = {n: i for i, n in enumerate(NAMES)}
globals().update(T)
GLOWS = {T[n] for n in GLOW}
P, MATS = {}, []


class G:
    vs, fs, uvs, sm, mi, sub, at = [], [], [], [], [], None, None


def materials():
    img = []
    for f in ('Paint', 'ORM'):
        i = bpy.data.images.load(SRC + '/Sublet_' + f + '.png')
        i.pack()
        img.append(i)
    img[1].colorspace_settings.name = 'Non-Color'
    MATS.clear()
    for name in ('M_Sublet_Paint', 'M_Sublet_Glow'):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        n, link = m.node_tree.nodes, m.node_tree.links.new
        b = n['Principled BSDF']
        t = n.new('ShaderNodeTexImage')
        t.image, t.location = img[0], (-810, 260)
        if name.endswith('Glow'):
            link(t.outputs[0], b.inputs['Emission Color'])
            b.inputs[0].default_value, b.inputs['Roughness'].default_value, b.inputs['Emission Strength'].default_value = (0, 0, 0, 1), .6, 1.3
        else:
            link(t.outputs[0], b.inputs[0])
            t = n.new('ShaderNodeTexImage')
            t.image, t.location = img[1], (-810, -140)
            s = n.new('ShaderNodeSeparateColor')
            s.location = (-400, -120)
            link(t.outputs[0], s.inputs[0])
            link(s.outputs[1], b.inputs['Roughness'])
            link(s.outputs[2], b.inputs['Metallic'])
        MATS.append(m)


def frame(d):
    w = V(d).normalized()
    v = w.cross(Y if abs(w.x) > .93 else X).normalized()
    return v.cross(w), v, w


def start(): G.vs, G.fs, G.uvs, G.sm, G.mi = [], [], [], [], []


def face(ids, m, uv=None, smooth=True):
    if uv is None: uv = [(.5 + .46 * cos(tau * i / len(ids)), .5 + .46 * sin(tau * i / len(ids))) for i in range(len(ids))]
    if G.sub:
        a, b, c, e = G.sub
        uv = [(a + (c - a) * u, b + (e - b) * v) for u, v in uv]
    G.fs.append(list(ids))
    G.sm.append(smooth)
    G.mi.append(int(m in GLOWS))
    G.uvs.extend([((m % GRID + .012 + .976 * min(1, max(0, u))) / GRID, (GRID - 1 - m // GRID + .012 + .976 * min(1, max(0, v))) / GRID) for u, v in uv])


def done(name, pivot=O, parent=None, angle=48):
    """Everything collected so far becomes one part. The pivot is given on the standing tower."""
    pivot = V(pivot)
    me = bpy.data.meshes.new(name)
    me.from_pydata([p - pivot for p in G.vs], [], G.fs)
    used = sorted(set(G.mi))
    for k in used: me.materials.append(MATS[k])
    me.polygons.foreach_set('use_smooth', G.sm)
    me.polygons.foreach_set('material_index', [used.index(k) for k in G.mi])
    uv = me.uv_layers.new(name='UVMap')
    uv.data.foreach_set('uv', [c for p in G.uvs for c in p])
    me.update()
    me.set_sharp_from_angle(angle=radians(angle))
    start()
    return link(name, me, pivot, parent)


def link(name, data, pivot=O, parent=None):
    o = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(o)
    pivot = V(pivot)
    if parent:
        q = P[parent]
        o.parent, o.location = q, pivot - V(q['pivot'])
    else: o.location = pivot
    o['pivot'] = tuple(pivot)
    o.rotation_mode = 'QUATERNION'
    P[name] = o
    return o


def empty(name, pivot=O, parent=None):
    o = link(name, None, pivot, parent)
    o.empty_display_size = .5
    return o


class moved:
    """with moved(matrix): everything built inside is turned and shifted."""
    def __init__(s, m): s.m = m
    def __enter__(s): s.n = len(G.vs)
    def __exit__(s, *_):
        G.vs[s.n:] = [s.m @ p for p in G.vs[s.n:]]
        if s.m.determinant() < 0:                               # a mirror turns the faces inside out
            k = 0
            for f in range(len(G.fs)):
                n = len(G.fs[f])
                if G.fs[f][0] >= s.n:
                    G.fs[f].reverse()
                    G.uvs[k:k + n] = G.uvs[k:k + n][::-1]
                k += n


def place(x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1): return Matrix.Translation((x, y, z)) @ Euler((radians(rx), radians(ry), radians(rz))).to_matrix().to_4x4() @ (Matrix.Scale(s, 4) if not isinstance(s, tuple) else Matrix.Diagonal((*s, 1)))
MIRROR = Matrix.Diagonal((-1, 1, 1, 1))


def tw(x):
    x %= 2
    return x if x <= 1 else 2 - x


def join(rows, m, n, smooth=True, cap=True, closed=False, colors=None, wrap=True, rep=1, rv=1):
    vs = G.vs
    base, k = len(vs), len(rows)
    vs.extend(sum(rows, []))
    ll, nn = k if closed else k - 1, n if wrap else n - 1
    for j in range(ll):
        for i in range(nn):
            a, b, q = base + j * n, base + ((j + 1) % k) * n, (i + 1) % n
            c = colors(i, j) if colors else m
            e = 1e-6
            u0, u1 = (tw((i / nn + e) * 2 * rep), tw(((i + 1) / nn - e) * 2 * rep)) if wrap else (tw((i / nn + e) * rep), tw(((i + 1) / nn - e) * rep))
            v0, v1 = tw((j / ll + e) * rv), tw(((j + 1) / ll - e) * rv)
            face([a + i, a + q, b + q, b + i], c, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], smooth)
    if cap and not closed:
        face(list(range(base, base + n))[::-1], colors(0, 0) if colors else m, smooth=False)
        face(list(range(base + (k - 1) * n, base + k * n)), colors(0, ll - 1) if colors else m, smooth=False)


def lat(p, d, pr, m, n=24, cap=True, colors=None, phase=0, rep=1, flat=1):
    """Lathe along d. pr: (height, radius) pairs."""
    u, v, w = frame(d)
    p = V(p)
    ring_ = [u * cos(tau * i / n + phase) + v * flat * sin(tau * i / n + phase) for i in range(n)]
    join([[p + w * h + r * e for e in ring_] for h, r in pr], m, n, n > 7, cap, False, colors, True, rep)


def rod(a, b, r, m, n=10, be=0, r2=None):
    a, b = V(a), V(b)
    l = (b - a).length
    rr = r if r2 is None else r2
    lat(a, b - a, [(0, r), (l, rr)] if not be else [(0, r - be), (be, r), (l - be, rr), (l, rr - be)], m, n)


def bolt(p, d, r=.08, m=steel, n=8):
    d = V(d).normalized()
    lat(V(p) - d * .02, d, [(0, r), (r * .5, r * .9), (r * .8, r * .4)], m, n)


def pipe(pts, r, m, n=10, closed=False, colors=None, flat=1, up=None, rep=1, rv=1, cap=True):
    """Tube. r may be a list; flat squeezes it across `up`."""
    pts = [V(p) for p in pts]
    rows = []
    for i, p in enumerate(pts):
        w = (pts[(i + 1) % len(pts)] - pts[i - 1]).normalized() if closed or 0 < i < len(pts) - 1 else (pts[1] - pts[0] if not i else pts[-1] - pts[-2]).normalized()
        if up is not None:
            v = (V(up) - w * w.dot(V(up))).normalized()
            u = v.cross(w)
        elif not i: u, v, w = frame(w)
        else:
            v = w.cross(u).normalized()
            u = v.cross(w)
        q = r[i] if isinstance(r, (list, tuple)) else r
        rows.append([p + q * (u * cos(tau * j / n) + v * flat * sin(tau * j / n)) for j in range(n)])
    join(rows, m, n, True, cap and not closed, closed, colors, True, rep, rv)


def ring(p, d, R, r, m, n=24, k=8, cols=None, rep=1, flat=1):
    u, v, w = frame(d)
    p = V(p)
    join([[p + w * r * flat * sin(tau * i / k) + (R + r * cos(tau * i / k)) * (u * cos(tau * j / n) + v * sin(tau * j / n)) for j in range(n)] for i in range(k + 1)], m, n, True, False, False, cols, True, rep)


def curve(a, b, c, d, k=8): return [V(a) * (1 - t) ** 3 + V(b) * (3 * (1 - t) ** 2 * t) + V(c) * (3 * t * t * (1 - t)) + V(d) * t ** 3 for t in [j / k for j in range(k + 1)]]


def catmull(p, k=4):
    q = [V(a) for a in p]
    n, o = len(q), []
    g = lambda j: q[max(0, min(n - 1, j))]
    for i in range(n - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for j in range(k):
            t = j / k
            o.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [q[-1]]


def smooth1(r, k=4): return [v.x for v in catmull([(a, 0, 0) for a in r], k)]


def slab(p, u, v, w, poly, h, m, be=0, smth=False, side=None):
    """A flat shape in the plane u, v, with thickness h along w and bevelled edges."""
    p = V(p)
    pts = [V((a, b)) for a, b in poly]
    lo, hi = [min(q[k] for q in pts) for k in (0, 1)], [max(q[k] for q in pts) for k in (0, 1)]
    rows = []
    for z, e in ([(-h / 2, be), (-h / 2 + be, 0), (h / 2 - be, 0), (h / 2, be)] if be else [(-h / 2, 0), (h / 2, 0)]):
        row = []
        for i, a in enumerate(pts):
            t, r = (a - pts[i - 1]).normalized(), (pts[(i + 1) % len(pts)] - a).normalized()
            q = t + r
            x, y = a + e * V((-q.y, q.x)) / max(.25, 1 + t.dot(r))
            row.append(p + u * x + v * y + w * z)
        rows.append(row)
    n, b = len(poly), len(G.vs)
    join(rows, m, n, smth, False, colors=(lambda i, j: side) if side is not None else None)
    uv = [((q.x - lo[0]) / max(1e-6, hi[0] - lo[0]), (q.y - lo[1]) / max(1e-6, hi[1] - lo[1])) for q in pts]
    face(list(range(b, b + n))[::-1], m, uv[::-1], False)
    face(list(range(b + (len(rows) - 1) * n, b + len(rows) * n)), m, uv, False)


def rect(a, b, r=0, k=3):
    a, b = a / 2, b / 2
    if not r: return [(-a, -b), (a, -b), (a, b), (-a, b)]
    return [(i * (a - r) + r * cos(t), j * (b - r) + r * sin(t)) for i, j, t0 in [(1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi), (1, -1, pi * 1.5)] for t in [t0 + pi / 2 * q / k for q in range(k + 1)]]


def disc(r, n=20): return [(r * cos(tau * i / n), r * sin(tau * i / n)) for i in range(n)]


def box(p, sz, m, b=0, ax=(X, Y, Z), radius=0, side=None):
    a, c, h = sz
    slab(p, *ax, rect(a, c, radius), h, m, b, radius > 0, side)


def board(a, b, w, t, m, face_=F, be=.03):
    """One plank from a to b, w wide and t thick, its flat side towards face_. The grain runs along it."""
    a, b = V(a), V(b)
    v = (b - a).normalized()
    u = v.cross(V(face_)).normalized()
    if u.length < .5: u = X
    slab((a + b) / 2, u, v, u.cross(v), rect(w, (b - a).length), t, m, be)


def wall(p, u, v, m, nu=1, nv=1, smooth=False):
    """A flat sheet from corner p along u and v, with the paint repeated nu x nv times. Its front is u x v."""
    p, u, v = V(p), V(u), V(v)
    b = len(G.vs)
    G.vs.extend([p + u * (i / nu) + v * (j / nv) for j in range(nv + 1) for i in range(nu + 1)])
    for j in range(nv):
        for i in range(nu):
            a = b + j * (nu + 1) + i
            face([a, a + 1, a + nu + 2, a + nu + 1], m, [(0, 0), (1, 0), (1, 1), (0, 1)], smooth)


def block(lo, hi, m, size=2.5, top=None, bottom=True):
    """A plain box whose paint repeats about every `size` metres."""
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    a, b, c = x1 - x0, y1 - y0, z1 - z0
    n = lambda q: max(1, round(q / size))
    for p, u, v in (((x0, y0, z0), X * a, Z * c), ((x1, y0, z0), Y * b, Z * c), ((x1, y1, z0), -X * a, Z * c), ((x0, y1, z0), -Y * b, Z * c)): wall(p, u, v, m, n(u.length), n(c))
    wall((x0, y0, z1), X * a, Y * b, m if top is None else top, n(a), n(b))
    if bottom: wall((x0, y1, z0), X * a, -Y * b, m, n(a), n(b))


def sticker(p, d, w, h, m, up=Z, round_=False, sub=None, k=.06):
    """A flat picture, readable from the side d points to."""
    d = V(d).normalized()
    u = V(up).cross(d).normalized()
    v = d.cross(u)
    poly = disc(.5, 28) if round_ else rect(1, 1, k, 2)
    i = len(G.vs)
    G.vs.extend([V(p) + u * w * x + v * h * y for x, y in poly])
    G.sub = sub
    face(list(range(i, len(G.vs))), m, [(x + .5, y + .5) for x, y in poly], False)
    G.sub = None


def ball(p, r, m, n=16, k=9, ax=(X, Y, Z), colors=None, a0=-90, a1=90, cap=True):
    u, v, w = ax
    a, b, h = r if isinstance(r, tuple) else (r, r, r)
    join([[V(p) + h * w * sin(t) + (a * u * cos(i * tau / n) + b * v * sin(i * tau / n)) * cos(t) for i in range(n)] for t in [radians(a0 + (a1 - a0) * j / k) * .995 for j in range(k + 1)]], m, n, colors=colors, cap=cap)


def cup(p, d, r, m, a0, a1, thick=.05, n=24, k=7):
    """Part of a ball around p, open, with thickness: eyelids, caps. The angles run from the rim (a0) to the pole d (90)."""
    u, v, w = frame(d)
    ts = [radians(a0 + (a1 - a0) * j / k) for j in range(k + 1)]
    f = lambda t, q: [V(p) + (r - q) * (w * sin(t) + (u * cos(i * tau / n) + v * sin(i * tau / n)) * cos(t)) for i in range(n)]
    join([f(t, thick) for t in ts[::-1]] + [f(t, 0) for t in ts], m, n, cap=False)


def soft(shapes, m, voxel=.16, smooth=6, colors=None, center=None, rep=1, cut=None):
    """One smooth body out of overlapping balls (centre, radii[, euler degrees]) and sausages (a, b, ra, rb)."""
    bm = bmesh.new()
    for s in shapes:
        if len(s) == 4:
            a, b, ra, rb = V(s[0]), V(s[1]), s[2], s[3]
            k = max(2, int((b - a).length / min(ra, rb) * 2.2))
            for i in range(k + 1): bmesh.ops.create_icosphere(bm, subdivisions=2, radius=ra + (rb - ra) * i / k, matrix=Matrix.Translation(a.lerp(b, i / k)))
        else:
            r = s[1] if isinstance(s[1], tuple) else (s[1],) * 3
            e = [radians(q) for q in s[2]] if len(s) > 2 else (0, 0, 0)
            bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1, matrix=Matrix.LocRotScale(V(s[0]), Euler(e), V(r)))
    me = bpy.data.meshes.new('soft')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('soft', me)
    bpy.context.scene.collection.objects.link(o)
    a = o.modifiers.new('r', 'REMESH')
    a.mode, a.voxel_size, a.use_smooth_shade = 'VOXEL', voxel, True
    b = o.modifiers.new('s', 'SMOOTH')
    b.factor, b.iterations = .5, smooth
    dg = bpy.context.evaluated_depsgraph_get()
    e = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    if cut is not None:                                         # a clean edge where the paint changes at this height
        bm = bmesh.new()
        bm.from_mesh(e)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, cut), plane_no=(0, 0, 1), dist=.012)
        bm.to_mesh(e)
        bm.free()
    vs = [v.co.copy() for v in e.vertices]
    c = V(center) if center else sum(vs, O) / len(vs)
    z0, z1 = min(v.z for v in vs), max(v.z for v in vs)
    base = len(G.vs)
    G.vs.extend(vs)
    for f in e.polygons:
        uv = []
        for i in f.vertices:
            d = vs[i] - c
            uv.append((tw(abs(atan2(d.x, -d.y)) / pi * rep + .02), .03 + .94 * (vs[i].z - z0) / (z1 - z0)))
        if max(q[0] for q in uv) - min(q[0] for q in uv) > .6: uv = [(.5, q[1]) for q in uv]
        face([base + i for i in f.vertices], colors(V(f.center), V(f.normal)) if colors else m, uv)
    bpy.data.objects.remove(o)
    bpy.data.meshes.remove(me)
    bpy.data.meshes.remove(e)


class Skin:
    """The surface built so far, to lay things on."""
    def __init__(s, since=0): s.t = BVHTree.FromPolygons(G.vs, [f for f in G.fs if f[0] >= since])
    def hit(s, p, d, far=6):
        """From p + d * far back along -d."""
        d = V(d).normalized()
        h = s.t.ray_cast(V(p) + d * far, -d)
        return (h[0], h[1]) if h[0] else (V(p), d)
    def near(s, p):
        h = s.t.find_nearest(V(p))
        return h[0], h[1]

    def decal(s, c, d, w, h, m, nx=8, ny=6, off=.03, up=Z, sub=None):
        d = V(d).normalized()
        u = V(up).cross(d).normalized()
        v = d.cross(u)
        b = len(G.vs)
        for j in range(ny + 1):
            for i in range(nx + 1): G.vs.append(s.hit(V(c) + u * w * (i / nx - .5) + v * h * (j / ny - .5), d)[0] + d * off)
        G.sub = sub
        for j in range(ny):
            for i in range(nx):
                q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
                face([b + a * (nx + 1) + e for a, e in q], m, [(e / nx, a / ny) for a, e in q])
        G.sub = None

    def spot(s, c, r, m, d=None, off=.012, n=14, rise=.035, wob=.10):
        """A round painted spot that follows the skin, a little raised in the middle."""
        p, nn = s.hit(c, d) if d is not None else s.near(c)
        u, v, w = frame(nn)
        ph = p.x * 7 + p.z * 3
        b = len(G.vs)
        G.vs.append(p + nn * (off + rise))
        for k in (.62, 1.):
            for i in range(n):
                a = tau * i / n
                e = p + (u * cos(a) + v * sin(a)) * r * k * (1 + wob * sin(2 * a + ph) + wob * .5 * sin(3 * a + ph * 2))
                q, qn = s.near(e)
                G.vs.append(q + qn * (off + rise * .8 if k < 1 else off * .2))
        for i in range(n):
            j = (i + 1) % n
            face([b, b + 1 + i, b + 1 + j], m, [(.5, .5), (.3, .3), (.3, .6)])
            face([b + 1 + i, b + 1 + n + i, b + 1 + n + j, b + 1 + j], m, [(.3, .3), (.2, .2), (.2, .7), (.3, .6)])


def ik(s, h, l1, l2, pole):
    """Where the elbow or knee is, for a shoulder, a hand and two lengths, bent towards pole."""
    s, h = V(s), V(h)
    d = h - s
    L = max(abs(l1 - l2) * 1.001, min(d.length, (l1 + l2) * .999))
    w = d.normalized()
    a = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    q = V(pole) - s
    q = (q - w * q.dot(w)).normalized()
    return s + w * a + q * sqrt(max(0, l1 * l1 - a * a))


def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons) if o.type == 'MESH' else 0


def eye_cap(c, d, r, ang, m, n=24, k=5, a0=0.):
    """A round patch on a ball: iris, pupil, shine. The picture is seen as a disc."""
    u, v, w = frame(d)
    b = len(G.vs)
    G.vs.append(V(c) + w * r)
    for j in range(1, k + 1):
        t = radians(ang) * j / k
        for i in range(n): G.vs.append(V(c) + r * (w * cos(t) + (u * cos(tau * i / n) + v * sin(tau * i / n)) * sin(t)))
    q = lambda j, i: (.5 + .49 * j / k * cos(tau * i / n), .5 + .49 * j / k * sin(tau * i / n))
    for i in range(n):
        e = (i + 1) % n
        face([b, b + 1 + i, b + 1 + e], m, [(.5, .5), q(1, i), q(1, i + 1)])
        for j in range(1, k): face([b + 1 + (j - 1) * n + i, b + 1 + j * n + i, b + 1 + j * n + e, b + 1 + (j - 1) * n + e], m, [q(j, i), q(j + 1, i), q(j + 1, i + 1), q(j, i + 1)])
