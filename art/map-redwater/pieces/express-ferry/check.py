"""Measures the finished file against the brief, without looking at build.py: blender -b --factory-startup --python-exit-code 1 -P check.py"""
import bpy,os,sys,tempfile,numpy as np
from math import *
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
HERE=os.path.dirname(os.path.abspath(__file__));bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE,'express-ferry.blend'));bad=[]
def say(ok,text):print('  ok ' if ok else 'BAD  ',text);ok or bad.append(text)
SOLID,TRIM,PAD='Express ferry','Express ferry • trim','Express ferry landing';M=bpy.data.meshes
def tris(me):me.calc_loop_triangles();co=np.array([v.co[:] for v in me.vertices]);return co[np.array([t.vertices[:] for t in me.loop_triangles])]
def above(t,h):
 """The part of a triangle that is higher than h."""
 out=[]
 for a,b in zip(t,np.roll(t,-1,0)):
  if a[2]>h:out.append(a)
  if (a[2]>h)!=(b[2]>h):out.append(a+(b-a)*(h-a[2])/(b[2]-a[2]))
 return out
def reach(p):
 """How close a flat outline, seen from above, comes to the origin."""
 q=[np.array(a[:2]) for a in p];c=[a[0]*b[1]-a[1]*b[0] for a,b in zip(q,q[1:]+q[:1])]
 if all(k>1e-9 for k in c) or all(k<-1e-9 for k in c):return 0.
 return min(np.linalg.norm(a+(b-a)*np.clip(-a@(b-a)/max((b-a)@(b-a),1e-12),0,1)) for a,b in zip(q,q[1:]+q[:1]))
T={n:tris(M[n]) for n in (SOLID,TRIM,PAD)}
print('Size and budget');n={k:len(t) for k,t in T.items()}
say(n[SOLID]+n[TRIM]<=8000,'cannon %d triangles: %d stop the car, %d are trim'%(n[SOLID]+n[TRIM],n[SOLID],n[TRIM]));print('      landing pad %d triangles'%n[PAD])
for k,t in T.items():lo,hi=t.reshape(-1,3).min(0),t.reshape(-1,3).max(0);print('      %-22s X %.2f to %.2f, Y %.2f to %.2f, Z %.2f to %.2f'%(k,lo[0],hi[0],lo[1],hi[1],lo[2],hi[2]))
print('Free space')
near=min((reach(above(t,.5)),k) for k in (SOLID,TRIM) for t in T[k] if len(above(t,.5))>2);say(near[0]>=5,'nothing higher than 0.5 m within 5 m of the origin; the nearest is %.2f m away (%s)'%near)
flat=max(p[2] for k in (SOLID,TRIM) for t in T[k] for p in t if hypot(p[0],p[1])<5);say(flat<=.5,'the highest point inside those 5 m is %.2f m'%flat)
side=min(reach(above(t,.5)) for k in (SOLID,TRIM) for t in T[k] if len(above(t,.5))>2 and abs(t[:,1]).min()>5.6 and t[:,2].min()<5);say(side>=9,'booth, luggage and signs are at least %.2f m away'%side)
P=np.array([[52.1667*s,0,.6+29.1887*s-4.905*s*s] for s in np.arange(0,3,.01)]);Q=np.vstack([T[k].reshape(-1,3) for k in (SOLID,TRIM)]);Q=Q[(Q[:,2]>.5)];say(np.linalg.norm(Q[:,None]-P[None],axis=2).min()>3,'the flying car (52.2 m/s forward, 29.2 up) stays %.1f m away from everything'%np.linalg.norm(Q[:,None]-P[None],axis=2).min())
print('Barrel, measured on its rings')
me=M[SOLID];bm=__import__('bmesh').new();bm.from_mesh(me);bm.verts.ensure_lookup_table();seen=set();parts=[]
for v in bm.verts:
 if v.index in seen:continue
 q=[v];seen.add(v.index);i=0
 while i<len(q):
  for e in q[i].link_edges:
   w=e.other_vert(q[i])
   if w.index not in seen:seen.add(w.index);q.append(w)
  i+=1
 parts.append(np.array([list(w.co) for w in sorted(q,key=lambda w:w.index)]))
