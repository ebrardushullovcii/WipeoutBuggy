"""Shared posing for the riders: reads the finished rigs, never changes them. Millimetres, Z up, front is -Y."""
import bpy, os
from math import *
from mathutils import Vector as V, Matrix as M

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.dirname(HERE)
# nick -> (folder, one line on how they ride). The nick is also the first half of the rig name and of the clip names.
RIDERS = {
    'Tuna': ('big-tuna', 'reels the bike in like the biggest catch of his life'),
    'Coconut': ('dj-coconut', 'dances in the saddle, four beats a loop'),
    'Kevin': ('kevin-the-intern', 'holds on for dear life'),
    'Lou': ('lucky-lou', 'looks at everything except the road'),
    'Puddle': ('professor-puddle', 'reads the gauges, then has an idea'),
    'Floats': ('sir-floats', 'rides a noble horse'),
    'Torque': ('tina-torque', 'lies flat in a racing tuck'),
    'Pinchy': ('pinchy', 'scuttles sideways, one eye on the road and one behind'),
}
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
I = M.Identity(3)
GRIP = lambda d: V((290 * d, -232, 1160))


def R(axis, deg): return M.Rotation(radians(deg), 3, axis)
def T(p): return M.Translation(p * .001)
def smooth(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def soft(x, k=2.2): return tanh(k * x) / tanh(k)   # a sine that rests at both ends


def pulse(t, at, width):
    """One soft bump per loop, seamless across the end."""
    gap = (t - at + pi) % tau - pi
    return exp(-(gap / width) ** 2)


def frame(d, up):
    a = d.normalized(); b = a.cross(up).normalized()
    return M((a, b.cross(a), b)).transposed()


def load(nick):
    """Link one driver into the scene. Returns rig, mesh."""
    path = os.path.join(ART, 'drivers', RIDERS[nick][0], RIDERS[nick][0] + '.blend')
    with bpy.data.libraries.load(path) as (src, dst): dst.objects = src.objects[:]
    for ob in dst.objects: bpy.context.scene.collection.objects.link(ob)
    rig = next(o for o in dst.objects if o.type == 'ARMATURE')
    return rig, next(o for o in dst.objects if o.type == 'MESH' and o.parent == rig)


class Pose:
    """World matrices for every bone, collected in `out`."""
    def __init__(self, rig):
        self.out = {}
        self.head = {b.name: b.head_local * 1000 for b in rig.data.bones}
        self.tail = {b.name: b.tail_local * 1000 for b in rig.data.bones}

    def put(self, k, p, r=I, scale=None):
        self.out[k] = T(p) @ r.to_4x4() @ T(-self.head[k])
        for pre in ('fit_', 'fit_front_'):
            if pre + k in self.head:   # hidden helpers carry the cloth, so only they may be stretched
                self.out[pre + k] = T(p) @ (r @ M.Diagonal(V(scale)) if scale else r).to_4x4() @ T(-self.head[k])

    def at(self, k, p): return (self.out[k] @ (p * .001)) * 1000

    def carry(self, k, base, r=I, shift=V((0, 0, 0))):
        self.out[k] = self.out[base] @ T(self.head[k] + shift) @ r.to_4x4() @ T(-self.head[k])

    def aim(self, k, p, q, ref=Y, up=Y, wide=1, axis=None):
        """Point a bone from p to q. `axis` is the direction the helper stretches along, so the limb always reaches."""
        rest = self.tail[k] - self.head[k]; scale = None
        if axis is not None:
            other = sum((rest[i] * wide) ** 2 for i in range(3) if i != axis)
            long = sqrt(max(1, (q - p).length_squared - other)) / abs(rest[axis])
            scale = [wide] * 3; scale[axis] = long
            rest = M.Diagonal(V(scale)) @ rest
        self.put(k, p, frame(q - p, up) @ frame(rest, ref).transposed(), scale)


def bend(a, b, l1, l2, pole):
    """Elbow or knee between a and b. Both halves stretch a little when the way is longer than the limb."""
    way = b - a; dist = way.length; grow = max(1, dist / ((l1 + l2) * .985))
    l1 *= grow; l2 *= grow; n = way / dist
    along = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    side = (pole - n * pole.dot(n)).normalized()
    return a + n * along + side * sqrt(max(0, l1 * l1 - along * along)), grow


def human(p, c):
    """c: hip, turns of the parts of the back, head, and per side arms and legs. Hands and feet always stay where the bike is."""
    g = lambda k, default: c.get(k, default)
    p.put('root', Z * 0)
    H = p.head
    hip = V((0, 142, 969)) + V(g('hip', (0, 0, 0)))
    turn = [g(k, I) for k in ('pelvis', 'spine', 'chest')]
    p.put('pelvis', hip, turn[0], g('belly', None))
    p.put('spine', p.at('pelvis', H['spine']), turn[1], g('belly', None))
    p.put('chest', p.at('spine', H['chest']), turn[2])
    look = g('head', I)
    p.put('neck', p.at('chest', H['neck']), g('neck', turn[2].lerp(look, .5).to_quaternion().to_matrix()))
    base = p.at('neck', Z * 850) + V(g('nod', (0, 0, 0)))
    p.put('head', base + look @ (H['head'] - Z * 850), look)
    for i, (d, s) in enumerate([(-1, '.R'), (1, '.L')]):
        th, ca, ft, cl, ua, fa, ha = [k + s for k in ('thigh', 'calf', 'foot', 'clavicle', 'upperarm', 'forearm', 'hand')]
        side = lambda k, default: g(k, (default, default))[i]
        # legs
        yaw, heel = side('foot', (8, 0))
        ankle = V((260 * d, 8, 697)); foot = R('Z', d * yaw)
        if heel:   # lift the heel, the ball of the foot stays on the board
            ball = ankle + foot @ V((0, -86, -92)); foot = foot @ R('X', heel); ankle = ball + foot @ V((0, 86, 92))
        joint = p.at('pelvis', H[th] + V((28 * d, -9, 2)))
        out, up = side('knee', (.62, .55))
        knee, _ = bend(joint, ankle, 278, 222, V((d * out, -1, up)))
        p.aim(th, joint, knee, Y, Z, .92, 2); p.aim(ca, knee, ankle, X, X, 1, 2); p.put(ft, ankle, foot)
        # arms
        hand = R('X', side('wrist', -9)) @ R('Y', -90 * d)
        wrist = GRIP(d) + hand @ Y * 57
        lift = V(side('shoulder', (0, 0, 0)))
        shoulder = p.at('chest', H[ua]) + turn[2] @ V((lift.x * d, lift.y, lift.z))
        out, back, up = side('elbow', (1, .5, -1))
        elbow, _ = bend(shoulder, wrist, 170 * g('arm', 1.04), 155 * g('arm', 1.04), V((d * out, back, up)))
        p.aim(cl, p.at('chest', H[cl]), shoulder)
        p.aim(ua, shoulder, elbow, Y, Y, 1, 2); p.aim(fa, elbow, wrist, X, X, 1, 1)
        p.put(ha, wrist, hand)
        for k in H:   # fingers stay curled around the grip
            if k.startswith(('thumb', 'index')) and k.endswith(s): p.out[k] = p.out[ha]


def face(p, t, blinks=(), brow=(0, 0), tilt=0, gaze=(0, 0), wide=1):
    """Blinks at the given times, brows (left and right height), iris (side, up) in degrees."""
    shut = min(1, sum(pulse(t, b, .19) for b in blinks))
    for i, (d, s) in enumerate([(-1, '.R'), (1, '.L')]):
        p.carry('brow' + s, 'head', R('Y', d * tilt), Z * (brow[i] - 7 * shut))
        p.carry('eye' + s, 'head', M.Diagonal(V((1, 1, wide * (1 - .47 * shut)))))
        if 'iris' + s in p.head: p.carry('iris' + s, 'eye' + s, R('Z', gaze[0]) @ R('X', -gaze[1]))


def animate(rig, name, pose, count):
    """pose(t) returns {bone: world matrix}. count 1 is a hold, 48 a two-second loop. The last frame repeats the first."""
    act = bpy.data.actions.new(name); act.use_fake_user = True
    rig.animation_data_create(); rig.animation_data.action = act
    before = {}
    for f in range(count + 1):
        out = pose(tau * (f % count) / count if count > 1 else 0)
        for bone in rig.pose.bones:
            rest = bone.bone.matrix_local; m = out[bone.name]
            if bone.parent: m = out[bone.parent.name].inverted() @ m
            bone.matrix_basis = rest.inverted() @ m @ rest
            q = bone.rotation_quaternion
            if f and before[bone.name].dot(q) < 0: bone.rotation_quaternion.negate()
            before[bone.name] = bone.rotation_quaternion.copy()
            for attr in ('location', 'rotation_quaternion', 'scale'): bone.keyframe_insert(attr, frame=f + 1, group=bone.name)
    return act
