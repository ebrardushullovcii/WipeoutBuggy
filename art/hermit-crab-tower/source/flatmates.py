"""The three flatmates that run on their own: one skeleton, three bodies, three clips. Writes ../flatmates.blend and ../flatmates.json:   python flatmates.py"""
import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
bpy.ops.wm.read_factory_settings(use_empty=True)
from kit import *  # noqa: E402,F403
from joints import *  # noqa: E402,F403

scn = bpy.context.scene
materials()
start()
exec(compile(open(HERE + '/mates.py', encoding='utf8').read(), 'mates.py', 'exec'))
UP, FPS = V((0, 0, 1)), 30
bone = lambda part: part.replace('.', '_')
BONES = [bone(p) for p in MATE_PARTS]
KINDS = ('Teapot', 'Boot', 'Bucket')

# ---- one skeleton for all three. Every bone points up, so its axes are the crab's own axes --------------------------------------
arm_ = bpy.data.armatures.new('Flatmate_Rig')
rig = bpy.data.objects.new('Flatmate', arm_)
scn.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
for n, p in [('root', V((0, 0, 0)))] + [(bone(q), MATE_PIVOT[q]) for q in MATE_PARTS]:
    b = arm_.edit_bones.new(n)
    b.head, b.tail = p, p + V((0, 0, .2))
    if n != 'root': b.parent = arm_.edit_bones['root' if n == 'body' or n.startswith('leg') else 'body']
bpy.ops.object.mode_set(mode='OBJECT')
arm_.display_type = 'STICK'

# ---- bodies: every piece hangs on one bone, so nothing bends ----------------------------------------------------------------------
facts = {}
for kind in KINDS:
    start()
    own = []
    for part in MATE_PARTS:
        a = len(G.vs)
        mate(kind, part)
        own += [bone(part)] * (len(G.vs) - a)
    full = done('Flatmate_' + kind + '_LOD0', O)
    for k in list(full.keys()): del full[k]
    group = {n: full.vertex_groups.new(name=n) for n in BONES}
    for n in BONES: group[n].add([i for i, q in enumerate(own) if q == n], 1, 'REPLACE')
    count = [tris(full)]
    for lod, ratio in ((1, .45), (2, .18)):
        o = full.copy()
        o.data = full.data.copy()
        o.name = o.data.name = 'Flatmate_%s_LOD%d' % (kind, lod)
        scn.collection.objects.link(o)
        m = o.modifiers.new('d', 'DECIMATE')
        m.ratio, m.use_collapse_triangulate = ratio, True
        for q in bpy.context.selected_objects: q.select_set(False)
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.modifier_apply(modifier='d')
        count.append(tris(o))
    for o in [full] + [bpy.data.objects['Flatmate_%s_LOD%d' % (kind, k)] for k in (1, 2)]:
        o.parent = rig
        o.modifiers.new('Armature', 'ARMATURE').object = rig
        o.hide_viewport = o.hide_render = kind != 'Teapot' or not o.name.endswith('0')
    facts[kind] = dict(triangles=count, height=round(max(v.co.z for v in full.data.vertices), 2))

# ---- clips ------------------------------------------------------------------------------------------------------------------------
SWING, WALK_T = 24, .5
q_ = lambda x=0, y=0, z=0: Euler((radians(x), radians(y), radians(z))).to_quaternion()
reach = .46                                                     # how far a foot is from its joint, seen from above


def legs(ph, swing=SWING, lift=26):
    out = {}
    for l in LEGS:
        s = SIDE[l[0]]
        u = (ph + (0 if l in ('L1', 'R2', 'L3') else .5)) % 1
        a = -1 + 4 * u if u < .5 else 1 - 2 * (u - .5) / .5 * 1.
        up = 0 if u < .5 else sin(pi * (u - .5) / .5)
        out['leg_' + l] = (q_(0, -s * lift * up, 0) @ q_(0, 0, s * swing * a), None)
    return out


