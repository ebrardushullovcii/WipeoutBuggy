# package.py <weapon>: builds the weapon, saves <file>.blend and exports <file>.glb next to it
import os,json;exec(open(os.path.dirname(os.path.abspath(__file__))+'/kit.py').read())
exec(open(SRC+'/%s.py'%ARGS[0]).read());s=begin();R_=build()
for n,p in INSPECT.items():bpy.data.objects[n].location=p
keep=[o for c in bpy.data.collections for o in c.objects]
collection('CAR SPOTS (buggy space)');h=empty('CarSpots',None,(0,5,0))
for n,q in SPOTS.items():
 for i,(p,a,w) in enumerate(q):e=empty('Spot_%d_%s'%(i+1,n),h,p,(0,0,a) if not isinstance(a,tuple) else a,.2,'ARROWS');e['place']=w;keep.append(e)
keep.append(h);studio();s.frame_start=1;s.frame_end=48;s.frame_set(1)
for a in bpy.data.actions:a.use_fake_user=True
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/%s.blend'%FILE,compress=True)
bpy.ops.object.select_all(action='DESELECT')
for o in keep:o.select_set(True)
for o in list(bpy.data.objects):
 if o.animation_data:
  for t in o.animation_data.nla_tracks:t.mute=False
# the last clip of every piece is its idle, so the GLB nodes rest in that pose
s.frame_set(1);bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=ROOT+'/%s.glb'%FILE,export_format='GLB',use_selection=True,export_yup=True,export_animations=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_apply=False,export_optimize_animation_size=False,export_optimize_animation_keep_anim_object=True,export_optimize_animation_keep_anim_armature=True,export_extras=True,export_image_format='AUTO')
print('RESULT saved',FILE)
