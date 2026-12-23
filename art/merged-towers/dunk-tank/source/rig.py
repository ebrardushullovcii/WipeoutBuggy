"""The skeleton: one bone per moving part, all of them along the axes of the tower, so a bone turns the way moves.py says."""
import os
import types

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/tower.py', encoding='utf8').read())
shape_ = types.ModuleType('dunk_shape')                          # moves.py needs to know where things are
shape_.__dict__.update({k: globals()[k] for k in 'DROP RING EYE BAG FULL FLOOR ART towers'.split()})
sys.modules['dunk_shape'] = shape_
moves = _load('dunk_moves', HERE + '/moves.py')

BONES = {                       # bone: parent, part that has its pivot
    'riptide_turn': ('root', 'RT_Carriage'), 'riptide_tilt': ('riptide_turn', 'RT_Bottle'), 'riptide_hat': ('riptide_tilt', 'DT_Hat'), 'moustache': ('riptide_tilt', 'DT_Moustache'), 'fill': ('riptide_tilt', 'DT_Fill'),
    'phony': ('root', 'DT_Trunks'), 'phony_duck': ('phony', 'BP_Duck'), 'phony_smile': ('phony', 'BP_Mouth'), 'phony_wow': ('phony', 'BP_Mouth_Wow'), 'ring': ('root', 'DT_Ring'), 'seat': ('root', 'DT_Seat'),
    'water': ('root', 'DT_Water'), 'surface': ('root', 'DT_Foam'), 'duckling': ('surface', 'DT_Duckling'), 'splash': ('root', 'DT_Splash'), 'bag_splash': ('root', 'DT_BagSplash'), 'bag': ('root', BAG),
    'target': ('root', 'DT_Target'), 'ball': ('root', 'DT_Ball'), 'bell': ('root', 'DT_Bell'), 'score_him': ('root', 'DT_Him'), 'score_you': ('root', 'DT_You'),
    **{k: v for s in 'LR' for k, v in {
        'riptide_pupil_' + s: ('riptide_tilt', 'RT_Pupil_' + s), 'riptide_brow_' + s: ('riptide_tilt', 'RT_Brow_' + s), 'phony_shin_' + s: ('phony', 'DT_Shin_' + s),
        'phony_eye_' + s: ('phony', 'BP_Eye_' + s), 'phony_lid_' + s: ('phony', 'BP_Lid_' + s), 'phony_brow_' + s: ('phony', 'BP_Brow_' + s),
        'phony_upper_' + s: ('phony', 'BP_Upper_' + s), 'phony_fore_' + s: ('phony_upper_' + s, 'BP_Fore_' + s), 'phony_hand_' + s: ('phony_fore_' + s, 'BP_Hand_' + s)}.items()}}
MESHES = {'DunkTank_Mesh': lambda n: n not in EFFECTS + ('DT_Glass', 'DT_Water'), 'DunkTank_Glass': lambda n: n == 'DT_Glass', 'DunkTank_Water': lambda n: n == 'DT_Water', 'DunkTank_Splash': lambda n: n in EFFECTS}


def skeleton():
    data = bpy.data.armatures.new('DunkTank')
    rig = bpy.data.objects.new('DunkTank', data)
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
            b.head = PARTS[piece][0].location if isinstance(piece, str) else piece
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
    m = o.modifiers.new('DunkTank', 'ARMATURE')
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
