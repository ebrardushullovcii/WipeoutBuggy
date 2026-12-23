"""Builds car-wash.blend: the tower with skeleton and clips, two lighter versions, the collision shapes, and the same for the brush that sweeps the road.

python package.py    Also writes the GLB files. They stay out of Git.
"""
import os

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/rig.py', encoding='utf8').read())
exec(open(HERE + '/sweeper.py', encoding='utf8').read())

# share of the triangles, and the smallest loose bit that stays, in metres
LIGHTER = {1: (.40, .14), 2: (.115, .5)}
# parts that carry the joke keep more of their triangles than the rest
DEAR = {'GF_Face': 1.3, 'GF_Brows': 1.3, 'CW_Hand_L': 1.2, 'CW_Hand_R': 1.2, 'CW_Things': 1.4, 'CW_Sign': 1.2, 'CW_Tub': .8, 'RT_Dock': .75, 'GF_Pedestal': .8, 'GF_Base': .8, 'CW_Water': 1.2, 'CW_Roller': 1.2, 'CW_Brush_L': 1.2, 'CW_Brush_R': 1.2, 'SW_Brush': 1.2}
WHOLE = {'CW_FreeWax', 'CW_Periscope', 'CW_Curtain', 'CW_Sparkle_L', 'CW_Sparkle_R', 'CW_Drop', 'GF_Cage', 'CW_Roller', 'CW_Brush_L', 'CW_Brush_R', 'SW_Brush', 'CW_Water', 'CW_Light', 'CW_LightGo', 'CW_LightWait', 'GF_Face'}      # small bits that have to stay


BRUSHES = {'CW_Roller', 'CW_Brush_L', 'CW_Brush_R', 'SW_Brush'}


