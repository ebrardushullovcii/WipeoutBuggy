# once: save obstacle points and ground heights beside the four roads
import bpy,json,numpy as np,time
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
T=time.time();import os;A=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/'
bpy.ops.wm.open_mainfile(filepath=A+'map-coast/map-coast.blend',load_ui=False)
P={int(k):np.array(v) for k,v in json.load(open(A+'bosses/source/paths.json')).items()}
al=np.concatenate(list(P.values()))[::3,:2]
def tris(o):
 me=o.data;n=len(me.vertices);a=np.empty(n*3);me.vertices.foreach_get('co',a);M=np.array(o.matrix_world);a=a.reshape(-1,3)@M[:3,:3].T+M[:3,3]
 me.calc_loop_triangles();t=np.empty(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('vertices',t);return a,t.reshape(-1,3)
gv=[];gt=[];k=0
for n in ('Sunbreak • ground','The stitch • causeway'):
 a,t=tris(bpy.data.objects[n])
 if n.startswith('The'):t=t[(np.cross(a[t[:,1]]-a[t[:,0]],a[t[:,2]]-a[t[:,0]])[:,2]>0)&(a[t].mean(1)[:,2]<12.5)]
 gv.append(a);gt.append(t+k);k+=len(a)
gv=np.concatenate(gv);gt=np.concatenate(gt)
c=gv[gt].mean(1)[:,:2];near=np.zeros(len(c),bool)
for q in al[::3]:near|=(np.abs(c-q)<11).all(1)
B=BVHTree.FromPolygons(gv.tolist(),gt[near].tolist())
H={}
for i,p in P.items():
 d=np.gradient(p[:,:2],axis=0);d/=np.linalg.norm(d,axis=1)[:,None];nrm=np.stack([d[:,1],-d[:,0]],1);h=np.full((len(p),17),np.nan)
 for a in range(len(p)):
  for b in range(17):
   q=p[a,:2]+nrm[a]*(b-8)*.75;r=B.ray_cast(V((q[0],q[1],p[a,2]+2.5)),V((0,0,-1)));h[a,b]=r[0].z if r[0] else np.nan
 H['h%d'%i]=h;H['p%d'%i]=p
print('ground',time.time()-T,flush=True)
names=[];pts=[];idx=[];cache={}
C=1.0;occ=set()
g0=np.floor(al/C).astype(int)
ds=[(a,b) for a in range(-13,14) for b in range(-13,14) if a*a+b*b<=169]
base=np.unique(g0,axis=0);lo0=base.min(0)-15;sz=base.max(0)-lo0+16;grid=np.zeros(sz,bool)
for a,b in ds:
 q=base+(a,b)-lo0;grid[q[:,0],q[:,1]]=True
for o in bpy.data.objects:
 if o.type!='MESH' or o.hide_render or not o.users_collection:continue
 c=o.users_collection[0].name
 if c[:2] in('01','05','08','09','10','11') or (c[:2]=='02' and not o.name.startswith('The')):continue
 M=np.array(o.matrix_world);bb=np.array(o.bound_box)@M[:3,:3].T+M[:3,3];lo,hi=bb.min(0)[:2]-13,bb.max(0)[:2]+13
 if not ((al>lo)&(al<hi)).all(1).any():continue
 k=o.data.name
 if k not in cache:
  a,t=tris(o) if 0 else (None,None);me=o.data;a=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',a);a=a.reshape(-1,3);me.calc_loop_triangles();t=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',t);t=t.reshape(-1,3);q=[a]
  for u,v in((0,1),(1,2),(0,2)):
   e0,e1=a[t[:,u]],a[t[:,v]];L=np.linalg.norm(e1-e0,axis=1);m=L>.3;e0,e1,L=e0[m],e1[m],L[m];n=min(24,int(np.ceil(L.max()/.25))) if len(L) else 0
   for w in range(1,n):sel=L>.25*w;q.append(e0[sel]+(e1[sel]-e0[sel])*(.25*w/L[sel])[:,None])
  big=t[np.linalg.norm(np.cross(a[t[:,1]]-a[t[:,0]],a[t[:,2]]-a[t[:,0]]),axis=1)>.1]
  for w in((.33,.33,.34),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6)):q.append(a[big[:,0]]*w[0]+a[big[:,1]]*w[1]+a[big[:,2]]*w[2])
  q=np.concatenate(q);K=np.floor((q-q.min(0))/.1).astype('i8');_,j=np.unique(K[:,0]*4000000000+K[:,1]*60000+K[:,2],return_index=True);cache[k]=q[j]
 w=cache[k]@M[:3,:3].T.astype('f')+M[:3,3].astype('f');g=np.floor(w[:,:2]/C).astype(int)-lo0;m=((g>=0)&(g<sz)).all(1);m[m]=grid[g[m,0],g[m,1]];w=w[m]
 if len(w):names.append(o.name);pts.append(w);idx+=[len(names)-1]*len(w)
np.savez_compressed(A+'bosses/work/obst.npz',names=np.array(names),pts=np.concatenate(pts),idx=np.array(idx),**H)
print('DONE',len(names),len(idx),time.time()-T)
