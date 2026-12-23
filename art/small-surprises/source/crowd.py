"""The crowd's body: its skeleton, poses and clips for all six looks. Used by lunch.py, mirage.py and safety.py."""
from pack import *
import types
CROWD = os.path.join(ART_, 'surfers', 'crowd', 'surfer-crowd.blend')
_a = sys.argv; sys.argv = ['x']; NS = {'__file__': os.path.join(ART_, 'more-weapons', 'source', 'surfers.py'), '__name__': 'poses'}; sys.modules.setdefault('openvdb', types.ModuleType('openvdb')); exec(open(NS['__file__'], encoding='utf8').read(), NS); sys.argv = _a      # the weapons' own way to pose a surfer
pose, bone_to, world_turn, E3 = NS['pose'], NS['bone_to'], NS['world_turn'], NS['E3']
kit.ROOT = HOME; kit.MAPS = os.path.join(HERE, 'maps')


def surfer_rig():
    """Their skeleton with its 21 bones, without anybody on it. Call it after start()."""
    with bpy.data.libraries.load(CROWD) as (a, b): b.objects = ['surfer-kip_LOD1']
    o = b.objects[0]; arm = o.parent; bpy.context.scene.collection.objects.link(arm); bpy.context.scene.collection.objects.link(o); arm.animation_data_clear(); arm.location = (0, 0, 0); arm['kip'] = o.name; o.hide_render = True; arm.name = 'Surfer'; o.modifiers.clear(); o.modifiers.new('Rig', 'ARMATURE').object = arm
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    arm.animation_data_create(); return arm
def where(arm, bone, tail=False): p = arm.pose.bones[bone]; return p.tail.copy() if tail else p.head.copy()
def reach(arm, side, target, elbow, body=(0, 0, 0)):
    """Bends one arm so that the wrist gets to a place. elbow: which way it points."""
    u, f, h = ['%s.%s' % (n, side) for n in ('upperarm', 'forearm', 'hand')]; A = where(arm, u); B = arm.pose.bones; l1 = (B[f].bone.head_local - B[u].bone.head_local).length; l2 = (B[h].bone.head_local - B[f].bone.head_local).length; d = V(target) - A; L = min(d.length, (l1 + l2) * .999); d.normalize(); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); s = V(elbow) - d * V(elbow).dot(d); s.normalize(); k = A + d * x + s * max(0, l1 * l1 - x * x) ** .5; R0 = E3(*body); I = R0.transposed(); bone_to(arm, u, I @ (k - A), R0); bone_to(arm, f, I @ (A + d * L - k), R0)
def step(arm, side, target, knee, foot=(0, 0, 0), body=(0, 0, 0)):
    """The same for a leg: the ankle gets to a place."""
    u, f, h = ['%s.%s' % (n, side) for n in ('thigh', 'calf', 'foot')]; A = where(arm, u); B = arm.pose.bones; l1 = (B[f].bone.head_local - B[u].bone.head_local).length; l2 = (B[h].bone.head_local - B[f].bone.head_local).length; d = V(target) - A; L = min(d.length, (l1 + l2) * .999); d.normalize(); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); s = V(knee) - d * V(knee).dot(d); s.normalize(); k = A + d * x + s * max(0, l1 * l1 - x * x) ** .5; R0 = E3(*body); I = R0.transposed(); bone_to(arm, u, I @ (k - A), R0); bone_to(arm, f, I @ (A + d * L - k), R0); world_turn(arm, h, E3(*foot))
def turn_hand(arm, side, r): world_turn(arm, 'hand.' + side, E3(*r))
def ground(arm, z=.0):
    """How deep the lowest point of the body is. Moves the hips so that it touches z."""
    o = bpy.data.objects[arm['kip']]; bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); board = o.vertex_groups['board'].index; low = min(v.co.z for v in m.vertices if not any(g.group == board and g.weight > .5 for g in v.groups)); e.to_mesh_clear(); p = arm.pose.bones['pelvis']; p.location = p.location + p.bone.matrix_local.to_3x3().transposed() @ V((0, 0, z - low)); bpy.context.view_layer.update(); return z - low
def snapshot(arm): return {p.name: (p.location.copy(), p.rotation_quaternion.copy(), p.scale.copy()) for p in arm.pose.bones}
def mixed(a, b, t): return {n: (a[n][0].lerp(b[n][0], t), a[n][1].slerp(b[n][1] if a[n][1].dot(b[n][1]) >= 0 else -b[n][1], t), a[n][2].lerp(b[n][2], t)) for n in a}
def apply(arm, s):
    for n, (t, q, z) in s.items(): p = arm.pose.bones[n]; p.location, p.rotation_quaternion, p.scale = t, q, z
    bpy.context.view_layer.update()
def idle(arm):
    """The first frame of the crowd's own Idle, so a clip can start and end there."""
    with bpy.data.libraries.load(CROWD) as (a, b): b.actions = ['Idle']
    arm.animation_data.action = b.actions[0]; arm.animation_data.action_slot = b.actions[0].slots[0]; bpy.context.scene.frame_set(int(b.actions[0].frame_range[0])); s = snapshot(arm); arm.animation_data.action = None; bpy.data.actions.remove(b.actions[0]); return s
def clip(arm, name, frames, fn, loop=False):
    """fn(frame from 0) returns a snapshot. Frame 1 is the first, a loop ends on a copy of it. The surfboard is shrunk away."""
    act = bpy.data.actions.new(name); last = {}; keys = {}
    for i in range(frames + 1):
        for n, (t, q, z) in fn(0 if loop and i == frames else i).items():
            if n in last and last[n].dot(q) < 0: q = -q
            last[n] = q.copy(); keys.setdefault(n, []).append((*t, *q, *((.001,) * 3 if n == 'board' else z)))
    apply(arm, {n: (V((0, 0, 0)), Quaternion((1, 0, 0, 0)), V((1, 1, 1))) for n in keys}); arm.animation_data.action = act
    for b in keys:
        for path in ('location', 'rotation_quaternion', 'scale'): arm.pose.bones[b].keyframe_insert(path, frame=1, group=b)
    cv = {(q.data_path, q.array_index): q for l in act.layers for s in l.strips for cb in s.channelbags for q in cb.fcurves}
    for b, k in keys.items():
        k = np.array(k, F)
        for path, o, w in (('location', 0, 3), ('rotation_quaternion', 3, 4), ('scale', 7, 3)):
            for j in range(w): c = cv['pose.bones["%s"].%s' % (b, path), j]; v = k[:, o + j]; x = np.arange(1, len(v) + 1, dtype=F); c.keyframe_points.add(len(v) - 1); c.keyframe_points.foreach_set('co', np.stack([x, v], 1).ravel()); c.keyframe_points.foreach_set('interpolation', [1] * len(v)); c.update()
    act.use_frame_range = True; act.frame_start, act.frame_end = 1, frames + 1; act.use_cyclic = loop; act.use_fake_user = True; arm.animation_data.action = None; t = arm.animation_data.nla_tracks.new(); t.name = name; t.strips.new(name, 1, act); t.mute = True
    for b in arm.pose.bones: b.matrix_basis = Matrix.Identity(4)
    print('RESULT clip', name, 'frames 1 to', frames + 1, 'loop' if loop else 'once', flush=True)
def done(arm): o = bpy.data.objects[arm['kip']]; bpy.data.objects.remove(o); del arm['kip']
