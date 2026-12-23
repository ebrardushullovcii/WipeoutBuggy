"""Writes a finished file: build.py coast | desert | dam   ->  ../beachcomber[-desert|-dam].blend, and a .glb in ../work for check.py. The .glb is not in git."""
import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf8').read()); exec(open(SRC + '/moves.py', encoding='utf8').read())
WHERE = ARGS[0]; NAME = 'beachcomber' + ('' if WHERE == 'coast' else '-' + WHERE); D = bpy.data; S = start(WHERE.capitalize()); FEET = soles(); new = []
for d in range(4):
    new += [comber(WHERE, d)] + [sack(k, d, WHERE) for k in (1, 2, 3, 4)] + [sack_burst(d, WHERE), lamp_on(d, WHERE)]
    if d < 2: new += [spoon_neck(d, WHERE), spoon_hand(d)]
bake(ARM, CLIPS)
for a in list(D.actions):
    if a.name not in CLIPS: D.actions.remove(a)
for o in list(D.objects):
    if o is not ARM and o not in new: D.objects.remove(o)
for o in new:
    for c in list(o.users_collection): c.objects.unlink(o)
    S.collection.objects.link(o); o.hide_viewport = False; o.hide_set(False); w = max(len([g for g in v.groups if g.weight > 0]) for v in o.data.vertices); print('RESULT', o.name, tris(o), 'bones per point', w, 'size', [round(x, 2) for x in o.dimensions])
for c in list(D.collections): D.collections.remove(c)
ARM.name = ARM.data.name = 'surfer-crowd'; ARM.animation_data.action = None
for t in list(ARM.animation_data.nla_tracks): ARM.animation_data.nla_tracks.remove(t)
for p in ARM.pose.bones: p.matrix_basis = I4.copy()
S.frame_start = 1; S.frame_end = 91; S.frame_set(1); D.orphans_purge(do_recursive=True)
# opening the file shows him with the second sack
for o in new: o.hide_render = o.name not in ('surfer-beachcomber_LOD0', 'sack_2_LOD0', 'spoon_neck_LOD0'); o.hide_set(o.hide_render)
bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/%s.blend' % NAME, compress=True)
os.makedirs(ROOT + '/work', exist_ok=True); bpy.ops.object.select_all(action='DESELECT'); [(o.hide_set(False), o.select_set(True)) for o in [ARM] + new]; bpy.context.view_layer.objects.active = ARM
bpy.ops.export_scene.gltf(filepath=ROOT + '/work/%s.glb' % NAME, use_selection=True, export_format='GLB', export_animations=True, export_skins=True, export_animation_mode='ACTIONS', export_frame_range=False, export_force_sampling=True, export_rest_position_armature=True, export_optimize_animation_size=False, export_anim_slide_to_zero=True, export_anim_single_armature=True, export_influence_nb=4)
print('RESULT saved', NAME, sorted(a.name for a in D.actions))
