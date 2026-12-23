import bpy, os,struct,json,numpy as np
from mathutils import Vector as V
for file in ['dart','float','tug']:
 b=open(file+'.glb','rb').read();n=struct.unpack_from('<I',b,12)[0]
 model=json.loads(b[20:20+n])
 def attr(i):
  a=model['accessors'][i];v=model['bufferViews'][a['bufferView']]
  off=28+n+v.get('byteOffset',0)+a.get('byteOffset',0)
  return np.frombuffer(b,'<f4',count=a['count']*dict(VEC3=3,VEC4=4,SCALAR=1)[a['type']],offset=off).reshape(a['count'],-1)
 def samples(clip):
  out={}
  for ch in clip['channels']:
   t=ch['target'];s=clip['samplers'][ch['sampler']];v=attr(s['output'])
   assert np.isfinite(v).all()
   out[(model['nodes'][t['node']]['name'],t['path'])]=v
  return out
 assert len(model['animations'])==len(model['skins'])*2
 assert all('bufferView' in im for im in model['images'])
 for clip in model['animations']:
  if 'Loop' not in clip['name']:continue
  frames=samples(clip);wipe=samples(next(i for i in model['animations'] if i['name']==clip['name'].replace('RideLoop','Wipeout')))
  gap=max(abs(v[0]-v[-1]).max() for v in frames.values())
  motion=max(abs(v-v[0]).max() for v in frames.values())
  diff=max(abs(wipe[k][0]-v[0]).max() for k,v in frames.items())
  print('CLIP',clip['name'],gap,motion,diff,flush=True)
  assert gap<.0001 and motion>.025 and diff>.12
 for m in model['meshes']:
  for p in m['primitives']:
   if 'WEIGHTS_0' in p['attributes']:
    w=attr(p['attributes']['WEIGHTS_0']);assert np.max(abs(w.sum(axis=1)-1))<.00001
 bpy.ops.wm.open_mainfile(filepath=os.path.abspath(file+'.blend'))
 sc=bpy.context.scene
 assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
 for col in sc.collection.children:
  ride=next(o for o in col.objects if o.name.endswith('_Ride'));a=next(o for o in col.objects if o.type=='ARMATURE')
  assert len(a.data.bones)==20 and len(a.animation_data.nla_tracks)==2 and a.parent==ride.parent
  surf=a.children[0];assert all(abs(sum(g.weight for g in v.groups)-1)<.00001 for v in surf.data.vertices)
  assert all(len(v.groups)<3 for v in surf.data.vertices)
  assert all(not o.data.validate(verbose=True) for o in col.objects if o.type=='MESH')
  pos=[(o.matrix_local @ p.co) for o in ride.children for p in o.data.vertices]
  dims=[round(max(p[i] for p in pos)-min(p[i] for p in pos),3) for i in range(3)]
  n=sum(len(o.data.loop_triangles) for o in col.objects if o.type=='MESH')
  contact=max(abs(min(v.co.z for v in o.data.vertices)+o.location.z) for o in ride.children if 'Wheel' in o.name)
  print('RIDE',col.name,n,dims,contact,flush=True)
  assert n<35000 and contact<.006
  for i in range(1,50):
   sc.frame_set(i);pose=a.pose.bones
   for bone in ['hand.L','hand.R','foot.L','foot.R']:
    if file=='dart' and bone.startswith('hand'):continue
    err=(pose[bone].head-a.data.bones[bone].head_local).length
    if err>.003:print('CONTACT',col.name,bone,i,err)
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=os.path.abspath(file+'.glb'))
 rigs=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
 assert len(rigs)==len(model['skins'])
 print('ROUND TRIP',file,[(arm.name,len(arm.data.bones),len(arm.animation_data.nla_tracks)) for arm in rigs])
 for a in rigs:
  assert len(a.animation_data.nla_tracks)==2
  grid=a.parent
  vehicle=next(child for child in grid.children if child.name.endswith('_Ride'))
  skin=next(o for o in bpy.context.scene.objects if any(md.type=='ARMATURE' and md.object==a for md in o.modifiers))
  def snapshot():
   bpy.context.view_layer.update()
   ev=skin.evaluated_get(bpy.context.evaluated_depsgraph_get())
   return np.array([tuple(ev.matrix_world@v.co) for v in ev.data.vertices])
  ad=a.animation_data;ad.action=None
  for tr in ad.nla_tracks:tr.mute='Wipeout' in tr.name
  bpy.context.scene.frame_set(1)
  start=snapshot()
  mat=a.matrix_world.copy();a.parent=None;a.matrix_world=mat
  assert np.max(abs(snapshot()-start))<.0001
  fixed={o:o.matrix_world.copy() for o in vehicle.children}
  a.location+=V((.4,-.7,2))
  assert np.max(abs(snapshot()-start-np.array([.4,-.7,2])))<.0001
  for tr in ad.nla_tracks:tr.mute='Wipeout' not in tr.name
  bpy.context.scene.frame_set(2)
  displacement=np.max(abs(snapshot()-start-np.array([.4,-.7,2])))
  assert displacement>.24
  assert all(o.matrix_world==old for o,old in fixed.items())
  print('DETACHED',a.name,round(displacement,3))
