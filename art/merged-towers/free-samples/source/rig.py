"""The skeleton: one bone per moving part, all of them along the axes of the tower, so a bone turns the way moves.py says."""
import os
import types

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/tower.py', encoding='utf8').read())
shape_ = types.ModuleType('free_shape')                          # moves.py needs to know where things are


def places():
    """Big Phony's arms are only known once he has been built, so moves.py is loaded after that."""
    global moves
    shape_.__dict__.update({k: globals()[k] for k in 'SHOULDER HAND ALONG FLAT POLE UPPER LOWER KNOB basis'.split()})
    shape_.PHONY_ARMS = towers.PHONY_ARMS
    shape_.PHONY_POLE = {'L': V((-19, -.5, 9)), 'R': V((1, -.5, 9.5))}
    sys.modules['free_shape'] = shape_
    moves = _load('free_moves', HERE + '/moves.py')


BONES = {                       # bone: parent, part that has its pivot
    'phony_body': ('root', 'BP_Body'), 'phony_wig': ('phony_body', 'FS_Wig'), 'phony_cherry': ('phony_wig', 'FS_Cherry'), 'phony_mouth': ('phony_body', 'BP_Mouth'), 'phony_wow': ('phony_body', 'BP_Wow'),
    **{'phony_%s_%s' % (k, s): ('phony_body', 'BP_%s_%s' % (k.title(), s)) for s in 'LR' for k in ('eye', 'lid', 'brow')},
    **{k: v for s in 'LR' for k, v in {'phony_upper_' + s: ('phony_body', 'BP_Upper_' + s), 'phony_fore_' + s: ('phony_upper_' + s, 'BP_Fore_' + s), 'phony_hand_' + s: ('phony_fore_' + s, 'BP_Hand_' + s)}.items()},
    'penguin_head': ('root', 'BF_Head'), 'penguin_cap': ('penguin_head', 'BF_Hat'), 'beak_top': ('penguin_head', 'BF_BeakTop'), 'beak_bottom': ('penguin_head', 'BF_BeakBottom'),
    **{'penguin_%s_%s' % (k, s): ('penguin_head', 'BF_%s_%s' % (k.title(), s)) for s in 'LR' for k in ('pupil', 'lid')},
    **{k: v for s in 'LR' for k, v in {'penguin_arm_' + s: ('root', 'BF_UpArm_' + s), 'penguin_forearm_' + s: ('penguin_arm_' + s, 'BF_Forearm_' + s),
                                       'penguin_mitten_' + s: ('penguin_forearm_' + s, 'BF_Mitten_' + s)}.items()},
    'fridge_door': ('root', 'BF_Door'), 'bag_tray': ('root', 'FS_Tray'), 'bag_kick': ('bag_tray', 'FS_Kicker'), 'bag': ('bag_kick', None),
    'pull': ('root', 'FS_Pull'), 'blind': ('root', 'FS_Blind'), 'sold': ('root', 'FS_SoldOut'), 'ice_top': ('phony_body', 'FX_IceTop'), 'ice_low': ('root', 'FX_IceLow')}
MESHES = {'FreeSamples_Mesh': lambda n: n != 'FX_IceSkin', 'FreeSamples_Ice': lambda n: n == 'FX_IceSkin'}


def skeleton():
    data = bpy.data.armatures.new('FreeSamples')
    rig = bpy.data.objects.new('FreeSamples', data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    b = data.edit_bones.new('root')
    b.head, b.tail = (0, 0, 0), (0, 1.5, 0)
    todo = dict(BONES)
    while todo:
        for name, (parent, piece) in list(todo.items()):
            if parent not in data.edit_bones: continue
            b = data.edit_bones.new(name)
            b.head = PARTS[piece][0].location if piece else BAG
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
    m = o.modifiers.new('FreeSamples', 'ARMATURE')
    m.object = rig
    return o


def assemble():
    """The finished tower with its skeleton, straight from the build."""
    build()
    places()
    bpy.context.view_layer.update()
    rig = skeleton()
    BONE_OF.update({o: b for o, b in PARTS.values()})
    for name, mine in MESHES.items(): skin(rig, [o for n, (o, b) in PARTS.items() if b and mine(n)], name)
    for n in GROUND: PARTS[n][0].hide_render = True
    return rig
