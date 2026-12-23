"""The skeleton. Every bone lies along the axes of the tower, so it turns the way moves.py says. Walter's tubes bend along chains of bones, one for each joint."""
import os
import types

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/tower.py', encoding='utf8').read())
shape_ = types.ModuleType('walter_shape')                       # moves.py needs to know where things are
shape_.__dict__.update({k: globals()[k] for k in 'HIPS HEAD_AT LINES JOINTS HAIR Line bezier'.split()})
sys.modules['walter_shape'] = shape_
moves = _load('walter_moves', HERE + '/moves.py')

BONES = {                       # bone: parent, where it turns (a part, or a point)
    'gusto': ('root', 'GF_Pod'), 'gusto_rotor': ('gusto', 'GF_Rotor'), 'gusto_face': ('gusto', 'GF_Goggles'), 'gusto_moustache': ('gusto_face', 'GF_Moustache'), 'gusto_scarf': ('root', 'GF_ScarfTail'),
    'phony': ('root', 'BP_Body'), 'phony_mouth': ('phony', 'BP_Mouth'), 'phony_wow': ('phony', 'BP_Mouth_Wow'), 'key': ('phony_hand_R', 'WW_Key'), 'duck': ('root', 'WW_Duck'),
    'walter_head': ('root', LINES['spine'].at(HEAD_AT)[0]), 'walter_mouth': ('walter_head', 'WW_Mouth'),
    'bag': ('walter_hand_R', LINES['arm_R'].at(12.0)[0] + V((3.1, -.55, .1))),       # Nana's Handbag hangs here
    **{k: v for s in 'LR' for k, v in {
        **{'gusto_%s_%s' % (n, s): ('gusto_face', 'GF_%s_%s' % (n.title(), s)) for n in ('pupil', 'lid', 'brow')},
        **{'phony_%s_%s' % (n, s): ('phony', 'BP_%s_%s' % (n.title(), s)) for n in ('eye', 'lid', 'brow', 'upper')},
        'phony_fore_' + s: ('phony_upper_' + s, 'BP_Fore_' + s), 'phony_hand_' + s: ('phony_fore_' + s, 'BP_Hand_' + s),
        'walter_pupil_' + s: ('walter_head', 'WW_Pupil_' + s), 'walter_brow_' + s: ('walter_head', 'WW_Brow_' + s), 'walter_hand_' + s: ('root', 'WW_Hand_' + s)}.items()}}
for _name, _steps in JOINTS.items():
    for _k, _s in enumerate(_steps): BONES['%s_%d' % (_name, _k)] = 'root', LINES[_name].at(_s)[0]
MESHES = {'WackyWalter_Mesh': lambda n: True}


def skeleton():
    data = bpy.data.armatures.new('WackyWalter')
    rig = bpy.data.objects.new('WackyWalter', data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    b = data.edit_bones.new('root')
    b.head, b.tail = (0, 0, 0), (0, 1.5, 0)
    todo = dict(BONES)
    while todo:
        for name, (parent, place) in list(todo.items()):
            if parent not in data.edit_bones: continue
            b = data.edit_bones.new(name)
            b.head = PARTS[place][0].location if isinstance(place, str) else place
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


def weights(o, bone):
    """One bone for a stiff piece. A piece on a chain follows the two joints next to each point."""
    o.vertex_groups.clear()
    if not bone.endswith('*'):
        o.vertex_groups.new(name=bone).add(list(range(len(o.data.vertices))), 1, 'REPLACE')
        return
    chain = bone[:-1]
    line, steps = LINES[chain], JOINTS[chain]
    groups = [o.vertex_groups.new(name='%s_%d' % (chain, k)) for k in range(len(steps))]
    fine = [line.long * k / 120 for k in range(121)]
    points = [line.at(s)[0] for s in fine]
    for v in o.data.vertices:
        p = o.matrix_world @ v.co
        k = min(range(121), key=lambda i: (points[i] - p).length_squared)
        s = fine[k]
        if k in (0, 120): s += (p - points[k]).dot(line.at(s)[1] @ Z)
        i = max(0, min(len(steps) - 2, sum(q <= s for q in steps) - 1))
        t = max(0, min(1, (s - steps[i]) / (steps[i + 1] - steps[i])))
        t = t * t * (3 - 2 * t) * .5 + t * .5
        if t < 1: groups[i].add([v.index], 1 - t, 'REPLACE')
        if t > 0: groups[i + 1].add([v.index], t, 'REPLACE')


def skin_to(rig, parts, name):
    """Joins parts into one mesh on the skeleton."""
    bpy.context.view_layer.update()
    for o in parts: weights(o, BONE_OF[o])
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1: bpy.ops.object.join()
    o = parts[0]
    o.name = o.data.name = name
    o.data.transform(o.matrix_world)
    o.matrix_world = Matrix.Identity(4)
    o.parent = rig
    m = o.modifiers.new('WackyWalter', 'ARMATURE')
    m.object = rig
    return o


def assemble():
    """The finished tower with its skeleton, straight from the build."""
    build()
    bpy.context.view_layer.update()
    rig = skeleton()
    BONE_OF.update({o: b for o, b in PARTS.values()})
    for name, mine in MESHES.items(): skin_to(rig, [o for n, (o, b) in PARTS.items() if mine(n)], name)
    return rig
