"""Measure tire clearance and verify actual pivot motion in the exported hierarchy."""
import os,bpy
from math import radians
from mathutils import Matrix as M,Vector as V
from mathutils.bvhtree import BVHTree
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath('motorcycle.glb'))
s=bpy.context.scene
def ob(n):return s.objects[n]
def tree(n,tire=False):
 o=ob(n);vs=[o.matrix_world@v.co for v in o.data.vertices]
 p=[f.vertices[:] for f in o.data.polygons if not tire or all(o.data.vertices[i].co.yz.length>.26 for i in f.vertices)]
 return BVHTree.FromPolygons(vs,p)
D=V((0,.445,.896)).normalized()
start=ob('Slider').location.copy()
bpy.context.view_layer.update()
body=tree('Scorchfin_Lean')
for n in ['Swingarm','FrontWheel','RearWheel']:ob(n).rotation_mode='XYZ'
for front in [True,False]:
 wheel='FrontWheel' if front else 'RearWheel'
 for travel in [-.025,0,.025,.04]:
  for steer in ([-18,0,18] if front else [0]):
   ob('Steer').rotation_mode='QUATERNION'
   ob('Steer').rotation_quaternion=M.Rotation(radians(steer),3,D).to_quaternion()
   ob('Slider').location=start+D*travel
   ob('Swingarm').rotation_euler.x=travel/.667
   bpy.context.view_layer.update()
   axle=ob(wheel).matrix_world.translation.copy()
   for phase in [0,.109]:
    ob(wheel).rotation_euler.x=phase
    bpy.context.view_layer.update()
    assert (ob(wheel).matrix_world.translation-axle).length<1e-6
    tire=tree(wheel,True)
    hits={'frame':len(tire.overlap(body))}
    for k in (['Steer','Slider'] if front else ['Swingarm','ShockTop_L','ShockTop_R']):
     hits[k]=len(tire.overlap(tree(k)))
    print(wheel,travel,steer,phase,hits)
    assert not any(hits.values()),(wheel,travel,steer,phase,hits)
