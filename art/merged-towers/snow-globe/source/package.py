"""Builds snow-globe.blend: the tower with skeleton and clips, two lighter versions, the collision shapes and the small globe for the surfers.

python package.py    Also writes snow-globe.glb, -lod1.glb, -lod2.glb, -collision.glb and surfer-globe.glb. They stay out of Git.
"""
import os

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/rig.py', encoding='utf8').read())

LIGHTER = {1: (.40, .14), 2: (.115, .50)}                          # share of the triangles, and the smallest loose bit that stays, in metres
# what you read or look at keeps more of its triangles
DEAR = {'SG_Hat': 1.3, 'SG_Collar': 1.3, 'SG_Plaque': 1.2, 'SG_Tank': 1.3, 'SG_Glass': 1.6, 'SG_Arm_near': 1.7, 'SG_Arm_far': 1.7, 'SG_Shake': 1.5, 'SG_Tag': 1.5, 'Core_Icebox': .8, 'GF_Pedestal': .7, 'GF_Base': .7, 'SG_Stand': .8}
FACES = ('eye', 'lid', 'brow', 'moustache')
STAY = ('SG_Flakes', 'SG_Shine', 'SG_ShopShine')                    # small on purpose


def lighter(o, name, share, smallest):
    """A copy of one part with fewer triangles. Loose bits that are too small to see go first."""
    c = o.copy()
    c.data = o.data.copy()
    bpy.context.scene.collection.objects.link(c)
    full = tris(o)
    if name.startswith(STAY): return c
    face_ = any(k in name for k in FACES)
    if not face_:
        gone = set()
        for g in loose(c.data):
            size = sorted(max(c.data.vertices[i].co[k] for i in g) - min(c.data.vertices[i].co[k] for i in g) for k in range(3))
            if size[2] < smallest and size[0] > .004: gone |= set(g)
        if gone and len(gone) < len(c.data.vertices) * .85:
            bm = bmesh.new()
            bm.from_mesh(c.data)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index in gone], context='VERTS')
            bm.to_mesh(c.data)
            bm.free()
    left, want = tris(c), max(full * share * (1.5 if face_ else DEAR.get(name, 1)), min(full, 40))
    if want < left:
        m = c.modifiers.new('d', 'DECIMATE')
        m.ratio = want / left
        m.use_collapse_triangulate = True
        c.data = bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        c.modifiers.clear()
    c.data.validate(clean_customdata=False)
    return c


def bake(rig):
    """Every clip as keys, one track each. A channel that stays still gets a single key."""
    s = bpy.context.scene
    s.render.fps = 30
    data = rig.animation_data_create()
    for clip, last in moves.LENGTH.items():
        action = bpy.data.actions.new(clip)
        action.use_fake_user = True
        slot = action.slots.new('OBJECT', rig.name)
        data.action, data.action_slot = action, slot
        frames = []
        for f in range(1, last + 2):
            set_pose(rig, clip, f)
            frames.append({p.name: [(*p.location,), (*p.rotation_quaternion,), (*p.scale,)] for p in rig.pose.bones if p.name != 'root'})
        for bone in frames[0]:
            for k, channel in enumerate(('location', 'rotation_quaternion', 'scale')):
                v = [fr[bone][k] for fr in frames]
                if k == 1:                                          # q and -q are the same turn. Stay on one side
                    for i in range(1, len(v)):
                        if sum(a * b for a, b in zip(v[i], v[i - 1])) < 0: v[i] = tuple(-a for a in v[i])
                still = max(abs(a - b) for x in v for a, b in zip(x, v[0])) < 1e-5
                keep = [0] if still else [i for i in range(len(v)) if i in (0, len(v) - 1) or max(abs(a + c - 2 * b) for a, b, c in zip(v[i - 1], v[i], v[i + 1])) > 1e-5]
                for axis in range(len(v[0])):
                    curve = action.fcurve_ensure_for_datablock(rig, 'pose.bones["%s"].%s' % (bone, channel), index=axis, group_name=bone)
                    curve.keyframe_points.add(len(keep))
                    curve.keyframe_points.foreach_set('co', [q for i in keep for q in (i + 1, v[i][axis])])
                    for q in curve.keyframe_points: q.interpolation = 'LINEAR'
                    curve.update()
        data.action = None
        track = data.nla_tracks.new()
        track.name = clip
        strip = track.strips.new(clip, 1, action)
        strip.name, strip.action_slot = clip, slot
        track.mute = clip != 'SnowGlobe_Idle'
        print('OUT clip', clip, last + 1, 'frames', flush=True)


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
    """Simple convex blocks around everything a car or a shot should hit."""
    circle = lambda x, r, z, n=10: [(x + r * cos(tau * (k + .5) / n), r * sin(tau * (k + .5) / n), z) for k in range(n)]
    ball_ = lambda x, z, r: [p for e in (-90, -50, -18, 18, 50, 90) for p in circle(x, max(.01, r * cos(radians(e))), z + r * sin(radians(e)))]
    fridge = [tuple(PENG @ V((x, y, z))) for x, y in ((2.95, 2.4), (2.4, 2.95), (-2.4, 2.95), (-2.95, 2.4), (-2.95, -2.4), (-2.4, -2.95), (2.4, -2.95), (2.95, -2.4)) for z in (-.4, 8.0)]
    return [hull('SnowGlobe_Col_' + n, p) for n, p in (
        ('Fridge', fridge), ('Penguin', ball_(PENG.translation.x, 11.5, 3.3)), ('Stand', circle(0, 6.3, -.4, 14) + circle(0, 6.3, 1.4, 14) + circle(0, 5.4, 5.6, 14)),
        ('Globe', ball_(0, C.z, R + .1)), ('GustoBase', circle(GUST.translation.x, 3.75, -.4) + circle(GUST.translation.x, 3.75, 1.7) + circle(GUST.translation.x, 1.7, 5.0)),
        ('GustoHead', [(GUST.translation.x + 4.6 * cos(tau * k / 12), y, 9.68 + 4.6 * sin(tau * k / 12)) for k in range(12) for y in (-1.9, 2.2)]))]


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
small_globe = travel_size()
rig = skeleton()
BONE_OF.update({o: b for o, b in PARTS.values()})
sets = {}
for level, (share, smallest) in LIGHTER.items():
    copies = []
    for n, (o, b) in list(PARTS.items()):
        c = lighter(o, n, share, smallest)
        BONE_OF[c] = b
        copies.append((n, c))
    sets[level] = [skin(rig, [c for n, c in copies if test(n)], '%s_LOD%d' % (name, level)) for name, test in SETS.items()]
