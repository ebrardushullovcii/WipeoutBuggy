"""Mesh, paint, skeleton and clip tools for the animals.

Everything is one painted, skinned mesh per level of detail. RGB is linear paint, alpha is shine: 0 is fur, 1 is a wet eye.
Every bone's axes are the model's axes, so a pose reads as plain turns around X, Y and Z at the bone's head."""
from math import sin, cos, pi, tau, radians, sqrt, atan2, acos
from functools import lru_cache
from random import Random
import bpy
from mathutils import Vector as V, Matrix as M, Quaternion as Q, Euler
from mathutils.bvhtree import BVHTree

X, Y, Z, O = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), V((0, 0, 0))
FPS = 30


@lru_cache(None)
def paint(code):
    return V([((i / 255 + .055) / 1.055) ** 2.4 if i > 10 else i / 3294.6 for i in bytes.fromhex(code)])


def mix(a, b, t):
    return a * (1 - t) + b * t


def clamp(x, a=0., b=1.):
    return max(a, min(b, x))


def smooth(a, b, x):
    if abs(b - a) < 1e-9:
        return float(x >= b)
    t = clamp((x - a) / (b - a))
    return t * t * (3 - 2 * t)


def ramp(*stops):
    """Colours along a tube, evenly spaced. A stop can be ('hex', place)."""
    n = len(stops)
    at = [(s[1], paint(s[0])) if isinstance(s, tuple) else (i / max(1, n - 1), paint(s)) for i, s in enumerate(stops)]
    def f(u, a=0, p=None):
        for (x0, c0), (x1, c1) in zip(at, at[1:]):
            if u <= x1:
                return mix(c0, c1, clamp((u - x0) / max(1e-6, x1 - x0)))
        return at[-1][1]
    return f


def spline(points, t):
    """Catmull-Rom through tuples of any length, t from 0 to 1."""
    n = len(points) - 1
    x = clamp(t) * n
    i = min(int(x), n - 1)
    f = x - i
    p = [points[max(0, min(n, i + k))] for k in (-1, 0, 1, 2)]
    return [.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3) for a, b, c, d in zip(*p)]


