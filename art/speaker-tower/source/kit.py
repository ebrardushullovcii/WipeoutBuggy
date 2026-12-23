"""Mesh helpers in the towers' family: lathes, pipes, slabs and soft bodies, like in ramp-tower, with this folder's own map.
Everything is collected in G and becomes one object with done(). Metres, Z up, front is -Y."""
import bpy, bmesh, os, sys, random
from mathutils import Vector as V, Matrix, Quaternion, Euler
from math import *
SRC = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(SRC); sys.path.insert(0, SRC); sys.dont_write_bytecode = True
from tiles import REG, ALL, GLOW, SIZE, SHEETS
X, Y, Z, O = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), V((0, 0, 0)); F = -Y
FONT = os.path.join(os.path.dirname(D), 'screens', 'fonts', 'BowlbyOne-Regular.ttf')


class G: XF = None; vs = []; fs = []; uvs = []; sm = []; mi = []; sub = None


P = {}; MATS = []


def materials():
    img = []
    for f in ('Paint', 'ORM'): i = bpy.data.images.load(SRC + '/maps/Max_' + f + '.png'); i.pack(); img.append(i)
    img[1].colorspace_settings.name = 'Non-Color'
    for name in ('M_Max_Enamel', 'M_Max_Glow'):
        m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links.new; b = n['Principled BSDF']
        t = n.new('ShaderNodeTexImage'); t.image = img[0]; t.location = (-810, 260)
        if 'Glow' in name:
            n.active = t; l(t.outputs[0], b.inputs['Emission Color']); b.inputs[0].default_value = (0, 0, 0, 1); b.inputs['Roughness'].default_value = .6; b.inputs['Emission Strength'].default_value = 1.35
        else:
            l(t.outputs[0], b.inputs[0]); t = n.new('ShaderNodeTexImage'); t.image = img[1]; t.location = (-810, -140); s = n.new('ShaderNodeSeparateColor'); s.location = (-400, -120)
            l(t.outputs[0], s.inputs[0]); l(s.outputs[1], b.inputs['Roughness']); l(s.outputs[2], b.inputs['Metallic'])
        MATS.append(m)


def polar(a, r=1): return (X * cos(a) + Y * sin(a)) * r
def mx(p, s): return V((p[0] * s, p[1], p[2]))
def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def tw(x): x %= 2; return x if x <= 1 else 2 - x


def table(t, T):
    "value at t from a list of (t, value ...), smooth"
    t = min(max(t, T[0][0]), T[-1][0])
    for a, b in zip(T, T[1:]):
        if a[0] <= t <= b[0]: q = (t - a[0]) / (b[0] - a[0] or 1); q = q * q * (3 - 2 * q) if len(T) < 3 else q; return tuple(x + (y - x) * q for x, y in zip(a[1:], b[1:]))


def frame(d):
    w = V(d).normalized(); u = (Y if abs(w.x) > .93 else X); v = w.cross(u).normalized(); return v.cross(w), v, w


def start(): G.vs = []; G.fs = []; G.uvs = []; G.sm = []; G.mi = []


def face(ids, m, uv=None, smooth=True):
    if uv is None: uv = [(.5 + .46 * cos(tau * i / len(ids)), .5 + .46 * sin(tau * i / len(ids))) for i in range(len(ids))]
    if G.sub: a, b, c, e = G.sub; uv = [(a + (c - a) * u, b + (e - b) * v) for u, v in uv]
    x, y, w, h = REG[m]; G.fs.append(list(ids)); G.sm.append(smooth); G.mi.append(int(m in GLOW)); e = 5
    G.uvs.extend([((x + e + (w - 2 * e) * min(1, max(0, u))) / SIZE, 1 - (y + h - e - (h - 2 * e) * min(1, max(0, v))) / SIZE) for u, v in uv])


def done(name, pivot=O, parent=None, angle=48):
    pivot = V(pivot)
    if G.XF: pivot = G.XF @ pivot; G.vs = [G.XF @ p for p in G.vs]
    me = bpy.data.meshes.new(name); me.from_pydata([p - pivot for p in G.vs], [], G.fs); used = sorted(set(G.mi))
    for k in used: me.materials.append(MATS[k])
    me.polygons.foreach_set('use_smooth', G.sm); me.polygons.foreach_set('material_index', [used.index(k) for k in G.mi])
    uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', [c for p in G.uvs for c in p]); me.update(); me.set_sharp_from_angle(angle=radians(angle))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if parent: q = P[parent]; o.parent = q; o.location = pivot - V(q['pivot'])
    else: o.location = pivot
    o['pivot'] = tuple(pivot); P[name] = o; start(); return o


