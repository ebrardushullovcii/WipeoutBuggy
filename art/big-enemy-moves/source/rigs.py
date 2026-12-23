"""Everybody who gets a move here: loads a finished character, poses it and writes clips. Nothing in the other folders is ever changed.

A pose is a dictionary: bone -> (x, y, z) in degrees, or (x, y, z, dx, dy, dz) with a shift in metres.
Turns are about the character's own axes: X bends forwards and backwards, Y sideways, Z turns. He looks to -Y, +X is his left.
'all' -> a matrix that takes the whole body somewhere, while the root stays where it is.
A bone that isn't in the pose keeps what it does in the first frame of his basic loop, so hidden parts stay hidden.
bone -> Aim((x, y, z), 'chest') points the bone somewhere, in the directions of another bone, or of the ground without one.
LIMBS: 'ik' -> [(upper, lower, end, target, knee or elbow points to, turn of the end)] puts a hand or a foot exactly somewhere.
"""
import os
from math import cos, exp, pi, radians, sin, tau

import bpy
from mathutils import Euler, Matrix, Quaternion, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
ART = os.path.dirname(HOME)
FPS = 30

# file, skeleton, basic loop, meshes that show
WHO = {
    'tower-breaker': ('surfers/animated/tower-breaker.blend', 'tower-breaker', 'Run', 'tower-breaker_LOD%d'),
    'crowd-carrier': ('more-enemies/crowd-carrier.blend', 'crowd-carrier', 'Shuffle', 'crowd-carrier_LOD%d'),
    'car-hunter': ('more-enemies/car-hunter.blend', 'car-hunter', 'Run', 'car-hunter_LOD%d'),
    'kite-surfer': ('more-enemies/kite-surfer.blend', 'kite-surfer', 'Fly', 'kite-surfer_LOD%d'),
    'small-surfer': ('more-enemies/small-surfer.blend', 'small-surfer', 'Run', 'small-surfer_LOD%d'),
    'surf-van': ('bosses/surf-van.blend', 'SV_Rig', 'Drive', 'SV_S'),
    'board-giant': ('bosses/board-giant.blend', 'BG_Rig', 'Walk', 'BG_S'),
    'kite-captain': ('bosses/kite-captain.blend', 'KC_Rig', 'Fly', 'KC_S'),
    'shark-rider': ('bosses/shark-rider.blend', 'SR_Rig', 'Swim', 'SR_S'),
    'surfer-king': ('bosses/surfer-king/surfer-king.blend', 'KK_Rig', 'Ride', 'KK_S'),
    'muscle': ('lifeguard-tower/lifeguards.blend', 'Muscle', 'Muscle_Stand', 'Muscle_'),
    'hunk': ('lifeguard-tower/lifeguards.blend', 'Hunk', 'Hunk_Stand', 'Hunk_'),
    'SurferTongue': ('merged-towers/free-samples/surfer-lick.blend', 'SurferTongue', 'Tongue_Lick', 'SurferTongue_Mesh'),
}


class Aim:
    def __init__(self, to, of=None): self.to, self.of = V(to), of


def turn(x=0, y=0, z=0): return Euler((radians(x), radians(y), radians(z))).to_matrix()
def shift(v): return Matrix.Translation(V(v))
def smooth(u): u = max(0., min(1., u)); return u * u * (3 - 2 * u)


def key(t, *k):
    """Glides through (frame, number) pairs."""
    for (a, x), (b, y) in zip(k, k[1:]):
        if t <= b: return x + (y - x) * smooth((t - a) / (b - a))
    return k[-1][1]


def add(*poses):
    """Adds the turns of poses on top of each other."""
    out = {}
    for p in poses:
        for n, r in p.items():
            if n in out and isinstance(r, tuple) and isinstance(out[n], tuple):
                a, b = (tuple(q) + (0,) * (6 - len(q)) for q in (out[n], r))
                out[n] = tuple(i + j for i, j in zip(a, b))
            else: out[n] = r
    return out


