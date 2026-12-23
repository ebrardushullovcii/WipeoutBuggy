"""Makes the GLB files from the finished .blend, nothing else needed. From art/lifeguard-tower:
blender -b lifeguard-tower.blend --factory-startup --python-exit-code 1 -P source/export.py            all of them
blender -b lifeguard-tower.blend --factory-startup --python-exit-code 1 -P source/export.py -- lod1    only one of tower, lod1, lod2, collision
The lifeguards have their own file and need their own run:
blender -b lifeguards.blend --factory-startup --python-exit-code 1 -P source/export.py            writes lifeguard.glb, lifeguard-muscle.glb and lifeguard-hunk.glb
blender -b surfers-carried.blend --factory-startup --python-exit-code 1 -P source/export.py        writes surfer-carried.glb and tower-breaker-carried.glb"""
import bpy,os,sys,json
D=os.path.dirname(bpy.data.filepath);ARG=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if bpy.data.filepath.endswith('surfers-carried.blend'):         # skeletons with moves for the surfers' own meshes, plus one plain body to look at
 NAMES=dict(surfer='surfer-carried',breaker='tower-breaker-carried');keep=ARG[0] if ARG else None
 if not keep:
  import subprocess
  for k in NAMES:subprocess.run([bpy.app.binary_path,'-b',bpy.data.filepath,'--factory-startup','--python-exit-code','1','-P',os.path.abspath(__file__),'--',k],check=True)
  sys.exit(0)
 for a in list(bpy.data.actions):
  if not a.name.startswith(keep+'_'):bpy.data.actions.remove(a)
  else:a.name=a.name[len(keep)+1:]
 for o in list(bpy.data.objects):
  if not o.name.startswith(keep):bpy.data.objects.remove(o)
  else:o.hide_viewport=False;o.hide_set(False);o.select_set(True)
 r=bpy.data.objects[keep+'-carried'];r.location=(0,0,0);bpy.context.view_layer.objects.active=r
 bpy.ops.export_scene.gltf(filepath=D+'/'+NAMES[keep]+'.glb',use_selection=True,export_animations=True,export_skins=True,export_animation_mode='ACTIONS',export_frame_range=False,export_force_sampling=True,export_rest_position_armature=True,export_optimize_animation_size=False,export_anim_slide_to_zero=True,export_anim_single_armature=True);print('OUT',NAMES[keep]+'.glb');sys.exit(0)
if bpy.data.filepath.endswith('lifeguards.blend'):
 NAMES=dict(Lifeguard='lifeguard',Muscle='lifeguard-muscle',Hunk='lifeguard-hunk');keep=ARG[0] if ARG else None
 if not keep:                                                # one fresh Blender per file, because each keeps only its own moves
  import subprocess
  for k in NAMES:subprocess.run([bpy.app.binary_path,'-b',bpy.data.filepath,'--factory-startup','--python-exit-code','1','-P',os.path.abspath(__file__),'--',k],check=True)
  sys.exit(0)
 for a in list(bpy.data.actions):
  if not a.name.startswith(keep+'_'):bpy.data.actions.remove(a)
  else:a.name=a.name[len(keep)+1:]
 for o in list(bpy.data.objects):
  if o.name!=keep and (not o.parent or o.parent.name!=keep):bpy.data.objects.remove(o)
  else:o.hide_viewport=False;o.hide_set(False);o.select_set(True)
 r=bpy.data.objects[keep];r.location=(0,0,0);bpy.context.view_layer.objects.active=r
 bpy.ops.export_scene.gltf(filepath=D+'/'+NAMES[keep]+'.glb',use_selection=True,export_animations=True,export_skins=True,export_animation_mode='ACTIONS',export_frame_range=False,export_force_sampling=True,export_rest_position_armature=True,export_optimize_animation_size=False,export_anim_slide_to_zero=True,export_anim_single_armature=True);print('OUT',NAMES[keep]+'.glb');sys.exit(0)
D=os.path.dirname(bpy.data.filepath);J=json.load(open(D+'/parts.json'));O=bpy.data.objects;arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
SETS=dict(tower=('lifeguard-tower.glb',list(J['parts'])),lod1=('lifeguard-tower-lod1.glb',[n+'_LOD1' for n in J['parts']]),lod2=('lifeguard-tower-lod2.glb',[n+'_LOD2' for n in J['parts']]),collision=('lifeguard-tower-collision.glb',list(J['collision'])))
for c in bpy.data.collections:c.hide_viewport=c.hide_render=False
def show(l):l.hide_viewport=l.exclude=False;[show(c) for c in l.children]
show(bpy.context.view_layer.layer_collection)
for o in O:o.hide_viewport=False;o.hide_set(False)
for k in arg or SETS:
 file,names=SETS[k];missing=[n for n in names if n not in O];assert not missing,missing
 bpy.ops.object.select_all(action='DESELECT');[O[n].select_set(True) for n in names];bpy.context.view_layer.objects.active=O[names[0]]
 bpy.ops.export_scene.gltf(filepath=D+'/'+file,use_selection=True,export_yup=True,export_animations=False,export_materials='NONE' if k=='collision' else 'EXPORT');print('OUT',file,len(names),'parts')
