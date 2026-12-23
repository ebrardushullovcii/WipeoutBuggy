"""Saves the surfer's clips that belong to the sheet, on his own skeleton: python surfers.py  -> surfer-spare.blend and .glb. The surfer in the file is only there to look at."""
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/start.py', encoding='utf8').read())
SURF['ROOT'] = os.path.join(ART, 'last-weapons')
arm = SURF['library']()
S = bpy.context.scene
S.render.fps = 24
for n, (k, fn) in CLIPS.items():
    if arm.animation_data:
        for t in arm.animation_data.nla_tracks: t.mute = True
    S.frame_set(1)
    clip(arm, n, k, lambda f: put_pose(arm, n, f), 1)
for a in bpy.data.actions: a.use_fake_user = True
rest(arm)
play('Spare_Run')
S.render.filepath = '//work/'
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
for i in bpy.data.images: i.filepath = i.filepath_raw = '//source/maps/' + os.path.basename(i.filepath)
bpy.ops.wm.save_as_mainfile(filepath=HOME + '/surfer-spare.blend', compress=True)
for t in arm.animation_data.nla_tracks: t.mute = False
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects: o.select_set(o == arm or (o.type == 'MESH' and o.parent == arm))
bpy.ops.export_scene.gltf(filepath=HOME + '/surfer-spare.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='JPEG')
print('OUT saved surfer-spare', [(a.name, tuple(a.frame_range)) for a in bpy.data.actions], '%.1f MB' % (os.path.getsize(HOME + '/surfer-spare.blend') / 1e6))
