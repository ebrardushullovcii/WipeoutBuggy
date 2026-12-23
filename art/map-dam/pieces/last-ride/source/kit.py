"""Modelling tools for the last ride: chunky shapes painted into the points (colour layer Dye, no textures), each point tied to a bone.

The shapes themselves come from Redwater's brush.py, which is only read. Metres, Z up, fronts face -Y."""
import importlib.util
import os
import sys

import bpy
import bmesh
import numpy as np
from math import *
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE); ART = os.path.normpath(os.path.join(HOME, '..', '..', '..'))
FONT = os.path.join(ART, 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
_s = importlib.util.spec_from_file_location('brush', os.path.join(ART, 'map-redwater', 'look', 'brush.py')); brush = importlib.util.module_from_spec(_s); _s.loader.exec_module(brush)
from_brush = ('X', 'Y', 'Z', 'rgb', 'mix', 'rot', 'at')
X, Y, Z, rgb, mix, rot, at = (getattr(brush, n) for n in from_brush)
FRONT = rot('X', 90)                                    # stands a flat drawing up, facing -Y
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
ease = lambda x: clamp(x) ** 2 * (3 - 2 * clamp(x))
scale = lambda x, y=None, z=None: Matrix.Diagonal((x, x if y is None else y, x if z is None else z, 1))
about = lambda p, M: Matrix.Translation(V(p)) @ M @ Matrix.Translation(-V(p))

# the dam's palette from ../README.md, plus the king's own seahorse orange and bath-plug pink
CREAM, STEEL, ORANGE, TEAL, YELLOW, RUST, WOOD = 'fff1d8', '31566b', 'ff7a2f', '2f8f8a', 'ffc93a', 'a8552f', 'c99f6d'
INK, WHITE, PINK, SEAHORSE, GOLD, RED, FOAM = '16263a', 'fbfaf4', 'f2467f', 'ff8f2e', 'f7b21c', 'd8322f', 'f4fbfa'
PAINT, RUBBER, LAMP = 0, 1, 2


def materials():
    """The dam's painted materials without their noise, because the noise would crawl over anything that moves."""
    return [brush.painted('Ride paint', 0, .5), brush.painted('Ride rubber', 0, .24), brush.painted('Ride lamp', 0, .3, 2.2)]


class Batch(brush.Batch):
    """Remembers for every point its bone, and for every face its material and how small a detail it belongs to."""
    def __init__(s, seed=1):
        super().__init__(seed); s.w = []; s.mat = []; s.size = []; s.bone = 'root'; s.m = PAINT; s.d = 0; s.count = {}; s.lit = []; s.even = False; s.level = 0
    def add(s, pts, faces, col, smooth=False, M=None, jit=.012, middle=None):
        n, k = len(s.v), len(s.f); super().add(pts, faces, col, smooth, M, jit, middle)
        if M is not None and M.determinant() < 0: s.f[k:] = [f[::-1] for f in s.f[k:]]; s.c[k:] = [c[::-1] for c in s.c[k:]]                    # mirrored pieces keep their front outside
        s.w += [s.bone(p) if callable(s.bone) else {s.bone: 1.} for p in s.v[n:]]; s.mat += [s.m] * (len(s.f) - k); s.size += [s.d] * (len(s.f) - k); s.lit += [s.even] * (len(s.f) - k); f = sys._getframe(1)
        while f.f_code.co_filename == __file__: f = f.f_back
        s.count[f.f_lineno] = s.count.get(f.f_lineno, 0) + sum(len(q) - 2 for q in s.f[k:])
    def ball(s, p, r, col, n=16, m=10, M=None):
        """Ellipsoid. r: one radius or three."""
        r = (r,) * 3 if isinstance(r, (int, float)) else r
        P = [(0, 0, -1)] + [(sin(pi * j / m) * cos(tau * i / n), sin(pi * j / m) * sin(tau * i / n), -cos(pi * j / m)) for j in range(1, m) for i in range(n)] + [(0, 0, 1)]; e = len(P) - 1
        F = [[0, 1 + (i + 1) % n, 1 + i] for i in range(n)] + [[1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j + 1) * n + (i + 1) % n, 1 + (j + 1) * n + i] for j in range(m - 2) for i in range(n)] + [[e, 1 + (m - 2) * n + i, 1 + (m - 2) * n + (i + 1) % n] for i in range(n)]
        K = Matrix.Translation(V(p)) @ Matrix.Diagonal((*r, 1)); s.add([K @ V(q) for q in P], F, col, True, M)
    def eye(s, p, r, look, iris='2aa6a0', n=20, lid=None, tilt=0., drop=.0, M=None):
        """A cartoon eye: rings of colour round the direction it looks in, two highlights, and a lid like a cap. drop: how far the lid comes down, tilt: degrees."""
        q = V(look).to_track_quat('Z', 'Y').to_matrix().to_4x4(); K = (M or Matrix()) @ Matrix.Translation(V(p)) @ q; dark = mix(iris, '081420', .55); lit = mix(iris, 'ffffff', .35)
        A = [0, 15, 24, 32, 38, 41, 60, 90, 125, 180]; C = ['0b1220', '0b1220', lit, iris, dark, WHITE, WHITE, WHITE, 'e6ebe8']
        P = [(r * sin(radians(a)) * cos(tau * i / n), r * sin(radians(a)) * sin(tau * i / n), r * cos(radians(a))) for a in A[1:-1] for i in range(n)] + [(0, 0, r), (0, 0, -r)]; F = [[len(P) - 2, i, (i + 1) % n] for i in range(n)]; c = [C[0]] * n
        for j in range(len(A) - 3): F += [[j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n] for i in range(n)]; c += [C[j + 1]] * n
        j = (len(A) - 3) * n; F += [[len(P) - 1, j + (i + 1) % n, j + i] for i in range(n)]; c += [C[-1]] * n; s.add(P, F, c, True, K, 0)
        g = lambda a, b: V((sin(radians(a)) * cos(radians(b)), sin(radians(a)) * sin(radians(b)), cos(radians(a))))
        W = K.to_3x3().inverted() @ Z; up = degrees(atan2(W.y, W.x)); d, s.d = s.d, 1
        s.ball(g(21, up - 42) * r * .97, r * .17, 'ffffff', 10, 6, K); s.ball(g(25, up + 150) * r * .98, r * .08, 'ffffff', 8, 5, K); s.d = d
        if lid:                                         # a cap round the eye's own upward direction, cut off by a plane that comes down over the front
            R = 1.075 * r; U = (W - Z * W.z).normalized(); S_ = U.cross(Z); T_ = Matrix((S_, U, Z)).transposed().to_4x4() @ rot('Z', tilt) @ rot('X', -90 - drop); m = 5
            P = [(R * sin(pi / 2 * j / m) * cos(tau * i / n), R * sin(pi / 2 * j / m) * sin(tau * i / n), R * cos(pi / 2 * j / m)) for j in range(1, m + 1) for i in range(n)] + [(0, 0, R)]; e = len(P); P += [(r * .96 * cos(tau * i / n), r * .96 * sin(tau * i / n), -.02 * r) for i in range(n)]
            F = [[e - 1, i, (i + 1) % n] for i in range(n)] + [[j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n] for j in range(m - 1) for i in range(n)] + [[(m - 1) * n + i, e + i, e + (i + 1) % n, (m - 1) * n + (i + 1) % n] for i in range(n)]
            s.add(P, F, lid, True, K @ T_ @ rot('X', 0), 0)
    def torus(s, R, r, col, M=None, n=48, m=14, a0=0., a1=360., wob=None, cap=False):
        """A ring round the Z of M. col(a, b): a goes round the ring, b round the tube, 0 outside, 90 up. wob(a, b): scales the tube."""
        full = a1 - a0 >= 360; k = n if full else n + 1; P = []
        for i in range(k):
            a = radians(a0 + (a1 - a0) * i / n)
            for j in range(m): b = tau * j / m; q = r * (wob(degrees(a), degrees(b)) if wob else 1); P.append(((R + q * cos(b)) * cos(a), (R + q * cos(b)) * sin(a), q * sin(b)))
        F, C = [], []
        for i in range(n):
            for j in range(m): F.append([i * m + j, ((i + 1) % k) * m + j, ((i + 1) % k) * m + (j + 1) % m, i * m + (j + 1) % m]); C.append(col(a0 + (a1 - a0) * (i + .5) / n, 360 * (j + .5) / m) if callable(col) else col)
        s.add(P, F, C, True, M, .006)
        if cap and not full:
            for e in (0, n): f = list(range(e * m, e * m + m)); s.add(P, [f[::-1] if not e else f], col(a0 if not e else a1, 90) if callable(col) else col, False, M)
    def letters(s, word, size, col, place, depth=.05, cuts=(), space=1.03, res=2, edge=None, line=.95, fit=None):
        """Letters of the game's own font as real geometry. place: a matrix, or a function of (x along the line, y up, z out of the surface). cuts: heights where the letters may bend. fit: widest and highest the line may get, instead of size."""
        cu = bpy.data.curves.new('t', 'FONT'); cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.body = word; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = depth / 2; cu.resolution_u = res; cu.space_character = space; cu.space_line = line
        o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
        g = bmesh.new(); g.from_mesh(me); bpy.data.meshes.remove(me); bmesh.ops.remove_doubles(g, verts=g.verts, dist=size * .004)
        bmesh.ops.delete(g, geom=[f for f in g.faces if f.normal.z < -.9], context='FACES_ONLY')                  # nobody sees the backs
        bmesh.ops.dissolve_limit(g, angle_limit=radians(5), verts=g.verts, edges=g.edges, delimit={'NORMAL'})
        for x in cuts if isinstance(cuts, (list, tuple)) else (): bmesh.ops.bisect_plane(g, geom=g.verts[:] + g.edges[:] + g.faces[:], dist=1e-5, plane_co=(0, x * size, 0), plane_no=(0, 1, 0))
        bmesh.ops.triangulate(g, faces=g.faces); g.verts.index_update(); P = [v.co.copy() for v in g.verts]; F = [[v.index for v in f.verts] for f in g.faces]; C = [col if f.normal.z > .5 else (edge or mix(col, '000000', .35)) for f in g.faces]; g.free()
        if fit: a, c = [[q(p[i] for p in P) for q in (min, max)] for i in (0, 1)]; k = min(fit[0] / (a[1] - a[0]), fit[1] / (c[1] - c[0])); P = [V(((p.x - sum(a) / 2) * k, (p.y - sum(c) / 2) * min(k * 1.25, fit[1] / (c[1] - c[0])), p.z)) for p in P]
        if callable(place) and not isinstance(place, Matrix): P = [place(p.x, p.y, p.z) for p in P]; place = None
        s.even = True; s.add(P, F, C, False, place, 0); s.even = False                                       # print stays evenly coloured
    def sculpt(s, blobs, col, voxel=.06, smooth=6, faces=1500, M=None, factor=.5):
        """Melts balls and rounded bars into one soft skin. blobs: (centre, radius or three, matrix or None) or (start, end, radius, radius)."""
        t = brush.Batch()
        for q in blobs:
            if len(q) == 3 or len(q) == 2:
                b = Batch(); r = q[1]; b.ball((0, 0, 0), r, WHITE, 20, 12, Matrix.Translation(V(q[0])) @ ((q[2] if len(q) > 2 else None) or Matrix())); t.add(b.v, b.f, WHITE)
            else:
                a, c, r0, r1 = V(q[0]), V(q[1]), q[2], q[3]; n = max(2, int((c - a).length / (.3 * min(r0, r1))) + 1)
                for i in range(n + 1): k = i / n; b = Batch(); b.ball(a.lerp(c, k), r0 + (r1 - r0) * k, WHITE, 14, 8); t.add(b.v, b.f, WHITE)
        me = bpy.data.meshes.new('s'); me.from_pydata(t.v, [], t.f); o = bpy.data.objects.new('s', me); bpy.context.scene.collection.objects.link(o)
        r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel; r.use_smooth_shade = True; r = o.modifiers.new('s', 'SMOOTH'); r.factor = factor; r.iterations = smooth
        bpy.context.view_layer.update(); n = len(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons) * 2; r = o.modifiers.new('d', 'DECIMATE'); r.ratio = min(1, faces / max(1, n)); bpy.context.view_layer.update()
        e = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); P = [v.co.copy() for v in e.vertices]; F = [list(p.vertices) for p in e.polygons]; bpy.data.objects.remove(o); bpy.data.meshes.remove(me); bpy.data.meshes.remove(e)
        s.add(P, F, col, True, M, 0)
    def merge(s, o, M=None):
        """Takes over everything from another batch."""
        n = len(s.v); m = -1 if M and M.determinant() < 0 else 1; s.v += [M @ p for p in o.v] if M else o.v; s.f += [tuple(n + i for i in f)[::m] for f in o.f]; s.c += [c[::m] for c in o.c]; s.sm += o.sm; s.w += o.w; s.mat += o.mat; s.size += o.size; s.lit += o.lit
    def soften(s, dark=.42, reach=1.1, rays=28, ground=None):
        """Painted contact shadow: every corner is darkened by what stands close to it."""
        T = [t for f in s.f for t in ((f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1))]; tree = BVHTree.FromPolygons(s.v, T); N = [V() for _ in s.v]; fn = []
        for f in s.f:
            n = V()
            for a, b in zip(f, f[1:] + f[:1]): p, q = s.v[a], s.v[b]; n += V(((p.y - q.y) * (p.z + q.z), (p.z - q.z) * (p.x + q.x), (p.x - q.x) * (p.y + q.y)))
            n = n.normalized(); fn.append(n)
            for i in f: N[i] += n
        g = pi * (3 - sqrt(5)); D = [(sqrt((i + .5) / rays) * cos(g * i), sqrt((i + .5) / rays) * sin(g * i), sqrt(1 - (i + .5) / rays)) for i in range(rays)]; seen = {}
        for k, f in enumerate(s.f):
            if s.mat[k] == LAMP or s.lit[k]: continue
            for j, i in enumerate(f):
                n = N[i].normalized() if s.sm[k] and N[i].length > .01 else fn[k]; key = (i, round(n.x, 1), round(n.y, 1), round(n.z, 1))
                if key not in seen:
                    t = n.orthogonal().normalized(); b = n.cross(t); o = s.v[i] + n * .012 + (sum((s.v[q] for q in f), V()) / len(f) - s.v[i]) * .04; hit = 0.
                    for x, y, z in D:
                        q = tree.ray_cast(o, t * x + b * y + n * z, reach)
                        if q[0] is not None: hit += 1 - .6 * q[3] / reach
                    seen[key] = 1 - hit / rays
                a = dark + (1 - dark) * seen[key] ** .9; c = np.array(s.c[k][j]); s.c[k][j] = c * (a + (1 - a) * np.array((.10, .0, .12)) * (1 - c))     # shadows turn a little violet, never grey
    def object(s, name, mats, rig=None, level=0, share=1., target=None):
        """level drops small details: 1 keeps d 0 and 1, 2 keeps only d 0. d -1 is never thinned out. target: triangles for a lighter version."""
        keep = [i for i in range(len(s.f)) if s.size[i] <= 2 - level]; used = sorted({q for i in keep for q in s.f[i]}); to = {q: i for i, q in enumerate(used)}
        me = bpy.data.meshes.new(name); me.from_pydata([s.v[q] for q in used], [], [[to[q] for q in s.f[i]] for i in keep]); [me.materials.append(m) for m in mats]
        me.polygons.foreach_set('use_smooth', [s.sm[i] for i in keep]); me.polygons.foreach_set('material_index', [s.mat[i] for i in keep])
        a = me.color_attributes.new(name='Dye', type='BYTE_COLOR', domain='CORNER'); c = np.ones((len(me.loops), 4), 'f'); c[:, :3] = np.clip(np.concatenate([np.array(s.c[i]) for i in keep]), 0, 1) ** 2.2; a.data.foreach_set('color', c.ravel()); me.color_attributes.active_color = a; me.color_attributes.render_color_index = 0; me.update()
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        if rig:
            G = {}
            for i, q in enumerate(used):
                for b, w in s.w[q].items():
                    if w > .002: (G.get(b) or G.setdefault(b, o.vertex_groups.new(name=b))).add([i], w, 'REPLACE')
        if target:
            # Boards, signs and slates are thin boxes: thinned out like the rest they lose a side. The largest stay whole, for up to 45% of the triangles
            root = list(range(len(used)))
            def top(x):
                while root[x] != x: root[x] = root[root[x]]; x = root[x]
                return x
            for p in me.polygons:
                for q in p.vertices[1:]: root[top(q)] = top(p.vertices[0])
            parts = {}; [parts.setdefault(top(p.vertices[0]), []).append(p.index) for p in me.polygons]; cost = lambda P: sum(len(me.polygons[i].vertices) - 2 for i in P); whole = {j for j, i in enumerate(keep) if s.size[i] < 0}; held = cost(whole); left = max(0, .45 * target - held); room = left
            for P in sorted((P for P in parts.values() if cost(P) <= 80 and P[0] not in whole), key=lambda P: -sum(me.polygons[i].area for i in P)):
                if cost(P) <= left: left -= cost(P); whole |= set(P)
            rest = 0; lost = set()                      # crumbs too small for so few triangles go, or everything melts into shards
            for P in sorted((P for P in parts.values() if P[0] not in whole), key=lambda P: -sum(me.polygons[i].area for i in P)):
                rest += cost(P)
                if rest > 9 * target: lost |= set(P)
            half = o.copy(); half.data = me.copy(); bpy.context.scene.collection.objects.link(half); fixed = held + room - left
            for q, gone in ((o, whole | lost), (half, set(range(len(me.polygons))) - whole)): m = bmesh.new(); m.from_mesh(q.data); m.faces.ensure_lookup_table(); bmesh.ops.delete(m, geom=[m.faces[i] for i in gone], context='FACES'); m.to_mesh(q.data); m.free()
            m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1., (target - fixed) / max(1, tris(o))); m.use_collapse_triangulate = True; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); o.modifiers.clear(); o.data = new; bpy.data.meshes.remove(me)
            old = half.data
            with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o, half], selected_editable_objects=[o, half]): bpy.ops.object.join()
            bpy.data.meshes.remove(old) if not old.users else None; new.name = name; k = new.color_attributes.get('Dye'); new.color_attributes.active_color = k; new.color_attributes.render_color_index = 0
        if rig: o.parent = rig; o.modifiers.new('rig', 'ARMATURE').object = rig
        return o


