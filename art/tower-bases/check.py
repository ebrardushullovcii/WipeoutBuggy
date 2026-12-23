"""Measures the bases: python check.py

 1. Shape: the top is flat at 0 and nothing reaches past 8 x 8 m or above the top.
 2. Backs: looks at every base from 6,000 directions, from level to steeply above. The game doesn't draw the back of a face, so none may be seen first.
 3. Slopes: 20,000 random places on each real map, turned any way. How far does the ground fall away under the 8 x 8 m?
 4. GLB: exports, imports again and compares."""
import bpy,os,tempfile,numpy as np
from math import *
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
HERE=os.path.dirname(os.path.abspath(__file__));ART=os.path.join(HERE,'..');rng=np.random.default_rng(1);bad=0
def tris(me):return sum(len(p.vertices)-2 for p in me.polygons)
for file in ('tower-bases','tower-bases-lods'):
 bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE,file+'.blend'))
 for o in sorted(bpy.data.objects,key=lambda q:q.name):
  P=np.array([v.co for v in o.data.vertices]);B=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get());back=[0,0]
  for k in range(6000):
   a,e=rng.uniform(0,tau),radians(rng.uniform(0,80));d=V((cos(a)*cos(e),sin(a)*cos(e),sin(e)));t=V((rng.uniform(-3.9,3.9),rng.uniform(-3.9,3.9),rng.uniform(-6,0)));h=B.ray_cast(t+d*40,-d)
   if h[0] is not None:back[0]+=1;back[1]+=h[1].dot(d)<-1e-4
  ok=np.abs(P[:,:2]).max()<=4.06 and P[:,2].max()<=.012 and back[1]/back[0]<.002;bad+=not ok
  print('%-28s %5d triangles, %d materials, widest %.3f m from the middle, highest %.3f, lowest %.2f, backs seen %d of %d %s'%(o.name,tris(o.data),len(o.data.materials),np.abs(P[:,:2]).max(),P[:,2].max(),P[:,2].min(),back[1],back[0],'' if ok else '  <-- LOOK HERE'))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE,'tower-bases.blend'));want={o.name:(tris(o.data),tuple(round(q,3) for q in o.dimensions)) for o in bpy.data.objects};glb=os.path.join(tempfile.mkdtemp(),'bases.glb')
bpy.ops.export_scene.gltf(filepath=glb,export_vertex_color='ACTIVE');size=os.path.getsize(glb);bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=glb)
got={o.name:(tris(o.data),tuple(round(q,3) for q in o.dimensions)) for o in bpy.data.objects if o.type=='MESH'};dye=all(o.data.color_attributes for o in bpy.data.objects if o.type=='MESH');print('GLB',size//1024,'KB, same after importing it again:',got==want,'paint still there:',dye);bad+=got!=want or not dye
for file,ground,water in (('map-coast/map-coast.blend','Sunbreak • ground',.3),('map-redwater/redwater-look.blend','Redwater • ground',-99),('map-dam/map-dam.blend','Dam • ground',-99)):
 if not os.path.exists(os.path.join(ART,file)):print('no',file);continue
 bpy.ops.wm.open_mainfile(filepath=os.path.join(ART,file));g=bpy.context.scene.objects[ground];B=BVHTree.FromObject(g,bpy.context.evaluated_depsgraph_get());D=[]
 while len(D)<20000:
  x,y,a=rng.uniform(-220,220),rng.uniform(-220,220),rng.uniform(0,tau);c,q=cos(a),sin(a);H=[B.ray_cast(V((x+i*c-j*q,y+i*q+j*c,200)),V((0,0,-1)))[0] for i in (-4,-2,0,2,4) for j in (-4,-2,0,2,4)]
  if any(h is None for h in H) or min(h.z for h in H)<water:continue
  z=[h.z for h in H];D.append(max(z)-min(z)+.12)
 D=np.array(D);print('%-10s needs %.1f m in half of all places, %.1f in 90%%, %.1f in 99%%. Long enough: with 4.4 m in %.0f%%, with 6.2 m in %.1f%%'%(ground.split()[0],*np.percentile(D,(50,90,99)),100*(D<=4.4).mean(),100*(D<=6.2).mean()))
print('ALL GOOD' if not bad else '%d to look at'%bad)