def moved(M, i0=0): G.vs[i0:] = [M @ p for p in G.vs[i0:]]


def join(rows, m, n, smooth=True, cap=True, closed=False, colors=None, wrap=True, rep=1, vrep=1):
    vs = G.vs; base = len(vs); k = len(rows); vs.extend(sum(rows, [])); ll = k if closed else k - 1; nn = n if wrap else n - 1; e = 1e-6
    for j in range(ll):
        v0, v1 = tw((j / ll + e) * vrep) if vrep > 1 else j / ll, tw(((j + 1) / ll - e) * vrep) if vrep > 1 else (j + 1) / ll
        for i in range(nn):
            a = base + j * n; b = base + ((j + 1) % k) * n; q = (i + 1) % n; c = colors(i, j) if colors else m
            u0, u1 = (tw((i / nn + e) * 2 * rep), tw(((i + 1) / nn - e) * 2 * rep)) if wrap else (tw((i / nn + e) * rep), tw(((i + 1) / nn - e) * rep)) if rep > 1 else (i / nn, (i + 1) / nn)
            face([a + i, a + q, b + q, b + i], c, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], smooth)
    if cap and not closed:
        face(list(range(base, base + n))[::-1], colors(0, 0) if colors else m, smooth=False); face(list(range(base + (k - 1) * n, base + k * n)), colors(0, ll - 1) if colors else m, smooth=False)


def lat(p, d, pr, m, n=24, cap=True, colors=None, phase=0, rep=1):
    u, v, w = frame(d); p = V(p); ring_ = [u * cos(tau * i / n + phase) + v * sin(tau * i / n + phase) for i in range(n)]
    join([[p + w * h + r * e for e in ring_] for h, r in pr], m, n, n > 7, cap, False, colors, True, rep)


def rod(a, b, r, m, n=12, be=0, r2=None):
    a, b = V(a), V(b); l = (b - a).length; rr = r if r2 is None else r2
    lat(a, b - a, [(0, r), (l, rr)] if not be else [(0, r - be), (be, r), (l - be, rr), (l, rr - be)], m, n)


def bolt(p, d, r=.08, m='steel'): p = V(p); d = V(d).normalized(); rod(p - d * .02, p + d * r * .73, r, m, 6)


def pipe(pts, r, m, n=10, closed=False, colors=None, flat=1, up=None, mod=None, cap=True, vrep=1):
    "tube; r may be a list; flat squeezes it across `up`"
    pts = list(map(V, pts)); rows = []
    for i, p in enumerate(pts):
        w = (pts[(i + 1) % len(pts)] - pts[i - 1]).normalized() if closed or 0 < i < len(pts) - 1 else (pts[1] - pts[0] if not i else pts[-1] - pts[-2]).normalized()
        if up is not None: v = (V(up) - w * w.dot(up)).normalized(); u = v.cross(w)
        elif not i: u, v, w = frame(w)
        else: v = w.cross(u).normalized(); u = v.cross(w)
        q = r[i] if isinstance(r, (list, tuple)) else r; rows.append([p + q * (mod(i, j / n) if mod else 1) * (u * cos(tau * j / n) + v * flat * sin(tau * j / n)) for j in range(n)])
    join(rows, m, n, True, cap and not closed, closed, colors, vrep=vrep)


def ring(p, d, R, r, m, n=24, k=8, cols=None, rep=1, flat=1):
    u, v, w = frame(d); p = V(p); join([[p + w * r * flat * sin(tau * i / k) + (R + r * cos(tau * i / k)) * (u * cos(tau * j / n) + v * sin(tau * j / n)) for j in range(n)] for i in range(k + 1)], m, n, True, False, False, cols, True, rep)


