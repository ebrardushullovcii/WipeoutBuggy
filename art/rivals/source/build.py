import os,sys
sys.path.insert(0,os.path.abspath('source'));sys.dont_write_bytecode=True
for file in ['core','riders','rides','motion']:
 if os.path.exists('source/'+file+'.py'):exec(open('source/'+file+'.py').read())
for K,file in enumerate(['dart','float','tug']):
 if str(K) not in os.getenv('BUILD','012'):continue
 bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.render.fps=24;sc.frame_end=49
 for variant,row in enumerate(teams[K]):
  bones={};count=0;name,num=row[:2]
  col=bpy.data.collections.new(name+'_'+num);sc.collection.children.link(col)
  pair=empty('Grid');pair.location.x=variant*[2.24,2.77,3.51][K];ride=empty('Ride',pair)
  paint_material();torso()
  for s in [-1,1]:legs(s);arms(s)
  head();rig();mesh('Surfer',parent=arm,rider=True)
  if 'vehicle' in globals():vehicle()
  if 'animate' in globals():animate()
  print('TOTAL',name,count)
 sc.frame_set(1);bpy.context.view_layer.update()
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.overlay.show_overlays=False;sp.shading.type='MATERIAL';sp.shading.studiolight_rotate_z=.65
   sp.region_3d.view_distance=6.8;sp.region_3d.view_location=(pair.location.x/2,0,1.33)
   sp.region_3d.view_rotation=V((-.365,1,-.243)).to_track_quat('-Z','Y')
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(file+'.blend'),compress=True)
 if os.getenv('EXPORT'):
  bpy.ops.export_scene.gltf(filepath=os.path.abspath(file+'.glb'),export_format='GLB',export_animations=True,export_skins=True,export_animation_mode='NLA_TRACKS',export_anim_slide_to_zero=True,export_frame_range=False,export_force_sampling=True,export_rest_position_armature=True)