def tris(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)


def armature(name, bones):
    """bones: {name: (place, parent)}. All bones point up, so nothing gets sheared."""
    a = bpy.data.armatures.new(name); o = bpy.data.objects.new(name, a); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT')
    for n, (p, q) in bones.items(): b = a.edit_bones.new(n); b.head = V(p); b.tail = V(p) + Z * .4; b.parent = a.edit_bones[q] if q else None
    bpy.ops.object.mode_set(mode='OBJECT')
    for p in o.pose.bones: p.rotation_mode = 'QUATERNION'
    return o


def move(rig, name, M=None, turn=None, size=None, shift=None):
    """Turns, sizes and shifts a bone round its own place, in the axes of the model."""
    p = rig.pose.bones[name]; R = p.bone.matrix_local.to_3x3(); T = V(shift or (0, 0, 0)); p.location = R.transposed() @ T
    r = Matrix.Identity(3)
    for axis, deg in turn or (): r = Matrix.Rotation(radians(deg), 3, axis) @ r
    p.rotation_quaternion = (R.transposed() @ r @ R).to_quaternion(); k = size if isinstance(size, (tuple, list)) else (size or 1,) * 3; k = R.transposed() @ Matrix.Diagonal(k) @ R; p.scale = [max(.001, k[i][i]) for i in range(3)]


