"""Builds bug-zapper.blend: the tower with skeleton and clips, two lighter versions and the collision shapes.

python package.py    Also writes bug-zapper.glb, -lod1.glb, -lod2.glb and -collision.glb. They stay out of Git.
"""
import os

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/rig.py', encoding='utf8').read())

# share of the triangles, and the smallest loose bit that stays, in metres
LIGHTER = {1: (.42, .12), 2: (.12, .45)}
# parts that carry the joke keep more of their triangles than the rest
DEAR = {'BZ_Letters': 1.3, 'BZ_Heart': 1.6, 'BZ_Halo': 2, 'LW_Head': 1.2, 'LW_Jaw': 1.4, 'LW_Eye_L': 1.4, 'LW_Eye_R': 1.4, 'LW_Cap': 1.4, 'LW_Swatter': 1.5, 'BP_Body': 1.2, 'BP_Mouth': 1.4, 'BP_Mouth_Wow': 1.4,
        'BP_Eye_L': 1.4, 'BP_Eye_R': 1.4, 'BP_Wing_L': 1.7, 'BP_Wing_R': 1.7, 'BP_Hand_L': 1.4, 'BP_Hand_R': 1.4, 'BZ_Lost': .8, 'BZ_Stand': .8, 'BZ_Cage': 1.2, 'BZ_Roof': .9, 'BZ_Bulbs': .7, 'BZ_Zap_A': 1.2, 'BZ_Zap_B': 1.2}
FACES = ('LW_Eye_L', 'LW_Eye_R', 'BP_Eye_L', 'BP_Eye_R', 'BP_Mouth', 'BZ_Heart', 'BP_Wing_L', 'BP_Wing_R', 'LW_Cap', 'LW_Swatter')       # small bits that matter: the light in their eyes, the eyes on the wings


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


def lighter(o, name, share, smallest):
    """A copy of one part with fewer triangles. Loose bits that are too small to see go first."""
    c = o.copy()
    c.data = o.data.copy()
    bpy.context.scene.collection.objects.link(c)
    full = tris(o)
    if name not in FACES:
        bm = bmesh.new()
        bm.from_mesh(c.data)
        gone = []
        for g in islands(bm):
            size = [max(v.co[k] for v in g) - min(v.co[k] for v in g) for k in range(3)]
            flat = sorted(size)[0] < .004                           # a picture on a sign has no thickness, but it is what you read
            if max(size) < smallest and not flat: gone += g
        if len(gone) < len(bm.verts) * .8: bmesh.ops.delete(bm, geom=gone, context='VERTS')
        bm.to_mesh(c.data)
        bm.free()
    left, want = tris(c), max(full * share * DEAR.get(name, 1), min(full, 40))
    if want < left:
        m = c.modifiers.new('d', 'DECIMATE')
        m.ratio = want / left
        m.use_collapse_triangulate = True
        c.data = bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        c.modifiers.clear()
    bm = bmesh.new()
    bm.from_mesh(c.data)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges[:])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(c.data)
    bm.free()
    c.data.validate(clean_customdata=False)
    return c


def bake(rig):
    """Every clip as keys, one track each. A bone that stays still in a clip gets a single key."""
    s = bpy.context.scene
    s.render.fps = 30
    rig.animation_data_create()
    for clip, last in moves.LENGTH.items():
        action = bpy.data.actions.new(clip)
        action.use_fake_user = True
        rig.animation_data.action = action
        frames = []
        for f in range(1, last + 2):
            set_pose(rig, clip, f)
            frames.append({p.name: [(*p.location,), (*p.rotation_quaternion,), (*p.scale,)] for p in rig.pose.bones if p.name != 'root'})
        for bone in frames[0]:
            p = rig.pose.bones[bone]
            for k, channel in enumerate(('location', 'rotation_quaternion', 'scale')):
                v = [fr[bone][k] for fr in frames]
                if k == 1:                                          # q and -q are the same turn. Stay on one side
                    for i in range(1, len(v)):
                        if sum(a * b for a, b in zip(v[i], v[i - 1])) < 0: v[i] = tuple(-a for a in v[i])
                still = max(abs(a - b) for x in v for a, b in zip(x, v[0])) < 1e-6
                # the ends of a straight stretch are enough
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
        track.mute = clip != 'BugZapper_Idle'
        rig.animation_data.action = None
        print('OUT clip', clip, last + 1, 'keys', flush=True)


def hull(name, points):
    bm = bmesh.new()
    for p in points: bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    o['collision'] = 'convex'
    o.display_type = 'WIRE'
    return o