def catmull(p, k=4):
    q = [V(a) for a in p]; n = len(q); o = []; g = lambda j: q[max(0, min(n - 1, j))]
    for i in range(n - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for j in range(k): t = j / k; o.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [q[-1]]


def smooth1(r, k=4): return [v.x for v in catmull([(a, 0, 0) for a in r], k)]


def slab(p, u, v, w, poly, h, m, be=0, smth=False, side=None):
    p = V(p); pts = [V((a, b)) for a, b in poly]; rows = []
    for z, e in ([(-h / 2, be), (-h / 2 + be, 0), (h / 2 - be, 0), (h / 2, be)] if be else [(-h / 2, 0), (h / 2, 0)]):
        row = []
        for i, a in enumerate(pts):
            t = (a - pts[i - 1]).normalized(); r = (pts[(i + 1) % len(pts)] - a).normalized(); q = t + r; x, y = a + e * V((-q.y, q.x)) / max(.25, 1 + t.dot(r)); row.append(p + u * x + v * y + w * z)
        rows.append(row)
    join(rows, m, len(poly), smth, colors=(lambda i, j: side) if side is not None else None)


def rect(a, b, r, k=3):
    a /= 2; b /= 2
    if not r: return [(-a, -b), (a, -b), (a, b), (-a, b)]
    return [(i * (a - r) + r * cos(t), j * (b - r) + r * sin(t)) for i, j, t0 in [(1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi), (1, -1, pi * 1.5)] for t in [t0 + pi / 2 * q / k for q in range(k + 1)]]


def box(p, sz, m, b=0, ax=(X, Y, Z), radius=0): a, c, h = sz; slab(p, *ax, rect(a, c, radius or b), h, m, b, radius > 0)


def sticker(p, d, w, h, m, disc=False, up=Z, sub=None):
    "flat picture, readable from the side d points to"
    d = V(d).normalized(); u = V(up).cross(d).normalized(); v = d.cross(u); p = V(p)
    poly = [(.5 * cos(tau * i / 28), .5 * sin(tau * i / 28)) for i in range(28)] if disc else rect(1, 1, .04, 2); i = len(G.vs); G.vs.extend([p + u * w * x + v * h * y for x, y in poly])
    G.sub = sub; face(list(range(i, len(G.vs))), m, [(x + .5, y + .5) for x, y in poly], False); G.sub = None


def grid(rows, m, uv=None, smooth=True, flip=False, colors=None):
    "open sheet from rows of points"
    b = len(G.vs); n = len(rows[0]); k = len(rows); G.vs.extend([V(p) for r in rows for p in r]); uv = uv or (lambda j, i: (i / (n - 1), j / (k - 1)))
    for j in range(k - 1):
        for i in range(n - 1):
            q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]; q = q[::-1] if flip else q; face([b + a * n + c for a, c in q], colors(j, i) if colors else m, [uv(a, c) for a, c in q], smooth)


def ball(p, r, m, n=16, k=9, ax=(X, Y, Z), colors=None):
    u, v, w = ax; a, b, h = r if isinstance(r, tuple) else (r, r, r)
    join([[V(p) + h * w * sin(t) + (a * u * cos(i * tau / n) + b * v * sin(i * tau / n)) * cos(t) for i in range(n)] for t in [pi * (j / k - .5) * .99 for j in range(k + 1)]], m, n, colors=colors)


def shell(p, r, m, a0, a1, n=24, k=7, ax=(X, Y, Z), thick=.05):
    "part of a ball between two heights (degrees), open, with thickness: lids, hoods, caps"
    u, v, w = ax; a, b, h = r; ts = [radians(a0 + (a1 - a0) * j / k) for j in range(k + 1)]; f = lambda t, q: [V(p) + (h - q) * w * sin(t) + ((a - q) * u * cos(i * tau / n) + (b - q) * v * sin(i * tau / n)) * cos(t) for i in range(n)]
    rows = [f(t, 0) for t in ts] + ([f(ts[-1], thick)] if a1 < 88 else []); join([f(ts[0], thick)] + rows, m, n, cap=False)


