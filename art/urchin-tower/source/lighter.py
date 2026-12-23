"""Lighter copies of a part, and joining parts onto a skeleton. Used by save.py and children.py."""
import bmesh
import bpy
from mathutils import Matrix

import kit


def count(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)


def islands(bm):
    seen, out = set(), []
    for first in bm.verts:
        if first in seen: continue
        seen.add(first)
        todo, group = [first], []
        while todo:
            v = todo.pop()
            group.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in seen:
                    seen.add(w)
                    todo.append(w)
        out.append(group)
    return out


def lighter(o, share, smallest, least=24, level=1):
    """A copy with that share of the triangles. Loose bits smaller than smallest go first, flat pictures stay.

    Spines are not thinned out like the rest. They are built again with three or four sides, so they keep their white tips."""
    c = o.copy()
    c.data = o.data.copy()
    bpy.context.scene.collection.objects.link(c)
    full = count(o)
    bm = bmesh.new()
    bm.from_mesh(c.data)
    spines, bones = kit.SPINES.get(o.name), 0
    if spines:
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.verts[i] for q in spines for i in range(q[0], q[4])], context='VERTS')
    gone = []
    for g in islands(bm):
        size = sorted(max(v.co[k] for v in g) - min(v.co[k] for v in g) for k in range(3))
        if size[2] < smallest and size[0] > .004: gone += g
    if len(gone) < len(bm.verts) * .6: bmesh.ops.delete(bm, geom=gone, context='VERTS')
    bm.to_mesh(c.data)
    bm.free()
    left = count(c)
    if spines:
        extra = kit.simple_spines(o.data, spines, level)
        bones = sum(len(p.vertices) - 2 for p in extra.polygons)
    want = max(full * share - bones, min(full - bones, least), left * share * .7)
    if left and want < left:
        m = c.modifiers.new('d', 'DECIMATE')
        m.ratio = want / left
        m.use_collapse_triangulate = True
        bpy.context.view_layer.update()
        c.data = bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        c.modifiers.clear()
    bm = bmesh.new()
    bm.from_mesh(c.data)
    if spines:
        bm.from_mesh(extra)
        bpy.data.meshes.remove(extra)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges[:])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(c.data)
    bm.free()
    c.data.validate(clean_customdata=False)
    return c


def one_slot_each(o):
    """Joining can leave a material in the list twice."""
    slots, names = list(o.data.materials), []
    for m in slots:
        if m.name not in names: names.append(m.name)
    index = [names.index(slots[p.material_index].name) for p in o.data.polygons]
    o.data.materials.clear()
    for n in names: o.data.materials.append(bpy.data.materials[n])
    o.data.polygons.foreach_set('material_index', index)


def join(parts, name, rig=None):
    """Joins (part, bone) pairs into one mesh. Every part follows its one bone."""
    bpy.context.view_layer.update()
    for o, bone in parts:
        o.vertex_groups.clear()
        if bone: o.vertex_groups.new(name=bone).add(list(range(len(o.data.vertices))), 1, 'REPLACE')
    bpy.ops.object.select_all(action='DESELECT')
    for o, _ in parts: o.select_set(True)
    o = parts[0][0]
    bpy.context.view_layer.objects.active = o
    if len(parts) > 1: bpy.ops.object.join()
    o.name = o.data.name = name
    o.parent = None
    o.data.transform(o.matrix_world)
    o.matrix_world = Matrix.Identity(4)
    for k in list(o.keys()): del o[k]
    one_slot_each(o)
    if rig:
        o.parent = rig
        m = o.modifiers.new(rig.name, 'ARMATURE')
        m.object = rig
    return o


def bake(rig, clips, first):
    """Every clip as keys, one track each. clips: name: (frames, pose(rig, frame)). A bone that stays still in a clip gets a single key."""
    rig.animation_data_create()
    for clip, (last, pose) in clips.items():
        action = bpy.data.actions.new(clip)
        action.use_fake_user = True
        rig.animation_data.action = action
        frames = []
        for f in range(1, last + 1):
            pose(rig, f)
            frames.append({p.name: [(*p.location,), (*p.rotation_quaternion,), (*p.scale,)] for p in rig.pose.bones})
        for bone in frames[0]:
            p = rig.pose.bones[bone]
            for k, channel in enumerate(('location', 'rotation_quaternion', 'scale')):
                v = [fr[bone][k] for fr in frames]
                if k == 1:                                                 # q and -q are the same turn. Stay on one side
                    for i in range(1, len(v)):
                        if sum(a * b for a, b in zip(v[i], v[i - 1])) < 0: v[i] = tuple(-a for a in v[i])
                still = max(abs(a - b) for x in v for a, b in zip(x, v[0])) < 1e-6
                keep = [0] if still else [i for i in range(len(v)) if i in (0, len(v) - 1) or max(abs(a + c - 2 * b) for a, b, c in zip(v[i - 1], v[i], v[i + 1])) > 1e-6]
                for i in keep:
                    setattr(p, channel, v[i])
                    p.keyframe_insert(channel, frame=i + 1, group=bone)
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        for k in curve.keyframe_points: k.interpolation = 'LINEAR'
        track = rig.animation_data.nla_tracks.new()
        track.name = clip
        strip = track.strips.new(clip, 1, action)
        strip.name = clip
        track.mute = clip != first
        rig.animation_data.action = None


def folder(name, objects, show=True):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    for o in objects:
        for old in list(o.users_collection): old.objects.unlink(o)
        c.objects.link(o)
    c.hide_render = c.hide_viewport = not show
    return c


def export(path, objects, clips=False, materials='EXPORT'):
    for c in bpy.data.collections: c.hide_viewport = False
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_animations=clips, export_animation_mode='NLA_TRACKS',
                              export_force_sampling=True, export_extras=True, export_image_format='AUTO', export_materials=materials)
