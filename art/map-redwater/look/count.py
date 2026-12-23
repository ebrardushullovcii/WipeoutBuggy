"""What a map asks of the frame rate: blender -b file.blend -P look/count.py"""
import bpy
s=bpy.context.scene;tri={};n=0;t=0;mats=set();far=0
for c in s.collection.children:
 if c.name[:2] in('08','10','11','12'):continue
 for o in c.all_objects:
  if o.type!='MESH' or o.hide_render:continue
  m=o.data;q=tri.setdefault(m.name,sum(len(p.vertices)-2 for p in m.polygons));n+=1;t+=q;mats|={x.name for x in m.materials if x}
print('BUDGET',bpy.path.basename(bpy.data.filepath),'triangles',t,'without the ground',t-max(tri.values()),'pieces',n,'different',len(tri),'materials',len(mats))
