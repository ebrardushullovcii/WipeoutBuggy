"""Builds the three ghosts, adds two lighter versions, saves more-ghost-cars.blend and writes more-ghost-cars.glb, -lod1.glb and -lod2.glb: python package.py    (needs drape.py for all three first)"""
import os

exec(compile(open(os.path.dirname(os.path.abspath(__file__)) + '/start.py', encoding='utf8').read(), 'start.py', 'exec')); exec(compile(open(HERE + '/ghosts.py', encoding='utf8').read(), 'ghosts.py', 'exec')); exec(compile(open(LAST + '/source/lighter.py', encoding='utf8').read(), 'lighter.py', 'exec'))
NAME = 'more-ghost-cars'; s = begin(); roots = build(); full = [o for o in bpy.data.objects if o.type == 'MESH']; parts = list(bpy.data.objects); low = {1: [], 2: []}; s.frame_set(1); all_islands = islands
for o in full:
    m = bmesh.new(); m.from_mesh(o.data); bmesh.ops.delete(m, geom=[v for v in m.verts if not v.link_faces], context='VERTS'); m.to_mesh(o.data); m.free(); own = o.name.startswith(('GhostPaws', 'GhostStains', 'GhostPrice'))
    islands = (lambda bm: []) if own else all_islands              # lighter.py drops small loose bits first, and toes are small loose bits
    for n, share in ((1, .40), (2, .20)) if own else ((1, .34), (2, .10)): low[n].append(lighter(o, n, share))
islands = all_islands
for n in (1, 2):
    # a thinner sheet lies a little differently, so everything on it is lifted until it is clear again
    for o in low[n]:
        kind, car = o.name.split('_')[:2]
        if kind == 'GhostSheet': continue
        sheet = bpy.data.objects['GhostSheet_%s_LOD%d' % (car, n)].data; sheet.calc_loop_triangles(); tree = BVHTree.FromPolygons([v.co for v in sheet.vertices], [list(t.vertices) for t in sheet.loop_triangles])
        for v in o.data.vertices:
            p, m, i, d = tree.find_nearest(v.co); h = (v.co - p).dot(m); least = .03 * n + (.01 if kind == 'GhostEyes' and d > .06 else 0)
            if h < least and d < .3: v.co += m * (least - h)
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
for ending, meshes in (('', full), ('-lod1', low[1]), ('-lod2', low[2])): export(meshes, HOME + '/%s%s.glb' % (NAME, ending))

# the file for people: all three side by side, drifting
for o in low[1] + low[2]: o.hide_set(True); o.hide_render = True
for n, p in INSPECT.items(): bpy.data.objects[n].location = p; bpy.data.objects[n]['note'] = 'moved aside to be seen. In the game it sits exactly where the car was'
play('Ghost_Drift'); studio(); s.frame_start, s.frame_end = 1, 48; s.frame_set(1); bpy.data.orphans_purge(do_recursive=True); bpy.ops.file.pack_all()
for i in bpy.data.images:
    if i.source == 'FILE':
        i.filepath_raw = '//../last-weapons/source/maps/' + os.path.basename(i.filepath.replace('\\', '/'))
        for p in i.packed_files: p.filepath = i.filepath_raw
for f in list(bpy.data.fonts): bpy.data.fonts.remove(f)
for sc in bpy.data.scenes: sc.render.filepath = '//'
bpy.ops.wm.save_as_mainfile(filepath=HOME + '/%s.blend' % NAME, compress=True); print('OUT saved')
