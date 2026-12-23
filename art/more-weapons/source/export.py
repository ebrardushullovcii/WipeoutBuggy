# Writes the .glb files again from the .blend files alone, all eighteen or the ones named: blender -b -P export.py -- tornado-drift
import bpy,os,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for n in A or ['tornado-drift','bubble-blower','meteor-landing','fire-trail','loud-speakers','disco-ball','harpoon-chain','giant-octopus','ufo','black-hole-drain','seagull-swarm','crab-crew','inflatable-flamingo','saw-wheels','frost-exhaust','laser-headlights','surfer-actions','breaker-actions']:
 bpy.ops.wm.open_mainfile(filepath=R+'/%s.blend'%n,load_ui=False);bpy.context.scene.frame_set(1);sel=[]
 for o in bpy.data.objects:
  o.select_set(False)
  if o.type in('LIGHT','CAMERA') or any('Studio' in c.name for c in o.users_collection):continue
  if n.endswith('-actions') and not(o.type=='ARMATURE' or (o.parent and o.parent.type=='ARMATURE')):continue
  o.select_set(True);sel.append(o)
 for o in sel:
  for t in (o.animation_data.nla_tracks if o.animation_data else ()):t.mute=False
 bpy.context.scene.frame_set(1);bpy.context.view_layer.update()
 bpy.ops.export_scene.gltf(filepath=R+'/%s.glb'%n,export_format='GLB',use_selection=True,export_yup=True,export_animations=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_apply=False,export_optimize_animation_size=False,export_optimize_animation_keep_anim_object=True,export_optimize_animation_keep_anim_armature=True,export_extras=True,export_image_format='JPEG' if n.endswith('-actions') else 'AUTO')
 print('RESULT exported',n,len(sel))
