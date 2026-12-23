"""Builds bad-hair-day.blend: the tower with skeleton and clips, two lighter versions and the collision shapes.

python package.py    Also writes bad-hair-day.glb, -lod1.glb, -lod2.glb and -collision.glb. They stay out of Git.
"""
import os

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/rig.py', encoding='utf8').read())

# share of the triangles, and the smallest loose bit that stays, in metres
LIGHTER = {1: (.40, .14), 2: (.125, .5)}
# parts that carry the joke keep more of their triangles than the rest
DEAR = {'BH_Sign': 1.25, 'GF_Face': 1.2, 'GF_Moustache': 1.2, 'LW_Head': 1.1, 'LW_Jaw': 1.2, 'LW_Eye_L': 1.2, 'LW_Eye_R': 1.2, 'BH_Seagull': .9, 'LW_Body': .7, 'GF_Pedestal': .75, 'GF_Base': .7, 'BH_Bottles': .8,
        'BH_Cape': 1.4, 'BH_Barrel': 1.3, 'GF_Shroud': 1.5, 'BH_HairRoots': .5, **{'BH_Hair_%d' % i: 1.25 for i in range(len(TUFTS))}}
# in LOD2 the colours of painted stripes and stickers run into each other if too little is left
FAR = {'BH_Barrel': 2.4, 'GF_Shroud': 1.6, 'BH_Stripes_L': 3, 'BH_Stripes_R': 3, 'BH_Bottles': 2}


def lighter(o, name, share, smallest, dear):
    """A copy of one part with fewer triangles. Loose bits that are too small to see go first."""
    c = o.copy()
    c.data = o.data.copy()
    bpy.context.scene.collection.objects.link(c)
    full = tris(o)
    if name not in ('LW_Eye_L', 'LW_Eye_R', 'GF_Face') and name not in APART:            # pupils are small, but they are the faces
        gone = set()
        for g in pieces(c):
            p = [c.data.vertices[i].co for i in g]
            size = [max(q[k] for q in p) - min(q[k] for q in p) for k in range(3)]
            flat = sorted(size)[0] < .004                           # a picture on a sign has no thickness, but it is what you read
            if max(size) < smallest and not flat: gone.update(g)
        if gone and len(gone) < len(c.data.vertices) * .8: keep_only(c, [i for i in range(len(c.data.vertices)) if i not in gone])
    left, want = tris(c), max(full * share * dear, min(full, 40))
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
                keep = [0] if still else [i for i in range(len(v)) if i in (0, len(v) - 1) or max(abs(a + c - 2 * b) for a, b, c in zip(v[i - 1], v[i], v[i + 1])) > 1e-5]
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
        track.mute = clip != 'BadHairDay_Idle'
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
    """Simple convex blocks around everything a car or a shot should hit. Hair, cable, wind, the board and the poster have none."""
    ring_ = lambda x, y, r, z, n=8: [(x + r * cos(tau * (k + .5) / n), y + r * sin(tau * (k + .5) / n), z) for k in range(n)]
    block = lambda x, y, z: [(a, b, c) for a in x for b in y for c in z]
    aim = Matrix.Translation(GUSTO_FOOT) @ Matrix.Rotation(radians(moves.AIM), 4, 'Z') @ Matrix.Translation(-GUSTO_FOOT) @ DRYER
    barrel = [aim @ V((r * cos(tau * k / 8), y, r * sin(tau * k / 8))) for y, r in ((-1.8, 3.9), (4.7, 3.6), (7.1, 2.2)) for k in range(8)]
    return [hull('BadHairDay_Col_' + n, p) for n, p in (
        ('Foot', ring_(-9, 0, 4.3, -.4) + ring_(-9, 0, 3.6, 2.6)),
        ('Handle', ring_(-9, 0, 2.6, 2.6) + ring_(-9, 0, 1.75, 10.4)),
        ('Dryer', barrel),
        ('Pole_L', ring_(POLES[0], SIGN.y, .75, -.4) + ring_(POLES[0], SIGN.y, .6, 5.3)),
        ('Pole_R', ring_(POLES[1], SIGN.y, .75, -.4) + ring_(POLES[1], SIGN.y, .6, 5.3)),
        ('Sign', block((-4.4, 4.4), (2.2, 3.15), (5.25, 9.7))),
        ('Chair', ring_(9, 0, 4.3, -.4) + ring_(9, .3, 4.6, 7.4)),
        ('Cape', ring_(9, .1, 4.5, 7.4) + ring_(9, 0, 2.2, 12.3)),
        ('Head', ring_(9, 0, 2.4, 12.3) + ring_(9, 0, 3.9, 15.0) + ring_(9, 0, 2.4, 18.4)),
        ('Bottles', block((13.0, 15.2), (-3.6, .6), (-.3, 3.5))))]


def folder(name, objects, show=True):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    for o in objects:
        for old in list(o.users_collection): old.objects.unlink(o)
        c.objects.link(o)
    c.hide_render = c.hide_viewport = not show


def box_of(o):
    return [round(max(v.co[k] for v in o.data.vertices) - min(v.co[k] for v in o.data.vertices), 2) for k in range(3)]


bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
build()
for m in list(bpy.data.materials):                                  # the same material came along with several of the borrowed files
    first = bpy.data.materials.get(m.name.split('.')[0])
    if first is not None and first is not m: m.user_remap(first)
for i in list(bpy.data.images):                                     # and so did one picture
    first = bpy.data.images.get(i.name[:-4]) if i.name[-4:-3] == '.' and i.name[-3:].isdigit() else None
    if first: i.user_remap(first)
rig = skeleton()
BONE_OF.update({o: (bone_for(n, b), WEIGHTS.get(n)) for n, (o, b) in PARTS.items()})
full = [(n, o) for n, (o, b) in PARTS.items()]
sets = {}


def three(parts, tail):
    out = [skin(rig, [o for n, o in parts if n not in APART], 'BadHairDay_Mesh' + tail)]
    return out + [skin(rig, [o for n, o in parts if n == part_], name + tail) for part_, name in APART.items()]


for level, (share, smallest) in LIGHTER.items():
    copies = []
    for n, o in full:
        c = lighter(o, n, share, smallest, DEAR.get(n, 1) * (FAR.get(n, 1) if level == 2 else 1))
        BONE_OF[c] = BONE_OF[o]
        copies.append((n, c))
    sets[level] = three(copies, '_LOD%d' % level)
sets[0] = three(full, '')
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
        print('OUT', o.name, tris(o), 'triangles', names, flush=True)
bake(rig)
walls = collision()
for o in walls: s.collection.objects.link(o)
folder('Bad Hair Day', [rig] + sets[0])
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
tidy['tidy_save'](HOME + '/bad-hair-day.blend')


def export(name, objects, clips=False, materials='EXPORT'):
    for c in bpy.data.collections: c.hide_viewport = False
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects: o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.gltf(filepath='%s/%s.glb' % (HOME, name), export_format='GLB', use_selection=True, export_yup=True, export_animations=clips, export_animation_mode='NLA_TRACKS',
                              export_force_sampling=True, export_extras=True, export_image_format='AUTO', export_materials=materials)


for t in rig.animation_data.nla_tracks: t.mute = False
export('bad-hair-day', [rig] + sets[0], True)
export('bad-hair-day-lod1', [rig] + sets[1])
export('bad-hair-day-lod2', [rig] + sets[2])
export('bad-hair-day-collision', walls, materials='NONE')
print('OUT saved bad-hair-day')
