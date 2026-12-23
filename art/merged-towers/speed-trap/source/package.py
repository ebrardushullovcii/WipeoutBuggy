"""Builds speed-trap.blend: the tower with skeleton and clips, two lighter versions, the collision shapes and the ticket for the surfers.

python package.py    Also writes speed-trap.glb, -lod1.glb, -lod2.glb, -collision.glb and surfer-ticket.glb. They stay out of Git.
"""
import os

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/rig.py', encoding='utf8').read())

# share of the triangles, and the smallest loose bit that stays, in metres
LIGHTER = {1: (.42, .12), 2: (.12, .45)}
# parts that carry the joke keep more of their triangles than the rest
DEAR = {'ST_Signs': 1.35, 'ST_Cap': 1.3, 'GL_Eye': 1.2, 'GL_Iris': 1.2, 'GL_Pupil': 1.6, 'LP_Head': 1.2, 'LP_Eye_L': 1.3, 'LP_Eye_R': 1.3, 'LP_Tusks': 1.2, 'ST_Pencil': 1.3,
        'GL_House': .85, 'GL_Gallery': .7, 'ST_Cones': .7, 'ST_Railing': .7, 'LP_Pad_L': .9, 'LP_Pad_R': .9}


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
    if name not in ('LP_Pad_L', 'LP_Pad_R', 'LP_Eye_L', 'LP_Eye_R', 'GL_Pupil', 'ST_Photo'):      # whiskers and pupils are small, but they are the faces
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
        track.mute = clip != 'SpeedTrap_Idle'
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
    """Simple convex blocks around everything a car or a shot should hit. Cones, rocks, ropes, boards and slide have none."""
    ring = lambda x, y, r, z, n=8: [(x + r * cos(tau * (k + .5) / n), y + r * sin(tau * (k + .5) / n), z) for k in range(n)]
    block = lambda x, y, z: [(a, b, c) for a in x for b in y for c in z]
    soft_block = lambda x, y, z, r: [(a + i * r * (a == x[0]) - i * r * (a == x[1]), b + j * r * (b == y[0]) - j * r * (b == y[1]), c)
                                     for a in x for b in y for c in z for i, j in ((0, 1), (1, 0))]
    return [hull('SpeedTrap_Col_' + n, p) for n, p in (
        ('House', ring(-9, 0, 3.15, -.4) + ring(-9, 0, 3.15, 3.5)),
        ('Shaft', ring(-9, 0, 2.05, 3.5) + ring(-9, 0, 1.55, 12)),
        ('Camera', block((-12.6, -5.4), (-2.6, 2.9), (12.4, 18.9))),
        ('Legs', soft_block((5.5, 12.0), (-3.95, 3.95), (-.4, 5.1), 1.2)),          # one smooth block: nothing for a car to get stuck in
        ('Deck', block((-7.1, 10.9), (-3.65, 3.6), (5.0, 7.1))),
        ('Whistler', ring(4.6, -.2, 4.1, 7.1) + ring(4.6, -.2, 3.4, 13) + ring(4.6, -.3, 1.9, 18.4)))]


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
for m in list(bpy.data.materials):                                  # the same material came along with two of the borrowed files
    first = bpy.data.materials.get(m.name.split('.')[0])
    if first is not m: m.user_remap(first)
rig = skeleton()
BONE_OF.update({o: b for o, b in PARTS.values()})
ticket = PARTS.pop('SurferTicket')[0]
full = [(n, o) for n, (o, b) in PARTS.items() if b]
rows, sets = [], {}
for level, (share, smallest) in LIGHTER.items():
    copies = []
    for n, o in full:
        c = o.copy() if n == 'ST_Flash' else lighter(o, n, share, smallest)
        if n == 'ST_Flash':
            c.data = o.data.copy()
            s.collection.objects.link(c)
        BONE_OF[c] = BONE_OF[o]
        copies.append((n, c))
    sets[level] = [skin(rig, [c for n, c in copies if n != 'ST_Flash'], 'SpeedTrap_Mesh_LOD%d' % level), skin(rig, [c for n, c in copies if n == 'ST_Flash'], 'SpeedTrap_Flash_LOD%d' % level)]
sets[0] = [skin(rig, [o for n, o in full if n != 'ST_Flash'], 'SpeedTrap_Mesh'), skin(rig, [o for n, o in full if n == 'ST_Flash'], 'SpeedTrap_Flash')]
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
ticket.location = (0, 0, 0)
ticket.hide_render = False
folder('Speed Trap', [rig] + sets[0])
for level in (1, 2): folder('Lighter LOD%d' % level, sets[level], False)
folder('Collision', walls, False)
folder('Ticket for the surfers', [ticket], False)
s.frame_start, s.frame_end = 1, 120
s.frame_set(1)
for o in list(bpy.data.objects):
    if o.name not in s.objects: bpy.data.objects.remove(o)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
print('OUT bones', len(rig.data.bones), 'materials', sorted(m.name for m in bpy.data.materials), 'pictures', sorted(i.name for i in bpy.data.images), 'fonts', len(bpy.data.fonts))
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(ART + '/super-weapons/source/tidy.py', encoding='utf8').read(), tidy)
tidy['tidy_save'](HOME + '/speed-trap.blend')


def export(name, objects, clips=False, materials='EXPORT'):
    for c in bpy.data.collections: c.hide_viewport = False
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects: o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.gltf(filepath='%s/%s.glb' % (HOME, name), export_format='GLB', use_selection=True, export_yup=True, export_animations=clips, export_animation_mode='NLA_TRACKS',
                              export_force_sampling=True, export_extras=True, export_image_format='AUTO', export_materials=materials)


for t in rig.animation_data.nla_tracks: t.mute = False
export('speed-trap', [rig] + sets[0], True)
export('speed-trap-lod1', [rig] + sets[1])
export('speed-trap-lod2', [rig] + sets[2])
export('speed-trap-collision', walls, materials='NONE')
export('surfer-ticket', [ticket])
print('OUT saved speed-trap')
