"""Measures the finished file: blender -b --factory-startup --python-exit-code 1 -P check.py

The opening, the barrier shut and lifted, which way the faces look, names, materials, triangles. Stops with an error if anything is off."""
import bpy,os,sys,numpy as np
from math import *
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
HERE=os.path.dirname(os.path.abspath(__file__));bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE,'harbour-lock.blend'));bad=[]
def ok(what,good,value=''):print('ok ' if good else 'BAD',what,value);bad.extend([] if good else [what])
NAMES=['Harbour lock','Harbour lock • trim','LOCK • rising barrier'];OB=bpy.data.objects;ok('three meshes with the right names',sorted(o.name for o in OB)==sorted(NAMES));lock,trim,gate=(OB[n] for n in NAMES)
def shape(o,lift=0.):
 me=o.data;me.calc_loop_triangles();return np.array([(o.matrix_world@v.co)[:] for v in me.vertices])+(0,0,lift),np.array([t.vertices[:] for t in me.loop_triangles])
S={o.name:shape(o) for o in (lock,trim,gate)};LIFT=6.2;E=1e-4
def pieces(o,box):
 """Triangles that reach into a box, by clipping them against its six sides."""
 lo,hi=np.array(box);P,T=S[o.name];n=0
 for t in P[T][((P[T].min(1)<hi-E)&(P[T].max(1)>lo+E)).all(1)]:
  poly=list(t)
  for a in range(3):
   for s,c in ((1,lo[a]+E),(-1,-(hi[a]-E))):
    out=[]
    for i,q in enumerate(poly):
     p=poly[i-1];d,e=s*p[a]-c,s*q[a]-c
     if (d>=0)!=(e>=0):out.append(p+(q-p)*d/(d-e))
     if e>=0:out.append(q)
    poly=out
    if not poly:break
   if not poly:break
  n+=bool(poly)
 return n
way=((-30,-10.5,0),(30,10.5,11))
for o in (lock,trim):ok('nothing of "%s" in the opening, 21 m wide and 11 m high'%o.name,pieces(o,way)==0,pieces(o,way))
def span(o):P=S[o.name][0];return P.min(0),P.max(0)
P=S['Harbour lock'][0];foot=P[(P[:,2]<1.8+E)]
for s in (-1,1):f=foot[foot[:,1]*s>0];ok('tower at Y %+d stands on 3 x 3 m'%(12*s),np.allclose([f[:,0].min(),f[:,0].max(),f[:,1].min(),f[:,1].max()],[-1.5,1.5,12*s-1.5,12*s+1.5],atol=.002),(f.min(0).round(3).tolist(),f.max(0).round(3).tolist()))
ok('towers about 15 m high',14.5<P[:,2].max()<15.6,round(float(P[:,2].max()),2));low=P[(abs(P[:,1])<10.2)][:,2].min();ok('the bridge starts above 11 m',low>=11,round(float(low),3))
a,b=span(gate);ok('barrier 1 x 21 x 4.5 m, bottom edge at 0',np.allclose(np.r_[a,b],[-.5,-10.5,0,.5,10.5,4.5],atol=.002),(a.round(3).tolist(),b.round(3).tolist()))
ok('barrier origin at 0, no turn, no scale',all(o.matrix_world.is_identity for o in OB))
tree=lambda n,l=0.:BVHTree.FromPolygons([tuple(p+(0,0,l)) for p in S[n][0]],[tuple(map(int,t)) for t in S[n][1]])
top=b[2]+LIFT;ok('lifted by 6.2 m its top stays below the bridge',top<low,'top %.2f, bridge %.2f, free height below it %.2f'%(top,low,a[2]+LIFT))
for l in np.linspace(0,LIFT,32):
 hit=[n for n in NAMES[:2] if tree('LOCK • rising barrier',l).overlap(tree(n))]
 # faces that only touch at Y 10.5 are fine, so the overlap counts with the barrier 1 mm narrower
 if hit:
  g=S['LOCK • rising barrier'][0]*(1,.9999,1)+(0,0,l);t=BVHTree.FromPolygons([tuple(p) for p in g],[tuple(map(int,q)) for q in S['LOCK • rising barrier'][1]]);hit=[n for n in hit if t.overlap(tree(n))]
 if hit:ok('barrier free at %.1f m'%l,False,hit)
