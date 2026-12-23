import bpy,os,numpy as np
from mathutils.kdtree import KDTree
def check():
 sc=bpy.context.scene
 rig=next(o for o in sc.objects if o.type=='ARMATURE');ob=next(o for o in sc.objects if o.type=='MESH')
 ob.data.calc_loop_triangles()
 print('mesh',len(ob.data.loop_triangles),'bones',len(rig.data.bones),'maps',[(i.name,i.size[:]) for i in bpy.data.images if i.packed_file])
 print('weights',max(abs(sum(g.weight for g in v.groups)-1) for v in ob.data.vertices))
 poses={}
 rig.animation_data.use_nla=False
 for act in bpy.data.actions:
  print(act.name,act.frame_range[:])
  key=next(n for n in ['Garage','Seated','Drive'] if n in act.name)
  rig.animation_data.action=act
  if len(act.slots):rig.animation_data.action_slot=act.slots[0]
  for f in (range(1,50) if key=='Drive' else [1]):
   sc.frame_set(f);ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
   vs=np.array([ev.matrix_world@v.co for v in ev.data.vertices]);poses[key,f]=vs
   print('pose',key,f,vs.min(axis=0),vs.max(axis=0))
 print('loop endpoint delta',np.abs(poses['Drive',1]-poses['Drive',49]).max())
 return poses
a=check();bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=os.path.abspath('captain-crumbs.glb'));b=check()
for key in a:
 tr=KDTree(len(a[key]))
 for i,p in enumerate(a[key]):tr.insert(p,i)
 tr.balance()
 error=max(tr.find(p)[2] for p in b[key]); print('deviation',key,error); assert error < .00002
