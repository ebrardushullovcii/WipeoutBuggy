"""Check the shipped GLB and the current, unmodified buggy at matching origins."""
import bpy,os
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath('captain-crumbs.glb'))
s=bpy.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE')
pilot=next(o for o in s.objects if o.type=='MESH')
with bpy.data.libraries.load(os.path.abspath('../../hero-buggy/buggy.blend')) as (src,dst):
 dst.scenes=src.scenes[:1]
bpy.context.window.scene=dst.scenes[0]
bpy.context.view_layer.update()
car={}
for obj in bpy.data.collections['HERO BUGGY'].all_objects:
 if obj.type!='MESH':continue
 vs=[obj.matrix_world@v.co for v in obj.data.vertices]
 car[obj.name]=BVHTree.FromPolygons(vs,[p.vertices[:] for p in obj.data.polygons])
bpy.context.window.scene=s
rig.animation_data.use_nla=False
for a in bpy.data.actions:
 if 'Garage' in a.name:continue
 rig.animation_data.action=a
 if len(a.slots):rig.animation_data.action_slot=a.slots[0]
 for f in range(1,int(a.frame_range.y)+1):
  s.frame_set(f)
  ob=pilot.evaluated_get(bpy.context.evaluated_depsgraph_get())
  vs=[ob.matrix_world@v.co for v in ob.data.vertices]
  polygons=[p.vertices[:] for p in ob.data.polygons]
  act=BVHTree.FromPolygons(vs,polygons)
  wings=set()
  for name,b in car.items():
   for i,j in act.overlap(b):
    assert name=='Flight deck' and bpy.data.objects[name].data.materials[bpy.data.objects[name].data.polygons[j].material_index].name.startswith('13'),(name,a.name,f)
    for v in polygons[i]:
     bone=pilot.vertex_groups[max(pilot.data.vertices[v].groups,key=lambda g:g.weight).group].name
     assert bone.startswith(('shape_primaries','shape_tip')),(a.name,f,bone)
     wings.add(bone[-1])
  assert wings=={'L','R'},(a.name,f,wings)
 print('Passed',a.name,f,'frames, both wings in contact, no other intersections')
