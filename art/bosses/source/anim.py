"""Rig helpers and clips. Everything is keyed at 30 fps on one armature per boss."""
from kit import *


SC = 1      # clip distances scale with the model


def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def over(t, k=1.9): t = min(1, max(0, t)) - 1; return t * t * ((k + 1) * t + k) + 1
def bump(t, a, b): return sin(pi * min(1, max(0, (t - a) / (b - a)))) if a < t < b else 0


class Track:
    """name -> [(frame, value or tuple, easing)]. Value holds before and after."""
    def __init__(s, **k): s.k = k
    def __call__(s, name, f, default=0):
        q = s.k.get(name)
        if q is None: return default
        if f <= q[0][0]: return V(q[0][1]) if isinstance(q[0][1], (tuple, list)) else q[0][1]
        for a, b in zip(q[:-1], q[1:]):
            if f <= b[0]:
                m = b[2] if len(b) > 2 else 's'; t = (f - a[0]) / (b[0] - a[0])
                t = {'s': ease, 'l': lambda t: t, 'in': lambda t: t * t, 'out': lambda t: 1 - (1 - t) ** 2, 'o': over}[m](t)
                A, B = a[1], b[1]
                return V(A) * (1 - t) + V(B) * t if isinstance(A, (tuple, list)) else A * (1 - t) + B * t
        return V(q[-1][1]) if isinstance(q[-1][1], (tuple, list)) else q[-1][1]


def rot(rx=0, ry=0, rz=0): return Euler((radians(rx), radians(ry), radians(rz))).to_matrix()


def clip(arm, name, frames, loop, setter):
    """setter(frame index from 0) returns {bone: (offset, rotation 3x3, scale)} in armature axes about the bone head."""
    act = bpy.data.actions.new(name); arm.animation_data_create(); arm.animation_data.action = act
    last = {}
    for f in range(frames + 1):
        P = setter(f)
        for pb in arm.pose.bones:
            off, R, sc = P.get(pb.name, (V(), Matrix.Identity(3), 1))
            B = pb.bone.matrix_local; h = pb.bone.head_local
            L = Matrix.Translation(h + off * SC) @ R.to_4x4() @ Matrix.Scale(sc, 4) @ Matrix.Translation(-h)
            M = B.inverted() @ L @ B; q = M.to_quaternion()
            if pb.name in last and last[pb.name].dot(q) < 0: q.negate()
            last[pb.name] = q; pb.rotation_mode = 'QUATERNION'
            pb.location = M.to_translation(); pb.rotation_quaternion = q; pb.scale = (sc,) * 3
            for c in ('location', 'rotation_quaternion') + (('scale',) if name_scaled(pb.name) else ()): pb.keyframe_insert(c, frame=f + 1, group=pb.name)
    act.use_fake_user = True; act.use_cyclic = loop; act.frame_range = (1, frames + 1); act.use_frame_range = True
    arm.animation_data.action = None
    t = arm.animation_data.nla_tracks.new(); t.name = name; s = t.strips.new(name, 1, act); s.name = name; t.mute = True
    for pb in arm.pose.bones: pb.matrix_basis = Matrix()
    print('CLIP', name, frames + 1, flush=True); return act


def name_scaled(n): return n in ('gull',)


def use(arm, name, frame):
    for t in arm.animation_data.nla_tracks: t.mute = t.name != name
    arm.update_tag(); bpy.context.view_layer.update()
    bpy.context.scene.frame_set(int(frame), subframe=frame % 1)


# ------------------------------------------------------------------ van
def van_rig(obs):
    d = bpy.data.armatures.new('SV_Rig'); a = bpy.data.objects.new('SV_Rig', d); bpy.context.scene.collection.objects.link(a)
    piv = {}
    for o in obs:
        b = o.get('bone', 'chassis'); piv.setdefault(b, V(o.location))
    piv['chassis'] = V((0, 0, 1.6)) * SC; piv['root'] = V(); piv['ram'] = V((0, -5.4, 1.62)) * SC
    for w in ('FL', 'FR'): piv['steer_' + w] = piv['wheel_' + w]
    bpy.context.view_layer.objects.active = a; a.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    for n, p in piv.items(): b = d.edit_bones.new(n); b.head = p; b.tail = p + Y * .6; b.roll = 0
    for n in piv:
        if n == 'root': continue
        par = 'root' if n == 'chassis' or n.startswith(('steer', 'wheel_R')) else 'steer_' + n[-2:] if n.startswith('wheel') else 'shaka' if n in ('thumb', 'pinky') else 'chassis'
        d.edit_bones[n].parent = d.edit_bones[par]
    bpy.ops.object.mode_set(mode='OBJECT'); a.select_set(False); d.display_type = 'STICK'
    for o in obs:
        if o.data.users > 1: o.data = o.data.copy()   # weights live on the mesh, so wheels need their own
        g = o.vertex_groups.new(name=o.get('bone', 'chassis')); g.add(range(len(o.data.vertices)), 1, 'REPLACE')
        m = o.modifiers.new('Rig', 'ARMATURE'); m.object = a; o.parent = a
    return a


