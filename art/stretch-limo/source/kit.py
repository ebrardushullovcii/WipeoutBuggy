"""Modelling kit, from bosses/source/kit.py, tuned for a 5 m car and for Mac or Windows graphics.

Big shapes are signed distance fields (metres), meshed with OpenVDB, decimated and
given the field's own gradient as normals. Small hardware is lofted directly.
"""
import bpy, bmesh, math, os, random, sys
import numpy as np
try: import openvdb
except ImportError:       # Blender as a Python module keeps it in a folder of its own
    import glob; sys.path += [q for p in list(sys.path) for q in glob.glob(p + '/bpy/[0-9]*/python/lib/python*/site-packages')]; import openvdb
from math import pi, tau, sin, cos, radians, sqrt
from mathutils import Vector as V, Matrix, Euler, Quaternion

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.dirname(ROOT)
MAPS = os.path.join(ROOT, 'source', 'maps')
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
F = np.float32


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = 'METRIC'
    s.render.fps = 30
    return s


def rgb(h):
    h = h.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
    return tuple(out) + (1,)


# ---------------------------------------------------------------- distance fields
def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * .25


def smax(a, b, k):
    return -smin(-a, -b, k)


def _loc(P, c, R=None):
    q = [P[0] - F(c[0]), P[1] - F(c[1]), P[2] - F(c[2])]
    if R is None:
        return q
    if isinstance(R, (tuple, list)):
        R = Euler(R).to_matrix()
    # world -> local is the transpose
    return [q[0] * F(R[0][i]) + q[1] * F(R[1][i]) + q[2] * F(R[2][i]) for i in range(3)]


def ell(c, r, R=None):
    if isinstance(r, (int, float)):
        r = (r,) * 3

    def f(P):
        q = _loc(P, c, R)
        a = np.sqrt(sum((q[i] / F(r[i])) ** 2 for i in range(3)))
        b = np.sqrt(sum((q[i] / F(r[i] * r[i])) ** 2 for i in range(3)))
        return np.where(a < 1e-4, F(-min(r)), a * (a - 1) / np.maximum(b, 1e-6))
    f.box = (np.array(c) - max(r), np.array(c) + max(r))
    return f


def cone(a, b, ra, rb, flat=None):
    """Capsule with different end radii. flat=(axis, scale) squashes it."""
    a, b = np.array(a, F), np.array(b, F)
    d = b - a
    L2 = float(d @ d)

    def f(P):
        q = [P[i] - a[i] for i in range(3)]
        t = np.clip((q[0] * d[0] + q[1] * d[1] + q[2] * d[2]) / F(L2), 0, 1)
        e = [q[i] - t * d[i] for i in range(3)]
        if flat:
            n, s = flat
            dot = e[0] * F(n[0]) + e[1] * F(n[1]) + e[2] * F(n[2])
            e = [e[i] + dot * F((1 / s - 1) * n[i]) for i in range(3)]
        return np.sqrt(e[0] ** 2 + e[1] ** 2 + e[2] ** 2) - (F(ra) + t * F(rb - ra))
    m = max(ra, rb)
    f.box = (np.minimum(a, b) - m, np.maximum(a, b) + m)
    return f


def chain(pts, rs, k=.0):
    """Smooth run of capsules."""
    segs = [cone(pts[i], pts[i + 1], rs[i], rs[i + 1]) for i in range(len(pts) - 1)]

    def f(P):
        d = segs[0](P)
        for s in segs[1:]:
            d = smin(d, s(P), k)
        return d
    f.box = (np.min([s.box[0] for s in segs], 0), np.max([s.box[1] for s in segs], 0))
    return f


def rbox(c, h, r=.1, R=None):
    def f(P):
        q = _loc(P, c, R)
        q = [np.abs(q[i]) - F(h[i] - r) for i in range(3)]
        out = np.sqrt(sum(np.maximum(v, 0) ** 2 for v in q))
        return out + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - F(r)
    m = float(np.linalg.norm(h)) if R is not None else np.array(h)
    f.box = (np.array(c) - m, np.array(c) + m)
    return f


def cyl(c, axis, r, h, rd=.05):
    """Rounded cylinder about a main axis (0, 1 or 2), h is half length."""
    o = [i for i in range(3) if i != axis]

    def f(P):
        q = _loc(P, c)
        a = np.sqrt(q[o[0]] ** 2 + q[o[1]] ** 2) - F(r - rd)
        b = np.abs(q[axis]) - F(h - rd)
        return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - F(rd)
    e = np.full(3, r, float)
    e[axis] = h
    f.box = (np.array(c) - e, np.array(c) + e)
    return f


def rect2(u, v, cu, cv, hu, hv, r):
    a, b = np.abs(u - F(cu)) - F(hu - r), np.abs(v - F(cv)) - F(hv - r)
    return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - F(r)


def poly2(u, v, pts, r=0):
    """Signed distance to a polygon in a plane."""
    pts = np.array(pts, F)
    d = None
    s = np.ones(np.broadcast(u, v).shape, F)
    for i in range(len(pts)):
        a, b = pts[i], pts[i - 1]
        e = b - a
        wx, wy = u - a[0], v - a[1]
        t = np.clip((wx * e[0] + wy * e[1]) / (e @ e), 0, 1)
        q = (wx - e[0] * t) ** 2 + (wy - e[1] * t) ** 2
        d = q if d is None else np.minimum(d, q)
        c1, c2, c3 = v >= a[1], v < b[1], e[0] * wy > e[1] * wx
        flip = (c1 & c2 & c3) | (~c1 & ~c2 & ~c3)
        s = np.where(flip, -s, s)
    return s * np.sqrt(d) - F(r)


