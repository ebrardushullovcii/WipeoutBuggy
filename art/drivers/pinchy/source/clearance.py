"""Check the shipped GLB and the current, unmodified buggy at matching origins."""
import bpy,os
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath('pinchy.glb'))
s=bpy.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE')
pilot=next(o for o in s.objects if o.type=='MESH' and o.find_armature()==rig)
from mathutils import Vector
truck=os.getenv('TRUCK')
off=Vector((0,.12,.90)) if truck else Vector((0,0,0))
cockpit='Cockpit' if truck else 'Flight deck'
with bpy.data.libraries.load(os.path.abspath(truck or '../../hero-buggy/buggy.blend')) as (src,dst):
 dst.scenes=src.scenes[:1]
bpy.context.window.scene=dst.scenes[0]
bpy.context.view_layer.update()
car={}
for obj in (dst.scenes[0].objects if truck else bpy.data.collections['HERO BUGGY'].all_objects):
 if obj.type!='MESH':continue
 vs=[(obj.matrix_world@v.co)-off for v in obj.data.vertices]
 car[obj.name]=BVHTree.FromPolygons(vs,[p.vertices[:] for p in obj.data.polygons])
bpy.context.window.scene=s
rig.animation_data.use_nla=False
checked=set()
for a in bpy.data.actions:
 if not any(k in a.name for k in ['Seated','Drive']):continue
 rig.animation_data.action=a
 if len(a.slots):rig.animation_data.action_slot=a.slots[0]
 for f in range(1,int(a.frame_range.y)+1):
  s.frame_set(f)
  ob=pilot.evaluated_get(bpy.context.evaluated_depsgraph_get())
  vs=[ob.matrix_world@v.co for v in ob.data.vertices]
  polygons=[p.vertices[:] for p in ob.data.polygons]
  act=BVHTree.FromPolygons(vs,polygons)
  hands=set()
  for name,b in car.items():
   for i,j in act.overlap(b):
    assert name==cockpit,(name,a.name,f)
    for v in polygons[i]:
     bone=pilot.vertex_groups[max(pilot.data.vertices[v].groups,key=lambda g:g.weight).group].name
     assert bone.startswith(('crusher','nipper','fit_palm')),(a.name,f,bone)
     hands.add(bone)
  assert {k+'.'+d for k in ('crusher','nipper') for d in 'LR'} <= hands,(a.name,f,hands)
 checked.add(f)
 print('Passed',a.name,f,'frames, both halves of both claws in contact, no other intersections')

assert checked=={2,49}