for o in sets[1] + sets[2]:                                         # the lightest one has no lamps left, so it needs no material for them
    used = {p.material_index for p in o.data.polygons}
    for k in reversed(range(len(o.data.materials))):
        if k not in used: o.data.materials.pop(index=k)
sets[0] = [skin(rig, [o for n, (o, b) in PARTS.items() if test(n)], name) for name, test in SETS.items()]
for level in (0, 1, 2):
    for o in sets[level]:
        slots, names = [m.name for m in o.data.materials], []       # joining can leave a material in the list twice
        for m in slots:
            if m.split('.0')[0] not in names: names.append(m.split('.0')[0])
        index = [names.index(slots[p.material_index].split('.0')[0]) for p in o.data.polygons]
        o.data.materials.clear()
        for n in names: o.data.materials.append(bpy.data.materials[n])
        o.data.polygons.foreach_set('material_index', index)
        print('OUT', o.name, tris(o), 'triangles', names, flush=True)
bake(rig)
walls = collision()
for o in walls: s.collection.objects.link(o)
folder('Snow Globe', [rig] + sets[0])
for level in (1, 2): folder('Lighter LOD%d' % level, sets[level], False)
folder('Collision', walls, False)
folder('Small globe for the surfers', small_globe, False)
s.frame_start, s.frame_end = 1, moves.LENGTH['SnowGlobe_Idle']
s.frame_set(1)
for o in list(bpy.data.objects):
    if o.name not in s.objects: bpy.data.objects.remove(o)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
print('OUT bones', len(rig.data.bones), 'materials', sorted(m.name for m in bpy.data.materials), 'pictures', [(i.name, tuple(i.size)) for i in bpy.data.images])
print('OUT small globe', [(o.name, tris(o)) for o in small_globe], 'leave at', [round(x, 1) if x else x for x in moves.flight()[1]])
for i in [*bpy.data.materials, *bpy.data.images]:                    # Blender remembers where these came from, with the whole path of this computer
    if i.library_weak_reference: i.library_weak_reference.filepath = '//../../' + os.path.relpath(i.library_weak_reference.filepath, ART).replace(os.sep, '/')
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(ART + '/super-weapons/source/tidy.py', encoding='utf8').read(), tidy)
tidy['tidy_save'](HOME + '/snow-globe.blend')
glass = bpy.data.materials['M_SnowGlobe_Glass']                     # GLB has no milky edge, so there the glass has one see-throughness
for l in list(glass.node_tree.links):
    if l.to_socket.name == 'Alpha': glass.node_tree.links.remove(l)


def export(name, objects, clips=False, materials_='EXPORT'):
    for c in bpy.data.collections: c.hide_viewport = False
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects: o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.gltf(filepath='%s/%s.glb' % (HOME, name), export_format='GLB', use_selection=True, export_yup=True, export_animations=clips, export_animation_mode='NLA_TRACKS',
                              export_force_sampling=True, export_extras=True, export_image_format='AUTO', export_materials=materials_)


for t in rig.animation_data.nla_tracks: t.mute = False
export('snow-globe', [rig] + sets[0], True)
export('snow-globe-lod1', [rig] + sets[1])
export('snow-globe-lod2', [rig] + sets[2])
export('snow-globe-collision', walls, materials_='NONE')
export('surfer-globe', list(small_globe))
print('OUT saved snow-globe')