def grid(lo, hi, h):
    ax = [np.arange(lo[i], hi[i] + h, h, dtype=F) for i in range(3)]
    return ax, (ax[0][:, None, None], ax[1][None, :, None], ax[2][None, None, :])


def sculpt(prims, lo, hi, h):
    """prims: list of (op, func, k) with op '+', '-' or '&'. Evaluated only near each shape."""
    ax, P = grid(lo, hi, h)
    d = np.full([len(a) for a in ax], F(9))
    for op, f, k in prims:
        box = getattr(f, 'box', None)
        if box is None or op == '&':
            sl = [slice(None)] * 3
        else:
            m = k + 3 * h
            sl = [slice(max(0, int(np.searchsorted(ax[i], box[0][i] - m)) - 1),
                        int(np.searchsorted(ax[i], box[1][i] + m)) + 1) for i in range(3)]
        sl = tuple(sl)
        Q = (P[0][sl[0]], P[1][:, sl[1]], P[2][:, :, sl[2]])
        e = f(Q)
        a = d[sl]
        d[sl] = smin(a, e, k) if op == '+' else smax(a, -e, k) if op == '-' else smax(a, e, k)
    return ax, d


def field_mesh(name, ax, d, tris, mat, smooth=0, col=None, normals=True):
    h = float(ax[0][1] - ax[0][0])
    d = d.copy()
    for i in range(3):
        for e in (0, -1):
            s = [slice(None)] * 3
            s[i] = e
            d[tuple(s)] = np.maximum(d[tuple(s)], h)
    g = openvdb.FloatGrid(9.)
    g.copyFromArray(np.clip(d, -4 * h, 4 * h))
    pts, quads = g.convertToQuads(0.)
    assert len(quads), name
    pts = pts.astype(F) * h + np.array([a[0] for a in ax], F)
    me = bpy.data.meshes.new(name)
    me.from_pydata(pts, [], quads[:, ::-1])
    me.update()
    ob = bpy.data.objects.new(name, me)
    (col or bpy.context.scene.collection).objects.link(ob)
    # make sure faces look outwards
    v = pts[quads]
    vol = np.einsum('ij,ij->i', v[:, 0], np.cross(v[:, 1], v[:, 2])).sum()
    if vol > 0:
        me.flip_normals()
    if smooth:
        mod = ob.modifiers.new('s', 'SMOOTH'); mod.iterations = smooth; mod.factor = .5
    n = 2 * len(quads)
    if tris and n > tris:
        mod = ob.modifiers.new('d', 'DECIMATE'); mod.ratio = tris / n
    bake_mods(ob)
    me = ob.data
    me.materials.append(mat)
    me.shade_smooth()
    if normals:
        co = np.empty(len(me.vertices) * 3, F); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        gr = np.stack([sample(ax, d, co + np.eye(3, dtype=F)[i] * h) - sample(ax, d, co - np.eye(3, dtype=F)[i] * h) for i in range(3)], 1)
        ln = np.linalg.norm(gr, axis=1, keepdims=True)
        vn = np.empty(len(co) * 3, F); me.vertices.foreach_get('normal', vn); vn = vn.reshape(-1, 3)
        gr = np.where(ln > 1e-5, gr / np.maximum(ln, 1e-5), vn)
        bad = (gr * vn).sum(1) < .35
        gr[bad] = vn[bad]
        me.normals_split_custom_set_from_vertices(gr)
    return ob


def sample(ax, d, p):
    h = ax[0][1] - ax[0][0]
    q = (p - np.array([a[0] for a in ax], F)) / h
    i = np.clip(np.floor(q).astype(int), 0, np.array(d.shape) - 2)
    f = np.clip(q - i, 0, 1)
    out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
                out = out + w * d[i[:, 0] + a, i[:, 1] + b, i[:, 2] + c]
    return out


def solid(name, prims, tris, mat, h=.05, pad=.12, box=None, col=None, smooth=0):
    """Sculpt and mesh in one go. Bounds come from the '+' shapes."""
    if box is None:
        b = [f.box for op, f, k in prims if op == '+']
        box = (np.min([q[0] for q in b], 0) - pad, np.max([q[1] for q in b], 0) + pad)
    ax, d = sculpt(prims, box[0], box[1], h)
    return field_mesh(name, ax, d, tris, mat, smooth, col)