def rings(p,k=24):return p.reshape(-1,k,3)
round_=[p for p in parts if len(p)>=6*24 and len(p)%24==0 and np.ptp(p[:,2])>3 or len(p)>=5*24 and len(p)%24==0 and p[:,2].max()>9.9];C=np.array([r.mean(0) for p in round_ for r in rings(p)]);d=np.linalg.svd(C-C.mean(0))[2][0];d*=np.sign(d[2]);off=max(np.linalg.norm(np.cross(c-C.mean(0),d)) for c in C)
angle=degrees(atan2(d[2],hypot(d[0],d[1])));say(abs(angle-55)<.1 and d[0]>0 and abs(d[1])<1e-3 and off<.01,'points along +X, %.2f degrees up (%d rings, at most %.4f m off one line)'%(angle,len(C),off))
allp=np.vstack([p for p in parts if len(p)%24==0 and p[:,0].max()<-5 and abs(p[:,1]).max()<3.05 and np.linalg.norm(np.cross(p.mean(0)-C.mean(0),d))<.05]);s=(allp-C.mean(0))@d;R=np.linalg.norm(np.cross(allp-C.mean(0),d),axis=1);say(7<=np.ptp(s)<=9.01 and 5.8<=2*R.max()<=6.2,'%.2f m long, %.2f m thick'%(np.ptp(s),2*R.max()))
print('      middle of the muzzle: %s'%(C.mean(0)+d*s.max()).round(2).tolist())
print('Faces')
g=np.random.default_rng(1);D=[V(q).normalized() for q in g.normal(size=(40,3))]
W=np.vstack([T[SOLID],T[TRIM]]);tree=BVHTree.FromPolygons([V(p) for p in W.reshape(-1,3)],[(3*i,3*i+1,3*i+2) for i in range(len(W))])
def looks(tree,c,nrm):
 """From just in front of a face: how many views end on the back of something, on a wall right in front of it, and nowhere."""
 back=wall=free=0
 for q in D:
  q=q if q.dot(nrm)>0 else -q;h=tree.ray_cast(c+nrm*.002,q)
  if h[0] is None:free+=1
  else:back+=h[1].dot(q)>0;wall+=h[3]*q.dot(nrm)<.06
 return back/len(D),wall/len(D),free/len(D)
for name,X,t in ((SOLID+' and trim',W,tree),(PAD,T[PAD],BVHTree.FromPolygons([V(p) for p in T[PAD].reshape(-1,3)],[(3*i,3*i+1,3*i+2) for i in range(len(T[PAD]))]))):
 wrong=[];thin=0
 for i,(a,b,c) in enumerate(X):
  m=np.cross(b-a,c-a);l=np.linalg.norm(m)
  if l<1e-7:thin+=1;continue
  m=V(m/l);o=V((a+b+c)/3);f=looks(t,o,m);r=looks(t,o,-m)
  if max(f[:2])>.6 and r[2]>.4:wrong.append((i,o.to_tuple(2),m.to_tuple(2)))
 say(not wrong,'%s: %d of %d faces look inwards %s'%(name,len(wrong),len(X),wrong[:8]));say(not thin,'%s: %d faces without a surface'%(name,thin))
print('File')
for m in (M[k] for k in (SOLID,TRIM,PAD)):say('Dye' in m.color_attributes and not m.uv_layers,m.name+': painted in Dye, '+', '.join(k.name for k in m.materials))
say(len(M)==3 and not [i for i in bpy.data.images if i.type!='RENDER_RESULT'] and not bpy.data.fonts and not bpy.data.lights and not bpy.data.cameras,'only the three meshes, no pictures, no fonts')
f=os.path.join(tempfile.mkdtemp(),'x.glb');bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',export_vertex_color='ACTIVE');old=set(M);bpy.ops.import_scene.gltf(filepath=f);back=[m for m in M if m not in old];say(sum(len(tris(m)) for m in back)==sum(n.values()) and all(m.color_attributes for m in back),'GLB out and in again: %d triangles, colours still there'%sum(len(tris(m)) for m in back))
print('ALL GOOD' if not bad else 'PROBLEMS: %d'%len(bad));sys.exit(bool(bad))
