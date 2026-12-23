"""Shared tools: carved and painted meshes, skeletons and clips. Z is up, the front is -Y. Grown out of the kit of map-dam/pieces/breaking-wave."""
import math
import os
import random
import sys
from math import cos, pi, radians, sin, tau

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector as V
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); ART = os.path.normpath(os.path.join(ROOT, '..', '..', '..'))
FPS = 30; X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
# the map's own jade, and its white with a cool shade in the creases
FOAM, FOAM_LOW, FOAM_DEEP = 'fbfffd', 'b2e8e2', '4db9b5'
JADE_LOW, JADE, JADE_TOP = '08777f', '1faea4', '3fe0bd'


def rgb(h): return np.array([(q / 255) ** 2.2 for q in bytes.fromhex(h)])
def mix(a, b, t): a, b = (rgb(q) if isinstance(q, str) else q for q in (a, b)); t = np.clip(np.asarray(t, float), 0, 1)[..., None]; return a * (1 - t) + b * t
def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)


def material(name, rough):
    """Like the map's own materials: the paint is in the points, in a layer called Dye."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_backface_culling = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = rough
    c = m.node_tree.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Dye'; c.location = (-300, 200); m.node_tree.links.new(c.outputs[0], p.inputs['Base Color']); return m
def foam_mat(): return material('Storm foam', .62)
def water_mat(): return material('Storm water', .2)
def toy_mat(): return material('Storm paint', .42)
def soft_mat(): return material('Storm cloud', .85)


# ---------------------------------------------------------------- shapes as arrays: points, faces, colours
_ico = {}
def ico(n):
    if n not in _ico:
        import bmesh
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=n, radius=1); b.verts.ensure_lookup_table()
        _ico[n] = np.array([v.co[:] for v in b.verts]), np.array([[v.index for v in f.verts] for f in b.faces]); b.free()
    return _ico[n]


class Shape:
    """Triangles with a colour per point."""
    def __init__(s, v=None, f=None, c=None): s.v = np.zeros((0, 3)) if v is None else np.asarray(v, float); s.f = np.zeros((0, 3), int) if f is None else np.asarray(f, int); s.c = np.ones((len(s.v), 3)) if c is None else np.broadcast_to(np.asarray(c, float), (len(s.v), 3)).copy()
    def add(s, *others):
        for o in others: s.f = np.vstack([s.f, o.f + len(s.v)]); s.v = np.vstack([s.v, o.v]); s.c = np.vstack([s.c, o.c])
        return s
    def move(s, m):
        m = np.array(m if isinstance(m, Matrix) else Matrix.Translation(V(m))); s.v = s.v @ m[:3, :3].T + m[:3, 3]
        if np.linalg.det(m[:3, :3]) < 0: s.f = s.f[:, ::-1]
        return s
    def copy(s): return Shape(s.v.copy(), s.f.copy(), s.c.copy())
    def paint(s, c): s.c[:] = rgb(c) if isinstance(c, str) else c; return s
    def mesh(s, name):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v.tolist(), [], s.f.tolist()); me.update(); return me
    def normals(s):
        t = s.v[s.f]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); out = np.zeros_like(s.v)
        for k in range(3): np.add.at(out, s.f[:, k], n)
        return out / np.maximum(1e-9, np.linalg.norm(out, axis=1))[:, None]


def through(shape, *mods):
    """Runs a shape through Blender's modifiers: (type, settings)."""
    me = shape.mesh('t'); o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o)
    for kind, how in mods:
        m = o.modifiers.new('m', kind)
        for k, v in how.items(): setattr(m, k, v)
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); q = e.to_mesh(); q.calc_loop_triangles(); out = Shape([v.co[:] for v in q.vertices], [t.vertices[:] for t in q.loop_triangles]); e.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return out


