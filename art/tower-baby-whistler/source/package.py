"""Builds the baby and its shot, adds two lighter versions, saves tower-baby-whistler.blend and writes tower-baby-whistler.glb, -lod1.glb and -lod2.glb: python package.py"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
for script in ('start.py', 'whistler.py'): exec(compile(open(HERE + '/' + script, encoding='utf8').read(), script, 'exec'))
exec(compile(open(LAST + '/source/lighter.py', encoding='utf8').read(), 'lighter.py', 'exec'))
KEEP = ('jaw', 'gun', 'paci', 'hair')                       # lighter.py thins faces, eyes and lids less than the rest, and the cap would fall apart
NAME = HOME + '/tower-baby-whistler'


def tidy(o):
    """Removes points that belong to no face."""
    m = bmesh.new(); m.from_mesh(o.data); bmesh.ops.delete(m, geom=[v for v in m.verts if not v.link_faces], context='VERTS'); m.to_mesh(o.data); m.free()


def export(meshes, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts + low[1] + low[2]:
        if o.type != 'MESH' or o in meshes: o.hide_set(False); o.hide_viewport = False; o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_apply=False, export_optimize_animation_size=False,
                              export_optimize_animation_keep_anim_object=True, export_optimize_animation_keep_anim_armature=True, export_extras=True, export_image_format='AUTO')


s = begin(); build(); parts = list(bpy.data.objects); full = [o for o in parts if o.type == 'MESH']; low = {1: [], 2: []}; s.frame_set(1)
for o in full:
    tidy(o)
    for n, share in ((1, .36), (2, .12)):
        l = lighter(o, n, share); low[n].append(l); tidy(l)
        if o.animation_data:
            for t in o.animation_data.nla_tracks: l.animation_data_create(); q = l.animation_data.nla_tracks.new(); q.name = t.name; z = q.strips.new(t.name, 1, t.strips[0].action); q.mute = t.mute
print('OUT triangles', {o.name: (tris(o), tris(low[1][i]), tris(low[2][i])) for i, o in enumerate(full)})
for a in bpy.data.actions: a.use_fake_user = True
for o in bpy.data.objects:
    if o.animation_data:
        for t in o.animation_data.nla_tracks: t.mute = False
s.frame_set(1); bpy.context.view_layer.update()
for end, meshes in (('', full), ('-lod1', low[1]), ('-lod2', low[2])): export(meshes, NAME + end + '.glb')

# the file for people: the baby in the real seat, blowing away, with the shot beside it
for o in parts + low[1] + low[2]:
    if o.animation_data:
        for t in o.animation_data.nla_tracks: t.mute = t.name not in ('Baby_Suck', 'Shot_Fly')
for o in low[1] + low[2]: o.hide_set(True); o.hide_render = True
bpy.data.objects['Shot_Baby_Whistler'].location = (-1, 0, .5)
for n, o in bring_seat().items():
    if n in ('Seat_Mobile', 'Mobile_Toys', 'Seat_Milk', 'Seat_Crown'): o.hide_render = True; o.hide_set(True)
studio(); s.frame_start, s.frame_end = 1, 72; s.frame_set(1); bpy.data.orphans_purge(do_recursive=True); bpy.ops.file.pack_all()
for i in bpy.data.images:
    if i.source == 'FILE':
        i.filepath_raw = ('//../last-weapons/source/maps/' if 'Weapons6' in i.filepath else '//source/maps/') + os.path.basename(i.filepath.replace('\\', '/'))
        for p in i.packed_files: p.filepath = i.filepath_raw
for sc in bpy.data.scenes: sc.render.filepath = '//'
bpy.ops.wm.save_as_mainfile(filepath=NAME + '.blend', compress=True); print('OUT saved')
