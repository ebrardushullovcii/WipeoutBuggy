"""Writes the finished files.  python build.py -- coast | desert | dam     -> ../twins-<map>.blend and .glb
                           python build.py -- clips                   -> ../twins-crowd-clips.blend, the crowd's clips refitted for the pair, with light bodies to look at
Runs with the bpy module of Blender 5.3.1, or with blender -b -P."""
import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf8').read())
for n in ('rig.py', 'moves.py', 'refit.py'): exec(open(os.path.join(SRC, n), encoding='utf8').read())
WHAT = ARGS[0]; D = bpy.data; S = start('Coast' if WHAT == 'clips' else WHAT.capitalize()); NAME = 'twins-crowd-clips' if WHAT == 'clips' else 'twins-' + WHAT
new = twins('Coast' if WHAT == 'clips' else WHAT.capitalize(), (1,) if WHAT == 'clips' else (0, 1, 2, 3)); learn(ARM); light(D.objects['surfer-finn_LOD3'])
if WHAT == 'clips': print('RESULT refitted', refit_all())
else: make_own()
for a in list(D.actions):
    if not a.name.endswith(('_L', '_R')): D.actions.remove(a)
for o in list(D.objects):
    if o is not ARM and o not in new: D.objects.remove(o)
for o in new:
    o.hide_viewport = False; o.hide_set(False); o.hide_render = not o.name.endswith('LOD1' if WHAT == 'clips' else 'LOD0')
    for c in list(o.users_collection): c.objects.unlink(o)
    S.collection.objects.link(o); print('RESULT', o.name, tris(o), 'size', [round(x, 2) for x in o.dimensions], 'most bones', max(len([g for g in v.groups if g.weight > 0]) for v in o.data.vertices))
for c in list(D.collections): D.collections.remove(c)
ARM.name = ARM.data.name = 'surfer-crowd'; k = ARM.animation_data; k.action = None
for t in list(k.nla_tracks): k.nla_tracks.remove(t)
for p in ARM.pose.bones: p.matrix_basis = I4.copy()
S.frame_start = 1; S.frame_end = 60; S.frame_set(1); D.orphans_purge(do_recursive=True); bpy.ops.file.pack_all()
for i in D.images:
    if i.packed_file:
        i.filepath_raw = '//source/maps/' + i.name
        for q in i.packed_files: q.filepath = i.filepath_raw
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/%s.blend' % NAME, compress=True, relative_remap=False)
if WHAT == 'clips': ARM.animation_data.action = D.actions['Surfer_Dance_Twist_L']; bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/%s.blend' % NAME, compress=True, relative_remap=False); print('RESULT saved', NAME, len(D.actions), 'clips', os.path.getsize(ROOT + '/%s.blend' % NAME) // 1024, 'KB'); sys.exit(0)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in [ARM] + new]; bpy.context.view_layer.objects.active = ARM
bpy.ops.export_scene.gltf(filepath=ROOT + '/%s.glb' % NAME, use_selection=True, export_format='GLB', export_animations=True, export_skins=True, export_animation_mode='ACTIONS', export_frame_range=False, export_force_sampling=True, export_rest_position_armature=True, export_optimize_animation_size=False, export_anim_slide_to_zero=True, export_anim_single_armature=True, export_influence_nb=4)
print('RESULT saved', NAME, len(D.actions), 'clips', os.path.getsize(ROOT + '/%s.blend' % NAME) // 1024, 'KB')
