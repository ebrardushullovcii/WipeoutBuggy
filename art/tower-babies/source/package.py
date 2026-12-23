"""Builds both babies and their shots, adds two lighter versions, saves tower-babies.blend and writes tower-babies.glb, -lod1.glb and -lod2.glb: python package.py"""
import os

exec(compile(open(os.path.dirname(os.path.abspath(__file__)) + '/start.py', encoding='utf8').read(), 'start.py', 'exec')); exec(compile(open(SOURCE + '/babies.py', encoding='utf8').read(), 'babies.py', 'exec')); exec(compile(open(LAST + '/source/lighter.py', encoding='utf8').read(), 'lighter.py', 'exec'))
KEEP = ('jaw', 'gun', 'paci')                          # lighter.py thins faces, eyes and lids less than the rest
s = begin(); roots = build(); full = [o for o in bpy.data.objects if o.type == 'MESH']; parts = list(bpy.data.objects); low = {1: [], 2: []}; s.frame_set(1)
for o in full:
    m = bmesh.new(); m.from_mesh(o.data); bmesh.ops.delete(m, geom=[v for v in m.verts if not v.link_faces], context='VERTS'); m.to_mesh(o.data); m.free()
    for n, share in ((1, .34), (2, .10)):
        l = lighter(o, n, share); low[n].append(l); m = bmesh.new(); m.from_mesh(l.data); bmesh.ops.delete(m, geom=[v for v in m.verts if not v.link_faces], context='VERTS'); m.to_mesh(l.data); m.free()
        if o.name == 'Baby_Glare':     # thinned out, the eyeball gets corners. It shrinks a little, so none of them sticks out of the iris
            head = l.vertex_groups['head'].index
            for v in l.data.vertices:
                if .112 < (v.co - EYE).length < .1215 and v.co.y < EYE.y + .001 and any(g.group == head and g.weight > .5 for g in v.groups): v.co = EYE + (v.co - EYE) * (.95 if n == 1 else .87)
        if o.animation_data:
            for t in o.animation_data.nla_tracks: l.animation_data_create(); q = l.animation_data.nla_tracks.new(); q.name = t.name; z = q.strips.new(t.name, 1, t.strips[0].action); q.mute = t.mute
print('OUT triangles', {o.name: (tris(o), tris(low[1][i]), tris(low[2][i])) for i, o in enumerate(full)})
for a in bpy.data.actions: a.use_fake_user = True


def export(meshes, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts + low[1] + low[2]:
        if o.type != 'MESH' or o in meshes: o.hide_set(False); o.hide_viewport = False; o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_apply=False, export_optimize_animation_size=False,
                              export_optimize_animation_keep_anim_object=True, export_optimize_animation_keep_anim_armature=True, export_extras=True, export_image_format='AUTO')


for o in bpy.data.objects:
    if o.animation_data:
        for t in o.animation_data.nla_tracks: t.mute = False
s.frame_set(1); bpy.context.view_layer.update()
for name, meshes in (('tower-babies', full), ('tower-babies-lod1', low[1]), ('tower-babies-lod2', low[2])): export(meshes, HOME + '/%s.glb' % name)

# the file for people: both babies side by side, one in the real seat, sucking away
for o in parts + low[1] + low[2]:
    if o.animation_data:
        for t in o.animation_data.nla_tracks: t.mute = t.name not in ('Baby_Suck', 'Shot_Fly')
for o in low[1] + low[2]: o.hide_set(True); o.hide_render = True
rigs = [bpy.data.objects['Baby_%s_Rig' % n] for n in BABIES]; seat = bring_seat(); rigs[1].location.x = .8; rigs[1]['note'] = 'moved 0.8 m aside to be seen. In the game it sits at 0, 0, 0 of the seat, like all babies'; bpy.data.objects['Shot_Babies'].location = (-1, 0, .5)
for o in seat.values():
    if o.type == 'MESH' and o.name in ('Seat_Mobile', 'Mobile_Toys', 'Seat_Milk', 'Seat_Crown'): o.hide_render = True; o.hide_set(True)
studio(); s.frame_start, s.frame_end = 1, 72; s.frame_set(1); bpy.data.orphans_purge(do_recursive=True); bpy.ops.file.pack_all()
for i in bpy.data.images:
    if i.source == 'FILE':
        i.filepath_raw = ('//../last-weapons/source/maps/' if 'Weapons6' in i.filepath else '//source/maps/') + os.path.basename(i.filepath.replace('\\', '/'))
        for p in i.packed_files: p.filepath = i.filepath_raw
for sc in bpy.data.scenes: sc.render.filepath = '//'
bpy.ops.wm.save_as_mainfile(filepath=HOME + '/tower-babies.blend', compress=True); print('OUT saved')
