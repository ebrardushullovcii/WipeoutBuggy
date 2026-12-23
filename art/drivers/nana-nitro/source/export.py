rig['Description']='Nana Nitro | 1 m per unit | -Y forward. Garage stands at origin. Seated and Nitro_Drive match the Sunskipper 05 at identity.'
rig['Loop']='24 fps, frames 1-48, frame 49 repeats 1. Fit bones shape the suit for the fixed harness and wheel.'
for a in [stand,sit,looping]:a.use_fake_user=True
s.name='Nana Nitro'
s.world=bpy.data.worlds.new('Garage')
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  view=area.spaces.active;view.overlay.show_overlays=False;view.shading.type='MATERIAL'
  view.region_3d.view_distance=2.19;view.region_3d.view_location=(-.096,0,.643)
  view.region_3d.view_rotation=V((.19,1,-.10)).to_track_quat('-Z','Y')
 if area.type=='DOPESHEET_EDITOR':
  area.spaces.active.mode='ACTION'
bpy.context.preferences.filepaths.save_version=0
s.frame_set(1);bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('nana-nitro.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.abspath('nana-nitro.glb'),export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_frame_range=False,export_force_sampling=True,export_optimize_animation_size=False,export_rest_position_armature=True)