def van_clips(arm):
    I = Matrix.Identity(3); Z0 = V()
    W = ('FL', 'FR', 'RL', 'RR'); sd = lambda n: 1 if n.endswith(('L', '_A', '_C')) else -1
    def wheels(P, turn, splay=0, off=None):
        for w in W: P['wheel_' + w] = ((off or {}).get(w, Z0), rot(0, splay * sd(w), 0) @ rot(degrees(turn)), 1)
    degrees = math.degrees
    def fans(P, f): P['fan_L'] = (Z0, rot(0, f * 30, 0), 1); P['fan_R'] = (Z0, rot(0, -f * 30, 0), 1)
    def brow(P, tilt, drop=0, y=0):  # positive tilt = angry
        for t, s in (('L', 1), ('R', -1)): P['brow_' + t] = (V((0, y, -drop)), rot(0, -s * tilt, 0), 1)
    RAMP, HATCH = 121, -104
    def door(P, r, h):
        for t, s in (('L', 1), ('R', -1)): P['ramp_' + t] = (Z0, rot(0, s * RAMP * r, 0), 1); P['hatch_' + t] = (Z0, rot(0, s * HATCH * h, 0), 1)
    def fist(P, k):
        P['thumb'] = (V((-.1, -.52, .1)) * k, rot(0, -96 * k, 0), 1); P['pinky'] = (V((.12, -.3, .05)) * k, rot(148 * k, 0, 0), 1)

    def drive(f):
        t = tau * f / 24; P = {}
        P['chassis'] = (V((0, 0, .09 * sin(2 * t))), rot(.9 * sin(2 * t + .8), 1.1 * sin(t), 0), 1); wheels(P, t); fans(P, f); brow(P, 9 + 2 * sin(2 * t))
        P['shaka'] = (Z0, rot(7 * sin(2 * t - .6), 9 * sin(t - .8), 0), 1)
        for n in ('stack_L', 'stack_R'): P[n] = (Z0, rot(.8 * sin(4 * t), .9 * sin(4 * t + 1), 0), 1)
        for i, n in enumerate(('board_A', 'board_B', 'board_C')): P[n] = (V((0, 0, .03 + .03 * sin(2 * t + i))), rot(.8 * sin(2 * t + i), 0, 0), 1)
        return P
    clip(arm, 'Drive', 24, True, drive)

    def entrance(f):
        P = {}; k = Track(z=[(0, 2.6), (12, 0, 'in'), (17, -.5, 'out'), (25, .55), (33, -.22), (42, .08), (50, 0)], rx=[(0, -9), (12, -3, 'in'), (18, 5, 'out'), (27, -4), (36, 2), (50, 0)],
                         lift=[(0, 2.6), (12, 0, 'in')], b=[(0, -14), (14, -14), (20, 24, 'o'), (60, 14)], sh=[(0, -20), (12, -26), (17, 46, 'out'), (24, -38), (31, 28), (38, -18), (45, 11), (52, -5), (60, 0)])
        P['chassis'] = (Z * k('z', f), rot(k('rx', f), 0, 0), 1); wheels(P, tau * 2 * min(1, f / 40) ** .6, 0, {w: Z * k('lift', f) for w in ('RL', 'RR')}); fans(P, f)
        for w in ('FL', 'FR'): P['steer_' + w] = (Z * k('lift', f), I, 1)
        brow(P, k('b', f)); P['shaka'] = (Z0, rot(k('sh', f) * .5, k('sh', f), 0), 1)
        for n in ('board_A', 'board_B', 'board_C'): P[n] = (Z * .5 * bump(f, 13, 26), rot(5 * bump(f, 13, 26), 0, 0), 1)
        P['sign'] = (Z0, rot(16 * sin(f * 1.3) * math.exp(-max(0, f - 13) / 9) * (f > 12), 0, 0), 1); door(P, .05 * bump(f, 13, 22), .2 * bump(f, 13, 24)); return P
    clip(arm, 'Entrance', 60, False, entrance)

    def opened(f, sw=0):
        P = {'chassis': (V((0, 0, -.45 + .04 * sin(sw))), rot(0, 1.2 * sin(sw), 0), 1), 'shaka': (Z0, rot(0, 26 * sin(sw * 2), 0), 1)}
        door(P, 1, 1); wheels(P, 0); fans(P, f); brow(P, -10 + 3 * sin(sw * 2)); return P
    def opening(f):
        k = Track(z=[(0, 0), (7, -.6), (14, -.4), (20, -.45)], rx=[(0, 0), (6, 4, 'out'), (14, -1), (20, 0)], h=[(6, 0), (16, 1.08, 'out'), (22, 1)], r=[(9, 0), (22, 1, 'in'), (25, .955, 'out'), (28, 1, 'in')], b=[(0, 9), (12, -10)], sh=[(6, 0), (16, 30), (30, 0)])
        P = {'chassis': (Z * k('z', f), rot(k('rx', f), 0, 0), 1), 'shaka': (Z0, rot(-k('rx', f) * 4, k('sh', f), 0), 1)}; door(P, k('r', f), k('h', f)); wheels(P, 0); fans(P, f); brow(P, k('b', f)); return P
    clip(arm, 'Doors_Open', 30, False, opening); clip(arm, 'Doors_Drop_Loop', 48, True, lambda f: opened(f, tau * f / 48)); clip(arm, 'Doors_Close', 24, False, lambda f: opening(30 - f * 30 / 24))

    def ram(f):
        k = Track(y=[(0, 0), (26, 1.0), (34, 1.1), (38, -1.25, 'in'), (44, -1.25), (60, 0)], cy=[(0, 0), (30, .55), (34, .6), (39, -.5, 'in'), (60, 0)], rx=[(0, 0), (26, -5), (34, -5.5), (39, 6, 'in'), (46, -2), (60, 0)],
                  b=[(0, 9), (14, 27), (44, 27), (60, 9)], d=[(0, 0), (14, .22), (44, .22), (60, 0)], fi=[(3, 0), (15, 1, 'o'), (46, 1), (60, 0)], sh=[(0, 0), (30, -24), (34, -28), (39, 58, 'in'), (45, -18), (52, 10), (60, 0)], w=[(0, 0), (34, 4), (40, 6, 'l'), (60, 7)])
        j = (.05 if 14 < f < 35 else 0) * (1 if f % 2 else -1)
        P = {'chassis': (V((j, k('cy', f), 0)), rot(k('rx', f), j * 9, 0), 1), 'ram': (Y * k('y', f), I, 1), 'shaka': (Z0, rot(k('sh', f), 0, 0), 1)}
        fist(P, k('fi', f)); wheels(P, tau * k('w', f)); fans(P, f * (2 if 10 < f < 40 else 1)); brow(P, k('b', f), k('d', f), 0); return P
    clip(arm, 'Ram', 60, False, ram)

    def breakdown(f):
        k = Track(z=[(0, 0), (22, .12), (30, -1.32, 'in'), (35, -1.02, 'out'), (40, -1.32, 'in')], rx=[(22, 0), (30, 3), (36, -1.5), (42, 1)], ry=[(22, 0), (31, -5), (37, 2), (44, -3)], sp=[(18, 0), (30, 62, 'in'), (34, 54), (40, 64)],
                  ry1=[(14, 0), (24, -1.3, 'in'), (90, -1.3)], rz=[(14, 0), (24, -1.18, 'in')], rr=[(14, 0), (24, 16, 'in')], r=[(26, 0), (38, .74, 'in'), (42, .68), (46, .74)], h=[(22, 0), (28, 1.35, 'out'), (36, .2, 'in'), (42, .5), (50, .3)],
                  sh=[(0, 0), (20, 20), (30, -40), (38, 95, 'in'), (44, 66), (50, 90), (56, 78), (64, 84)], b=[(0, 9), (8, -24, 'o'), (90, -24)], st=[(20, 0), (32, 30), (38, 22), (44, 26)], sg=[(24, 0), (30, 42, 'in'), (36, 20), (42, 34), (50, 28)])
        q = max(0, 1 - f / 26) * (f > 0); j = .07 * q * (1 if f % 2 else -1); P = {'chassis': (V((j, 0, k('z', f))), rot(k('rx', f), k('ry', f) + j * 20, 0), 1)}
        sp = k('sp', f); wheels(P, tau * 1.2 * ease(f / 40), sp, {w: V((sd(w) * sp / 64 * .72, (.35 if w[0] == 'R' else -.25) * sp / 64, -.0 * sp - .62 * sp / 64)) for w in W})
        P['ram'] = (V((0, k('ry1', f), .0 - 0)) + Z * (k('rz', f) * .0 + .0), rot(k('rr', f), 0, 0), 1); door(P, k('r', f), k('h', f)); brow(P, k('b', f)); fans(P, 40 * (1 - math.exp(-f / 18)))
        P['shaka'] = (Z0, rot(k('sh', f) * .55, k('sh', f) * .8, 0), 1); P['sign'] = (Z0, rot(0, 0, 0) @ rot(k('sg', f), k('sg', f) * .5, 0), 1)
        P['stack_L'] = (Z0, rot(-k('st', f) * .4, k('st', f), 0), 1); P['stack_R'] = (Z0, rot(-k('st', f) * .9, -k('st', f) * .4, 0), 1)
        for i, (n, s) in enumerate((('board_A', 1), ('board_B', -1), ('board_C', 1))): e = ease((f - 26 - 3 * i) / 16); P[n] = (V((s * 1.6 * e, 0, -1.6 * e * e)), rot(0, s * 52 * e, 0), 1)
        return P
    clip(arm, 'Breakdown', 90, False, breakdown)
