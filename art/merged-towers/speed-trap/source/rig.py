"""The skeleton: one bone per moving part, all of them along the axes of the tower, so a bone turns the way moves.py says."""
import os

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/tower.py', encoding='utf8').read())
moves = _load('speed_trap_moves', HERE + '/moves.py')            # the lifeguard tower has a moves.py too

BONES = {                       # bone: parent, part that has its pivot
    'glare_sway': ('root', 'GL_Shaft'), 'glare_neck': ('glare_sway', 'GL_Gallery'), 'glare_turn': ('glare_neck', 'ST_Neck'), 'glare_head': ('glare_turn', 'GL_Hood'),
    'glare_eye': ('glare_head', 'GL_Eye'), 'glare_pupil': ('glare_eye', 'GL_Pupil'), 'glare_lid_top': ('glare_head', 'GL_LidTop'), 'glare_lid_bottom': ('glare_head', 'GL_LidBottom'),
    'glare_brow_L': ('glare_head', 'GL_Brow_L'), 'glare_brow_R': ('glare_head', 'GL_Brow_R'), 'glare_vane': ('glare_head', 'GL_Vane'), 'glare_shutter': ('glare_head', 'ST_Shutter'),
    'glare_bulb': ('glare_head', 'ST_Bulb'), 'glare_flash': ('glare_head', 'ST_Flash'), 'glare_days': ('root', 'GL_Counter'), 'glare_zero': ('root', 'GL_KO_Counter'),
    'photo': ('root', 'ST_Photo'), 'light_red': ('root', 'ST_Mirror_red'), 'light_blue': ('root', 'ST_Mirror_blue'),
    'whistler_tail_L': ('root', 'LP_Tail_L'), 'whistler_tail_R': ('root', 'LP_Tail_R'), 'whistler_body': ('root', 'LP_Body'), 'whistler_head': ('whistler_body', 'LP_Head'),
    'whistler_cap': ('whistler_head', 'ST_Cap'), 'whistler_receipts': ('whistler_head', 'ST_Receipts'), 'whistler_whistle': ('whistler_body', 'LP_Whistle'),
    'clipboard': ('whistler_body', 'ST_Clipboard'), 'pencil': ('whistler_body', 'ST_Pencil'),
    **{'whistler_%s_%s' % (b, s): ('whistler_' + p, 'LP_%s_%s' % (a, s)) for s in 'LR' for b, a, p in (
        ('eye', 'Eye', 'head'), ('lid', 'Lid', 'head'), ('brow', 'Brow', 'head'), ('pad', 'Pad', 'head'), ('arm', 'UpArm', 'body'), ('cord', 'Cord', 'body'))},
    'whistler_flipper_L': ('whistler_arm_L', 'LP_Flipper_L'), 'whistler_flipper_R': ('whistler_arm_R', 'LP_Flipper_R')}


def skeleton():
    data = bpy.data.armatures.new('SpeedTrap')
    rig = bpy.data.objects.new('SpeedTrap', data)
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
            b.head = PARTS[piece][0].matrix_world.translation
            b.tail = b.head + Y * .8
            if 'cord' in name:                                  # a cord runs along its bone and is stretched along it
                s = name[-1]
                b.tail = WHISTLER @ (moves.WHISTLE + V((0, -.06, .60)))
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
        if 'cord' in name:
            old, new = p.bone.tail_local - p.bone.head_local, WHISTLER @ v - p.bone.head_local
            m = p.bone.matrix_local.to_3x3().to_quaternion()
            p.rotation_quaternion = m.inverted() @ old.rotation_difference(new) @ m
            p.scale = (1, new.length / old.length, 1)
            continue
        p.location, p.rotation_quaternion, p.scale = v


def skin(rig, parts, name):
    """Joins parts into one mesh. Every part follows its one bone."""
    for o in parts:
        bone = BONE_OF[o]
        o.vertex_groups.clear()
        o.vertex_groups.new(name=bone).add(list(range(len(o.data.vertices))), 1, 'REPLACE')
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1: bpy.ops.object.join()
    o = parts[0]
    o.name = o.data.name = name
    o.data.transform(o.matrix_world)
    o.matrix_world = Matrix.Identity(4)
    o.parent = rig
    m = o.modifiers.new('SpeedTrap', 'ARMATURE')
    m.object = rig
    return o


BONE_OF = {}


def assemble():
    """The finished tower with its skeleton: SpeedTrap, SpeedTrap_Mesh and SpeedTrap_Flash."""
    build()
    rig = skeleton()
    BONE_OF.update({o: b for o, b in PARTS.values()})
    skin(rig, [o for n, (o, b) in PARTS.items() if b and n != 'ST_Flash'], 'SpeedTrap_Mesh')
    skin(rig, [PARTS['ST_Flash'][0]], 'SpeedTrap_Flash')
    PARTS['SurferTicket'][0].hide_render = True
    return rig