def thick_strips(mesh):
    """Every second strip of a brush, but wider, and each one a simple pyramid. Collapsing them turns the brush into a bunch of thorns."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.verts.index_update()
    strips = sorted((sorted(g, key=lambda v: v.index) for g in islands(bm)), key=lambda g: g[0].index)
    strips = [g for g in strips if len(g) == 12]                            # three rows of four corners, see brush() in kit.py
    assert len(strips) > 100
    bmesh.ops.delete(bm, geom=[v for g in strips[1::2] for v in g], context='VERTS')
    for g in strips[::2]:
        root, middle, tip = (sum((v.co for v in g[k:k + 4]), V()) / 4 for k in (0, 4, 8))
        for v, w in zip(g[8:], [w.co - middle for w in g[4:8]]): v.co = tip + w * 1.45
        bmesh.ops.pointmerge(bm, verts=g[:8], merge_co=root)
    bm.to_mesh(mesh)
    bm.free()


def lighter(o, name, share, smallest):
    """A copy of one part with fewer triangles. Loose bits that are too small to see go first."""
    c = o.copy()
    c.data = o.data.copy()
    bpy.context.scene.collection.objects.link(c)
    full = tris(o)
    if name in BRUSHES and share < .2:
        thick_strips(c.data)
        c.data.validate(clean_customdata=False)
        return c
    if name not in WHOLE:
        bm = bmesh.new()
        bm.from_mesh(c.data)
        gone = []
        for g in islands(bm):
            size = [max(v.co[k] for v in g) - min(v.co[k] for v in g) for k in range(3)]
            if max(size) < smallest and min(size) > .004: gone += g         # a picture on a sign has no thickness, but it is what you read
        if len(gone) < len(bm.verts) * .8: bmesh.ops.delete(bm, geom=gone, context='VERTS')
        bm.to_mesh(c.data)
        bm.free()
    left, want = tris(c), max(full * share * DEAR.get(name, 1), min(full, 40))
    if want < left:
        c.data = _collapse(c, want / left)
    bm = bmesh.new()
    bm.from_mesh(c.data)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges[:])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(c.data)
    bm.free()
    c.data.validate(clean_customdata=False)
    return c


def bake(rig, clips, put):
    """Every clip as keys, one track each. A bone that stays still in a clip gets a single key."""
    bpy.context.scene.render.fps = 30
    rig.animation_data_create()
    for clip, last in clips.items():
        action = bpy.data.actions.new(clip)
        action.use_fake_user = True
        rig.animation_data.action = action
        frames = []
        for f in range(1, last + 2):
            put(rig, clip, f)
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
                    for curve_ in bag.fcurves:
                        for k in curve_.keyframe_points: k.interpolation = 'LINEAR'
        track = rig.animation_data.nla_tracks.new()
        track.name = clip
        strip = track.strips.new(clip, 1, action)
        strip.name = clip
        track.mute = clip != list(clips)[0]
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
    """Simple convex blocks around everything a car or a shot should hit. Brushes, felt, foam, bottle, tin and boards have none."""
    ring_ = lambda x, y, r, z, n=8: [(x + r * cos(tau * (k + .5) / n), y + r * sin(tau * (k + .5) / n), z) for k in range(n)]
    block = lambda x, y, z: [(a, b, c) for a in x for b in y for c in z]
    soft_block = lambda x, y, z, r: [(a + i * r * (a == x[0]) - i * r * (a == x[1]), b + j * r * (b == y[0]) - j * r * (b == y[1]), c)
                                     for a in x for b in y for c in z for i, j in ((0, 1), (1, 0))]
    return [hull('CarWash_Col_' + n, p) for n, p in (
        ('Riptide', soft_block((-13.6, -5.85), (-3.75, 3.65), (-.4, 9.6), 1.2)),
        ('RiptideHead', ring_(-9.75, 0, 3.6, 9.6) + ring_(-9.75, 0, 2.6, 17.4)),
        ('Gusto', ring_(9.75, 0, 4.1, -.4) + ring_(9.75, 0, 3.2, 3.0) + ring_(9.75, 0, 1.6, 5.8)),
        ('GustoHead', block((5.6, 13.9), (-2.4, 1.9), (6.4, 16.2)) + ring_(9.75, .3, 1.6, 19.0)),
        ('Rail_L', block((-5.75, -4.85), (-.05, 3.95), (-.4, 9.6))), ('Rail_R', block((4.85, 5.75), (-.05, 3.95), (-.4, 9.6))),
        ('Roof', block((-5.9, 5.9), (-4.7, 4.1), (9.5, 10.0)) + block((-5.6, 5.6), (-4.6, 4.1), (12.6, 12.6)) + block((-4.6, 4.6), (-2.7, 2.9), (16.4, 16.4))))]


def box_of(o):
    return [round(max(v.co[k] for v in o.data.vertices) - min(v.co[k] for v in o.data.vertices), 2) for k in range(3)]


def folder(name, objects, show=True):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    for o in objects:
        for old in list(o.users_collection): old.objects.unlink(o)
        c.objects.link(o)
    c.hide_render = c.hide_viewport = not show


def export(name, objects, clips=False, materials='EXPORT'):
    for c in bpy.data.collections: c.hide_viewport = False
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects: o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.gltf(filepath='%s/%s.glb' % (HOME, name), export_format='GLB', use_selection=True, export_yup=True, export_animations=clips, export_animation_mode='NLA_TRACKS',
                              export_force_sampling=True, export_extras=True, export_image_format='AUTO', export_materials=materials)


def one_name_each(o):
    """Joining can leave a material in the list twice."""
    slots, names = list(o.data.materials), []
    for m in slots:
        if m.name not in names: names.append(m.name)
    index = [names.index(slots[p.material_index].name) for p in o.data.polygons]
    o.data.materials.clear()
    for n in names: o.data.materials.append(bpy.data.materials[n])
    o.data.polygons.foreach_set('material_index', index)
    print('OUT', o.name, tris(o), 'triangles', box_of(o), names, flush=True)


def finished(rig, name, clips, put):
    """Joins PARTS on the skeleton, adds the lighter versions and the clips. Returns the three meshes."""
    for m in list(bpy.data.materials):
        first = bpy.data.materials.get(m.name.split('.')[0])
        if first is not m: m.user_remap(first)
    BONE_OF.clear()
    BONE_OF.update({o: b for o, b in PARTS.values()})
    full = [(n, o) for n, (o, b) in PARTS.items()]
    sets = {}
    for level, (share, smallest) in LIGHTER.items():
        copies = []
        for n, o in full:
            c = lighter(o, n, share, smallest)
            BONE_OF[c] = BONE_OF[o]
            copies.append(c)
        sets[level] = skin(rig, copies, '%s_LOD%d' % (name, level))
    sets[0] = skin(rig, [o for n, o in full], name)
    for level in (0, 1, 2): one_name_each(sets[level])
    bake(rig, clips, put)
    print('OUT', rig.name, len(rig.data.bones), 'bones')
    return sets


bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
build()
tower = skeleton()
towers = finished(tower, 'CarWash_Mesh', moves.LENGTH, set_pose)
walls = collision()
for o in walls: s.collection.objects.link(o)
cart = assemble_sweeper()
carts = finished(cart, 'Sweeper_Mesh', {'Sweeper_Roll': SWEEP_LENGTH}, lambda rig, clip, frame: sweep_pose(rig, frame))
folder('Car Wash', [tower, towers[0]])
for level in (1, 2): folder('Lighter LOD%d' % level, [towers[level]], False)
folder('Collision', walls, False)
folder('Sweeper for the road', [cart, carts[0]], False)
for level in (1, 2): folder('Sweeper LOD%d' % level, [carts[level]], False)
s.frame_start, s.frame_end = 1, 120
s.frame_set(1)
for o in list(bpy.data.objects):
    if o.name not in s.objects: bpy.data.objects.remove(o)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
print('OUT materials', sorted(m.name for m in bpy.data.materials), 'pictures', sorted((i.name, i.packed_file.size) for i in bpy.data.images if i.packed_file), 'fonts', len(bpy.data.fonts))
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(ART + '/super-weapons/source/tidy.py', encoding='utf8').read(), tidy)
tidy['tidy_save'](HOME + '/car-wash.blend')
for rig in (tower, cart):
    for t in rig.animation_data.nla_tracks: t.mute = False
export('car-wash', [tower, towers[0]], True)
export('sweeper', [cart, carts[0]], True)
for level in (1, 2):
    export('car-wash-lod%d' % level, [tower, towers[level]])
    export('sweeper-lod%d' % level, [cart, carts[level]])
export('car-wash-collision', walls, materials='NONE')
print('OUT saved car-wash')
