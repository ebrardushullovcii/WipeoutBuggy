"""The skeleton: one bone per moving part, all of them along the axes of the tower, so a bone turns the way moves.py says."""
import os
import types

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/tower.py', encoding='utf8').read())
shape_ = types.ModuleType('zapper_shape')                        # moves.py needs to know where things are
shape_.__dict__.update({k: globals()[k] for k in 'SHOULDER ELBOW WRIST FINGERS PALM TOUCH LIFT_LOW LIFT_HIGH LID_OPEN WIRE_LONG on_wire basis'.split()})
shape_.AXES = towers.AXES
shape_.FEELER_TIP = {s: old('P', k * 4.4, -3.8, 16.6) for s, k in (('L', -1), ('R', 1))}
sys.modules['zapper_shape'] = shape_
moves = _load('zapper_moves', HERE + '/moves.py')

PARENT = {                      # bone: the bone it hangs from. Where it sits comes from its first part
    'livewire_head': 'root', 'livewire_switch': 'root', 'swatter': 'livewire_arm_L',
    **{b: 'livewire_head' for b in 'livewire_jaw livewire_hair livewire_cap livewire_eye_L livewire_eye_R livewire_lid_L livewire_lid_R livewire_brow_L livewire_brow_R livewire_arm_L livewire_arm_R'.split()},
    'spark_a': 'livewire_arm_R', 'spark_b': 'livewire_arm_R',
    'phony': 'root', **{b: 'phony' for b in 'phony_mouth phony_wow duck moth_sign'.split()},
    **{b + s: p + (s if p[-1] == '_' else '') for s in 'LR' for b, p in (('phony_eye_', 'phony'), ('phony_lid_', 'phony'), ('phony_brow_', 'phony'), ('phony_upper_', 'phony'), ('phony_fore_', 'phony_upper_'), ('phony_hand_', 'phony_fore_'),
                                                                        ('wing_', 'phony'), ('feeler_', 'phony'))},
    'lamp': 'root', **{b: 'lamp' for b in 'heart halo light_a light_b lid lift spring out zap_a zap_b burst'.split()}, 'bag': 'lift',
    **{'%s_%d' % (b, k): 'root' for b in ('pulse', 'smoke') for k in (1, 2, 3)}}
PLACE = {'bag': V((0, 0, LIFT_HIGH)), 'phony': V((9.7, 0, 0)), 'lamp': V((0, 0, FOOT))}
EFFECTS = ('BZ_Zap_A', 'BZ_Zap_B', 'BZ_Burst')
MESHES = {'BugZapper_Mesh': lambda n: n != 'BZ_Halo' and n not in EFFECTS, 'BugZapper_Halo': lambda n: n == 'BZ_Halo', 'BugZapper_Zap': lambda n: n in EFFECTS}


def skeleton():
    data = bpy.data.armatures.new('BugZapper')
    rig = bpy.data.objects.new('BugZapper', data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    b = data.edit_bones.new('root')
    b.head, b.tail = (0, 0, 0), (0, 1.5, 0)
    at = dict(PLACE)
    for o, bone in PARTS.values(): at.setdefault(bone, o.location.copy())
    todo = dict(PARENT)
    while todo:
        for name, parent in list(todo.items()):
            if parent not in data.edit_bones: continue
            b = data.edit_bones.new(name)
            b.head = at[name]
            b.tail = b.head + Y * .8
            b.parent = data.edit_bones[parent]
            del todo[name]
    bpy.ops.object.mode_set(mode='OBJECT')
    data.display_type = 'STICK'
    for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'
    return rig


def set_pose(rig, clip, frame):
    where = {b.name: b.head_local.copy() for b in rig.data.bones}
    for name, v in moves.pose(clip, frame, where).items():
        p = rig.pose.bones[name]
        p.location, p.rotation_quaternion, p.scale = v


BONE_OF = {}


def skin(rig, parts, name):
    """Joins parts into one mesh. Every part follows its one bone."""
    for o in parts:
        o.vertex_groups.clear()
        o.vertex_groups.new(name=BONE_OF[o]).add(list(range(len(o.data.vertices))), 1, 'REPLACE')
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1: bpy.ops.object.join()
    o = parts[0]
    o.name = o.data.name = name
    o.data.transform(o.matrix_world)
    o.matrix_world = Matrix.Identity(4)
    o.parent = rig
    m = o.modifiers.new('BugZapper', 'ARMATURE')
    m.object = rig
    return o


def assemble():
    """The finished tower with its skeleton, straight from the build."""
    build()
    bpy.context.view_layer.update()
    rig = skeleton()
    BONE_OF.update({o: b for o, b in PARTS.values()})
    for name, mine in MESHES.items(): skin(rig, [o for n, (o, b) in PARTS.items() if b and mine(n)], name)
    return rig