def bake_mods(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    me.name = ob.name
    if old.users == 0:
        bpy.data.meshes.remove(old)


# ---------------------------------------------------------------- direct meshes
class Mesh:
    """Collects lofts into one object. Materials are chosen per call."""

    def __init__(s):
        s.v, s.f, s.m, s.mats, s.flat = [], [], [], [], []

    def mi(s, m):
        if m not in s.mats:
            s.mats.append(m)
        return s.mats.index(m)

    def face(s, idx, m, flat=False):
        s.f.append(tuple(idx)); s.m.append(s.mi(m)); s.flat.append(flat)

    def loft(s, rows, m, n=12, cap=True, k=1, flat=False, closed=False):
        """rows of (centre, u vector, v vector); k<1 makes the section boxier."""
        rings = []
        pw = lambda a, e: math.copysign(abs(a) ** e, a)
        for c, u, v in rows:
            c, u, v = V(c), V(u), V(v)
            if u.length < 1e-5:
                s.v.append(c); rings.append([len(s.v) - 1])
            else:
                rings.append([])
                for j in range(n):
                    t = tau * j / n + pi / n
                    s.v.append(c + u * pw(cos(t), k) + v * pw(sin(t), k)); rings[-1].append(len(s.v) - 1)
        start = len(s.f)
        pairs = list(zip(rings[:-1], rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
        for a, b in pairs:
            for j in range(n):
                q = [a[j % len(a)], a[(j + 1) % len(a)], b[(j + 1) % len(b)], b[j % len(b)]]
                q = list(dict.fromkeys(q))
                if len(q) > 2:
                    s.face(q, m, flat)
        if cap and not closed:
            if len(rings[0]) > 1: s.face(rings[0][::-1], m, True)
            if len(rings[-1]) > 1: s.face(rings[-1], m, True)
        # turn the whole piece outwards, whichever way its rows were written
        test = s.f[start:] + ([] if cap or closed else [r for r in (rings[0][::-1], rings[-1]) if len(r) > 2])
        o = s.v[rings[0][0]]; vol = 0
        for q in test:
            for i in range(1, len(q) - 1): vol += (s.v[q[0]] - o).dot((s.v[q[i]] - o).cross(s.v[q[i + 1]] - o))
        if vol < 0: s.f[start:] = [q[::-1] for q in s.f[start:]]

    def tube(s, pts, r, m, n=8, axis=None, k=1, cap=True, closed=False):
        pts = [V(p) for p in pts]
        if isinstance(r, (int, float, tuple)): r = [r] * len(pts)
        rows = []; u = None; L = len(pts)
        for i, p in enumerate(pts):
            a, b = (pts[i - 1], pts[(i + 1) % L]) if closed else (pts[max(i - 1, 0)], pts[min(i + 1, L - 1)])
            d = (b - a).normalized()
            if u is None:
                u = V(axis) if axis is not None else (X if abs(d.x) < .8 else Y)
            v = d.cross(u).normalized(); u = v.cross(d).normalized()
            ra, rb = r[i] if isinstance(r[i], (tuple, list)) else (r[i], r[i])
            rows.append((p, u * ra, v * rb))
        s.loft(rows, m, n, cap, k, closed=closed)

    def lathe(s, c, axis, prof, m, n=24, cap=True, closed=False, flat=False):
        """prof is a list of (distance along axis, radius)."""
        d = V(axis).normalized(); u = (X if abs(d.x) < .8 else Y); v = d.cross(u).normalized(); u = v.cross(d)
        s.loft([(V(c) + d * a, u * r, v * r) for a, r in prof], m, n, cap, closed=closed, flat=flat)

    def ball(s, c, r, m, n=12, l=7, R=None, k=1):
        if isinstance(r, (int, float)): r = (r,) * 3
        R = Matrix.Identity(3) if R is None else Euler(R).to_matrix() if isinstance(R, tuple) else R
        a, b, h = [R.col[i] * v for i, v in enumerate(r)]
        pw = lambda q, e: math.copysign(abs(q) ** e, q)
        rows = []
        for i in range(l + 1):
            t = pi * i / l - pi / 2
            w = 0 if i in (0, l) else pw(cos(t), k)
            rows.append((V(c) + h * pw(sin(t), k), a * w, b * w))
        s.loft(rows, m, n, False, k)

    def box(s, c, h, m, r=.05, R=None):
        """Chamfered box."""
        R = Matrix.Identity(3) if R is None else Euler(R).to_matrix() if isinstance(R, tuple) else R
        c = V(c); r = min(r, *[a * .95 for a in h]); at = {}
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    for ax in range(3):
                        e = [h[0] - r, h[1] - r, h[2] - r]; e[ax] = h[ax]
                        s.v.append(c + R @ V((sx * e[0], sy * e[1], sz * e[2]))); at[sx, sy, sz, ax] = len(s.v) - 1
        S = (-1, 1)

        def put(idx, out):
            a, b, d = [s.v[i] for i in idx[:3]]
            if (b - a).cross(d - a).dot(R @ V(out)) < 0: idx = idx[::-1]
            s.face(idx, m, True)
        for ax in range(3):
            o = [i for i in range(3) if i != ax]
            for q in S:
                def g(a, b, w=ax):
                    t = [0, 0, 0]; t[ax] = q; t[o[0]] = a; t[o[1]] = b
                    return at[(*t, w)]
                out = [0, 0, 0]; out[ax] = q
                put([g(-1, -1), g(1, -1), g(1, 1), g(-1, 1)], out)
        for ax in range(3):
            o = [i for i in range(3) if i != ax]
            for a in S:
                for b in S:
                    def g(e, w):
                        t = [0, 0, 0]; t[ax] = e; t[o[0]] = a; t[o[1]] = b
                        return at[(*t, w)]
                    out = [0, 0, 0]; out[o[0]] = a; out[o[1]] = b
                    put([g(-1, o[0]), g(1, o[0]), g(1, o[1]), g(-1, o[1])], out)
        for a in S:
            for b in S:
                for e in S:
                    put([at[a, b, e, 0], at[a, b, e, 1], at[a, b, e, 2]], (a, b, e))

    def sheet(s, rows, m, t=.02, edge=None):
        """Open surface from rows of points, given thickness along its own normals."""
        R = [[V(p) for p in r] for r in rows]; a, b = len(R), len(R[0]); N = []
        for i in range(a):
            N.append([])
            for j in range(b):
                q = (R[min(i + 1, a - 1)][j] - R[max(i - 1, 0)][j]).cross(R[i][min(j + 1, b - 1)] - R[i][max(j - 1, 0)]); N[-1].append(q.normalized())
        k = len(s.v); s.v += [p for r in R for p in r] + [R[i][j] - N[i][j] * t for i in range(a) for j in range(b)]; o = a * b; I = lambda i, j: k + i * b + j; e = edge or m
        for i in range(a - 1):
            for j in range(b - 1):
                q = [I(i, j), I(i + 1, j), I(i + 1, j + 1), I(i, j + 1)]; s.face(q, m); s.face([x + o for x in q[::-1]], e)
        for i in range(a - 1):
            for j, f in ((0, 0), (b - 1, 1)): q = [I(i, j), I(i, j) + o, I(i + 1, j) + o, I(i + 1, j)]; s.face(q[::-1] if f else q, e, True)
        for j in range(b - 1):
            for i, f in ((0, 1), (a - 1, 0)): q = [I(i, j), I(i, j) + o, I(i, j + 1) + o, I(i, j + 1)]; s.face(q[::-1] if f else q, e, True)

    def bolt(s, p, n, r, m):
        d = V(n).normalized()
        s.lathe(V(p) - d * r * .3, d, [(0, r), (r * .55, r), (r * .8, r * .72)], m, 6)

    def build(s, name, col=None):
        me = bpy.data.meshes.new(name)
        me.from_pydata(s.v, [], s.f); me.update()
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', s.m)
        me.polygons.foreach_set('use_smooth', [not a for a in s.flat])
        ob = bpy.data.objects.new(name, me)
        (col or bpy.context.scene.collection).objects.link(ob)
        assert not me.validate(verbose=True), name
        return ob


def curve(pts, n=6, closed=False):
    """Catmull-Rom through the points (any dimension)."""
    P = [np.array(p, float) for p in pts]; L = len(P); out = []
    for i in range(L if closed else L - 1):
        a, b, c, d = [P[j % L] if closed else P[min(max(j, 0), L - 1)] for j in (i - 1, i, i + 1, i + 2)]
        for t in np.arange(n) / n:
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed: out.append(P[-1])
    return [tuple(p) for p in out]


def lock(mb, pts, rs, m, n=9, sub=3, axis=None, flat=1):
    """Tapering hair lock."""
    q = curve([(*p, r) for p, r in zip(pts, rs)], sub)
    mb.tube([p[:3] for p in q], [(max(p[3], .004), max(p[3] * flat, .004)) for p in q], m, n, axis)


def join(name, obs):
    ctx = bpy.context
    for o in ctx.view_layer.objects: o.select_set(False)
    for o in obs: o.select_set(True)
    ctx.view_layer.objects.active = obs[0]
    if len(obs) > 1: bpy.ops.object.join()
    o = obs[0]; o.name = o.data.name = name
    return o


def pivot(ob, p):
    """Move the origin without moving the mesh."""
    p = V(p)
    ob.data.transform(Matrix.Translation(ob.location - p))
    ob.location = p
    return ob


def mirror(ob, name):
    me = ob.data.copy(); o = bpy.data.objects.new(name, me); me.name = name
    ob.users_collection[0].objects.link(o)
    n = np.empty(len(me.loops) * 3, F)
    me.corner_normals.foreach_get('vector', n)
    custom = me.has_custom_normals
    me.transform(Matrix.Diagonal((-1, 1, 1, 1))); me.flip_normals()
    o.location = V((-ob.location.x, ob.location.y, ob.location.z))
    return o


def tri_count(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


# ---------------------------------------------------------------- paint
class Paint:
    """Procedural paint that previews directly and bakes to one atlas."""
    images = {}

    def __init__(s, name, color, rough=.45, metal=0, wear=.5, wear_col=None, grain=.5, ao=.6, attr=False, tint=None,
                 image=None, image_scale=1, bump=.0, bump_scale=6, shade=None, coat=0):
        s.m = m = bpy.data.materials.new(name); m.use_nodes = True
        s.nt = nt = m.node_tree; nt.nodes.clear()
        s.L = nt.links.new
        n = s.n
        col = n('ShaderNodeRGB'); col.outputs[0].default_value = rgb(color); m.diffuse_color = rgb(color)
        c = col.outputs[0]
        geo = n('ShaderNodeNewGeometry'); s.pos = geo.outputs['Position']
        if image:
            tc = n('ShaderNodeTexCoord'); mp = n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / image_scale,) * 3
            s.L(s.pos, mp.inputs[0])
            t = n('ShaderNodeTexImage'); t.image = s.img(image); t.projection = 'BOX'; t.projection_blend = .15
            s.L(mp.outputs[0], t.inputs[0]); c = t.outputs[0]
        if attr:
            a = n('ShaderNodeVertexColor'); a.layer_name = 'Tint'; c = s.mix(1, c, a.outputs[0], 'MULTIPLY')
        # broad hand painted variation
        nz = n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.5; nz.inputs['Detail'].default_value = 4; s.L(s.pos, nz.inputs['Vector'])
        hs = n('ShaderNodeHueSaturation')
        v = s.math('MULTIPLY_ADD', nz.outputs[0], .34 * grain, 1 - .17 * grain); s.L(v, hs.inputs['Value'])
        h = s.math('MULTIPLY_ADD', nz.outputs[0], .036 * grain, .5 - .018 * grain); s.L(h, hs.inputs['Hue'])
        s.L(c, hs.inputs['Color']); c = hs.outputs[0]
        if shade:  # (low z, high z, colour) gradient towards the ground
            sep = n('ShaderNodeSeparateXYZ'); s.L(s.pos, sep.inputs[0])
            mr = n('ShaderNodeMapRange'); mr.inputs[1].default_value = shade[0]; mr.inputs[2].default_value = shade[1]
            mr.inputs[3].default_value = shade[3] if len(shade) > 3 else .75; mr.inputs[4].default_value = 0; s.L(sep.outputs[2], mr.inputs[0])
            c = s.mix(mr.outputs[0], c, rgb(shade[2]))
        s.color, s.name = c, name
        s.wear, s.wcol, s.ao, s.rough, s.metal, s.bump, s.bs, s.coat = wear, wear_col, ao, rough, metal, bump, bump_scale, coat
        s.nrm = geo.outputs['Normal']; s.geo = geo
        s.rsock = None
        s.done = False

    def n(s, t):
        return s.nt.nodes.new(t)

    @classmethod
    def img(cls, name):
        if name not in cls.images or cls.images[name].name not in bpy.data.images:
            cls.images[name] = bpy.data.images.load(os.path.join(MAPS, name + '.png'))
        return cls.images[name]

    def math(s, op, a, b=None, c=None, clamp=False):
        m = s.n('ShaderNodeMath'); m.operation = op; m.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): m.inputs[i].default_value = v
            else: s.L(v, m.inputs[i])
        return m.outputs[0]

    def mix(s, f, a, b, mode='MIX'):
        m = s.n('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = mode
        ins = [m.inputs[0], m.inputs[6], m.inputs[7]]
        for i, v in zip(ins, (f, a, b)):
            if isinstance(v, (int, float)): i.default_value = v
            elif isinstance(v, tuple): i.default_value = v
            else: s.L(v, i)
        return m.outputs[2]

    def decal(s, image, proj, facing=.25, depth=1, strength=1, mode='MIX', backface=False):
        """Project an image from an empty. It spans the empty's local -0.5..0.5 in x (right) and z (up), facing local -y."""
        tc = s.n('ShaderNodeTexCoord'); tc.object = proj
        sep = s.n('ShaderNodeSeparateXYZ'); s.L(tc.outputs['Object'], sep.inputs[0])
        cb = s.n('ShaderNodeCombineXYZ')
        s.L(s.math('ADD', sep.outputs[0], .5), cb.inputs[0]); s.L(s.math('ADD', sep.outputs[2], .5), cb.inputs[1])
        t = s.n('ShaderNodeTexImage'); t.image = s.img(image); t.extension = 'CLIP'; s.L(cb.outputs[0], t.inputs[0])
        M = proj.matrix_basis.to_3x3().normalized(); out = -(M.col[1])
        d = s.n('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; s.L(s.nrm, d.inputs[0]); d.inputs[1].default_value = out
        fc = s.n('ShaderNodeMapRange'); fc.inputs[1].default_value = facing; fc.inputs[2].default_value = facing + .06; s.L(d.outputs['Value'], fc.inputs[0])
        near = s.math('LESS_THAN', s.math('ABSOLUTE', sep.outputs[1]), .5)
        a = s.math('MULTIPLY', s.math('MULTIPLY', t.outputs[1], fc.outputs[0]), s.math('MULTIPLY', near, strength))
        s.color = s.mix(a, s.color, t.outputs[0], mode)
        return s

    def finish(s):
        if s.done: return s.m
        s.done = True
        n, L = s.n, s.L
        c = s.color; r = s.rough
        noise = n('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 13; noise.inputs['Detail'].default_value = 7; noise.inputs['Roughness'].default_value = .68
        L(s.pos, noise.inputs['Vector'])
        edge = None
        if s.wear > 0:
            bv = n('ShaderNodeBevel'); bv.samples = 6; bv.inputs[0].default_value = .032
            d = n('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; L(bv.outputs[0], d.inputs[0]); L(s.nrm, d.inputs[1])
            e = s.math('SUBTRACT', 1, d.outputs['Value'])
            pt = s.math('MULTIPLY', s.math('SUBTRACT', s.geo.outputs['Pointiness'], .515), 3.2, clamp=True)
            e = s.math('ADD', s.math('MULTIPLY', e, 5), pt)
            nn = s.math('SUBTRACT', s.math('MULTIPLY', noise.outputs[0], 1.9), .62)
            edge = s.math('MULTIPLY', s.math('MULTIPLY', e, nn), 1.5 * s.wear, clamp=True)
            # keep creases out of it
            wc = rgb(s.wcol) if s.wcol else None
            light = s.mix(.55, c, (1, .93, .78, 1)) if wc is None else wc
            c = s.mix(edge, c, light)
        if s.ao > 0:
            ao = n('ShaderNodeAmbientOcclusion'); ao.samples = 8; ao.only_local = True; ao.inputs['Distance'].default_value = .38
            k = s.math('MULTIPLY', s.math('POWER', s.math('SUBTRACT', 1, ao.outputs['AO']), 1.25), s.ao, clamp=True)
            deep = s.mix(1, c, (.33, .2, .27, 1), 'MULTIPLY')
            c = s.mix(k, c, deep)
        ro = s.math('MULTIPLY_ADD', noise.outputs[0], .22, r - .11)
        if edge is not None: ro = s.math('ADD', ro, s.math('MULTIPLY', edge, .15), clamp=True)
        p = n('ShaderNodeBsdfPrincipled'); L(c, p.inputs['Base Color']); L(ro, p.inputs['Roughness']); p.inputs['Metallic'].default_value = s.metal
        if s.bump:
            nb = n('ShaderNodeTexNoise'); nb.inputs['Scale'].default_value = s.bs; nb.inputs['Detail'].default_value = 5; L(s.pos, nb.inputs['Vector'])
            b = n('ShaderNodeBump'); b.inputs['Distance'].default_value = .06; b.inputs['Strength'].default_value = s.bump; L(nb.outputs[0], b.inputs['Height']); L(b.outputs[0], p.inputs['Normal'])
        em = n('ShaderNodeEmission'); L(c, em.inputs[0]); em.name = 'BAKE_COLOR'
        cb = n('ShaderNodeCombineColor'); cb.inputs[0].default_value = 1; L(ro, cb.inputs[1]); cb.inputs[2].default_value = s.metal
        e2 = n('ShaderNodeEmission'); L(cb.outputs[0], e2.inputs[0]); e2.name = 'BAKE_ORM'
        o = n('ShaderNodeOutputMaterial'); L(p.outputs[0], o.inputs[0]); p.name = 'BAKE_SHADE'
        return s.m


def glow(name, color, power=6):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = rgb(color); p.inputs['Emission Color'].default_value = rgb(color)
    p.inputs['Emission Strength'].default_value = power; p.inputs['Roughness'].default_value = .4
    m.diffuse_color = rgb(color); m['glow'] = 1
    return m


def projector(name, loc, right, up, w, h, depth=2):
    """Empty for Paint.decal: right and up are world directions."""
    r, u = V(right).normalized(), V(up).normalized(); y = u.cross(r)  # local +y points into the surface
    M = Matrix((r * w, y * depth, u * h)).transposed().to_4x4(); M.translation = V(loc)
    e = bpy.data.objects.new('PROJ_' + name, None); e.matrix_world = M
    e.matrix_basis = M
    bpy.context.scene.collection.objects.link(e)
    bpy.context.view_layer.update()
    return e


def split_overlaps(act):
    """Smart project can fold an island over itself, which bakes one part's paint onto another. Finds those faces and gives them islands of their own."""
    ts = bpy.context.scene.tool_settings; ts.use_uv_select_sync = True; bpy.ops.mesh.select_mode(type='FACE')
    for angle in (30, 12, 3, 1):
        bad = 0
        for o in act:
            bm = bmesh.from_edit_mesh(o.data); uv = bm.loops.layers.uv.verify(); bm.faces.ensure_lookup_table(); hit = folded(bm, uv)
            for f in bm.faces: f.select_set(False)
            for i in hit: bm.faces[i].select_set(True)
            bmesh.update_edit_mesh(o.data); bad += len(hit)
        print('RESULT folded faces', bad, flush=True)
        if not bad: break
        bpy.ops.uv.smart_project(angle_limit=radians(angle), island_margin=0, area_weight=0, correct_aspect=True, scale_to_bounds=False)


def folded(bm, uv):
    """Faces that lie on top of another face of their own island."""
    seen = set(); out = set()
    for f0 in bm.faces:
        if f0.index in seen: continue
        isl, st = [], [f0]; seen.add(f0.index)
        while st:
            f = st.pop(); isl.append(f)
            for l in f.loops:
                for l2 in l.edge.link_loops:
                    g = l2.face
                    if g.index in seen: continue
                    if (l[uv].uv - (l2 if l2.vert == l.vert else l2.link_loop_next)[uv].uv).length < 1e-6 and (l.link_loop_next[uv].uv - (l2.link_loop_next if l2.vert == l.vert else l2)[uv].uv).length < 1e-6: seen.add(g.index); st.append(g)
        if len(isl) < 3: continue
        P = [[l[uv].uv for l in f.loops] for f in isl]; bx = [(min(p.x for p in q), min(p.y for p in q), max(p.x for p in q), max(p.y for p in q)) for q in P]
        cell = max(1e-5, sum(max(b[2] - b[0], b[3] - b[1]) for b in bx) / len(bx) * 1.5); grid_ = {}
        for i, b in enumerate(bx):
            for x in range(int(b[0] / cell), int(b[2] / cell) + 1):
                for y in range(int(b[1] / cell), int(b[3] / cell) + 1): grid_.setdefault((x, y), []).append(i)
        done = set()
        for c in grid_.values():
            for x in range(len(c)):
                for y in range(x):
                    i, j = c[y], c[x]
                    if (i, j) in done: continue
                    done.add((i, j)); a, b = bx[i], bx[j]; e = 1e-7
                    if a[0] < b[2] - e and b[0] < a[2] - e and a[1] < b[3] - e and b[1] < a[3] - e and cross2(P[i], P[j]): out.add(isl[i].index)
    return out


def cross2(p, q):
    """Do two small convex shapes really overlap? Separating axis test, with a little slack for shared edges."""
    for s in (p, q):
        for i in range(len(s)):
            e = s[i] - s[i - 1]; L = e.length
            if L < 1e-9: continue
            nx, ny = -e.y / L, e.x / L; a = [v.x * nx + v.y * ny for v in p]; b = [v.x * nx + v.y * ny for v in q]; t = .04 * min(max(a) - min(a), max(b) - min(b))
            if max(a) <= min(b) + t or max(b) <= min(a) + t: return False
    return True


def borrow_slivers(act, px, im):
    """Faces thinner than a pixel or two never get paint of their own, so they borrow a spot inside a bigger face of the same material close by: the one
    whose colour is the most usual around there, or a sliver next to a letter would draw a line across the door in the colour of the letter."""
    n = 0; seen_px = np.empty(px * px * 4, F); im.pixels.foreach_get(seen_px); seen_px = seen_px.reshape(px, px, 4)[:, :, :3]
    for o in act:
        bm = bmesh.new(); bm.from_mesh(o.data); uv = bm.loops.layers.uv.verify(); bm.faces.ensure_lookup_table(); wide = []
        for f in bm.faces:
            p = [l[uv].uv * px for l in f.loops]; a = abs(sum(p[i - 1].x * p[i].y - p[i].x * p[i - 1].y for i in range(len(p)))) / 2; e = max((p[i] - p[i - 1]).length for i in range(len(p))); wide.append(a / e if e > 1e-6 else 0)
        for f in bm.faces:
            if wide[f.index] >= 1.7: continue
            seen = {f}; ring = [f]; best = None; pool = []
            for _ in range(8):
                ring = [g for h in ring for e in h.edges for g in e.link_faces if g not in seen and not seen.add(g)]; good = [g for g in ring if wide[g.index] > 4 and g.material_index == f.material_index]
                pool += good
                if len(pool) >= 9: break
            if pool:
                at = [sum((l[uv].uv for l in g.loops), g.loops[0][uv].uv * 0) / len(g.loops) for g in pool]; tone = np.array([seen_px[min(px - 1, int(c.y * px)), min(px - 1, int(c.x * px))] for c in at]); best = pool[int(np.abs(tone[:, None] - tone[None]).sum(2).sum(1).argmin())]
            if not best: continue
            c = sum((l[uv].uv for l in best.loops), best.loops[0][uv].uv * 0) / len(best.loops); k = len(f.loops); n += 1
            for i, l in enumerate(f.loops): l[uv].uv = (c.x + cos(tau * i / k) * .7 / px, c.y + sin(tau * i / k) * .7 / px)
        bm.to_mesh(o.data); bm.free()
    print('RESULT slivers that borrow paint', n, flush=True)


def unwrap(obs, margin=.0016, angle=62):
    """One shared atlas for all unique meshes."""
    ctx = bpy.context
    ctx.view_layer.update()
    for o in list(ctx.view_layer.objects): o.select_set(False)
    seen = set(); act = []
    for o in obs:
        if o.data.name in seen: continue
        seen.add(o.data.name); act.append(o); o.select_set(True)
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name='UV')
    ctx.view_layer.objects.active = act[0]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=radians(angle), island_margin=0, area_weight=.3, correct_aspect=True, scale_to_bounds=False)
    split_overlaps(act)
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode='OBJECT')
    # texel priority: objects may ask for more or less room
    for o in act:
        k = o.get('texel', 1)
        if k != 1:
            uv = o.data.uv_layers[0].data; a = np.empty(len(uv) * 2, F); uv.foreach_get('uv', a); uv.foreach_set('uv', a * k)
        # and small things with writing on them get more, by material
        for i, m in enumerate(o.data.materials):
            if not m.get('texel'): continue
            uv = o.data.uv_layers[0].data
            for p in o.data.polygons:
                if p.material_index == i:
                    for j in p.loop_indices: uv[j].uv = uv[j].uv * m['texel']
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=margin, shape_method='AABB', scale=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    return act


def gpu(s, samples):
    s.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences; k = 'METAL' if sys.platform == 'darwin' else 'OPTIX'; p.compute_device_type = k; p.get_devices()
    for d in p.devices: d.use = d.type == k
    s.cycles.device = 'CPU' if os.environ.get('QUIET') else 'GPU'; s.cycles.samples = samples; s.cycles.use_denoising = False


def flat_where_inward(im):
    """Pixels of a normal map that point into the surface come from folded faces and shade as bright or black specks. Makes them plain."""
    a = np.empty(len(im.pixels), F); im.pixels.foreach_get(a); q = a.reshape(-1, 4); bad = q[:, 2] < .62; q[bad, :3] = (.5, .5, 1); im.pixels.foreach_set(a); im.update(); print('RESULT inward pixels', int(bad.sum()), flush=True)


def bake_atlas(name, obs, size=4096, samples=16, normal=True):
    s = bpy.context.scene; gpu(s, samples)
    act = unwrap(obs, 9 / size)
    mats = {m for o in act for m in o.data.materials if not m.get('glow')}
    out = {}
    jobs = [('color', 'BAKE_COLOR', size), ('orm', 'BAKE_ORM', size // 2)] + ([('normal', 'BAKE_SHADE', size // 2)] if normal else [])
    hidden = [o for o in s.objects if o.type == 'MESH' and o not in act]
    for o in hidden: o.hide_render = True
    glows = {m for o in act for m in o.data.materials if m.get('glow')}
    for tag, node, px in jobs:
        s.cycles.samples = {'color': samples, 'orm': max(4, samples // 2), 'normal': 2}[tag]
        im = bpy.data.images.new(name + '_' + tag, px, px, alpha=False)
        if tag != 'color': im.colorspace_settings.name = 'Non-Color'
        im.generated_color = (.5, .5, 1, 1) if tag == 'normal' else (.2, .2, .2, 1)
        for m in mats | glows:
            nt = m.node_tree; t = nt.nodes.get('TARGET') or nt.nodes.new('ShaderNodeTexImage'); t.name = 'TARGET'; t.image = im
            for q in nt.nodes: q.select = False
            t.select = True; nt.nodes.active = t
            if m in mats:
                o = [q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'][0]; nt.links.new(nt.nodes[node].outputs[0], o.inputs[0])
        for o in bpy.context.view_layer.objects: o.select_set(False)
        for o in act: o.select_set(True)
        bpy.context.view_layer.objects.active = act[0]
        # parts bake one after another, so a border wider than half the gap would run over the paint of the part next door
        bpy.ops.object.bake(type='NORMAL' if tag == 'normal' else 'EMIT', margin=max(1, 4 * px // size), use_clear=False)
        os.makedirs(ROOT + '/work', exist_ok=True)
        if tag == 'normal': flat_where_inward(im)
        im.filepath_raw = os.path.join(ROOT, 'work', name + '_' + tag + '.png'); im.file_format = 'PNG'; im.save()
        im.pack(); im.filepath_raw = '//' + im.name + '.png'; out[tag] = im
        print('BAKED', name, tag, flush=True)
    borrow_slivers(act, size, out['color'])
    for o in hidden: o.hide_render = False
    m = bpy.data.materials.new(name + ' | atlas'); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    a = nt.nodes.new('ShaderNodeTexImage'); a.image = out['color']; a.location = (-700, 300); nt.links.new(a.outputs[0], p.inputs['Base Color'])
    b = nt.nodes.new('ShaderNodeTexImage'); b.image = out['orm']; b.location = (-900, -50); sp = nt.nodes.new('ShaderNodeSeparateColor'); sp.location = (-500, -50)
    nt.links.new(b.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[1], p.inputs['Roughness']); nt.links.new(sp.outputs[2], p.inputs['Metallic'])
    if normal:
        c = nt.nodes.new('ShaderNodeTexImage'); c.image = out['normal']; c.location = (-700, -350); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.location = (-350, -350)
        nt.links.new(c.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], p.inputs['Normal'])
    for o in {q.data.name: q for q in obs}.values():
        me = o.data; ms = list(me.materials); keep = [m] + [q for q in ms if q.get('glow')]
        idx = np.empty(len(me.polygons), int); me.polygons.foreach_get('material_index', idx)
        mp = np.array([keep.index(q) if q in keep else 0 for q in ms]); idx = mp[idx]
        me.materials.clear()
        for q in keep: me.materials.append(q)
        me.polygons.foreach_set('material_index', idx.astype(np.int32))
        if len(keep) > 1 and not (idx == 0).any():
            me.materials.clear(); me.materials.append(keep[1]); me.polygons.foreach_set('material_index', np.zeros(len(idx), np.int32))
    # materials stay: the other atlas may still need them
    for i in list(bpy.data.images):
        if i.users == 0: bpy.data.images.remove(i)
    return m


# ---------------------------------------------------------------- quick look
def quick(path, loc, target, lens=50, size=(1000, 750), samples=24, exposure=-.1, ground=True):
    s = bpy.context.scene; gpu(s, samples); s.cycles.use_denoising = True
    s.render.resolution_x, s.render.resolution_y = size; s.render.resolution_percentage = 100
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = exposure
    if 'QL_cam' not in bpy.data.objects:
        w = bpy.data.worlds.new('QL'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .72, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
        l = bpy.data.lights.new('QL_sun', 'SUN'); l.energy = 4.2; l.angle = .06; l.color = (1, .9, .76); o = bpy.data.objects.new('QL_sun', l); s.collection.objects.link(o); o.rotation_euler = (.85, .1, -.6)
        c = bpy.data.objects.new('QL_cam', bpy.data.cameras.new('QL_cam')); s.collection.objects.link(c)
        if ground:
            me = bpy.data.meshes.new('QL_floor'); me.from_pydata([(-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('QL_floor', me); s.collection.objects.link(g)
            m = bpy.data.materials.new('QL_sand'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = rgb('d8b183'); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; me.materials.append(m)
    c = bpy.data.objects['QL_cam']; c.location = loc; c.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_end = 900; s.camera = c
    s.render.filepath = path
    try: bpy.ops.render.render(write_still=True)
    except RuntimeError: s.cycles.device = 'CPU'; bpy.ops.render.render(write_still=True)      # someone else is using the graphics memory


def quick_clear():
    for o in list(bpy.data.objects):
        if o.name.startswith('QL_'): bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.worlds, bpy.data.lights, bpy.data.cameras, bpy.data.meshes, bpy.data.materials):
        for i in list(coll):
            if i.name.startswith('QL') : coll.remove(i)
