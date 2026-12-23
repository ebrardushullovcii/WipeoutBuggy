# Test wheel envelopes against the hull, excluding the shared axle and steering column.
import bpy,os
from mathutils.bvhtree import BVHTree
from math import tau
def bvh(o):
 return BVHTree.FromPolygons([o.matrix_local@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
for file in ['dart','float','tug']:
 bpy.ops.wm.open_mainfile(filepath=os.path.abspath(file+'.blend'))
 for col in bpy.context.scene.collection.children:
  hull=next(o for o in col.objects if o.name.endswith(('Jetboard','SharkHull','PoolSled')))
  tree=bvh(hull)
  for w in col.objects:
   if 'Wheel' not in w.name:continue
   m=0;coords=[]
   for i in range(24):
    w.rotation_euler.x=i*tau/24;bpy.context.view_layer.update()
    hit=tree.overlap(bvh(w))
    m=max(m,len(hit))
    if hit and not coords:coords=[tuple(round(v,3) for v in hull.data.polygons[p].center) for p,_ in hit[:4]]
   print('OVERLAP',w.name,m,coords)
   assert m==0
