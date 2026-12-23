"""The skeleton: one bone per moving part. In the pose of STAND all bones run along the axes of the tower, so nothing is turned at rest."""
import os

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/tower.py', encoding='utf8').read())
REST = {}


def solve(clip, frame):
    """bone -> how it moved since STAND, on the tower"""
    w, out = moves.world(clip, frame), {}
    for name, m in w.items():
        if isinstance(m, tuple):                                # a joint of an arm: a place and a direction
            p0, t0 = REST[name]
            out[name] = Matrix.Translation(m[0]) @ t0.rotation_difference(m[1]).to_matrix().to_4x4() @ Matrix.Translation(-p0)
        else: out[name] = m @ REST[name].inverted()
    return out


def skeleton():
    REST.clear()
    REST.update(moves.world('stand', 1))
    data = bpy.data.armatures.new('SnowGlobe')
    rig = bpy.data.objects.new('SnowGlobe', data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    todo = dict(REST)
    while todo:
        for name, m in list(todo.items()):
            up = None if name == 'root' else moves.parent(name)
            if up and up not in data.edit_bones: continue
            b = data.edit_bones.new(name)
            b.head = m[0] if isinstance(m, tuple) else m.translation
            b.tail = b.head + Y * (1.5 if name == 'root' else .8)
            if up: b.parent = data.edit_bones[up]
            del todo[name]
    bpy.ops.object.mode_set(mode='OBJECT')
    data.display_type = 'STICK'
    for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'
    return rig


def set_pose(rig, clip, frame):
    moved = solve(clip, frame)
    for p in rig.pose.bones:
        head = Matrix.Translation(p.bone.head_local)
        up = moved[p.parent.name] if p.parent else Matrix()
        p.location, p.rotation_quaternion, p.scale = (head.inverted() @ up.inverted() @ moved[p.name] @ head).decompose()


def skin(rig, parts, name):
    """Joins parts into one mesh. Every part follows its one bone, only the arms bend."""
    for o in parts:
        bone = BONE_OF[o]
        if bone is None:                                        # a lighter arm can end up with too many weights on a point. The game takes four
            for v in o.data.vertices:
                g = sorted(((x.weight, x.group) for x in v.groups), reverse=True)
                total = sum(w for w, _ in g[:4])
                for k, (w, i) in enumerate(g):
                    if k > 3: o.vertex_groups[i].remove([v.index])
                    elif len(g) > 4: o.vertex_groups[i].add([v.index], w / total, 'REPLACE')
            continue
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
    m = o.modifiers.new('SnowGlobe', 'ARMATURE')
    m.object = rig
    return o


BONE_OF, COUNTS = {}, {}
# mesh: which parts it is made of. The see-through ones are drawn after the others, and the wind is only there during the attack
SETS = {'SnowGlobe_Mesh': lambda n: not n.startswith(LOOSE + CLEAR), 'SnowGlobe_Glass': lambda n: n.startswith(CLEAR), 'SnowGlobe_Wind': lambda n: n.startswith(LOOSE)}


def assemble():
    """The finished tower with its skeleton."""
    build()
    rig = skeleton()
    BONE_OF.update({o: b for o, b in PARTS.values()})
    COUNTS.update({n: tris(o) for n, (o, b) in PARTS.items()})
    for name, test in SETS.items(): skin(rig, [o for n, (o, b) in PARTS.items() if test(n)], name)
    return rig
