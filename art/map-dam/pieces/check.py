"""Measures a finished piece: python check.py lake-gauge        Stops with an error if anything is off.

Names, origins, sizes, triangles, paint, materials, which way the faces look, the solid shape, the lighter versions, and a GLB there and back.
A piece's own rules (ramps, gaps, clearances) are in the check.py of its folder, which calls run()."""
import bpy,os,sys,tempfile
import numpy as np
from math import *
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
PIECES=os.path.dirname(os.path.abspath(__file__));bad=[]
MATERIALS={'Concrete • wet','Dam enamel','Rusty steel','Soaked timber','Signal lamp','Autumn leaves'}
def ok(what,good,value=''):
 print('ok ' if good else 'BAD',what,value)
 if not good:bad.append(what)
def shape(o):me=o.data;me.calc_loop_triangles();return np.array([v.co[:] for v in me.vertices]),np.array([t.vertices[:] for t in me.loop_triangles])
def tree(P,T):return BVHTree.FromPolygons([tuple(p) for p in P],[tuple(map(int,t)) for t in T])
def wrong_side(P,T,n=60000,below=False):
 """Share of looks from outside, and from about a car's height, that see the back of a face first."""
 t=tree(P,T);r=np.random.default_rng(1);lo,hi=P.min(0),P.max(0);c,R=(lo+hi)/2,np.linalg.norm(hi-lo);w=h=0
 for _ in range(n):
  d=r.normal(size=3);d/=np.linalg.norm(d)
  if d[2]<0 and not below:d[2]*=-1
  a=c+d*R;b=lo+(hi-lo)*r.random(3);v=V(b-a).normalized();q=t.ray_cast(V(a),v)
  if q[0] is not None and (below or a[2]>.1 and q[0].z>.02):h+=1;w+=q[1].dot(v)>1e-4
 return w/max(h,1)
def run(folder,file,models,solids,below=(),origin=None):
 """models: {name: (most triangles, size W x L x H)}, solids: names. below: names of the models you can also see from underneath.
 Returns {name: (points, triangles)}."""
 path=os.path.join(PIECES,folder,file);bpy.ops.wm.open_mainfile(filepath=path+'.blend');O=bpy.data.objects;names=list(models)+solids
 ok('objects',sorted(o.name for o in O)==sorted(names),sorted(o.name for o in O));ok('origins at 0, no turn, no scale',all(o.matrix_world.is_identity for o in O));S={o.name:shape(o) for o in O};full={}
 for n,(most,size) in models.items():
  P,T=S[n];full[n]=len(T);ok(n+': at most %d triangles'%most,len(T)<=most,len(T));d=np.ptp(P[P[:,2]>-.05] if origin is None else P,axis=0);top=P[:,2].max();print('    size %.2f x %.2f x %.2f, from %.2f to %.2f'%(*d,P[:,2].min(),top));ok(n+': size',all(a<=b*1.06+.05 for a,b in zip((d[0],d[1],top if origin is None else d[2]),size)))
 for n in solids:P,T=S[n];ok(n+': under 300 triangles',len(T)<300,len(T));ok(n+': marked solid',O[n]['solid']==1)
 for o in O:
  a=o.data.color_attributes.get('Dye');ok(o.name+': Dye in the points, materials of the map',a is not None and a.domain=='POINT' and {m.name for m in o.data.materials}<=MATERIALS,[m.name for m in o.data.materials]);w=wrong_side(*S[o.name],20000,o.name in below);ok(o.name+': front faces look out',w<.004,round(w,5))
 ok('no pictures, no fonts',not [i for i in bpy.data.images if i.type!='RENDER_RESULT'] and not [f for f in bpy.data.fonts if f.filepath!='<builtin>'])
 q=os.path.join(tempfile.mkdtemp(),'q.glb');bpy.ops.export_scene.gltf(filepath=q,export_apply=True,use_renderable=False);bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=q);back={o.name:o for o in bpy.data.objects if o.type=='MESH'}
 ok('GLB there and back',all(n in back and abs(len(shape(back[n])[1])-len(S[n][1]))<=.001*len(S[n][1]) and len(back[n].data.color_attributes)>0 for n in names))
 bpy.ops.wm.open_mainfile(filepath=path+'-lods.blend')
 for n in models:
  k=[len(shape(bpy.data.objects['%s_LOD%d'%(n,i)])[1])/full[n] for i in (1,2,3)];ok(n+': lighter versions about a half, a fifth, a twentieth',.35<k[0]<.66 and .1<k[1]<.3 and k[2]<.11,[round(x,3) for x in k])
 return S
