"""Builds everything, adds two lighter versions, saves <file>.blend and exports <file>.glb, -lod1.glb and -lod2.glb: python package.py

Also used by spare-sheets/source/package.py, with the model file of that folder.
"""
if 'MODEL' not in globals():
    exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/start.py', encoding='utf8').read())
    MODEL = 'day_out.py'
import re

S = begin()
exec(open(os.path.join(HERE, MODEL), encoding='utf8').read())
exec(open(os.path.join(LAST, 'lighter.py'), encoding='utf8').read())
build()
keep = [o for c in bpy.data.collections for o in c.objects]
full = [o for o in keep if o.type == 'MESH']
low = {1: [], 2: []}
for o in full:
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(o.data)
    bm.free()
S.frame_set(1)
SHARE = globals().get('SHARE', {})
for o in full:
    for n in (1, 2): low[n].append(lighter(o, n, SHARE.get(o.name, (.34, .10))[n - 1] if tris(o) > 150 else .999))
print('OUT triangles', {o.name: (tris(o), tris(low[1][i]), tris(low[2][i])) for i, o in enumerate(full)}, flush=True)
studio()
S.frame_start, S.frame_end = 1, 72
play('none')
for o in bpy.data.objects:                                   # the file opens with the loop that matters
    if o.animation_data:
        for t in o.animation_data.nla_tracks: t.mute = t.name != LOOPS[0]
used = {m.name for o in full for m in o.data.materials}
for m in list(bpy.data.materials):
    if m.name not in used: bpy.data.materials.remove(m)
bpy.ops.outliner.orphans_purge(do_recursive=True)
for a in bpy.data.actions: a.use_fake_user = True
bpy.ops.file.pack_all()
for i in bpy.data.images: i.filepath = i.filepath_raw = '//source/maps/' + os.path.basename(i.filepath)
for l in list(bpy.data.libraries): bpy.data.libraries.remove(l)
S.render.filepath = '//work/'
bpy.ops.wm.save_as_mainfile(filepath=HOME + '/%s.blend' % FILE, compress=True)


def export(meshes, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in [o for o in keep if o.type != 'MESH'] + meshes:
        o.hide_set(False)
        o.hide_viewport = False
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_apply=False, export_optimize_animation_size=False, export_extras=True, export_image_format='AUTO')


for o in list(bpy.data.objects):
    if o.animation_data:
        for t in o.animation_data.nla_tracks: t.mute = False
S.frame_set(1)
export(full, HOME + '/%s.glb' % FILE)
export(low[1], HOME + '/%s-lod1.glb' % FILE)
export(low[2], HOME + '/%s-lod2.glb' % FILE)
print('OUT saved', FILE, '%.1f MB' % (os.path.getsize(HOME + '/%s.blend' % FILE) / 1e6))
