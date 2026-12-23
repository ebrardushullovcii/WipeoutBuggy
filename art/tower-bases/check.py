"""Measures the bases: python check.py

 1. Shape: the top is flat at 0 and nothing reaches past 8 x 8 m (30 x 12 m for the wide ones) or above the top.
 2. Backs: looks at every base from 6,000 directions, from level to steeply above. The game doesn't draw the back of a face, so none may be seen first.
 3. Slopes: 20,000 random places on each real map, turned any way. How far does the ground fall away under the 8 x 8 m?
 4. Slopes under merged towers: 4,000 pairs on each map, 18 m apart, whose own 8 x 8 m are at most 2.5 m uneven, which is what the game allows.
 5. GLB: exports, imports again and compares."""
import bpy,os,tempfile,numpy as np
from math import *
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
HERE=os.path.dirname(os.path.abspath(__file__));ART=os.path.join(HERE,'..');rng=np.random.default_rng(1);bad=0
def tris(me):return sum(len(p.vertices)-2 for p in me.polygons)
for file in ('tower-bases','tower-bases-lods','wide-bases','wide-bases-lods'):
 bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE,file+'.blend'))
 for o in sorted(bpy.data.objects,key=lambda q:q.name):
  X,Y=(15,6) if 'Wide' in o.name else (4,4)
  P=np.array([v.co for v in o.data.vertices]);B=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get());back=[0,0]
  for k in range(6000):
   a,e=rng.uniform(0,tau),radians(rng.uniform(0,80));d=V((cos(a)*cos(e),sin(a)*cos(e),sin(e)));t=V((rng.uniform(.1-X,X-.1),rng.uniform(.1-Y,Y-.1),rng.uniform(-6,0)));h=B.ray_cast(t+d*40,-d)
   if h[0] is not None:back[0]+=1;back[1]+=h[1].dot(d)<-1e-4
  over=(np.abs(P[:,:2]).max(0)-(X,Y)).max();ok=over<=.06 and P[:,2].max()<=.012 and back[1]/back[0]<.002;bad+=not ok
  print('%-28s %5d triangles, %d materials, at most %.3f m over the edge, highest %.3f, lowest %.2f, backs seen %d of %d %s'%(o.name,tris(o.data),len(o.data.materials),over,P[:,2].max(),P[:,2].min(),back[1],back[0],'' if ok else '  <-- LOOK HERE'))
for file in ('tower-bases','wide-bases'):
 bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE,file+'.blend'));want={o.name:(tris(o.data),tuple(round(q,3) for q in o.dimensions)) for o in bpy.data.objects};glb=os.path.join(tempfile.mkdtemp(),'bases.glb')
 bpy.ops.export_scene.gltf(filepath=glb,export_vertex_color='ACTIVE');size=os.path.getsize(glb);bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=glb)
 got={o.name:(tris(o.data),tuple(round(q,3) for q in o.dimensions)) for o in bpy.data.objects if o.type=='MESH'};dye=all(o.data.color_attributes for o in bpy.data.objects if o.type=='MESH');print('GLB',file,size//1024,'KB, same after importing it again:',got==want,'paint still there:',dye);bad+=got!=want or not dye
for file,ground,water in (('map-coast/map-coast.blend','Sunbreak • ground',.3),('map-redwater/redwater-look.blend','Redwater • ground',-99),('map-dam/map-dam.blend','Dam • ground',-99)):
 if not os.path.exists(os.path.join(ART,file)):print('no',file);continue
 bpy.ops.wm.open_mainfile(filepath=os.path.join(ART,file));g=bpy.context.scene.objects[ground];B=BVHTree.FromObject(g,bpy.context.evaluated_depsgraph_get());D=[]
 while len(D)<20000:
  x,y,a=rng.uniform(-220,220),rng.uniform(-220,220),rng.uniform(0,tau);c,q=cos(a),sin(a);H=[B.ray_cast(V((x+i*c-j*q,y+i*q+j*c,200)),V((0,0,-1)))[0] for i in (-4,-2,0,2,4) for j in (-4,-2,0,2,4)]
  if any(h is None for h in H) or min(h.z for h in H)<water:continue
  z=[h.z for h in H];D.append(max(z)-min(z)+.12)
 D=np.array(D);print('%-10s needs %.1f m in half of all places, %.1f in 90%%, %.1f in 99%%. Long enough: with 4.4 m in %.0f%%, with 6.2 m in %.1f%%'%(ground.split()[0],*np.percentile(D,(50,90,99)),100*(D<=4.4).mean(),100*(D<=6.2).mean()))
 # The same with a grid, because it takes a lot of places to find two that are both fine.
 H=np.full((501,501),np.nan)
 for j in range(501):
  for i in range(501):
   h=B.ray_cast(V((i-250,j-250,200)),V((0,0,-1)))[0]
   if h is not None:H[j,i]=h.z
 net=lambda a,b:np.stack(np.meshgrid(np.arange(-a,a+1.),np.arange(-b,b+1.)),-1).reshape(-1,2)
 S,W,D=net(4,4),net(15,6),[]
 while len(D)<4000:
  k=20000;c=rng.uniform(-220,220,(k,2));t=rng.uniform(0,tau,k);R=np.stack([np.stack([np.cos(t),-np.sin(t)],-1),np.stack([np.sin(t),np.cos(t)],-1)],1)
  def fall(P):i=np.rint(np.einsum('kij,pj->kpi',R,P)+c[:,None]+250).astype(int);z=H[i[...,1],i[...,0]];return z.max(1)-z.min(1),z.min(1)
  one,two,both=fall(S+[-9,0])[0],fall(S+[9,0])[0],fall(W);most=np.maximum(one,two);D+=list(both[0][(most<=2.5)&(most>.1)&(both[1]>water)]+.12)
 D=np.array(D);print('%-10s merged: needs %.1f m in half of all places, %.1f in 90%%, %.1f in 99%%. Long enough: with 6.2 m in %.1f%%'%(ground.split()[0],*np.percentile(D,(50,90,99)),100*(D<=6.2).mean()))
print('ALL GOOD' if not bad else '%d to look at'%bad)