def lane(seen,solid,spots,width=None,slope=28.,high=6.,paint=(-.01,.1),middle=0.):
 """The part cars drive on: how steep, no steps, nothing in the way above, paint close to the solid shape. width: (places along Y, least width in metres).
 paint: how far the visible shape may lie below and above the solid one. middle: X of the middle of the lane."""
 dn=V((0,0,-1));up=V((0,0,1));Z={};gap=[];head=[]
 for x,y in spots:
  q=solid.ray_cast(V((x,y,30)),dn);p=seen.ray_cast(V((x,y,30)),dn)
  if q[0] is None or p[0] is None:Z[x,y]=None;continue
  Z[x,y]=(q[0].z,degrees(acos(min(1,abs(q[1].z)))));gap.append(p[0].z-q[0].z);h=seen.ray_cast(V((x,y,q[0].z+.25)),up,high)[0];head.append(high if h is None else h.z-q[0].z)
 ok('lane: no holes',all(Z.values()),[k for k,q in Z.items() if not q][:3]);z=[q for q in Z.values() if q];ok('lane: %g degrees at most'%slope,max(q[1] for q in z)<=slope,round(max(q[1] for q in z),2))
 ok('lane: what you see lies on the solid shape',paint[0]<min(gap) and max(gap)<paint[1],'%.3f to %.3f m'%(min(gap),max(gap)));ok('lane: nothing hangs over it',min(head)>=high-.01,round(min(head),2))
 if width:
  W=[]
  for y in width[0]:
   h=solid.ray_cast(V((middle,y,30)),dn)[0].z;xs=middle+np.arange(-12,12.01,.05);f=[(lambda r:r is not None and abs(r.z-h)<.05)(solid.ray_cast(V((x,y,30)),dn)[0]) for x in xs];i=240;l=r=i
   while l>0 and f[l-1]:l-=1
   while r<480 and f[r+1]:r+=1
   W.append(xs[r]-xs[l])
  ok('lane: at least %g m wide'%width[1],min(W)>=width[1],round(min(W),2))
def near(P,Q,far):
 """How far the visible shape sticks out of the solid one, and the other way round, for everything a car can touch."""
 a,b=tree(*P),tree(*Q);r=np.random.default_rng(2);out=[]
 for (A,T),t in ((P,b),(Q,a)):
  U=A[T];area=np.linalg.norm(np.cross(U[:,1]-U[:,0],U[:,2]-U[:,0]),axis=1);i=r.choice(len(T),6000,p=area/area.sum());k=r.random((6000,2));k[k.sum(1)>1]=1-k[k.sum(1)>1];X=U[i,0]+(U[i,1]-U[i,0])*k[:,:1]+(U[i,2]-U[i,0])*k[:,1:];X=X[(X[:,2]>.1)&(X[:,2]<2.6)]
  X=[V(p) for p in X];out.append([t.find_nearest(p)[3] for p in X if A is Q[0] or (lambda h:h is None or h.z<0)(t.ray_cast(p,V((0,0,1)))[1])])           # what lies inside the solid shape can't be touched
 ok('up to 2.6 m high, seen and solid are at most %g m apart'%far,max(max(o) for o in out)<=far,'seen %.2f m, solid %.2f m'%tuple(max(o) for o in out))
def car(name,Q,runs):
 """The coast's test car on flat ground with only the solid shape. runs: (what, [(x, y, heading in degrees)], how many must be stopped, None = just say)."""
 import numba;sys.path.insert(0,os.path.join(PIECES,'../../map-coast/source'));import roam
 g=np.arange(-120,121.);p=os.path.join(tempfile.mkdtemp(),'q.npz');T=Q[0][Q[1]];np.savez(p,tri=T.astype('f4'),id=np.zeros(len(T),int),names=np.array([name]),gx=g,gy=g,H=np.zeros((241,241)),water=-50.);w=roam.load(p);A=roam.args(w)
 for what,S,most in runs:
  for v in (8.,12.5,17.,21.,26.):
   o=roam.batch(*A,np.array([(x,y,radians(d)) for x,y,d in S],float),v,60/v+2,w['soft'],w['water']);n=int((o[:,0]==2).sum());ok('%2.0f km/h %s'%(v*3.6,what),most is None or n<=most,'stopped %d of %d, longest jump %.1f m'%(n,len(S),o[:,7].max()))
def done():
 print('FAILED' if bad else 'ALL GOOD',bad)
 if bad:sys.exit(1)