def collision():
    """Simple convex blocks around everything a car or a shot should hit. Wings, aerials, arms, swatter, cable, signs and the drawer have none."""
    ring = lambda x, y, r, z, n=8: [(x + r * cos(tau * (k + .5) / n), y + r * sin(tau * (k + .5) / n), z) for k in range(n)]
    block = lambda x, y, z: [(a, b, c) for a in x for b in y for c in z]
    legs = [('Leg%d' % (k + 1), ring(x * 5.05, y * 2.9, .42, -.4) + ring(x * 4.95, y * 2.75, .42, 5.5)) for k, (x, y) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))]
    return [hull('BugZapper_Col_' + n, p) for n, p in legs + [
        ('Base', ring(-9, 0, 3.45, -.4) + ring(-9, 0, 2.75, 5.0)), ('Neck', ring(-9, 0, 1.9, 5.0) + ring(-9, 0, 1.9, 9.4)), ('Head', ring(-9, 0, 2.2, 9.4) + ring(-9, 0, 3.1, 11.6) + ring(-9, 0, 2.2, 15.4)),
        ('Phony', ring(9.7, 0, 3.6, -.4) + ring(9.7, 0, 4.3, 11.6) + ring(9.7, 0, 3.8, 13.2)),
        ('Frame', block((-5.35, 5.35), (-3.25, 3.25), (5.4, 6.05))), ('Lamp', ring(0, 0, 4.3, 6.05, 12) + ring(0, 0, 4.0, 16.5, 12)), ('Roof', ring(0, 0, 5.1, 16.4, 12) + ring(0, 0, 5.0, 18.5, 12) + ring(0, 0, 2.9, 21.0, 12) + ring(0, 0, 1.0, 22.6, 12))]]


def box_of(o):
    return [round(max(v.co[k] for v in o.data.vertices) - min(v.co[k] for v in o.data.vertices), 2) for k in range(3)]


def folder(name, objects, show=True):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    for o in objects:
        for old in list(o.users_collection): old.objects.unlink(o)
        c.objects.link(o)
    c.hide_render = c.hide_viewport = not show


bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
build()
rig = skeleton()
BONE_OF.update({o: b for o, b in PARTS.values()})
full = [(n, o) for n, (o, b) in PARTS.items()]
sets = {}
for level, (share, smallest) in LIGHTER.items():
    copies = []
    for n, o in full:
        c = lighter(o, n, share, smallest)
        BONE_OF[c] = BONE_OF[o]
        copies.append((n, c))
    sets[level] = [skin(rig, [c for n, c in copies if mine(n)], '%s_LOD%d' % (name, level)) for name, mine in MESHES.items()]
sets[0] = [skin(rig, [o for n, o in full if mine(n)], name) for name, mine in MESHES.items()]
for level in (0, 1, 2):
    for o in sets[level]:
        slots = list(o.data.materials)                              # joining can leave a material in the list twice
        names = []
        for m in slots:
            if m.name not in names: names.append(m.name)
        index = [names.index(slots[p.material_index].name) for p in o.data.polygons]
        o.data.materials.clear()
        for n in names: o.data.materials.append(bpy.data.materials[n])
        o.data.polygons.foreach_set('material_index', index)
        print('OUT', o.name, tris(o), 'triangles', box_of(o), names, flush=True)
bake(rig)
walls = collision()
for o in walls: s.collection.objects.link(o)
folder('Bug Zapper', [rig] + sets[0])
for level in (1, 2): folder('Lighter LOD%d' % level, sets[level], False)
folder('Collision', walls, False)
s.frame_start, s.frame_end = 1, 120
s.frame_set(1)
for o in list(bpy.data.objects):
    if o.name not in s.objects: bpy.data.objects.remove(o)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
print('OUT bones', len(rig.data.bones), 'materials', sorted(m.name for m in bpy.data.materials), 'pictures', sorted(i.name for i in bpy.data.images), 'fonts', len(bpy.data.fonts))
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(ART + '/super-weapons/source/tidy.py', encoding='utf8').read(), tidy)
tidy['tidy_save'](HOME + '/bug-zapper.blend')


def export(name, objects, clips=False, materials='EXPORT'):
    for c in bpy.data.collections: c.hide_viewport = False
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects: o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.gltf(filepath='%s/%s.glb' % (HOME, name), export_format='GLB', use_selection=True, export_yup=True, export_animations=clips, export_animation_mode='NLA_TRACKS',
                              export_force_sampling=True, export_extras=True, export_image_format='AUTO', export_materials=materials)


for t in rig.animation_data.nla_tracks: t.mute = False
export('bug-zapper', [rig] + sets[0], True)
export('bug-zapper-lod1', [rig] + sets[1])
export('bug-zapper-lod2', [rig] + sets[2])
export('bug-zapper-collision', walls, materials='NONE')
print('OUT saved bug-zapper')
