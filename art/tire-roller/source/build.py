"""Writes the finished files: build.py -- Coast | Desert | Dam      -> ../tire-roller[-desert|-dam].blend, and a .glb in ../work that only check.py needs
The clips are calculated again for each map from the same numbers, so they are the same in all three files. check.py looks at that."""
import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py')).read())
WHERE = ARGS[0]; NAME = 'tire-roller' + {'Coast': '', 'Desert': '-desert', 'Dam': '-dam'}[WHERE]; D = bpy.data; S = start(WHERE)
# one foot of the crowd's own body, without the board: the clips use it to find the ground
src = D.objects['surfer-finn_LOD3']; FEET = src.copy(); FEET.data = src.data.copy(); S.collection.objects.link(FEET); bm = bmesh.new(); bm.from_mesh(FEET.data); dl = bm.verts.layers.deform.active; gb = FEET.vertex_groups['board'].index
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v[dl].get(gb, 0) > .5], context='VERTS'); bm.to_mesh(FEET.data); bm.free(); FEET.hide_set(False)
new = [roller(WHERE, d) for d in range(4)] + [dizzy(d) for d in range(3)] + [loose_wheel(WHERE, d) for d in range(4)]
bake(ARM, ROLLER)
for a in list(D.actions):
    if a.name not in ROLLER: D.actions.remove(a)
for o in list(D.objects):
    if o is not ARM and o not in new: D.objects.remove(o)
for o in new:
    o.hide_viewport = False; o.hide_set(False); o.hide_render = not o.name.endswith('LOD0') or 'dizzy' in o.name or 'loose' in o.name
    for c in list(o.users_collection): c.objects.unlink(o)
    S.collection.objects.link(o); print('RESULT', o.name, tris(o), 'size', [round(x, 2) for x in o.dimensions])
for c in list(D.collections): D.collections.remove(c)
ARM.name = ARM.data.name = 'surfer-crowd'; ARM.animation_data.action = None
for t in list(ARM.animation_data.nla_tracks): ARM.animation_data.nla_tracks.remove(t)
for p in ARM.pose.bones: p.matrix_basis = I4.copy()
S.render.fps = 30; S.frame_start = 1; S.frame_end = 60; S.frame_set(1); D.orphans_purge(do_recursive=True); bpy.ops.file.pack_all()
for i in D.images:
    if i.packed_file:
        i.filepath_raw = '//source/maps/' + i.name.split('.png')[0] + '.png'
        for q in i.packed_files: q.filepath = i.filepath_raw
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/%s.blend' % NAME, compress=True)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in [ARM] + new]; bpy.context.view_layer.objects.active = ARM
bpy.ops.export_scene.gltf(filepath=WORK + '/%s.glb' % NAME, use_selection=True, export_format='GLB', export_animations=True, export_skins=True, export_animation_mode='ACTIONS', export_frame_range=False, export_force_sampling=True, export_rest_position_armature=True, export_optimize_animation_size=False, export_anim_slide_to_zero=True, export_anim_single_armature=True, export_influence_nb=4)
print('RESULT saved', NAME, sorted((a.name, int(a.frame_range[1])) for a in D.actions), [i.name for i in D.images])