def sculpt(shape, voxel, faces, soft=0, after=0):
    """Melts overlapping shapes into one skin and thins it to a number of triangles."""
    q = through(shape, ('REMESH', dict(mode='VOXEL', voxel_size=voxel, use_smooth_shade=True)), *([('SMOOTH', dict(factor=.5, iterations=soft))] if soft else []))
    if len(q.f) > faces: q = through(q, ('DECIMATE', dict(ratio=faces / len(q.f))))
    _, back, n = np.unique(np.sort(q.f, 1), axis=0, return_inverse=True, return_counts=True); q.f = q.f[n[back.ravel()] == 1]      # thinning can leave two faces on the same points
    used, f = np.unique(q.f, return_inverse=True); q = Shape(q.v[used], f.reshape(-1, 3))
    if after:                                # takes the points off that thinning leaves behind, without shrinking
        e = np.vstack([q.f[:, [0, 1]], q.f[:, [1, 2]], q.f[:, [2, 0]]]); e = np.vstack([e, e[:, ::-1]]); n = np.maximum(1, np.bincount(e[:, 0], minlength=len(q.v)))[:, None]
        for k in (.6, -.52) * after: m = np.zeros_like(q.v); np.add.at(m, e[:, 0], q.v[e[:, 1]]); q.v = q.v + k * (m / n - q.v)
    return q


def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def capsule(P, a, b, r0, r1=None): a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - a - t[..., None] * d, axis=-1) - (r0 + ((r1 if r1 is not None else r0) - r0) * t)
def blob(P, c, r): q = (P - np.array(c, float)) / np.array(r if isinstance(r, tuple) else (r,) * 3, float); n = np.linalg.norm(q, axis=-1); return (n - 1) * min(r if isinstance(r, tuple) else (r,))


def carve(fn, lo, hi, step, faces, soft=2):
    """A skin where fn(points) is 0, negative inside, thinned to a number of triangles."""
    from skimage.measure import marching_cubes
    ax = [np.arange(a - step, b + 2 * step, step) for a, b in zip(lo, hi)]; D = fn(np.stack(np.meshgrid(*ax, indexing='ij'), -1)); v, f, _, _ = marching_cubes(D, 0); s = Shape(v * step + [a[0] for a in ax], f)
    n = s.normals(); far = s.v - s.v.mean(0)
    if (n * far).sum(1).mean() < 0: s.f = s.f[:, ::-1]
    s = through(s, *([('SMOOTH', dict(factor=.5, iterations=soft))] if soft else []), *([('DECIMATE', dict(ratio=faces / len(f)))] if faces < len(f) else [])); _, back, k = np.unique(np.sort(s.f, 1), axis=0, return_inverse=True, return_counts=True); s.f = s.f[k[back.ravel()] == 1]; return s


_rays = None
def shade(s, reach, others=None):
    """0 in deep creases, 1 on open tops."""
    global _rays
    if _rays is None: i = np.arange(28) + .5; a = tau * i * .618034; r = np.sqrt(i / 28); _rays = np.c_[r * np.cos(a), r * np.sin(a), np.sqrt(1 - r * r)]
    full = Shape().add(s, *(others or [])); tree = BVHTree.FromPolygons(full.v.tolist(), full.f.tolist()); out = np.empty(len(s.v))
    for i, (p, n) in enumerate(zip(s.v, s.normals())):
        n = V(n); m = np.array((n.to_track_quat('Z', 'Y')).to_matrix()); o = V(p) + n * reach * .02; free = 0.
        for d in _rays @ m.T: h = tree.ray_cast(o, V(d), reach)[3]; free += 1 if h is None else (h / reach) ** 1.5
        out[i] = free / len(_rays)
    return out


def froth_paint(s, reach, others=None, inner=0):
    """White tops, a cool shade lower down, sea green only in the deepest creases. inner: how thick a clump is, its lower side is cooler."""
    a = shade(s, reach, others); top = np.percentile(a, 80); a = 1 - (top - a) / max(.4, top - np.percentile(a, 2))
    if inner: a = a - .38 * np.clip(.15 - s.v[:, 2] / inner, 0, 1)
    s.c = mix(mix(FOAM_DEEP, FOAM_LOW, a / .36), FOAM, (a - .36) / .46); return s


def ball(p, r, n=2, turn=0):
    v, f = ico(n); r = (r,) * 3 if isinstance(r, (int, float)) else r; v = v * r
    if turn: v = v @ np.array(Matrix.Rotation(turn, 3, 'Z')).T
    return Shape(v + np.array(p[:]), f)


