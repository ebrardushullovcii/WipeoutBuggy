"""Builds dunk-tank.blend: the tower with skeleton and clips, two lighter versions, the collision shapes and the things for the ground.

python package.py    Also writes dunk-tank.glb, -lod1.glb, -lod2.glb, -collision.glb and dunk-ground.glb. They stay out of Git.
"""
import os

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/rig.py', encoding='utf8').read())

# share of the triangles, and the smallest loose bit that stays, in metres
LIGHTER = {1: (.42, .12), 2: (.12, .45)}
# parts that carry the joke keep more of their triangles than the rest
DEAR = {'DT_Letters': 1.3, 'BP_Body': 1.3, 'BP_Mouth': 1.5, 'BP_Mouth_Wow': 1.5, 'BP_Eye_L': 1.3, 'BP_Eye_R': 1.3, 'BP_Lid_L': 1.4, 'BP_Lid_R': 1.4, 'BP_Hand_L': 1.4, 'BP_Hand_R': 1.4, 'RT_Pupil_L': 1.3, 'RT_Pupil_R': 1.3,
        'DT_Ring': 1.3, 'DT_Glass': 3, 'DT_Water': 2, 'DT_Arch': 1.2, 'DT_Moustache': 1.4, 'DT_Hat': 1.3, 'DT_Trunks': 1.2, 'DT_Sunk': .5, 'RT_Dock': .8, 'DT_Balls': .8}
WHOLE = ('DT_Tank', 'DT_Masts', 'DT_Seat', 'DT_Valance')          # stripes made of faces: fewer faces would smear them. LOD1 keeps these whole
FACES = ('RT_Pupil_L', 'RT_Pupil_R', 'BP_Eye_L', 'BP_Eye_R', 'BP_Mouth', 'BP_Mouth_Wow', 'DT_Him', 'DT_You', 'DT_Ring')       # small bits that matter: the light in their eyes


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
    left, want = tris(c), full if name in WHOLE and share > .3 else max(full * share * (2.4 if name in WHOLE else DEAR.get(name, 1)), min(full, 40))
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
        track.mute = clip != 'Dunk_Idle'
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
    """Simple convex blocks around everything a car or a shot should hit. Target, signs, balls and price board have none.
    Phony moves with the bone phony, and Seat stays where he sits, for shots that come from above."""
    ring = lambda x, y, r, z, n=8: [(x + r * cos(tau * (k + .5) / n), y + r * sin(tau * (k + .5) / n), z) for k in range(n)]
    block = lambda x, y, z: [(a, b, c) for a in x for b in y for c in z]
    return [hull('Dunk_Col_' + n, p) for n, p in (
        ('Stand', ring(-9, 0, 3.55, -.4) + ring(-9, 0, 3.0, 7.6)),
        ('Dock', ring(-9, 0, 4.0, 7.6) + ring(-9, 0, 4.0, 9.8)),
        ('Riptide', ring(-9, 0, 4.0, 9.8) + ring(-9, 0, 4.0, 13.6) + ring(-9, 0, 2.6, 16.5)),
        ('Board', block((-5.0, 4.4), (-2.1, 2.1), (5.7, 8.8))),
        ('Tank', ring(9, 0, 5.3, -.4, 12) + ring(9, 0, 5.1, 8.9, 12)),
        ('Mast_L', ring(9 - MAST[0], MAST[1], .55, -.4) + ring(9 - MAST[0], MAST[1], .55, 23)),
        ('Mast_R', ring(9 + MAST[0], MAST[1], .55, -.4) + ring(9 + MAST[0], MAST[1], .55, 23)),
        ('Phony', ring(9, 0, 5.4, 13.2, 12) + ring(9, 0, 5.4, 15.3, 12) + ring(9, 0, 4.6, 25.4, 12)))]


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
ground_ = [PARTS.pop(n)[0] for n in GROUND]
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
for o in ground_: print('OUT', o.name, tris(o), 'triangles', box_of(o))
for m in bpy.data.materials:                                        # his maps are called Enamel and Salt
    for n in m.node_tree.nodes if m.name[:2] == 'Ri' else ():
        if n.type == 'TEX_IMAGE': n.image.name = 'Riptide_%s.png' % n.image.name.split('.')[0]
folder('Dunk Tank', [rig] + sets[0])
for level in (1, 2): folder('Lighter LOD%d' % level, sets[level], False)
folder('Collision', walls, False)
folder('For the ground and the crowd', ground_, False)
s.frame_start, s.frame_end = 1, 180
s.frame_set(1)
for o in list(bpy.data.objects):
    if o.name not in s.objects: bpy.data.objects.remove(o)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
print('OUT bones', len(rig.data.bones), 'materials', sorted(m.name for m in bpy.data.materials), 'pictures', sorted(i.name for i in bpy.data.images), 'fonts', len(bpy.data.fonts))
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(ART + '/super-weapons/source/tidy.py', encoding='utf8').read(), tidy)
tidy['tidy_save'](HOME + '/dunk-tank.blend')


def export(name, objects, clips=False, materials='EXPORT'):
    for c in bpy.data.collections: c.hide_viewport = False
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects: o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.gltf(filepath='%s/%s.glb' % (HOME, name), export_format='GLB', use_selection=True, export_yup=True, export_animations=clips, export_animation_mode='NLA_TRACKS',
                              export_force_sampling=True, export_extras=True, export_image_format='AUTO', export_materials=materials)


for t in rig.animation_data.nla_tracks: t.mute = False
export('dunk-tank', [rig] + sets[0], True)
export('dunk-tank-lod1', [rig] + sets[1])
export('dunk-tank-lod2', [rig] + sets[2])
export('dunk-tank-collision', walls, materials='NONE')
export('dunk-ground', ground_)
print('OUT saved dunk-tank')
