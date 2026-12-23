"""The skeleton: one bone per moving part, all of them along the axes of the tower, so a bone turns the way moves.py says. Only the sleeves lie along their arm, so they can get longer."""
import os

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/tower.py', encoding='utf8').read())
moves = _load('eel_moves', HERE + '/moves.py')
ARMS = dict(SHOULDER=SHOULDER, HAND=HAND, POLE=POLE, ELBOW=ELBOW, UPPER=UPPER, LOWER=LOWER, HEAD=HEAD, HAIR=HEAD + V((0, .5, 1.75)))

BONES = {                       # bone: parent, part that has its pivot
    'wheel': ('root', 'EF_Wheel'), 'arrow': ('root', 'EF_Arrow'), 'applause': ('root', 'EF_Applause'), 'zap': ('root', 'EF_FX_Zap'), 'zap_down': ('root', 'EF_FX_ZapDown'),
    'eel_head': ('wheel', 'EF_Head'), 'eel_jaw': ('eel_head', 'EF_Jaw'), 'eel_toupee': ('eel_head', 'EF_Toupee'),
    **{'eel_%s_%s' % (b, s): ('eel_head', 'EF_%s_%s' % (p, s)) for s in 'LR' for b, p in (('pupil', 'Pupil'), ('dizzy', 'Dizzy'), ('lid', 'Lid'), ('brow', 'Brow'), ('fin', 'SideFin'))},
    'riptide_turn': ('root', 'RT_Carriage'), 'riptide_gun': ('riptide_turn', 'RT_Gun'), **{'riptide_plumes_' + s: ('riptide_gun', 'RT_Plumes_' + s) for s in 'LMR'},
    'livewire_head': ('root', 'LW_Head'), 'livewire_jaw': ('livewire_head', 'LW_Jaw'), 'livewire_lever': ('root', 'LW_Lever'), 'livewire_bow': ('root', 'LW_BowTie'),
    **{'livewire_%s_%s' % (b, s): (h, 'LW_%s_%s' % (p, s)) for s in 'LR' for b, p, h in (('eye', 'Eye', 'livewire_head'), ('brow', 'Brow', 'livewire_head'), ('arm', 'Sleeve', 'root'), ('fore', 'Forearm', 'root'), ('hand', 'Glove', 'root'))}}


def skeleton():
    data = bpy.data.armatures.new('EelOfFortune')
    rig = bpy.data.objects.new('EelOfFortune', data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    b = data.edit_bones.new('root')
    b.head, b.tail = (0, 0, 0), (0, 1.5, 0)
    for name, (parent, piece) in BONES.items():                          # parents come first in the list
        b = data.edit_bones.new(name)
        b.head = PARTS[piece][0].matrix_world.translation
        s = name[-1]
        b.tail = ELBOW[s] if '_arm_' in name else HAND[s] if '_fore_' in name else b.head + Y * .8
        b.parent = data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    data.display_type = 'STICK'
    for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'
    return rig


def set_pose(rig, clip, frame):
    for name, v in moves.pose(clip, frame, ARMS).items():
        p = rig.pose.bones[name]
        if len(v) == 2:                                                  # a sleeve, from here to there
            m = p.bone.matrix_local.to_3x3().to_quaternion()
            old, new = p.bone.tail_local - p.bone.head_local, v[1] - v[0]
            p.location = m.inverted() @ (v[0] - p.bone.head_local)
            p.rotation_quaternion = m.inverted() @ old.rotation_difference(new) @ m
            p.scale = (1, new.length / old.length, 1)
            continue
        p.location, p.rotation_quaternion, p.scale = v


def skin_to(rig, parts, name):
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
    m = o.modifiers.new('EelOfFortune', 'ARMATURE')
    m.object = rig
    return o


BONE_OF = {}


def assemble():
    """The finished tower with its skeleton: EelOfFortune, EelOfFortune_Mesh and EelOfFortune_Zap."""
    build()
    rig = skeleton()
    BONE_OF.update({o: b for o, b in PARTS.values()})
    skin_to(rig, [o for n, (o, b) in PARTS.items() if not n.startswith('EF_FX_Zap')], 'EelOfFortune_Mesh')
    skin_to(rig, [PARTS[n][0] for n in ('EF_FX_Zap', 'EF_FX_ZapDown')], 'EelOfFortune_Zap')
    return rig