def loft(rings, close=True, caps=True):
    """Skin over rings of points with equal counts."""
    n = len(rings[0]); v = [tuple(p) for r in rings for p in r]; f = []
    for k in range(len(rings) - 1):
        for j in range(n if close else n - 1): a, b = k * n + j, k * n + (j + 1) % n; f += [(a, b, b + n), (a, b + n, a + n)]
    if caps and close:
        for k, flip in ((0, 1), (len(rings) - 1, 0)):
            m = len(v); v.append(tuple(np.mean([tuple(p) for p in rings[k]], axis=0)))
            for j in range(n): t = (m, k * n + j, k * n + (j + 1) % n); f.append(t[::-1] if flip else t)
    return Shape(v, f)


def frames(path, up=None):
    """Directions along a path that don't twist."""
    P = [V(p) for p in path]; T = [(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized() for i in range(len(P))]; u = T[0].cross(up or (X if abs(T[0].x) < .8 else Z)).normalized(); out = []
    for t in T: u = (u - t * u.dot(t)).normalized(); out.append((u, t.cross(u)))
    return P, T, out


def tube(path, radii, n=10, up=None, flat=1.):
    P, T, F = frames(path, up); radii = [radii] * len(P) if isinstance(radii, (int, float)) else radii
    return loft([[p + u * cos(tau * j / n) * r + w * sin(tau * j / n) * r * flat for j in range(n)] for p, r, (u, w) in zip(P, radii, F)])


def smooth(points, k=8, closed=False):
    """A soft curve through points of any length."""
    P = np.array(points, float); n = len(P); out = []
    for i in range(n if closed else n - 1):
        a, b, c, d = (P[(i + q) % n] if closed else P[min(max(i + q, 0), n - 1)] for q in (-1, 0, 1, 2))
        for t in np.arange(k) / k: out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed: out.append(P[-1])
    return np.array(out)


# ---------------------------------------------------------------- objects, skeletons, clips
class Piece:
    """Collects shapes by material and bone, then becomes one mesh."""
    def __init__(p, name): p.name = name; p.parts = []
    def add(p, shape, mat, bone='root', flat=False): p.parts.append((shape, mat, bone, flat)); return p
    def tris(p): return sum(len(s.f) for s, *_ in p.parts)
    def build(p, rig=None, name=None):
        all_ = Shape().add(*[s for s, *_ in p.parts]); me = all_.mesh(name or p.name); mats = []
        for _, m, _, _ in p.parts:
            if m not in mats: mats.append(m); me.materials.append(m)
        me.polygons.foreach_set('material_index', np.concatenate([np.full(len(s.f), mats.index(m)) for s, m, *_ in p.parts]).astype(np.int32)); me.polygons.foreach_set('use_smooth', np.concatenate([np.full(len(s.f), not fl) for s, _, _, fl in p.parts]))
        a = me.color_attributes.new('Dye', 'BYTE_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.clip(all_.c, 0, 1), np.ones(len(all_.v))].astype(np.float32).ravel()); me.update(); assert not me.validate(verbose=True), p.name
        o = bpy.data.objects.new(name or p.name, me); bpy.context.scene.collection.objects.link(o)
        if rig:
            k = 0; groups = {}
            for s, _, bone, _ in p.parts:       # one bone, or {bone: weight of every point}
                for b, w in (bone if isinstance(bone, dict) else {bone: np.ones(len(s.v))}).items(): groups.setdefault(b, []).append((np.arange(k, k + len(s.v)), w))
                k += len(s.v)
            for b, q in groups.items():
                assert b in rig.data.bones, b; g = o.vertex_groups.new(name=b); idx = np.concatenate([a for a, _ in q]); w = np.round(np.concatenate([a for _, a in q]), 3)
                for u in np.unique(w[w > .004]): g.add(idx[w == u].tolist(), float(u), 'REPLACE')
            o.parent = rig; m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig
        return o


def skeleton(name, bones):
    """bones: name -> (place, parent). Every bone points along +Y, so its axes are the world's."""
    a = bpy.data.armatures.new(name); o = bpy.data.objects.new(name, a); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT')
    for n, (p, parent) in bones.items():
        b = a.edit_bones.new(n); b.head = p; b.tail = V(p) + Y * .6; b.roll = 0
        if parent: b.parent = a.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    for b in o.pose.bones: b.rotation_mode = 'QUATERNION'
    return o


def clip(rig, name, last, pose, loop=True, step=1):
    """pose(frame from 0) -> {bone: (offset, quaternion, scale)}, in the axes of the world. A loop of 72 has 73 keys, the last like the first."""
    act = bpy.data.actions.new(name); act.use_fake_user = True; ad = rig.animation_data_create(); ad.action = act; before = {}
    for f in list(range(0, last, step)) + [last]:
        P = pose(0 if loop and f == last else f)
        for b in rig.pose.bones:
            o, q, s = P.get(b.name, ((0, 0, 0), Quaternion(), 1.)); R = b.bone.matrix_local.to_3x3(); b.location = R.inverted() @ V(o); r = R.to_quaternion(); q = r.inverted() @ q @ r
            if b.name in before and before[b.name].dot(q) < 0: q.negate()
            before[b.name] = q.copy(); b.rotation_quaternion = q; b.scale = s if isinstance(s, (tuple, list)) else (s,) * 3
            for path in ('location', 'rotation_quaternion', 'scale'): b.keyframe_insert(path, frame=f + 1)
    act.frame_range = (1, last + 1); act.use_frame_range = True; act.use_cyclic = loop
    t = ad.nla_tracks.new(); t.name = name; st = t.strips.new(name, 1, act); st.name = name; t.mute = True; ad.action = None
    for b in rig.pose.bones: b.matrix_basis = Matrix()
    return act


def play(rig, name, frame):
    """Holds a clip at a frame counted from 1."""
    ad = rig.animation_data; act = next(s.action for t in ad.nla_tracks for s in t.strips if s.name == name); ad.action = act
    if act.slots: ad.action_slot = act.slots[0]
    for t in ad.nla_tracks: t.mute = True
    bpy.context.scene.frame_set(int(frame), subframe=frame - int(frame)); bpy.context.view_layer.update()


# ---------------------------------------------------------------- lettering and things that lie on a surface
def letters(text, high, deep=.12, lod=0):
    """Real geometry in the game's own font, middle at 0. x runs to the right, z up, the front is -Y."""
    c = bpy.data.curves.new('t', 'FONT'); c.body = text; f = bpy.data.fonts.load(os.path.join(ART, 'screens', 'fonts', 'BowlbyOne-Regular.ttf'), check_existing=True); c.font = f; c.size = 1; c.resolution_u = 2 if lod == 0 else 1; c.extrude = .5; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); m.calc_loop_triangles(); v = np.array([q.co[:] for q in m.vertices]); t = np.array([q.vertices[:] for q in m.loop_triangles]); e.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.curves.remove(c); bpy.data.fonts.remove(f)
    k = high / np.ptp(v[:, 1]); v[:, :2] -= (v[:, :2].max(0) + v[:, :2].min(0)) / 2; t = t[~(v[t][:, :, 2] < 0).all(1)] if lod < 2 else t[(v[t][:, :, 2] > 0).all(1)]      # nobody sees their backs
    use, t = np.unique(t, return_inverse=True); v = v[use]; return Shape(np.c_[v[:, 0] * k, -v[:, 2] * deep, v[:, 1] * k], t.reshape(-1, 3))


def bend(s, fn): s.v = np.array([tuple(fn(*p)) for p in s.v]); return s


class Skin:
    """Lays outlines on a sculpted surface, looking along +Y."""
    def __init__(k, shape): k.t = BVHTree.FromPolygons(shape.v.tolist(), shape.f.tolist())
    def at(k, x, z, off=0.):
        for _ in range(40):
            p, n, _, _ = k.t.ray_cast(V((x, -50, z)), Y)
            if p: return p + n * off
            x *= .97
        raise ValueError('nothing there')
    def patch(k, outline, off, colour, rings=5):
        """A filled outline of (x, z) points, a little above the surface, its rim on it."""
        c = np.mean(outline, axis=0); R = [[k.at(*(c + (np.array(q) - c) * t), off if t < 1 else -.02) for q in outline] for t in (1., .97, *[1 - (i + 1) / rings for i in range(rings - 1)], .02)]; s = loft(R, True, False); n = s.normals()
        if n[:, 1].mean() > 0: s.f = s.f[:, ::-1]
        return s.paint(colour)
    def line(k, pts, r, colour, off=0., n=7): P = [k.at(*q, off) for q in pts]; return tube(P, r, n).paint(colour)