ok('barrier slides from 0 to 6.2 m without touching anything',not any('barrier free' in q for q in bad))
# Faces: from outside, every ray has to meet a front first. Each object alone, so nothing hides behind a neighbour, and all together.
rng=np.random.default_rng(1)
def fronts(P,T,n,eyes,paint=False):
 t=BVHTree.FromPolygons([tuple(p) for p in P],[tuple(map(int,q)) for q in T]);tri=P[T];N=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);A=np.linalg.norm(N,axis=1);w=rng.choice(len(T),n,p=A/A.sum()*.5+.5/len(T));u=rng.random((n,2));u[u.sum(1)>1]=1-u[u.sum(1)>1]
 aim=tri[w,0]+(tri[w,1]-tri[w,0])*u[:,:1]+(tri[w,2]-tri[w,0])*u[:,1:];eye=eyes(n);back={};hits=0
 for e,g in zip(eye,aim):
  d=V(g-e).normalized();loc,nor,i,dist=t.ray_cast(V(e),d)
  if i is None:continue
  hits+=1
  if N[i]@np.array(d)>1e-3*A[i]:
   # exactly on an edge a ray can slip through, so two more rays 3 mm beside it have to agree
   a=d.orthogonal().normalized()*.003;q=[t.ray_cast(V(e)+k,d) for k in (a,d.cross(a))]
   if all(h[2] is not None and N[h[2]]@np.array(d)>1e-3*A[h[2]] for h in q):
    # paint and letters lie up to 9 cm in front of their board and may be seen edge-on through that gap
    m=V(N[i]/A[i]);b=t.ray_cast(loc-m*1e-4,-m,.09) if paint else (None,)*4
    if b[2] is None or V(N[b[2]]).dot(m)<=0:back[i]=back.get(i,0)+1
 return hits,back
def around(n):q=rng.normal(size=(n,3));q/=np.linalg.norm(q,axis=1)[:,None];q[:,2]=np.where(q[:,2]<-.25,-q[:,2],q[:,2]);return q*rng.uniform(34,70,(n,1))+(0,0,8)
def road(n):return np.c_[rng.uniform(-40,40,n),rng.uniform(-9.5,9.5,n),rng.uniform(.5,5.5,n)]
J=[np.vstack([S[n][0]+(0,0,LIFT*(n==NAMES[2])) for n in NAMES])];o=0;Q=[]
for n in NAMES:Q.append(S[n][1]+o);o+=len(S[n][0])
for name,P,T in [(NAMES[0],*S[NAMES[0]]),(NAMES[2],*S[NAMES[2]]),('all three, barrier lifted',J[0],np.vstack(Q))]:
 for where,eyes,n in (('all round',around,60000),('the road',road,40000)):
  if where=='the road' and name==NAMES[2]:continue                      # the road runs through the closed barrier
  hits,back=fronts(P,T,n,eyes,paint='all' in name);ok('only front faces, %s, from %s'%(name,where),not back,'%d rays, %d backs %s'%(hits,sum(back.values()),[(i,P[T[i]].mean(0).round(2).tolist()) for i in list(back)[:8]]))
tri={n:len(S[n][1]) for n in NAMES};ok('at most 10,000 triangles together',sum(tri.values())<=10000,(tri,sum(tri.values())))
want={'Redwater enamel','Redwater cedar','Redwater brass','Redwater stone','Redwater clay'};ok('only the five materials',{m.name for m in bpy.data.materials}<=want,sorted(m.name for m in bpy.data.materials))
ok('paint in Dye, no textures, no fonts',all('Dye' in o.data.color_attributes for o in OB) and not [i for i in bpy.data.images if i.name!='Render Result'] and not bpy.data.fonts)
ok('solid or not',[OB[n]['solid'] for n in NAMES]==[1,0,1])
flat=sum(1 for o in OB for p in o.data.polygons if p.area<1e-7);ok('no faces without an area',flat==0,flat)
if bad:sys.exit('NOT READY: '+', '.join(bad))
print('ALL GOOD')