def clip(rig, name, frames, at_frame, step=2):
    a = bpy.data.actions.new(name); a.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = a; last = {}
    for f in sorted({*range(1, frames + 1, step), frames}):
        for p in rig.pose.bones: p.matrix_basis = Matrix()
        at_frame(f)
        for p in rig.pose.bones:
            if p.name in last and p.rotation_quaternion.dot(last[p.name]) < 0: p.rotation_quaternion = -p.rotation_quaternion
            last[p.name] = p.rotation_quaternion.copy()
            for c in ('location', 'rotation_quaternion', 'scale'): p.keyframe_insert(c, frame=f, group=p.name)
    rig.animation_data.action = None; t = rig.animation_data.nla_tracks.new(); t.name = name; t.strips.new(name, 1, a); t.mute = len(rig.animation_data.nla_tracks) > 1
    for p in rig.pose.bones: p.matrix_basis = Matrix()


def play(rig, name, frame):
    for t in rig.animation_data.nla_tracks: t.mute = t.name != name
    bpy.context.scene.frame_set(frame); rig.update_tag(refresh={'DATA'}); bpy.context.scene.frame_set(frame);  # Once is not enough: Blender then shows the clip from before
    bpy.context.view_layer.update()


def keys(f, K):
    """Smooth steps through (frame, value)."""
    if f <= K[0][0]: return K[0][1]
    for (a, u), (b, v) in zip(K, K[1:]):
        if f <= b: return u + (v - u) * ease((f - a) / (b - a))
    return K[-1][1]
