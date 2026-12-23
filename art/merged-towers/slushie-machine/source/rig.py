"""The skeleton: one bone per moving part, all of them along the axes of the tower, so a bone turns the way moves.py says."""
import os
import types

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/tower.py', encoding='utf8').read())
shape_ = types.ModuleType('slushie_shape')                       # moves.py needs to know where things are
shape_.__dict__.update({k: globals()[k] for k in 'SHOULDER HAND ALONG FLAT POLE UPPER LOWER LEVER KNOB BEAK STRAW_LONG on_straw basis'.split()})
sys.modules['slushie_shape'] = shape_
moves = _load('slushie_moves', HERE + '/moves.py')

BONES = {                       # bone: parent, part that has its pivot
    'riptide_turn': ('root', 'RT_Carriage'), 'riptide_tilt': ('riptide_turn', 'RT_Bottle'), 'blast': ('riptide_tilt', 'SL_Blast'), 'tank': ('root', 'SL_Tank'),
    'penguin_head': ('root', 'BF_Head'), 'penguin_cap': ('penguin_head', 'BF_Beanie'), 'beak_top': ('penguin_head', 'BF_BeakTop'), 'beak_bottom': ('penguin_head', 'BF_BeakBottom'),
    'tongue': ('beak_bottom', 'BF_Tongue'), 'brain_ice': ('penguin_head', 'BF_BrainIce'),
    'peak': ('root', 'SL_Peak'), 'lever': ('root', 'SL_Lever'), 'needle': ('root', 'SL_Needle'), 'order': ('root', 'SL_Order'), 'gush': ('root', 'SL_Gush'),
    **{'gulp_%d' % k: ('root', 'SL_Gulp_%d' % k) for k in (1, 2, 3)},
    **{'%s_%s_%s' % (who, what, s): (parent, '%s_%s_%s' % (short, what.title(), s)) for s in 'LR' for who, short, parent, things in (
        ('riptide', 'RT', 'riptide_tilt', ('pupil', 'brow')), ('penguin', 'BF', 'penguin_head', ('pupil', 'lid'))) for what in things},
    **{k: v for s in 'LR' for k, v in {'penguin_arm_' + s: ('root', 'BF_UpArm_' + s), 'penguin_forearm_' + s: ('penguin_arm_' + s, 'BF_Forearm_' + s),
                                       'penguin_mitten_' + s: ('penguin_forearm_' + s, 'BF_Mitten_' + s)}.items()}}
EFFECTS = ('SL_Blast', 'SL_Gush')
MESHES = {'SlushieMachine_Mesh': lambda n: n != 'SL_Dome' and n not in EFFECTS, 'SlushieMachine_Dome': lambda n: n == 'SL_Dome', 'SlushieMachine_Slush': lambda n: n in EFFECTS}


def skeleton():
    data = bpy.data.armatures.new('SlushieMachine')
    rig = bpy.data.objects.new('SlushieMachine', data)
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
            b.head = PARTS[piece][0].location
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
    m = o.modifiers.new('SlushieMachine', 'ARMATURE')
    m.object = rig
    return o


def assemble():
    """The finished tower with its skeleton, straight from the build."""
    build()
    bpy.context.view_layer.update()
    rig = skeleton()
    BONE_OF.update({o: b for o, b in PARTS.values()})
    for name, mine in MESHES.items(): skin(rig, [o for n, (o, b) in PARTS.items() if b and mine(n)], name)
    for n in GROUND: PARTS[n][0].hide_render = True
    return rig