def walk_(t):
    ph = t / WALK_T
    out = legs(ph)
    out['body'] = (q_(-4 + 3 * sin(2 * tau * ph), 7 * sin(tau * ph), 4 * cos(tau * ph)), V((0, 0, .05 * abs(sin(tau * ph)))))
    for n, s in SIDE.items():
        out['eye_' + n] = (q_(10 * sin(2 * tau * ph - .8), 6 * sin(tau * ph - .6)), None)
        out['claw_' + n] = (q_(-20 + 14 * sin(tau * ph + (0 if s > 0 else pi)), 0, 0), None)
    return out


def pinch_(t):
    a = 0 if t < 0 else min(1, t / .14)
    hit = 0 if t < .14 else min(1, ((t - .14) / .09)) ** 2
    back = 0 if t < .32 else min(1, (t - .32) / .28)
    back = back * back * (3 - 2 * back)
    up, dn = a * (1 - hit), hit * (1 - back)
    out = {'leg_' + l: (q_(0, 0, 0), None) for l in LEGS}
    out['body'] = (q_(-14 * up + 16 * dn), V((0, .10 * up - .22 * dn, .06 * up)))
    for n, s in SIDE.items():
        out['claw_' + n] = (q_(-34 * up + 46 * dn, 0, 26 * s * up - 34 * s * dn), None)
        out['eye_' + n] = (q_(-12 * up + 20 * dn, s * 8 * up), None)
    return out


def idle_(t):
    w = sin(tau * t / 2)
    out = {'leg_' + l: (q_(0, 0, 0), None) for l in LEGS}
    out['body'] = (q_(0, 2.5 * w), V((0, 0, .02 * sin(2 * tau * t / 2))))
    for n, s in SIDE.items():
        out['eye_' + n] = (q_(0, 12 * w, 0) @ q_(6 * sin(tau * t / 2 + s)), None)
        out['claw_' + n] = (q_(10 * max(0, sin(2 * tau * t / 2 + (0 if s > 0 else pi)))), None)
    return out


step = 4 * reach * sin(radians(SWING))
CLIPS = {'Walk': (walk_, WALK_T, True, dict(metres_per_loop=round(step, 2), metres_per_second=round(step / WALK_T, 2))), 'Pinch': (pinch_, .6, False, dict(hit_at=.23)), 'Idle': (idle_, 2., True, {})}
for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'
rig.animation_data_create()
scn.render.fps = FPS
info = {}
for name, (f, seconds, loop, more) in CLIPS.items():
    act = bpy.data.actions.new('Flatmate_' + name)
    act.use_fake_user = True
    rig.animation_data.action = act
    n = round(seconds * FPS)
    last = {}
    for k in range(n + 1):
        A = f(0 if loop and k == n else k / FPS)
        for b in BONES:
            q, l = A.get(b, (q_(), None))
            R = rig.data.bones[b].matrix_local.to_quaternion()
            q = R.inverted() @ q @ R
            if b in last and q.dot(last[b]) < 0: q = -q
            last[b] = q
            pb = rig.pose.bones[b]
            pb.rotation_quaternion = q
            pb.keyframe_insert('rotation_quaternion', frame=k + 1)
            if b == 'body':
                pb.location = R.inverted() @ (l or V((0, 0, 0)))
                pb.keyframe_insert('location', frame=k + 1)
    for c in act.layers[0].strips[0].channelbags[0].fcurves:
        for k_ in c.keyframe_points: k_.interpolation = 'LINEAR'
    t = rig.animation_data.nla_tracks.new()
    t.name = act.name
    st = t.strips.new(act.name, 1, act)
    t.mute = name != 'Walk'
    info[act.name] = dict(seconds=seconds, frames=n, loop=loop, **more)
rig.animation_data.action = None
scn.frame_start, scn.frame_end = 1, round(WALK_T * FPS)
json.dump(dict(units='metres, Z up, front -Y, origin on the ground', fps=FPS, bones=['root'] + BONES, bodies=facts, clips=info), open(D + '/flatmates.json', 'w'), indent=1)
for i in bpy.data.images:                                      # the same picture as the tower's, a quarter of the size. The game uses the tower's material
    if i.size[0] > 1024: i.scale(i.size[0] // 4, i.size[1] // 4)
    i.pack()
    i.filepath = i.filepath_raw = '//' + i.name
    for q in i.packed_files: q.filepath = '//' + i.name
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=D + '/flatmates.blend', compress=True)
print('OUT', facts, info)