def soft(shapes, m, voxel=.16, smooth=6, colors=None, center=None, rep=1):
    """One smooth body out of overlapping balls and sausages. shapes: (centre, radii[, euler degrees]) or (a, b, ra, rb). colors(p, n) may pick another paint per face"""
    bm = bmesh.new()
    for s in shapes:
        if len(s) == 4:
            a, b, ra, rb = V(s[0]), V(s[1]), s[2], s[3]; k = max(2, int((b - a).length / min(ra, rb) * 2.2))
            for i in range(k + 1): t = i / k; bmesh.ops.create_icosphere(bm, subdivisions=2, radius=ra + (rb - ra) * t, matrix=Matrix.Translation(a.lerp(b, t)))
        else:
            r = s[1] if isinstance(s[1], tuple) else (s[1],) * 3; e = [radians(q) for q in s[2]] if len(s) > 2 else (0, 0, 0)
            bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1, matrix=Matrix.LocRotScale(V(s[0]), Euler(e), V(r)))
    me = bpy.data.meshes.new('soft'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('soft', me); bpy.context.scene.collection.objects.link(o)
    a = o.modifiers.new('r', 'REMESH'); a.mode = 'VOXEL'; a.voxel_size = voxel; a.use_smooth_shade = True; b = o.modifiers.new('s', 'SMOOTH'); b.factor = .5; b.iterations = smooth
    dg = bpy.context.evaluated_depsgraph_get(); e = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); vs = [v.co.copy() for v in e.vertices]; c = V(center) if center else sum(vs, O) / len(vs)
    z0, z1 = min(v.z for v in vs), max(v.z for v in vs); base = len(G.vs); G.vs.extend(vs)
    for f in e.polygons:
        uv = []
        for i in f.vertices: d = vs[i] - c; uv.append((tw(abs(atan2(d.x, -d.y)) / pi * rep + .02), .03 + .94 * (vs[i].z - z0) / (z1 - z0)))
        if max(q[0] for q in uv) - min(q[0] for q in uv) > .6: uv = [(.5, q[1]) for q in uv]
        face([base + i for i in f.vertices], colors(f.center, f.normal) if colors else m, uv)
    bpy.data.objects.remove(o); bpy.data.meshes.remove(me); bpy.data.meshes.remove(e)


def spring(a, b, R, r, turns, m, n=8, step=14):
    a, b = V(a), V(b); u, v, w = frame(b - a); L = (b - a).length; k = int(turns * step)
    pipe([a + w * (r + (L - 2 * r) * i / k) + R * (u * cos(tau * i / step) + v * sin(tau * i / step)) for i in range(k + 1)], r, m, n)


def starpoly(R, r, k=5): return [((R if i % 2 == 0 else r) * sin(-pi * i / k), (R if i % 2 == 0 else r) * cos(pi * i / k)) for i in range(2 * k)]


def ik(s, h, l1, l2, pole):
    "elbow position for a shoulder, a hand and two lengths, bent towards pole"
    s, h = V(s), V(h); d = h - s; L = min(d.length, (l1 + l2) * .999); w = d.normalized(); a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); q = V(pole) - s; q = (q - w * q.dot(w)).normalized(); return s + w * a + q * sqrt(max(0, l1 * l1 - a * a))


def tree():
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons(G.vs, G.fs)


def onto(pts, off=0., t=None):
    "lay points on the surface built so far"
    t = t or tree(); r = []
    for p in pts: c, n, _, _ = t.find_nearest(V(p)); r.append(c + n * off)
    return r


def words(text, size, depth, m, resolution=1, printed=False):
    "raised letters in the game's own font, middle at the origin, readable from -Y. printed: only fronts and sides, for letters that lie on something. Returns their width"
    c = bpy.data.curves.new('t', 'FONT'); c.body = text; c.font = bpy.data.fonts.load(FONT, check_existing=True); c.size = size; c.extrude = depth / 2; c.bevel_depth = 0 if printed else depth * .12; c.bevel_resolution = 0; c.resolution_u = resolution; c.align_x = 'CENTER'; c.align_y = 'CENTER'
    o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); b = len(G.vs)
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; cy = (min(ys) + max(ys)) / 2; G.vs.extend([V((v.co.x, -v.co.z, v.co.y - cy)) for v in me.vertices]); w = max(xs) - min(xs)
    for f in me.polygons:
        if printed and f.normal.z < -.5: continue
        face([b + i for i in f.vertices], m, [((me.vertices[i].co.x - min(xs)) / w, .5 + (me.vertices[i].co.y - cy) / w) for i in f.vertices], False)
    bpy.data.objects.remove(o); bpy.data.curves.remove(c); bpy.data.meshes.remove(me); return w


def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