class Shape:
    """One level of detail. lod 0 is up close, 3 is a few pixels tall."""
    ROUND = (1., .62, .42, .30)
    LONG = (1., .60, .36, .22)

    def __init__(s, lod):
        s.lod = lod
        s.p, s.c, s.w, s.f = [], [], [], []

    def n(s, many, least=3):
        return max(least, round(many * s.ROUND[s.lod]))

    def steps(s, many, least=2):
        return max(least, round(many * s.LONG[s.lod]))

    def v(s, p, color, bone, shine=0.):
        s.p.append(V(p))
        s.c.append((*[clamp(x) for x in color], shine))
        s.w.append({bone: 1.} if isinstance(bone, str) else dict(bone))
        return len(s.p) - 1

    def face(s, *f):
        f = tuple(dict.fromkeys(f))
        if len(f) > 2:
            s.f.append(f)

    def tube(s, pts, radii, color, bone, n=12, steps=None, up=Z, upto=3, shine=0., bump=None, caps=(1, 1), arc=None, least=3, raw=False, axis=None, hard=()):
        """Skins a path. radii: per point a number or (sideways, along up). color: hex, ramp or f(u, angle, place).
        bone: a name, weights, or f(u, place). arc: only this part of the round, for vests. caps: 1 is round, 0 is open, 2 is flat.
        axis: rings stand on this direction instead of the path's, so that pieces meet without a gap.
        hard: places along the tube, 0 to 1, where the paint changes without a blend."""
        if s.lod > upto:
            return
        n = s.n(n, least)
        k = steps or max(len(pts) * 2, 4)
        k = len(pts) - 1 if raw else s.steps(k, 1 if len(pts) == 2 else 2)
        paint_at = color if callable(color) else (lambda u, a, p, c=paint(color): c)
        bone_at = bone if callable(bone) else (lambda u, p: bone)
        shine_at = shine if callable(shine) else (lambda u, a: shine)
        flat = [(*V(p), *((r, r) if not isinstance(r, (tuple, list)) else r)) for p, r in zip(pts, radii if isinstance(radii, list) else [radii] * len(pts))]
        ts = [i / k for i in range(k + 1)]
        if hard and s.lod < 2:
            ts = sorted([t for t in ts if all(abs(t - h) > .02 for h in hard)] + [h + e for h in hard for e in (-.0004, .0004)])
            k = len(ts) - 1
        rows = flat if raw else [spline(flat, t) for t in ts]
        rows = [(*r[:3], max(0, r[3]), max(0, r[4])) for r in rows]  # a taper must not swing through zero
        mid = [V(r[:3]) for r in rows]
        rings, last_side = [], None
        for i, r in enumerate(rows):
            d = axis or (mid[min(i + 1, k)] - mid[max(i - 1, 0)]).normalized()
            side = d.cross(up)
            side = side.normalized() if side.length > 1e-4 else (last_side or X)
            if last_side and side.dot(last_side) < 0:
                side = -side
            last_side = side
            u, over = ts[i], side.cross(d).normalized()
            count = n + 1 if arc else n
            if max(abs(r[3]), abs(r[4])) < 1e-5 and not arc:
                rings.append([s.v(mid[i], paint_at(u, 0, mid[i]), bone_at(u, mid[i]), shine_at(u, 0))] * count)
                continue
            ring = []
            for j in range(count):
                a = arc[0] + (arc[1] - arc[0]) * j / n if arc else tau * j / n
                g = bump(u, a) if bump else 1.
                p = mid[i] + (side * (cos(a) * r[3]) + over * (sin(a) * r[4])) * g
                ring.append(s.v(p, paint_at(u, a, p), bone_at(u, p), shine_at(u, a)))
            rings.append(ring)
        for a, b in zip(rings, rings[1:]):
            for j in range(n):
                q = (j + 1) % len(a)
                s.face(a[j], b[j], b[q], a[q])
        if arc:
            return
        for end, ring, i, out in ((caps[0], rings[0], 0, -1), (caps[1], rings[-1], k, 1)):
            if not end or len(set(ring)) < 3:
                continue
            d = (mid[1] - mid[0] if out < 0 else mid[-1] - mid[-2]).normalized() * out
            r = min(rows[i][3], rows[i][4])
            u = i / k
            top = mid[i] + d * (r * (.5 if end == 1 else 0))
            if end == 1 and s.lod < 2:  # a rounded end takes one more ring
                small = [s.v(mid[i] + (s.p[x] - mid[i]) * .72 + d * r * .34, s.c[x][:3], s.w[x], s.c[x][3]) for x in ring]
                for j in range(n):
                    q = (j + 1) % n
                    s.face(*((ring[q], ring[j], small[j], small[q]) if out > 0 else (ring[j], ring[q], small[q], small[j])))
                ring = small
            m = s.v(top, paint_at(u, 0, top), bone_at(u, top), shine_at(u, 0))
            for j in range(n):
                q = (j + 1) % n
                s.face(*((ring[q], ring[j], m) if out > 0 else (ring[j], ring[q], m)))

    def skin(s, first=0):
        """Remembers the faces made so far, so that feathers and patches can lie on them."""
        s.tree = BVHTree.FromPolygons(s.p, s.f[first:], epsilon=0)

    def on(s, outside, inside, off=0.):
        """Where a ray from outside first meets the skin, and which way is out there."""
        a, b = V(outside), V(inside)
        hit, normal, _, _ = s.tree.ray_cast(a, (b - a).normalized())
        if hit is None:
            return b, (a - b).normalized()
        if normal.dot(a - b) < 0:
            normal = -normal
        return hit + normal * off, normal

    def tile(s, outside, inside, down, long, wide, color, bone, lift=.10, upto=1, dome=.30):
        """A feather lying on the skin like a roof tile. down: roughly which way it points."""
        a, normal = s.on(outside, inside, wide * .06)
        d = V(down)
        d = (d - normal * d.dot(normal)).normalized()
        b = a + d * long
        e, m = s.on(b + normal * .5, b - normal * .5, 0)
        if (e - b).length < long * .6:
            b = e + m * (wide * .10 + long * lift)
        s.leaf(a, b, normal, wide, color, bone, upto, dome)

    def leaf(s, a, b, up, wide, color, bone, upto=1, dome=.30):
        """A small arched sheet with a round tip: scales, tufts, short feathers."""
        if s.lod > upto:
            return
        color = color if callable(color) else ramp(color)
        a, b = V(a), V(b)
        side = (b - a).cross(V(up)).normalized()
        normal = side.cross(b - a).normalized()
        last = None
        for t, w in ((0, .80), (.45, 1), (.74, .88), (.92, .54), (1, 0)) if s.lod == 0 else ((0, .8), (.6, 1), (1, 0)):
            m = a.lerp(b, t) + normal * (wide * dome * (1 - t * .5))
            c = color(t)
            row = [s.v(m, c, bone)] * 3 if not w else [s.v(m + side * (wide * w * k) - normal * (wide * dome * abs(k)), c * (1.10 if k == 0 else .92), bone) for k in (-1, 0, 1)]
            if last:
                for j in (0, 1):
                    s.face(last[j], row[j], row[j + 1], last[j + 1])
            last = row

    def ball(s, c, r, color, bone, n=14, h=9, tilt=Z, upto=3, shine=0., bump=None, span=(0, pi)):
        """An egg. color may be f(u from bottom to top, angle, place). span: only part of the way from pole to pole."""
        if s.lod > upto:
            return
        c = V(c)
        r = V((r, r, r)) if isinstance(r, (int, float)) else V(r)
        n, h = s.n(n), s.steps(h, 3)
        q = Z.rotation_difference(V(tilt).normalized())
        paint_at = color if callable(color) else (lambda u, a, p, k=paint(color): k)
        bone_at = bone if callable(bone) else (lambda u, p: bone)
        last = None
        for i in range(h + 1):
            u = i / h
            t = span[0] + (span[1] - span[0]) * u
            pole = sin(t) < 1e-4
            ring = []
            for j in range(1 if pole else n):
                a = tau * j / n
                d = V((cos(a) * sin(t) * r.x, sin(a) * sin(t) * r.y, -cos(t) * r.z)) * (bump(u, a) if bump else 1.)
                p = c + q @ d
                ring.append(s.v(p, paint_at(u, a, p), bone_at(u, p), shine))
            if pole:
                ring *= n
            if last:
                for j in range(n):
                    e = (j + 1) % n
                    s.face(last[j], last[e], ring[e], ring[j])
            last = ring

    def feather(s, root, tip, wide, color, bone, up=Z, thick=.16, bend=0., n=4, steps=3, upto=3, tipw=.62, start=.45, shine=0.):
        """A chunky feather: a flat tube, widest past its middle, with a round tip."""
        root, tip = V(root), V(tip)
        lift = V(up) * bend * (tip - root).length
        pts = [root, root.lerp(tip, .35) + lift * .8, root.lerp(tip, .72) + lift, root.lerp(tip, .93) + lift * .35, tip]
        rad = [(wide * start, wide * thick), (wide * .9, wide * thick), (wide, wide * thick * .9), (wide * tipw, wide * thick * .6), (0, 0)]
        s.tube(pts, rad, color, bone, n, steps + 1, up, upto, shine, least=4 if s.lod < 3 else 3)

    def eye(s, c, r, bone, lid, iris, skin, look=-Y, n=20, lids=True, up=Z):
        """A white ball with iris, pupil and a painted glint, and a lid that is a half shell. The lid at rest covers the upper half."""
        c, look = V(c), V(look).normalized()
        q = Z.rotation_difference(-look)
        ink, white = paint('17131f'), paint('fffaf0')
        a, b = paint(iris[0]), paint(iris[1])
        rows = [(0, ink), (.40, ink), (.42, a), (.60, mix(a, b, .6)), (.78, b), (.80, ink), (.86, ink), (.88, white), (1.35, white), (2.2, white)]
        if s.lod == 1:
            rows = [(0, ink), (.44, ink), (.46, a), (.80, b), (.84, white), (1.4, white), (2.3, white)]
        if s.lod >= 2:
            rows = [(0, ink), (.62, ink), (.66, white), (1.6, white)]
        n = s.n(n, 5)
        last = None
        for t, col in rows:
            ring = []
            for j in range(n if t else 1):
                f = tau * j / n
                p = c + q @ V((cos(f) * sin(t), sin(f) * sin(t), -cos(t))) * r
                shade = col if col is ink or col is white else col * (1.25 - .5 * (p - c).dot(up) / r)
                ring.append(s.v(p, shade, bone, .9))
            if not t:
                ring *= n
            if last:
                for j in range(n):
                    e = (j + 1) % n
                    s.face(last[j], last[e], ring[e], ring[j])
            last = ring
        side = look.cross(up).normalized()
        for dx, dz, size in ((-.24, .30, .15), (.22, -.24, .07)):
            d = (look + side * dx + V(up) * dz).normalized()
            s.ball(c + d * r * .985, (r * size, r * size, r * .035), 'ffffff', bone, 7, 3, d, 1, .9)
        if lids:
            lid_c = skin if callable(skin) else ramp(skin)
            s.ball(c, r * 1.10, lid_c, lid, 14, 7, V(up), 2, .1, span=(pi * .5, pi))
            s.tube([c + (V(look) * cos(t) + side * sin(t)) * r * 1.09 for t in [(-1.45 + 2.9 * i / 8) for i in range(9)]], r * .075, lambda u, a, p: lid_c(0, a, p) * .72, lid, 4, 8, V(up), 1)

    def shade(s, depth=.55, reach=.35, tint='6a4a6e', hide=()):
        """Paints soft shadow into the creases: rays from every point against the shape itself."""
        tree = BVHTree.FromPolygons(s.p, s.f, epsilon=0)
        normal = [V((0, 0, 0)) for _ in s.p]
        for f in s.f:
            a, b, c = s.p[f[0]], s.p[f[1]], s.p[f[2]]
            k = (b - a).cross(c - a)
            if len(f) == 4:
                k += (c - a).cross(s.p[f[3]] - a)
            for i in f:
                normal[i] += k
        if __import__('os').getenv('PARTS'):
            print(s.lod, {b: sum(len(q) - 2 for q in s.f if max(s.w[q[0]], key=s.w[q[0]].get) == b) for b in dict.fromkeys(max(w, key=w.get) for w in s.w)})
        rng = Random(4)
        rays = []
        while len(rays) < 28:
            d = V([rng.gauss(0, 1) for _ in range(3)]).normalized()
            rays.append(d)
        cold = paint(tint) * 1.6
        out = []
        for p, k, c in zip(s.p, normal, s.c):
            if k.length < 1e-12:
                out.append(c)
                continue
            k = k.normalized()
            hit = total = 0
            for d in rays:
                d = (d + k * 1.05).normalized()
                w = max(0, d.dot(k)) * (1 + .5 * max(0, d.z))
                total += w
                h = tree.ray_cast(p + k * .006 + d * .004, d, reach)
                if h[0]:
                    hit += w * (1 - .6 * h[3] / reach)
            dark = depth * clamp(hit / total) * (.35 if c[3] > .5 else 1)
            low = .10 * clamp(-k.z)  # undersides a touch darker
            col = V(c[:3])
            out.append((*[clamp(x * (1 - dark) + x * y * dark * .55) * (1 - low) for x, y in zip(col, cold)], c[3]))
        s.c = out

    def mesh(s, name, mat, rig):
        m = bpy.data.meshes.new(name)
        m.from_pydata(s.p, [], s.f)
        m.validate()
        m.materials.append(mat)
        m.polygons.foreach_set('use_smooth', [True] * len(m.polygons))
        m.set_sharp_from_angle(angle=radians(75))
        dye = m.color_attributes.new(name='Dye', type='FLOAT_COLOR', domain='POINT')
        dye.data.foreach_set('color', [x for c in s.c for x in c])
        m.color_attributes.active_color = dye
        m.color_attributes.render_color_index = 0
        o = bpy.data.objects.new(name, m)
        groups = {}
        for i, w in enumerate(s.w):
            best = sorted(w.items(), key=lambda x: -x[1])[:3]
            total = sum(x for _, x in best)
            for b, x in best:
                if x / total > .004:
                    groups.setdefault(b, o.vertex_groups.new(name=b) if b not in groups else groups[b]).add([i], x / total, 'REPLACE')
        missing = set(groups) - set(rig.data.bones.keys())
        assert not missing, (name, missing)
        o.parent = rig
        o.modifiers.new('Rig', 'ARMATURE').object = rig
        m.calc_loop_triangles()
        o['triangles'] = len(m.loop_triangles)
        return o


