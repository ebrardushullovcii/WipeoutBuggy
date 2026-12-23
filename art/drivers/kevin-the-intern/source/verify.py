import bpy,os,numpy as np
from mathutils.kdtree import KDTree
import json,struct
with open('kevin-the-intern.glb','rb') as src:
 src.seek(12)
 size,kind=struct.unpack('<II',src.read(8))
 data=json.loads(src.read(size))
assert len(data['meshes'])==len(data['materials'])==len(data['skins'])==1
assert len(data['images'])==2 and len(data['animations'])==5
# Blender may create an unskinned Icosphere for bone display on import.

def check():
 sc=bpy.context.scene
 rig=next(o for o in sc.objects if o.type=='ARMATURE');ob=next(o for o in sc.objects if o.type=='MESH' and o.find_armature()==rig)
 ob.data.calc_loop_triangles()
 print('mesh',len(ob.data.loop_triangles),'bones',len(rig.data.bones),'maps',[(i.name,i.size[:]) for i in bpy.data.images if i.packed_file])
 print('weights',max(abs(sum(g.weight for g in v.groups)-1) for v in ob.data.vertices))
 assert len([o for o in sc.objects if o.type=='MESH' and o.find_armature()==rig])==len(ob.data.materials)==1
 assert len([i for i in bpy.data.images if i.packed_file and tuple(i.size)==(2048,2048)])==2
 assert max(abs(sum(g.weight for g in v.groups)-1) for v in ob.data.vertices)<1e-5
 poses={}
 rig.animation_data.use_nla=False
 for act in bpy.data.actions:
  print(act.name,act.frame_range[:])
  key=next(n for n in ['Garage','Seated','Drive','Saddle','Ride'] if n in act.name)
  rig.animation_data.action=act
  if len(act.slots):rig.animation_data.action_slot=act.slots[0]
  for f in ([1,11,22,35,49] if key in ('Drive','Ride') else [1]):
   sc.frame_set(f);ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
   vs=np.array([ev.matrix_world@v.co for v in ev.data.vertices]);poses[key,f]=vs
   print('pose',key,f,vs.min(axis=0),vs.max(axis=0))
 for key in ['Drive','Ride']:
  delta=np.abs(poses[key,1]-poses[key,49]).max()
  print(key,'loop endpoint delta',delta)
  assert delta<1e-5
 assert len(poses)==13
 return poses
a=check();bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=os.path.abspath('kevin-the-intern.glb'));b=check()
for key in a:
 tr=KDTree(len(a[key]))
 for i,p in enumerate(a[key]):tr.insert(p,i)
 tr.balance()
 error=max(tr.find(p)[2] for p in b[key])
 print('deviation',key,error)
 assert error<1e-5
