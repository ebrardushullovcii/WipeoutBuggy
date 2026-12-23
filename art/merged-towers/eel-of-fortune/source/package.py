"""Builds eel-of-fortune.blend: the tower with skeleton and clips, two lighter versions and the collision shapes.

python package.py    Also writes eel-of-fortune.glb, -lod1.glb, -lod2.glb and -collision.glb. They stay out of Git.
"""
import os

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/rig.py', encoding='utf8').read())

# share of the triangles, and the smallest loose bit that stays, in metres
LIGHTER = {1: (.42, .12), 2: (.12, .45)}
# parts that carry the joke keep more of their triangles than the rest
DEAR = {'EF_Head': 1.5, 'EF_Jaw': 1.4, 'EF_Eye_L': 1.2, 'EF_Eye_R': 1.2, 'EF_Pupil_L': 1.5, 'EF_Pupil_R': 1.5, 'EF_Eel': 1.4, 'EF_Fin': 1.5, 'EF_Toupee': 1.3, 'EF_Marquee': 1.3, 'LW_Head': 1.2, 'LW_Jaw': 1.2, 'LW_Glove_R': 1.4,
        'LW_Jacket': 1.3, 'RT_Sash': 1.6, 'RT_Dock': .75, 'RT_Carriage': .8, 'LW_Body': .75, 'LW_Neck': .8, 'EF_Frame': .9,
        'EF_Stripes': 9, 'EF_EelBulbs_A': 2.4, 'EF_EelBulbs_B': 2.4, 'EF_Bulbs_A': 2.4, 'EF_Bulbs_B': 2.4, 'EF_ApplauseBulbs': 2}      # stripes melt into one colour with fewer triangles, and a bulb should stay round
# small things that are lamps, eyes or eyelashes don't count as loose bits
KEEP = ('EF_Bulbs', 'EF_EelBulbs', 'EF_ApplauseBulbs', 'EF_Pupil', 'EF_Eye', 'EF_Dizzy', 'LW_Eye', 'EF_Head', 'EF_Jaw', 'EF_Toupee')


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
    if not name.startswith(KEEP):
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
    left, want = tris(c), max(min(full, full * share * DEAR.get(name, 1)), min(full, 40))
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
        track.mute = clip != 'EelOfFortune_Idle'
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
    """Simple convex blocks around everything a car or a shot should hit. The toaster, the yellow sign, the mat and the sleeves have none."""
    ring_ = lambda x, y, r, z, n=10: [(x + r * cos(tau * (k + .5) / n), y + r * sin(tau * (k + .5) / n), z) for k in range(n)]
    block = lambda x, y, z: [(a, b, c) for a in x for b in y for c in z]
    disc_ = lambda r, y, n=16: [(C.x + r * sin(tau * k / n), y, C.z + r * cos(tau * k / n)) for k in range(n)]
    return [hull('EelOfFortune_Col_' + n, p) for n, p in (
        ('Riptide', ring_(-9, 0, 3.75, -.4) + ring_(-9, 0, 3.45, 9.0)),
        ('RiptideTop', ring_(-9, 0, 3.4, 9.0) + ring_(-9, 0, 2.6, 14.0)),
        ('Livewire', ring_(9, 0, 3.3, -.4) + ring_(9, 0, 3.1, 1.4) + ring_(9, 0, 2.7, 4.3)),
        ('LivewireTop', ring_(9, 0, 2.7, 4.3) + ring_(9, 0, 2.9, 12.4) + ring_(9, 0, 1.6, 14.4)),
        ('Post_L', ring_(-4.78, .55, .75, -.4, 8) + ring_(-4.78, .55, .5, 7.4, 8)),
        ('Post_R', ring_(4.78, .55, .75, -.4, 8) + ring_(4.78, .55, .5, 7.4, 8)),
        ('Sign', block((-5.35, 5.35), (-1.3, 2.0), (7.15, 9.8)) + block((-3.4, 3.4), (-1.3, 2.0), (11.5,))),
        ('Wheel', disc_(9.3, -1.1) + disc_(9.3, 1.1)),
        ('Head', ring_(0, -1.4, 2.6, HEAD.z - 1.8) + ring_(0, -1.4, 2.6, HEAD.z + 2.9)))]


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
full = [(n, o) for n, (o, b) in PARTS.items() if b]
rows, sets = [], {}
for level, (share, smallest) in LIGHTER.items():
    copies = []
    for n, o in full:
        c = o.copy() if n.startswith('EF_FX_Zap') else lighter(o, n, share, smallest)
        if n.startswith('EF_FX_Zap'):
            c.data = o.data.copy()
            s.collection.objects.link(c)
        BONE_OF[c] = BONE_OF[o]
        copies.append((n, c))
    sets[level] = [skin_to(rig, [c for n, c in copies if not n.startswith('EF_FX_Zap')], 'EelOfFortune_Mesh_LOD%d' % level), skin_to(rig, [c for n, c in copies if n.startswith('EF_FX_Zap')], 'EelOfFortune_Zap_LOD%d' % level)]
sets[0] = [skin_to(rig, [o for n, o in full if not n.startswith('EF_FX_Zap')], 'EelOfFortune_Mesh'), skin_to(rig, [o for n, o in full if n.startswith('EF_FX_Zap')], 'EelOfFortune_Zap')]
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
folder('Eel of Fortune', [rig] + sets[0])
for level in (1, 2): folder('Lighter LOD%d' % level, sets[level], False)
folder('Collision', walls, False)
s.frame_start, s.frame_end = 1, 120
s.frame_set(1)
for o in list(bpy.data.objects):
    if o.name not in s.objects: bpy.data.objects.remove(o)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
print('OUT bones', len(rig.data.bones), 'materials', sorted(m.name for m in bpy.data.materials), 'pictures', sorted(i.name for i in bpy.data.images), 'fonts', len(bpy.data.fonts))


def save(path):
    """No folder names of this computer in a public file, and Livewire's two pictures stay where they are: this file only points at them."""
    for i in bpy.data.images:
        if i.source != 'FILE': continue
        old = i.name.startswith('Livewire_')
        where = ('//../../lightning-tower/source/' if old else '//source/maps/') + i.name
        if old: i.unpack(method='REMOVE')
        i.filepath_raw = where
        for p in i.packed_files: p.filepath = where
    for scene in bpy.data.scenes: scene.render.filepath = '//'
    for w in bpy.data.window_managers:
        for v in w.windows:
            for area in v.screen.areas:
                for q in area.spaces:
                    if q.type == 'FILE_BROWSER' and q.params: q.params.directory = b'//'
    neutral = '/tmp/' + os.path.basename(path)                      # Blender writes down where it saved
    bpy.ops.wm.save_as_mainfile(filepath=neutral, compress=True, relative_remap=False, copy=True)
    __import__('shutil').move(neutral, path)


def export(name, objects, clips=False, materials='EXPORT'):
    for c in bpy.data.collections: c.hide_viewport = False
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects: o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.gltf(filepath='%s/%s.glb' % (HOME, name), export_format='GLB', use_selection=True, export_yup=True, export_animations=clips, export_animation_mode='NLA_TRACKS',
                              export_force_sampling=True, export_extras=True, export_image_format='AUTO', export_materials=materials)


for t in rig.animation_data.nla_tracks: t.mute = False
export('eel-of-fortune', [rig] + sets[0], True)
export('eel-of-fortune-lod1', [rig] + sets[1])
export('eel-of-fortune-lod2', [rig] + sets[2])
export('eel-of-fortune-collision', walls, materials='NONE')
save(HOME + '/eel-of-fortune.blend')
print('OUT saved eel-of-fortune')
