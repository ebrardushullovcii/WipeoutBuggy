"""The skeleton: one bone per moving part, all of them along the axes of the tower, so a bone turns the way moves.py says."""
import os

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/tower.py', encoding='utf8').read())
moves = _load('bad_hair_moves', HERE + '/moves.py')

GUSTO_FOOT = DRYER @ HANDLE
BONES = {                       # bone: parent, place (a point, or the part that has its pivot)
    'gusto_yaw': ('root', GUSTO_FOOT), 'gusto_scarf': ('gusto_yaw', 'GF_ScarfTail'), 'gusto_head': ('gusto_yaw', GUSTO_FOOT), 'gusto_rotor': ('gusto_head', 'GF_Rotor'), 'gusto_switch': ('gusto_head', 'BH_Switch'),
    'gusto_face': ('gusto_head', 'BH_FaceNeck'), 'gusto_moustache': ('gusto_face', 'GF_Moustache'),
    **{'gusto_%s_%s' % (b, s): ('gusto_face', '%s_%s' % (p, s)) for s in 'LR' for b, p in (('lid', 'GF_Lid'), ('brow', 'GF_Brow'), ('closed', 'BH_Closed'))},
    'pole_L': ('root', 'BH_Stripes_L'), 'pole_R': ('root', 'BH_Stripes_R'), 'fx_wind': ('root', 'BH_Wind'), 'fx_bolts': ('root', 'BH_Bolts'),
    'chair': ('root', CHAIR), 'chair_pump': ('root', 'BH_Pump'), 'live_lever': ('chair', 'LW_Lever'), 'live_head': ('chair', 'LW_Head'), 'live_jaw': ('live_head', 'LW_Jaw'),
    **{'live_%s_%s' % (b, s): (up, '%s_%s' % (p, s)) for s in 'LR' for b, up, p in (
        ('eye', 'live_head', 'LW_Eye'), ('brow', 'live_head', 'LW_Brow'), ('closed', 'live_head', 'BH_LiveClosed'), ('hand', 'chair', 'BH_Hand'))},
    **{'cape_%d' % k: ('chair', CHAIR + V((3.1 * sin(tau * k / HEMS), -3.1 * cos(tau * k / HEMS) * (1 if cos(tau * k / HEMS) > 0 else .74), CAPE_TOP))) for k in range(HEMS)},
    **{'hair_%d_%d' % (i, j + 1): ('live_head' if j == 0 else 'hair_%d_%d' % (i, j), tuft(i)[0] + tuft(i)[1] * tuft(i)[2] * JOINTS[j]) for i in range(len(TUFTS)) for j in range(3)}}


def skeleton():
    data = bpy.data.armatures.new('BadHairDay')
    rig = bpy.data.objects.new('BadHairDay', data)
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
            b.head = PARTS[place][0].matrix_world.translation if isinstance(place, str) else place
            b.tail = b.head + Y * .8
            b.parent = data.edit_bones[parent]
            del todo[name]
    bpy.ops.object.mode_set(mode='OBJECT')
    data.display_type = 'STICK'
    for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'
    return rig


WAYS = [tuft(i)[1] for i in range(len(TUFTS))]


def set_pose(rig, clip, frame):
    for name, v in moves.pose(clip, frame, WAYS).items():
        p = rig.pose.bones[name]
        p.location, p.rotation_quaternion, p.scale = v


def bone_for(name, bone):
    """The closed lids are one kind of part with a bone each."""
    return bone + name[-2:] if bone in ('gusto_closed', 'live_closed') else bone


def skin(rig, parts, name):
    """Joins parts into one mesh. A part follows its one bone, or bends along several."""
    for o in parts:
        bone, weights = BONE_OF[o]
        o.vertex_groups.clear()
        if not weights:
            o.vertex_groups.new(name=bone).add(list(range(len(o.data.vertices))), 1, 'REPLACE')
            continue
        for v in o.data.vertices:
            for b, w in weights(o.matrix_world @ v.co).items():
                if w > .004: (o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([v.index], w, 'REPLACE')
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1: bpy.ops.object.join()
    o = parts[0]
    o.name = o.data.name = name
    o.data.transform(o.matrix_world)
    o.matrix_world = Matrix.Identity(4)
    o.parent = rig
    m = o.modifiers.new('BadHairDay', 'ARMATURE')
    m.object = rig
    return o


BONE_OF = {}
APART = {'BH_Wind': 'BadHairDay_Wind', 'BH_Bolts': 'BadHairDay_Bolts'}          # they come and go, so they are meshes of their own


def assemble():
    """The finished tower with its skeleton: BadHairDay, BadHairDay_Mesh, BadHairDay_Wind and BadHairDay_Bolts."""
    build()
    rig = skeleton()
    BONE_OF.update({o: (bone_for(n, b), WEIGHTS.get(n)) for n, (o, b) in PARTS.items()})
    skin(rig, [o for n, (o, b) in PARTS.items() if n not in APART], 'BadHairDay_Mesh')
    for n, name in APART.items(): skin(rig, [PARTS[n][0]], name)
    return rig
