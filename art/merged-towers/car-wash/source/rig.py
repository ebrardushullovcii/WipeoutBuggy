"""The skeleton: one bone per moving part, all of them along the axes of the tower, so a bone turns the way moves.py says."""
import os
import types

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/tower.py', encoding='utf8').read())
moves = _load('car_wash_moves', HERE + '/moves.py')                  # other towers have a moves.py too

BONES = {                       # bone: parent, part that has its pivot
    'riptide_yaw': ('root', 'RT_Carriage'), 'riptide_head': ('riptide_yaw', 'RT_Nozzle'), 'riptide_cap': ('riptide_head', 'CW_Cap'), 'riptide_water': ('riptide_head', 'CW_Water'), 'riptide_drop': ('riptide_head', 'CW_Drop'),
    'gusto_yaw': ('root', 'GF_Yaw'), 'gusto_head': ('gusto_yaw', 'GF_Tilt'), 'gusto_rotor': ('gusto_head', 'GF_Rotor'), 'gusto_scarf': ('gusto_yaw', 'GF_ScarfTail'), 'gusto_brows': ('gusto_head', 'GF_Brows'), 'gusto_turban': ('gusto_head', 'CW_Turban'),
    **{'riptide_lid_' + s: ('riptide_head', 'RT_Lid_' + s) for s in 'LR'}, **{'gusto_lid_' + s: ('gusto_head', 'GF_Lid_' + s) for s in 'LR'},
    **{'gusto_moustache_' + s: ('gusto_head', 'CW_Moustache_' + s) for s in 'LR'}, **{'sparkle_' + s: ('gusto_moustache_' + s, 'CW_Sparkle_' + s) for s in 'LR'},
    'brush_L': ('root', 'CW_Brush_L'), 'brush_R': ('root', 'CW_Brush_R'), 'roller_lift': ('root', 'CW_Carriage'), 'roller': ('roller_lift', 'CW_Roller'), 'curtain': ('root', 'CW_Curtain'),
    'light_go': ('root', 'CW_LightGo'), 'light_wait': ('root', 'CW_LightWait'), 'free_wax': ('root', 'CW_FreeWax'), 'foam': ('root', 'CW_Foam'), 'periscope': ('root', 'CW_Periscope'),
    **{'bubbles_%d' % i: ('root', 'CW_Bubbles_%d' % i) for i in (1, 2, 3)},
    **{'arm_' + s: ('root', 'CW_Arm_' + s) for s in 'LR'}, **{'forearm_' + s: ('arm_' + s, 'CW_Forearm_' + s) for s in 'LR'}, **{'hand_' + s: ('root', 'CW_Hand_' + s) for s in 'LR'}}
BONE_OF = {}


def skeleton(name='CarWash', bones=BONES):
    data = bpy.data.armatures.new(name)
    rig = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    b = data.edit_bones.new('root')
    b.head, b.tail = (0, 0, 0), (0, 1.5, 0)
    todo = dict(bones)
    while todo:
        for bone, (parent, piece) in list(todo.items()):
            if parent not in data.edit_bones: continue
            b = data.edit_bones.new(bone)
            b.head = PARTS[piece][0].matrix_world.translation
            b.tail = b.head + Y * .8
            b.parent = data.edit_bones[parent]
            del todo[bone]
    bpy.ops.object.mode_set(mode='OBJECT')
    data.display_type = 'STICK'
    for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'
    return rig


JOINTS = None


def set_pose(rig, clip, frame):
    global JOINTS
    if JOINTS is None: JOINTS = types.SimpleNamespace(**{k: globals()[k] for k in ('EYES', 'RIPTIDE', 'GUSTO', 'SHOULDER', 'ELBOW', 'REST_WRIST', 'REST_HAND', 'WRIST', 'UPPER', 'LOWER', 'elbow')}, where=None)
    for name, v in moves.pose(clip, frame, JOINTS).items():
        p = rig.pose.bones[name]
        p.location, p.rotation_quaternion, p.scale = v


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
    m = o.modifiers.new(rig.name, 'ARMATURE')
    m.object = rig
    return o


def assemble():
    """The finished tower with its skeleton: CarWash and CarWash_Mesh."""
    build()
    rig = skeleton()
    BONE_OF.update({o: b for o, b in PARTS.values()})
    skin(rig, [o for o, b in PARTS.values()], 'CarWash_Mesh')
    return rig