def chain(names, places, soft=.5):
    """Weights for a neck: blends from bone to bone. places: where each bone starts along the tube, 0 to 1."""
    def f(u, p=None):
        out = {}
        for i, b in enumerate(names):
            a = places[i]
            e = places[i + 1] if i + 1 < len(places) else 9
            half = lambda i: soft * .5 * min(places[i] - places[i - 1], (places[i + 1] if i + 1 < len(places) else 1.) - places[i])
            w = 1.
            if i:
                w *= smooth(a - half(i), a + half(i), u)
            if i + 1 < len(names):
                w *= 1 - smooth(e - half(i + 1), e + half(i + 1), u)
            if w > .003:
                out[b] = w
        return out
    return f


def material():
    m = bpy.data.materials.new('Wildlife')
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    c = nt.nodes.new('ShaderNodeVertexColor')
    c.layer_name = 'Dye'
    c.location = (-520, 240)
    r = nt.nodes.new('ShaderNodeMapRange')
    r.location = (-280, 60)
    r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = .62, .12
    nt.links.new(c.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(c.outputs['Alpha'], r.inputs['Value'])
    nt.links.new(r.outputs['Result'], b.inputs['Roughness'])
    return m


class Rig:
    """bones: name -> (head, parent), parents first."""
    def __init__(s, name, bones, scene):
        s.bones = {b: (V(h), p) for b, (h, p) in bones.items()}
        a = bpy.data.armatures.new(name)
        s.o = bpy.data.objects.new(name, a)
        scene.collection.objects.link(s.o)
        bpy.context.view_layer.objects.active = s.o
        bpy.ops.object.mode_set(mode='EDIT')
        for b, (h, p) in s.bones.items():
            e = a.edit_bones.new(b)
            e.head, e.tail, e.roll = h, h + Y * .12, 0
            if p:
                e.parent = a.edit_bones[p]
        bpy.ops.object.mode_set(mode='OBJECT')
        s.o.show_in_front = True
        for b in s.o.pose.bones:
            b.rotation_mode = 'QUATERNION'
        s.o.animation_data_create()
        s.rows = []

    def solve(s, pose):
        """Pose entries: dict(r=(x,y,z degrees), t=(x,y,z), s=size or (x,y,z), free=True). Free bones keep their own direction and only follow the parent's place."""
        D, out = {}, {}
        for b, (h, p) in s.bones.items():
            k = pose.get(b, {})
            r = k.get('r', (0, 0, 0))
            rot = r if isinstance(r, Q) else Euler([radians(x) for x in r], 'XYZ').to_quaternion()
            size = k.get('s', 1)
            size = V((size,) * 3) if isinstance(size, (int, float)) else V(size)
            t = V(k.get('t', (0, 0, 0)))
            up = D[p] if p else M()
            if k.get('free'):
                rot = up.to_quaternion().inverted() @ rot
            here = M.Translation(h + t) @ rot.to_matrix().to_4x4() @ M.Diagonal((*size, 1)) @ M.Translation(-h)
            D[b] = up @ here
            out[b] = (t, rot, size)
        return D, out

    def leg(s, pose, hip, shin, foot, target, turn=(0, 0, 0), knee=Y):
        """Two bones that reach for a place. target: where the foot bone's head goes, in the model. turn: the foot's own angles. knee: which way it bends."""
        pose[hip] = pose[shin] = pose[foot] = {}
        D, _ = s.solve(pose)
        parent = D[s.bones[hip][1]]
        a, b, c = (s.bones[x][0] for x in (hip, shin, foot))
        A, T = parent @ a, V(target)
        l1, l2 = (b - a).length, (c - b).length
        d = T - A
        long = min(d.length, (l1 + l2) * .9995)
        d = d.normalized()
        x = (l1 * l1 - l2 * l2 + long * long) / (2 * long)
        side = (V(knee) - d * V(knee).dot(d)).normalized()
        B = A + d * x + side * sqrt(max(0, l1 * l1 - x * x))
        C = A + d * long
        q1 = s.aim(b - a, B - A, c - b, C - B)
        q2 = s.aim(c - b, C - B, b - a, B - A)
        base = parent.to_quaternion()
        pose[hip] = dict(r=base.inverted() @ q1)
        pose[shin] = dict(r=q1.inverted() @ q2)
        pose[foot] = dict(r=q2.inverted() @ Euler([radians(v) for v in turn], 'XYZ').to_quaternion())
        return pose

    def pin(s, pose, bone, target, turn=(0, 0, 0), size=1):
        """Puts one bone at a place in the model with its own direction, whatever its parents do."""
        pose[bone] = {}
        D, _ = s.solve(pose)
        up = D[s.bones[bone][1]]
        q = up.to_quaternion().inverted() @ Euler([radians(v) for v in turn], 'XYZ').to_quaternion()
        pose[bone] = dict(t=up.inverted() @ V(target) - s.bones[bone][0], r=q, s=size)
        return pose

    def blend(s, a, b, f):
        """Between two poses."""
        _, A = s.solve(a)
        _, B = s.solve(b)
        out = {}
        for k in A:
            q = A[k][1].slerp(B[k][1] if A[k][1].dot(B[k][1]) >= 0 else -B[k][1], f)
            out[k] = dict(t=A[k][0].lerp(B[k][0], f), r=q, s=A[k][2].lerp(B[k][2], f))
        return out

    @staticmethod
    def aim(a, b, a2, b2):
        """The turn that takes direction a to b, and the plane of a and a2 to that of b and b2 as far as it can."""
        q = a.rotation_difference(b)
        n0, n1 = q @ a.cross(a2), b.cross(b2)
        if n0.length > 1e-5 and n1.length > 1e-5:
            n0, n1 = n0.normalized(), n1.normalized()
            ang = atan2(b.normalized().dot(n0.cross(n1)), n0.dot(n1))
            if abs(ang) > pi / 2:
                ang -= pi * (1 if ang > 0 else -1)
            q = Q(b.normalized(), ang) @ q
        return q

    def clip(s, name, frames, f, note='', loop=False, **about):
        """f(t from 0 to 1, frame) gives a pose. A loop's last frame is its first again."""
        act = bpy.data.actions.new(name)
        act.use_fake_user = True
        s.o.animation_data.action = act
        prev = {}
        for i in range(frames + 1):
            _, out = s.solve(f(i / frames, i))
            for b, (t, q, z) in out.items():
                e = s.o.pose.bones[b]
                if b in prev and prev[b].dot(q) < 0:
                    q = -q
                prev[b] = q.copy()
                e.location, e.rotation_quaternion, e.scale = t, q, z
                e.keyframe_insert('location', frame=i, group=b)
                e.keyframe_insert('rotation_quaternion', frame=i, group=b)
                e.keyframe_insert('scale', frame=i, group=b)
        thin(act)
        act.use_frame_range = True
        act.frame_start, act.frame_end = 0, frames
        act.use_cyclic = loop
        act['note'] = note
        s.rows.append(dict(clip=name, frames=frames, seconds=round(frames / FPS, 2), loop=loop, note=note, **about))
        s.rest()

    def rest(s):
        s.o.animation_data.action = None
        for b in s.o.pose.bones:
            b.location, b.rotation_quaternion, b.scale = (0, 0, 0), (1, 0, 0, 0), (1, 1, 1)


def curves(act):
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                yield bag, bag.fcurves


def thin(act):
    """Channels that never move keep one key."""
    for bag, fc in curves(act):
        for c in list(fc):
            pts = c.keyframe_points
            v = [k.co[1] for k in pts]
            if max(v) - min(v) < 1e-6:
                for k in range(len(pts) - 1, 0, -1):
                    pts.remove(pts[k], fast=True)
            for k in pts:
                k.interpolation = 'LINEAR'
            c.update()


def keys(t, *stops):
    """Eased values between (time, value) stops. Values may be tuples."""
    if t <= stops[0][0]:
        return stops[0][1]
    for (a, x), (b, y) in zip(stops, stops[1:]):
        if t <= b:
            f = smooth(a, b, t)
            return tuple(mix(p, q, f) for p, q in zip(x, y)) if isinstance(x, tuple) else mix(x, y, f)
    return stops[-1][1]


def wave(t, turns=1, phase=0.):
    return sin(tau * (t * turns + phase))


def pulse(t, a, b):
    """0, up to 1 in the middle, 0 again."""
    return sin(pi * clamp((t - a) / (b - a)))


def start(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.name = name
    s.unit_settings.system = 'METRIC'
    s.render.fps = FPS
    return s


def levels(scene, rig, mat, name, maker, shade=None):
    """Builds all four levels of a mesh, each in its own collection."""
    out = []
    for lod in range(4):
        c = bpy.data.collections.get('LOD%d' % lod)
        if not c:
            c = bpy.data.collections.new('LOD%d' % lod)
            scene.collection.children.link(c)
            c.hide_viewport = c.hide_render = lod > 0
        f = Shape(lod)
        maker(f)
        f.shade(**(shade or {}))
        o = f.mesh('%s_LOD%d' % (name, lod), mat, rig.o)
        c.objects.link(o)
        out.append(o)
    print(name, [o['triangles'] for o in out], flush=True)
    return out


def finish(scene, path, rig, frame=0):
    scene.frame_start, scene.frame_end = 0, max(r['frames'] for r in rig.rows)
    act = bpy.data.actions[rig.rows[0]['clip']]
    rig.o.animation_data.action = act
    if act.slots:
        rig.o.animation_data.action_slot = act.slots[0]
    scene.frame_set(frame)
    import json
    rig.o['clips'] = json.dumps(rig.rows)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