class Rig:
    def __init__(self, who, lod=0, step=0):
        self.who = who
        f, arm, base, mesh = WHO[who]
        with bpy.data.libraries.load(ART + '/' + f) as (src, dst):
            if '%d' in mesh: names = [mesh % lod]
            elif who == 'SurferTongue': names = [mesh]
            elif who in ('muscle', 'hunk'): names = [n for n in src.objects if n.startswith(mesh) and n.endswith('LOD%d' % min(lod, 2)) and '_Cap_' not in n]
            else: names = [n for n in src.objects if n.startswith(mesh) and str(step) in n.split('_')[1][1:] and ('_LOD' not in n or n.endswith('LOD%d' % lod))]
            dst.objects = [arm] + names
            dst.actions = [a for a in src.actions if a == base or who not in ('muscle', 'hunk') or a.startswith(arm + '_')]
        self.arm, self.meshes = dst.objects[0], dst.objects[1:]
        self.actions = {a.name.split('.')[0]: a for a in dst.actions}
        for o in dst.objects:
            bpy.context.scene.collection.objects.link(o)
            o.hide_viewport = o.hide_render = False
            o.hide_set(False)
        self.arm.location = (0, 0, 0)
        self.arm.animation_data_clear()
        self.arm.animation_data_create()
        b = self.arm.data.bones
        self.J = {q.name: q.head_local.copy() for q in b}
        self.T = {q.name: q.tail_local.copy() for q in b}
        self.PAR = {q.name: q.parent.name if q.parent else None for q in b}
        self.B0 = {q.name: q.matrix_local.copy() for q in b}
        self.REL = {n: (self.B0[p].inverted() @ self.B0[n]) if p else self.B0[n] for n, p in self.PAR.items()}
        self.ORD = []
        while len(self.ORD) < len(self.PAR):
            self.ORD += [n for n, p in self.PAR.items() if n not in self.ORD and (p is None or p in self.ORD)]
        for q in self.arm.pose.bones: q.rotation_mode = 'QUATERNION'
        self.base = self.read(base, 1)
        self.M = {}

    # ---- poses
    def read(self, clip, frame):
        """The pose of a finished clip, as one matrix per bone."""
        a = self.actions[clip]
        d = self.arm.animation_data
        for q in self.arm.pose.bones: q.matrix_basis = Matrix.Identity(4)
        d.action = a
        d.action_slot = a.slots[0]
        bpy.context.scene.frame_set(int(frame), subframe=frame % 1)
        bpy.context.view_layer.update()
        out = {q.name: q.matrix_basis.copy() for q in self.arm.pose.bones}
        d.action = None
        return out

    def solve(self, pose, base=None):
        """Turns a pose into one matrix per bone."""
        base = base or self.base
        M, out, fixed = {}, {}, {}
        limbs = {q[0]: q for q in pose.get('ik', ())}
        for n in self.ORD:
            p = self.PAR[n]
            rest = (M[p] if p else Matrix.Identity(4)) @ self.REL[n]
            still = rest
            if p == 'root' and 'all' in pose: rest = pose['all'] @ rest      # the whole body goes somewhere, the root stays
            r = fixed.get(n, pose.get(n))
            if n in limbs:
                up, low, end, target, knee, last = limbs[n][:6]
                a, target = rest.translation, V(target)
                l1, l2 = (self.J[low] - self.J[up]).length, (self.J[end] - self.J[low]).length
                d = target - a
                D = min(max(d.length, abs(l1 - l2) + 1e-3), (l1 + l2) * .9995)
                x = (l1 * l1 - l2 * l2 + D * D) / (2 * D)
                d.normalize()
                side = V(knee) - d * V(knee).dot(d)
                k = a + d * x + side.normalized() * max(0, l1 * l1 - x * x) ** .5
                e = a + d * D
                fixed[n] = ('to', self.J[low] - self.J[up], k - a)
                fixed[low] = ('to', self.J[end] - self.J[low], e - k)
                if last is not None: fixed[end] = ('turn', turn(*last) if isinstance(last, tuple) else last)
                r = fixed[n]
            if r is None: b = base[n]
            elif isinstance(r, Aim):
                q = self.along(n).rotation_difference((M[r.of] @ self.B0[r.of].inverted()).to_quaternion() @ r.to if r.of else r.to)
                b = self.world(rest, n, q.to_matrix())
            elif isinstance(r[0], str): b = self.world(rest, n, r[1].rotation_difference(r[2]).to_matrix() if r[0] == 'to' else r[1])
            else:
                q = self.B0[n].to_3x3()
                b = (q.transposed() @ turn(*r[:3]) @ q).to_4x4()
                if len(r) > 3: b = shift(q.transposed() @ V(r[3:6])) @ b
                s = base[n].to_scale()
                b = b @ Matrix.Diagonal((*s, 1))
            M[n] = rest @ b
            out[n] = b if rest is still else still.inverted() @ M[n]
        self.M = M
        return out

    def along(self, n):
        """Which way a limb runs at rest. The lifeguards' bones all point up, so theirs comes from the joints."""
        if self.who not in ('muscle', 'hunk'): return self.T[n] - self.J[n]
        up, _, side = n.partition('.')
        nxt = {'upperarm': 'forearm', 'forearm': 'flipper', 'thigh': 'shin', 'shin': 'foot'}.get(up)
        return self.J[nxt + '.' + side] - self.J[n] if nxt else self.J[n] - self.J[self.PAR[n]]

    def world(self, rest, n, r):
        """The bone's own matrix for a turn that is meant from the rest pose, in the directions of the ground."""
        return (rest.to_3x3().normalized().transposed() @ r @ self.B0[n].to_3x3()).to_4x4()

    def at(self, n, p=None):
        """Where a point of the rest pose is now."""
        return self.M[n] @ self.B0[n].inverted() @ (V(p) if p is not None else self.J[n])

    def put(self, basis):
        for q in self.arm.pose.bones: q.matrix_basis = basis[q.name]
        bpy.context.view_layer.update()

    def mix(self, a, b, u):
        u = smooth(u)
        out = {}
        for n in a:
            (l0, q0, s0), (l1, q1, s1) = a[n].decompose(), b[n].decompose()
            out[n] = Matrix.LocRotScale(l0.lerp(l1, u), q0.slerp(q1, u), s0.lerp(s1, u))
        return out

    # ---- measuring
    def points(self, bones=None):
        """All points of the visible meshes in the current pose, or only those that follow certain bones."""
        dg = bpy.context.evaluated_depsgraph_get()
        out = []
        for o in self.meshes:
            keep = self.follow(o, bones) if bones else None
            if keep is not None and not keep: continue
            e = o.evaluated_get(dg)
            m = e.to_mesh()
            w = self.arm.matrix_world.inverted() @ e.matrix_world
            out += [w @ m.vertices[i].co for i in keep] if keep is not None else [w @ v.co for v in m.vertices]
            e.to_mesh_clear()
        return out

    def follow(self, o, bones):
        c = self.__dict__.setdefault('_follow', {})
        k = (o.name, tuple(bones))
        if k not in c:
            g = {o.vertex_groups[b].index for b in bones if b in o.vertex_groups}
            c[k] = [v.index for v in o.data.vertices if any(q.group in g and q.weight > .5 for q in v.groups)]
        return c[k]

    def low(self, bones=None): return min(p.z for p in self.points(bones))

    # ---- clips
    def clip(self, name, frames, fn):
        """fn(t) gives the matrices for t = 0 to frames. Every frame gets a key, like in the finished clips."""
        a = bpy.data.actions.new('new|%s|%s' % (self.who, name))
        a.use_fake_user = True
        d = self.arm.animation_data
        d.action = None
        poses = [fn(t) for t in range(frames + 1)]
        d.action = a
        last = {}
        for t, basis in enumerate(poses):
            for q in self.arm.pose.bones:
                l, r, s = basis[q.name].decompose()
                if q.name in last and r.dot(last[q.name]) < 0: r = -r
                last[q.name] = r.copy()
                q.location, q.rotation_quaternion, q.scale = l, r, s
                for c in ('location', 'rotation_quaternion', 'scale'): q.keyframe_insert(c, frame=t + 1)
        for c in a.layers[0].strips[0].channelbags[0].fcurves:
            for k in c.keyframe_points: k.interpolation = 'LINEAR'
        return a

    def use(self, action, frame):
        d = self.arm.animation_data
        d.action = action
        d.action_slot = action.slots[0]
        bpy.context.scene.frame_set(frame)


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = FPS
    return s
