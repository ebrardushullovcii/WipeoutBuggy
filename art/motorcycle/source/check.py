"""Verify the GLB and classify all rider contacts against the exported bike."""
import bpy,os
from mathutils.bvhtree import BVHTree
from collections import defaultdict,Counter
from mathutils import Vector as V
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=os.path.abspath('motorcycle.glb'))
bpy.context.view_layer.update()
bike={}
for ob in s.objects:
 if ob.type!='MESH':continue
 vs=[ob.matrix_world@v.co for v in ob.data.vertices]
 polys=[p.vertices[:] for p in ob.data.polygons]
 print(ob.name,tuple(round(c,4)for c in ob.matrix_world.translation),len(polys),min(v.z for v in vs))
 bike[ob.name]=BVHTree.FromPolygons(vs,polys)
assert len(bike)==10
with bpy.data.libraries.load(os.path.abspath('riding-actions.blend')) as (src,dst):dst.actions=src.actions[:]
for nick,name in [('Nana','nana-nitro'),('Crumbs','captain-crumbs')]:
 with bpy.data.libraries.load(os.path.abspath('../drivers/'+name+'/'+name+'.blend')) as (src,dst):dst.objects=src.objects[:]
 for ob in dst.objects:s.collection.objects.link(ob)
 rig=next(ob for ob in dst.objects if ob.type=='ARMATURE')
 pilot=next(ob for ob in dst.objects if ob.type=='MESH')
 polys=[p.vertices[:]for p in pilot.data.polygons]
 groups=[pilot.vertex_groups[max(v.groups,key=lambda g:g.weight).group].name for v in pilot.data.vertices]
 for key in ['Saddle','Ride']:
  a=bpy.data.actions[nick+'_'+key];rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
  contacts=defaultdict(list);stats=Counter();missing=Counter()
  for f in range(1,int(a.frame_range.y)+1,int(os.getenv('STEP','1'))):
   s.frame_set(f)
   ob=pilot.evaluated_get(bpy.context.evaluated_depsgraph_get())
   vs=[ob.matrix_world@v.co for v in ob.data.vertices]
   if f==1:initial=vs
   if f==a.frame_range.y:
    error=max((u-v).length for u,v in zip(initial,vs))
    print(a.name,'loop deviation',error)
    assert error<1e-5
   bvh=BVHTree.FromPolygons(vs,polys)
   hits=set()
   for k,tree in bike.items():
    for i,j in bvh.overlap(tree):
     v=polys[i][0];bone=groups[v]
     if bone.startswith(('hand','thumb','shape_tip','shape_primaries')) and k=='Steer':hits.add('hand'+bone[-1])
     if bone.startswith(('fit_foot','shape_web')) and k=='Scorchfin_Lean':hits.add('foot'+bone[-1])
     stats[(bone,k)]+=1
     if f==1:contacts[(bone,k)].append(vs[v])
     if k=='Scorchfin_Lean' and bone.startswith(('shape_pelvis','fit_pelvis','shape_saddle','fit_front_pelvis')):hits.add('seat')
   for k in ['handL','handR','footL','footR','seat']:
    if k not in hits:missing[k]+=1
  print(a.name,'missing',dict(missing),'overlaps',dict(stats))
  assert not missing
  for bone,part in stats:
   if part=='Steer':assert bone.startswith(('hand','thumb','shape_tip','shape_primaries')),bone
   else:
    assert part=='Scorchfin_Lean',part
    assert bone.startswith(('fit_foot','shape_web','shape_pelvis','fit_pelvis','shape_saddle','fit_front_pelvis','fit_thigh')),bone
  if key=='Saddle':
   for k,vs in contacts.items():print(k,len(vs),[tuple(round(fn(p[i]for p in vs)*1000) for i in range(3))for fn in (min,max)])
